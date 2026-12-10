#!/usr/bin/env python3
"""The MMO's mobs of the north row: the Tundra's, the Wildwood's and the Archipelago's (design/mmo.md, *Mobs*).

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by eight poses, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its zone and not as a player.

Three here, each made to hold on its own zone's ground and to be nobody in the roster:

- the Yeti, slow and heavy: a hulk of slate-blue shag as wide as its tile, a dark bare face under
  ram's horns, arms to its knees. Blue, because it stands on snow;
- the Wild Boar, fast and light: low and long, dark brown under a black crest of bristles, a pink
  snout between two pale tusks. It lays its poses out itself (`mob_kit`: SPRITES.md, *A mob's own
  poses*): it roots and snorts standing, gallops, paws the ground with its head down, and charges
  with its head tossed up and its tusks thrown forward;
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
from mob_kit import Gait, bead, brow, dust, frame_at, lock, mass, oval, snap, spline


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

# Lower than the Wolf and longer than it is tall, with no neck: a big head carried low before the
# shoulder, which is the highest thing on it but for the crest. Four values: the black crest and
# hooves, the brown coat (darker along the back), the tan jowls and belly, and the two things seen
# first, the pink snout and the white tusks. A chibi of a boar (2026-12-10, `mob_kit`): its head a
# size up on a short barrel, a scowl of black brow over each small red eye, the tusks long enough
# to read at a glance, scruffy tan cheeks, and a crest that stands up as it squares up. It snorts as
# it stands (rooting, then its snout up and steam out of it), gallops, paws the ground with its head
# down, and charges with its head tossed up, the tusks thrown forward.
BOAR = (124, 82, 60)
BOAR_DK = (82, 54, 50)
BOAR_FAR = (70, 48, 50)
BOAR_MANE = (44, 32, 44)
BOAR_LT = (194, 146, 104)
BOAR_SNOUT = (244, 164, 150)
BOAR_NOSTRIL = (120, 52, 62)
BOAR_EAR = (232, 140, 132)
BOAR_TUSK = (255, 250, 232)
BOAR_EYE = (240, 54, 40)
BOAR_EYE_HOT = (255, 226, 150)
BOAR_MOUTH = (120, 34, 48)
BOAR_STEAM = (248, 250, 255)
BOAR_K = 1.18       # the head a size up on the body: a boar is read by its face


def _boar_tusk(draw, at, root, bend, tip, w=1.9, far=False):
    """A tusk from its root in the jaw, curving out and up to its point: thick, ivory, lined in a warm grey.
    `at` lays its points out (a head's frame)."""
    pts = at(_bez(root, bend, tip, 6))
    col = shade(BOAR_TUSK, 1.2) if far else BOAR_TUSK
    cel(draw, Limb(pts, [w, w, w * 0.94, w * 0.8, w * 0.6, w * 0.38, 0.2], cap=False), col, sh=None,
        line_color=(118, 92, 84), lw=0.9)
    if not far:
        stroke(draw, pts[1:4], 0.7, (255, 255, 255))


def _boar_hoof(draw, x, y, d=0, far=False, r=2.6):
    """A black hoof, split at its toe (a notch of the coat's tone); `d` the way it points, 0 head-on."""
    col = shade(BOAR_MANE, 0.5) if far else BOAR_MANE
    mass(draw, Ell(x + d * 0.6, y, r, r * 0.72), col, sh=None, hi=None, lw=0.9)
    if d:
        stroke(draw, [(x + d * (r * 0.9), y - 0.6), (x + d * (r * 0.4), y + r * 0.5)], 0.6, (96, 80, 96))
    else:
        stroke(draw, [(x, y - 0.4), (x, y + r * 0.6)], 0.6, (96, 80, 96))


def _boar_eye(draw, x, y, side, k=1.0, glare=0.0):
    """A small hot eye under a heavy black brow drawn down toward the snout (`side`: which way the snout is
    from it on screen, 0 head-on with the other eye's side given by the sign of `glare`'s caller). Not the
    roster's: a red bead with a white-hot glint."""
    bead(draw, x, y, 1.45 * k, col=BOAR_EYE, ring=(255, 236, 196), glint=BOAR_EYE_HOT)
    Ell(x + side * 0.25 * k, y + 0.15 * k, 0.55 * k, 0.75 * k).draw(draw, fill=(40, 16, 24))
    brow(draw, x - side * 2.9 * k, y - (2.6 + glare * 0.3) * k, x + side * 2.8 * k, y - (1.0 - glare * 0.5) * k, 1.4 * k, 0.5 * k, BOAR_MANE)


def _boar_crest(u0, u1, top, h, lean, n, k=1.0):
    """Points for a crest of bristles along a back: `n` locks from u0 to u1 (each at the back's height
    `top(u)`), `h(i)` tall and swept back by `lean`; one shape list, for one black mass."""
    out = []
    for i in range(n):
        t = i / float(max(1, n - 1))
        u = u0 + (u1 - u0) * t
        hh = h(i, t)
        out.append(lock(u, top(u) + 1.6, -lean * hh, -hh, 1.9 * k, 0.45))
    return out


def _boar_head_side(draw, g, hx, hy, d, tilt, gape, k, perk, snort, bristle=1.0):
    """The head in profile about (hx, hy), the snout toward `d`: a big round skull, a short muzzle to a pink disc,
    the tan cheek with a scruff of locks at the jaw, a scowl over the red eye, a laid-back ear, a tuft of the crest
    on its crown, and the tusk up from the jaw past the snout. `gape` opens the jaw (charging), `perk` lifts the
    ear, `snort` blows steam."""
    at = frame_at(hx, hy, d * tilt, d, k)
    # the crest's front on the crown, the far ear and the far tusk: behind the skull
    tuft = [Poly(at(lock(u, -6.4 - u * 0.12, -2.0 - 0.4 * bristle, -(3.6 + 0.8 * i) * bristle, 1.9, 0.4))) for i, u in enumerate((2.4, -0.6, -3.6))]
    mass(draw, tuft, BOAR_MANE, sh=None, hi=(0.6, 0.6), hi_tone=(96, 84, 108), lw=1.1)
    mass(draw, Poly(at(lock(-3.0, -5.6, -5.4 - perk * 1.6, -4.4 - perk * 2.6, 2.4, 0.3))), BOAR_FAR, sh=None, hi=None, lw=1.0)
    _boar_tusk(draw, at, (5.4, 4.6), (10.0, 5.0), (9.2, -1.4), 1.6, far=True)
    if gape > 0.3:
        # the open mouth, the lower jaw swung down under the snout
        Poly(at([(0.6, 2.8), (9.8, 2.6), (9.6, 4.4 + gape * 1.4), (1.0, 4.8 + gape)])).draw(draw, fill=BOAR_MOUTH)
        jaw = Poly(at([(-3.6, 3.6), (3.0, 4.2 + gape * 0.6), (9.0, 4.2 + gape * 1.6), (8.8, 6.0 + gape * 1.7), (2.0, 7.6 + gape * 0.7),
                       (-3.6, 7.2)]))
        mass(draw, jaw, BOAR_LT, sh=(1.2, 1.2), hi=None, lw=1.1)
    skull = [Poly(at(oval(0.0, 0.0, 8.4, 7.8))),
             Poly(at(spline([(0.6, -6.6), (6.0, -5.0), (9.4, -3.0), (10.8, 0.2), (10.4, 3.6), (7.0, 5.6), (1.0, 7.2), (-3.4, 6.6)],
                            closed=False, n=4)))]
    # a scruff of tan locks at the back of the jaw: the cheek is what widens the face
    for (v, du, dv) in ((1.0, -4.4, 1.0), (3.8, -3.8, 2.8), (6.0, -2.0, 3.6)):
        skull.append(Poly(at(lock(-6.2, v, du, dv, 2.0, 0.3))))
    cheek = Poly(at([(-14.0, 1.0), (-5.0, 0.6), (1.0, 2.2), (6.0, 3.2), (14.0, 2.6), (14.0, 12.0), (-14.0, 12.0)]))
    (gx, gy), = at([(-2.0, -4.6)])
    mass(draw, skull, BOAR, sh=(2.0, 2.0), hi=(1.1, 1.1), gloss=(gx, gy, 3.0, 1.4), patches=[(cheek, BOAR_LT, shade(BOAR_LT, 1.0))])
    # the snout's pink disc, seen edge on, and its nostril
    (sx, sy), = at([(10.8, 0.6)])
    disc = Poly(oval(sx, sy, 2.4 * k, 3.9 * k, d * tilt))
    mass(draw, disc, BOAR_SNOUT, sh=(0.8, 0.9), hi=None, lw=1.0)
    (nx_, ny_), = at([(11.3, 0.2)])
    Ell(nx_, ny_, 0.75 * k, 1.3 * k).draw(draw, fill=BOAR_NOSTRIL)
    # the mouth's line back from the tusk, a frown
    if gape <= 0.3:
        stroke(draw, at([(7.8, 4.4), (4.6, 5.0), (1.8, 4.4)]), 0.9, ink(BOAR_LT))
    (ex, ey), = at([(3.6, -1.8)])
    _boar_eye(draw, ex, ey, d, k * 1.1, glare=max(0.0, gape))
    # the near ear, laid back, pink inside
    ear = Poly(at(lock(-1.4, -6.4, -6.4 - perk * 1.4, -4.6 - perk * 3.0, 2.8, 0.35)))
    mass(draw, ear, BOAR_DK, sh=(0.8, 0.8), hi=None, lw=1.1,
         patches=[(Poly(at(lock(-2.0, -6.6, -4.6 - perk * 1.0, -3.4 - perk * 2.2, 1.3, 0.3))), BOAR_EAR, shade(BOAR_EAR, 0.6))])
    lift = 1.6 if gape > 0.3 else 0.0
    _boar_tusk(draw, at, (6.2, 5.0), (12.0, 6.0 + lift), (11.8, -2.8), 2.3)
    if snort:
        # two puffs of steam blown out of the snout
        for (u, v, r) in ((12.4, 3.4, 1.3), (14.0, 2.2, 1.6)):
            (px, py), = at([(u, v)])
            r *= snort
            Ell(px, py, r + 0.6, r * 0.9 + 0.6).draw(draw, fill=(150, 156, 180))
            Ell(px, py, r, r * 0.9).draw(draw, fill=BOAR_STEAM)
    return at


def _boar_top(u):
    """How high the back is over the body's middle at `u` along it: the shoulder the highest, the rump lower."""
    return -7.0 - 2.6 * math.exp(-((u - 3.0) / 6.0) ** 2) + (0.3 * (-9.0 - u) if u < -9.0 else 0.0)


def _boar_side(draw, g, cx, base, d):
    step = g.step
    # the gallop: stretched out (frame 1), legs under it and up (2), gathered in (3); hunched to charge, then thrown
    stretch = g.k(0.0, ready=-1.4, strike=2.0, walk=1.4 * step)
    crouch = g.k(0.0, 0.3, -0.3, ready=1.8, strike=-0.4, walk=-1.4 if g.passing else (0.0 if step > 0 else 0.4))
    lean = g.k(0.0, 2.0, -3.0, ready=6.0, strike=-7.0, walk=-3.0 * step)
    bristle = g.k(1.0, 1.0, 1.25, ready=1.8, strike=1.35, walk=1.0 + 0.15 * abs(step))
    bx = cx - d * (4.2 - (1.0 if g.strike else 0.0))
    by = base - 13.8 + crouch
    at = frame_at(bx, by, d * lean, d)

    # the tail, a thin flick with a black tuft
    flick = g.k(0.0, 1.0, -1.4, ready=1.8, strike=-1.0, walk=step * 1.4)
    tail = at(_bez((-13.4, -3.6), (-16.8, -6.0 - flick), (-16.4, -10.0 + flick * 0.6), 5))
    (ax, ay), (ex, ey) = tail[-2], tail[-1]
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    mass(draw, [Limb(tail, [1.2, 1.1, 1.0, 0.9, 0.9, 0.8], cap=False), Poly(lock(ex - tx * 0.6, ey - ty * 0.6, tx * 4.2, ty * 4.2, 1.9, 0.3))],
         BOAR_MANE, sh=None, hi=None, lw=0.9)

    def leg(near, front):
        col = BOAR_DK if near else BOAR_FAR
        u0 = (4.6 + stretch * 0.7 if front else -8.4 - stretch * 0.3) + (0.0 if near else 1.8)
        (hx0, hy0), = at([(u0, 3.6)])
        if g.strike:
            if front:
                fx, fy = hx0 + d * (5.0 if near else 3.6), base - (4.6 if near else 3.4)
            else:
                fx, fy = hx0 - d * (6.0 if near else 4.4), base
        elif g.ready:
            if front and near:
                fx, fy = hx0 + d * 3.0, base - 3.8           # a fore hoof raised to paw the ground
            else:
                fx, fy = hx0 + d * (-1.0 if front else -2.6), base
        else:
            sw = (stretch * 2.6 if front else -stretch * 2.4) + (0.9 if near else -0.9) * (1.0 if front else -1.0) * abs(step)
            fx = hx0 + d * sw
            lift = 1.8 if (g.passing and front != near) else 0.0
            fy = base - lift - (0.0 if near else 0.6)
        if front:
            knee = ((hx0 + fx) / 2.0 + d * 0.7, (hy0 + fy) / 2.0)
            cel(draw, Limb([(hx0, hy0), knee, (fx, fy - 2.0)], [3.4, 2.6, 2.3]), col, sh=(0.8, 0.0), lw=1.0)
        else:
            knee = ((hx0 + fx) / 2.0 - d * 1.8, (hy0 + fy) / 2.0 + 0.4)
            cel(draw, Limb([(hx0, hy0), knee, (fx, fy - 2.0)], [4.2, 2.7, 2.3]), col, sh=(0.8, 0.0), lw=1.0)
        _boar_hoof(draw, fx + d * 0.4, fy - 1.4, d, far=not near)

    # the legs under the barrel (it covers their tops): the far pair darker
    leg(False, False)
    leg(False, True)
    leg(True, False)
    leg(True, True)
    # the crest: black bristles along the back, tallest over the shoulder
    crest = _boar_crest(-12.6, 6.6, _boar_top, lambda i, t: (2.0 + 3.6 * math.sin(math.pi * (0.2 + 0.8 * t)) + (0.5 if i % 2 else -0.3)) * bristle,
                        0.55 - 0.15 * stretch, 8)
    mass(draw, [Poly(at(c)) for c in crest], BOAR_MANE, sh=None, hi=(0.7, 0.7), hi_tone=(96, 84, 108), lw=1.1)
    breath = g.breath * 0.5
    body = [Poly(at(oval(-3.0 + stretch * 0.4, 0.0, 10.4 + stretch * 0.4, 8.0 + breath))), Poly(at(oval(3.4 + stretch * 0.7, -1.0, 7.6, 8.8 + breath))),
            Poly(at(oval(-9.6, 0.6, 5.8, 7.2)))]
    saddle = Poly(at([(-20.0, -18.0), (14.0, -18.0), (12.0, -5.0), (5.0, -6.0), (-2.0, -4.8), (-9.0, -3.4), (-20.0, -2.4)]))
    belly = Poly(at([(14.0, 5.2), (5.0, 5.8), (-3.0, 5.4), (-10.0, 4.4), (-10.0, 14.0), (14.0, 14.0)]))
    (gx, gy), = at([(-5.6, -4.8)])
    mass(draw, body, BOAR, sh=(2.0, 2.0), hi=(1.0, 1.2), gloss=(gx, gy, 3.6, 1.4),
         patches=[(saddle, BOAR_DK, shade(BOAR_DK, 0.8)), (belly, BOAR_LT, shade(BOAR_LT, 1.0))])
    # the head: low before the shoulder; rooting, then snorting; down to charge; tossed up as it gores
    hdx = 10.4 + stretch * 1.0
    hdy = g.k(1.8, 3.4, 0.0, ready=3.2, strike=0.6) + (0.5 if g.walking and not g.passing else 0.0)
    tilt = g.k(0.0, 12.0, -10.0, ready=10.0, strike=-18.0, walk=2.0 * step)
    gape = g.k(0.0, ready=0.0, strike=1.6)
    perk = g.k(0.0, 0.0, 1.0, ready=-0.6, strike=-0.4)
    snort = g.k(0.0, 0.0, 1.0)
    (hx, hy), = at([(hdx, hdy)])
    hat = _boar_head_side(draw, g, hx, hy, d, tilt + lean, gape, BOAR_K, perk, snort, bristle)
    if g.strike:
        (sx, sy), = hat([(9.8, -3.0)])
        snap(draw, sx, sy, -40.0 if d > 0 else 220.0, r=2.8, col=(255, 248, 228))
    if g.ready:
        dust(draw, bx + d * 13.0, base - 0.6, k=0.42, col=(226, 210, 170))


def _boar_face(draw, g, hx, hy, k, gape, perk, snort, bristle):
    """The face coming at the camera: a big round head, ears out to the sides, a scruff of tan cheeks, the pink disc
    of the snout in the middle, the tusks up either side of it, two red eyes under a scowl, the crest over the brow."""
    crest = [lock(hx + u * k, hy - 6.6 * k + abs(u) * 0.12, u * 0.18, -(4.8 - abs(u) * 0.35) * bristle * k, 1.9 * k, 0.3)
             for u in (-4.2, -2.1, 0.0, 2.1, 4.2)]
    mass(draw, [Poly(c) for c in crest], BOAR_MANE, sh=None, hi=(0.6, 0.6), hi_tone=(96, 84, 108), lw=1.1)
    for s in (-1, 1):
        ear = Poly(lock(hx + s * 6.0 * k, hy - 5.0 * k, s * (6.4 + perk * 0.6) * k, -(3.2 + perk * 1.6) * k, 2.6 * k, 0.3))
        inner = Poly(lock(hx + s * 6.6 * k, hy - 5.0 * k, s * (4.8 + perk * 0.5) * k, -(2.4 + perk * 1.2) * k, 1.2 * k, 0.3))
        mass(draw, ear, BOAR_DK, sh=(0.8, 0.8), hi=None, lw=1.1, patches=[(inner, BOAR_EAR, shade(BOAR_EAR, 0.6))])
    skull = [Poly(oval(hx, hy, 9.6 * k, 8.4 * k))]
    for s in (-1, 1):
        for (v, du, dv) in ((0.6, 4.2, 0.8), (3.4, 3.6, 2.6), (5.8, 2.2, 3.2)):
            skull.append(Poly(lock(hx + s * 7.8 * k, hy + v * k, s * du * k, dv * k, 1.9 * k, 0.3)))
    cheeks = Poly([(hx - 14.0 * k, hy + 0.4 * k), (hx - 5.0 * k, hy + 1.6 * k), (hx, hy + 0.2 * k), (hx + 5.0 * k, hy + 1.6 * k),
                   (hx + 14.0 * k, hy + 0.4 * k), (hx + 14.0 * k, hy + 14.0 * k), (hx - 14.0 * k, hy + 14.0 * k)])
    mass(draw, skull, BOAR, sh=(1.9, 1.7), hi=(1.0, 1.0), gloss=(hx - 4.2 * k, hy - 4.4 * k, 2.8 * k, 1.3 * k),
         patches=[(cheeks, BOAR_LT, shade(BOAR_LT, 1.0))])
    if gape > 0.3:
        Poly(oval(hx, hy + 7.2 * k + gape * 0.6, 3.6 * k, 1.2 * k + gape * 1.0)).draw(draw, fill=BOAR_MOUTH)
        Ell(hx, hy + 7.8 * k + gape * 1.1, 2.0 * k, 0.6 * k + gape * 0.4).draw(draw, fill=(232, 110, 128))
    else:
        stroke(draw, [(hx - 3.4 * k, hy + 7.4 * k), (hx, hy + 6.8 * k), (hx + 3.4 * k, hy + 7.4 * k)], 0.8, ink(BOAR_LT))
    for s in (-1, 1):
        def at(pts, s=s):
            return [(hx + s * u * k, hy + v * k) for (u, v) in pts]
        _boar_tusk(draw, at, (3.4, 6.4), (9.8, 8.0 + gape * 0.4), (10.4, -1.0), 2.0)
    disc = Poly(oval(hx, hy + 3.6 * k, 4.8 * k, 3.6 * k))
    mass(draw, disc, BOAR_SNOUT, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1, gloss=(hx - 1.8 * k, hy + 2.2 * k, 1.4 * k, 0.6 * k))
    for s in (-1, 1):
        Ell(hx + s * 1.7 * k, hy + 3.9 * k, 0.85 * k, 1.3 * k).draw(draw, fill=BOAR_NOSTRIL)
        _boar_eye(draw, hx + s * 4.6 * k, hy - 2.6 * k, -s, k * 1.05, glare=g.k(0.0, ready=1.0, strike=1.0))
    if snort:
        for s in (-1, 1):
            for (u, v, r) in ((4.6, 7.4, 1.3), (6.6, 9.4, 1.7)):
                r *= snort
                Ell(hx + s * u * k, hy + v * k, r + 0.6, r * 0.9 + 0.6).draw(draw, fill=(150, 156, 180))
                Ell(hx + s * u * k, hy + v * k, r, r * 0.9).draw(draw, fill=BOAR_STEAM)


def _boar_front(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.4, -0.3, ready=1.6, strike=0.6, walk=-1.2 if g.passing else 0.0)
    bristle = g.k(1.0, 1.0, 1.2, ready=1.7, strike=1.4)
    by = base - 13.0 + crouch
    # the haunches beyond, dark, their hooves showing either side
    for s in (-1, 1):
        lift = 1.2 if step * s > 0 else 0.0
        cel(draw, Limb([(cx + s * 9.4, by + 3.0), (cx + s * 10.4, base - 2.0 - lift)], [2.6, 2.2]), BOAR_FAR, sh=None, lw=0.9)
        _boar_hoof(draw, cx + s * 10.4, base - 1.6 - lift, far=True, r=2.2)
    # the shoulders and the crest down the back, over the head's top
    back = [Poly(oval(cx, by - 1.0, 13.0, 8.4 + g.breath * 0.4))]
    mass(draw, back, BOAR_DK, sh=(1.6, 1.6), hi=(0.8, 0.8))
    crest = [lock(cx + u, by - 7.6 + abs(u) * 0.2, u * 0.22, -(5.6 - abs(u) * 0.38) * bristle, 2.0, 0.3) for u in (-8.0, -4.0, 0.0, 4.0, 8.0)]
    mass(draw, [Poly(c) for c in crest], BOAR_MANE, sh=None, hi=(0.6, 0.6), hi_tone=(96, 84, 108), lw=1.1)
    # the fore legs, stocky; one pawing the ground as it squares up; tucked up either side of the head as it charges
    for s in (-1, 1):
        fwd = step * s
        lift = 1.6 if fwd < 0 else 0.0
        fx = cx + s * 6.8
        if g.ready and s > 0:
            lift = 3.2
        if g.strike:
            lift, fx = 4.4, cx + s * 8.4
        fy = base - lift
        cel(draw, Limb([(cx + s * 6.0, by + 4.0), (fx, fy - 2.2)], [3.4, 2.8]), BOAR_DK, sh=(0.7, 0.0), lw=1.0)
        _boar_hoof(draw, fx, fy - 1.6, r=2.8)
    k = g.k(BOAR_K, ready=BOAR_K, strike=BOAR_K * 1.1)
    hx = cx + step * 0.7
    hy = by - 1.4 + g.k(0.0, 1.4, -1.0, ready=2.4, strike=2.2) + (0.5 if g.walking and not g.passing else 0.0)
    _boar_face(draw, g, hx, hy, k, g.k(0.0, ready=0.0, strike=1.6), g.k(0.0, 0.0, 1.0, ready=-0.6, strike=-0.4), g.k(0.0, 0.0, 1.0),
               bristle)
    if g.strike:
        snap(draw, hx - 9.0 * k, hy - 1.6 * k, -120.0, r=2.6, col=(255, 248, 228))
    if g.ready:
        dust(draw, cx + 9.0, base - 0.4, k=0.4, col=(226, 210, 170))


def _boar_back(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.3, -0.3, ready=0.6, strike=-0.4, walk=-1.2 if g.passing else 0.0)
    bristle = g.k(1.0, 1.0, 1.2, ready=1.7, strike=1.4)
    by = base - 13.2 + crouch
    # beyond the back: the ears and the crest's front on the crown, down to root, up to snort; lowered, then tossed up
    hy = by - 8.4 + g.k(0.0, 1.6, -0.8, ready=2.2, strike=-1.6) + (0.4 if g.walking and not g.passing else 0.0)
    hx = cx + step * 0.6
    perk = g.k(0.0, 0.0, 1.0, ready=-0.6, strike=-0.4)
    for s in (-1, 1):
        ear = Poly(lock(hx + s * 4.4, hy + 0.6, s * (6.2 + perk * 0.6), -(3.4 + perk * 1.8), 2.6, 0.3))
        mass(draw, ear, BOAR_DK, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.1)
    mass(draw, Poly(oval(hx, hy + 1.6, 7.2, 5.0)), BOAR, sh=(1.4, 1.4), hi=(0.8, 0.8))
    if g.strike:
        # the tusks tossed up either side of the crown, the blow beyond it
        for s in (-1, 1):
            def at(pts, s=s):
                return [(hx + s * u, hy + v) for (u, v) in pts]
            _boar_tusk(draw, at, (4.2, 0.6), (8.6, 0.0), (8.8, -4.8), 1.7)
        snap(draw, hx + 10.6, hy - 5.8, -70.0, r=2.6, col=(255, 248, 228))
    # the fore legs beyond, dark
    for s in (-1, 1):
        lift = 1.4 if step * s > 0 else 0.0
        cel(draw, Limb([(cx + s * 8.8, by + 3.0), (cx + s * 10.0, base - 2.2 - lift)], [2.7, 2.3]), BOAR_FAR, sh=None, lw=0.9)
        _boar_hoof(draw, cx + s * 10.0, base - 1.6 - lift, far=True, r=2.3)
    # the hind legs, nearest: short and stout under the hams; one kicking back as it paws, both braced in the charge
    for s in (-1, 1):
        lift = 1.6 if step * s < 0 else 0.0
        if g.ready and s < 0:
            lift = 3.0
        if g.strike:
            lift = 0.0
        fx = cx + s * g.k(6.2, ready=7.0, strike=7.4)
        cel(draw, Limb([(cx + s * 5.8, by + 3.0), (fx, base - 2.2 - lift)], [3.8, 3.1]), BOAR_DK, sh=(0.8, 0.0), lw=1.0)
        _boar_hoof(draw, fx, base - 1.6 - lift, r=3.0)
    # the crest: bristles standing along the spine where the back runs away over the shoulders, their roots under the rump
    crest = [lock(cx + u, by - 5.6 + abs(u) * 0.25, u * 0.45, -(9.4 - abs(u) * 0.8) * bristle, 2.2, 0.3) for u in (-4.6, -2.3, 0.0, 2.3, 4.6)]
    mass(draw, [Poly(c) for c in crest], BOAR_MANE, sh=None, hi=(0.6, 0.6), hi_tone=(96, 84, 108), lw=1.1)
    breath = g.breath * 0.4
    rump = [Poly(oval(cx, by, 12.4, 8.8 + breath)), Poly(oval(cx - 6.0, by + 2.8, 6.4, 6.6)), Poly(oval(cx + 6.0, by + 2.8, 6.4, 6.6))]
    saddle = Poly([(cx - 4.0, by - 14.0), (cx + 4.0, by - 14.0), (cx + 2.6, by - 3.6), (cx + 1.0, by - 0.6), (cx - 1.0, by - 0.6), (cx - 2.6, by - 3.6)])
    mass(draw, rump, BOAR, sh=(2.2, 2.0), hi=(1.2, 1.2), gloss=(cx - 6.0, by - 4.4, 3.6, 1.4), patches=[(saddle, BOAR_DK, shade(BOAR_DK, 0.8))])
    # the cleft between the hams, a short line low down (nothing round in the middle of the rump)
    stroke(draw, [(cx, by + 4.4), (cx, by + 8.6)], 0.9, ink(BOAR))
    # a few bristles of the crest lying down the middle of the back
    crest = [lock(cx + s * 0.6, by - 6.4 + i * 2.4, s * 2.4, -2.0 * bristle, 1.5, 0.3) for i in range(2) for s in (-1, 1)]
    mass(draw, [Poly(c) for c in crest], BOAR_MANE, sh=None, hi=None, lw=0.9)
    # the tail, off the top of the rump to one side, swinging, its black tuft at its end
    swing = g.k(0.0, 0.6, 1.2, ready=1.6, strike=-0.6, walk=step * 1.0)
    tail = _bez((cx + 1.0, by - 5.6), (cx + 6.0 + swing * 0.8, by - 8.4 - swing * 0.6), (cx + 7.6 + swing * 1.2, by - 2.4 - swing * 1.4), 5)
    (ax, ay), (ex, ey) = tail[-2], tail[-1]
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    mass(draw, [Limb(tail, [1.2, 1.1, 1.0, 0.9, 0.9, 0.8], cap=False), Poly(lock(ex - tx * 0.6, ey - ty * 0.6, tx * 3.8, ty * 3.8, 1.9, 0.3))],
         BOAR_MANE, sh=None, hi=None, lw=0.9)
    if g.ready:
        dust(draw, cx - 8.0, base - 0.4, k=0.4, col=(226, 210, 170))


def draw_mob_boar(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _boar_side(draw, g, cx, base, d)
    elif back:
        _boar_back(draw, g, cx, base)
    else:
        _boar_front(draw, g, cx, base)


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
