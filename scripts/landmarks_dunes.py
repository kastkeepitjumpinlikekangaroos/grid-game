"""The Dunes' landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Sun Pyramid, a smooth pyramid of white
limestone with a capstone of gold that shines, a sphinx couched before it and obelisks of red granite along the way
to it; and the Sky Arch, a natural arch of red sandstone in the mesas, a balanced rock and hoodoos beside it. The
Dunes is desert at noon, where lights show nothing and an added glow little: both are carried by size, by
silhouette and by colour against the pale sand (the limestone's two faces, white and tan, the gold, the granite's
red, the sandstone's deep red banded with cream), and what shines in them is painted over (`blend="over"`). The
pyramid, the sphinx and the obelisks are solids of flat faces (the kit's `hull` and `solid`); the arch is drawn flat,
broadside (its front, and the same outline shifted up the screen by its depth for its top), and the spires round it
stacked of faceted lumps of the banded rock."""

import math

from generate_landmarks import (CELL_UNITS, Ell, Limb, Poly, arc_pts, bez, blob, cel, clip_to, clipped, glow_dot,  # noqa: F401
                                glow_shape, hull, ink, landmark, lit, mask_of, mix, over, pool, rect, shade, solid,
                                solid_faces, stroke, tones, HW, HH)

LIME_LIT = (252, 244, 222)      # the pyramid's casing of white limestone, its face to the light
LIME = (226, 186, 124)          # ...the face turned from it: tan in the noon light
LIME_SHADE = (196, 156, 104)
GOLD_LIT = (255, 240, 150)
GOLD = (244, 192, 62)
GOLD_SHADE = (198, 128, 38)
GLINT = (255, 252, 226)
SAND_LIT = (250, 228, 170)      # the sphinx's sandstone
SAND = (226, 178, 104)
SAND_SHADE = (176, 122, 70)
LAPIS = (46, 74, 164)           # the stripes of its headdress
LAPIS_DARK = (30, 46, 116)
GRANITE_LIT = (226, 128, 104)   # the obelisks' red granite
GRANITE = (184, 80, 70)
GRANITE_SHADE = (126, 48, 52)
KOHL = (40, 30, 40)

LIME_TONES = tones(LIME_LIT, LIME, LIME_SHADE, hi=0.55, lo=0.08)
GOLD_TONES = tones(GOLD_LIT, GOLD, GOLD_SHADE, hi=0.55, lo=0.08)
SAND_TONES = tones(SAND_LIT, SAND, SAND_SHADE, hi=0.55, lo=0.12)
# an upright face turned to the light is lit, one turned from it in shade (as `box` has them)
GRANITE_TONES = tones(GRANITE_LIT, GRANITE, GRANITE_SHADE, hi=0.3, lo=-0.2)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _box(x0, y0, x1, y1, z0, z1, top=None):
    """The corners of a box from cell point (x0, y0) to (x1, y1), `z0` to `z1` up (narrowing to `top` = (x0, y0, x1,
    y1) at z1 if given), for `hull` and `solid`."""
    tx0, ty0, tx1, ty1 = top or (x0, y0, x1, y1)
    return [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (tx0, ty0, z1), (tx1, ty0, z1), (tx1, ty1, z1), (tx0, ty1, z1)]


def _put(d, m, pts, tone, lw=1.4):
    return solid(d, m, pts, hull(pts), tone, lw=lw)


def _glint(g, x, y, r, rays=8, a=255):
    """The sun caught on gold: a burst of rays and a white heart, painted over (it is noon)."""
    for i in range(rays):
        ang = math.radians(i * 360.0 / rays + 22.5)
        ln = r * (1.0 if i % 2 == 0 else 0.55)
        w = r * 0.07
        tip = (x + ln * math.cos(ang), y + ln * math.sin(ang) * 0.9)
        side = (-math.sin(ang) * w, math.cos(ang) * w)
        over(g, Poly([(x + side[0], y + side[1]), tip, (x - side[0], y - side[1])]), GLINT + (int(a * 0.8),))
    for (rr, aa) in ((r * 0.34, 120), (r * 0.2, 230), (r * 0.1, 255)):
        over(g, Ell(x, y, rr, rr), (255, 255, 240, int(aa * a / 255)))


# -- The Sun Pyramid ------------------------------------------------------------------------------------

PYR_N = 12           # the pyramid's base, cells a side: it stands on all of them
PYR_H = 156.0        # ...and its apex this far over the middle of its base: with the base's near half (120 units
                     # down the screen) it is 276 over its near corner, in sight from beside it and from its foot
PYR_CAP = 0.2        # the capstone of gold is this much of its height


@landmark("sun_pyramid", size=(504, 336), anchor=(252, 304), cells=rect(PYR_N, PYR_N),
          glow=dict(period=4200, lo=0.35, hi=1.0, blend="over"),
          emit=[dict(x=0, y=-262, sx=14, sy=8, kind="motes", rate=2, rgb=(1.0, 0.92, 0.55))])
def sun_pyramid(d, g, m):
    """The Sun Pyramid: a smooth pyramid of white limestone, twelve cells a side, its face to the light white and the
    other tan in the noon sun; a capstone of gold that shines (on its glow, painted over); on its lit face, at its
    foot, a gateway with a dark door in it, and above it a winged sun of gold inlaid in the casing; the sand round
    its base."""
    c = -(PYR_N - 1) / 2.0         # its middle, from the anchor (its near corner's cell)
    e = PYR_N / 2.0                # half its side
    x0, x1 = c - e, c + e
    px, py = m.at(c + 2.0, c + 2.0)
    pool(d, px + 48, py + 2, 196, 84, 58)
    apex = (c, c, PYR_H)
    base = [(x0, x0, 0), (x1, x0, 0), (x1, x1, 0), (x0, x1, 0)]
    k = 1.0 - PYR_CAP
    neck = [(c + (x - c) * PYR_CAP, c + (y - c) * PYR_CAP, PYR_H * k) for (x, y, _) in base]
    faces = _put(d, m, base + neck, LIME_TONES, lw=2.0)
    lit_face = [p for (p, kk, _) in faces if kk >= 0.55]
    mid_face = [p for (p, kk, _) in faces if 0.08 <= kk < 0.55]

    def on_face(fx, fy, sgn):
        # a point on the +y face (sgn 'y') or the +x face ('x'): fx along its base from its left end (0..1), fy up
        # it (0..1)
        if sgn == "y":
            bx, by = x0 + (x1 - x0) * fx, x1
        else:
            bx, by = x1, x1 - (x1 - x0) * fx
        return m.at(bx + (c - bx) * fy, by + (c - by) * fy, PYR_H * fy)

    # the casing, smooth but for a few long streaks where the rain of a thousand years has run down it
    def streaks(layer, sgn, col, seed):
        for i in range(4):
            fx = 0.16 + 0.68 * _h(seed, i)
            f0 = 0.2 + 0.36 * _h(seed + 1, i)
            f1 = min(0.76, f0 + 0.16 + 0.14 * _h(seed + 2, i))
            layer.line([on_face(fx, f0, sgn), on_face(fx + 0.012, f1, sgn)], fill=col, width=1.0)
    for p in lit_face:
        clipped(d, p, lambda l: streaks(l, "y", mix(LIME_LIT, LIME, 0.55), 3.0))
    for p in mid_face:
        clipped(d, p, lambda l: streaks(l, "x", mix(LIME, LIME_SHADE, 0.55), 7.0))
    # the gateway at the foot of its lit face: a block of the casing standing out of the slope, a dark door in its
    # front, a cornice over it
    gx = c
    _put(d, m, _box(gx - 1.25, x1 - 1.6, gx + 1.25, x1 - 0.02, 0, 44), LIME_TONES, lw=1.4)
    _put(d, m, _box(gx - 1.45, x1 - 1.7, gx + 1.45, x1 + 0.08, 44, 52), LIME_TONES, lw=1.3)
    door = Poly([m.at(gx - 0.5, x1 - 0.02, 0), m.at(gx + 0.5, x1 - 0.02, 0), m.at(gx + 0.5, x1 - 0.02, 34), m.at(gx - 0.5, x1 - 0.02, 34)])
    door.draw(d, fill=(70, 46, 42), outline=ink(LIME), width=1.2)
    d.line([m.at(gx - 0.5, x1 - 0.02, 40), m.at(gx + 0.5, x1 - 0.02, 40)], fill=GOLD, width=2.4)
    # the winged sun over it, inlaid in the casing
    sx, sy = on_face(0.5, 0.4, "y")
    for side in (-1, 1):
        wing = Poly([(sx + side * 9, sy - 3), (sx + side * 34, sy - 9), (sx + side * 46, sy - 5), (sx + side * 32, sy + 1),
                     (sx + side * 42, sy + 3), (sx + side * 26, sy + 6), (sx + side * 9, sy + 4)])
        cel(d, wing, GOLD, sh=(0.0, -1.6), tone=GOLD_SHADE, lw=1.1)
        for t in (0.35, 0.6, 0.82):
            d.line([(sx + side * (9 + 32 * t), sy - 6 + 3 * t), (sx + side * (8 + 28 * t), sy + 4)], fill=GOLD_SHADE, width=0.8)
    cel(d, Ell(sx, sy, 11, 10), GOLD, sh=(1.6, 1.4), tone=GOLD_SHADE, lw=1.3)
    Ell(sx - 2.5, sy - 2.5, 4.2, 3.6).draw(d, fill=GOLD_LIT)
    # the capstone of gold
    cap = neck + [apex]
    _put(d, m, cap, GOLD_TONES, lw=1.5)
    ax, ay = m.at(*apex)
    # lit: the capstone's shine (rays and its heart) and the sun over the door
    if g is not None:
        for p in [pp for (pp, kk, _) in solid_faces(m, cap, hull(cap)) if kk >= 0.55]:
            glow_shape(g, p, GOLD_LIT, 170)
        _glint(g, ax - 4, ay + 12, 46)
        _glint(g, sx - 2, sy - 2, 22, rays=8, a=220)


# -- The sphinx -------------------------------------------------------------------------------------------

SPHINX_W, SPHINX_L = 3, 11     # its footing: three cells across (x), eleven along its body (y)


def _ring(S, s, prof):
    """The points round a section of the sphinx's body at `s` along it: `prof` is its outline's right half from
    its foot up, each (half-width in cells, height), mirrored to the left."""
    return [S(a, s, z) for (a, z) in prof] + [S(-a, s, z) for (a, z) in prof if a > 0.01]


@landmark("sun_sphinx", size=(384, 236), anchor=(116, 214), cells=rect(SPHINX_W, SPHINX_L),
          glow=dict(period=5200, lo=0.0, hi=1.0, blend="over"))
def sun_sphinx(d, g, m):
    """A sphinx couched before the pyramid, as long as a house and its head two people high: a lion's body of
    tawny sandstone lying along the way on a bed of limestone, its forepaws stretched out toward whoever comes, a
    king's face under a headdress striped lapis and gold, a beard of plaits; its eyes inlaid, catching the sun now
    and then."""
    cx = -(SPHINX_W - 1) / 2.0

    def S(a, s, z):
        # `a` cells across it (+ toward +x: its left flank, the one we see), `s` along it from the tips of its
        # paws back (+ toward -y), `z` up
        return (cx + a, 0.5 - s, z)

    def P(pts, tone=SAND_TONES, lw=1.4):
        return _put(d, m, pts, tone, lw=lw)

    fx, fy = m.at(*S(0.6, 6.0, 0))
    pool(d, fx + 26, fy + 8, 150, 50, 62)
    # its bed: a low plinth of dressed stone, its edge moulded
    P([S(a, s_, z) for (a, s_) in ((-1.5, 0.0), (1.5, 0.0), (1.5, 11.0), (-1.5, 11.0)) for z in (0, 9)], LIME_TONES, lw=1.3)
    # its body, the farthest part first: the haunch, the back, the chest and shoulders, each a hull of sections
    haunch = (_ring(S, 10.7, ((0.75, 9), (0.7, 26), (0.4, 34), (0.0, 36))) + _ring(S, 9.8, ((1.15, 9), (1.15, 36), (0.8, 52), (0.0, 58)))
              + _ring(S, 8.2, ((1.25, 9), (1.25, 38), (0.85, 54), (0.0, 60))) + _ring(S, 6.6, ((1.1, 9), (1.05, 34), (0.7, 48), (0.0, 52))))
    P(haunch)
    back = _ring(S, 7.0, ((1.0, 9), (0.95, 32), (0.6, 46), (0.0, 50))) + _ring(S, 4.0, ((1.05, 9), (1.0, 34), (0.62, 50), (0.0, 54)))
    P(back)
    chest = (_ring(S, 4.6, ((1.1, 9), (1.1, 36), (0.75, 54), (0.0, 60))) + _ring(S, 3.2, ((1.2, 9), (1.2, 40), (0.85, 60), (0.0, 66)))
             + _ring(S, 2.2, ((1.0, 9), (1.0, 30), (0.7, 50), (0.0, 56))))
    P(chest)
    # its near hind leg folded under it, the paw forward along its flank
    P([S(a, s_, z) for (a, s_, z) in ((0.9, 7.0, 9), (1.45, 7.2, 9), (1.45, 10.0, 9), (0.9, 10.2, 9), (1.0, 7.4, 30), (1.38, 7.8, 34),
                                     (1.38, 9.6, 36), (1.0, 9.8, 38), (1.2, 8.6, 42))])
    P([S(a, s_, z) for (a, s_) in ((1.0, 5.6), (1.48, 5.6), (1.48, 7.6), (1.0, 7.6)) for z in (9, 18)] + [S(1.24, 5.5, 13)])
    # the forepaws, stretched out along the bed toward the way: the far one, then the near
    dark = tones(SAND, SAND_SHADE, shade(SAND_SHADE, 0.6), hi=0.55, lo=0.12)
    for (a0, a1, tone) in ((-1.15, -0.3, dark), (0.3, 1.15, SAND_TONES)):
        P([S(a, s_, z) for (a, s_) in ((a0, 0.35), (a1, 0.35), (a1, 3.4), (a0, 3.4)) for z in (9, 24)]
          + [S((a0 + a1) / 2, 0.15, 16), S(a0 + 0.1, 0.2, 20), S(a1 - 0.1, 0.2, 20)], tone)
        k = mix(ink(SAND), SAND, 0.4)
        for t in (0.3, 0.55, 0.8):
            ax_, ay_ = m.at(*S(a0 + (a1 - a0) * t, 0.25, 10))
            d.line([(ax_, ay_ - 1), (ax_, ay_ - 11)], fill=k, width=0.9)
    # the tail, curled along the haunch
    tail = [m.at(*S(1.2, 10.6, 12)), m.at(*S(1.38, 9.4, 13)), m.at(*S(1.42, 8.0, 11)), m.at(*S(1.36, 7.0, 16))]
    d.line(tail, fill=ink(SAND), width=3.6)
    d.line(tail, fill=SAND_LIT, width=2.0)
    # the headdress (the nemes): its lappets wide over the shoulders, narrowing to its crown; striped
    hs0, hs1 = 1.5, 3.5            # its front and back along the body
    nemes = [S(a, s_, z) for (a, s_, z) in ((-1.0, hs0, 46), (1.0, hs0, 46), (-1.0, hs1, 50), (1.0, hs1, 50),
                                            (-1.0, hs0, 84), (1.0, hs0, 84), (-1.0, hs1, 86), (1.0, hs1, 86),
                                            (-0.62, hs0 + 0.15, 110), (0.62, hs0 + 0.15, 110), (-0.62, hs1 - 0.25, 108), (0.62, hs1 - 0.25, 108),
                                            (0.0, hs0 + 0.35, 118), (0.0, hs1 - 0.4, 114))]
    stripe = tones(lit(LAPIS, 0.4), LAPIS, LAPIS_DARK, hi=0.55, lo=0.12)
    faces = P(nemes, stripe, lw=1.5)
    for (p, kk, _) in faces:
        if kk >= 0.55:
            continue

        def bands(l, front=(kk >= 0.12)):
            # gold bands round it between the lapis, level all the way round: across its front (along x) and
            # along its side (along y)
            for i in range(1, 13):
                z = 46 + i * 5.6
                if front:
                    a_, b_ = m.at(*S(-1.6, hs0, z)), m.at(*S(1.6, hs0, z))
                else:
                    a_, b_ = m.at(*S(1.0, hs0 - 0.6, z)), m.at(*S(1.0, hs1 + 0.6, z))
                l.line([a_, b_], fill=GOLD if i % 2 else GOLD_SHADE, width=2.6)
        clipped(d, p, bands)
    # the face: a block on the headdress's front, its brow under a band of gold, the cobra on it
    face = [S(a, s_, z) for (a, s_, z) in ((-0.5, 1.15, 58), (0.5, 1.15, 58), (-0.5, 1.6, 58), (0.5, 1.6, 58),
                                           (-0.5, 1.17, 101), (0.5, 1.17, 101), (-0.48, 1.6, 103), (0.48, 1.6, 103),
                                           (-0.34, 1.22, 54), (0.34, 1.22, 54))]
    P(face, SAND_TONES, lw=1.3)
    bx0, by0 = m.at(*S(-0.5, 1.16, 100))
    bx1, by1 = m.at(*S(0.5, 1.16, 100))
    d.line([(bx0, by0), (bx1, by1)], fill=GOLD, width=3.0)
    ux, uy = m.at(*S(0.0, 1.15, 101))
    cel(d, Poly([(ux - 2.5, uy + 1), (ux - 1.5, uy - 8), (ux + 1.2, uy - 10), (ux + 2.6, uy - 7), (ux + 2.5, uy + 1)]), GOLD, sh=(1.0, 0.0),
        tone=GOLD_SHADE, lw=0.9)
    # its features, painted: brows, eyes lined in kohl, the nose's shadow, the mouth
    eyes = []
    for side in (-1, 1):
        ex, ey = m.at(*S(side * 0.24, 1.15, 88))
        d.line([(ex - 5.5, ey - 4.5), (ex + 5.5, ey - 5.5)], fill=KOHL, width=1.6)
        Poly([(ex - 6, ey), (ex - 1, ey - 2.6), (ex + 5, ey - 1.6), (ex + 7.5, ey + 0.4), (ex + 1, ey + 2.2)]).draw(d, fill=(250, 246, 230), outline=KOHL, width=1.2)
        Ell(ex + 0.6, ey - 0.2, 1.9, 2.0).draw(d, fill=LAPIS_DARK)
        eyes.append((ex + 0.6, ey - 0.2))
    nx, ny = m.at(*S(0.04, 1.15, 79))
    Poly([(nx - 1.0, ny - 9), (nx + 2.6, ny + 1), (nx - 2.2, ny + 1.6)]).draw(d, fill=SAND_SHADE)
    mx_, my_ = m.at(*S(0.02, 1.15, 70))
    d.line([(mx_ - 5, my_), (mx_, my_ + 1.2), (mx_ + 5, my_ - 0.4)], fill=(150, 66, 50), width=1.6)
    # the beard: plaits under the chin
    by_ = m.at(*S(0.0, 1.27, 57))
    beard = Poly([(by_[0] - 3.4, by_[1] - 2), (by_[0] + 3.4, by_[1] - 2), (by_[0] + 2.8, by_[1] + 16), (by_[0] - 2.4, by_[1] + 17)])
    cel(d, beard, SAND, sh=(1.2, 0.0), tone=SAND_SHADE, lw=1.0)
    k = mix(ink(SAND), SAND, 0.4)
    for t in range(1, 5):
        d.line([(by_[0] - 3.2, by_[1] - 2 + t * 3.8), (by_[0] + 3.0, by_[1] - 2 + t * 3.8)], fill=k, width=0.8)
    # cracks in the old stone
    for (a, s_, z, dx) in ((1.05, 5.4, 40, 1), (1.18, 8.6, 34, -1), (1.1, 3.8, 44, 1)):
        x_, y_ = m.at(*S(a, s_, z))
        d.line([(x_, y_), (x_ + 3 * dx, y_ + 6), (x_ + dx, y_ + 11), (x_ + 4 * dx, y_ + 17)], fill=k, width=0.9)
    if g is not None:
        for (x_, y_) in eyes:
            _glint(g, x_, y_, 9, rays=4, a=230)


# -- The obelisks ---------------------------------------------------------------------------------------

def _obelisk(d, g, m, top, broken=False, seed=0.0):
    """An obelisk of red granite on a pedestal of limestone, a cell square: its shaft tapering to a pyramidion of
    gold (snapped off short, if `broken`), the gods' signs cut down its faces."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 3, 26, 11, 64)
    _put(d, m, _box(-0.48, -0.48, 0.48, 0.48, 0, 9), LIME_TONES, lw=1.2)
    _put(d, m, _box(-0.4, -0.4, 0.4, 0.4, 9, 14, top=(-0.36, -0.36, 0.36, 0.36)), LIME_TONES, lw=1.1)
    b, t = 0.34, 0.22
    zt = top if not broken else top * 0.56
    tt = b - (b - t) * zt / top
    shaft = _box(-b, -b, b, b, 14, zt, top=(-tt, -tt, tt, tt))
    if broken:
        # a ragged break: the top's corners at heights of their own
        shaft = shaft[:4] + [(-tt, -tt, zt + 2), (tt, -tt, zt - 1), (tt, tt, zt + 1), (-tt, tt, zt - 3)]
    faces = _put(d, m, shaft, GRANITE_TONES, lw=1.4)
    # the signs down its two faces: little marks in a column, cut dark
    k = mix(ink(GRANITE), GRANITE, 0.25)
    for (p, kk, _) in faces:
        if kk < -0.2 or kk > 0.55:
            continue

        def signs(l, lit_face=(kk >= 0.3)):
            for i in range(9):
                z = 24 + i * 11.5
                if z > zt - 8:
                    break
                w = b - (b - t) * z / top
                if lit_face:
                    p0 = m.at(0.0, w, z)
                    axis = (HW * 0.5, -HH * 0.5)
                else:
                    p0 = m.at(w, 0.0, z)
                    axis = (HW * 0.5, HH * 0.5)
                kind = int(_h(seed + i, 3.0 if lit_face else 5.0) * 4)
                cx_, cy_ = p0
                ux, uy = axis[0] * w * 1.1, axis[1] * w * 1.1
                if kind == 0:
                    Ell(cx_, cy_, 2.4, 2.4).draw(l, fill=None, outline=k, width=0.9)
                elif kind == 1:
                    l.line([(cx_ - ux, cy_ - uy - 2), (cx_ + ux, cy_ + uy - 2)], fill=k, width=0.9)
                    l.line([(cx_, cy_ - 4), (cx_, cy_ + 3)], fill=k, width=0.9)
                elif kind == 2:
                    l.line([(cx_ - ux, cy_ - uy + 3), (cx_, cy_ - 4), (cx_ + ux, cy_ + uy + 3)], fill=k, width=0.9)
                else:
                    l.line([(cx_ - ux * 0.8, cy_ - uy * 0.8), (cx_ + ux * 0.8, cy_ + uy * 0.8)], fill=k, width=1.6)
        clipped(d, p, signs)
    if broken:
        return
    # its pyramidion, sheathed in gold
    cap = [(-tt, -tt, zt), (tt, -tt, zt), (tt, tt, zt), (-tt, tt, zt), (0, 0, zt + 18)]
    _put(d, m, cap, GOLD_TONES, lw=1.2)
    if g is not None:
        ax, ay = m.at(0, 0, zt + 18)
        _glint(g, ax - 1, ay + 8, 15, rays=4, a=235)


@landmark("sun_obelisk", size=(72, 196), anchor=(36, 176), cells=rect(1, 1),
          glow=dict(period=3300, lo=0.0, hi=1.0, blend="over"))
def sun_obelisk(d, g, m):
    """One of the obelisks along the way to the Sun Pyramid: red granite three people high on a pedestal of
    limestone, its tip sheathed in gold that catches the sun."""
    _obelisk(d, g, m, 150, seed=1.0)


@landmark("sun_obelisk_broken", size=(72, 128), anchor=(36, 108), cells=rect(1, 1))
def sun_obelisk_broken(d, g, m):
    """...and one snapped off above its middle, its top long gone under the sand."""
    _obelisk(d, g, m, 150, broken=True, seed=4.0)


# -- The Sky Arch -----------------------------------------------------------------------------------------

ROCK_LIT = (236, 128, 84)       # the arch's red sandstone, lit
ROCK = (204, 88, 60)
ROCK_SHADE = (150, 58, 52)
ROCK_DEEP = (112, 40, 46)       # its strata's darker beds, desert varnish
CAP_LIT = (252, 232, 196)       # the pale caprock over it, a road along the sky
CAP = (236, 200, 156)
CAP_SHADE = (204, 158, 118)


def _uv(u, v):
    """Cell (x, y) from (u, v): `u` = x - y across the screen (two to a cell's width), `v` = x + y down it."""
    return ((u + v) // 2, (v - u) // 2)


def _band_cells(u0, u1, v0, v1):
    return [_uv(u, v) for v in range(v0, v1 + 1) for u in range(u0, u1 + 1) if (u + v) % 2 == 0]


ARCH_FEET = _band_cells(-10, -6, -1, 1) + _band_cells(6, 10, -1, 1)
ARCH_WAY = _band_cells(-5, 5, -1, 1)
ARCH_DEPTH = 1.35      # half the arch's thickness, in units of v (a true cell is 1.41 of them)

# its outline in the plane across the screen through its anchor: (u, z), `u` as `_uv` has it and `z` units up. The
# outer from its left foot up, over the span and down to its right foot; the opening from its right foot back
ARCH_OUTER = ((-10.8, 0), (-10.3, 14), (-9.6, 26), (-9.7, 34), (-9.0, 46), (-8.6, 70), (-8.9, 92), (-8.6, 100), (-9.3, 112), (-9.7, 132),
              (-10.3, 150), (-10.1, 158), (-10.8, 170), (-10.7, 186), (-10.0, 200), (-8.8, 210), (-8.4, 216), (-5.4, 223), (-2.8, 228),
              (-1.6, 226), (0.2, 229), (3.2, 228), (5.2, 225), (7.6, 220), (8.2, 214), (9.8, 206), (10.6, 192), (10.9, 178), (10.4, 164),
              (10.6, 152), (9.8, 128), (9.1, 108), (9.4, 98), (9.0, 86), (8.8, 66), (9.3, 50), (9.2, 42), (9.9, 30), (10.1, 16), (10.8, 0))
ARCH_INNER = tuple((round(5.5 * math.cos(math.radians(a)) + 0.25 * math.sin(math.radians(a * 3)), 2),
                    round(182 * math.sin(math.radians(a)) ** 0.8, 1)) for a in range(0, 181, 12))
ARCH_CAP = 204          # the caprock, from here up


def _ring_line(layer, col, lw):
    """Ink the edge of what is drawn on `layer` (its alpha), as `blob` does: one outline round a mass."""
    from PIL import Image, ImageChops, ImageFilter
    a = layer._img.getchannel("A")
    k = max(1, int(round(lw * layer._s)))
    ring = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(2 * k + 1)))
    layer._img.paste(Image.new("RGBA", layer._img.size, tuple(col) + (255,)), (0, 0), ring)


@landmark("sky_arch", size=(500, 276), anchor=(250, 252), cells=ARCH_FEET, under=ARCH_WAY,
          emit=[dict(x=0, y=-232, sx=120, sy=6, kind="mist", rate=2, rgb=(0.98, 0.86, 0.66))])
def sky_arch(d, g, m):
    """The Sky Arch: a natural arch of red sandstone five people high, wind-carved, standing across the way: two
    legs pinched at their waists where the sand-wind has worn them, banded with the beds of the rock, streaked dark
    where the rain runs down them; and over them its span, a long beam of pale caprock along the sky, flat on top
    like a road. Dust blows off its top. A way five wide runs under it."""
    ox, oy = m.at(0, 0)

    def P(u, z, v=0.0):
        return (ox + u * HW, oy + v * HH - z)

    # its shadow on the ground under its legs and the way, thrown to the right
    # (pools that overlap add up: past an alpha of 100 the picture's contour rings them, so these are kept faint)
    for u in (-8.2, 8.2):
        x_, y_ = P(u, 0)
        pool(d, x_ + 14, y_ + 4, 70, 22, 58)
    pool(d, ox + 30, oy + 6, 150, 26, 30)
    front = d.sub()
    back = d.sub()
    outer = [P(u, z, ARCH_DEPTH) for (u, z) in ARCH_OUTER]
    inner = [P(u, z, ARCH_DEPTH) for (u, z) in ARCH_INNER]
    # the back of it, seen over its front's top: its top, the caprock lit
    Poly([P(u, z, -ARCH_DEPTH) for (u, z) in ARCH_OUTER]).draw(back, fill=CAP_LIT)
    Poly([P(u, z, -ARCH_DEPTH) for (u, z) in ARCH_INNER]).draw(back, fill=(0, 0, 0, 0))
    _ring_line(back, ink(CAP_SHADE), 1.5)
    Poly([(ox - 300, oy - 150), (ox + 300, oy - 150), (ox + 300, oy + 60), (ox - 300, oy + 60)]).draw(back, fill=(0, 0, 0, 0))
    d.merge(back)
    # its front: the rock, the opening cut out of it
    Poly(outer).draw(front, fill=ROCK)
    Poly(inner).draw(front, fill=(0, 0, 0, 0))
    face = front.sub()
    Poly(outer).draw(face, fill=(255, 255, 255))
    Poly(inner).draw(face, fill=(0, 0, 0, 0))

    def on_face(fn):
        layer = front.sub()
        fn(layer)
        front.merge(layer, clip=face)

    # the beds of the rock: bands across it, wavering, darker and lighter by turns
    def beds(l):
        for i, z in enumerate(range(6, ARCH_CAP - 4, 14)):
            col = ROCK_SHADE if i % 3 == 0 else (ROCK_LIT if i % 3 == 1 else None)
            if col is None:
                continue
            pts = [P(u, z + 3.0 * math.sin(u * 0.7 + i), ARCH_DEPTH) for u in [t * 0.5 - 12 for t in range(49)]]
            l.line(pts, fill=col, width=3.2 if col == ROCK_SHADE else 2.2)
    on_face(beds)
    # the caprock: the span's upper part pale, its edge a ledge of it
    def cap(l):
        pts = [P(u, ARCH_CAP + 4 * math.cos(u * 0.32) - 0.12 * u * u, ARCH_DEPTH) for u in [t * 0.5 - 12 for t in range(49)]]
        Poly(pts + [P(12, 260, ARCH_DEPTH), P(-12, 260, ARCH_DEPTH)]).draw(l, fill=CAP)
        l.line(pts, fill=CAP_SHADE, width=3.0)
        l.line([P(u, ARCH_CAP + 13 + 2.5 * math.sin(u * 0.9) - 0.1 * u * u, ARCH_DEPTH) for u in [t * 0.5 - 12 for t in range(49)]],
               fill=CAP_SHADE, width=1.2)
    on_face(cap)
    # shade: the right side of each leg turned from the light, the underside of the span, the inner face of the
    # left leg in the opening's shadow
    def shades(l):
        for side in (-1, 1):
            a = [P(side * 9.0 + 2.2, z) for z in (0, 40, 80, 120, 160)]
            edge = [P(u + 1.6, z, ARCH_DEPTH) for (u, z) in (ARCH_OUTER if side > 0 else ARCH_INNER[::-1])
                    if (u > 0) == (side > 0) and z < 175]
            if side > 0:
                Poly([P(u - 2.0, z, ARCH_DEPTH) for (u, z) in ARCH_OUTER if u > 0 and z < 200]
                     + [P(u, z, ARCH_DEPTH) for (u, z) in ARCH_OUTER if u > 0 and z < 200][::-1]).draw(l, fill=ROCK_SHADE + (255,))
            else:
                Poly([P(u, z, ARCH_DEPTH) for (u, z) in ARCH_INNER if u < 0 and z < 160]
                     + [P(u - 1.6, z, ARCH_DEPTH) for (u, z) in ARCH_INNER if u < 0 and z < 160][::-1]).draw(l, fill=ROCK_SHADE + (255,))
        # the span's underside: a band along the opening's top, in shade
        under = [P(u, z, ARCH_DEPTH) for (u, z) in ARCH_INNER if z > 120]
        Poly(under + [(x_, y_ - 12) for (x_, y_) in under[::-1]]).draw(l, fill=ROCK_DEEP + (255,))
    on_face(shades)
    # desert varnish: dark streaks run down the legs from the span
    def varnish(l):
        for (u, z0, ln) in ((-9.8, 182, 60), (-8.4, 176, 86), (-6.4, 170, 40), (6.2, 168, 52), (7.6, 176, 96), (9.4, 180, 44), (-1.5, 196, 22),
                            (2.6, 192, 18)):
            a, b = P(u, z0, ARCH_DEPTH), P(u + 0.2, z0 - ln, ARCH_DEPTH)
            l.line([a, ((a[0] + b[0]) / 2 + 1.5, (a[1] + b[1]) / 2), b], fill=ROCK_DEEP + (200,), width=2.0)
    on_face(varnish)
    # the light down the left side of each leg, where it rounds toward the sun
    def rims(l):
        for edge in ([(u, z) for (u, z) in ARCH_OUTER if u < 0 and z < 205], [(u, z) for (u, z) in ARCH_INNER if u > 0 and z < 160]):
            band = [P(u, z, ARCH_DEPTH) for (u, z) in edge] + [P(u + 0.9, z, ARCH_DEPTH) for (u, z) in edge][::-1]
            Poly(band).draw(l, fill=ROCK_LIT + (255,))
    on_face(rims)
    # grooves the wind has cut along the softer beds
    def grooves(l):
        for (z, u0, u1) in ((34, -10.5, -4.6), (34, 4.7, 10.5), (96, -10.5, -4.8), (96, 4.8, 10.5), (150, -11, -3.8), (150, 3.8, 11)):
            pts = [P(u, z + 1.5 * math.sin(u * 2.1), ARCH_DEPTH) for u in [u0 + (u1 - u0) * t / 12.0 for t in range(13)]]
            l.line(pts, fill=ROCK_DEEP + (255,), width=3.6)
            l.line([(x_, y_ - 2.4) for (x_, y_) in pts], fill=ROCK_LIT + (255,), width=1.2)
    on_face(grooves)
    _ring_line(front, ink(ROCK_SHADE), 1.6)
    d.merge(front)
    # boulders fallen at its feet
    for (u, v, r) in ((-9.8, 0.8, 12), (-6.4, 1.0, 8), (-8.2, 1.2, 6), (6.8, 0.9, 10), (9.6, 0.6, 8), (8.2, 1.3, 6)):
        x_, y_ = P(u, 0, v)
        cel(d, Poly(arc_pts(x_, y_, r * 1.3, r * 0.5, 0, 180, 8) + arc_pts(x_, y_ - r * 0.3, r * 1.15, r * 0.95, 180, 360, 10)),
            ROCK, sh=(r * 0.4, r * 0.2), tone=ROCK_SHADE, lw=1.2)


ROCK_TONES = tones(ROCK_LIT, ROCK, ROCK_SHADE, hi=0.5, lo=-0.22)
BED_TONES = tones(ROCK, ROCK_SHADE, ROCK_DEEP, hi=0.5, lo=-0.22)       # a darker bed of it
CAP_TONES = tones(CAP_LIT, CAP, CAP_SHADE, hi=0.5, lo=-0.22)


def _lump(x, y, z0, z1, r0, r1, seed, n=7, lean=(0.0, 0.0)):
    """The corners of a lump of rock standing from `z0` to `z1` about cell point (x, y): a ring of `n` at its foot
    `r0` cells out and one at its top `r1` out (leaning `lean` cells), each a little in or out, for `hull`."""
    out = []
    for (z, r, (lx, ly), salt) in ((z0, r0, (0.0, 0.0), 0.0), (z1, r1, lean, 5.0)):
        for i in range(n):
            a = math.radians(i * 360.0 / n + 40 * _h(seed + salt, i))
            k = 0.8 + 0.35 * _h(i + salt, seed)
            out.append((x + lx + r * k * math.cos(a), y + ly + r * k * math.sin(a), z + (z1 - z0) * 0.08 * (_h(seed, i + salt) - 0.5)))
    return out


def _stack(d, m, x, y, beds, seed, lw=1.4):
    """A spire of the red rock standing on cell point (x, y), stacked of `beds` ((z0, z1, r0, r1, tones) from its foot
    up, each a lump of its own, the harder beds swelling and the softer pinched), leaning as it goes."""
    lx = ly = 0.0
    for i, (z0, z1, r0, r1, tone) in enumerate(beds):
        dx, dy = 0.05 * (_h(seed, i) - 0.5), 0.05 * (_h(i, seed) - 0.5)
        pts = _lump(x + lx, y + ly, z0, z1, r0, r1, seed + i * 1.7, lean=(dx, dy))
        lx, ly = lx + dx, ly + dy
        solid(d, m, pts, hull(pts), tone, lw=lw)
    return lx, ly


@landmark("balanced_rock", size=(160, 210), anchor=(88, 186), cells=rect(2, 2))
def balanced_rock(d, g, m):
    """A boulder of pale caprock the size of a house balanced on a neck of red rock the wind has all but worn
    through, beside the arch: three people high, its boulder overhanging its foot on every side."""
    x, y = m.at(-0.5, -0.5)
    pool(d, x + 12, y + 3, 48, 17, 74)
    lx, ly = _stack(d, m, -0.5, -0.5, ((0, 20, 1.0, 0.86, ROCK_TONES), (18, 36, 0.8, 0.62, BED_TONES), (34, 62, 0.64, 0.4, ROCK_TONES),
                                         (60, 84, 0.42, 0.28, BED_TONES), (82, 98, 0.3, 0.42, ROCK_TONES)), 3.0)
    # the boulder: a great faceted mass of the pale rock, flattened, leaning out over its neck
    bx, by = -0.5 + lx + 0.15, -0.5 + ly - 0.1
    pts = []
    for (z, r, n, salt) in ((96, 0.7, 6, 1.0), (106, 1.55, 9, 2.0), (126, 1.75, 9, 3.0), (146, 1.45, 8, 4.0), (156, 0.8, 6, 5.0)):
        for i in range(n):
            a_ = math.radians(i * 360.0 / n + 30 * _h(salt, i))
            k = 0.86 + 0.24 * _h(i, salt)
            pts.append((bx + r * k * math.cos(a_) * 1.1, by + r * k * math.sin(a_) * 0.9, z + 6 * (_h(salt + 3, i) - 0.5)))
    faces = solid(d, m, pts, hull(pts), CAP_TONES, lw=1.6)
    k = mix(ink(CAP), CAP, 0.35)
    for (p, kk, _) in faces:
        if kk < 0.5:
            clipped(d, p, lambda l: [l.line([m.at(bx - 3, by + 2, z), m.at(bx + 3, by - 2, z + 3)], fill=k, width=1.1) for z in (118, 132)])


@landmark("hoodoo", size=(96, 180), anchor=(48, 162), cells=rect(1, 1))
def hoodoo(d, g, m):
    """A hoodoo: a spire of the red rock banded with its beds, swelling and pinching as it rises, a cap of pale
    rock on its top that has kept the rain off it, three people high."""
    x, y = m.at(0, 0)
    pool(d, x + 9, y + 2, 28, 10, 70)
    lx, ly = _stack(d, m, 0, 0, ((0, 18, 0.62, 0.55, ROCK_TONES), (16, 30, 0.5, 0.38, BED_TONES), (28, 50, 0.46, 0.5, ROCK_TONES),
                                  (48, 62, 0.42, 0.3, BED_TONES), (60, 84, 0.36, 0.42, ROCK_TONES), (82, 96, 0.36, 0.26, BED_TONES),
                                  (94, 112, 0.28, 0.32, ROCK_TONES)), 7.0)
    pts = _lump(lx, ly, 110, 126, 0.52, 0.46, 9.0, n=8)
    solid(d, m, pts, hull(pts), CAP_TONES, lw=1.4)


@landmark("hoodoo_twin", size=(130, 156), anchor=(70, 138), cells=rect(2, 1))
def hoodoo_twin(d, g, m):
    """...and two grown together at their feet, a tall one and a short."""
    x, y = m.at(-0.5, 0)
    pool(d, x + 10, y + 2, 40, 12, 70)
    lx, ly = _stack(d, m, -1.0, 0.0, ((0, 16, 0.55, 0.5, ROCK_TONES), (14, 28, 0.44, 0.34, BED_TONES), (26, 46, 0.4, 0.44, ROCK_TONES),
                                       (44, 58, 0.38, 0.28, BED_TONES), (56, 78, 0.32, 0.36, ROCK_TONES)), 11.0)
    pts = _lump(-1.0 + lx, ly, 76, 90, 0.46, 0.4, 12.0, n=8)
    solid(d, m, pts, hull(pts), CAP_TONES, lw=1.4)
    lx, ly = _stack(d, m, 0.05, 0.1, ((0, 14, 0.5, 0.44, ROCK_TONES), (12, 24, 0.4, 0.3, BED_TONES), (22, 40, 0.34, 0.38, ROCK_TONES),
                                       (38, 50, 0.32, 0.26, BED_TONES)), 13.0)
    pts = _lump(0.05 + lx, 0.1 + ly, 48, 60, 0.4, 0.36, 14.0, n=8)
    solid(d, m, pts, hull(pts), CAP_TONES, lw=1.4)
