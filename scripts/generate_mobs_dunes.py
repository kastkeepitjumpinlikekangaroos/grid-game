#!/usr/bin/env python3
"""The mobs of the Dunes' sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, the Jackal, which is in generate_mobs_south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, a family with the jackal (creatures of a desert, inked and shaded as it is) and none of
them it. Their ground is golden sand, on which anything tan, yellow or pale is nothing at all, so
where the jackal is black-backed these are a blue jewel, a black bird, a green column and a
purple barrel.

- the Scarab, of the lost city, quick and small: a beetle the size of a dog, low and round. Domed
  wing cases of lapis with a teal sheen, a line of gold down the join and gold round the rim, a
  teal shield behind a dark head, two short toothed forelegs held up before it, four dark legs
  scuttling under it, two amber eyes;
- the Vulture, of the boneyard, quick and small: hunched on the ground under wings half spread, a
  bald red head hung on a long bent neck out of a ruff of white down, a pale hooked beak, a small
  yellow eye, grey feet. It hops, and its wings go up as it does;
- the Saguaro, of the mesas, slow and heavy: a great cactus that has pulled up its roots. A ribbed
  deep-green trunk as tall as the frame, two thick arms held up (one higher than the other), pale
  spines down the ribs, a face of three dark hollows with a dim orange light in the two that are
  eyes, a pink flower on its crown, a tangle of roots for feet. It leans into its stride and
  brings an arm down;
- the Hippo, of the oases, slow and heavy: a barrel of grey-purple as wide as its tile, pink
  underneath and round its eyes, ears and mouth, an enormous square muzzle, small round ears,
  small dark eyes set high. Its mouth gapes on every stride: a pink cave and four ivory tusks.

None has the roster's big eye (`ms_eye`): two amber beads, a yellow dot under a brow, a light in a
hollow, a dark bead in a pink ring under a heavy lid.

    python3 scripts/generate_mobs_dunes.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, bez as _bez, blob, cel, clipped, creature_setup as _setup, generate_character, ink, lit,
    rot_pts as _rot, shade, stroke, xform,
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


class _Cut(object):
    """A region: `shapes` less `holes`. A shape less a smaller copy of itself is the rim round it."""

    def __init__(self, shapes, holes):
        self.shapes, self.holes = shapes, holes

    def draw(self, d, fill=None, outline=None, width=1):
        layer = d.sub()
        for s in self.shapes:
            s.draw(layer, fill=fill)
        for s in self.holes:
            s.draw(layer, fill=(0, 0, 0, 0))
        d.merge(layer)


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
    """A spike rooted at (x, y), `w` either side of it, its point at (x + dx, y + dy): a tooth, a
    feather's tip, a lock of down. One of a mass's shapes, so the mass's line runs round it."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)])


def _face(pts, x, y, d, ang=0.0):
    """Points of a part authored facing right (+x forward, +y down), turned `ang` degrees nose
    down and set at (x, y) facing `d`: a head that nods is drawn once."""
    return xform(pts, x, y, ang if d > 0 else 180.0 - ang, 1.0, 1.0 if d > 0 else -1.0)


def _crescent(cx, cy, rx, ry0, ry1, a0=180.0, a1=360.0, n=14):
    """The sliver between two arcs of one width and two heights."""
    return arc_pts(cx, cy, rx, ry0, a0, a1, n) + arc_pts(cx, cy, rx, ry1, a1, a0, n)


# ===================================================================
# SCARAB -- the lost city's mob: a beetle the size of a dog, low and round, lapis wing cases with
# a line of gold down the join, a dark head behind two short toothed forelegs held up
# ===================================================================

# Its ground is golden sand and pale flagstones, so it is the sand's opposite: lapis, with teal for
# its sheen and its shield, and the gold only inside the blue (down the join, round the rim, a
# collar), where the sand can't take it. The roster's Beetle is a green rhinoceros beetle that
# stands high on black legs under a great forked horn; this has no horn at all, sits on the ground
# like an upturned bowl, and is the jewel off a pharaoh's chest.
SCARAB = (44, 82, 204)
SCARAB_DK = (30, 50, 150)
SCARAB_TEAL = (36, 184, 184)
SCARAB_GOLD = (252, 206, 72)
SCARAB_SHELL = (42, 36, 76)        # the head and the legs
SCARAB_EYE = (255, 168, 36)


def _scarab_leg(draw, hip, knee, foot, far=False):
    cel(draw, Limb([hip, knee, foot], [2.1, 1.9, 1.0]), shade(SCARAB_SHELL, 0.9) if far else SCARAB_SHELL, sh=None)


def _scarab_fore(draw, root, elbow, tip, out, far=False):
    """A foreleg held up: a flat shin, toothed along the edge that `out` points away from it."""
    parts = [Limb([root, elbow, tip], [1.9, 2.4, 1.4])]
    for t in (0.2, 0.52, 0.84):
        x, y = elbow[0] + (tip[0] - elbow[0]) * t, elbow[1] + (tip[1] - elbow[1]) * t
        parts.append(_tuft(x, y, out[0] * 3.8, out[1] * 3.8, 1.5))
    blob(draw, parts, shade(SCARAB_SHELL, 0.9) if far else SCARAB_SHELL, sh=None)


def _scarab_eye(draw, x, y, r=1.5):
    Ell(x, y, r, r).draw(draw, fill=SCARAB_EYE)
    Ell(x - r * 0.3, y - r * 0.3, r * 0.4, r * 0.4).draw(draw, fill=(255, 240, 180))


def _scarab_side(draw, cx, base, d, step):
    # scuttling in profile: the wing cases a dome over the ground, the shield a smaller one before
    # it, the head low before that; two legs a side under it, splayed fore and aft and in step
    # with the far side's other two, and the forelegs held up before the face, nipping in turn
    bx = cx - d * 2.6
    ex, ey = bx - d * 4.8, base - 8.4

    def leg(i, near):
        hipx = (3.0, -8.0)[i]
        k = (1.0 if i == 0 else -1.0) * (1.0 if near else -1.0)
        sw = step * k
        lift = 1.3 if sw > 0 else 0.0
        off, up = (0.0, 0.0) if near else (2.6, 1.0)
        hx = bx + d * (hipx + off)
        knee, foot = ((2.8, 3.6), (-4.4, -6.6))[i]
        _scarab_leg(draw, (hx, base - 7.0), (hx + d * (knee + sw * 1.0), base - 7.4 - up - lift * 0.6),
                    (hx + d * (foot + sw * 2.4), base - 0.9 - up - lift), far=not near)

    def fore(near):
        # held up before the face, rakes out: the near one from under the chin, the far one's
        # end standing over the head behind it
        nip = step * (1.0 if near else -1.0)
        if near:
            root, elbow, tip = (bx + d * 13.0, base - 4.6), (bx + d * 18.8, base - 4.6), (bx + d * (22.0 - nip * 0.4), base - 13.2 - nip * 2.2)
            out = (d * 0.92, 0.38)
        else:
            root, elbow, tip = (bx + d * 13.0, base - 6.4), (bx + d * 16.2, base - 9.0), (bx + d * (18.4 + nip * 0.4), base - 17.4 - nip * 2.0)
            out = (d * 0.96, -0.26)
        _scarab_fore(draw, root, elbow, tip, out, far=not near)

    leg(0, False)
    leg(1, False)
    fore(False)
    # the head: a dark wedge, toothed along its front edge as a scarab's is
    hx, hy = bx + d * 16.0, base - 7.2
    head = [Ell(hx, hy, 4.8, 4.4), _tuft(hx + d * 2.6, hy - 2.6, d * 3.2, -1.6, 1.4), _tuft(hx + d * 3.6, hy - 0.2, d * 3.0, 0.2, 1.4)]
    blob(draw, head, SCARAB_SHELL, sh=None)
    leg(0, True)
    leg(1, True)
    # the shield behind the head: teal, a collar of gold where it meets the wing cases
    pron = Poly(arc_pts(bx + d * 9.6, base - 8.6, 6.0, 8.2, 180, 360, 14) + arc_pts(bx + d * 9.6, base - 8.6, 6.0, 3.4, 0, 180, 10)[1:-1])
    cel(draw, pron, SCARAB_TEAL, sh=(1.0, 1.0), hi=(0.8, 0.8))
    # the wing cases: the far one a sliver over the join, the join gold, the near one lapis with
    # its sheen, gold along the rim and at the collar
    dome = Poly(arc_pts(ex, ey, 13.4, 12.0, 180, 360, 22) + arc_pts(ex, ey, 13.4, 3.3, 0, 180, 14)[1:-1])
    far_case = Poly(_crescent(ex, ey, 13.4, 12.2, 10.2))
    join = Poly(_crescent(ex, ey, 13.4, 10.2, 8.0))
    sheen = Poly(arc_pts(ex, ey, 11.0, 6.2, 196, 300, 12) + arc_pts(ex, ey, 11.0, 3.0, 300, 196, 12))
    rim = _Band([dome], (0.0, -1.8))
    collar = _Band([dome], (-d * 2.0, 0.0))
    cel(draw, dome, SCARAB, sh=(1.5, 1.3),
        regions=_marks([dome], [(far_case, SCARAB_DK), (sheen, SCARAB_TEAL), (join, SCARAB_GOLD), (rim, SCARAB_GOLD), (collar, SCARAB_GOLD)], (1.5, 1.3)))
    _scarab_eye(draw, hx + d * 0.2, hy - 1.9)
    fore(True)


def draw_mob_scarab(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    if d:
        _scarab_side(draw, cx, base, d, step)
        return
    tilt = step * 3.0
    px, py = cx, base - 9.0

    def at(u, v):
        """A point of the beetle's own frame (u across from its middle, v from the ground, up the page) on the page."""
        return _rot([(cx + u, base + v)], px, py, tilt)[0]

    def shape(pts):
        return Poly(_rot([(cx + u, base + v) for (u, v) in pts], px, py, tilt))

    def leg(pair, s, far):
        hip, knee, foot = pair
        k = 1.0 if (far + (s > 0)) % 2 else -1.0
        sw = k * step
        lift = 1.4 if sw > 0 else 0.0
        _scarab_leg(draw, at(s * hip[0], hip[1]), (cx + s * (knee[0] + sw * 0.5), base + knee[1] - lift * 0.7),
                    (cx + s * (foot[0] + sw * 1.1), base + foot[1] - lift), far=far)

    def fore(s, root, elbow, tip):
        nip = step * s
        _scarab_fore(draw, at(s * root[0], root[1]), at(s * elbow[0], elbow[1]), at(s * tip[0], tip[1] - nip * 1.7), (s * 0.97, -0.1))

    if back:
        # scuttling away: the whole of the wing cases, the join down the middle of them from the
        # collar to the tail, the shield and the head beyond with the forelegs up either side
        for s in (-1, 1):
            fore(s, (8.0, -18.4), (13.6, -19.2), (14.6, -27.4))
        head = [shape(arc_pts(0.0, -22.0, 5.6, 3.6, 0, 360, 14)[:-1])]
        head += [Poly([at(k - 1.3, -24.4), at(k * 1.25, -27.6), at(k + 1.3, -24.4)]) for k in (-3.4, -1.2, 1.2, 3.4)]
        blob(draw, head, SCARAB_SHELL, sh=None)
        pron = shape(arc_pts(0.0, -17.4, 10.6, 5.8, 180, 360, 16) + arc_pts(0.0, -17.4, 10.6, 3.0, 0, 180, 10)[1:-1])
        cel(draw, pron, SCARAB_TEAL, sh=(1.0, 1.0), hi=(0.8, 0.8))
        for s in (-1, 1):
            leg(((11.4, -13.0), (17.4, -15.6), (20.6, -7.6)), s, True)
            leg(((9.0, -6.4), (15.4, -8.6), (18.8, -1.0)), s, False)
        dome_pts = arc_pts(0.0, -10.0, 14.6, 10.6, 180, 360, 24) + arc_pts(0.0, -10.0, 14.6, 8.6, 0, 180, 20)[1:-1]
        dome = shape(dome_pts)
        inner = shape([(u * 0.87, -10.8 + (v + 10.8) * 0.86) for (u, v) in dome_pts])
        join = shape([(-1.2, -22.0), (1.2, -22.0), (1.2, 0.0), (-1.2, 0.0)])
        collar = shape(_crescent(0.0, -10.0, 14.6, 10.8, 8.8))
        sheens = [(shape(arc_pts(0.0, -10.0, 11.0, 7.4, 196 if s < 0 else 284, 256 if s < 0 else 344, 10) +
                         arc_pts(0.0, -10.0, 6.6, 3.4, 256 if s < 0 else 344, 196 if s < 0 else 284, 10)), SCARAB_TEAL) for s in (-1, 1)]
        cel(draw, dome, SCARAB, sh=(1.5, 1.4),
            regions=_marks([dome], sheens + [(_Cut([dome], [inner]), SCARAB_GOLD), (collar, SCARAB_GOLD), (join, SCARAB_GOLD)], (1.5, 1.4)))
        return
    # coming at the camera: the wing cases a dome behind, the shield before and under them, the
    # head lowest and nearest with its toothed edge and its two amber eyes, the forelegs held up
    # either side of it
    for s in (-1, 1):
        leg(((11.0, -12.6), (17.6, -13.6), (20.8, -6.4)), s, True)
    dome_pts = arc_pts(0.0, -11.0, 14.6, 13.4, 180, 360, 24) + arc_pts(0.0, -11.0, 14.6, 4.6, 0, 180, 14)[1:-1]
    dome = shape(dome_pts)
    inner = shape([(u * 0.87, -9.4 + (v + 9.4) * 0.86) for (u, v) in dome_pts])
    join = shape([(-1.2, -25.0), (1.2, -25.0), (1.2, -6.0), (-1.2, -6.0)])
    sheens = [(shape(arc_pts(0.0, -11.0, 11.0, 10.2, 200 if s < 0 else 294, 246 if s < 0 else 340, 10) +
                     arc_pts(0.0, -11.0, 7.0, 6.2, 246 if s < 0 else 340, 200 if s < 0 else 294, 10)), SCARAB_TEAL) for s in (-1, 1)]
    cel(draw, dome, SCARAB, sh=(1.5, 1.4), regions=_marks([dome], sheens + [(_Cut([dome], [inner]), SCARAB_GOLD), (join, SCARAB_GOLD)], (1.5, 1.4)))
    for s in (-1, 1):
        leg(((10.6, -8.6), (16.6, -10.6), (19.0, -1.4)), s, False)
        fore(s, (7.6, -6.0), (13.2, -8.6), (14.4, -21.4))
    pron = shape(arc_pts(0.0, -7.6, 10.0, 6.0, 180, 360, 18) + arc_pts(0.0, -7.6, 10.0, 4.0, 0, 180, 12)[1:-1])
    collar = shape(_crescent(0.0, -7.6, 10.0, 6.2, 4.3))
    cel(draw, pron, SCARAB_TEAL, sh=(1.1, 1.1), regions=_marks([pron], [(collar, SCARAB_GOLD)], (1.1, 1.1)))
    head = [shape(arc_pts(0.0, -5.6, 5.8, 4.0, 0, 360, 16)[:-1])]
    head += [Poly([at(k - 1.4, -2.8), at(k * 1.2, 0.2), at(k + 1.4, -2.8)]) for k in (-3.4, -1.2, 1.2, 3.4)]
    blob(draw, head, SCARAB_SHELL, sh=None)
    for s in (-1, 1):
        ex, ey = at(s * 3.3, -6.8)
        _scarab_eye(draw, ex, ey)


# ===================================================================
# VULTURE -- the boneyard's mob: hunched on the ground under wings half spread, a bald red head on
# a long bent neck out of a ruff of white down, a hooked pale beak
# ===================================================================

# Its ground is golden sand strewn with white bones, so nothing of it is tan and the only white
# on it is ringed in black: the body and the flight feathers are the darkest things in the
# boneyard, the wings' shoulders a dark brown over them, and the head is the one hot point. It is
# kept apart from the roster's birds by its build as much as its colours: the Raptor is a bald
# eagle standing upright, white-headed and brown, the Hawk a slate falcon; this is a black cloak
# with its shoulders up round its ears, the head hung out of a white collar on a bare red neck.
# It hops: both feet leave the ground and the wings go up.
VULT = (62, 48, 60)
VULT_WING = (88, 62, 62)
VULT_FLIGHT = (48, 38, 56)
VULT_HEAD = (230, 86, 96)
VULT_RUFF = (250, 246, 238)
VULT_BEAK = (246, 226, 168)
VULT_HOOK = (118, 96, 100)
VULT_EYE = (255, 220, 60)
VULT_FOOT = (160, 158, 174)
VULT_LASH = (46, 28, 42)
VULT_HOP = [0.0, -2.2, 0.0, -2.2]


def _vult_eye(draw, x, y, side, k=1.0):
    """A small yellow eye under a dark brow that comes down toward the beak (`side` is the way
    the beak is from it)."""
    Ell(x, y, 1.5 * k, 1.4 * k).draw(draw, fill=VULT_EYE)
    Ell(x + side * 0.3 * k, y + 0.1, 0.7 * k, 0.8 * k).draw(draw, fill=VULT_LASH)
    Poly([(x + side * 2.6 * k, y - 0.3 * k), (x - side * 2.4 * k, y - 2.0 * k), (x - side * 2.2 * k, y - 3.1 * k), (x + side * 2.9 * k, y - 1.6 * k)]).draw(
        draw, fill=VULT_LASH)


def _vult_foot(draw, x, y, d=0, far=False):
    """A grey foot from its ankle at (x, y): three toes spread forward (down the page, head-on),
    one back."""
    col = shade(VULT_FOOT, 1.0) if far else VULT_FOOT
    if d:
        toes = [Limb([(x, y), (x + d * 4.6, y + 1.2)], [1.3, 1.0]), Limb([(x, y), (x + d * 3.4, y + 2.2)], [1.3, 1.0]), Limb([(x, y), (x - d * 2.4, y + 1.7)], [1.2, 0.9])]
    else:
        toes = [Limb([(x, y), (x + k * 2.8, y + 2.0 - abs(k) * 0.5)], [1.3, 1.0]) for k in (-1, 0, 1)]
    blob(draw, toes, col, sh=None, lw=0.8)


def _vult_wing(draw, cx, base, s, lift, back=False):
    """A wing on the side `s`, head-on or from behind: a cloak hung from a wrist held up by the
    head, three long feathers at its foot. `lift` (0 to 1) is how far it is raised and spread."""
    def p(u, v, du=0.0, dv=0.0):
        return (cx + s * (u + du * lift), base + v + dv * lift)

    def q(u, v):        # a point of the shoulder's small feathers: further out, further up as the wing lifts
        return p(u, v, 0.12 * (u - 4.0), -0.45 * (u - 4.0))

    root = p(0.0, -22.0) if back else p(3.6, -22.4, 0.0, -1.0)
    inner = p(0.0, -6.5) if back else p(5.4, -5.5)
    wrist = p(11.4, -29.2, 2.6, -5.0)
    top = _bez(root, p(6.4, -30.6, 1.4, -4.0), wrist, 5) + _bez(wrist, p(15.6, -28.8, 4.6, -6.6), p(17.8, -21.6, 4.8, -7.6), 4)[1:]
    pts = top + [p(21.6, -9.6, 2.0, -9.0), p(17.6, -12.4, 2.0, -7.0), p(17.4, -5.2, 1.4, -7.0), p(13.8, -8.8, 1.0, -5.0), p(12.8, -3.2, 0.6, -4.6), p(9.4, -7.4, 0.0, -2.2), inner]
    wing = Poly(pts)
    # the shoulder's small feathers: a dark brown over the flight feathers' black, scalloped
    covert = Poly([p(-2.0, -36.0, 0.0, -8.0), p(27.0, -36.0, 0.0, -8.0), q(27.0, -16.0), q(19.2, -15.2), q(17.6, -17.6), q(15.0, -13.6), q(13.0, -16.2), q(10.2, -12.4),
                   q(8.2, -15.0), q(5.2, -12.0), p(-2.0, -13.0)])
    cel(draw, wing, VULT_FLIGHT, sh=(1.0, 1.0), regions=_marks([wing], [(covert, VULT_WING)], (1.0, 1.0)))


# A wing in profile from its shoulder, the bird facing right: folded along the back with its long
# feathers behind and down, and up over the back on the hop, a fan.
_VULT_FOLDED = ((1.5, -1.5), (-2.5, -7.0), (-9.5, -5.2), (-21.0, 5.0), (-16.0, 4.4), (-17.0, 9.0), (-12.0, 7.2), (-12.5, 11.4), (-7.0, 8.8), (-1.0, 8.0), (2.5, 3.5))
_VULT_FOLDED_COVERT = ((6.0, -10.0), (-12.5, -10.0), (-14.8, 0.2), (-11.6, 2.9), (-10.4, 1.2), (-7.4, 4.6), (-6.0, 2.8), (-2.8, 5.8), (-1.4, 3.8), (1.6, 6.2), (6.0, 5.0))
_VULT_RAISED = ((2.2, -0.6), (0.8, -8.4), (-3.2, -14.6), (-9.6, -17.4), (-9.6, -12.2), (-16.4, -13.4), (-14.4, -8.2), (-20.4, -6.6), (-14.6, -2.6), (-15.0, 1.6), (-7.0, 3.6), (0.0, 5.6),
                (3.2, 2.6))
_VULT_RAISED_COVERT = ((6.0, 8.0), (4.0, -14.0), (-4.4, -17.6), (-6.4, -12.6), (-4.6, -11.4), (-8.6, -8.2), (-6.6, -6.6), (-10.6, -3.4), (-8.4, -2.0), (-11.0, 1.6), (-8.0, 6.0))


def _vulture_side(draw, cx, base, d, step):
    # hopping in profile: the body tilted up to the shoulder, the long feathers and the tail
    # behind and down; the neck out of the ruff, up and over, the head hung before the chest; on
    # the hop the wings go up over the back, a fan, and the head pecks forward or draws back
    lift = abs(step)
    bx = cx - d * 2.8
    hx, hy = bx + d * (15.6 + step * 1.0), base - 21.4 + step * 1.6

    def wing(far):
        ox, oy = (bx + d * 6.6, base - 20.2) if far else (bx + d * 4.5, base - 18.5)
        pts, cov = (_VULT_RAISED, _VULT_RAISED_COVERT) if lift else (_VULT_FOLDED, _VULT_FOLDED_COVERT)
        shape = Poly(_face(pts, ox, oy, d, 8.0 if far else 0.0))
        if far:
            cel(draw, shape, shade(VULT_FLIGHT, 0.8), sh=None)
            return
        covert = Poly(_face(cov, ox, oy, d, 0.0))
        cel(draw, shape, VULT_FLIGHT, sh=(1.0, 1.0), regions=_marks([shape], [(covert, VULT_WING)], (1.0, 1.0)))

    def leg(near):
        sw = step * (1.0 if near else -1.0)
        off, up = (0.0, 0.0) if near else (2.4, 0.8)
        hipx = bx + d * (0.8 + off)
        fx, fy = hipx + d * (0.8 + sw * 2.4), base - 3.3 - up - (1.2 if sw < 0 else 0.0)
        cel(draw, Limb([(hipx, base - 6.4), (fx, fy)], [1.6, 1.4]), VULT_FOOT if near else shade(VULT_FOOT, 1.0), sh=None, lw=0.8)
        _vult_foot(draw, fx, fy + 0.4, d, far=not near)

    # the tail: three blunt feathers, behind and down
    tail = [Limb([(bx - d * 7.0, base - 10.6), (bx - d * (17.0 - k * 2.4), base - 7.4 + k * 2.6)], [3.2, 1.9]) for k in (0, 1, 2)]
    blob(draw, tail, VULT_FLIGHT, sh=(0.6, 0.6))
    wing(True)
    leg(False)
    body = [Poly(_face(arc_pts(0.0, 0.0, 9.8, 7.4, 0, 360, 20)[:-1], bx - d * 1.4, base - 12.8, d, -22.0)), Ell(bx + d * 0.8, base - 8.0, 4.0, 3.8)]
    blob(draw, body, VULT, sh=(1.2, 1.1))
    leg(True)
    wing(False)
    # the beak; the neck and the head, one bare red mass; and the ruff over the neck's root
    neck = _bez((bx + d * 6.4, base - 19.6), (bx + d * (12.8 + step * 0.4), base - 32.0 + step * 1.0), (hx - d * 1.0, hy - 1.2), 7)
    beak = Poly(_face([(2.0, -2.7), (6.6, -2.2), (9.0, 0.0), (8.6, 4.8), (6.8, 2.0), (2.0, 2.3)], hx, hy, d, 0.0))
    hook = Poly(_face([(7.4, 1.2), (11.0, 1.2), (11.0, 7.0), (6.0, 7.0)], hx, hy, d, 0.0))
    cel(draw, beak, VULT_BEAK, sh=None, regions=[(hook, VULT_HOOK)], lw=0.8)
    blob(draw, [Limb(neck, [2.7, 2.6, 2.5, 2.4, 2.3, 2.3, 2.3, 2.3], cap=False), Ell(hx, hy, 4.5, 4.1)], VULT_HEAD, sh=(0.9, 0.9))
    _vult_eye(draw, hx + d * 1.4, hy - 0.8, d)
    ruff = [Ell(bx + d * 6.0, base - 18.4, 4.6, 4.2), _tuft(bx + d * 8.2, base - 15.8, d * 1.6, 3.2, 1.9), _tuft(bx + d * 5.2, base - 15.2, d * 0.2, 3.6, 1.9),
            _tuft(bx + d * 2.6, base - 17.0, -d * 2.6, 2.4, 1.9), _tuft(bx + d * 2.8, base - 20.6, -d * 2.4, -1.2, 1.8), _tuft(bx + d * 9.4, base - 19.2, d * 2.4, 0.6, 1.8)]
    blob(draw, ruff, VULT_RUFF, sh=(0.9, 0.9))


def draw_mob_vulture(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=VULT_HOP)
    step = float(ph)
    if d:
        _vulture_side(draw, cx, base, d, step)
        return
    lift = abs(step)

    def legs():
        for s in (-1, 1):
            up = 1.4 if step * s > 0 else 0.0
            fx, fy = cx + s * 3.8, base - 3.4 - up
            cel(draw, Limb([(cx + s * 3.4, base - 6.4), (fx, fy)], [1.6, 1.4]), VULT_FOOT, sh=None, lw=0.8)
            _vult_foot(draw, fx, fy + 0.3)

    if back:
        # hopping away: the two wings a black cloak that meets down the middle of the back, the
        # tail under it, the ruff across the top and the bald head beyond
        legs()
        cel(draw, Ell(cx, base - 12.6, 8.2, 9.4), VULT, sh=(1.2, 1.1))
        tail = [Limb([(cx + k * 1.0, base - 9.0), (cx + k * 4.4, base - 2.2 + abs(k) * 0.8)], [2.6, 2.0]) for k in (-1, 0, 1)]
        blob(draw, tail, VULT_FLIGHT, sh=(0.6, 0.6))
        for s in (-1, 1):
            _vult_wing(draw, cx, base, s, lift, back=True)
        cel(draw, Ell(cx - step * 0.7, base - 27.4, 5.2, 4.8), VULT_HEAD, sh=(0.9, 0.9))
        ruff = [Ell(cx, base - 22.0, 7.4, 3.6)] + [_tuft(cx + k, base - 19.8, k * 0.2, 3.6, 1.9) for k in (-5.0, -1.8, 1.8, 5.0)]
        ruff += [_tuft(cx + s * 6.4, base - 22.2, s * 2.8, 0.8, 1.7) for s in (-1, 1)]
        blob(draw, ruff, VULT_RUFF, sh=(0.9, 0.9))
        return
    # coming at the camera: the wings' wrists up either side of the head, their long feathers
    # hanging, the body between them; the bald head big and low before the chest over its white
    # collar, the beak down the middle of it
    for s in (-1, 1):
        _vult_wing(draw, cx, base, s, lift)
    legs()
    cel(draw, Ell(cx, base - 12.6, 8.4, 9.6), VULT, sh=(1.2, 1.1))
    ruff = [Ell(cx, base - 18.8, 8.2, 4.2)] + [_tuft(cx + k, base - 16.0, k * 0.2, 3.8, 2.0) for k in (-5.6, -2.0, 2.0, 5.6)]
    ruff += [_tuft(cx + s * 7.2, base - 19.2, s * 2.8, 1.0, 1.8) for s in (-1, 1)]
    blob(draw, ruff, VULT_RUFF, sh=(0.9, 0.9))
    hx, hy = cx + step * 0.7, base - 25.4 + lift * 0.8
    cel(draw, Ell(hx, hy, 5.7, 5.3), VULT_HEAD, sh=(1.0, 1.0))
    beak = Poly([(hx - 2.4, hy + 0.6), (hx + 2.4, hy + 0.6), (hx + 2.1, hy + 5.0), (hx, hy + 8.8), (hx - 2.1, hy + 5.0)])
    hook = Poly([(hx - 3.0, hy + 6.2), (hx + 3.0, hy + 6.2), (hx + 3.0, hy + 10.0), (hx - 3.0, hy + 10.0)])
    cel(draw, beak, VULT_BEAK, sh=(0.9, 0.0), regions=[(hook, VULT_HOOK)], lw=0.8)
    for s in (-1, 1):
        _vult_eye(draw, hx + s * 3.4, hy - 0.4, -s, 0.85)


# ===================================================================
# SAGUARO -- the mesas' mob: a great cactus that has pulled up its roots, a ribbed green trunk as
# tall as the frame, two thick arms held up, a face of three dark hollows, a pink flower
# ===================================================================

# Its ground is golden sand and cracked earth under red rock, where the scenery's cacti are small
# and round-armed and friendly. This one is the tallest thing a frame allows and a deeper green
# than they are, prickled along every edge, and it has a face: two hollows with a dim orange light
# far back in each and a jagged slot under them, nothing like an eye. One arm is higher than the
# other, and stays its own left arm as it turns. The roster's Treant is a brown trunk under a
# round green crown on two legs; this is a green column with no crown at all, on a tangle of roots.
SAG = (36, 118, 72)
SAG_DK = (22, 82, 68)
SAG_SPINE = (252, 246, 206)
SAG_HOLLOW = (24, 38, 44)
SAG_GLOW = (255, 150, 44)
SAG_FLOWER = (255, 120, 170)
SAG_FLOWER_EYE = (255, 224, 96)
SAG_ROOT = (136, 86, 66)

# The trunk from its foot at (0, 0), up the page
_SAG_TRUNK = [(-7.4, 1.6), (-8.3, -8.0), (-8.6, -22.0)] + arc_pts(0.0, -34.6, 8.4, 8.6, 180, 360, 14) + [(8.6, -22.0), (8.3, -8.0), (7.4, 1.6)]
_SAG_ARM_W = (4.5, 4.5, 4.7, 4.6, 4.3)


def _sag_arm(s, y0, reach, tip, bend=0.0):
    """An arm's middle line: out of the trunk at `y0` on the side `s`, round an elbow `reach`
    out, and up to `tip`, its end `bend` further out than its elbow."""
    return [(s * 5.0, y0 + 1.0), (s * (reach - 5.4), y0 + 1.9), (s * (reach - 1.4), y0 + 0.5), (s * (reach + bend * 0.2), y0 - 4.2), (s * (reach + bend), tip)]


def _sag_plant(draw, place, arms, trunk_spikes, face=None):
    """The trunk and its arms, one mass: `place` puts the trunk's own points on the page, each of
    `arms` is (side, middle line), `trunk_spikes` the (side, height) of the prickles on the
    trunk's own edge. Then the furrows between its ribs, and the pale spines down them, left off
    wherever `face` (a list of (x, y, r)) says the face is."""
    def put(pts):
        return Poly(place(pts))

    shapes = [put(_SAG_TRUNK)]
    furrows = [Limb([(k * 1.2, -42.0), (k * 3.3, -37.0), (k * 3.4, -2.0)], 0.55, cap=False).pts for k in (-1, 1)]
    spines = [(x, y) for x in (-6.1, 0.0, 6.1) for y in ((-6.0, -14.0, -22.0, -30.0, -38.0) if x else (-10.0, -18.0, -26.0, -34.0, -41.0))]
    for (sd, y) in trunk_spikes:
        shapes.append(Poly(place(_tuft(sd * 7.6, y, sd * 3.0, -0.9, 1.3).pts)))
    for (sd, line) in arms:
        shapes.append(put(Limb(line, _SAG_ARM_W).pts))
        (ex, ey), (tx, ty) = line[3], line[4]
        n = max(2, int(round((ey - ty) / 6.4)))
        for i in range(n + 1):
            t = i / float(n)
            x, y = ex + (tx - ex) * t, ey + (ty - ey) * t
            shapes.append(Poly(place(_tuft(x + sd * 3.6, y, sd * 3.0, -0.9, 1.3).pts)))
            if i < n:
                spines += [(x - 2.3, y - 2.6), (x + 2.3, y - 2.6)]
        shapes.append(Poly(place(_tuft(tx, ty - 3.6, sd * 0.6, -3.0, 1.3).pts)))
        shapes.append(Poly(place(_tuft(line[1][0], line[1][1] + 3.6, -sd * 0.4, 3.0, 1.3).pts)))
        furrows.append(Limb([(ex - sd * 0.2, ey + 1.0), (tx, ty + 0.5)], 0.55, cap=False).pts)
    blob(draw, shapes, SAG, sh=(1.7, 1.2), regions=[(_Band(shapes, (1.5, 1.2)), lit(SAG, 0.9))] + [(put(f), SAG_DK) for f in furrows])
    for (x, y) in spines:
        if face and any(abs(x - fx) < fr and abs(y - fy) < fr for (fx, fy, fr) in face):
            continue
        put([(x, y - 0.95), (x + 0.95, y), (x, y + 0.95), (x - 0.95, y)]).draw(draw, fill=SAG_SPINE)


def _sag_flower(draw, x, y, k=1.0):
    petals = [Ell(x + 2.3 * k * math.cos(math.radians(a)), y + 2.3 * k * math.sin(math.radians(a)), 2.1 * k, 2.1 * k) for a in (-90, -18, 54, 126, 198)]
    blob(draw, petals, SAG_FLOWER, sh=(0.7, 0.7))
    Ell(x, y, 1.5 * k, 1.5 * k).draw(draw, fill=SAG_FLOWER_EYE)


def _sag_roots(draw, x, y, toes, lift, far=False):
    """A foot of roots from under the trunk at (x, y): each of `toes` is where one ends."""
    roots = [Limb(_bez((x, y), (tx * 0.7 + x * 0.3, y - 0.6 - lift), (tx, ty - lift), 4), [3.0, 2.8, 2.4, 1.9, 1.3]) for (tx, ty) in toes]
    blob(draw, roots, shade(SAG_ROOT, 0.9) if far else SAG_ROOT, sh=(0.7, 0.7))


def _saguaro_side(draw, cx, base, d, step):
    # lumbering in profile: the column leant into its stride, an arm before it and an arm behind
    # (the high one leads), the face on the leading side; on one stride the leading arm comes
    # down and forward, a blow, on the other the trailing arm goes up
    lean = 4.0 + 5.0 * abs(step)
    bx = cx - d * (3.2 + 1.2 * abs(step))
    fy = base - 5.6 + abs(step) * 0.8

    def place(pts):
        return _face(pts, bx, fy, d, lean)

    for (k, sw) in ((1, step), (-1, -step)):
        lift = 1.8 if sw > 0 else 0.0
        ox = bx + d * k * 3.0
        _sag_roots(draw, ox, base - 7.0, [(ox + d * (k * 7.6 + sw * 2.0), base - 1.5), (ox + d * (k * 2.4 + sw * 2.0), base - 0.9), (ox + d * (-k * 1.6 + sw * 1.4), base - 1.6)], lift, far=k > 0)
    fore = _sag_arm(1, -21.5, 13.6, -27.4, 4.4) if step > 0 else _sag_arm(1, -21.5, 13.6, -35.0 if step == 0 else -33.0)
    aft = _sag_arm(-1, -16.0, 13.6, -31.6, 1.0) if step < 0 else _sag_arm(-1, -16.0, 13.6, -27.0)
    _sag_plant(draw, place, [(1, fore), (-1, aft)], [(-1, -5.0), (-1, -25.0), (-1, -31.5), (-1, -38.0), (1, -5.0), (1, -11.5), (1, -31.0)], face=[(4.4, -32.0, 3.6), (5.6, -23.0, 4.6)])
    # the face, on the leading side: one hollow with its light, the jagged slot under it running
    # out to the edge
    gape = 1.3 * abs(step)
    Poly(place([(1.6, -35.8), (6.9, -33.6), (7.0, -31.0), (5.6, -29.2), (2.8, -29.2), (1.6, -31.4)])).draw(draw, fill=SAG_HOLLOW)
    gx, gy = place([(4.8, -31.2)])[0]
    Ell(gx, gy, 1.35, 1.25).draw(draw, fill=SAG_GLOW)
    Ell(gx, gy, 0.5, 0.5).draw(draw, fill=(255, 226, 140))
    mouth = Poly(place([(1.6, -25.4), (3.4, -23.7), (5.2, -25.7), (7.0, -23.7), (10.0, -25.6), (10.0, -20.8 + gape), (7.8, -22.2 + gape), (6.0, -20.3 + gape),
                        (4.2, -22.3 + gape), (2.4, -20.7 + gape)]))
    clipped(draw, Poly(place(_SAG_TRUNK)).scaled(0.97, bx, base - 28.0), lambda layer: mouth.draw(layer, fill=SAG_HOLLOW))
    fx, top = place([(2.6, -43.4)])[0]
    _sag_flower(draw, fx, top)


def draw_mob_saguaro(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    step = float(ph)
    if d:
        _saguaro_side(draw, cx, base, d, step)
        return
    # head-on and from behind: the column, an arm either side of it, the higher its own left
    # (the camera's right head-on, its left from behind). It rocks onto the planted foot, and the
    # arm on that side comes down and forward
    m = -1 if back else 1
    sway = abs(step)
    px, py = cx + step * 0.6, base - 5.6 + sway * 0.9

    def place(pts):
        return xform(pts, px, py, step * 2.4)

    for s in (-1, 1):
        lift = 1.8 if step * s < 0 else 0.0
        rx = cx + s * 4.0
        _sag_roots(draw, rx, base - 7.0, [(rx + s * 10.4, base - 1.7), (rx + s * 4.4, base - 0.7), (rx - s * 2.2, base - 1.6)], lift)
    arms = []
    for s in (-1, 1):
        y0, tip = (-21.5, -35.6) if s == m else (-16.0, -27.2)
        if step * s > 0:        # this side's arm swings: down and toward the camera (or away from it)
            tip += 6.6 if not back else 4.6
        arms.append((s, _sag_arm(s, y0, 15.9, tip, 0.8 if step * s > 0 else 0.0)))
    spikes = [(m, -5.0), (m, -11.5), (m, -31.0), (-m, -5.0), (-m, -25.0), (-m, -31.5)]
    if back:
        _sag_plant(draw, place, arms, spikes)
        fx, fy = place([(-1.8, -43.4)])[0]
        _sag_flower(draw, fx, fy)
        return
    _sag_plant(draw, place, arms, spikes, face=[(0.0, -32.0, 7.4), (0.0, -23.4, 6.6)])
    gape = 1.4 * sway
    for s in (-1, 1):
        Poly(place([(s * 1.3, -33.4), (s * 6.1, -35.4), (s * 6.5, -31.9), (s * 5.3, -29.8), (s * 2.7, -29.8), (s * 1.3, -31.3)])).draw(draw, fill=SAG_HOLLOW)
        gx, gy = place([(s * 3.9, -31.5)])[0]
        Ell(gx, gy, 1.25, 1.15).draw(draw, fill=SAG_GLOW)
        Ell(gx, gy, 0.5, 0.5).draw(draw, fill=(255, 226, 140))
    Poly(place([(-5.6, -25.6), (-3.7, -23.8), (-1.9, -25.9), (0.0, -23.8), (1.9, -25.9), (3.7, -23.8), (5.6, -25.6), (4.6, -22.0 + gape), (2.8, -20.3 + gape),
                (0.9, -22.3 + gape), (-0.9, -20.3 + gape), (-2.8, -22.3 + gape), (-4.6, -20.5 + gape)])).draw(draw, fill=SAG_HOLLOW)
    fx, fy = place([(1.8, -43.4)])[0]
    _sag_flower(draw, fx, fy)


# ===================================================================
# HIPPO -- the oases' mob: a barrel of grey-purple as wide as its tile, pink underneath, an
# enormous square muzzle, small ears and eyes set high, a mouth that gapes on every stride
# ===================================================================

# Its ground is green grass and pale sand round a pool, so it is neither: a grey-purple darker
# than both, with pink where a hippo is pink (the belly, the lips and chin, inside the ears, a
# ring round each eye). At a stand its mouth is one long line across a muzzle half the width of
# the tile; on a stride the head goes back and the mouth is a pink cave, two ivory tusks up from
# the lower jaw and two down from the upper. Nothing in the roster is this shape: the Bear is a
# brown barrel upright on its haunches, the Gorilla a dark knuckle-walker.
HIPPO = (126, 110, 162)
HIPPO_DK = (96, 84, 138)
HIPPO_PINK = (244, 162, 178)
HIPPO_MOUTH = (224, 80, 110)
HIPPO_THROAT = (136, 42, 80)
HIPPO_TONGUE = (252, 140, 152)
HIPPO_TUSK = (255, 246, 214)
HIPPO_EYE = (36, 28, 46)
HIPPO_NOSE = (70, 54, 100)
HIPPO_NAIL = (252, 220, 212)
HIPPO_TUSK_LINE = (170, 120, 110)


def _hippo_eye(draw, x, y, side, k=1.0):
    """A small dark bead in a pink ring, under a heavy lid that comes down toward the muzzle
    (`side` is the way the muzzle's middle is from it, across the page)."""
    ring = Ell(x, y, 3.0 * k, 2.8 * k)
    ring.draw(draw, fill=HIPPO_PINK)

    def inside(layer):
        Ell(x, y + 0.6 * k, 1.5 * k, 1.6 * k).draw(layer, fill=HIPPO_EYE)
        Ell(x - 0.5 * k, y + 0.1 * k, 0.5 * k, 0.5 * k).draw(layer, fill=(255, 255, 255))
        Poly([(x + side * 3.6 * k, y - 0.5 * k), (x - side * 3.6 * k, y - 1.8 * k), (x - side * 3.6 * k, y - 4.0 * k), (x + side * 3.6 * k, y - 4.0 * k)]).draw(layer, fill=HIPPO)
        stroke(layer, [(x + side * 3.6 * k, y - 0.5 * k), (x - side * 3.6 * k, y - 1.8 * k)], 0.8, HIPPO_NOSE)

    clipped(draw, ring, inside)
    ring.draw(draw, fill=None, outline=ink(HIPPO), width=0.8)


def _hippo_tusk(draw, pts, far=False):
    cel(draw, Poly(pts), shade(HIPPO_TUSK, 1.0) if far else HIPPO_TUSK, sh=None, line_color=HIPPO_TUSK_LINE, lw=0.6)


def _hippo_nails(draw, pts):
    for (x, y) in pts:
        Ell(x, y, 1.4, 1.15).draw(draw, fill=HIPPO_NAIL)


# The head in profile from the hinge of its jaw, facing right. Over the hinge: the skull, the
# muzzle (a box with its corners rounded off), and the two bumps a hippo keeps above the water,
# its eye and its nostril. Under it: the lower jaw.
_HIPPO_MUZZLE = [(1.0, 1.3), (1.0, -8.4)] + arc_pts(12.4, -4.4, 4.2, 4.2, 270, 360, 6) + arc_pts(14.0, -1.0, 2.6, 2.4, 0, 90, 5) + [(8.0, 1.5)]
_HIPPO_JAW = [(-3.4, 0.2), (3.0, 1.2), (11.0, 1.4), (15.4, 0.8)] + arc_pts(13.0, 3.6, 3.2, 3.4, -30, 90, 6) + [(4.0, 7.2), (-1.0, 6.4), (-3.6, 3.6)]


def _hippo_side(draw, cx, base, d, step):
    # lumbering in profile: the barrel, the pink of the belly along its foot, four short legs
    # in diagonal pairs, the head low before the shoulder; on the stride the skull goes back and
    # the jaw down, and the mouth is open to its hinge
    g = abs(step)
    bx = cx + d * 0.2
    hx, hy = bx + d * 7.6, base - 17.2

    def up(pts):
        return _face(pts, hx, hy, d, -25.0 * g)

    def low(pts):
        return _face(pts, hx, hy, d, 21.0 * g)

    def leg(x, phase, near):
        sw = step * phase * (1.0 if near else -1.0) * 2.6
        lift = 1.4 if sw < 0 else 0.0
        off, rise = (0.0, 0.0) if near else (3.4, 1.0)
        x0 = bx + d * (x + off)
        x1 = x0 + d * sw
        fy = base - 4.5 - rise - lift
        cel(draw, Limb([(x0, base - 13.0), (x0 + d * sw * 0.5, base - 8.6 - rise), (x1, fy)], [5.4, 5.1, 4.7]), HIPPO if near else shade(HIPPO, 1.3), sh=(1.0, 0.4))
        if near:
            _hippo_nails(draw, [(x1 + d * 3.3, fy + 2.4), (x1 + d * 0.6, fy + 3.3)])

    tail = _bez((bx - d * 19.4, base - 27.0), (bx - d * 23.2, base - 25.0), (bx - d * (21.6 - step * 0.9), base - 19.0), 5)
    blob(draw, [Limb(tail, [2.0, 1.9, 1.7, 1.5, 1.3, 1.2]), _tuft(tail[-1][0], tail[-1][1] - 0.6, -d * 0.4 + step * 0.4, 4.0, 1.7)], HIPPO_DK, sh=None)
    leg(5.4, 1.0, False)
    leg(-15.0, -1.0, False)
    leg(5.4, 1.0, True)
    leg(-15.0, -1.0, True)
    body = [Ell(bx - d * 5.0, base - 19.8, 16.2, 12.8), Ell(bx - d * 13.0, base - 18.8, 8.2, 11.6), Ell(bx + d * 4.4, base - 20.6, 8.6, 11.4)]
    saddle = Poly([(bx - d * 26.0, base - 40.0), (bx + d * 16.0, base - 40.0), (bx + d * 16.0, base - 28.4), (bx + d * 6.0, base - 26.8), (bx - d * 8.0, base - 27.6),
                   (bx - d * 17.0, base - 25.0), (bx - d * 26.0, base - 20.4)])
    belly = Poly([(bx - d * 26.0, base - 13.2), (bx - d * 13.0, base - 11.4), (bx - d * 1.0, base - 11.2), (bx + d * 9.0, base - 13.2), (bx + d * 16.0, base - 15.0),
                  (bx + d * 16.0, base), (bx - d * 26.0, base)])
    blob(draw, body, HIPPO, sh=(1.7, 1.5), regions=_marks(body, [(saddle, HIPPO_DK), (belly, HIPPO_PINK)], (1.7, 1.5)))
    # the head: the open mouth and its tusks, the lower jaw over their roots, then the skull with
    # its muzzle, and on top of it the nostril, the eye and the ear
    if g:
        Poly(up([(-1.0, 0.6), (3.0, 1.2), (11.0, 1.4), (15.8, 0.6)]) + low([(15.2, 1.0), (11.0, 1.6), (3.0, 1.4)])).draw(draw, fill=HIPPO_MOUTH)
        Poly(up([(-1.0, 0.6), (6.6, 1.3)]) + low([(6.6, 1.5)])).draw(draw, fill=HIPPO_THROAT)
        _hippo_tusk(draw, up([(7.6, 0.4), (10.6, 0.4), (9.6, 4.6)]), far=True)
        _hippo_tusk(draw, low([(7.4, 2.8), (10.8, 2.6), (9.8, -4.2)]), far=True)
        _hippo_tusk(draw, low([(11.0, 3.0), (14.8, 2.6), (13.6, -5.8)]))
        _hippo_tusk(draw, up([(11.6, -0.6), (15.0, -0.8), (13.6, 5.2)]))
    cel(draw, Poly(low(_HIPPO_JAW)), HIPPO_PINK, sh=(0.0, 1.2))
    skull = [Poly(up(_HIPPO_MUZZLE)), Poly(up(arc_pts(1.0, -4.6, 6.6, 7.0, 0, 360, 18)[:-1])), Poly(up(arc_pts(0.2, 0.6, 5.6, 6.2, 0, 360, 16)[:-1])),
             Poly(up(arc_pts(4.8, -10.2, 3.3, 3.1, 0, 360, 12)[:-1])), Poly(up(arc_pts(13.4, -7.6, 2.9, 2.4, 0, 360, 10)[:-1]))]
    blob(draw, skull, HIPPO, sh=(1.3, 1.2))
    if not g:
        stroke(draw, up([(-1.0, -1.4), (1.2, 0.9), (8.0, 1.6), (16.0, 1.0)]), 1.0, HIPPO_NOSE)
    nx, ny = up([(14.2, -7.8)])[0]
    Ell(nx, ny, 1.35, 1.0).draw(draw, fill=HIPPO_NOSE)
    ear = Poly(up(arc_pts(-2.6, -11.2, 2.6, 3.3, 0, 360, 12)[:-1]))
    cel(draw, ear, HIPPO, sh=(0.6, 0.6))
    Poly(up(arc_pts(-2.4, -11.0, 1.3, 1.9, 0, 360, 10)[:-1])).draw(draw, fill=HIPPO_PINK)
    ex, ey = up([(5.0, -10.0)])[0]
    _hippo_eye(draw, ex, ey, d, 0.9)


def draw_mob_hippo(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    step = float(ph)
    if d:
        _hippo_side(draw, cx, base, d, step)
        return
    g = abs(step)
    bx = cx + step * 0.7

    def leg(s, lift, col):
        lx = cx + s * 13.4
        cel(draw, Limb([(lx - s * 0.6, base - 14.0), (lx, base - 4.9 - lift)], [5.9, 5.3]), col, sh=(1.2, 0.5))
        return lx

    if back:
        # lumbering away: the rump is all of it, the hind legs under it one mass with it, the
        # belly's pink between them, the tail down the middle, the back of the head and the ears
        # beyond
        for s in (-1, 1):
            cel(draw, Ell(bx + s * 8.8, base - 34.6, 3.2, 3.4), shade(HIPPO, 0.7), sh=(0.6, 0.6))
        cel(draw, Ell(bx, base - 30.0, 11.6, 6.6), shade(HIPPO, 0.7), sh=(1.2, 1.0))
        mass = [Ell(bx, base - 19.4, 23.4, 14.8)]
        for s in (-1, 1):
            lift = 1.6 if step * s > 0 else 0.0
            lx = cx + s * 13.2
            mass.append(Limb([(lx - s * 0.6, base - 14.0), (lx, base - 4.9 - lift)], [5.9, 5.3]))
        spine = Poly(_bez((bx - 26.0, base - 24.0), (bx, base - 20.0), (bx + 26.0, base - 24.0), 8) + [(bx + 26.0, base - 40.0), (bx - 26.0, base - 40.0)])
        under = Poly(_bez((bx - 7.2, base - 8.6), (bx, base - 6.6), (bx + 7.2, base - 8.6), 6) + [(bx + 7.2, base), (bx - 7.2, base)])
        blob(draw, mass, HIPPO, sh=(1.7, 1.5), regions=_marks(mass, [(spine, HIPPO_DK), (under, HIPPO_PINK)], (1.7, 1.5)))
        for s in (-1, 1):
            stroke(draw, _bez((cx + s * 7.4, base - 4.6), (cx + s * 7.0, base - 9.0), (cx + s * 10.0, base - 11.6), 5), 0.8, ink(HIPPO))
        tail = [(bx, base - 26.6), (bx + step * 0.7, base - 22.6), (bx + step * 1.8, base - 19.0)]
        blob(draw, [Limb(tail, [2.4, 2.0, 1.5]), _tuft(tail[-1][0], tail[-1][1] - 0.8, step * 0.8, 4.6, 1.9)], shade(HIPPO_DK, 0.8), sh=None)
        return
    # coming at the camera: the barrel behind, darker, the forelegs under it, and the head before
    # it all: ears, eyes on their two bumps, and the muzzle, as wide as the forelegs stand apart.
    # On the stride the upper jaw goes up and the lower one down
    for s in (-1, 1):
        cel(draw, Ell(cx + s * 18.8, base - 5.6, 4.4, 5.2), shade(HIPPO_DK, 0.9), sh=(0.6, 0.6))
    cel(draw, Ell(bx, base - 19.6, 23.4, 14.6), HIPPO_DK, sh=(1.7, 1.5))
    for s in (-1, 1):
        lift = 1.6 if step * s > 0 else 0.0
        lx = leg(s, lift, HIPPO)
        _hippo_nails(draw, [(lx + k * 3.0, base - 1.0 - lift - abs(k) * 0.7) for k in (-1, 0, 1)])
    hy = base - 25.2 - g * 1.0
    my = base - 14.0
    for s in (-1, 1):
        cel(draw, Ell(bx + s * 11.8, hy - 8.4, 3.3, 3.5), HIPPO, sh=(0.6, 0.6))
        Ell(bx + s * 11.8, hy - 8.0, 1.7, 2.0).draw(draw, fill=HIPPO_PINK)
    skull = [Ell(bx, hy, 13.2, 9.4), Ell(bx - 8.0, hy - 6.2, 4.1, 3.9), Ell(bx + 8.0, hy - 6.2, 4.1, 3.9)]
    blob(draw, skull, HIPPO, sh=(1.4, 1.2))
    for s in (-1, 1):
        _hippo_eye(draw, bx + s * 8.0, hy - 6.2, -s)
    if not g:
        muzzle = Poly(arc_pts(bx, my - 3.0, 12.8, 7.2, 200, 340, 10) + _bez((bx + 12.2, my - 5.2), (bx + 17.6, my + 1.0), (bx + 15.0, my + 6.0), 5) +
                      arc_pts(bx, my + 4.8, 15.2, 4.8, 15, 165, 12) + _bez((bx - 15.0, my + 6.0), (bx - 17.6, my + 1.0), (bx - 12.2, my - 5.2), 5))
        line = _bez((bx - 15.4, my + 1.6), (bx, my + 5.6), (bx + 15.4, my + 1.6), 10)
        chin = Poly(line + [(bx + 19.0, my + 12.0), (bx - 19.0, my + 12.0)])
        cel(draw, muzzle, HIPPO, sh=(1.5, 1.3), regions=_marks([muzzle], [(chin, HIPPO_PINK)], (1.5, 1.3)))
        stroke(draw, [(bx - 15.0, my + 0.4)] + line + [(bx + 15.0, my + 0.4)], 1.0, HIPPO_NOSE)
        for s in (-1, 1):
            Poly(xform(arc_pts(0.0, 0.0, 2.1, 1.4, 0, 360, 10)[:-1], bx + s * 5.6, my - 5.4, s * 24.0)).draw(draw, fill=HIPPO_NOSE)
        return
    # the mouth open: its pink cave, the dark of the throat, the tongue, the four tusks, then the
    # two jaws over their roots
    Poly([(bx - 13.8, my - 4.0), (bx + 13.8, my - 4.0), (bx + 14.4, my + 6.4), (bx - 14.4, my + 6.4)]).draw(draw, fill=HIPPO_MOUTH)
    Ell(bx, my - 0.4, 7.4, 3.6).draw(draw, fill=HIPPO_THROAT)
    Ell(bx, my + 5.8, 8.6, 3.0).draw(draw, fill=HIPPO_TONGUE)
    for s in (-1, 1):
        _hippo_tusk(draw, [(bx + s * 7.8, my - 3.4), (bx + s * 11.4, my - 3.4), (bx + s * 9.9, my + 1.6)])
        _hippo_tusk(draw, [(bx + s * 9.0, my + 6.4), (bx + s * 13.4, my + 6.4), (bx + s * 12.0, my - 2.2)])
    upper = Poly(arc_pts(bx, my - 8.6, 12.8, 7.2, 200, 340, 10) + _bez((bx + 12.2, my - 10.8), (bx + 17.0, my - 6.0), (bx + 14.6, my - 2.8), 5) +
                 _bez((bx + 14.6, my - 2.8), (bx, my - 4.6), (bx - 14.6, my - 2.8), 8)[1:-1] + _bez((bx - 14.6, my - 2.8), (bx - 17.0, my - 6.0), (bx - 12.2, my - 10.8), 5))
    lip = _Band([upper], (0.0, -1.8))
    cel(draw, upper, HIPPO, sh=(1.5, 1.3), regions=[(lip, HIPPO_PINK)])
    for s in (-1, 1):
        Poly(xform(arc_pts(0.0, 0.0, 2.1, 1.4, 0, 360, 10)[:-1], bx + s * 5.6, my - 11.0, s * 24.0)).draw(draw, fill=HIPPO_NOSE)
    lower = Poly(_bez((bx - 14.8, my + 4.4), (bx, my + 8.6), (bx + 14.8, my + 4.4), 8) + _bez((bx + 14.8, my + 4.4), (bx + 16.6, my + 10.6), (bx + 9.5, my + 12.6), 4)[1:] +
                 _bez((bx - 9.5, my + 12.6), (bx - 16.6, my + 10.6), (bx - 14.8, my + 4.4), 4)[:-1])
    cel(draw, lower, HIPPO_PINK, sh=(0.0, 1.4))


MOB_DUNES_DRAW_FUNCTIONS = {
    'mob_scarab': draw_mob_scarab,
    'mob_vulture': draw_mob_vulture,
    'mob_saguaro': draw_mob_saguaro,
    'mob_hippo': draw_mob_hippo,
}


def main():
    for name, draw_func in MOB_DUNES_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
