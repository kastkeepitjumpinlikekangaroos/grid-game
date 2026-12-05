#!/usr/bin/env python3
"""Generate sprites/raptor.png -- the Raptor.

A bird of prey, specifically a bald eagle, so that it can never be mistaken
for the Hawk (a slate-blue falcon), the Griffin or the Harpy: a big white head
whose feathers end in a ragged hood over the shoulders, a heavy brow over
yellow eyes with black pupils, a huge hooked yellow beak, a dark brown body,
folded wings with their primaries fanned at the tips, a white tail fan (seen
in profile and from behind, never head-on) and yellow taloned feet. A war
eagle: a sky stone set in pale gold hangs on its breast from a blue harness,
and blue jesses band its legs.

It lays itself out and poses itself (sprite_base, "Poses"). A bird is never
still: standing, its breast swells, its hackles and crown lift, its wings
shrug, its tail tips, and its head turns (to one side head-on, until the hook
of its beak shows past its head from behind; a nod in profile). To attack it
throws its wings up and open and screams ("ready": the tallest it ever is),
then throws its talons forward off the ground, the wings beaten down and back
and the rake of its claws hanging in the air ("strike": low and long).
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, Ell, Limb, Poly, RRect, arc_pts, blob, cel, gem, generate_character, pose,
    shade, slash, sparkle, stroke,
)

WHITE_F = (248, 246, 240)
WHITE_SH = (208, 212, 228)
WHITE_LINE = (124, 126, 160)       # the head's line: a slate, lighter than the kit's ink for white
BROWN = (118, 78, 50)
BROWN_LT = (170, 122, 76)
WING = (92, 60, 44)
BEAK = (252, 198, 56)
FEET = (248, 190, 64)
TALON = (58, 48, 52)
IRIS = (255, 216, 60)
PUPIL = (34, 26, 30)
BROW = (72, 54, 62)
NAPE = (180, 188, 214)             # feather marks on the white: deeper than its shadow, to hold in a match
MOUTH_IN = (150, 44, 58)
HARNESS = (46, 104, 178)           # the blue of its harness and jesses
TRIM = (255, 226, 132)             # the pale gold its stone is set in
STONE = (96, 214, 244)
ARC = (216, 244, 255)              # the rake of its talons through the air: the wind's pale blue, rimmed
ARC_RIM = (64, 142, 214)           # in the harness's (pale gold was lost against its own yellow feet)


def _rot(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for (x, y) in pts]


def _tuft(x, y, ang, length, half):
    """One feather tip: a triangle standing on (x, y), pointing along `ang`."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return Poly([(x - half * sa, y + half * ca), (x + length * ca, y + length * sa), (x + half * sa, y - half * ca)])


def _head_shape(hx, hy, rx, ry, d, back=False, ruffle=0.0):
    """A round head whose white feathers end in a ragged hood: tips along its
    lower edge, lying over the shoulders. The crown is smooth until the bird
    ruffles (`ruffle`, 0 to 1 and a little over): then the hood's tips lift
    and a few feathers stand on the crown (head-on) or the nape (in profile)."""
    parts = [Ell(hx, hy, rx, ry)]
    grow = ruffle * 1.1
    if d:
        # (where on the head, which way it points, how long), facing right
        spec = [(66, 84, 2.4 + grow), (98, 96, 3.0 + grow), (124, 116, 3.2 + grow), (150, 142, 3.0 + grow),
                (176, 168, 2.2 + grow)]
        if ruffle:
            spec += [(204, 196, ruffle * 1.5), (228, 222, ruffle * 1.7), (252, 246, ruffle * 1.2)]
        for (a, dirn, ln) in spec:
            if d < 0:
                a, dirn = 180 - a, 180 - dirn
            x = hx + rx * 0.9 * math.cos(math.radians(a))
            y = hy + ry * 0.9 * math.sin(math.radians(a))
            parts.append(_tuft(x, y, dirn, ln + 1.0, 2.2))
        return parts
    spec = [(26, 46 - ruffle * 8, 2.2 + grow), (50, 68 - ruffle * 6, 3.0 + grow), (73, 83, 3.2 + grow)]
    if back:
        spec.append((90, 90, 3.4 + grow))
    if ruffle:
        spec += [(252, 250, ruffle * 1.5), (270, 270, ruffle * 1.9)]
    for (a, dirn, ln) in spec:
        for s in ((1, -1) if a not in (90, 270) else (1,)):
            aa, dd = (a, dirn) if s > 0 else (180 - a, 180 - dirn)
            x = hx + rx * 0.9 * math.cos(math.radians(aa))
            y = hy + ry * 0.9 * math.sin(math.radians(aa))
            parts.append(_tuft(x, y, dd, ln + 1.0, 2.2))
    return parts


def _head(draw, hx, hy, rx, ry, d, back=False, ruffle=0.0):
    blob(draw, _head_shape(hx, hy, rx, ry, d, back, ruffle), WHITE_F, sh=(1.3, 1.1), tone=WHITE_SH,
         line_color=WHITE_LINE, lw=0.8)


def _nape(draw, hx, hy, shift=0.0):
    """The back of the head: rows of feather tips down to the hood, so it is not a white ball."""
    for (x, y, w) in ((-5.6, -0.6, 1.7), (0.0, 0.2, 1.8), (5.6, -0.6, 1.7), (-2.9, 4.0, 1.8), (2.9, 4.0, 1.8),
                      (-7.6, 4.2, 1.5), (7.6, 4.2, 1.5), (0.0, 7.6, 1.8), (-5.2, 7.8, 1.6), (5.2, 7.8, 1.6)):
        k = 1.0 - 0.02 * y
        x = hx + x + shift * k
        stroke(draw, [(x - w, hy + y - 0.7), (x, hy + y + 0.8), (x + w, hy + y - 0.7)], 0.85, NAPE)


def _eye(draw, x, y, look=0.0, w=4.8, h=5.2):
    """An eagle's eye: all yellow iris round a black pupil, no white."""
    rx, ry = w / 2.0, h / 2.0
    cel(draw, Ell(x, y, rx, ry), IRIS, sh=None, line_color=BROW, lw=0.6)
    px = x + look * rx * 0.3
    Ell(px, y + 0.4, rx * 0.46, ry * 0.52).draw(draw, fill=PUPIL)
    Ell(px - rx * 0.3, y - ry * 0.16, 0.75, 0.75).draw(draw, fill=(255, 255, 255))


def _brow(draw, outer, inner, drop=2.0):
    """The brow ridge that makes an eagle look like an eagle: a white shelf
    over the eye, sloping down to the beak, with its shadow under it."""
    (ox_, oy_), (ix, iy) = outer, inner
    Poly([(ox_, oy_ - drop), (ix, iy - drop - 0.4), (ix, iy), (ox_, oy_)]).draw(draw, fill=WHITE_F)
    stroke(draw, [(ox_, oy_ - 0.1), (ix, iy + 0.1)], 1.0, BROW)


def _wing(draw, sx, sy, s, swing=0.0, back=False, near=True):
    """A folded wing hanging from the shoulder (sx, sy) on side `s`, seen
    head-on or from behind: darker than the body, a paler scalloped row of
    coverts across the shoulder, and three primaries fanned at the tip.
    From behind the two wings close over the back and meet at the spine."""
    if back:
        local = [(-5.4, -1.0), (1.6, -1.2), (4.8, 2.4), (5.3, 7.0), (4.4, 10.6), (2.6, 12.6), (1.6, 11.4),
                 (-0.6, 13.4), (-1.8, 11.6), (-3.6, 11.8), (-5.6, 8.0)]
        coverts = [(-3.6, 2.6, 2.6, 3.4), (0.4, 2.8, 2.6, 3.6), (3.6, 2.4, 2.4, 3.2), (0.0, -0.6, 7.0, 2.4)]
        splits = [((1.6, 11.4), (1.8, 7.0)), ((-1.8, 11.6), (-1.8, 7.2))]
    else:
        local = [(-2.0, -0.8), (2.4, -1.4), (5.0, 2.6), (5.6, 7.4), (5.3, 12.2), (4.2, 11.4), (3.2, 14.4),
                 (2.0, 12.6), (0.8, 13.6), (-1.0, 10.0), (-2.6, 4.6)]
        coverts = [(3.8, 2.2, 2.4, 3.3), (1.0, 2.6, 2.4, 3.5), (-1.6, 2.2, 2.2, 3.1), (1.0, -0.6, 5.0, 2.4)]
        splits = [((4.2, 11.4), (4.2, 7.0)), ((2.0, 12.6), (1.6, 7.4))]
    deg = -s * swing * 9.0

    def place(pts):
        return _rot([(sx + s * u, sy + v) for (u, v) in pts], sx, sy, deg)

    col = WING if near else shade(WING, 0.6)
    regions = []
    for (u, v, rx, ry) in coverts:
        c = place([(u, v)])[0]
        regions.append((Ell(c[0], c[1], rx, ry), BROWN_LT if near else shade(BROWN_LT, 0.6)))
    cel(draw, Poly(place(local)), col, sh=(0.9, 0.9), regions=regions)
    for seg in splits:
        stroke(draw, place(list(seg)), 0.6, shade(col, 1.6))


def _wing_side(draw, cx, base, d, lift=0.0):
    """The near wing in profile, folded along the body: wrist at the chest,
    primaries reaching back over the root of the tail."""
    local = [(3.8, -20.6), (-3.0, -22.0), (-9.0, -17.0), (-12.8, -10.4), (-11.0, -10.6), (-11.8, -7.6),
             (-9.6, -8.4), (-9.4, -5.8), (-5.6, -7.4), (1.0, -9.6), (4.8, -14.6)]
    px, py = cx + d * 2.0, base - 20.0
    deg = d * lift * 5.0

    def place(pts):
        return _rot([(cx + d * u, base + v) for (u, v) in pts], px, py, deg)

    regions = []
    for (u, v, rx, ry) in ((1.4, -17.2, 4.4, 3.6), (-3.2, -18.4, 4.0, 3.2), (3.2, -14.2, 2.6, 2.8)):
        c = place([(u, v)])[0]
        regions.append((Ell(c[0], c[1], rx, ry), BROWN_LT))
    cel(draw, Poly(place(local)), WING, sh=(0.8, 1.0), regions=regions)
    for seg in (((-11.0, -10.6), (-6.6, -13.6)), ((-9.6, -8.4), (-4.6, -11.6))):
        stroke(draw, place(list(seg)), 0.6, shade(WING, 1.6))


# A wing thrown open, in a frame of its own: +x along it from the shoulder to the tip of its first
# primary, the flight feathers' tips down its trailing edge (+y)
_OPEN = ((0.0, -2.8), (8.0, -4.8), (16.0, -4.0), (24.0, -1.4), (21.6, 0.9), (23.4, 3.2), (20.4, 4.2), (21.4, 7.2),
         (18.2, 7.2), (18.4, 10.4), (15.2, 9.4), (14.8, 12.0), (11.8, 10.0), (10.6, 12.4), (7.8, 10.0), (6.2, 11.8),
         (2.8, 8.4), (0.0, 4.6))
_OPEN_SPLITS = (((21.6, 0.9), (13.5, -0.2)), ((20.4, 4.2), (12.5, 1.8)), ((18.2, 7.2), (11.5, 3.6)),
                ((15.2, 9.4), (10.0, 5.0)), ((11.8, 10.0), (8.4, 5.4)), ((7.8, 10.0), (5.6, 5.2)))


def _wing_open(draw, sx, sy, s, ang, k=1.0, near=True, flip=1.0):
    """A wing thrown open from the shoulder (sx, sy). `ang` turns it from straight out to side
    `s` (negative is up); `flip` -1 hangs its flight feathers on the other side of it; `k` is its
    size. A paler band of coverts along the arm, a line between each two flight feathers."""
    a = math.radians(ang)
    c, sn = math.cos(a), math.sin(a)

    def place(pts):
        return [(sx + s * (u * c - v * flip * sn) * k, sy + (u * sn + v * flip * c) * k) for (u, v) in pts]

    col = WING if near else shade(WING, 0.6)
    arm = Limb(place([(1.0, 0.4), (8.0, -1.5), (15.6, -1.3)]), [3.5 * k, 3.3 * k, 2.2 * k])
    cel(draw, Poly(place(_OPEN)), col, sh=(0.9, 0.9), regions=[(arm, BROWN_LT if near else shade(BROWN_LT, 0.6))])
    for seg in _OPEN_SPLITS:
        stroke(draw, place(seg), 0.6, shade(col, 1.6))


def _jess(draw, x, y, near=True):
    """A band of blue leather round a leg."""
    cel(draw, RRect(x - 1.7, y - 0.9, x + 1.7, y + 0.9, 0.5), HARNESS if near else shade(HARNESS, 0.6), sh=None, lw=0.6)


def _foot(draw, x, y, d, near=True, back=False):
    col = FEET if near else shade(FEET, 0.6)
    if back:
        cel(draw, Ell(x, y + 0.7, 2.2, 1.4), shade(FEET, 0.4), sh=None, lw=0.7)
        return
    if d:
        cel(draw, Limb([(x, y + 0.2), (x - d * 1.9, y + 1.0)], [0.9, 0.6]), col, sh=None, lw=0.6)
        for k in (0.0, 1.0, 2.0):
            tx = x + d * (1.8 + k * 1.2)
            cel(draw, Limb([(x, y), (tx, y + 1.0 - k * 0.2)], [1.0, 0.8]), col, sh=None, lw=0.6)
            Poly([(tx, y + 0.3), (tx + d * 1.4, y + 1.0), (tx, y + 1.6)]).draw(draw, fill=TALON)
        return
    for k in (-1, 0, 1):
        tx = x + k * 2.0
        cel(draw, Limb([(x, y - 0.4), (tx, y + 0.9)], [1.05, 0.9]), col, sh=None, lw=0.6)
        Poly([(tx - 0.6, y + 1.2), (tx + 0.6, y + 1.2), (tx + k * 0.3, y + 2.4)]).draw(draw, fill=TALON)


def _talons(draw, x, y, ang, k=1.0, near=True, spread=36.0):
    """A foot thrown out to strike: three toes fanned about `ang` (degrees, 90 is down the
    screen), each ending in a hooked talon, and the pad they spring from."""
    col = FEET if near else shade(FEET, 0.6)
    for da in (-spread, spread, 0.0):
        a = math.radians(ang + da)
        ca, sa = math.cos(a), math.sin(a)
        tx, ty = x + ca * 4.2 * k, y + sa * 4.2 * k
        # the talon first, hooking in toward the middle toe, then the toe over its root
        h = math.radians(ang + da * 0.35)
        Poly([(tx - sa * 0.85 * k, ty + ca * 0.85 * k), (tx + math.cos(h) * 3.3 * k, ty + math.sin(h) * 3.3 * k),
              (tx + sa * 0.85 * k, ty - ca * 0.85 * k)]).draw(draw, fill=TALON if near else shade(TALON, 0.4))
        cel(draw, Limb([(x, y), (tx, ty)], [1.25 * k, 1.0 * k]), col, sh=None, lw=0.6)
    cel(draw, Ell(x, y, 1.7 * k, 1.6 * k), col, sh=(0.4, 0.4), lw=0.6)


def _beak_front(draw, hx, hy, gape=0.0, lean=0.0):
    """Head-on: wide at the cere between the eyes, hooking down past the chin. `gape` opens it
    (the hook lifts off a lower beak that drops, the mouth dark between them); `lean` carries
    its tip to one side, for a head half turned."""
    def at(u, v):
        return (hx + u + lean * (v - 0.4) / 11.4, hy + v)

    lift = gape * 1.3
    if gape:
        cel(draw, Poly([at(-3.1, 7.4), at(3.1, 7.4), at(2.4, 11.2 + gape * 2.0), at(0.0, 13.2 + gape * 2.6),
                        at(-2.4, 11.2 + gape * 2.0)]), shade(BEAK, 0.7), sh=None, lw=0.8)
        Poly([at(-2.2, 7.6), at(2.2, 7.6), at(1.5, 10.6 + gape * 1.9), at(0.0, 11.8 + gape * 2.3),
              at(-1.5, 10.6 + gape * 1.9)]).draw(draw, fill=MOUTH_IN)
    upper = Poly([at(-3.4, 1.8), at(-2.2, 0.4), at(2.2, 0.4), at(3.4, 1.8),
                  at(4.2, 4.4), at(3.2, 7.4 - lift * 0.4), at(1.4, 10.4 - lift), at(0.0, 11.8 - lift),
                  at(-1.4, 10.4 - lift), at(-3.2, 7.4 - lift * 0.4), at(-4.2, 4.4)])
    cel(draw, upper, BEAK, sh=(1.1, 0.7), hi=(0.5, 0.5))
    for s in (-1, 1):
        Ell(hx + s * 1.5 + lean * 0.18, hy + 2.5, 0.55, 0.35).draw(draw, fill=shade(BEAK, 1.5))
    if not gape:
        # where the hooked tip closes over the lower beak
        stroke(draw, [at(-3.2, 7.0), at(0.0, 8.9), at(3.2, 7.0)], 0.6, shade(BEAK, 2.0))


def _beak_side(draw, hx, hy, d, gape=0.0, tilt=0.0):
    """In profile. `gape` drops the lower beak open; `tilt` (degrees) nods the whole of it down
    about the head's middle."""
    def turn(pts, deg=0.0, about=None):
        pts = [(hx + d * u, hy + v) for (u, v) in pts]
        if deg:
            ax, ay = about
            pts = _rot(pts, hx + d * ax, hy + ay, d * deg)
        return _rot(pts, hx, hy, d * tilt) if tilt else pts

    hinge = (6.6, 4.2)
    drop = gape * 26.0
    if gape:
        Poly(turn([(6.8, 3.6), (13.8, 4.0)]) + turn([(12.4, 5.0), (7.0, 5.6)], drop, hinge)[::1]).draw(draw, fill=MOUTH_IN)
    lower = Poly(turn([(6.6, 3.4), (12.8, 4.0), (12.0, 5.9), (7.0, 6.1)], drop, hinge))
    cel(draw, lower, shade(BEAK, 0.7), sh=None)
    upper = Poly(turn([(5.8, -2.6), (10.4, -2.4), (14.2, -0.8), (16.2, 2.2), (15.6, 6.8), (14.0, 4.2), (6.2, 3.8)]))
    cel(draw, upper, BEAK, sh=(0.0, 1.0), hi=(0.5, 0.5))
    nx, ny = turn([(9.8, 0.2)])[0]
    Ell(nx, ny, 0.7, 0.45).draw(draw, fill=shade(BEAK, 1.6))
    # the line of the mouth under the hook
    stroke(draw, turn([(6.4, 3.9), (13.8, 4.1)]), 0.6, shade(BEAK, 2.0))


def _tail(draw, x, y, d, back=False, sway=0.0, fan=0.0):
    """The white tail fan: a wedge behind him in profile, hanging below the
    wing tips from behind. `sway` swings it (in profile, tips it down); `fan`
    spreads it."""
    if d:
        local = [(0.0, -2.8), (6.0, -2.4 - fan * 0.6), (11.4, -0.2 - fan * 1.2), (10.2, 1.8), (11.0, 4.0 + fan * 0.6),
                 (8.8, 4.4 + fan * 0.6), (8.6, 6.6 + fan * 1.4), (4.2, 5.6 + fan * 0.6), (0.0, 2.8)]
        pts = _rot([(x - d * u, y + v) for (u, v) in local], x, y, -d * sway * 4.0)
        cel(draw, Poly(pts), WHITE_F, sh=(0.6, 0.9), tone=WHITE_SH, line_color=WHITE_LINE)
        for (a, b) in (((3.0, 0.6), (10.0, 1.9)), ((2.6, 2.6), (8.6, 4.5 + fan * 0.6))):
            stroke(draw, _rot([(x - d * a[0], y + a[1]), (x - d * b[0], y + b[1])], x, y, -d * sway * 4.0), 0.5,
                   WHITE_SH)
        return
    w = 1.0 + fan * 0.22
    pts = [(-2.6, 0.0), (2.6, 0.0), (7.4 * w, 8.6), (5.6 * w, 10.4), (3.7 * w, 8.8), (1.9 * w, 10.6),
           (0.0, 9.0), (-1.9 * w, 10.6), (-3.7 * w, 8.8), (-5.6 * w, 10.4), (-7.4 * w, 8.6)]
    pts = [(x + px + sway * py * 0.12, y + py) for (px, py) in pts]
    cel(draw, Poly(pts), WHITE_F, sh=(1.0, 0.8), tone=WHITE_SH, line_color=WHITE_LINE)
    for k in (-1, 1):
        stroke(draw, [(x + k * 1.2, y + 3.6), (x + k * 3.7 * w + sway * 0.9, y + 8.6)], 0.5, WHITE_SH)


def _rake(draw, cx, cy, rad, a0, a1, squash=1.0):
    """Three talons' worth of arc: the blow, on the strike's frame."""
    for i in range(3):
        slash(draw, cx, cy, rad + i * 2.7, a0, a1, ARC, width=2.1, squash=squash, rim=ARC_RIM)


def _side(draw, p, cx, base, d, ph):
    """The eagle in profile, facing `d`."""
    b = p.breath
    nod = (0.0, 0.5, 1.0)[p.t] if p.idle else 0.0
    ruffle = 1.3 if p.acting else b
    gape = 1.0 if p.acting else 0.0
    # how far the body is reared, where it and the head are
    if p.ready:
        tilt, bcx, bcy = 30.0, cx - d * 2.4, base - 13.0
        hx, hy = cx + d * 0.6, base - 31.8
    elif p.strike:
        tilt, bcx, bcy = 42.0, cx + d * 1.0, base - 16.6
        hx, hy = cx + d * 5.4, base - 30.6
    else:
        tilt, bcx, bcy = 14.0, cx - d * 1.2, base - 13.2 - 0.3 * b
        hx, hy = cx + d * (2.8 + abs(ph) * 0.7 + nod * 0.7), base - 31.0 - 0.7 * b      # the head leads each step
    more = tilt - 14.0
    tx, ty = _rot([(bcx - d * 6.0, bcy + 1.4)], bcx, bcy, -d * more)[0]
    _tail(draw, tx, ty, d, sway=(ph if p.kind == "walk" else b * 1.5) + more / 4.0, fan=1.0 if p.acting else b * 0.4)

    if p.ready:
        _wing_open(draw, cx + d * 0.5, base - 22.0, d, -97, 1.2, near=False, flip=-1)
    elif p.strike:
        _wing_open(draw, cx + d * 2.0, base - 24.0, d, -134, 1.0, near=False, flip=-1)

    # legs: planted, or thrown forward with the talons spread
    reach = ((bcx + d * 4.6, bcy + 4.6, cx + d * 14.0, base - 12.6), (bcx + d * 1.6, bcy + 6.8, cx + d * 9.4, base - 4.6))
    near_foot = None
    for side in (-1, 1):
        near = side == 1
        col = FEET if near else shade(FEET, 0.6)
        if p.strike:
            x0, y0, fx, fy = reach[0 if near else 1]
            if near:
                near_foot = (x0, y0, fx, fy)             # drawn over the body, with its thigh
            else:
                cel(draw, Limb([(x0, y0), (fx, fy)], [1.6, 1.3]), col, sh=None, lw=0.7)
                _talons(draw, fx, fy, 30 if d > 0 else 150, 1.05, near=False)
            continue
        fwd = ph if near else -ph
        fx = cx + d * (0.8 + fwd * 3.0)
        fy = base - 1.4 - (0.8 if fwd < 0 else 0)
        hip = (cx + d * (0.4 if near else -0.8), base - 7.0)
        cel(draw, Limb([hip, (fx, fy)], [1.3, 1.1]), col, sh=None, lw=0.7)
        _jess(draw, (hip[0] + fx) / 2.0, (hip[1] + fy) / 2.0 + 0.6, near)
        _foot(draw, fx, fy, d, near)

    body = Poly(_rot(arc_pts(bcx, bcy, 9.8 + 0.4 * b, 8.6 + 0.3 * b, 0, 360)[:-1], bcx, bcy, -d * tilt))
    cel(draw, body, BROWN, sh=(1.4, 1.2))
    # the stone on its breast, the harness running back under the wing
    sx_, sy_ = _rot([(bcx + d * 8.2, bcy - 3.4)], bcx, bcy, -d * more)[0]
    cel(draw, Limb([(sx_ - d * 6.5, sy_ - 3.6), (sx_, sy_)], [1.2, 1.2]), HARNESS, sh=None, lw=0.6)
    cel(draw, Ell(sx_, sy_, 2.5, 2.7), TRIM, sh=(0.4, 0.4), lw=0.7)
    gem(draw, sx_, sy_, 1.8, STONE)

    if p.acting:
        # the breast, bared: its feathers in rows
        for (u, v) in ((3.4, -1.6), (4.6, 3.0), (0.2, 2.2), (-3.4, 4.4)):
            fx, fy = _rot([(bcx + d * u, bcy + v)], bcx, bcy, -d * more)[0]
            stroke(draw, [(fx - 1.7, fy - 0.5), (fx, fy + 0.9), (fx + 1.7, fy - 0.5)], 0.8, BROWN_LT)
    if p.ready:
        _wing_open(draw, cx - d * 1.0, base - 20.5, d, -119, 1.3, flip=-1)
    elif p.strike:
        _wing_open(draw, cx + d * 0.5, base - 24.5, d, -160, 1.0, flip=-1)
    else:
        _wing_side(draw, cx, base, d, lift=abs(ph) if p.kind == "walk" else 0.5 * b)

    _head(draw, hx, hy, 10.6, 10.0, d, ruffle=ruffle)
    _beak_side(draw, hx, hy, d, gape=gape, tilt=nod * 7.0 - (5.0 if p.ready else 0.0))
    ex, ey = _rot([(hx + d * 3.4, hy - 0.2)], hx, hy, d * nod * 7.0)[0]
    _eye(draw, ex, ey, look=d, w=4.6, h=5.0)
    _brow(draw, (ex - d * 4.0, ey - 3.3), (ex + d * 4.4, ey - (0.5 if p.acting else 1.1)))

    if p.strike:
        a0, a1 = (-26, 46) if d > 0 else (206, 134)
        _rake(draw, cx + d * 3.0, base - 16.0, 15.6, a0, a1)
        x0, y0, fx, fy = near_foot
        cel(draw, Limb([(x0, y0), (fx, fy)], [1.7, 1.4]), FEET, sh=None, lw=0.7)
        cel(draw, Limb([(x0 - d * 1.0, y0 - 0.6), ((x0 + fx) / 2.0 - d * 0.6, (y0 + fy) / 2.0)], [3.0, 2.2]), BROWN,
            sh=(0.6, 0.6))                               # the feathered thigh
        _jess(draw, x0 + (fx - x0) * 0.72, y0 + (fy - y0) * 0.72)
        _talons(draw, fx, fy, 14 if d > 0 else 166, 1.25)


def _front(draw, p, cx, base, back, ph):
    """The eagle coming at the camera, or going away from it."""
    b = p.breath
    turn = (0.0, 0.55, 1.0)[p.t] if p.idle else 0.0          # the head turns to its left, and back
    ruffle = 1.3 if p.acting else b
    up = -1.4 if p.ready else (3.0 if p.strike else 0.0)     # crouched under its wings, then off the ground
    hx = cx
    hy = base - 31.0 - up - 0.7 * b + (0.8 if p.ready else ((-0.6 if back else 2.2) if p.strike else 0.0))
    bcx, bcy = cx, base - 13.4 - up - 0.3 * b
    brx, bry = 8.8 + 0.5 * b + (0.9 if p.ready else 0.0), 9.6 + 0.3 * b - (0.8 if p.ready else 0.0)
    sh_y = base - 21.0 - up

    def open_wings():
        for side in (-1, 1):
            if p.ready:
                _wing_open(draw, cx + side * 6.4, sh_y - 1.0, side, -77, 1.2)
            else:
                _wing_open(draw, cx + side * 6.6, sh_y - 1.0, side, 27, 0.84)

    if p.strike and back:
        # the blow lands beyond it: a rake either side of its head (one ring over it was a halo)
        _rake(draw, cx + 3.0, base - 30.0, 14.0, -82, -24)
        _rake(draw, cx - 3.0, base - 30.0, 14.0, 262, 204)
    if p.acting and not back:
        open_wings()

    if not p.strike:
        for side in (-1, 1):
            fwd = ph * side
            fx = cx + side * 3.4
            fy = base - 1.4 + (0.4 if fwd > 0 else (-1.2 if fwd < 0 else 0.0))
            cel(draw, Limb([(cx + side * 3.0, base - 7.0), (fx, fy)], [1.3, 1.1]), FEET, sh=None, lw=0.7)
            _jess(draw, cx + side * 3.2, base - 4.4 + (fy - (base - 1.4)) * 0.5)
            _foot(draw, fx, fy, 0, back=back)
    elif back:
        # going away, its feet are thrown out ahead of it: their heels, under the tail
        for side in (-1, 1):
            cel(draw, Ell(cx + side * 3.6, bcy + bry + 1.0, 2.0, 1.6), shade(FEET, 0.4), sh=None, lw=0.7)

    cel(draw, Ell(bcx, bcy, brx, bry), BROWN, sh=(1.6, 1.2))
    if back:
        _tail(draw, cx, bcy + 0.4, 0, back=True, sway=ph if p.kind == "walk" else 0.0, fan=1.6 if p.acting else b)
        if p.acting:
            open_wings()
    else:
        # three rows of breast feathers, bold enough to survive the game's size
        for (x, y) in ((-3.2, -0.6), (3.2, -0.6), (-3.2, 6.0), (3.2, 6.0)):
            stroke(draw, [(bcx + x - 1.7, bcy + y - 0.5), (bcx + x, bcy + y + 0.9), (bcx + x + 1.7, bcy + y - 0.5)],
                   0.8, BROWN_LT)
        # the harness and its stone
        for side in (-1, 1):
            cel(draw, Limb([(bcx + side * 6.0, bcy - 7.6), (bcx, bcy + 1.6)], [1.2, 1.2]), HARNESS, sh=None, lw=0.6)
        cel(draw, Ell(bcx, bcy + 2.2, 2.9, 3.0), TRIM, sh=(0.5, 0.5), lw=0.7)
        gem(draw, bcx, bcy + 2.2, 2.1, STONE)
        if p.idle and p.t == 2:
            sparkle(draw, bcx - 0.8, bcy + 1.2, 2.4, (255, 255, 255))     # the stone catches the light
    if not p.acting:
        for side in (-1, 1):
            # the wings swing a little with the stride, one then the other, and shrug with the breath
            swing = (1.0 if ph * side < 0 else 0.0) if p.kind == "walk" else 0.55 * b
            _wing(draw, cx + side * 6.6, sh_y, side, swing=swing, back=back)

    if back:
        if turn:
            # the head turned: the hook of the beak shows past it
            _beak_side(draw, hx + 5.2 - turn * 4.6, hy + 0.6, -1)
        _head(draw, hx, hy, 11.2, 10.2, 0, True, ruffle)
        _nape(draw, hx, hy, shift=-turn * 1.6)
        return
    _head(draw, hx, hy, 11.2, 10.2, 0, False, ruffle)
    shift = turn * 1.7
    for side in (-1, 1):
        ex, ey = hx + side * 5.2 + shift * (1.0 if side < 0 else 0.6), hy + 0.4
        _eye(draw, ex, ey, look=turn * 0.9, w=4.8 - (0.9 * turn if side > 0 else 0.0))
        _brow(draw, (ex + side * 3.8, ey - 3.1), (ex - side * 3.2, ey - (0.6 if p.acting else 1.2)))
    _beak_front(draw, hx + shift * 1.3, hy, gape=0.62 if p.acting else 0.0, lean=turn * 1.3)
    if p.strike:
        # the talons, thrown at the camera, and their rake under them
        _rake(draw, cx, base - 18.0, 13.6, 28, 152, squash=0.7)
        for side in (-1, 1):
            _talons(draw, cx + side * 6.2, base - 13.4, 90 - side * 16, 1.35, spread=40.0)


def draw_raptor(draw, ox, oy, direction, frame):
    p = pose()                                   # it lays itself out, every pose its own
    bob = [0, -1, 0, -1][frame]
    ph = [0, 1, 0, -1][frame]
    base = oy + 54 + bob
    cx = ox + 32
    d = {DOWN: 0, UP: 0, LEFT: -1, RIGHT: 1}[direction]
    if d:
        _side(draw, p, cx, base, d, ph)
    else:
        _front(draw, p, cx, base, direction == UP, ph)


def main():
    generate_character("raptor", draw_func=draw_raptor)


if __name__ == "__main__":
    main()
