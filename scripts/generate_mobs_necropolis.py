#!/usr/bin/env python3
"""The mobs of the Necropolis's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, the Shambler's neighbours (generate_mobs_middle.py), each made to hold on the graveyard's
grey-green grass by moonlight, a mid tone on which pale things and saturated things stand and
grey-green ones are gone:

- the Giant Bat, of the dead wood, quick and light: a ball of plum-dark fur in the air over its
  shadow, big ears pink inside, two red eyes and two fangs, wings of magenta membrane between dark
  fingers that are up in one stride frame and down in the other;
- the Skeleton, of the burial fields, quick and light: hunched and thin, a small skull thrust
  forward on a long neck with its jaw hanging, a cage of ribs, long arms held out ahead of it
  ending in claws of finger bone, bow legs, a scrap of plum shroud at its hips. Bone white; no
  crown, cape or weapon (those are the Skeleton King's);
- the Wisp, of the fen, quick and light: a ball of pale blue-green flame in the air over its
  shadow, a brighter heart, two dark hollows for eyes and no other face, tongues of flame off its
  crown and a tail of it trailing under and behind, a few sparks;
- the Gargoyle, of the broken town, slow and heavy: a stone gargoyle that has climbed down,
  crouched on its knuckles, as wide and tall as its tile: a horned head with a heavy brow and a
  fanged underbite, bat wings folded on its back, a short tail; blue-violet granite, cracked,
  patched with yellow lichen, two dim amber lights for eyes.

None has the roster's big eye (`ms_eye`): two small red eyes, a cold light in a socket, two dark
hollows in a flame, two amber lights under a brow.

    python3 scripts/generate_mobs_necropolis.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    TOOTH, Ell, Limb, Poly, RRect, arc_pts, bez as _bez, blob, cel, clipped, creature_setup as _setup,
    generate_character, ink, lit, mix, rot_pts as _rot, shade, stroke,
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
    """A lock of fur: a spike rooted at (x, y), `w` either side of it, its point at
    (x + dx, y + dy). One of a mass's shapes, so a coat's edge is ragged and its line unbroken."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)])


def _spike(root, tip, w):
    """A claw, fang or thorn: a triangle `w` either side of `root`, its point at `tip`."""
    dx, dy = tip[0] - root[0], tip[1] - root[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(root[0] + nx, root[1] + ny), tip, (root[0] - nx, root[1] - ny)])


class _Group(object):
    """A region made of several shapes: a patch of lichen, a blotch."""

    def __init__(self, shapes):
        self.shapes = shapes

    def draw(self, d, fill=None, outline=None, width=1):
        for s in self.shapes:
            s.draw(d, fill=fill)


def _claws(draw, px, py, pts, col=TOOTH):
    """Claws rooted behind a hand at (px, py): each of `pts` is (root offset, tip offset). Drawn
    before the hand, so they come out of it. No ink line: a claw this thin would be all line."""
    for (rx, ry), (tx, ty) in pts:
        nx, ny = -(ty - ry), tx - rx
        ln = math.hypot(nx, ny) or 1.0
        nx, ny = nx / ln * 1.1, ny / ln * 1.1
        Poly([(px + rx + nx, py + ry + ny), (px + rx - nx, py + ry - ny), (px + tx, py + ty)]).draw(draw, fill=col)


# ===================================================================
# GIANT BAT -- the dead wood's mob: a ball of plum-dark fur in the air, big ears, red eyes, two
# fangs, wings of magenta membrane between dark fingers
# ===================================================================

# Quick and light, five to a camp, and a flier as the Scrap Drone is one: it hangs a dozen units
# over where its shadow falls and never strides, its wings level at a stand, up in one stride
# frame and down in the other, the body sinking under the upstroke and lifted by the downstroke.
# The fur is the darkest thing in the graveyard and the membranes a magenta nothing there has, so
# the wing's shape (an arm, a wrist, three fingers, a scalloped edge) is read off the grey-green
# grass at any size; the ears' pink and the eyes' red are its two hot points.
BAT = (106, 60, 132)
BAT_DK = (60, 34, 84)
BAT_RUFF = (164, 108, 180)
BAT_WING = (214, 108, 206)
BAT_EAR = (248, 156, 198)
BAT_EYE = (255, 64, 56)
BAT_LID = (38, 20, 52)
BAT_NOSE = (236, 132, 172)

# A wing by how far through the beat it is (1 up, 0 level, -1 down), from its shoulder, out to the
# side and down the page: the wrist, the three fingers' tips (the leading one first) and where the
# membrane comes back to the body.
_BAT_WING = {
    0: ((8.5, -8.0), (18.0, -4.5), (16.0, 4.5), (9.0, 7.5), (-0.5, 5.5)),
    1: ((7.5, -13.0), (17.0, -17.5), (18.0, -6.5), (11.5, 1.5), (-0.5, 5.0)),
    -1: ((9.0, -2.5), (16.5, 8.0), (11.0, 12.5), (5.0, 11.0), (-0.5, 6.0)),
}
# The same in profile, where the wing is seen from its root: over the back, and behind.
_BAT_WING_SIDE = {
    0: ((4.0, -9.5), (14.0, -13.5), (17.0, -4.0), (11.5, 2.5), (2.0, 4.5)),
    1: ((1.5, -13.0), (7.5, -22.5), (13.5, -13.0), (11.0, -3.5), (2.5, 4.0)),
    -1: ((6.5, -3.0), (16.0, 4.0), (11.5, 11.0), (5.0, 10.5), (-0.5, 5.0)),
}


def _bat_wing(draw, sx, sy, s, flap, pose=_BAT_WING, far=False):
    """One wing from its shoulder at (sx, sy), out to the side `s`: the membrane, scalloped between
    the fingers' tips, then the fingers and the arm over it, dark, and a thumb's claw at the wrist.
    The far wing of a profile is its membrane and its arm alone, a tone down: with its fingers
    too, the two wings' bones were one tangle."""
    w, t1, t2, t3, r = [(sx + s * u, sy + v) for (u, v) in pose[flap]]

    def scallop(a, b):
        mx, my = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5
        return _bez(a, (mx + (w[0] - mx) * 0.42, my + (w[1] - my) * 0.42), b, 5)

    memb = Poly([(sx, sy), w, t1] + scallop(t1, t2)[1:] + scallop(t2, t3)[1:] + scallop(t3, r)[1:])
    if far:
        cel(draw, memb, shade(BAT_WING, 2.0), sh=None)
        cel(draw, Limb([(sx, sy), w, t1], [1.7, 1.4, 0.7]), shade(BAT_DK, 0.6), sh=None, lw=0.5)
        return
    cel(draw, memb, BAT_WING, sh=(1.0, 1.0))
    for tip in (t2, t3):
        stroke(draw, [w, tip], 1.5, BAT_DK)
    _spike((w[0] - s * 0.4, w[1] + 0.4), (w[0] + s * 0.6, w[1] - 3.4), 1.0).draw(draw, fill=BAT_DK)
    cel(draw, Limb([(sx, sy), w, t1], [1.9, 1.5, 0.7]), BAT_DK, sh=None, lw=0.5)


def _bat_eye(draw, x, y, side, k=1.0):
    """A small red eye under a dark brow that comes down toward the nose: not the roster's."""
    Ell(x, y, 2.3 * k, 2.2 * k).draw(draw, fill=BAT_LID)
    Ell(x, y + 0.1, 1.6 * k, 1.6 * k).draw(draw, fill=BAT_EYE)
    Ell(x - 0.5 * k, y - 0.4 * k, 0.6 * k, 0.6 * k).draw(draw, fill=(255, 226, 214))
    Poly([(x - side * 2.6 * k, y - 0.2 * k), (x + side * 2.6 * k, y - 2.2 * k), (x + side * 2.4 * k, y - 3.3 * k), (x - side * 2.9 * k, y - 1.5 * k)]).draw(
        draw, fill=BAT_LID)


def _bat_ear(draw, root_in, tip, root_out, inner=True, far=False):
    """A big pointed ear: dark fur, pink inside."""
    col = shade(BAT, 0.8) if far else BAT
    cel(draw, Poly([root_in, tip, root_out]), col, sh=(0.6, 0.5))
    if inner:
        mx, my = (root_in[0] + root_out[0]) * 0.5, (root_in[1] + root_out[1]) * 0.5

        def inset(p, t):
            return (mx + (p[0] - mx) * t, my + (p[1] - my) * t)

        Poly([inset(root_in, 0.55), (mx + (tip[0] - mx) * 0.72, my + (tip[1] - my) * 0.72), inset(root_out, 0.55)]).draw(
            draw, fill=shade(BAT_EAR, 1.0) if far else BAT_EAR)


def draw_mob_bat(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0.0, 1.2, 0.0, -1.6])
    flap = [0, 1, 0, -1][frame]
    by = base - 21.6        # the body's middle: its feet hang a dozen units over the ground
    if d:
        # in profile: the head ahead with its snout, one eye and one fang, both ears up; the near
        # wing beats from the middle of its back, over it or under it, and the far one shows ahead
        # of it (level still when the near one is down); the feet trail
        bx = cx + d * 4.0
        far_flap = {0: 0, 1: 1, -1: 0}[flap]
        _bat_wing(draw, bx - d * 0.6, by - 4.4, -d, far_flap, _BAT_WING_SIDE, far=True)
        _bat_ear(draw, (bx + d * 5.6, by - 4.6), (bx + d * 7.6, by - 14.6), (bx + d * 1.6, by - 6.2), far=True)
        for (u, v) in ((-6.6, 5.0), (-4.4, 6.0)):
            cel(draw, Limb([(bx + d * u, by + v), (bx + d * (u - 2.8), by + v + 2.4)], [1.3, 0.9]), BAT_DK, sh=None, lw=0.5)
        body = [Ell(bx - d * 1.0, by, 8.0, 7.0), Poly([(bx + d * 2.6, by - 4.0), (bx + d * 9.4, by + 0.4), (bx + d * 9.0, by + 3.0), (bx + d * 2.6, by + 5.6)]),
                _tuft(bx - d * 8.0, by + 1.0, -d * 3.0, 1.2, 1.9), _tuft(bx - d * 6.6, by + 4.2, -d * 2.6, 2.4, 1.8),
                _tuft(bx - d * 2.4, by + 6.2, -d * 1.0, 2.8, 2.0), _tuft(bx + d * 1.6, by + 6.0, d * 0.4, 2.6, 1.8)]
        ruff = Poly([(bx + d * 10.0, by + 2.0), (bx + d * 3.0, by + 2.6), (bx - d * 1.0, by + 4.4), (bx - d * 3.0, by + 10.0), (bx + d * 10.0, by + 10.0)])
        blob(draw, body, BAT, sh=(1.1, 1.0), regions=_marks(body, [(ruff, BAT_RUFF)], (1.1, 1.0)))
        _spike((bx + d * 6.8, by + 2.6), (bx + d * 7.1, by + 5.8), 0.95).draw(draw, fill=TOOTH)
        cel(draw, Ell(bx + d * 9.2, by + 0.8, 1.6, 1.4), BAT_NOSE, sh=None, lw=0.5)
        _bat_eye(draw, bx + d * 4.4, by - 1.2, -d, 1.15)
        _bat_ear(draw, (bx + d * 3.6, by - 5.2), (bx + d * 3.8, by - 16.4), (bx - d * 1.8, by - 6.0))
        _bat_wing(draw, bx - d * 5.0, by - 2.4, -d, flap, _BAT_WING_SIDE)
        return
    for s in (-1, 1):
        _bat_wing(draw, cx + s * 5.4, by - 1.6, s, flap)
        cel(draw, Limb([(cx + s * 2.6, by + 6.0), (cx + s * 3.0, by + 9.4)], [1.3, 0.9]), BAT_DK, sh=None, lw=0.5)
        _bat_ear(draw, (cx + s * 1.6, by - 5.6), (cx + s * 8.2, by - 16.4), (cx + s * 7.6, by - 2.4), inner=not back)
    body = [Ell(cx, by, 8.2, 7.6), _tuft(cx - 1.6, by - 6.8, -0.8, -3.0, 1.6), _tuft(cx + 1.6, by - 6.8, 1.0, -2.6, 1.6), _tuft(cx, by + 6.6, 0.2, 3.0, 2.2)]
    for s in (-1, 1):
        body += [_tuft(cx + s * 7.4, by + 1.2, s * 2.8, 1.4, 1.9), _tuft(cx + s * 5.6, by + 4.8, s * 2.4, 2.6, 1.8)]
    if back:
        # flying away: a darker stripe down the spine, the ears' dark backs
        spine = Poly([(cx - 2.8, by - 12.0), (cx + 2.8, by - 12.0), (cx + 2.0, by + 1.0), (cx, by + 10.0), (cx - 2.0, by + 1.0)])
        blob(draw, body, BAT, sh=(1.1, 1.0), regions=_marks(body, [(spine, BAT_DK)], (1.1, 1.0)))
        return
    ruff = Poly(arc_pts(cx, by + 2.4, 5.4, 3.0, 180, 360, 10) + [(cx + 9.0, by + 12.0), (cx - 9.0, by + 12.0)])
    blob(draw, body, BAT, sh=(1.1, 1.0), regions=_marks(body, [(ruff, BAT_RUFF)], (1.1, 1.0)))
    Poly([(cx - 2.6, by + 2.6), (cx + 2.6, by + 2.6), (cx + 1.6, by + 4.6), (cx - 1.6, by + 4.6)]).draw(draw, fill=BAT_LID)
    for s in (-1, 1):
        _spike((cx + s * 1.7, by + 2.8), (cx + s * 1.8, by + 6.0), 0.95).draw(draw, fill=TOOTH)
        _bat_eye(draw, cx + s * 3.6, by - 1.6, s, 1.15)
    cel(draw, Ell(cx, by + 1.3, 1.6, 1.2), BAT_NOSE, sh=None, lw=0.5)


# ===================================================================
# SKELETON -- the burial fields' mob: hunched and thin, a small skull thrust forward on a long
# neck, its jaw hanging, a cage of ribs, long arms held out ahead ending in claws, bow legs
# ===================================================================

# Quick and light, four to a camp. It walks upright and so is built to be nobody's character,
# and above all not the Skeleton King (a player's great round skull under a crown, a red cape, an
# axe): no rig, a skull under half a player's and carried ahead of the shoulders, which are the
# highest thing on it, no eyes but a point of cold light in each socket, hands that are three
# long finger bones each. Bone white is the palest thing on the grey-green grass; its shadow tone
# is a warm grey and its line a dark violet-brown, lighter and thinner than the kit's, since a
# bone is narrow and a narrow thing inked at full weight is all line. The hollows (the sockets,
# between the ribs, the open jaw) are one dark plum, and the scrap of shroud at its hips a
# dusty one: the one colour on it.
BONE = (246, 240, 220)
BONE_SH = (190, 172, 164)
BONE_FAR = (208, 194, 186)
BONE_FAR_SH = (162, 146, 148)
BONE_INK = (98, 80, 100)
SK_HOLLOW = (60, 40, 68)
SK_LIGHT = (150, 240, 255)
SK_SHROUD = (136, 84, 132)
SK_SHROUD_LT = (182, 126, 174)


def _bone(draw, pts, w, far=False, knob=1.3, lw=0.7):
    """A long bone through `pts`, `w` either side of its line, knuckled at both ends."""
    pts = list(pts)
    if len(pts) == 2:
        (ax, ay), (bx, by) = pts
        pts = [(ax, ay), ((ax + bx) * 0.5, (ay + by) * 0.5), (bx, by)]
    n = len(pts)
    widths = [w * knob if i in (0, n - 1) else w * 0.85 for i in range(n)]
    cel(draw, Limb(pts, widths, cap0=True), BONE_FAR if far else BONE, sh=(0.6, 0.6), tone=BONE_FAR_SH if far else BONE_SH, line_color=BONE_INK, lw=lw)


def _sk_claws(draw, wx, wy, fingers, far=False):
    """A hand of finger bones from its wrist at (wx, wy): each of `fingers` is where one ends
    from there. One mass, so the knuckles are not lined across."""
    shapes = [Ell(wx, wy, 1.7, 1.6)]
    for (fx, fy) in fingers:
        shapes.append(Limb([(wx, wy), (wx + fx * 0.55, wy + fy * 0.55), (wx + fx, wy + fy)], [1.25, 1.05, 0.35], cap=False))
    blob(draw, shapes, BONE_FAR if far else BONE, sh=None, line_color=BONE_INK, lw=0.5)


def _sk_teeth(draw, pts, h, turn=None):
    """A row of teeth: a little pale block at each of `pts`, `h` down from it (up, if negative)."""
    for (x, y) in pts:
        tooth = [(x - 0.7, y), (x + 0.7, y), (x + 0.55, y + h), (x - 0.55, y + h)]
        Poly(turn(tooth) if turn else tooth).draw(draw, fill=BONE)


def _sk_skull_front(draw, hx, hy, tilt, gape):
    """The skull head-on, lolling: a small cranium over a narrow upper jaw, two sockets with a
    point of cold light in each, a hole for a nose, and the lower jaw hanging `gape` open."""
    def turn(pts):
        return _rot(pts, hx, hy, tilt)

    Poly(turn(RRect(hx - 2.9, hy + 3.6, hx + 2.9, hy + 9.4 + gape, 1.0).pts)).draw(draw, fill=SK_HOLLOW)
    cel(draw, Poly(turn(RRect(hx - 3.4, hy + 8.0 + gape, hx + 3.4, hy + 10.9 + gape, 1.4).pts)), BONE, sh=(0.5, 0.5), tone=BONE_SH, line_color=BONE_INK, lw=0.7)
    _sk_teeth(draw, [(hx - 1.6, hy + 8.2 + gape), (hx + 1.6, hy + 8.2 + gape)], -1.4, turn)
    skull = [Poly(turn(Ell(hx, hy, 5.8, 5.2).pts)), Poly(turn(RRect(hx - 3.7, hy + 0.6, hx + 3.7, hy + 5.4, 1.5).pts))]
    blob(draw, skull, BONE, sh=(0.9, 0.9), tone=BONE_SH, line_color=BONE_INK, lw=0.8)
    _sk_teeth(draw, [(hx - 2.0, hy + 4.9), (hx, hy + 4.9), (hx + 2.0, hy + 4.9)], 1.5, turn)
    for s in (-1, 1):
        # a socket is the lower part of a round hole under a brow that comes down toward the
        # nose: round, with the light filling it, the two were a pair of bright cartoon eyes
        ex, ey = hx + s * 2.6, hy + 0.3
        hole = [(ex - s * 2.3, ey - 0.4), (ex + s * 2.3, ey - 2.2)] + arc_pts(ex, ey, 2.3, 2.5, 0.0 if s > 0 else 180.0, 180.0 if s > 0 else 0.0, 8)[1:-1]
        Poly(turn(hole)).draw(draw, fill=SK_HOLLOW)
        (lx, ly), = turn([(ex - s * 0.1, ey + 0.7)])
        Ell(lx, ly, 0.78, 0.78).draw(draw, fill=SK_LIGHT)
    Poly(turn([(hx - 0.95, hy + 3.7), (hx + 0.95, hy + 3.7), (hx, hy + 2.0)])).draw(draw, fill=SK_HOLLOW)


def _sk_skull_side(draw, hx, hy, d, gape, k=0.86):
    """The skull in profile, carried ahead of the body: a round cranium, a blunt muzzle, one
    socket, and the lower jaw hinged at the back and hanging `gape` open."""
    def at(u, v):
        return (hx + d * u * k, hy + v * k)

    g = gape / k
    Poly([at(-1.4, 2.6), at(6.4, 3.2), at(5.6, 6.8 + g), at(-0.4, 6.4 + g * 0.6)]).draw(draw, fill=SK_HOLLOW)
    jaw = Poly([at(-3.4, 1.6), at(-0.6, 6.0 + g * 0.6), at(5.4, 6.4 + g), at(6.0, 8.0 + g), at(4.6, 9.4 + g), at(-1.6, 9.0 + g * 0.6), at(-4.4, 4.4)])
    cel(draw, jaw, BONE, sh=(0.6, 0.6), tone=BONE_SH, line_color=BONE_INK, lw=0.7)
    _sk_teeth(draw, [at(2.6, 6.7 + g * 0.85), at(4.7, 6.8 + g)], -1.5)
    skull = [Poly([at(-0.8 + 5.4 * math.cos(math.radians(a)), -0.8 + 5.0 * math.sin(math.radians(a))) for a in range(0, 360, 15)]),
             Poly([at(0.6, -4.2), at(6.4, -1.4), at(7.0, 3.2), at(5.6, 4.0), at(-1.6, 3.9)])]
    blob(draw, skull, BONE, sh=(0.9, 0.9), tone=BONE_SH, line_color=BONE_INK, lw=0.8)
    _sk_teeth(draw, [at(2.2, 3.5), at(4.0, 3.6), at(5.7, 3.5)], 1.5)
    ex, ey = at(2.7, -0.3)
    hole = [(ex - d * 2.3, ey - 0.3), (ex + d * 2.3, ey - 2.1)] + arc_pts(ex, ey, 2.3, 2.4, 0.0 if d > 0 else 180.0, 180.0 if d > 0 else 0.0, 8)[1:-1]
    Poly(hole).draw(draw, fill=SK_HOLLOW)
    Ell(ex + d * 0.3, ey + 0.7, 0.78, 0.78).draw(draw, fill=SK_LIGHT)
    Poly([at(5.6, 1.2), at(7.0, 1.4), at(6.2, -0.4)]).draw(draw, fill=SK_HOLLOW)


def _sk_ribs(draw, x, y, tilt=0.0, d=0, back=False):
    """The cage of ribs, its middle at (x, y): a pale barrel with dark between the ribs. Head-on
    the breastbone runs down it and the arch is cut out under it; from behind it is the spine,
    knuckled; in profile the ribs run round it, down toward the front."""
    def turn(pts):
        return _rot(pts, x, y, tilt)

    rx, ry = (5.9, 5.8) if d else (6.9, 5.8)
    cage = Poly(turn(Ell(x, y, rx, ry).pts))
    cel(draw, cage, BONE, sh=(1.0, 1.0), tone=BONE_SH, line_color=BONE_INK, lw=0.8)

    def gaps(layer):
        if d:
            for i in range(3):
                v = -2.9 + i * 2.6
                stroke(layer, turn([(x - d * 4.6, y + v - 0.6), (x - d * 0.6, y + v + 0.5), (x + d * 3.4, y + v + 1.9)]), 1.15, SK_HOLLOW)
            Poly(turn([(x + d * 1.0, y + ry + 0.6), (x + d * 6.4, y + 1.6), (x + d * 6.4, y + ry + 0.6)])).draw(layer, fill=SK_HOLLOW)
            return
        for s in (-1, 1):
            for i in range(3):
                v = -2.7 + i * 2.5
                stroke(layer, turn([(x + s * 1.9, y + v + (0.5 if back else 0.0)), (x + s * 5.6, y + v + (0.0 if back else 0.9))]), 1.15, SK_HOLLOW)
        if not back:
            Poly(turn([(x - 3.0, y + ry + 0.4), (x, y + ry - 3.6), (x + 3.0, y + ry + 0.4)])).draw(layer, fill=SK_HOLLOW)

    clipped(draw, cage, gaps)
    if back:
        for i in range(4):
            Ell(x, y - 3.9 + i * 2.6, 1.5, 1.05).draw(draw, fill=BONE_SH)
    cage.draw(draw, fill=None, outline=BONE_INK, width=0.8)


def _sk_rag(draw, pts, col=SK_SHROUD):
    cel(draw, Poly(pts), col, sh=(0.8, 0.8), lw=0.8)


def _skeleton_side(draw, cx, base, d, step):
    # scuttling in profile: bent forward from the hips, the skull out ahead of the chest on its
    # neck, both arms out ahead and raking in turn, the legs bent and quick under it
    bx = cx - d * 5.0
    gape = 0.7 + abs(step) * 1.0
    reach = step * 1.8

    def at(u, v):
        return (bx + d * u, base - v)

    def leg(near):
        sw = (step if near else -step) * 3.4
        off = 0.0 if near else 1.4
        lift = 1.4 if sw > 0 else 0.0
        hip, knee, ankle = at(-2.6 + off, 12.0), at(1.8 + off + sw * 0.5, 7.2 + lift * 0.5), at(-1.4 + off + sw, 2.4 + lift)
        _bone(draw, [knee, ankle], 1.3, far=not near)
        _bone(draw, [hip, knee], 1.5, far=not near)
        cel(draw, Limb([ankle, at(2.6 + off + sw, 1.3 + lift)], [1.5, 1.2]), BONE_FAR if not near else BONE, sh=(0.0, 0.5), tone=BONE_FAR_SH if not near else BONE_SH,
            line_color=BONE_INK, lw=0.6)

    def arm(near):
        r = reach if near else -reach
        if near:
            sh_, el, wr = at(1.2, 24.4), at(3.6, 16.8), at(11.0 + r, 14.4 - r * 0.3)
            fingers = [(d * 5.4, -1.0), (d * 5.0, 1.8), (d * 3.2, 4.2)]
        else:
            sh_, el, wr = at(3.0, 24.6), at(7.4, 19.6), at(14.2 + r, 20.6 - r * 0.3)
            fingers = [(d * 5.0, -1.6), (d * 5.2, 1.0), (d * 3.6, 3.6)]
        _sk_claws(draw, wr[0], wr[1], fingers, far=not near)
        _bone(draw, [el, wr], 1.25, far=not near)
        _bone(draw, [sh_, el], 1.45, far=not near)

    leg(False)
    arm(False)
    # the scrap that trails behind it
    flut = step * 1.2
    _sk_rag(draw, [at(-5.0, 14.6), at(-9.0, 12.6 + flut), at(-12.0, 8.0 + flut), at(-9.4, 9.6 + flut), at(-8.6, 6.4 + flut * 0.5), at(-6.0, 9.6)], shade(SK_SHROUD, 0.8))
    _bone(draw, [at(-2.4, 11.6), at(-4.8, 15.6), at(-4.4, 19.6)], 1.3, far=True, knob=1.0)
    cel(draw, Ell(bx - d * 2.4, base - 12.2, 3.7, 2.7), BONE, sh=(0.6, 0.6), tone=BONE_SH, line_color=BONE_INK, lw=0.7)
    leg(True)
    _sk_rag(draw, [at(-6.4, 14.8), at(1.2, 14.4), at(1.8, 11.0), at(0.4, 8.6), at(-1.0, 10.8), at(-2.6, 6.8), at(-4.2, 10.2), at(-5.8, 7.8), at(-7.2, 11.4)])
    stroke(draw, [at(-5.6, 13.6), at(0.6, 13.3)], 0.9, SK_SHROUD_LT)
    # the neck, from between the shoulders up and out to the back of the skull
    nod = 0.7 if step else 0.0
    _bone(draw, [at(0.2, 24.6), at(4.4, 28.6 - nod * 0.5), at(9.6, 30.2 - nod)], 1.3, knob=1.0)
    _sk_ribs(draw, bx - d * 0.2, base - 20.2, tilt=d * 22.0, d=d)
    _sk_skull_side(draw, bx + d * 13.2, base - 30.4 + nod, d, gape)
    arm(True)


def draw_mob_skeleton(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    if d:
        _skeleton_side(draw, cx, base, d, step)
        return
    # head-on and from behind: the shoulders the highest and widest thing on it, the skull hung
    # ahead of them (from behind, only its dome over the ribs), elbows out and the claws held
    # before it, the knees bowed apart. Each stride a foot lifts, the other arm rakes, the skull
    # lolls over and the jaw drops.
    tx = cx + step * 0.6
    gape = 0.7 + abs(step) * 1.0
    m = -1.0 if back else 1.0

    def legs():
        for s in (-1, 1):
            lift = 1.5 if step * s > 0 else 0.0
            hip, knee, ankle = (cx + s * 2.8, base - 10.4), (cx + s * 6.6, base - 6.2 - lift * 0.6), (cx + s * 4.6, base - 2.0 - lift)
            _bone(draw, [knee, ankle], 1.3)
            _bone(draw, [hip, knee], 1.5)
            cel(draw, Ell(ankle[0] + s * 0.9, ankle[1] + 0.7, 3.0, 1.5), BONE if not back else BONE_FAR, sh=(0.0, 0.5), tone=BONE_SH, line_color=BONE_INK, lw=0.6)

    def arm(s, part):
        rake = step * s * m
        sh_ = (tx + s * 8.2, base - 27.2)
        el = (tx + s * 11.6, base - 20.4 + rake * 0.4)
        wr = (tx + s * 9.6, base - 13.6 + rake * 1.3)
        if part == "fore":
            fingers = [(s * 3.2, 4.2), (s * 0.5, 5.8), (-s * 2.6, 4.4)] if not back else [(s * 3.0, 3.0), (s * 1.0, 4.8)]
            _sk_claws(draw, wr[0], wr[1], fingers, far=back)
            _bone(draw, [el, wr], 1.25, far=back)
        else:
            _bone(draw, [sh_, el], 1.45)

    if back:
        # walking away: the dome of the skull beyond the shoulders, the spine down the cage, the
        # shoulder blades, the long scrap of shroud hanging behind
        cel(draw, Poly(_rot(Ell(tx, base - 29.6, 5.6, 4.8).pts, tx, base - 29.6, step * 5.0)), BONE_FAR, sh=(0.9, 0.9), tone=BONE_FAR_SH, line_color=BONE_INK, lw=0.8)
        for s in (-1, 1):
            arm(s, "fore")
        legs()
        cel(draw, RRect(cx - 4.6, base - 13.6, cx + 4.6, base - 9.8, 1.6), BONE, sh=(0.6, 0.6), tone=BONE_SH, line_color=BONE_INK, lw=0.7)
        _bone(draw, [(tx - 8.4, base - 27.0), (tx + 8.4, base - 27.0)], 1.4)
        _sk_ribs(draw, tx, base - 19.6, back=True)
        for s in (-1, 1):
            cel(draw, Poly([(tx + s * 2.6, base - 25.6), (tx + s * 7.2, base - 26.2), (tx + s * 5.6, base - 20.6)]), BONE, sh=(0.6, 0.6), tone=BONE_SH, line_color=BONE_INK, lw=0.6)
        flut = step * 0.9
        _sk_rag(draw, [(cx - 5.0, base - 13.8), (cx + 5.0, base - 13.8), (cx + 5.4, base - 8.6), (cx + 3.4, base - 6.0 + flut), (cx + 2.2, base - 8.8), (cx + 0.6, base - 3.6 + flut),
                       (cx - 1.4, base - 7.4), (cx - 3.2, base - 5.0 - flut), (cx - 5.4, base - 9.0)])
        stroke(draw, [(cx - 4.2, base - 12.6), (cx + 4.2, base - 12.6)], 0.9, SK_SHROUD_LT)
        for s in (-1, 1):
            arm(s, "upper")
        return
    legs()
    _bone(draw, [(tx, base - 15.6), (cx, base - 11.0)], 1.2, far=True, knob=1.0)
    cel(draw, RRect(cx - 4.4, base - 13.2, cx + 4.4, base - 9.8, 1.6), BONE, sh=(0.6, 0.6), tone=BONE_SH, line_color=BONE_INK, lw=0.7)
    flut = step * 0.9
    _sk_rag(draw, [(cx - 4.8, base - 13.4), (cx + 4.8, base - 13.4), (cx + 5.2, base - 9.6), (cx + 3.6, base - 7.2), (cx + 2.4, base - 9.4), (cx + 0.2, base - 8.2),
                   (cx - 1.2, base - 4.4 + flut), (cx - 2.6, base - 7.6), (cx - 4.0, base - 5.4 - flut), (cx - 5.4, base - 9.4)])
    stroke(draw, [(cx - 4.0, base - 12.3), (cx + 4.0, base - 12.3)], 0.9, SK_SHROUD_LT)
    _bone(draw, [(tx - 8.4, base - 27.2), (tx, base - 25.4), (tx + 8.4, base - 27.2)], 1.3)
    for s in (-1, 1):
        arm(s, "upper")
    _sk_ribs(draw, tx, base - 18.6)
    # the throat: dark behind the hanging jaw, or the jaw is bone on bone and not there
    hy = base - 29.4 + (0.6 if step else 0.0)
    Ell(tx + 0.3, hy + 8.9, 4.3, 3.3).draw(draw, fill=SK_HOLLOW)
    _sk_skull_front(draw, tx, hy, 6.0 + step * 6.0, gape)
    for s in (-1, 1):
        arm(s, "fore")


# ===================================================================
# WISP -- the fen's mob: a ball of pale blue-green flame in the air, a brighter heart, two dark
# hollows for eyes, a tail of flame trailing under and behind it
# ===================================================================

# Quick and light, and it throws its light from a few cells off. A will-o'-the-wisp is a flame
# and nothing else: no hood (the Wraith), no sheet (the Poltergeist), no arms (the Shade), a ball
# with tongues licking off its crown and one long tail, three flat tones from the rim in, and for
# a face only two hollows, with no light in them. It hangs in the air and never strides; what
# moves is the fire, the tongues and the tail thrown one way in one stride frame and the other in
# the next, sparks coming off it. Pale and saturated, the lightest thing on the fen's mud and its
# grass both.
WISP = (70, 212, 190)
WISP_MID = (168, 248, 222)
WISP_CORE = (246, 255, 240)
WISP_EYE = (20, 54, 80)
WISP_INK = (18, 84, 122)

# By frame: how far the fire is thrown to one side, the three tongues' heights, the tail's three
# bends, and where the sparks are (from the ball's middle).
_WISP_FIRE = (
    (0.0, (12.5, 16.5, 11.5), (2.2, -0.6, 2.6), ((-13.5, -6.0), (13.5, 3.0), (10.5, -14.0))),
    (1.8, (14.5, 13.0, 13.5), (-2.2, -3.6, -0.4), ((-12.5, -10.5), (14.0, -2.0), (-11.0, 6.5))),
    (0.0, (12.5, 16.5, 11.5), (2.2, -0.6, 2.6), ((-13.5, -6.0), (13.5, 3.0), (10.5, -14.0))),
    (-1.8, (10.5, 18.0, 10.0), (2.6, 4.0, 0.6), ((-14.0, 0.0), (12.5, -8.0), (9.5, 8.0))),
)


def _lick(x0, x1, y, tipx, tipy):
    """A tongue of flame standing on the ball between x0 and x1 at height y, curling to its tip."""
    mx = (x0 + x1) * 0.5
    return Poly(_bez((x0, y), (x0 + (mx - x0) * 0.2, (y + tipy) * 0.5), (tipx, tipy), 5) + _bez((tipx, tipy), (x1 + (tipx - mx) * 0.6, (y + tipy) * 0.5 + 1.0), (x1, y), 5)[1:])


def _wisp_spark(draw, x, y, k=1.0):
    cel(draw, Poly([(x, y - 2.9 * k), (x + 1.9 * k, y), (x, y + 2.4 * k), (x - 1.9 * k, y)]), WISP_MID, sh=None, line_color=WISP_INK, lw=0.5)


def _wisp_eye(draw, x, y, tilt, k=1.0):
    """A hollow: a tall dark hole leaning in toward the other one, nothing in it."""
    Poly(_rot(Ell(x, y, 1.8 * k, 2.9).pts, x, y, tilt)).draw(draw, fill=WISP_EYE)


def draw_mob_wisp(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0.0, -1.2, 0.0, 1.0])
    sway, licks, tail, sparks = _WISP_FIRE[frame]
    hy = base - 24.6
    rx, ry = 9.6, 9.0
    if d:
        # in profile it leans into its way: the tongues blown back off the crown, the tail
        # streaming behind and under, the two hollows at its leading edge
        x = cx + d * 4.0
        lean = -d * 3.6
        outer = [Ell(x, hy, rx, ry),
                 _lick(x - 8.6, x - 2.6, hy - 3.4, x - 6.4 + lean + sway, hy - licks[0] + 0.6),
                 _lick(x - 4.0, x + 3.8, hy - 7.0, x + 0.2 + lean * 1.3 + sway, hy - licks[1]),
                 _lick(x + 2.4, x + 8.4, hy - 3.8, x + 5.6 + lean + sway, hy - licks[2] + 1.4)]
        tpts = [(x - d * 5.0, hy + 4.4), (x - d * 9.6, hy + 9.6 + tail[0] * 0.6), (x - d * 13.6, hy + 10.6 + tail[1] * 0.7), (x - d * 17.2, hy + 14.6 + tail[2] * 0.7),
                (x - d * 20.2, hy + 15.2 + tail[2] * 1.2)]
        outer.append(Limb(tpts, [5.4, 3.9, 2.8, 1.6, 0.3], cap=False))
        blob(draw, outer, WISP, sh=None, line_color=WISP_INK, lw=0.9)
        inner = [Ell(x + d * 0.9, hy + 1.0, rx - 2.3, ry - 2.3), _lick(x - 2.6, x + 2.8, hy - 4.6, x + 0.2 + lean * 0.8 + sway * 0.7, hy - licks[1] * 0.64),
                 Limb([(x - d * 3.6, hy + 4.0), (x - d * 8.8, hy + 8.6 + tail[0] * 0.6), (x - d * 12.4, hy + 9.4 + tail[1] * 0.7)], [3.6, 2.1, 0.3], cap=False)]
        blob(draw, inner, WISP_MID, sh=None, line=False)
        Ell(x + d * 3.6, hy + 1.6, 5.2, 4.6).draw(draw, fill=WISP_CORE)
        _wisp_eye(draw, x + d * 2.4, hy + 0.6, -d * 12.0)
        _wisp_eye(draw, x + d * 6.8, hy + 0.6, -d * 6.0, 0.66)
        for i, (u, v) in enumerate(sparks):
            _wisp_spark(draw, x - d * (10.5 + i * 3.6), hy + v * 0.8 - 3.0, 1.0 - i * 0.12)
        return
    m = -1.0 if back else 1.0
    outer = [Ell(cx, hy, rx, ry),
             _lick(cx - 8.8, cx - 2.6, hy - 3.4, cx - 7.4 + sway * m, hy - licks[0]),
             _lick(cx - 3.8, cx + 3.8, hy - 7.2, cx + 0.6 + sway * m, hy - licks[1]),
             _lick(cx + 2.6, cx + 8.8, hy - 3.4, cx + 7.6 + sway * m, hy - licks[2])]
    tpts = [(cx, hy + 5.0), (cx + m * tail[0], hy + 11.0), (cx + m * tail[1], hy + 14.8), (cx + m * tail[2], hy + 18.6)]
    outer.append(Limb(tpts, [6.8, 4.4, 2.6, 0.3], cap=False))
    blob(draw, outer, WISP, sh=None, line_color=WISP_INK, lw=0.9)
    inner = [Ell(cx, hy + 1.0, rx - 2.3, ry - 2.3), _lick(cx - 2.8, cx + 2.8, hy - 4.8, cx + 0.5 + sway * m * 0.7, hy - licks[1] * 0.64),
             Limb([(cx, hy + 5.0), (cx + m * tail[0] * 0.9, hy + 10.4), (cx + m * tail[1] * 0.9, hy + 13.6)], [4.2, 2.4, 0.3], cap=False)]
    blob(draw, inner, WISP_MID, sh=None, line=False)
    if back:
        Ell(cx, hy + 0.4, 4.2, 3.8).draw(draw, fill=WISP_CORE)
    else:
        Ell(cx, hy + 1.8, 5.4, 4.7).draw(draw, fill=WISP_CORE)
        for s in (-1, 1):
            _wisp_eye(draw, cx + s * 3.4, hy + 0.6, s * 12.0)
    for i, (u, v) in enumerate(sparks):
        _wisp_spark(draw, cx + m * u, hy + v, 1.0 - i * 0.12)


# ===================================================================
# GARGOYLE -- the broken town's mob: a stone gargoyle climbed down off its roof, crouched on its
# knuckles, horned, heavy-browed, a fanged underbite, bat wings folded on its back, a short tail
# ===================================================================

# Slow and heavy, so it fills its tile: the folded wings stand over its shoulders to the top of
# the frame and its fists are planted as wide as the tile is. Blue-violet granite, a colour the
# graveyard has nowhere (its stone is lilac-grey, its grass grey-green), the wings' membranes a
# darker indigo so the horns, the brow and the arms are pale shapes before a dark one; the eyes
# are two dim amber lights in the shadow under the brow and the lichen a yellow that is the
# warmest thing on it. A crouched knuckle-walker with wings and horns, where the Colossus is a
# white statue standing upright, the Golem a grey man of blocks and the Gorilla has neither horn
# nor wing nor colour. The lichen keeps to its own sides as it turns: the big patch on its right
# shoulder (the near one walking right), another on its left haunch and its left wing.
GAR = (134, 138, 222)
GAR_DK = (92, 90, 172)
GAR_LT = (190, 196, 244)
GAR_WING = (68, 54, 124)
GAR_INK = ink(GAR)
GAR_CRACK = (58, 52, 114)
GAR_LICHEN = (226, 204, 80)
GAR_EYE = (250, 174, 58)
GAR_EYE_HOT = (255, 230, 150)
GAR_MAW = (44, 36, 82)
GAR_FANG = (238, 240, 252)


def _lichen(x, y, k=1.0, flip=1.0):
    """A patch of lichen about (x, y): a few lobes run together, ragged, and a stray one off it."""
    lobes = ((-2.2, 0.3, 2.2, 1.6), (0.6, -0.7, 2.5, 1.8), (2.9, 0.8, 1.7, 1.3), (0.2, 1.5, 1.9, 1.1), (5.4, -1.6, 1.1, 0.9), (-3.6, 2.9, 1.0, 0.8))
    return (_Group([Ell(x + flip * u * k, y + v * k, a * k, b * k) for (u, v, a, b) in lobes]), GAR_LICHEN)


def _crack(draw, pts, w=0.8):
    stroke(draw, pts, w, GAR_CRACK)


def _gar_horn(draw, pts, far=False):
    cel(draw, Limb(pts, [3.3, 3.1, 2.7, 2.2, 1.5, 0.5], cap=False), shade(GAR_LT, 1.3) if far else GAR_LT, sh=(0.9, 0.4), line_color=GAR_INK)


def _gar_fist(draw, x, y, col=GAR, d=0):
    """A fist bigger than its face, planted on the ground: the knuckles toward where it is going."""
    cel(draw, Ell(x, y, 6.4, 4.5), col, sh=(0.9, 0.9), tone=shade(col, 1.6), hi=(0.8, 0.8), line_color=GAR_INK)
    for k in (-1, 1):
        u = k * 1.8 if not d else d * (2.6 + k * 1.4)
        stroke(draw, [(x + u, y + 1.4), (x + u + d * 0.3, y + 3.5)], 0.7, shade(col, 2.2))


def _gar_tail_tip(draw, tip, prev, col):
    """The blunt spade its tail ends in, pointing the way the tail's end runs."""
    dx, dy = tip[0] - prev[0], tip[1] - prev[1]
    ln = math.hypot(dx, dy) or 1.0
    tx, ty = dx / ln, dy / ln
    nx, ny = -ty, tx
    cel(draw, Poly([(tip[0] - tx * 1.0 + nx * 2.8, tip[1] - ty * 1.0 + ny * 2.8), (tip[0] + tx * 4.4, tip[1] + ty * 4.4), (tip[0] - tx * 1.0 - nx * 2.8, tip[1] - ty * 1.0 - ny * 2.8),
                    (tip[0] + tx * 0.4, tip[1] + ty * 0.4)]), col, sh=(0.6, 0.6), line_color=GAR_INK)


def _gar_head_front(draw, hx, hy):
    """Head-on: horns out and up from the temples, a shelf of brow over two amber lights in one
    band of shadow, a flat nose, and the lower jaw wider than the upper with a fang standing up
    from each corner of it. No ears: with the horns and the wings they made it a bear."""
    for s in (-1, 1):
        _gar_horn(draw, _bez((hx + s * 5.2, hy - 4.6), (hx + s * 13.0, hy - 6.0), (hx + s * 11.6, hy - 16.4), 5))
    skull = [Ell(hx, hy - 0.8, 8.6, 7.2), RRect(hx - 7.8, hy + 0.6, hx + 7.8, hy + 8.8, 3.4)]
    jaw = Poly([(hx - 9.0, hy + 4.4), (hx - 4.6, hy + 4.0), (hx, hy + 5.0), (hx + 4.6, hy + 4.0), (hx + 9.0, hy + 4.4), (hx + 9.0, hy + 10.0), (hx - 9.0, hy + 10.0)])
    blob(draw, skull, GAR, sh=(1.2, 1.1), line_color=GAR_INK, regions=_marks(skull, [(jaw, mix(GAR, GAR_LT, 0.55))], (1.2, 1.1)))
    Poly([(hx - 7.2, hy - 2.6), (hx, hy - 0.8), (hx + 7.2, hy - 2.6), (hx + 6.6, hy + 1.3), (hx + 1.8, hy + 1.8), (hx, hy + 0.8), (hx - 1.8, hy + 1.8), (hx - 6.6, hy + 1.3)]).draw(
        draw, fill=GAR_MAW)
    for s in (-1, 1):
        Ell(hx + s * 3.9, hy + 0.2, 2.0, 1.3).draw(draw, fill=GAR_EYE)
        Ell(hx + s * 3.7, hy + 0.3, 0.85, 0.7).draw(draw, fill=GAR_EYE_HOT)
        Ell(hx + s * 1.3, hy + 2.9, 0.7, 0.85).draw(draw, fill=GAR_CRACK)
    cel(draw, Poly([(hx - 9.2, hy - 5.4), (hx - 4.4, hy - 6.6), (hx, hy - 3.6), (hx + 4.4, hy - 6.6), (hx + 9.2, hy - 5.4), (hx + 8.4, hy - 2.0), (hx + 3.8, hy - 1.7),
                    (hx, hy + 0.9), (hx - 3.8, hy - 1.7), (hx - 8.4, hy - 2.0)]), GAR_LT, sh=None, line_color=GAR_INK)
    stroke(draw, [(hx - 6.0, hy + 4.5), (hx - 3.0, hy + 4.2), (hx, hy + 5.1), (hx + 3.0, hy + 4.2), (hx + 6.0, hy + 4.5)], 0.9, GAR_MAW)
    for s in (-1, 1):
        _spike((hx + s * 4.3, hy + 5.0), (hx + s * 4.7, hy + 0.9), 1.3).draw(draw, fill=GAR_FANG)


def _gar_head_side(draw, hx, hy, d):
    """In profile: carried low and ahead of the shoulders, the horns swept back and up, the brow
    a shelf over the eye, and the lower jaw out past the snout with its fang up over the lip."""
    _gar_horn(draw, _bez((hx + d * 2.4, hy - 5.2), (hx - d * 5.6, hy - 7.4), (hx - d * 5.4, hy - 16.0), 5), far=True)
    jaw = Poly([(hx - d * 5.0, hy + 2.0), (hx + d * 4.0, hy + 3.4), (hx + d * 9.8, hy + 2.0), (hx + d * 10.6, hy + 4.6), (hx + d * 8.6, hy + 7.6), (hx - d * 1.0, hy + 8.2),
                (hx - d * 6.0, hy + 5.6)])
    cel(draw, jaw, mix(GAR, GAR_LT, 0.55), sh=(0.9, 0.9), line_color=GAR_INK)
    skull = [Ell(hx - d * 0.6, hy - 1.0, 7.4, 6.8), Poly([(hx + d * 2.0, hy - 5.2), (hx + d * 8.8, hy - 1.8), (hx + d * 8.6, hy + 2.6), (hx - d * 1.0, hy + 3.6)])]
    blob(draw, skull, GAR, sh=(1.2, 1.1), line_color=GAR_INK)
    Poly([(hx + d * 1.4, hy - 2.8), (hx + d * 7.6, hy - 1.6), (hx + d * 6.8, hy + 0.9), (hx + d * 2.0, hy + 1.0)]).draw(draw, fill=GAR_MAW)
    Ell(hx + d * 4.6, hy - 0.5, 1.9, 1.3).draw(draw, fill=GAR_EYE)
    Ell(hx + d * 4.9, hy - 0.4, 0.85, 0.75).draw(draw, fill=GAR_EYE_HOT)
    cel(draw, Poly([(hx - d * 1.4, hy - 5.4), (hx + d * 5.0, hy - 5.9), (hx + d * 9.6, hy - 2.8), (hx + d * 8.8, hy - 1.0), (hx + d * 4.4, hy - 2.6), (hx - d * 1.0, hy - 2.4)]),
        GAR_LT, sh=None, line_color=GAR_INK)
    Ell(hx + d * 7.9, hy + 1.0, 0.7, 0.6).draw(draw, fill=GAR_CRACK)
    _spike((hx + d * 8.0, hy + 3.5), (hx + d * 8.6, hy - 0.9), 1.3).draw(draw, fill=GAR_FANG)
    _gar_horn(draw, _bez((hx - d * 0.6, hy - 5.6), (hx - d * 9.6, hy - 7.6), (hx - d * 9.6, hy - 18.0), 5))


def _gar_wing(draw, root, peak, tips, bends, far=False, marks=()):
    """A folded wing: the arm from its root up to the wrist's peak, and from the peak the fingers
    folded down to their `tips`, the membrane hanging in scallops between them (`bends` pull each
    scallop). Granite like the rest, its membrane the dark of the sheet."""
    edge = [root, peak]
    prev = peak
    for tip, bend in zip(tips, bends):
        edge += _bez(prev, bend, tip, 5)[1:]
        prev = tip
    memb = Poly(edge)
    col = shade(GAR_WING, 0.8) if far else GAR_WING
    cel(draw, memb, col, sh=(1.2, 1.2), line_color=ink(GAR_WING))
    rib = mix(GAR_DK, GAR_WING, 0.35) if not far else GAR_WING
    for tip in tips[:-1]:
        stroke(draw, [peak, tip], 1.7, rib)
    arm = Limb([root, ((root[0] + peak[0]) * 0.5 + (peak[1] - root[1]) * 0.08, (root[1] + peak[1]) * 0.5), peak], [3.1, 2.7, 2.1])
    cel(draw, arm, shade(GAR_DK, 1.2) if far else GAR_DK, sh=(0.8, 0.6), line_color=GAR_INK, regions=_marks([arm], list(marks), (0.8, 0.6)))
    _spike((peak[0], peak[1] + 0.6), (peak[0] + (1.2 if peak[0] > root[0] else -1.2), peak[1] - 3.8), 1.2).draw(draw, fill=GAR_LT if not far else shade(GAR_LT, 1.3))


def _gargoyle_side(draw, cx, base, d, step):
    # knuckle-walking in profile: the shoulders the highest of the body and the rump low, the head
    # carried low and well ahead of them, a fist planted under the chest and a clawed foot under
    # the haunch, the folded wing standing off the shoulder and lying back along the spine, the
    # tail up behind
    bx = cx - d * 3.4
    arm_sw, leg_sw = step * 3.0, -step * 3.0
    right = d > 0           # which side of it the camera sees
    far_col = shade(GAR_DK, 0.8)

    def at(u, v):
        return (bx + d * u, base - v)

    def leg(near):
        sw = leg_sw if near else -leg_sw
        off = 0.0 if near else 3.4
        lift = 1.5 if sw > 0 else 0.0
        col = GAR if near else far_col
        fx, fy = at(-5.6 + off + sw, 2.5 + lift)
        _claws(draw, fx, fy, [((d * (3.2 - k * 1.8), 0.2), (d * (6.6 - k * 2.0), 2.0)) for k in (0, 1)], GAR_FANG if near else shade(GAR_FANG, 1.4))
        cel(draw, Limb([at(-9.4 + off, 9.0), at(-7.4 + off + sw * 0.6, 4.4 + lift)], [4.0, 3.2], cap=False), shade(col, 0.5), sh=(0.8, 0.0), line_color=GAR_INK)
        cel(draw, Ell(fx + d * 1.2, fy, 5.4, 2.5), col, sh=(0.0, 0.8), tone=shade(col, 1.6), line_color=GAR_INK)
        if near:
            thigh = Ell(bx - d * 8.2, base - 11.6, 6.8, 7.6)
            marks = [] if right else [_lichen(bx - d * 8.6, base - 16.4, 1.0, d)]
            cel(draw, thigh, GAR, sh=(1.2, 1.2), tone=GAR_DK, hi=(0.9, 0.9), line_color=GAR_INK, regions=_marks([thigh], marks))
        else:
            cel(draw, Ell(bx - d * 4.8, base - 11.2, 6.2, 7.0), far_col, sh=(1.0, 1.0), line_color=GAR_INK)

    def arm(near):
        sw = arm_sw if near else -arm_sw
        off = 0.0 if near else 3.0
        lift = 1.5 if sw > 0 else 0.0
        col = GAR if near else far_col
        fx, fy = at(8.2 + off + sw, 5.8 + lift)
        pts = _bez(at(2.4 + off, 30.0), at(9.4 + off + sw * 0.3, 19.0), (fx - d * 0.6, fy - 2.6), 5)
        shape = Limb(pts, [5.9, 5.8, 5.6, 5.6, 5.8, 6.0], cap0=True)
        _claws(draw, fx, fy, [((d * (3.4 - k * 1.6), 1.6 + k * 0.4), (d * (7.2 - k * 2.1), 4.0 + k * 0.7)) for k in (0, 1, 2)], GAR_FANG if near else shade(GAR_FANG, 1.4))
        if near:
            marks = [_lichen(pts[1][0] - d * 1.4, pts[1][1] - 2.6, 1.05, d)] if right else []
            cel(draw, shape, col, sh=(1.3, 1.0), tone=GAR_DK, hi=(0.9, 0.9), line_color=GAR_INK, regions=_marks([shape], marks, (1.3, 1.0)))
            _crack(draw, [(pts[3][0] - d * 2.6, pts[3][1] - 2.0), (pts[3][0] - d * 0.4, pts[3][1] + 0.4), (pts[3][0] - d * 1.6, pts[3][1] + 2.6), (pts[4][0] + d * 0.6, pts[4][1] + 1.0)])
        else:
            cel(draw, shape, col, sh=(1.3, 1.0), line_color=GAR_INK)
        _gar_fist(draw, fx, fy, col, d)

    # the tail: short, up behind the rump, a blunt spade on it
    tail = _bez(at(-12.0, 14.0), at(-18.4, 10.4), at(-16.8, 20.0 + step * 0.8), 5)
    cel(draw, Limb(tail, [3.0, 2.8, 2.5, 2.2, 1.9, 1.6], cap=False), GAR_DK, sh=(0.7, 0.7), line_color=GAR_INK)
    _gar_tail_tip(draw, tail[-1], tail[-2], GAR_DK)
    bounce = -abs(step) * 0.8
    leg(False)
    arm(False)
    trunk = [Ell(bx + d * 2.6, base - 24.6, 10.6, 10.4), Ell(bx - d * 6.2, base - 17.6, 9.4, 8.6), Ell(bx - d * 1.4, base - 21.4, 10.0, 9.4)]
    belly = Poly([at(-14.0, 9.0), at(-4.0, 11.4), at(4.0, 13.4), at(10.0, 17.0), at(15.0, 20.0), at(15.0, 4.0), at(-14.0, 4.0)])
    blob(draw, trunk, GAR, sh=(1.5, 1.3), tone=GAR_DK, line_color=GAR_INK, regions=_marks(trunk, [(belly, GAR_DK)], (1.5, 1.3)) + [(_Band(trunk, (1.3, 1.3)), lit(GAR, 0.8))])
    leg(True)
    wing_marks = [] if right else [_lichen(bx - d * 3.4, base - 41.6 - bounce, 0.9, d)]
    _gar_wing(draw, at(-0.6, 31.6), at(-6.0, 48.4 + bounce), [at(-15.6, 31.0), at(-13.6, 17.6), at(-6.6, 21.6)], [at(-14.0, 45.0), at(-12.6, 25.0), at(-9.4, 22.0)],
              marks=wing_marks)
    arm(True)
    _gar_head_side(draw, bx + d * 13.8, base - 28.4 + abs(step) * 0.7, d)


def draw_mob_gargoyle(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, -0.8, 0, -0.8])
    step = float(ph)
    if d:
        _gargoyle_side(draw, cx, base, d, step)
        return
    # head-on and from behind: fists planted as wide as its tile and the folded wings standing
    # over the shoulders. Each stride the weight rolls onto one fist and the other comes up.
    # Head-on it is the face between the shoulders; from behind the two wings are most of it,
    # folded along the spine, and the tail hangs to the ground between the haunches.
    bx = cx - step * 0.5
    m = -1.0 if back else 1.0       # its left: the camera's right head-on, the camera's left from behind

    def arms(col=GAR):
        for s in (-1, 1):
            sw = step * s * m
            lift = 1.8 if sw > 0 else 0.0
            fx, fy = bx + s * 13.8, base - 6.0 - lift
            pts = _bez((bx + s * 12.6, base - 29.4), (bx + s * 18.2, base - 17.4 - lift * 0.5), (fx, fy - 2.4), 5)
            shape = Limb(pts, [5.8, 5.8, 5.7, 5.7, 5.9, 6.1], cap0=True)
            if not back:
                _claws(draw, fx, fy, [((k * 2.9 + s * 0.4, 2.6), (k * 3.5 + s * 0.8, 5.7)) for k in (-1, 0, 1)], GAR_FANG)
            marks = [_lichen(pts[1][0] - s * 0.6, pts[1][1] - 2.0, 1.15, s)] if s == -m else []
            cel(draw, shape, col, sh=(1.3, 1.0), tone=shade(col, 1.8), hi=(0.9, 0.9), line_color=GAR_INK, regions=_marks([shape], marks, (1.3, 1.0)))
            if s == m:
                _crack(draw, [(pts[2][0] - s * 2.4, pts[2][1] - 1.0), (pts[3][0] + s * 0.4, pts[3][1] - 1.6), (pts[3][0] - s * 1.6, pts[3][1] + 1.2), (pts[4][0] + s * 0.8, pts[4][1])])
            _gar_fist(draw, fx, fy, col)

    def torso(regions=()):
        trunk = [Ell(bx, base - 20.6, 12.6, 11.4), Ell(bx - 11.0, base - 28.6, 7.0, 6.6), Ell(bx + 11.0, base - 28.6, 7.0, 6.6)]
        blob(draw, trunk, GAR, sh=(1.5, 1.3), tone=GAR_DK, line_color=GAR_INK, regions=_marks(trunk, list(regions), (1.5, 1.3)) + [(_Band(trunk, (1.3, 1.3)), lit(GAR, 0.8))])

    if back:
        hy = base - 35.6 + abs(step) * 0.6
        for s in (-1, 1):
            _gar_horn(draw, _bez((bx + s * 5.2, hy - 4.0), (bx + s * 13.0, hy - 5.4), (bx + s * 11.6, hy - 15.8), 5))
        cel(draw, Ell(bx, hy, 8.6, 7.2), GAR, sh=(1.2, 1.1), tone=GAR_DK, line_color=GAR_INK)
        _crack(draw, [(bx - 2.6, hy - 5.6), (bx - 0.8, hy - 3.0), (bx - 2.2, hy - 0.8)])
        arms(GAR_DK)
        torso()
        for s in (-1, 1):
            lift = 1.5 if step * s > 0 else 0.0
            cel(draw, Ell(cx + s * 9.6, base - 2.5 - lift, 5.2, 2.5), GAR, sh=(0.0, 0.8), line_color=GAR_INK)
            thigh = Ell(cx + s * 8.2, base - 10.4 - lift * 0.4, 7.4, 8.0)
            marks = [_lichen(cx + s * 8.6, base - 15.0, 0.95, s)] if s == m else []
            cel(draw, thigh, GAR, sh=(1.2, 1.2), tone=GAR_DK, hi=(0.9, 0.9), line_color=GAR_INK, regions=_marks([thigh], marks))
        for s in (-1, 1):
            sway = step * s * 0.5
            wing_marks = [_lichen(bx + s * 10.4, base - 37.4, 0.9, s)] if s == m else []
            _gar_wing(draw, (bx + s * 5.0, base - 32.6), (bx + s * 15.6, base - 41.4 + sway),
                      [(bx + s * 20.0, base - 21.0), (bx + s * 11.6, base - 10.6), (bx + s * 3.4, base - 18.0), (bx + s * 1.8, base - 31.0)],
                      [(bx + s * 22.0, base - 32.0), (bx + s * 16.6, base - 14.6), (bx + s * 7.6, base - 13.0), (bx + s * 1.6, base - 24.0)], marks=wing_marks)
        # the spine between the wings, knuckled, and the tail hanging from it
        for i in range(4):
            cel(draw, Ell(bx, base - 30.0 + i * 4.6, 1.7, 1.9), GAR_LT, sh=(0.5, 0.5), line_color=GAR_INK, lw=0.7)
        tail = _bez((bx, base - 16.0), (bx + m * 1.0, base + 0.6), (bx + m * (10.0 + step * 1.0), base - 2.6), 6)
        cel(draw, Limb(tail, [3.0, 2.9, 2.7, 2.5, 2.2, 1.9, 1.6], cap=False), GAR, sh=(0.8, 0.8), line_color=GAR_INK)
        _gar_tail_tip(draw, tail[-1], tail[-2], GAR)
        return

    tail = _bez((bx + m * 6.0, base - 9.0), (bx + m * 19.0, base - 1.6), (bx + m * 21.0, base - 11.0 - step * 0.8), 5)
    cel(draw, Limb(tail, [2.9, 2.7, 2.4, 2.1, 1.8, 1.5], cap=False), GAR_DK, sh=(0.7, 0.7), line_color=GAR_INK)
    _gar_tail_tip(draw, tail[-1], tail[-2], GAR_DK)
    for s in (-1, 1):
        sway = step * s * 0.5
        wing_marks = [_lichen(bx + s * 11.6, base - 45.6, 0.9, s)] if s == m else []
        _gar_wing(draw, (bx + s * 6.0, base - 31.0), (bx + s * 14.6, base - 50.4 + sway), [(bx + s * 21.4, base - 34.0), (bx + s * 19.6, base - 21.0), (bx + s * 9.0, base - 22.0)],
                  [(bx + s * 21.6, base - 46.0), (bx + s * 18.2, base - 27.0), (bx + s * 14.0, base - 19.0)], marks=wing_marks)
    for s in (-1, 1):
        lift = 1.5 if step * s < 0 else 0.0
        fx, fy = cx + s * 5.8, base - 2.6 - lift
        _claws(draw, fx, fy, [((k * 2.0 + s * 0.4, 0.6), (k * 2.6 + s * 0.6, 2.9)) for k in (-1, 1)], shade(GAR_FANG, 1.4))
        cel(draw, Ell(cx + s * 7.6, base - 9.6, 6.0, 6.6), GAR_DK, sh=(1.0, 1.0), line_color=GAR_INK)
        cel(draw, Ell(fx, fy, 4.6, 2.4), GAR_DK, sh=(0.0, 0.8), line_color=GAR_INK)
    chest = Poly(arc_pts(bx, base - 22.0, 8.4, 6.0, 0, 180, 12) + [(bx - 8.4, base - 28.0), (bx + 8.4, base - 28.0)])
    torso([(chest, mix(GAR, GAR_LT, 0.4))])
    stroke(draw, [(bx, base - 26.0), (bx, base - 16.6)], 0.8, shade(GAR, 2.0))
    _crack(draw, [(bx + m * 2.6, base - 15.0), (bx + m * 4.6, base - 12.4), (bx + m * 3.4, base - 10.6)])
    arms()
    _gar_head_front(draw, bx, base - 29.4 + abs(step) * 0.7)


MOB_NECROPOLIS_DRAW_FUNCTIONS = {
    'mob_bat': draw_mob_bat,
    'mob_skeleton': draw_mob_skeleton,
    'mob_wisp': draw_mob_wisp,
    'mob_gargoyle': draw_mob_gargoyle,
}


def main():
    for name, draw_func in MOB_NECROPOLIS_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
