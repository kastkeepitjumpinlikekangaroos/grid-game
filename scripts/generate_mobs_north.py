#!/usr/bin/env python3
"""The MMO's mobs of the north row: the Tundra's, the Wildwood's and the Archipelago's (design/mmo.md, *Mobs*).

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its zone and not as a player.

Three here, each made to hold on its own zone's ground and to be nobody in the roster:

- the Yeti, slow and heavy: a hulk of slate-blue shag as wide as its tile, a dark bare face under
  ram's horns, arms to its knees. Blue, because it stands on snow;
- the Wild Boar, fast and light: low and long, dark brown under a black crest of bristles, a pink
  snout between two pale tusks;
- the Reef Crab, slow and heavy: a wide red shell with dark spots, cream underneath, eyes on
  stalks, one claw much bigger than the other. It walks sideways.

None of the three has the roster's big eye (`ms_eye`): two cold lights, two small hot eyes under
a brow, two balls on stalks. That, as much as the shapes, is what says nobody is playing them.

    python3 scripts/generate_mobs_north.py      # -> sprites/mob_*.png for these three (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, FIRE, TOOTH, Ell, Limb, Poly, RRect, arc_pts, bez as _bez, blob, bolt, cel, clipped, cloud,
    creature_setup as _setup, crystal, eye_pair as _eyes, flame, flame_pts, generate_character, ink,
    leaf, lit, mix, ms_eye, ms_mouth, draw_paw as _paw, quad_legs as _quad_legs, rot_pts as _rot, shade,
    sparkle, star, stroke, xform,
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


def _tuft(x, y, dx, dy, w):
    """A lock of fur or a bristle: a spike rooted at (x, y), `w` either side of it, its point at
    (x + dx, y + dy). One of a mass's shapes, so a coat's edge is ragged and its line unbroken."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)])


def _claws(draw, px, py, pts, col=TOOTH):
    """Claws rooted behind a hand at (px, py): each of `pts` is (root offset, tip offset). Drawn
    before the hand, so they come out of it. No ink line: a claw this thin would be all line."""
    for (rx, ry), (tx, ty) in pts:
        nx, ny = -(ty - ry), tx - rx
        ln = math.hypot(nx, ny) or 1.0
        nx, ny = nx / ln * 1.05, ny / ln * 1.05
        Poly([(px + rx + nx, py + ry + ny), (px + rx - nx, py + ry - ny), (px + tx, py + ty)]).draw(draw, fill=col)


# ===================================================================
# YETI (114) -- the Tundra's mob: a hulk of slate-blue shag, a dark bare face under a pale brow,
# ram's horns, arms that hang to its knees
# ===================================================================

# It stands on snow, so nothing of it is white: the coat is three blues (a dark mantle over the
# shoulders and down the back, the coat, a pale bib, brow and beard), the bare skin of the face,
# hands and feet the darkest thing on it, the horns the colour of old bone. Upright, horned and
# ragged at every edge, its fists hanging clear of the ground, where the roster's Gorilla is a
# smooth dark knuckle-walker with a silver back and the Bear a brown barrel with a pale belly.
YETI = (70, 100, 160)
YETI_DK = (46, 64, 120)
YETI_LT = (152, 192, 228)
YETI_SKIN = (40, 44, 76)
YETI_HORN = (228, 198, 142)
YETI_EYE = (140, 238, 255)
YETI_INK = ink(YETI)


def _yeti_horn(draw, pts, col):
    cel(draw, Limb(pts, [2.8, 2.7, 2.5, 2.1, 1.7, 1.2, 0.5], cap=False), col, sh=(0.7, 0.2))


def _yeti_fist(draw, kx, ky, near=True):
    cel(draw, Ell(kx, ky, 4.8, 3.9), YETI_SKIN if near else shade(YETI_SKIN, 0.8), sh=(0.7, 0.8))


def _yeti_cape(x, s, base, hem):
    """The mantle where it lies over an arm on the side `s`: everything above a ragged hem at
    about `hem` over the ground."""
    zig = ((-4.0, 1.0), (0.0, -1.6), (2.6, 1.4), (5.0, -2.0), (7.6, 1.4), (10.0, -1.4), (13.0, 1.0))
    return Poly([(x - s * 4.0, base - 48.0), (x + s * 13.0, base - 48.0)] + [(x + s * u, base - hem - v) for (u, v) in zig[::-1]])


def _yeti_head(draw, hx, hy, d, back=False):
    """A small head set low between the shoulders: horns out and up from behind the temples, a
    bare dark face with a shelf of pale brow over two cold lights, two fangs up from the jaw."""
    if d:
        _yeti_horn(draw, _bez((hx + d * 2.4, hy - 5.0), (hx - d * 2.4, hy - 12.2), (hx + d * 4.8, hy - 15.2), 6), shade(YETI_HORN, 1.4))
        skull = [Ell(hx, hy, 8.4, 7.8), _tuft(hx - d * 2.8, hy - 6.2, -d * 2.6, -3.6, 2.0), _tuft(hx + d * 1.0, hy - 7.2, -d * 0.6, -3.8, 2.0),
                 _tuft(hx - d * 6.6, hy + 2.0, -d * 3.6, 2.4, 2.2)]
        blob(draw, skull, YETI, sh=(1.1, 1.0))
        # the beard: the bib's pale shag, seen from the side
        blob(draw, [Ell(hx + d * 2.2, hy + 5.6, 4.4, 2.6), _tuft(hx + d * 0.6, hy + 6.2, -d * 0.4, 5.4, 2.6), _tuft(hx + d * 4.0, hy + 6.4, d * 0.6, 4.2, 2.1)],
             YETI_LT, sh=(0.6, 0.8))
        blob(draw, [Ell(hx + d * 4.2, hy + 0.2, 4.8, 4.4), Ell(hx + d * 6.4, hy + 3.3, 4.4, 3.2)], YETI_SKIN, sh=(0.6, 0.7), line_color=YETI_INK)
        Poly([(hx + d * 6.6, hy + 4.3), (hx + d * 8.4, hy + 4.3), (hx + d * 7.8, hy + 1.4)]).draw(draw, fill=TOOTH)
        Ell(hx + d * 5.4, hy + 0.3, 2.0, 1.6).draw(draw, fill=YETI_EYE)
        Ell(hx + d * 5.8, hy + 0.3, 0.9, 0.8).draw(draw, fill=(255, 255, 255))
        cel(draw, Poly([(hx + d * 0.4, hy - 4.2), (hx + d * 5.2, hy - 5.2), (hx + d * 9.4, hy - 2.2), (hx + d * 9.0, hy - 0.2), (hx + d * 5.0, hy - 1.1),
                        (hx + d * 0.6, hy - 1.5)]), YETI_LT, sh=None)
        _yeti_horn(draw, _bez((hx - d * 1.6, hy - 5.0), (hx - d * 6.8, hy - 12.0), (hx + d * 1.2, hy - 16.0), 6), YETI_HORN)
        return
    for s in (-1, 1):
        _yeti_horn(draw, _bez((hx + s * 5.6, hy - 3.6), (hx + s * 13.4, hy - 4.6), (hx + s * 12.0, hy - 13.8), 6), YETI_HORN)
    skull = [Ell(hx, hy, 8.4, 7.4), _tuft(hx - 3.4, hy - 6.0, -1.6, -3.4, 1.9), _tuft(hx, hy - 6.8, 0.3, -4.0, 2.0), _tuft(hx + 3.4, hy - 6.0, 1.8, -3.2, 1.9)]
    for s in (-1, 1):
        skull += [_tuft(hx + s * 7.2, hy + 1.6, s * 3.4, 2.4, 2.2), _tuft(hx + s * 5.6, hy + 4.8, s * 2.4, 3.2, 2.0)]
    if back:
        # the mantle runs up the back of the head as a crest, between the paler cheeks
        crest = Poly([(hx - 4.2, hy - 13.0), (hx + 4.2, hy - 13.0), (hx + 5.0, hy - 2.0), (hx + 2.6, hy + 0.6), (hx + 3.6, hy + 4.4), (hx + 1.2, hy + 3.4),
                      (hx, hy + 10.0), (hx - 1.2, hy + 3.4), (hx - 3.6, hy + 4.4), (hx - 2.6, hy + 0.6), (hx - 5.0, hy - 2.0)])
        blob(draw, skull, YETI, sh=(1.1, 1.0), regions=_marks(skull, [(crest, YETI_DK)], (1.1, 1.0)))
        return
    blob(draw, skull, YETI, sh=(1.1, 1.0))
    blob(draw, [Ell(hx, hy + 0.2, 6.4, 4.4), Ell(hx, hy + 3.4, 4.8, 3.4)], YETI_SKIN, sh=(0.6, 0.7), line_color=YETI_INK)
    cel(draw, Ell(hx, hy + 4.7, 3.6, 1.6), lit(YETI_SKIN, 1.8), sh=None, line=False)
    for s in (-1, 1):
        Poly([(hx + s * 1.5, hy + 4.5), (hx + s * 3.1, hy + 4.5), (hx + s * 2.5, hy + 2.0)]).draw(draw, fill=TOOTH)
        Ell(hx + s * 3.1, hy + 0.7, 1.9, 1.5).draw(draw, fill=YETI_EYE)
        Ell(hx + s * 2.9, hy + 0.8, 0.8, 0.7).draw(draw, fill=(255, 255, 255))
    cel(draw, Poly([(hx - 7.4, hy - 3.4), (hx - 3.6, hy - 4.6), (hx, hy - 3.2), (hx + 3.6, hy - 4.6), (hx + 7.4, hy - 3.4), (hx + 7.0, hy - 0.8),
                    (hx + 3.4, hy - 0.4), (hx, hy + 1.2), (hx - 3.4, hy - 0.4), (hx - 7.0, hy - 0.8)]), YETI_LT, sh=None)


def _yeti_side(draw, cx, base, d, step):
    # lumbering in profile: a great hump behind the head, the head low and forward of it, the arms
    # hanging before the knees and swinging against the legs
    bx = cx - d * 2.5
    arm_sw, leg_sw = step * 3.2, -step * 3.4

    def leg(near):
        sw = leg_sw if near else -leg_sw
        off = 0.0 if near else 3.2
        lift = 1.6 if sw < 0 else 0.0
        hipx = bx - d * (5.4 - off)
        fx = hipx + d * sw
        knee = (hipx + d * (sw * 0.5 + 1.8), base - 8.6)
        shag = [Limb([(hipx, base - 14.0), knee, (fx, base - 3.4 - lift)], [5.6, 4.6, 3.5], cap=False),
                _tuft(knee[0] - d * 3.6, knee[1] + 0.6, -d * 2.4, 3.4, 1.9)]
        blob(draw, shag, shade(YETI, 0.9) if near else shade(YETI, 1.7), sh=(0.9, 0.4))
        cel(draw, Ell(fx + d * 1.9, base - 2.0 - lift, 5.4, 2.5), YETI_SKIN if near else shade(YETI_SKIN, 0.8), sh=(0.0, 0.6))

    def arm(near):
        sw = arm_sw if near else -arm_sw
        off = 0.0 if near else 2.8
        lift = 1.2 if sw < 0 else 0.0
        kx, ky = bx + d * (9.6 + off + sw), base - 10.4 - lift
        pts = _bez((bx + d * (2.2 + off), base - 30.0), (bx + d * (9.0 + off + sw * 0.3), base - 21.0), (kx - d * 0.4, ky - 2.8), 5)
        shapes = [Limb(pts, [5.0, 5.2, 5.6, 6.0, 6.0, 5.4], cap0=True),
                  _tuft(pts[3][0] - d * 4.6, pts[3][1] - 0.4, -d * 2.2, 3.6, 2.0), _tuft(pts[4][0] - d * 4.6, pts[4][1] - 0.4, -d * 1.8, 3.6, 2.0)]
        _claws(draw, kx, ky, [((d * (2.6 - k * 1.4), 1.6 + k * 0.5), (d * (5.6 - k * 2.0), 3.4 + k * 1.0)) for k in (0, 1, 2)],
               YETI_HORN if near else shade(YETI_HORN, 1.2))
        if near:
            blob(draw, shapes, YETI, sh=(1.2, 0.9),
                 regions=[(_Band(shapes, (1.6, 1.4)), lit(YETI, 0.9))] + _marks(shapes, [(_yeti_cape(bx + d * 1.0, d, base, 25.6), YETI_DK)], (1.2, 0.9)))
        else:
            blob(draw, shapes, shade(YETI, 1.4), sh=(1.2, 0.9))
        _yeti_fist(draw, kx, ky, near)

    leg(False)
    arm(False)
    trunk = [Ell(bx - d * 3.0, base - 23.0, 11.0, 13.6), Ell(bx - d * 6.0, base - 30.6, 9.2, 8.4), Ell(bx - d * 0.5, base - 17.0, 9.8, 8.0),
             _tuft(bx - d * 14.0, base - 31.0, -d * 3.4, 2.4, 2.3), _tuft(bx - d * 13.6, base - 24.0, -d * 3.4, 3.0, 2.4),
             _tuft(bx - d * 12.0, base - 17.0, -d * 3.2, 3.4, 2.4)]
    trunk += [_tuft(bx + d * k, base - y, -d * 0.6, 4.4, 2.4) for (k, y) in ((-9.0, 12.6), (-4.0, 10.8), (1.0, 10.4), (6.0, 11.8))]
    mantle = Poly([(bx - d * 24.0, base - 46.0), (bx + d * 4.0, base - 46.0), (bx + d * 2.0, base - 30.0), (bx - d * 1.6, base - 26.4), (bx - d * 3.4, base - 29.4),
                   (bx - d * 5.6, base - 23.4), (bx - d * 8.0, base - 26.6), (bx - d * 10.0, base - 20.4), (bx - d * 12.4, base - 23.6), (bx - d * 24.0, base - 18.0)])
    belly = Poly([(bx + d * 3.0, base - 23.0), (bx + d * 14.0, base - 23.0), (bx + d * 14.0, base - 8.0), (bx + d * 4.6, base - 8.0), (bx + d * 6.0, base - 13.6),
                  (bx + d * 3.8, base - 15.4), (bx + d * 5.0, base - 19.0)])
    blob(draw, trunk, YETI, sh=(1.4, 1.2), regions=_marks(trunk, [(mantle, YETI_DK), (belly, YETI_LT)], (1.4, 1.2)))
    leg(True)
    _yeti_head(draw, bx + d * 8.6, base - 33.4, d)
    arm(True)


def draw_mob_yeti(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    if d:
        _yeti_side(draw, cx, base, d, step)
        return
    # head-on and from behind: as wide as its tile, the shoulders higher than the chin, the arms
    # bowed out and hanging to the knees. Each stride the weight goes over onto the planted foot.
    # Head-on it is the face, the bib under it and the mantle's dark caps on the shoulders; from
    # behind the mantle is the whole upper back, ragged along its hem, and a crest up the skull.
    bx = cx - step * 0.4
    for s in (-1, 1):
        lift = 1.8 if step * s > 0 else 0.0
        lx = cx + s * 7.2
        cel(draw, Limb([(lx - s * 0.8, base - 13.0), (lx, base - 3.4 - lift)], [5.0, 4.6], cap=False), shade(YETI, 1.0), sh=(0.9, 0.0))
        cel(draw, Ell(lx + s * 0.8, base - 2.0 - lift, 5.2, 2.5), YETI_SKIN, sh=(0.0, 0.7))
        if not back:
            for k in (-1.6, 1.6):
                stroke(draw, [(lx + s * 0.8 + k, base - 2.4 - lift), (lx + s * 0.8 + k, base - 0.4 - lift)], 0.6, lit(YETI_SKIN, 2.4))
    ty = base - 22.5
    trunk = [Ell(bx, ty, 14.2, 13.4), Ell(bx - 8.8, ty - 8.4, 8.4, 7.6), Ell(bx + 8.8, ty - 8.4, 8.4, 7.6)]
    for k in (-10.0, -5.0, 0.0, 5.0, 10.0):
        trunk.append(_tuft(bx + k, ty + 13.4 * math.sqrt(1.0 - (k / 14.2) ** 2) - 1.4, k * 0.08, 4.6, 2.5))
    for s in (-1, 1):
        trunk.append(_tuft(bx + s * 13.0, ty - 13.6, s * 3.0, -3.0, 2.2))
    if back:
        # the mantle: darker shag over the shoulders and down the spine, ragged along its hem
        mantle = Poly([(bx - 20.0, base - 44.0), (bx + 20.0, base - 44.0), (bx + 15.0, base - 25.0), (bx + 11.6, base - 20.6), (bx + 9.4, base - 23.6),
                       (bx + 6.2, base - 17.4), (bx + 3.4, base - 21.4), (bx, base - 14.6), (bx - 3.4, base - 21.4), (bx - 6.2, base - 17.4),
                       (bx - 9.4, base - 23.6), (bx - 11.6, base - 20.6), (bx - 15.0, base - 25.0)])
        blob(draw, trunk, YETI, sh=(1.6, 1.4), regions=_marks(trunk, [(mantle, YETI_DK)], (1.6, 1.4)))
    else:
        bib = Poly([(bx - 8.0, base - 33.6), (bx + 8.0, base - 33.6), (bx + 7.6, base - 24.6), (bx + 5.2, base - 22.0), (bx + 3.8, base - 18.4), (bx + 1.8, base - 20.4),
                    (bx, base - 15.4), (bx - 1.8, base - 20.4), (bx - 3.8, base - 18.4), (bx - 5.2, base - 22.0), (bx - 7.6, base - 24.6)])
        blob(draw, trunk, YETI, sh=(1.6, 1.4), regions=_marks(trunk, [(bib, YETI_LT)], (1.6, 1.4)))
    for s in (-1, 1):
        sw = -step * s * (-1.0 if back else 1.0)        # toward the camera: lower on the screen
        drop = 1.0 if sw > 0 else (-1.6 if sw < 0 else 0.0)
        kx, ky = bx + s * 16.2, base - 9.4 + drop
        pts = _bez((bx + s * 12.8, base - 31.0), (bx + s * 17.2, base - 20.4 + drop * 0.5), (kx, ky - 2.4), 5)
        shapes = [Limb(pts, [5.4, 5.7, 6.0, 6.2, 6.0, 5.4], cap0=True),
                  _tuft(pts[3][0] + s * 4.4, pts[3][1] + 0.5, s * 1.4, 3.8, 2.0), _tuft(pts[4][0] + s * 4.6, pts[4][1], s * 1.0, 3.6, 2.0)]
        _claws(draw, kx, ky, [((k * 2.4 + s * 0.5, 2.2), (k * 2.9 + s * 0.8, 5.6)) for k in (-1, 0, 1)], YETI_HORN)
        cape = _yeti_cape(bx + s * 9.0, s, base, 24.0 if back else 29.4)
        blob(draw, shapes, YETI, sh=(1.2, 0.9), regions=[(_Band(shapes, (1.6, 1.4)), lit(YETI, 0.9))] + _marks(shapes, [(cape, YETI_DK)], (1.2, 0.9)))
        _yeti_fist(draw, kx, ky)
    _yeti_head(draw, bx, base - 34.4, 0, back)


# ===================================================================
# WILD BOAR (113) -- the Wildwood's mob: low, long and quick, dark brown under a black crest of
# bristles, a pink snout between two pale tusks
# ===================================================================

# Lower than the Wolf and longer than it is tall, with no neck: a head that is a third of the
# animal, carried under the shoulder, which is the highest thing on it. Four values: the black
# crest and hooves, the brown coat (darker along the back), the tan jowl and belly, and the two
# things seen first, the pink snout and the white tusks.
BOAR = (116, 78, 60)
BOAR_DK = (80, 54, 52)
BOAR_MANE = (44, 34, 46)
BOAR_LT = (170, 124, 92)
BOAR_SNOUT = (236, 160, 144)
BOAR_TUSK = (255, 250, 232)
BOAR_EYE = (226, 60, 44)
BOAR_LASH = (36, 26, 34)


def _boar_hoof(draw, x, y, near=True, r=2.3):
    cel(draw, Ell(x, y, r, r * 0.68), BOAR_MANE if near else shade(BOAR_MANE, 0.6), sh=None)


def _boar_tusk(draw, root, bend, tip, far=False):
    cel(draw, Limb(_bez(root, bend, tip, 5), [1.7, 1.7, 1.6, 1.4, 1.0, 0.4], cap=False), shade(BOAR_TUSK, 1.0) if far else BOAR_TUSK, sh=None,
        line_color=mix(ink(BOAR_TUSK), BOAR_DK, 0.5), lw=0.6)


def _boar_tail(draw, root, bend, tip, col=BOAR_MANE):
    """A thin tail ending in a dark brush. In profile it is thin enough to be all line, and meant
    to be: a dark flick behind the rump. Over the rump, from behind, it is `col`, paler and wider,
    so it shows against the coat."""
    pts = _bez(root, bend, tip, 5)
    (ax, ay), (ex, ey) = pts[-2], pts[-1]
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    if col != BOAR_MANE:
        cel(draw, Limb(pts, 1.5, cap=False), col, sh=None, lw=0.6)
        cel(draw, _tuft(ex - tx * 0.8, ey - ty * 0.8, tx * 4.2, ty * 4.2, 1.7), BOAR_MANE, sh=None, lw=0.6)
        return
    blob(draw, [Limb(pts, 1.0, cap=False), _tuft(ex - tx * 0.8, ey - ty * 0.8, tx * 4.0, ty * 4.0, 1.6)], BOAR_MANE, sh=None, lw=0.6)


def _boar_eye(draw, ex, ey, side, look=0.0, k=1.0):
    """A small hot eye under a heavy brow. `side` is which eye it is on screen: the brow comes down
    toward the other one (in profile, toward the snout). Not the roster's big eye: this is an animal."""
    Ell(ex, ey, 1.9 * k, 1.6 * k).draw(draw, fill=(255, 238, 196))
    Ell(ex + look * 0.5, ey + 0.1, 1.1 * k, 1.3 * k).draw(draw, fill=BOAR_EYE)
    Ell(ex + look * 0.5, ey + 0.2, 0.55 * k, 0.7 * k).draw(draw, fill=BOAR_LASH)
    Poly([(ex - side * 2.6 * k, ey - 0.3 * k), (ex + side * 2.8 * k, ey - 2.3 * k), (ex + side * 2.6 * k, ey - 3.5 * k), (ex - side * 2.9 * k, ey - 1.7 * k)]).draw(
        draw, fill=BOAR_LASH)


def draw_mob_boar(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    if d:
        # trotting in profile: the shoulder the highest point, the back falling away to a small
        # rump, the head low before it; the crest stands from the brow to the middle of the back,
        # tallest over the shoulder; short dark legs in diagonal pairs
        bx = cx - d * 2.2
        _boar_tail(draw, (bx - d * 14.6, base - 15.4), (bx - d * 19.2, base - 16.4), (bx - d * 17.8, base - 20.6 - step * 0.8))
        crest = ((13.6, -19.2, 3.4), (10.8, -21.6, 4.2), (8.0, -23.4, 4.8), (5.2, -24.4, 5.2), (2.4, -24.6, 5.0), (-0.4, -23.8, 4.6), (-3.2, -21.6, 4.0),
                 (-6.0, -20.3, 3.4), (-8.8, -19.6, 2.8))
        ridge = [_tuft(bx + d * rx, base + ry + 1.6, -d * h * 0.55, -h - 1.6 + (0.6 * step if i % 2 else -0.6 * step), 1.9) for i, (rx, ry, h) in enumerate(crest)]
        blob(draw, ridge, BOAR_MANE, sh=None)
        for near in (False, True):
            # the far pair stand a little ahead and higher up the screen, so all four show at a stand
            off, up = (0.0, 0.0) if near else (1.9, 0.8)
            col = BOAR_DK if near else shade(BOAR_DK, 0.9)
            for (lx, phase, hind) in ((5.4, 1.0, False), (-9.4, -1.0, True)):
                sw = step * phase * (1.0 if near else -1.0) * 3.8
                lift = 1.4 if sw < 0 else 0.0
                x0 = bx + d * (lx + off)
                x1 = x0 + d * sw
                fy = base - up - lift
                if hind:
                    pts, w = [(x0, base - 11.0), (x0 - d * (1.6 - sw * 0.3), base - 5.8 - up), (x1 - d * 0.2, fy - 1.8)], [3.4, 2.3, 1.9]
                else:
                    pts, w = [(x0, base - 11.0), (x0 + d * sw * 0.45, base - 5.8 - up), (x1, fy - 1.8)], [2.9, 2.3, 2.0]
                cel(draw, Limb(pts, w), col, sh=(0.6, 0.0))
                _boar_hoof(draw, x1 + d * 0.5, fy - 1.3, near)
        body = [Ell(bx - d * 3.0, base - 13.6, 11.0, 7.0), Ell(bx + d * 3.5, base - 15.6, 9.6, 9.0), Ell(bx - d * 9.6, base - 12.8, 6.0, 6.6),
                Ell(bx + d * 12.5, base - 12.6, 7.2, 7.0),
                Poly([(bx + d * 11.0, base - 18.6), (bx + d * 20.8, base - 14.2), (bx + d * 21.4, base - 6.6), (bx + d * 11.0, base - 5.8)])]
        under = Poly([(bx - d * 18.0, base - 10.6), (bx - d * 6.0, base - 9.2), (bx + d * 4.0, base - 9.8), (bx + d * 9.0, base - 11.8), (bx + d * 13.0, base - 9.6),
                      (bx + d * 24.0, base - 9.2), (bx + d * 24.0, base), (bx - d * 18.0, base)])
        saddle = Poly([(bx - d * 18.0, base - 30.0), (bx + d * 13.0, base - 30.0), (bx + d * 12.0, base - 19.0), (bx + d * 8.0, base - 19.8), (bx + d * 3.0, base - 21.2),
                       (bx - d * 3.0, base - 18.8), (bx - d * 10.0, base - 16.6), (bx - d * 18.0, base - 14.0)])
        blob(draw, body, BOAR, sh=(1.2, 1.2), regions=_marks(body, [(saddle, BOAR_DK), (under, BOAR_LT)], (1.2, 1.2)))
        # the ear, laid back along the crest
        cel(draw, Poly([(bx + d * 7.6, base - 17.4), (bx + d * 7.4, base - 24.4), (bx + d * 12.4, base - 18.6)]), BOAR_DK, sh=(0.5, 0.5))
        Poly([(bx + d * 8.6, base - 18.6), (bx + d * 8.4, base - 22.2), (bx + d * 11.0, base - 19.0)]).draw(draw, fill=shade(BOAR_SNOUT, 1.6))
        stroke(draw, [(bx + d * 13.6, base - 7.6), (bx + d * 17.0, base - 7.0), (bx + d * 20.0, base - 7.2)], 0.7, BOAR_MANE)
        stroke(draw, _bez((bx + d * 8.2, base - 17.4), (bx + d * 5.8, base - 12.0), (bx + d * 8.8, base - 7.2), 6), 0.7, ink(BOAR))
        cel(draw, Ell(bx + d * 21.4, base - 10.4, 2.7, 3.8), BOAR_SNOUT, sh=(0.5, 0.6))
        Ell(bx + d * 22.0, base - 10.8, 0.7, 1.1).draw(draw, fill=shade(BOAR_SNOUT, 3.4))
        _boar_eye(draw, bx + d * 14.6, base - 13.8, -d, d)
        _boar_tusk(draw, (bx + d * 16.2, base - 7.4), (bx + d * 20.4, base - 7.6), (bx + d * 19.2, base - 14.2))
        return
    if back:
        # running away: the round hams and the hind legs nearest, the crest running up the back to
        # where the ears stand over the shoulders, the tail curled over the rump
        for s in (-1, 1):
            cel(draw, Poly([(cx + s * 5.4, base - 22.4), (cx + s * 11.6, base - 27.4), (cx + s * 10.0, base - 20.4)]), BOAR_DK, sh=(0.5, 0.5))
        cel(draw, Ell(cx, base - 20.6, 8.0, 5.6), shade(BOAR, 1.0), sh=(1.0, 0.8))
        for s in (-1, 1):
            lift = 1.2 if step * s < 0 else 0.0
            cel(draw, Limb([(cx + s * 9.0, base - 9.0), (cx + s * 9.8, base - 5.0 - lift)], [2.4, 2.0]), shade(BOAR_DK, 0.9), sh=None)
            _boar_hoof(draw, cx + s * 9.8, base - 4.2 - lift, False, 2.2)
        cel(draw, Ell(cx, base - 16.4, 11.4, 8.4), shade(BOAR, 0.7), sh=(1.2, 1.0))
        for s in (-1, 1):
            lift = 1.4 if step * s > 0 else 0.0
            cel(draw, Limb([(cx + s * 6.2, base - 8.0), (cx + s * 6.4, base - 2.4 - lift)], [3.0, 2.5]), BOAR_DK, sh=(0.6, 0.0))
            _boar_hoof(draw, cx + s * 6.4, base - 1.5 - lift, True, 2.6)
        rump = [Ell(cx, base - 12.0, 11.6, 8.2), Ell(cx - 6.4, base - 9.4, 5.8, 6.2), Ell(cx + 6.4, base - 9.4, 5.8, 6.2)]
        saddle = Poly([(cx - 5.6, base - 24.0), (cx + 5.6, base - 24.0), (cx + 4.4, base - 17.0), (cx + 2.0, base - 12.6), (cx - 2.0, base - 12.6), (cx - 4.4, base - 17.0)])
        blob(draw, rump, BOAR, sh=(1.2, 1.2), regions=_marks(rump, [(saddle, BOAR_DK)], (1.2, 1.2)))
        stroke(draw, [(cx, base - 11.0), (cx, base - 4.6)], 0.8, ink(BOAR))
        ridge = [Poly([(cx - 2.4, base - 26.0), (cx + 2.4, base - 26.0), (cx + 1.2, base - 16.0), (cx - 1.2, base - 16.0)])]
        ridge += [_tuft(cx + k * 2.0, base - 25.0, k * 1.4, -4.4 + abs(k) * 0.8 + step * k * 0.5, 1.9) for k in (-1, 0, 1)]
        for y in (-22.0, -18.4):
            ridge += [_tuft(cx + s * 1.4, base + y, s * 3.2, -2.2, 1.7) for s in (-1, 1)]
        blob(draw, ridge, BOAR_MANE, sh=None)
        _boar_tail(draw, (cx, base - 13.6), (cx + 5.2 + step * 1.0, base - 15.6), (cx + 4.2 + step * 1.6, base - 9.6), BOAR_LT)
        return
    # coming at the camera: the head is most of it, ears out to the sides, the snout and tusks
    # lowest and nearest; the shoulders and the crest stand over it, the haunches beyond are darker
    hind = shade(BOAR, 1.0)
    for s in (-1, 1):
        lift = 1.0 if step * s > 0 else 0.0
        cel(draw, Limb([(cx + s * 9.6, base - 8.0), (cx + s * 10.2, base - 4.8 - lift)], [2.2, 1.9]), shade(BOAR_DK, 0.8), sh=None)
        _boar_hoof(draw, cx + s * 10.2, base - 4.0 - lift, False, 2.1)
        cel(draw, Ell(cx + s * 8.4, base - 10.8, 4.6, 5.6), hind, sh=(0.6, 0.6))
    ridge = [_tuft(cx + k * 2.7, base - 21.4 + abs(k) * 0.5, k * 1.0, -5.8 + abs(k) * 0.9 + step * (0.5 if k % 2 else -0.5), 2.2) for k in (-2, -1, 0, 1, 2)]
    blob(draw, ridge, BOAR_MANE, sh=None)
    cel(draw, Ell(cx, base - 14.6, 12.0, 8.8), shade(BOAR, 0.5), sh=(1.2, 1.0))
    for s in (-1, 1):
        fwd = step * s
        fy = base - (1.5 if fwd < 0 else 0.0) + (0.4 if fwd > 0 else 0.0)
        cel(draw, Limb([(cx + s * 5.6, base - 9.0), (cx + s * 5.6, fy - 2.2)], [2.9, 2.5]), BOAR_DK, sh=(0.6, 0.0))
        _boar_hoof(draw, cx + s * 5.6, fy - 1.5, True, 2.7)
    hx, hy = cx, base - 12.4
    for s in (-1, 1):
        ear = Poly([(hx + s * 5.4, hy - 6.4), (hx + s * 13.2, hy - 10.4), (hx + s * 9.6, hy - 2.6)])
        cel(draw, ear, BOAR_DK, sh=(0.5, 0.5))
        Poly([(hx + s * 7.2, hy - 6.0), (hx + s * 11.4, hy - 8.8), (hx + s * 9.2, hy - 4.2)]).draw(draw, fill=shade(BOAR_SNOUT, 1.6))
    skull = [Ell(hx, hy, 9.4, 8.0)]
    for s in (-1, 1):
        skull.append(Poly([(hx + s * 7.6, hy - 0.6), (hx + s * 11.6, hy + 2.6), (hx + s * 8.6, hy + 4.2), (hx + s * 8.4, hy + 6.8), (hx + s * 4.6, hy + 7.2)]))
    muzzle = Poly(arc_pts(hx, hy + 5.0, 7.6, 6.4, 180, 360, 12) + [(hx + 14.0, hy + 12.0), (hx - 14.0, hy + 12.0)])
    blob(draw, skull, BOAR, sh=(1.2, 1.0), regions=_marks(skull, [(muzzle, BOAR_LT)], (1.2, 1.0)))
    for s in (-1, 1):
        _boar_tusk(draw, (hx + s * 3.8, hy + 5.8), (hx + s * 8.4, hy + 6.6), (hx + s * 7.8, hy + 0.2))
    cel(draw, Ell(hx, hy + 4.2, 4.8, 3.6), BOAR_SNOUT, sh=(0.6, 0.7))
    for s in (-1, 1):
        Ell(hx + s * 1.7, hy + 4.2, 0.9, 1.2).draw(draw, fill=shade(BOAR_SNOUT, 3.4))
    crest = [_tuft(hx + k * 2.2, hy - 6.4, k * 0.8, -3.6 + abs(k) * 0.8, 1.7) for k in (-1, 0, 1)]
    blob(draw, crest, BOAR_MANE, sh=None)
    for s in (-1, 1):
        _boar_eye(draw, hx + s * 4.9, hy - 1.2, s, 0.0, 1.1)


# ===================================================================
# REEF CRAB (115) -- the Archipelago's mob: a wide red shell spotted dark, cream underneath, eyes
# on stalks, one claw much bigger than the other. It walks sideways.
# ===================================================================

# Red where the Scorpion is orange, and wide where it is long. The big claw is its own right one in
# every facing: on the camera's left when it faces the camera (the DOWN row and both sideways rows,
# since a crab going left or right is still facing you), on the camera's right from behind. What
# tells the sideways rows from the DOWN row and from each other: the shell tips up on the side it
# is going, that side's claw is raised and reaching out, the other is drawn in, and both eyes lean
# and look that way.
CRAB = (232, 80, 56)
CRAB_DK = (160, 40, 52)
CRAB_LEG = (196, 56, 50)
CRAB_LT = (255, 212, 168)
CRAB_PUPIL = (40, 28, 48)

# Three legs a side as (hip, knee, foot) from the middle of the shell on the ground, the pair
# furthest from the camera first: knees up and out, feet pointed.
_CRAB_LEGS = (((13.0, -13.4), (18.2, -18.0), (19.8, -8.8)), ((14.0, -10.8), (19.0, -12.8), (20.4, -3.2)), ((12.0, -8.2), (15.8, -9.0), (16.8, -1.0)))
_CRAB_UP = 14.4     # the middle of the shell over the ground


def _crab_claw(draw, x, y, ang, k, flip, gape, col=CRAB, pale=CRAB_LT):
    """One claw, its wrist at (x, y), pointing along `ang`: a fat round hand running out into a
    hooked finger over a straight one, `gape` units apart at their points. The lower finger and
    the heel of the hand are the underside's colour."""
    g = gape
    pts = arc_pts(3.6, 0.0, 4.4, 4.2, 100, 280, 12) + [(6.6, -4.5), (9.6, -4.0), (12.2, -1.4), (9.4, -1.5), (7.4, -0.9), (6.4, 0.5), (8.8, 1.3 + g * 0.4),
                                                      (11.6, 0.8 + g), (10.0, 3.0 + g), (7.0, 4.2 + g * 0.4)]
    hand = Poly(xform(pts, x, y, ang, k, flip))
    under = Poly(xform([(6.4, 0.5), (14.0, -0.2 + g), (14.0, 9.0), (1.0, 9.0), (2.6, 2.4)], x, y, ang, k, flip))
    cel(draw, hand, col, sh=(0.8, 0.8), hi=(0.6, 0.6), regions=_marks([hand], [(under, pale)], (0.8, 0.8)))


def _crab_eye(draw, root, ball, look, side, back=False):
    """An eye on its stalk: `look` is where the pupil sits in the ball, `side` which eye it is on
    screen, for the lid that slants down toward the other one."""
    cel(draw, Limb([root, ball], [1.8, 1.6]), CRAB_LEG, sh=None)
    bx, by = ball
    eye = Ell(bx, by, 3.1, 3.2)
    if back:
        cel(draw, eye, CRAB_LEG, sh=(0.6, 0.6))
        return
    eye.draw(draw, fill=(252, 252, 255))

    def inside(layer):
        Ell(bx + look[0], by + 0.6 + look[1], 1.8, 2.0).draw(layer, fill=CRAB_PUPIL)
        Ell(bx + look[0] - 0.6, by + look[1] - 0.1, 0.6, 0.6).draw(layer, fill=(255, 255, 255))
        Poly([(bx - side * 3.6, by - 0.2), (bx + side * 3.6, by - 2.6), (bx + side * 3.6, by - 4.0), (bx - side * 3.6, by - 4.0)]).draw(layer, fill=CRAB)
        stroke(layer, [(bx - side * 3.6, by - 0.2), (bx + side * 3.6, by - 2.6)], 0.8, CRAB_DK)

    clipped(draw, eye, inside)
    eye.draw(draw, fill=None, outline=ink(CRAB), width=1.0)


def draw_mob_crab(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    step = [0.0, 1.0, 0.0, -1.0][frame]
    rock = [0.0, -0.8, 0.0, -0.8][frame]        # the shell rides the stride; the feet stay down
    scx = cx - d * 2.5 + (0.0 if d else step * 0.6)
    sy = base - _CRAB_UP + rock
    tilt = -d * 7.0 + (0.0 if d else step * 2.0)

    def at(u, v):
        """A point of the shell's own frame (its middle at 0, 0) on the page."""
        return xform([(u, v)], scx, sy, tilt)[0]

    def shape(pts):
        return Poly(xform(pts, scx, sy, tilt))

    def leg(i, s):
        hip, knee, foot = _CRAB_LEGS[i]
        k = 1 if (i + (s > 0)) % 2 else -1
        sw = k * step
        lift = 1.4 if sw > 0 else 0.0
        reach = (1.4 if s == d else -2.6) if d else 0.0      # sideways: the leading legs reach, the trailing ones are drawn in
        pts = [at(s * hip[0], hip[1] + _CRAB_UP), (scx + s * (knee[0] + reach * 0.6), base + knee[1] + rock - abs(sw) * 0.8),
               (scx + s * (foot[0] + reach + sw * 1.2), base + foot[1] - lift)]
        cel(draw, Limb(pts, [2.8, 2.4, 1.0]), CRAB_LEG if i else shade(CRAB_LEG, 0.8), sh=None)

    def claw(s, pose="up", far=False):
        """The claw on the camera's side `s`. The big one is the crab's own right; the two snap in turn."""
        big = (s > 0) if back else (s < 0)
        k = 1.4 if big else 1.1
        snap = (1 if big else -1) * step
        gape, flip = 1.5 + snap * 1.1, -s
        if pose == "lead":          # going this way: raised and reaching out, open
            wrist, elbow = at(s * (14.8 if big else 15.6), -7.6 - snap * 0.6), at(s * 17.4, 0.8)
            ang, gape, flip = -90.0 + s * (20.0 if big else 34.0), 2.2 + snap * 0.6, s
        elif pose == "trail":       # coming from this way: drawn in before the shell, shut
            wrist, elbow = at(s * (13.0 if big else 14.0), 3.0), at(s * 16.6, 5.6)
            ang, gape = -90.0 + s * 8.0, 0.7
        else:
            wrist, elbow = at(s * 16.4, (-6.0 if big else -5.0) - snap * 0.8), at(s * 18.0, 1.6)
            ang = -90.0 - s * (5.0 if big else 12.0)
        col = shade(CRAB, 0.8) if far else CRAB
        cel(draw, Limb([at(s * 13.0, 3.6), elbow, wrist], [2.8, 2.6, 2.3]), shade(col, 0.5), sh=(0.5, 0.5))
        _crab_claw(draw, wrist[0], wrist[1], ang, k, flip, gape, col, col if far else CRAB_LT)

    dome = arc_pts(0.0, 1.5, 17.2, 12.4, 180, 360, 22) + arc_pts(0.0, 1.5, 17.2, 6.6, 0, 180, 18)[1:-1]
    shell = [shape(dome)]
    for s in (-1, 1):
        shell += [_tuft(*(at(s * 16.0, -1.8) + (s * 2.6, -1.4, 1.5))), _tuft(*(at(s * 16.8, 1.8) + (s * 2.6, -0.2, 1.5)))]
    gloss = (shape(arc_pts(0.0, 1.5, 15.0, 10.2, 198, 248, 10) + arc_pts(0.0, 1.5, 13.0, 8.2, 248, 198, 10)), lit(CRAB, 1.6))

    def spotted(spots):
        return [(shape(arc_pts(u, v, a, b, 0, 360, 10)), CRAB_DK) for (u, v, a, b) in spots]

    if back:
        # walking away: the claws and the eyes beyond the shell, the whole spotted back, the legs
        # nearest fanned out under its rim
        for s in (-1, 1):
            claw(s, far=True)
            _crab_eye(draw, at(s * 4.8, -8.4), at(s * 5.4, -15.2), (0.0, 0.0), s, back=True)
        for i in range(3):
            for s in (-1, 1):
                leg(i, s)
        spots = spotted(((-8.4, -4.2, 3.1, 2.4), (6.0, -5.6, 3.5, 2.6), (-1.6, 1.6, 2.4, 1.8), (11.0, 0.6, 2.2, 1.7), (-12.0, 1.8, 1.8, 1.5)))
        blob(draw, shell, CRAB, sh=(1.4, 1.2), regions=_marks(shell, spots, (1.4, 1.2)) + [gloss])
        stroke(draw, [at(-10.0, 5.6), at(0.0, 6.8), at(10.0, 5.6)], 0.8, shade(CRAB, 1.8))
        return

    for i in range(3):
        for s in (-1, 1):
            leg(i, s)
    look = (d * 0.9, 0.0) if d else (0.0, 0.4)
    for s in (-1, 1):
        _crab_eye(draw, at(s * 4.8, -8.4), at(s * 5.4 + d * 1.6, -15.6), look, s)
    apron = shape([(-19.0, 2.4)] + _bez((-16.4, 2.4), (0.0, 6.2), (16.4, 2.4), 8) + [(19.0, 2.4), (19.0, 13.0), (-19.0, 13.0)])
    spots = spotted(((-8.2, -5.0, 3.0, 2.2), (6.2, -6.2, 3.4, 2.4), (11.6, -1.4, 2.1, 1.6)))
    blob(draw, shell, CRAB, sh=(1.4, 1.2), regions=_marks(shell, spots + [(apron, CRAB_LT)], (1.4, 1.2)) + [gloss])
    stroke(draw, [at(-3.0, 6.3), at(0.0, 5.5), at(3.0, 6.3)], 0.8, CRAB_DK)
    if d:
        claw(-d, "trail")
        claw(d, "lead")
    else:
        for s in (-1, 1):
            claw(s)


MOB_NORTH_DRAW_FUNCTIONS = {
    'mob_yeti': draw_mob_yeti,
    'mob_boar': draw_mob_boar,
    'mob_crab': draw_mob_crab,
}


def main():
    for name, draw_func in MOB_NORTH_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
