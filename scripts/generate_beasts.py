#!/usr/bin/env python3
"""Beast/Nature character sprite generators (IDs 72-86).

Fifteen creatures, drawn the way MapleStory draws monsters: chibi, round,
big-headed and big-eyed, fierce-cute rather than realistic. Every one has a
body of its own rather than the humanoid rig, and a silhouette nothing else in
the roster shares. Quadrupeds are drawn coming at the camera head-on (head
biggest, body falling away behind) and walking in profile; the birds are
kept apart by species -- the Raptor is a bald eagle, the Hawk a slate-blue
falcon, the Phoenix is made of fire.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, FIRE, TOOTH, Ell, Limb, Poly, RRect, arc_pts, blob, bolt, cel, cloud,
    creature_setup as _setup, crystal, eye_pair as _eyes, flame, flame_pts, generate_character, ink,
    leaf, lit, mix, ms_eye, ms_mouth, draw_paw as _paw, quad_legs as _quad_legs, rot_pts as _rot, shade,
    sparkle, star, stroke, xform,
)

VOID = (34, 26, 40)


# ===================================================================
# WOLF (72) -- a grey timber wolf: a dark mantle from crown to tail, white face, ruff and
# belly, amber eyes, a brush carried low
# ===================================================================

# The plain, natural one of the three wolves (Fenrir is the near-black monster with the
# spiked mane, Cerberus has three heads): light, three tones of one grey, no fangs showing.
WOLF = (150, 162, 188)
WOLF_DK = (104, 116, 148)       # the mantle: crown, ear backs, the back, the brush's tip
WOLF_W = (238, 240, 248)
WOLF_LT = (206, 212, 230)       # the cheeks and their ruff: between the grey and the muzzle's white
WOLF_NOSE = (52, 46, 60)
WOLF_EYE = (252, 188, 44)

from sprite_base import bez as _bez  # noqa: E402  (the kit's curve; not in this file's shared import list)


class _CoatShade(object):
    """A region for `blob` and `cel`: the shadow band of a mass (the part of `shapes` that a copy
    moved up and left by `sh` leaves uncovered) where it crosses `mark`."""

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


def _coat(shapes, marks, sh=(1.2, 1.0)):
    """Regions for a mass of `shapes` shaded by `sh`: each (shape, colour) marking of its coat, and
    that colour's own shadow tone where the mass's shadow band crosses it. (A region is laid flat
    over the shading, so a marking on the shadow side would otherwise come out unshaded.)"""
    out = []
    for mark, col in marks:
        out += [(mark, col), (_CoatShade(shapes, sh, mark), shade(col))]
    return out


from sprite_base import gem as _gem, pose as _pose, sparkle as _sparkle  # noqa: E402  (the Wolf's to the Scorpion's)

# Its one piece of gear: a hunter's collar of red leather studded in pale steel, an ice stone hanging
# from it, the blue its claws rake in. The red is the one thing on it that is not grey.
WOLF_COLLAR = (178, 48, 60)
WOLF_STUD = (228, 234, 246)
WOLF_STONE = (96, 186, 255)
WOLF_RAKE = (156, 200, 255)     # the swipe as the game flies it (0x9CC8FF), white at its heart...
WOLF_RAKE_RIM = (44, 96, 196)   # ...on a rim of deep blue, which holds it on snow and on its own grey
WOLF_GUM = (136, 34, 58)
WOLF_TONGUE = (234, 112, 132)
WOLF_PAD = (74, 64, 86)


def _wturn(u, v, k, c):
    """(u, v) turned so a point ahead (u > 0) rises: k, c the sine and cosine of the angle."""
    return u * c + v * k, -u * k + v * c


def _wolf_paw(draw, x, y, col, d=0, r=2.5, toes=False, claws=False):
    """A paw flat on the ground. No claws hung under it (three white ones under the ground line were
    a row of teeth at game size); a reaching paw shows two dark ones at its front."""
    if claws:
        for k in (-0.7, 0.7):
            Poly([(x + d * (r * 0.6), y + k - 0.5), (x + d * (r * 0.6), y + k + 0.5), (x + d * (r + 2.0), y + k + 0.3)]).draw(
                draw, fill=WOLF_PAD)
    cel(draw, Ell(x + d * 0.9, y, r, r * 0.62), col, sh=(0.0, 0.6))
    if toes:
        for k in (-0.9, 0.9):
            stroke(draw, [(x + k, y - 0.2), (x + k, y + r * 0.45)], 0.5, ink(col))


def _wolf_sole(draw, x, y, r=2.8):
    """A paw seen from beneath, its pads toward the camera: a pouncing wolf's forepaws, a lunging
    one's hind feet."""
    cel(draw, Ell(x, y, r, r * 0.92), WOLF_W, sh=(0.5, 0.5), line_color=mix(ink(WOLF_W), WOLF_W, 0.2))
    Ell(x, y + r * 0.26, r * 0.46, r * 0.36).draw(draw, fill=WOLF_PAD)
    for k in (-1, 0, 1):
        Ell(x + k * r * 0.48, y - r * 0.36 - (0.16 * r if k == 0 else 0.0), r * 0.2, r * 0.23).draw(draw, fill=WOLF_PAD)


def _wolf_tail(draw, root, bend, tip, under=1.0):
    """The brush: a curve from the rump pulled toward `bend`, thickest past its middle and pointed,
    a tuft of fur standing off its underside (`under` is which side that is), the tip dark."""
    pts = _bez(root, bend, tip, 7)
    shapes = [Limb(pts, [2.0, 2.7, 3.3, 3.6, 3.5, 3.0, 2.0, 0.4], cap=False)]
    (ax, ay), (bx, by), (ex, ey) = pts[3], pts[4], pts[6]
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    nx, ny = -ty * under, tx * under
    shapes.append(Poly([(ax + nx * 2.2, ay + ny * 2.2), (bx + nx * 5.0 + tx * 2.4, by + ny * 5.0 + ty * 2.4), (ex + nx * 1.0, ey + ny * 1.0)]))
    blob(draw, shapes, WOLF, sh=(0.8, 0.8), regions=_coat(shapes, [(Ell(tip[0], tip[1], 4.6, 4.6), WOLF_DK)], (0.8, 0.8)))


def _wolf_tail_end_on(draw, x, y, r=4.2):
    """The brush held straight out behind, seen from behind: end on, a round tuft, its dark tip."""
    blob(draw, [Ell(x, y, r, r * 0.92), Ell(x - r * 0.7, y + r * 0.4, r * 0.5, r * 0.45), Ell(x + r * 0.7, y + r * 0.4, r * 0.5, r * 0.45)],
         WOLF, sh=(0.8, 0.8), regions=[(Ell(x - 0.3, y - 0.3, r * 0.56, r * 0.52), WOLF_DK)])


def _wolf_rake(draw, x, y, ang, length, gap, n=3, col=WOLF_RAKE, rim=WOLF_RAKE_RIM):
    """The swipe: claw marks raked through the air side by side across `ang` (the way each runs,
    top to bottom), each pointed at both ends, a little bowed, each a beat further along than the
    last; ice blue round a white heart on a deep blue rim, as the game flies it. Slanted, never
    upright (`)))` says sound). The Bear rakes in its own colours."""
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
        mark(i, 2.15, 0.7).draw(layer, fill=tuple(rim) + (215,))
    for i in range(n):
        mark(i, 1.45, 0.0).draw(layer, fill=tuple(col) + (238,))
    for i in range(n):
        mark(i, 0.55, -length * 0.16).draw(layer, fill=(255, 255, 255, 250))
    draw.merge(layer)


def _wolf_head(draw, hx, hy, d, back=False, tilt=0.0, gape=0.0, snarl=False, ears=0.0, flick=0.0, collar=True):
    """The head, in its own frame: `tilt` degrees nose up in profile (head-on, cocked to its right),
    `gape` the jaw open (0 to 1), `snarl` the lip drawn back off the fangs, `ears` laid back (0 to 1),
    `flick` one ear turned. The collar goes round its neck after it, so it moves with the head."""
    s = d if d else 1
    k, c = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))

    def P(u, v):
        a, b = _wturn(u, v, k, c)
        return (hx + s * a, hy + b)

    def PP(pts):
        return Poly([P(u, v) for (u, v) in pts])

    def E(u, v, rx, ry, n=22):
        return PP([(u + rx * math.cos(2 * math.pi * i / n), v + ry * math.sin(2 * math.pi * i / n)) for i in range(n)])

    def ear(u0, lean, rot, col, inner):
        ka, ca = math.sin(math.radians(rot)), math.cos(math.radians(rot))

        def R(u, v):
            du, dv = _wturn(u - u0, v + 5.6, ka, ca)
            return (u0 + du, -5.6 + dv)
        cel(draw, PP([R(u0 - 3.1, -5.2), R(u0 + lean, -13.8), R(u0 + 3.1, -5.2)]), col, sh=(0.5, 0.5))
        if inner:
            PP([R(u0 - 1.4, -6.4), R(u0 + lean * 0.7, -11.2), R(u0 + 1.4, -6.4)]).draw(draw, fill=(236, 186, 190))

    # ears: tall and set wide apart, dark-backed; laid back when it means it, one turned now and then
    if d:
        ear(1.0, -1.4, 40.0 * ears, shade(WOLF_DK, 0.6), False)
        ear(-3.4, -1.4, 44.0 * ears + 22.0 * flick, WOLF_DK, not back)
    else:
        for side in (-1, 1):
            ear(side * 6.2, side * 1.2, -side * 34.0 * ears - (24.0 * flick if side > 0 else 0.0), WOLF_DK, not back)
    skull = [E(0.0, 0.0, 9.8 if not d else 8.8, 8.6)]
    # the cheek ruff: two tufts a side, which is what makes a wolf's head wider than a dog's
    for side in ((-1, 1) if not d else (-1,)):
        skull.append(PP([(side * 7.4, -1.6), (side * 12.4, 1.8), (side * 8.6, 4.0), (side * 9.4, 7.0), (side * 5.0, 7.4)]))
    if back:
        # the mantle down the back of the head, the grey of the cheeks either side of it
        cap = PP(arc_pts(0.0, -3.0, 6.8, 6.6, 180, 360, 14) + [(5.6, 3.0), (4.4, 10.0), (-4.4, 10.0), (-5.6, 3.0)])
        blob(draw, skull, WOLF, sh=(1.2, 1.0), regions=_coat(skull, [(cap, WOLF_DK)]))
        if collar:
            # its collar across the nape, studded, buckled at the back
            band = [P(u, v) for (u, v) in _bez((-6.8, 5.6), (0.0, 9.4), (6.8, 5.6), 8)]
            cel(draw, Limb(band, [1.25] * len(band), cap=True, cap0=True), WOLF_COLLAR, sh=(0.0, 0.5), lw=0.7)
            for i in (1, 7):
                Ell(band[i][0], band[i][1] - 0.1, 0.65, 0.65).draw(draw, fill=WOLF_STUD)
            bx, by = band[4]
            cel(draw, RRect(bx - 1.6, by - 1.3, bx + 1.6, by + 1.3, 0.4), WOLF_STUD, sh=None, lw=0.6)
            Poly([(bx - 0.7, by - 0.5), (bx + 0.7, by - 0.5), (bx + 0.7, by + 0.5), (bx - 0.7, by + 0.5)]).draw(draw, fill=WOLF_COLLAR)
        return

    if d:
        if gape:
            # the jaw dropped from its hinge under the eye, the mouth open behind the fangs
            ka, ca = math.sin(math.radians(-30.0 * gape)), math.cos(math.radians(-30.0 * gape))

            def J(u, v):
                du, dv = _wturn(u - 2.6, v - 3.6, ka, ca)
                return (2.6 + du, 3.6 + dv)
            jt = J(13.0, 4.6)
            PP([(1.6, 2.4), (13.6, 2.6), (jt[0] + 0.4, jt[1] - 0.6), J(4.0, 6.4)]).draw(draw, fill=WOLF_GUM)
            Poly([P(*J(5.6, 5.2)), P(*J(10.6, 5.0)), P(*J(10.0, 6.0)), P(*J(6.0, 6.2))]).draw(draw, fill=WOLF_TONGUE)
            cel(draw, Limb([P(*J(2.6, 5.0)), P(*J(8.0, 5.4)), P(*J(12.8, 5.0))], [2.3, 1.9, 1.3]), WOLF_W, sh=(0.0, 0.5),
                line_color=mix(ink(WOLF_W), WOLF_W, 0.2))
            Poly([P(*J(11.2, 4.4)), P(*J(12.4, 4.2)), P(*J(11.6, 2.6))]).draw(draw, fill=TOOTH)
            skull.append(E(7.8, 1.4, 5.8, 2.9))
        else:
            skull.append(E(7.8, 2.6, 5.8, 3.6))
        # the mantle's edge is the brow: it comes down to a point between the eyes
        cap = PP([(-12.0, -12.0), (12.0, -12.0), (12.0, -3.6), (8.4, -3.1), (4.9, -1.5), (0.3, -3.1), (-12.0, -5.4)])
        jaw = PP([(-3.0, 3.8), (3.4, 1.9), (15.0, 0.5 - (1.0 if gape else 0.0)), (15.0, 12.0), (-3.0, 12.0)])
        blob(draw, skull, WOLF, sh=(1.2, 1.0), regions=_coat(skull, [(cap, WOLF_DK), (jaw, WOLF_W)]))
        cel(draw, E(12.8, 0.6 if gape else 1.2, 1.9, 1.6), WOLF_NOSE, sh=None, line=False)
        if gape:
            Poly([P(10.6, 3.6), P(11.8, 3.6), P(11.0, 6.0)]).draw(draw, fill=TOOTH)
        elif snarl:
            # the lip drawn back: the gum, and the fangs bared over it
            PP([(5.0, 4.0), (8.8, 3.6), (12.4, 3.2), (12.0, 4.8), (8.8, 5.4), (5.4, 5.0)]).draw(draw, fill=WOLF_GUM)
            for (u0, v0, v1) in ((11.0, 3.4, 5.8), (8.2, 3.8, 5.6)):
                PP([(u0 - 0.6, v0), (u0 + 0.6, v0), (u0, v1)]).draw(draw, fill=TOOTH)
            for u0 in (6.2, 7.6):
                stroke(draw, [P(u0, -0.6), P(u0 + 0.8, 0.4)], 0.55, shade(WOLF_W, 1.6))
        else:
            stroke(draw, [P(5.2, 4.4), P(8.8, 5.0), P(11.8, 4.0)], 0.7, WOLF_NOSE)
        mood = "sharp"
        x1, y1 = P(2.6, -1.6)
        x2, y2 = P(6.6, -1.6)
        ms_eye(draw, x2, y2, 3.8 * 0.7, 4.4 * 0.94, WOLF_EYE, (float(d), 0.0), mood, skin=WOLF_DK, side=d)
        ms_eye(draw, x1, y1, 3.8, 4.4, WOLF_EYE, (float(d), 0.0), mood, skin=WOLF_DK, side=-d)
        if snarl or gape:
            stroke(draw, [P(0.4, -4.6), P(3.4, -3.8), P(5.4, -2.4)], 0.9, shade(WOLF_DK, 1.4))
        if collar:
            # its collar, round the neck under the cheek ruff, and the ice stone at its throat
            band = [P(u, v) for (u, v) in _bez((-8.6, 4.4), (-6.2, 9.6), (-0.4, 10.0), 7)]
            cel(draw, Limb(band, [1.2] * len(band), cap=True, cap0=True), WOLF_COLLAR, sh=(0.0, 0.5), lw=0.7)
            for i in (1, 4):
                Ell(band[i][0], band[i][1], 0.6, 0.6).draw(draw, fill=WOLF_STUD)
            sx, sy = P(0.6, 11.6)
            cel(draw, Ell(sx, sy, 1.9, 2.1), WOLF_STUD, sh=(0.3, 0.3), lw=0.6)
            _gem(draw, sx, sy, 1.35, WOLF_STONE)
        return

    cap = PP([(-12.0, -12.0), (12.0, -12.0), (12.0, -4.6), (7.2, -3.1), (2.3, -1.6), (0.0, -0.2), (-2.3, -1.6), (-7.2, -3.1),
              (-12.0, -4.6)])
    cheeks = PP([(-14.0, 0.2), (-7.0, 1.2), (0.0, 2.6), (7.0, 1.2), (14.0, 0.2), (14.0, 12.0), (-14.0, 12.0)])
    blob(draw, skull, WOLF, sh=(1.2, 1.0), regions=_coat(skull, [(cap, WOLF_DK), (cheeks, WOLF_LT)]))
    if gape:
        cel(draw, E(0.0, 9.6, 3.6, 1.9), WOLF_W, sh=(0.0, 0.5), line_color=mix(ink(WOLF_W), WOLF_W, 0.2))
    cel(draw, E(0.0, 3.8, 5.2, 3.9), WOLF_W, sh=(0.6, 0.6), line_color=mix(ink(WOLF_W), WOLF_W, 0.3))
    cel(draw, E(0.0, 1.6, 2.3, 1.7), WOLF_NOSE, sh=None, line=False)
    Ell(*P(-0.7, 1.0), 0.6, 0.4).draw(draw, fill=(150, 150, 170))
    if gape:
        cel(draw, E(0.0, 6.9, 3.4, 2.6 * gape + 0.3), WOLF_GUM, sh=None, line_color=shade(WOLF_GUM, 1.4), lw=0.6)
        cel(draw, E(0.0, 8.4, 2.3, 1.1), WOLF_TONGUE, sh=None, line=False)
        for side in (-1, 1):
            PP([(side * 2.0 - 0.6, 4.8), (side * 2.0 + 0.6, 4.8), (side * 2.1, 7.2)]).draw(draw, fill=TOOTH)
            PP([(side * 1.7 - 0.5, 9.4), (side * 1.7 + 0.5, 9.4), (side * 1.6, 7.9)]).draw(draw, fill=TOOTH)
    elif snarl:
        PP([(-3.4, 4.4), (0.0, 5.2), (3.4, 4.4), (2.6, 6.4), (0.0, 7.0), (-2.6, 6.4)]).draw(draw, fill=WOLF_GUM)
        for side in (-1, 1):
            PP([(side * 2.0 - 0.6, 4.8), (side * 2.0 + 0.6, 4.8), (side * 2.0, 6.8)]).draw(draw, fill=TOOTH)
            stroke(draw, [P(side * 1.6, -0.4), P(side * 3.0, 0.2)], 0.55, shade(WOLF_W, 1.6))
    else:
        stroke(draw, [P(-2.6, 4.8), P(0.0, 5.6), P(2.6, 4.8)], 0.7, WOLF_NOSE)
    for side in (-1, 1):
        ex, ey = P(side * 4.6, -1.8)
        ms_eye(draw, ex, ey, 3.8, 4.6, WOLF_EYE, (0.0, 0.0), "sharp", skin=WOLF_DK, side=side, lash=(40, 30, 40))
        if snarl or gape:
            stroke(draw, [P(side * 1.4, -4.2), P(side * 4.6, -5.2), P(side * 7.2, -4.6)], 0.9, shade(WOLF_DK, 1.4))
    if collar:
        band = [P(u, v) for (u, v) in _bez((-6.4, 7.0), (0.0, 10.4), (6.4, 7.0), 8)]
        cel(draw, Limb(band, [1.2] * len(band), cap=True, cap0=True), WOLF_COLLAR, sh=(0.0, 0.5), lw=0.7)
        for i in (2, 6):
            Ell(band[i][0], band[i][1], 0.6, 0.6).draw(draw, fill=WOLF_STUD)
        sx, sy = P(0.0, 10.9)
        cel(draw, Ell(sx, sy, 2.0, 2.2), WOLF_STUD, sh=(0.3, 0.3), lw=0.6)
        _gem(draw, sx, sy, 1.45, WOLF_STONE)


def _wolf_side(draw, p, cx, base, d, ph, frame):
    """In profile: trotting, a deep chest and a tucked belly, the haunch over a hind leg bent at the
    hock; crouched to spring with its hackles up and its lip off its fangs (ready); thrown long off
    its back feet, forepaws out and jaws open, the rake of its claws in the air ahead (strike)."""
    b = p.breath
    t = p.t if p.idle else 0
    wag = (0.0, 1.0, 0.0, -1.0)[frame] if p.kind == "walk" else (0.0, 0.7, 1.4)[t]
    if p.ready:
        pitch, du, dv = -5.0, -0.8, 3.0
    elif p.strike:
        pitch, du, dv = 15.0, 2.0, -2.4
    else:
        pitch, du, dv = 0.0, 0.0, 0.0
    pu, pv = -6.6, -12.6
    kk, cc = math.sin(math.radians(pitch)), math.cos(math.radians(pitch))

    def S(u, v):
        a, bb = _wturn(u - pu, v - pv, kk, cc)
        return (cx + d * (pu + a + du), base + pv + bb + dv)

    def ES(u, v, rx, ry, n=24):
        return Poly([S(u + rx * math.cos(2 * math.pi * i / n), v + ry * math.sin(2 * math.pi * i / n)) for i in range(n)])

    def G(u, v):
        return (cx + d * u, base + v)

    # the brush: carried low behind, swishing as it stands; stiff out level to spring; streaming
    root = S(-8.8, -15.2)
    if p.ready:
        _wolf_tail(draw, root, G(-16.6, -17.4), G(-20.6, -15.8), under=d)
    elif p.strike:
        _wolf_tail(draw, root, G(-16.4, -19.6), G(-20.4, -14.6), under=d)
    else:
        _wolf_tail(draw, root, G(-17.6, -15.6 + wag * 0.5 - b * 0.4), G(-18.2 + wag * 0.4, -4.4 + wag * 1.6), under=d)

    # legs: each from its hip on the body to its foot, the far pair a little ahead and up the screen
    def leg(hip, knee, foot, w, near, hind, claws=False, reach=False):
        col = WOLF if near else shade(WOLF, 0.7)
        cel(draw, Limb([hip, knee, (foot[0] - d * (0.2 if hind else 0.0), foot[1] - 0.7)], w), col, sh=(0.6, 0.0))
        _wolf_paw(draw, foot[0], foot[1], WOLF_W if near else shade(WOLF_W, 1.0), d, r=2.4, claws=claws)

    legs_far, legs_near = [], []
    for near in (False, True):
        off, up = (0.0, 0.0) if near else (1.6, 0.8)
        out = legs_near if near else legs_far
        if p.ready:
            out.append((S(5.6 + off, -11.0), G(8.0 + off, -4.6 - up), G(8.6 + off, -1.1 - up), [2.3, 2.0, 1.7], near, False))
            out.append((S(-6.8 + off * 0.5, -10.0), G(-11.4 + off * 0.5, -4.2 - up), G(-8.4 + off, -1.1 - up), [2.6, 1.9, 1.6], near, True))
        elif p.strike:
            if near:
                out.append((S(6.0, -12.0), G(11.4, -17.6), G(15.0, -13.6), [2.3, 2.0, 1.7], near, False, True))
                out.append((S(-6.8, -10.0), G(-9.6, -6.8), G(-13.0, -1.1), [2.6, 1.9, 1.6], near, True))
            else:
                out.append((S(5.0, -12.0), G(10.6, -13.6), G(12.8, -10.4), [2.2, 1.9, 1.6], near, False, True))
                out.append((S(-6.0, -10.0), G(-8.6, -8.0), G(-11.8, -3.8), [2.4, 1.8, 1.5], near, True))
        else:
            for (lx, phase, hind) in ((5.6, 1.0, False), (-6.8, -1.0, True)):
                sw = ph * phase * (1.0 if near else -1.0) * 3.0
                lift = 1.2 if sw < 0 else 0.0
                x0 = lx + off
                x1 = x0 + sw
                fy = -up - lift
                if hind:
                    out.append((S(x0, -10.0), G(x0 - (1.6 - sw * 0.3), -5.6 - up), G(x1, fy - 1.1), [2.6, 1.9, 1.6], near, True))
                else:
                    out.append((S(x0, -11.0), G(x0 + sw * 0.45, -6.0 - up), G(x1, fy - 1.1), [2.3, 2.0, 1.7], near, False))
    for spec in legs_far:
        leg(*spec)
    late = []
    for spec in legs_near:
        if p.strike and not spec[5]:
            late.append(spec)            # the reaching forepaw goes over the chest
        else:
            leg(*spec)

    # barrel, chest, haunch and the ruff's tuft under the throat, as one mass; hackles up to spring
    long_ = 1.0 if p.strike else 0.0
    body = [ES(-1.4, -14.0, 9.2 + long_, 5.4 + 0.3 * b - 0.5 * long_), ES(5.2 + 0.8 * long_, -13.8 - 0.3 * b, 5.8 + 0.3 * b, 6.6 + 0.5 * b),
            ES(-6.6, -12.6, 5.0, 6.2),
            Poly([S(8.4, -16.0), S(11.8, -12.2), S(9.2, -11.4), S(9.8, -8.4), S(5.6, -7.8)])]
    if p.ready:
        for u in (-4.6, -1.4, 1.8, 5.0):
            top = -19.4 if u < 2 else -20.2
            body.append(Poly([S(u - 1.7, top + 1.4), S(u + 1.5, top + 1.4), S(u - 1.6, top - 2.8)]))
    saddle = Poly([S(-14.0, -24.0), S(12.0, -24.0), S(12.0, -17.6), S(4.0, -16.6), S(-4.0, -16.2), S(-9.0, -14.8), S(-14.0, -12.0)])
    under = Poly([S(13.0, -14.5), S(7.0, -12.0), S(1.0, -10.4), S(-4.6, -9.8), S(-4.6, -4.0), S(13.0, -4.0)])
    blob(draw, body, WOLF, sh=(1.2, 1.2), regions=_coat(body, [(saddle, WOLF_DK), (under, WOLF_W)], (1.2, 1.2)))
    for spec in late:
        leg(*spec)

    # the head: up to scent the air and an ear turned as it stands; low and snarling; thrown forward
    if p.ready:
        _wolf_head(draw, cx + d * 9.6, base - 19.4, d, tilt=-6.0, snarl=True, ears=1.0)
    elif p.strike:
        _wolf_head(draw, cx + d * 9.4, base - 27.0, d, tilt=5.0, gape=1.0, ears=0.6)
        _wolf_rake(draw, cx + d * 19.4, base - 8.4, 90.0 + d * 22.0, 10.0, 2.9)
    else:
        _wolf_head(draw, cx + d * 8.6, base - 23.2 - 0.6 * b, d, tilt=(0.0, 3.0, 6.5)[t], flick=1.0 if t == 2 else 0.0)


def _wolf_front(draw, p, cx, base, ph, frame):
    """Coming at the camera: the head biggest, the chest and its white ruff under it, the forelegs
    close together; the haunches and hind legs beyond stand higher up the screen and darker, and the
    brush hangs out to one side. Crouched to spring, the forelegs splayed and the hackles up behind
    the head (ready); off the ground at the camera, both forepaws thrown out with their pads to us,
    the jaws open, the rake low across its front (strike)."""
    b = p.breath
    t = p.t if p.idle else 0
    wag = (0.0, 1.0, 0.0, -1.0)[frame] if p.kind == "walk" else (0.0, 0.7, 1.4)[t]
    low = 2.6 if p.ready else 0.0
    hop = 2.2 if p.strike else 0.0
    y = base + low - hop                          # where the body rides

    if p.ready:
        _wolf_tail(draw, (cx + 5.0, y - 12.6), (cx + 13.2, y - 16.0), (cx + 17.4, y - 21.4), under=-1.0)
    elif p.strike:
        _wolf_tail(draw, (cx + 5.0, y - 12.6), (cx + 13.6, y - 15.4), (cx + 16.6, y - 21.0), under=-1.0)
    else:
        _wolf_tail(draw, (cx + 5.0, base - 12.6), (cx + 14.6, base - 13.2 - b * 0.4), (cx + 13.4 + wag * 0.6, base - 2.8 + wag * 1.2), under=-1.0)
    hind = shade(WOLF, 0.7)
    for s in (-1, 1):
        if p.strike:
            # tucked up under it, off the ground: their soles
            cel(draw, Ell(cx + s * 6.0, y - 10.4, 3.6, 4.8), hind, sh=(0.6, 0.6))
            _wolf_sole(draw, cx + s * 5.6, y - 4.8, 2.3)
            continue
        lift = 1.0 if ph * s > 0 and p.kind == "walk" else 0.0
        px = cx + s * (8.2 if p.ready else 7.0)
        cel(draw, Limb([(cx + s * 6.6, y - 8.0), (px, base - 4.6 - lift)], [2.0, 1.7]), hind, sh=None)
        _wolf_paw(draw, px, base - 3.9 - lift, shade(WOLF_W, 1.0), r=2.1)
        cel(draw, Ell(cx + s * (6.6 if p.ready else 6.0), y - 10.4, 3.6 + (0.6 if p.ready else 0.0), 4.8), hind, sh=(0.6, 0.6))
    cel(draw, Ell(cx, y - 12.4, 7.6 + (0.8 if p.ready else 0.0), 6.4 + 0.3 * b), WOLF, sh=(1.2, 1.0))
    if p.ready:
        # hackles up across the shoulders, either side of the lowered head
        for s in (-1, 1):
            tufts = [Poly([(cx + s * 5.0, y - 15.0), (cx + s * (9.4 + i * 1.6), y - 21.4 + i * 2.6), (cx + s * (8.2 + i * 2.0), y - 14.0 + i * 1.6)])
                     for i in range(3)]
            blob(draw, tufts, WOLF_DK, sh=(0.6, 0.6))
    if p.strike:
        # the forelegs thrown out wide, the paws' pads to the camera either side of the jaws
        for s in (-1, 1):
            cel(draw, Limb([(cx + s * 4.2, y - 13.0), (cx + s * 8.6, y - 15.2), (cx + s * 11.2, y - 16.0)], [2.6, 2.3, 2.1]), WOLF, sh=(0.6, 0.6))
            _wolf_sole(draw, cx + s * 11.6, y - 16.4, 3.0)
    else:
        for s in (-1, 1):
            fwd = ph * s if p.kind == "walk" else 0.0
            fy = base - (1.4 if fwd < 0 else 0.0) + (0.4 if fwd > 0 else 0.0)
            if p.ready:
                cel(draw, Limb([(cx + s * 3.8, y - 12.0), (cx + s * 6.4, y - 7.2), (cx + s * 6.2, fy - 2.0)], [2.5, 2.3, 2.1]), WOLF, sh=(0.6, 0.0))
                _wolf_paw(draw, cx + s * 6.2, fy - 1.5, WOLF_W, r=2.7, toes=True)
            else:
                cel(draw, Limb([(cx + s * 3.8, y - 12.0), (cx + s * 3.7, fy - 2.0)], [2.5, 2.1]), WOLF, sh=(0.6, 0.0))
                _wolf_paw(draw, cx + s * 3.7, fy - 1.5, WOLF_W, r=2.7, toes=True)
    swell = 0.5 * b
    blob(draw, [Ell(cx, y - 15.4, 6.6 + swell, 4.4 + swell * 0.6),
                Poly([(cx - 5.8 - swell, y - 14.0), (cx - 3.8, y - 9.8 + swell * 0.4), (cx - 1.9, y - 12.0), (cx, y - 8.0 + swell * 0.6),
                      (cx + 1.9, y - 12.0), (cx + 3.8, y - 9.8 + swell * 0.4), (cx + 5.8 + swell, y - 14.0)])], WOLF_W, sh=(0.6, 0.8))
    if p.ready:
        _wolf_head(draw, cx, y - 24.6, 0, snarl=True, ears=1.0)
    elif p.strike:
        _wolf_head(draw, cx, y - 25.6, 0, gape=1.0, ears=0.5)
        _wolf_rake(draw, cx + 0.6, base - 6.8, 90.0 + 24.0, 11.0, 3.3)
    else:
        _wolf_head(draw, cx, base - 25.0 - 0.6 * b, 0, tilt=(0.0, -2.5, -5.0)[t], flick=1.0 if t == 2 else 0.0)


def _wolf_back(draw, p, cx, base, ph, frame):
    """Walking away: the rump and the hanging brush nearest, the mantle running from the crown down
    the back to the root of the tail, the collar across the nape. Crouched to spring, its brush held
    straight out at the camera, end on (ready); off its feet away from the camera, a forepaw raking
    out past its head and the marks beside it, its hind soles toward us (strike)."""
    b = p.breath
    t = p.t if p.idle else 0
    wag = (0.0, 1.0, 0.0, -1.0)[frame] if p.kind == "walk" else (0.0, 0.7, 1.4)[t]
    low = 2.4 if p.ready else 0.0
    hop = 2.4 if p.strike else 0.0
    y = base + low - hop

    if p.strike:
        # the blow lands beyond it: the marks out past its head, where they can be seen
        _wolf_rake(draw, cx + 18.6, base - 22.0, 90.0 + 24.0, 9.6, 2.7)
        # one forepaw raking up and out past the head (both out was a T, two arms spread)
        cel(draw, Limb([(cx + 5.0, y - 18.0), (cx + 9.4, y - 24.6), (cx + 11.8, y - 30.2)], [2.5, 2.2, 2.0]), WOLF, sh=(0.6, 0.6))
        _wolf_sole(draw, cx + 12.4, y - 31.4, 2.6)
    if not p.strike:
        for s in (-1, 1):
            lift = 1.2 if ph * s < 0 and p.kind == "walk" else 0.0
            px = cx + s * (7.2 if p.ready else 5.9)
            cel(draw, Limb([(cx + s * 5.6, y - 9.0), (cx + s * (7.6 if p.ready else 5.8), base - 4.6), (px, base - 2.0 - lift)], [2.5, 2.3, 2.1]),
                WOLF, sh=(0.6, 0.0))
            _wolf_paw(draw, px, base - 1.5 - lift, WOLF_W, r=2.6)
    body = [Ell(cx, y - 13.6 - (1.4 if p.strike else 0.0), 8.6 + (0.6 if p.ready else 0.0), 7.0 + 0.3 * b + (1.2 if p.strike else 0.0)),
            Ell(cx - 5.4, y - 10.4, 4.4, 5.2), Ell(cx + 5.4, y - 10.4, 4.4, 5.2)]
    if p.ready:
        for s in (-1, 1):
            body += [Poly([(cx + s * 5.0, y - 16.0), (cx + s * (9.8 + i * 1.4), y - 21.0 + i * 2.8), (cx + s * (8.6 + i * 1.8), y - 13.6 + i * 1.6)])
                     for i in range(3)]
    saddle = Poly([(cx - 6.6, y - 24.0), (cx + 6.6, y - 24.0), (cx + 5.6, y - 15.0), (cx + 2.6, y - 10.6), (cx - 2.6, y - 10.6),
                   (cx - 5.6, y - 15.0)])
    blob(draw, body, WOLF, sh=(1.2, 1.2), regions=_coat(body, [(saddle, WOLF_DK)], (1.2, 1.2)))
    if p.strike:
        # its hind feet kicked out behind it, soles to the camera, and the brush streaming between
        _wolf_tail(draw, (cx, y - 13.0), (cx + 4.0, y - 6.0), (cx + 8.6, y - 2.6), under=-1.0)
        for s in (-1, 1):
            _wolf_sole(draw, cx + s * 5.4, y - 3.6, 3.0)
    if p.ready:
        _wolf_head(draw, cx, y - 23.8, 0, back=True, ears=1.0)
        _wolf_tail_end_on(draw, cx, y - 12.0)
    elif p.strike:
        _wolf_head(draw, cx, y - 26.8, 0, back=True, ears=0.5)
    else:
        _wolf_head(draw, cx, base - 25.0 - 0.6 * b, 0, back=True, tilt=(0.0, 2.5, 5.0)[t], flick=1.0 if t == 2 else 0.0)
        _wolf_tail(draw, (cx, base - 13.0), (cx + wag * 1.0, base - 8.0), (cx + wag * 2.2, base - 1.4))


def draw_wolf(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    if d:
        _wolf_side(draw, p, cx, base, d, ph, frame)
    elif back:
        _wolf_back(draw, p, cx, base, ph, frame)
    else:
        _wolf_front(draw, p, cx, base, ph, frame)


# ===================================================================
# SERPENT (73) -- a coiled cobra: a wide cream-faced hood, eye marks on its back, forked tongue
# ===================================================================

SNAKE = (84, 176, 84)
SNAKE_DK = (40, 104, 62)
SNAKE_BELLY = (236, 222, 132)
SNAKE_BAND = (232, 204, 88)
SNAKE_EYE = (250, 214, 60)
SNAKE_MOUTH = (150, 40, 60)
SNAKE_TONGUE = (236, 64, 86)
SNAKE_LASH = (24, 44, 32)

from sprite_base import bez as _bez  # noqa: E402  (the kit's curve; not in this file's shared import list)


def _snake_coils(draw, cx, base, d, back, frame):
    """The pile it rides on: three loops, the widest on the ground, cream-bellied. As it moves the
    loops shift against each other; from behind, where its banded back shows, the bands slide along."""
    for i, (u, v, rx, ry) in enumerate(((0.0, -3.8, 12.0, 4.2), (-0.8, -7.8, 9.4, 3.8), (0.6, -11.2, 6.8, 3.2))):
        turn = 1.0 if i % 2 == 0 else -1.0
        x, y = cx + u - d * 1.0 + [0.0, 0.9, 0.0, -0.9][frame] * turn, base + v
        regions = []
        if back:
            off = [0.0, 1.9, 0.0, -1.9][frame] * turn + (2.8 if i % 2 else 0.0)
            for k in range(-3, 4):
                bx = x + k * 5.6 + off
                regions.append((Poly([(bx - 1.2, y - ry - 1.0), (bx + 1.2, y - ry - 1.0), (bx + 1.8, y + ry + 1.0), (bx - 0.6, y + ry + 1.0)]),
                                SNAKE_BAND))
        if not back:
            regions.append((Poly(arc_pts(x, y, rx - 1.2, ry - 0.9, 12, 168, 12)), SNAKE_BELLY))
        cel(draw, Ell(x, y, rx, ry), SNAKE, sh=(1.2, 1.0), regions=regions)


from sprite_base import comet as _comet, flare as _flare, glow as _glow, gout as _gout  # noqa: E402

# Its mark: runes of its own venom lit on its hide, a diamond on its brow and the cobra's false eyes on
# the back of its hood, which glow. And the venom it spits, an acid green brighter than its scales, on
# a rim of deep green so it holds over them.
SNAKE_RUNE = (150, 255, 96)
SNAKE_VENOM = ((150, 226, 52), (206, 248, 96), (250, 255, 210))
SNAKE_VENOM_RIM = (22, 92, 40)
SNAKE_BAR = (64, 132, 70)       # the dark bars across the cream of its hood's front


def _snake_tongue(draw, tx, ty, ang, length, spread=1.0):
    """The forked tongue out from (tx, ty) along `ang`, its fork `spread` open."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    fx, fy = tx + ca * length, ty + sa * length
    stroke(draw, [(tx, ty), (tx + ca * length * 0.55 - sa * 0.5, ty + sa * length * 0.55 + ca * 0.5), (fx, fy)], 1.0, SNAKE_TONGUE)
    for k in (-1, 1):
        b = a + k * math.radians(28.0 * spread)
        stroke(draw, [(fx, fy), (fx + math.cos(b) * 2.0, fy + math.sin(b) * 2.0)], 0.9, SNAKE_TONGUE)


def _snake_rune(draw, x, y, k=1.0, lit_=1.0):
    """The diamond rune lit on its brow."""
    _glow(draw, x, y, 2.8 * k, SNAKE_RUNE, strength=0.55 * lit_)
    cel(draw, Poly([(x, y - 1.6 * k), (x + 1.2 * k, y), (x, y + 1.6 * k), (x - 1.2 * k, y)]), SNAKE_RUNE, sh=None,
        line_color=SNAKE_DK, lw=0.5)
    Ell(x, y, 0.45 * k, 0.6 * k).draw(draw, fill=(250, 255, 230))


def _snake_spit_drops(draw, x, y, d, k=1.0):
    """A few drops flung after the spit."""
    for (u, v, r) in ((-2.6, 2.4, 0.9), (-4.4, 0.2, 0.7), (-1.4, -2.0, 0.6)):
        cel(draw, Ell(x + d * u * k, y + v * k, r, r), SNAKE_VENOM[1], sh=None, line_color=SNAKE_VENOM_RIM, lw=0.5)


def _serpent_front(draw, p, cx, base, back, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk_sway = [0.0, 1.6, 0.0, -1.6][frame] if p.kind == "walk" else 0.0
    sway = walk_sway + (0.0, 0.9, 1.8)[t]                  # the cobra's sway, standing
    flare_ = 0.8 * b + (1.4 if p.ready else (0.5 if p.strike else 0.0))
    if p.ready:
        hy = base - 33.4
    elif p.strike:
        hy = base - 27.6 if not back else base - 29.0
    else:
        hy = base - 30.0 - 0.6 * b
    hx = cx + sway * 0.7
    hk = 1.08 if (p.strike and not back) else 1.0          # thrust at the camera, its head is nearer
    spine = [(cx, base - 11.5), (cx + sway * 0.3, base - 17.0), (hx, hy + 8.0)]
    neck = Limb(spine, [4.2, 3.8, 3.6])
    rx, ry = 13.0 + flare_, 8.6 + flare_ * 0.5
    bot = 17.6 - (1.2 if p.ready else 0.0)
    hood = Poly(arc_pts(hx, hy + 2.0, rx, ry, 180, 360, 24) + _bez((hx + rx, hy + 2.0), (hx + rx - 1.0, hy + 11.5), (hx + 3.6, hy + bot))[1:]
                + _bez((hx - 3.6, hy + bot), (hx - rx + 1.0, hy + 11.5), (hx - rx, hy + 2.0))[:-1])
    head = Ell(hx, hy - 0.6, 7.6 * hk, 6.0 * hk)
    if back:
        # from behind: the head beyond the hood, and on the hood's back a rune of its venom, lit (the
        # cobra's false eyes, two rings over a curve, were a smiling face looking the wrong way)
        if p.strike:
            # the spit is beyond it, seen past the hood's shoulder, drops strung back toward it
            _flare(draw, cx + 15.6, base - 40.2, 2.6, SNAKE_VENOM, rim=SNAKE_VENOM_RIM)
            for (u, v, r) in ((12.6, -37.4, 0.8), (14.4, -35.4, 0.6), (18.4, -36.6, 0.6)):
                cel(draw, Ell(cx + u, base + v, r, r), SNAKE_VENOM[1], sh=None, line_color=SNAKE_VENOM_RIM, lw=0.5)
        cel(draw, head, SNAKE, sh=(1.0, 1.0))
        marks = [(Limb([(hx - w, y - w * 0.42), (hx, y), (hx + w, y - w * 0.42)], [1.25, 1.25, 1.25]), SNAKE_BAND)
                 for (y, w) in ((hy + 10.4, 7.4), (hy + 14.2, 4.6))]
        blob(draw, [neck, hood], SNAKE, sh=(1.2, 1.0), regions=marks)
        rx_, ry_ = 3.4, 4.4
        ry0 = hy + 2.4
        _glow(draw, hx, ry0, 6.4, SNAKE_RUNE, strength=0.45 + 0.25 * b + (0.3 if p.acting else 0.0))
        diamond = [(hx, ry0 - ry_), (hx + rx_, ry0), (hx, ry0 + ry_), (hx - rx_, ry0), (hx, ry0 - ry_)]
        stroke(draw, diamond, 2.2, SNAKE_DK)
        stroke(draw, diamond, 1.1, SNAKE_RUNE)
        cel(draw, Poly([(hx, ry0 - 1.5), (hx + 1.1, ry0), (hx, ry0 + 1.5), (hx - 1.1, ry0)]), SNAKE_RUNE, sh=None, line_color=SNAKE_DK, lw=0.5)
        return
    bars = [(Limb([(hx - w, y), (hx, y + 0.9), (hx + w, y)], [0.8, 0.8, 0.8]), SNAKE_BAR) for (y, w) in ((hy + 9.6, 6.0), (hy + 12.6, 4.2))]
    blob(draw, [neck, hood], SNAKE, sh=(1.2, 1.0),
         regions=[(Limb(spine, [2.5, 2.3, 2.3]), SNAKE_BELLY), (hood.scaled(0.78, hx, hy + 5.0), SNAKE_BELLY)] + bars)
    cel(draw, head, SNAKE, sh=(1.0, 1.0), hi=(0.6, 0.6))
    _snake_rune(draw, hx, hy - 4.4 * hk, 1.1, 1.0 + 0.4 * b)
    _eyes(draw, hx - 3.5 * hk, hx + 3.5 * hk, hy - 1.6, 0, SNAKE_EYE, skin=SNAKE, w=4.0, h=4.6 - (0.4 if p.acting else 0.0), lash=SNAKE_LASH)
    for s in (-1, 1):
        Ell(hx + s * 1.1, hy + 1.9, 0.5, 0.4).draw(draw, fill=SNAKE_DK)
    gape = 1.9 if p.strike else (1.4 if p.ready else 1.0)
    mw = 4.2 * hk
    cel(draw, Poly([(hx - mw, hy + 2.8), (hx + mw, hy + 2.8)] + arc_pts(hx, hy + 2.8, mw, 3.0 * gape, 0, 180, 10)[1:-1]), SNAKE_MOUTH,
        sh=None, line_color=SNAKE_DK, lw=0.5)
    for s in (-1, 1):
        fy = hy + 2.9 + 2.7 * min(gape, 1.4)
        Poly([(hx + s * 2.5 - 0.9, hy + 2.9), (hx + s * 2.5 + 0.9, hy + 2.9), (hx + s * 2.4, fy)]).draw(draw, fill=TOOTH)
        if p.ready:
            # venom beading on the fangs
            cel(draw, Ell(hx + s * 2.4, fy + 1.0, 0.8, 1.0), SNAKE_VENOM[1], sh=None, line_color=SNAKE_VENOM_RIM, lw=0.5)
    if p.strike:
        # spat at the camera: the venom seen end on, off to the side of the hood, and drops after it
        _flare(draw, cx + 11.8, base - 15.6, 3.4, SNAKE_VENOM, rim=SNAKE_VENOM_RIM)
        for (u, v, r) in ((7.4, -21.0, 0.9), (15.6, -20.4, 0.8), (14.6, -10.6, 0.7)):
            cel(draw, Ell(cx + u, base + v, r, r), SNAKE_VENOM[1], sh=None, line_color=SNAKE_VENOM_RIM, lw=0.5)
    elif not p.ready:
        tongue = (frame % 2 == 0) if p.kind == "walk" else (t != 1)
        if tongue:
            ln = 4.8 if t == 2 else 3.6
            _snake_tongue(draw, hx, hy + 4.6, 90.0 - sway * 3.0, ln, spread=1.3 if t == 2 else 1.0)


def _serpent_side(draw, p, cx, base, d, frame):
    b = p.breath
    t = p.t if p.idle else 0
    sway = [0.0, 1.6, 0.0, -1.6][frame] if p.kind == "walk" else (0.0, 0.7, 1.4)[t]
    flare_ = 0.8 * b + (1.6 if p.ready else 0.0)
    if p.ready:
        hx, hy = cx - d * 0.8, base - 35.0
        spine = [(cx - d * 1.0, base - 10.5), (cx - d * 3.8, base - 17.4), (cx - d * 3.8, base - 25.6), (hx - d * 2.0, hy + 2.6)]
    elif p.strike:
        hx, hy = cx + d * 6.2, base - 27.6
        spine = [(cx - d * 1.0, base - 10.5), (cx - d * 2.2, base - 16.4), (cx + d * 1.0, base - 22.4), (hx - d * 2.0, hy + 2.6)]
    else:
        hx, hy = cx + d * (3.4 + sway * 0.8), base - 31.0 - 0.6 * b
        spine = [(cx - d * 1.0, base - 10.5), (cx - d * 2.6, base - 17.0), (cx - d * 1.4 + d * sway * 0.3, base - 23.5), (hx - d * 2.0, hy + 2.6)]
    # the hood seen edge on: a flange standing behind the neck, wider as it spreads
    fw = 10.2 + flare_
    flange = Poly(_bez((hx - d * 1.0, hy - 5.6), (hx - d * (fw + 1.8), hy - 3.6), (hx - d * fw, hy + 5.6))
                  + _bez((hx - d * fw, hy + 5.6), (hx - d * (fw - 1.0), hy + 12.6), (spine[1][0] - d * 0.2, spine[1][1] + 2.6))[1:]
                  + [(spine[1][0] + d * 1.6, spine[1][1] + 1.0), (hx + d * 1.0, hy + 2.0)])
    cel(draw, flange, SNAKE, sh=(0.8, 0.8), regions=[(flange.scaled(0.7, hx - d * 4.6, hy + 4.6), SNAKE_BELLY),
                                                     (Limb([(hx - d * (fw - 2.4), hy + 3.2), (hx - d * (fw - 3.4), hy + 8.0)], [0.7, 0.7]), SNAKE_BAR)])
    cel(draw, Limb(spine, [4.2, 3.8, 3.5, 3.4]), SNAKE, sh=(0.8, 0.6),
        regions=[(Limb([(x + d * 3.0, y) for (x, y) in spine], [4.2, 3.8, 3.5, 3.4]), SNAKE_BELLY)])
    gape = 1.0 if p.strike else (0.6 if p.ready else 0.0)
    if gape:
        # the jaw dropped from its hinge, the mouth open behind the fangs
        ang = math.radians(28.0 * gape)
        ca, sa = math.cos(ang), math.sin(ang)

        def J(u, v):
            du, dv = u - 1.0, v - 3.0
            return (hx + d * (1.0 + du * ca - dv * sa), hy + 3.0 + du * sa + dv * ca)
        jt = J(9.4, 3.6)
        Poly([(hx + d * 0.6, hy + 1.8), (hx + d * 9.8, hy + 2.6), (jt[0] + d * 0.3, jt[1] - 0.5), J(2.0, 5.4)]).draw(draw, fill=SNAKE_MOUTH)
        cel(draw, Limb([J(1.4, 4.4), J(5.4, 4.6), J(9.2, 3.9)], [1.9, 1.6, 1.0]), SNAKE_BELLY, sh=(0.0, 0.4), line_color=SNAKE_DK, lw=0.7)
        Poly([J(7.6, 3.6), J(8.6, 3.5), J(8.2, 2.0)]).draw(draw, fill=TOOTH)
        head = [Ell(hx, hy, 6.6, 5.4), Ell(hx + d * 5.0, hy + 0.6, 4.6, 2.7)]
        belly = Ell(hx + d * 4.2, hy + 3.9, 7.0, 1.6)
    else:
        head = [Ell(hx, hy, 6.6, 5.4), Ell(hx + d * 5.0, hy + 1.4, 4.6, 3.3)]
        belly = Ell(hx + d * 4.2, hy + 4.6, 7.0, 2.3)
    blob(draw, head, SNAKE, sh=(1.0, 1.0), regions=[(belly, SNAKE_BELLY)])
    if not gape:
        stroke(draw, [(hx + d * 9.2, hy + 2.3), (hx + d * 5.0, hy + 3.0), (hx + d * 0.8, hy + 2.4)], 0.7, SNAKE_DK)
    Ell(hx + d * 8.2, hy - 0.2 - (0.4 if gape else 0.0), 0.5, 0.4).draw(draw, fill=SNAKE_DK)
    fy = hy + (5.6 if gape else 5.6)
    cel(draw, Poly([(hx + d * 5.2, hy + 2.5 - (0.5 if gape else 0.0)), (hx + d * 7.2, hy + 2.2 - (0.5 if gape else 0.0)),
                    (hx + d * 6.3, fy - (0.4 if gape else 0.0))]), TOOTH, sh=None, lw=0.35)
    if p.ready:
        cel(draw, Ell(hx + d * 6.3, fy + 0.6, 0.8, 1.0), SNAKE_VENOM[1], sh=None, line_color=SNAKE_VENOM_RIM, lw=0.5)
    _snake_rune(draw, hx + d * 1.6, hy - 4.4, 0.75, 1.0 + 0.4 * b)
    ms_eye(draw, hx + d * 2.6, hy - 1.2, 3.8, 4.4 - (0.4 if p.acting else 0.0), SNAKE_EYE, (float(d), 0.0), "sharp", skin=SNAKE, side=-d,
           lash=SNAKE_LASH)
    if p.strike:
        # the venom thrown along its aim from the open jaws, drops flung after it
        mx, my = hx + d * 10.4, hy + 3.4
        _gout(draw, mx, my, (0.0 if d > 0 else 180.0) + d * 10.0, 7.6, 2.8, SNAKE_VENOM, rim=SNAKE_VENOM_RIM)
        _snake_spit_drops(draw, mx + d * 1.0, my + 1.2, d)
    elif not p.ready:
        tongue = (frame % 2 == 0) if p.kind == "walk" else (t != 1)
        if tongue:
            ln = 4.6 if t == 2 else 3.6
            _snake_tongue(draw, hx + d * 9.4, hy + 2.2, (0.0 if d > 0 else 180.0) + d * (12.0 - 10.0 * (t == 2)), ln,
                          spread=1.3 if t == 2 else 1.0)


def draw_serpent(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    t = p.t if p.idle else 0
    curl = [0.0, 1.6, 0.0, -1.6][frame] if p.kind == "walk" else (0.0, 1.0, 2.0)[t] + (1.6 if p.acting else 0.0)
    # the tail tip curling out from behind the pile
    tip, k = (cx + 10.0, 1.0) if not d else (cx - d * 10.6, -d)
    cel(draw, Limb([(tip - k * 3.4, base - 2.8), (tip, base - 3.8), (tip + k * 2.6, base - 7.0 + curl)], [2.1, 1.5, 0.45]), SNAKE, sh=(0.4, 0.4))
    _snake_coils(draw, cx, base, d, back, frame)
    if d:
        _serpent_side(draw, p, cx, base, d, frame)
    else:
        _serpent_front(draw, p, cx, base, back, frame)


# ===================================================================
# SPIDER (74) -- a round violet body, a red hourglass, big eyes, eight banded legs
# ===================================================================

SPI = (84, 64, 104)
SPI_DK = (60, 44, 80)
SPI_LT = (150, 122, 170)
SPI_RED = (226, 44, 60)
SPI_EYE = (255, 90, 90)
SPI_SILK = (246, 246, 240)      # the web it throws, as the game flies it: white thread...
SPI_SILK_INK = (52, 40, 70)     # ...inked under in its own violet, so it holds on snow
SPI_GLOW = (255, 70, 90)        # its mark: the hourglass lit from inside, a rune on its hide

# Four legs a side as nested arches, front (nearest the body's middle) to rear: hip, raised knee,
# foot, each further out than the last so no two cross. Before, they rose to one knee height and
# fell side by side, and in game eight legs were one hatched curtain; then the shins still fell
# straight down side by side, a comb: each now splays out from its knee to its foot.
_SPI_FAN = (((4.6, -8.0), (9.6, -15.4), (11.4, 0.0)), ((6.0, -10.5), (13.4, -20.6), (16.6, -1.4)),
            ((6.0, -13.0), (17.4, -24.0), (20.8, -3.8)), ((5.0, -15.5), (20.4, -22.0), (23.8, -7.2)))
# In profile: two reaching ahead of the head, two trailing behind the abdomen
_SPI_SIDE = (((5.0, -10.0), (17.6, -19.0), (21.4, -0.6)), ((4.0, -10.5), (12.8, -22.5), (16.2, 0.2)),
             ((0.0, -11.0), (-15.4, -24.0), (-18.8, 0.2)), ((-1.0, -10.5), (-19.8, -20.0), (-22.4, -0.6)))


def _spi_leg(draw, hip, knee, foot, col, w=1.35):
    """One leg as one mass: a thigh up to the knee, a shin down to a pointed foot, and a pale band
    at the knee, which is what lets each leg be told from the next."""
    mid = ((knee[0] + foot[0]) / 2.0, (knee[1] + foot[1]) / 2.0)
    parts = [Limb([hip, knee], [w, w * 0.95]), Limb([knee, mid, foot], [w * 0.95, w * 0.8, 0.5], cap0=True)]
    blob(draw, parts, col, sh=None, lw=0.5, regions=[(Ell(knee[0], knee[1], w * 1.6, w * 1.6), SPI_LT)])


def _spi_mark(draw, x, y, k=1.0, lit_=0.0):
    """The red hourglass, lit from inside: a soft red light under it, brighter as it breathes in
    and as it fights."""
    _glow(draw, x, y, 6.4 * k, SPI_GLOW, strength=0.35 + 0.5 * lit_)
    cel(draw, Poly([(x - 2.8 * k, y - 4.0 * k), (x + 2.8 * k, y - 4.0 * k), (x + 0.6 * k, y), (x + 2.8 * k, y + 4.0 * k),
                    (x - 2.8 * k, y + 4.0 * k), (x - 0.6 * k, y)]), SPI_RED, sh=None, lw=0.6)
    Poly([(x - 1.6 * k, y - 3.2 * k), (x + 1.6 * k, y - 3.2 * k), (x + 0.3 * k, y - 0.8 * k), (x - 0.3 * k, y - 0.8 * k)]).draw(
        draw, fill=lit(SPI_RED, 1.0 + lit_))


def _spi_web(draw, x, y, r, squash=1.0, turn=0.0):
    """The shot as the game flies it: a round web, spokes and two rings, every thread inked under
    its silk."""
    spokes = 8
    rings = []
    for rr in (r, r * 0.55):
        rings.append([(x + rr * math.cos(math.radians(turn + i * 360.0 / spokes)),
                       y + rr * squash * math.sin(math.radians(turn + i * 360.0 / spokes))) for i in range(spokes + 1)])
    for w, col in ((1.9, SPI_SILK_INK), (0.85, SPI_SILK)):
        for i in range(spokes):
            stroke(draw, [(x, y), rings[0][i]], w * 0.9, col)
        for ring in rings:
            stroke(draw, ring, w, col)
    Ell(x, y, 1.1, 1.1 * squash).draw(draw, fill=SPI_SILK)


def _spi_streaks(draw, x, y, ang, r):
    """Strokes of speed trailing the web back along `ang` (the way it came), a gap between them and
    it: a line from the fangs to the web was a lollipop on its stick."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    for k, ln in ((-1.6, 3.0), (0.2, 4.2), (1.8, 2.6)):
        p0 = (x + ca * (r + 1.4) - sa * k, y + sa * (r + 1.4) + ca * k)
        p1 = (p0[0] + ca * ln, p0[1] + sa * ln)
        stroke(draw, [p0, p1], 1.5, SPI_SILK_INK)
        stroke(draw, [p0, p1], 0.6, SPI_SILK)


def _spi_fangs(draw, hx, hy, spread, d=0, far=False):
    """The fangs under its face: dark chelicerae, a pale hooked fang under each, spread wider as it
    means it; in profile the near one alone, hooked forward."""
    if d:
        cel(draw, Ell(hx + d * 4.4, hy + 4.2, 1.9, 1.9), SPI_DK, sh=None, lw=0.5)
        cel(draw, Poly([(hx + d * 3.6, hy + 5.0), (hx + d * 5.4, hy + 5.0), (hx + d * (4.9 + spread), hy + 7.8 - spread * 0.3)]), TOOTH, sh=None,
            lw=0.5)
        return
    for s in (-1, 1):
        fx = hx + s * (2.1 + spread * 0.8)
        cel(draw, Ell(fx, hy + 4.6, 1.9, 2.0), SPI_DK, sh=None, lw=0.5)
        cel(draw, Poly([(fx - 0.9, hy + 5.4), (fx + 0.9, hy + 5.4), (fx - s * (0.6 - spread * 0.7), hy + 8.2)]), TOOTH, sh=None, lw=0.5)


def _spi_palps(draw, hx, hy, twitch, d=0, up=0.0):
    """The pedipalps, the short feelers either side of its fangs, which never keep still."""
    for s in ((-1, 1) if not d else (d,)):
        x0 = hx + (s * 4.4 if not d else d * 3.4)
        tip = (x0 + (s * 1.6 if not d else d * 3.2), hy + 6.4 - twitch * (1.0 if s > 0 else 0.4) - up)
        knee = (x0 + (s * 1.8 if not d else d * 2.0), hy + 3.4 - up * 0.6)
        cel(draw, Limb([(x0, hy + 2.6), knee, tip], [0.9, 0.85, 0.75]), SPI_DK, sh=None, lw=0.5)


def draw_spider(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    ground = oy + 54.0      # the feet stay on the ground while the body bobs
    b = p.breath
    t = p.t if p.idle else 0
    # the body rides up on its legs as it breathes; rears for "ready"; lunges low for "strike"
    rise = 0.5 * b + (4.6 if p.ready else (-0.6 if p.strike else 0.0))
    bob = base - ground - rise
    twitch = (0.0, 1.0, 0.3)[t] if p.idle else (1.0 if p.walking and frame == 1 else 0.0)
    glowing = b + (1.0 if p.acting else 0.0)

    def stepping(i, k):
        # the walk: two sets of four legs, one in the air on each stride
        return (frame == 1 and (i + k) % 2 == 0) or (frame == 3 and (i + k) % 2 == 1)

    head_col = lit(SPI, 0.5)
    lash = (44, 24, 60)

    if d:
        lunge = 2.4 if p.strike else (-1.4 if p.ready else 0.0)
        ax, ay = cx - d * 6.6 + d * lunge * 0.5, base - 12.0 - (0.0 if p.ready else rise * 0.4) - 0.3 * b
        hx, hy = cx + d * 5.8 + d * lunge, base - 8.6 - rise
        for near in (0, 1):
            for i in (0, 3, 1, 2):
                hip, knee, foot = _SPI_SIDE[i]
                sg = 1.0 if knee[0] > 0 else -1.0
                kx, ky, fx, fy = knee[0], knee[1], foot[0], foot[1]
                if not near:
                    # the far side's legs: inside the near ones, higher up the screen, darker
                    kx, ky, fx, fy = kx - sg * 2.6, ky + 1.8, fx - sg * 3.0, fy - 2.6
                if p.ready and i < 2:
                    # reared: the front legs up in the air in two arches over its head, feet hooked
                    # down (straight up they were a rabbit's ears)
                    kx, ky = (12.0, -26.4) if i == 0 else (6.4, -29.0)
                    fx, fy = (19.6, -18.6) if i == 0 else (13.8, -23.0)
                    if not near:
                        kx, ky, fx, fy = kx - 1.8, ky + 1.4, fx - 2.0, fy + 1.0
                elif p.strike and i < 2:
                    # thrown out ahead, under the web
                    kx, ky = (17.2, -15.6) if i == 0 else (13.6, -19.0)
                    fx, fy = (22.6, -6.0) if i == 0 else (19.0, -2.4)
                    if not near:
                        kx, ky, fx, fy = kx - 2.6, ky + 1.6, fx - 2.8, fy - 1.6
                elif stepping(i, near) and p.kind == "walk":
                    kx, ky, fx, fy = kx + 0.9, ky - 1.4, fx + 1.8, fy - 2.4
                elif p.walking and frame % 2:
                    fx -= 1.0
                hipx = hip[0] + lunge * (1.0 if hip[0] > 0 else 0.5)
                _spi_leg(draw, (cx + d * hipx, ground + hip[1] + bob), (cx + d * kx, ground + ky - (rise * 0.5 if not p.ready else 0.0)),
                         (cx + d * fx, ground + fy), SPI_DK if near else shade(SPI_DK, 0.9), 1.35 if near else 1.05)
        abd = Ell(ax, ay, 9.2 + 0.3 * b, 8.4 + 0.3 * b)
        cel(draw, abd, SPI, sh=(1.4, 1.2), hi=(0.9, 0.9))
        _spi_mark(draw, ax - d * 1.0, ay - 0.4, 0.85, glowing)
        cel(draw, Ell(hx, hy, 6.6, 6.4), head_col, sh=(1.0, 1.0))
        _spi_palps(draw, hx, hy, twitch, d, up=3.0 if p.ready else 0.0)
        _spi_fangs(draw, hx, hy, 1.2 if p.acting else 0.0, d)
        _eyes(draw, hx + d * 1.2, hx + d * 4.7, hy - 0.8, d, SPI_EYE, mood="sharp" if p.acting else "bright", skin=head_col, w=4.4, h=5.2,
              lash=lash)
        for (u, v, r) in ((5.6, -4.3, 0.95), (2.6, -5.0, 1.05)):
            Ell(hx + d * u, hy + v, r, r).draw(draw, fill=SPI_RED)
            Ell(hx + d * u - 0.3, hy + v - 0.3, 0.35, 0.35).draw(draw, fill=(255, 220, 220))
        if p.strike:
            wx, wy = cx + d * 20.4, base - 14.0
            _spi_streaks(draw, wx, wy, 180.0 if d > 0 else 0.0, 4.4)
            _spi_web(draw, wx, wy, 4.4, 1.0, turn=10.0)
        return

    if back:
        # walking away: the legs, the back of the head beyond, the abdomen and its hourglass nearest
        lift = 4.2 if p.ready else 0.0
        for i in (3, 2, 1, 0):
            hip, knee, foot = _SPI_FAN[i]
            for s in (-1, 1):
                kx, ky, fx, fy = knee[0], knee[1], foot[0], foot[1]
                if p.kind == "walk" and stepping(i, s > 0):
                    kx, ky, fx, fy = kx + 0.5, ky - 1.5, fx + 0.8, fy - 2.6
                if i == 0 and p.ready:
                    kx, ky, fx, fy = 10.6, -30.6, 15.4, -35.4    # the front legs up beyond its head
                elif i == 0 and p.strike:
                    kx, ky, fx, fy = 7.6, -30.0, 9.6, -36.6      # reaching on ahead of it
                _spi_leg(draw, (cx + s * hip[0], ground + hip[1] + bob - 4.0), (cx + s * kx, ground + ky - (rise * 0.5 if i else 0.0)),
                         (cx + s * fx, ground + fy), SPI_DK if i < 2 else shade(SPI_DK, 0.7))
        if p.strike:
            # the web flung away beyond it, past its shoulder
            _spi_streaks(draw, cx + 15.2, base - 35.0, 140.0, 3.6)
            _spi_web(draw, cx + 15.2, base - 35.0, 3.6, 0.8, turn=12.0)
        cel(draw, Ell(cx, base - 21.5 - lift - rise * 0.5, 6.6, 5.2), head_col, sh=(0.8, 0.8))
        cel(draw, Ell(cx, base - 2.8 - rise * 0.3, 1.8, 1.5), SPI_DK, sh=None)
        cel(draw, Ell(cx, base - 12.0 - rise * 0.3, 10.8 + 0.3 * b, 9.6 + 0.3 * b), SPI, sh=(1.4, 1.2), hi=(0.9, 0.9))
        _spi_mark(draw, cx, base - 12.4 - rise * 0.3, 1.0, glowing)
        return

    # head-on: the abdomen rides behind and above, its mark showing over the head
    hk = 1.06 if p.strike else 1.0
    hx, hy = cx, base - 8.4 - rise + (0.6 if p.strike else 0.0)
    for i in (3, 2, 1, 0):
        hip, knee, foot = _SPI_FAN[i]
        for s in (-1, 1):
            kx, ky, fx, fy = knee[0], knee[1], foot[0], foot[1]
            if p.kind == "walk" and stepping(i, s > 0):
                kx, ky, fx, fy = kx + 0.5, ky - 1.5, fx + 0.8, fy - 2.6
            if i == 0 and p.ready:
                # reared: the front pair raised either side of its head, the threat a spider makes
                kx, ky, fx, fy = 12.6, -26.4, 13.4, -34.8
            elif i == 0 and p.strike:
                kx, ky, fx, fy = 13.0, -12.6, 15.8, 0.0           # thrown out wide at us
            _spi_leg(draw, (cx + s * hip[0], ground + hip[1] + bob), (cx + s * kx, ground + ky - (rise * 0.5 if i else 0.0)),
                     (cx + s * fx, ground + fy), SPI_DK if i < 2 else shade(SPI_DK, 0.7))
    ay = base - 17.5 - rise * 0.6 - 0.3 * b
    cel(draw, Ell(cx, ay, 10.4 + 0.3 * b, 9.2 + 0.3 * b), SPI, sh=(1.4, 1.2), hi=(0.9, 0.9))
    _spi_mark(draw, cx, ay - 4.5, 0.72, glowing)
    cel(draw, Ell(hx, hy, 8.4 * hk, 6.8 * hk), head_col, sh=(1.0, 1.0))
    _spi_palps(draw, hx, hy, twitch, up=2.4 if p.ready else 0.0)
    _spi_fangs(draw, hx, hy, 1.0 if p.acting else 0.0)
    _eyes(draw, hx - 3.3 * hk, hx + 3.3 * hk, hy - 0.8, 0, SPI_EYE, mood="sharp" if p.acting else "bright", skin=head_col, w=4.8, h=5.4, lash=lash)
    for (u, v, r) in ((6.5, -2.4, 1.15), (4.9, -5.2, 0.95)):
        for s in (-1, 1):
            Ell(hx + s * u * hk, hy + v, r, r).draw(draw, fill=SPI_RED)
            Ell(hx + s * u * hk - 0.3, hy + v - 0.3, 0.35, 0.35).draw(draw, fill=(255, 220, 220))
    if p.strike:
        # the web thrown at the camera, seen face on, off to one side and low, its line back to the fangs
        _spi_web(draw, cx + 10.4, base - 5.0, 5.2, 0.92, turn=8.0)


# ===================================================================
# BEAR (75) -- a brown brawler on its hind legs, claws out
# ===================================================================

from sprite_base import puff as _puff  # noqa: E402

# A grizzly, a druid's form: a hump of grizzled fur over the shoulders, the limbs a shade darker than
# the barrel, a pale muzzle and belly, and its one mark, war paint in woad blue (a clan's three claw
# strokes on its brow, stripes round its upper arms), which is also the one thing on it not brown.
BEAR = (144, 94, 56)
BEAR_DK = (100, 64, 46)         # the limbs, and the hump's shade
BEAR_LT = (222, 186, 136)
BEAR_TIP = (190, 146, 102)      # the grizzled tips of the hump's fur
BEAR_NOSE = (52, 40, 40)
BEAR_WOAD = (66, 132, 226)
BEAR_GUM = (142, 40, 54)
BEAR_RAKE = (242, 158, 76)      # the swipe as the game flies it for the Bear (0xF29E4C)...
BEAR_RAKE_RIM = (124, 52, 24)   # ...on a rim of burnt umber
BEAR_DUST = (214, 192, 156)


def _bear_claws(draw, px, py, pts, col=TOOTH):
    """Three claws rooted behind a paw at (px, py): each of `pts` is (root offset, tip offset).
    Drawn before the paw, so they come out of it instead of floating over it."""
    for (rx, ry), (tx, ty) in pts:
        nx, ny = -(ty - ry), tx - rx
        ln = math.hypot(nx, ny) or 1.0
        nx, ny = nx / ln * 1.05, ny / ln * 1.05
        # no ink line: a claw this thin would be all line, and it is the ivory that has to show
        Poly([(px + rx + nx, py + ry + ny), (px + rx - nx, py + ry - ny), (px + tx, py + ty)]).draw(draw, fill=col)


def _bear_paw(draw, px, py, ang, near=True, pad=True, k=1.0):
    """A paw with its claws out along `ang` (degrees), three ivory hooks fanned from its far edge,
    its pad toward the camera when `pad`."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    claws = []
    for j in (-1, 0, 1):
        b = a + math.radians(j * 24.0)
        claws.append(((ca * 2.0 * k + (-sa) * j * 1.5 * k, sa * 2.0 * k + ca * j * 1.5 * k), (math.cos(b) * 5.6 * k, math.sin(b) * 5.6 * k)))
    _bear_claws(draw, px, py, claws, TOOTH if near else shade(TOOTH, 1.0))
    col = BEAR_DK if near else shade(BEAR_DK, 0.6)
    cel(draw, Ell(px, py, 3.3 * k, 3.1 * k), col, sh=(0.6, 0.6))
    if pad and near:
        cel(draw, Ell(px - ca * 0.4, py - sa * 0.4, 1.7 * k, 1.5 * k), BEAR_LT, sh=None, line=False)


def _bear_arm(draw, sh, el, paw, near=True, woad=False):
    """An arm from the shoulder to the paw, the forearm a shade darker (stripes of woad round the
    upper arm were blue cuffs at its wrist: the woad is on the hump)."""
    col = BEAR if near else shade(BEAR, 0.6)
    fore = BEAR_DK if near else shade(BEAR_DK, 0.6)
    upper = Limb([sh, el], [3.6, 3.3])
    regions = []
    if woad and near:
        for t in (0.42, 0.66):
            x, y = sh[0] + (el[0] - sh[0]) * t, sh[1] + (el[1] - sh[1]) * t
            ln = math.hypot(el[0] - sh[0], el[1] - sh[1]) or 1.0
            nx, ny = -(el[1] - sh[1]) / ln, (el[0] - sh[0]) / ln
            regions.append((Limb([(x - nx * 4.0, y - ny * 4.0), (x + nx * 4.0, y + ny * 4.0)], [0.75, 0.75]), BEAR_WOAD))
    blob(draw, [upper, Limb([el, paw], [3.2, 2.9])], col, sh=(0.8, 0.6),
         regions=regions + [(Limb([((sh[0] + el[0] * 3) / 4.0, (sh[1] + el[1] * 3) / 4.0), el, paw], [3.6, 3.4, 3.2]), fore)])


def _bear_woad_brow(draw, x, y, k=1.0):
    """Three short strokes of woad on its brow, slanted as claw marks are: its clan's."""
    for j in (-1, 0, 1):
        stroke(draw, [(x + j * 1.7 * k + 0.7 * k, y - 1.6 * k), (x + j * 1.7 * k - 0.5 * k, y + 1.4 * k)], 1.0 * k, BEAR_WOAD)


def _bear_mouth(draw, mx, my, open_=0.0, d=0):
    """Shut with a fang showing either side, or open in a roar: the gum, a fang top and bottom
    either side, the tongue."""
    if not open_:
        if d:
            stroke(draw, [(mx - d * 2.6, my), (mx + d * 0.4, my + 0.2)], 0.6, BEAR_NOSE)
            Poly([(mx - d * 1.0 - 0.45, my + 0.2), (mx - d * 1.0 + 0.45, my + 0.2), (mx - d * 1.0, my + 1.5)]).draw(draw, fill=TOOTH)
            return
        stroke(draw, [(mx - 2.4, my - 0.6), (mx, my + 0.2), (mx + 2.4, my - 0.6)], 0.6, BEAR_NOSE)
        for s in (-1, 1):
            Poly([(mx + s * 1.6 - 0.45, my - 0.2), (mx + s * 1.6 + 0.45, my - 0.2), (mx + s * 1.6, my + 1.2)]).draw(draw, fill=TOOTH)
        return
    if d:
        cel(draw, Poly([(mx - d * 3.4, my - 0.6), (mx + d * 1.2, my - 1.0), (mx + d * 1.6, my + 3.0 * open_), (mx - d * 2.6, my + 1.8 * open_)]),
            BEAR_GUM, sh=None, line_color=shade(BEAR_GUM, 1.4), lw=0.6)
        Poly([(mx + d * 0.2, my - 0.8), (mx + d * 1.1, my - 0.9), (mx + d * 0.8, my + 1.0)]).draw(draw, fill=TOOTH)
        Poly([(mx + d * 0.4, my + 2.9 * open_), (mx + d * 1.3, my + 3.0 * open_), (mx + d * 0.9, my + 1.4 * open_)]).draw(draw, fill=TOOTH)
        return
    cel(draw, Ell(mx, my + 1.6 * open_, 3.2, 2.4 * open_ + 0.4), BEAR_GUM, sh=None, line_color=shade(BEAR_GUM, 1.4), lw=0.6)
    cel(draw, Ell(mx, my + 2.9 * open_, 2.0, 0.9), (226, 110, 120), sh=None, line=False)
    for s in (-1, 1):
        Poly([(mx + s * 1.8 - 0.5, my - 0.5), (mx + s * 1.8 + 0.5, my - 0.5), (mx + s * 1.9, my + 1.2)]).draw(draw, fill=TOOTH)
        Poly([(mx + s * 1.6 - 0.45, my + 3.9 * open_), (mx + s * 1.6 + 0.45, my + 3.9 * open_), (mx + s * 1.5, my + 2.6 * open_)]).draw(draw, fill=TOOTH)


def _bear_head(draw, hx, hy, d, back=False, roar=0.0, flick=0.0, sniff=0.0):
    """The head: round, small round ears, a pale muzzle; `roar` opens the jaws, `flick` turns an ear,
    `sniff` lifts the nose."""
    for s in ((-1, 1) if not d else (-d, d)):
        near = not d or s == -d
        if d:
            ex, ey = hx - d * 1.6 + s * 3.2, hy - 7.6
        else:
            ex, ey = hx + s * 7.6 + (s * flick * 0.8 if s > 0 else 0.0), hy - 7.4 - (flick * 0.6 if s > 0 else 0.0)
        cel(draw, Ell(ex, ey, 3.3, 3.1 if not (s > 0 and flick) else 2.6), BEAR if near else shade(BEAR, 0.6), sh=(0.5, 0.5))
        if not back:
            Ell(ex, ey + 0.2, 1.6, 1.5).draw(draw, fill=BEAR_DK if near else shade(BEAR_DK, 0.6))
    if back:
        skull = [Ell(hx, hy, 10.6, 9.4)]
        blob(draw, skull, BEAR, sh=(1.2, 1.0), regions=[(Ell(hx, hy + 6.4, 9.6, 4.6), BEAR_TIP)])
        return
    if d:
        sk = [Ell(hx, hy, 9.2, 8.8), Ell(hx + d * 7.4, hy + 2.8 - sniff, 4.8, 3.7 if not roar else 3.0)]
        blob(draw, sk, BEAR, sh=(1.2, 1.0), regions=[(Ell(hx + d * 8.0, hy + 4.0 - sniff, 5.6, 3.4), BEAR_LT)])
        cel(draw, Ell(hx + d * 11.6, hy + 1.6 - sniff * 1.3, 1.9, 1.5), BEAR_NOSE, sh=None, line=False)
        _bear_mouth(draw, hx + d * 9.2, hy + 5.0 - sniff, roar, d)
        # a small dark eye under a heavy brow (the roster's tall eye was a pair of goggles on a bear)
        ms_eye(draw, hx + d * 3.0, hy - 1.6, 3.2, 3.8, (70, 44, 30), (float(d), 0.0), "sharp", skin=BEAR, side=-d, lash=(40, 26, 26))
        stroke(draw, [(hx + d * 0.6, hy - 4.6), (hx + d * 3.4, hy - 4.2 + (0.8 if roar else 0.0)), (hx + d * 5.6, hy - 2.8 + (0.6 if roar else 0.0))],
               1.0, BEAR_DK)
        _bear_woad_brow(draw, hx - d * 1.4, hy - 5.6, 0.8)
        return
    blob(draw, [Ell(hx, hy, 10.6, 9.4)], BEAR, sh=(1.2, 1.0))
    cel(draw, Ell(hx, hy + 3.8 - sniff * 0.5, 5.6, 4.2 + 0.6 * roar), BEAR_LT, sh=(0.6, 0.6))
    cel(draw, Ell(hx, hy + 1.6 - sniff, 2.5, 1.7), BEAR_NOSE, sh=None, line=False)
    Ell(hx - 0.8, hy + 1.0 - sniff, 0.7, 0.45).draw(draw, fill=(130, 110, 110))
    _bear_mouth(draw, hx, hy + 4.4, roar)
    _eyes(draw, hx - 4.6, hx + 4.6, hy - 1.8, 0, (70, 44, 30), skin=BEAR, w=3.4, h=4.0, lash=(40, 26, 26))
    for s in (-1, 1):
        stroke(draw, [(hx + s * 1.8, hy - 3.6 + (0.6 if roar else 0.0)), (hx + s * 4.6, hy - 4.8), (hx + s * 7.0, hy - 4.2)], 1.0, BEAR_DK)
    _bear_woad_brow(draw, hx, hy - 6.6)


def _bear_front(draw, p, cx, base, back, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    rise = 0.8 * b + (1.8 if p.ready else (-0.8 if p.strike else 0.0))
    sway = (0.0, 0.5, 1.0)[t]
    pump = [0.0, 1.0, 0.0, 1.0][frame] if p.kind == "walk" else 0.0
    T = 1 if not back else -1                      # the arm it swipes with (its right, on the screen's left head-on)
    T = -T
    sh_y = base - 21.6 - rise

    # legs: short and thick, dark, on broad feet
    for s in (-1, 1):
        fwd = ph * s if p.kind == "walk" else 0.0
        lx = cx + s * (5.4 + (0.8 if p.ready else 0.0))
        lift = 1.0 if fwd < 0 else 0.0
        cel(draw, Limb([(lx, base - 10.0), (lx, base - 2.6 - lift)], [3.6, 3.3]), BEAR_DK, sh=(0.8, 0.0))
        cel(draw, Ell(lx, base - 1.6 - lift, 3.9, 1.9), BEAR_DK if not back else shade(BEAR_DK, 0.8), sh=(0.0, 0.5))
        if not back:
            for j in (-1, 0, 1):
                Poly([(lx + j * 1.5 - 0.45, base - 1.2 - lift), (lx + j * 1.5 + 0.45, base - 1.2 - lift), (lx + j * 1.6, base + 0.2 - lift)]).draw(
                    draw, fill=TOOTH)

    def arm_spec(s):
        """(shoulder, elbow, paw, claw angle) for the arm on screen side s."""
        S = (cx + s * 10.4, sh_y + 0.6)
        if p.ready:
            # both up high, beside the jaw, the claws over its head: rearing to come down
            return S, (cx + s * 15.6, sh_y - 1.4), (cx + s * 15.2, sh_y - 9.6), -90 + s * 20
        if p.strike:
            if s == T:
                if back:
                    # from behind: the paw raked out past its head on that side, where it shows
                    return S, (cx + s * 14.6, sh_y - 2.0), (cx + s * 15.6, sh_y - 8.8), -90 + s * 50
                # come down from high on its side to low out past its hip, the claws trailing out
                return S, (cx + s * 15.0, sh_y + 4.0), (cx + s * 14.2, base - 8.6), 90 - s * 30
            return S, (cx + s * 15.4, sh_y + 2.4), (cx + s * 15.0, sh_y - 5.4), -90 + s * 26
        up = 0.6 * b + pump * (1.0 if s > 0 else 0.4)
        return S, (cx + s * 14.4, sh_y + 3.4), (cx + s * 14.6, base - 14.0 - up), (0 if s > 0 else 180) - s * 26

    def arm(s):
        S, E, P, ang = arm_spec(s)
        _bear_arm(draw, S, E, P)
        _bear_paw(draw, P[0], P[1], ang, pad=not back)

    if p.strike and back:
        # the blow lands beyond it: the marks out past its head, on the side it swiped
        _wolf_rake(draw, cx + T * 19.8, base - 31.0, 90.0 - T * 24.0, 9.6, 2.7, col=BEAR_RAKE, rim=BEAR_RAKE_RIM)

    body = [Ell(cx, base - 15.0 - rise * 0.5, 11.2 + 0.3 * b, 10.4 + 0.3 * b), Ell(cx, sh_y, 13.0, 5.6)]
    if back:
        # from behind: the grizzled hump over the shoulders, the woad round each shoulder, a stub of a tail
        hump = Ell(cx, sh_y - 1.0, 11.6, 5.8)
        blob(draw, body, BEAR, sh=(1.6, 1.4), regions=[(hump, BEAR_TIP), (_CoatShade(body, (1.6, 1.4), hump), shade(BEAR_TIP))])
        for s in (-1, 1):
            for j in (0, 1):
                x0 = cx + s * (6.6 + j * 2.4)
                stroke(draw, [(x0 - s * 0.6, sh_y - 3.8), (x0 + s * 0.8, sh_y + 1.6)], 1.2, BEAR_WOAD)
        cel(draw, Ell(cx, base - 7.4, 2.8, 2.4), BEAR_TIP, sh=(0.5, 0.5))
        for s in (-1, 1):
            arm(s)
        _bear_head(draw, cx + sway * (1.0 if p.idle else 0.0), base - 29.2 - rise, 0, back=True, flick=1.0 if t == 2 else 0.0)
        return
    # no pale round belly (that was a teddy's): a grizzled ruff over the shoulders, woad on it
    ruff = Ell(cx, sh_y - 1.6, 12.6, 5.0)
    blob(draw, body, BEAR, sh=(1.6, 1.4), regions=[(ruff, BEAR_TIP), (_CoatShade(body, (1.6, 1.4), ruff), shade(BEAR_TIP))])
    for s in (-1, 1):
        for j in (0, 1):
            x0 = cx + s * (7.6 + j * 2.4)
            stroke(draw, [(x0 + s * 0.4, sh_y - 3.4), (x0 - s * 0.6, sh_y + 2.0)], 1.2, BEAR_WOAD)
    for s in (-1, 1):
        if not (p.strike and s == T):
            arm(s)
    _bear_head(draw, cx + sway, base - 29.4 - rise + (0.8 if p.strike else 0.0), 0, roar=1.0 if p.acting else 0.0,
               flick=1.0 if t == 2 else 0.0, sniff=(0.0, 0.3, 0.8)[t])
    if p.strike:
        arm(T)
        # the swipe as the game flies it: three marks raked low across its front, the dust kicked up
        _wolf_rake(draw, cx + T * 3.4, base - 12.0, 90.0 - T * 34.0, 12.0, 3.4, col=BEAR_RAKE, rim=BEAR_RAKE_RIM)
        _puff(draw, cx + T * 9.6, base - 2.4, 2.4, BEAR_DUST)
        _puff(draw, cx - T * 13.0, base - 1.8, 2.0, BEAR_DUST, drift=-1.0)


def _bear_side(draw, p, cx, base, d, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    rise = 0.8 * b + (1.6 if p.ready else (-0.6 if p.strike else 0.0))
    lean = -1.6 * d if p.ready else (2.0 * d if p.strike else 0.0)
    pump = [0.0, 1.2, 0.0, -1.2][frame] if p.kind == "walk" else 0.0
    bx = cx - d * 0.6 + lean * 0.5
    hx, hy = cx + d * 3.2 + lean * 1.3, base - 28.6 - rise + (1.2 if p.strike else 0.0)
    sh = (cx + d * 0.6 + lean, base - 21.0 - rise)

    def arm_spec(near):
        """(shoulder, elbow, paw, claw angle)."""
        S = sh if near else (cx - d * 0.6 + lean, base - 22.4 - rise)
        fwd = 0.0 if d > 0 else 180.0
        if p.ready:
            if near:
                # cocked back behind its head, the claws over its shoulder
                return S, (cx - d * 4.0 + lean, base - 25.6), (cx - d * 6.8 + lean, base - 33.0), -90 - d * 30
            return S, (cx + d * 7.6 + lean, base - 21.6), (cx + d * 11.8 + lean, base - 21.0), fwd - d * 20
        if p.strike:
            if near:
                # come down and forward, the claws through where the head was
                return S, (cx + d * 8.4 + lean, base - 16.4), (cx + d * 12.4 + lean, base - 11.6), fwd + d * 40
            return S, (cx + d * 4.0 + lean, base - 17.6), (cx + d * 7.2 + lean, base - 21.4), fwd - d * 50
        if near:
            return S, (cx + d * 4.4, base - 14.6 - pump * 0.5), (cx + d * 9.4, base - 12.8 - pump - b * 0.6), fwd + d * 14
        return S, (cx + d * 7.6, base - 21.0 + pump * 0.5), (cx + d * 12.8, base - 20.4 + pump - b * 0.6), fwd - d * 10

    def arm(near):
        S, E, P, ang = arm_spec(near)
        _bear_arm(draw, S, E, P, near=near)
        _bear_paw(draw, P[0], P[1], ang, near=near, pad=False)

    # a stub of a tail, and the far arm behind the body
    cel(draw, Ell(cx - d * 9.6 + lean * 0.3, base - 9.8, 2.4, 2.2), BEAR_TIP, sh=(0.5, 0.5))
    arm(False)
    for s in (-d, d):
        near = s == d
        fwd = (ph if near else -ph) if p.kind == "walk" else 0.0
        if p.strike:
            fwd = 0.9 if near else -0.9
        elif p.ready:
            fwd = -0.5 if near else 0.6
        lx = cx + d * fwd * 2.6 + s * 1.4
        col = BEAR_DK if near else shade(BEAR_DK, 0.6)
        cel(draw, Limb([(cx + s * 1.0 + lean * 0.3, base - 10.0), (lx, base - 2.6)], [3.6, 3.3]), col, sh=(0.8, 0.0))
        cel(draw, Ell(lx + d * 1.2, base - 1.5, 3.8, 1.8), col, sh=(0.0, 0.5))
    if p.strike:
        _wolf_rake(draw, cx + d * 19.4, base - 13.6, 90.0 + d * 22.0, 10.6, 3.0, col=BEAR_RAKE, rim=BEAR_RAKE_RIM)
        _puff(draw, cx + d * 13.4, base - 2.2, 2.2, BEAR_DUST, drift=d * 1.0)
    # the barrel, the hump of grizzled fur over the shoulders, the pale belly
    hy0 = base - 24.4 - rise
    body = [Ell(bx, base - 15.0 - rise * 0.4, 9.6 + 0.3 * b, 10.4 + 0.3 * b), Ell(bx - d * 4.8, hy0 - 0.4, 6.2, 5.6)]
    hump = Ell(bx - d * 5.2, hy0 - 2.8, 6.4, 4.0)
    blob(draw, body, BEAR, sh=(1.6, 1.4), regions=[(hump, BEAR_TIP), (_CoatShade(body, (1.6, 1.4), hump), shade(BEAR_TIP))])
    for j in (0, 1, 2):
        x0 = bx - d * (5.4 + j * 2.2)
        stroke(draw, [(x0 + d * 0.4, hy0 - 4.6 + j * 0.3), (x0 - d * 0.6, hy0 + 0.4 + j * 0.3)], 1.2, BEAR_WOAD)
    _bear_head(draw, hx, hy, d, roar=1.0 if p.acting else 0.0, sniff=(0.0, 0.5, 1.2)[t])
    arm(True)


def draw_bear(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    if d:
        _bear_side(draw, p, cx, base, d, ph, frame)
    else:
        _bear_front(draw, p, cx, base, back, ph, frame)


# ===================================================================
# SCORPION (76) -- pincers forward, a segmented tail arched over its head
# ===================================================================

# A red-orange shell (the old orange was the boardwalk's own colour), and a value plan: the pincers
# a step darker and redder than the shell, the legs and the sting darkest, the tail's bulb lightest,
# so the sting is a dark hook on a pale bulb with the green drop at its point.
SCO = (216, 98, 50)
SCO_LT = (244, 158, 84)
SCO_CLAW = (176, 58, 44)
SCO_DK = (128, 50, 44)
SCO_VENOM = (170, 255, 90)

# Three legs a side as (hip, knee, foot) from the middle of the body on the ground: head-on fanned
# out under the pincers with ground between them, in profile splayed from under the shell.
_SCO_LEGS_FRONT = (((6.6, -7.2), (14.8, -8.4), (17.2, -2.2)), ((6.0, -6.0), (12.0, -7.0), (13.4, -0.8)), ((5.0, -4.8), (8.4, -5.4), (9.2, -0.6)))
_SCO_LEGS_SIDE = (((3.6, -7.4), (6.8, -5.6), (8.8, -0.6)), ((-0.6, -7.4), (0.6, -4.8), (-0.2, -0.6)), ((-4.8, -7.4), (-8.0, -5.6), (-10.2, -0.6)))


def _sco_claw(draw, x, y, ang, k, col, gape=12.0, flip=1.0):
    """One pincer, its wrist at (x, y), pointing along `ang`: a fat hand running out into the fixed
    finger, and the thumb hinged under it, `gape` degrees open."""
    a = math.radians(gape)
    c, s = math.cos(a), math.sin(a)
    thumb = [(2.4 + (u - 2.4) * c - (v - 1.0) * s, 1.0 + (u - 2.4) * s + (v - 1.0) * c)
             for (u, v) in ((1.2, 0.4), (3.6, 2.9), (7.0, 2.9), (9.2, 1.2), (6.4, 1.4), (3.8, 0.8))]
    cel(draw, Poly(xform(thumb, x, y, ang, k, flip)), shade(col, 0.7), sh=None)
    hand = arc_pts(2.2, 0.0, 3.7, 3.3, 60, 300, 12) + [(5.0, -3.4), (8.4, -2.8), (10.0, -0.8), (6.8, -1.2), (4.6, 0.0), (3.6, 1.6)]
    cel(draw, Poly(xform(hand, x, y, ang, k, flip)), col, sh=(0.7, 0.7), hi=(0.5, 0.5))


def _sco_tail(draw, seg, r0, dr, squash=1.0):
    """The tail's segments, a bead between each pair of joints in `seg`, from the root outward."""
    for i in range(len(seg) - 1):
        (ax, ay), (bx, by) = seg[i], seg[i + 1]
        w = r0 + i * dr
        cel(draw, Ell((ax + bx) / 2.0, (ay + by) / 2.0, w, w * squash), SCO if i % 2 == 0 else lit(SCO, 0.5), sh=(0.6, 0.6))


from sprite_base import burst as _burst  # noqa: E402

SCO_GOLD = (252, 214, 118)      # its one piece of gear, a desert's: a circlet of pale gold on its head-shield...
SCO_STONE = (64, 204, 206)      # ...set with turquoise, and a ring of the gold where its sting's bulb joins the tail
SCO_FLASH = (176, 255, 90)      # the venom's flash as it strikes, as the game flies the stinger's venom


def _sco_sting(draw, bulb, rx, ry, barb, glint=False, drop=True):
    """The telson: a pale bulb and the dark hook of the sting along `barb`, a drop of venom at its
    point, catching the light when `glint`."""
    n = len(barb) - 1
    cel(draw, Limb(barb, [1.9 - 1.75 * (i / float(n)) ** 1.5 for i in range(n + 1)], cap=False), SCO_DK, sh=None)
    cel(draw, Ell(bulb[0], bulb[1], rx, ry), SCO_LT, sh=(0.8, 0.8), hi=(0.5, 0.5))
    if drop:
        (ax, ay), (vx, vy) = barb[-2], barb[-1]
        ln = math.hypot(vx - ax, vy - ay) or 1.0
        vx, vy = vx + (vx - ax) / ln * 0.9, vy + (vy - ay) / ln * 0.9
        cel(draw, Ell(vx, vy, 1.4, 1.5), SCO_VENOM, sh=None, lw=0.5)
        if glint:
            _sparkle(draw, vx + 1.6, vy - 1.4, 1.7, SCO_VENOM)


def _sco_ring(draw, a, b, w):
    """A ring of pale gold round the tail at `a`, square to the way it runs toward `b`."""
    ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    nx, ny = -(b[1] - a[1]) / ln, (b[0] - a[0]) / ln
    tx, ty = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    cel(draw, Poly([(a[0] + nx * w - tx * 0.7, a[1] + ny * w - ty * 0.7), (a[0] + nx * w + tx * 0.7, a[1] + ny * w + ty * 0.7),
                    (a[0] - nx * w + tx * 0.7, a[1] - ny * w + ty * 0.7), (a[0] - nx * w - tx * 0.7, a[1] - ny * w - ty * 0.7)]),
        SCO_GOLD, sh=None, lw=0.6)


def _sco_circlet(draw, hx, hy, d=0):
    """The circlet across its head-shield over the eyes, a turquoise in it."""
    if d:
        pts = _bez((hx - d * 3.4, hy - 3.4), (hx + d * 0.6, hy - 5.6), (hx + d * 3.6, hy - 4.0), 6)
        stroke(draw, pts, 1.3, ink(SCO_GOLD))
        stroke(draw, pts, 0.8, SCO_GOLD)
        _gem(draw, hx + d * 0.4, hy - 4.8, 1.2, SCO_STONE)
        return
    pts = _bez((hx - 5.2, hy - 3.0), (hx, hy - 5.8), (hx + 5.2, hy - 3.0), 8)
    stroke(draw, pts, 1.4, ink(SCO_GOLD))
    stroke(draw, pts, 0.9, SCO_GOLD)
    _gem(draw, hx, hy - 4.6, 1.4, SCO_STONE)


def draw_scorpion(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    b = p.breath
    t = p.t if p.idle else 0
    step = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else 0.0
    rock = [0.0, -0.7, 0.0, -0.7][frame] - 0.4 * b + (0.8 if p.ready else 0.0)   # the shell rides the stride, and breathes
    sway = step * 1.5 + (0.0, 0.8, 1.6)[t]
    glint = (frame % 2 == 0) if p.kind == "walk" else (t == 2 or p.ready)

    def gape(s):
        """Each pincer snaps shut on one stride and gapes on the other; standing, one opens and shuts;
        wide open to fight."""
        if p.acting:
            return 26.0
        if p.idle:
            return 13.0 + (0.0, 7.0, 14.0)[t] * (1.0 if s > 0 else 0.0)
        return 13.0 + s * step * 12.0

    def leg(hip, knee, foot, s, k, col):
        sw = k * step
        lift = 1.3 if sw > 0 else 0.0
        pts = [(cx + s * hip[0], base + hip[1] + rock), (cx + s * knee[0] + (d * sw * 1.0 if d else 0.0), base + knee[1] + rock - abs(sw) * 0.8),
               (cx + s * foot[0] + (d * sw * 2.0 if d else s * sw * 0.8), base + foot[1] - lift)]
        cel(draw, Limb(pts, [1.5, 1.25, 0.6]), col, sh=None)

    if d:
        # in profile: the far pincer raised over the head and the near one held low before it, so the
        # face shows between them; the tail a hoop over the back, its sting brought forward. Cocked
        # high over its back to strike (ready); whipped over its head, the sting stabbing ahead of it
        # in a flash of venom (strike).
        cx -= d * 2.0
        lunge = 1.6 if p.strike else (-0.8 if p.ready else 0.0)
        by = base - 11.0 + rock
        for i, (hip, knee, foot) in enumerate(_SCO_LEGS_SIDE):
            leg((hip[0] + 2.2, hip[1]), (knee[0] + 2.2, knee[1] - 0.8), (foot[0] + 2.2, foot[1] - 1.0), d, -1 if i != 1 else 1, shade(SCO_DK, 0.9))
        cx += d * lunge
        far = shade(SCO_CLAW, 0.9)
        if p.ready:
            wx, wy = cx + d * 13.0, by - 13.2
            fang = (0 if d > 0 else 180) - d * 48.0
        elif p.strike:
            # thrown back out of the sting's way, low
            wx, wy = cx + d * 9.4, by + 0.4
            fang = (0 if d > 0 else 180) + d * 18.0
        else:
            wx, wy = cx + d * 15.0, by - 7.6 - step * 0.8
            fang = (0 if d > 0 else 180) - d * 22.0
        cel(draw, Limb([(cx + d * 5.6, by - 1.0), (cx + d * 10.6, by - 4.6 - (2.0 if p.acting else 0.0)), (wx, wy)], [2.0, 1.8, 1.7]), far, sh=None)
        _sco_claw(draw, wx, wy, fang, 1.05, far, gape(-1), d)
        if p.ready:
            seg = [(cx - d * 8.0, by - 1.0), (cx - d * 12.8, by - 7.4), (cx - d * 14.4, by - 15.0), (cx - d * 12.4, by - 22.4),
                   (cx - d * 7.8, by - 27.6), (cx - d * 2.6, by - 29.0)]
            tx, ty = seg[-1]
            barb = _bez((tx + d * 1.6, ty - 0.6), (tx + d * 6.6, ty - 0.4), (tx + d * 6.8, ty + 5.0), 6)
        elif p.strike:
            seg = [(cx - d * 8.0, by - 1.0), (cx - d * 11.6, by - 8.4), (cx - d * 10.0, by - 16.4), (cx - d * 4.6, by - 22.0),
                   (cx + d * 2.8, by - 22.8), (cx + d * 9.4, by - 18.6)]
            tx, ty = seg[-1]
            barb = _bez((tx + d * 1.8, ty + 0.6), (tx + d * 5.4, ty + 2.4), (tx + d * 6.8, ty + 7.2), 6)
        else:
            seg = [(cx - d * 8.0, by - 1.0), (cx - d * 12.6, by - 6.6), (cx - d * 13.8, by - 13.8), (cx - d * 10.6, by - 20.4),
                   (cx - d * 4.6, by - 24.0 + sway * 0.6), (cx + d * 1.2, by - 22.8 + sway)]
            tx, ty = seg[-1]
            barb = _bez((tx + d * 1.6, ty - 1.0), (tx + d * 7.2, ty - 1.8), (tx + d * 6.4, ty + 4.8), 6)
        _sco_tail(draw, seg, 3.6, -0.3)
        _sco_ring(draw, ((seg[-2][0] + seg[-1][0] * 2) / 3.0, (seg[-2][1] + seg[-1][1] * 2) / 3.0), seg[-1], 2.6)
        _sco_sting(draw, (tx, ty), 3.6, 3.2, barb, glint)
        if p.strike:
            _burst(draw, barb[-1][0] + d * 1.2, barb[-1][1] + 1.0, 4.6, SCO_FLASH, points=5, rot=20.0 * d, fat=1.4)
        # the shell, plated, pale along its underside, and the head-shield before it
        bcx = cx - d * 1.0
        body = Poly(_rot(arc_pts(bcx, by, 9.6, 5.2, 0, 360)[:-1], bcx, by, -d * (4 + (3 if p.strike else 0))))
        cel(draw, body, SCO, sh=(1.0, 1.0), hi=(0.6, 0.6), regions=[(_Band([body], (0.0, -2.2)), SCO_LT)])
        hx, hy = cx + d * 7.2, by - 1.6
        cel(draw, Ell(hx, hy, 5.4, 5.2), SCO, sh=(0.8, 0.8), hi=(0.5, 0.5))
        _eyes(draw, hx + d * 0.8, hx + d * 3.5, hy - 1.2, d, (60, 30, 30), skin=SCO, w=3.8, h=4.4 - (0.4 if p.acting else 0.0))
        _sco_circlet(draw, hx, hy, d)
        cel(draw, Ell(hx + d * 3.6, hy + 3.4, 1.7, 1.3), SCO_DK, sh=None, lw=0.5)
        cx -= d * lunge
        for i, (hip, knee, foot) in enumerate(_SCO_LEGS_SIDE):
            leg(hip, knee, foot, d, 1 if i != 1 else -1, SCO_DK)
        cx += d * lunge
        if p.acting:
            wx, wy = cx + d * (12.4 if p.strike else 12.8), by + 2.2
            nang = (0 if d > 0 else 180) + d * (24.0 if p.strike else -6.0)
        else:
            wx, wy = cx + d * 13.6, by + 3.6 + step * 0.8
            nang = 0 if d > 0 else 180
        cel(draw, Limb([(cx + d * 5.4, by + 1.6), (cx + d * 9.6, by + 3.4), (wx, wy)], [2.0, 1.8, 1.7]), SCO_CLAW, sh=(0.5, 0.5))
        _sco_claw(draw, wx, wy, nang, 1.1, SCO_CLAW, gape(1), d)
        return

    by = base - 8.0 + rock
    spread = 2.4 if p.strike else (1.0 if p.ready else 0.0)

    def pincers(col):
        for s in (-1, 1):
            if p.ready:
                wx, wy, ang = cx + s * 13.2, by - 11.6, -90 + s * 18
            elif p.strike and back:
                wx, wy, ang = cx + s * 13.4, by - 5.4, -90 + s * 40
            elif p.strike:
                # thrown up and out, clear of the sting coming down between
                wx, wy, ang = cx + s * 13.0, by - 13.0, -90 + s * 24
            else:
                wx, wy, ang = cx + s * 12.0, by - 8.0 - s * step * 1.2 - (0.5 * b if s > 0 else 0.0), -90 + s * 8
            cel(draw, Limb([(cx + s * 6.0, by), (cx + s * (11.6 + spread * 0.4), by - 2.0), (wx, wy + 1.6)], [2.3, 2.1, 1.9]), col, sh=(0.5, 0.5))
            _sco_claw(draw, wx, wy, ang, 1.35, col, gape(s), -s)

    for i, (hip, knee, foot) in enumerate(_SCO_LEGS_FRONT):
        for s in (-1, 1):
            leg(hip, knee, foot, s, 1 if (i + (s > 0)) % 2 else -1, SCO_DK if i else shade(SCO_DK, 0.9))
    if back:
        # walking away: the pincers beyond, the plated back, and the tail rising off its near end
        # and over, each bead smaller than the last, the sting gone over the top. Cocked, the tail
        # stands taller; struck, it is thrown forward away from us, foreshortened, the flash beyond.
        pincers(shade(SCO_CLAW, 0.7))
        body = Ell(cx, by + 0.2, 9.4, 7.4)
        cel(draw, body, SCO, sh=(1.2, 1.0), hi=(0.6, 0.6))
        for v in (-3.4, 0.0, 3.4):
            stroke(draw, _bez((cx - 8.6, by + v - 1.0), (cx, by + v + 1.2), (cx + 8.6, by + v - 1.0), 6), 0.8, shade(SCO, 1.6))
        if p.strike:
            seg = [(cx, by + 4.2), (cx + 0.6, by - 2.0), (cx + 1.2, by - 7.6), (cx + 1.4, by - 12.4), (cx + 1.2, by - 16.4), (cx + 0.8, by - 19.4)]
            r0, dr, br = 2.9, 0.16, 2.6
        elif p.ready:
            seg = [(cx, by + 4.2), (cx + 1.0, by - 3.4), (cx + 2.0, by - 10.6), (cx + 1.8, by - 17.4), (cx + 0.6, by - 23.4), (cx - 0.6, by - 28.2)]
            r0, dr, br = 2.9, 0.3, 3.3
        else:
            seg = [(cx, by + 4.2), (cx + 1.0, by - 3.0), (cx + 1.8 + sway * 0.4, by - 9.8), (cx + 1.6 + sway * 0.7, by - 16.0), (cx + 0.6 + sway, by - 21.4),
                   (cx - 0.4 + sway, by - 25.6)]
            r0, dr, br = 2.9, 0.3, 3.3
        tx, ty = seg[-1]
        if p.strike:
            # the sting has gone over beyond the bulb: its flash out past the tail's tip, where it shows
            _burst(draw, cx + 7.4, by - 27.6, 4.4, SCO_FLASH, points=5, rot=12.0, fat=1.4)
            cel(draw, Ell(tx, ty - 0.4, br, br * 0.9), SCO_LT, sh=(0.6, 0.6))
        else:
            _sco_sting(draw, (tx, ty - 0.6), br, br * 0.9, [(tx - 0.6, ty - 2.0), (tx + 0.2, ty - 5.2), (tx + 2.4, ty - 6.6)], glint, drop=False)
            cel(draw, Ell(tx + 3.0, ty - 7.0, 1.2, 1.2), SCO_VENOM, sh=None, lw=0.5)
        _sco_tail(draw, seg[::-1], r0, dr)
        _sco_ring(draw, ((seg[-2][0] + seg[-1][0]) / 2.0, (seg[-2][1] + seg[-1][1]) / 2.0), seg[-1], br - 0.4)
        return
    # head-on: the tail comes up behind, bows to one side and arcs toward the camera, each bead
    # nearer and so larger than the last; the bulb swings back across and the sting hangs clear of it.
    # Cocked taller over its head to strike; then whipped over to its side and down at the camera,
    # the sting stabbing low beside the face in a flash of venom.
    if p.ready:
        seg = [(cx + 0.6, by - 6.0), (cx + 4.0, by - 11.8), (cx + 6.0, by - 18.0), (cx + 5.6, by - 24.4), (cx + 2.6, by - 29.6), (cx - 1.6, by - 32.0)]
        rr, dr, bulb_k = 2.6, 0.36, 1.0
    elif p.strike:
        seg = [(cx + 0.6, by - 6.0), (cx + 4.4, by - 11.4), (cx + 8.2, by - 14.8), (cx + 11.0, by - 13.2), (cx + 11.4, by - 9.4), (cx + 10.4, by - 5.4)]
        rr, dr, bulb_k = 2.6, 0.46, 1.1
    else:
        seg = [(cx + 0.6, by - 6.0), (cx + 3.6, by - 11.0), (cx + 5.4 + sway * 0.4, by - 16.6), (cx + 4.8 + sway * 0.7, by - 22.0), (cx + 1.8 + sway, by - 26.6),
               (cx - 2.4 + sway, by - 28.8)]
        rr, dr, bulb_k = 2.6, 0.36, 1.0
    tx, ty = seg[-1]

    def tail():
        _sco_tail(draw, seg, rr, dr, 0.9)
        if p.strike:
            _sco_sting(draw, (tx, ty), 4.4 * bulb_k, 3.9 * bulb_k, barb, False, drop=False)
            _sco_ring(draw, ((seg[-2][0] + seg[-1][0]) / 2.0, (seg[-2][1] + seg[-1][1]) / 2.0), seg[-1], 3.4)
        else:
            _sco_ring(draw, ((seg[-2][0] + seg[-1][0]) / 2.0, (seg[-2][1] + seg[-1][1]) / 2.0), seg[-1], 3.0)
            _sco_sting(draw, (tx - 0.6, ty - 0.2), 4.4, 3.9, _bez((tx - 2.8, ty + 1.4), (tx - 5.2, ty + 5.2), (tx - 2.6, ty + 9.2), 6), glint)
    barb = _bez((tx - 0.4, ty + 3.2), (tx - 0.8, ty + 6.4), (tx - 2.0, ty + 9.0), 6)
    if not p.strike:
        tail()                                    # behind it; whipped at the camera, it comes in front
    cel(draw, Ell(cx, by - 1.0, 8.8, 7.4), SCO, sh=(1.2, 1.0), hi=(0.6, 0.6))
    hx, hy = cx, by - 1.8
    cel(draw, Ell(hx, hy, 6.8, 5.4), SCO, sh=(0.8, 0.8), hi=(0.5, 0.5))
    _eyes(draw, hx - 3.1, hx + 3.1, hy - 1.2, 0, (60, 30, 30), skin=SCO, w=3.8, h=4.4 - (0.4 if p.acting else 0.0))
    _sco_circlet(draw, hx, hy)
    for s in (-1, 1):
        cel(draw, Ell(hx + s * (1.5 + spread * 0.3), hy + 3.6, 1.5, 1.3), SCO_DK, sh=None, lw=0.5)
    pincers(SCO_CLAW)
    if p.strike:
        tail()
        _burst(draw, barb[-1][0] - 0.4, barb[-1][1] + 1.2, 4.8, SCO_FLASH, points=5, rot=8.0, fat=1.4)


# ===================================================================
# HAWK (77) -- a slate-blue falcon: dark hood, moustache marks, barred chest, pointed wings
# ===================================================================

# A peregrine, kept apart from the Raptor (a bald eagle: white head, brown body, a great yellow
# beak, wings thrown up and open) by species and by what it does: a dark cap and a moustache on
# white cheeks, a small hooked beak dark at its tip, a cream breast barred in slate, long pointed
# wings whose tips cross over a barred tail. Its one piece of gear is a falconer's: a hood of
# oxblood leather tooled in brass, thrown back on its nape, its braces hanging, and a brass bell on
# a strap at one leg. Standing, it bobs its head as a falcon does, its tail pumps and its hood's
# plume stirs; to attack it crouches pitched forward, the wings half raised and swept back
# ("ready"), then stoops: the wings folded back to points, the feet thrown out ahead with the
# talons open, the rush of air streaming off it ("strike").
HAWK = (100, 120, 160)
HAWK_DK = (66, 78, 112)         # the flight feathers, and the tail's bars
HAWK_CAP = (44, 50, 76)         # its own dark hood of feathers and the moustache: darker than the wings
HAWK_CHEST = (246, 238, 220)
HAWK_BAR = (88, 100, 140)       # the bars across its breast, in slate (brown chevrons were an owl's)
HAWK_BEAK = (250, 204, 70)      # the cere, the feet
HAWK_EYE = (40, 32, 34)
HAWK_HOOK = (64, 64, 84)
HAWK_LEATHER = (160, 44, 54)    # its gear: the hood thrown back, its braces, the bell's strap...
HAWK_BRASS = (240, 196, 98)     # ...tooled and belled in brass
HAWK_AIR = (196, 228, 255)      # the stoop's rush of air, as the game flies the Hawk's talon kick (0xBFE0FF)...
HAWK_AIR_RIM = (56, 92, 160)    # ...on a rim of deep slate blue


def _hawk_lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _hawk_wing(draw, shoulder, wrist, tip, inner, bow=0.0, near=True, bars=False):
    """A falcon's wing: long and pointed, going round shoulder, wrist, tip and inner in turn. The
    wrist is rounded, the edge from it to the tip bowed out by `bow`, and the edge back from the tip
    stepped where the flight feathers end. Dark flight feathers, the coverts by the shoulder the
    back's slate (feather lines at this size are noise: the two tones are the wing's whole drawing),
    and with `bars` two pale bars across the coverts, as a falcon's back is seen."""
    mid = ((shoulder[0] + wrist[0] + tip[0] + inner[0]) / 4.0, (shoulder[1] + wrist[1] + tip[1] + inner[1]) / 4.0)
    turn = _hawk_lerp(wrist, tip, 0.3)
    belly = _hawk_lerp(_hawk_lerp(turn, tip, 0.45), mid, -bow)
    pts = [shoulder] + _bez(_hawk_lerp(shoulder, wrist, 0.6), wrist, turn, 5) + _bez(turn, belly, tip, 6)[1:]
    for k in (1, 2):
        pts.append(_hawk_lerp(_hawk_lerp(tip, inner, k / 3.0 - 0.04), mid, 0.16))
        pts.append(_hawk_lerp(_hawk_lerp(tip, inner, k / 3.0 + 0.06), mid, -0.14))
    pts.append(inner)
    c = _hawk_lerp(_hawk_lerp(shoulder, wrist, 0.5), inner, 0.3)
    r = math.hypot(wrist[0] - shoulder[0], wrist[1] - shoulder[1]) * 0.66
    dk, sl = (HAWK_DK, HAWK) if near else (shade(HAWK_DK, 0.6), shade(HAWK, 0.6))
    cel(draw, Poly(pts), dk, sh=(0.8, 0.8), regions=[(Ell(c[0], c[1], r, r), sl)])
    if bars:
        for k in (0.35, 0.62):
            a = _hawk_lerp(shoulder, inner, k)
            b = _hawk_lerp(wrist, turn, k)
            stroke(draw, [_hawk_lerp(a, b, 0.18), _hawk_lerp(a, b, 0.72)], 0.9, lit(sl, 0.7))


def _hk_turn(px, py, d, tilt):
    """A body's own frame (u ahead, v up from the hip at (px, py)) tilted `tilt` degrees forward,
    to the screen: 0 upright, 90 lying along the facing."""
    t = math.radians(tilt)
    c, s = math.cos(t), math.sin(t)

    def f(u, v):
        return (px + d * (u * c + v * s), py + (u * s - v * c))
    return f


def _hk_foot(draw, fx, fy, d, near=True):
    """A yellow foot on the ground: three toes fanned head-on, two forward and one back in profile,
    a dark claw at each."""
    col = HAWK_BEAK if near else shade(HAWK_BEAK, 0.7)
    toes = ((-2.4, 1.1), (0.0, 1.8), (2.4, 1.1)) if not d else ((d * 3.4, 1.4), (d * 1.6, 1.8), (-d * 2.0, 1.4))
    for (u, v) in toes:
        Poly([(fx + u - 0.5, fy + v - 0.1), (fx + u + 0.5, fy + v - 0.1), (fx + u * 1.25, fy + v + 1.1)]).draw(draw, fill=HAWK_HOOK)
    blob(draw, [Limb([(fx, fy - 0.8), (fx + u, fy + v)], [1.15, 0.8]) for (u, v) in toes], col, sh=None, lw=0.5)


def _hk_talons(draw, x, y, ang, k=1.0, near=True, spread=36.0):
    """A foot thrown out to strike: three toes fanned about `ang` (degrees, 90 down the screen),
    each ending in a dark hooked talon, the pad they spring from."""
    col = HAWK_BEAK if near else shade(HAWK_BEAK, 0.7)
    for da in (-spread, spread, 0.0):
        a = math.radians(ang + da)
        ca, sa = math.cos(a), math.sin(a)
        tx, ty = x + ca * 4.0 * k, y + sa * 4.0 * k
        h = math.radians(ang + da * 0.35)
        Poly([(tx - sa * 0.85 * k, ty + ca * 0.85 * k), (tx + math.cos(h) * 3.0 * k, ty + math.sin(h) * 3.0 * k),
              (tx + sa * 0.85 * k, ty - ca * 0.85 * k)]).draw(draw, fill=HAWK_HOOK if near else shade(HAWK_HOOK, 0.4))
        cel(draw, Limb([(x, y), (tx, ty)], [1.25 * k, 1.0 * k]), col, sh=None, lw=0.6)
    cel(draw, Ell(x, y, 1.7 * k, 1.6 * k), col, sh=(0.4, 0.4), lw=0.6)


def _hk_bell(draw, x, y, near=True):
    """The falconer's bell on its strap round a leg: a band of leather, a brass ball under it."""
    cel(draw, RRect(x - 1.5, y - 0.8, x + 1.5, y + 0.8, 0.4), HAWK_LEATHER if near else shade(HAWK_LEATHER, 0.6), sh=None, lw=0.6)
    if near:
        cel(draw, Ell(x + 0.6, y + 2.0, 1.25, 1.25), HAWK_BRASS, sh=(0.4, 0.4), lw=0.6)
        Ell(x + 0.2, y + 1.6, 0.4, 0.4).draw(draw, fill=(255, 250, 220))


def _hk_streaks(draw, pts, w=1.5):
    """The rush of air off a stoop: straight streaks, each from its fat head (where the bird is) to a
    point behind, pale blue round a white heart on a rim of slate blue, as the game draws the air
    off a talon kick."""
    layer = draw.sub()
    for (hx, hy, tx, ty) in pts:
        ln = math.hypot(tx - hx, ty - hy) or 1.0
        nx, ny = -(ty - hy) / ln, (tx - hx) / ln

        def shape(k, ext):
            return Poly([(hx - (tx - hx) / ln * ext + nx * w * k, hy - (ty - hy) / ln * ext + ny * w * k),
                         (tx, ty), (hx - (tx - hx) / ln * ext - nx * w * k, hy - (ty - hy) / ln * ext - ny * w * k),
                         (hx - (tx - hx) / ln * (ext + w * k), hy - (ty - hy) / ln * (ext + w * k))])
        shape(1.0 + 0.9 / w, 0.6).draw(layer, fill=HAWK_AIR_RIM + (210,))
    for (hx, hy, tx, ty) in pts:
        ln = math.hypot(tx - hx, ty - hy) or 1.0
        nx, ny = -(ty - hy) / ln, (tx - hx) / ln
        for (k, col, a, cut) in ((1.0, HAWK_AIR, 238, 0.0), (0.42, (255, 255, 255), 250, 0.3)):
            ex, ey = hx + (tx - hx) * (1.0 - cut), hy + (ty - hy) * (1.0 - cut)
            Poly([(hx + nx * w * k, hy + ny * w * k), (ex, ey), (hx - nx * w * k, hy - ny * w * k),
                  (hx - (tx - hx) / ln * w * k, hy - (ty - hy) / ln * w * k)]).draw(layer, fill=col + (a,))
    draw.merge(layer)


def _hk_plume(draw, x, y, ang, sway=0.0):
    """The hood's topknot: a brass knob and a short tuft of red feathers off it."""
    a = math.radians(ang + sway * 9.0)
    tip = (x + math.cos(a) * 4.4, y + math.sin(a) * 4.4)
    mid = (x + math.cos(a) * 2.2 + math.cos(a + 1.57) * 0.5, y + math.sin(a) * 2.2 + math.sin(a + 1.57) * 0.5)
    cel(draw, Limb([(x, y), mid, tip], [1.5, 1.4, 0.4]), HAWK_LEATHER, sh=None, lw=0.6)
    cel(draw, Ell(x, y, 1.3, 1.2), HAWK_BRASS, sh=(0.3, 0.3), lw=0.6)


def _hk_brace(draw, x, y, sway=0.0, near=True):
    """One of the hood's braces hanging: a leather strap with a brass tip."""
    end = (x + sway * 0.8, y + 4.6)
    cel(draw, Limb([(x, y), ((x + end[0]) / 2.0 + sway * 0.2, y + 2.3), end], [0.75, 0.7, 0.6]),
        HAWK_LEATHER if near else shade(HAWK_LEATHER, 0.6), sh=None, lw=0.5)
    cel(draw, Ell(end[0], end[1] + 0.4, 0.85, 0.85), HAWK_BRASS if near else shade(HAWK_BRASS, 0.6), sh=None, lw=0.5)


def _hk_head_front(draw, hx, hy, glare=False, gape=0.0, sway=0.0):
    """The falcon's face: the dark cap down over the eyes and a moustache from each, white cheeks
    and throat, dark eyes under a stern brow, a small hooked beak, yellow at its cere."""
    for s in (-1, 1):
        _hk_brace(draw, hx + s * 5.6, hy + 7.0, sway * 0.6 - s * 0.2)
    marks = [(Ell(hx, hy + 4.6, 7.8, 5.0), HAWK_CHEST)]
    marks += [(Poly([(hx + s * 2.4, hy - 0.8), (hx + s * 6.8, hy - 0.6), (hx + s * 5.6, hy + 3.6), (hx + s * 4.6, hy + 7.4),
                     (hx + s * 3.2, hy + 3.2)]), HAWK_CAP) for s in (-1, 1)]
    marks.append((Poly([(hx - 4.0, hy - 2.0), (hx + 4.0, hy - 2.0), (hx + 1.6, hy + 1.6), (hx - 1.6, hy + 1.6)]), HAWK_CAP))
    cel(draw, Ell(hx, hy, 9.8, 8.8), HAWK_CAP, sh=(1.2, 1.0), hi=(0.6, 0.6), regions=marks)
    # a sheen on the crown, so the cap is feathers and not a helmet
    stroke(draw, _bez((hx - 6.2, hy - 4.8), (hx - 3.0, hy - 7.6), (hx + 1.0, hy - 7.8), 5), 0.9, lit(HAWK_CAP, 1.0))
    _eyes(draw, hx - 4.5, hx + 4.5, hy - 1.0, 0, HAWK_EYE, mood="sharp", skin=HAWK_CAP, w=3.7, h=4.4)
    for s in (-1, 1):
        # the brow: a ridge of the cap over each eye, down toward the beak (lower still in the blow)
        stroke(draw, [(hx + s * 6.8, hy - 4.4), (hx + s * 2.0, hy - (2.4 if glare else 3.2))], 1.0, lit(HAWK_CAP, 1.1))
    if gape:
        Poly([(hx - 1.6, hy + 3.6), (hx + 1.6, hy + 3.6), (hx + 1.2, hy + 6.4 + gape), (hx - 1.2, hy + 6.4 + gape)]).draw(
            draw, fill=(150, 44, 58))
        cel(draw, Poly([(hx - 1.4, hy + 5.6 + gape), (hx + 1.4, hy + 5.6 + gape), (hx, hy + 7.6 + gape)]), shade(HAWK_HOOK, 0.6), sh=None, lw=0.5)
    beak = Poly([(hx - 2.0, hy + 0.8), (hx + 2.0, hy + 0.8), (hx + 1.9, hy + 3.6), (hx + 0.8, hy + 5.6), (hx, hy + 7.2),
                 (hx - 0.8, hy + 5.6), (hx - 1.9, hy + 3.6)])
    cel(draw, beak, HAWK_HOOK, sh=(0.6, 0.4), hi=(0.4, 0.4),
        regions=[(Poly([(hx - 2.4, hy + 0.4), (hx + 2.4, hy + 0.4), (hx + 2.2, hy + 2.6), (hx - 2.2, hy + 2.6)]), HAWK_BEAK)])


def _hk_hood_back(draw, hx, hy, sway=0.0):
    """The falconer's hood thrown back, seen from behind: a small cup of oxblood leather at the nape
    under the dark cap, its brass edge, its plume, its braces hanging."""
    for s in (-1, 1):
        _hk_brace(draw, hx + s * 3.0, hy + 9.6, sway * 0.6 + s * 0.2)
    cup = Poly(_bez((hx - 6.6, hy + 5.4), (hx, hy + 2.0), (hx + 6.6, hy + 5.4), 8) +
               _bez((hx + 6.6, hy + 5.4), (hx + 6.0, hy + 11.2), (hx, hy + 11.2), 5)[1:] +
               _bez((hx, hy + 11.2), (hx - 6.0, hy + 11.2), (hx - 6.6, hy + 5.4), 5)[1:-1])
    cel(draw, cup, HAWK_LEATHER, sh=(0.8, 0.6), hi=(0.5, 0.4))
    stroke(draw, _bez((hx - 6.2, hy + 5.6), (hx, hy + 2.6), (hx + 6.2, hy + 5.6), 8), 1.1, HAWK_BRASS)
    _hk_plume(draw, hx + 0.3, hy + 3.4, -84.0, sway)


def _hk_head_back(draw, hx, hy, turn=0.0, sway=0.0):
    """From behind: the dark cap, a sheen across it, the hood thrown back at the nape. A head that
    turns shows the hook of its beak past it."""
    if turn:
        cel(draw, Poly([(hx + 7.6 - turn, hy + 0.4), (hx + 11.6 - turn, hy + 1.4), (hx + 11.4 - turn, hy + 4.4),
                        (hx + 8.0 - turn, hy + 3.4)]), HAWK_HOOK, sh=None, lw=0.6)
    cel(draw, Ell(hx, hy, 9.8, 8.8), HAWK_CAP, sh=(1.2, 1.0), hi=(0.6, 0.6),
        regions=[(Ell(hx + s * 7.6, hy + 3.0, 2.6, 3.4), HAWK) for s in (-1, 1)])
    stroke(draw, _bez((hx - 6.2, hy - 4.8), (hx - 2.0, hy - 7.6), (hx + 2.6, hy - 7.4), 5), 0.9, lit(HAWK_CAP, 1.0))
    _hk_hood_back(draw, hx, hy, sway)


def _hk_head_side(draw, hx, hy, d, gape=0.0, nod=0.0, sway=0.0, glare=False):
    """In profile: the cap over the crown and down behind the eye, the moustache under it, the
    cheek and throat white, the hood thrown back on the nape with its plume and a brace, the beak
    small and hooked."""
    a = math.radians(nod)
    c, s = math.cos(a), math.sin(a)

    def at(u, v):
        # (u ahead, v down) on the head, nodded `nod` degrees down about its middle
        return (hx + d * (u * c - v * s), hy + (u * s + v * c))

    _hk_brace(draw, hx - d * 4.6, hy + 9.0, sway * 0.6)
    marks = [(Poly([at(-1.0, 1.6), at(3.6, 0.6), at(8.2, 1.0), at(8.6, 5.0), at(5.0, 8.6), at(-0.4, 8.4)]), HAWK_CHEST),
             (Poly([at(1.8, -0.4), at(5.6, 0.0), at(4.4, 4.0), at(3.0, 8.2), at(1.4, 3.2)]), HAWK_CAP)]
    cel(draw, Poly([at(9.0 * math.cos(math.radians(k)), 8.4 * math.sin(math.radians(k))) for k in range(0, 360, 12)]),
        HAWK_CAP, sh=(0.9, 0.9), hi=(0.6, 0.6), regions=marks)
    # the hood thrown back on the nape, its brass edge toward the face
    hood = Poly(_bez(at(-2.6, 3.0), at(-4.6, 2.0), at(-8.6, 2.6), 5) + [at(-8.8, 6.0), at(-6.4, 10.4), at(-2.8, 10.6)] +
                _bez(at(-2.0, 9.4), at(-1.0, 6.0), at(-2.6, 3.0), 4)[1:-1])
    cel(draw, hood, HAWK_LEATHER, sh=(0.6, 0.6), hi=(0.4, 0.4))
    stroke(draw, _bez(at(-2.8, 3.4), at(-1.4, 6.0), at(-2.4, 9.6), 6), 1.1, HAWK_BRASS)
    _hk_plume(draw, *at(-6.0, 3.0), -90.0 - d * 58.0, sway)
    # the beak: small, hooked, dark at its tip, the cere yellow
    if gape:
        lower = Poly([at(7.2, 2.6), at(11.0, 3.4 + gape), at(10.4, 4.8 + gape), at(7.2, 4.4)])
        Poly([at(7.4, 1.8), at(11.4, 2.2), at(11.0, 3.6 + gape), at(7.4, 3.6)]).draw(draw, fill=(150, 44, 58))
        cel(draw, lower, shade(HAWK_HOOK, 0.6), sh=None, lw=0.6)
    beak = Poly([at(6.6, -2.4), at(9.6, -2.4), at(12.0, -0.8), at(12.8, 2.0), at(12.2, 4.4), at(11.2, 2.8), at(7.0, 2.8)])
    cel(draw, beak, HAWK_HOOK, sh=(0.0, 0.6), hi=(0.4, 0.4),
        regions=[(Poly([at(6.0, -3.0), at(9.0, -3.0), at(9.0, 3.2), at(6.0, 3.2)]), HAWK_BEAK)])
    Ell(*at(8.0, -0.4), 0.5, 0.4).draw(draw, fill=shade(HAWK_BEAK, 1.5))
    ex, ey = at(4.0, -1.6)
    ms_eye(draw, ex, ey, 3.6, 4.3, HAWK_EYE, (float(d), 0.0), "sharp", skin=HAWK_CAP, side=-d)
    stroke(draw, [at(0.6, -4.6), at(6.2, -3.0 if glare else -3.6)], 1.0, lit(HAWK_CAP, 1.1))


def _hk_chest_bars(draw, pts, w=1.3):
    for (x, y) in pts:
        stroke(draw, [(x - w, y - 0.2), (x, y + 0.4), (x + w, y - 0.2)], 0.9, HAWK_BAR)


def _hawk_side(draw, p, cx, base, d, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    bob = (0.0, 0.6, 1.4)[t]                         # a falcon's head bob, down and forward and back
    pump = (0.0, 0.5, 1.0)[t]                        # and the tail pumps with it
    sway = (0.0, 0.5, 1.0)[t] if p.idle else (ph if p.kind == "walk" else (1.6 if p.strike else -0.6))
    if p.ready:
        tilt, px, py = 40.0, cx - d * 3.4, base - 7.0
    elif p.strike:
        tilt, px, py = 78.0, cx - d * 9.0, base - 14.6
    else:
        tilt, px, py = 18.0, cx - d * 0.4, base - 8.4 - 0.3 * b
    f = _hk_turn(px, py, d, tilt)
    # the tail, barred, its tip pale
    tail = [f(-3.4, 2.6), f(-6.4, 0.6), f(-9.8, -8.6), f(-7.6, -10.2), f(-5.0, -9.6), f(-1.4, 0.6)]
    if p.strike or p.ready:
        tail = [f(-3.4, 2.6), f(-6.6, 0.6), f(-11.6, -9.4), f(-8.4, -11.6), f(-5.0, -11.2), f(-1.4, 0.6)]
    tail = _rot(tail, px, py, -d * pump * 4.0)
    bars = [(Poly([_hawk_lerp(tail[1], tail[2], k0), _hawk_lerp(tail[1], tail[2], k1), _hawk_lerp(tail[5], tail[4], k1),
                   _hawk_lerp(tail[5], tail[4], k0)]), HAWK_DK) for (k0, k1) in ((0.3, 0.42), (0.6, 0.72))]
    bars.append((Poly([_hawk_lerp(tail[1], tail[2], 0.86), tail[2], tail[3], tail[4], _hawk_lerp(tail[5], tail[4], 0.86)]), HAWK_CHEST))
    cel(draw, Poly(tail), HAWK, sh=None, regions=bars)

    # the far wing, raised or swept, behind everything
    sh_pt = f(0.4, 16.4)
    if p.ready:
        _hawk_wing(draw, (sh_pt[0] - d * 1.4, sh_pt[1] - 0.6), (cx - d * 3.4, base - 36.4), (cx - d * 20.4, base - 33.0),
                   (sh_pt[0] - d * 8.0, sh_pt[1] + 0.4), bow=0.3, near=False)
    elif p.strike:
        _hawk_wing(draw, (sh_pt[0] - d * 1.2, sh_pt[1] - 0.4), (sh_pt[0] - d * 6.0, sh_pt[1] - 6.6), (cx - d * 22.6, base - 34.6),
                   (sh_pt[0] - d * 9.0, sh_pt[1] - 0.6), bow=0.2, near=False)

    # legs: planted, crouched or thrown ahead
    feet = []
    for near in (False, True):
        col = HAWK_BEAK if near else shade(HAWK_BEAK, 0.7)
        if p.strike:
            hip = f(2.6 if near else 1.0, 3.0)
            fx, fy = cx + d * (6.0 if near else 3.2), base - (8.2 if near else 6.4)
            feet.append((near, hip, (fx, fy)))
            continue
        fwd = (ph if near else -ph) if p.kind == "walk" else 0.0
        fx = cx + d * ((1.4 if near else -0.6) + fwd * 2.6)
        fy = base - 2.4 - (1.2 if fwd < 0 else 0.0)
        hip = f(0.8 if near else -0.6, 2.0)
        cel(draw, Limb([hip, (fx, fy - 0.4)], [1.3, 1.1]), col, sh=None, lw=0.6)
        if near:
            _hk_bell(draw, (hip[0] + fx) / 2.0 + d * 0.2, (hip[1] + fy) / 2.0 + 0.4)
        _hk_foot(draw, fx, fy, d, near)
    for (near, hip, (fx, fy)) in feet:
        if not near:
            cel(draw, Limb([hip, (fx, fy)], [1.4, 1.1]), shade(HAWK_BEAK, 0.7), sh=None, lw=0.6)
            _hk_talons(draw, fx, fy, 60 if d > 0 else 120, 1.0, near=False)

    # the body: slate back, a cream breast barred in slate, the folded wing over it
    body = Poly([f(0.6 + 7.2 * math.cos(math.radians(a)), 9.4 + 10.4 * math.sin(math.radians(a)) + (0.4 * b if a % 360 < 180 else 0.0))
                 for a in range(0, 360, 12)])
    chest = Poly([f(3.6 + 4.6 * math.cos(math.radians(a)), 8.6 + 9.6 * math.sin(math.radians(a))) for a in range(0, 360, 15)])
    th = f(1.4, 1.6) if not p.strike else f(2.4, 2.8)
    thigh = Ell(th[0], th[1], 3.2, 3.4)
    blob(draw, [body, thigh], HAWK, sh=(1.2, 1.0), regions=[(chest, HAWK_CHEST), (thigh, HAWK_CHEST)])
    _hk_chest_bars(draw, [f(u, v) for (u, v) in ((5.4, 12.0), (5.8, 8.8), (4.0, 6.6), (5.6, 5.4), (4.0, 2.6), (6.0, 2.4))], 1.1)
    if p.ready:
        _hawk_wing(draw, sh_pt, (cx - d * 1.4, base - 38.0), (cx - d * 19.0, base - 29.4), f(-6.0, 9.6), bow=0.35, bars=True)
    elif p.strike:
        _hawk_wing(draw, sh_pt, (sh_pt[0] - d * 4.6, sh_pt[1] - 5.0), (cx - d * 21.4, base - 30.4), f(-4.0, 6.0), bow=0.25, bars=True)
    else:
        lift = (1.0 if p.walking else 0.0) + 0.6 * b
        wing = [f(2.6, 17.4), f(-2.8, 18.4), f(-6.6, 13.6), f(-8.2, 5.6), f(-8.8, -2.0), f(-8.8 - lift * 0.4, -7.0 + lift),
                f(-6.8, -2.6), f(-6.0, -0.6), f(-3.8, 2.4), f(-2.8, 4.2), f(-0.4, 7.6), f(2.6, 12.2)]
        cov = Poly([f(-2.0 + 4.2 * math.cos(math.radians(a)), 13.4 + 5.2 * math.sin(math.radians(a))) for a in range(0, 360, 20)])
        cel(draw, Poly(wing), HAWK_DK, sh=(0.8, 0.8), regions=[(cov, HAWK)])
        for (u0, v0, u1, v1) in ((-4.6, 14.6, 0.2, 13.4), (-5.4, 11.4, -0.6, 10.0)):
            stroke(draw, [f(u0, v0), f(u1, v1)], 0.9, lit(HAWK, 0.7))

    # the head
    if p.ready:
        hx, hy, nod = cx + d * 8.8, base - 27.2, 8.0
    elif p.strike:
        hx, hy, nod = cx + d * 10.4, base - 23.6, 14.0
    else:
        top = f(1.6, 18.0)
        hx, hy, nod = top[0] + d * (2.6 + bob * 0.7), top[1] - 6.8 + bob * 0.5, bob * 4.0
    _hk_head_side(draw, hx, hy, d, gape=1.2 if p.strike else 0.0, nod=nod, sway=sway, glare=p.acting)

    if p.strike:
        _hk_streaks(draw, [(cx + d * 2.0, base - 8.4, cx - d * 13.0, base - 13.0), (cx - d * 6.0, base - 4.0, cx - d * 20.0, base - 9.8),
                           (cx - d * 14.6, base - 22.0, cx - d * 24.6, base - 27.4)], 1.4)
        for (near, hip, (fx, fy)) in feet:
            if near:
                cel(draw, Limb([hip, (fx, fy)], [1.5, 1.2]), HAWK_BEAK, sh=None, lw=0.6)
                _hk_bell(draw, hip[0] + (fx - hip[0]) * 0.55, hip[1] + (fy - hip[1]) * 0.55 - 0.6)
                _hk_talons(draw, fx, fy, 30 if d > 0 else 150, 1.2)


def _hawk_front(draw, p, cx, base, back, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    bob = (0.0, 0.6, 1.4)[t]
    sway = (0.0, 0.5, 1.0)[t] if p.idle else (ph if p.kind == "walk" else (1.6 if p.strike else -0.6))
    spread = [0.0, 1.0, 0.0, 1.0][frame] if p.kind == "walk" else 0.0
    up = -1.6 if p.ready else (2.4 if p.strike else 0.0)       # crouched, then off the ground
    bcy = base - 15.6 - up - 0.3 * b
    hx = cx
    hy = base - 31.4 - up - 0.4 * b + bob + (1.6 if p.ready else ((2.2 if not back else 3.4) if p.strike else 0.0))
    sh_y = base - 23.6 - up

    def wings(near_side=True):
        for s in (-1, 1):
            if p.ready:
                # half raised and out, the points down behind: mantled over its feet, crouched to go
                _hawk_wing(draw, (cx + s * 5.6, sh_y + 0.4), (cx + s * 15.0, sh_y - 4.6), (cx + s * 19.6, base - 5.0),
                           (cx + s * 7.0, base - 12.6), bow=0.3, bars=back)
            elif p.strike:
                # stooping: folded back to two points rising behind it
                if back:
                    # going away: folded tight along it to points crossed under the tail, a dart
                    _hawk_wing(draw, (cx + s * 2.0, sh_y + 0.6), (cx + s * 9.0, sh_y + 3.4), (cx - s * 0.8, base - 1.6),
                               (cx + s * 2.2, sh_y + 7.0), bow=0.6, bars=True)
                else:
                    _hawk_wing(draw, (cx + s * 5.6, sh_y + 1.2), (cx + s * 14.8, sh_y - 3.4), (cx + s * 19.0, base - 45.6),
                               (cx + s * 7.2, sh_y - 6.0), bow=0.25)
            else:
                lift = 0.5 * b
                if back:
                    # folded over the back, their tips crossed over the tail
                    _hawk_wing(draw, (cx + s * 2.0, sh_y + 0.4),
                               _hawk_lerp((cx + s * 10.0, sh_y + 3.0 - lift), (cx + s * 14.0, sh_y - 0.6), spread),
                               _hawk_lerp((cx - s * 1.0, base - 3.4), (cx + s * 18.0, base - 10.6), spread),
                               _hawk_lerp((cx + s * 2.4, sh_y + 7.0), (cx + s * 4.6, base - 12.0), spread),
                               bow=0.75 * (1.0 - spread), bars=True)
                    continue
                _hawk_wing(draw, (cx + s * 5.4, sh_y - 0.2),
                           _hawk_lerp((cx + s * 10.4, sh_y + 2.0 - lift), (cx + s * 14.0, sh_y - 0.6), spread),
                           _hawk_lerp((cx + s * 7.6, base - 2.4), (cx + s * 18.0, base - 10.6), spread),
                           _hawk_lerp((cx + s * 4.6, base - 9.6), (cx + s * 5.6, base - 12.0), spread),
                           bow=0.75 * (1.0 - spread) if back else 0.0, bars=back)

    if p.strike and not back:
        wings()
    if back and p.strike:
        # going away, the blow lands beyond it: its talons out past its head, the rush of air off them
        _hk_streaks(draw, [(cx + 12.8, base - 35.6, cx + 9.0, base - 22.4), (cx - 12.4, base - 33.0, cx - 9.6, base - 22.8)], 1.4)
        _hk_talons(draw, cx + 13.2, base - 38.0, -66, 1.0, spread=34.0)

    # feet
    if not p.strike:
        for s in (-1, 1):
            fwd = ph * s if p.kind == "walk" else 0.0
            fx = cx + s * (3.4 + (0.8 if p.ready else 0.0))
            fy = base - 2.4 - (1.2 if fwd < 0 else 0.0)
            cel(draw, Limb([(cx + s * 3.0, bcy + 8.0), (fx, fy)], [1.3, 1.1]), HAWK_BEAK, sh=None, lw=0.6)
            if s == -1 and not back:
                _hk_bell(draw, fx + 0.2, (bcy + 8.0 + fy) / 2.0 + 0.6)
            _hk_foot(draw, fx, fy, 0)

    if back:
        # the tail, barred, its tip pale, below the crossed wing tips
        w = 1.0 + (0.5 if p.strike else 0.0) + 0.2 * b
        tail = [(cx - 3.0, bcy + 4.0), (cx + 3.0, bcy + 4.0), (cx + 4.8 * w, bcy + 13.0), (cx, bcy + 14.2 - (1.0 if p.strike else 0.0)),
                (cx - 4.8 * w, bcy + 13.0)]
        tail = [(x + (y - bcy) * 0.06 * (frame and ph), y) for (x, y) in tail]
        rows = [(Poly([(cx - 8.0, bcy + y0), (cx + 8.0, bcy + y0), (cx + 8.0, bcy + y1), (cx - 8.0, bcy + y1)]), c)
                for (y0, y1, c) in ((7.0, 8.4, HAWK_DK), (10.0, 11.4, HAWK_DK), (12.4, 15.0, HAWK_CHEST))]
        cel(draw, Poly(tail), HAWK, sh=None, regions=rows)
        cel(draw, Ell(cx, bcy, 8.2, 9.8), HAWK, sh=(1.2, 1.0))
        wings()
        _hk_head_back(draw, hx, hy, turn=bob * 2.6, sway=sway)
        return

    # head-on: the breast, cream, barred in slate below a plain throat
    blob(draw, [Ell(cx, bcy, 8.2 + 0.3 * b, 9.8 + 0.3 * b)] + [Ell(cx + s * 3.6, bcy + 7.6, 3.4, 2.8) for s in (-1, 1)],
         HAWK_CHEST, sh=(1.2, 1.0))
    rows = ((-3.2, -2.0), (0.0, -1.2), (3.2, -2.0), (-4.6, 1.4), (-1.6, 2.0), (1.6, 2.0), (4.6, 1.4),
            (-3.2, 5.0), (0.0, 5.6), (3.2, 5.0), (-4.0, 8.4), (4.0, 8.4))
    _hk_chest_bars(draw, [(cx + u, bcy + v + 0.6) for (u, v) in rows], 1.4)
    if not p.strike:
        wings()
    _hk_head_front(draw, hx + bob * 0.4, hy, glare=p.acting, gape=1.0 if p.strike else 0.0, sway=sway)
    if p.strike:
        _burst(draw, cx, base - 10.8, 7.4, HAWK_AIR, points=6, rot=-90.0, rim=HAWK_AIR_RIM, fat=1.3)
        _hk_streaks(draw, [(cx - 18.0, base - 22.0, cx - 23.2, base - 38.0), (cx + 18.0, base - 22.0, cx + 23.2, base - 38.0)], 1.3)
        for s in (-1, 1):
            _hk_talons(draw, cx + s * 4.8, base - 10.6, 90 - s * 22, 1.3, spread=40.0)


def draw_hawk(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    if d:
        _hawk_side(draw, p, cx, base, d, ph, frame)
    else:
        _hawk_front(draw, p, cx, base, back, ph, frame)


# ===================================================================
# SHARK (78) -- stands on its tail: a pointed snout, a grin full of teeth, fins for arms
# ===================================================================

# A sea raider's shark: slate blue over a white belly, its back a shade darker (a shark is dark
# above and pale beneath), gill slits, and its one piece of gear, a ring of pale gold through its
# dorsal fin. A shark never stops swimming: standing, its
# fins paddle, its tail fin flicks, its gills work and its grin opens with the breath. To attack it
# rears back with a fin cocked over its head and its jaws parting ("ready"), then lunges into a
# bite, the jaws thrown wide, the fin raked down across it, the three claw marks the game flies
# (blue round a white heart) and the spray flung off them ("strike").
SHARK = (104, 134, 176)
SHARK_DK = (78, 104, 150)       # its back, the top of the snout, the dorsal fin's root
SHARK_BELLY = (240, 244, 250)
SHARK_GUM = (200, 70, 90)
SHARK_THROAT = (120, 32, 52)
SHARK_LASH = (28, 36, 60)
SHARK_GOLD = (252, 214, 118)    # the ring through its fin
SHARK_RAKE = (98, 174, 250)     # the swipe as the game flies it (its claw rake's blue, 0x61AEFA about it)...
SHARK_RAKE_RIM = (20, 56, 128)  # ...on a rim of the deep sea's blue
SHARK_SPRAY = (214, 236, 255)


def _shark_teeth(draw, a, b, n, length):
    """A row of teeth along the jaw line from a to b, pointing down (length > 0) or up."""
    for i in range(n):
        t0, t1 = i / float(n), (i + 1) / float(n)
        p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
        p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
        Poly([p0, p1, ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0 + length)]).draw(draw, fill=TOOTH)


def _sk_ring(draw, x, y, r=2.1):
    """The gold ring through the fin's trailing edge: a hoop, its glint."""
    ring = Ell(x, y, r, r * 1.1)
    ring.draw(draw, fill=None, outline=shade(SHARK_GOLD, 1.7), width=1.9)
    ring.draw(draw, fill=None, outline=SHARK_GOLD, width=1.1)
    Ell(x - r * 0.62, y - r * 0.6, 0.45, 0.45).draw(draw, fill=(255, 250, 220))


def _sk_fin(draw, root, tip, back, col=SHARK_DK, near=True):
    """A fin from its root (two points, leading and trailing) to its tip, its trailing edge curved
    in: a pectoral as an arm, the dorsal over the back."""
    (lx, ly), (tx, ty) = root
    mx, my = (lx + tx) / 2.0, (ly + ty) / 2.0
    edge = _bez(tip, (mx + (tip[0] - mx) * 0.3 + back[0], my + (tip[1] - my) * 0.3 + back[1]), (tx, ty), 5)
    pts = _bez((lx, ly), ((lx + tip[0]) / 2.0 - back[0] * 0.35, (ly + tip[1]) / 2.0 - back[1] * 0.35), tip, 5) + edge[1:]
    c = col if near else shade(col, 0.6)
    cel(draw, Poly(pts), c, sh=(0.6, 0.6), hi=(0.5, 0.5) if near else None, hi_tone=lit(SHARK, 0.6))
    return pts


def _sk_spray(draw, x, y, s=1.0):
    """Sea spray flung off a swipe: a puff and two drops."""
    _puff(draw, x, y, 2.2 * s, SHARK_SPRAY)
    for (u, v, r) in ((2.6, -2.8, 0.9), (-2.2, -3.6, 0.7)):
        cel(draw, Ell(x + u * s, y + v * s, r * s, r * s * 1.2), SHARK_SPRAY, sh=None, line_color=SHARK_RAKE_RIM, lw=0.5)


def _shark_side(draw, p, cx, base, d, frame):
    b = p.breath
    t = p.t if p.idle else 0
    wag = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else (0.0, 0.6, 1.2)[t] - (0.8 if p.ready else 0.0)
    paddle = (0.0, 0.5, 1.0)[t]
    gape = 0.35 * b + (0.5 if p.ready else (1.0 if p.strike else 0.0))
    lean = -13.0 if p.ready else (15.0 if p.strike else 0.0)
    piv = (cx - d * 1.0, base - 3.0)

    def R(x, y):
        return _rot([(x, y)], piv[0], piv[1], d * lean)[0]

    def P(pts):
        return Poly([R(x, y) for (x, y) in pts])

    def E(x, y, rx, ry, a0=0, a1=360, n=24):
        return [R(px_, py_) for (px_, py_) in arc_pts(x, y, rx, ry, a0, a1, n)]

    # the tail fin, the far pectoral under the chin, the dorsal fin with its ring
    cel(draw, P([(cx - d * 4.0, base - 6.0), (cx - d * (11.4 - wag), base - 11.6), (cx - d * 9.0, base - 3.4),
                 (cx - d * (11.0 + wag), base - 0.4), (cx - d * 2.0, base - 1.4)]), SHARK, sh=(0.6, 0.6),
        regions=[(P([(cx - d * 4.0, base - 6.0), (cx - d * (11.4 - wag), base - 11.6), (cx - d * 7.4, base - 5.0)]), SHARK_DK)])
    far_tip = (cx + d * (12.4 + paddle * 0.6), base - 12.8 - paddle * 1.4 - (2.0 if p.ready else 0.0))
    cel(draw, P([(cx + d * 5.6, base - 19.0), far_tip, (cx + d * 6.4, base - 13.6)]), shade(SHARK, 0.6), sh=None)
    dorsal = P([(cx - d * 3.0, base - 38.8), (cx - d * (12.8 + paddle * 0.5), base - 46.2), (cx - d * 11.2, base - 41.2),
                (cx - d * 10.0, base - 32.4)])
    cel(draw, dorsal, SHARK_DK, sh=(0.6, 0.6), hi=(0.5, 0.5), hi_tone=lit(SHARK, 0.6))
    # the body, the snout and the jaw, one mass: dark above, white below
    egg = E(cx - d * 0.6, base - 22.0, 10.0, 18.0, 180, 360, 30) + E(cx - d * 0.6, base - 13.0, 8.4, 9.0, 0, 180, 16)[1:-1]
    hinge = (cx + d * 3.6, base - 23.0)
    jaw_drop = gape * 7.0
    snout = [(cx + d * 0.6, base - 39.4), (cx + d * 8.0, base - 36.8), (cx + d * 13.4, base - 32.4), (cx + d * 13.0, base - 29.6),
             (cx + d * 11.2, base - 26.6), (cx + d * 4.6, base - 24.6)]
    chin = [(cx + d * 4.0, base - 21.2), (cx + d * 10.4, base - 21.6 + jaw_drop), (cx + d * 9.0, base - 17.6 + jaw_drop * 0.7),
            (cx + d * 3.0, base - 16.0)]
    mass = [Poly(egg), P(snout), P(chin)]
    belly = Poly(E(cx + d * 4.8, base - 13.6, 6.6, 11.8))
    back = Poly(E(cx - d * 7.0, base - 27.0, 6.4, 15.0))
    blob(draw, mass, SHARK, sh=(1.8, 1.4), regions=[(back, SHARK_DK), (belly, SHARK_BELLY),
                                                   (P([(cx + d * 3.0, base - 22.0), (cx + d * 10.4, base - 21.6 + jaw_drop),
                                                       (cx + d * 9.0, base - 17.6 + jaw_drop * 0.7), (cx + d * 3.0, base - 16.0)]),
                                                    SHARK_BELLY)])
    _sk_ring(draw, *R(cx - d * (10.6 + paddle * 0.3), base - 38.8))
    # the mouth: the gum and teeth along each jaw, open as far as the jaw drops
    top = (R(cx + d * 3.2, base - 25.2), R(cx + d * 11.6, base - 27.4))
    low = (R(cx + d * 4.0, base - 21.4), R(cx + d * 10.6, base - 22.4 + jaw_drop))
    cel(draw, Poly([top[0], top[1], low[1], low[0]]), SHARK_GUM, sh=None, line_color=shade(SHARK, 1.8), lw=0.6,
        regions=[(Poly([R(cx + d * 3.6, base - 24.4), R(cx + d * 10.0, base - 25.8 + jaw_drop * 0.3), R(cx + d * 9.4, base - 23.4 + jaw_drop * 0.8),
                        R(cx + d * 4.2, base - 22.4)]), SHARK_THROAT)] if gape > 0.4 else ())
    _shark_teeth(draw, top[0], top[1], 4, 2.1 + gape * 0.6)
    _shark_teeth(draw, low[0], low[1], 3, -1.6 - gape * 0.6)
    for k in range(3):
        gx = cx - d * (0.4 + k * 2.1)
        stroke(draw, [R(gx, base - 27.8 + k * 0.4 - paddle * 0.3), R(gx - d * 0.6, base - 22.6 + k * 0.4 + paddle * 0.3)], 0.9, shade(SHARK, 1.5))
    Ell(*R(cx + d * 11.2, base - 31.2), 0.6, 0.5).draw(draw, fill=SHARK_LASH)
    ex, ey = R(cx + d * 5.2, base - 31.8)
    ms_eye(draw, ex, ey, 3.8, 4.4, (40, 40, 60), (float(d), 0.0), "sharp", skin=SHARK, side=-d, lash=SHARK_LASH)
    stroke(draw, [R(cx + d * 2.6, base - 36.4), R(cx + d * 7.6, base - 34.6 + (0.8 if p.acting else 0.0))], 1.1, SHARK_LASH)
    # the near fin: paddling, cocked over its back, or raked down through the blow
    root = (R(cx + d * 0.2, base - 21.8), R(cx - d * 2.2, base - 15.4))
    if p.ready:
        _sk_fin(draw, (R(cx - d * 1.4, base - 22.4), R(cx + d * 1.4, base - 17.6)), R(cx - d * 11.0, base - 29.6), (d * 3.0, 3.4))
    elif p.strike:
        _wolf_rake(draw, cx + d * 17.6, base - 15.0, 90.0 + d * 30.0, 11.0, 3.2, col=SHARK_RAKE, rim=SHARK_RAKE_RIM)
        _sk_spray(draw, cx + d * 18.6, base - 3.6)
        _sk_fin(draw, root, R(cx + d * 9.4, base - 9.0), (-d * 2.0, 1.0))
    else:
        _sk_fin(draw, root, (cx + d * (8.4 + paddle * 0.6), base - 11.0 - paddle * 1.6 + wag * 0.4), (-d * 1.4, 1.4))


def _shark_front(draw, p, cx, base, back, frame):
    b = p.breath
    t = p.t if p.idle else 0
    wag = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else 0.0
    paddle = (0.0, 0.5, 1.0)[t]
    flick = (0.0, 0.6, 1.2)[t]
    T = -1 if not back else 1                     # the fin it rakes with: its right
    rise = 1.4 if p.ready else (-1.6 if p.strike else 0.0)
    sway = (0.0, 0.4, 0.8)[t]
    bw = 11.4 + (0.8 if p.strike else 0.0)
    top_y = base - 22.0 - rise

    def X(x, y):
        # the body sways from its tail: the top furthest
        return x + sway * (base - y) / 40.0

    def body_pts():
        pts = arc_pts(cx, top_y, bw, 18.0 + rise * 0.6, 180, 360, 30) + arc_pts(cx, base - 13.0 - rise * 0.3, bw * 0.84, 9.0, 0, 180, 16)[1:-1]
        return [(X(x, y), y) for (x, y) in pts]

    # the tail fin for feet: its lobes flick
    cel(draw, Poly([(cx - 8.0 - flick * 0.4, base - 0.4 - flick * 0.6), (cx - 2.0, base - 5.0), (cx + 2.0, base - 5.0),
                    (cx + 8.0 + flick * 0.4, base - 0.4 - flick * 0.6), (cx + 3.0, base - 1.8), (cx, base - 0.8), (cx - 3.0, base - 1.8)]),
        SHARK, sh=(0.6, 0.6))

    def fin(s):
        sx, sy = X(cx + s * (bw - 1.6), top_y + 1.0), top_y + 1.0
        root = ((sx, sy), (X(cx + s * (bw - 2.0), top_y + 6.6), top_y + 6.6))
        if p.ready and s == T:
            # cocked up beside its head
            return _sk_fin(draw, root, (cx + s * 18.6, top_y - 13.0), (s * 2.6, 1.4))
        if p.strike and s == T:
            # raked down across its front
            return _sk_fin(draw, root, (cx - s * 1.6, base - 7.6), (s * 0.6, 2.6))
        if p.acting:
            return _sk_fin(draw, root, (cx + s * 17.6, top_y + (3.0 if p.ready else 9.0)), (-s * 0.8, 2.6))
        a = s * wag
        return _sk_fin(draw, root, (sx + s * (6.6 + paddle * 0.4), sy + 7.6 + a - paddle * 1.8), (-s * 1.2, 1.6))

    if back:
        if p.strike:
            # the blow lands beyond it: the marks out past its head, on the side it raked
            _wolf_rake(draw, cx + T * 19.6, base - 33.0, 90.0 - T * 24.0, 10.0, 2.8, col=SHARK_RAKE, rim=SHARK_RAKE_RIM)
        for s in (-1, 1):
            if not (p.strike and s == T):
                fin(s)
        body = Poly(body_pts())
        cel(draw, body, SHARK, sh=(1.8, 1.4), hi=(1.0, 1.0),
            regions=[(Ell(X(cx, top_y - 4.0), top_y - 4.0, bw * 0.82, 17.0), SHARK_DK)])
        for k in range(3):
            # old wounds, healed pale: a raider's scars across its back
            x0, y0 = X(cx - 6.4 + k * 1.9, top_y + 3.0), top_y + 3.0 + k * 0.9
            stroke(draw, [(x0, y0), (x0 + 3.0, y0 + 3.4)], 0.9, lit(SHARK, 1.0))
        for s in (-1, 1):
            for k in range(3):
                gx = cx + s * (6.6 + k * 1.3)
                stroke(draw, [(X(gx, top_y - 3.0), top_y - 3.0 + k * 0.3), (X(gx + s * 0.4, top_y + 2.0), top_y + 2.0 + k * 0.3 + paddle * 0.4)],
                       0.9, shade(SHARK, 1.5))
        # the dorsal fin is the nearest thing: big, its ring through it, its shadow under it
        lean = sway * 1.2 + (-1.2 if p.ready else (2.0 if p.strike else 0.0))
        dor = Poly([(X(cx - 5.0, top_y - 8.4), top_y - 8.4), (cx + 1.0 + lean, top_y - 24.0), (cx + 2.2 + lean, top_y - 20.2),
                    (X(cx + 5.0, top_y - 8.8), top_y - 8.8), (X(cx, top_y - 7.4), top_y - 7.4)])
        cel(draw, Ell(X(cx + 1.6, top_y - 6.4), top_y - 6.4, 5.2, 2.4), shade(SHARK_DK, 0.8), sh=None, line=False)
        cel(draw, dor, SHARK_DK, sh=(0.9, 0.6), hi=(0.7, 0.4))
        _sk_ring(draw, cx + 2.4 + lean * 0.7, top_y - 15.6)
        if p.strike:
            fin(T)
        return

    # the dorsal fin, showing over the head, its ring through its trailing edge
    lean = sway * 1.4
    cel(draw, Poly([(cx - 3.6, top_y - 15.0), (cx + 0.6 + lean, top_y - 23.6), (cx + 2.0 + lean, top_y - 20.6), (cx + 3.6, top_y - 15.4)]),
        SHARK_DK, sh=(0.6, 0.6))
    _sk_ring(draw, cx + 2.8 + lean * 0.7, top_y - 18.4, 1.9)
    for s in (-1, 1):
        if not (p.strike and s == T):
            fin(s)
    body = Poly(body_pts())
    bel = Ell(X(cx, base - 13.0 - rise * 0.3), base - 13.0 - rise * 0.3, bw * 0.66, 10.0)
    cel(draw, body, SHARK, sh=(1.8, 1.4), hi=(1.0, 1.0),
        regions=[(Ell(X(cx, top_y - 13.0), top_y - 13.0, 5.4, 6.0), SHARK_DK), (bel, SHARK_BELLY)])
    for s in (-1, 1):
        for k in range(3):
            gx = cx + s * (8.4 + k * 1.1)
            stroke(draw, [(X(gx, top_y + 0.6), top_y + 0.6 + k * 0.5), (X(gx - s * 0.3, top_y + 4.8), top_y + 4.8 + k * 0.5 + paddle * 0.4)],
                   0.9, shade(SHARK, 1.5))
    # eyes high on the head under a scowl, the grin wide below them
    ey = top_y - 8.0
    _eyes(draw, X(cx - 5.2, ey) , X(cx + 5.2, ey), ey, 0, (40, 40, 60), mood="sharp", skin=SHARK, w=3.6, h=4.2, lash=SHARK_LASH)
    for s in (-1, 1):
        stroke(draw, [(X(cx + s * 7.6, ey - 4.0), ey - 4.0), (X(cx + s * 2.6, ey - (2.2 if p.acting else 3.0)), ey - (2.2 if p.acting else 3.0))],
               1.1, SHARK_LASH)
    open_ = 0.35 * b + (0.45 if p.ready else (1.0 if p.strike else 0.0))
    mw, my = 7.4 + (0.6 if p.strike else 0.0), top_y - 2.0
    mx = X(cx, my)
    low_y = my + 3.6 + open_ * 5.2
    cel(draw, Poly([(mx - mw, my - 1.0), (mx + mw, my - 1.0), (mx + mw * 0.7, low_y), (mx - mw * 0.7, low_y)]), SHARK_GUM, sh=None,
        line_color=shade(SHARK, 1.8), regions=[(Ell(mx, (my + low_y) / 2.0 + 0.6, mw * 0.5, (low_y - my) * 0.36), SHARK_THROAT)] if open_ > 0.5 else ())
    _shark_teeth(draw, (mx - mw + 0.4, my - 1.0), (mx + mw - 0.4, my - 1.0), 6, 2.4)
    _shark_teeth(draw, (mx - mw * 0.7 + 0.3, low_y), (mx + mw * 0.7 - 0.3, low_y), 5, -1.8 - open_ * 0.4)
    if p.strike:
        fin(T)
        # the swipe as the game flies it: three marks raked low across its front, the spray off them
        _wolf_rake(draw, cx + T * 2.6, base - 12.6, 90.0 - T * 34.0, 12.0, 3.4, col=SHARK_RAKE, rim=SHARK_RAKE_RIM)
        _sk_spray(draw, cx + T * 13.6, base - 4.4)
        _sk_spray(draw, cx - T * 13.0, base - 15.0, 0.8)


def draw_shark(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, -2, 0, -2])
    if d:
        _shark_side(draw, p, cx, base, d, frame)
    else:
        _shark_front(draw, p, cx, base, back, frame)


# ===================================================================
# BEETLE (79) -- a rhinoceros beetle: a great horn, a shining shell
# ===================================================================

# Two things the blocks from here to the Chameleon share (the file's import
# list and the helpers above the Wolf are not theirs to edit).
from sprite_base import bez as _bez  # noqa: E402


class _Band(object):
    """A region for `blob` and `cel`: the band of a mass that a copy of it moved by `by` no longer
    covers. By (1.6, 1.6) it is the lit rim along the upper left, as cel's `hi` is for one shape;
    by (0, -1.6) the strip along its lower edge."""

    def __init__(self, shapes, by):
        self.shapes, self.by = shapes, by

    def draw(self, d, fill=None, outline=None, width=1):
        band = d.sub()
        for s in self.shapes:
            s.draw(band, fill=fill)
        for s in self.shapes:
            s.shift(self.by[0], self.by[1]).draw(band, fill=(0, 0, 0, 0))
        d.merge(band)



from sprite_base import rune as _rune  # noqa: E402  (the Beetle's)

BTL = (66, 158, 112)
BTL_PRO = (48, 118, 96)
BTL_DK = (38, 86, 78)
BTL_HORN = (60, 60, 80)
BTL_HORN_LT = (128, 128, 164)
BTL_EYE = (250, 220, 60)
# A war beetle's one mark: a ward carved into its shell, lit amber from inside, on each wing case and on
# the plate behind its head; it pulses as it breathes and blazes as it throws. Under the wing cases,
# which part a little at the top of a breath, its wings are a smoky amber.
BTL_RUNE = (255, 196, 72)
BTL_WING = (196, 150, 96)
# The boulder it throws, in the colours the game rolls it in (render/projectiles, drawBoulder), and the
# dust it kicks up
BTL_ROCK = (140, 125, 105)
BTL_ROCK_DK = (96, 82, 66)
BTL_DUST = (212, 192, 158)

# Six legs as (hip, knee, foot) offsets from the middle of the body. Head-on they fan out from under
# the shell, the pair furthest from the camera standing highest; in profile the front pair reaches
# forward and the hind pair back.
_BTL_LEGS_FRONT = (((6.0, -10.0), (14.2, -14.6), (16.6, -8.4)), ((6.0, -8.0), (14.8, -9.4), (17.4, -2.6)),
                   ((5.0, -6.0), (10.2, -6.4), (12.2, -0.6)))
_BTL_LEGS_SIDE = (((5.0, -9.4), (8.6, -6.4), (9.8, -0.6)), ((-0.6, -9.0), (1.2, -5.2), (-0.4, -0.6)),
                  ((-6.6, -9.4), (-10.6, -6.8), (-12.6, -0.6)))


def _btl_gloss(cx, cy, rx, ry, a0, a1, thick):
    """A crescent of shine round a dome: the hard highlight of polished chitin."""
    return Poly(arc_pts(cx, cy, rx, ry, a0, a1, 10) + arc_pts(cx, cy, rx - thick, ry - thick, a1, a0, 10))


def _btl_horn(draw, x, y, d, back=False, ang=0.0, k=1.0):
    """The great horn, rising off the head to a fork: head-on a tall Y, in profile swept forward and
    up with the fork at its tip. `ang` turns it about its root (degrees, as `_rot` does), `k` squashes
    it upright (a horn tipped toward the camera is foreshortened). Says where its fork is."""
    def T(pts):
        pts = [(px, y + (py - y) * k) for (px, py) in pts]
        return _rot(pts, x, y, ang) if ang else pts
    if d:
        stem = Limb(T(_bez((x + d * 0.6, y), (x + d * 7.4, y - 4.6), (x + d * 5.8, y - 14.2), 6)), [2.7, 2.5, 2.3, 2.1, 1.9, 1.7, 1.5])
        prongs = [Limb(T([(x + d * 5.8, y - 13.0), (x + d * 4.2, y - 16.8), (x + d * 2.2, y - 18.6)]), [1.6, 1.3, 0.7]),
                  Limb(T([(x + d * 5.8, y - 13.0), (x + d * 7.8, y - 16.4), (x + d * 8.6, y - 18.8)]), [1.6, 1.3, 0.7])]
        fork = T([(x + d * 5.6, y - 15.6)])[0]
    else:
        stem = Limb(T(_bez((x, y), (x - 1.2, y - 9.0), (x + 0.3, y - 18.0), 6)), [2.9, 2.7, 2.5, 2.3, 2.1, 2.0, 1.9])
        prongs = [Limb(T([(x + 0.1, y - 17.0), (x - 2.4, y - 21.0), (x - 3.8, y - 24.4)]), [1.8, 1.5, 0.8]),
                  Limb(T([(x + 0.5, y - 17.0), (x + 3.0, y - 21.0), (x + 4.6, y - 24.2)]), [1.8, 1.5, 0.8])]
        fork = T([(x + 0.4, y - 20.4)])[0]
    shapes = [stem] + prongs
    blob(draw, shapes, BTL_HORN, sh=(0.8, 0.5), regions=[(_Band(shapes, (1.1, 0.5)), BTL_HORN_LT)])
    return fork


def _btl_boulder(draw, x, y, r, spin=0.0):
    """The boulder it throws: a lumpy rock lit from the upper left, a crack across it."""
    pts = []
    for i in range(11):
        a = math.radians(i * 360.0 / 11 + spin)
        rr = r * (1.0 + 0.1 * math.sin(3 * a + 1.3) + 0.06 * math.cos(5 * a))
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a) * 0.92))
    rock = Poly(pts)
    cel(draw, rock, BTL_ROCK, sh=(r * 0.24, r * 0.24), tone=BTL_ROCK_DK, hi=(r * 0.14, r * 0.14), hi_tone=lit(BTL_ROCK, 0.9))
    a = math.radians(spin + 20.0)
    c, s = math.cos(a), math.sin(a)
    crack = [(-0.5, -0.1), (-0.1, 0.12), (0.2, -0.05), (0.5, 0.18)]
    stroke(draw, [(x + (u * c - v * s) * r, y + (u * s + v * c) * r) for (u, v) in crack], 0.7, shade(BTL_ROCK_DK, 1.2))


def _btl_rune(draw, x, y, k=1.0, kind=3, lit_=0.0):
    """The ward carved in the shell, lit from inside: a small amber light and its lines."""
    _glow(draw, x, y, (3.0 + 1.0 * lit_) * k, BTL_RUNE, strength=0.6 + 0.5 * lit_)
    _rune(draw, x, y, 1.5 * k, lit(BTL_RUNE, 0.6 + 0.4 * lit_), kind=kind, width=0.8)


def _btl_flung(draw, x, y, ang, r):
    """Two short strokes of the air behind a boulder flung along `ang`, a gap between them and it
    (a line of grit dots behind it was a thought's bubbles)."""
    a = math.radians(ang)
    tx, ty, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    for (off, ln, back) in ((-0.55, 4.6, 1.6), (0.5, 3.4, 2.4)):
        x0, y0 = x - tx * (r + back) + nx * off * r, y - ty * (r + back) + ny * off * r
        stroke(draw, [(x0, y0), (x0 - tx * ln, y0 - ty * ln)], 1.0, BTL_DUST)


def _btl_antenna(draw, x, y, tip, near=True):
    """A short antenna with a club at its end."""
    col = BTL_HORN if near else shade(BTL_HORN, 0.8)
    cel(draw, Limb([(x, y), ((x + tip[0]) / 2.0, (y + tip[1]) / 2.0 - 0.6), tip], [0.7, 0.6, 0.5]), col, sh=None, lw=0.5)
    cel(draw, Ell(tip[0], tip[1], 1.1, 0.9), col, sh=None, lw=0.5)


def draw_beetle(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    step = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else 0.0
    rock = [0.0, -0.6, 0.0, -0.6][frame] if p.kind == "walk" else 0.0    # the shell rides the stride; the feet stay down
    b = p.breath
    t = p.t if p.idle else 0
    twitch = (0.0, 0.6, 1.2)[t]                   # the antennae, standing
    part = (0.0, 0.5, 1.2)[t]                     # the wing cases parting at the top of a breath
    glow_ = (0.0, 0.4, 0.8)[t] + (1.0 if p.strike else (0.5 if p.ready else 0.0))
    rise = 0.5 * b                                # the shell swells with the breath
    spin = 40.0 if p.strike else 0.0

    def leg(hip, knee, foot, s, k, near=True, lift_body=0.0):
        """One jointed leg head-on or from behind; `k` is which way it swings this stride, `s` its side."""
        sw = k * step
        lift = 1.2 if sw > 0 else 0.0
        col = BTL_HORN if near else shade(BTL_HORN, 0.9)
        pts = [(cx + s * hip[0], base + hip[1] + rock - lift_body), (cx + s * knee[0], base + knee[1] - abs(sw) * 0.8 - lift_body * 0.5),
               (cx + s * foot[0] + s * sw * 1.0, base + foot[1] - lift)]
        cel(draw, Limb(pts, [1.7, 1.4, 0.7]), col, sh=None)

    if d:
        # profile: nose up with the boulder held high on the horn, nose down as it is flung ahead
        tilt = -7.0 if p.ready else (8.0 if p.strike else 0.0)
        shift = -d * 5.0 if p.strike else 0.0
        piv = (cx + d * 2.0, base - 10.0)

        def R(x, y):
            return _rot([(x + shift, y)], piv[0] + shift, piv[1], d * tilt)[0]

        for near in (False, True):
            for i, (hip, knee, foot) in enumerate(_BTL_LEGS_SIDE):
                k = (1 if i != 1 else -1) * (1 if near else -1)
                off = -2.0 if near else -0.4        # the body sits a little back of the middle: the horn leads
                sw = k * step
                lift = 1.2 if sw > 0 else 0.0
                h = R(cx + d * (hip[0] + off), base + hip[1] + rock)
                kx, ky = cx + d * (knee[0] + off) + shift + d * sw * 1.2, base + knee[1] - (0.0 if near else 0.8) - abs(sw) * 0.8
                hx0, hy0 = cx + d * (hip[0] + off), base + hip[1] + rock
                kn = (kx + (h[0] - hx0) * 0.6, ky + (h[1] - hy0) * 0.6)
                ft = (cx + d * (foot[0] + off) + shift + d * sw * 2.2, base + foot[1] - (0.0 if near else 1.0) - lift)
                cel(draw, Limb([h, kn, ft], [1.7, 1.4, 0.7]), BTL_HORN if near else shade(BTL_HORN, 0.9), sh=None)
            if not near:
                cel(draw, Poly([R(x, y) for (x, y) in arc_pts(cx - d * 4.0, base - 9.8 + rock, 11.4, 3.4, 0, 360, 20)]), BTL_HORN, sh=None)
        sy = base - 12.0 + rock - rise
        scx = cx - d * 5.0
        # the wing under the case's rear edge, as it parts
        if part:
            cel(draw, Poly([R(x, y) for (x, y) in [(scx - d * 12.6, sy - 0.4), (scx - d * 6.0, sy - 9.0 - part), (scx - d * 13.6, sy - 3.0 - part * 1.6)]]),
                BTL_WING, sh=None, lw=0.6)
        shell_pts = _rot(arc_pts(scx, sy, 12.6, 12.6, 180, 360, 28), scx, sy, -d * (4 + part * 1.6))
        shell = Poly([R(x, y) for (x, y) in shell_pts])
        sc = R(scx, sy)
        cel(draw, shell, BTL, sh=(1.4, 1.2), hi=(0.9, 0.9),
            regions=[(_Band([shell], (0.0, -1.7)), shade(BTL, 1.3)),
                     (Poly([R(x, y) for (x, y) in _btl_gloss(scx, sy, 9.8, 9.8, 206, 262, 2.0).pts]), lit(BTL, 1.7))])
        _btl_rune(draw, *R(scx - d * 1.4, sy - 5.6), k=1.0, kind=3, lit_=glow_)
        cel(draw, Poly([R(x, y) for (x, y) in arc_pts(cx + d * 7.4, base - 13.2 + rock - rise * 0.6, 5.6, 6.2, 0, 360, 20)]), BTL_PRO,
            sh=(0.9, 0.9), hi=(0.6, 0.6))
        hx, hy = R(cx + d * 12.6, base - 9.0 + rock)
        cel(draw, Ell(hx, hy, 4.4, 4.2), BTL_DK, sh=(0.7, 0.7))
        _btl_antenna(draw, hx + d * 2.2, hy - 0.6, (hx + d * (6.6 + twitch * 0.4), hy - 2.6 - twitch * 1.2))
        horn_ang = d * (tilt + (-14.0 if p.ready else (2.0 if p.strike else 0.0)))
        fork = _btl_horn(draw, hx, hy - 3.0, d, ang=horn_ang)
        _eyes(draw, hx + d * 1.2, hx + d * 3.3, hy - 0.2, d, BTL_EYE, mood="sharp" if p.acting else "bright", skin=BTL_DK, w=3.2, h=3.6,
              lash=(20, 30, 30))
        if p.ready:
            _btl_boulder(draw, fork[0] - d * 0.4, fork[1] - 4.6, 5.0)
        elif p.strike:
            _puff(draw, hx + d * 5.6, base - 2.0, 2.6, BTL_DUST, drift=d * 1.0)
            _puff(draw, hx - d * 2.0, base - 1.4, 2.0, BTL_DUST, drift=-d * 1.0)
            # flung: ahead and up, clear of the horn's fork
            bx, by = cx + d * 20.4, base - 30.0
            _btl_boulder(draw, bx, by, 4.2, spin)
        return

    if back:
        # walking away: the horn's fork and the pronotum beyond the shell, the two wing cases meeting
        # down the middle, parting a little at the top of a breath
        for i, (hip, knee, foot) in enumerate(_BTL_LEGS_FRONT[::-1]):
            foot = (foot[0], _BTL_LEGS_FRONT[i][2][1])
            knee = (knee[0], _BTL_LEGS_FRONT[i][1][1])
            for s in (-1, 1):
                leg(hip, knee, foot, s, (1 if (i + (s > 0)) % 2 else -1), near=i > 0)
        up = 2.0 if p.ready else (-1.2 if p.strike else 0.0)
        if p.strike:
            # flung away up the screen: the boulder small beyond it, its grit trailing back toward us
            _btl_flung(draw, cx + 9.0, base - 41.0, -66.0, 3.6)
            _btl_boulder(draw, cx + 9.0, base - 41.0, 3.6, spin)
            _puff(draw, cx - 3.4, base - 33.6, 2.2, BTL_DUST, drift=-1.0)
        fork = _btl_horn(draw, cx, base - 11.6 + rock - up, 0, back=True, ang=(-10.0 if p.strike else 0.0), k=(0.8 if p.strike else 1.0))
        if p.ready:
            _btl_boulder(draw, fork[0], fork[1] - 3.6, 5.0)
        cel(draw, Ell(cx, base - 23.4 + rock - up * 0.5, 9.4, 5.8), BTL_PRO, sh=(1.0, 0.8), hi=(0.6, 0.6))
        sy = base - 14.2 + rock - rise
        if part:
            cel(draw, Poly([(cx - 1.0, sy - 9.4), (cx - 2.6 - part * 1.6, sy + 2.0), (cx, sy + 9.0), (cx + 2.6 + part * 1.6, sy + 2.0),
                            (cx + 1.0, sy - 9.4)]), BTL_WING, sh=None, lw=0.6)
        for s in (-1, 1):
            # each wing case its own half, parting from the other at its rear
            half = Poly(_rot(arc_pts(cx, sy, 13.0, 11.6, 90, 270, 20) if s < 0 else arc_pts(cx, sy, 13.0, 11.6, -90, 90, 20),
                             cx, sy - 11.0, -s * part * 2.4))
            cel(draw, half, BTL, sh=(1.6, 1.4) if s < 0 else (0.6, 1.4), hi=(0.9, 0.9) if s < 0 else (0.0, 0.9),
                regions=[(_btl_gloss(cx, sy, 10.6, 9.2, 196, 252, 2.0), lit(BTL, 1.7))] if s < 0 else
                [(_btl_gloss(cx, sy, 10.6, 9.2, 292, 318, 1.6), lit(BTL, 1.2))])
            rx, ry = _rot([(cx + s * 6.2, sy + 1.4)], cx, sy - 11.0, -s * part * 2.4)[0]
            _btl_rune(draw, rx, ry, k=0.95, kind=3, lit_=glow_)
        cel(draw, Poly([(cx - 2.4, sy - 11.0), (cx + 2.4, sy - 11.0), (cx, sy - 6.8)]), BTL_PRO, sh=None)
        return

    # head-on: the wing cases highest and furthest, the pronotum before them, the head lowest and
    # nearest, the horn standing over all three; the boulder balanced on its fork, then flung at us
    for i, (hip, knee, foot) in enumerate(_BTL_LEGS_FRONT):
        for s in (-1, 1):
            leg(hip, knee, foot, s, (1 if (i + (s > 0)) % 2 else -1), near=i > 0)
    up = -1.4 if p.strike else (0.8 if p.ready else 0.0)
    sy = base - 16.6 + rock - rise - (1.6 if p.strike else 0.0)
    cel(draw, Ell(cx, sy, 12.8, 11.4), BTL, sh=(1.6, 1.4), hi=(0.9, 0.9),
        regions=[(_btl_gloss(cx, sy, 10.4, 9.0, 198, 250, 2.0), lit(BTL, 1.7))])
    cel(draw, Ell(cx, base - 11.4 + rock - rise * 0.6, 10.0, 6.8), BTL_PRO, sh=(1.2, 1.0), hi=(0.7, 0.7))
    _btl_rune(draw, cx + 5.6, base - 12.4 + rock - rise * 0.6, k=0.9, kind=3, lit_=glow_)
    hx, hy = cx, base - 7.0 + rock - up
    for s in (-1, 1):
        _btl_antenna(draw, hx + s * 3.6, hy - 2.6, (hx + s * (7.6 + twitch * 0.5), hy - 5.6 - twitch * (1.2 if s > 0 else 0.6)))
    cel(draw, Ell(hx, hy, 6.6, 4.8), BTL_DK, sh=(0.8, 0.8))
    fork = _btl_horn(draw, hx, hy - 4.2, 0, k=(0.55 if p.strike else 1.0))
    _eyes(draw, hx - 3.4, hx + 3.4, hy + 0.1, 0, BTL_EYE, mood="sharp" if p.acting else "bright", skin=BTL_DK, w=3.4, h=3.8, lash=(20, 30, 30))
    if p.ready:
        _btl_boulder(draw, fork[0], fork[1] - 4.0, 5.2)
    elif p.strike:
        # flung at the camera, off to one side and low: big, the dust where the horn struck
        _puff(draw, cx - 9.6, base - 1.8, 2.6, BTL_DUST, drift=-1.0)
        _btl_flung(draw, cx + 15.0, base - 13.0, 40.0, 6.4)
        _btl_boulder(draw, cx + 15.0, base - 13.0, 6.4, spin)


# ===================================================================
# TREANT (80) -- a walking tree: a stern face carved in the bark under a dark crown in
# blossom, branch arms in leaf, root legs, moss down its back
# ===================================================================

# The crown is a darker, bluer green than the Meadow's grass (the old one was the grass's own
# colour, and on it the tree lost its top), its sunlit clumps the old green; the bark is a step
# darker than the Lagoon's boardwalk. Its one mark is a druid's: a ward carved in its bark, lit from
# inside in a spring green (on its chest under the mouth, on its back over the knot hole). Standing,
# the wind is in it: the crown leans and its clumps stir, the branch arms sway and the leaves at
# their ends turn, the lights in its eyes flicker. To attack it draws a branch back over its
# shoulder, the crown leaning away ("ready"), then lashes it out, the limb reaching long, a thorn
# flung off its end as the game flies it (a spike of brown wood, a leaf at its tail, green at its
# point) and leaves shaken loose ("strike").
BARK = (132, 90, 58)
BARK_DK = (92, 62, 44)
LEAVES = (62, 138, 74)
LEAVES_LT = (108, 186, 84)
MOSS = (124, 158, 72)
BLOSSOM = (255, 150, 174)
TREANT_EYE = (250, 230, 110)
TREANT_WARD = (196, 255, 120)       # the ward's light
TREANT_THORN = (110, 80, 42)        # the thorn as the game flies it: brown wood...
TREANT_THORN_TIP = (158, 219, 102)  # ...green at its point...
TREANT_THORN_LEAF = (78, 158, 56)   # ...a leaf at its tail
TREANT_FLASH = (214, 255, 150)      # the flash as it leaves the branch: a pale spring green, rimmed deep


def _tre_leaves(draw, x, y, angs, flip, near=True):
    """A tuft of pointed leaves fanning from the end of a branch (`flip` mirrors the fan)."""
    for i, a in enumerate(angs):
        col = LEAVES_LT if i % 2 == 0 else LEAVES
        leaf(draw, x, y, a if flip > 0 else 180.0 - a, 5.2, 3.2, col if near else shade(col, 0.8), vein=False)


def _tre_root_leg(top, ankle, toes, ground, w=4.4):
    """A root for a leg: a stump from the trunk down to `ankle`, splitting into root toes that
    reach `toes` units along the ground either way and forward."""
    ax, ay = ankle
    return [Limb([top, ankle], [w, w * 0.72])] + [Limb([(ax, ay - 0.4), (ax + u, ground - v)], [1.8, 0.6]) for (u, v) in toes]


def _tre_canopy(draw, x, cy, stir=0.0, lean=0.0):
    """The crown: one dark mass of foliage, the clumps toward the light picked out, three
    blossoms. The same from every side: the light is always upper left. `stir` moves its clumps
    a little against one another in the wind, `lean` carries its top over."""
    def at(u, v, k=1.0):
        return x + u + lean * (-v) / 10.0 + stir * k, cy + v

    parts = [Ell(*at(0, 0), 13.6, 8.6), Ell(*at(-9.4, 3.2, -0.4), 6.2, 5.2), Ell(*at(9.4, 3.2, 0.6), 6.2, 5.2),
             Ell(*at(-5.0, -6.0, 0.8), 6.6, 5.2), Ell(*at(5.6, -5.4, 1.2), 6.2, 5.0), Ell(*at(0, 5.0, -0.3), 6.0, 4.4)]
    clumps = [Ell(*at(-6.4, -6.8, 1.0), 4.6, 3.0), Ell(*at(4.2, -6.2, 1.4), 4.0, 2.6), Ell(*at(-10.4, 1.4, -0.2), 3.4, 2.4),
              Ell(*at(-1.0, 0.2, 0.5), 4.4, 2.6)]
    blob(draw, parts, LEAVES, sh=(1.6, 1.4), regions=[(c, LEAVES_LT) for c in clumps])
    for (u, v, k) in ((-7.0, 3.6, 0.0), (5.6, -1.6, 1.0), (1.4, 5.6, 0.4)):
        bx, by = at(u, v, k)
        cel(draw, Ell(bx, by, 1.9, 1.9), BLOSSOM, sh=None, lw=0.5)
        Ell(bx - 0.2, by - 0.2, 0.8, 0.8).draw(draw, fill=(255, 232, 160))


def _tre_eye(draw, ex, ey, k=1.0, flick=0.0):
    """A hollow in the bark with a light burning in it (`flick` makes the light flare)."""
    Ell(ex, ey, 2.7 * k, 2.9).draw(draw, fill=VOID)
    Ell(ex, ey + 0.4, (1.6 + 0.3 * flick) * k, 1.7 + 0.3 * flick).draw(draw, fill=TREANT_EYE)
    Ell(ex - 0.4 * k, ey, 0.7 * k, 0.7).draw(draw, fill=(255, 250, 206))


def _tre_ward(draw, x, y, k=1.0, lit_=0.0):
    """The druid's ward carved in the bark: a groove, lit from inside."""
    _glow(draw, x, y, (2.8 + 0.8 * lit_) * k, TREANT_WARD, strength=0.55 + 0.4 * lit_)
    pts = [(0.0, -1.5), (1.1, -0.2), (0.0, 1.5), (-1.1, -0.2), (0.0, -1.5)]
    stroke(draw, [(x + u * k * 1.3, y + v * k * 1.3) for (u, v) in pts], 0.9, shade(BARK_DK, 1.0))
    stroke(draw, [(x + u * k * 1.3, y + v * k * 1.3) for (u, v) in pts], 0.55, TREANT_WARD)
    stroke(draw, [(x, y - 1.9 * k), (x, y + 1.9 * k)], 0.55, TREANT_WARD)


def _tre_thorn(draw, x, y, ang, k=1.0):
    """The thorn as the game flies it, its point at (x, y) along `ang`: a spike of wood, two barbs,
    a leaf at its tail, green at its point."""
    def T(pts):
        return xform([(u * k, v * k) for (u, v) in pts], x, y, ang)
    cel(draw, Poly(T([(-3.6, -1.4), (-6.4, -3.2), (-8.4, -2.6), (-7.6, -0.6)])), TREANT_THORN_LEAF, sh=None, lw=0.5)
    cel(draw, Poly(T([(-7.2, -0.9), (-3.0, -1.0), (0.0, 0.0), (-3.0, 1.0), (-7.2, 0.9)])), TREANT_THORN, sh=None, lw=0.6)
    for (u, s) in ((-4.6, -1), (-2.6, 1)):
        cel(draw, Poly(T([(u - 0.8, s * 0.7), (u + 0.6, s * 2.4), (u + 0.6, s * 0.6)])), TREANT_THORN, sh=None, lw=0.5)
    Poly(T([(-1.8, -0.6), (0.0, 0.0), (-1.8, 0.6)])).draw(draw, fill=TREANT_THORN_TIP)


def _tre_arm(draw, sh, el, hand, s, near=True, col=None, fan=(15.0, 65.0, 115.0), spur=True):
    """A branch arm from the shoulder to its hand of leaves, a spur off the elbow."""
    col = col or (BARK if near else shade(BARK, 0.7))
    shapes = [Limb([sh, el, hand], [2.6, 2.1, 1.5])]
    if spur:
        tip = (el[0] + s * 1.4, el[1] - 4.4)
        leaf(draw, tip[0], tip[1], -90.0 + s * 35.0, 4.2, 2.8, LEAVES_LT if near else shade(LEAVES_LT, 0.8), vein=False)
        shapes.append(Limb([el, tip], [1.1, 0.5]))
    blob(draw, shapes, col, sh=(0.6, 0.6))
    _tre_leaves(draw, hand[0], hand[1], fan, s, near)


def _tre_shaken(draw, pts):
    """Leaves shaken loose by the blow, tumbling."""
    for (x, y, a) in pts:
        leaf(draw, x, y, a, 3.6, 2.2, LEAVES_LT, vein=False)


def draw_treant(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    t = p.t if p.idle else 0
    b = p.breath
    gust = (0.0, 0.6, 1.2)[t]                     # the wind in it, standing
    sway = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else gust
    lean = (-1.6 if p.ready else (1.8 if p.strike else 0.0))
    top = base - 31.0
    ground = base
    crown_x, crown_y = cx - d * 1.6 + sway * 0.5 + d * lean, base - 36.0 - 0.4 * b
    stir = gust * 0.6
    flick = (0.0, 1.0, 0.4)[t] + (1.0 if p.acting else 0.0)
    ward = (0.0, 0.5, 1.0)[t] + (1.0 if p.strike else 0.0)
    if d:
        def u(k):
            return cx + d * k

        sw = ph * 3.2
        toes = ((d * 4.4, 0.9), (d * 1.6, 0.3), (-d * 3.4, 0.9))
        dark = shade(BARK, 0.7)
        # the far arm behind the trunk: swinging with the walk, held forward to balance the blow
        if p.acting:
            hand = (u(8.6), base - 17.0) if p.ready else (u(-11.4), base - 15.0)
            el = (u(4.4), base - 19.4) if p.ready else (u(-8.4), base - 18.2)
        else:
            hand = (u(-12.6 + sw * 1.0 + gust * 0.4), base - 12.8 - gust * 0.5)
            el = (u(-9.4 + sw * 0.4), base - 17.2)
        cel(draw, Limb([(u(-3.0), base - 20.0), el, hand], [2.4, 1.9, 1.4]), dark, sh=None)
        _tre_leaves(draw, hand[0], hand[1], (20.0 + gust * 8, 70.0, 120.0 - gust * 8), d if p.ready else -d, near=False)
        lift = 1.2 if sw > 0 else 0.0
        blob(draw, _tre_root_leg((u(-2.4 - sw * 0.3), base - 9.5), (u(-2.4 - sw), base - 3.6 - lift), toes, ground - 0.6 - lift, 4.0), dark, sh=None)
        # the trunk: the brow, a broken branch for a nose and the near root are one mass with it
        lift = 1.2 if sw < 0 else 0.0
        tl = lean * 0.6                           # the trunk's top leans with the crown
        trunk = Poly([(u(-6.6) + d * tl, top), (u(5.6) + d * tl, top), (u(6.2) + d * tl * 0.7, base - 21.0), (u(6.0), base - 13.0),
                      (u(6.6), base - 7.6), (u(4.0), base - 6.4), (u(-5.0), base - 6.4), (u(-7.6), base - 8.0), (u(-7.2), base - 15.0),
                      (u(-6.6) + d * tl * 0.7, base - 24.0)])
        mass = [trunk, Limb([(u(5.0) + d * tl * 0.7, base - 19.0), (u(9.8) + d * tl * 0.7, base - 20.0)], [1.7, 1.1])] + \
            _tre_root_leg((u(1.4 + sw * 0.3), base - 9.5), (u(1.4 + sw), base - 3.0 - lift), toes, ground - lift, 4.2)
        grooves = [(Limb([(u(-3.6) + d * tl, base - 27.0), (u(-4.4), base - 20.0), (u(-4.0), base - 12.0)], [0.5, 0.9, 0.5]), BARK_DK),
                   (Limb([(u(2.2), base - 13.0), (u(3.0), base - 9.0), (u(2.0 + sw), base - 4.0 - lift)], [0.5, 0.9, 0.5]), BARK_DK)]
        moss = [(Ell(u(-5.4) + d * tl, base - 27.4, 3.6, 3.6), MOSS), (Ell(u(-6.2), base - 22.6, 2.6, 2.8), MOSS)]
        blob(draw, mass, BARK, sh=(1.8, 1.0), regions=[(_Band(mass, (1.1, 0.2)), lit(BARK, 0.8))] + grooves + _coat(mass, moss, (1.8, 1.0)))
        _tre_ward(draw, u(-2.0), base - 15.2, 0.9, ward)
        _tre_eye(draw, u(3.4) + d * tl * 0.8, base - 22.8, 0.9, flick)
        brow = 0.8 if p.acting else 0.0
        cel(draw, Poly([(u(1.0) + d * tl, base - 26.6), (u(8.4) + d * tl, base - 24.8 + brow), (u(8.2) + d * tl, base - 22.8 + brow),
                        (u(1.8) + d * tl, base - 24.6)]), lit(BARK, 0.5), sh=(0.0, 0.6))
        gape = 1.4 if p.strike else (0.6 if p.ready else 0.0)
        Poly([(u(6.8), base - 16.4 - gape * 0.4), (u(2.0), base - 15.8 - gape * 0.4), (u(3.2), base - 13.8 + gape), (u(6.6), base - 14.2 + gape)]).draw(
            draw, fill=VOID)
        _tre_canopy(draw, crown_x, crown_y, stir, lean=d * lean * 0.6)
        # the near arm: hanging forward and swinging, drawn back over its shoulder, or lashed out long
        sh = (u(-1.6) + d * tl * 0.6, base - 21.0)
        if p.ready:
            el, hand = (u(-6.4), base - 25.4), (u(-11.6), base - 31.6)
            _tre_arm(draw, sh, el, hand, -d, fan=(40.0, 90.0, 140.0), spur=False)
        elif p.strike:
            # lashed out low and long, under the face
            el, hand = (u(3.6), base - 11.4), (u(10.6), base - 11.8)
            _tre_arm(draw, sh, el, hand, d, fan=(-60.0, 50.0, 100.0), spur=False)
            _tre_thorn(draw, u(23.6), base - 14.6, -12.0 if d > 0 else 192.0, 1.0)
            _tre_shaken(draw, [(u(10.0), base - 29.4, -40.0 * d), (u(17.6), base - 4.6, 200.0), (u(-2.0), base - 33.6, 160.0)])
        else:
            el, hand = (u(2.4 - sw * 0.4), base - 12.8 + gust * 0.2), (u(8.4 - sw * 1.0 + gust * 0.3), base - 10.8 - gust * 0.4)
            blob(draw, [Limb([(u(-1.6), base - 21.0), el, hand], [2.5, 2.0, 1.5]), Limb([el, (el[0] - d * 3.0, el[1] + 2.4)], [1.1, 0.5])],
                 lit(BARK, 0.5), sh=(0.6, 0.6))
            _tre_leaves(draw, hand[0], hand[1], (20.0 + gust * 10.0, 70.0, 120.0 - gust * 6.0), d)
        return
    # head-on and from behind: branch arms out to the sides, each with a spur at the elbow and a
    # tuft of leaves for a hand; the trunk flares at the hips and splits into two root legs
    T = 1 if not back else -1                     # the arm it throws with: its right (the screen's left head-on)
    T = -T

    def arm_spec(s):
        a = sway * s * 1.2 if p.kind == "walk" else gust * (0.8 if s > 0 else -0.5)
        if p.ready and s == T:
            # drawn back up beside the crown, past its edge, to throw
            return (cx + s * 6.4, base - 22.6), (cx + s * 14.4, base - 26.0), (cx + s * 19.4, base - 33.4), (-40.0, 10.0, 60.0)
        if p.strike and s == T:
            if back:
                # from behind: flung out past the crown on its side, where it shows
                return (cx + s * 6.4, base - 22.6), (cx + s * 13.4, base - 27.6), (cx + s * 18.6, base - 36.6), (-50.0, 0.0, 50.0)
            # lashed out toward us, its leaves fanned
            return (cx + s * 6.4, base - 22.6), (cx + s * 12.6, base - 20.6), (cx + s * 15.6, base - 15.4), (40.0, 90.0, 140.0)
        if p.acting:
            # the other arm braced out
            return (cx + s * 6.4, base - 22.6), (cx + s * 12.8, base - 22.6), (cx + s * 16.2, base - 18.8), (15.0, 65.0, 115.0)
        return (cx + s * 6.4, base - 22.6), (cx + s * 12.4, base - 21.4 + a), (cx + s * 15.6, base - 15.8 + a), \
            (15.0 + gust * 8.0, 65.0, 115.0 - gust * 6.0)

    def arm(s):
        S, E, H, fan = arm_spec(s)
        _tre_arm(draw, S, E, H, s, fan=fan, spur=not (p.acting and s == T))

    if back and p.strike:
        # the thorn flies away from us, small, beyond the crown on its side
        _tre_thorn(draw, cx + T * 15.6, base - 49.0, -90.0 + T * 20.0, 0.8)
    for s in (-1, 1):
        if not (p.ready and s == T):
            arm(s)
    tl = lean * 0.5
    trunk = Poly([(cx - 7.2, top), (cx + 7.2, top), (cx + 6.8, base - 21.0), (cx + 7.4, base - 14.0), (cx + 9.2, base - 8.0), (cx + 8.0, base - 6.2),
                  (cx, base - 7.4), (cx - 8.0, base - 6.2), (cx - 9.2, base - 8.0), (cx - 7.4, base - 14.0), (cx - 6.8, base - 21.0)])
    mass = [trunk]
    lifts = {}
    for s in (-1, 1):
        lifts[s] = 1.4 if ph * s < 0 else 0.0
        mass += _tre_root_leg((cx + s * 4.6, base - 9.5), (cx + s * 5.8, base - 3.0 - lifts[s]), ((s * 4.0, 0.9), (s * 0.6, 0.3), (-s * 3.2, 0.9)),
                              ground - lifts[s], 4.6)
    grooves = [(Limb([(cx - 4.4, base - 14.0), (cx - 5.4, base - 9.0), (cx - 5.6, base - 4.0 - lifts[-1])], [0.5, 0.9, 0.5]), BARK_DK),
               (Limb([(cx + 3.6, base - 13.0), (cx + 4.8, base - 9.0), (cx + 5.8, base - 4.0 - lifts[1])], [0.5, 0.9, 0.5]), BARK_DK)]
    rim = [(_Band(mass, (1.1, 0.2)), lit(BARK, 0.8))]
    crown_y += (1.4 if p.ready else (-0.6 if p.strike else 0.0))
    if back:
        # from behind: moss hanging down from under the crown, a knot hole, the ward over it, the bark's grooves
        moss = [(Ell(cx - 3.4, base - 27.6, 6.0, 3.8), MOSS), (Ell(cx + 2.6, base - 24.4, 4.4, 3.2), MOSS), (Ell(cx - 5.8, base - 22.4, 3.2, 2.8), MOSS),
                (Ell(cx + 6.4, base - 28.0, 3.2, 2.8), MOSS)]
        grooves.append((Limb([(cx - 1.6, base - 13.0), (cx - 0.8, base - 9.0)], [0.5, 0.8]), BARK_DK))
        blob(draw, mass, BARK, sh=(1.8, 1.0), regions=rim + grooves + _coat(mass, moss, (1.8, 1.0)))
        cel(draw, Ell(cx + 2.6, base - 13.6, 2.6, 2.9), BARK_DK, sh=None, line_color=ink(BARK))
        Ell(cx + 2.8, base - 13.4, 1.4, 1.7).draw(draw, fill=VOID)
        _tre_ward(draw, cx - 2.2, base - 18.6, 1.1, ward)
        _tre_canopy(draw, crown_x + T * tl, crown_y, stir, lean=T * lean * 0.5)
        if p.ready:
            arm(T)
        return
    grooves += [(Limb([(cx - 5.6, base - 30.0), (cx - 5.8, base - 27.0)], [0.6, 0.4]), BARK_DK),
                (Limb([(cx + 5.4, base - 21.0), (cx + 5.8, base - 16.0)], [0.4, 0.7]), BARK_DK)]
    blob(draw, mass, BARK, sh=(1.8, 1.0), regions=rim + grooves)
    # the face: two hollows with a light in each under heavy brows, a knot for a nose, a mouth
    # turned down at the corners (and open in a roar as it throws)
    brow = 1.0 if p.acting else 0.0
    for s in (-1, 1):
        _tre_eye(draw, cx + s * 3.7, base - 22.6, flick=flick)
        cel(draw, Poly([(cx + s * 0.5, base - 23.4 + brow * 0.6), (cx + s * 0.9, base - 25.6 + brow * 0.6), (cx + s * 7.5, base - 27.6),
                        (cx + s * 7.5, base - 25.4)]), lit(BARK, 0.5), sh=(0.0, 0.6))
    cel(draw, Poly([(cx - 0.9, base - 21.8), (cx + 0.9, base - 21.8), (cx + 1.9, base - 18.4), (cx - 1.9, base - 18.4)]), lit(BARK, 0.5), sh=(0.5, 0.3))
    gape = 1.8 if p.strike else (0.8 if p.ready else 0.0)
    Poly([(cx - 4.4, base - 15.0), (cx - 2.6, base - 16.8), (cx + 2.6, base - 16.8), (cx + 4.4, base - 15.0), (cx + 2.4, base - 14.6 + gape),
          (cx - 2.4, base - 14.6 + gape)]).draw(draw, fill=VOID)
    _tre_ward(draw, cx, base - 10.8, 1.0, ward)
    _tre_canopy(draw, crown_x, crown_y, stir)
    if p.ready:
        arm(T)
    if p.strike:
        # the thorn flung at us, off to its side and low, the flash where it left the branch
        H = arm_spec(T)[2]
        _burst(draw, H[0] + T * 1.0, H[1] + 1.6, 4.4, TREANT_FLASH, points=6, rot=0.0, rim=shade(LEAVES, 1.2), fat=1.4)
        _tre_thorn(draw, cx + T * 20.6, base - 1.2, 90.0 - T * 22.0, 1.0)
        _tre_shaken(draw, [(cx + T * 19.4, base - 24.6, 30.0), (cx - T * 16.6, base - 30.4, 150.0)])


# ===================================================================
# PHOENIX (81) -- a bird of fire: flame crest, blazing wings, long tail
# ===================================================================

# A bird made of fire, drawn on the dark of its own flames: every tongue of it is a deep crimson
# outside, orange within and gold at its heart, with only a little white at the very core (a glow
# laid over a pale ground burns out to white, and fire that is all yellow is a chick). Its wings
# are fans of flame-feathers, its crest three tongues, its tail three long quills each opening
# into a flame. Its one piece of gear is a torc of pale gold at its throat, set with a stone of
# cold blue that no fire melts. It hovers: standing, it rises and sinks on slow beats of its
# wings, its flames flicker, sparks wink about it. To attack it folds its wings forward round a
# fireball gathering at its breast ("ready"), then flings them wide and throws the fireball as the
# game flies it, a ball of fire with flames streaming back ("strike").
PHX = (240, 96, 44)
PHX_RED = (212, 50, 38)
PHX_DEEP = (150, 28, 34)            # the dark of its own flames: every tongue's outer edge
PHX_GOLD = (255, 196, 60)
PHX_CORE = (255, 240, 170)
PHX_TONGUE = (PHX_RED, (250, 118, 44), (255, 196, 70))       # a feather of flame: no white in it
PHX_EYE = (120, 30, 20)
PHX_TORC = (255, 226, 140)
PHX_STONE = (64, 196, 236)
PHX_BOLT = ((220, 60, 30), (255, 140, 30), (255, 236, 150))  # the fireball as the game flies it (1, 0.5, 0.1)


def _phx_tongue(draw, x, y, ang, w, h, near=True, back=False, sway=0.0):
    """One feather of flame standing on (x, y) and pointing along `ang` (90 is straight down): a
    deep crimson edge, orange within, a gold heart (none from behind, where its back is darker)."""
    dim = (lambda c: c) if near else (lambda c: shade(c, 0.7))
    tones = ((1.0, 1.0, PHX_RED), (0.66, 0.68, PHX_TONGUE[1])) if back else \
        ((1.0, 1.0, PHX_RED), (0.66, 0.68, PHX_TONGUE[1]), (0.34, 0.38, PHX_TONGUE[2]))
    for i, (kw, kh, col) in enumerate(tones):
        shape = Poly(_rot(flame_pts(x, y, w * kw, h * kh, sway * kh, -1.0 if i == 1 else 1.0), x, y, ang + 90.0))
        if i == 0:
            cel(draw, shape, dim(col), sh=None, line_color=dim(PHX_DEEP), lw=0.8)
        else:
            shape.draw(draw, fill=dim(col))


def _phx_fan(draw, sx, sy, s, lead, step=17.0, k=1.0, near=True, back=False, sway=0.0, n=5):
    """A wing of fire: `n` feathers of flame fanned from the shoulder (sx, sy) out to side `s`,
    the first (the longest) at `lead` degrees (0 straight out, negative up), each after it `step`
    further round and shorter. Drawn from the last to the first, so the leading feather is over."""
    for i in range(n - 1, -1, -1):
        a = lead + i * step
        aa = a if s > 0 else 180.0 - a
        r0 = 1.2 + i * 0.9
        x = sx + math.cos(math.radians(aa)) * r0
        y = sy + math.sin(math.radians(aa)) * r0
        _phx_tongue(draw, x, y, aa, (5.4 - i * 0.35) * k, (14.6 - i * 1.5) * k, near, back, sway * (1 if i % 2 else -1) * s)


def _phx_plume(draw, pts, w, h, near=True, sway=0.0):
    """A tail plume: a quill of fire that opens into a tongue of flame `h` long at its end."""
    n = len(pts) - 1
    cel(draw, Limb(pts, [1.9 - 0.5 * i / n for i in range(n + 1)]), PHX_RED if near else shade(PHX_RED, 0.75), sh=None,
        line_color=PHX_DEEP, lw=0.8)
    Limb(pts, [0.7] * (n + 1)).draw(draw, fill=PHX_GOLD if near else shade(PHX_GOLD, 0.8))
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    _phx_tongue(draw, x1 - math.cos(math.radians(ang)) * 1.2, y1 - math.sin(math.radians(ang)) * 1.2, ang, w, h, near, sway=sway)


def _phx_crest(draw, hx, hy, d, sway, back=False):
    """The crest: three tongues off the crown, swept back as it flies (a tall one in the middle
    head-on)."""
    if d:
        _phx_tongue(draw, hx - d * 5.6, hy + 3.4, 180.0 - d * 0.0 if d > 0 else 0.0, 4.4, 7.0, sway=sway * d)
        for (u, v, w, h, a) in ((-5.4, 1.0, 5.6, 9.0, -150.0), (-2.6, -3.0, 7.4, 14.0, -128.0), (0.6, -5.4, 6.0, 10.0, -104.0)):
            _phx_tongue(draw, hx + d * u, hy + v, a if d > 0 else -180.0 - a, w, h, sway=sway * d)
        return
    for s in (-1, 1):
        # a tongue licking up off each cheek, so the head is fire and not a ball
        _phx_tongue(draw, hx + s * 6.2, hy + 0.6, -90.0 + s * 52.0, 4.6, 7.4, sway=sway * s)
    for (u, w, h, a) in ((-3.8, 5.6, 9.4, -112.0), (3.8, 5.6, 9.4, -68.0), (0.0, 7.6, 16.0, -90.0)):
        _phx_tongue(draw, hx + u, hy - 4.6 + abs(u) * 0.2, a, w, h, back=False, sway=sway)


def _phx_torc(draw, x, y, w, d=0, back=False):
    """The torc at its throat: a curve of pale gold, the cold stone in its middle (its clasp at the
    nape from behind)."""
    if d:
        stroke(draw, _bez((x - d * w, y - 2.6), (x + d * 0.4, y + 1.2), (x + d * w, y - 1.2), 6), 1.9, shade(PHX_TORC, 1.7))
        stroke(draw, _bez((x - d * w, y - 2.6), (x + d * 0.4, y + 1.2), (x + d * w, y - 1.2), 6), 1.1, PHX_TORC)
        _gem(draw, x + d * (w - 1.2), y - 0.4, 1.2, PHX_STONE)
        return
    stroke(draw, _bez((x - w, y - 1.6), (x, y + 1.8), (x + w, y - 1.6), 8), 2.0, shade(PHX_TORC, 1.7))
    stroke(draw, _bez((x - w, y - 1.6), (x, y + 1.8), (x + w, y - 1.6), 8), 1.2, PHX_TORC)
    if back:
        cel(draw, Ell(x, y + 0.2, 1.3, 1.1), PHX_TORC, sh=None, lw=0.6)
    else:
        cel(draw, Ell(x, y + 0.6, 1.9, 1.9), PHX_TORC, sh=(0.3, 0.3), lw=0.6)
        _gem(draw, x, y + 0.6, 1.35, PHX_STONE)


def _phx_body(draw, x, y, rx, ry, tilt=0.0, back=False, glow=0.0):
    """The body: an egg of flame, crimson edged, its breast gold and its heart pale (from behind its
    back a mantle of red). A fringe of short tongues licks off its lower edge."""
    for (u, k) in ((-0.55, 0.9), (0.0, 1.1), (0.55, 0.9)):
        a = math.radians(90.0 + tilt - u * 50.0)
        _phx_tongue(draw, x + math.cos(a) * rx * 0.8, y + math.sin(a) * ry * 0.8, 90.0 + tilt - u * 40.0, 4.4 * k, 6.0 * k,
                    back=back)
    body = Poly(_rot(arc_pts(x, y, rx, ry, 0, 360, 28)[:-1], x, y, tilt))
    if back:
        regions = [(Poly(_rot([(x - rx, y - ry * 0.6), (x + rx, y - ry * 0.6), (x + rx * 0.6, y + ry * 0.2), (x, y + ry * 0.7),
                                (x - rx * 0.6, y + ry * 0.2)], x, y, tilt)), PHX_RED)]
    else:
        regions = [(Poly(_rot(arc_pts(x + rx * 0.18, y + ry * 0.12, rx * 0.62, ry * 0.72, 0, 360, 20), x, y, tilt)), PHX_GOLD),
                   (Poly(_rot(arc_pts(x + rx * 0.22, y + ry * 0.22, rx * 0.3 + glow * 0.8, ry * 0.4 + glow * 0.8, 0, 360, 16), x, y, tilt)),
                    PHX_CORE)]
    cel(draw, body, PHX, sh=(1.2, 1.0), tone=PHX_RED, regions=regions, line_color=PHX_DEEP)


def _phx_fireball(draw, x, y, r, strength=1.0):
    """The fireball gathering, held in the wings: a ball of fire on a deep rim, a halo of heat
    (`strength` 0 for none: thrown, a halo round it was a bubble)."""
    if strength:
        _glow(draw, x, y, r * 2.0, PHX_GOLD, strength=0.7 * strength)
    _flare(draw, x, y, r, colors=PHX_BOLT, rim=PHX_DEEP)


def _phx_sparks(draw, pts):
    for (x, y, r) in pts:
        _sparkle(draw, x, y, r, PHX_GOLD, core=(255, 248, 210))


def _phoenix_front(draw, p, cx, base, back, frame):
    b = p.breath
    t = p.t if p.idle else 0
    sway = (0.0, 1.2, -0.8)[t] if p.idle else [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else (-1.0 if p.ready else 1.6)
    hover = 1.0 * b
    base = base - hover
    T = -1 if not back else 1                    # the side its blow goes out on
    if p.kind == "walk":
        lead = [-46.0, -66.0, -46.0, -18.0][frame]
    else:
        lead = -46.0 - (0.0, 4.0, 8.0)[t]
    hx, hy = cx, base - 27.6 + (1.6 if p.ready else (0.6 if p.strike else 0.0))
    by = base - 16.4
    tail = [(_bez((cx + s * 2.4, base - 10.6), (cx + s * 5.6, base - 9.6), (cx + s * (7.8 + sway * 0.5 * s), base - 6.8), 5), 4.6, 6.8)
            for s in (-1, 1)] + [(_bez((cx, base - 10.0), (cx + sway * 0.4, base - 8.4), (cx + sway * 0.6, base - 6.8), 4), 5.2, 8.6)]

    def wings():
        for s in (-1, 1):
            if p.ready:
                # folded forward round its breast, cradling the fire
                _phx_fan(draw, cx + s * 5.2, base - 21.4, s, 38.0, step=20.0, k=0.92, back=back, sway=sway)
            elif p.strike:
                # flung wide and high
                _phx_fan(draw, cx + s * 5.2, base - 21.4, s, -70.0, step=19.0, k=1.12, back=back, sway=sway)
            else:
                _phx_fan(draw, cx + s * 5.2, base - 21.4, s, lead, back=back, sway=sway)

    if back and p.strike:
        # the fireball flies away from us, beyond its head on the side it threw
        _flare(draw, cx + T * 13.6, base - 37.4, 3.4, colors=PHX_BOLT, rim=PHX_DEEP)
    if not back:
        for pts, w, h in tail:
            _phx_plume(draw, pts, w, h, sway=sway)
    if not p.ready or back:
        wings()
    _phx_body(draw, cx, by, 7.4 + 0.2 * b, 8.6 + 0.2 * b, back=back, glow=1.0 if p.acting else 0.0)
    if back:
        # from behind: a ridge of small tongues down its back, the tail fanned over all of it
        for (v, k) in ((-5.0, 0.8), (-1.0, 1.0), (3.0, 0.8)):
            _phx_tongue(draw, cx, by + v + 3.0, -90.0, 3.6 * k, 5.0 * k, back=True, sway=sway)
        for pts, w, h in tail:
            _phx_plume(draw, pts, w, h, sway=sway)
    else:
        for s in (-1, 1):
            cel(draw, Ell(cx + s * 3.0, base - 8.6, 1.9, 1.4), PHX_GOLD, sh=None, lw=0.7, line_color=PHX_DEEP)
    _phx_crest(draw, hx, hy, 0, sway)
    cel(draw, Ell(hx, hy, 8.4, 7.4), PHX, sh=(0.8, 0.8), hi=(0.5, 0.5), hi_tone=PHX_GOLD, tone=PHX_RED, line_color=PHX_DEEP,
        regions=[(Ell(hx, hy + 5.4, 8.0, 4.4), PHX_RED)] if back else ())
    if back:
        # the back of its head: tongues licking down over the nape from under the crest
        for (u, k) in ((-3.6, 0.8), (0.0, 1.0), (3.6, 0.8)):
            _phx_tongue(draw, hx + u, hy - 2.6 - abs(u) * 0.3, 90.0 - u * 3.0, 4.2 * k, 7.0 * k, back=True, sway=-sway)
    _phx_torc(draw, hx, hy + 7.0, 5.2, back=back)
    if t:
        _phx_sparks(draw, [(cx - 13.4, base - 31.0, 1.6)] if t == 1 else [(cx + 13.8, base - 34.0, 1.8), (cx - 11.0, base - 6.0, 1.3)])
    if back:
        if p.ready:
            # its wings folded forward round the fire, their backs to us, the light of it past its sides
            for s in (-1, 1):
                _glow(draw, cx + s * 8.6, base - 18.0, 4.2, PHX_GOLD, strength=0.8)
            wings()
        return
    if p.acting:
        cel(draw, Poly([(hx - 6.6, hy - 3.6), (hx - 1.4, hy - 1.6), (hx - 1.6, hy - 0.6), (hx - 6.4, hy - 2.4)]), PHX_DEEP, sh=None, lw=0.4)
        cel(draw, Poly([(hx + 6.6, hy - 3.6), (hx + 1.4, hy - 1.6), (hx + 1.6, hy - 0.6), (hx + 6.4, hy - 2.4)]), PHX_DEEP, sh=None, lw=0.4)
    _eyes(draw, hx - 3.7, hx + 3.7, hy - 0.4, 0, PHX_EYE, mood="sharp", skin=PHX, w=4.0, h=4.8, lash=(90, 20, 20))
    if p.strike:
        Poly([(hx - 1.6, hy + 2.6), (hx + 1.6, hy + 2.6), (hx + 1.0, hy + 6.6), (hx - 1.0, hy + 6.6)]).draw(draw, fill=PHX_DEEP)
    beak = Poly([(hx - 2.0, hy + 2.0), (hx + 2.0, hy + 2.0), (hx + 1.1, hy + 4.6), (hx, hy + 5.8), (hx - 1.1, hy + 4.6)])
    cel(draw, beak, PHX_GOLD, sh=(0.5, 0.4), line_color=PHX_DEEP)
    if p.ready:
        wings()
        _phx_fireball(draw, cx, base - 13.0, 4.2)
    elif p.strike:
        # thrown at us: the ball of fire seen end on, low and off to its side, its heart hot
        _phx_fireball(draw, cx + T * 13.4, base - 6.4, 5.0, 0.0)


def _phoenix_side(draw, p, cx, base, d, frame):
    b = p.breath
    t = p.t if p.idle else 0
    sway = (0.0, 1.2, -0.8)[t] if p.idle else [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else (-1.0 if p.ready else 1.6)
    base = base - 1.0 * b
    tilt = (-6.0 if p.ready else (26.0 if p.strike else 14.0))
    bx = cx + d * (0.6 if p.strike else 1.5) - (d * 1.2 if p.ready else 0.0)
    if p.kind == "walk":
        lead = [-62.0, -88.0, -62.0, -22.0][frame]
    else:
        lead = -62.0 - (0.0, 5.0, 10.0)[t]
    hx = bx + d * (6.5 if not p.ready else 5.0)
    hy = base - 27.5 + (2.4 if p.strike else (0.6 if p.ready else 0.0))
    sh_x, sh_y = bx - d * 0.6, base - 21.0
    # the far wing, behind it all
    if p.ready:
        _phx_fan(draw, sh_x + d * 1.4, sh_y - 0.4, d, 50.0, step=18.0, k=0.86, near=False, sway=sway)
    elif p.strike:
        _phx_fan(draw, sh_x + d * 0.6, sh_y - 1.0, -d, -96.0, step=14.0, k=1.04, near=False, sway=sway)
    else:
        _phx_fan(draw, sh_x + d * 0.6, sh_y - 1.0, -d, lead - 10.0, step=14.0, k=0.9, near=False, sway=sway)
    # the tail streaming out behind: one plume high and far, two near
    _phx_plume(draw, _bez((bx - d * 6.4, base - 15.6), (bx - d * 11.6, base - 18.0), (bx - d * 16.6, base - 15.0 + sway), 5), 4.6, 7.0, near=False, sway=sway)
    _phx_plume(draw, _bez((bx - d * 5.6, base - 12.4), (bx - d * 8.0, base - 9.4), (bx - d * 9.6, base - 6.0 - sway), 5), 4.6, 8.0, sway=sway)
    _phx_plume(draw, _bez((bx - d * 6.4, base - 13.8), (bx - d * 11.6, base - 12.8), (bx - d * 15.6, base - 8.4 + sway), 5), 5.0, 8.0, sway=sway)
    _phx_body(draw, bx - d * 0.8, base - 16.6, 8.2 + 0.2 * b, 6.8 + 0.2 * b, tilt=-d * (20.0 + tilt - 14.0), glow=1.0 if p.acting else 0.0)
    for u in (0.6, 3.2):
        cel(draw, Ell(bx + d * u, base - 9.6, 1.9, 1.4), PHX_GOLD, sh=None, lw=0.7, line_color=PHX_DEEP)
    _phx_crest(draw, hx, hy, d, sway)
    cel(draw, Ell(hx, hy, 7.6, 7.0), PHX, sh=(0.8, 0.8), hi=(0.5, 0.5), hi_tone=PHX_GOLD, tone=PHX_RED, line_color=PHX_DEEP)
    _phx_torc(draw, hx - d * 0.6, hy + 6.2, 4.2, d)
    if p.strike:
        lower = Poly([(hx + d * 5.0, hy + 2.8), (hx + d * 9.6, hy + 4.8), (hx + d * 8.6, hy + 6.0), (hx + d * 5.0, hy + 4.4)])
        cel(draw, lower, shade(PHX_GOLD, 0.8), sh=None, line_color=PHX_DEEP)
    beak = Poly([(hx + d * 5.4, hy - 1.0), (hx + d * 10.2, hy + 0.2), (hx + d * 11.4, hy + 3.4), (hx + d * 9.6, hy + 2.4), (hx + d * 5.8, hy + 3.0)])
    cel(draw, beak, PHX_GOLD, sh=(0.0, 0.7), line_color=PHX_DEEP)
    ms_eye(draw, hx + d * 2.8, hy - 0.8, 4.0, 4.6, PHX_EYE, (float(d), 0.0), "sharp", skin=PHX, side=-d, lash=(90, 20, 20))
    stroke(draw, [(hx - d * 0.6, hy - 4.6), (hx + d * 4.8, hy - 3.0 + (0.8 if p.acting else 0.0))], 1.0, PHX_DEEP)
    if t:
        _phx_sparks(draw, [(bx - d * 14.0, base - 30.0, 1.6)] if t == 1 else [(bx + d * 12.6, base - 12.0, 1.4), (bx - d * 4.0, base - 37.0, 1.8)])
    # the near wing: raised in the beat, folded forward round the fire, or flung back
    if p.ready:
        _phx_fan(draw, sh_x, sh_y + 0.6, d, 46.0, step=20.0, k=0.92, sway=sway)
        _phx_fireball(draw, hx + d * 4.6, base - 15.0, 4.0)
    elif p.strike:
        # beaten down and back, flat out behind it
        _phx_fan(draw, sh_x - d * 0.6, sh_y + 0.6, -d, -22.0, step=15.0, k=1.08, sway=sway)
        # the fireball as the game flies it, clear of the beak and below it, its flames streaming back
        _comet(draw, cx + d * 20.6, base - 12.4, 0.0 if d > 0 else 180.0, 7.6, 3.6, colors=PHX_BOLT, rim=PHX_DEEP)
    else:
        _phx_fan(draw, sh_x - d * 0.4, sh_y, -d, lead, step=15.0, sway=sway)


def draw_phoenix(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    # on the wing: up, level, down, level, the body riding the beat
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[-2, -1, -2, -3])
    if d:
        _phoenix_side(draw, p, cx, base, d, frame)
    else:
        _phoenix_front(draw, p, cx, base, back, frame)


# ===================================================================
# HYDRA (82) -- three wedge heads on long necks over a low, heavy body: purple crests and
# spines, cream throats and belly, slit gold eyes
# ===================================================================

# Kept apart from the Serpent (a slim green cobra, one hooded head, a pale chevroned belly) by its
# build as much as its heads: teal, four-legged, wide and low, a spined tail on the ground, and
# purple along every edge that faces away from the camera.
HYD = (74, 160, 138)
HYD_BELLY = (234, 222, 150)
HYD_FIN = (136, 82, 172)
HYD_EYE = (255, 200, 60)
HYD_PUPIL = (36, 28, 48)
_HYD_NECK_W = [3.5, 3.4, 3.3, 3.2, 3.1, 3.0, 2.9]
_HYD_TAIL_W = [3.8, 3.5, 3.1, 2.6, 2.0, 1.3, 0.4]


def _hyd_eye(draw, ex, ey, w, h, out, col):
    """A reptile's eye, drawn by hand (the kit's eye at this size was a white speck under a lash):
    a gold almond, a slit of a pupil, and the brow ridge coming down over it toward the snout.
    `out` is which way the outer corner lies."""
    rx, ry = w / 2.0, h / 2.0
    Ell(ex, ey, rx, ry).draw(draw, fill=HYD_EYE)
    Ell(ex, ey - ry * 0.35, rx * 0.96, ry * 0.6).draw(draw, fill=shade(HYD_EYE, 1.3))
    Ell(ex - out * rx * 0.1, ey + ry * 0.1, rx * 0.3, ry * 0.84).draw(draw, fill=HYD_PUPIL)
    Ell(ex + out * rx * 0.42, ey + ry * 0.3, 0.55, 0.55).draw(draw, fill=(255, 255, 255))
    x_in, x_out = ex - out * (rx + 0.5), ex + out * (rx + 0.7)
    Poly([(x_in, ey - ry - 0.9), (x_out, ey - ry - 0.9), (x_out, ey - ry * 0.72), (x_in, ey - ry * 0.02)]).draw(draw, fill=col)
    stroke(draw, [(x_in, ey - ry * 0.02), (x_out, ey - ry * 0.72)], 1.0, ink(col))


def _hyd_spines(draw, pts, at, out, rise, size=1.0, col=HYD_FIN):
    """Spines standing off a neck, a back or a tail that is drawn after them: at each index in `at`
    of the line `pts` a blade rooted on the line (`rise` is the limb's half-width there), leaning
    back toward the line's start, on the side `out` picks."""
    for i in at:
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        ln = math.hypot(bx - ax, by - ay) or 1.0
        tx, ty = (bx - ax) / ln, (by - ay) / ln
        nx, ny = -ty * out, tx * out
        px, py = pts[i]
        hw, h = 2.0 * size, rise + 3.4 * size
        cel(draw, Poly([(px - tx * hw, py - ty * hw), (px + nx * h - tx * hw * 0.9, py + ny * h - ty * hw * 0.9), (px + tx * hw, py + ty * hw)]),
            col, sh=None, lw=0.6)


def _hyd_plate(draw, x, y, w, h, col=HYD_FIN):
    """A spine seen from behind, standing on the back at (x, y)."""
    cel(draw, Poly([(x - w, y + 1.0), (x + 0.3, y - h), (x + w, y + 1.0)]), col, sh=(0.5, 0.0), lw=0.6)


def _hyd_foot(draw, x, y, col, d=0, toes=True):
    """A broad three-toed foot, flat on the ground (its claws used to hang under it)."""
    if d:
        shapes = [Ell(x + d * 1.0, y, 3.4, 1.8), Ell(x + d * 3.6, y + 0.5, 1.5, 1.2)]
    elif toes:
        shapes = [Ell(x, y, 3.3, 1.8), Ell(x - 2.5, y + 0.5, 1.5, 1.3), Ell(x + 2.5, y + 0.5, 1.5, 1.3)]
    else:
        shapes = [Ell(x, y, 3.3, 1.8)]
    blob(draw, shapes, col, sh=(0.0, 0.6))


def _hyd_skull(x, y, k):
    """A head seen head-on or from behind: a wedge, broad across the brow, narrowing to a blunt snout."""
    return Poly(arc_pts(x, y - 0.4 * k, 5.6 * k, 4.4 * k, 180, 360, 14)
                + _bez((x + 5.6 * k, y - 0.4 * k), (x + 5.2 * k, y + 4.6 * k), (x + 2.2 * k, y + 5.2 * k), 5)[1:]
                + _bez((x - 2.2 * k, y + 5.2 * k), (x - 5.2 * k, y + 4.6 * k), (x - 5.6 * k, y - 0.4 * k), 5)[:-1])


from sprite_base import slash as _slash, zigzag as _zigzag  # noqa: E402  (the Mantis's cut, the Jellyfish's current)

# Its one piece of gear: a band of pale gold carved round each neck under the head (three heads, one
# mark), which also says where each head ends and its neck begins. And what it spits, as the game flies
# its venom bolt (0.6, 0.92, 0.28): three globs of acid green braided together, ringed in a deep green.
HYD_DK = (50, 116, 110)           # the dark stripe down its back, seen from behind
HYD_GOLD = (236, 170, 54)
HYD_MOUTH = (128, 30, 52)
HYD_VENOM = ((118, 212, 58), (170, 238, 86), (238, 255, 196))
HYD_VENOM_RIM = (12, 70, 48)


def _hyd_head(draw, x, y, d, k=1.0, col=HYD, gape=0.0, tongue=0.0, back=False, glare=False, drip=False):
    """One head: head-on (d 0), in profile (d -1 or +1), or from behind (`back`): a crest behind the
    skull, a gold eye under a heavy brow, nostrils, a fang or two. `gape` drops the jaw (0 shut, 1
    wide), `tongue` puts the forked tongue out that far, `glare` narrows the eye, `drip` beads venom
    on the fangs."""
    near = col == HYD
    fin = HYD_FIN if near else shade(HYD_FIN, 0.7)
    belly = HYD_BELLY if near else shade(HYD_BELLY, 0.7)
    line = ink(col)
    if back:
        # the back of the skull, a dark stripe down it, the crest standing on it
        sk = _hyd_skull(x, y, k)
        cel(draw, sk, col, sh=(0.7, 0.7), hi=(0.5, 0.5), regions=[(Limb([(x, y - 4.8 * k), (x, y + 5.0 * k)], [1.5 * k, 1.1 * k]), HYD_DK)])
        cel(draw, Poly([(x - 2.4 * k, y - 1.6 * k), (x + 0.3 * k, y - 9.4 * k), (x + 2.4 * k, y - 1.6 * k)]), fin, sh=(0.5, 0.0), lw=0.6)
        return
    if d:
        cel(draw, Poly([(x + d * 0.6 * k, y - 3.4 * k), (x - d * 6.8 * k, y - 6.6 * k), (x - d * 4.4 * k, y - 0.4 * k)]), fin, sh=None, lw=0.6)
        if gape:
            # the jaw dropped from its hinge, the mouth open between the jaws
            a = math.radians(30.0 * gape)
            ca, sa = math.cos(a), math.sin(a)
            hx0, hy0 = x + d * 0.8 * k, y + 2.4 * k

            def J(u, v):
                return (hx0 + d * (u * ca - v * sa) * k, hy0 + (u * sa + v * ca) * k)
            Poly([(x + d * 0.2 * k, y + 1.2 * k), (x + d * 9.8 * k, y + 2.0 * k), J(8.8, 0.4), J(1.0, 1.6)]).draw(draw, fill=HYD_MOUTH)
            cel(draw, Limb([J(0.4, 1.0), J(4.6, 1.3), J(8.6, 0.9)], [1.9 * k, 1.6 * k, 1.0 * k]), belly, sh=(0.0, 0.4), line_color=line, lw=0.7)
            Poly([J(6.2, 0.1), J(7.4, 0.1), J(6.9, -1.6)]).draw(draw, fill=TOOTH)
            skull = [Ell(x, y, 5.2 * k, 4.4 * k), Ell(x + d * 5.2 * k, y + 0.9 * k, 4.6 * k, 2.5 * k)]
        else:
            skull = [Ell(x, y, 5.2 * k, 4.4 * k), Ell(x + d * 5.2 * k, y + 1.3 * k, 4.6 * k, 3.0 * k)]
        blob(draw, skull, col, sh=(0.7, 0.7), regions=[(_Band(skull, (0.5, 0.5)), lit(col))])
        if not gape:
            stroke(draw, [(x + d * 9.4 * k, y + 2.0 * k), (x + d * 5.0 * k, y + 2.9 * k), (x + d * 1.4 * k, y + 2.5 * k)], 0.7, line)
        fy = y + (3.6 if gape else 4.5) * k
        Poly([(x + d * 6.4 * k, y + 2.3 * k), (x + d * 7.9 * k, y + 2.0 * k), (x + d * 7.3 * k, fy)]).draw(draw, fill=TOOTH)
        if drip:
            cel(draw, Ell(x + d * 7.3 * k, fy + 0.9, 0.7, 0.95), HYD_VENOM[1], sh=None, line_color=HYD_VENOM_RIM, lw=0.5)
        Ell(x + d * 8.4 * k, y - 0.1 * k - (0.3 if gape else 0.0), 0.55, 0.45).draw(draw, fill=line)
        _hyd_eye(draw, x + d * 1.9 * k, y - 0.9 * k, 3.3 * k, (2.5 if glare else 3.3) * k, -d, col)
        if tongue:
            _snake_tongue(draw, x + d * 9.4 * k, y + 2.2 * k, (0.0 if d > 0 else 180.0) + d * 14.0, tongue, spread=1.2)
        return
    cel(draw, Poly([(x - 2.6 * k, y - 3.0 * k), (x + 0.3 * k, y - 8.4 * k), (x + 2.6 * k, y - 3.0 * k)]), fin, sh=None, lw=0.6)
    if gape:
        # the lower jaw dropped under the snout, the mouth open between
        jy = y + (5.0 + 2.6 * gape) * k
        cel(draw, Poly(arc_pts(x, jy - 1.6 * k, 3.4 * k, 2.4 * k, 0, 180, 10)), belly, sh=(0.0, 0.5), line_color=line, lw=0.7)
    cel(draw, _hyd_skull(x, y, k), col, sh=(0.7, 0.7), hi=(0.5, 0.5))
    for s in (-1, 1):
        _hyd_eye(draw, x + s * 2.7 * k, y - 0.7 * k, 3.2 * k, (2.5 if glare else 3.4) * k, s, col)
        Ell(x + s * 1.0 * k, y + 2.3 * k, 0.5, 0.4).draw(draw, fill=line)
    if gape:
        my = y + (4.1 + 1.0 * gape) * k
        cel(draw, Ell(x, my, 2.9 * k, (0.7 + 1.2 * gape) * k), HYD_MOUTH, sh=None, line_color=line, lw=0.6)
        top = my - (0.7 + 1.2 * gape) * k
        for s in (-1, 1):
            fx = x + s * 2.0 * k
            Poly([(fx - 0.6, top + 0.2), (fx + 0.6, top + 0.2), (fx, top + 2.0 * k)]).draw(draw, fill=TOOTH)
            if drip:
                cel(draw, Ell(fx, top + 3.0 * k, 0.7, 0.95), HYD_VENOM[1], sh=None, line_color=HYD_VENOM_RIM, lw=0.5)
        if tongue:
            _snake_tongue(draw, x, my, 90.0, tongue, spread=1.2)
        return
    stroke(draw, [(x - 3.0 * k, y + 3.5 * k), (x, y + 4.2 * k), (x + 3.0 * k, y + 3.5 * k)], 0.7, line)
    for s in (-1, 1):
        Poly([(x + s * 2.1 * k - 0.6, y + 3.7 * k), (x + s * 2.1 * k + 0.6, y + 3.7 * k), (x + s * 2.1 * k, y + 5.6 * k)]).draw(draw, fill=TOOTH)
    if tongue:
        _snake_tongue(draw, x, y + 4.2 * k, 90.0, tongue, spread=1.2)


def _hyd_along(path, t):
    """The point `t` (0 to 1) of the way along a neck's points, and its direction there."""
    n = len(path) - 1
    i = min(n - 1, int(t * n))
    f = t * n - i
    (ax, ay), (bx, by) = path[i], path[i + 1]
    ln = math.hypot(bx - ax, by - ay) or 1.0
    return (ax + (bx - ax) * f, ay + (by - ay) * f), ((bx - ax) / ln, (by - ay) / ln)


def _hyd_band(draw, path, w, near=True, t0=0.4, t1=0.54):
    """The gold band round a neck under its head, a groove carved round its middle."""
    (a, _), (m, (tx, ty)), (b, _) = _hyd_along(path, t0), _hyd_along(path, (t0 + t1) / 2.0), _hyd_along(path, t1)
    col = HYD_GOLD if near else shade(HYD_GOLD, 0.7)
    cel(draw, Limb([a, m, b], [w + 0.4, w + 0.5, w + 0.4], cap=False), col, sh=(0.0, 0.5), hi=(0.4, 0.0) if near else None, lw=0.7)
    nx, ny = -ty, tx
    stroke(draw, [(m[0] + nx * (w - 0.2), m[1] + ny * (w - 0.2)), (m[0] - nx * (w - 0.2), m[1] - ny * (w - 0.2))], 0.6, shade(col, 1.2))


def _hyd_globs(draw, x, y, ang, k=1.0, turn=0.0):
    """The spit as the game flies it: three globs wheeling round each other about (x, y), flying
    along `ang`, each with a short braid of its path behind it."""
    a = math.radians(ang)
    tx, ty = math.cos(a), math.sin(a)
    nx, ny = -ty, tx
    for j in range(3):
        w = turn + j * 2.0 * math.pi / 3.0
        off, up = math.cos(w) * 2.0 * k, math.sin(w) * 0.8 * k
        gx, gy = x + nx * off - tx * up, y + ny * off - ty * up
        stroke(draw, [(gx - tx * 1.4 * k, gy - ty * 1.4 * k), (gx - tx * 3.6 * k + nx * 0.8, gy - ty * 3.6 * k + ny * 0.8)], 0.9 * k, HYD_VENOM[0])
        r = (1.35 + 0.25 * math.sin(w)) * k
        cel(draw, Ell(gx, gy, r, r), HYD_VENOM[1], sh=(0.4, 0.4), line_color=HYD_VENOM_RIM, lw=0.6)
        Ell(gx - r * 0.35, gy - r * 0.4, r * 0.35, r * 0.28).draw(draw, fill=HYD_VENOM[2])


def _hyd_end_on(draw, x, y, k=1.0, turn=0.0):
    """The three globs seen end on, flying at the camera or away from it: a ball of venom each, round
    one another."""
    for j in range(3):
        w = turn + j * 2.0 * math.pi / 3.0
        _flare(draw, x + math.cos(w) * 2.2 * k, y + math.sin(w) * 1.8 * k, (1.6 + 0.3 * math.sin(w)) * k, HYD_VENOM, rim=HYD_VENOM_RIM)


def _hyd_side(draw, p, cx, base, d, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    sw = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else 0.0
    lean = -1.2 * d if p.ready else (1.4 * d if p.strike else 0.0)
    crouch = 1.2 if p.ready else 0.0
    by = base + crouch                                 # the body's own ground: lower crouched
    bx = cx - d * 2.6 + lean * 0.5
    far = shade(HYD, 0.7)
    # each head is doing its own thing (x, y, size, gape, tongue, glare, drip): standing they look about
    # each its own way; to strike they go in turn, the middle one first, the near one after it, the far
    # one reared over them all
    if p.ready:
        heads = dict(far=(cx - d * 8.4, base - 31.0, 1.0, 0.0, 0.0, True, False),
                     mid=(cx + d * 2.6, base - 38.4, 1.05, 0.5, 0.0, True, True),
                     near=(cx + d * 7.6, base - 16.0, 1.0, 0.0, 0.0, True, False))
    elif p.strike:
        heads = dict(far=(cx + d * 1.8, base - 37.8, 1.0, 0.7, 0.0, True, False),
                     mid=(cx + d * 9.2, base - 25.2, 1.0, 1.0, 0.0, True, False),
                     near=(cx + d * 4.6, base - 12.2, 1.0, 0.35, 0.0, True, True))
    else:
        heads = dict(far=(cx + d * (1.0 + sw * 0.8 + 0.5 * t), base - 35.4 - 0.7 * t, 1.0, 0.0, 0.0, False, False),
                     mid=(cx + d * (11.6 - 0.3 * t), base - 25.6 + sw - 0.9 * b, 1.05, 0.0, 0.0, t == 2, False),
                     near=(cx + d * 9.4, base - 14.4 - sw + 0.5 * t, 1.0, 0.0, (0.0, 2.0, 3.0)[t], False, False))
    tip_up = (0.0, 0.8, 1.6)[t] + (2.4 if p.strike else 0.0) - (1.0 if p.ready else 0.0)
    tail = _bez((bx - d * 7.0, by - 10.6), (bx - d * 16.6, by - 11.6 + sw * 0.6), (bx - d * 17.6, by - 2.8 + sw - tip_up), 6)
    _hyd_spines(draw, tail, (2, 4), d, 2.6)
    cel(draw, Limb(tail, _HYD_TAIL_W, cap=False), HYD, sh=(0.6, 0.6))

    def leg(lx, phase, near):
        sw_ = ph * phase * (1.0 if near else -1.0) * 2.6 if p.kind == "walk" else 0.0
        if p.strike:
            sw_ = phase * (1.6 if near else 0.8)
        lift = 1.2 if sw_ < 0 and p.kind == "walk" else 0.0
        off, up = (0.0, 0.0) if near else (2.0, 0.8)
        col = HYD if near else far
        x0 = bx + d * (lx + off)
        x1 = x0 + d * sw_
        cel(draw, Limb([(x0, by - 9.0), (x0 + d * sw_ * 0.4, (by + base) / 2.0 - 5.0 - up), (x1, base - 2.2 - up - lift)], [3.2, 2.9, 2.6]), col,
            sh=(0.6, 0.0))
        _hyd_foot(draw, x1, base - 1.5 - up - lift, col, d)

    for near in (False, True):
        leg(6.4, 1.0, near)
        leg(-6.6, -1.0, near)
    # the far neck and head
    hx, hy, k, g, tg, gl, dr = heads["far"]
    neck = _bez((bx + d * 2.0, by - 16.0), (bx - d * 2.4, by - 27.0), (hx - d * 2.2, hy + 2.6), 6)
    _hyd_spines(draw, neck, (2, 4), -d, 3.2, col=shade(HYD_FIN, 0.7))
    limb = Limb(neck, _HYD_NECK_W)
    cel(draw, limb, far, sh=(0.6, 0.5),
        regions=_coat([limb], [(Limb([(x + d * 1.8, y + 0.4) for (x, y) in neck], [w * 0.55 for w in _HYD_NECK_W]), shade(HYD_BELLY, 0.7))], (0.6, 0.5)))
    _hyd_band(draw, neck, _HYD_NECK_W[-1], near=False)
    _hyd_head(draw, hx, hy, d, k, far, gape=g, tongue=tg, glare=gl, drip=dr)
    # the plates along the back, then the body and the two nearer necks as one mass
    spine = [(bx - d * 9.0, by - 15.6), (bx - d * 4.6, by - 19.2 - 0.3 * b), (bx, by - 20.2 - 0.4 * b), (bx + d * 4.0, by - 20.4 - 0.4 * b),
             (bx + d * 8.0, by - 20.0)]
    _hyd_spines(draw, spine[::-1], (1, 2, 3), d, 0.6, 1.15)
    mh, nh = heads["mid"], heads["near"]
    paths = [_bez((bx + d * 6.0, by - 16.6), (mh[0] - d * (5.0 if p.ready else 3.4), (by - 16.6 + mh[1]) / 2.0 - (3.0 if not p.strike else 0.0)),
                  (mh[0] - d * 2.6, mh[1] + 2.2), 6),
             _bez((bx + d * 6.2, by - 12.6), (bx + d * 9.4, by - 10.2), (nh[0] - d * 2.4, nh[1] + 2.0), 6)]
    mass = [Ell(bx, by - 11.6, 10.6 + 0.3 * b, 7.8 + 0.4 * b), Ell(bx + d * 5.6, by - 13.6, 6.0, 6.2)] + [Limb(q, _HYD_NECK_W) for q in paths]
    under = Poly([(bx + d * 16.0, by - 21.0), (bx + d * 11.4, by - 16.0), (bx + d * 8.0, by - 9.6), (bx - d * 3.0, by - 7.6), (bx - d * 8.0, by - 6.0),
                  (bx - d * 8.0, by), (bx + d * 16.0, by)])
    throats = [Limb([(x + d * off[0], y + off[1]) for (x, y) in q], [w * 0.55 for w in _HYD_NECK_W]) for q, off in zip(paths, ((1.3, 1.3), (0.4, 1.8)))]
    blob(draw, mass, HYD, sh=(1.4, 1.2), regions=_coat(mass, [(under, HYD_BELLY)] + [(th, HYD_BELLY) for th in throats], (1.4, 1.2)))
    for q in paths:
        _hyd_band(draw, q, _HYD_NECK_W[-1])
    for key in ("mid", "near"):
        hx, hy, k, g, tg, gl, dr = heads[key]
        _hyd_head(draw, hx, hy, d, k, gape=g, tongue=tg, glare=gl, drip=dr)
    if p.strike:
        # the middle head's spit along its aim, and the three globs of it flying on
        hx, hy, k = mh[0], mh[1], mh[2]
        mx, my = hx + d * 10.0 * k, hy + 3.4 * k
        _hyd_globs(draw, mx + d * 3.6, my + 0.6, (0.0 if d > 0 else 180.0) + d * 6.0, 0.9, turn=0.6)


def _hyd_front(draw, p, cx, base, back, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    sw = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else 0.0
    crouch = 1.2 if p.ready else 0.0
    hop = 0.0
    by = base + crouch - hop
    # (side, x, y, size, gape, tongue, glare, drip, turned): seen from behind the side heads look out
    # to their sides, in profile. To strike they go in turn: one lunges and spits, the next is
    # rearing to follow, the third recoils from having gone
    if back:
        if p.ready:
            heads = [(-1, cx - 10.6, base - 32.4, 1.0, 0.5, 0.0, True, False), (1, cx + 13.0, base - 26.0, 1.0, 0.0, 0.0, True, False),
                     (0, cx + 1.2, base - 37.6, 1.1, 0.0, 0.0, False, False)]
        elif p.strike:
            heads = [(-1, cx - 12.4, base - 37.0, 0.95, 1.0, 0.0, True, False), (1, cx + 12.6, base - 30.4, 1.0, 0.6, 0.0, True, False),
                     (0, cx - 0.6, base - 33.0, 1.1, 0.0, 0.0, False, False)]
        else:
            heads = [(-1, cx - 12.2, base - 27.4 + sw + 0.5 * t, 1.0, 0.0, 0.0, False, False),
                     (1, cx + 12.4, base - 27.4 - sw - 0.7 * t, 1.0, 0.0, 0.0, False, False),
                     (0, cx + sw * 0.6 + 0.5 * t, base - 34.5 - 0.5 * b, 1.15, 0.0, 0.0, False, False)]
    else:
        if p.ready:
            heads = [(-1, cx - 14.0, base - 30.6, 0.95, 0.0, 0.0, True, False), (1, cx + 12.8, base - 24.0, 1.0, 0.7, 0.0, True, True),
                     (0, cx + 0.6, base - 39.4, 1.1, 0.45, 0.0, True, False)]
        elif p.strike:
            heads = [(-1, cx - 13.6, base - 31.4, 0.95, 0.0, 0.0, True, False), (1, cx + 10.2, base - 22.0, 1.25, 1.0, 0.0, True, False),
                     (0, cx - 0.6, base - 38.0, 1.1, 0.6, 0.0, True, True)]
        else:
            heads = [(-1, cx - 12.2 + 0.6 * t, base - 27.4 + sw, 1.0, 0.0, 0.0, t == 2, False),
                     (1, cx + 12.2, base - 27.4 - sw - 0.7 * t, 1.0, 0.25 * t, 0.0, False, False),
                     (0, cx + sw * 0.6 + 0.4 * t, base - 34.5 - 0.6 * b, 1.15, 0.0, 0.0, False, False)]
    paths = []
    for (s, hx, hy, k, g, tg, gl, dr) in heads:
        if s:
            paths.append(_bez((cx + s * 5.4, by - 14.6), (cx + s * 13.6, by - 15.0), (hx - (s * 1.6 if back else -s * 0.2), hy + 3.2 * k), 6))
        else:
            paths.append(_bez((cx, by - 15.0), (cx + (hx - cx) * 0.4, by - 24.0), (hx, hy + 3.6 * k), 6))
    mass = [Ell(cx, by - 10.6, 12.0 + 0.3 * b, 7.8 + 0.4 * b)] + [Limb(q, _HYD_NECK_W) for q in paths]
    for s in (-1, 1):
        lift = 1.2 if ph * s < 0 and p.kind == "walk" else 0.0
        cel(draw, Limb([(cx + s * 8.6, by - 8.0), (cx + s * (9.0 + (0.6 if p.ready else 0.0)), base - 2.2 - lift)], [3.2, 2.8]), HYD, sh=(0.6, 0.0))
        _hyd_foot(draw, cx + s * (9.0 + (0.6 if p.ready else 0.0)), base - 1.5 - lift, HYD, toes=not back)
    tip_up = (0.0, 0.8, 1.6)[t] + (2.4 if p.strike else 0.0)
    if back:
        if p.strike:
            # the spit is beyond it, up past the leading head's snout, the globs strung after it
            _hyd_end_on(draw, cx - 19.4, base - 45.6, 0.8, turn=0.5)
        tail = _bez((cx + 0.5, by - 7.0), (cx + 15.6, by - 9.4 + sw * 0.5), (cx + 16.6 + sw * 0.8, base - 1.6 - tip_up), 6)
        for (s, hx, hy, k, g, tg, gl, dr) in heads:
            if not s:
                _hyd_head(draw, hx, hy, 0, k, back=True)
        # a dark stripe down the middle of the back and down each neck
        stripes = [(Limb([(cx, by - 18.2), (cx, by - 5.0)], [2.6, 1.6]), HYD_DK)] + \
                  [(Limb(q[:6], [w * 0.42 for w in _HYD_NECK_W[:6]]), HYD_DK) for q in paths]
        blob(draw, mass, HYD, sh=(1.4, 1.2), regions=_coat(mass, stripes, (1.4, 1.2)))
        # the spines, nearest last: down each neck, then down the back to the tail
        for q in paths:
            _hyd_plate(draw, q[3][0], q[3][1], 2.2, 3.8)
        for (v, w, h) in ((16.0, 2.7, 4.6), (11.6, 2.5, 4.0)):
            _hyd_plate(draw, cx, by - v, w, h)
        for q, (s, hx, hy, k, g, tg, gl, dr) in zip(paths, heads):
            _hyd_band(draw, q, _HYD_NECK_W[-1])
            if s:
                _hyd_head(draw, hx, hy, s, k, gape=g, glare=gl)
            else:
                cel(draw, Poly([(hx - 2.2 * k, hy + 0.4 * k), (hx + 0.3 * k, hy - 9.4 * k), (hx + 2.2 * k, hy + 0.4 * k)]), HYD_FIN, sh=(0.5, 0.0), lw=0.6)
        _hyd_spines(draw, tail, (2, 4), -1.0, 2.6)
        cel(draw, Limb(tail, _HYD_TAIL_W, cap=False, cap0=True), HYD, sh=(0.6, 0.6))
        return
    tail = _bez((cx + 7.0, by - 7.4), (cx + 19.4, by - 9.6 + sw * 0.5), (cx + 17.6 + sw * 0.8, base - 1.6 - tip_up), 6)
    _hyd_spines(draw, tail, (2, 4), -1.0, 2.6)
    cel(draw, Limb(tail, _HYD_TAIL_W, cap=False), HYD, sh=(0.6, 0.6))
    belly = Poly([(cx - 4.6, by - 19.0), (cx + 4.6, by - 19.0), (cx + 6.8, by - 11.0), (cx + 4.8, by - 4.8), (cx, by - 3.2), (cx - 4.8, by - 4.8),
                  (cx - 6.8, by - 11.0)])
    throats = [Limb(q, [w * 0.46 for w in _HYD_NECK_W]) for q in paths]
    blob(draw, mass, HYD, sh=(1.4, 1.2), regions=_coat(mass, [(belly, HYD_BELLY)] + [(th, HYD_BELLY) for th in throats], (1.4, 1.2)))
    for (v, w) in ((14.6, 4.4), (10.6, 5.6), (6.8, 4.4)):
        stroke(draw, [(cx - w, by - v - 0.5), (cx, by - v + 0.6), (cx + w, by - v - 0.5)], 0.7, shade(HYD_BELLY, 1.2))
    # the heads, the one thrust at the camera last
    order = sorted(range(3), key=lambda i: heads[i][3])
    for i in order:
        s, hx, hy, k, g, tg, gl, dr = heads[i]
        _hyd_band(draw, paths[i], _HYD_NECK_W[-1])
        _hyd_head(draw, hx, hy, 0, k, gape=g, tongue=tg, glare=gl, drip=dr)
    if p.strike:
        # spat at the camera: the venom seen end on, low and off to the side of the lunging head, and
        # the globs of it braided after
        _hyd_end_on(draw, cx + 18.4, base - 9.6, 1.0, turn=0.4)


def draw_hydra(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    if d:
        _hyd_side(draw, p, cx, base, d, ph, frame)
    else:
        _hyd_front(draw, p, cx, base, back, ph, frame)


# ===================================================================
# MANTIS (83) -- bug eyes, a triangle face, scythe arms raised to strike
# ===================================================================

# A yellower lime than the grass it hunts in, a cream underside and cutting
# edge, dark green legs: on the Meadow the old body was the ground's own colour.
MAN = (172, 218, 80)
MAN_DK = (74, 136, 58)
MAN_BELLY = (244, 236, 158)
MAN_WING = (206, 238, 166)
MAN_EDGE = (248, 250, 208)
MAN_EYE = (250, 120, 60)
# Its one piece of gear, an ambusher's: a band of plum cloth knotted round its neck, the two tails of
# the knot flying (the one colour on it that is not green). And the cut it makes, as the game flies its
# scythe (a green rake, 0x80E052, white at the heart): pale lime, so it holds on grass, on a deep green rim.
MAN_SCARF = (138, 44, 98)
MAN_CUT = (214, 252, 150)
MAN_CUT_RIM = (26, 96, 42)


def _man_scythe(draw, sh, el, tip, out, near=True, bow=8.6):
    """One raptorial foreleg: the upper arm out to the elbow, then the blade hooking back from it --
    a sickle bowed toward `out`, green along its spine and pale down its toothed cutting edge, a dark
    spur at the elbow."""
    col = MAN if near else shade(MAN, 1.0)
    dx, dy = tip[0] - el[0], tip[1] - el[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    if nx * out[0] + ny * out[1] < 0:
        nx, ny = -nx, -ny
    mid = ((el[0] + tip[0]) / 2.0, (el[1] + tip[1]) / 2.0)

    def curve(k):
        return _bez(tip, (mid[0] + nx * k, mid[1] + ny * k), el, 7)

    edge = [(x - nx * (1.0 if i % 2 else 0.0), y - ny * (1.0 if i % 2 else 0.0)) for i, (x, y) in enumerate(curve(1.0))]
    shapes = [Limb([sh, el], [2.0, 1.9], cap0=True), Ell(el[0], el[1], 2.1, 2.1), Poly(curve(bow)[::-1] + edge[1:-1])]
    blob(draw, shapes, col, sh=(0.6, 0.6),
         regions=[(Poly(edge + curve(bow * 0.63)[::-1][1:-1]), MAN_EDGE if near else shade(MAN_EDGE, 1.2)),
                  (Limb(curve(bow * 0.84)[1:-2], 0.7), MAN_DK if near else shade(MAN_DK, 0.7))])


def _man_leg(draw, hip, knee, foot, near=True):
    cel(draw, Limb([hip, knee, foot], [1.3, 1.1, 0.6]), MAN_DK if near else shade(MAN_DK, 0.8), sh=None, lw=0.6)


def _man_antennae(draw, hx, hy, d, step, spread=0.0):
    for s in (-1, 1):
        bx = hx + s * 1.6 - d * 0.6
        tip = (bx + (s * (5.6 + spread) if not d else -d * 3.4 + s * 2.0), hy - 12.4 + (step if s > 0 else -step) * 0.6 + abs(spread) * 0.6)
        stroke(draw, [(bx, hy - 3.0), ((bx + tip[0]) / 2 + (s * 1.4 if not d else d * 1.0), hy - 9.0), tip], 0.8, MAN_DK)


def _man_tail(draw, knot, ends, w=1.2):
    """A tail of the scarf from the knot through `ends` (two points: its bend and its end), a band
    with a square end, its underside a shade deeper."""
    pts = [knot, ends[0], ends[1]]
    cel(draw, Limb(pts, [w * 0.8, w, w * 1.1], cap=False), MAN_SCARF, sh=(0.4, 0.4), lw=0.7)


def _man_leaf(draw, root, tip, w, near=True):
    """A wing raised off the back in its threat display: a leaf from `root` to `tip`, broad in its
    middle, a vein down it."""
    mx, my = (root[0] + tip[0]) / 2.0, (root[1] + tip[1]) / 2.0
    ln = math.hypot(tip[0] - root[0], tip[1] - root[1]) or 1.0
    nx, ny = -(tip[1] - root[1]) / ln * w, (tip[0] - root[0]) / ln * w
    leaf_ = Poly(_bez(root, (mx + nx, my + ny), tip, 7) + _bez(tip, (mx - nx, my - ny), root, 7)[1:-1])
    cel(draw, leaf_, MAN_WING if near else shade(MAN_WING, 0.8), sh=(0.8, 0.8))
    stroke(draw, [root, (mx + nx * 0.12, my + ny * 0.12), tip], 0.6, MAN_DK)


def _man_scarf_front(draw, x, y, wind, back=False):
    """The band round its neck seen head-on or from behind (at the foot of the head, (x, y)), knotted
    at the side head-on and at the nape from behind, the tails flying from the knot."""
    band = Limb(_bez((x - 3.6, y - 0.6), (x, y + 1.4), (x + 3.6, y - 0.6), 6), 1.3)
    if back:
        # knotted at the side of the nape: one broad tail flying out over the shoulder, and a stub
        kx, ky = x - 2.8, y + 0.4
        _man_tail(draw, (kx, ky + 0.4), ((kx - 3.0 - wind * 0.8, ky + 4.0), (kx - 4.6 - wind * 1.4, ky + 9.0 - wind * 0.6)), 1.4)
        _man_tail(draw, (kx, ky + 0.4), ((kx + 0.8, ky + 2.2), (kx + 1.2 - wind * 0.3, ky + 4.0)), 1.0)
        cel(draw, band, MAN_SCARF, sh=(0.0, 0.6), lw=0.7)
        cel(draw, Ell(kx, ky + 0.4, 1.5, 1.3), MAN_SCARF, sh=(0.4, 0.4), lw=0.7)
        return
    kx, ky = x + 3.0, y + 0.2
    cel(draw, band, MAN_SCARF, sh=(0.0, 0.6), lw=0.7)
    _man_tail(draw, (kx, ky), ((kx + 3.6 + wind * 0.6, ky + 2.2), (kx + 6.6 + wind, ky + 5.4 - wind * 0.8)), 1.2)
    _man_tail(draw, (kx, ky), ((kx + 2.4 + wind * 0.4, ky + 3.6), (kx + 4.0 + wind * 0.6, ky + 7.8 - wind * 0.4)), 1.1)
    cel(draw, Ell(kx, ky, 1.5, 1.3), MAN_SCARF, sh=(0.4, 0.4), lw=0.7)


def _man_head_front(draw, hx, hy, tilt, back, look=0.0):
    """The head head-on or from behind: a triangle with a huge bulb eye on each corner, cocked by
    `tilt` degrees."""
    tri = Poly(_rot([(hx - 8.0, hy - 3.4), (hx + 8.0, hy - 3.4), (hx + 1.6, hy + 6.0), (hx - 1.6, hy + 6.0)], hx, hy, tilt))
    cel(draw, tri, MAN, sh=(0.8, 0.8), hi=(0.4, 0.4))
    for s in (-1, 1):
        ex, ey = _rot([(hx + s * 7.0, hy - 3.4)], hx, hy, tilt)[0]
        bulb = Ell(ex, ey, 3.6, 3.4)
        if back:
            # the eyes wrap round the corners of the head: from behind their outer rims still show
            cel(draw, bulb, MAN, sh=None, regions=[(_Band([bulb], (-s * 1.6, 0.6)), shade(MAN_EYE, 0.6))])
        else:
            cel(draw, bulb, MAN, sh=None)
            ms_eye(draw, ex, ey + 0.2, 4.6, 5.0, MAN_EYE, (look, 0.0), "sharp", skin=MAN, side=s, lash=(40, 70, 30))
    if not back:
        mx, my = _rot([(hx, hy + 4.6)], hx, hy, tilt)[0]
        stroke(draw, [(mx - 1.4, my - 0.4), (mx, my + 0.2), (mx + 1.4, my - 0.4)], 0.6, MAN_DK)


def _mantis_front(draw, p, cx, base, back, frame):
    b = p.breath
    t = p.t if p.idle else 0
    step = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else 0.0
    crouch = 1.2 if p.ready else 0.0
    hop = 1.0 if p.strike else 0.0
    by = base + crouch - hop
    wind = step * 0.6 + (0.0, 0.5, 1.0)[t] + (1.6 if p.strike else (-0.6 if p.ready else 0.0))
    # walking legs: the mid and hind pairs splayed, on the ground whatever the body does
    for (hip, knee, foot, near, w) in (((2.4, -9.0), (8.4, -11.6), (10.4, -0.7), False, -1), ((2.6, -12.0), (10.6, -16.4), (14.0, -0.7), True, 1)):
        for s in (-1, 1):
            sw = step * w * s
            lift = 1.0 if sw > 0 else 0.0
            sp = 1.0 if p.ready else (1.4 if p.strike else 0.0)
            _man_leg(draw, (cx + s * hip[0], by + hip[1]), (cx + s * (knee[0] + sp * 0.5), by + knee[1] - sw * 0.6),
                     (cx + s * (foot[0] + sp), base + foot[1] - lift), near)
    hx, hy = cx, by - 29.0 - 0.5 * b + (1.0 if p.ready else 0.0)
    tilt = (0.0, -5.0, -9.0)[t] if not back else (0.0, 4.0, 8.0)[t]
    # the forelegs (shoulder, elbow, tip): held up folded as if praying; cocked high and tight; snapped
    # out to their full length
    sh_y = by - 22.6

    def fore(s):
        if p.ready:
            return (cx + s * 3.2, sh_y), (cx + s * 13.4, by - 28.8), (cx + s * 13.0, by - 18.2)
        if p.strike:
            if back:
                return (cx + s * 2.8, sh_y), (cx + s * 12.0, by - 27.6), (cx + s * 19.6, by - 37.2)
            return (cx + s * 2.8, sh_y), (cx + s * 12.4, by - 22.0), (cx + s * 17.4, by - 9.6)
        k = step * s * 0.8
        return (cx + s * 2.6, sh_y + 0.6), (cx + s * 7.2, by - 23.4 - 0.5 * b + k), (cx + s * 2.8, by - 13.2 - 0.5 * b + k)

    def forelegs():
        for s in (-1, 1):
            S, E, T = fore(s)
            _man_scythe(draw, S, E, T, (s, -0.4 if p.ready else 0.0), bow=8.6 if p.acting else 6.2)

    thorax = Limb([(cx, by - 12.0), (cx, by - 25.6)], [3.8, 2.6])
    if p.ready and not back:
        # the threat display: the wings thrown up and open behind it
        for s in (-1, 1):
            _man_leaf(draw, (cx + s * 1.4, by - 18.0), (cx + s * 16.4, by - 33.4), 4.6, near=False)
    if back:
        # from behind: the scythes beyond the body, the cut out past its head on one side, and the
        # folded wings as one long leaf down its back, the scarf's tails over them
        if p.strike:
            _slash(draw, cx - 13.4, by - 33.0, 9.0, 330.0, 200.0, MAN_CUT, width=3.4, rim=MAN_CUT_RIM)
        cel(draw, thorax, MAN, sh=(0.8, 0.6))
        forelegs()
        wing = Poly([(cx - 3.4, by - 21.4), (cx + 3.4, by - 21.4)] + _bez((cx + 6.4 + 0.3 * b, by - 15.0), (cx + 6.0 + 0.3 * b, by - 7.0), (cx, by - 1.8), 6) +
                    _bez((cx, by - 1.8), (cx - 6.0 - 0.3 * b, by - 7.0), (cx - 6.4 - 0.3 * b, by - 15.0), 6)[1:])
        if p.ready:
            # the threat display: the wings thrown up and open off its back
            cel(draw, Ell(cx, by - 9.0, 5.0, 7.0), MAN, sh=(1.0, 1.0))
            for s in (-1, 1):
                _man_leaf(draw, (cx + s * 1.0, by - 19.0), (cx + s * 15.6, by - 34.6), 4.8)
        else:
            cel(draw, wing, MAN_WING, sh=(1.0, 1.0))
            stroke(draw, [(cx + 0.4, by - 20.6), (cx - 0.2, by - 3.4)], 0.8, MAN_DK)
            for s in (-1, 1):
                for v in (-16.0, -11.0):
                    stroke(draw, [(cx + s * 0.6, by + v), (cx + s * 4.0, by + v + 3.4)], 0.5, MAN_DK)
        _man_scarf_front(draw, cx, by - 22.6, wind, back=True)
    else:
        cel(draw, Ell(cx, by - 8.6, 5.4 + 0.3 * b, 6.6 + 0.3 * b), MAN, sh=(1.0, 1.0), regions=[(Ell(cx, by - 6.4, 3.0, 4.2), MAN_BELLY)])
        cel(draw, thorax, MAN, sh=(0.8, 0.6), regions=[(Limb([(cx, by - 12.0), (cx, by - 25.6)], [1.9, 1.3]), MAN_BELLY)])
        forelegs()
        _man_scarf_front(draw, cx, by - 24.2, wind)
    _man_head_front(draw, hx, hy, tilt, back, look=(0.0, 0.3, -0.4)[t])
    _man_antennae(draw, hx, hy, 0, (0.0, 0.8, 1.6)[t] + step, spread=1.4 if p.ready else (-0.8 if p.strike else 0.0))
    if not back:
        if p.strike:
            # the cut, low across its front from the blade that snapped hardest
            _slash(draw, cx, by - 19.0, 14.6, 218.0, 58.0, MAN_CUT, width=3.8, rim=MAN_CUT_RIM)


def _mantis_side(draw, p, cx, base, d, frame):
    b = p.breath
    t = p.t if p.idle else 0
    step = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else 0.0
    lean = -1.6 * d if p.ready else (2.2 * d if p.strike else 0.0)
    crouch = 1.0 if p.ready else 0.0
    by = base + crouch
    wind = step * 0.6 + (0.0, 0.5, 1.0)[t] + (1.8 if p.strike else (-0.6 if p.ready else 0.0))

    def legs(near):
        k = step if near else -step
        off = 0.0 if near else 1.8
        for (hip, knee, foot, w) in (((-2.0, -12.0), (2.6, -16.4), (4.4, -0.6), 1), ((-5.0, -11.4), (-9.6, -15.6), (-12.6, -0.6), -1)):
            sw = k * w * 2.0
            if p.strike:
                sw = 1.4 * w if near else 0.7 * w
            lift = 1.0 if sw > 0 and p.kind == "walk" else 0.0
            _man_leg(draw, (cx + d * (hip[0] + off), by + hip[1]), (cx + d * (knee[0] + off + sw * 0.5), by + knee[1] - (0.0 if near else 0.8)),
                     (cx + d * (foot[0] + off + sw), base + foot[1] - lift - (0.0 if near else 1.0)), near)

    # the thorax rises from the hips and leans with the blow; the head rides on its top
    top = (cx + d * 2.8 + lean, by - 25.6 - 0.4 * b)
    hx, hy = cx + d * 4.2 + lean * 1.2, by - 29.4 - 0.5 * b
    tilt = d * (0.0, 6.0, 11.0)[t]

    def fore(near):
        off = 0.0 if near else 2.4
        up = 0.0 if near else 0.8
        S = (top[0] + d * 0.2, by - 21.6)
        if p.ready:
            # cocked high: the elbow arched up over the face, the blade folded back down under it
            return S, (cx + d * (12.6 + off * 0.5) + lean, by - 28.8 - up), (cx + d * (13.4 + off * 0.3) + lean, by - 17.8 - up)
        if p.strike:
            # snapped out: the whole foreleg straight out ahead, the blade's point at the tile's edge
            return S, (cx + d * (13.6 - off * 0.6) + lean, by - 24.6 - up), (cx + d * (22.2 - off) + lean * 0.4, by - 19.0 - up)
        k = (step if near else -step) * 0.8
        return S, (cx + d * (9.4 + off), by - 26.8 - up + k - 0.4 * b), (cx + d * (6.4 + off), by - 13.4 - up + k - 0.4 * b)

    def scythe(near):
        S, E, T = fore(near)
        _man_scythe(draw, S, E, T, (d, -1.0) if p.strike else (d, 0.0), near)

    legs(False)
    scythe(False)
    legs(True)
    # the abdomen and its wings curl up off the ground in its threat display, a little as it strikes
    up = d * (18.0 if p.ready else (6.0 if p.strike else 0.0))
    pv = (cx - d * 0.5, by - 14.0)
    acx, acy = _rot([(cx - d * 7.4 + lean * 0.2, by - 11.2)], pv[0], pv[1], up)[0]
    ab = Poly(_rot(arc_pts(acx, acy, 8.4 + 0.3 * b, 4.0 + 0.3 * b, 0, 360)[:-1], acx, acy, d * 14 + up))
    cel(draw, ab, MAN, sh=(1.0, 1.0), regions=[(_Band([ab], (0.0, -1.8)), MAN_BELLY)])
    flick = d * (wind * 0.8)
    wing = [(cx - d * 0.2, by - 18.6)] + _bez((cx - d * 5.0, by - 18.4 - 0.3 * b), (cx - d * 13.0, by - 16.0 - 0.3 * b), (cx - d * 17.4 - flick * 0.3, by - 9.4), 6) + \
        _bez((cx - d * 13.0, by - 10.6), (cx - d * 7.0, by - 13.6), (cx - d * 0.4, by - 14.0), 5)
    # thrown up off the back in its threat display, half up as it strikes
    wing = Poly(_rot(wing, pv[0], pv[1], up))
    cel(draw, wing, MAN_WING, sh=(0.6, 0.8))
    stroke(draw, _rot([(cx - d * 2.4, by - 16.4), (cx - d * 9.0, by - 15.0), (cx - d * 15.0, by - 11.0)], pv[0], pv[1], up), 0.6, MAN_DK)
    thorax = Limb([(cx - d * 1.6, by - 12.4), (cx + d * 0.8 + lean * 0.5, by - 19.0), top], [3.6, 3.0, 2.4])
    cel(draw, thorax, MAN, sh=(0.8, 0.6),
        regions=[(Limb([(cx + d * 0.6, by - 12.4), (cx + d * 3.0 + lean * 0.5, by - 19.0), (top[0] + d * 2.2, top[1])], [2.0, 1.8, 1.6]), MAN_BELLY)])
    # the scarf at the neck, its knot at the nape and its tails streaming back
    nx, ny = top[0] - d * 0.4, top[1] + 0.6
    kx, ky = nx - d * 2.4, ny + 0.6
    _man_tail(draw, (kx, ky), ((kx - d * (2.8 + wind * 0.6), ky + 1.8), (kx - d * (5.4 + wind), ky + 4.4 - wind * 0.9)), 1.15)
    _man_tail(draw, (kx, ky), ((kx - d * 1.2, ky + 1.8), (kx - d * (1.8 + wind * 0.3), ky + 3.4)), 0.9)
    cel(draw, Limb([(nx - d * 2.8, ny + 0.4), (nx + d * 2.6, ny - 0.8)], 1.3), MAN_SCARF, sh=(0.0, 0.6), lw=0.7)
    cel(draw, Ell(kx, ky, 1.5, 1.3), MAN_SCARF, sh=(0.4, 0.4), lw=0.7)
    far = Ell(*(_rot([(hx + d * 4.0, hy - 3.2)], hx, hy, tilt)[0]), rx=1.9, ry=2.1)
    cel(draw, far, shade(MAN, 0.6), sh=None, regions=[(_Band([far], (-d * 1.4, 0.4)), shade(MAN_EYE, 0.6))])
    head = Poly(_rot([(hx - d * 3.8, hy - 2.6), (hx + d * 3.0, hy - 4.6), (hx + d * 6.6, hy + 1.4), (hx + d * 5.0, hy + 5.6),
                      (hx + d * 2.8, hy + 5.4), (hx - d * 3.2, hy + 1.2)], hx, hy, tilt))
    cel(draw, head, MAN, sh=(0.8, 0.8))
    jaw = _rot([(hx + d * 3.0, hy + 4.0), (hx + d * 5.2, hy + 3.4 + (0.8 if p.strike else 0.0))], hx, hy, tilt)
    stroke(draw, jaw, 0.6, MAN_DK)
    _man_antennae(draw, hx, hy - 1.0, d, (0.0, 0.8, 1.6)[t] + step)
    ex, ey = _rot([(hx - d * 0.4, hy - 2.4)], hx, hy, tilt)[0]
    cel(draw, Ell(ex, ey, 3.8, 3.6), MAN, sh=None)
    ms_eye(draw, ex + d * 0.2, ey + 0.2, 4.6, 5.0, MAN_EYE, (float(d), 0.0), "sharp", skin=MAN, side=-d, lash=(40, 70, 30))
    if p.strike:
        # the cut, a crescent in front of the face where the blade went through
        if d > 0:
            _slash(draw, cx + d * 12.2, by - 23.0, 10.6, 286.0, 418.0, MAN_CUT, width=3.6, rim=MAN_CUT_RIM)
        else:
            _slash(draw, cx + d * 12.2, by - 23.0, 10.6, 254.0, 122.0, MAN_CUT, width=3.6, rim=MAN_CUT_RIM)
    scythe(True)


def draw_mantis(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    if d:
        _mantis_side(draw, p, cx, base, d, frame)
    else:
        _mantis_front(draw, p, cx, base, back, frame)


# ===================================================================
# JELLYFISH (84) -- a pink bell with a face, frilly hem, trailing tentacles
# ===================================================================

JELLY = (236, 150, 220)
JELLY_LT = (255, 206, 244)
JELLY_DK = (176, 96, 180)
JELLY_GLOW = (255, 250, 150)
JELLY_RIM = (200, 112, 198)         # the bell's margin, the frill the lights are strung along
# Its current, as the game crackles it between the tentacles of the sting it throws (0x8CF2FF): cyan,
# white at its heart, lined in a deep blue so it holds on snow and on its own pink. And its one mark: a
# rune of that current glowing in the crown of its bell (from behind, at the heart of the flower there).
JELLY_ARC = (150, 240, 255)
JELLY_ARC_INK = (34, 92, 178)
JELLY_IRIS = (120, 40, 110)


def _jel_spark(draw, pts, k=1.0):
    """A crackle of current off the jellyfish: one width along its length, cyan lined in deep blue, a
    white core, a glint where it ends."""
    cel(draw, Limb(pts, 0.95 * k, cap0=True), JELLY_ARC, sh=None, line_color=JELLY_ARC_INK, lw=0.6)
    stroke(draw, pts, 0.5, (255, 255, 255))
    sparkle(draw, pts[-1][0], pts[-1][1], 1.9 * k, JELLY_ARC)


def _jel_rune(draw, x, y, k=1.0, lit_=1.0):
    """Its mark: a diamond of current lit in the crown of its bell."""
    _glow(draw, x, y, 3.4 * k, JELLY_ARC, strength=0.45 + 0.35 * lit_)
    cel(draw, Poly([(x, y - 1.9 * k), (x + 1.4 * k, y), (x, y + 1.9 * k), (x - 1.4 * k, y)]), JELLY_ARC, sh=None,
        line_color=JELLY_ARC_INK, lw=0.6)
    Ell(x, y, 0.5 * k, 0.7 * k).draw(draw, fill=(255, 255, 255))


def _jel_baby(draw, x, y, ang, k=1.0, turn=0.0, n=5):
    """The sting as the game flies it: a little jellyfish of its own, pink and spotted, swimming bell
    first along `ang`, three tentacles trailing, the current crackling between them."""
    a = math.radians(ang)
    tx, ty = math.cos(a), math.sin(a)
    nx, ny = -ty, tx

    def P(u, v):
        return (x + tx * u * k + nx * v * k, y + ty * u * k + ny * v * k)
    tips = []
    for j, v in enumerate((-2.0, 0.0, 2.0)):
        pts = [P(-0.4 - 1.5 * i, v * (1.0 - 0.1 * i) + math.sin(turn + j * 1.7 + i * 1.3) * 0.5 * i) for i in range(n)]
        cel(draw, Limb(pts, [0.75 * k, 0.65 * k, 0.55 * k, 0.45 * k, 0.3 * k][:n]), JELLY_DK if j != 1 else JELLY, sh=None, lw=0.5)
        tips.append(pts[n - 2])
    stroke(draw, [tips[0], P(-1.5 * (n - 2), -0.6), tips[1]], 0.7, JELLY_ARC)
    bell = Poly([P(math.sin(t) * 3.4, -math.cos(t) * 3.2) for t in (i * math.pi / 12.0 for i in range(13))])
    cel(draw, bell, JELLY, sh=(0.5, 0.5), regions=[(Ell(*P(1.4, -0.9), rx=0.8 * k, ry=0.8 * k), JELLY_GLOW)], lw=0.7)


def draw_jellyfish(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, -2, -3, -1])
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    # the pulse: the bell draws in and stands tall as it rises, flares as it sinks. Standing it floats,
    # the bell pulsing gently and the tentacles waving; gathering a charge it sinks, the bell flared
    # wide and the tentacles drawn up crackling; striking it jets up, the bell squeezed tall, the
    # tentacles flung back and wide
    if walk:
        squeeze = [0.0, 1.0, 0.4, -0.6][frame]
        wave = frame * math.pi / 2.0
        tilt = d * (9.0, 15.0, 10.0, 15.0)[frame]
        trail = (3.4, 7.0, 4.4, 7.0)[frame]
        reach, spread = 1.0, 0.0
    elif p.ready:
        base += 1.6
        squeeze, wave, tilt, trail, reach, spread = -1.4, 0.9, d * 2.0, 1.0, 0.82, -1.6
    elif p.strike:
        base -= 2.0
        cx -= d * 4.0                             # it jets back from the sting it lets go
        squeeze, wave, tilt, trail, reach, spread = 1.6, 2.6, d * 16.0, 4.2, 1.0, 1.4
    else:
        base -= 0.9 * b
        squeeze, wave, tilt, trail, reach, spread = 0.5 * b, t * 0.7, d * 9.0, 3.4 + 0.6 * t, 1.0, 0.0
    bw, bh = 12.6 - squeeze * 1.4, 13.0 + squeeze * 1.0
    bell_y = base - 24.0

    def at(u, v):
        """A point of the bell, `u` across and `v` down from the line of its hem, leaning as it leans."""
        return _rot([(cx + u, bell_y + v)], cx, bell_y, tilt)[0]

    ends = []

    def tentacle(u, length, w0, col, k, frill=False):
        rx, ry = at(u * bw / 12.6, 1.4)
        n = 6
        pts, widths = [], []
        side = 1.0 if u > 0 else (-1.0 if u < 0 else 0.0)
        for j in range(n + 1):
            tt = j / float(n)
            pts.append((rx + math.sin(wave + k + tt * 3.4) * (0.4 + 2.1 * tt) - d * tt * tt * trail + side * spread * tt * tt * abs(u) * 0.4,
                        ry + tt * length * reach))
            widths.append(w0 * (1.0 - 0.55 * tt) * ((1.25 if j % 2 else 0.8) if frill else 1.0))
        cel(draw, Limb(pts, widths), col, sh=(0.5, 0.0) if frill else None, lw=0.6)
        ends.append(pts)

    # the inside of the bell, dark under the hem, and what hangs from it: four tentacles, the outer
    # pair shorter, and two frilled arms before them in the middle
    cel(draw, Poly(_rot(arc_pts(cx, bell_y + 0.8, bw - 1.0, 3.0, 0, 360)[:-1], cx, bell_y, tilt)), shade(JELLY_DK, 1.2), sh=None)
    for (u, length, col, k) in ((-9.0, 15.0, JELLY_DK, 0.0), (9.0, 15.0, JELLY_DK, 0.9), (-5.4, 20.5, JELLY, 0.5), (5.4, 20.5, JELLY, 1.3)):
        tentacle(u, length, 1.5, col, k)
    for (u, k) in ((-2.0, 0.3), (2.0, 1.0)):
        tentacle(u, 13.0, 2.2, JELLY_LT, k, frill=True)
    if p.ready:
        # the charge gathering: current jumping between the tentacles
        for (i0, i1, j, s) in ((0, 2, 4, 1), (1, 3, 3, -1)):
            a0, a1 = ends[i0][j], ends[i1][j]
            _jel_spark(draw, _zigzag(a0, a1, kinks=2, amp=1.4, lead=s), 0.9)
    # the bell: a dome over a scalloped hem, lit from inside
    n = 5
    hem = []
    for i in range(n):
        x1 = cx + bw - 2.0 * bw * i / n
        hem += arc_pts(x1 - bw / n, bell_y, bw / n, 3.0, 0, 180, 6)[1:]
    bell = Poly(_rot(arc_pts(cx, bell_y, bw, bh, 180, 360, 30) + hem[:-1], cx, bell_y, tilt))
    margin = Poly([at(-16.0, -1.2), at(16.0, -1.2), at(16.0, 5.0), at(-16.0, 5.0)])
    gx, gy = at(-5.4, -8.6)
    cel(draw, bell, JELLY, sh=(1.6, 1.4), hi=(1.0, 1.0), regions=_coat([bell], [(margin, JELLY_RIM)], (1.6, 1.4)) + [(Ell(gx, gy, 3.3, 1.9), JELLY_LT)])
    # lights strung along the margin, one a scallop: running round it as it swims, and standing, lit
    # in turn back and forth; all lit in a strike
    step = frame if walk else t
    for i in range(n):
        lx, ly = at(bw - 2.0 * bw * (i + 0.5) / n, 0.9)
        on = p.strike or (i + step) % 2 == 0
        Ell(lx, ly, 1.3, 1.3).draw(draw, fill=JELLY_GLOW if on else (250, 208, 104))
    lit_ = (0.3, 0.6, 1.0)[t] if p.idle else (1.0 if p.acting else 0.5)
    blush = mix(JELLY, (255, 104, 140), 0.5)
    mood = "sharp" if p.acting else "bright"
    mouth = "open" if p.strike else ("set" if p.ready else "cat")
    if back:
        # from behind: the four-leaved flower a jellyfish carries on the crown of its bell, its rune at the heart
        for (u, v) in ((-2.3, -9.6), (2.3, -9.6), (-2.3, -6.0), (2.3, -6.0)):
            Ell(cx + u, bell_y + v - squeeze * 0.6, 2.3, 1.9).draw(draw, fill=JELLY_LT)
        _jel_rune(draw, cx, bell_y - 7.8 - squeeze * 0.6, 0.9, lit_)
    elif d:
        (x1, y1), (x2, y2) = at(d * 3.2, -5.8), at(d * 8.0, -5.4)
        bx, by = at(d * 0.2, -3.0)
        Ell(bx, by, 1.7, 0.8).draw(draw, fill=blush)
        ms_eye(draw, x2, y2, 4.0 * 0.7, 5.0 * 0.94, JELLY_IRIS, (float(d), 0.0), mood, skin=JELLY, side=d, lash=(110, 40, 100))
        ms_eye(draw, x1, y1, 4.0, 5.0, JELLY_IRIS, (float(d), 0.0), mood, skin=JELLY, side=-d, lash=(110, 40, 100))
        mx, my = at(d * 6.6, -2.2)
        ms_mouth(draw, mx, my, mouth, JELLY, 0.8)
        rx_, ry_ = at(-d * 2.6, -10.4 - squeeze * 0.6)
        _jel_rune(draw, rx_, ry_, 0.8, lit_)
    else:
        for s in (-1, 1):
            Ell(cx + s * 7.6, bell_y - 3.2, 1.8, 0.85).draw(draw, fill=blush)
        _eyes(draw, cx - 4.2, cx + 4.2, bell_y - 6.0, 0, JELLY_IRIS, mood=mood, skin=JELLY, w=4.0, h=5.0, lash=(110, 40, 100))
        ms_mouth(draw, cx, bell_y - 2.4, mouth, JELLY, 0.9)
        _jel_rune(draw, cx, bell_y - 10.8 - squeeze * 0.7, 0.85, lit_)
    if walk and frame % 2 == 1:
        # a crackle of current on the strides, from the hem on one side and among the tentacles on the other
        k = 1 if frame == 1 else -1
        x0, y0 = at(-k * (bw - 0.4), 3.4)
        _jel_spark(draw, [(x0, y0), (x0 - k * 3.0, y0 + 2.4), (x0 - k * 1.4, y0 + 4.2), (x0 - k * 4.2, y0 + 7.2)])
        x1, y1 = cx + k * 8.4 - d * trail * 0.5, bell_y + 12.6
        _jel_spark(draw, [(x1, y1), (x1 + k * 3.2, y1 + 1.6), (x1 + k * 1.8, y1 + 3.6), (x1 + k * 4.8, y1 + 5.6)])
    if p.strike:
        # the jolt off its hem, and the sting it throws: a little jellyfish of its own, swum off along
        # the aim (seen upright beside it, head-on and from behind, where it swims at or away from us)
        if d:
            x0, y0 = at(-d * (bw - 0.6), 2.6)
            _jel_spark(draw, [(x0, y0), (x0 - d * 2.6, y0 + 2.0), (x0 - d * 1.6, y0 + 3.6), (x0 - d * 4.0, y0 + 5.8)])
            _jel_baby(draw, cx + d * 20.4, base - 27.4, 0.0 if d > 0 else 180.0, 1.2, turn=0.7, n=4)
        else:
            s = 1 if not back else -1
            x0, y0 = at(-s * (bw - 0.4), 2.8)
            _jel_spark(draw, [(x0, y0), (x0 - s * 3.0, y0 + 1.6), (x0 - s * 2.0, y0 + 3.4), (x0 - s * 4.8, y0 + 5.0)])
            if back:
                _jel_baby(draw, cx + s * 17.6, base - 42.0, -90.0, 1.3, turn=1.4)
            else:
                _jel_baby(draw, cx + s * 18.0, base - 14.0, -90.0, 1.45, turn=0.4)


# ===================================================================
# GORILLA (85) -- knuckle-walking: huge arms, a silver back, a heavy brow
# ===================================================================

# The fur is dark and the bare skin a few steps lighter, as it always was; what
# keeps the face the first thing seen is the darkest shape (the brow) set on
# the lightest (the face) with amber eyes between, a sheen on the fur's lit
# side to give the arms and the skull a side, and the silver saddle.
GOR = (70, 67, 88)
GOR_LT = (104, 100, 130)
GOR_FACE = (172, 152, 158)
GOR_HAND = (150, 136, 148)
GOR_CHEST = (134, 122, 140)
GOR_SILVER = (184, 188, 204)
GOR_BROW = (46, 42, 58)
GOR_EYE = (255, 184, 52)
GOR_INK = ink(GOR)       # bare skin is lined in the fur's ink: its own would be a raw pink
# Its one piece of gear, a brawler's: a carved band of gold round each wrist, which also keeps the fists
# apart from the dark arms they end. What it heaves up when it slams the ground, as the game rolls its
# boulder (0.55, 0.49, 0.41), and the dust of the slam.
GOR_GOLD = (238, 184, 70)
GOR_MOUTH = (120, 36, 52)
GOR_ROCK = (140, 125, 105)
GOR_ROCK_DK = (92, 78, 64)
GOR_DUST = (214, 194, 156)
GOR_CRACK = (64, 46, 36)


def _gor_head(draw, hx, hy, d, back=False, roar=0.0, look=0.0):
    """The head: a crested cranium and the bare face set in it -- a brow shelf over amber eyes and a
    muzzle that stands out past the skull in profile. `roar` opens the jaws on its teeth; `look`
    turns the face a little toward the screen's right (head-on)."""
    skull = [Ell(hx, hy, 8.6 if not d else 7.8, 7.6), Ell(hx - d * 2.4, hy - 5.2, 5.6, 3.8)]
    blob(draw, skull, GOR, sh=(1.2, 1.0), regions=[(_Band(skull, (1.7, 1.7)), GOR_LT)])
    if back:
        return
    dark = shade(GOR_FACE, 3.0)
    if d:
        fx = hx + d * 3.2
        jaw = 2.4 * roar
        blob(draw, [Ell(fx, hy + 0.6, 4.6, 3.8), Ell(fx + d * 2.8, hy + 3.6 + jaw * 0.5, 4.4, 3.2 + jaw * 0.5)], GOR_FACE, sh=(0.6, 0.7), line_color=GOR_INK)
        _eyes(draw, fx + d * 0.4, fx + d * 3.5, hy + 1.0, d, GOR_EYE, mood="sharp", skin=GOR_FACE, w=3.4, h=3.8)
        cel(draw, Poly([(fx - d * 2.6, hy - 2.6), (fx + d * 2.6, hy - 3.9), (fx + d * 5.4, hy - 2.8), (fx + d * 5.0, hy - 0.7),
                        (fx + d * 0.6, hy - 0.3), (fx - d * 2.4, hy - 1.2)]), GOR_BROW, sh=None)
        Ell(fx + d * 5.8, hy + 2.8, 0.8, 0.6).draw(draw, fill=dark)
        if roar:
            mx, my = fx + d * 4.6, hy + 5.4
            cel(draw, Poly([(mx - d * 3.4, my - 0.4), (mx + d * 2.6, my - 0.9), (mx + d * 2.4, my + jaw + 0.6), (mx - d * 2.0, my + jaw * 0.6)]),
                GOR_MOUTH, sh=None, line_color=GOR_INK, lw=0.6)
            for u in (0.4, 1.8):
                Poly([(mx + d * u - 0.45, my - 0.6), (mx + d * u + 0.45, my - 0.6), (mx + d * u, my + 0.9)]).draw(draw, fill=TOOTH)
        else:
            stroke(draw, [(fx + d * 2.6, hy + 5.4), (fx + d * 6.6, hy + 5.0)], 0.7, dark)
        return
    fx = hx + look
    jaw = 2.6 * roar
    blob(draw, [Ell(fx, hy + 0.4, 5.8, 3.6), Ell(fx, hy + 3.4 + jaw * 0.45, 4.8, 3.2 + jaw * 0.45)], GOR_FACE, sh=(0.7, 0.6), line_color=GOR_INK)
    _eyes(draw, fx - 3.0, fx + 3.0, hy + 1.0, 0, GOR_EYE, mood="sharp", skin=GOR_FACE, w=3.6, h=3.8)
    cel(draw, Poly([(fx - 6.8, hy - 2.8), (fx - 3.4, hy - 4.2), (fx, hy - 3.2), (fx + 3.4, hy - 4.2), (fx + 6.8, hy - 2.8),
                    (fx + 6.4, hy - 0.8 + roar * 0.4), (fx + 3.0, hy - 1.4 + roar * 0.8), (fx, hy - 0.2), (fx - 3.0, hy - 1.4 + roar * 0.8),
                    (fx - 6.4, hy - 0.8 + roar * 0.4)]),
        GOR_BROW, sh=None)
    for s in (-1, 1):
        Ell(fx + s * 1.3, hy + 3.2, 0.8, 0.6).draw(draw, fill=dark)
    if roar:
        my = hy + 5.0 + jaw * 0.5
        cel(draw, Ell(fx, my, 2.9, 0.9 + jaw * 0.5), GOR_MOUTH, sh=None, line_color=GOR_INK, lw=0.6)
        for s in (-1, 1):
            Poly([(fx + s * 1.9 - 0.5, my - 0.9 - jaw * 0.4), (fx + s * 1.9 + 0.5, my - 0.9 - jaw * 0.4), (fx + s * 1.8, my + 0.5)]).draw(draw, fill=TOOTH)
            Poly([(fx + s * 1.5 - 0.45, my + 0.9 + jaw * 0.4), (fx + s * 1.5 + 0.45, my + 0.9 + jaw * 0.4), (fx + s * 1.5, my - 0.3)]).draw(draw, fill=TOOTH)
    else:
        stroke(draw, [(fx - 2.8, hy + 5.5), (fx, hy + 5.1), (fx + 2.8, hy + 5.5)], 0.7, dark)


def _gor_fist(draw, kx, ky, near=True, back=False, palm=False):
    """A fist, knuckles down (or, `palm`, turned to beat its chest, the knuckles toward the camera)."""
    col = GOR_HAND if near and not back else shade(GOR_HAND, 1.2)
    if palm:
        cel(draw, Ell(kx, ky, 3.4, 3.2), col, sh=(0.6, 0.6), line_color=GOR_INK)
        if near and not back:
            for k in (-1.1, 0.1, 1.3):
                stroke(draw, [(kx + k - 0.3, ky - 1.8), (kx + k, ky + 0.4)], 0.55, shade(GOR_HAND, 2.4))
        return
    cel(draw, Ell(kx, ky, 4.0, 2.8), col, sh=(0.6, 0.8), line_color=GOR_INK)
    if near and not back:
        for k in (-1.3, 1.3):
            stroke(draw, [(kx + k, ky - 1.7), (kx + k, ky + 0.2)], 0.6, shade(GOR_HAND, 2.4))


def _gor_arm(draw, pts, near=True, sheen=True, w0=5.0, w1=3.6):
    """A great arm along `pts` from the shoulder to the wrist, thick and tapering, the fur's sheen on
    its lit side, and the gold band round its wrist."""
    n = len(pts)
    widths = [w0 + (w1 - w0) * i / float(n - 1) for i in range(n)]
    col = GOR if near else shade(GOR, 0.7)
    limb = Limb(pts, widths, cap0=True)
    if near and sheen:
        cel(draw, limb, col, sh=(1.2, 0.8), hi=(1.7, 1.5), hi_tone=GOR_LT)
    else:
        cel(draw, limb, col, sh=(1.2, 0.8))
    # the band: the last stretch of the forearm before the fist
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    ln = math.hypot(bx - ax, by - ay) or 1.0
    tx, ty = (bx - ax) / ln, (by - ay) / ln
    a = (bx - tx * 3.4, by - ty * 3.4)
    m = (bx - tx * 2.2, by - ty * 2.2)
    e = (bx - tx * 1.0, by - ty * 1.0)
    gold = GOR_GOLD if near else shade(GOR_GOLD, 0.7)
    cel(draw, Limb([a, m, e], [w1 + 0.5, w1 + 0.6, w1 + 0.5], cap=False), gold, sh=(0.0, 0.6), hi=(0.4, 0.0) if near else None, lw=0.7)
    nx, ny = -ty, tx
    stroke(draw, [(m[0] + nx * w1 * 0.9, m[1] + ny * w1 * 0.9), (m[0] - nx * w1 * 0.9, m[1] - ny * w1 * 0.9)], 0.6, shade(gold, 1.3))


def _gor_rock(draw, x, y, r, spin=0.0):
    """The boulder it heaves, as the game rolls it: a lumpy rock, lit upper left, a crack across it."""
    pts = []
    for i in range(9):
        a = math.radians(spin + i * 40.0)
        rr = r * (1.0, 0.86, 0.96, 0.82, 1.0, 0.9, 0.84, 0.98, 0.88)[i]
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * 0.92))
    rock = Poly(pts)
    cel(draw, rock, GOR_ROCK, sh=(0.9, 0.9), hi=(0.6, 0.6), tone=GOR_ROCK_DK)
    stroke(draw, [(x - r * 0.3, y - r * 0.6), (x + r * 0.1, y - r * 0.05), (x - r * 0.1, y + r * 0.5)], 0.6, GOR_ROCK_DK)


def _gor_flung(draw, x, y, ang, r, spin=0.0):
    """The boulder flying up out of the slam along `ang`, two speed strokes behind it with a gap."""
    a = math.radians(ang)
    tx, ty = math.cos(a), math.sin(a)
    nx, ny = -ty, tx
    for k in (-0.5, 0.5):
        p0 = (x - tx * (r + 1.4) + nx * k * r, y - ty * (r + 1.4) + ny * k * r)
        stroke(draw, [p0, (p0[0] - tx * 3.2, p0[1] - ty * 3.2)], 0.8, GOR_DUST)
    _gor_rock(draw, x, y, r, spin)


def _gor_slam(draw, x, y, w=1.0, side=0):
    """Where the fists come down: the ground split in cracks under them, clods jumping, dust thrown
    off to one side (a twist of lobes there, not a puff either side: those are slippers)."""
    for (dx, dy, ex, ey) in ((-1.0, 0.2, -5.6, 1.4), (0.6, 0.4, 4.8, 1.8), (-0.2, 0.6, -1.8, 2.6), (0.2, 0.1, 2.6, -0.6)):
        stroke(draw, [(x + dx * w, y + dy), (x + (dx + ex) * 0.5 * w, y + (dy + ey) * 0.5 + 0.4), (x + ex * w, y + ey)], 0.8, GOR_CRACK)
    for (dx, dy, r) in ((-3.6, -3.4, 0.9), (3.0, -4.6, 0.8), (0.4, -6.0, 0.7)):
        cel(draw, Ell(x + dx * w, y + dy, r, r * 0.9), GOR_ROCK, sh=None, line_color=GOR_ROCK_DK, lw=0.5)
    if side:
        _puff(draw, x + side * 7.4 * w, y - 1.6, 2.8, GOR_DUST, drift=side * 1.2)
        _puff(draw, x + side * 10.6 * w, y - 3.6, 2.0, GOR_DUST, drift=side * 1.6)


def _gorilla_side(draw, p, cx, base, d, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    arm_sw, leg_sw = (ph * 3.0, -ph * 2.6) if walk else (0.0, 0.0)

    def hind(near, hip, foot):
        off = 0.0 if near else 2.6
        col = GOR if near else shade(GOR, 0.7)
        hx0, hy0 = hip[0] + d * off, hip[1]
        fx, fy = foot[0] + d * off, foot[1]
        cel(draw, Limb([(hx0, hy0), ((hx0 + fx) / 2.0 + d * 1.6, (hy0 + fy) / 2.0 - 0.4), (fx - d * 0.8, fy - 1.4)], [3.6, 3.0, 2.6]), col, sh=(0.8, 0.4))
        cel(draw, Ell(fx + d * 0.8, fy, 3.4, 1.7), shade(GOR_HAND, 0.8 if near else 1.8), sh=(0.0, 0.5), line_color=GOR_INK)

    if p.ready:
        # reared up on its hind legs, beating its chest: the trunk upright, the head thrown back
        # roaring, the far fist up by the jaw for the next blow and the near one on the chest
        bx = cx - d * 1.6
        trunk = [Ell(bx + d * 0.8, base - 24.6, 10.0, 10.0), Ell(bx - d * 1.4, base - 14.4, 7.8, 7.0)]
        saddle = Poly([(bx - d * 2.6, base - 35.0), (bx - d * 10.6, base - 30.0), (bx - d * 10.6, base - 11.0), (bx - d * 5.4, base - 13.0),
                       (bx - d * 3.6, base - 22.0)])
        for near in (False, True):
            k = 1.0 if near else -1.0
            hind(near, (bx - d * 1.6, base - 12.0), (bx + d * (1.6 + 1.6 * k), base - 1.4))
        _gor_arm(draw, [(bx - d * 1.0, base - 31.0), (bx - d * 3.4, base - 25.0), (bx + d * 2.6, base - 25.4)], near=False, w0=4.6, w1=3.4)
        blob(draw, trunk, GOR, sh=(1.4, 1.2), regions=[(saddle, GOR_SILVER), (_Band([saddle], (-0.4, -1.5)), shade(GOR_SILVER, 1.2)),
                                                    (Ell(bx + d * 6.0, base - 24.0, 3.8, 5.8), GOR_CHEST)])
        _gor_fist(draw, bx + d * 9.4, base - 28.0, near=False, palm=True)
        _gor_head(draw, bx + d * 4.0, base - 37.6, d, roar=1.0)
        _gor_arm(draw, _bez((bx + d * 0.6, base - 30.6), (bx - d * 0.6, base - 19.4), (bx + d * 6.8, base - 20.4), 6), w0=5.2, w1=3.8)
        _gor_fist(draw, bx + d * 8.6, base - 20.8, palm=True)
        return
    if p.strike:
        # slammed down: lunged forward, both fists driven into the ground ahead, the head down
        # between the shoulders roaring, the boulder the slam heaves flying on ahead
        bx = cx - d * 1.4
        trunk = [Ell(bx + d * 3.0, base - 15.8, 8.6, 8.0), Ell(bx - d * 6.8, base - 14.4, 6.6, 6.4)]
        saddle = Poly([(bx - d * 15.0, base - 13.0), (bx - d * 10.4, base - 13.4), (bx - d * 5.4, base - 17.0), (bx - d * 0.6, base - 21.0),
                       (bx + d * 2.0, base - 22.4), (bx + d * 2.0, base - 32.0), (bx - d * 15.0, base - 32.0)])
        _gor_slam(draw, bx + d * 15.2, base - 1.2, side=-d)
        for near in (False, True):
            k = 1.0 if near else -1.0
            hind(near, (bx - d * 7.4, base - 12.4), (bx - d * (5.2 - 1.2 * k), base - 1.4))
        _gor_arm(draw, [(bx + d * 4.6, base - 21.0), (bx + d * 10.8, base - 12.6), (bx + d * 14.4, base - 5.4)], near=False)
        _gor_fist(draw, bx + d * 14.8, base - 3.6, near=False)
        blob(draw, trunk, GOR, sh=(1.4, 1.2), regions=[(saddle, GOR_SILVER), (_Band([saddle], (-0.4, -1.5)), shade(GOR_SILVER, 1.2))])
        _gor_head(draw, bx + d * 10.2, base - 21.6, d, roar=1.0)
        _gor_arm(draw, [(bx + d * 2.8, base - 20.0), (bx + d * 9.6, base - 11.4), (bx + d * 13.0, base - 4.6)])
        _gor_fist(draw, bx + d * 13.4, base - 2.9)
        _gor_flung(draw, cx + d * 21.8, base - 35.0, -90.0 + d * 24.0, 3.0, spin=20.0)
        return
    # knuckle-walking in profile: a high shoulder hump, the back sloping down to the rump, the head
    # low and forward, long arms planted ahead of short bent legs
    bx = cx - d * 3.0
    rise = 0.6 * b

    def hind_walk(near):
        sw = leg_sw if near else -leg_sw
        lift = 1.0 if sw < 0 else 0.0
        hind(near, (bx - d * 8.4, base - 11.0), (bx - d * (7.4 - sw), base - 1.4 - lift))

    def arm(near):
        sw = arm_sw if near else -arm_sw
        off = 0.0 if near else 2.8
        lift = 1.0 if sw < 0 else 0.0
        knuckle = 0.6 * t if (near and p.idle) else 0.0          # the near hand drums its knuckles standing
        kx = bx + d * (7.0 + off + sw)
        pts = _bez((bx + d * (3.0 + off * 0.6), base - 21.4 - rise), (bx + d * (6.0 + off + sw * 0.3), base - 12.0),
                   (kx - d * 0.6, base - 4.6 - lift - knuckle), 5)
        _gor_arm(draw, pts, near=near)
        _gor_fist(draw, kx, base - 2.9 - lift - knuckle, near)

    hind_walk(False)
    arm(False)
    trunk = [Ell(bx + d * 1.0, base - 17.4 - rise * 0.5, 8.6 + 0.3 * b, 8.4 + 0.3 * b), Ell(bx - d * 8.0, base - 12.8, 6.6, 6.4)]
    # the silver saddle: a band along the top of the back, from behind the shoulder to the rump
    saddle = Poly([(bx - d * 16.0, base - 10.4), (bx - d * 11.4, base - 11.0), (bx - d * 6.4, base - 14.0), (bx - d * 2.0, base - 17.8),
                   (bx + d * 0.6, base - 20.0), (bx + d * 0.6, base - 30.0), (bx - d * 16.0, base - 30.0)])
    blob(draw, trunk, GOR, sh=(1.4, 1.2), regions=[(saddle, GOR_SILVER), (_Band([saddle], (-0.4, -1.5)), shade(GOR_SILVER, 1.2))])
    hind_walk(True)
    _gor_head(draw, bx + d * 10.4, base - 25.4 - rise + (0.0, -0.4, -0.8)[t], d)
    arm(True)


def _gorilla_front(draw, p, cx, base, back, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    s_ = 1 if not back else -1       # its right hand, on the screen's left head-on

    def legs(spread, top, lift_k=1.0, w=1.0):
        for s in (-1, 1):
            fwd = ph * s if walk else 0.0
            lift = 1.2 * lift_k if fwd < 0 else 0.0
            lx = cx + s * spread
            cel(draw, Limb([(lx - s * 0.6, top), (lx, base - 2.4 - lift)], [3.2 * w, 2.8 * w]), shade(GOR, 0.6), sh=(0.6, 0.0))
            cel(draw, Ell(lx, base - 1.3 - lift, 3.2, 1.7), shade(GOR_HAND, 1.8), sh=(0.0, 0.5), line_color=GOR_INK)

    def torso(trunk, chest_y, chest_k=1.0):
        if back:
            # the silver saddle: broad across the shoulder blades, narrowing to the small of the back
            cy = chest_y
            saddle = Poly([(cx - 8.6, cy - 5.4), (cx + 8.6, cy - 5.4), (cx + 8.0, cy + 2.6), (cx + 5.4, cy + 7.2), (cx, cy + 8.6),
                           (cx - 5.4, cy + 7.2), (cx - 8.0, cy + 2.6)])
            blob(draw, trunk, GOR, sh=(1.6, 1.4), regions=[(saddle, GOR_SILVER), (_Band([saddle], (-1.4, -1.4)), shade(GOR_SILVER, 1.2))])
            stroke(draw, [(cx, cy + 0.6), (cx, cy + 7.0)], 0.8, shade(GOR_SILVER, 2.2))
            return
        blob(draw, trunk, GOR, sh=(1.6, 1.4))
        blob(draw, [Ell(cx - 3.9, chest_y, 4.6 * chest_k, 3.6 * chest_k), Ell(cx + 3.9, chest_y, 4.6 * chest_k, 3.6 * chest_k)], GOR_CHEST, sh=(0.8, 0.9),
             line_color=GOR_INK)
        stroke(draw, [(cx, chest_y - 1.6), (cx, chest_y + 2.6)], 0.7, shade(GOR_CHEST, 2.0))

    if p.ready:
        # reared up, beating its chest: taller and narrower, the elbows out, a fist on the chest and
        # the other drawn back for the next blow, the head up roaring
        top = base - 12.0
        legs(5.4, top, 0.0, 1.2)
        trunk = [Ell(cx, base - 23.2, 11.6, 9.8), Ell(cx, base - 14.6, 9.0, 7.2)]
        hy = base - 35.2

        def arms():
            for s in (-1, 1):
                beat = s == s_
                if beat:
                    pts = _bez((cx + s * 9.6, base - 29.4), (cx + s * 18.4, base - 24.0), (cx + s * 7.2, base - 22.6), 6)
                    fist = (cx + s * 4.6, base - 22.8)
                else:
                    pts = _bez((cx + s * 9.6, base - 29.4), (cx + s * 18.6, base - 27.0), (cx + s * 13.6, base - 33.6), 6)
                    fist = (cx + s * 12.2, base - 35.0)
                _gor_arm(draw, pts, w0=5.2, w1=3.7)
                if not back:
                    _gor_fist(draw, fist[0], fist[1], palm=True)
        if back:
            # from behind the fists are at its chest, out of sight: the elbows thrown out either side
            arms()
            torso(trunk, base - 24.0)
            _gor_head(draw, cx, hy, 0, back=True)
            return
        torso(trunk, base - 24.0, 1.05)
        arms()
        _gor_head(draw, cx, hy, 0, roar=1.0)
        return
    if p.strike:
        # slammed: hunched low and wide, both fists driven into the ground before it, the head down
        # between the shoulders roaring, the boulder the slam heaves flying off
        top = base - 9.0
        legs(5.6, top)
        trunk = [Ell(cx, base - 16.2, 12.6, 9.0), Ell(cx, base - 10.6, 9.8, 6.4)]
        arms_ = [[(cx + s * 10.8, base - 21.0), (cx + s * 13.6, base - 12.4), (cx + s * 6.0, base - 5.4)] for s in (-1, 1)]
        if back:
            _gor_flung(draw, cx - s_ * 17.6, base - 40.0, -90.0 - s_ * 20.0, 3.2, spin=30.0)
            for a in arms_:
                _gor_arm(draw, a)
            torso(trunk, base - 16.0)
            _gor_head(draw, cx, base - 24.8, 0, back=True)
        else:
            torso(trunk, base - 16.0)
            for a in arms_:
                _gor_arm(draw, a)
        if not back:
            _gor_slam(draw, cx, base - 1.6, 1.1, side=-s_)
            for s in (-1, 1):
                _gor_fist(draw, cx + s * 5.4, base - 3.4)
            _gor_head(draw, cx, base - 23.6, 0, roar=1.0)
            _gor_flung(draw, cx + s_ * 17.4, base - 31.0, -90.0 + s_ * 24.0, 3.4, spin=10.0)
        else:
            _puff(draw, cx + s_ * 14.6, base - 2.4, 2.8, GOR_DUST, drift=s_ * 1.2)
            _puff(draw, cx + s_ * 17.6, base - 4.6, 2.0, GOR_DUST, drift=s_ * 1.6)
        return
    # standing on its knuckles: the shoulders as wide as it is tall, arms bowed out to the knuckles
    rise = 0.6 * b
    legs(4.8, base - 10.0)
    trunk = [Ell(cx, base - 17.6 - rise * 0.5, 12.0 + 0.3 * b, 9.4 + 0.3 * b), Ell(cx, base - 11.6, 9.4, 6.8)]
    if back:
        torso(trunk, base - 17.6 - rise * 0.5)
        _gor_head(draw, cx + (0.0, 0.4, 0.8)[t], base - 27.0 - rise, 0, back=True)
    else:
        torso(trunk, base - 17.0 - rise * 0.6, 1.0 + 0.04 * b)
    for s in (-1, 1):
        fwd = -ph * s if walk else 0.0
        drop = 0.5 if fwd > 0 else (-1.4 if fwd < 0 else 0.0)
        knuckle = 0.6 * t if (p.idle and s == -s_) else 0.0        # one hand drums its knuckles standing
        kx, ky = cx + s * 12.6, base - 2.9 + drop - knuckle
        pts = _bez((cx + s * 10.2, base - 22.4 - rise), (cx + s * 15.8, base - 13.0 + drop * 0.5), (kx, ky - 1.6), 5)
        _gor_arm(draw, pts)
        _gor_fist(draw, kx, ky, back=back)
    if not back:
        _gor_head(draw, cx, base - 27.0 - rise, 0, look=(0.0, 0.5, 1.0)[t])


def draw_gorilla(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    if d:
        _gorilla_side(draw, p, cx, base, d, ph, frame)
    else:
        _gorilla_front(draw, p, cx, base, back, ph, frame)


# ===================================================================
# CHAMELEON (86) -- turret eyes, a curled tail, colours that shift
# ===================================================================

# A lizard, not a frog: a narrow head under a tall casque, a turret eye bulging off either side of
# it and each looking its own way, thin bent legs on mitten feet, an arched and banded back, the
# tail wound into a spiral. The green is an emerald, cooler than the Meadow's grass; as it walks
# the green washes toward teal and the bands from yellow to coral, and back, one step a frame: a
# pulse, where the old order jumped both ways across the wheel and strobed.
CHAM = ((70, 184, 98), (66, 182, 122), (64, 178, 146), (66, 182, 122))
CHAM_BAND = ((252, 216, 78), (255, 180, 84), (255, 146, 104), (255, 180, 84))
CHAM_PUPIL = (40, 30, 44)
CHAM_TONGUE = (244, 110, 142)


def _cham_eye(draw, ex, ey, rad, look, col, ring):
    """A turret eye: a cone of scaly lid standing off the head, ringed in the band colour, and at
    its tip a small dark pupil that points wherever `look` says."""
    cel(draw, Ell(ex, ey, rad, rad), shade(col, 0.5), sh=(0.5, 0.5))
    Ell(ex + look[0] * rad * 0.2, ey + look[1] * rad * 0.2, rad * 0.7, rad * 0.7).draw(draw, fill=ring)
    px, py = ex + look[0] * rad * 0.38, ey + look[1] * rad * 0.38
    Ell(px, py, rad * 0.41, rad * 0.41).draw(draw, fill=CHAM_PUPIL)
    Ell(px - rad * 0.14, py - rad * 0.15, 0.7, 0.7).draw(draw, fill=(255, 255, 255))


def _cham_leg(draw, hip, knee, foot, col, d=0):
    """A thin leg bent at the knee, on a mitten of a foot: two bunches of toes gripping either
    way, flat on the ground (the old toes and claws hung under it)."""
    cel(draw, Limb([hip, knee, (foot[0], foot[1] - 0.8)], [2.0, 1.7, 1.4]), col, sh=(0.5, 0.0))
    if d:
        toes = [Ell(foot[0] + d * 1.3, foot[1], 2.1, 1.3), Ell(foot[0] - d * 1.3, foot[1] + 0.1, 1.6, 1.2)]
    else:
        toes = [Ell(foot[0] - 1.3, foot[1], 1.8, 1.3), Ell(foot[0] + 1.3, foot[1], 1.8, 1.3)]
    blob(draw, toes, col, sh=(0.0, 0.5))


def _cham_tail(draw, root, x, y, rad, flip, col, start=270.0, turns=1.15):
    """The tail: from the rump at `root` into a spiral wound about (x, y), tapering to its tip at
    the middle, with clear ground between the coils so it is a curl at game size and not a knob."""
    n = 14
    pts, widths = [root], [2.5]
    for i in range(n + 1):
        t = i / float(n)
        a = math.radians(start - 360.0 * turns * t)
        r = rad * (1.0 - 0.8 * t)
        pts.append((x + flip * math.cos(a) * r, y + math.sin(a) * r))
        widths.append(2.0 - 1.15 * t)
    cel(draw, Limb(pts, widths), col, sh=(0.5, 0.5))


def _cham_crest(draw, pts, at, col, h=2.7, hw=1.6):
    """The saw along the spine: a tooth standing up off the line `pts` at each index in `at`,
    drawn before the back that hides its foot."""
    for i in at:
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        ln = math.hypot(bx - ax, by - ay) or 1.0
        tx, ty = (bx - ax) / ln, (by - ay) / ln
        nx, ny = (ty, -tx) if tx > 0 else (-ty, tx)
        px, py = pts[i]
        cel(draw, Poly([(px - tx * hw - nx, py - ty * hw - ny), (px + nx * h, py + ny * h), (px + tx * hw - nx, py + ty * hw - ny)]),
            col, sh=None, lw=0.6)


def _cham_casque(hx, hy):
    """The casque seen head-on or from behind: a tall arch over the skull, and its far half, which
    is in shade the other side of the ridge down its middle."""
    arch = Poly(_bez((hx - 6.6, hy - 3.0), (hx - 5.8, hy - 11.8), (hx + 0.2, hy - 15.8), 7) +
                _bez((hx + 0.2, hy - 15.8), (hx + 6.2, hy - 11.8), (hx + 6.6, hy - 3.0), 7)[1:])
    far = Poly([(hx + 0.2, hy - 17.0), (hx + 9.0, hy - 17.0), (hx + 9.0, hy - 5.0), (hx + 0.9, hy - 4.2)])
    return arch, far


# Its one piece of gear, a hunter's pet's: a strap of red-brown leather round its middle, buckled in
# gold, a little pouch hanging from it. And its tongue as the game throws it (0xF27394): pink, its tip a
# sticky pad broader across than along, cupped, glossy, dripping.
CHAM_STRAP = (138, 60, 50)
CHAM_BUCKLE = (248, 206, 96)
CHAM_PAD_DK = (184, 44, 82)
CHAM_MOUTH = (150, 46, 70)


def _cham_pad(draw, x, y, ang, k=1.0, drip=True):
    """The tongue's sticky tip at (x, y), its cupped face along `ang`: broader across than along, a
    darker hollow toward the front, a gloss on it, a drop hanging off it."""
    a = math.radians(ang)
    tx, ty = math.cos(a), math.sin(a)
    pad = Poly(xform(arc_pts(0.0, 0.0, 2.2 * k, 2.7 * k, 0, 360)[:-1], x, y, ang))
    cel(draw, pad, CHAM_TONGUE, sh=(0.4, 0.4), lw=0.7)
    Poly(xform(arc_pts(0.0, 0.0, 0.9 * k, 1.7 * k, 0, 360)[:-1], x + tx * 0.7 * k, y + ty * 0.7 * k, ang)).draw(draw, fill=CHAM_PAD_DK)
    Ell(x - tx * 0.6 * k - 0.5, y - ty * 0.6 * k - 1.2 * k, 0.55 * k, 0.4 * k).draw(draw, fill=(255, 255, 255))
    if drip:
        cel(draw, Ell(x - tx * 0.4, y + 3.4 * k, 0.6 * k, 0.8 * k), mix(CHAM_TONGUE, (255, 255, 255), 0.4), sh=None, lw=0.5)


def _cham_tongue(draw, a, b, k=1.0, sag=0.6, w=0.85):
    """The tongue shot out from the mouth at `a` to its pad at `b`: a thin pink shaft sagging a little
    and a club of a pad (`w` the shaft's half-width)."""
    mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0 + sag
    cel(draw, Limb(_bez(a, (mx, my), b, 6), [w * (1.0 + 0.06 * i) for i in range(7)]), CHAM_TONGUE, sh=None, lw=0.6)
    ang = math.degrees(math.atan2(b[1] - my, b[0] - mx))
    _cham_pad(draw, b[0], b[1], ang, k)


def _cham_strap(draw, top, bot, w=1.3, buckle=True):
    """The strap round its middle, from the spine at `top` to the belly at `bot`, a gold buckle on it."""
    cel(draw, Limb([top, bot], w, cap=False), CHAM_STRAP, sh=(0.4, 0.0), lw=0.6)
    if buckle:
        bx, by = top[0] + (bot[0] - top[0]) * 0.55, top[1] + (bot[1] - top[1]) * 0.55
        cel(draw, RRect(bx - 1.1, by - 1.0, bx + 1.1, by + 1.0, 0.4), CHAM_BUCKLE, sh=None, line_color=shade(CHAM_BUCKLE, 2.4), lw=0.5)


def _cham_pouch(draw, x, y, near=True):
    """The pouch hanging from the strap: a rounded bag with a flap and a gold stud."""
    col = CHAM_STRAP if near else shade(CHAM_STRAP, 0.7)
    cel(draw, RRect(x - 2.2, y - 1.6, x + 2.2, y + 2.4, 1.0), col, sh=(0.5, 0.5), hi=(0.4, 0.4) if near else None, lw=0.6)
    cel(draw, Poly([(x - 2.3, y - 1.7), (x + 2.3, y - 1.7), (x + 1.8, y + 0.4), (x, y + 1.0), (x - 1.8, y + 0.4)]), shade(col, 0.6), sh=None, lw=0.5)
    Ell(x, y + 0.5, 0.55, 0.55).draw(draw, fill=CHAM_BUCKLE)


def draw_chameleon(draw, ox, oy, direction, frame):
    p = _pose()                                   # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    # its colours wash along the wheel and back: walking a step a frame, standing a step a breath, and
    # gathering to strike it goes over to teal and coral
    ci = frame if walk else (t if p.idle else (1 if p.ready else 2))
    col, band = CHAM[ci], CHAM_BAND[ci]
    belly = mix(lit(col, 1.3), (246, 240, 176), 0.5)
    crest = shade(col, 1.3)
    line = ink(col)
    crouch = 1.4 if p.ready else 0.0
    by = base + ([0.0, -0.8, 0.0, -0.8][frame] if walk else crouch - 0.4 * b)  # the body rides the stride; the feet stay down
    sway = [0.0, 0.7, 0.0, -0.7][frame] if walk else (0.0, 0.4, 0.8)[t] + (-0.8 if p.ready else (1.2 if p.strike else 0.0))
    curl = 1.25 if p.ready else (0.95 if p.strike else 1.15)        # how far the tail is wound
    if d:
        # a little back of the middle: the head and its tongue lead (and further back in the strike,
        # so the tongue has the tile's width to reach across)
        cx -= d * (1.6 + (2.0 if p.ready else (4.8 if p.strike else 0.0)))
        lean = d * (-0.8 if p.ready else (1.4 if p.strike else 0.0))
        tail_x = 15.0 - (2.0 if p.ready else (4.4 if p.strike else 0.0))          # wound in tight behind it to strike
        _cham_tail(draw, (cx - d * 9.4, by - 14.0), cx - d * tail_x, by - 9.8 + sway, 5.6 - (0.6 if p.strike else 0.0), d, col, turns=curl)

        def leg(u, bend, phase, near):
            sw = ph * phase * (1.0 if near else -1.0) * 2.8 if walk else 0.0
            lift = 1.2 if sw < 0 else 0.0
            off, up = (0.0, 0.0) if near else (2.8 if u > 0 else -2.6, 0.9)
            x0 = cx + d * (u + off)
            _cham_leg(draw, (x0, by - 9.4), (x0 + d * (bend + sw * 0.4), by - 5.2 - up), (x0 + d * (sw - bend * 0.3), base - 1.3 - up - lift),
                      col if near else shade(col, 0.8), d)

        leg(4.0, -1.5, 1.0, False)
        leg(-6.0, 1.5, -1.0, False)
        # the body: a leaf on its edge, the back arched high, the saw of the crest along it
        top = _bez((cx + d * 6.6 + lean, by - 17.0), (cx - d * 3.0, by - 28.4 - 0.5 * b), (cx - d * 11.4, by - 13.4), 10)
        bot = _bez((cx - d * 11.4, by - 13.4), (cx - d * 3.0, by - 3.0 + 0.4 * b), (cx + d * 7.0 + lean, by - 9.6), 8)
        _cham_crest(draw, top[::d], (2, 4, 6, 8), crest)
        body = Poly(top + bot[1:-1])
        # saddle stripes: down from the spine and no further than the flank, so the lizard stays green
        bars = [Limb([(cx + d * (u - 1.2), by - 27.0), (cx + d * (u + 0.5), by + v)], 1.2) for (u, v) in ((-6.6, -12.4), (-1.4, -11.8))]
        cel(draw, body, col, sh=(1.2, 1.2), regions=_coat([body], [(bb, band) for bb in bars] + [(_Band([body], (0.0, -3.2)), belly)], (1.2, 1.2)))
        # its strap round its middle, behind the shoulders, and the pouch on it
        _cham_strap(draw, (cx + d * 2.6, by - 23.2 - 0.4 * b), (cx + d * 3.8, by - 7.4))
        _cham_pouch(draw, cx + d * 3.0, by - 12.6 + 0.3 * b)
        leg(4.0, -1.5, 1.0, True)
        leg(-6.0, 1.5, -1.0, True)
        # the head: a blunt snout, the casque swept up and back off the skull, the turret eye on its side
        hx, hy = cx + d * 10.0 + lean, by - 19.8 + (0.8 if p.ready else 0.0)
        casque = Poly(_bez((hx + d * 5.0, hy - 3.4), (hx - d * 0.4, hy - 7.0), (hx - d * 6.8, hy - 12.4), 6) +
                      _bez((hx - d * 6.8, hy - 12.4), (hx - d * 9.2, hy - 4.6), (hx - d * 5.4, hy + 3.0), 6)[1:])
        skull = [Ell(hx, hy, 6.8, 6.0), Ell(hx + d * 5.0, hy + 2.0, 4.8, 4.2), casque]
        jaw = [(hx + d * 9.8, hy + 2.4), (hx + d * 4.4, hy + 3.3), (hx - d * 0.6, hy + 2.6)]
        throat = Poly(jaw + [(hx - d * 8.0, hy + 3.0), (hx - d * 8.0, hy + 9.0 + 0.4 * b), (hx + d * 11.0, hy + 9.0 + 0.4 * b)])
        blob(draw, skull, col, sh=(0.9, 0.9), regions=_coat(skull, [(throat, belly)], (0.9, 0.9)))
        if p.strike:
            # the jaws open on the tongue: a wedge of the mouth cut back into the snout
            cel(draw, Poly([(hx + d * 10.0, hy + 1.2), (hx + d * 3.2, hy + 2.8), (hx + d * 9.4, hy + 4.8)]), CHAM_MOUTH, sh=None, line_color=line, lw=0.6)
        else:
            stroke(draw, jaw, 0.8, line)
        Ell(hx + d * 8.4, hy - 0.2, 0.55, 0.5).draw(draw, fill=line)
        if walk:
            look = ((0.9, 0.1), (0.5, -0.7), (0.9, 0.2), (-0.7, -0.5))[frame]
        elif p.idle:
            look = ((0.9, 0.1), (0.2, -0.9), (-0.8, -0.4))[t]
        else:
            look = (1.0, 0.15)
        _cham_eye(draw, hx + d * 0.2, hy - 1.4, 4.6, (d * look[0], look[1]), col, band)
        if p.strike:
            # the tongue, shot out to the edge of the tile and no further: the renderer puts a sprite
            # in front of or behind a wall as one no wider than its tile (client/render/CLAUDE.md,
            # *Everything is sorted where it is drawn*), and the game's own tongue carries it on
            _cham_tongue(draw, (hx + d * 8.6, hy + 2.8), (ox + 32 + d * 21.6, hy + 1.6), 1.0, sag=0.4)
        return
    # head-on and from behind: the head biggest, the turrets standing out either side of it, the
    # narrow body behind on thin legs with their elbows out, the tail's curl held out to one side
    # (its own side: it changes sides on screen as the lizard turns round)
    hx, hy = cx, by - 22.8 + (1.2 if p.ready else (-0.6 if p.strike else 0.0))
    arch, far = _cham_casque(hx, hy)
    skull = [Ell(hx, hy - 0.6, 8.2, 6.6), Ell(hx, hy + 2.4, 6.6, 5.6), arch]
    body = Ell(cx, by - 10.6, 8.8 + 0.3 * b, 7.8 + 0.3 * b)
    if walk:
        looks = (((0.0, 0.3), (0.8, -0.5)), ((-0.8, -0.3), (0.1, 0.4)), ((0.2, 0.5), (-0.2, 0.5)), ((-0.1, 0.4), (0.8, 0.3)))[frame]
    elif p.idle:
        # each turret rolls its own way, and back
        looks = (((0.0, 0.3), (0.8, -0.5)), ((-0.8, -0.4), (0.3, 0.6)), ((-0.4, -0.8), (-0.7, 0.5)))[t]
    else:
        looks = ((0.55, 0.25), (-0.55, 0.25))        # both locked on what it is about to strike
    if back:
        # walking away: the head beyond, the banded back and its crest nearest, the strap and its pouch
        # across it, the tail last
        if p.strike:
            # the tongue out beyond its head, its pad clear of the head's outline on one side
            _cham_tongue(draw, (hx + 4.6, hy - 2.0), (cx + 17.4, by - 37.0), 1.0, sag=-1.0)
        for s in (-1, 1):
            bulb = Ell(hx + s * 8.3, hy - 1.0, 4.4, 4.4)
            cel(draw, bulb, shade(col, 0.5), sh=(0.5, 0.5), regions=[(_Band([bulb], (-s * 1.5, 0.5)), band)])
        blob(draw, skull, col, sh=(1.2, 1.0), regions=_coat(skull, [(far, shade(col, 0.9))]))
        for s in (-1, 1):       # the elbows of the front legs, beyond the body
            up = 0.8 if walk and ph * s < 0 else 0.0
            cel(draw, Limb([(cx + s * 6.0, by - 15.6), (cx + s * 11.2, by - 14.2 - up), (cx + s * 10.4, by - 8.6 - up)], [2.0, 1.7, 1.4]),
                shade(col, 0.8), sh=(0.5, 0.0))
        for s in (-1, 1):
            lift = 1.2 if walk and ph * s > 0 else 0.0
            _cham_leg(draw, (cx + s * 6.0, by - 8.6), (cx + s * 10.6, by - 8.2), (cx + s * 8.0, base - 1.3 - lift), col)
        arcs = [Limb(_bez((cx - w, by + v - 1.2), (cx, by + v + 1.6), (cx + w, by + v - 1.2), 6), 1.2) for (v, w) in ((-14.4, 6.2), (-8.6, 6.6))]
        cel(draw, body, col, sh=(1.4, 1.2), regions=_coat([body], [(a, band) for a in arcs], (1.4, 1.2)))
        cel(draw, Limb(_bez((cx - 8.4, by - 12.6), (cx, by - 10.2), (cx + 8.4, by - 12.6), 6), 1.3, cap=False), CHAM_STRAP, sh=(0.0, 0.4), lw=0.6)
        _cham_pouch(draw, cx - 5.0, by - 9.8)
        for (v, w, h) in ((-17.0, 1.7, 3.0), (-11.6, 1.9, 3.2), (-6.0, 2.0, 3.4)):
            cel(draw, Poly([(cx - w, by + v + 1.0), (cx + 0.3, by + v - h), (cx + w, by + v + 1.0)]), crest, sh=(0.5, 0.0), lw=0.6)
        _cham_tail(draw, (cx - 0.4, by - 4.4), cx - 14.6, by - 10.8 + sway, 5.4, -1, col, start=135.0, turns=curl)
        return
    _cham_tail(draw, (cx + 6.0, by - 8.6), cx + 15.2, by - 11.8 + sway, 5.4, 1, col, start=135.0, turns=curl)
    for s in (-1, 1):       # the hind feet, behind
        lift = 1.2 if walk and ph * s > 0 else 0.0
        _cham_leg(draw, (cx + s * 8.0, by - 7.0), (cx + s * 9.8, by - 4.6), (cx + s * 10.4, base - 2.3 - lift), shade(col, 0.8))
    cel(draw, body, col, sh=(1.4, 1.2), regions=_coat([body], [(Ell(cx, by - 8.6, 4.8, 6.0), belly)], (1.4, 1.2)))
    # its strap across its front, the buckle over the belly, the pouch at its side
    cel(draw, Limb(_bez((cx - 8.6, by - 10.0), (cx, by - 6.8), (cx + 8.6, by - 10.0), 6), 1.3, cap=False), CHAM_STRAP, sh=(0.0, 0.4), lw=0.6)
    cel(draw, RRect(cx - 1.1, by - 8.4, cx + 1.1, by - 6.4, 0.4), CHAM_BUCKLE, sh=None, line_color=shade(CHAM_BUCKLE, 2.4), lw=0.5)
    _cham_pouch(draw, cx + 6.2, by - 6.4)
    for s in (-1, 1):
        lift = 1.2 if walk and ph * s < 0 else 0.0
        _cham_leg(draw, (cx + s * 4.6, by - 12.0), (cx + s * 8.6, by - 7.4), (cx + s * 5.6, base - 1.3 - lift), col)
    gape = 1.4 if p.strike else 0.0
    jaw = [(hx - 5.0, hy + 4.4), (hx, hy + 5.3 + gape), (hx + 5.0, hy + 4.4)]
    throat = Poly(jaw + [(hx + 9.0, hy + 4.0), (hx + 9.0, hy + 9.0), (hx - 9.0, hy + 9.0), (hx - 9.0, hy + 4.0)])
    blob(draw, skull, col, sh=(1.2, 1.0), regions=_coat(skull, [(far, shade(col, 0.9)), (throat, belly)]))
    if gape:
        cel(draw, Poly(_bez((hx - 4.6, hy + 4.3), (hx, hy + 3.4), (hx + 4.6, hy + 4.3), 5) + _bez((hx + 4.6, hy + 4.3), (hx, hy + 5.3 + gape * 1.6), (hx - 4.6, hy + 4.3), 5)[1:-1]),
            CHAM_MOUTH, sh=None, line_color=line, lw=0.6)
    else:
        stroke(draw, jaw, 0.8, line)
    for s in (-1, 1):
        Ell(hx + s * 1.5, hy + 2.4, 0.55, 0.5).draw(draw, fill=line)
    if p.strike:
        # shot at the camera, seen end on: the pad big and near, low and off to the side of the face
        # shot straight at us, seen end on: a short stub of it and the pad, round and near, its cup at us
        cel(draw, Limb([(hx - 0.4, hy + 5.4), (hx - 2.4, hy + 9.4)], [1.1, 1.3]), CHAM_TONGUE, sh=None, lw=0.6)
        px_, py_ = hx - 3.0, hy + 11.0
        cel(draw, Ell(px_, py_, 3.6, 3.3), CHAM_TONGUE, sh=(0.5, 0.5), lw=0.7)
        Ell(px_ + 0.3, py_ + 0.4, 2.0, 1.8).draw(draw, fill=CHAM_PAD_DK)
        Ell(px_ - 1.6, py_ - 1.7, 0.8, 0.55).draw(draw, fill=(255, 255, 255))
        cel(draw, Ell(px_ + 1.4, py_ + 4.4, 0.7, 0.9), mix(CHAM_TONGUE, (255, 255, 255), 0.4), sh=None, lw=0.5)
    for s, lk in zip((-1, 1), looks):
        _cham_eye(draw, hx + s * 8.5, hy - 1.2, 4.6, lk, col, band)


BEAST_DRAW_FUNCTIONS = {
    'wolf': draw_wolf,
    'serpent': draw_serpent,
    'spider': draw_spider,
    'bear': draw_bear,
    'scorpion': draw_scorpion,
    'hawk': draw_hawk,
    'shark': draw_shark,
    'beetle': draw_beetle,
    'treant': draw_treant,
    'phoenix': draw_phoenix,
    'hydra': draw_hydra,
    'mantis': draw_mantis,
    'jellyfish': draw_jellyfish,
    'gorilla': draw_gorilla,
    'chameleon': draw_chameleon,
}


def main():
    for name, draw_func in BEAST_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(BEAST_DRAW_FUNCTIONS)} beast character sprites.")


if __name__ == "__main__":
    main()
