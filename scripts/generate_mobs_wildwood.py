#!/usr/bin/env python3
"""The mobs of the Wildwood's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, the Wild Boar, which is in generate_mobs_north.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, a family with the boar (animals of a forest, inked and shaded as it is) and none of them
it: where the boar is low, dark brown and bristled, these are a red deer under antlers, a violet
toadstool, a green toad and a teal shell.

- the Stag, of the old wood, quick and light: a slender red-brown deer on long dark legs, taller
  than the boar, a white throat and rump, a wide rack of pale antlers, a dark wet nose. It runs
  with its head down, the brow tines forward;
- the Sporeling, of the glades, quick and small: a toadstool that walks. A fat cream stalk on two
  stubby feet, two tiny arms, a big violet cap spotted cream (the glades' toadstools are red: it is
  not one of the scenery), two dark dots for a face under the brim, spores drifting off the cap;
- the Giant Toad, of the mire, slow and heavy: squat and as wide as its tile, olive over
  yellow-green flanks with dark blotches and warts, a mouth as wide as its head, a pale throat
  that swells as it comes, two amber eyes bulging on top with slit pupils, thick folded legs;
- the Snapping Turtle, of the lakes, slow and heavy: a domed deep-teal shell with three keels of
  knobs and moss on it, thick khaki legs with claws, a big head with a hooked beak (open as it
  comes) and a small mean eye, a spiked tail.

None has the roster's big eye (`ms_eye`): a deer's dark eye, two dots, an amber ball with a slit,
a yellow bead under a brow.

    python3 scripts/generate_mobs_wildwood.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, bez as _bez, blob, cel, clipped, creature_setup as _setup, generate_character, ink, lit,
    mix, shade, stroke, xform,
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


def _taper(n, w0, w1):
    """`n` half-widths from `w0` to `w1`, for a Limb that thins along its length."""
    return [w0 + (w1 - w0) * i / float(max(1, n - 1)) for i in range(n)]


def _face(pts, x, y, d, ang=0.0):
    """Points of a part authored facing right (+x forward, +y down), turned `ang` degrees nose
    down and set at (x, y) facing `d`: a head that nods is drawn once."""
    return xform(pts, x, y, ang if d > 0 else 180.0 - ang, 1.0, 1.0 if d > 0 else -1.0)


def _spots(spots, col, place=None):
    """Regions: an ellipse of `col` for each (x, y, rx, ry), through `place` if the mass they lie
    on has a frame of its own."""
    out = []
    for (x, y, a, b) in spots:
        pts = arc_pts(x, y, a, b, 0, 360, 10)[:-1]
        out.append((Poly(place(pts) if place else pts), col))
    return out


# ===================================================================
# STAG -- the old wood's mob: a slender red-brown deer on long dark legs, a white throat and rump,
# a wide rack of pale antlers, a dark wet nose
# ===================================================================

# Taller than the boar and half its width: long legs under a small barrel, a neck, a narrow head.
# Red where the boar is dull brown, so the two are told apart by colour before shape, and the
# things seen first are the pale ones: the antlers over it, the white of the throat head-on and
# of the rump from behind. Standing, the head is up; in the stride frames it is down and forward,
# the brow tines toward whoever it is running at.
STAG = (200, 104, 58)
STAG_DK = (150, 70, 54)
STAG_LEG = (82, 52, 54)
STAG_HOOF = (46, 34, 44)
STAG_WHITE = (252, 244, 226)
STAG_ANTLER = (242, 226, 182)
STAG_ANTLER_LINE = (146, 110, 84)
STAG_NOSE = (46, 32, 42)
STAG_EAR = (242, 188, 168)


def _stag_antler(draw, beams, far=False):
    """One antler: its beam and tines, each (points, half-width at its root, at its tip), as one
    mass. Lined in a tan, and lightly: bone this thin lined in the kit's ink is all line."""
    shapes = [Limb(p, _taper(len(p), w0, w1)) for (p, w0, w1) in beams]
    blob(draw, shapes, shade(STAG_ANTLER, 1.3) if far else STAG_ANTLER, sh=None if far else (0.5, 0.5),
         line_color=mix(STAG_ANTLER_LINE, STAG_LEG, 0.4) if far else STAG_ANTLER_LINE, lw=0.6)


def _stag_eye(draw, ex, ey, k=1.0):
    """A deer's eye: dark and round in a paler ring, one small light in it. Not the roster's."""
    Ell(ex, ey, 2.0 * k, 2.1 * k).draw(draw, fill=lit(STAG, 1.5))
    Ell(ex, ey, 1.35 * k, 1.55 * k).draw(draw, fill=STAG_NOSE)
    Ell(ex - 0.45 * k, ey - 0.55 * k, 0.5 * k, 0.5 * k).draw(draw, fill=(255, 255, 255))


def _stag_leg(draw, pts, w, hoof, near=True):
    cel(draw, Limb(pts, w), STAG_LEG if near else shade(STAG_LEG, 0.8), sh=(0.5, 0.0))
    cel(draw, Ell(hoof[0], hoof[1], 2.0, 1.45), STAG_HOOF if near else shade(STAG_HOOF, 0.5), sh=None)


def _stag_rack(draw, hx, hy, reach=1.0, far=False):
    """Both antlers seen head-on or from behind: each beam out from the crown and up, three tines
    standing on it. `reach` is how far out they spread."""
    for s in (-1, 1):
        beam = _bez((hx + s * 2.2, hy - 4.0), (hx + s * 12.6 * reach, hy - 3.6), (hx + s * 18.2 * reach, hy - 11.4), 6)
        _stag_antler(draw, [(beam, 1.6, 1.0),
                            ([(hx + s * 4.6 * reach, hy - 4.6), (hx + s * 4.2 * reach, hy - 10.4)], 1.3, 0.9),
                            ([(hx + s * 10.8 * reach, hy - 5.6), (hx + s * 10.0 * reach, hy - 12.8)], 1.3, 0.9),
                            ([(hx + s * 15.4 * reach, hy - 8.0), (hx + s * 14.0 * reach, hy - 13.6)], 1.2, 0.9)], far)


def _stag_side(draw, cx, base, d, step):
    # trotting in profile: a small barrel on long legs in diagonal pairs, the neck up and the head
    # level at a stand; striding, the neck goes out and the head down, antlers tipped forward
    low = 1.0 if step else 0.0
    bx = cx - d * 3.4
    if low:
        hx, hy, tilt, nmid = bx + d * 16.4, base - 23.6, 32.0, (bx + d * 12.6, base - 22.6)
    else:
        hx, hy, tilt, nmid = bx + d * 14.0, base - 28.2, 8.0, (bx + d * 11.0, base - 24.6)

    def head(pts):
        return _face(pts, hx, hy, d, tilt)

    cel(draw, Ell(bx - d * 13.2, base - 22.2 - step * 0.7, 2.4, 2.0), STAG_WHITE, sh=None)
    for near in (False, True):
        # the far pair stand a little ahead and higher up the screen, so all four show at a stand
        off, up = (0.0, 0.0) if near else (2.0, 0.8)
        for (lx, phase, hind) in ((6.4, 1.0, False), (-8.4, -1.0, True)):
            sw = step * phase * (1.0 if near else -1.0) * 4.2
            lift = 1.6 if sw < 0 else 0.0
            x0 = bx + d * (lx + off)
            x1 = x0 + d * sw
            fy = base - up - lift
            if hind:
                pts, w = [(x0, base - 15.6), (x0 - d * (2.4 - sw * 0.35), base - 8.2 - up), (x1 - d * 0.4, fy - 2.0)], [2.7, 1.75, 1.5]
            else:
                pts, w = [(x0, base - 15.6), (x0 + d * (sw * 0.45 + 0.3), base - 8.0 - up), (x1, fy - 2.0)], [2.3, 1.65, 1.5]
            _stag_leg(draw, pts, w, (x1 + d * 0.4, fy - 1.3), near)
    neck = Limb([(bx + d * 6.6, base - 20.4), nmid, (hx - d * 1.4, hy + 0.9)], [5.4, 3.8, 3.1])
    body = [Ell(bx, base - 18.2, 10.4, 5.4), Ell(bx + d * 6.4, base - 19.0, 5.9, 6.5), Ell(bx - d * 7.6, base - 18.8, 5.9, 6.3), neck]
    saddle = Poly([(bx - d * 22.0, base - 40.0), (bx + d * 7.0, base - 40.0), (bx + d * 6.0, base - 23.6), (bx + d * 1.0, base - 21.8), (bx - d * 6.0, base - 22.4),
                   (bx - d * 12.0, base - 21.0), (bx - d * 22.0, base - 20.0)])
    belly = Poly([(bx - d * 10.0, base - 15.2), (bx - d * 2.0, base - 14.6), (bx + d * 6.0, base - 15.4), (bx + d * 9.0, base - 16.6), (bx + d * 13.0, base - 12.0),
                  (bx - d * 12.0, base - 12.0)])
    rump = Poly(arc_pts(bx - d * 12.8, base - 19.4, 3.0, 4.6, 0, 360, 12)[:-1])
    if low:
        throat = Limb([(hx - d * 0.6, hy + 4.0), (bx + d * 14.2, base - 19.6), (bx + d * 11.8, base - 16.0)], [1.7, 2.6, 3.0])
    else:
        throat = Limb([(hx + d * 0.4, hy + 3.6), (bx + d * 13.6, base - 22.6), (bx + d * 11.8, base - 17.0)], [1.7, 2.5, 3.0])
    blob(draw, body, STAG, sh=(1.1, 1.1), regions=_marks(body, [(saddle, STAG_DK), (belly, STAG_WHITE), (rump, STAG_WHITE), (throat, STAG_WHITE)], (1.1, 1.1)))
    # the far ear and antler, behind the head: the antler a plain fork, a tone down, so the near
    # one is read against it and the two are not one thicket
    cel(draw, Poly(head([(0.6, -2.6), (-0.6, -6.6), (-2.6, -7.4), (-2.2, -1.6)])), shade(STAG_DK, 0.6), sh=None)
    _stag_antler(draw, [(head(_bez((2.2, -3.2), (-0.6, -7.0), (1.6, -12.0), 6)), 1.4, 0.9), (head([(1.4, -5.4), (5.6, -8.4)]), 1.2, 0.9)], far=True)
    skull = [Poly(head(arc_pts(0.0, 0.0, 4.5, 4.0, 0, 360, 16)[:-1])),
             Poly(head([(0.4, -3.4), (5.4, -2.0), (9.0, -0.3), (9.7, 1.5), (8.7, 3.2), (4.0, 3.9), (0.0, 3.8)]))]
    chin = Poly(head([(2.6, 2.3), (6.0, 2.0), (11.0, 2.2), (11.0, 6.0), (1.0, 6.0)]))
    blob(draw, skull, STAG, sh=(0.8, 0.8), regions=_marks(skull, [(chin, STAG_WHITE)], (0.8, 0.8)))
    nx, ny = head([(8.8, 0.7)])[0]
    Ell(nx, ny, 1.6, 1.7).draw(draw, fill=STAG_NOSE)
    Ell(nx - 0.5, ny - 0.6, 0.5, 0.5).draw(draw, fill=(214, 196, 204))
    ex, ey = head([(2.0, -0.7)])[0]
    _stag_eye(draw, ex, ey)
    stroke(draw, head([(0.2, -2.9), (3.8, -2.3)]), 0.8, STAG_DK)
    # the near ear, laid back, and the near antler: a beam up and back from the crown, a brow tine
    # forward over the face, two more off the beam
    cel(draw, Poly(head([(-2.0, -2.2), (-6.6, -4.6), (-8.4, -3.4), (-4.6, 0.4)])), STAG, sh=(0.5, 0.5))
    Poly(head([(-3.4, -1.9), (-6.4, -3.6), (-7.2, -3.0), (-4.8, -0.6)])).draw(draw, fill=STAG_EAR)
    beam = _bez((-0.8, -3.2), (-5.0, -7.0), (-3.4, -13.0), 7)
    _stag_antler(draw, [(head(beam), 1.45, 0.9), (head([(-1.8, -4.6), (3.2, -8.4)]), 1.25, 0.85), (head([(-3.6, -8.2), (1.0, -12.2)]), 1.25, 0.85),
                        (head([(-3.9, -10.4), (-7.6, -13.2)]), 1.2, 0.85)])


def draw_mob_stag(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    if d:
        _stag_side(draw, cx, base, d, step)
        return
    low = 1.0 if step else 0.0
    hx, hy = cx + step * 0.6, base - 26.6 + low * 3.0
    if back:
        # running away: the white rump and the hind legs nearest, the dark line of the back running
        # up over the shoulders to the head and the rack beyond them
        _stag_rack(draw, hx, hy - 1.2, 0.96)
        for s in (-1, 1):
            cel(draw, Poly([(hx + s * 3.6, hy - 2.8), (hx + s * 11.6, hy - 5.4), (hx + s * 12.4, hy - 3.6), (hx + s * 7.6, hy + 0.6)]), STAG_DK, sh=(0.5, 0.5))
        head = [Ell(hx, hy - 1.0, 5.2, 4.8)]
        cel(draw, Limb([(cx, base - 19.0), (hx, hy + 1.0)], [4.8, 3.8]), shade(STAG, 0.7), sh=(0.9, 0.6))
        blob(draw, head, STAG, sh=(0.9, 0.9), regions=_marks(head, [(Poly([(hx - 1.8, hy - 8.0), (hx + 1.8, hy - 8.0), (hx + 2.4, hy + 6.0), (hx - 2.4, hy + 6.0)]), STAG_DK)], (0.9, 0.9)))
        for s in (-1, 1):
            lift = 1.2 if step * s < 0 else 0.0
            _stag_leg(draw, [(cx + s * 4.4, base - 13.0), (cx + s * 4.6, base - 5.6 - lift)], [2.0, 1.5], (cx + s * 4.6, base - 4.6 - lift), False)
        cel(draw, Ell(cx, base - 19.4, 7.0, 6.0), shade(STAG, 0.7), sh=(1.0, 0.8))
        for s in (-1, 1):
            lift = 1.6 if step * s > 0 else 0.0
            _stag_leg(draw, [(cx + s * 5.2, base - 12.0), (cx + s * 5.8, base - 7.0), (cx + s * 5.4, base - 2.2 - lift)], [2.6, 1.8, 1.55],
                      (cx + s * 5.4, base - 1.3 - lift))
        rump = [Ell(cx, base - 16.4, 8.0, 7.0), Ell(cx - 4.2, base - 13.4, 4.4, 5.0), Ell(cx + 4.2, base - 13.4, 4.4, 5.0)]
        spine = Poly([(cx - 2.6, base - 26.0), (cx + 2.6, base - 26.0), (cx + 2.0, base - 19.6), (cx - 2.0, base - 19.6)])
        patch = Poly(arc_pts(cx, base - 13.6, 5.2, 5.4, 0, 360, 16)[:-1])
        blob(draw, rump, STAG, sh=(1.1, 1.1), regions=_marks(rump, [(spine, STAG_DK), (patch, STAG_WHITE)], (1.1, 1.1)))
        cel(draw, Limb([(cx, base - 19.0), (cx + step * 0.9, base - 13.4)], [2.0, 1.4]), STAG_DK, sh=(0.5, 0.4))
        return
    # coming at the camera: the head and the rack are most of it, the white of the throat under
    # the muzzle, a narrow chest on two dark forelegs, the haunches beyond and darker
    for s in (-1, 1):
        lift = 1.0 if step * s > 0 else 0.0
        _stag_leg(draw, [(cx + s * 6.6, base - 11.0), (cx + s * 7.2, base - 5.4 - lift)], [1.9, 1.5], (cx + s * 7.2, base - 4.4 - lift), False)
        cel(draw, Ell(cx + s * 5.4, base - 15.4, 4.4, 5.8), shade(STAG, 1.0), sh=(0.6, 0.6))
    for s in (-1, 1):
        fwd = step * s
        fy = base - (1.7 if fwd < 0 else 0.0)
        _stag_leg(draw, [(cx + s * 4.0, base - 12.0), (cx + s * 4.3, base - 6.6), (cx + s * 4.0, fy - 2.2)], [2.3, 1.7, 1.55], (cx + s * 4.0, fy - 1.3))
    chest = [Ell(cx, base - 16.6, 7.4, 7.0), Limb([(cx, base - 18.0), (hx, hy + 2.0)], [5.0, 4.4])]
    bib = Poly([(cx - 4.6, base - 26.0), (cx + 4.6, base - 26.0), (cx + 4.2, base - 16.0), (cx + 2.2, base - 12.4), (cx, base - 10.6), (cx - 2.2, base - 12.4),
                (cx - 4.2, base - 16.0)])
    blob(draw, chest, STAG, sh=(1.1, 1.0), regions=_marks(chest, [(bib, STAG_WHITE)], (1.1, 1.0)))
    _stag_rack(draw, hx, hy, 1.0)
    for s in (-1, 1):
        ear = Poly([(hx + s * 4.0, hy - 3.2), (hx + s * 11.4, hy - 6.4), (hx + s * 13.0, hy - 4.6), (hx + s * 8.4, hy + 0.6)])
        cel(draw, ear, STAG, sh=(0.5, 0.5))
        Poly([(hx + s * 6.2, hy - 3.2), (hx + s * 10.8, hy - 5.2), (hx + s * 11.4, hy - 4.4), (hx + s * 8.2, hy - 1.0)]).draw(draw, fill=STAG_EAR)
    skull = [Ell(hx, hy, 6.0, 5.2), Poly([(hx - 5.0, hy + 1.0), (hx + 5.0, hy + 1.0), (hx + 3.3, hy + 8.0), (hx + 1.6, hy + 9.7), (hx - 1.6, hy + 9.7), (hx - 3.3, hy + 8.0)])]
    blaze = Poly([(hx - 2.2, hy - 7.0), (hx + 2.2, hy - 7.0), (hx + 1.6, hy + 4.4), (hx - 1.6, hy + 4.4)])
    snout = Poly(arc_pts(hx, hy + 8.4, 4.6, 3.6, 0, 360, 14)[:-1])
    blob(draw, skull, STAG, sh=(0.9, 0.9), regions=_marks(skull, [(blaze, STAG_DK), (snout, STAG_WHITE)], (0.9, 0.9)))
    Ell(hx, hy + 7.4, 2.5, 1.8).draw(draw, fill=STAG_NOSE)
    Ell(hx - 0.8, hy + 6.9, 0.7, 0.5).draw(draw, fill=(214, 196, 204))
    for s in (-1, 1):
        _stag_eye(draw, hx + s * 4.1, hy + 0.2, 1.05)
        stroke(draw, [(hx + s * 5.9, hy - 2.6), (hx + s * 2.6, hy - 1.5)], 0.9, STAG_DK)


# ===================================================================
# SPORELING -- the glades' mob: a toadstool that walks. A fat cream stalk on stubby feet, a big
# violet cap spotted cream, two dark dots under its brim, spores drifting off it
# ===================================================================

# The glades' own toadstools are red with white spots and stand still: this one is violet, which
# is the one colour the wood has nowhere else, so it is never the scenery. It is all cap: the cap
# is the silhouette and half the height, and it rocks from side to side on the waddle. The face is
# two dots and nothing else, low on the stalk in the cap's shadow.
SPORE_CAP = (128, 76, 204)
SPORE_CAP_DK = (84, 50, 150)
SPORE_SPOT = (252, 238, 204)
SPORE_STALK = (248, 234, 204)
SPORE_FOOT = (224, 190, 146)
SPORE_EYE = (44, 30, 52)
SPORE_DUST = (240, 222, 255)

_SPORE_DOME = arc_pts(0.0, 0.0, 13.6, 12.6, 180, 360, 22) + arc_pts(0.0, 0.0, 13.6, 3.7, 0, 180, 14)[1:-1]
# spots on the cap, in its own frame (its brim's middle at 0, 0): head-on, from behind, and in
# profile facing +x
_SPORE_SPOTS = {
    "front": ((-7.0, -6.0, 3.2, 2.7), (2.6, -8.4, 3.6, 2.9), (9.4, -3.4, 2.5, 2.2), (-1.8, -0.8, 2.3, 1.7), (-11.4, -0.8, 1.6, 1.4)),
    "back": ((6.4, -6.6, 3.4, 2.8), (-3.4, -8.8, 3.2, 2.7), (-9.2, -3.0, 2.6, 2.2), (1.6, -1.2, 2.5, 1.7), (11.4, -0.6, 1.6, 1.4)),
    "side": ((-6.2, -6.2, 3.3, 2.8), (2.4, -9.0, 3.1, 2.6), (9.0, -3.8, 2.6, 2.2), (-1.0, -1.2, 2.4, 1.7)),
}
# spores, from the middle of the feet: standing, and on each stride (drifting up and off)
_SPORE_DUST_AT = (
    ((-12.4, -27.0, 1.45), (10.0, -30.4, 1.3), (15.8, -21.8, 1.4)),
    ((-14.2, -29.6, 1.4), (12.0, -32.8, 1.25), (17.6, -24.6, 1.3), (-3.6, -31.4, 1.25)),
    ((-12.4, -27.0, 1.45), (10.0, -30.4, 1.3), (15.8, -21.8, 1.4)),
    ((-11.0, -31.8, 1.3), (7.2, -33.4, 1.4), (16.8, -27.4, 1.25), (-16.2, -23.2, 1.25)),
)


def _spore_dust(draw, cx, base, frame, d=0):
    """In profile the spores are left behind it."""
    for (x, y, r) in _SPORE_DUST_AT[frame]:
        if d:
            x = -d * (abs(x) * 0.8 + 3.0)
        Ell(cx + x, base + y, r, r).draw(draw, fill=SPORE_DUST)


def draw_mob_sporeling(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    bx = cx + (d * 0.6 if d else step * 0.7)
    tilt = d * 9.0 + (0.0 if d else step * 6.0)
    kx, ky = bx + (d * 1.8 if d else step * 0.7), base - 15.6

    def place(pts):
        return xform(pts, kx, ky, tilt)

    def cap(which):
        spots = _SPORE_SPOTS[which]
        if d < 0:
            spots = [(-x, y, a, b) for (x, y, a, b) in spots]
        dome = Poly(place(_SPORE_DOME))
        gloss = (Poly(place(arc_pts(0.0, 0.0, 11.7, 10.7, 200, 250, 10) + arc_pts(0.0, 0.0, 9.8, 8.8, 250, 200, 10))), lit(SPORE_CAP, 1.5))
        cel(draw, dome, SPORE_CAP, sh=(1.5, 1.3),
            regions=_marks([dome], _spots(spots, SPORE_SPOT, place), (1.5, 1.3)) + [gloss, (_Band([dome], (0.0, -1.5)), SPORE_CAP_DK)])

    def stalk(lean):
        """The stalk: fat at the foot, its top under the cap `lean` further along."""
        left = _bez((bx - 5.2 + lean, base - 18.0), (bx - 9.0 + lean * 0.4, base - 8.4), (bx - 6.4, base - 3.4), 6)
        foot = _bez((bx - 6.4, base - 3.4), (bx, base - 0.8), (bx + 6.4, base - 3.4), 6)[1:]
        right = _bez((bx + 6.4, base - 3.4), (bx + 9.0 + lean * 0.4, base - 8.4), (bx + 5.2 + lean, base - 18.0), 6)[1:]
        body = Poly(left + foot + right)
        under = Poly([(bx - 12.0, base - 22.0), (bx + 12.0, base - 22.0), (bx + 12.0, base - 12.4 + d * 0.8), (bx - 12.0, base - 12.4 - d * 0.8)])
        cel(draw, body, SPORE_STALK, sh=(1.2, 0.9), regions=[(under, shade(SPORE_STALK, 1.1))])

    def eye(ex, ey, k=1.0):
        Ell(ex, ey, 1.5 * k, 1.9).draw(draw, fill=SPORE_EYE)
        Ell(ex - 0.4 * k, ey - 0.7, 0.5 * k, 0.5).draw(draw, fill=(255, 255, 255))

    if d:
        # waddling in profile: it leans into the run, the cap tipped forward over the face; one
        # arm out in front under the eye and one behind, swinging against each other
        asw = step * 1.9
        fsw = step * 3.4
        cel(draw, Limb([(bx + d * 5.6, base - 8.8), (bx + d * 10.6, base - 7.2 - asw)], [1.9, 1.6]), SPORE_STALK, sh=(0.5, 0.3))
        cel(draw, Limb([(bx - d * 5.0, base - 8.8), (bx - d * 9.6, base - 7.0 + asw)], [1.9, 1.6]), SPORE_STALK, sh=(0.5, 0.3))
        cel(draw, Ell(bx + d * (2.6 - fsw), base - 2.6 - (1.5 if step < 0 else 0.0), 3.4, 2.1), shade(SPORE_FOOT, 0.9), sh=None)
        stalk(d * 1.4)
        cel(draw, Ell(bx + d * (-1.2 + fsw), base - 1.9 - (1.5 if step > 0 else 0.0), 3.7, 2.3), SPORE_FOOT, sh=(0.0, 0.7))
        eye(bx + d * 4.6, base - 9.6, 1.1)
        cap("side")
        _spore_dust(draw, cx, base, frame, d)
        return
    for s in (-1, 1):
        sw = step * s * (-1.0 if back else 1.0)
        cel(draw, Limb([(bx + s * 6.0, base - 9.4), (bx + s * 10.4, base - 7.2 - sw * 1.8)], [1.9, 1.6]), SPORE_STALK, sh=(0.5, 0.3))
    for s in (-1, 1):
        lift = 1.5 if step * s > 0 else 0.0
        cel(draw, Ell(bx + s * 4.4, base - 1.9 - lift, 3.7, 2.3), SPORE_FOOT, sh=(0.0, 0.7))
    stalk(step * 0.5)
    if back:
        # from behind: no face, a scuff of earth low on the stalk
        for (x, y) in ((-2.6, -6.4), (1.8, -4.8)):
            Ell(bx + x, base + y, 1.5, 1.0).draw(draw, fill=shade(SPORE_STALK, 1.6))
    else:
        for s in (-1, 1):
            eye(bx + s * 3.1, base - 9.4)
    cap("back" if back else "front")
    _spore_dust(draw, cx, base, frame)


# ===================================================================
# GIANT TOAD -- the mire's mob: squat and as wide as its tile, olive over yellow-green, warty and
# blotched, a mouth as wide as its head, a pale throat that swells, amber eyes bulging on top
# ===================================================================

# Its ground is brown mud, with grass in patches: the back is an olive darker than either, the
# flanks and feet a yellow-green lighter than the mud, and what is seen first is neither: the pale
# throat, which swells to twice its size on every stride, and the two amber eyes. The roster's
# Chameleon is a slim bright-green lizard with a curled tail; this is a boulder with a mouth.
TOAD = (110, 134, 50)
TOAD_YG = (182, 200, 70)
TOAD_DK = (68, 86, 48)
TOAD_PALE = (248, 240, 188)
TOAD_EYE = (255, 184, 40)
TOAD_PUPIL = (40, 28, 40)
TOAD_MOUTH = (48, 54, 40)


def _toad_foot(draw, x, y, ang, col, k=1.0, flip=1.0, fan=2.8):
    """A webbed foot from its heel at (x, y): three fat toes fanned along `ang`, `fan` apart at
    their tips (seen from the side the fan is edge on)."""
    toes = [Limb(xform([(0.0, 0.0), (5.4, a)], x, y, ang, k, flip), [1.8 * k, 1.4 * k]) for a in (-fan, 0.0, fan)]
    blob(draw, [Poly(xform(arc_pts(1.0, 0.0, 2.8, 2.7, 0, 360, 10)[:-1], x, y, ang, k, flip))] + toes, col, sh=(0.5, 0.5))


def _toad_eye(draw, ex, ey, side, look=0.0, k=1.0):
    """An amber ball with a slit, a heavy lid over its top that comes down toward the other eye
    (in profile, toward the snout). `side` is which eye it is on screen."""
    ball = Ell(ex, ey, 3.9 * k, 3.7 * k)
    ball.draw(draw, fill=TOAD_EYE)

    def inside(layer):
        Ell(ex + look * 0.8, ey + 0.3, 1.0 * k, 2.9 * k).draw(layer, fill=TOAD_PUPIL)
        Ell(ex + look * 0.8 - 1.5 * k, ey - 0.9 * k, 0.75 * k, 0.75 * k).draw(layer, fill=(255, 255, 255))
        Poly([(ex - side * 4.4 * k, ey - 0.4 * k), (ex + side * 4.4 * k, ey - 2.4 * k), (ex + side * 4.4 * k, ey - 5.0 * k), (ex - side * 4.4 * k, ey - 5.0 * k)]).draw(
            layer, fill=TOAD)
        stroke(layer, [(ex - side * 4.4 * k, ey - 0.4 * k), (ex + side * 4.4 * k, ey - 2.4 * k)], 0.9, TOAD_DK)

    clipped(draw, ball, inside)
    ball.draw(draw, fill=None, outline=ink(TOAD), width=1.0)


def _toad_side(draw, cx, base, d, step):
    # lumbering in profile: sat back on its haunches, the head the highest thing but for the eye
    # on top of it, the back falling to the rump; one hand reaches and the hind foot follows, and
    # the throat swells under the jaw
    sw = abs(step)
    bx = cx - d * 0.6
    fsw = step * 2.6
    hsw = -step * 2.2

    def front(near):
        k = 1.0 if near else -1.0
        off = 0.0 if near else 2.6
        reach = fsw * k
        lift = 1.6 if reach > 0 else 0.0
        hand = (bx + d * (5.8 + off + reach), base - 3.5 - lift - (0.0 if near else 0.7))
        col = TOAD_YG if near else shade(TOAD_YG, 1.0)
        cel(draw, Limb([(bx + d * (4.0 + off), base - 12.4), (bx + d * (4.4 + off + reach * 0.5), base - 7.8), hand], [4.0, 3.5, 3.0]),
            TOAD if near else shade(TOAD, 0.9), sh=(0.8, 0.4))
        _toad_foot(draw, hand[0], hand[1] + 0.4, 12.0 if d > 0 else 168.0, col, 0.95, d, 1.3)

    def hind(near):
        k = 1.0 if near else -1.0
        off = 0.0 if near else 2.4
        slide = hsw * k
        lift = 1.2 if slide > 0 else 0.0
        up = 0.0 if near else 0.6
        heel = (bx - d * (17.2 - off), base - 4.0 - up)
        toe = (bx - d * (8.6 - off - slide), base - 3.0 - lift - up)
        col = TOAD_YG if near else shade(TOAD_YG, 1.0)
        cel(draw, Limb([heel, toe], [2.5, 2.3]), col, sh=(0.0, 0.6))
        _toad_foot(draw, toe[0], toe[1] + 0.3, 6.0 if d > 0 else 174.0, col, 0.95, d, 1.3)
        if near:
            thigh = Poly(_face(arc_pts(0.0, 0.0, 9.0, 7.0, 0, 360, 20)[:-1], bx - d * (10.6 - slide * 0.4), base - 9.4, d, 24.0))
            fold = Poly(_face([(-10.0, 1.6), (10.0, 4.6), (10.0, 9.0), (-10.0, 9.0)], bx - d * (10.6 - slide * 0.4), base - 9.4, d, 24.0))
            cel(draw, thigh, TOAD, sh=(1.0, 1.0), regions=_marks([thigh], [(fold, TOAD_YG)], (1.0, 1.0)))

    front(False)
    hind(False)
    body = [Ell(bx - d * 5.6, base - 12.0, 17.2, 10.6), Ell(bx + d * 10.0, base - 17.0, 11.6, 11.2), Ell(bx + d * 10.4, base - 27.0, 5.3, 4.9)]
    # the back's line: a wart or two standing on it
    body += [Ell(bx - d * 2.0, base - 22.6, 1.9, 1.5), Ell(bx - d * 10.5, base - 20.6, 1.8, 1.4), Ell(bx - d * 17.5, base - 17.2, 1.7, 1.4)]
    flank = Poly([(bx - d * 26.0, base - 9.4), (bx - d * 8.0, base - 12.0), (bx + d * 4.0, base - 11.6), (bx + d * 8.0, base - 13.4), (bx + d * 24.0, base - 15.6),
                  (bx + d * 24.0, base), (bx - d * 26.0, base)])
    belly = Poly([(bx - d * 26.0, base - 5.4), (bx - d * 6.0, base - 6.2), (bx + d * 5.0, base - 7.0), (bx + d * 9.0, base - 13.2), (bx + d * 24.0, base - 15.2),
                  (bx + d * 24.0, base), (bx - d * 26.0, base)])
    blots = _spots(((bx - d * 6.4, base - 19.0, 3.6, 2.4), (bx - d * 14.6, base - 14.8, 3.0, 2.4), (bx + d * 2.6, base - 22.6, 2.8, 2.0), (bx - d * 0.6, base - 15.8, 2.3, 1.7),
                    (bx + d * 15.0, base - 24.4, 2.4, 1.6)), TOAD_DK)
    warts = _spots(((bx - d * 10.4, base - 18.4, 1.2, 1.0), (bx - d * 19.0, base - 12.6, 1.2, 1.0), (bx + d * 6.2, base - 19.6, 1.2, 1.0)), TOAD_YG)
    blob(draw, body, TOAD, sh=(1.5, 1.3), regions=_marks(body, [(flank, TOAD_YG), (belly, TOAD_PALE)] + blots + warts, (1.5, 1.3)))
    # the throat: a pale bag under the jaw, blown up on the stride
    cel(draw, Ell(bx + d * (14.8 + sw * 0.4), base - 9.8 + sw * 0.6, 6.4 + sw * 2.2, 5.4 + sw * 2.4), TOAD_PALE, sh=(1.0, 1.0),
        hi=(0.9, 0.9) if sw else None, hi_tone=(255, 255, 240))
    stroke(draw, _bez((bx + d * 21.2, base - 17.2), (bx + d * 13.0, base - 13.4), (bx + d * 4.6, base - 15.0), 8) + [(bx + d * 3.6, base - 13.0)], 1.0, TOAD_MOUTH)
    Ell(bx + d * 19.4, base - 21.4, 0.8, 0.7).draw(draw, fill=TOAD_MOUTH)
    _toad_eye(draw, bx + d * 11.4, base - 27.2, -d, d, 1.0)
    hind(True)
    front(True)


def draw_mob_toad(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    if d:
        _toad_side(draw, cx, base, d, step)
        return
    sw = abs(step)
    bx = cx + step * 0.6
    body = [Ell(bx, base - 12.4, 18.6, 11.4), Ell(bx, base - 19.4, 14.6, 9.6), Ell(bx - 8.6, base - 27.2, 5.4, 5.0), Ell(bx + 8.6, base - 27.2, 5.4, 5.0)]
    if back:
        # from behind: the whole warty back, the eyes two bumps beyond it, the folded hind legs
        # nearest with their feet turned out
        for s in (-1, 1):
            cel(draw, Ell(bx + s * 17.6, base - 12.6, 4.6, 5.4), shade(TOAD, 0.9), sh=(0.6, 0.6))
        body += [Ell(bx - 12.6, base - 22.6, 1.8, 1.5), Ell(bx + 13.0, base - 22.2, 1.8, 1.5)]
        blots = _spots(((bx - 6.4, base - 19.6, 3.8, 2.8), (bx + 7.2, base - 17.0, 3.4, 2.6), (bx - 1.0, base - 12.4, 3.0, 2.2), (bx + 2.4, base - 24.2, 2.6, 1.8),
                        (bx - 12.6, base - 12.6, 2.6, 2.2), (bx + 13.6, base - 10.6, 2.4, 2.0)), TOAD_DK)
        warts = _spots(((bx - 0.6, base - 18.4, 1.3, 1.1), (bx + 3.6, base - 13.6, 1.2, 1.0), (bx - 9.0, base - 14.8, 1.2, 1.0), (bx + 10.6, base - 21.6, 1.2, 1.0),
                        (bx - 4.6, base - 25.0, 1.2, 1.0)), TOAD_YG)
        lids = _spots(((bx - 8.6, base - 28.4, 3.4, 2.4), (bx + 8.6, base - 28.4, 3.4, 2.4)), lit(TOAD, 0.8))
        low = Poly([(bx - 22.0, base - 7.4), (bx, base - 5.6), (bx + 22.0, base - 7.4), (bx + 22.0, base), (bx - 22.0, base)])
        blob(draw, body, TOAD, sh=(1.5, 1.3), regions=_marks(body, [(low, TOAD_YG)] + lids + blots + warts, (1.5, 1.3)))
        for s in (-1, 1):
            push = step * s
            lift = 1.3 if push > 0 else 0.0
            thigh = Poly(xform(arc_pts(0.0, 0.0, 7.0, 8.0, 0, 360, 18)[:-1], bx + s * 14.2, base - 8.6 - lift * 0.5, s * 14.0))
            fold = Poly([(bx + s * 6.0, base - 4.6), (bx + s * 24.0, base - 6.4), (bx + s * 24.0, base), (bx + s * 6.0, base)])
            cel(draw, thigh, TOAD, sh=(1.0, 1.0), regions=_marks([thigh], [(fold, TOAD_YG)], (1.0, 1.0)))
            _toad_foot(draw, cx + s * (15.0 + (0.8 if push < 0 else 0.0)), base - 5.7 - lift, 90.0 - s * 58.0, TOAD_YG, 1.0, s)
        return
    # head-on: the head is the whole front of it. The mouth runs from one side to the other under
    # the eyes, the throat hangs pale under the mouth and blows up on the stride, the hands are
    # planted either side of it and the knees of the folded hind legs stand out past them
    for s in (-1, 1):
        _toad_foot(draw, cx + s * 17.6, base - 5.8, 90.0 - s * 50.0, shade(TOAD_YG, 0.8), 0.85, s)
        cel(draw, Ell(bx + s * 16.8, base - 9.8, 6.0, 7.6), shade(TOAD, 0.8), sh=(0.8, 0.8))
    brow = _spots(((bx, base - 25.0, 3.0, 1.9), (bx - 14.0, base - 17.4, 2.6, 2.0), (bx + 14.4, base - 17.0, 2.4, 1.9)), TOAD_DK)
    warts = _spots(((bx - 3.6, base - 21.6, 1.2, 1.0), (bx + 4.2, base - 22.2, 1.2, 1.0), (bx - 15.6, base - 12.6, 1.2, 1.0), (bx + 16.0, base - 12.2, 1.2, 1.0)), TOAD_YG)
    jaw = Poly(_bez((bx - 19.0, base - 14.6), (bx, base - 17.6), (bx + 19.0, base - 14.6), 10) + [(bx + 24.0, base - 14.0), (bx + 24.0, base), (bx - 24.0, base), (bx - 24.0, base - 14.0)])
    blob(draw, body, TOAD, sh=(1.5, 1.3), regions=_marks(body, [(jaw, TOAD_YG)] + brow + warts, (1.5, 1.3)))
    for s in (-1, 1):
        fwd = step * s
        lift = 1.6 if fwd > 0 else 0.0
        hand = (bx + s * 13.4, base - 7.2 - lift)
        cel(draw, Limb([(bx + s * 12.6, base - 13.6), (bx + s * 15.6, base - 10.2), hand], [3.7, 3.5, 3.1]), TOAD, sh=(0.8, 0.5))
        _toad_foot(draw, hand[0], hand[1] + 0.3, 90.0 - s * 30.0, TOAD_YG, 1.0, s)
    cel(draw, Ell(bx, base - 11.2 + sw * 2.6, 10.6 + sw * 2.6, 5.4 + sw * 2.8), TOAD_PALE, sh=(1.0, 1.1), hi=(0.9, 0.9) if sw else None, hi_tone=(255, 255, 240))
    stroke(draw, [(bx - 16.6, base - 13.6)] + _bez((bx - 15.6, base - 15.4), (bx, base - 18.0), (bx + 15.6, base - 15.4), 10) + [(bx + 16.6, base - 13.6)], 1.1, TOAD_MOUTH)
    for s in (-1, 1):
        Ell(bx + s * 2.0, base - 20.4, 0.75, 0.65).draw(draw, fill=TOAD_MOUTH)
        _toad_eye(draw, bx + s * 8.6, base - 27.4, s)


# ===================================================================
# SNAPPING TURTLE -- the lakes' mob: a domed deep-teal shell, three keels of knobs and moss on it,
# thick khaki legs with claws, a big head with a hooked beak, a spiked tail
# ===================================================================

# It stands on grass and on the pale sand at the water, so the shell is a teal darker than either
# and the skin a khaki between them. Low and as wide as its tile: the shell is most of it, and the
# three rows of knobs are what make it a snapper's and not a helmet. Its head is as big as the
# boar's, on a neck that comes out as it walks, the beak open.
TURT = (44, 88, 98)
TURT_LT = (112, 166, 152)
TURT_DK = (34, 62, 82)
TURT_MOSS = (150, 192, 66)
TURT_SKIN = (156, 140, 92)
TURT_SKIN_DK = (112, 96, 80)
TURT_PALE = (244, 228, 170)
TURT_BEAK = (236, 204, 122)
TURT_EYE = (255, 216, 72)
TURT_CLAW = (252, 246, 226)
TURT_MOUTH = (150, 50, 62)
TURT_LASH = (44, 34, 44)


def _turtle_knob(draw, x, y, w, h, lean=0.0):
    """One knob of a keel: a blunt peak standing on the shell at (x, y), lit on its left."""
    pts = [(x - w, y + 0.5), (x - w * 0.4 + lean, y - h * 0.82), (x + lean, y - h), (x + w * 0.45 + lean, y - h * 0.74), (x + w, y + 0.5)]
    cel(draw, Poly(pts), TURT_LT, sh=(0.8, 0.3), tone=shade(TURT_LT, 1.6), line_color=TURT_DK, lw=0.7)


def _turtle_claws(draw, x, y, pts):
    """Claws on a foot at (x, y): each of `pts` is (root offset, tip offset). Drawn over the foot,
    without a line: a claw this thin would be all line."""
    for (rx, ry), (tx, ty) in pts:
        nx, ny = -(ty - ry), tx - rx
        ln = math.hypot(nx, ny) or 1.0
        nx, ny = nx / ln * 1.0, ny / ln * 1.0
        Poly([(x + rx + nx, y + ry + ny), (x + rx - nx, y + ry - ny), (x + tx, y + ty)]).draw(draw, fill=TURT_CLAW)


def _turtle_leg(draw, pts, w, near=True):
    """A thick leg, two scales across its shin."""
    fx, fy = pts[-1]
    cel(draw, Limb(pts, w), TURT_SKIN if near else shade(TURT_SKIN, 0.9), sh=(0.9, 0.5))
    for t in (0.4, 0.75):
        mx, my = pts[-2][0] + (fx - pts[-2][0]) * t, pts[-2][1] + (fy - pts[-2][1]) * t
        stroke(draw, [(mx - 1.6, my - 0.2), (mx + 1.4, my + 0.2)], 0.7, TURT_SKIN_DK if near else shade(TURT_SKIN_DK, 0.8))


def _turtle_eye(draw, ex, ey, side, k=1.0):
    """A small mean eye: a yellow bead, a dot in it, a dark brow down toward the beak (`side` is
    the way the beak is from it)."""
    Ell(ex, ey, 1.6 * k, 1.4 * k).draw(draw, fill=TURT_EYE)
    Ell(ex + side * 0.3 * k, ey + 0.1, 0.75 * k, 0.85 * k).draw(draw, fill=TURT_LASH)
    Poly([(ex + side * 2.7 * k, ey - 0.2 * k), (ex - side * 2.5 * k, ey - 2.0 * k), (ex - side * 2.3 * k, ey - 3.2 * k), (ex + side * 3.0 * k, ey - 1.6 * k)]).draw(
        draw, fill=TURT_LASH)


def _turtle_tail(draw, tail, spikes, up=(0.0, -1.0)):
    """The tail along `tail`, thinning to its tip, a knob of the shell's standing on it at each
    of the points in `spikes`."""
    cel(draw, Limb(tail, _taper(len(tail), 3.2, 1.2)), TURT_SKIN, sh=(0.6, 0.6))
    for i, t in enumerate(spikes):
        px, py = tail[t]
        k = 1.0 - i * 0.14
        _turtle_knob(draw, px + up[0] * 1.0, py + up[1] * 1.2, 1.9 * k, 2.6 * k)


def _turtle_side(draw, cx, base, d, step):
    # trudging in profile: the dome and its knobs, a leg under each end, the tail dragging behind
    # and the head out in front on its neck: further out, and the beak open, on the stride
    out = abs(step)
    sx, sy = cx - d * 5.2, base - 8.6
    hx, hy = cx + d * (13.8 + out * 1.2), base - 11.8 - out * 0.8
    tilt = -7.0 * out
    gape = 26.0 * out

    def head(pts):
        return _face(pts, hx, hy, d, tilt)

    def jaw(pts):
        return head(xform(pts, -1.6, 1.4, gape))

    _turtle_tail(draw, _bez((sx - d * 9.6, base - 6.8), (sx - d * 14.8, base - 5.6 + step * 0.6), (sx - d * 17.8, base - 2.6 - out * 1.0), 6), (2, 3, 4))

    def leg(lx, phase, near):
        k = 1.0 if near else -1.0
        off, up = (0.0, 0.0) if near else (2.6, 0.7)
        sw = step * phase * k * 2.6
        lift = 1.4 if sw > 0 else 0.0
        x0 = sx + d * (lx + off)
        fx, fy = x0 + d * (0.8 + sw), base - 3.6 - up - lift
        _turtle_leg(draw, [(x0, base - 9.0), (fx, fy)], [4.0, 3.5], near)
        if near:
            _turtle_claws(draw, fx, fy, [((d * (2.4 - c * 1.7), 1.6 + c * 0.5), (d * (5.0 - c * 1.9), 3.5 + c * 0.2)) for c in (0, 1, 2)])

    leg(7.6, 1.0, False)
    leg(-9.4, -1.0, False)
    # the neck, from under the shell's lip
    cel(draw, Limb([(sx + d * 9.0, base - 9.4), (hx - d * 2.4, hy + 0.8)], [4.8, 4.1]), shade(TURT_SKIN, 0.5), sh=(0.9, 0.9), tone=TURT_SKIN_DK)
    # the plastron: the pale underside between the legs
    cel(draw, Poly([(sx - d * 12.0, base - 8.0), (sx + d * 11.6, base - 8.0), (sx + d * 10.0, base - 4.4), (sx - d * 10.4, base - 4.4)]), TURT_PALE, sh=(0.0, 1.2))
    leg(7.6, 1.0, True)
    leg(-9.4, -1.0, True)
    dome = Poly(arc_pts(sx, sy, 14.6, 15.2, 180, 360, 24) + arc_pts(sx, sy, 14.6, 3.2, 0, 180, 14)[1:-1])
    moss = _spots(((sx - d * 6.4, sy - 10.8, 4.0, 2.2), (sx - d * 9.4, sy - 8.6, 2.6, 1.8), (sx + d * 5.4, sy - 1.0, 3.0, 1.3), (sx + d * 8.4, sy - 1.9, 1.9, 1.2)), TURT_MOSS)
    rim = (_Band([dome], (0.0, -2.2)), TURT_DK)
    cel(draw, dome, TURT, sh=(1.5, 1.4), regions=_marks([dome], moss, (1.5, 1.4)) + [rim])
    # the rim's scutes, and the near keel halfway up the side
    for k in (-8.6, -3.0, 2.8, 8.4):
        stroke(draw, [(sx + d * k, sy + 0.6), (sx + d * k * 1.02, sy + 2.6)], 0.7, TURT)
    for (k, y, w, h) in ((-8.4, -5.0, 2.5, 2.7), (-2.6, -7.0, 2.8, 3.1), (3.6, -6.6, 2.7, 3.0), (9.2, -4.2, 2.3, 2.5)):
        _turtle_knob(draw, sx + d * k, sy + y, w, h, -d * 0.6)
    # the top keel, on the dome's own line
    for k in (-9.8, -4.0, 2.0, 8.0):
        y = sy - 15.2 * math.sqrt(1.0 - (k / 14.6) ** 2)
        _turtle_knob(draw, sx + d * k, y + 0.9, 2.6, 3.2, -d * 0.7)
    # the head: the open mouth first, then the jaw that drops, then the skull and its hooked beak
    if gape:
        Poly(head([(-1.0, 0.6), (6.6, 0.6)]) + jaw([(5.6, 1.6), (0.0, 2.2)])).draw(draw, fill=TURT_MOUTH)
    cel(draw, Poly(jaw([(-2.6, 0.6), (5.8, 0.9), (5.2, 3.2), (1.0, 4.4), (-3.0, 3.6)])), TURT_PALE, sh=(0.0, 0.9))
    skull = [Poly(head(arc_pts(0.0, -0.4, 5.5, 4.7, 0, 360, 18)[:-1])), Poly(head([(1.0, -4.6), (6.0, -3.4), (8.3, -0.8), (8.1, 2.9), (6.6, 1.0), (1.0, 1.3)]))]
    beak = Poly(head([(5.0, -6.0), (10.0, -6.0), (10.0, 4.0), (5.8, 4.0), (5.4, 0.4)]))
    blob(draw, skull, TURT_SKIN, sh=(0.9, 0.9), regions=_marks(skull, [(beak, TURT_BEAK)], (0.9, 0.9)))
    nx, ny = head([(7.2, -1.9)])[0]
    Ell(nx, ny, 0.6, 0.55).draw(draw, fill=TURT_SKIN_DK)
    ex, ey = head([(2.8, -1.4)])[0]
    _turtle_eye(draw, ex, ey, d, 0.85)


def draw_mob_turtle(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    if d:
        _turtle_side(draw, cx, base, d, step)
        return
    out = abs(step)
    rock = step * 2.0
    sx, sy = cx - step * 0.5, base - 11.6

    def place(pts):
        return xform(pts, sx, sy, rock)

    def shell(moss):
        dome = Poly(place(arc_pts(0.0, 0.0, 19.4, 15.2, 180, 360, 26) + arc_pts(0.0, 0.0, 19.4, 5.0, 0, 180, 16)[1:-1]))
        rim = (_Band([dome], (0.0, -2.2)), TURT_DK)
        cel(draw, dome, TURT, sh=(1.6, 1.5), regions=_marks([dome], _spots(moss, TURT_MOSS, place), (1.6, 1.5)) + [rim])
        for k in (-13.6, -7.0, 0.0, 7.0, 13.6):
            y = 5.0 * math.sqrt(1.0 - (k / 19.4) ** 2)
            stroke(draw, place([(k, y - 2.0), (k * 1.03, y)]), 0.7, TURT)

    def knob(u, v, w, h, lean=0.0):
        x, y = place([(u, v)])[0]
        _turtle_knob(draw, x, y, w, h, lean)

    def leg(s, lift, back_leg):
        fx, fy = cx + s * 18.0, base - 3.7 - lift
        _turtle_leg(draw, [(cx + s * 11.0, base - 8.8), (cx + s * 16.8, base - 6.8), (fx, fy)], [4.3, 4.1, 3.6])
        if not back_leg:
            _turtle_claws(draw, fx, fy, [((s * c * 2.1 + s * 0.4, 1.2), (s * c * 2.5 + s * 0.8, 4.3)) for c in (-1, 0, 1)])

    if back:
        # walking away: the whole shell, its three keels running up it and closing toward the far
        # end, the hind legs out either side and the spiked tail swept round on the ground behind
        for s in (-1, 1):
            cel(draw, Ell(sx + s * 19.0, base - 11.8, 3.6, 4.2), shade(TURT_SKIN, 1.0), sh=(0.6, 0.6))
        for s in (-1, 1):
            leg(s, 1.4 if step * s > 0 else 0.0, True)
        shell(((-8.4, -9.4, 4.2, 2.4), (-11.4, -6.6, 2.8, 1.9), (9.6, -3.4, 3.4, 1.9)))
        for (u, v, w, h) in ((0.0, -13.4, 2.2, 2.6), (0.0, -8.6, 2.7, 3.1), (0.0, -3.0, 3.2, 3.6)):
            knob(u, v, w, h)
        for s in (-1, 1):
            for (u, v, w, h) in ((6.8, -10.2, 2.0, 2.3), (9.8, -5.2, 2.4, 2.7), (12.6, 0.6, 2.7, 3.0)):
                knob(s * u, v, w, h, s * 0.5)
        tip = {0.0: (6.6, -1.4), 1.0: (9.0, -2.8), -1.0: (3.4, -1.0)}[step]
        _turtle_tail(draw, _bez((cx - 0.8, base - 7.4), (cx - 0.4, base - 0.2), (cx + tip[0], base + tip[1]), 7), (2, 4))
        return
    # coming at the camera: the dome behind and over everything, its middle keel running down to
    # the lip; under the lip the big head, low and nearest, wide and flat with the beak's hook in
    # the middle of its mouth; the forelegs out to the tile's edges, claws forward
    shell(((-9.4, -9.0, 4.0, 2.3), (-12.2, -6.4, 2.6, 1.8), (10.4, -8.6, 3.0, 1.8)))
    for (u, v, w, h) in ((0.0, -13.6, 2.3, 2.7), (0.0, -8.4, 3.0, 3.4)):
        knob(u, v, w, h)
    for s in (-1, 1):
        for (u, v, w, h) in ((7.6, -10.6, 2.0, 2.4), (11.0, -5.4, 2.5, 2.9), (14.4, 0.0, 2.8, 3.1)):
            knob(s * u, v, w, h, s * 0.5)
    for s in (-1, 1):
        fwd = step * s
        leg(s, 1.5 if fwd > 0 else 0.0, False)
    hx, hy = cx + step * 0.7, base - 10.4 - out * 0.6
    drop = out * 2.8
    cel(draw, Ell(hx, hy - 2.0, 6.4, 5.0), shade(TURT_SKIN, 0.6), sh=None)
    # the lower jaw, dropped on the stride with the mouth dark behind it; then the skull, a wide
    # wedge whose lower edge is the mouth; then the beak down the middle of it, a horn kite that
    # ends in the hook, hanging over the jaw
    if drop:
        cel(draw, Poly([(hx - 6.0, hy + 1.8), (hx + 6.0, hy + 1.8), (hx + 4.2, hy + 4.6 + drop), (hx - 4.2, hy + 4.6 + drop)]), TURT_MOUTH, sh=None)
    chin = _bez((hx - 6.4, hy + 2.6 + drop * 0.5), (hx, hy + 7.6 + drop * 1.5), (hx + 6.4, hy + 2.6 + drop * 0.5), 8)
    cel(draw, Poly(chin + [(hx + 6.4, hy + 0.6), (hx - 6.4, hy + 0.6)]), mix(TURT_PALE, TURT_SKIN, 0.35), sh=(0.0, 0.8))
    skull = Poly(arc_pts(hx, hy - 0.4, 8.0, 5.8, 180, 360, 14) + [(hx + 7.4, hy + 2.0), (hx + 2.8, hy + 2.8), (hx, hy + 4.0), (hx - 2.8, hy + 2.8), (hx - 7.4, hy + 2.0)])
    cel(draw, skull, TURT_SKIN, sh=(1.0, 0.9))
    beak = Poly([(hx, hy - 3.0), (hx + 2.2, hy - 0.6), (hx + 3.2, hy + 2.6), (hx + 1.3, hy + 5.0), (hx, hy + 8.0), (hx - 1.3, hy + 5.0), (hx - 3.2, hy + 2.6), (hx - 2.2, hy - 0.6)])
    cel(draw, beak, TURT_BEAK, sh=(1.1, 0.2), lw=0.8)
    for s in (-1, 1):
        _turtle_eye(draw, hx + s * 5.2, hy - 1.2, -s, 0.9)


MOB_WILDWOOD_DRAW_FUNCTIONS = {
    'mob_stag': draw_mob_stag,
    'mob_sporeling': draw_mob_sporeling,
    'mob_toad': draw_mob_toad,
    'mob_turtle': draw_mob_turtle,
}


def main():
    for name, draw_func in MOB_WILDWOOD_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
