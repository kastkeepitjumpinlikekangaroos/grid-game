#!/usr/bin/env python3
"""The mobs of the Acropolis's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, the Marble Colossus's neighbours (generate_mobs_south.py), each made to hold on the
Acropolis's ground: bright meadow green, the brown earth and gravel of its hills and terraces, the
pale paving of its ruins. The two of metal share the Colossus's bronze and verdigris, so the five
are one country's:

- the Giant Bee, of the flower meadows, quick and light: a fat bee the size of a dog in the air
  over its shadow, a fuzzy body banded gold and dark brown, two big dark eyes with a glint, short
  feelers, a dark stinger behind, and two pale wings drawn as the blur of their beat, up in one
  stride frame and down in the other;
- the Satyr, of the vine terraces, quick and light: small, hunched and springy, shaggy brown goat
  legs bent back at the hock over cloven hooves, a bare tan trunk with arms to its knees, a small
  head carried low and forward under two curled horns, pointed ears, a wild dark beard, a goat's
  yellow eyes with a bar across each, a wreath of vine leaves, a short tail. Head down and horns
  first as it strides;
- the Stymphalian Bird, of the fallen temples, quick and light: a crane of bronze, long dark legs
  and a long neck, a blade of a beak, a crest of blade feathers, a red eye, wings like fans of
  knives held half open; flat hard tones, a pale edge on every blade and verdigris in the shadows,
  so it is metal and not a brown bird;
- the Bronze Bull, of the cypress hills, slow and heavy: a bull that was forged, as long and wide
  as its tile, plates of bronze riveted along seams gone green, a furnace alight in its mouth, its
  nostrils and its eyes, smoke curling off its nose, horns swept forward, short thick legs on dark
  hooves.

None has the roster's big eye (`ms_eye`): two dark compound eyes with no white in them, a yellow
eye with a bar for a pupil, a red bead, a slot of fire.

    python3 scripts/generate_mobs_acropolis.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, bez as _bez, blob, cel, clipped, creature_setup as _setup,
    generate_character, ink, lit, rot_pts as _rot, shade, stroke, xform,
)


class _Band(object):
    """A region for `blob` and `cel`: the band of a mass that a copy of it moved by `by` no longer
    covers. By (1.6, 1.6) it is the lit rim along the upper left; by (0, -1.6) the strip along its
    lower edge."""

    def __init__(self, shapes, by):
        self.shapes, self.by = shapes, by

    def draw(self, d, fill=None, outline=None, width=1):
        band = d.sub()
        for s in self.shapes:
            s.draw(band, fill=fill)
        for s in self.shapes:
            s.shift(self.by[0], self.by[1]).draw(band, fill=(0, 0, 0, 0))
        d.merge(band)


class _MarkShade(object):
    """A region: the shadow band of a mass (what a copy moved up and left by `sh` leaves
    uncovered) where it crosses `mark`."""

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


def _marks(shapes, marks, sh=(1.2, 1.2)):
    """Regions for a mass of `shapes` shaded by `sh`: each (shape, colour) marking on it, and that
    colour's own shadow tone where the mass's shadow band crosses it (a region is laid flat over
    the shading, so a marking on the shadow side would otherwise come out unshaded)."""
    out = []
    for mark, col in marks:
        out += [(mark, col), (_MarkShade(shapes, sh, mark), shade(col))]
    return out


class _Group(object):
    """A region made of several shapes: a coat's bands, a row of streaks."""

    def __init__(self, shapes):
        self.shapes = shapes

    def draw(self, d, fill=None, outline=None, width=1):
        for s in self.shapes:
            s.draw(d, fill=fill)


def _tuft(x, y, dx, dy, w):
    """A lock of fur: a spike rooted at (x, y), `w` either side of it, its point at
    (x + dx, y + dy). One of a mass's shapes, so a coat's edge is ragged and its line unbroken."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)])


def _spike(root, tip, w):
    """A sting, a claw, a horn's point: a triangle `w` either side of `root`, its point at `tip`."""
    dx, dy = tip[0] - root[0], tip[1] - root[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(root[0] + nx, root[1] + ny), tip, (root[0] - nx, root[1] - ny)])


# ===================================================================
# GIANT BEE -- the flower meadows' mob: a fat bee the size of a dog in the air, a fuzzy body in
# bands of gold and dark brown, two big dark eyes, short feelers, a sting, wings a pale blur
# ===================================================================

# Quick and light, five to a camp, and a flier as the Scrap Drone is one: it hangs ten units over
# where its shadow falls and never strides. What moves is the wings, level at a stand, up in one
# stride frame and down in the other, the body sinking under the upstroke and lifted by the
# downstroke, its tail wagging with them. Gold is a hue the meadow's green has none of, and the
# dark brown bands are darker than anything in the grass, so the stripes carry it at any size;
# the wings are the palest thing on the meadow. A wing is not drawn feather by feather as a
# bird's is: it is a lobe with a fainter one either side of it, where it was and where it will be.
BEE = (255, 192, 36)
BEE_LT = (255, 232, 128)
BEE_DK = (84, 50, 38)
BEE_LEG = (56, 36, 40)
BEE_EYE = (36, 24, 42)
BEE_SHEEN = (112, 84, 132)
BEE_WING = (232, 246, 255)
BEE_WING_FAR = (190, 220, 244)
BEE_WING_LINE = (112, 158, 204)


def _bee_lobe(x, y, s, ang, length, width):
    """A wing's outline from its root at (x, y), out to the side `s` and `ang` degrees below level
    (above, if negative): a point at the root, round at the tip."""
    pts = xform([(0.0, 0.0)] + arc_pts(length * 0.62, 0.0, length * 0.38, width, 236, 484, 18), 0.0, 0.0, ang)
    return Poly([(x + s * px, y + py) for (px, py) in pts])


def _bee_wing(draw, x, y, s, ang, length=15.6, width=5.6, far=False, blur=15.0):
    """One wing in the blur of its beat: the lobe where it is, and a fainter one either side."""
    for da in (-blur, blur):
        ghost = draw.sub()
        _bee_lobe(x, y, s, ang + da, length * 0.95, width * 0.86).draw(ghost, fill=(BEE_WING_FAR if far else BEE_WING) + (118,))
        draw.merge(ghost)
    wing = draw.sub()
    lobe = _bee_lobe(x, y, s, ang, length, width)
    cel(wing, lobe, BEE_WING_FAR if far else BEE_WING, sh=None, line_color=BEE_WING_LINE, lw=0.7)
    if not far:
        # the vein: one stroke out from the root
        tip = xform([(length * 0.72, 0.0)], 0.0, 0.0, ang)[0]
        stroke(wing, [(x + s * tip[0] * 0.25, y + tip[1] * 0.25), (x + s * tip[0], y + tip[1])], 0.7, BEE_WING_LINE)
    draw.merge(wing)


def _bee_eye(draw, x, y, rx, ry, tilt=0.0):
    """A compound eye: one dark oval with a glint, and no white or iris in it (not the roster's)."""
    eye = Poly(_rot(Ell(x, y, rx, ry).pts, x, y, tilt))
    # a sheen along its upper edge, not a second catchlight: that is the roster's eye
    cel(draw, eye, BEE_EYE, sh=None, hi=(0.7, 0.8), hi_tone=BEE_SHEEN, line=False)
    Ell(x - rx * 0.26, y - ry * 0.34, rx * 0.3, ry * 0.26).draw(draw, fill=(255, 255, 255))


def _bee_feeler(draw, root, bend, tip, far=False):
    col = shade(BEE_LEG, 0.6) if far else BEE_LEG
    blob(draw, [Limb([root, bend, tip], [0.9, 0.8, 0.7]), Ell(tip[0], tip[1], 1.2, 1.2)], col, sh=None, lw=0.5)


def _bee_leg(draw, pts, far=False):
    cel(draw, Limb(pts, [1.15, 1.0, 0.7]), shade(BEE_LEG, 0.6) if far else BEE_LEG, sh=None, lw=0.5)


def _sag(cx, y0, y1, half, sag):
    """A stripe across a round body, between `y0` and `y1`, hanging `sag` lower in the middle."""
    return Poly(_bez((cx - half, y0), (cx, y0 + sag * 2.0), (cx + half, y0), 8) + _bez((cx + half, y1), (cx, y1 + sag * 2.0), (cx - half, y1), 8))


def draw_mob_bee(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0.0, 1.0, 0.0, -1.3])
    flap = [0, 1, 0, -1][frame]
    by = base - (22.4 if d else 26.0)       # the middle of its chest: its lowest point hangs ten units over the ground
    if d:
        # in profile: the head ahead with one great eye and its feelers, the fuzzy chest, the
        # banded tail hanging behind and under it with the sting at its end, the legs tucked
        # under; the near wing beats from the top of the chest, the far one ahead of it
        bx = cx + d * 2.0
        near_a, far_a = {0: (-40.0, -64.0), 1: (-72.0, -98.0), -1: (10.0, -14.0)}[flap]
        droop = 20.0 + flap * 7.0
        tcx, tcy = bx - d * 7.4, by + 3.4

        def tail(u, v):
            """A point of the tail's own frame (+u toward the head) on the page."""
            (px, py), = xform([(u, v)], 0.0, 0.0, -droop)
            return (tcx + d * px, tcy + py)

        _bee_wing(draw, bx + d * 2.2, by - 5.4, -d, far_a, far=True)
        _bee_feeler(draw, (bx + d * 11.2, by - 3.2), (bx + d * 14.0, by - 5.6), (bx + d * 16.4, by - 5.0), far=True)
        _spike(tail(-7.6, 0.3), tail(-12.6, 1.0), 1.25).draw(draw, fill=BEE_LEG)
        abdomen = Poly([tail(u, v) for (u, v) in arc_pts(0.0, 0.0, 8.8, 6.2, 150, 510, 22)[:-1] + [(-9.6, 0.6)]])

        def band(u0, u1):
            return Poly([tail(u, v) for (u, v) in _bez((u0, -8.0), (u0 - 2.6, 0.0), (u0, 8.0), 6) + _bez((u1, 8.0), (u1 - 2.6, 0.0), (u1, -8.0), 6)])

        cel(draw, abdomen, BEE, sh=(1.1, 1.1), regions=_marks([abdomen], [(_Group([band(1.6, 4.2), band(-3.4, -0.8), band(-12.0, -5.6)]), BEE_DK)], (1.1, 1.1)))
        chest = [Ell(bx + d * 1.2, by - 0.4, 6.8, 6.4)]
        chest += [_tuft(bx + d * (1.2 + u), by - 0.4 + v, d * du, dv, 1.9) for (u, v, du, dv) in
                  ((-5.6, -3.0, -2.6, -1.6), (-6.4, 0.8, -2.8, 0.6), (-4.6, 4.4, -2.0, 2.2), (-0.6, 6.0, -0.4, 2.6), (3.4, 5.2, 0.8, 2.4), (-2.6, -5.8, -1.2, -2.4), (1.6, -6.2, 0.4, -2.4))]
        ruff = Poly([(bx + d * 4.4, by - 9.0), (bx + d * 10.0, by - 9.0), (bx + d * 10.0, by + 9.0), (bx + d * 4.0, by + 9.0), (bx + d * 5.6, by)])
        # the back of the chest is the first dark band
        saddle = Poly([(bx - d * 1.6, by - 10.0), (bx - d * 0.2, by), (bx - d * 1.6, by + 10.0), (bx - d * 12.0, by + 10.0), (bx - d * 12.0, by - 10.0)])
        blob(draw, chest, BEE, sh=(1.1, 1.1), regions=_marks(chest, [(ruff, BEE_LT), (saddle, BEE_DK)], (1.1, 1.1)))
        head = Ell(bx + d * 9.2, by + 0.6, 4.9, 5.2)
        cap = Poly([(bx + d * 3.0, by - 6.0), (bx + d * 15.0, by - 6.0), (bx + d * 15.0, by - 2.6), (bx + d * 10.0, by - 2.2), (bx + d * 7.0, by + 0.6), (bx + d * 3.0, by + 2.0)])
        cel(draw, head, BEE, sh=(0.8, 0.8), regions=_marks([head], [(cap, BEE_DK)], (0.8, 0.8)))
        _spike((bx + d * 12.6, by + 3.8), (bx + d * 13.4, by + 6.8), 1.0).draw(draw, fill=BEE_LEG)
        _bee_eye(draw, bx + d * 10.2, by + 0.4, 2.9, 3.6, d * 14.0)
        _bee_feeler(draw, (bx + d * 8.0, by - 4.2), (bx + d * 8.6, by - 8.6), (bx + d * 10.8, by - 10.6))
        for pts in ([(bx + d * 4.6, by + 4.8), (bx + d * 6.4, by + 7.6), (bx + d * 5.0, by + 9.8)],
                    [(bx + d * 1.2, by + 5.6), (bx + d * 1.4, by + 8.6), (bx - d * 0.8, by + 10.2)],
                    [(bx - d * 2.2, by + 5.2), (bx - d * 4.2, by + 7.8), (bx - d * 6.8, by + 8.4)]):
            _bee_leg(draw, pts)
        _bee_wing(draw, bx + d * 0.2, by - 5.2, -d, near_a)
        return
    ang = {0: -16.0, 1: -56.0, -1: 30.0}[flap]
    wag = flap * 0.7
    if back:
        # flying away: the banded tail nearest, its sting toward the camera, the fuzzy chest over
        # it and the dark back of the head beyond, the feelers' tips over that
        for s in (-1, 1):
            _bee_feeler(draw, (cx + s * 2.0, by - 8.0), (cx + s * 3.6, by - 11.6), (cx + s * 5.8, by - 12.4), far=True)
        cel(draw, Ell(cx, by - 6.6, 5.4, 4.4), BEE_DK, sh=(0.8, 0.8))
        chest = [Ell(cx, by - 1.4, 8.2, 6.6)]
        for s in (-1, 1):
            chest += [_tuft(cx + s * 7.2, by - 3.4, s * 2.8, -1.4, 1.9), _tuft(cx + s * 7.8, by + 0.6, s * 2.8, 1.0, 1.9), _tuft(cx + s * 3.4, by - 7.2, s * 1.2, -2.4, 1.8)]
        blob(draw, chest, BEE, sh=(1.1, 1.1), regions=_marks(chest, [(_sag(cx, by - 4.4, by + 6.0, 12.0, 0.6), BEE_DK)], (1.1, 1.1)))
        ty = by + 6.0 + wag
        _spike((cx, ty + 6.4), (cx, ty + 9.6), 1.3).draw(draw, fill=BEE_LEG)
        tail = [Ell(cx, ty, 7.9, 7.0), Poly([(cx - 4.6, ty + 4.6), (cx, ty + 8.2), (cx + 4.6, ty + 4.6)])]
        bands = _Group([_sag(cx, ty - 4.6, ty - 1.8, 9.0, 0.9), _sag(cx, ty + 0.8, ty + 3.4, 9.0, 0.9), _sag(cx, ty + 5.6, ty + 10.0, 9.0, 0.6)])
        blob(draw, tail, BEE, sh=(1.1, 1.1), regions=_marks(tail, [(bands, BEE_DK)], (1.1, 1.1)))
        for s in (-1, 1):
            _bee_wing(draw, cx + s * 3.6, by - 3.4, s, ang)
        return
    # head-on: the face is the fuzzy ball of its head and chest, two great eyes set wide, a dark
    # cap between the feelers; the banded tail hangs under it to the sting, the legs tucked before it
    for s in (-1, 1):
        _bee_wing(draw, cx + s * 4.6, by - 3.6, s, ang)
    ty = by + 5.2 + wag
    _spike((cx, ty + 6.6), (cx, ty + 9.8), 1.3).draw(draw, fill=BEE_LEG)
    tail = [Ell(cx, ty, 7.4, 6.6), Poly([(cx - 4.4, ty + 4.4), (cx, ty + 8.0), (cx + 4.4, ty + 4.4)])]
    bands = _Group([_sag(cx, ty + 0.2, ty + 2.8, 9.0, 0.8), _sag(cx, ty + 5.2, ty + 10.0, 9.0, 0.6)])
    blob(draw, tail, BEE, sh=(1.1, 1.1), regions=_marks(tail, [(bands, BEE_DK)], (1.1, 1.1)))
    for s in (-1, 1):
        _bee_leg(draw, [(cx + s * 6.0, by + 2.6), (cx + s * 8.6, by + 5.2 + wag * 0.5), (cx + s * 7.4, by + 7.8 + wag)])
        _bee_feeler(draw, (cx + s * 2.2, by - 8.4), (cx + s * 3.2, by - 12.0), (cx + s * 5.6, by - 13.2))
    face = [Ell(cx, by - 2.2, 8.6, 7.4)]
    for s in (-1, 1):
        face += [_tuft(cx + s * 7.6, by - 3.6, s * 2.8, -1.2, 1.9), _tuft(cx + s * 7.8, by + 0.4, s * 2.8, 1.4, 1.9), _tuft(cx + s * 5.4, by + 3.4, s * 2.2, 2.4, 1.8),
                 _tuft(cx + s * 1.8, by + 4.6, s * 0.4, 2.4, 1.8)]
    cap = Poly(_bez((cx - 5.6, by - 12.0), (cx, by - 3.4), (cx + 5.6, by - 12.0), 8))
    ruff = Poly(_bez((cx - 11.0, by + 0.6), (cx, by + 4.4), (cx + 11.0, by + 0.6), 8) + [(cx + 11.0, by + 9.0), (cx - 11.0, by + 9.0)])
    blob(draw, face, BEE, sh=(1.1, 1.1), regions=_marks(face, [(cap, BEE_DK), (ruff, BEE_LT)], (1.1, 1.1)))
    for s in (-1, 1):
        _bee_eye(draw, cx + s * 4.2, by - 2.6, 2.9, 3.9, s * 12.0)
    stroke(draw, [(cx - 1.3, by + 1.6), (cx, by + 2.5), (cx + 1.3, by + 1.6)], 0.8, BEE_DK)


# ===================================================================
# SATYR -- the vine terraces' mob: small, hunched and springy, shaggy goat legs bent back at the
# hock, a bare tan trunk with long arms, a small head under two curled horns, a wild beard
# ===================================================================

# Quick and light, four to a camp. It walks upright and so is built to be nobody's character: no
# rig, a head under half a player's and carried ahead of the shoulders and below them, arms that
# hang to the knees, and from the waist down a goat, the thigh a fat shaggy mass, the leg under it
# turning back at the hock and ending on a cloven hoof. The horns are a ram's, a curl as big as
# the head either side of it, which is the shape nobody else has and the first thing seen; in the
# stride frames the head goes down and they lead. Three values, for the terraces' brown earth and
# the green between the vines: dark fur and darker hair and beard, a pale tan trunk and face, pale
# bone horns; the wreath's green is darker than the meadow's and has a bunch of grapes in it.
# Its eyes are a goat's, yellow with a bar across each.
SAT_SKIN = (246, 200, 150)
SAT_FUR = (122, 76, 52)
SAT_FUR_LT = (184, 128, 82)
SAT_HAIR = (58, 38, 46)
SAT_HORN = (242, 224, 180)
SAT_HOOF = (46, 36, 46)
SAT_LEAF = (56, 138, 60)
SAT_LEAF_LT = (126, 198, 78)
SAT_GRAPE = (148, 78, 176)
SAT_EYE = (255, 216, 56)
SAT_PUPIL = (42, 28, 34)
SAT_EAR = (226, 142, 126)


def _place(pts, x, y, d=1.0, tilt=0.0, k=1.0):
    """Local points (+u the way it faces, +v down the page) on the page, about (x, y): turned
    `tilt` degrees nose down, then facing `d`."""
    return [(x + d * px, y + py) for (px, py) in xform(pts, 0.0, 0.0, tilt, k)]


def _ell(u, v, rx, ry, n=None):
    return arc_pts(u, v, rx, ry, 0.0, 360.0, n)[:-1]


def _tuft_pts(u, v, du, dv, w):
    return _tuft(u, v, du, dv, w).pts


def _curl(cu, cv, r0, r1, a0, a1, n=14):
    """Points along a spiral about (cu, cv), from radius `r0` at `a0` degrees to `r1` at `a1`."""
    out = []
    for i in range(n + 1):
        t = i / float(n)
        r, a = r0 + (r1 - r0) * t, math.radians(a0 + (a1 - a0) * t)
        out.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    return out


def _sat_horn(draw, put, cu, cv, r0, r1, a0, a1, far=False, w0=2.4):
    """A ram's horn: a curl thick at its root and thin at its tip, ridged across. `put` takes its
    own points to the page."""
    n = 14
    pts = _curl(cu, cv, r0, r1, a0, a1, n)
    widths = [w0 + (0.7 - w0) * i / float(n) for i in range(n + 1)]
    col = shade(SAT_HORN, 1.3) if far else SAT_HORN
    cel(draw, Poly(put(Limb(pts, widths, cap=False).pts)), col, sh=(0.6, 0.6), lw=0.8)
    if far:
        return
    for i in (2, 4, 6, 8):
        (x, y), w = pts[i], widths[i] * 0.72
        ln = math.hypot(x - cu, y - cv) or 1.0
        nx, ny = (x - cu) / ln, (y - cv) / ln
        stroke(draw, put([(x - nx * w, y - ny * w), (x + nx * w, y + ny * w)]), 0.6, shade(SAT_HORN, 2.2))


def _sat_leaf(draw, put, u, v, ang, col, length=4.6, width=3.0):
    w = width * 0.5
    local = [(0.0, 0.0), (length * 0.3, -w), (length * 0.72, -w * 0.75), (length, 0.0), (length * 0.72, w * 0.75), (length * 0.3, w)]
    cel(draw, Poly(put(xform(local, u, v, ang))), col, sh=None, lw=0.6)


def _sat_grapes(draw, put, u, v):
    berries = [(0.0, 0.0), (1.7, 0.2), (0.8, 1.6)]
    blob(draw, [Poly(put(_ell(u + a, v + b, 1.15, 1.15, 10))) for (a, b) in berries], SAT_GRAPE, sh=(0.5, 0.5), lw=0.5)
    (gx, gy), = put([(u - 0.3, v - 0.3)])
    Ell(gx, gy, 0.45, 0.45).draw(draw, fill=lit(SAT_GRAPE, 2.4))


def _sat_eye(draw, put, u, v, side, k=1.0):
    """A goat's eye: yellow, a dark bar across it for a pupil, under a brow that comes down
    toward the nose. `side` is which way the brow rises (in the head's own frame). Its rim is the
    skin's own line, not a dark ring: ringed, a pair of them was a pair of spectacles."""
    Poly(put(_ell(u, v, 2.2 * k, 1.9 * k, 12))).draw(draw, fill=shade(SAT_SKIN, 3.4))
    Poly(put(_ell(u, v + 0.1, 1.85 * k, 1.55 * k, 12))).draw(draw, fill=SAT_EYE)
    Poly(put([(u - 1.3 * k, v - 0.3 * k), (u + 1.3 * k, v - 0.3 * k), (u + 1.3 * k, v + 0.5 * k), (u - 1.3 * k, v + 0.5 * k)])).draw(draw, fill=SAT_PUPIL)
    Poly(put([(u - side * 2.6 * k, v - 0.9 * k), (u + side * 2.7 * k, v - 2.5 * k), (u + side * 2.5 * k, v - 3.5 * k), (u - side * 2.8 * k, v - 2.0 * k)])).draw(draw, fill=SAT_HAIR)


def _sat_hoof(draw, x, y, d, far=False):
    """A cloven hoof in profile, its fetlock at (x, y) and its sole 1.6 under that."""
    cel(draw, Poly([(x - d * 1.8, y + 0.4), (x + d * 1.2, y - 0.9), (x + d * 3.3, y + 1.6), (x - d * 1.8, y + 1.6)]), shade(SAT_HOOF, 0.6) if far else SAT_HOOF, sh=None, lw=0.6)


def _sat_head_side(draw, hx, hy, d, tilt):
    def put(pts):
        return _place(pts, hx, hy, d, tilt)

    _sat_horn(draw, put, -1.6, -3.8, 4.4, 2.8, -30.0, -240.0, far=True, w0=2.2)
    hair = [Poly(put(_ell(-1.8, -0.8, 6.0, 5.6))), Poly(put(_tuft_pts(-6.4, 1.6, -3.0, 2.6, 2.0))), Poly(put(_tuft_pts(-5.0, 3.6, -1.8, 3.6, 1.9))),
            Poly(put(_tuft_pts(-6.8, -2.4, -2.8, -0.6, 1.8)))]
    blob(draw, hair, SAT_HAIR, sh=(0.8, 0.8))
    face = [Poly(put(_ell(0.6, 0.4, 5.0, 4.9))), Poly(put([(2.0, -3.4), (6.6, -0.6), (7.0, 1.8), (4.8, 3.6), (3.8, 5.0), (0.5, 5.2)]))]
    cap = Poly(put([(-8.0, -8.0), (5.0, -8.0), (4.4, -3.2), (2.2, -2.2), (0.2, -3.2), (-1.4, 0.5), (-1.8, 7.0), (-8.0, 7.0)]))
    blob(draw, face, SAT_SKIN, sh=(0.8, 0.8), regions=_marks(face, [(cap, SAT_HAIR)], (0.8, 0.8)))
    Poly(put(_ell(6.3, 0.8, 0.7, 0.6, 8))).draw(draw, fill=shade(SAT_SKIN, 3.2))
    stroke(draw, put([(4.4, 3.0), (6.6, 2.4)]), 0.7, shade(SAT_SKIN, 3.2))
    _sat_eye(draw, put, 3.3, -0.5, -1.0, 1.15)
    # the beard: wild, from the jaw to the chest
    beard = [Poly(put([(-0.6, 3.4), (4.6, 3.6), (5.0, 6.0), (2.2, 6.4), (-1.0, 5.6)])), Poly(put(_tuft_pts(3.6, 5.6, 1.6, 5.6, 2.0))),
             Poly(put(_tuft_pts(1.6, 5.8, -0.2, 5.8, 2.0))), Poly(put(_tuft_pts(0.0, 5.0, -2.2, 3.8, 1.8)))]
    blob(draw, beard, SAT_HAIR, sh=(0.6, 0.6))
    # the ear, long and pointed, out behind from under the horn
    ear = Poly(put([(-2.6, 0.6), (-9.6, 2.2), (-8.0, 3.4), (-3.0, 3.6)]))
    cel(draw, ear, SAT_SKIN, sh=(0.5, 0.5), regions=[(Poly(put([(-3.4, 1.6), (-8.4, 2.6), (-3.6, 3.0)])), SAT_EAR)], lw=0.7)
    _sat_horn(draw, put, -3.4, -3.0, 4.4, 2.6, -30.0, -318.0, w0=2.2)
    # the wreath: its leaves before the horn's root and behind it; the grapes hang at its left temple
    for (u, v, a, col) in ((3.6, -3.6, -28.0, SAT_LEAF_LT), (1.8, -4.2, -80.0, SAT_LEAF), (-7.4, 0.6, 165.0, SAT_LEAF_LT)):
        _sat_leaf(draw, put, u, v, a, col)
    if d < 0:
        _sat_grapes(draw, put, 1.0, -6.6)


def _sat_head_front(draw, hx, hy, back, nod):
    """The head from in front or behind: the horns' curls either side of it, the ears hanging out
    from under them. `nod` is how far the head is down (0 to 1): the face slides down the skull,
    the beard hangs lower and the horns come forward."""
    def put(pts):
        return _place(pts, hx, hy)

    hair = [Poly(put(_ell(0.0, -0.8, 6.8, 6.0)))]
    for s in (-1, 1):
        hair += [Poly(put(_tuft_pts(s * 3.0, -6.0, s * 1.2, -2.8, 1.8))), Poly(put(_tuft_pts(s * 5.6, 3.0, s * 2.2, 3.2, 1.9)))]
    hair.append(Poly(put(_tuft_pts(0.0, -6.4, 0.2, -3.0, 1.9))))
    if back:
        for u in (-3.4, 0.0, 3.4):
            hair.append(Poly(put(_tuft_pts(u, 4.6, u * 0.15, 4.4 - abs(u) * 0.3, 2.2))))
    for s in (-1, 1):
        ear = Poly(put([(s * 4.4, 0.4), (s * 12.8, 1.8), (s * 11.4, 3.4), (s * 4.8, 3.8)]))
        cel(draw, ear, SAT_SKIN, sh=(0.5, 0.5), lw=0.7, regions=[] if back else [(Poly(put([(s * 5.6, 1.6), (s * 11.4, 2.4), (s * 5.8, 3.0)])), SAT_EAR)])
    blob(draw, hair, SAT_HAIR, sh=(0.8, 0.8))
    if not back:
        f = nod * 1.0
        face = Poly(put(_ell(0.0, 0.8 + f, 5.5, 5.0 - f * 0.5)))
        fringe = Poly(put([(-7.0, -8.0), (7.0, -8.0), (7.0, -0.8 + f), (4.8, -2.4 + f), (3.2, -1.2 + f), (1.4, -2.8 + f), (0.0, -1.5 + f), (-1.4, -2.8 + f),
                           (-3.2, -1.2 + f), (-4.8, -2.4 + f), (-7.0, -0.8 + f)]))
        cel(draw, face, SAT_SKIN, sh=(0.8, 0.8), regions=_marks([face], [(fringe, SAT_HAIR)], (0.8, 0.8)))
        for s in (-1, 1):
            _sat_eye(draw, put, s * 2.9, 0.7 + f, s, 0.9)
        Poly(put([(-1.2, 2.6 + f), (1.2, 2.6 + f), (0.0, 3.9 + f)])).draw(draw, fill=shade(SAT_SKIN, 3.2))
        beard = [Poly(put([(-4.6, 2.6 + f), (-3.0, 4.4 + f), (0.0, 5.0 + f), (3.0, 4.4 + f), (4.6, 2.6 + f), (4.4, 6.0 + f), (0.0, 7.4 + f), (-4.4, 6.0 + f)]))]
        for (u, dv, w) in ((-3.0, 4.0, 1.8), (-1.2, 5.6, 1.9), (1.2, 5.6, 1.9), (3.0, 4.0, 1.8), (0.0, 6.8, 1.6)):
            beard.append(Poly(put(_tuft_pts(u, 6.0 + f, u * 0.3, dv + nod * 1.0, w))))
        blob(draw, beard, SAT_HAIR, sh=(0.6, 0.6))
    k = 1.0 + nod * 0.08
    for s in (-1, 1):
        def side(pts, s=s):
            return _place(pts, hx, hy - nod * 0.8, s, 0.0, k)

        _sat_horn(draw, side, 6.6, -3.8, 4.5, 2.4, 205.0, 500.0, w0=2.2)
    # the wreath: across the brow before the horns' roots, or round the back of the head; the
    # grapes hang at its left temple
    v = -1.8 if back else -3.4
    for (u, a, col) in ((-4.6, -165.0, SAT_LEAF_LT), (-2.4, -125.0, SAT_LEAF), (0.0, -90.0, SAT_LEAF_LT), (2.4, -55.0, SAT_LEAF), (4.6, -15.0, SAT_LEAF_LT)):
        _sat_leaf(draw, put, u, v + abs(u) * 0.2, a, col)
    m = -1.0 if back else 1.0
    _sat_grapes(draw, put, m * 5.0 - 0.8, v + 0.6)


def _satyr_side(draw, cx, base, d, step):
    # springing along in profile: bent forward from the hips, the head out ahead of the chest and
    # below the shoulders, the long arms swinging, the legs folded like a goat's
    bx = cx - d * 2.4
    lean = abs(step)

    def at(u, v):
        return (bx + d * u, base - v)

    def leg(near):
        sw = (step if near else -step) * 3.8
        off = 0.0 if near else 1.9
        lift = 1.8 if sw > 0 else 0.0
        hip = at(-2.4 + off, 14.4)
        knee = at(2.9 + off + sw * 0.45, 9.6 + lift * 0.5)
        hock = at(-3.2 + off + sw * 0.9, 5.6 + lift)
        fet = at(-0.6 + off + sw, 1.6 + lift)
        shag = [Limb([hip, knee], [5.3, 3.6], cap0=True), Limb([knee, hock], [3.2, 2.1]), Limb([hock, fet], [1.9, 1.6]),
                _tuft(hip[0] - d * 4.4, hip[1] + 0.6, -d * 2.4, 2.8, 1.9), _tuft(hip[0] - d * 2.6, hip[1] + 3.6, -d * 2.0, 2.6, 1.8),
                _tuft(hock[0] - d * 1.6, hock[1] - 0.4, -d * 2.2, 1.0, 1.4), _tuft(fet[0] - d * 1.0, fet[1] - 0.6, -d * 2.0, 0.8, 1.2)]
        _sat_hoof(draw, fet[0], fet[1], d, far=not near)
        if near:
            blob(draw, shag, SAT_FUR, sh=(1.0, 0.8), regions=[(_Band(shag, (1.3, 1.1)), SAT_FUR_LT)])
        else:
            blob(draw, shag, shade(SAT_FUR, 1.3), sh=(1.0, 0.8))

    def arm(near):
        sw = (-step if near else step) * 3.0
        off = 0.0 if near else 1.6
        sh_ = at(4.4 + lean * 1.2 + off, 25.4 - lean * 1.0)
        el = at(5.6 + lean * 1.2 + off + sw * 0.35, 17.8)
        hand = at(9.0 + lean * 1.0 + off + sw, 11.6 + abs(sw) * 0.3)
        col = SAT_SKIN if near else shade(SAT_SKIN, 1.0)
        cel(draw, Limb([sh_, el, hand], [2.5, 2.1, 1.9], cap0=True), col, sh=(0.7, 0.4))
        cel(draw, Ell(hand[0] + d * 0.4, hand[1] + 0.8, 2.5, 2.4), col, sh=(0.6, 0.6))

    arm(False)
    leg(False)
    # the tail: a short tuft, up
    wag = step * 1.2
    blob(draw, [_tuft(bx - d * 6.4, base - 15.4, -d * (4.4 - wag), -5.6, 2.4), _tuft(bx - d * 7.0, base - 14.6, -d * 5.6, -2.2 - wag, 2.0)], SAT_HORN, sh=(0.7, 0.7),
         line_color=ink(SAT_FUR))
    shoulder = at(4.4 + lean * 1.2, 25.4 - lean * 1.0)
    # a ridge of hair down the spine
    blob(draw, [_tuft(shoulder[0] - d * (2.6 + k * 2.2), shoulder[1] - 3.4 + k * 2.6, -d * 3.0, -1.8, 1.9) for k in (0, 1, 2)], SAT_HAIR, sh=None)
    trunk = Limb([at(-2.6, 14.2), at(0.8 + lean * 0.5, 20.0), shoulder], [5.4, 5.3, 4.5], cap0=True)
    cel(draw, trunk, SAT_SKIN, sh=(1.2, 1.0))
    leg(True)
    hx, hy = at(11.0 + lean * 2.2, 27.4 - lean * 3.2)
    cel(draw, Limb([(shoulder[0] + d * 0.6, shoulder[1] - 0.4), (hx - d * 2.0, hy + 2.0)], [3.0, 2.8], cap=False), SAT_SKIN, sh=(0.8, 0.6))
    _sat_head_side(draw, hx, hy, d, 4.0 + lean * 24.0)
    arm(True)


def draw_mob_satyr(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0.0, -1.4, 0.0, -1.4])
    step = float(ph)
    if d:
        _satyr_side(draw, cx, base, d, step)
        return
    # head-on and from behind: the horns the widest thing on it, the head hung before the chest
    # (from behind, sunk between the shoulders), the arms out and down to the knees, the goat's
    # legs bowed, knees out and hocks in. Each stride a hoof lifts, the arms swing and the head
    # goes down.
    nod = abs(step)
    m = -1.0 if back else 1.0

    def legs():
        shag = [Ell(cx, base - 14.6, 6.6, 3.8)]
        hooves = []
        for s in (-1, 1):
            lift = 2.0 if step * s > 0 else 0.0
            hip = (cx + s * 3.4, base - 14.2)
            knee = (cx + s * 7.0, base - 10.2 - lift * 0.5)
            hock = (cx + s * 3.6, base - 6.4 - lift)
            fet = (cx + s * 4.8, base - 2.0 - lift)
            shag += [Limb([hip, knee], [4.8, 3.4], cap0=True), Limb([knee, hock], [2.7, 1.7]), Limb([hock, fet], [1.45, 1.35]),
                     _tuft(knee[0] + s * 2.6, knee[1] - 2.4, s * 2.6, 1.8, 1.8), _tuft(knee[0] + s * 2.4, knee[1] + 0.6, s * 2.2, 2.4, 1.7),
                     _tuft(hock[0] + s * 1.4, hock[1] + 0.4, s * 2.0, 1.2, 1.3)]
            hooves.append(fet)
        for (fx, fy) in hooves:
            # cloven: two toes
            for k in (-1, 1):
                cel(draw, Poly([(fx + k * 0.2, fy - 0.8), (fx + k * 2.2, fy - 0.6), (fx + k * 2.7, fy + 1.9), (fx + k * 0.3, fy + 1.9)]), SAT_HOOF, sh=None, lw=0.5)
        blob(draw, shag, SAT_FUR, sh=(1.0, 0.8), regions=[(_Band(shag, (1.3, 1.1)), SAT_FUR_LT)])

    def arm(s):
        sw = step * s * m            # toward the camera: lower on the screen
        sh_ = (cx + s * 7.0, base - 25.0 + nod * 0.6)
        el = (cx + s * 9.6, base - 18.4 + sw * 0.5)
        hand = (cx + s * 8.8, base - 11.8 + sw * 1.4)
        cel(draw, Limb([sh_, el, hand], [2.5, 2.1, 1.9], cap0=True), SAT_SKIN, sh=(0.7, 0.4))
        cel(draw, Ell(hand[0], hand[1] + 0.8, 2.5, 2.4), SAT_SKIN, sh=(0.6, 0.6))

    legs()
    trunk = [Ell(cx, base - 23.6 + nod * 0.5, 7.4, 4.4), Ell(cx, base - 19.4, 6.0, 5.4)]
    if back:
        # the tail over the fur, the ridge of hair down the spine
        ridge = Poly([(cx - 1.9, base - 30.0), (cx + 1.9, base - 30.0), (cx + 2.4, base - 25.6), (cx + 1.0, base - 26.2), (cx + 2.0, base - 22.0), (cx + 0.7, base - 22.8),
                      (cx + 1.5, base - 18.4), (cx, base - 14.0), (cx - 1.5, base - 18.4), (cx - 0.7, base - 22.8), (cx - 2.0, base - 22.0), (cx - 1.0, base - 26.2),
                      (cx - 2.4, base - 25.6)])
        blob(draw, trunk, SAT_SKIN, sh=(1.2, 1.0), regions=_marks(trunk, [(ridge, SAT_HAIR)], (1.2, 1.0)))
        wag = step * 1.4
        blob(draw, [_tuft(cx, base - 13.0, wag * 1.4, -7.4, 2.8), _tuft(cx - 0.8, base - 13.0, -3.6 + wag, -4.6, 2.0), _tuft(cx + 0.8, base - 13.0, 3.6 + wag, -4.6, 2.0)],
             SAT_HORN, sh=(0.7, 0.7), line_color=ink(SAT_FUR))
        for s in (-1, 1):
            arm(s)
        _sat_head_front(draw, cx, base - 30.6 + nod * 1.8, True, nod)
        return
    blob(draw, trunk, SAT_SKIN, sh=(1.2, 1.0))
    for s in (-1, 1):
        stroke(draw, _bez((cx + s * 1.0, base - 21.6), (cx + s * 3.4, base - 20.4), (cx + s * 5.0, base - 22.4), 5), 0.7, shade(SAT_SKIN, 2.4))
    Ell(cx, base - 17.2, 0.7, 0.8).draw(draw, fill=shade(SAT_SKIN, 2.8))
    for s in (-1, 1):
        arm(s)
    _sat_head_front(draw, cx, base - 30.0 + nod * 2.8, False, nod)


# ===================================================================
# STYMPHALIAN BIRD -- the fallen temples' mob: a crane of bronze, long dark legs and a long neck,
# a blade of a beak, a crest of blade feathers, a red eye, wings like fans of knives half open
# ===================================================================

# Quick and light, and it looses its feathers like darts from a few cells off. A crane's build,
# which no bird of the roster has (the Hawk is a round slate falcon, the Raptor an eagle, the
# Griffin four-legged and gold, the Harpy a girl in purple feathers): a small body carried high on
# thin dark legs, an S of a neck, a head that is mostly beak. And made of metal, which is said
# three ways: every feather is a knife, one straight edge and one curved, drawn singly and never
# as a soft mass; every tone is flat and hard-edged, a pale edge along the top of each blade and
# of each plate where the light catches it; and the shadow side is not a darker brown but
# verdigris, the Colossus's green. In one warm bronze from crest to tail it was an orange fowl
# with a tail of flames: the blades are dark bronze and dark copper by turns, far darker than the
# gravel, the plates (the body, the wing's arm, the head) are the Colossus's bronze, and the pale
# edges are nearly white.
STY = (192, 126, 52)
STY_DK = (122, 74, 46)
STY_CU = (150, 66, 52)
STY_HI = (255, 238, 172)
STY_VERD = (66, 166, 144)
STY_VERD_DK = (38, 108, 102)
STY_LEG = (56, 48, 66)
STY_BEAK = (252, 220, 124)
STY_EYE = (242, 44, 40)
STY_SOCKET = (44, 32, 50)


def _sty_blade(draw, root, tip, w, col=STY_DK, far=False, lw=0.7):
    """A feather that is a knife, from `root` to its point at `tip`, `w` across: a straight
    spine along its upper side with the light on it, a curved edge below, verdigris at its root.
    A far one is one flat dark tone."""
    dx, dy = tip[0] - root[0], tip[1] - root[1]
    ln = math.hypot(dx, dy) or 1.0
    c, sn = dx / ln, dy / ln
    flip = (1.0 if c > 0 else -1.0) if abs(c) > 0.2 else (-1.0 if sn > 0 else 1.0)

    def put(pts):
        return Poly(xform(pts, root[0], root[1], math.degrees(math.atan2(dy, dx)), 1.0, flip))

    blade = put([(0.0, -0.5 * w), (0.6 * ln, -0.44 * w), (ln, 0.0), (0.72 * ln, 0.4 * w), (0.34 * ln, 0.6 * w), (0.0, 0.5 * w)])
    if far:
        cel(draw, blade, shade(col, 1.6), sh=None, lw=lw)
        return
    edge = put([(0.16 * ln, -0.5 * w), (0.6 * ln, -0.44 * w), (ln, 0.0), (0.6 * ln, 0.0), (0.16 * ln, -0.06 * w)])
    green = put([(0.0, -0.5 * w), (0.22 * ln, -0.5 * w), (0.3 * ln, 0.62 * w), (0.0, 0.5 * w)])
    cel(draw, blade, col, sh=None, regions=[(green, STY_VERD), (edge, STY_HI)], lw=lw)


def _sty_plate(draw, shape, col=STY, sh=(1.8, 1.8), marks=()):
    """A plate of it: flat bronze, the pale edge where the light catches, verdigris in its shadow."""
    cel(draw, shape, col, sh=sh, tone=STY_VERD, hi=(0.9, 0.9), hi_tone=STY_HI, regions=marks)


def _sty_eye(draw, x, y, k=1.0):
    Ell(x, y, 1.9 * k, 1.9 * k).draw(draw, fill=STY_SOCKET)
    Ell(x, y, 1.3 * k, 1.3 * k).draw(draw, fill=STY_EYE)
    Ell(x - 0.4 * k, y - 0.4 * k, 0.45 * k, 0.45 * k).draw(draw, fill=(255, 226, 210))


def _sty_leg(draw, hip, ankle, foot, toes, far=False):
    """A long thin leg, bent back at the ankle, and its toes from the foot: each of `toes` is
    where one ends from there."""
    col = shade(STY_LEG, 0.7) if far else STY_LEG
    shapes = [Limb([hip, ankle, foot], [1.15, 0.95, 0.9], cap0=True), Ell(ankle[0], ankle[1], 1.35, 1.3)]
    for (tx, ty) in toes:
        shapes.append(Limb([foot, (foot[0] + tx, foot[1] + ty)], [0.95, 0.5]))
    blob(draw, shapes, col, sh=None, lw=0.5)


def _sty_neck(draw, pts, widths):
    """Its neck, jointed: a dark green band across it at each point between its ends."""
    limb = Limb(pts, widths, cap=False)
    cel(draw, limb, STY, sh=(0.9, 0.9), tone=STY_VERD, line=False)

    def bands(layer):
        for i in range(1, len(pts) - 1):
            (ax, ay), (bx, by), (x, y) = pts[i - 1], pts[i + 1], pts[i]
            ln = math.hypot(bx - ax, by - ay) or 1.0
            nx, ny = -(by - ay) / ln * 4.0, (bx - ax) / ln * 4.0
            stroke(layer, [(x - nx, y - ny), (x + nx, y + ny)], 1.2, STY_VERD_DK)

    clipped(draw, limb, bands)
    limb.draw(draw, fill=None, outline=ink(STY), width=1.0)


def _stymphalian_side(draw, cx, base, d, step):
    # stalking in profile: the body carried level and high on its legs, the neck an S over it,
    # the head thrown forward on one stride and drawn back on the other, the near wing's arm
    # along its side with the knives fanned out behind, the far wing's points over its back
    bx = cx - d * 2.6
    wide = abs(step)
    thrust = (3.0, -1.8) if step > 0 else ((-1.4, 1.0) if step < 0 else (0.0, 0.0))

    def at(u, v):
        return (bx + d * u, base - v)

    def leg(near):
        sw = (step if near else -step) * 3.8
        off = 0.0 if near else 1.8
        lift = 2.0 if sw > 0 else 0.0
        hip, ankle, foot = at(-1.4 + off, 17.4), at(-3.4 + off + sw * 0.35, 9.2 + lift * 0.7), at(-0.8 + off + sw, 1.0 + lift)
        _sty_leg(draw, hip, ankle, foot, [(d * 3.4, 0.2), (d * 2.4, -1.1), (-d * 1.7, 0.2)], far=not near)

    for (u, v) in ((-6.4, 33.0 + wide * 2.2), (-2.4, 34.0 + wide * 2.2)):
        _sty_blade(draw, at(1.6, 24.0), at(u, v), 3.0, far=True)
    leg(False)
    for (u, v, col) in ((-13.6, 13.6, STY_DK), (-16.6, 17.2, STY_CU), (-17.0, 21.4, STY_DK)):
        _sty_blade(draw, at(-6.2, 20.8), at(u, v - step * 0.6), 3.0, col)
    # the neck, from the breast up and round to the back of the head
    hx, hy = at(8.6 + thrust[0], 34.4 + thrust[1])
    _sty_neck(draw, [at(4.8, 22.8), at(8.8, 26.6), at(6.6 + thrust[0] * 0.5, 30.6 + thrust[1] * 0.3), at(7.8 + thrust[0], 33.6 + thrust[1])], [3.2, 2.4, 2.0, 1.9])
    leg(True)
    body = Poly(_place(_ell(0.0, 0.0, 8.6, 5.7), bx - d * 0.6, base - 20.8, d, -12.0))
    under = Poly([at(-12.0, 19.4), at(-2.0, 17.8), at(9.0, 20.6), at(9.0, 12.0), at(-12.0, 12.0)])
    _sty_plate(draw, body, marks=[(under, STY_DK), (_MarkShade([body], (1.8, 1.8), under), STY_VERD)])
    # the crest, the head and its beak
    for (u, v, col) in ((-7.6, 1.2, STY_DK), (-9.4, -2.4, STY_CU), (-8.0, -6.4, STY_DK)):
        _sty_blade(draw, (hx - d * 0.6, hy - 1.8), (hx + d * u, hy + v), 2.6, col)
    beak = Poly(_place([(2.2, -1.7), (13.2, 1.0), (12.8, 1.7), (2.2, 2.3)], hx, hy, d))
    cel(draw, beak, STY_BEAK, sh=None, regions=[(Poly(_place([(2.2, 0.6), (13.0, 1.5), (12.8, 2.4), (2.2, 2.6)], hx, hy, d)), shade(STY_BEAK, 1.8)),
                                                (Poly(_place([(2.2, -1.7), (13.2, 1.0), (7.0, 0.0), (2.2, -0.9)], hx, hy, d)), (255, 250, 224))], lw=0.7)
    _sty_plate(draw, Ell(hx, hy, 3.9, 3.5), sh=(0.9, 0.9))
    _sty_eye(draw, hx + d * 1.0, hy - 0.5)
    # the near wing: its knives, the lowest first, and the arm's plate over their roots
    for (ru, rv, u, v, col) in ((-2.0, 21.6, -12.6, 15.4, STY_CU), (-3.0, 22.4, -15.8, 19.0 + wide * 0.6, STY_DK), (-3.4, 23.2, -16.6, 23.6 + wide * 1.4, STY_CU),
                                (-3.2, 24.0, -14.6, 28.0 + wide * 2.2, STY_DK), (-2.4, 24.6, -10.6, 31.4 + wide * 3.0, STY_CU)):
        _sty_blade(draw, at(ru, rv), at(u, v), 3.2, col)
    _sty_plate(draw, Poly(_place(_ell(0.0, 0.0, 5.4, 3.0), bx - d * 0.8, base - 23.4, d, 14.0)), sh=(1.0, 1.0))


def draw_mob_stymphalian(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0.0, -0.8, 0.0, -0.8])
    step = float(ph)
    if d:
        _stymphalian_side(draw, cx, base, d, step)
        return
    # head-on and from behind: a small upright body high on its legs, the wings held out from it
    # half open, each an arm with five knives hanging from it, the head over it on its neck with
    # the crest standing; head-on the beak comes down the neck toward the camera, from behind
    # the tail's three blades hang over the legs
    wide = abs(step)
    nx = step * 0.9

    def P(u, v):
        return (cx + u, base - v)

    def legs():
        for s in (-1, 1):
            lift = 2.0 if step * s > 0 else 0.0
            foot = P(s * 3.2, 1.3 + lift)
            toes = [(-2.2, 0.9), (0.0, 1.5), (2.2, 0.9)] if not back else [(-2.0, -0.3), (2.0, -0.3)]
            _sty_leg(draw, P(s * 2.2, 15.6), P(s * 2.0, 8.6 + lift * 0.7), foot, toes)

    def wing(s):
        up = wide * 2.6         # the wrist hangs at a stand and lifts with each stride
        blades = ((5.2, 23.6, 6.2, 11.6, STY_CU), (7.4, 22.6 + up * 0.2, 9.8, 10.2 + up * 0.2, STY_DK), (9.6, 21.4 + up * 0.45, 13.6, 10.8 + up * 0.5, STY_CU),
                  (11.4, 20.2 + up * 0.7, 16.6, 13.2 + up * 0.9, STY_DK), (12.4, 19.6 + up * 0.85, 18.4, 16.8 + up * 1.3, STY_CU))
        for (ru, rv, u, v, col) in blades:
            _sty_blade(draw, P(s * ru, rv), P(s * u, v), 3.2, col)
        arm = Limb([P(s * 3.6, 25.2), P(s * 8.6, 23.4 + up * 0.3), P(s * 12.8, 19.8 + up * 0.85)], [2.6, 2.7, 2.0], cap0=True)
        _sty_plate(draw, arm, sh=(1.0, 1.0))

    def crest(hx, hy):
        for (u, v, col) in ((-5.0, -6.0, STY_DK), (5.0, -6.0, STY_DK), (0.0, -7.8, STY_CU)):
            _sty_blade(draw, (hx, hy - 2.0), (hx + u, hy + v), 2.6, col)

    body = Ell(cx, base - 21.0, 5.8, 6.8)
    under = Poly([P(-8.0, 19.6), P(0.0, 17.6), P(8.0, 19.6), P(8.0, 12.0), P(-8.0, 12.0)])
    marks = [(under, STY_DK), (_MarkShade([body], (1.8, 1.8), under), STY_VERD)]
    neck = [P(0.0, 26.4), P(0.3, 30.0), P(nx, 33.0), P(nx, 34.2)]
    hx, hy = P(nx, 34.6)
    legs()
    if back:
        _sty_plate(draw, body, marks=marks)

        def seams(layer):
            stroke(layer, [P(0.0, 28.0), P(0.0, 13.0)], 0.8, shade(STY, 2.6))
            for (u, v) in ((-3.0, 24.6), (3.0, 24.6), (-3.0, 21.0), (3.0, 21.0)):
                stroke(layer, _bez(P(u - 2.0, v), P(u, v - 2.2), P(u + 2.0, v), 5), 0.8, shade(STY, 2.6))

        clipped(draw, body, seams)
        for (u, v, col) in ((-4.6, 8.4, STY_DK), (4.6, 8.4, STY_DK), (0.0, 6.6 - step * 0.6, STY_CU)):
            _sty_blade(draw, P(0.0, 16.6), P(u, v), 3.2, col)
        for s in (-1, 1):
            wing(s)
        _sty_neck(draw, neck, [2.7, 2.2, 2.0, 2.0])
        _sty_plate(draw, Ell(hx, hy, 4.0, 3.6), sh=(0.9, 0.9))
        crest(hx, hy + 1.0)
        return
    for s in (-1, 1):
        wing(s)
    _sty_plate(draw, body, marks=marks)

    def seams(layer):
        # the breast's plates: two seams right across it (three short arcs here were a face)
        for v in (24.6, 21.0):
            stroke(layer, _bez(P(-6.4, v), P(0.0, v - 3.4), P(6.4, v), 8), 0.8, shade(STY, 2.6))

    clipped(draw, body, seams)
    _sty_neck(draw, neck, [2.7, 2.2, 2.0, 2.0])
    crest(hx, hy)
    _sty_plate(draw, Ell(hx, hy, 4.1, 3.7), sh=(0.9, 0.9))
    for s in (-1, 1):
        _sty_eye(draw, hx + s * 2.9, hy + 0.2, 0.92)
    # the beak, down the neck toward the camera, its ridge catching the light
    tip = (hx + step * 1.6, hy + 9.4)
    beak = Poly([(hx - 1.9, hy + 0.4), (hx, hy - 0.8), (hx + 1.9, hy + 0.4), (tip[0] + 0.5, tip[1] - 2.0), tip, (tip[0] - 0.5, tip[1] - 2.0)])
    cel(draw, beak, STY_BEAK, sh=None, regions=[(Poly([(hx, hy - 0.8), (hx + 1.9, hy + 0.4), (tip[0] + 0.5, tip[1] - 2.0), tip]), shade(STY_BEAK, 1.8)),
                                                (Poly([(hx - 1.0, hy + 0.2), (hx, hy - 0.8), tip, (tip[0] - 0.3, tip[1] - 2.0)]), (255, 250, 224))], lw=0.7)


# ===================================================================
# BRONZE BULL -- the cypress hills' mob: a bull that was forged, plates of bronze riveted along
# seams gone green, a furnace alight in its mouth, its nostrils and its eyes, horns swept forward
# ===================================================================

# Slow and heavy, and its breath is a furnace: as long as its tile in profile and as wide as it
# head-on, the shoulder the highest thing on it, the head hung low before it on a neck as thick as
# a leg is long. Four legs, and plainly metal, where the roster's Minotaur is a brown man with a
# bull's head: nothing on it is fur. It is built of a few big plates (the shoulder, the barrel, the
# haunch, the brow), each seam between two of them a dark joint in a band of verdigris with pale
# rivets along it, and every plate has three flat tones: brass where it faces the sky, bronze
# down its side, dark under it. The bronze is darker than the Colossus's trim, since the hills'
# gravel is a mid brown and a mid-brown bull on it would be a shape and no more. What is seen
# first is what is alight: two slots for eyes, two nostrils and the mouth, orange with a hot
# yellow core, and the grey smoke curling up off the nose, which climbs through the stride.
# No bob from the kit, which lifts the feet with the body: it is too heavy to bounce, and sinks
# onto each stride instead.
BULL = (156, 94, 46)
BULL_LT = (226, 162, 70)
BULL_HI = (255, 234, 156)
BULL_DK = (110, 68, 50)
BULL_SEAM = (72, 44, 46)
BULL_VERD = (70, 168, 148)
BULL_HORN = (252, 226, 146)
BULL_HOOF = (52, 42, 58)
BULL_FIRE = (255, 118, 28)
BULL_HOT = (255, 236, 124)
BULL_SMOKE = (204, 202, 216)
BULL_SMOKE_LINE = (122, 118, 146)


class _Lines(object):
    """A region: strokes of one width, for the seams across a mass."""

    def __init__(self, lines, w):
        self.lines, self.w = lines, w

    def draw(self, d, fill=None, outline=None, width=1):
        for pts in self.lines:
            stroke(d, pts, self.w, fill)


class _Dots(object):
    """A region: a round dot at each point, for rivets."""

    def __init__(self, pts, r, by=(0.0, 0.0)):
        self.pts, self.r, self.by = pts, r, by

    def draw(self, d, fill=None, outline=None, width=1):
        for (x, y) in self.pts:
            Ell(x + self.by[0], y + self.by[1], self.r, self.r, 8).draw(d, fill=fill)


def _bull_plates(shapes, sh, top=None, under=None, seams=(), rivets=()):
    """The regions of a mass of plate: brass where `top` covers it and dark where `under` does,
    each seam a dark joint in a band of verdigris, and the rivets, pale over their own shadows."""
    out = _marks(shapes, [m for m in ((top, BULL_LT), (under, BULL_DK)) if m[0] is not None], sh)
    seams = [list(pts) for pts in seams]
    out += [(_Lines(seams, 2.2), BULL_VERD), (_Lines(seams, 0.9), BULL_SEAM), (_Dots(rivets, 0.95, (0.35, 0.4)), BULL_SEAM), (_Dots(rivets, 0.8), BULL_HI)]
    return out


def _along(pts, step=3.4, off=1.9, side=1.0):
    """Points every `step` along a line, `off` to one side of it: where a seam's rivets go."""
    out, carry = [], step * 0.5
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        ln = math.hypot(bx - ax, by - ay) or 1.0
        nx, ny = -(by - ay) / ln * off * side, (bx - ax) / ln * off * side
        t = carry
        while t < ln:
            out.append((ax + (bx - ax) * t / ln + nx, ay + (by - ay) * t / ln + ny))
            t += step
        carry = t - ln
    return out


def _bull_leg(draw, top, foot, w, col, d=0, far=False):
    """A short thick leg from under the body to its hoof, whose sole is at `foot`: a pillar of
    plate, a brass band round its ankle, a dark hoof wider than the leg."""
    fx, fy = foot
    leg = Limb([top, (fx, fy - 3.2)], [w + 0.5, w], cap=False)
    band = Poly([(fx - w - 2.0, fy - 6.4), (fx + w + 2.0, fy - 6.4), (fx + w + 2.0, fy - 4.2), (fx - w - 2.0, fy - 4.2)])
    cel(draw, leg, col, sh=(1.3, 0.0), tone=shade(col, 1.2), regions=[] if far else _marks([leg], [(band, BULL_LT)], (1.3, 0.0)))
    hoof = Poly([(fx - w - 0.3, fy - 3.9), (fx + w + 0.3, fy - 3.9), (fx + w + 0.9 + d * 0.6, fy), (fx - w - 0.9 + d * 0.6, fy)])
    cel(draw, hoof, shade(BULL_HOOF, 0.6) if far else BULL_HOOF, sh=None)


def _bull_horn(draw, pts, far=False):
    n = len(pts)
    widths = [2.9 - 2.5 * (i / float(n - 1)) ** 1.5 for i in range(n)]
    cel(draw, Limb(pts, widths, cap=False), shade(BULL_HORN, 1.6) if far else BULL_HORN, sh=(0.8, 0.5))


def _bull_fire(draw, pts, k=0.5):
    """Something alight: `pts` in orange, dark round it, and its hot core, the same shape smaller."""
    cx_ = sum(x for (x, _) in pts) / len(pts)
    cy_ = sum(y for (_, y) in pts) / len(pts)
    Poly([(cx_ + (x - cx_) * 1.28, cy_ + (y - cy_) * 1.5) for (x, y) in pts]).draw(draw, fill=BULL_SEAM)
    Poly(pts).draw(draw, fill=BULL_FIRE)
    Poly([(cx_ + (x - cx_) * k, cy_ + (y - cy_) * k) for (x, y) in pts]).draw(draw, fill=BULL_HOT)


def _bull_puffs(draw, puffs):
    """Smoke: loose round puffs, each apart from the next, pale and thinly lined. One on another
    they were a snowman, and joined into a ribbon a grey horn on its nose."""
    for (x, y, r) in puffs:
        if r > 0.5:
            cel(draw, Ell(x, y, r, r * 0.92), BULL_SMOKE, sh=(0.5, 0.5), line_color=BULL_SMOKE_LINE, lw=0.6)


def _bull_smoke(draw, x, y, lean, frame):
    """A curl of smoke off a nostril at (x, y), leaning `lean` to the side as it rises: three
    puffs that climb and thin through the stride (the two standing frames are one)."""
    rise = (0.0, 1.5, 0.0, 3.0)[frame]
    grow = (0.0, 0.25, 0.0, -0.25)[frame]
    _bull_puffs(draw, [(x + lean * 0.9, y - 2.6 - rise * 0.5, 1.35 - grow), (x - lean * 0.6, y - 6.6 - rise * 0.8, 1.9 + grow), (x + lean * 0.5, y - 10.6 - rise, 1.25 + grow * 0.6)])


def _bull_snort(draw, x, y, s, frame):
    """Head-on, the smoke is blown out to the side `s` of the muzzle and drifts up there: risen
    past the face, a curl off each nostril was a pair of grey tusks."""
    ext, rise = ((0.0, 0.0), (0.8, 0.9), (0.0, 0.0), (1.6, 1.9))[frame]
    _bull_puffs(draw, [(x + s * (2.6 + ext * 0.5), y + 0.2 - rise * 0.3, 1.3), (x + s * (5.4 + ext), y - 2.6 - rise, 1.75)])


def _bull_tail(draw, pts, tip, far=False):
    """Its tail, a jointed cable of bronze ending in a spade."""
    col = BULL_DK if far else BULL
    (ex, ey), (tx, ty) = pts[-1], tip
    ln = math.hypot(tx - ex, ty - ey) or 1.0
    nx, ny = -(ty - ey) / ln * 2.1, (tx - ex) / ln * 2.1
    mx, my = ex + (tx - ex) * 0.42, ey + (ty - ey) * 0.42
    blob(draw, [Limb(pts, 1.35, cap=False), Poly([(ex, ey), (mx + nx, my + ny), tip, (mx - nx, my - ny)])], col, sh=(0.5, 0.5), lw=0.8)


def _bull_side(draw, cx, base, d, step, frame):
    # lumbering in profile: the shoulder's hump the highest point, the back falling to a smaller
    # rump, the head hung low and out before the chest, both horns swept forward over it;
    # diagonal pairs of legs, a short step each
    bx = cx - d * 3.2
    sink = 0.8 * abs(step)

    def at(u, v):
        return (bx + d * u, base - v + sink)

    def leg(u0, phase, near):
        sw = step * phase * (1.0 if near else -1.0) * 2.6
        lift = 1.5 if sw > 0 else 0.0
        off, up = (0.0, 0.0) if near else (2.8, 0.9)
        _bull_leg(draw, at(u0 + off, 14.0), (bx + d * (u0 + off + sw), base - up - lift), 3.5, BULL if near else BULL_DK, d, far=not near)

    leg(7.0, 1.0, False)
    leg(-12.6, -1.0, False)
    _bull_horn(draw, _bez(at(18.2, 30.4), at(21.4, 40.4), at(27.0, 38.6), 6), far=True)
    leg(7.0, 1.0, True)
    leg(-12.6, -1.0, True)
    trunk = [Ell(bx + d * 5.6, base - 25.0 + sink, 11.5, 12.5), Ell(bx - d * 3.6, base - 22.0 + sink, 14.0, 10.0), Ell(bx - d * 12.6, base - 22.0 + sink, 7.8, 9.5),
             Poly([at(8.6, 36.4), at(18.0, 31.4), at(20.6, 22.0), at(17.6, 12.6), at(8.0, 12.4)])]
    top = Poly([at(-30.0, 44.0), at(30.0, 44.0), at(30.0, 29.0)] + _bez(at(17.0, 30.0), at(8.0, 35.4), at(-2.0, 28.6), 6) + _bez(at(-2.0, 28.6), at(-10.0, 25.4), at(-30.0, 27.0), 6)[1:])
    belly = _bez(at(-21.0, 15.6), at(-4.0, 13.4), at(12.0, 15.8), 8)
    under = Poly(belly + [at(30.0, 17.0), at(30.0, 0.0), at(-30.0, 0.0), at(-30.0, 15.6)])
    shoulder = _bez(at(1.0, 37.0), at(-3.4, 25.0), at(2.2, 11.6), 9)
    haunch = _bez(at(-12.4, 31.6), at(-7.6, 22.0), at(-10.8, 11.0), 9)
    collar = _bez(at(11.8, 36.2), at(15.4, 25.0), at(11.4, 12.4), 9)
    rivets = _along(shoulder, 3.8, 2.1, -d) + _along(haunch, 3.8, 2.1, d)
    blob(draw, trunk, BULL, sh=(1.6, 1.6), regions=_bull_plates(trunk, (1.6, 1.6), top, under, [shoulder, haunch, collar, belly], rivets))
    sway = abs(step) * 1.2 + (0.6 if step < 0 else 0.0)       # it swings in under the rump, never out past the tile
    _bull_tail(draw, [at(-17.6, 28.8), at(-19.6, 25.2), at(-19.8 + sway * 0.4, 19.0)], at(-19.0 + sway, 12.8))
    # the head: a deep wedge of plate, a brow over the eye's slot, the nostril and the mouth alight
    cel(draw, Poly([at(14.6, 29.0), at(10.0, 32.2), at(12.8, 25.6)]), BULL_DK, sh=(0.5, 0.5))
    skull = Poly([at(14.0, 30.0), at(20.0, 30.2), at(25.8, 22.0), at(26.6, 15.0), at(24.8, 10.6), at(17.6, 10.0), at(13.2, 15.6)])
    brow = Poly([at(10.0, 34.0), at(30.0, 34.0), at(30.0, 20.6), at(25.4, 21.6), at(18.6, 25.4), at(10.0, 26.8)])
    jaw = Poly([at(10.0, 16.0), at(19.6, 15.6), at(30.0, 12.8), at(30.0, 6.0), at(10.0, 6.0)])
    cheek = _bez(at(15.0, 28.0), at(17.8, 21.0), at(15.2, 12.0), 6)
    cel(draw, skull, BULL, sh=(1.2, 1.2), regions=_bull_plates([skull], (1.2, 1.2), brow, jaw, [cheek], _along(cheek, 3.6, 1.9, -d)))
    _bull_fire(draw, [at(20.6, 14.6), at(26.2, 14.8), at(25.8, 12.8), at(21.0, 12.6)], 0.45)
    _bull_fire(draw, [at(19.4, 24.0), at(24.2, 22.0), at(24.0, 20.2), at(19.8, 21.4)])
    cel(draw, Poly([at(18.0, 25.6), at(24.8, 22.8), at(25.8, 24.0), at(18.6, 27.4)]), BULL_DK, sh=None, lw=0.7)
    _bull_smoke(draw, bx + d * 25.4, base - 18.0 + sink, d * 0.9, frame)
    _bull_fire(draw, [(x, y) for (x, y) in Ell(bx + d * 25.5, base - 17.4 + sink, 1.0, 1.2, 8).pts], 0.5)
    _bull_horn(draw, _bez(at(15.6, 29.8), at(17.6, 38.6), at(24.0, 36.2), 6))


def draw_mob_bull(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    step = float(ph)
    if d:
        _bull_side(draw, cx, base, d, step, frame)
        return
    sink = 0.8 * abs(step)

    def P(u, v):
        return (cx + u, base - v + sink)

    if back:
        # walking away: the two haunches' plates either side of the spine's seam, as wide as the
        # tile, the tail hanging down it; the hump beyond, darker, the horns round over it and a
        # curl of smoke between them; the hind legs under the rump, the forelegs beyond them
        _bull_smoke(draw, cx, base - 37.0 + sink, 1.0, frame)
        for s in (-1, 1):
            _bull_horn(draw, _bez(P(s * 8.0, 35.0), P(s * 22.0, 34.6), P(s * 16.4, 44.6), 7))
        cel(draw, Ell(cx, base - 31.0 + sink, 16.5, 8.6), BULL_DK, sh=(1.4, 1.2), hi=(1.2, 1.2), hi_tone=BULL)
        for s in (-1, 1):
            _bull_leg(draw, P(s * 7.0, 11.0), (cx + s * 7.0, base - 1.2 - (1.3 if step * s < 0 else 0.0)), 2.9, BULL_DK, far=True)
        for s in (-1, 1):
            _bull_leg(draw, P(s * 13.0, 13.6), (cx + s * 13.0, base - (1.5 if step * s > 0 else 0.0)), 3.9, BULL)
        rump = [Ell(cx, base - 21.6 + sink, 20.6, 12.6)]
        top = Poly([P(-26.0, 42.0), P(26.0, 42.0), P(26.0, 26.0)] + _bez(P(21.0, 26.6), P(0.0, 30.6), P(-21.0, 26.6), 8) + [P(-26.0, 26.0)])
        belly = _bez(P(-21.0, 14.0), P(0.0, 11.6), P(21.0, 14.0), 8)
        under = Poly([P(-26.0, 13.6)] + belly + [P(26.0, 13.6), P(26.0, 0.0), P(-26.0, 0.0)])
        spine = [P(0.0, 36.0), P(0.0, 8.0)]
        plates = [_bez(P(s * 8.0, 34.0), P(s * 13.4, 23.0), P(s * 9.0, 9.6), 9) for s in (-1, 1)]
        rivets = _along(plates[0], 3.8, 2.1, 1.0) + _along(plates[1], 3.8, 2.1, -1.0)
        blob(draw, rump, BULL, sh=(1.8, 1.8), regions=_bull_plates(rump, (1.8, 1.8), top, under, [spine, belly] + plates, rivets))
        sway = step * 2.0
        _bull_tail(draw, [P(0.0, 31.4), P(0.8 + sway * 0.3, 25.6), P(-0.4 + sway * 0.8, 19.6)], P(-0.4 + sway * 1.2, 12.6))
        return

    # coming at the camera: the head is the middle of it, hung low between the forelegs, the brow
    # plate over two slots of fire, the muzzle with its nostrils and mouth alight and a curl of
    # smoke off either side of it; the horns out and round over the shoulders' hump, which is as
    # wide as the tile; the rump beyond is darker and narrower
    cel(draw, Ell(cx, base - 30.6 + sink, 14.0, 8.6), BULL_DK, sh=(1.4, 1.2), hi=(1.2, 1.2), hi_tone=BULL)
    for s in (-1, 1):
        _bull_leg(draw, P(s * 7.4, 11.0), (cx + s * 7.4, base - 1.2 - (1.3 if step * s < 0 else 0.0)), 2.9, BULL_DK, far=True)
    for s in (-1, 1):
        _bull_leg(draw, P(s * 13.6, 13.6), (cx + s * 13.6, base - (1.6 if step * s > 0 else 0.0)), 4.0, BULL)
    trunk = [Ell(cx, base - 25.0 + sink, 21.0, 11.4), Ell(cx, base - 17.6 + sink, 17.4, 9.4)]
    top = Poly([P(-26.0, 42.0), P(26.0, 42.0), P(26.0, 29.0)] + _bez(P(21.5, 29.4), P(0.0, 33.4), P(-21.5, 29.4), 8) + [P(-26.0, 29.0)])
    under = Poly([P(-26.0, 13.4), P(26.0, 13.4), P(26.0, 0.0), P(-26.0, 0.0)])
    plates = [_bez(P(s * 11.4, 36.4), P(s * 16.6, 26.0), P(s * 12.4, 9.0), 9) for s in (-1, 1)]
    rivets = _along(plates[0], 3.8, 2.1, 1.0) + _along(plates[1], 3.8, 2.1, -1.0)
    blob(draw, trunk, BULL, sh=(1.8, 1.8), regions=_bull_plates(trunk, (1.8, 1.8), top, under, [[P(0.0, 37.0), P(0.0, 26.0)], [P(-20.0, 13.4), P(20.0, 13.4)]] + plates, rivets))
    hx = cx + step * 1.0
    drop = sink + 0.7 * abs(step)

    def H(u, v):
        return (hx + u, base - v + drop)

    for s in (-1, 1):
        _bull_horn(draw, _bez(H(s * 6.4, 27.0), H(s * 20.6, 26.0), H(s * 15.8, 37.6), 7))
        cel(draw, Poly([H(s * 8.8, 25.4), H(s * 14.2, 24.0), H(s * 13.0, 21.8), H(s * 9.2, 22.2)]), BULL_DK, sh=(0.5, 0.5))
    skull = Poly([H(-8.2, 28.2), H(8.2, 28.2), H(9.8, 22.4), H(7.6, 14.0), H(6.4, 8.0), H(-6.4, 8.0), H(-7.6, 14.0), H(-9.8, 22.4)])
    brow = Poly([H(-12.0, 30.0), H(12.0, 30.0), H(12.0, 23.0), H(4.0, 21.0), H(0.0, 21.8), H(-4.0, 21.0), H(-12.0, 23.0)])
    muzzle = Poly([H(-12.0, 14.4), H(12.0, 14.4), H(12.0, 0.0), H(-12.0, 0.0)])
    seam = [H(-9.0, 14.4), H(9.0, 14.4)]
    rivets = [H(s * 3.2, 25.6) for s in (-1, 1)] + [H(s * 5.6, 16.6) for s in (-1, 1)]
    cel(draw, skull, BULL, sh=(1.4, 1.4), regions=_marks([skull], [(brow, BULL_LT), (muzzle, BULL_LT)], (1.4, 1.4)) + _bull_plates([skull], (1.4, 1.4), None, None, [seam], rivets))
    for s in (-1, 1):
        _bull_fire(draw, [H(s * 2.4, 19.8), H(s * 7.6, 21.4), H(s * 7.2, 18.8), H(s * 2.8, 18.0)])
        _bull_fire(draw, [(x, y) for (x, y) in Ell(hx + s * 2.7, base - 12.0 + drop, 1.3, 1.15, 8).pts], 0.5)
    _bull_fire(draw, [H(-3.8, 10.4), H(3.8, 10.4), H(3.4, 9.0), H(-3.4, 9.0)], 0.5)
    cel(draw, Poly([H(-9.4, 23.0), H(-4.0, 20.8), H(0.0, 21.6), H(4.0, 20.8), H(9.4, 23.0), H(9.0, 24.8), H(0.0, 23.4), H(-9.0, 24.8)]), BULL_DK, sh=None, lw=0.7)
    for s in (-1, 1):
        _bull_snort(draw, hx + s * 4.2, base - 12.2 + drop, s, frame)


MOB_ACROPOLIS_DRAW_FUNCTIONS = {
    'mob_bee': draw_mob_bee,
    'mob_satyr': draw_mob_satyr,
    'mob_stymphalian': draw_mob_stymphalian,
    'mob_bull': draw_mob_bull,
}


def main():
    for name, draw_func in MOB_ACROPOLIS_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
