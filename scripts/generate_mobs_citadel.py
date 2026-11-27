#!/usr/bin/env python3
"""The mobs of the Citadel's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, the farmland's and the heath's, beside the zone's own Giant Rat (generate_mobs_middle.py):

- the Scarecrow, slow and heavy, in the wheat: a scarecrow come down off its pole and still lashed
  to its crossbar, as tall as the frame and as wide as its tile. A sack for a head, two holes with
  an ember in each and a stitched mouth, under a battered hat; a patched blue coat, straw bursting
  from its cuffs, its collar and its boots; stick legs it lurches along on;
- the Goose, quick and light, in the pastures: a big white farm goose with its neck stretched low
  and forward, hissing, the orange beak open on a pink tongue, wings half raised, orange feet;
- the Badger, quick and light, in the woodlots: low, wide and long. A grizzled silver back over
  black legs and a black underside, a white head with a black stripe through each small hot eye,
  round white-tipped ears, long pale claws;
- the Ogre, slow and heavy, on the heath: a fat grey-green brute, a small bald head sunk between
  huge shoulders, a heavy brow over two small mean eyes, an underbite with two tusks, ears like
  jug handles, a belly over a belt of hides, arms to its knees and a tree limb over its shoulder.

None of the four has the roster's big eye (`ms_eye`): two holes with a light in them, a bird's
ringed bead, two hot points in a stripe, two mean dots under a brow.

    python3 scripts/generate_mobs_citadel.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    TOOTH, Ell, Limb, Poly, RRect, arc_pts, bez as _bez, blob, cel, creature_setup as _setup,
    generate_character, ink, lit, mix, rot_pts as _rot, shade, stroke, xform,
)

# No bob from the kit, which lifts the feet with the body: the two that lumber are too heavy to
# bounce, and the two that run keep their feet on the ground under a body that rises.
STILL = (0, 0, 0, 0)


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


def _marks(shapes, marks, sh=(1.2, 1.2), tone=None):
    """Regions for a mass of `shapes` shaded by `sh`: each (shape, colour) marking on it, and that
    colour's own shadow tone where the mass's shadow band crosses it (a region is laid flat over
    the shading, so a marking on the shadow side would otherwise come out unshaded)."""
    out = []
    for mark, col in marks:
        out += [(mark, col), (_MarkShade(shapes, sh, mark), tone(col) if tone else shade(col))]
    return out


def _tuft(x, y, dx, dy, w):
    """A lock of fur, a feather's tip or a straw: a spike rooted at (x, y), `w` either side of it,
    its point at (x + dx, y + dy). One of a mass's shapes, so its edge is ragged and its line unbroken."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)])


def _pose(px, py, ang, d=1.0):
    """Local points to the page, for a body that leans as one piece: u to the right (forward, in
    profile: it is multiplied by `d`), v down, both from the pivot (px, py), turned `ang` degrees
    about it."""

    def at(pts):
        return xform([(u * d, v) for (u, v) in pts], px, py, ang)

    return at


# ===================================================================
# SCARECROW -- the wheat fields' mob: a scarecrow come down off its pole, still lashed to the
# crossbar through its sleeves. A sack head under a battered hat, a patched blue coat, straw at
# every opening, stick legs
# ===================================================================

# Slow and heavy, and upright, so it is built to be nobody's character: over four heads tall under
# its hat, the head a small sack, the arms straight out along a bar as wide as the tile. It stands
# in gold wheat, on green grass and on brown ploughland, so the coat is the one colour none of
# them is, a deep blue, the hat and the boots near black, the legs maroon; the straw and the sack
# are the field's own colours and are kept small, at the coat's edges. It lurches: the whole cross
# of it tips over the planted foot as the other swings round stiff.
SC_HAT = (92, 64, 66)
SC_BAND = (192, 62, 58)
SC_SACK = (226, 194, 136)
SC_HOLE = (56, 34, 46)
SC_EMBER = (255, 146, 36)
SC_EMBER_HOT = (255, 240, 156)
SC_COAT = (56, 80, 156)
SC_PATCH = (176, 58, 76)
SC_CLOTH = (214, 180, 124)
SC_STRAW = (252, 216, 92)
SC_ROPE = (238, 224, 184)
SC_WOOD = (150, 104, 72)
SC_LEG = (128, 66, 80)
SC_BOOT = (70, 52, 62)


def _sc_bunch(u, v, du, dv, w0, w1):
    """A bunch of straw from (u, v) to (u + du, v + dv), `w0` either side of its root and `w1` of
    its end, which is cut ragged: three points and the two notches between them."""
    ln = math.hypot(du, dv) or 1.0
    tx, ty = du / ln, dv / ln
    nx, ny = -ty, tx
    pts = [(u + nx * w0, v + ny * w0)]
    for i, (t, back) in enumerate(((1.0, 0.6), (0.5, 2.4), (0.05, -0.6), (-0.45, 2.2), (-1.0, 0.2))):
        pts.append((u + du + nx * w1 * t - tx * back, v + dv + ny * w1 * t - ty * back))
    pts.append((u - nx * w0, v - ny * w0))
    return pts


def _sc_straw(draw, at, bunches, col=SC_STRAW):
    """Straw bursting out of a cuff, a collar, a boot: `bunches` of it (`_sc_bunch`'s arguments) as
    one mass, lined lighter than the kit would line it. Drawn as spikes it was all line, and brown."""
    shapes = [Poly(at(_sc_bunch(*b))) for b in bunches]
    blob(draw, shapes, col, sh=(0.8, 0.8), lw=0.7, line_color=mix(ink(col), col, 0.25))
    for (u, v, du, dv, w0, w1) in bunches:
        stroke(draw, at([(u + du * 0.25, v + dv * 0.25), (u + du * 0.72, v + dv * 0.72)]), 0.6, shade(col, 2.2))


def _sc_hat(draw, at, u, v, rx=13.0, crown=7.2, dip=0.0):
    """The hat, the middle of its brim at (u, v): a wide brim that hangs on one side with a bite out
    of its front edge, a low dented crown, a red band. `dip` tips the brim (in profile, down at the front)."""
    brim = []
    for i in range(28):
        a = 2.0 * math.pi * i / 28.0
        x, y = rx * math.cos(a), 3.0 * math.sin(a) + 1.5 * max(0.0, math.cos(a)) ** 2
        if i == 9:
            x, y = x * 0.92, y - 2.0
        brim.append((u + x, v + y))
    brim = _rot(brim, u, v, dip)
    cel(draw, Poly(at(brim)), SC_HAT, sh=(1.0, 0.8))
    c = crown
    top = [(-c, -0.4), (-c * 0.94, -5.0), (-c * 0.64, -7.8), (-c * 0.17, -8.2), (c * 0.11, -6.8), (c * 0.44, -8.1), (c * 0.83, -6.8),
           (c * 0.97, -4.2), (c * 1.03, -0.4)] + arc_pts(0.0, -0.4, c, 1.5, 0, 180, 8)[1:-1]
    band = [(-c - 1.0, -3.4), (c + 2.0, -3.4), (c + 2.0, 2.0), (-c - 1.0, 2.0)]
    crown_shape = Poly(at([(u + x, v + y) for (x, y) in top]))
    cel(draw, crown_shape, SC_HAT, sh=(1.2, 1.0),
        regions=_marks([crown_shape], [(Poly(at([(u + x, v + y) for (x, y) in band])), SC_BAND)], (1.2, 1.0)))


def _sc_hole(draw, at, pts, glow=1.0):
    """An eye: a hole torn in the sack, and the ember alight in it."""
    Poly(at(pts)).draw(draw, fill=SC_HOLE)
    u = sum(p[0] for p in pts) / len(pts)
    v = sum(p[1] for p in pts) / len(pts)
    (ex, ey), = at([(u, v + 0.3)])
    Ell(ex, ey, 1.15 * glow, 1.15 * glow).draw(draw, fill=SC_EMBER)
    Ell(ex, ey - 0.1, 0.5 * glow, 0.5 * glow).draw(draw, fill=SC_EMBER_HOT)


def _sc_stitches(draw, at, pts, every=1, drop=1.3, col=SC_HOLE):
    """A stitched seam through `pts`: the cut, and a stitch across it at every point."""
    stroke(draw, at(pts), 0.9, col)
    for (x, y) in pts[::every]:
        stroke(draw, at([(x - 0.3, y - drop), (x + 0.3, y + drop)]), 0.7, col)


def _sc_head(draw, at, u, v, d, back):
    """The head: a sack stuffed square, tied at the neck with rope, its mouth a frill under the knot.
    Head-on two torn holes, one bigger, and a crooked stitched mouth; from behind the sack's seam."""
    w0, w1 = (7.6, 7.6) if not d else (6.8, 7.4)
    sack = [Poly(at(RRect(u - w0, v - 7.2, u + w1, v + 5.8, 4.8).pts)),
            Poly(at([(u - 4.4, v + 4.0), (u + 4.4, v + 4.0), (u + 3.4, v + 7.2), (u + 5.6, v + 9.6), (u + 3.0, v + 8.8), (u + 1.0, v + 10.2),
                     (u - 1.2, v + 8.8), (u - 3.2, v + 10.0), (u - 5.6, v + 9.4), (u - 3.4, v + 7.2)]))]
    blob(draw, sack, SC_SACK, sh=(1.3, 1.1))
    cel(draw, Limb(at([(u - 3.5, v + 6.9), (u + 3.5, v + 6.9)]), 1.0, cap0=True), SC_ROPE, sh=None, lw=0.6)
    seam = shade(SC_SACK, 2.2)
    if d:
        _sc_hole(draw, at, [(u + 2.2, v - 2.6), (u + 5.4, v - 1.6), (u + 4.8, v + 2.0), (u + 2.6, v + 2.2)])
        _sc_stitches(draw, at, [(u + 5.6, v + 3.4), (u + 3.6, v + 4.2), (u + 1.6, v + 3.6)], drop=1.0)
        _sc_stitches(draw, at, [(u - 3.6, v - 4.0), (u - 4.0, v - 1.0), (u - 3.8, v + 2.0)], drop=0.0, col=seam)
        for k in (-2.6, 0.4, 3.2):
            stroke(draw, at([(u - 5.2, v + k), (u - 2.5, v + k + 0.2)]), 0.7, seam)
    elif back:
        _sc_stitches(draw, at, [(u + 0.4, v - 4.0), (u - 0.2, v - 1.0), (u + 0.5, v + 2.0), (u, v + 4.4)], drop=0.0, col=seam)
        for k in (-2.6, 0.4, 3.2):
            stroke(draw, at([(u - 1.4, v + k), (u + 1.6, v + k + 0.3)]), 0.7, seam)
    else:
        _sc_hole(draw, at, [(u - 5.6, v - 2.8), (u - 1.2, v - 1.2), (u - 2.0, v + 2.2), (u - 4.8, v + 2.4)])
        _sc_hole(draw, at, [(u + 1.4, v - 0.8), (u + 5.2, v - 2.2), (u + 4.6, v + 1.8), (u + 2.2, v + 2.0)], 0.85)
        _sc_stitches(draw, at, [(u - 5.0, v + 3.6), (u - 2.6, v + 4.8), (u, v + 4.4), (u + 2.6, v + 5.0), (u + 5.0, v + 3.2)], every=2, drop=1.2)


def _sc_boot(draw, fx, fy, d, near=True):
    """A boot on the end of a stick, straw standing out of its top."""
    col = SC_BOOT if near else shade(SC_BOOT, 0.8)
    straw = SC_STRAW if near else shade(SC_STRAW, 1.0)
    tips = ((-3.0, -2.4), (3.0, -2.4), (0.0, -3.4)) if not d else ((-d * 3.2, -2.0), (d * 2.4, -2.8), (-d * 0.6, -3.4))
    blob(draw, [_tuft(fx, fy - 2.2, du, dv, 1.7) for (du, dv) in tips], straw, sh=None, lw=0.6, line_color=mix(ink(straw), straw, 0.25))
    cel(draw, Ell(fx + d * 1.8, fy, 4.7, 2.5), col, sh=(0.0, 0.7))


def _scarecrow_side(draw, cx, base, d, step):
    # lurching in profile: the whole of it leaning ahead of its legs, which swing stiff from the
    # hip; the bar is seen nearly end on, and turns with each stride, its near end forward
    lean = 6.0 + abs(step) * 2.0
    hipx, hipy = cx - d * 2.0, base - 16.0
    at = _pose(hipx, hipy, d * lean, d)
    tw = step * 3.4
    un, uf = 8.6 + tw, -(7.6 + tw)        # the bar's near cuff, and its far one

    def leg(near):
        sw = (step if near else -step) * 4.4
        lift = 1.8 if sw > 0 else 0.0
        hx = hipx + d * (-0.8 if near else 1.4)
        fx = hx + d * sw
        cel(draw, Limb([(hx, base - 17.0), (fx, base - 3.6 - lift)], [2.7, 2.2]), SC_LEG if near else shade(SC_LEG, 0.9), sh=(0.7, 0.0))
        _sc_boot(draw, fx, base - 2.1 - lift, d, near)

    # the far half of the bar, its sleeve and its straw, beyond the body
    cel(draw, Limb(at([(0.0, -18.0), (uf - 3.6, -19.6)]), 1.3), shade(SC_WOOD, 1.0), sh=None)
    _sc_straw(draw, at, [(uf, -18.4, -2.6, 6.2, 2.0, 3.4), (uf, -18.6, -4.2, 0.6, 1.6, 2.2)], shade(SC_STRAW, 1.0))
    cel(draw, Poly(at([(-1.0, -20.6), (uf, -21.8), (uf - 0.6, -16.6), (-1.0, -13.4)])), shade(SC_COAT, 1.0), sh=(0.8, 0.8))
    leg(False)
    leg(True)
    flap = abs(step) * 1.2
    coat = Poly(at([(-5.8, -20.0), (4.8, -20.4), (6.4, -11.0), (7.0, 0.2), (5.4, 3.4), (3.0, 0.8), (0.6, 3.8), (-2.0, 0.8),
                    (-4.6, 3.6 - flap * 0.4), (-7.6 - flap, 1.0 - flap * 0.6), (-7.0, -10.0)]))
    marks = [(Poly(at([(-12.0, -9.2), (12.0, -7.6), (12.0, -5.6), (-12.0, -7.2)])), SC_ROPE)]
    if d > 0:
        marks.append((Poly(at([(-5.0, -4.6), (0.4, -5.0), (0.8, 0.0), (-4.6, 0.6)])), SC_PATCH))
    else:
        marks.append((Poly(at([(-3.4, -4.6), (2.0, -5.0), (2.4, 0.0), (-3.0, 0.4)])), SC_CLOTH))
    cel(draw, coat, SC_COAT, sh=(1.4, 1.2), regions=_marks([coat], marks, (1.4, 1.2)))
    # the collar's straw, the head on it, the hat
    _sc_straw(draw, at, [(2.0, -20.6, 5.0, 2.4, 1.8, 3.0), (-1.6, -20.6, -5.2, 2.0, 1.8, 3.0), (0.4, -20.0, 0.6, 5.4, 2.4, 3.6)])
    _sc_head(draw, at, 0.8, -28.4, d, False)
    _sc_hat(draw, at, 1.2, -33.4, rx=12.6, crown=6.6, dip=5.0)
    # the near half of the bar: its sleeve a cone toward the eye, the rope at its wrist, the straw
    # hand hanging off the end of it
    cel(draw, Limb(at([(un - 1.0, -16.2), (un + 3.6, -15.6)]), 1.4), SC_WOOD, sh=None)
    _sc_straw(draw, at, [(un + 0.6, -15.8, 2.2, 7.0, 2.2, 4.0), (un + 0.4, -16.0, 4.4, 1.6, 1.8, 2.4)])
    sleeve = Poly(at([(-3.2, -20.8), (un - 1.0, -18.6), (un + 0.4, -17.6), (un + 0.6, -14.0), (un - 0.8, -13.0), (-2.6, -12.4), (-4.0, -16.6)]))
    cel(draw, sleeve, SC_COAT, sh=(1.2, 1.2),
        regions=_marks([sleeve], [(Poly(at([(un - 2.6, -20.0), (un - 0.8, -20.0), (un - 0.4, -12.0), (un - 2.2, -12.0)])), SC_ROPE)], (1.2, 1.2)))


def draw_mob_scarecrow(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    step = float(ph)
    if d:
        _scarecrow_side(draw, cx, base, d, step)
        return
    # head-on and from behind: a cross. The whole of it tips over the planted foot each stride,
    # and the other leg swings out stiff. Head-on it is the face, the patches and the rope round
    # its middle; from behind, the broken stake still lashed to the bar, and the sack's seam.
    tilt = step * 4.0
    hipx, hipy = cx - step * 1.0, base - 16.0
    at = _pose(hipx, hipy, tilt)
    for s in (-1, 1):
        up = step * s < 0
        lift = 2.0 if up else 0.0
        fx = cx + s * (5.4 + (1.8 if up else 0.0))
        cel(draw, Limb([(hipx + s * 4.0, base - 17.0), (fx, base - 3.6 - lift)], [2.7, 2.2]), SC_LEG, sh=(0.7, 0.0))
        _sc_boot(draw, fx + s * 0.6, base - 2.1 - lift, 0)
    cel(draw, Limb(at([(-22.4, -17.2), (22.4, -17.2)]), 1.4, cap0=True), SC_WOOD, sh=(0.0, 0.6))
    for s in (-1, 1):
        sway = -step * 0.8
        _sc_straw(draw, at, [(s * 17.8, -16.6, s * 1.6 + sway, 7.4, 2.2, 4.2), (s * 17.6, -16.8, s * 4.4, 1.0, 1.8, 2.4)])
    coat = [Poly(at([(-8.6, -20.2), (8.6, -20.2), (9.6, -10.0), (10.6, 0.4), (9.2, 3.4), (7.0, 0.8), (4.6, 3.8), (2.2, 1.0), (-0.4, 3.6),
                     (-3.0, 0.8), (-5.6, 4.0), (-8.0, 1.0), (-9.8, 3.4), (-10.6, 0.4), (-9.6, -10.0)]))]
    for s in (-1, 1):
        coat.append(Poly(at([(s * 6.0, -21.0), (s * 17.2, -19.6), (s * 18.2, -15.4), (s * 16.8, -13.6), (s * 15.4, -15.0), (s * 12.0, -12.2),
                             (s * 7.0, -13.0)])))
    m = -1.0 if back else 1.0       # its right side: the camera's left head-on, the camera's right from behind
    marks = [(Poly(at([(-12.0, -8.6), (12.0, -7.8), (12.0, -5.8), (-12.0, -6.6)])), SC_ROPE)]
    marks += [(Poly(at([(s * 14.6, -22.0), (s * 16.4, -22.0), (s * 16.8, -12.0), (s * 15.0, -12.0)])), SC_ROPE) for s in (-1, 1)]
    if back:
        marks.append((Poly(at([(1.6, -5.0), (7.6, -5.6), (8.0, 0.4), (2.0, 0.8)])), SC_PATCH))
        marks.append((Poly(at([(-7.6, -16.0), (-3.0, -16.6), (-2.6, -11.6), (-7.2, -11.2)])), SC_CLOTH))
    else:
        marks.append((Poly(at([(-m * 7.4, -17.4), (-m * 2.0, -18.0), (-m * 1.6, -12.4), (-m * 7.0, -12.0)])), SC_PATCH))
        marks.append((Poly(at([(m * 2.4, -4.6), (m * 8.0, -5.0), (m * 8.2, 0.6), (m * 2.8, 0.8)])), SC_CLOTH))
    blob(draw, coat, SC_COAT, sh=(1.4, 1.2), regions=_marks(coat, marks, (1.4, 1.2)))
    if back:
        # the stake it was nailed up on, broken off short, the rope that lashed it to the bar
        cel(draw, Poly(at([(-1.9, -23.0), (1.9, -23.0), (2.0, -7.0), (0.9, -4.6), (0.2, -7.4), (-0.8, -3.8), (-1.9, -7.6)])), SC_WOOD, sh=(0.8, 0.0))
        for k in (-1, 1):
            stroke(draw, at([(-3.6, -17.2 + k * 2.8), (3.6, -17.2 - k * 2.8)]), 1.3, SC_ROPE)
    else:
        stroke(draw, at([(0.4, -19.0), (0.2, -9.0)]), 0.7, ink(SC_COAT))
        stroke(draw, at([(0.2, -5.4), (0.6, 1.6)]), 0.7, ink(SC_COAT))
        # the rope's knot and its two ends
        for (u, v) in ((-1.4, -2.0), (1.6, -1.2)):
            stroke(draw, at([(0.2, -7.0), (u, v)]), 1.3, SC_ROPE)
        cel(draw, Poly(at(Ell(0.2, -7.2, 1.7, 1.5).pts)), SC_ROPE, sh=None, lw=0.6)
    _sc_straw(draw, at, [(s * 2.4, -20.8, s * 6.0, 1.8, 1.8, 3.0) for s in (-1, 1)] + [(s * 1.6, -20.0, s * 2.6, 5.6, 2.2, 3.2) for s in (-1, 1)])
    _sc_head(draw, at, 0.0, -28.4, 0, back)
    _sc_hat(draw, at, 0.2, -33.4)


# ===================================================================
# GOOSE -- the pastures' mob: a big white farm goose, hissing, its neck stretched low and forward,
# wings half raised, orange beak and feet
# ===================================================================

# Quick and light, and five to a camp. White, which no ground of the farmland is, with one
# blue-grey shadow tone so the white has planes (the kit's own shade of white is a grey too near
# it to see in the game), and orange at both ends: the open beak with a pink tongue in it, and
# the big flat feet. The neck held out low before it and the two wings up either side are its
# outline; nothing in the roster carries its head lower than its back.
GS_WHITE = (252, 252, 252)
GS_TONE = (170, 188, 226)
GS_FAR = (206, 216, 240)
GS_FAR_TONE = (150, 168, 212)
GS_INK = (76, 84, 124)
GS_BEAK = (252, 150, 34)
GS_FOOT = (250, 136, 40)
GS_MOUTH = (150, 38, 62)
GS_TONGUE = (255, 142, 160)
GS_EYE = (30, 28, 48)


def _gs_white(draw, shapes, far=False, sh=(1.8, 2.2), regions=()):
    blob(draw, shapes, GS_FAR if far else GS_WHITE, sh=sh, tone=GS_FAR_TONE if far else GS_TONE, line_color=GS_INK, regions=regions)


def _gs_eye(draw, x, y, side, r=1.5):
    """A goose's eye: a dark bead in an orange ring, and the feathers drawn down over it in a scowl
    (`side`: which way the scowl slopes down, toward the beak)."""
    Ell(x, y, r, r).draw(draw, fill=GS_BEAK)
    Ell(x, y, r * 0.66, r * 0.66).draw(draw, fill=GS_EYE)
    stroke(draw, [(x - side * 2.0, y - 2.3), (x + side * 2.2, y - 1.0)], 0.9, GS_INK)


def _gs_foot(draw, x, y, d, near=True, flat=True):
    """A webbed foot, flat on the ground or lifted with its toes hanging."""
    col = GS_FOOT if near else shade(GS_FOOT, 0.9)
    if d:
        if flat:
            pts = [(x - d * 1.8, y - 2.0), (x + d * 1.0, y - 2.2), (x + d * 5.2, y - 0.2), (x + d * 2.4, y + 0.3), (x - d * 1.6, y + 0.2)]
        else:
            pts = [(x - d * 1.8, y - 2.4), (x + d * 0.8, y - 2.8), (x + d * 3.6, y + 1.4), (x + d * 1.4, y + 1.0), (x - d * 0.6, y + 1.8), (x - d * 2.0, y - 0.4)]
    else:
        pts = [(x - 1.2, y - 3.0), (x + 1.2, y - 3.0), (x + 3.8, y - 0.2), (x + 1.9, y - 0.9), (x, y + 0.4), (x - 1.9, y - 0.9), (x - 3.8, y - 0.2)]
    cel(draw, Poly(pts), col, sh=None, lw=0.7)


def _gs_wing(x, y, s, flap):
    """A wing half raised from the shoulder at (x, y), out and up on the side `s`, seen from before
    or behind: an arm of it up to the wrist, three long feathers out from there."""
    pts = [(-1.0, 4.6), (-0.6, -1.0)] + _bez((1.0, -5.0), (3.4, -10.6 - flap), (11.6, -12.2 - flap), 5) + \
        [(10.6, -8.8 - flap * 0.8), (13.4, -8.0 - flap * 0.7), (11.2, -4.8 - flap * 0.4), (12.8, -2.8 - flap * 0.3), (9.8, -0.4), (8.4, 3.2), (4.0, 5.6)]
    return Poly([(x + s * u, y + v) for (u, v) in pts])


def _gs_wing_side(x, y, d, flap, k=1.0):
    """The same in profile, lifted off the back from the shoulder at (x, y): its leading edge up and
    back to the tip, three feathers' points down the trailing edge."""
    pts = [(-2.6, 1.0)] + _bez((-2.2, -3.0), (-1.4, -10.6 - flap), (6.2, -14.8 - flap * 1.3), 5) + \
        [(6.6, -10.6 - flap), (9.8, -10.8 - flap * 0.9), (8.8, -6.4 - flap * 0.5), (11.6, -5.4 - flap * 0.4), (9.2, -1.4), (5.0, 2.4), (0.6, 3.4)]
    return Poly([(x - d * u * k, y + v * k) for (u, v) in pts])


def draw_mob_goose(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    step = float(ph)
    go = abs(step)
    flap = go * 2.0
    if d:
        # charging in profile: the body tipped forward, the tail up, the neck straight out before
        # it and lower than its back, the beak open; the wings lift on each stride, the feet slap
        bx = cx - d * 4.6
        by = base - 12.6 - go * 0.8
        _gs_white(draw, [_gs_wing_side(bx + d * 5.4, by - 4.0, d, flap * 0.5, 0.94)], far=True, sh=(1.2, 1.2))
        for near in (False, True):
            sw = (step if near else -step) * 3.6
            up = sw < 0
            hx0 = bx + d * (0.0 if near else 2.6)
            fx = hx0 + d * sw
            fy = base - 0.6 - (2.2 if up else 0.0) - (0.0 if near else 0.6)
            cel(draw, Limb([(hx0, by + 5.0), (fx - d * 0.4, fy - 1.6)], [1.5, 1.2]), GS_FOOT if near else shade(GS_FOOT, 0.9), sh=None, lw=0.7)
            _gs_foot(draw, fx, fy, d, near, flat=not up)
        thrust = go * 1.4
        hx, hy = bx + d * (18.4 + thrust), by + 1.4 + go * 0.8
        neck = _bez((bx + d * 6.0, by - 2.6), (bx + d * 12.0, by - 4.2), (hx - d * 1.0, hy), 6)
        body = [Ell(bx - d * 1.6, by, 10.4, 7.4), Ell(bx + d * 5.0, by - 0.8, 6.4, 6.2),
                Poly([(bx - d * 8.0, by - 4.6), (bx - d * 17.0, by - 9.0 - go * 0.8), (bx - d * 14.6, by - 4.4), (bx - d * 17.0, by - 2.4), (bx - d * 10.0, by + 3.6)]),
                Limb(neck, [3.7, 3.4, 3.0, 2.8, 2.7, 2.7, 2.8]), Ell(hx, hy, 3.9, 3.3)]
        under = Poly([(bx - d * 20.0, by + 1.4), (bx - d * 6.0, by + 2.8), (bx + d * 4.0, by + 3.2), (bx + d * 9.0, by + 1.8), (bx + d * 13.0, by + 0.2),
                      (bx + d * 13.0, by + 12.0), (bx - d * 20.0, by + 12.0)])
        gape = 1.6 + go * 0.8
        # the open beak: the mouth and the tongue between its two halves
        Poly([(hx + d * 2.0, hy - 1.4), (hx + d * 7.6, hy - 0.2), (hx + d * 6.6, hy + 1.8 + gape), (hx + d * 1.6, hy + 2.4)]).draw(draw, fill=GS_MOUTH)
        stroke(draw, [(hx + d * 2.4, hy + 0.9), (hx + d * 6.4, hy + 0.9 + gape * 0.5)], 1.3, GS_TONGUE)
        cel(draw, Poly([(hx + d * 1.4, hy + 1.2), (hx + d * 6.8, hy + 1.6 + gape), (hx + d * 6.2, hy + 2.8 + gape), (hx + d * 1.0, hy + 3.2)]), GS_BEAK, sh=None, lw=0.7)
        cel(draw, Poly([(hx + d * 2.0, hy - 2.8), (hx + d * 5.0, hy - 2.6), (hx + d * 8.4, hy - 1.0), (hx + d * 8.2, hy + 0.2), (hx + d * 2.2, hy + 0.2)]), GS_BEAK,
            sh=None, lw=0.7)
        _gs_white(draw, body, regions=[(under, GS_TONE)])
        _gs_eye(draw, hx + d * 0.4, hy - 0.8, d)
        _gs_white(draw, [_gs_wing_side(bx + d * 2.4, by - 2.6, d, flap)], sh=(1.6, 2.0))
        return
    if back:
        # running away: the tail's point up over the round rump, the wings out either side, and
        # beyond them the neck and the back of the head, the beak past it
        hx = cx + step * 1.2
        cel(draw, Poly([(hx - 1.8, base - 28.6), (hx, base - 32.6), (hx + 1.8, base - 28.6)]), GS_BEAK, sh=None, lw=0.7)
        _gs_white(draw, [Limb([(cx, base - 18.0), (hx, base - 25.6)], [3.6, 3.0]), Ell(hx, base - 26.6, 3.7, 3.3)], sh=(1.4, 1.6))
        for s in (-1, 1):
            _gs_white(draw, [_gs_wing(cx + s * 5.6, base - 15.0, s, flap)])
        for s in (-1, 1):
            up = step * s > 0
            fy = base - 1.0 - (2.0 if up else 0.0)
            cel(draw, Ell(cx + s * 5.4, fy - 0.6, 3.3, 1.9), GS_FOOT if not up else shade(GS_FOOT, 0.9), sh=None, lw=0.7)
        rump = [Ell(cx, base - 12.0, 10.6, 8.6)]
        under = Poly([(cx - 12.0, base - 8.6), (cx, base - 6.6), (cx + 12.0, base - 8.6), (cx + 12.0, base), (cx - 12.0, base)])
        _gs_white(draw, rump, regions=[(under, GS_TONE)])
        tx = cx + step * 0.8
        tail = Poly([(cx - 5.2, base - 14.6), (tx - 3.6, base - 21.4), (tx - 1.4, base - 19.4), (tx, base - 23.4), (tx + 1.4, base - 19.4), (tx + 3.6, base - 21.4),
                     (cx + 5.2, base - 14.6), (cx, base - 11.6)])
        _gs_white(draw, [tail], sh=(1.2, 1.6))
        return
    # coming at the camera: the head lowest and nearest on the end of its neck, the beak open at
    # the lens, the round breast behind it and the wings up either side
    for s in (-1, 1):
        _gs_white(draw, [_gs_wing(cx + s * 5.6, base - 15.6, s, flap)])
    for s in (-1, 1):
        up = step * s < 0
        fy = base - 0.8 - (2.0 if up else 0.0)
        cel(draw, Limb([(cx + s * 5.2, base - 7.0), (cx + s * 5.6, fy - 2.4)], [1.5, 1.3]), GS_FOOT, sh=None, lw=0.7)
        _gs_foot(draw, cx + s * 5.8, fy, 0)
    under = Poly([(cx - 12.0, base - 11.4), (cx, base - 9.0), (cx + 12.0, base - 11.4), (cx + 12.0, base), (cx - 12.0, base)])
    hx, hy = cx + step * 1.6, base - 8.6 + go * 0.8
    # the head's shadow on the breast is what brings it forward of it: white on white, with the
    # neck's two lines run up the breast, the head was a face on a ball, an owl's
    _gs_white(draw, [Ell(cx, base - 14.4, 10.4, 9.2)], regions=[(under, GS_TONE), (Ell(hx + 1.0, hy - 0.4, 6.0, 5.6), GS_TONE)])
    _gs_white(draw, [Limb([(cx + step * 0.6, base - 13.6), (hx, hy - 1.0)], [3.0, 3.6], cap0=True), Ell(hx, hy, 4.7, 4.2)], sh=(1.2, 1.4))
    gape = 1.0 + go * 0.6
    cel(draw, Poly([(hx - 2.7, hy + 0.6), (hx - 1.3, hy - 0.8), (hx + 1.3, hy - 0.8), (hx + 2.7, hy + 0.6), (hx + 2.3, hy + 5.0 + gape), (hx, hy + 6.4 + gape),
                    (hx - 2.3, hy + 5.0 + gape)]), GS_BEAK, sh=(0.6, 0.6), lw=0.7)
    Ell(hx, hy + 3.5 + gape * 0.5, 1.7, 1.5 + gape * 0.5).draw(draw, fill=GS_MOUTH)
    Ell(hx, hy + 4.3 + gape * 0.7, 1.0, 0.85).draw(draw, fill=GS_TONGUE)
    for s in (-1, 1):
        _gs_eye(draw, hx + s * 2.9, hy - 1.3, -s, 1.3)


# ===================================================================
# BADGER -- the woodlots' mob: low, wide and long. A grizzled silver back over black legs and a
# black underside, a white head with a black stripe through each eye, long digging claws
# ===================================================================

# Quick and light, and it shares a zone with the Giant Rat, which is grey too: so it is the rat
# turned over. The rat is dark along its back and pale under; this is frosted along its back and
# black under, flat where the rat is humped, with no tail to speak of and none of the rat's pink.
# What says badger is the head: white, a black stripe from the nose through each eye to the ear,
# seen in every facing (from behind, over the back, as the two stripes on the crown).
BG_GREY = (170, 172, 190)
BG_FROST = (226, 228, 238)
BG_BLACK = (50, 44, 60)
BG_FAR = (74, 68, 92)
BG_WHITE = (250, 248, 242)
BG_TONE = (188, 194, 220)
BG_NOSE = (34, 28, 40)
BG_EYE = (255, 140, 30)
BG_EYE_HOT = (255, 232, 140)
BG_CLAW = (246, 232, 198)


def _bg_claws(draw, x, y, d, ln=3.0):
    """Digging claws out of the front of a paw at (x, y): forward in profile, down toward the
    camera head-on. No line: a claw this thin would be all line."""
    for k in (0, 1, 2):
        if d:
            rx, ry, tx, ty = x + d * (1.8 - k * 1.0), y - 0.5 + k * 0.1, x + d * (1.6 - k * 1.2 + ln), y + 1.1
        else:
            rx, ry, tx, ty = x + (k - 1) * 1.7, y, x + (k - 1) * 2.2, y + ln
        nx, ny = -(ty - ry), tx - rx
        n = math.hypot(nx, ny) or 1.0
        nx, ny = nx / n * 0.85, ny / n * 0.85
        Poly([(rx + nx, ry + ny), (tx, ty), (rx - nx, ry - ny)]).draw(draw, fill=BG_CLAW)


def _bg_ear(draw, x, y, k=1.0):
    """A small round ear, black, its rim white along the top (white all over its top half, it was
    a ball on the head, and beside the eye a second eye)."""
    ear = Ell(x, y, 2.6 * k, 2.6 * k)
    cel(draw, ear, BG_BLACK, sh=None, regions=[(_Band([ear], (0.0, 1.5 * k)), BG_WHITE)])


def _bg_eye(draw, x, y, r=1.3):
    Ell(x, y, r, r).draw(draw, fill=BG_EYE)
    Ell(x - r * 0.2, y - r * 0.2, r * 0.42, r * 0.42).draw(draw, fill=BG_EYE_HOT)


def _bg_zig(x0, x1, y, amp, n):
    """A ragged line from x0 to x1 about y: the coat hanging over what is under it."""
    return [(x0 + (x1 - x0) * i / float(n), y + (amp if i % 2 else -amp)) for i in range(n + 1)]


def _bg_tail(draw, root, tip):
    """A stub of a tail, the coat's grey, frosted at its end."""
    tail = Limb([root, tip], [2.7, 2.0])
    mx, my = (root[0] + tip[0]) / 2.0, (root[1] + tip[1]) / 2.0
    cel(draw, tail, BG_GREY, sh=(0.6, 0.9), regions=[(Ell(tip[0], tip[1], 2.6, 2.6), BG_FROST)])


def draw_mob_badger(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    step = float(ph)
    go = abs(step)
    if d:
        # trundling in profile: a long flat body close to the ground, its coat hanging over the
        # black legs in a ragged skirt, the wedge of a head carried low, a stub of a tail
        bx = cx - d * 0.6
        by = base - 10.4 - go * 0.8
        _bg_tail(draw, (bx - d * 14.0, by + 0.8), (bx - d * 18.6, by + 0.2 - step * 1.4))
        for near in (False, True):
            off, up = (0.0, 0.0) if near else (2.4, 0.8)
            col = BG_BLACK if near else BG_FAR
            for (lx, phase, hind) in ((7.4, 1.0, False), (-9.6, -1.0, True)):
                sw = step * phase * (1.0 if near else -1.0) * 3.4
                lift = 1.3 if sw > 0 else 0.0
                x0 = bx + d * (lx + off)
                x1 = x0 + d * sw
                fy = base - up - lift
                cel(draw, Limb([(x0, by + 3.0), (x1, fy - 2.4)], [3.3, 2.7]), col, sh=None)
                _bg_claws(draw, x1 + d * 1.2, fy - 1.3, d, 3.2 if not hind else 2.0)
                cel(draw, Ell(x1 + d * 1.0, fy - 1.6, 3.3, 1.9), col, sh=None)
        body = [Ell(bx - d * 3.0, by, 12.4, 7.4), Ell(bx + d * 5.0, by + 0.2, 8.0, 6.8), Ell(bx - d * 10.0, by + 0.8, 6.2, 6.4)]
        body += [_tuft(bx + d * k, by - 6.6 + abs(k + 3.0) * 0.12, -d * 2.4, -1.9 - (0.5 * step if i % 2 else -0.5 * step), 1.9)
                 for i, k in enumerate((4.0, -1.0, -6.0, -11.0))]
        under = Poly([(bx + d * 14.0, by + 14.0), (bx + d * 14.0, by + 2.2)] + _bg_zig(bx + d * 12.0, bx - d * 19.0, by + 2.6, 1.3, 10) + [(bx - d * 19.0, by + 14.0)])
        blob(draw, body, BG_GREY, sh=(1.3, 1.3), regions=[(_Band(body, (1.2, 2.4)), BG_FROST), (under, BG_BLACK)])
        # the head: white, the stripe from the nose through the eye to the ear, the throat black
        hx, hy = bx + d * 13.0, base - 9.2 + go * 0.4
        _bg_ear(draw, hx - d * 1.4, hy - 5.6, 0.9)
        skull = [Ell(hx, hy, 6.6, 5.8), Poly([(hx + d * 1.6, hy - 4.6), (hx + d * 9.0, hy + 0.4), (hx + d * 8.8, hy + 2.8), (hx + d * 1.6, hy + 5.2)])]
        stripe = Poly([(hx + d * 8.6, hy + 0.2), (hx + d * 4.8, hy - 1.7), (hx + d * 0.6, hy - 2.7), (hx - d * 8.0, hy - 3.0), (hx - d * 8.0, hy + 0.6),
                       (hx - d * 0.4, hy + 0.5), (hx + d * 4.2, hy + 1.1), (hx + d * 8.4, hy + 1.8)])
        throat = Poly([(hx - d * 8.0, hy + 4.2), (hx + d * 1.0, hy + 4.4), (hx + d * 4.6, hy + 4.0), (hx + d * 4.6, hy + 9.0), (hx - d * 8.0, hy + 9.0)])
        blob(draw, skull, BG_WHITE, sh=(1.0, 1.2), tone=BG_TONE, regions=[(stripe, BG_BLACK), (throat, BG_BLACK)], line_color=ink(BG_GREY))
        cel(draw, Ell(hx + d * 8.8, hy + 1.5, 1.8, 1.6), BG_NOSE, sh=None, lw=0.6)
        _bg_eye(draw, hx + d * 3.0, hy - 0.9)
        _bg_ear(draw, hx - d * 4.4, hy - 5.0)
        return
    if back:
        # going away: the wide frosted back, flat on top, black under its skirt, the stub of the
        # tail nearest; beyond it the crown of the head, white with its two black stripes, and the ears
        hy = base - 17.6 + go * 0.4
        for s in (-1, 1):
            _bg_ear(draw, cx + s * 6.6, hy - 2.8, 0.95)
        crown = Ell(cx, hy, 7.4, 5.0)
        stripes = [(Poly([(cx + s * 1.3, hy - 6.0), (cx + s * 4.4, hy - 6.0), (cx + s * 5.6, hy + 6.0), (cx + s * 1.8, hy + 6.0)]), BG_BLACK) for s in (-1, 1)]
        cel(draw, crown, BG_WHITE, sh=(1.0, 1.0), tone=BG_TONE, regions=stripes, line_color=ink(BG_GREY))
        for s in (-1, 1):
            lift = 1.4 if step * s < 0 else 0.0
            cel(draw, Ell(cx + s * 10.6, base - 1.9 - lift, 3.9, 2.1), BG_BLACK, sh=None)
        by = base - 9.8 - go * 0.6
        body = [Ell(cx, by, 15.0, 7.4), Ell(cx - 9.0, by + 2.6, 6.2, 5.6), Ell(cx + 9.0, by + 2.6, 6.2, 5.6)]
        body += [_tuft(cx + k, by - 6.4 + abs(k) * 0.16, k * 0.12, -2.6, 2.0) for k in (-7.5, -2.5, 2.5, 7.5)]
        under = Poly([(cx - 17.0, by + 14.0), (cx - 17.0, by + 4.4)] + _bg_zig(cx - 15.0, cx + 15.0, by + 4.8, 1.3, 10) + [(cx + 17.0, by + 4.4), (cx + 17.0, by + 14.0)])
        blob(draw, body, BG_GREY, sh=(1.3, 1.3), regions=[(_Band(body, (1.2, 2.4)), BG_FROST), (under, BG_BLACK)])
        _bg_tail(draw, (cx, by + 1.0), (cx + step * 1.6, by + 5.6))
        return
    # coming at the camera: the striped head low and nearest, as wide as a player's, the black
    # forelegs planted wide either side of it, claws down; the back a low wide hump behind
    for s in (-1, 1):
        cel(draw, Ell(cx + s * 14.0, base - 4.2, 3.2, 2.0), BG_FAR, sh=None)
    by = base - 12.4 - go * 0.6
    hump = [Ell(cx, by, 15.0, 8.0)] + [_tuft(cx + k, by - 7.0 + abs(k) * 0.2, k * 0.12, -2.6, 2.0) for k in (-7.5, -2.5, 2.5, 7.5)]
    blob(draw, hump, BG_GREY, sh=(1.3, 1.1), regions=[(_Band(hump, (1.2, 2.4)), BG_FROST)])
    cel(draw, Ell(cx, base - 6.8, 11.0, 5.4), BG_BLACK, sh=None)
    for s in (-1, 1):
        fwd = step * s
        fy = base - (1.5 if fwd < 0 else 0.0)
        cel(draw, Limb([(cx + s * 9.8, base - 8.4), (cx + s * 11.0, fy - 3.4)], [3.5, 3.1]), BG_BLACK, sh=None)
        _bg_claws(draw, cx + s * 11.2, fy - 2.4, 0, 2.6)
        cel(draw, Ell(cx + s * 11.2, fy - 2.9, 3.7, 2.0), BG_BLACK, sh=None)
    hx, hy = cx, base - 10.0 + go * 0.5
    for s in (-1, 1):
        _bg_ear(draw, hx + s * 7.0, hy - 5.2)
    skull = [Ell(hx, hy, 8.8, 6.4), Poly([(hx - 5.6, hy + 1.6), (hx + 5.6, hy + 1.6), (hx + 2.7, hy + 7.4), (hx - 2.7, hy + 7.4)])]
    stripes = [(Poly([(hx + s * 1.3, hy + 6.2), (hx + s * 1.5, hy + 0.6), (hx + s * 1.7, hy - 3.2), (hx + s * 2.2, hy - 8.0), (hx + s * 8.4, hy - 8.0),
                      (hx + s * 6.4, hy - 3.2), (hx + s * 5.6, hy + 0.6), (hx + s * 4.2, hy + 3.4), (hx + s * 2.9, hy + 6.6)]), BG_BLACK) for s in (-1, 1)]
    blob(draw, skull, BG_WHITE, sh=(1.1, 1.0), tone=BG_TONE, regions=stripes, line_color=ink(BG_GREY))
    cel(draw, Ell(hx, hy + 6.4, 2.3, 1.7), BG_NOSE, sh=None, lw=0.6)
    for s in (-1, 1):
        _bg_eye(draw, hx + s * 3.7, hy - 1.0)


# ===================================================================
# OGRE -- the heath's mob: a fat grey-green brute, a small bald head sunk between its shoulders,
# an underbite with two tusks, a belly over a belt of hides, a tree limb over its shoulder
# ===================================================================

# Slow and heavy, and upright, so its build is what keeps it from being anyone's character: the
# trunk as wide as the tile, the head the smallest thing on it and no higher than its shoulders,
# the free arm to its knee. Its ground is brown gravel and bare earth, so the skin is a dull
# green, the belly a paler one, and the browns (the hides, the club) are kept inside the green.
# Not the roster's Cyclops (tan, one great eye, a horn, a player's build) nor its Golem (stone):
# two small yellow eyes under one dark brow, and the tusks. The club is in its right hand in
# every facing: on the camera's left head-on, on its right from behind, the near arm walking
# right and the far one walking left.
OG_SKIN = (108, 142, 102)
OG_BELLY = (178, 198, 126)
OG_DARK = (64, 92, 80)
OG_HIDE = (118, 74, 60)
OG_FUR = (238, 220, 182)
OG_STRAP = (76, 50, 56)
OG_BONE = (246, 238, 214)
OG_CLUB = (156, 108, 70)
OG_CUT = (230, 190, 130)
OG_EYE = (255, 218, 60)
OG_MAW = (86, 38, 52)
OG_NAIL = (232, 222, 184)


def _og_club(draw, pts, widths, far=False, end=True):
    """The club: a limb torn off a tree, thickest at its far end, the stub of a branch on it, the
    pale wood showing where it broke (`end`: the broken end is toward the camera)."""
    col = shade(OG_CLUB, 0.9) if far else OG_CLUB
    (ax, ay), (ex, ey) = pts[-2], pts[-1]
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    w = widths[-1]
    # the stub, off the side that is uppermost
    side = 1.0 if tx > 0 else -1.0
    sx, sy = ex - tx * w * 1.5, ey - ty * w * 1.5
    stub = Limb([(sx, sy), (sx + (ty * side) * (w + 2.6) + tx * 1.2, sy - (tx * side) * (w + 2.6) + ty * 1.2)], [1.9, 1.5])
    blob(draw, [Limb(pts, widths), stub], col, sh=(1.2, 1.0))
    for k in (0.42, 0.7):
        mx, my = ax + (ex - ax) * k, ay + (ey - ay) * k
        stroke(draw, [(mx - ty * w * 0.5, my + tx * w * 0.5), (mx + tx * 1.6 - ty * w * 0.1, my + ty * 1.6 + tx * w * 0.1)], 0.8, ink(col))
    if end:
        cel(draw, Ell(ex + tx * 0.6, ey + ty * 0.6, w * 0.66, w * 0.62), OG_CUT if not far else shade(OG_CUT, 0.9), sh=None, lw=0.6)
        Ell(ex + tx * 0.6, ey + ty * 0.6, w * 0.26, w * 0.24).draw(draw, fill=shade(OG_CUT, 1.6))


def _og_fist(draw, x, y, col=OG_SKIN, k=1.0, knuckles=0):
    cel(draw, Ell(x, y, 5.0 * k, 4.4 * k), col, sh=(0.8, 0.8))
    for i in range(knuckles):
        u = (i - (knuckles - 1) / 2.0) * 2.5 * k
        stroke(draw, [(x + u, y + 1.2 * k), (x + u, y + 3.2 * k)], 0.7, ink(col))


def _og_bent(draw, shoulder, elbow, wrist, col=OG_SKIN):
    """The club arm: down to the elbow and back up to the fist, as one mass (one limb through a
    bend this sharp has a spike for an elbow)."""
    blob(draw, [Limb([shoulder, elbow], [5.4, 5.0], cap0=True), Limb([elbow, wrist], [5.0, 4.4])], col, sh=(1.2, 0.9))


def _og_foot(draw, x, y, d, col=OG_SKIN, nails=True):
    cel(draw, Ell(x + d * 2.2, y, 6.0, 2.8), col, sh=(0.0, 0.7))
    if nails:
        for k in ((-1, 0, 1) if not d else (0, 1)):
            nx = x + (k * 2.6 if not d else d * (6.6 - k * 2.4))
            Ell(nx, y + (1.2 if not d else 0.8 + k * 0.4), 1.0, 0.9).draw(draw, fill=OG_NAIL)


def _og_head(draw, hx, hy, d, back=False):
    """A small bald head, wider at the jaw than at the crown: jug ears, one dark shelf of a brow
    over two small yellow eyes, a blob of a nose, the lower jaw out past the upper with a tusk up
    from each corner of it."""
    dark = shade(OG_SKIN, 1.9)
    if d:
        head = [Poly([(hx - d * 3.0, hy + 0.4), (hx + d * 6.0, hy + 2.0), (hx + d * 9.2, hy + 3.2), (hx + d * 9.4, hy + 5.8), (hx + d * 6.4, hy + 8.0),
                      (hx - d * 3.0, hy + 7.4), (hx - d * 5.8, hy + 3.4)]),
                Ell(hx, hy - 0.8, 6.6, 6.0), Ell(hx + d * 6.6, hy + 0.9, 2.6, 2.2)]
        blob(draw, head, OG_SKIN, sh=(1.1, 1.0))
        stroke(draw, [(hx + d * 8.8, hy + 3.9), (hx + d * 5.0, hy + 4.3), (hx + d * 2.0, hy + 3.7)], 0.9, OG_MAW)
        cel(draw, Poly([(hx + d * 5.6, hy + 4.4), (hx + d * 8.0, hy + 4.4), (hx + d * 7.6, hy + 0.2)]), TOOTH, sh=None, lw=0.5)
        Ell(hx + d * 7.6, hy + 1.6, 0.7, 0.6).draw(draw, fill=dark)
        Ell(hx + d * 4.6, hy - 1.1, 1.4, 1.2).draw(draw, fill=OG_EYE)
        Ell(hx + d * 5.0, hy - 1.0, 0.6, 0.7).draw(draw, fill=OG_MAW)
        cel(draw, Poly([(hx + d * 0.2, hy - 4.8), (hx + d * 6.0, hy - 4.0), (hx + d * 7.4, hy - 2.0), (hx + d * 3.6, hy - 1.7), (hx + d * 0.6, hy - 2.4)]), OG_DARK, sh=None)
        # the ear: a flap well back from the eye, its hollow toward the face (a ring here is a second eye)
        cel(draw, Ell(hx - d * 3.4, hy - 0.4, 2.9, 4.0), OG_SKIN, sh=(0.6, 0.6))
        Poly(arc_pts(hx - d * 3.0, hy - 0.2, 1.5, 2.5, 90, 270, 8) if d > 0 else arc_pts(hx - d * 3.0, hy - 0.2, 1.5, 2.5, -90, 90, 8)).draw(draw, fill=dark)
        return
    for s in (-1, 1):
        cel(draw, Ell(hx + s * 8.2, hy - 0.4, 3.5, 4.4), OG_SKIN, sh=(0.6, 0.6))
        if not back:
            Ell(hx + s * 8.6, hy - 0.2, 1.6, 2.5).draw(draw, fill=dark)
    head = [Ell(hx, hy - 0.6, 6.8, 6.2), RRect(hx - 7.4, hy + 0.2, hx + 7.4, hy + 7.8, 3.4)]
    blob(draw, head, OG_SKIN, sh=(1.2, 1.0))
    if back:
        # the roll of its neck, and what hair it has left
        stroke(draw, [(hx - 4.6, hy + 4.0), (hx, hy + 5.0), (hx + 4.6, hy + 4.0)], 0.8, ink(OG_SKIN))
        for k in (-1.6, 0.2, 1.8):
            stroke(draw, [(hx + k, hy - 6.4), (hx + k * 1.5, hy - 8.8)], 0.8, OG_DARK)
        return
    stroke(draw, [(hx - 5.0, hy + 5.2), (hx, hy + 5.8), (hx + 5.0, hy + 5.2)], 0.9, OG_MAW)
    for s in (-1, 1):
        cel(draw, Poly([(hx + s * 2.4, hy + 5.8), (hx + s * 4.8, hy + 5.6), (hx + s * 4.2, hy + 1.6)]), TOOTH, sh=None, lw=0.5)
    cel(draw, Ell(hx, hy + 2.6, 2.6, 2.0), shade(OG_SKIN, 0.5), sh=None, lw=0.6)
    for s in (-1, 1):
        Ell(hx + s * 1.0, hy + 3.1, 0.6, 0.6).draw(draw, fill=dark)
        Ell(hx + s * 3.4, hy + 0.2, 1.5, 1.2).draw(draw, fill=OG_EYE)
        Ell(hx + s * 3.2, hy + 0.3, 0.6, 0.7).draw(draw, fill=OG_MAW)
    cel(draw, Poly([(hx - 7.0, hy - 3.6), (hx - 3.4, hy - 4.6), (hx, hy - 3.4), (hx + 3.4, hy - 4.6), (hx + 7.0, hy - 3.6), (hx + 6.6, hy - 1.2),
                    (hx + 3.2, hy - 0.8), (hx, hy + 0.4), (hx - 3.2, hy - 0.8), (hx - 6.6, hy - 1.2)]), OG_DARK, sh=None)


def _og_hide(draw, pts):
    """The hides hung from its belt: dark, a pale fur along their ragged hem."""
    hide = Poly(pts)
    cel(draw, hide, OG_HIDE, sh=(1.2, 1.0), regions=[(_Band([hide], (0.0, -1.9)), OG_FUR)])


def _ogre_side(draw, cx, base, d, step):
    # lumbering in profile: the belly first, the back a hump behind the head, which is carried
    # forward and no higher than the hump. Walking right the club arm is the near one, the fist
    # at its belly and the limb back over its shoulder; walking left that is all beyond the body
    # and the near arm is the free one, swinging at its knee.
    sink = abs(step) * 1.0
    bx = cx - d * 1.6
    ty = base - 23.0 + sink
    near_club = d > 0
    sw = step * 3.4

    def leg(near):
        s = (-sw if near else sw) * (1.0 if not near_club else -1.0)
        lift = 1.6 if s > 0 else 0.0
        hipx = bx + d * (-1.6 if near else 2.2)
        fx = hipx + d * s
        cel(draw, Limb([(hipx, base - 15.0), (hipx + d * (s * 0.5 + 0.8), base - 8.6), (fx, base - 4.0 - lift)], [5.6, 5.0, 4.4], cap=False),
            shade(OG_SKIN, 0.9 if near else 1.8), sh=(0.9, 0.0))
        _og_foot(draw, fx, base - 2.3 - lift, d, OG_SKIN if near else shade(OG_SKIN, 0.9), nails=near)

    def free_arm(near):
        a = sw if near else -sw
        off = 0.0 if near else 6.0
        col = OG_SKIN if near else shade(OG_SKIN, 1.2)
        wx, wy = bx + d * (4.4 + off + a), base - 13.4 + (0.0 if a <= 0 else -1.0)
        pts = _bez((bx + d * (-1.6 + off * 0.8), ty - 10.4), (bx + d * (5.6 + off + a * 0.4), ty + 0.6), (wx, wy), 5)
        cel(draw, Limb(pts, [5.4, 5.6, 5.6, 5.4, 5.0, 4.6], cap0=True), col, sh=(1.2, 0.9))
        _og_fist(draw, wx + d * 0.8, wy + 3.0, col)

    fist = (bx + d * 10.6, ty + 3.2)
    club_pts = [(bx + d * 14.0, ty + 7.0), fist, (bx - d * 3.4, ty - 14.2), (bx - d * 11.4, ty - 24.6)]
    club_w = [1.8, 2.1, 3.5, 5.2]
    if near_club:
        free_arm(False)
    else:
        _og_club(draw, club_pts, club_w, far=True, end=False)
        _og_fist(draw, fist[0] + d * 2.2, fist[1] - 0.4, shade(OG_SKIN, 1.2), 0.8)
    leg(False)
    leg(True)
    _og_hide(draw, [(bx - d * 11.0, ty + 3.0), (bx + d * 12.0, ty + 5.0), (bx + d * 12.0, base - 8.8), (bx + d * 8.6, base - 5.2), (bx + d * 5.2, base - 8.6),
                    (bx + d * 1.6, base - 4.8), (bx - d * 2.2, base - 8.6), (bx - d * 5.8, base - 5.0), (bx - d * 9.0, base - 8.2), (bx - d * 11.6, base - 5.8)])
    trunk = [Ell(bx + d * 2.0, ty + 1.0, 12.6, 12.0), Ell(bx - d * 3.6, ty - 8.6, 10.4, 9.6)]
    belly = Poly([(bx + d * 6.0, ty - 9.0), (bx + d * 17.0, ty - 9.0), (bx + d * 17.0, ty + 15.0), (bx + d * 3.6, ty + 15.0), (bx + d * 6.8, ty + 7.0), (bx + d * 4.4, ty - 1.0)])
    blob(draw, trunk, OG_SKIN, sh=(1.5, 1.3), regions=_marks(trunk, [(belly, OG_BELLY)], (1.5, 1.3)))
    for (u, v) in ((-9.6, -11.0), (-11.4, -6.4), (-7.0, -4.6)):
        Ell(bx + d * u, ty + v, 1.1, 1.0).draw(draw, fill=shade(OG_SKIN, 1.9))
    cel(draw, Limb(_bez((bx - d * 10.6, ty + 4.4), (bx + d * 2.0, ty + 14.6), (bx + d * 14.4, ty + 7.6), 7), 1.6, cap=False), OG_STRAP, sh=None)
    _og_head(draw, bx + d * 9.0, ty - 14.4, d)
    if near_club:
        _og_club(draw, club_pts, club_w, end=False)
        _og_bent(draw, (bx - d * 2.4, ty - 10.4), (bx - d * 1.0, ty + 3.6), fist)
        _og_fist(draw, fist[0], fist[1], OG_SKIN, 0.92)
    else:
        free_arm(True)


def draw_mob_ogre(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    step = float(ph)
    if d:
        _ogre_side(draw, cx, base, d, step)
        return
    # head-on and from behind: as wide as its tile. Each stride the weight goes over onto the
    # planted foot and the whole of it sinks. Head-on it is the face, the pale belly over the
    # belt and its bone, the club up over one shoulder; from behind the bare back, its warts and
    # the furrow of its spine, the hides, and the club's broken end hanging toward the camera.
    sink = abs(step) * 1.0
    bx = cx - step * 0.7
    ty = base - 24.0 + sink
    m = -1.0 if back else 1.0          # its left side: the camera's right head-on, the camera's left from behind
    for s in (-1, 1):
        lift = 1.8 if step * s > 0 else 0.0
        lx = cx + s * 7.6
        cel(draw, Limb([(lx - s * 0.6, base - 14.0), (lx + s * 0.6, base - 4.2 - lift)], [5.8, 5.0], cap=False), shade(OG_SKIN, 0.9), sh=(0.9, 0.0))
        _og_foot(draw, lx + s * 1.2, base - 2.3 - lift, 0, OG_SKIN if not back else shade(OG_SKIN, 0.6), nails=not back)
    _og_hide(draw, [(bx - 15.2, ty + 3.0), (bx + 15.2, ty + 3.0), (bx + 14.6, base - 9.0), (bx + 11.2, base - 5.4), (bx + 8.0, base - 9.2), (bx + 4.4, base - 4.8),
                    (bx + 0.6, base - 8.6), (bx - 3.4, base - 4.6), (bx - 7.4, base - 9.0), (bx - 10.8, base - 5.2), (bx - 14.6, base - 9.2)])
    trunk = [Ell(bx, ty, 16.6, 12.4), Ell(bx - 9.6, ty - 9.4, 9.0, 7.6), Ell(bx + 9.6, ty - 9.4, 9.0, 7.6)]
    if back:
        blob(draw, trunk, OG_SKIN, sh=(1.6, 1.4))
        stroke(draw, [(bx + 0.4, ty - 12.0), (bx - 0.4, ty - 4.0), (bx + 0.4, ty + 5.0)], 0.9, ink(OG_SKIN))
        for s in (-1, 1):
            stroke(draw, _bez((bx + s * 4.0, ty - 9.0), (bx + s * 9.0, ty - 6.4), (bx + s * 10.0, ty - 1.4), 5), 0.8, ink(OG_SKIN))
        for (u, v) in ((-7.6, -12.6), (-11.0, -8.4), (6.4, -13.4), (9.6, 2.6), (-6.0, 3.6)):
            Ell(bx + u, ty + v, 1.2, 1.1).draw(draw, fill=shade(OG_SKIN, 1.9))
    else:
        belly = Ell(bx, ty + 2.8, 11.8, 9.2)
        blob(draw, trunk, OG_SKIN, sh=(1.6, 1.4), regions=_marks(trunk, [(belly, OG_BELLY)], (1.6, 1.4)))
        Ell(bx + 0.4, ty + 6.4, 1.0, 1.3).draw(draw, fill=shade(OG_BELLY, 2.4))
        for s in (-1, 1):
            stroke(draw, _bez((bx + s * 1.6, ty - 5.6), (bx + s * 6.0, ty - 4.2), (bx + s * 9.6, ty - 7.4), 5), 0.8, ink(OG_SKIN))
    cel(draw, Limb(_bez((bx - 15.4, ty + 5.0), (bx, ty + (16.0 if back else 19.0)), (bx + 15.4, ty + 5.0), 8), 1.7, cap=False), OG_STRAP, sh=None)
    if not back:
        cel(draw, Ell(bx, ty + 12.0, 2.6, 2.4), OG_BONE, sh=(0.5, 0.5), lw=0.7)
        Ell(bx, ty + 12.0, 0.9, 0.9).draw(draw, fill=OG_STRAP)
    # the free arm, its left: to the knee, the fist swinging against the stride
    s = m
    a = -step * s * (-1.0 if back else 1.0)
    drop = 1.0 if a > 0 else (-1.6 if a < 0 else 0.0)
    pts = _bez((bx + s * 14.4, ty - 9.6), (bx + s * 19.4, ty + 2.0 + drop * 0.5), (bx + s * 17.8, base - 13.4 + drop), 5)
    cel(draw, Limb(pts, [5.4, 5.7, 5.8, 5.6, 5.2, 4.8], cap0=True), OG_SKIN, sh=(1.2, 0.9))
    _og_fist(draw, bx + s * 18.0, base - 10.2 + drop, OG_SKIN, 0.96, knuckles=0 if back else 3)
    # the club arm, its right
    s = -m
    if back:
        cel(draw, Limb(_bez((bx + s * 14.4, ty - 9.6), (bx + s * 20.0, ty - 5.0), (bx + s * 17.4, ty + 2.4), 4), [5.4, 5.6, 5.6, 5.4, 5.2], cap0=True), OG_SKIN, sh=(1.2, 0.9))
        _og_head(draw, bx, ty - 14.6, 0, True)
        _og_club(draw, [(bx + s * 12.0, ty - 9.0), (bx + s * 14.6, ty - 15.0), (bx + s * 17.0, ty - 25.6)], [2.8, 3.6, 5.4])
        return
    fist = (bx + s * 9.6, ty - 3.6)
    _og_bent(draw, (bx + s * 14.4, ty - 9.6), (bx + s * 18.0, ty + 0.8), fist)
    _og_club(draw, [(bx + s * 6.4, ty + 1.4), fist, (bx + s * 14.8, ty - 15.0), (bx + s * 17.2, ty - 25.6)], [1.8, 2.1, 3.5, 5.2], end=False)
    _og_fist(draw, fist[0], fist[1], OG_SKIN, 0.92, knuckles=3)
    _og_head(draw, bx, ty - 14.6, 0)


MOB_CITADEL_DRAW_FUNCTIONS = {
    'mob_scarecrow': draw_mob_scarecrow,
    'mob_goose': draw_mob_goose,
    'mob_badger': draw_mob_badger,
    'mob_ogre': draw_mob_ogre,
}


def main():
    for name, draw_func in MOB_CITADEL_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
