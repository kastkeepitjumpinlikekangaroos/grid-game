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

from PIL import ImageFilter

from generate_landmarks import (CELL_UNITS, Ell, Limb, Poly, arc_pts, band, bez, blob, cel, clip_to, clipped, done,  # noqa: F401
                                finish, glow_dot, glow_shape, hull, ink, landmark, lit, mask_of, mix, over, pool, rect, shade,
                                solid, solid_faces, stroke, tones, HW, HH)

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
DRIFT = (240, 204, 132)          # sand heaped against the stone, a little paler than the dunes
DRIFT_LIT = (252, 228, 170)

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
    its base. Redrawn in the sprite quality pass (2026-12-11) for what reads from a screen away: its casing worn off
    low on its lit face to the stepped core, the fallen blocks lying in the sand drifted against it; a robbers' hole
    broken into its shaded face high up, a rope hung from it and the rubble they threw down; its ridge catching the
    light, its foot in the sand's warm bounce."""
    c = -(PYR_N - 1) / 2.0         # its middle, from the anchor (its near corner's cell)
    e = PYR_N / 2.0                # half its side
    x0, x1 = c - e, c + e
    px, py = m.at(c + 2.0, c + 2.0)
    pool(d, px + 48, py + 2, 196, 84, 58)
    apex = (c, c, PYR_H)
    base = [(x0, x0, 0), (x1, x0, 0), (x1, x1, 0), (x0, x1, 0)]
    k = 1.0 - PYR_CAP
    neck = [(c + (x - c) * PYR_CAP, c + (y - c) * PYR_CAP, PYR_H * k) for (x, y, _) in base]

    def on_face(fx, fy, sgn):
        # a point on the +y face (sgn 'y', the lit one) or the +x face ('x'): fx along its base from its left end
        # (0..1), fy up it (0..1)
        if sgn == "y":
            bx, by = x0 + (x1 - x0) * fx, x1
        else:
            bx, by = x1, x1 - (x1 - x0) * fx
        return m.at(bx + (c - bx) * fy, by + (c - by) * fy, PYR_H * fy)

    def region(sgn, pts):
        return Poly([on_face(fx, fy, sgn) for (fx, fy) in pts])

    lit_face, mid_face = [], []

    # where its casing has fallen away low on its lit face: the core's steps, and the edge of the casing round them
    PATCH = [(0.05, 0.0), (0.33, 0.0), (0.34, 0.05), (0.3, 0.09), (0.32, 0.15), (0.26, 0.19), (0.27, 0.26), (0.21, 0.3),
             (0.17, 0.36), (0.13, 0.33), (0.09, 0.38), (0.08, 0.28), (0.04, 0.24), (0.05, 0.12), (0.02, 0.06)]
    patch = region("y", PATCH)
    CORE = (232, 200, 146)
    CORE_LIT = (252, 236, 196)
    CORE_SHADE = (190, 146, 100)
    HOLE = [(0.54, 0.44), (0.6, 0.42), (0.665, 0.435), (0.685, 0.5), (0.64, 0.545), (0.58, 0.55), (0.545, 0.5)]
    LIP = [(0.52, 0.425), (0.6, 0.4), (0.69, 0.42), (0.71, 0.51), (0.65, 0.57), (0.57, 0.575), (0.525, 0.51)]

    def casing(L):
        faces = solid(L, m, base + neck, hull(base + neck), LIME_TONES, lw=2.0, line=ink(LIME))
        lit_face.extend(p for (p, kk, _) in faces if kk >= 0.55)
        mid_face.extend(p for (p, kk, _) in faces if 0.08 <= kk < 0.55)
        lm, mm = mask_of(L, lit_face), mask_of(L, mid_face)
        # the courses of its casing, faint: what gives it its size
        def courses_(Q, sgn, col):
            for i in range(1, 26):
                fy = i / 26.0 * k
                Q.line([on_face(-0.05, fy, sgn), on_face(1.05, fy, sgn)], fill=col, width=0.7 if i % 4 else 1.1)
        clip_to(L, lm, lambda Q: courses_(Q, "y", mix(LIME_LIT, LIME, 0.2)))
        clip_to(L, mm, lambda Q: courses_(Q, "x", mix(LIME, LIME_SHADE, 0.35)))
        # the ridge between its faces catches the sun: a bevel down the lit face's right edge, another down its left
        band(L, lm, (0.9, -0.45), 3.4, (255, 255, 246, 255))
        band(L, lm, (-0.9, -0.45), 2.2, (255, 255, 250, 255))
        # what faces us darkens to its foot, and the sand throws its warm light back up the shaded face
        band(L, lm, (0.0, 1.0), 7.0, mix(LIME_LIT, LIME, 0.35) + (255,))
        band(L, mm, (0.0, 1.0), 30.0, shade(LIME, 0.3) + (255,))
        band(L, mm, (0.0, 1.0), 12.0, (240, 180, 110, 255))
        band(L, mm, (0.9, -0.45), 3.0, shade(LIME, 0.7) + (255,))

        # the core showing through: its steps, each a lit tread over a riser in shadow
        def core(Q):
            patch.draw(Q, fill=CORE)
            for i in range(12):
                fy = 0.012 + i * 0.033
                a_, b_ = on_face(0.0, fy, "y"), on_face(0.4, fy, "y")
                Q.line([a_, b_], fill=CORE_SHADE, width=4.4)
                Q.line([(a_[0], a_[1] - 2.7), (b_[0], b_[1] - 2.7)], fill=CORE_LIT, width=1.8)
                for j in range(5):
                    fx = 0.03 + 0.07 * j + (0.035 if i % 2 else 0.0)
                    p0, p1 = on_face(fx, fy + 0.003, "y"), on_face(fx, fy + 0.029, "y")
                    Q.line([p0, p1], fill=CORE_SHADE, width=1.1)
        clipped(L, patch, core)
        # the casing's broken edge over the core: a shadow thrown down inside it, its thickness lit along the top
        pm = mask_of(L, [patch])
        band(L, pm, (-0.2, -1.0), 5.0, CORE_SHADE + (255,))
        patch.draw(L, fill=None, outline=ink(LIME), width=1.6)
        L.line([on_face(fx + 0.004, fy + 0.012, "y") for (fx, fy) in PATCH[2:-2]], fill=(255, 255, 250), width=1.4)

        # the robbers' hole broken into its shaded face high up, and the rubble they threw down the slope under it
        region("x", LIP).draw(L, fill=LIME_SHADE)
        region("x", LIP).draw(L, fill=None, outline=shade(LIME_SHADE, 0.4), width=1.0)
        cel(L, region("x", HOLE), (58, 34, 40), sh=(-3.0, -2.0), tone=(110, 66, 60), lw=1.6)
        for i in range(20):
            fy = 0.4 * _h(i, 7.1) ** 1.3
            fx = 0.61 + (0.2 * _h(i, 3.3) - 0.1) * (0.6 + fy * 1.4)
            x_, y_ = on_face(fx, fy, "x")
            r = 2.2 + 3.0 * _h(i, 5.5)
            cel(L, Poly([(x_ - r, y_), (x_ - r * 0.4, y_ - r * 0.9), (x_ + r, y_ - r * 0.5), (x_ + r * 0.8, y_ + r * 0.4)]),
                LIME_LIT if i % 3 else CORE, sh=(r * 0.5, r * 0.3), tone=LIME_SHADE, lw=0.9)
    done(d, casing, rim=0, deep=0, lw=2.0, line=ink(LIME))

    # the rope the robbers climbed by, from its stake over the hole down the slope to the sand
    sx_, sy_ = on_face(0.62, 0.585, "x")
    stroke(d, [(sx_ - 1, sy_ + 2), (sx_ + 1.4, sy_ - 11)], 3.4, ink((150, 104, 62)))
    stroke(d, [(sx_ - 0.5, sy_ + 1), (sx_ + 1.2, sy_ - 10)], 1.6, (196, 150, 96))
    rope = [(sx_, sy_ - 5)]
    for i in range(1, 15):
        t = i / 14.0
        x_, y_ = on_face(0.62 + 0.05 * t, 0.585 * (1 - t), "x")
        rope.append((x_ + 7 * math.sin(t * math.pi), y_))
    d.line(rope, fill=ink((196, 156, 96)), width=3.2)
    d.line(rope, fill=(236, 204, 140), width=1.6)

    # sand drifted against its foot, over the core and along the shaded face: a wavy crest lit, a lee in shade
    def mound(L, sgn, fx0, fx1, h, seed, toe=(2.0, 3.0)):
        crest = []
        for i in range(17):
            t = i / 16.0
            fx = fx0 + (fx1 - fx0) * t
            hgt = h * (math.sin(t * math.pi) ** 0.55) * (0.8 + 0.25 * math.sin(t * 9.0 + seed)) + 0.004
            crest.append(on_face(fx, hgt, sgn))
        foot = [on_face(fx, 0, sgn) for fx in (fx1, (fx0 + fx1) / 2, fx0)]
        foot = [(x_ + toe[0], y_ + toe[1]) for (x_, y_) in foot]
        cel(L, Poly(crest + foot), DRIFT, sh=(3.5, 3.0), tone=shade(DRIFT, 0.4), lw=1.3, line_color=mix(ink(DRIFT), DRIFT, 0.3))
        L.line(crest[1:-1], fill=DRIFT_LIT, width=2.4)
        for j in (0.45, 0.75):
            L.line([(x_ * (1 - j) + fx_ * j, y_ * (1 - j) + fy_ * j) for ((x_, y_), (fx_, fy_)) in
                    zip(crest[3:-3], [foot[0]] * 0 + [foot[1]] * len(crest[3:-3]))], fill=shade(DRIFT, 0.25), width=1.0)

    def sand(L):
        mound(L, "y", 0.03, 0.36, 0.09, 1.0)
        mound(L, "x", 0.66, 0.97, 0.075, 4.0, toe=(-1.0, 3.0))
        mound(L, "x", 0.42, 0.72, 0.05, 2.0, toe=(-1.0, 3.0))
    done(d, sand, rim=0, deep=0, lw=1.3, line=mix(ink(DRIFT), DRIFT, 0.3))

    # the casing blocks that fell, lying tumbled in the sand at the core's foot
    def blocks(L):
        for (fx, w, tilt, out) in ((0.12, 1.2, 0.4, -0.62), (0.27, 1.05, -0.5, -0.5)):
            bx_, by_ = x0 + (x1 - x0) * fx, x1 + out
            pts = _box(bx_ - w * 0.5, by_ - 0.42, bx_ + w * 0.5, by_ + 0.32, 0, 13 * w)
            pts = [(x + (z / 40.0) * tilt, y, z) for (x, y, z) in pts]
            faces = solid(L, m, pts, hull(pts), LIME_TONES, lw=1.4, line=ink(LIME))
            lf_ = [p for (p, kk, _) in faces if kk >= 0.55]
            if lf_:
                band(L, mask_of(L, lf_), (-0.6, -0.8), 1.8, (255, 255, 250, 255))
    done(d, blocks, rim=0, deep=0, lw=1.4, line=ink(LIME))

    # the gateway at the foot of its lit face: a pylon of the casing standing out of the slope, battered, a cornice of
    # gold over a dark door, the door's jamb lit, signs painted either side of it
    gx = c
    yf = x1 + 0.04

    def gate(L):
        P = lambda pts, tone=LIME_TONES, lw=1.5: solid(L, m, pts, hull(pts), tone, lw=lw, line=ink(LIME))
        P(_box(gx - 1.6, x1 - 1.9, gx + 1.6, yf, 0, 46, top=(gx - 1.35, x1 - 1.9, gx + 1.35, yf - 0.14)))
        P(_box(gx - 1.5, x1 - 2.0, gx + 1.5, yf + 0.06, 46, 52), GOLD_TONES, 1.4)
        P(_box(gx - 1.62, x1 - 2.05, gx + 1.62, yf + 0.16, 52, 58), LIME_TONES, 1.4)
        # the door, deep, its far jamb lit
        door = Poly([m.at(gx - 0.52, yf, 0), m.at(gx + 0.52, yf, 0), m.at(gx + 0.46, yf, 36), m.at(gx - 0.46, yf, 36)])
        cel(L, door, (52, 30, 40), sh=None, lw=1.6, line_color=ink(LIME))
        Poly([m.at(gx + 0.3, yf, 0), m.at(gx + 0.52, yf, 0), m.at(gx + 0.46, yf, 36), m.at(gx + 0.28, yf, 34)]).draw(
            L, fill=(150, 102, 80))
        L.line([m.at(gx - 0.62, yf, 40), m.at(gx + 0.62, yf, 40)], fill=GOLD, width=3.0)
        L.line([m.at(gx - 0.62, yf, 41.2), m.at(gx + 0.62, yf, 41.2)], fill=GOLD_LIT, width=1.0)
        # signs in two columns either side of the door, painted lapis and red
        for side in (-1, 1):
            for i in range(4):
                z = 7 + i * 9.0
                xx, yy = m.at(gx + side * 1.02, yf - 0.02, z)
                kind = int(_h(i * 3 + side, 2.0) * 3)
                col = LAPIS if (i + side) % 2 else (176, 60, 50)
                if kind == 0:
                    Ell(xx, yy, 2.6, 2.6).draw(L, fill=None, outline=col, width=1.4)
                elif kind == 1:
                    L.line([(xx - 3, yy + 1.5), (xx, yy - 3), (xx + 3, yy + 1.5)], fill=col, width=1.5)
                else:
                    L.line([(xx - 3, yy - 1.5), (xx + 3, yy + 1.5)], fill=col, width=2.0)
                    Ell(xx, yy - 3.4, 1.3, 1.3).draw(L, fill=col)
    done(d, gate, rim=1.0, rim_k=0.5, deep=1.4, deep_k=0.6, lw=1.6, line=ink(LIME))

    # the winged sun over it, inlaid in the casing, big enough to see from the far end of the avenue
    sx, sy = on_face(0.5, 0.44, "y")

    def wings(L):
        for side in (-1, 1):
            wing = Poly([(sx + side * 10, sy - 4), (sx + side * 40, sy - 12), (sx + side * 58, sy - 8), (sx + side * 40, sy - 1),
                         (sx + side * 54, sy + 3), (sx + side * 34, sy + 7), (sx + side * 10, sy + 5)])
            cel(L, wing, GOLD, sh=(0.0, -2.2), tone=GOLD_SHADE, lw=1.3)
            for t in (0.3, 0.52, 0.72, 0.9):
                L.line([(sx + side * (10 + 40 * t), sy - 7 + 3 * t), (sx + side * (9 + 32 * t), sy + 5)], fill=GOLD_SHADE, width=1.0)
            L.line([(sx + side * 12, sy - 4.4), (sx + side * 38, sy - 11.2)], fill=GOLD_LIT, width=1.2)
        cel(L, Ell(sx, sy, 13, 12), GOLD, sh=(2.0, 1.8), tone=GOLD_SHADE, lw=1.5)
        Ell(sx - 3, sy - 3, 5.0, 4.2).draw(L, fill=GOLD_LIT)
        for side in (-1, 1):   # the two cobras at its sides
            cel(L, Poly([(sx + side * 12, sy + 9), (sx + side * 14.5, sy - 2), (sx + side * 17, sy - 3), (sx + side * 16, sy + 9)]),
                GOLD, sh=(side * 0.8, 0), tone=GOLD_SHADE, lw=0.9)
    done(d, wings, rim=0, deep=0, lw=1.5)

    # the capstone of gold
    cap = neck + [apex]

    def capstone(L):
        faces = solid(L, m, cap, hull(cap), GOLD_TONES, lw=1.6)
        lf = [p for (p, kk, _) in faces if kk >= 0.55]
        mf = [p for (p, kk, _) in faces if kk < 0.55]
        if lf:
            band(L, mask_of(L, lf), (-0.9, -0.45), 2.4, (255, 252, 214, 255))
            band(L, mask_of(L, lf), (0.9, -0.45), 2.0, (255, 252, 214, 255))
        if mf:
            band(L, mask_of(L, mf), (0.0, 1.0), 4.0, GOLD_SHADE + (255,))
        # the sun engraved on its lit face
        ex, ey = on_face(0.5, k + 0.06, "y")
        ex, ey = ex + 3, ey + 2
        Ell(ex, ey, 4.4, 4.0).draw(L, fill=None, outline=GOLD_SHADE, width=1.2)
        Ell(ex, ey, 1.6, 1.5).draw(L, fill=GOLD_SHADE)
        # where it sits on the casing, a line of shadow
        L.line([on_face(-0.02, k, "y"), on_face(1.0, k, "y")], fill=mix(LIME_SHADE, GOLD_SHADE, 0.5), width=1.6)
    done(d, capstone, rim=0, deep=0, lw=1.6)
    ax, ay = m.at(*apex)
    # lit: the capstone's shine (rays and its heart) and the sun over the door
    if g is not None:
        for p in [pp for (pp, kk, _) in solid_faces(m, cap, hull(cap)) if kk >= 0.55]:
            glow_shape(g, p, GOLD_LIT, 170)
        _glint(g, ax - 4, ay + 12, 46)
        _glint(g, sx - 2, sy - 2, 26, rays=8, a=220)


# -- The sphinx -------------------------------------------------------------------------------------------

SPHINX_W, SPHINX_L = 3, 11     # its footing: three cells across (x), eleven along its body (y)


def _ring(S, s, prof):
    """The points round a section of the sphinx's body at `s` along it: `prof` is its outline's right half from
    its foot up, each (half-width in cells, height), mirrored to the left."""
    return [S(a, s, z) for (a, z) in prof] + [S(-a, s, z) for (a, z) in prof if a > 0.01]


def _loft(d, m, S_, keys, zb, p=0.62, tones_=None, step=0.03, cap=None, arc=180):
    """A long rounded mass lofted along `s` (the sphinx's body, a paw): `keys` (s, half-width in cells, height over
    `zb`) from its far end to its near end, each section a rounded box (a superellipse, `p`) drawn from the far end
    forward, its side turned from the light in shade, the band rounding over it mid and its top lit (`tones_`: lit,
    mid, shade). `cap` (a colour) fills its near end, which faces us."""
    lit_, mid_, dark_ = tones_

    def S(a, s_, z):
        return m.at(*S_(a, s_, z))

    def at(s_):
        for i in range(len(keys) - 1):
            (s0, w0, h0), (s1, w1, h1) = keys[i], keys[i + 1]
            if min(s0, s1) <= s_ <= max(s0, s1):
                t = (s_ - s0) / (s1 - s0) if s1 != s0 else 0.0
                t = 0.5 - 0.5 * math.cos(t * math.pi)
                return w0 + (w1 - w0) * t, h0 + (h1 - h0) * t
        return keys[-1][1], keys[-1][2]

    def section(s_, w, h, a0, a1, n=14, k=1.0):
        pts = []
        for i in range(n + 1):
            t = math.radians(a0 + (a1 - a0) * i / n)
            ct, st = math.cos(t), math.sin(t)
            pts.append(S(k * w * math.copysign(abs(ct) ** p, ct), s_, zb + k * h * abs(st) ** p))
        return pts
    s_far, s_near = keys[0][0], keys[-1][0]
    n = max(2, int(abs(s_far - s_near) / step))
    for i in range(n + 1):
        s_ = s_far + (s_near - s_far) * i / n
        w, h = at(s_)
        if w < 0.02 or h < 0.5:
            continue
        # each section filled in the tone of what faces us (where the mass narrows toward us, that is what shows),
        # and round its edge a ring in the tone of the surface there: its side turned from the light in shade, the
        # band rounding over it mid (40 to 68 degrees round from its side), its top lit
        out = section(s_, w, h, 0, arc)
        Poly(out + [(out[-1][0], m.at(*S_(0, s_, zb))[1] + (out[-1][0] - m.at(*S_(0, s_, zb))[0]) * 0.5), S(w, s_, zb)]).draw(
            d, fill=cap or mid_)
        for (a0, a1, col) in ((0, 40, dark_), (40, 68, mid_), (68, 180, lit_)):
            a1 = min(a1, arc)
            if a1 > a0:
                Poly(section(s_, w, h, a0, a1, 8) + section(s_, w, h, a1, a0, 8, k=0.8)).draw(d, fill=col)
        Poly([S(w, s_, zb), S(w * 0.8, s_, zb)] + section(s_, w, h, 0, 1, 1, k=0.8)[::-1] + section(s_, w, h, 0, 1, 1)).draw(d, fill=dark_)


def _clean(L):
    """A loft's sections' seams cleaned away (each pixel the commonest colour round it), so each tone is one flat region."""
    L._img.paste(L._img.filter(ImageFilter.ModeFilter(7)), (0, 0))


@landmark("sun_sphinx", size=(384, 236), anchor=(116, 214), cells=rect(SPHINX_W, SPHINX_L),
          glow=dict(period=5200, lo=0.0, hi=1.0, blend="over"))
def sun_sphinx(d, g, m):
    """A sphinx couched before the pyramid, as long as a house and its head two people high: a lion's body of
    tawny sandstone lying along the way on a bed of limestone, its forepaws stretched out toward whoever comes, a
    king's face under a headdress striped lapis and gold, a beard of plaits; its eyes inlaid, catching the sun now
    and then. Redrawn in the sprite quality pass (2026-12-11) as a lion's body carved round, not a row of boxes: its
    back and haunch lit, its flank toward us in the shade of its own bulk, its shoulders and haunch swelling, a hind
    paw tucked along its flank and its tail curled along the bed; between its paws a stela of the king who dug it out
    of the sand."""
    cx = -(SPHINX_W - 1) / 2.0

    def S(a, s, z):
        # `a` cells across it (+ toward +x: its left flank, the one we see), `s` along it from the tips of its
        # paws back (+ toward -y), `z` up
        return (cx + a, 0.5 - s, z)

    def SP(a, s, z):
        return m.at(*S(a, s, z))

    def P(pts, tone=SAND_TONES, lw=1.4, L=None):
        return _put(L or d, m, pts, tone, lw=lw)

    BODY = (SAND_LIT, SAND, SAND_SHADE)
    fx, fy = m.at(*S(0.6, 6.0, 0))
    pool(d, fx + 26, fy + 8, 150, 50, 62)

    # its bed: a low plinth of dressed stone, its edge moulded, lit along its top
    def bed(L):
        faces = P([S(a, s_, z) for (a, s_) in ((-1.5, 0.0), (1.5, 0.0), (1.5, 11.0), (-1.5, 11.0)) for z in (0, 9)], LIME_TONES, 1.3, L)
        lf = [p_ for (p_, kk, _) in faces if kk >= 0.55]
        mf = [p_ for (p_, kk, _) in faces if kk < 0.55]
        band(L, mask_of(L, lf), (0.0, 1.0), 2.0, mix(LIME_LIT, LIME, 0.5) + (255,))
        band(L, mask_of(L, mf), (0.0, 1.0), 3.0, shade(LIME, 0.5) + (255,))
    done(d, bed, rim=0, deep=0, lw=1.4)

    # the far forepaw, mostly hidden by its chest
    def paw(L, a0, a1, s0, s1, tones_):
        _loft(L, m, S, ((s1, (a1 - a0) / 2, 15), (s0 + 0.5, (a1 - a0) / 2, 15), (s0 + 0.15, (a1 - a0) / 2 * 0.86, 12), (s0, (a1 - a0) / 2 * 0.5, 8)),
              9, p=0.5, tones_=tones_, cap=tones_[1])

    def far_paw(L):
        def S2(a, s_, z):
            return S(a - 0.72, s_, z)
        _loft(L, m, S2, ((3.6, 0.4, 15), (0.8, 0.4, 15), (0.45, 0.34, 12), (0.3, 0.2, 8)), 9, p=0.5,
              tones_=(SAND, SAND_SHADE, shade(SAND_SHADE, 0.5)), cap=SAND_SHADE)
        _clean(L)
        k = shade(SAND_SHADE, 0.6)
        for t in (-0.18, 0.0, 0.18):
            x_, y_ = SP(t - 0.72, 0.34, 10)
            L.line([(x_, y_ - 1), (x_, y_ - 9)], fill=k, width=1.0)
    done(d, far_paw, rim=0, deep=0, lw=1.4)

    # the body: haunch, back, shoulders and chest, one carved mass
    def body(L):
        _loft(L, m, S, ((10.95, 0.45, 20), (10.7, 0.95, 34), (10.3, 1.2, 43), (9.5, 1.3, 48.5), (8.5, 1.28, 46), (7.4, 1.12, 39),
                     (6.0, 1.04, 37), (4.8, 1.12, 42), (3.8, 1.24, 49), (2.8, 1.2, 47), (2.0, 1.0, 40), (1.55, 0.7, 30)),
              9, tones_=BODY, cap=SAND)
        # the haunch swelling out over its folded hind leg, and the hind paw tucked forward along its flank
        _loft(L, m, S, ((10.35, 0.9, 20), (9.9, 1.4, 33), (8.9, 1.5, 36), (7.9, 1.42, 30), (7.3, 1.12, 18)), 9, p=0.55, tones_=BODY, arc=60)
        def S3(a, s_, z):
            return S(a + 1.12, s_, z)
        _loft(L, m, S3, ((7.7, 0.3, 11), (6.0, 0.32, 12), (5.7, 0.26, 10), (5.55, 0.14, 6)), 9, p=0.5, tones_=BODY, cap=SAND)
        # the shoulder's swell over the near foreleg
        _loft(L, m, S, ((4.6, 1.0, 22), (4.0, 1.32, 34), (3.1, 1.34, 34), (2.5, 1.16, 24)), 9, p=0.55, tones_=BODY, arc=60)
        # the sections' seams cleaned away: each tone one flat region
        _clean(L)
        # ribs and the line of the flank, carved
        k = shade(SAND_SHADE, 0.45)
        for (s_, z0, z1) in ((5.4, 18, 34), (6.0, 17, 32), (6.6, 18, 33)):
            L.line([SP(1.07, s_, z0), SP(1.03, s_ - 0.15, z1)], fill=k, width=1.1)
        # the hind leg's thigh, a great curve on the flank, lit along its top
        thigh = [SP(1.5, 7.4, 11), SP(1.48, 7.45, 22), SP(1.5, 8.0, 30), SP(1.52, 8.9, 33), SP(1.5, 9.7, 30), SP(1.42, 10.2, 22),
                 SP(1.3, 10.4, 12)]
        L.line(thigh, fill=k, width=1.8)
        L.line([(x_ - 1.2, y_ - 1.6) for (x_, y_) in thigh[1:-1]], fill=lit(SAND, 0.5), width=1.2)
    done(d, body, rim=1.2, rim_k=0.6, deep=0, lw=1.6)

    # the near forepaw, stretched out along the bed in front of its shoulder
    def near_paw(L):
        def S2(a, s_, z):
            return S(a + 0.78, s_, z)
        _loft(L, m, S2, ((3.4, 0.44, 17), (0.8, 0.42, 15), (0.45, 0.36, 12), (0.3, 0.22, 8)), 9, p=0.5, tones_=BODY, cap=SAND)
        _clean(L)
        k = shade(SAND_SHADE, 0.5)
        for t in (-0.2, 0.0, 0.2):
            x_, y_ = SP(t + 0.78, 0.34, 10)
            L.line([(x_, y_ - 1), (x_, y_ - 10)], fill=k, width=1.1)
        L.line([SP(1.2, 2.6, 12), SP(1.21, 1.6, 12), SP(1.18, 0.9, 11)], fill=k, width=1.0)
    done(d, near_paw, rim=0.8, rim_k=0.5, deep=0, lw=1.5)

    # the tail, curled up over the haunch and along the flank
    tail = [SP(0.9, 10.85, 13), SP(1.3, 10.75, 11), SP(1.55, 10.2, 10.5), SP(1.6, 9.2, 10.5), SP(1.6, 8.3, 10.5), SP(1.58, 7.7, 12)]
    stroke(d, tail, 4.6, ink(SAND))
    stroke(d, tail, 2.4, SAND_LIT)
    tx, ty = SP(1.58, 7.55, 13)
    cel(d, Poly([(tx - 5, ty + 1), (tx - 2, ty - 5), (tx + 3, ty - 4), (tx + 4, ty + 2), (tx, ty + 4)]), SAND, sh=(1.2, 1.0), tone=SAND_SHADE, lw=1.2)

    # the stela between its paws: a tablet with a round top, the winged sun on it and lines of signs
    def stela(L):
        P([S(a, s_, z) for (a, s_) in ((-0.36, 0.75), (0.36, 0.75), (0.36, 0.95), (-0.36, 0.95)) for z in (9, 36)]
          + [S(-0.26, 0.75, 41), S(0.26, 0.75, 41), S(0.0, 0.75, 43.5), S(-0.26, 0.95, 41), S(0.26, 0.95, 41), S(0.0, 0.95, 43.5)],
          LIME_TONES, 1.2, L)
        sx_, sy_ = SP(0.0, 0.74, 35)
        L.line([(sx_ - 7, sy_ - 1), (sx_ + 7, sy_ + 3)], fill=GOLD, width=2.0)
        Ell(sx_, sy_ + 1, 2.2, 2.2).draw(L, fill=GOLD)
        for i in range(4):
            x_, y_ = SP(0.0, 0.74, 29 - i * 4.5)
            L.line([(x_ - 6, y_ - 1.6), (x_ + 6, y_ + 1.6)], fill=mix(LAPIS, LIME_SHADE, 0.35), width=1.1)
    done(d, stela, rim=0, deep=0, lw=1.3, line=ink(LIME))

    # the headdress (the nemes): its lappets wide over the shoulders, narrowing to its crown; striped
    hs0, hs1 = 1.5, 3.5            # its front and back along the body
    nemes = [S(a, s_, z) for (a, s_, z) in ((-1.0, hs0, 46), (1.0, hs0, 46), (-1.0, hs1, 50), (1.0, hs1, 50),
                                            (-1.0, hs0, 84), (1.0, hs0, 84), (-1.0, hs1, 86), (1.0, hs1, 86),
                                            (-0.62, hs0 + 0.15, 110), (0.62, hs0 + 0.15, 110), (-0.62, hs1 - 0.25, 108), (0.62, hs1 - 0.25, 108),
                                            (0.0, hs0 + 0.35, 118), (0.0, hs1 - 0.4, 114))]
    stripe = tones(lit(LAPIS, 0.5), LAPIS, LAPIS_DARK, hi=0.55, lo=0.12)

    def head(L):
        faces = P(nemes, stripe, 1.6, L)
        for (p_, kk, _) in faces:
            if kk >= 0.55:
                def crown(Q, p_=p_):
                    # the crown's top, lit: gold bands running back over it
                    for i in range(-3, 4):
                        Q.line([SP(i * 0.17, hs0, 120), SP(i * 0.17, hs1, 120)], fill=GOLD_LIT if i % 2 else lit(LAPIS, 0.8), width=2.6)
                clipped(L, p_, crown)
                continue

            def bands(Q, front=(kk >= 0.12)):
                # gold bands round it between the lapis, level all the way round: across its front (along x) and
                # along its side (along y)
                for i in range(1, 13):
                    z = 46 + i * 5.6
                    if front:
                        a_, b_ = SP(-1.6, hs0, z), SP(1.6, hs0, z)
                    else:
                        a_, b_ = SP(1.0, hs0 - 0.6, z), SP(1.0, hs1 + 0.6, z)
                    Q.line([a_, b_], fill=(GOLD if front else GOLD_SHADE) if i % 2 else (GOLD_SHADE if front else shade(GOLD_SHADE, 0.5)),
                           width=2.8)
            clipped(L, p_, bands)
        lm = mask_of(L, [p_ for (p_, kk, _) in faces if kk < 0.12])
        band(L, lm, (0.0, 1.0), 8.0, (0, 0, 40, 60))
    done(d, head, rim=1.0, rim_k=0.6, deep=0, lw=1.6, line=ink(LAPIS))

    # the face: a block on the headdress's front, its brow under a band of gold, the cobra on it
    face = [S(a, s_, z) for (a, s_, z) in ((-0.5, 1.15, 58), (0.5, 1.15, 58), (-0.5, 1.6, 58), (0.5, 1.6, 58),
                                           (-0.5, 1.17, 101), (0.5, 1.17, 101), (-0.48, 1.6, 103), (0.48, 1.6, 103),
                                           (-0.34, 1.22, 54), (0.34, 1.22, 54))]
    eyes = []

    def visage(L):
        P(face, SAND_TONES, 1.4, L)
        bx0, by0 = SP(-0.5, 1.16, 100)
        bx1, by1 = SP(0.5, 1.16, 100)
        L.line([(bx0, by0), (bx1, by1)], fill=GOLD, width=3.4)
        ux, uy = SP(0.0, 1.15, 101)
        cel(L, Poly([(ux - 3, uy + 1), (ux - 1.8, uy - 9), (ux + 1.4, uy - 11.5), (ux + 3.0, uy - 8), (ux + 3, uy + 1)]), GOLD, sh=(1.0, 0.0),
            tone=GOLD_SHADE, lw=1.0)
        # its features, painted: brows, eyes lined in kohl, the nose's shadow, the mouth
        for side in (-1, 1):
            ex, ey = SP(side * 0.24, 1.15, 88)
            L.line([(ex - 6, ey - 5), (ex + 6, ey - 6)], fill=KOHL, width=2.0)
            Poly([(ex - 6.5, ey), (ex - 1, ey - 3), (ex + 5.5, ey - 1.8), (ex + 8.5, ey + 0.4), (ex + 1, ey + 2.6)]).draw(
                L, fill=(250, 246, 230), outline=KOHL, width=1.4)
            Ell(ex + 0.6, ey - 0.2, 2.3, 2.4).draw(L, fill=LAPIS_DARK)
            eyes.append((ex + 0.6, ey - 0.2))
        nx, ny = SP(0.04, 1.15, 79)
        Poly([(nx - 1.0, ny - 10), (nx + 3.0, ny + 1), (nx - 2.4, ny + 1.8)]).draw(L, fill=SAND_SHADE)
        mx_, my_ = SP(0.02, 1.15, 70)
        L.line([(mx_ - 5.5, my_), (mx_, my_ + 1.4), (mx_ + 5.5, my_ - 0.4)], fill=(150, 66, 50), width=1.8)
        # the beard: plaits under the chin
        by_ = SP(0.0, 1.27, 57)
        beard = Poly([(by_[0] - 3.8, by_[1] - 2), (by_[0] + 3.8, by_[1] - 2), (by_[0] + 3.0, by_[1] + 17), (by_[0] - 2.6, by_[1] + 18)])
        cel(L, beard, SAND, sh=(1.4, 0.0), tone=SAND_SHADE, lw=1.1)
        for t in range(1, 5):
            L.line([(by_[0] - 3.4, by_[1] - 2 + t * 4.0), (by_[0] + 3.2, by_[1] - 2 + t * 4.0)], fill=GOLD_SHADE, width=1.0)
    done(d, visage, rim=0, deep=0, lw=1.5)

    if g is not None:
        for (x_, y_) in eyes:
            _glint(g, x_, y_, 9, rays=4, a=230)


# -- The obelisks ---------------------------------------------------------------------------------------

def _fin(d, m, pts, tone, lw=1.4, bevel=None, bounce=None, line=None, k=1.0):
    """`_put`, finished by its tones' regions (the sprite quality pass, 2026-12-11): the solid on a layer of its own, a
    bevel of the noon sun along the upper left of what is lit, the sand's warm light thrown up the foot of what is
    turned from it, one bold line round the whole."""
    out = []

    def lay(L):
        out.extend(solid(L, m, pts, hull(pts), tone, lw=lw, line=line))
        lit_ = [p for (p, kk, _) in out if kk >= 0.5 and len(p.pts) > 2]
        mid = [p for (p, kk, _) in out if -0.1 <= kk < 0.5 and len(p.pts) > 2]
        dark = [p for (p, kk, _) in out if kk < -0.1 and len(p.pts) > 2]
        if lit_ and bevel:
            band(L, mask_of(L, lit_), (-0.6, -0.8), 2.0 * k, bevel + (255,))
        if bounce:
            if mid:
                band(L, mask_of(L, mid), (0.0, 1.0), 6.0 * k, bounce + (70,))
            if dark:
                band(L, mask_of(L, dark), (0.0, 1.0), 6.0 * k, bounce + (110,))
                band(L, mask_of(L, dark), (0.9, -0.4), 2.0 * k, shade(tone(-1.0), 0.5) + (255,))
    done(d, lay, rim=0, deep=0, lw=lw, line=line)
    return out


SAND_BOUNCE = (250, 178, 96)    # the sand's light thrown up into what is turned from the sun


def _obelisk(d, g, m, top, broken=False, seed=0.0):
    """An obelisk of red granite on a pedestal of limestone, a cell square: its shaft tapering to a pyramidion of
    gold (snapped off short, if `broken`), the gods' signs cut down its faces. Finished in the sprite quality pass
    (2026-12-11): a bevel of sun down the shaft's lit edge, the sand's warm light up its shaded face, the signs cut
    bold, a king's name in a cartouche at the head of its lit face, sand drifted round its pedestal; the broken one's
    break pale and fresh."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 3, 26, 11, 64)
    _fin(d, m, _box(-0.48, -0.48, 0.48, 0.48, 0, 9), LIME_TONES, lw=1.2, bevel=(255, 255, 250), bounce=SAND_BOUNCE, k=0.6, line=ink(LIME))
    _fin(d, m, _box(-0.4, -0.4, 0.4, 0.4, 9, 14, top=(-0.36, -0.36, 0.36, 0.36)), LIME_TONES, lw=1.1, bevel=(255, 255, 250), k=0.5, line=ink(LIME))
    b, t = 0.34, 0.22
    zt = top if not broken else top * 0.56
    tt = b - (b - t) * zt / top
    shaft = _box(-b, -b, b, b, 14, zt, top=(-tt, -tt, tt, tt))
    if broken:
        # a ragged break: the top's corners at heights of their own
        shaft = shaft[:4] + [(-tt, -tt, zt + 2), (tt, -tt, zt - 1), (tt, tt, zt + 1), (-tt, tt, zt - 3)]
    faces = _fin(d, m, shaft, GRANITE_TONES, lw=1.5, bevel=lit(GRANITE_LIT, 0.5), bounce=SAND_BOUNCE, line=ink(GRANITE_SHADE))
    # the signs down its two faces: marks in a column, cut deep (dark, a lit lower lip)
    k = shade(GRANITE_SHADE, 0.3)
    for (p, kk, _) in faces:
        if kk < -0.2 or kk > 0.55:
            continue
        lit_face = kk >= 0.3

        def signs(l, lit_face=lit_face):
            kk_ = k if lit_face else shade(GRANITE_SHADE, 0.8)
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
                if lit_face and i == 7 and not broken:
                    # the cartouche: a king's name in a ring
                    cx_, cy_ = p0
                    Ell(cx_, cy_ - 2, 3.8, 7.0).draw(l, fill=None, outline=kk_, width=1.4)
                    Ell(cx_, cy_ - 4, 1.3, 1.3).draw(l, fill=kk_)
                    l.line([(cx_ - 2, cy_ + 0.5), (cx_ + 2, cy_ + 1.5)], fill=kk_, width=1.2)
                    continue
                kind = int(_h(seed + i, 3.0 if lit_face else 5.0) * 4)
                cx_, cy_ = p0
                ux, uy = axis[0] * w * 1.15, axis[1] * w * 1.15
                if kind == 0:
                    Ell(cx_, cy_, 2.8, 2.8).draw(l, fill=None, outline=kk_, width=1.4)
                    Ell(cx_, cy_, 0.9, 0.9).draw(l, fill=kk_)
                elif kind == 1:
                    l.line([(cx_ - ux, cy_ - uy - 2), (cx_ + ux, cy_ + uy - 2)], fill=kk_, width=1.4)
                    l.line([(cx_, cy_ - 4.5), (cx_, cy_ + 3.5)], fill=kk_, width=1.4)
                elif kind == 2:
                    l.line([(cx_ - ux, cy_ - uy + 3), (cx_, cy_ - 4.5), (cx_ + ux, cy_ + uy + 3)], fill=kk_, width=1.4)
                else:
                    l.line([(cx_ - ux * 0.8, cy_ - uy * 0.8), (cx_ + ux * 0.8, cy_ + uy * 0.8)], fill=kk_, width=2.2)
                if lit_face:
                    l.line([(cx_ - ux * 0.7, cy_ - uy * 0.7 + 4.4), (cx_ + ux * 0.7, cy_ + uy * 0.7 + 4.4)], fill=GRANITE_LIT, width=0.8)
        clipped(d, p, signs)
    # sand drifted round the pedestal's foot, on its lit side
    def drift(L):
        a_, b_ = m.at(-0.44, 0.46, 0), m.at(0.46, 0.46, 0)
        crest = [m.at(-0.44 + 0.9 * t, 0.46, 4.5 * math.sin(t * math.pi) ** 0.6 + 1) for t in [i / 8.0 for i in range(9)]]
        cel(L, Poly(crest + [(b_[0], b_[1] + 1.5), (a_[0], a_[1] + 1.5)]), DRIFT, sh=(1.5, 1.2), tone=shade(DRIFT, 0.4), lw=0.9,
            line_color=mix(ink(DRIFT), DRIFT, 0.3))
        L.line(crest[1:-1], fill=DRIFT_LIT, width=1.2)
    done(d, drift, rim=0, deep=0, lw=0.9, line=mix(ink(DRIFT), DRIFT, 0.3))
    if broken:
        # the break: pale and fresh where the granite is newly snapped, crystals glinting in it
        cx_, cy_ = m.at(0, 0, zt)
        Poly([m.at(-tt + 0.04, -tt + 0.04, zt + 2), m.at(tt - 0.04, -tt + 0.04, zt - 1), m.at(tt - 0.04, tt - 0.04, zt + 1),
              m.at(-tt + 0.04, tt - 0.04, zt - 3)]).draw(d, fill=(236, 168, 150))
        for (dx, dy) in ((-3, 0), (2, -1), (0, 1.5)):
            Ell(cx_ + dx, cy_ + dy, 0.8, 0.8).draw(d, fill=(255, 236, 226))
        d.line([m.at(tt * 0.2, tt, zt - 2), m.at(tt * 0.5, tt, zt - 14), m.at(tt * 0.1, tt, zt - 22), m.at(tt * 0.4, tt, zt - 34)],
               fill=shade(GRANITE_SHADE, 0.4), width=1.0)
        return
    # its pyramidion, sheathed in gold
    cap = [(-tt, -tt, zt), (tt, -tt, zt), (tt, tt, zt), (-tt, tt, zt), (0, 0, zt + 18)]
    _fin(d, m, cap, GOLD_TONES, lw=1.3, bevel=(255, 252, 214), line=ink(GOLD_SHADE))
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
    like a road. Dust blows off its top. A way five wide runs under it. Redrawn bolder in the sprite quality pass
    (2026-12-11): its beds broad bands, its legs lit down their left and dark down their right, its caprock overhanging
    with a shadow under it, hollows scoured in it, a juniper grown out of a ledge, and petroglyphs pecked into the
    varnish on its right leg."""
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

    # the beds of the rock: broad bands across it, wavering, a harder bed lighter and standing out a little (its top
    # lit), a softer one darker and worn back (redrawn bolder in the sprite quality pass, 2026-12-11); drawn again in
    # their shade where the rock is turned from the light
    def beds(l, hard, soft, top_col, bot_col):
        us = [t * 0.5 - 12 for t in range(49)]
        for i, z in enumerate(range(4, ARCH_CAP - 6, 13)):
            kind = i % 3
            w = 7.5 if kind == 0 else 6.0
            top = [P(u, z + 3.0 * math.sin(u * 0.7 + i), ARCH_DEPTH) for u in us]
            bot = [P(u, z - w + 3.0 * math.sin(u * 0.7 + i), ARCH_DEPTH) for u in us]
            if kind == 0:
                Poly(top + bot[::-1]).draw(l, fill=hard + (255,))
                l.line(top, fill=top_col + (255,), width=1.6)
                l.line(bot, fill=bot_col + (255,), width=2.6)
            elif kind == 2:
                Poly(top + bot[::-1]).draw(l, fill=soft + (255,))
    on_face(lambda l: beds(l, mix(ROCK, ROCK_LIT, 0.8), mix(ROCK, ROCK_DEEP, 0.45), lit(ROCK_LIT, 0.5), ROCK_DEEP))
    SH_HARD, SH_SOFT = mix(ROCK_SHADE, ROCK, 0.45), mix(ROCK_SHADE, ROCK_DEEP, 0.55)
    # the caprock: the span's upper part pale, its edge a ledge of it that overhangs the red, a shadow under it
    def cap(l):
        us = [t * 0.5 - 12 for t in range(49)]
        pts = [P(u, ARCH_CAP + 4 * math.cos(u * 0.32) - 0.12 * u * u, ARCH_DEPTH) for u in us]
        l.line([(x_, y_ + 4) for (x_, y_) in pts], fill=ROCK_DEEP + (255,), width=7.0)
        Poly(pts + [P(12, 260, ARCH_DEPTH), P(-12, 260, ARCH_DEPTH)]).draw(l, fill=CAP)
        l.line(pts, fill=CAP_SHADE, width=3.4)
        mid_ = [P(u, ARCH_CAP + 12 + 2.5 * math.sin(u * 0.9) - 0.1 * u * u, ARCH_DEPTH) for u in us]
        Poly(mid_ + pts[::-1]).draw(l, fill=mix(CAP, CAP_SHADE, 0.45))
        l.line(mid_, fill=CAP_SHADE, width=1.4)
        l.line([(x_, y_ - 1.5) for (x_, y_) in mid_], fill=CAP_LIT, width=1.2)
    on_face(cap)
    # shade: the right side of each leg turned from the light, the inner face of the left leg in the opening's
    # shadow (each with its beds in their shade), a core of deeper shade down the right leg where it turns away; the
    # underside of the span
    right = Poly([P(u - 2.6, z, ARCH_DEPTH) for (u, z) in ARCH_OUTER if u > 0 and z < 200]
                 + [P(u, z, ARCH_DEPTH) for (u, z) in ARCH_OUTER if u > 0 and z < 200][::-1])
    core_ = Poly([P(u - 0.9, z, ARCH_DEPTH) for (u, z) in ARCH_OUTER if u > 0 and z < 196]
                 + [P(u, z, ARCH_DEPTH) for (u, z) in ARCH_OUTER if u > 0 and z < 196][::-1])
    inside = Poly([P(u, z, ARCH_DEPTH) for (u, z) in ARCH_INNER if u < 0 and z < 170]
                  + [P(u - 2.4, z, ARCH_DEPTH) for (u, z) in ARCH_INNER if u < 0 and z < 170][::-1])

    def shades(l):
        for sh_ in (right, inside):
            def dark(q):
                q.polygon([(0, 0), (9999, 0), (9999, 9999), (0, 9999)], fill=ROCK_SHADE + (255,))
                beds(q, SH_HARD, SH_SOFT, ROCK, shade(ROCK_DEEP, 0.4))
            clipped(l, sh_, dark)
        clipped(l, core_, lambda q: (q.polygon([(0, 0), (9999, 0), (9999, 9999), (0, 9999)], fill=ROCK_DEEP + (150,)),))
        under = [P(u, z, ARCH_DEPTH) for (u, z) in ARCH_INNER if z > 110]
        Poly(under + [(x_, y_ - 16) for (x_, y_) in under[::-1]]).draw(l, fill=ROCK_DEEP + (255,))
        l.line([(x_, y_ - 16) for (x_, y_) in under], fill=ROCK_SHADE + (255,), width=2.0)
    on_face(shades)
    # desert varnish: dark streaks run down the legs from the span
    def varnish(l):
        for (u, z0, ln, w) in ((-9.8, 182, 60, 3.0), (-8.4, 176, 96, 4.4), (-6.4, 170, 44, 3.0), (6.2, 168, 56, 3.0), (7.6, 176, 110, 4.6),
                               (9.4, 180, 50, 3.0), (-1.5, 196, 22, 2.4), (2.6, 192, 18, 2.4), (-3.6, 190, 30, 2.6)):
            a, b = P(u, z0, ARCH_DEPTH), P(u + 0.2, z0 - ln, ARCH_DEPTH)
            l.line([a, ((a[0] + b[0]) / 2 + 1.5, (a[1] + b[1]) / 2), b], fill=ROCK_DEEP + (210,), width=w)
            Ell(b[0], b[1], w * 0.5, w * 0.7).draw(l, fill=ROCK_DEEP + (210,))
    on_face(varnish)
    # the light down the left side of each leg, where it rounds toward the sun
    def rims(l):
        for edge in ([(u, z) for (u, z) in ARCH_OUTER if u < 0 and z < 205], [(u, z) for (u, z) in ARCH_INNER if u > 0 and z < 160]):
            band_ = [P(u, z, ARCH_DEPTH) for (u, z) in edge] + [P(u + 1.4, z, ARCH_DEPTH) for (u, z) in edge][::-1]
            Poly(band_).draw(l, fill=ROCK_LIT + (255,))
            band_ = [P(u, z, ARCH_DEPTH) for (u, z) in edge] + [P(u + 0.45, z, ARCH_DEPTH) for (u, z) in edge][::-1]
            Poly(band_).draw(l, fill=lit(ROCK_LIT, 0.8) + (255,))
    on_face(rims)
    # grooves the wind has cut along the softer beds, and hollows it has scoured in the rock (tafoni), lit on their
    # lower lip
    def grooves(l):
        for (z, u0, u1) in ((34, -10.5, -4.6), (34, 4.7, 10.5), (96, -10.5, -4.8), (96, 4.8, 10.5), (150, -11, -3.8), (150, 3.8, 11)):
            pts = [P(u, z + 1.5 * math.sin(u * 2.1), ARCH_DEPTH) for u in [u0 + (u1 - u0) * t / 12.0 for t in range(13)]]
            l.line(pts, fill=ROCK_DEEP + (255,), width=4.4)
            l.line([(x_, y_ - 2.8) for (x_, y_) in pts], fill=ROCK_LIT + (255,), width=1.4)
        for (u, z, r) in ((-8.0, 62, 7), (-7.0, 124, 5), (-9.0, 168, 4.5), (8.6, 70, 6), (7.4, 132, 7.5), (9.0, 160, 4)):
            x_, y_ = P(u, z, ARCH_DEPTH)
            Ell(x_, y_, r * 1.3, r).draw(l, fill=ROCK_DEEP + (255,))
            Ell(x_ + r * 0.3, y_ - r * 0.25, r * 0.9, r * 0.62).draw(l, fill=(70, 24, 34, 255))
            l.line(arc_pts(x_, y_, r * 1.3, r, 20, 160, 8), fill=ROCK_LIT + (255,), width=1.4)
    on_face(grooves)
    # petroglyphs pecked into the varnish on the right leg's inner face, which the light is on: a spiral, a bighorn
    # sheep, a hand; what the first people to pass this way left of themselves
    def glyphs(l):
        x_, y_ = P(5.6, 62, ARCH_DEPTH)
        blob(l, [Ell(x_ + 2, y_ + 4, 13, 26), Ell(x_ + 6, y_ - 10, 9, 12)], ROCK_DEEP + (220,), sh=None, line=False)
        pale = (250, 206, 170, 255)
        sp = [(x_ + 1.0 * t * math.cos(t * 1.1), y_ - 14 + 0.9 * t * math.sin(t * 1.1)) for t in [i * 0.3 for i in range(26)]]
        l.line(sp, fill=pale, width=1.4)
        bx, by = x_ + 3, y_ + 6
        l.line([(bx - 7, by), (bx + 6, by)], fill=pale, width=2.2)
        for dx in (-6, -2, 2, 5):
            l.line([(bx + dx, by), (bx + dx, by + 6)], fill=pale, width=1.2)
        l.line([(bx + 6, by), (bx + 9, by - 4)], fill=pale, width=1.6)
        l.line(arc_pts(bx + 7, by - 6, 4, 4, 180, 400, 8), fill=pale, width=1.4)
        hx, hy = x_ - 2, y_ + 20
        Ell(hx, hy, 2.4, 2.8).draw(l, fill=pale)
        for (dx, dy) in ((-3, -5), (-1, -6.5), (1, -6.5), (3, -5), (4, -1)):
            l.line([(hx, hy), (hx + dx, hy + dy)], fill=pale, width=1.1)
    on_face(glyphs)
    _ring_line(front, ink(ROCK_SHADE), 1.6)
    d.merge(front)
    # a juniper grown out of a crack in the left leg's ledge, twisted and leaning out toward the light
    jx, jy = P(-9.0, 98, ARCH_DEPTH)
    trunk = [(jx + 4, jy + 2), (jx - 2, jy - 5), (jx - 1, jy - 12), (jx - 8, jy - 18)]
    stroke(d, trunk, 4.4, ink((120, 84, 60)))
    stroke(d, trunk, 2.4, (150, 110, 80))
    blob(d, [Ell(jx - 9, jy - 22, 9, 6), Ell(jx - 2, jy - 20, 7, 5), Ell(jx - 13, jy - 17, 6, 4.5), Ell(jx - 5, jy - 26, 6, 4.5)],
         (86, 120, 78), sh=(2.0, 2.0), tone=(58, 88, 66), lw=1.2)
    for (ex, ey) in ((-11, -24), (-5, -27), (-1, -21)):
        Ell(jx + ex, jy + ey, 2.4, 1.8).draw(d, fill=(120, 156, 102))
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
        _fin(d, m, pts, tone, lw=lw, bevel=lit(ROCK_LIT, 0.5), bounce=SAND_BOUNCE, k=0.8, line=ink(ROCK_SHADE))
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
    faces = _fin(d, m, pts, CAP_TONES, lw=1.6, bevel=(255, 250, 232), bounce=SAND_BOUNCE, k=1.2, line=ink(CAP_SHADE))
    k = mix(ink(CAP), CAP, 0.2)
    for (p, kk, _) in faces:
        if kk < 0.5:
            clipped(d, p, lambda l: [l.line([m.at(bx - 3, by + 2, z), m.at(bx + 3, by - 2, z + 3)], fill=k, width=1.3) for z in (118, 132)])
    # a crack down the boulder's face toward us, and a cairn of stones a traveller stacked at its foot for luck
    cx_, cy_ = m.at(bx + 1.2, by + 0.6, 140)
    d.line([(cx_, cy_), (cx_ + 4, cy_ + 9), (cx_ + 1, cy_ + 17), (cx_ + 5, cy_ + 27)], fill=ink(CAP), width=1.4)
    d.line([(cx_ + 1.2, cy_ + 0.4), (cx_ + 5.2, cy_ + 9.4)], fill=CAP_LIT, width=0.7)
    kx, ky = m.at(0.2, 0.2, 0)
    for i, (dx, dz, r) in enumerate(((0, 0, 6.5), (1, 6, 5.0), (-0.5, 11, 4.0), (0.5, 15, 3.0))):
        cel(d, Ell(kx + dx, ky - dz - r * 0.5, r, r * 0.62), CAP if i % 2 else ROCK_LIT, sh=(r * 0.4, r * 0.3),
            tone=CAP_SHADE if i % 2 else ROCK_SHADE, lw=1.1)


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
    _fin(d, m, pts, CAP_TONES, lw=1.4, bevel=(255, 250, 232), line=ink(CAP_SHADE))


@landmark("hoodoo_twin", size=(130, 156), anchor=(70, 138), cells=rect(2, 1))
def hoodoo_twin(d, g, m):
    """...and two grown together at their feet, a tall one and a short."""
    x, y = m.at(-0.5, 0)
    pool(d, x + 10, y + 2, 40, 12, 70)
    lx, ly = _stack(d, m, -1.0, 0.0, ((0, 16, 0.55, 0.5, ROCK_TONES), (14, 28, 0.44, 0.34, BED_TONES), (26, 46, 0.4, 0.44, ROCK_TONES),
                                       (44, 58, 0.38, 0.28, BED_TONES), (56, 78, 0.32, 0.36, ROCK_TONES)), 11.0)
    pts = _lump(-1.0 + lx, ly, 76, 90, 0.46, 0.4, 12.0, n=8)
    _fin(d, m, pts, CAP_TONES, lw=1.4, bevel=(255, 250, 232), line=ink(CAP_SHADE))
    lx, ly = _stack(d, m, 0.05, 0.1, ((0, 14, 0.5, 0.44, ROCK_TONES), (12, 24, 0.4, 0.3, BED_TONES), (22, 40, 0.34, 0.38, ROCK_TONES),
                                       (38, 50, 0.32, 0.26, BED_TONES)), 13.0)
    pts = _lump(0.05 + lx, 0.1 + ly, 48, 60, 0.4, 0.36, 14.0, n=8)
    _fin(d, m, pts, CAP_TONES, lw=1.4, bevel=(255, 250, 232), line=ink(CAP_SHADE))
