"""The Aerie's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Great Orrery, the star court's
armillary of brass as tall as a house is long, rings within rings round a sun of gold, its worlds swung out round it on
long arms over the star paving, the telescope and the celestial globe of the court's observers beside it (the
instrument its Orreries walked away from: design/mmo.md, *Mobs*); and the Drifting Isles, islets of rock hanging over
the sea of cloud off the windswept steps, grass and pines on them, water falling from them into the cloud. The Aerie is
bright noon above the weather, where lights show nothing and an added glow little: the orrery is carried by brass and
midnight-blue enamel against pale flagstones and white cloud, and its sun is painted over (`blend="over"`); the isles
by their dark undersides against the white."""

import math

from PIL import Image, ImageChops

from generate_landmarks import (CELL_UNITS, Ell, Limb, Poly, arc_pts, band, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                done, glow_dot, glow_shape, hull, ink, landmark, lathe, light_mass, lit, mask_of, mix, over,
                                pool, rect, shade, solid, stroke, tint, tones, HW, HH)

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


# -- The finish (the sprite quality pass, 2026-12-11) ------------------------------------------------------
#
# Brass read as metal only with broad bands: a third of a mass in shade with a deep core and the pale court's light
# thrown back at its very edge, a lit band and a hot streak toward the sun (landmarks_acropolis._metal, for brass); a
# ring is a round bar, its half from the light in shade, a lit stripe along it and a glint where it turns to the sun.

BRASS_CORE = (124, 76, 38)        # brass in its deepest shade
BRASS_REFLECT = (214, 152, 78)    # ...and the pale paving's light thrown back into it at its very edge
BRASS_SPEC = (255, 252, 226)      # where polished brass catches the sun
MARBLE_DEEP = (150, 142, 184)     # marble's lilac at the core of its shade (generate_tiles' MARBLE_TONES)
LIGHT = (-0.55, -0.83)            # toward the light, on the screen
# light_mass's words for the stuffs: what a shade multiplies by, its core again, the light thrown back, the lit side
BRASS_LM = dict(shade_rgb=(204, 168, 178), core_rgb=(176, 150, 196), reflect_rgb=(96, 58, 18), lit_rgb=(112, 104, 70),
                spec_rgb=(210, 206, 170))
MARBLE_LM = dict(shade_rgb=(206, 200, 232), core_rgb=(196, 188, 226), reflect_rgb=(60, 54, 40), lit_rgb=(40, 38, 30))
ENAMEL_LM = dict(shade_rgb=(170, 160, 210), core_rgb=(170, 160, 210), reflect_rgb=None, lit_rgb=(70, 74, 96))


def _metal(d, shape, sh, hi=None, col=BRASS, tone=BRASS_SHADE, core=BRASS_CORE, reflect=BRASS_REFLECT, lit_=BRASS_LIT,
           spec=BRASS_SPEC, line=BRASS_DEEP, lw=1.5):
    """A mass of polished metal: flat in `col`, on its side from the light a band of shade `sh` deep (a shift, as `cel`
    has it) with a deep core and a rim of reflected light at its very edge, on its side to the light a lit band `hi`
    with a hot streak in it, inked round in `line`."""
    shape.draw(d, fill=col)
    for (k, c_) in ((1.0, tone), (0.55, core), (0.16, reflect)):
        if c_ is None:
            continue
        L = d.sub()
        shape.draw(L, fill=c_)
        shape.shift(-sh[0] * k, -sh[1] * k).draw(L, fill=CLEAR)
        d.merge(L)
    if hi:
        for (k, c_) in ((1.0, lit_), (0.42, spec)):
            if c_ is None:
                continue
            L = d.sub()
            shape.draw(L, fill=c_)
            shape.shift(hi[0] * k, hi[1] * k).draw(L, fill=CLEAR)
            d.merge(L)
    if lw:
        shape.draw(d, fill=None, outline=line, width=lw)


def _tube(d, run, w, col=BRASS, tone=BRASS_SHADE, lit_=BRASS_LIT, deep=BRASS_DEEP, spec=BRASS_SPEC, glint=True, ink_w=2.8):
    """A round bar of metal along a run of picture points, `w` thick: inked in `deep`, its half from the light in
    `tone`, a lit stripe along its edge toward the light and, where the run turns most toward the light, a glint."""
    lx, ly = LIGHT
    stroke(d, run, w + ink_w, deep)
    stroke(d, run, w, tone)
    stroke(d, [(x + lx * w * 0.16, y + ly * w * 0.16) for (x, y) in run], w * 0.6, col)
    stroke(d, [(x + lx * w * 0.27, y + ly * w * 0.27) for (x, y) in run], max(0.8, w * 0.22), lit_)
    if glint and spec and len(run) > 4:
        i = min(range(1, len(run) - 1), key=lambda j: run[j][0] * 0.55 + run[j][1] * 0.83)
        seg = run[max(0, i - 2):i + 3]
        stroke(d, [(x + lx * w * 0.27, y + ly * w * 0.27) for (x, y) in seg], max(0.8, w * 0.24), spec)


def _globe(d, x, y, r, col, detail=None, line=None, lw=1.4, deep=(64, 40, 110), lit_rgb=(120, 110, 80), gloss=True):
    """A world (or any ball with something on it): flat in `col`, `detail(layer)` drawn on it, then a third of it in
    shade on its lower right with a deep core and the light thrown back at its very edge, lit on its upper left, a gloss
    and a glint; inked round."""
    ball = Ell(x, y, r, r)
    ball.draw(d, fill=col)
    if detail is not None:
        clipped(d, ball, detail)
    L = d.sub()
    ball.draw(L, fill=(255, 255, 255))
    shade_rgb = tuple(int(255 - (255 - c) * 0.42) for c in deep)
    light_mass(d, L, (r * 0.66, r * 0.52), (r * 0.34, r * 0.3), shade_rgb=shade_rgb, core_rgb=shade_rgb,
               reflect_rgb=(70, 60, 50), lit_rgb=lit_rgb)
    if gloss and r > 2.5:
        over(d, Ell(x - r * 0.42, y - r * 0.44, r * 0.26, r * 0.17), (255, 255, 250, 150))
        Ell(x - r * 0.5, y - r * 0.52, r * 0.1, r * 0.08).draw(d, fill=(255, 255, 255))
    ball.draw(d, fill=None, outline=line or ink(col), width=lw)


def _sphere(d, x, y, r, col, lit_=None, shade_=None, lw=1.4, line=None):
    """A small ball of metal at picture point (x, y), `r` round: a third of it in shade with a core, lit, a glint."""
    tone = shade_ or shade(col)
    _metal(d, Ell(x, y, r, r), (r * 0.66, r * 0.52), (r * 0.32, r * 0.3), col=col, tone=tone, core=shade(tone, 0.5),
           reflect=mix(tone, col, 0.4), lit_=lit_ or lit(col), spec=None, line=line or ink(col), lw=lw)
    if r > 2.5:
        Ell(x - r * 0.46, y - r * 0.48, r * 0.16, r * 0.12).draw(d, fill=(255, 255, 250))


def _round(d, foot, top, r, col, top_col, line, lm, sh_k=0.62, detail=None, bevel=None, lw=1.5):
    """An upright round solid (a plinth's step, a drum) from picture point `foot` up to `top`, `r` across: flat in
    `col` with `detail(layer)` on it, lit whole by `lm` (light_mass's words: a third of it in shade down its right), its
    top an ellipse in `top_col`, a bevel of light along the top's front edge, inked round."""
    body = Poly(arc_pts(foot[0], foot[1], r, r * 0.5, 0, 180, 28) + arc_pts(top[0], top[1], r, r * 0.5, 180, 360, 28))

    def lay(L):
        body.draw(L, fill=col)
        if detail is not None:
            clipped(L, body, detail)
        M = L.sub()
        body.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (r * sh_k * 2, 0.0), (r * 0.2, 0.0), **lm)
        T = Ell(top[0], top[1], r, r * 0.5)
        T.draw(L, fill=top_col)
        M2 = L.sub()
        T.draw(M2, fill=(255, 255, 255))
        light_mass(L, M2, (r * 0.5, r * 0.2), None, **dict(lm, core_rgb=None, reflect_rgb=None), k=0.55)
        L.line(arc_pts(top[0], top[1], r - 1.6, r * 0.5 - 1.2, 15, 165, 20), fill=bevel or lit(top_col, 0.6), width=1.6)
        L.line(arc_pts(top[0], top[1], r, r * 0.5, 0, 180, 28), fill=mix(line, col, 0.35), width=lw * 0.6)
    done(d, lay, rim=0, deep=0, lw=lw, line=line)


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
SUN_INK = (150, 70, 30)
SUN_CHEEK = (255, 132, 96)


@landmark("great_orrery", size=(500, 298), anchor=(250, 282), cells=ORR_FOOT, under=_world_cells(),
          glow=dict(period=3800, lo=0.7, hi=1.0, blend="over"),
          emit=[dict(x=0, y=-162, sx=26, sy=22, kind="motes", rate=3, rgb=(1.0, 0.9, 0.5)),
                dict(x=0, y=-100, sx=150, sy=46, kind="sparks", rate=1, rgb=(1.0, 0.92, 0.6))])
def great_orrery(d, g, m):
    """The Great Orrery: on a round plinth of marble stepped twice, banded with the star paving's midnight blue and set
    with stars, a drum of brass with its gears and the great crank that turns it all; out of it a column of brass, and
    on the column an armillary of rings within rings, the meridian standing face on, the horizon and the zodiac's band
    and a colure about them, a smaller sphere of three rings inside those, and in the heart of it all a sun of gold with
    a face, as stern as its Orreries' (its light painted over, on the rings). Its worlds swing round it on long arms of
    brass from collars on the column: a red one low on the left and a blue one on the right, each with its moon on a
    wire, a violet one and a ringed gold one high and swung back, each on a post at its arm's end.
    Redrawn in the sprite quality pass (2026-12-11): every brass mass a metal (`_metal`, `_tube`), the marble lit whole
    in lilac (`_round`), the worlds banded and lit as globes, the crank its story."""
    cx, cy = m.at(*ORR_C)
    P = lambda X, Y, Z: _proj(cx, cy, X, Y, Z)  # noqa: E731
    C = (0.0, 0.0, ORR_Z)
    pool(d, cx + 12, cy + 6, 110, 40, 60)
    # the plinth: two rounds of marble, the lower banded with the midnight paving and its stars
    for (r0, z0, z1, banded) in ((66, 0, 14, True), (50, 14, 26, False)):
        foot, top = P(0, 0, z0), P(0, 0, z1)

        def stars(L, foot=foot, top=top, r0=r0):
            sb = Poly(arc_pts(foot[0], foot[1] - 3.5, r0, r0 * 0.5, 0, 180, 24) + arc_pts(top[0], top[1] + 3.5, r0, r0 * 0.5, 180, 0, 24))
            sb.draw(L, fill=ENAMEL)
            for k in range(9):
                a = math.radians(14 + k * 19)
                sx, sy = foot[0] + r0 * 0.94 * math.cos(a), foot[1] - 7 + r0 * 0.47 * math.sin(a)
                _twinkle(L, sx, sy, 3.6, STAR)
            L.line(arc_pts(foot[0], foot[1] - 3.5, r0, r0 * 0.5, 0, 180, 24), fill=BRASS, width=1.3)
            L.line(arc_pts(top[0], top[1] + 3.5, r0, r0 * 0.5, 0, 180, 24), fill=BRASS, width=1.3)
        _round(d, foot, top, r0, MARBLE, MARBLE_LIT, ink(MARBLE_SHADE), MARBLE_LM, detail=stars if banded else None,
               bevel=(255, 255, 252))
    # the drum of the works on it, a ring of teeth round its rim; the crank that drives it out of its right
    foot, top = P(0, 0, 26), P(0, 0, 44)

    def teeth(L, foot=foot):
        for k in range(15):
            a = math.radians(6 + k * 12)
            tx, ty = foot[0] + 34 * math.cos(a), foot[1] - 9 + 17 * math.sin(a)
            Poly([(tx - 1.6, ty - 5.5), (tx + 1.6, ty - 5.5), (tx + 1.6, ty + 5.5), (tx - 1.6, ty + 5.5)]).draw(L, fill=BRASS_DEEP)
            L.line([(tx - 0.8, ty - 5), (tx - 0.8, ty + 5)], fill=BRASS_LIT, width=0.8)
    _round(d, foot, top, 34, BRASS, ENAMEL, BRASS_DEEP, BRASS_LM, detail=teeth, bevel=BRASS_LIT, lw=1.5)
    _tube(d, arc_pts(top[0], top[1], 27, 13.5, 0, 360, 40), 2.6, ink_w=1.6, glint=False)
    _crank(d, P)
    # the arms of the worlds swung back behind everything (their far halves), then the column
    col_top = ORR_Z - ORR_R + 4
    for (th, rho, z, r, colw, extra) in WORLDS:
        if math.sin(math.radians(th)) < -0.2:
            _arm(d, cx, cy, th, rho, z)
    cb, ct = P(0, 0, 44), P(0, 0, col_top)
    _metal(d, Limb([cb, ct], [9.0, 7.0], cap=True, cap0=True), (8.0, 0.0), (3.4, 0.0), lw=1.5)
    for z in (60, 80):
        _metal(d, Ell(*P(0, 0, z), 12, 5), (7.0, 2.4), (3.0, 1.0), lw=1.2)
    # the rings: each a round bar of brass round the sun, its far half drawn before the sun and its near half after
    rings = [(ORR_R, (1, 0, 0), (0, 0, 1), 8.5, BRASS),                                              # the meridian, face on
             (ORR_R, (1, 0, 0), (0, 1, 0), 7.5, BRASS),                                              # the horizon
             (ORR_R * 0.97, (math.cos(math.radians(24)), 0, math.sin(math.radians(24))), (0, 1, 0), 12.0, ENAMEL),   # the zodiac
             (ORR_R * 0.99, (0.70, 0.70, 0), (0, 0, 1), 5.0, BRASS_SHADE),                           # a colure
             (ORR_R * 0.6, (math.cos(math.radians(-38)), 0, math.sin(math.radians(-38))), (0, 0.6, 0.8), 5.0, BRASS),
             (ORR_R * 0.6, (0, 0.6, 0.8), (math.cos(math.radians(30)), 0, -math.sin(math.radians(30))), 5.0, BRASS),
             (ORR_R * 0.6, (1, 0, 0), (0, 0, 1), 4.5, BRASS_LIT)]
    pts = [_ring_pts(cx, cy, C, R, a, b) for (R, a, b, w, col) in rings]
    for (R, a, b, w, col), p in zip(rings, pts):
        for run in _runs(p, False):
            if col == ENAMEL:
                _tube(d, run, w, col=ENAMEL_DEEP, tone=(18, 22, 46), lit_=ENAMEL, deep=(14, 16, 36), glint=False)
            else:
                _tube(d, run, w, col=BRASS_SHADE, tone=BRASS_CORE, lit_=BRASS, deep=BRASS_DEEP, glint=False)
    # the polar axis through it, tilted, and the sun on it
    a0, a1 = P(-22, 0, ORR_Z - ORR_R - 4), P(22, 0, ORR_Z + ORR_R + 2)
    _tube(d, [a0, a1], 2.6, ink_w=1.8, glint=False)
    _sphere(d, a1[0], a1[1], 4.2, BRASS, lit_=BRASS_LIT, shade_=BRASS_SHADE, lw=1.0, line=BRASS_DEEP)
    sx, sy = P(0, 0, ORR_Z)
    _sun(d, sx, sy)
    for (R, a, b, w, col), p in zip(rings, pts):
        for run in _runs(p, True):
            if col == ENAMEL:
                _tube(d, run, w, col=ENAMEL, tone=ENAMEL_DEEP, lit_=ENAMEL_LIT, deep=(18, 22, 46), spec=(150, 170, 230))
                # the zodiac's signs, stars of gold along it
                for k in range(3, len(run) - 2, 4):
                    x, y = run[k]
                    _twinkle(d, x - 0.6, y - 1.2, 3.0, STAR)
            else:
                _tube(d, run, w, col=col, tone=shade(col, 0.75) if col != BRASS_SHADE else BRASS_CORE,
                      lit_=BRASS_LIT if col != BRASS_LIT else BRASS_SPEC)
                if R == ORR_R and a == (1, 0, 0) and b == (0, 1, 0):
                    # the horizon's degrees
                    for k in range(2, len(run) - 1, 3):
                        x, y = run[k]
                        d.line([(x, y - w * 0.1), (x, y + w * 0.45)], fill=BRASS_DEEP, width=1.0)
    # its cradle: the meridian held at its foot on the column's top, and a finial over it
    ft = P(0, 0, ORR_Z - ORR_R)
    _metal(d, Poly([(ft[0] - 16, ft[1] + 10), (ft[0] + 16, ft[1] + 10), (ft[0] + 8, ft[1] - 6), (ft[0] - 8, ft[1] - 6)]), (12.0, 0.0),
           (4.0, 0.0), lw=1.4)
    tp = P(0, 0, ORR_Z + ORR_R)
    _sphere(d, tp[0], tp[1] - 6, 7, BRASS, lit_=BRASS_LIT, shade_=BRASS_SHADE, lw=1.3, line=BRASS_DEEP)
    _star(d, tp[0], tp[1] - 22, 13, BRASS_LIT)
    # the arms of the worlds out to the sides and swung toward us, then the worlds themselves
    for (th, rho, z, r, colw, extra) in WORLDS:
        if math.sin(math.radians(th)) >= -0.2:
            _arm(d, cx, cy, th, rho, z)
    for (th, rho, z, r, colw, extra) in sorted(WORLDS, key=lambda w_: math.sin(math.radians(w_[0]))):
        _world(d, g, cx, cy, th, rho, z, r, colw, extra)
    # the sun's light, painted over: a halo round its disc and rays (its face left to be seen), a gloss on it
    if g is not None:
        for (rr, a) in ((64, 26), (50, 40), (38, 64)):
            over(g, Ell(sx, sy, rr, rr), SUN + (a,))
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            over(g, Poly([(sx + 30 * math.cos(a - 0.12), sy + 30 * math.sin(a - 0.12)), (sx + 66 * math.cos(a), sy + 66 * math.sin(a)),
                          (sx + 30 * math.cos(a + 0.12), sy + 30 * math.sin(a + 0.12))]), SUN_LIT + (110,))
        Ell(sx, sy, 26, 26).draw(g, fill=CLEAR)
        over(g, Poly(arc_pts(sx, sy, 24, 24, 150, 300, 14) + arc_pts(sx + 5, sy + 4, 20, 20, 300, 150, 14)), SUN_CORE + (150,))
        _star(g, tp[0], tp[1] - 22, 13, SUN_LIT)


def _twinkle(d, x, y, r, col):
    """A twinkle of four points, flat: a star set in the enamel."""
    k = r * 0.3
    Poly([(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k), (x, y + r), (x - k, y + k), (x - r, y), (x - k, y - k)]).draw(d, fill=col)


def _crank(d, P):
    """The great crank that turns the works: an axle out of the drum's right, an arm of brass down from it, and a grip
    of red lacquered wood on its end."""
    s0 = P(26, 10, 36)
    s1 = P(46, 20, 36)
    _tube(d, [s0, s1], 4.4, ink_w=2.4)
    a1 = (s1[0] + 4, s1[1] + 20)
    _metal(d, Limb([s1, a1], [4.4, 3.4], cap=True, cap0=True), (4.0, 0.0), (1.8, 0.0), lw=1.3)
    _sphere(d, s1[0], s1[1], 5.0, BRASS, lit_=BRASS_LIT, shade_=BRASS_SHADE, lw=1.2, line=BRASS_DEEP)
    grip = Limb([(a1[0] - 1, a1[1]), (a1[0] + 17, a1[1] + 5)], [3.8, 4.2], cap=True, cap0=True)
    cel(d, grip, (214, 58, 48), sh=(0.0, 3.0), tone=(140, 32, 40), lw=1.4, line_color=(90, 22, 30), hi=(0.0, 1.4), hi_tone=(252, 132, 110))
    _sphere(d, a1[0], a1[1], 3.0, BRASS, lit_=BRASS_LIT, shade_=BRASS_SHADE, lw=1.0, line=BRASS_DEEP)


def _sun(d, sx, sy):
    """The sun in the heart of the orrery: a corona of points round a disc of gold, and on it a face as stern as its
    Orreries' (slit eyes under brows cut down in a V, a hard mouth), lit whole as a ball."""
    rays = []
    for i in range(24):
        a = math.radians(i * 15 + 7.5)
        rr = 35.0 if i % 2 == 0 else 26.5
        rays.append((sx + rr * math.cos(a), sy + rr * math.sin(a)))
    cel(d, Poly(rays), SUN_DEEP, sh=(4.0, 4.0), tone=shade(SUN_DEEP, 0.7), hi=(2.0, 2.0), hi_tone=SUN, lw=1.4, line_color=SUN_INK)

    def face(L):
        for sd in (-1, 1):
            ex, ey = sx + sd * 8.5, sy - 1.5
            Poly([(ex - 5.0, ey - 2.4), (ex + 5.0, ey - 2.4), (ex + 4.2, ey + 2.4), (ex - 4.2, ey + 2.4)]).draw(L, fill=SUN_INK)
            Ell(ex - sd * 0.8, ey, 1.6, 1.6).draw(L, fill=SUN_LIT)
            stroke(L, [(sx + sd * 14.5, ey - 8.0), (sx + sd * 2.5, ey - 3.6)], 3.0, SUN_INK)
            over(L, Ell(sx + sd * 13.0, sy + 6.5, 4.4, 2.6), SUN_CHEEK + (150,))
        stroke(L, [(sx - 6.5, sy + 10.5), (sx, sy + 8.4), (sx + 6.5, sy + 10.5)], 2.6, SUN_INK)
    _globe(d, sx, sy, 24, SUN, detail=face, line=SUN_INK, lw=1.6, deep=(220, 90, 30), lit_rgb=(120, 100, 40), gloss=False)


def _star(d, x, y, r, col):
    """A star of four long points and four short, cut in facets: each point's half toward the light lit, the other
    in its colour, and those turned from the light a step down."""
    pts = []
    for k in range(16):
        a = math.radians(-90 + k * 22.5)
        rr = r if k % 4 == 0 else (r * 0.45 if k % 2 == 0 else r * 0.28)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    deep = shade(col, 0.8)
    for i in range(16):
        p, q = pts[i], pts[(i + 1) % 16]
        mx, my = (p[0] + q[0]) / 2 - x, (p[1] + q[1]) / 2 - y
        n = math.hypot(mx, my) or 1.0
        facing = (mx * LIGHT[0] + my * LIGHT[1]) / n
        tip_first = i % 2 == 0
        tone = lit(col, 0.7) if facing > 0.25 else (col if facing > -0.35 else deep)
        if tip_first != (facing > 0):
            tone = mix(tone, deep, 0.45)
        Poly([(x, y), p, q]).draw(d, fill=tone)
    Poly(pts).draw(d, fill=None, outline=BRASS_DEEP, width=1.2)


def _arm(d, cx, cy, th, rho, z):
    """A world's arm: from a collar on the column out `rho` at `th` degrees, `z` up, then a post up or down to its
    world; a brace under it from lower on the column."""
    a = math.radians(th)
    c0 = _proj(cx, cy, 0, 0, z)
    end = _proj(cx, cy, rho * math.cos(a), rho * math.sin(a), z)
    mid = _proj(cx, cy, rho * 0.55 * math.cos(a), rho * 0.55 * math.sin(a), z)
    brace0 = _proj(cx, cy, 0, 0, z - 30 if z > 90 else 54)
    _tube(d, [brace0, mid], 1.6, col=BRASS_SHADE, tone=BRASS_CORE, lit_=BRASS, ink_w=1.4, glint=False)
    _tube(d, [c0, end], 3.2, ink_w=2.0, glint=False)
    _metal(d, Ell(c0[0], c0[1], 9, 4.5), (6.0, 2.0), (2.4, 0.8), lw=1.0)


WORLD_LOOKS = {
    # its colour: what is drawn on it before it is lit as a ball
    (230, 98, 72): "red", (92, 176, 206): "blue", (166, 132, 222): "violet", (238, 206, 140): "gold"}


def _world(d, g, cx, cy, th, rho, z, r, col, extra):
    """A world at its arm's end: on a short post over the arm, its face drawn and lit as a globe (the red one dusty with
    a white cap, the blue one green lands under white cloud, the violet one and the gold one banded), a moon on a wire
    of its own or a ring about it; a glint of the sun on it (painted over)."""
    wx, wy = _world_at(cx, cy, th, rho, z)
    py = wy - r - 8
    _tube(d, [(wx, wy), (wx, py + r * 0.6)], 1.8, ink_w=1.6, glint=False)
    _metal(d, Ell(wx, wy, 4.5, 2.4), (3.0, 1.0), None, lw=0.9)
    look = WORLD_LOOKS.get(tuple(col))

    def detail(L):
        if look == "red":
            for (u, v, rx, ry) in ((-0.3, 0.15, 0.42, 0.22), (0.35, -0.2, 0.3, 0.18), (0.1, 0.55, 0.5, 0.16)):
                Ell(wx + u * r, py + v * r, rx * r, ry * r).draw(L, fill=shade(col, 0.55))
            Ell(wx - r * 0.12, py - r * 0.8, r * 0.5, r * 0.26).draw(L, fill=(252, 248, 246))
        elif look == "blue":
            blob(L, [Ell(wx - r * 0.32, py + r * 0.18, r * 0.42, r * 0.3), Ell(wx - r * 0.1, py + r * 0.42, r * 0.3, r * 0.2)],
                 (112, 190, 96), sh=None, line=False)
            blob(L, [Ell(wx + r * 0.36, py - r * 0.3, r * 0.3, r * 0.24)], (112, 190, 96), sh=None, line=False)
            for (u, v, w_) in ((-0.5, -0.38, 0.5), (0.1, 0.0, 0.62), (0.3, 0.6, 0.4)):
                stroke(L, [(wx + (u - w_ / 2) * r, py + v * r), (wx + (u + w_ / 2) * r, py + (v - 0.08) * r)], r * 0.14, (248, 252, 255))
        elif look in ("violet", "gold"):
            dk = shade(col, 0.6)
            for (v, h) in ((-0.62, 0.14), (-0.2, 0.2), (0.24, 0.16), (0.6, 0.12)):
                L.line(arc_pts(wx, py + v * r - r * 0.1, r * 1.05, r * 0.32, 0, 180, 14), fill=dk, width=h * r)
            if look == "violet":
                Ell(wx + r * 0.28, py + r * 0.3, r * 0.26, r * 0.15).draw(L, fill=(236, 120, 150))
    if extra == "ring":
        far = arc_pts(wx, py, r * 1.75, r * 0.47, 180, 360, 24)
        stroke(d, far, r * 0.34 + 2.0, ink(col))
        stroke(d, far, r * 0.34, shade(col, 0.7))
        d.line(arc_pts(wx, py, r * 1.75, r * 0.47, 185, 355, 24), fill=shade(col, 1.1), width=r * 0.06)
    _globe(d, wx, py, r, col, detail=detail, line=ink(col), lw=1.5)
    if extra == "ring":
        near = arc_pts(wx, py, r * 1.75, r * 0.47, 0, 180, 24)
        stroke(d, near, r * 0.34 + 2.0, ink(col))
        stroke(d, near, r * 0.34, lit(col, 0.35))
        d.line(arc_pts(wx, py, r * 1.75, r * 0.47, 5, 175, 24), fill=shade(col, 0.9), width=r * 0.06)
        d.line(arc_pts(wx, py - r * 0.07, r * 1.72, r * 0.44, 110, 175, 10), fill=(255, 250, 226), width=r * 0.08)
    if extra == "moon":
        mx, my = wx + r * 1.9, py - r * 0.6
        _tube(d, [(wx + r * 0.7, py - r * 0.2), (mx, my)], 1.2, ink_w=1.2, glint=False)
        mr = max(4.0, r * 0.36)

        def craters(L):
            for (u, v, q) in ((-0.3, -0.1, 0.28), (0.3, 0.35, 0.2), (0.25, -0.4, 0.16)):
                Ell(mx + u * mr, my + v * mr, q * mr, q * mr).draw(L, fill=(170, 166, 184))
        _globe(d, mx, my, mr, (226, 224, 232), detail=craters, lw=1.1, gloss=False)
    if g is not None:
        over(g, Ell(wx - r * 0.42, py - r * 0.44, r * 0.3, r * 0.2), (255, 255, 255, 230))


def _mbox(d, m, x0, y0, x1, y1, z0, z1, col=MARBLE, top=MARBLE_LIT, right=MARBLE_SHADE, line=None, lw=1.4, detail=None):
    """A box of marble (or anything) finished: its faces as `box` has them, a deep core low on its shaded face, a bevel
    of light along its top's front edges, one bold line round it. `detail(layer, faces)` draws on its faces first."""
    line = line or ink(right)

    def lay(L):
        tp, lf, rf = box(L, m, x0, y0, x1, y1, z0, z1, col, top=top, right=right, line=False)
        if detail is not None:
            detail(L, (tp, lf, rf))
        band(L, mask_of(L, [rf]), (0.9, 0.5), max(1.5, (x1 - x0) * 6.0), mix(right, MARBLE_DEEP, 0.6) + (255,))
        band(L, mask_of(L, [lf]), (0.0, 1.0), 2.0, mix(col, right, 0.5) + (255,))
        L.line([m.at(x0, y1, z1), m.at(x1, y1, z1), m.at(x1, y0, z1)], fill=lit(top, 0.8), width=1.4)
        L.line([m.at(x1, y1, z1), m.at(x1, y1, z0)], fill=mix(line, col, 0.5), width=0.8)
    done(d, lay, rim=0, deep=0, lw=lw, line=line)


@landmark("orrery_telescope", size=(212, 200), anchor=(84, 180), cells=rect(2, 2),
          glow=dict(period=2600, lo=0.4, hi=1.0, blend="over"))
def orrery_telescope(d, g, m):
    """The star court's great telescope: a tube of brass banded with the midnight enamel, three people long, raised to
    the sky up the screen to the right on a fork of brass, a finder riding on it, on a pier of marble; its lens catching
    the sun, and the astronomer's step stool left under its eyepiece. Redrawn in the sprite quality pass (2026-12-11):
    the tube a polished metal along its length, the pier finished in lilac."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 8, cy + 3, 40, 15, 64)
    # the pier
    _mbox(d, m, -1.15, -1.15, 0.15, 0.15, 0, 8, lw=1.4)

    def pier_band(L, faces):
        tp, lf, rf = faces
        Poly([m.at(-0.95, -0.05, 30), m.at(-0.05, -0.05, 30), m.at(-0.05, -0.05, 36), m.at(-0.95, -0.05, 36)]).draw(L, fill=ENAMEL)
        Poly([m.at(-0.05, -0.05, 30), m.at(-0.05, -0.95, 30), m.at(-0.05, -0.95, 36), m.at(-0.05, -0.05, 36)]).draw(L, fill=ENAMEL_DEEP)
        for t in (0.25, 0.5, 0.75):
            x, y = m.at(-0.95 + 0.9 * t, -0.05, 33)
            _twinkle(L, x, y, 2.2, STAR)
    _mbox(d, m, -0.95, -0.95, -0.05, -0.05, 8, 46, lw=1.4, detail=pier_band)
    px, py = cx, cy - 46
    # the step stool under the eyepiece, its top worn
    sx, sy = m.at(-1.55, 0.35)
    for (u, v) in ((-0.17, -0.17), (0.17, -0.17), (-0.17, 0.17), (0.17, 0.17)):
        lx_, ly_ = m.at(-1.55 + u, 0.35 + v)
        stroke(d, [(lx_, ly_), (lx_ + (sx - lx_) * 0.25, ly_ - 14)], 2.2, (120, 80, 56))
    _mbox(d, m, -1.8, 0.1, -1.3, 0.6, 14, 18, col=(196, 140, 92), top=(226, 176, 122), right=(150, 100, 70), lw=1.1)
    # the fork and its pivot
    fork = Poly([(px - 12, py + 2), (px + 12, py + 2), (px + 9, py - 22), (px + 3, py - 30), (px - 3, py - 30), (px - 9, py - 22)])
    _metal(d, fork, (9.0, 0.0), (3.0, 0.0), lw=1.4)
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
    _tube(d, [pv, cw], 2.4, ink_w=1.6, glint=False)
    _sphere(d, cw[0], cw[1], 8, BRASS_SHADE, lit_=BRASS, shade_=BRASS_CORE, lw=1.3, line=BRASS_DEEP)
    tube = seg(-lo_, hi_, 8.0, 12.5)

    def body(L):
        tube.draw(L, fill=BRASS)
        for (t0, t1) in ((-30, -18), (20, 34), (70, 84)):
            clipped(L, tube, lambda l, t0=t0, t1=t1: seg(t0, t1, 16, 16).draw(l, fill=ENAMEL))
            clipped(L, tube, lambda l, t0=t0: [_seam(l, (pv[0] + ux * t, pv[1] + uy * t), nx, ny) for t in (t0, t0 + 14)])
        M = L.sub()
        tube.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (nx * 9.5, ny * 9.5), (nx * 4.0, ny * 4.0), **BRASS_LM)
    done(d, body, rim=0, deep=0, lw=1.6, line=BRASS_DEEP)
    # the finder riding on top of it, on two little brackets
    f0, f1 = (pv[0] + ux * 4 - nx * 17, pv[1] + uy * 4 - ny * 17), (pv[0] + ux * 44 - nx * 17, pv[1] + uy * 44 - ny * 17)
    for t in (10, 36):
        b0 = (pv[0] + ux * t - nx * 10, pv[1] + uy * t - ny * 10)
        stroke(d, [b0, (b0[0] - nx * 6, b0[1] - ny * 6)], 2.0, BRASS_DEEP)
    _tube(d, [f0, f1], 4.4, ink_w=2.2)
    Ell(f1[0] + ux * 0.6, f1[1] + uy * 0.6, 1.6, 2.6).draw(d, fill=(150, 200, 236))
    # the dew cap and the lens at its high end, the eyepiece at its low end
    cap = seg(hi_ - 2, hi_ + 16, 13.5, 14.5)
    _metal(d, cap, (nx * 10, ny * 10), (nx * 4, ny * 4), col=BRASS_SHADE, tone=BRASS_CORE, core=shade(BRASS_CORE, 0.4),
           reflect=BRASS_SHADE, lit_=BRASS, lw=1.5)
    lx, ly = pv[0] + ux * (hi_ + 16), pv[1] + uy * (hi_ + 16)
    cel(d, Ell(lx + ux * 1.5, ly + uy * 1.5, 5.5, 13.5), (110, 170, 226), sh=(-2.0, 3.0), tone=(70, 110, 180), lw=1.3, line_color=BRASS_DEEP,
        hi=(1.0, -2.0), hi_tone=(210, 236, 255))
    ex, ey = pv[0] - ux * (lo_ + 6.6), pv[1] - uy * (lo_ + 6.6)
    _tube(d, [e0, (ex, ey)], 8.0, col=BRASS_SHADE, tone=BRASS_CORE, lit_=BRASS, ink_w=2.4, glint=False)
    _sphere(d, pv[0], pv[1], 6.5, BRASS, lit_=BRASS_LIT, shade_=BRASS_SHADE, lw=1.3, line=BRASS_DEEP)
    if g is not None:
        over(g, Ell(lx + ux * 1.5 - 1, ly + uy * 1.5 - 4, 3.0, 6.0), (255, 255, 255, 240))
        for k in range(4):
            a = math.radians(k * 90 + 45)
            over(g, Poly([(lx + 2 * math.cos(a - 0.3), ly - 4 + 2 * math.sin(a - 0.3)), (lx + 14 * math.cos(a), ly - 4 + 14 * math.sin(a)),
                          (lx + 2 * math.cos(a + 0.3), ly - 4 + 2 * math.sin(a + 0.3))]), (255, 250, 220, 200))


def _seam(l, at, nx, ny):
    """A seam across a tube at `at`, its normal (nx, ny)."""
    l.line([(at[0] + nx * 16, at[1] + ny * 16), (at[0] - nx * 16, at[1] - ny * 16)], fill=BRASS_DEEP, width=1.4)


@landmark("orrery_globe", size=(110, 150), anchor=(54, 134), cells=rect(1, 1),
          glow=dict(period=3400, lo=0.35, hi=1.0, blend="over"))
def orrery_globe(d, g, m):
    """A celestial globe of the star court: a ball of the midnight enamel with the constellations on it in gold, in a
    meridian ring of brass and a horizon ring, on a stand of three legs with lions' feet; its stars catching the sun by
    turns, a crescent moon of brass on its top. Redrawn in the sprite quality pass (2026-12-11): the ball lit whole (its
    constellations going into its shade), the brass as metal."""
    x, y = m.at(0, 0)
    pool(d, x + 6, y + 3, 26, 10, 64)
    # the stand: three legs curving out from a stem, the horizon ring on top of them
    for (fx, fy) in ((2, -6), (-18, 4), (16, 5)):
        leg = [(x + fx, y + fy - 2), (x + fx * 0.5, y + fy * 0.4 - 22), (x, y - 40)]
        _tube(d, leg, 3.4, ink_w=1.8, glint=fy > 0)
        _sphere(d, x + fx, y + fy - 1.5, 3.2, BRASS_SHADE, lit_=BRASS, shade_=BRASS_CORE, lw=1.0, line=BRASS_DEEP)
    _metal(d, Limb([(x, y - 38), (x, y - 54)], [4.0, 3.2], cap=True, cap0=True), (4.0, 0.0), (1.6, 0.0), lw=1.2)
    gx, gy, R = x, y - 90, 32.0
    # the horizon ring's far half, the ball, the meridian, the horizon's near half
    _tube(d, arc_pts(gx + 0.3, gy + 6, R + 8.2, (R + 8) * 0.42, 180, 360, 24), 3.4, col=BRASS_SHADE, tone=BRASS_CORE, lit_=BRASS, glint=False,
          ink_w=1.4)
    stars = [(-14, -12), (-6, -18), (4, -14), (10, -6), (-18, 2), (-8, 6), (2, 12), (14, 8), (20, -2), (-2, -2), (8, 20), (-14, 16)]

    def sky(L):
        for (a, b) in ((0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7), (7, 8), (9, 3), (6, 10), (5, 11)):
            L.line([(gx + stars[a][0], gy + stars[a][1]), (gx + stars[b][0], gy + stars[b][1])], fill=mix(STAR, ENAMEL, 0.35), width=1.2)
        for (sx, sy) in stars:
            _twinkle(L, gx + sx, gy + sy, 3.0, STAR)
        L.line(arc_pts(gx, gy + 4, R * 1.02, R * 0.36, 0, 180, 20), fill=ENAMEL_LIT, width=1.2)
    _globe(d, gx, gy, R, ENAMEL, detail=sky, line=(18, 22, 46), lw=1.6, deep=(20, 10, 60), lit_rgb=(70, 78, 110))
    for i, (sx, sy) in enumerate(stars):
        if g is not None and i % 3 == 0:
            over(g, Ell(gx + sx, gy + sy, 2.6, 2.6), (255, 250, 220, 255))
    _tube(d, arc_pts(gx, gy, R + 5, R + 5, 200, 520, 40), 3.6, ink_w=2.0)
    _tube(d, arc_pts(gx + 0.3, gy + 6, R + 8.2, (R + 8) * 0.42, 0, 180, 24), 3.4, ink_w=1.4)
    # a crescent moon of brass on its top
    mx, my = gx, gy - R - 6
    moon = Poly(arc_pts(mx, my, 4.4, 4.4, 60, 300, 12) + arc_pts(mx + 2.4, my - 0.4, 3.4, 3.6, 290, 70, 10))
    _metal(d, moon, (1.6, 1.0), (0.8, 0.6), lw=1.0)


# -- The Drifting Isles -----------------------------------------------------------------------------------

ROCK_LIT = (190, 188, 212)       # the isles' rock: the peaks' pale lilac rock (cliff_art's mountain), darker under them
ROCK = (140, 134, 168)
ROCK_SHADE = (90, 84, 126)
ROCK_DEEP = (56, 50, 88)
ROCK_BEVEL = (226, 226, 242)
ROCK_TONES = tones(ROCK_LIT, ROCK, ROCK_SHADE, hi=0.4, lo=-0.3)
CLOUD_BOUNCE = (232, 240, 255)   # the sea of cloud's white light thrown up into the undersides
GRASS = (140, 203, 106)          # alpine grass, #8CCB6A
GRASS_LIT = (186, 232, 140)
GRASS_SHADE = (92, 156, 84)
PINE = (54, 120, 86)
PINE_LIT = (96, 166, 108)
WATER = (150, 204, 244)          # falling water: blue against the white of the cloud
WATER_LIT = (236, 248, 255)
WATER_DEEP = (82, 140, 206)
FOAM = (220, 236, 252)


def _tone_mask(L, col):
    """Where layer `L` is exactly `col`, as an L image: the region of one tone of a solid as it shows (its faces hidden
    under others are no part of it, as they are of `mask_of` its faces)."""
    rgb = L._img.convert("RGB")
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, tuple(col))).convert("L")
    out = L.sub()
    out._img.putalpha(ImageChops.multiply(diff.point(lambda v: 255 if v == 0 else 0), L._img.getchannel("A")))
    return out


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
    """A small pine standing at picture point (x, y): three tiers of dark green each lit on its left and deep under its
    skirt, a trunk; inked whole."""
    def lay(L):
        stroke(L, [(x, y), (x, y - h * 0.3)], max(1.6, w * 0.2), (104, 72, 56))
        for k in range(3):
            base = y - h * (0.18 + 0.26 * k)
            ww = w * (1.0 - 0.26 * k)
            tier = Poly([(x - ww, base), (x - ww * 0.55, base - h * 0.16), (x, base - h * 0.44), (x + ww * 0.55, base - h * 0.16), (x + ww, base),
                         (x + ww * 0.5, base + 1.5), (x, base - 0.5), (x - ww * 0.5, base + 1.5)])
            cel(L, tier, PINE, sh=(ww * 0.5, 0.0), tone=shade(PINE, 0.9), lw=0, line=False, hi=(ww * 0.22, 0.0), hi_tone=PINE_LIT)
            L.line([(x - ww * 0.92, base - 0.4), (x + ww * 0.92, base - 0.4)], fill=shade(PINE, 1.3), width=1.2)
    done(d, lay, rim=0, deep=0, lw=1.1, line=ink(PINE))


def _falls(d, x0, y0, y1, w, seed):
    """Water falling from picture point (x0, y0) down to the cloud at y1, `w` wide where it leaves: a sheet widening as
    it falls, lit down its left and deep down its right, white streaks in it, a plume of spray where it meets the
    cloud."""
    pts_l, pts_r = [], []
    n = 12
    for i in range(n + 1):
        t = i / float(n)
        y = y0 + (y1 - y0) * t
        half = w * (0.5 + 0.6 * t) + 1.5 * math.sin(t * 7 + seed)
        sway = 2.5 * math.sin(t * 3.0 + seed)
        pts_l.append((x0 + sway - half, y))
        pts_r.append((x0 + sway + half, y))
    sheet = Poly(pts_l + pts_r[::-1])

    def lay(L):
        cel(L, sheet, WATER, sh=(w * 0.45, 0.0), tone=WATER_DEEP, line=False, hi=(w * 0.3, 0.0), hi_tone=WATER_LIT)

        def streaks(l):
            for k in range(6):
                fx = -0.7 + 0.28 * k + 0.1 * _h(seed, k)
                top = y0 + (y1 - y0) * 0.12 * _h(k, seed)
                l.line([(x0 + fx * w * 0.9, top), (x0 + fx * w * 1.3, y1)], fill=(255, 255, 255, 230), width=1.4 if k % 2 else 0.9)
        clipped(L, sheet, streaks)
    done(d, lay, rim=0, deep=0, lw=1.2, line=ink(WATER_DEEP))
    # the spray where it falls into the cloud
    puffs = [Ell(x0 + dx * w, y1 - 3 + dy, rx, rx * 0.62) for (dx, dy, rx) in ((-1.1, 2, 9), (-0.3, -3, 11), (0.6, 0, 10), (1.3, 3, 8), (0.1, 5, 12))]
    blob(d, puffs, (250, 252, 255), sh=(2.5, 2.5), tone=FOAM, lw=1.1, line_color=WATER_DEEP)


def _isle(d, m, cx, cy, rx, ry, top, depth, seed, fall=None, tuft=True, ladder=None, teeth=(), hummocks=(), path=None):
    """An isle of rock hanging over the cloud about cell point (cx, cy): its top an oval `rx` by `ry` cells at `top`
    up, grassed; under it the rock tapering in rough tiers to a point `depth` below its top. The sprite quality pass
    (2026-12-11) finished it by its tones' regions: a bevel of the sun along the upper left of what is lit, the sea of
    cloud's white light thrown up along the foot of everything turned from the sun, its beds lit ledges over bands of
    shade, the grass's lip casting a shadow on the rock under it. `teeth` (u, v across its top, how far down as a part of
    `depth`, how thick in cells) are crags hanging under it; `hummocks` (u, v, size) rises in its grass; `path` (u, v)
    points of a path worn across it. `fall`, (where along its rim, degrees, 90 toward us; how wide), a stream falling off
    its edge to the cloud. Returns the picture point of the middle of its top."""
    pts = _oval(cx, cy, rx, ry, top, 11, seed, jag=0.08)
    pts += _oval(cx, cy, rx * 0.97, ry * 0.95, top - 12, 10, seed + 1, jag=0.1, turn=18)
    pts += _oval(cx, cy, rx * 0.84, ry * 0.8, top - depth * 0.3, 9, seed + 2, jag=0.2, turn=7)
    pts += _oval(cx + 0.1, cy, rx * 0.6, ry * 0.58, top - depth * 0.55, 7, seed + 3, jag=0.26, turn=31)
    pts += _oval(cx + 0.15, cy + 0.1, rx * 0.3, ry * 0.3, top - depth * 0.8, 5, seed + 4, jag=0.3, turn=12)
    pts.append((cx + 0.2 * (_h(seed, 9) - 0.5), cy + 0.2 * (_h(seed, 10) - 0.5), top - depth))
    # its shadow on the cloud
    sx, sy = m.at(cx, cy)
    over(d, Ell(sx + 10, sy + 4, rx * 30, ry * 13), (110, 130, 170, 60))
    tx, ty = m.at(cx, cy, top)
    rim = [m.at(cx + rx * 1.02 * math.cos(math.radians(a)), cy + ry * 1.02 * math.sin(math.radians(a)), top - (3 if (a // 30) % 2 else 0))
           for a in range(0, 360, 15)]

    def rock(L):
        # teeth of rock hanging under it, drawn first: the mass covers their roots and their points hang past it
        for (u, v, f, rr) in teeth:
            tcx, tcy = cx + u * rx, cy + v * ry
            tp = _oval(tcx, tcy, rr, rr * 0.9, top - depth * 0.42, 5, seed + 7 + u, jag=0.3, turn=40 * v)
            tp.append((tcx + 0.1, tcy + 0.1, top - depth * f))
            solid(L, m, tp, hull(tp), ROCK_TONES, lw=1.5, line=ink(ROCK_SHADE))
        faces = solid(L, m, pts, hull(pts), lambda k: GRASS if k >= 0.86 else ROCK_TONES(k), lw=1.5, line=ink(ROCK_SHADE))
        main = mask_of(L, [p for (p, k, _) in faces if k < 0.86])
        # the regions of each tone as they show (a face of a tooth under the mass is no edge)
        lit_, dark = _tone_mask(L, ROCK_LIT), _tone_mask(L, ROCK_SHADE)
        rm = L.sub()
        rm._img.putalpha(ImageChops.lighter(ImageChops.lighter(lit_._img.getchannel("A"), dark._img.getchannel("A")),
                                            _tone_mask(L, ROCK)._img.getchannel("A")))

        # its beds, round the mass's left face and its right: a lit ledge over a band of shade
        def beds(l):
            for (f, sw) in ((0.24, 0.0), (0.44, 1.3), (0.64, 2.1)):
                z = top - depth * f
                for path in ([m.at(cx - rx * 1.2, cy + ry * 1.1 * t - ry * 0.2, z + 5 * math.sin(t * 6 + sw)) for t in (0, 0.25, 0.5, 0.75, 1.0)],
                             [m.at(cx + rx * 1.1 * t - rx * 0.2, cy + ry * 1.2, z + 4 * math.sin(t * 5 + sw)) for t in (0, 0.25, 0.5, 0.75, 1.0)]):
                    l.line([(x, y + 3.0) for (x, y) in path], fill=ROCK_DEEP + (140,), width=5.0)
                    l.line(path, fill=ROCK_BEVEL + (170,), width=1.6)
        clip_to(L, main, beds)
        band(L, lit_, (-0.6, -0.8), 2.6, ROCK_BEVEL + (255,))
        band(L, dark, (0.9, -0.4), 9.0, ROCK_DEEP + (190,))
        # the cloud's light up the rock's underside, its very edge brightest
        band(L, rm, (0.0, 1.0), 13.0, CLOUD_BOUNCE + (90,))
        band(L, rm, (0.0, 1.0), 4.0, CLOUD_BOUNCE + (200,))
        # the grass's lip: its shadow on the rock just under it
        L.line([(x, y + 5) for (x, y) in rim[1:13]], fill=ROCK_DEEP + (150,), width=6.0)
    done(d, rock, rim=0, deep=0, lw=1.5, line=ink(ROCK_SHADE))

    # the grass on its top, lit, its edge ragged over the rock's lip, a bevel of the sun along its front edge; hummocks
    # in it, a path worn across it, flowers
    def grass(L):
        Poly(rim).draw(L, fill=GRASS)
        G = L.sub()
        Poly(rim).draw(G, fill=(255, 255, 255))
        for (u, v, k) in hummocks:
            hx_, hy_ = m.at(cx + u * rx, cy + v * ry, top)
            w_ = k * rx * 9.0
            Ell(hx_ + w_ * 0.12, hy_ + w_ * 0.08, w_, w_ * 0.42).draw(L, fill=GRASS_SHADE)
            Ell(hx_, hy_, w_, w_ * 0.42).draw(L, fill=GRASS)
            Ell(hx_ - w_ * 0.22, hy_ - w_ * 0.1, w_ * 0.62, w_ * 0.24).draw(L, fill=GRASS_LIT)
        if path:
            pp = [m.at(cx + u * rx, cy + v * ry, top) for (u, v) in path]
            stroke(L, pp, 7.0, (196, 176, 130))
            stroke(L, [(x - 0.6, y - 0.8) for (x, y) in pp], 4.0, (226, 210, 166))
        band(L, G, (-0.7, -0.7), 5.0, GRASS_LIT + (255,))
        band(L, G, (0.0, 1.0), 2.2, GRASS_LIT + (255,))
        for a in range(10, 190, 22):
            ex, ey = m.at(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)), top)
            Poly([(ex - 4, ey - 1), (ex, ey + 7 + 3 * _h(seed, a)), (ex + 4, ey - 1)]).draw(L, fill=GRASS_SHADE)
        if tuft:
            for k in range(9):
                gx, gy = m.at(cx + rx * 0.72 * (_h(seed, k) - 0.5), cy + ry * 0.72 * (_h(k, seed) - 0.5), top)
                L.line([(gx - 3, gy), (gx - 1, gy - 6)], fill=GRASS_SHADE, width=1.3)
                L.line([(gx + 2, gy), (gx + 3, gy - 7)], fill=GRASS_SHADE, width=1.3)
                if k % 2 == 0:
                    for j in range(3):
                        Ell(gx + 5 + 3 * j, gy - 2 + (j % 2) * 2, 1.8, 1.6).draw(L, fill=(255, 250, 236) if k % 4 == 0 else (255, 210, 80))
    done(d, grass, rim=0, deep=0, lw=1.3, line=ink(GRASS_SHADE))
    # roots and creepers hanging from under its rim, leaves along them
    for k in range(7):
        a = math.radians(25 + k * 22 + 8 * _h(seed, k + 20))
        hx_, hy_ = m.at(cx + rx * 0.9 * math.cos(a), cy + ry * 0.9 * math.sin(a), top - 14)
        ln = 16 + 30 * _h(k, seed + 4)
        vine = [(hx_ + 2 * math.sin(t * 1.7 + k), hy_ + t * ln / 5.0) for t in range(6)]
        stroke(d, vine, 2.4, (52, 70, 50))
        stroke(d, vine, 1.2, (96, 128, 80))
        for j, (vx, vy) in enumerate(vine[1::2]):
            sd = 1 if (j + k) % 2 else -1
            cel(d, Ell(vx + sd * 2.4, vy, 2.8, 1.8), GRASS_SHADE, sh=(0.8, 0.6), tone=shade(GRASS_SHADE, 0.6), lw=0.8,
                line_color=ink(GRASS_SHADE))
    if ladder is not None:
        _ladder(d, m, cx, cy, rx, ry, top, *ladder)
    if fall is not None:
        a, w = fall
        ex, ey = m.at(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)), top - 2)
        fx, fy = m.at(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)), 0)
        # the stream across the grass to its edge
        sx0, sy0 = tx + (ex - tx) * 0.62, ty + (ey - ty) * 0.62
        brook = bez((sx0, sy0), ((sx0 + ex) / 2 + 5, (sy0 + ey) / 2 - 2), (ex, ey), 6)
        stroke(d, brook, w * 0.8, WATER_DEEP)
        stroke(d, brook, w * 0.5, WATER)
        d.line([(x - 0.8, y - 0.8) for (x, y) in brook], fill=WATER_LIT, width=max(0.8, w * 0.12))
        _falls(d, ex, ey, fy, w, seed)
    return (tx, ty)


def _ladder(d, m, cx, cy, rx, ry, top, a, ln):
    """The broken end of a rope bridge hanging off the isle's rim at `a` degrees round it (90 toward us), `ln` units
    down its rock: two ropes knotted to a stake on the grass, planks between them, the last ones gone."""
    a = math.radians(a)
    x0, y0 = m.at(cx + rx * 0.98 * math.cos(a), cy + ry * 0.98 * math.sin(a), top + 1)
    rope = (150, 116, 76)
    plank = (190, 140, 92)
    sway = [2.0 * math.sin(t * 2.2) for t in range(10)]
    for sd in (-1, 1):
        stroke(d, [(x0 + sd * 6, y0 - 8), (x0 + sd * 6, y0 - 1)], 3.0, ink(plank))
        stroke(d, [(x0 + sd * 6, y0 - 8), (x0 + sd * 6, y0 - 1)], 1.8, plank)
    for sd in (-1, 1):
        pts = [(x0 + sd * 6 + sway[i] * (i / 9.0), y0 + ln * i / 9.0) for i in range(10)]
        stroke(d, pts, 1.8, ink(rope))
        stroke(d, pts, 1.0, rope)
    for i in range(1, 8):
        if i in (5,):
            continue
        y = y0 + ln * i / 9.0
        dx = sway[i] * (i / 9.0)
        tilt = 1.6 if i == 7 else 0.0
        cel(d, Poly([(x0 - 8 + dx, y - 1.6 + tilt), (x0 + 8 + dx, y - 1.6 - tilt), (x0 + 8 + dx, y + 1.6 - tilt), (x0 - 8 + dx, y + 1.6 + tilt)]),
            plank, sh=(0.0, 1.2), tone=shade(plank, 0.7), lw=1.0, line_color=ink(plank))


def _kite(d, x, y, s=1.0):
    """A kite of red and sky blue snagged in a tree at (x, y), its tail of bows hanging down from it."""
    T, Rr, B, L = (x, y - 10 * s), (x + 8 * s, y - 1 * s), (x + 1 * s, y + 12 * s), (x - 8 * s, y - 2 * s)
    C = (x, y)
    tail = [(x + 1 * s + 3 * math.sin(i * 0.9) * s, y + 12 * s + i * 5 * s) for i in range(6)]
    d.line(tail, fill=(110, 96, 90), width=0.9)
    for (i, col) in ((2, (250, 200, 80)), (4, (222, 70, 56))):
        bx, by = tail[i]
        for sd in (-1, 1):
            Poly([(bx, by), (bx + sd * 3.4 * s, by - 2 * s), (bx + sd * 3.4 * s, by + 2 * s)]).draw(d, fill=col)
    for (pts, col) in (((T, Rr, C), (150, 206, 244)), ((T, C, L), (222, 70, 56)), ((L, C, B), (90, 170, 230)), ((C, Rr, B), (176, 50, 46))):
        Poly(pts).draw(d, fill=col)
    Poly([T, Rr, B, L]).draw(d, fill=None, outline=(70, 40, 60), width=1.2)


ISLE_CELLS = _disc_cells(-2.0, -2.0, 2.8)


@landmark("isle_great", size=(330, 300), anchor=(166, 278), cells=ISLE_CELLS,
          emit=[dict(x=-40, y=-30, sx=30, sy=6, kind="mist", rate=3, rgb=(0.92, 0.96, 1.0)),
                dict(x=-40, y=-90, sx=6, sy=40, kind="falls", rate=8, rgb=(0.75, 0.88, 1.0))])
def isle_great(d, g, m):
    """The greatest of the Drifting Isles: a hill of grass on a mass of rock hanging over the cloud, the rock tapering
    under it to a point, beds across it; on it pines and two columns still standing of something built there once, a
    lintel across them and a drum of a third lying in the grass; a stream crossing it and falling off its edge in front
    into the cloud, and the broken end of a rope bridge that once reached it hanging down its rock."""
    top = 150.0
    tx, ty = _isle(d, m, -2.0, -2.0, 3.7, 3.0, top, 124, 11, fall=(112, 10.0), ladder=(58, 64),
                    teeth=((-0.55, 0.35, 0.92, 0.7), (0.45, 0.55, 0.86, 0.6), (0.1, 0.75, 0.74, 0.55)),
                    hummocks=((-0.35, -0.45, 0.5), (0.45, -0.1, 0.4)), path=((0.42, 0.98), (0.3, 0.55), (-0.05, 0.25), (-0.25, -0.1)))
    _pine(d, tx + 44, ty - 10, 46, 13)
    # two columns of the court's marble with their lintel, fluted, lit down their left; a fallen drum
    for (dx, dy) in ((-34, -8), (8, -14)):
        x, y = tx + dx, ty + dy

        def column(L, x=x, y=y):
            shaft = Poly([(x - 5, y), (x + 5, y), (x + 4.5, y - 44), (x - 4.5, y - 44)])
            _metal(L, shaft, (5.2, 0.0), (1.8, 0.0), col=MARBLE, tone=MARBLE_SHADE, core=MARBLE_DEEP, reflect=MARBLE_SHADE,
                   lit_=MARBLE_LIT, spec=None, lw=0)
            for u in (-2.2, 0.4, 2.8):
                L.line([(x + u, y - 2), (x + u * 0.92, y - 42)], fill=mix(MARBLE_SHADE, MARBLE_DEEP, 0.4), width=0.8)
            Poly([(x - 7, y - 44), (x + 7, y - 44), (x + 7, y - 49), (x - 7, y - 49)]).draw(L, fill=MARBLE_LIT)
            Poly([(x + 2, y - 44), (x + 7, y - 44), (x + 7, y - 49), (x + 2, y - 49)]).draw(L, fill=MARBLE_SHADE)
            Poly([(x - 6.5, y + 1), (x + 6.5, y + 1), (x + 6, y - 3), (x - 6, y - 3)]).draw(L, fill=MARBLE)
        done(d, column, rim=0, deep=0, lw=1.3, line=ink(MARBLE_SHADE))

    def lintel(L):
        Poly([(tx - 44, ty - 52), (tx + 18, ty - 62), (tx + 18, ty - 54), (tx - 44, ty - 44)]).draw(L, fill=MARBLE)
        Poly([(tx - 44, ty - 52), (tx + 18, ty - 62), (tx + 18, ty - 59.5), (tx - 44, ty - 49.5)]).draw(L, fill=MARBLE_LIT)
        Poly([(tx - 44, ty - 46.5), (tx + 18, ty - 56.5), (tx + 18, ty - 54), (tx - 44, ty - 44)]).draw(L, fill=MARBLE_SHADE)
        L.line([(tx - 12, ty - 57), (tx - 9, ty - 52), (tx - 13, ty - 48)], fill=MARBLE_DEEP, width=1.0)
        moss = [(tx - 40, ty - 51), (tx - 26, ty - 54), (tx - 30, ty - 49)]
        blob(L, [Ell(px, py, 4.5, 2.2) for (px, py) in moss], GRASS, sh=(0.6, 0.8), tone=GRASS_SHADE, line=False)
    done(d, lintel, rim=0, deep=0, lw=1.3, line=ink(MARBLE_SHADE))
    fx, fy = tx - 8, ty + 6
    drum = Poly(arc_pts(fx - 9, fy, 4.0, 6.5, 90, 270, 10) + arc_pts(fx + 9, fy - 2, 4.0, 6.5, 270, 450, 10))
    _metal(d, drum, (0.0, 4.6), (0.0, 1.6), col=MARBLE, tone=MARBLE_SHADE, core=MARBLE_DEEP, reflect=MARBLE_SHADE, lit_=MARBLE_LIT,
           spec=None, line=ink(MARBLE_SHADE), lw=1.2)
    cel(d, Ell(fx - 9, fy, 4.0, 6.5), MARBLE_LIT, sh=None, lw=1.1, line_color=ink(MARBLE_SHADE))
    _pine(d, tx + 60, ty + 4, 36, 10)
    _pine(d, tx - 62, ty + 6, 40, 11)


@landmark("isle_small", size=(220, 280), anchor=(110, 260), cells=_disc_cells(-1.0, -1.0, 1.6),
          emit=[dict(x=20, y=-20, sx=16, sy=4, kind="mist", rate=2, rgb=(0.92, 0.96, 1.0)),
                dict(x=20, y=-90, sx=4, sy=50, kind="falls", rate=5, rgb=(0.75, 0.88, 1.0))])
def isle_small(d, g, m):
    """...a smaller one hanging higher, a pine on it with a kite from the meadows snagged in it, a boulder, a thread of
    water off its edge."""
    tx, ty = _isle(d, m, -1.0, -1.0, 2.0, 1.7, 182, 84, 23, fall=(60, 6.0), teeth=((-0.5, 0.4, 0.9, 0.5), (0.35, 0.6, 0.8, 0.45)),
                    hummocks=((0.2, -0.35, 0.45),))
    _pine(d, tx - 16, ty - 2, 40, 11)
    _kite(d, tx - 7, ty - 27, 1.45)
    _sphere(d, tx + 18, ty - 3, 7.5, ROCK, lit_=ROCK_LIT, shade_=ROCK_SHADE, lw=1.2, line=ink(ROCK_SHADE))


@landmark("isle_rock", size=(140, 220), anchor=(70, 202), cells=_disc_cells(-0.5, -0.5, 1.1))
def isle_rock(d, g, m):
    """...and a lump of bare rock afloat on its own, a tuft of grass on it and a roc's feather fallen there."""
    tx, ty = _isle(d, m, -0.5, -0.5, 1.15, 1.0, 150, 56, 37, fall=None, teeth=((-0.4, 0.5, 0.95, 0.35),))
    p0, p1 = (tx - 10, ty + 1), (tx + 8, ty - 5)
    cel(d, Limb([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 1.5), p1], [0.8, 3.0, 0.6]), (248, 246, 240), sh=(0.0, 1.2),
        tone=(206, 208, 226), lw=1.0, line_color=(120, 120, 150))
    d.line([p0, p1], fill=(176, 170, 190), width=0.7)
