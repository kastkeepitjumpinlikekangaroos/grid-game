"""The Aerie's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Great Orrery, the star court's
armillary of brass as tall as a house is long, rings within rings round a sun of gold, its worlds swung out round it on
long arms over the star paving, the telescope and the celestial globe of the court's observers beside it (the
instrument its Orreries walked away from: design/mmo.md, *Mobs*); and the Drifting Isles, islets of rock hanging over
the sea of cloud off the windswept steps, grass and pines on them, water falling from them into the cloud. The Aerie is
bright noon above the weather, where lights show nothing and an added glow little: the orrery is carried by brass and
midnight-blue enamel against pale flagstones and white cloud, and its sun is painted over (`blend="over"`); the isles
by their dark undersides against the white."""

import math

from generate_landmarks import (CELL_UNITS, Ell, Limb, Poly, arc_pts, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                glow_dot, glow_shape, hull, ink, landmark, lathe, lit, mask_of, mix, over, pool, rect,
                                shade, solid, stroke, tones, HW, HH)

CLEAR = (0, 0, 0, 0)

BRASS_LIT = (255, 230, 140)
BRASS = (230, 178, 70)
BRASS_SHADE = (176, 120, 50)
BRASS_DEEP = (106, 66, 36)
ENAMEL = (47, 58, 107)            # the star paving's midnight blue
ENAMEL_LIT = (82, 98, 162)
ENAMEL_DEEP = (28, 34, 70)
STAR = (255, 226, 120)
MARBLE_LIT = (252, 250, 244)
MARBLE = (232, 228, 220)
MARBLE_SHADE = (186, 184, 200)
SUN = (255, 206, 80)
SUN_LIT = (255, 240, 170)
SUN_CORE = (255, 252, 230)
SUN_DEEP = (236, 140, 40)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _disc_cells(cx, cy, r):
    """The cells whose middles are within `r` of cell point (cx, cy): a round foot."""
    k = int(math.ceil(r)) + 1
    return [(x, y) for y in range(int(cy) - k, int(cy) + k + 1) for x in range(int(cx) - k, int(cx) + k + 1)
            if math.hypot(x - cx, y - cy) <= r]


def _proj(cx, cy, X, Y, Z):
    """A point of something round about picture point (cx, cy) at its foot: `X` across the screen, `Y` toward us over
    the ground and `Z` up, in units (the ground's depth seen at half, as a cell's diamond is)."""
    return (cx + X, cy + Y * 0.5 - Z)


def _ring_pts(cx, cy, c, R, a, b, n=72):
    """A ring of radius `R` about 3D point `c`, in the plane of unit vectors `a` and `b`: each point (picture point,
    how far toward us it is)."""
    out = []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        X = c[0] + R * (math.cos(t) * a[0] + math.sin(t) * b[0])
        Y = c[1] + R * (math.cos(t) * a[1] + math.sin(t) * b[1])
        Z = c[2] + R * (math.cos(t) * a[2] + math.sin(t) * b[2])
        out.append((_proj(cx, cy, X, Y, Z), Y))
    return out


def _runs(pts, front):
    """The runs of a ring's points on its near side (`front`) or its far side, each a list of picture points."""
    runs, cur = [], []
    for (p, y) in pts:
        if (y >= -0.01) == front:
            cur.append(p)
        else:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
    if len(cur) > 1:
        runs.append(cur)
    if len(runs) > 1 and pts[0][0] == pts[-1][0] and runs[0][0] == pts[0][0] and runs[-1][-1] == pts[-1][0]:
        runs = [runs[-1] + runs[0][1:]] + runs[1:-1]
    return runs


def _band(d, run, w, col, lit_=None, deep=None):
    """A band of brass along a run of picture points, `w` wide: inked, its upper edge catching the light."""
    deep = deep or BRASS_DEEP
    stroke(d, run, w + 2.6, deep)
    stroke(d, run, w, col)
    d.line([(x, y - w * 0.28) for (x, y) in run], fill=lit_ or BRASS_LIT, width=max(1.0, w * 0.3))


def _sphere(d, x, y, r, col, lit_=None, shade_=None, lw=1.4, line=None):
    """A ball at picture point (x, y), `r` round: lit on its upper left, a crescent of shade on its lower right."""
    cel(d, Ell(x, y, r, r), col, sh=(r * 0.34, r * 0.3), tone=shade_ or shade(col), lw=lw, line_color=line or ink(col),
        hi=(r * 0.2, r * 0.2), hi_tone=lit_ or lit(col))
    Ell(x - r * 0.38, y - r * 0.4, r * 0.22, r * 0.16).draw(d, fill=lit(lit_ or lit(col), 0.6))


# -- The Great Orrery -------------------------------------------------------------------------------------

ORR_C = (-2.0, -2.0)        # the middle of its plinth, from its anchor (the nearest cell of its round foot)
ORR_Z = 122.0               # the height of its sun
ORR_R = 68.0                # the radius of its outer rings: its top under 220 over its plinth's middle, its sun in sight
                            # from four cells in front of it (a tall one's top is in sight only from beside it)
# its worlds: (how far round it from straight across to the right, degrees, 270 straight away from us; how far out;
# how high its arm; its world's radius and colours; a moon or a ring). One swung back stands higher on the screen by
# half how far back it is: each is kept under about 210 on the screen over the plinth's middle, in sight from beside it
WORLDS = ((180, 214, 62, 15, (230, 98, 72), "moon"),            # a red world on the longest arm, low, to the left
          (0, 204, 80, 18, (92, 176, 206), "moon"),             # a blue one with its moon, to the right
          (212, 172, 128, 12, (166, 132, 222), None),           # a violet one high on the left, swung back
          (326, 180, 132, 20, (238, 206, 140), "ring"))         # a gold one with its ring, high on the right, swung back


def _world_at(cx, cy, th, rho, z):
    a = math.radians(th)
    return _proj(cx, cy, rho * math.cos(a), rho * math.sin(a), z)


def _world_cells():
    """The cells under its worlds that stand out past its plinth: `under` cells, which give their columns of the
    picture a depth of their own (each world is drawn as near as the ground under it) and block nobody."""
    out = []
    for (th, rho, z, r, col, extra) in WORLDS:
        a = math.radians(th)
        X, Y = rho * math.cos(a), rho * math.sin(a)
        # a point X across the screen and Y toward us over the ground: in cells, u = X / HW and v = Y / HH * 0.5
        u, v = X / HW, Y * 0.5 / HH
        x, y = ORR_C[0] + (u + v) / 2.0, ORR_C[1] + (v - u) / 2.0
        cell = (int(round(x)), int(round(y)))
        if math.hypot(cell[0] - ORR_C[0], cell[1] - ORR_C[1]) > 3.2 and cell not in out:
            out.append(cell)
    return out


ORR_FOOT = _disc_cells(ORR_C[0], ORR_C[1], 2.75)


@landmark("great_orrery", size=(500, 298), anchor=(250, 282), cells=ORR_FOOT, under=_world_cells(),
          glow=dict(period=3800, lo=0.7, hi=1.0, blend="over"),
          emit=[dict(x=0, y=-162, sx=26, sy=22, kind="motes", rate=3, rgb=(1.0, 0.9, 0.5)),
                dict(x=0, y=-100, sx=150, sy=46, kind="sparks", rate=1, rgb=(1.0, 0.92, 0.6))])
def great_orrery(d, g, m):
    """The Great Orrery: on a round plinth of marble stepped twice, banded with the star paving's midnight blue and set
    with stars, a drum of brass with its gears; out of it a column of brass, and on the column an armillary of rings
    within rings, the meridian standing face on, the horizon and the zodiac's band and a colure about them, a smaller
    sphere of three rings inside those, and in the heart of it all a sun of gold (painted over, its light on the
    rings). Its worlds swing round it on long arms of brass from collars on the column: a red one low on the left and a
    blue one on the right, each with its moon on a wire, a violet one and a ringed gold one high and swung back, each on
    a post at its arm's end."""
    cx, cy = m.at(*ORR_C)
    P = lambda X, Y, Z: _proj(cx, cy, X, Y, Z)  # noqa: E731
    C = (0.0, 0.0, ORR_Z)
    pool(d, cx + 12, cy + 6, 110, 40, 60)
    # the plinth: two rounds of marble, the lower banded with the midnight paving and its stars
    for (r0, z0, z1, band) in ((66, 0, 14, True), (50, 14, 26, False)):
        foot, top = P(0, 0, z0), P(0, 0, z1)
        body = Poly(arc_pts(foot[0], foot[1], r0, r0 * 0.5, 0, 180, 24) + arc_pts(top[0], top[1], r0, r0 * 0.5, 180, 360, 24))
        cel(d, body, MARBLE, sh=(r0 * 0.4, 0.0), tone=MARBLE_SHADE, lw=1.5, line_color=ink(MARBLE_SHADE))
        if band:
            sb = Poly(arc_pts(foot[0], foot[1] - 4, r0, r0 * 0.5, 0, 180, 24) + arc_pts(top[0], top[1] + 4, r0, r0 * 0.5, 180, 0, 24))
            clipped(d, body, lambda l, sb=sb: sb.draw(l, fill=ENAMEL))
            for k in range(9):
                a = math.radians(12 + k * 19)
                sx, sy = foot[0] + r0 * 0.96 * math.cos(a), foot[1] - 8 + r0 * 0.48 * math.sin(a)
                d.line([(sx - 2.2, sy), (sx + 2.2, sy)], fill=STAR, width=1.0)
                d.line([(sx, sy - 2.2), (sx, sy + 2.2)], fill=STAR, width=1.0)
        cel(d, Ell(top[0], top[1], r0, r0 * 0.5), MARBLE_LIT, sh=None, lw=1.3, line_color=ink(MARBLE_SHADE))
    # the drum of the works on it, its gears' teeth round its rim, and the column out of it
    foot, top = P(0, 0, 26), P(0, 0, 44)
    drum = Poly(arc_pts(foot[0], foot[1], 34, 17, 0, 180, 20) + arc_pts(top[0], top[1], 34, 17, 180, 360, 20))
    cel(d, drum, BRASS, sh=(12.0, 0.0), tone=BRASS_SHADE, lw=1.4, line_color=BRASS_DEEP, hi=(5.0, 0.0), hi_tone=BRASS_LIT)
    for k in range(14):
        a = math.radians(8 + k * 12.3)
        tx, ty = top[0] + 34 * math.cos(a), top[1] + 17 * math.sin(a)
        d.line([(tx, ty + 1), (tx, ty + 8)], fill=BRASS_DEEP, width=1.6)
    cel(d, Ell(top[0], top[1], 34, 17), ENAMEL, sh=None, lw=1.3, line_color=BRASS_DEEP)
    d.line(arc_pts(top[0], top[1], 26, 13, 0, 360, 28), fill=BRASS, width=2.0)
    # the arms of the worlds swung back behind everything (their far halves), then the column
    col_top = ORR_Z - ORR_R + 4
    for (th, rho, z, r, colw, extra) in WORLDS:
        if math.sin(math.radians(th)) < -0.2:
            _arm(d, cx, cy, th, rho, z)
    cb, ct = P(0, 0, 44), P(0, 0, col_top)
    cel(d, Limb([cb, ct], [9.0, 7.0], cap=True, cap0=True), BRASS, sh=(4.0, 0.0), tone=BRASS_SHADE, lw=1.3, line_color=BRASS_DEEP,
        hi=(2.0, 0.0), hi_tone=BRASS_LIT)
    for z in (60, 80):
        cel(d, Ell(*P(0, 0, z), 12, 5), BRASS_LIT, sh=(3.0, 0.0), tone=BRASS, lw=1.1, line_color=BRASS_DEEP)
    # the rings: each a band of brass round the sun, its far half drawn before the sun and its near half after
    rings = [(ORR_R, (1, 0, 0), (0, 0, 1), 8.0, BRASS),                                              # the meridian, face on
             (ORR_R, (1, 0, 0), (0, 1, 0), 7.0, BRASS),                                              # the horizon
             (ORR_R * 0.97, (math.cos(math.radians(24)), 0, math.sin(math.radians(24))), (0, 1, 0), 12.0, ENAMEL),   # the zodiac
             (ORR_R * 0.99, (0.70, 0.70, 0), (0, 0, 1), 5.0, BRASS_SHADE),                           # a colure
             (ORR_R * 0.6, (math.cos(math.radians(-38)), 0, math.sin(math.radians(-38))), (0, 0.6, 0.8), 5.0, BRASS),
             (ORR_R * 0.6, (0, 0.6, 0.8), (math.cos(math.radians(30)), 0, -math.sin(math.radians(30))), 5.0, BRASS),
             (ORR_R * 0.6, (1, 0, 0), (0, 0, 1), 4.5, BRASS_LIT)]
    pts = [_ring_pts(cx, cy, C, R, a, b) for (R, a, b, w, col) in rings]
    for (R, a, b, w, col), p in zip(rings, pts):
        for run in _runs(p, False):
            _band(d, run, w, shade(col, 0.6) if col != ENAMEL else ENAMEL_DEEP, lit_=col if col != ENAMEL else ENAMEL,
                  deep=BRASS_DEEP if col != ENAMEL else (18, 22, 46))
    # the polar axis through it, tilted, and the sun on it
    a0, a1 = P(-22, 0, ORR_Z - ORR_R - 4), P(22, 0, ORR_Z + ORR_R + 2)
    d.line([a0, a1], fill=BRASS_DEEP, width=4.2)
    d.line([a0, a1], fill=BRASS, width=2.4)
    cel(d, Ell(a1[0], a1[1], 4.2, 4.2), BRASS_LIT, sh=None, lw=1.0, line_color=BRASS_DEEP)
    sx, sy = P(0, 0, ORR_Z)
    _sphere(d, sx, sy, 24, SUN, lit_=SUN_LIT, shade_=SUN_DEEP, lw=1.6, line=BRASS_DEEP)
    for k in range(12):
        a = math.radians(k * 30 + 15)
        d.line([(sx + 28 * math.cos(a), sy + 28 * math.sin(a)), (sx + 36 * math.cos(a), sy + 36 * math.sin(a))], fill=BRASS_SHADE, width=2.0)
    for (R, a, b, w, col), p in zip(rings, pts):
        for run in _runs(p, True):
            if col == ENAMEL:
                _band(d, run, w, ENAMEL, lit_=ENAMEL_LIT, deep=(18, 22, 46))
                # the zodiac's signs, stars of gold along it
                for k in range(3, len(run) - 2, 4):
                    x, y = run[k]
                    Ell(x, y, 1.7, 1.7).draw(d, fill=STAR)
            else:
                _band(d, run, w, col)
                if R == ORR_R and a == (1, 0, 0) and b == (0, 1, 0):
                    # the horizon's degrees
                    for k in range(2, len(run) - 1, 3):
                        x, y = run[k]
                        d.line([(x, y - w * 0.4), (x, y + w * 0.4)], fill=BRASS_DEEP, width=0.9)
    # its cradle: the meridian held at its foot on the column's top, and a finial over it
    ft = P(0, 0, ORR_Z - ORR_R)
    cel(d, Poly([(ft[0] - 16, ft[1] + 10), (ft[0] + 16, ft[1] + 10), (ft[0] + 8, ft[1] - 6), (ft[0] - 8, ft[1] - 6)]), BRASS, sh=(5.0, 0.0),
        tone=BRASS_SHADE, lw=1.3, line_color=BRASS_DEEP)
    tp = P(0, 0, ORR_Z + ORR_R)
    cel(d, Ell(tp[0], tp[1] - 6, 7, 7), BRASS, sh=(2.4, 2.0), tone=BRASS_SHADE, lw=1.2, line_color=BRASS_DEEP)
    _star(d, tp[0], tp[1] - 22, 13, BRASS_LIT)
    # the arms of the worlds out to the sides and swung toward us, then the worlds themselves
    for (th, rho, z, r, colw, extra) in WORLDS:
        if math.sin(math.radians(th)) >= -0.2:
            _arm(d, cx, cy, th, rho, z)
    for (th, rho, z, r, colw, extra) in sorted(WORLDS, key=lambda w_: math.sin(math.radians(w_[0]))):
        _world(d, g, cx, cy, th, rho, z, r, colw, extra)
    # the sun's light, painted over: its disc bright, a halo round it, rays
    if g is not None:
        over(g, Ell(sx, sy, 24, 24), SUN_LIT + (230,))
        over(g, Ell(sx - 4, sy - 5, 13, 13), SUN_CORE + (255,))
        for (rr, a) in ((62, 30), (46, 46), (34, 72)):
            over(g, Ell(sx, sy, rr, rr), SUN + (a,))
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            over(g, Poly([(sx + 26 * math.cos(a - 0.12), sy + 26 * math.sin(a - 0.12)), (sx + 64 * math.cos(a), sy + 64 * math.sin(a)),
                          (sx + 26 * math.cos(a + 0.12), sy + 26 * math.sin(a + 0.12))]), SUN_LIT + (110,))
        _star(g, tp[0], tp[1] - 22, 13, SUN_LIT)


def _star(d, x, y, r, col):
    """A star of four long points and four short, flat, inked."""
    pts = []
    for k in range(16):
        a = math.radians(-90 + k * 22.5)
        rr = r if k % 4 == 0 else (r * 0.45 if k % 2 == 0 else r * 0.28)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    cel(d, Poly(pts), col, sh=None, lw=1.1, line_color=BRASS_DEEP)


def _arm(d, cx, cy, th, rho, z):
    """A world's arm: from a collar on the column out `rho` at `th` degrees, `z` up, then a post up or down to its
    world; a brace under it from lower on the column."""
    a = math.radians(th)
    c0 = _proj(cx, cy, 0, 0, z)
    end = _proj(cx, cy, rho * math.cos(a), rho * math.sin(a), z)
    mid = _proj(cx, cy, rho * 0.55 * math.cos(a), rho * 0.55 * math.sin(a), z)
    brace0 = _proj(cx, cy, 0, 0, z - 30 if z > 90 else 54)
    d.line([brace0, mid], fill=BRASS_DEEP, width=2.6)
    d.line([brace0, mid], fill=BRASS_SHADE, width=1.4)
    d.line([c0, end], fill=BRASS_DEEP, width=4.6)
    d.line([c0, end], fill=BRASS, width=2.8)
    d.line([(c0[0], c0[1] - 0.8), (end[0], end[1] - 0.8)], fill=BRASS_LIT, width=0.9)
    cel(d, Ell(c0[0], c0[1], 9, 4.5), BRASS, sh=(2.4, 0.0), tone=BRASS_SHADE, lw=1.0, line_color=BRASS_DEEP)


def _world(d, g, cx, cy, th, rho, z, r, col, extra):
    """A world at its arm's end: on a short post over the arm, a moon on a wire of its own or a ring about it, a glint
    of the sun on it (painted over)."""
    wx, wy = _world_at(cx, cy, th, rho, z)
    py = wy - r - 8
    d.line([(wx, wy), (wx, py + r * 0.6)], fill=BRASS_DEEP, width=3.4)
    d.line([(wx, wy), (wx, py + r * 0.6)], fill=BRASS, width=1.8)
    cel(d, Ell(wx, wy, 4.5, 2.4), BRASS, sh=None, lw=0.9, line_color=BRASS_DEEP)
    if extra == "ring":
        Poly(arc_pts(wx, py, r * 2.0, r * 0.55, 180, 360, 20) + arc_pts(wx, py, r * 1.5, r * 0.36, 360, 180, 20)).draw(
            d, fill=shade(col, 0.6), outline=ink(col), width=1.0)
    _sphere(d, wx, py, r, col, lw=1.4)
    if col[0] > 200 and col[1] < 120:
        d.line(arc_pts(wx, py + r * 0.1, r * 0.9, r * 0.3, 200, 340, 8), fill=shade(col, 0.8), width=1.2)
    elif col[2] > 190:
        blob(d, [Ell(wx - r * 0.3, py + r * 0.2, r * 0.38, r * 0.24), Ell(wx + r * 0.25, py - r * 0.25, r * 0.3, r * 0.2)],
             (110, 176, 98), sh=None, lw=0.8)
    if extra == "ring":
        Poly(arc_pts(wx, py, r * 2.0, r * 0.55, 0, 180, 20) + arc_pts(wx, py, r * 1.5, r * 0.36, 180, 0, 20)).draw(
            d, fill=lit(col, 0.3), outline=ink(col), width=1.0)
    if extra == "moon":
        mx, my = wx + r * 1.9, py - r * 0.6
        d.line([(wx + r * 0.7, py - r * 0.2), (mx, my)], fill=BRASS_SHADE, width=1.4)
        _sphere(d, mx, my, max(4.0, r * 0.36), (226, 224, 232), lw=1.1)
    if g is not None:
        over(g, Ell(wx - r * 0.38, py - r * 0.4, r * 0.3, r * 0.22), (255, 255, 255, 230))


@landmark("orrery_telescope", size=(212, 200), anchor=(84, 180), cells=rect(2, 2),
          glow=dict(period=2600, lo=0.4, hi=1.0, blend="over"))
def orrery_telescope(d, g, m):
    """The star court's great telescope: a tube of brass banded with the midnight enamel, three people long, raised to
    the sky up the screen to the right on a fork of brass, on a pier of marble; its lens catching the sun."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 8, cy + 3, 40, 15, 64)
    # the pier
    box(d, m, -1.15, -1.15, 0.15, 0.15, 0, 8, MARBLE, top=MARBLE_LIT, right=MARBLE_SHADE, lw=1.3)
    box(d, m, -0.95, -0.95, -0.05, -0.05, 8, 46, MARBLE, top=MARBLE_LIT, right=MARBLE_SHADE, lw=1.3)
    px, py = cx, cy - 46
    band = Poly([m.at(-0.95, -0.05, 30), m.at(-0.05, -0.05, 30), m.at(-0.05, -0.05, 36), m.at(-0.95, -0.05, 36)])
    band.draw(d, fill=ENAMEL)
    # the fork and its pivot
    cel(d, Poly([(px - 12, py + 2), (px + 12, py + 2), (px + 9, py - 22), (px + 3, py - 30), (px - 3, py - 30), (px - 9, py - 22)]),
        BRASS, sh=(5.0, 0.0), tone=BRASS_SHADE, lw=1.3, line_color=BRASS_DEEP)
    pv = (px, py - 26)
    # the tube: raised at 32 degrees to the right, its eyepiece end down and left of the pivot, a counterweight under it
    ang = math.radians(32)
    ux, uy = math.cos(ang), -math.sin(ang)
    lo_, hi_ = 46.0, 112.0
    e0 = (pv[0] - ux * lo_, pv[1] - uy * lo_)
    nx, ny = -uy, ux

    def seg(t0, t1, w0, w1):
        a = (pv[0] + ux * t0, pv[1] + uy * t0)
        b = (pv[0] + ux * t1, pv[1] + uy * t1)
        return Poly([(a[0] + nx * w0, a[1] + ny * w0), (b[0] + nx * w1, b[1] + ny * w1), (b[0] - nx * w1, b[1] - ny * w1),
                     (a[0] - nx * w0, a[1] - ny * w0)])
    cw = (pv[0] - 10, pv[1] + 26)
    d.line([pv, cw], fill=BRASS_DEEP, width=3.4)
    cel(d, Ell(cw[0], cw[1], 8, 8), BRASS_SHADE, sh=(2.4, 2.0), tone=BRASS_DEEP, lw=1.2, line_color=BRASS_DEEP)
    tube = seg(-lo_, hi_, 8.0, 12.5)
    cel(d, tube, BRASS, sh=(0.0, 4.0), tone=BRASS_SHADE, lw=1.5, line_color=BRASS_DEEP, hi=(0.0, 3.0), hi_tone=BRASS_LIT)
    for (t0, t1) in ((-30, -18), (20, 34), (70, 84)):
        clipped(d, tube, lambda l, t0=t0, t1=t1: seg(t0, t1, 16, 16).draw(l, fill=ENAMEL))
        clipped(d, tube, lambda l, t0=t0: _seam(l, (pv[0] + ux * t0, pv[1] + uy * t0), nx, ny))
    # the dew cap and the lens at its high end, the eyepiece at its low end
    cap = seg(hi_ - 2, hi_ + 16, 13.5, 14.5)
    cel(d, cap, BRASS_SHADE, sh=None, lw=1.4, line_color=BRASS_DEEP)
    lx, ly = pv[0] + ux * (hi_ + 16), pv[1] + uy * (hi_ + 16)
    cel(d, Ell(lx + ux * 1.5, ly + uy * 1.5, 5.5, 13.5), (150, 200, 236), sh=None, lw=1.2, line_color=BRASS_DEEP)
    ex, ey = pv[0] - ux * (lo_ + 8), pv[1] - uy * (lo_ + 8)
    cel(d, Limb([e0, (ex, ey)], [5.0, 4.0], cap=True, cap0=True), BRASS_SHADE, sh=None, lw=1.2, line_color=BRASS_DEEP)
    cel(d, Ell(pv[0], pv[1], 6, 6), BRASS_LIT, sh=(2.0, 1.6), tone=BRASS, lw=1.2, line_color=BRASS_DEEP)
    if g is not None:
        over(g, Ell(lx + ux * 1.5 - 1, ly + uy * 1.5 - 4, 3.0, 6.0), (255, 255, 255, 240))
        for k in range(4):
            a = math.radians(k * 90 + 45)
            over(g, Poly([(lx + 2 * math.cos(a - 0.3), ly - 4 + 2 * math.sin(a - 0.3)), (lx + 14 * math.cos(a), ly - 4 + 14 * math.sin(a)),
                          (lx + 2 * math.cos(a + 0.3), ly - 4 + 2 * math.sin(a + 0.3))]), (255, 250, 220, 200))


def _seam(l, at, nx, ny):
    """A seam across a tube at `at`, its normal (nx, ny)."""
    l.line([(at[0] + nx * 16, at[1] + ny * 16), (at[0] - nx * 16, at[1] - ny * 16)], fill=BRASS_DEEP, width=1.2)


@landmark("orrery_globe", size=(110, 150), anchor=(54, 134), cells=rect(1, 1),
          glow=dict(period=3400, lo=0.35, hi=1.0, blend="over"))
def orrery_globe(d, g, m):
    """A celestial globe of the star court: a ball of the midnight enamel with the constellations on it in gold, in a
    meridian ring of brass and a horizon ring, on a stand of three legs; its stars catching the sun by turns."""
    x, y = m.at(0, 0)
    pool(d, x + 6, y + 3, 26, 10, 64)
    # the stand: three legs curving out from a stem, the horizon ring on top of them
    for (fx, fy) in ((-18, 4), (16, 5), (2, -6)):
        cel(d, Limb([(x + fx, y + fy), (x + fx * 0.5, y + fy * 0.4 - 22), (x, y - 40)], [2.6, 2.2, 2.0], cap=True, cap0=True), BRASS,
            sh=None, lw=1.0, line_color=BRASS_DEEP)
        Ell(x + fx, y + fy, 3.4, 2.0).draw(d, fill=BRASS_SHADE)
    cel(d, Limb([(x, y - 40), (x, y - 52)], [3.6, 3.0], cap=True, cap0=True), BRASS, sh=None, lw=1.0, line_color=BRASS_DEEP)
    gx, gy, R = x, y - 90, 32.0
    # the horizon ring's far half, the ball, the meridian, the horizon's near half
    d.line(arc_pts(gx, gy + 6, R + 8, (R + 8) * 0.42, 180, 360, 24), fill=BRASS_DEEP, width=5.2)
    d.line(arc_pts(gx, gy + 6, R + 8, (R + 8) * 0.42, 180, 360, 24), fill=BRASS_SHADE, width=3.2)
    _sphere(d, gx, gy, R, ENAMEL, lit_=ENAMEL_LIT, shade_=ENAMEL_DEEP, lw=1.5, line=(18, 22, 46))
    stars = [(-14, -12), (-6, -18), (4, -14), (10, -6), (-18, 2), (-8, 6), (2, 12), (14, 8), (20, -2), (-2, -2), (8, 20), (-14, 16)]
    for (a, b) in ((0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7), (7, 8), (9, 3), (6, 10), (5, 11)):
        d.line([(gx + stars[a][0], gy + stars[a][1]), (gx + stars[b][0], gy + stars[b][1])], fill=mix(STAR, ENAMEL, 0.45), width=0.9)
    for i, (sx, sy) in enumerate(stars):
        Ell(gx + sx, gy + sy, 1.8, 1.8).draw(d, fill=STAR)
        if g is not None and i % 3 == 0:
            over(g, Ell(gx + sx, gy + sy, 2.6, 2.6), (255, 250, 220, 255))
    d.line(arc_pts(gx, gy, R + 5, R + 5, 200, 520, 40), fill=BRASS_DEEP, width=5.0)
    d.line(arc_pts(gx, gy, R + 5, R + 5, 200, 520, 40), fill=BRASS, width=3.0)
    d.line(arc_pts(gx, gy + 6, R + 8, (R + 8) * 0.42, 0, 180, 24), fill=BRASS_DEEP, width=5.2)
    d.line(arc_pts(gx, gy + 6, R + 8, (R + 8) * 0.42, 0, 180, 24), fill=BRASS, width=3.2)
    d.line(arc_pts(gx, gy + 5, R + 8, (R + 8) * 0.42, 10, 170, 20), fill=BRASS_LIT, width=1.0)
    cel(d, Ell(gx, gy - R - 6, 4, 4), BRASS_LIT, sh=None, lw=1.0, line_color=BRASS_DEEP)


# -- The Drifting Isles -----------------------------------------------------------------------------------

ROCK_LIT = (168, 168, 188)       # the isles' rock: the peaks' pale rock, darker under them where the sun never comes
ROCK = (128, 126, 150)
ROCK_SHADE = (88, 86, 112)
ROCK_TONES = tones(ROCK_LIT, ROCK, ROCK_SHADE, hi=0.4, lo=-0.3)
GRASS = (140, 203, 106)          # alpine grass, #8CCB6A
GRASS_LIT = (180, 228, 136)
GRASS_SHADE = (96, 160, 84)
PINE = (54, 120, 86)
PINE_LIT = (86, 156, 104)
WATER = (150, 204, 244)          # falling water: blue against the white of the cloud
WATER_LIT = (232, 246, 255)
WATER_DEEP = (92, 150, 210)
FOAM = (214, 232, 252)


def _oval(cx, cy, rx, ry, h, n, seed, jag=0.12, turn=0.0):
    """`n` points round an oval about cell point (cx, cy), `rx` cells along x and `ry` along y, at `h` up (one, or a
    list a point), each a little in or out of it."""
    out = []
    for i in range(n):
        a = math.radians(turn + i * 360.0 / n + 10 * (_h(seed, i) - 0.5))
        k = 1 + jag * (_h(i, seed + 3.1) - 0.5) * 2
        hh = h[i] if isinstance(h, (list, tuple)) else h
        out.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a), hh))
    return out


def _pine(d, x, y, h, w):
    """A small pine standing at picture point (x, y): three tiers of dark green, a trunk."""
    d.line([(x, y), (x, y - h * 0.3)], fill=(92, 66, 52), width=max(1.4, w * 0.16))
    for k in range(3):
        base = y - h * (0.18 + 0.26 * k)
        ww = w * (1.0 - 0.26 * k)
        tier = Poly([(x - ww, base), (x, base - h * 0.44), (x + ww, base)])
        cel(d, tier, PINE, sh=(ww * 0.3, 0.0), tone=shade(PINE), lw=1.0, line_color=ink(PINE), hi=(ww * 0.14, 0.0), hi_tone=PINE_LIT)


def _falls(d, x0, y0, y1, w, seed):
    """Water falling from picture point (x0, y0) down to the cloud at y1, `w` wide where it leaves: a sheet widening as
    it falls, streaked, a plume of spray where it meets the cloud."""
    pts_l, pts_r = [], []
    n = 10
    for i in range(n + 1):
        t = i / float(n)
        y = y0 + (y1 - y0) * t
        half = w * (0.5 + 0.55 * t) + 1.5 * math.sin(t * 7 + seed)
        sway = 2.5 * math.sin(t * 3.0 + seed)
        pts_l.append((x0 + sway - half, y))
        pts_r.append((x0 + sway + half, y))
    sheet = Poly(pts_l + pts_r[::-1])
    cel(d, sheet, WATER, sh=(w * 0.3, 0.0), tone=WATER_DEEP, lw=1.1, line_color=ink(WATER_DEEP), hi=(w * 0.2, 0.0), hi_tone=WATER_LIT)

    def streaks(l):
        for k in range(5):
            fx = -0.6 + 0.3 * k + 0.1 * _h(seed, k)
            top = y0 + (y1 - y0) * 0.1 * _h(k, seed)
            l.line([(x0 + fx * w * 0.9, top), (x0 + fx * w * 1.25, y1)], fill=WATER_LIT + (200,), width=1.2)
    clipped(d, sheet, streaks)
    # the spray where it falls into the cloud
    puffs = [Ell(x0 + dx * w, y1 - 3 + dy, rx, rx * 0.62) for (dx, dy, rx) in ((-1.1, 2, 9), (-0.3, -3, 11), (0.6, 0, 10), (1.3, 3, 8), (0.1, 5, 12))]
    blob(d, puffs, FOAM, sh=(0.0, -2.5), tone=WATER_LIT, lw=1.0, line_color=WATER_DEEP)


def _isle(d, m, cx, cy, rx, ry, top, depth, seed, fall=None, tuft=True):
    """An isle of rock hanging over the cloud about cell point (cx, cy): its top an oval `rx` by `ry` cells at `top`
    up, grassed; under it the rock tapering in rough tiers to a point `depth` below its top, strata across its faces;
    `fall`, (where along its rim, degrees, 90 toward us; how wide), a stream falling off its edge to the cloud.
    Returns the picture point of the middle of its top."""
    pts = _oval(cx, cy, rx, ry, top, 11, seed, jag=0.08)
    pts += _oval(cx, cy, rx * 0.97, ry * 0.95, top - 12, 10, seed + 1, jag=0.1, turn=18)
    pts += _oval(cx, cy, rx * 0.84, ry * 0.8, top - depth * 0.3, 9, seed + 2, jag=0.2, turn=7)
    pts += _oval(cx + 0.1, cy, rx * 0.6, ry * 0.58, top - depth * 0.55, 7, seed + 3, jag=0.26, turn=31)
    pts += _oval(cx + 0.15, cy + 0.1, rx * 0.3, ry * 0.3, top - depth * 0.8, 5, seed + 4, jag=0.3, turn=12)
    pts.append((cx + 0.2 * (_h(seed, 9) - 0.5), cy + 0.2 * (_h(seed, 10) - 0.5), top - depth))
    # its shadow on the cloud
    sx, sy = m.at(cx, cy)
    over(d, Ell(sx + 10, sy + 4, rx * 30, ry * 13), (110, 130, 170, 60))
    faces = solid(d, m, pts, hull(pts), lambda k: GRASS if k >= 0.86 else ROCK_TONES(k), lw=1.5, line=ink(ROCK_SHADE))
    mask = mask_of(d, [p for (p, k, _) in faces if k < 0.86])
    # strata across the rock
    def strata(l):
        for (f, sw) in ((0.22, 0.0), (0.4, 1.3), (0.6, 2.1)):
            z = top - depth * f
            l.line([m.at(cx - rx * 1.2, cy + ry * 1.1 * t - ry * 0.2, z + 5 * math.sin(t * 6 + sw)) for t in (0, 0.25, 0.5, 0.75, 1.0)],
                   fill=ROCK_SHADE + (180,), width=1.1)
            l.line([m.at(cx + rx * 1.1 * t - rx * 0.2, cy + ry * 1.2, z + 4 * math.sin(t * 5 + sw)) for t in (0, 0.25, 0.5, 0.75, 1.0)],
                   fill=ROCK_SHADE + (180,), width=1.1)
    clip_to(d, mask, strata)
    # the grass on its top, lit, its edge ragged over the rock's lip
    tx, ty = m.at(cx, cy, top)
    rim = [m.at(cx + rx * 1.02 * math.cos(math.radians(a)), cy + ry * 1.02 * math.sin(math.radians(a)), top - (3 if (a // 30) % 2 else 0))
           for a in range(0, 360, 15)]
    cel(d, Poly(rim), GRASS, sh=(0.0, -4.0), tone=GRASS_LIT, lw=1.3, line_color=ink(GRASS_SHADE))
    for a in range(10, 190, 22):
        ex, ey = m.at(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)), top)
        cel(d, Poly([(ex - 4, ey - 1), (ex, ey + 6 + 3 * _h(seed, a)), (ex + 4, ey - 1)]), GRASS_SHADE, sh=None, lw=0.8, line_color=ink(GRASS_SHADE))
    # roots and creepers hanging from under its rim
    for k in range(7):
        a = math.radians(25 + k * 22 + 8 * _h(seed, k + 20))
        hx_, hy_ = m.at(cx + rx * 0.9 * math.cos(a), cy + ry * 0.9 * math.sin(a), top - 14)
        ln = 16 + 30 * _h(k, seed + 4)
        vine = [(hx_ + 2 * math.sin(t * 1.7 + k), hy_ + t * ln / 5.0) for t in range(6)]
        d.line(vine, fill=(70, 96, 64), width=1.4)
        for (vx, vy) in vine[2::2]:
            Ell(vx + 2, vy, 2.6, 1.6).draw(d, fill=GRASS_SHADE)
    if tuft:
        for k in range(4):
            gx, gy = m.at(cx + rx * 0.6 * (_h(seed, k) - 0.5), cy + ry * 0.6 * (_h(k, seed) - 0.5), top)
            d.line([(gx - 3, gy), (gx - 1, gy - 6)], fill=GRASS_SHADE, width=1.0)
            d.line([(gx + 2, gy), (gx + 3, gy - 7)], fill=GRASS_SHADE, width=1.0)
    if fall is not None:
        a, w = fall
        ex, ey = m.at(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)), top - 2)
        fx, fy = m.at(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)), 0)
        # the stream across the grass to its edge
        sx0, sy0 = tx + (ex - tx) * 0.62, ty + (ey - ty) * 0.62
        brook = bez((sx0, sy0), ((sx0 + ex) / 2 + 5, (sy0 + ey) / 2 - 2), (ex, ey), 6)
        d.line(brook, fill=WATER_DEEP, width=w * 0.7)
        d.line(brook, fill=WATER, width=w * 0.42)
        _falls(d, ex, ey, fy, w, seed)
    return (tx, ty)


ISLE_CELLS = _disc_cells(-2.0, -2.0, 2.8)


@landmark("isle_great", size=(330, 300), anchor=(166, 278), cells=ISLE_CELLS,
          emit=[dict(x=-40, y=-30, sx=30, sy=6, kind="mist", rate=3, rgb=(0.92, 0.96, 1.0)),
                dict(x=-40, y=-90, sx=6, sy=40, kind="falls", rate=8, rgb=(0.75, 0.88, 1.0))])
def isle_great(d, g, m):
    """The greatest of the Drifting Isles: a hill of grass on a mass of rock hanging over the cloud, the rock tapering
    under it to a point, strata across it; on it pines and two columns still standing of something built there once,
    a lintel across them; a stream crossing it and falling off its edge in front into the cloud."""
    top = 150.0
    tx, ty = _isle(d, m, -2.0, -2.0, 3.7, 3.0, top, 124, 11, fall=(112, 10.0))
    # two columns of the court's marble with their lintel, a pine either side
    for (dx, dy) in ((-34, -8), (8, -14)):
        x, y = tx + dx, ty + dy
        cel(d, Poly([(x - 5, y), (x + 5, y), (x + 4.5, y - 44), (x - 4.5, y - 44)]), MARBLE, sh=(3.0, 0.0), tone=MARBLE_SHADE, lw=1.2,
            line_color=ink(MARBLE_SHADE))
        cel(d, Poly([(x - 7, y - 44), (x + 7, y - 44), (x + 7, y - 49), (x - 7, y - 49)]), MARBLE_LIT, sh=None, lw=1.0, line_color=ink(MARBLE_SHADE))
    cel(d, Poly([(tx - 44, ty - 52), (tx + 18, ty - 62), (tx + 18, ty - 54), (tx - 44, ty - 44)]), MARBLE, sh=(0.0, 2.0), tone=MARBLE_SHADE,
        lw=1.2, line_color=ink(MARBLE_SHADE))
    _pine(d, tx + 44, ty - 10, 46, 13)
    _pine(d, tx + 60, ty + 4, 36, 10)
    _pine(d, tx - 62, ty + 6, 40, 11)


@landmark("isle_small", size=(220, 280), anchor=(110, 260), cells=_disc_cells(-1.0, -1.0, 1.6),
          emit=[dict(x=20, y=-20, sx=16, sy=4, kind="mist", rate=2, rgb=(0.92, 0.96, 1.0)),
                dict(x=20, y=-90, sx=4, sy=50, kind="falls", rate=5, rgb=(0.75, 0.88, 1.0))])
def isle_small(d, g, m):
    """...a smaller one hanging higher, a pine on it, a thread of water off its edge."""
    tx, ty = _isle(d, m, -1.0, -1.0, 2.0, 1.7, 182, 84, 23, fall=(60, 6.0))
    _pine(d, tx - 16, ty - 2, 40, 11)
    cel(d, Ell(tx + 18, ty - 3, 9, 6), ROCK_LIT, sh=(3.0, 2.0), tone=ROCK, lw=1.1, line_color=ink(ROCK_SHADE))


@landmark("isle_rock", size=(140, 220), anchor=(70, 202), cells=_disc_cells(-0.5, -0.5, 1.1))
def isle_rock(d, g, m):
    """...and a lump of bare rock afloat on its own, a tuft of grass on it."""
    _isle(d, m, -0.5, -0.5, 1.15, 1.0, 150, 56, 37, fall=None)
