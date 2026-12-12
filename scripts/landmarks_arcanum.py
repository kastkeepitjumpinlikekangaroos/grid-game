"""The Arcanum's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): **the Unfinished Spell**, a mage's tower on
the north shard's rune fields caught in the instant it blew apart, its broken stump standing and the rest of it hanging
in the air round a sphere of raw light where its top storey was, the mage's desk and a chunk of its wall afloat beside
it; and **the Stacks**, in the library's ruins, a canyon walled with bookshelves five people tall, books flying off
them over the way between and a great lectern at its end with its book open and lit. The Arcanum is a violet twilight
(the `arcane` grade, `Lit` at 0.60) where the light comes from the ground as much as the sky: what is lit is the
aether's pale cyan (the sphere, the runes, the tower's cracks), what is made is pale dressed stone, slate and gilt, the
library's wood and its books."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                done, drum, glow_dot, glow_shape, ink, landmark, light_mass, lit, mask_of, mix, over,
                                pool, rect, shade, stroke, tint, HW, HH)

CLEAR = (0, 0, 0, 0)
LIGHT = (-0.6, -0.8)

# the Collegium's dressed stone, pale and a little violet (its town's marble and hall), its slate and its gilt
STONE = (204, 196, 220)
STONE_LIT = (236, 230, 246)
STONE_SHADE = (150, 138, 182)
STONE_DEEP = (92, 80, 128)
STONE_INK = (64, 52, 96)
SLATE = (98, 86, 156)
SLATE_LIT = (140, 128, 196)
SLATE_DEEP = (58, 48, 104)
GILT = (238, 194, 90)
GILT_LIT = (255, 234, 160)
GILT_DEEP = (156, 108, 44)
GLASS = (126, 96, 206)
GLASS_LIT = (196, 170, 255)
# raw magic: the aether's pale cyan and its violet
CYAN = (110, 230, 255)
CYAN_PALE = (200, 250, 255)
CYAN_DEEP = (50, 150, 210)
WHITE_HOT = (248, 254, 255)
VIOLET = (172, 122, 255)
VIOLET_DEEP = (96, 60, 182)
# the library's wood, its books and its pages
WOOD = (134, 86, 56)
WOOD_LIT = (182, 126, 80)
WOOD_SHADE = (96, 60, 44)
WOOD_DEEP = (62, 38, 34)
WOOD_INSIDE = (44, 30, 40)
SPINES = ((178, 52, 58), (54, 92, 168), (60, 132, 84), (196, 150, 64), (120, 64, 140), (150, 96, 60), (46, 118, 128),
          (204, 92, 60))
PAGE = (244, 236, 214)
PAGE_SHADE = (200, 188, 168)
INK_BLACK = (34, 26, 52)
HAT = (104, 66, 178)
CANDLE = (246, 236, 214)
FLAME = (255, 214, 110)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _disc_cells(cx, cy, r):
    """The cells whose middles are within `r` of cell point (cx, cy): a round foot."""
    k = int(math.ceil(r)) + 1
    return [(x, y) for y in range(int(cy) - k, int(cy) + k + 1) for x in range(int(cx) - k, int(cx) + k + 1)
            if math.hypot(x - cx, y - cy) <= r]


def _rot(pts, cx, cy, a):
    """Points turned by `a` degrees about (cx, cy) on the picture."""
    r = math.radians(a)
    c, s = math.cos(r), math.sin(r)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for (x, y) in pts]


def _block(d, x, y, s, a, col=STONE, lit_=None, shade_=None, k=1.0):
    """A dressed stone of the tower hanging in the air at picture point (x, y), `s` across, turned `a` degrees: a block
    half again as long as it is tall seen from a little above (its top lit, its long face mid, its end in shade), a chip
    out of one corner, inked."""
    lit_ = lit_ or mix(col, STONE_LIT, 0.7)
    shade_ = shade_ or STONE_SHADE
    w, h, t = s * 1.5, s * 0.72 * k, s * 0.5
    x0, y0 = x - w * 0.5, y - h * 0.5
    face = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    top = [(x0, y0), (x0 + t * 0.8, y0 - t * 0.5), (x0 + w + t * 0.8, y0 - t * 0.5), (x0 + w, y0)]
    end = [(x0 + w, y0), (x0 + w + t * 0.8, y0 - t * 0.5), (x0 + w + t * 0.8, y0 + h - t * 0.5), (x0 + w, y0 + h)]
    face, top, end = (_rot(p, x, y, a) for p in (face, top, end))
    Poly(face).draw(d, fill=col)
    Poly(end).draw(d, fill=shade_)
    Poly(top).draw(d, fill=lit_)
    # a band of shade low on its face, a chip out of its corner
    Poly(_rot([(x0, y0 + h * 0.7), (x0 + w, y0 + h * 0.7), (x0 + w, y0 + h), (x0, y0 + h)], x, y, a)).draw(d, fill=mix(col, shade_, 0.5))
    Poly(_rot([(x0, y0 + h * 0.35), (x0 + w * 0.16, y0 + h * 0.55), (x0, y0 + h * 0.8)], x, y, a)).draw(d, fill=STONE_DEEP)
    outline = [face[0], top[1], top[2], end[2], face[2], face[3]]
    d.line([face[0], face[1], end[1]], fill=mix(ink(col), col, 0.45), width=0.7)
    d.line([face[1], face[2]], fill=mix(ink(col), col, 0.45), width=0.7)
    Poly(outline).draw(d, fill=None, outline=STONE_INK, width=1.2)


def _page(d, x, y, s, a, col=PAGE):
    """A loose page in the air, turned `a` degrees and curled a little."""
    pts = _rot([(x - s, y - s * 0.7), (x + s, y - s * 0.9), (x + s * 1.1, y + s * 0.6), (x - s * 0.9, y + s * 0.8)], x, y, a)
    Poly(pts).draw(d, fill=col, outline=mix(INK_BLACK, col, 0.5), width=0.7)
    for k in (0.25, 0.5, 0.75):
        p0 = (pts[0][0] + (pts[3][0] - pts[0][0]) * k + (pts[1][0] - pts[0][0]) * 0.15,
              pts[0][1] + (pts[3][1] - pts[0][1]) * k + (pts[1][1] - pts[0][1]) * 0.15)
        p1 = (p0[0] + (pts[1][0] - pts[0][0]) * 0.65, p0[1] + (pts[1][1] - pts[0][1]) * 0.65)
        d.line([p0, p1], fill=mix(INK_BLACK, col, 0.75), width=0.5)


def _flying_book(d, x, y, s, a, col, open_=0.7):
    """A book flying on its covers as wings: its spine at (x, y) along the picture's up, `s` tall, its two covers spread
    out and up either side of it (`open_` 0 nearly shut, 1 wide), the white of its pages fanned inside each, a gilt
    band across each cover; turned `a` degrees."""
    up = 0.35 + 0.9 * open_              # how far the covers rise from the spine, as a slope
    W = s * 1.35
    half = s * 0.5
    for sd in (-1, 1):
        ox, oy = sd * W, -W * up * 0.6
        cov = [(x, y - half), (x + ox, y - half + oy), (x + ox, y + half + oy), (x, y + half)]
        leaf = [(x, y - half + 1.2), (x + ox * 0.86, y - half + oy * 0.86 - 1.2), (x + ox * 0.86, y + half + oy * 0.86 - 2.6),
                (x, y + half - 1.2)]
        cov, leaf = _rot(cov, x, y, a), _rot(leaf, x, y, a)
        cel(d, Poly(cov), col, sh=(0.0, 1.6), tone=shade(col, 0.9), lw=1.1, line_color=ink(col))
        Poly(leaf).draw(d, fill=PAGE, outline=mix(INK_BLACK, PAGE, 0.5), width=0.7)
        for t in (0.35, 0.6):
            q = _rot([(x + ox * t * 0.86, y - half + oy * t * 0.86 + 2.2), (x + ox * t * 0.86, y + half + oy * t * 0.86 - 3.0)], x, y, a)
            d.line(q, fill=PAGE_SHADE, width=0.6)
        g_ = _rot([(x + ox * 0.97, y - half + oy * 0.97 + 1.5), (x + ox * 0.97, y + half + oy * 0.97 - 1.5)], x, y, a)
        d.line(g_, fill=GILT, width=1.0)
    sp = _rot([(x, y - half - 0.6), (x, y + half + 0.6)], x, y, a)
    stroke(d, sp, 2.6, ink(col))
    stroke(d, sp, 1.2, shade(col, 0.6))


# -- The Unfinished Spell --------------------------------------------------------------------------------------------
#
# The tower's stump stands on a round foot about the anchor; its walls are broken off jaggedly a little over two people
# up, and where its top storey was hangs a sphere of raw light with everything the blast threw out frozen round it: its
# stones in a burst, two great pieces of its slate roof, its gilt finial, the mage's hat and their book. All of that is
# over heads, so it stands on nothing but the stump.

TOWER_R = 2.3           # the stump's radius, in cells
SPHERE_Z = 176.0        # the sphere's middle over the ground
SPHERE_R = 22.0


def _rim_y(base, h, u, rx, ry, far):
    """The picture's y of a point of the stump's broken rim: `u` across from its middle, `h` up, on its far side or near."""
    k = math.sqrt(max(0.0, 1.0 - (u / rx) ** 2))
    return base - h + (-ry if far else ry) * k


def _break_h(u, rx, far):
    """How high the stump's wall stands at `u` across it: higher on its left, toward the light, torn down to its right,
    jagged; its far wall a little higher than its near."""
    t = (u + rx) / (2 * rx)
    h = 114 - 46 * t + 9 * math.sin(t * 9.0) + (12 if far else 0)
    teeth = (1 if int(t * 13) % 2 else -1) * 7 * (0.4 + 0.6 * _h(int(t * 13), 3 if far else 5))
    return h + teeth


def _stump(d, g, m):
    """The tower's stump: a round tower of the Collegium's stone, courses of it, a gilt string course, two lancet windows
    lit violet, its walls broken off jaggedly with the wall's thickness showing along the break and the dark well inside
    lit from above; cracks running down from the break, lit on the glow."""
    cx, base = m.at(0, 0)
    rx, ry = TOWER_R * HW * 1.414, TOWER_R * HH * 1.414
    n = 28
    us = [-rx + 2 * rx * i / n for i in range(n + 1)]
    near_rim = [(cx + u, _rim_y(base, _break_h(u, rx, False), u, rx, ry, False)) for u in us]
    far_rim = [(cx + u, _rim_y(base, _break_h(u, rx, True), u, rx, ry, True)) for u in us]
    foot = arc_pts(cx, base, rx, ry, 0, 180, 24)
    wall = Poly([near_rim[-1]] + foot + near_rim[:1] + near_rim)
    pool(d, cx + 6, base + 4, rx + 10, ry + 6, 80)

    # the far wall's inside, seen over the near wall's break (its top surface along the far rim), and the dark well
    inner = Poly(far_rim + list(reversed(near_rim)))

    def inside(L):
        inner.draw(L, fill=(44, 34, 78))
        # the inner face of the far wall, lit cyan from the sphere above, in bands down it
        for (k, col) in ((0.0, (120, 132, 196)), (14.0, (84, 90, 160)), (28.0, (60, 60, 120))):
            Poly([(x, y + k) for (x, y) in far_rim] + [(x, y + k + 16) for (x, y) in reversed(far_rim)]).draw(L, fill=col)
        Poly([(x, y + 3) for (x, y) in far_rim] + [(x, y + 9) for (x, y) in reversed(far_rim)]).draw(L, fill=(160, 210, 240))
    clip_to(d, mask_of(d, [inner]), inside)
    # the far wall's broken top, its thickness lit
    d.line(far_rim, fill=STONE_LIT, width=3.6)
    d.line([(x, y - 1.4) for (x, y) in far_rim], fill=STONE_INK, width=1.0)

    def walls(L):
        wall.draw(L, fill=STONE)

        def courses(C):
            for z in range(14, 130, 13):
                C.line(arc_pts(cx, base - z, rx, ry, 0, 180, 24), fill=mix(STONE_INK, STONE, 0.6), width=0.7)
            for (i, z) in enumerate(range(14, 130, 13)):
                for k in range(-5, 6):
                    a = math.radians(90 + k * 16 + (8 if i % 2 else 0))
                    u = rx * math.cos(a)
                    yy = base - z + ry * math.sin(a)
                    C.line([(cx + u, yy), (cx + u, yy + 13)], fill=mix(STONE_INK, STONE, 0.66), width=0.6)
            # the gilt string course
            C.line(arc_pts(cx, base - 46, rx, ry, 0, 180, 24), fill=GILT_DEEP, width=3.4)
            C.line(arc_pts(cx, base - 47, rx, ry, 0, 180, 24), fill=GILT, width=1.8)
            C.line(arc_pts(cx, base - 48, rx, ry, 100, 170, 10), fill=GILT_LIT, width=0.8)
            # its plinth: a course of darker stone at its foot
            Poly(foot + list(reversed(arc_pts(cx, base - 10, rx, ry, 0, 180, 24)))).draw(C, fill=STONE_SHADE)
            # two lancet windows, lit violet behind their tracery, and an arrow slit
            for (a_, z0, hh) in ((120, 64, 30), (60, 70, 26), (96, 20, 12)):
                u = rx * math.cos(math.radians(a_)) * 1.0
                wx, wy = cx + u, base - z0 + ry * math.sin(math.radians(a_))
                ww = 7.0 if hh > 20 else 3.0
                lancet = Poly([(wx - ww, wy), (wx - ww, wy - hh * 0.65)] + arc_pts(wx, wy - hh * 0.65, ww, hh * 0.35, 180, 360, 8)
                              + [(wx + ww, wy)])
                lancet.draw(C, fill=GLASS)
                if hh > 20:
                    C.line([(wx, wy), (wx, wy - hh * 0.9)], fill=STONE_DEEP, width=1.2)
                    C.line([(wx - ww, wy - hh * 0.4), (wx + ww, wy - hh * 0.4)], fill=STONE_DEEP, width=1.0)
                    Poly([(wx - ww + 1.5, wy - 2), (wx - ww + 1.5, wy - hh * 0.6), (wx - 1.5, wy - hh * 0.75), (wx - 1.5, wy - 2)]).draw(
                        C, fill=GLASS_LIT)
                lancet.draw(C, fill=None, outline=STONE_INK, width=1.3)
            # cracks running down from the break
            for (u0, len_) in ((-0.35, 50), (0.1, 70), (0.55, 40)):
                x0 = cx + u0 * rx
                y0 = _rim_y(base, _break_h(u0 * rx, rx, False), u0 * rx, rx, ry, False)
                pts = [(x0, y0)]
                for j in range(1, 6):
                    pts.append((x0 + 6 * (_h(u0 * 10, j) - 0.5), y0 + len_ * j / 5.0))
                C.line(pts, fill=STONE_INK, width=1.3)
        clipped(L, wall, courses)
        M = L.sub()
        wall.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (rx * 0.62, 0.0), (rx * 0.18, 0.0), shade_rgb=(196, 186, 226), core_rgb=(196, 188, 228),
                   reflect_rgb=(40, 70, 96), lit_rgb=(40, 36, 28))
        # the aether's light from above on the broken top of the near wall
        band(L, M, (0.0, -1.0), 5.0, (190, 236, 255, 200))
    done(d, walls, rim=0, deep=0, lw=1.6, line=STONE_INK)
    # the near wall's broken top, its thickness lit
    d.line(near_rim, fill=STONE_LIT, width=3.0)
    d.line([(x, y + 1.6) for (x, y) in near_rim], fill=STONE_SHADE, width=0.8)
    if g is not None:
        # the windows lit, the cracks glowing with the light leaking out of the stone
        for (a_, z0, hh) in ((120, 64, 30), (60, 70, 26)):
            u = rx * math.cos(math.radians(a_))
            wx, wy = cx + u, base - z0 + ry * math.sin(math.radians(a_))
            over(g, Poly([(wx - 6, wy), (wx - 6, wy - hh * 0.65), (wx, wy - hh * 0.95), (wx + 6, wy - hh * 0.65), (wx + 6, wy)]),
                 VIOLET + (180,))
        for (u0, len_) in ((-0.35, 50), (0.1, 70), (0.55, 40)):
            x0 = cx + u0 * rx
            y0 = _rim_y(base, _break_h(u0 * rx, rx, False), u0 * rx, rx, ry, False)
            pts = [(x0, y0)] + [(x0 + 6 * (_h(u0 * 10, j) - 0.5), y0 + len_ * j / 5.0) for j in range(1, 6)]
            g.line(pts, fill=CYAN + (230,), width=2.0)
        # the well inside the stump, lit from above
        over(g, Poly([(x, y + 2) for (x, y) in far_rim] + [(x, y + 12) for (x, y) in reversed(far_rim)]), CYAN + (120,))


def _sphere(d, g, sx, sy, r):
    """The sphere of raw light where the top storey was: on the picture a pale ball of the aether with a swirl in it and a
    violet heart (so it reads when its glow is low), and on the glow its light, a halo and two rings of runes round it."""
    cel(d, Ell(sx, sy, r, r), CYAN_PALE, sh=(r * 0.4, r * 0.3), tone=(150, 214, 250), lw=1.4, line_color=CYAN_DEEP,
        hi=(r * 0.18, r * 0.18), hi_tone=WHITE_HOT)
    over(d, Ell(sx + 2, sy + 2, r * 0.46, r * 0.46), VIOLET + (150,))
    d.line(arc_pts(sx, sy, r * 0.7, r * 0.7, 200, 330, 10), fill=WHITE_HOT, width=1.6)
    d.line(arc_pts(sx, sy, r * 0.55, r * 0.55, 20, 150, 10), fill=(140, 200, 250), width=1.2)
    if g is None:
        return
    glow_dot(g, sx, sy, r * 3.0, VIOLET)
    glow_dot(g, sx, sy, r * 1.9, CYAN, WHITE_HOT)
    over(g, Ell(sx, sy, r * 0.9, r * 0.9), CYAN_PALE + (255,))
    over(g, Ell(sx - 3, sy - 3, r * 0.5, r * 0.5), WHITE_HOT + (255,))
    # two rings of runes round it, tilted: a band, and glyphs along it
    for (rx, ry, tilt, n) in ((r * 2.3, r * 0.7, -12, 14), (r * 1.7, r * 0.5, 22, 10)):
        ring = _rot(arc_pts(sx, sy, rx, ry, 0, 360, 40), sx, sy, tilt)
        g.line(ring, fill=CYAN + (200,), width=1.6)
        for k in range(n):
            a = math.radians(k * 360.0 / n + 7)
            p = _rot([(sx + rx * math.cos(a), sy + ry * math.sin(a))], sx, sy, tilt)[0]
            sz = 2.6
            if k % 3 == 0:
                g.line([(p[0] - sz, p[1] - sz), (p[0], p[1] + sz), (p[0] + sz, p[1] - sz)], fill=CYAN_PALE + (240,), width=1.2)
            elif k % 3 == 1:
                g.line([(p[0], p[1] - sz), (p[0], p[1] + sz)], fill=CYAN_PALE + (240,), width=1.2)
                g.line([(p[0] - sz, p[1]), (p[0] + sz * 0.6, p[1] - sz * 0.6)], fill=CYAN_PALE + (240,), width=1.0)
            else:
                Ell(p[0], p[1], sz * 0.8, sz * 0.8).draw(g, fill=None, outline=CYAN_PALE + (240,), width=1)


def _roof_piece(d, pts, k_lines=5):
    """A piece of the tower's conical slate roof flung up: its slates in rows, a gilt edge along its eave."""
    shape = Poly(pts)

    def lay(L):
        shape.draw(L, fill=SLATE)

        def rows(C):
            (ax, ay), (bx, by), (ex, ey) = pts[0], pts[1], pts[-1]
            for i in range(1, k_lines):
                t = i / float(k_lines)
                p0 = (ax + (ex - ax) * t, ay + (ey - ay) * t)
                p1 = (bx + (pts[2][0] - bx) * t, by + (pts[2][1] - by) * t)
                C.line([p0, p1], fill=SLATE_DEEP, width=0.9)
                for j in range(1, 7):
                    s = j / 7.0 + (0.07 if i % 2 else 0.0)
                    q = (p0[0] + (p1[0] - p0[0]) * s, p0[1] + (p1[1] - p0[1]) * s)
                    C.line([q, (q[0] + (ex - ax) / k_lines * 0.9, q[1] + (ey - ay) / k_lines * 0.9)], fill=SLATE_DEEP, width=0.6)
        clipped(L, shape, rows)
    done(d, lay, rim=1.6, rim_k=1.2, deep=2.2, deep_k=0.9, lw=1.4, line=SLATE_DEEP)
    d.line([pts[-2], pts[-1]], fill=GILT_DEEP, width=2.6)
    d.line([pts[-2], pts[-1]], fill=GILT, width=1.2)


def _hat(d, x, y, s, a):
    """The mage's pointed hat tumbling in the air: violet, a gilt band and stars on it, its tip flopped over."""
    cone = _rot([(x - 13 * s, y + 6 * s), (x - 4 * s, y - 20 * s), (x + 2 * s, y - 30 * s), (x + 12 * s, y - 26 * s), (x + 4 * s, y - 18 * s),
                 (x + 10 * s, y + 6 * s)], x, y, a)
    brim = Poly(_rot(arc_pts(x - 1.5 * s, y + 6 * s, 21 * s, 6 * s, 0, 360, 24), x, y, a))
    cel(d, brim, HAT, sh=(0.0, 2.6 * s), tone=shade(HAT, 0.9), lw=1.2, line_color=ink(HAT), hi=(0.0, -1.0), hi_tone=lit(HAT, 0.5))
    cel(d, Poly(cone), HAT, sh=(3.6 * s, 0.0), tone=shade(HAT, 0.9), lw=1.2, line_color=ink(HAT), hi=(1.2, 0.0), hi_tone=lit(HAT, 0.6))
    band_ = _rot([(x - 11.4 * s, y + 1.5 * s), (x + 8.8 * s, y + 1.5 * s), (x + 8.4 * s, y - 2.5 * s), (x - 10.6 * s, y - 2.5 * s)], x, y, a)
    Poly(band_).draw(d, fill=GILT, outline=GILT_DEEP, width=0.8)
    for (u, v, r_) in ((-3, -9, 2.6), (2, -17, 1.8), (-6, -2.5, 0)):
        if r_:
            p = _rot([(x + u * s, y + v * s)], x, y, a)[0]
            Poly([(p[0], p[1] - r_), (p[0] + r_ * 0.3, p[1] - r_ * 0.3), (p[0] + r_, p[1]), (p[0] + r_ * 0.3, p[1] + r_ * 0.3),
                  (p[0], p[1] + r_), (p[0] - r_ * 0.3, p[1] + r_ * 0.3), (p[0] - r_, p[1]), (p[0] - r_ * 0.3, p[1] - r_ * 0.3)]).draw(
                d, fill=GILT_LIT)


def _finial(d, x, y, a):
    """The roof's gilt finial, flung highest of all: a spire with an orb and a crescent on it."""
    stem = _rot([(x - 2.2, y + 22), (x + 2.2, y + 22), (x + 1.2, y - 8), (x - 1.2, y - 8)], x, y, a)
    cel(d, Poly(stem), GILT, sh=(1.2, 0.0), tone=GILT_DEEP, lw=1.0, line_color=(110, 70, 30))
    o = _rot([(x, y - 12)], x, y, a)[0]
    cel(d, Ell(o[0], o[1], 5.0, 5.0), GILT, sh=(2.0, 1.6), tone=GILT_DEEP, lw=1.0, line_color=(110, 70, 30), hi=(0.8, 0.8), hi_tone=GILT_LIT)
    c = _rot([(x, y - 22)], x, y, a)[0]
    moon = Poly(arc_pts(c[0], c[1], 6.0, 6.0, 30, 330, 14) + arc_pts(c[0] + 2.6, c[1], 4.4, 4.6, 320, 40, 10)[::-1])
    cel(d, moon, GILT_LIT, sh=None, lw=0.9, line_color=(110, 70, 30))
    for k in (-1, 1):
        p = _rot([(x + 6 * k, y + 10)], x, y, a)[0]
        Ell(p[0], p[1], 1.6, 1.6).draw(d, fill=GILT_LIT)


def _burst(m):
    """Where the blast's stones hang, round the sphere: (x, y on the picture, size, turn), the nearer the sphere the
    smaller; none down in the well, a gap where the roof's pieces and the hat are."""
    cx, base = m.at(0, 0)
    sx, sy = cx, base - SPHERE_Z
    out = []
    for k in range(30):
        a = 360.0 * k / 30 + 40 * _h(k, 1)
        dist = 44 + 88 * _h(k, 2)
        x = sx + dist * math.cos(math.radians(a))
        y = sy + dist * 0.74 * math.sin(math.radians(a))
        if y > sy + 44:                  # under it: the stump's break, nothing there
            continue
        if math.hypot((x - (sx + 104)) / 46.0, (y - (sy - 40)) / 40.0) < 1.0:    # the hat's place
            continue
        out.append((x, y, 8 + 11 * _h(k, 3) * (0.5 + dist / 160.0), 360 * _h(k, 4)))
    return out


@landmark("spell_tower", size=(360, 340), anchor=(180, 290), cells=_disc_cells(0, 0, 2.5),
          glow=dict(period=2600, lo=0.55, hi=1.0),
          lights=[dict(x=0, y=-8, w=320, rgb=(0.5, 0.88, 1.0), a=0.45, mode="pulse"),
                  dict(x=0, y=-4, w=200, rgb=(0.72, 0.52, 1.0), a=0.3, mode="pulse")],
          emit=[dict(x=0, y=-176, sx=70, sy=60, kind="motes", rate=6, rgb=(0.7, 0.95, 1.0)),
                dict(x=0, y=-176, sx=24, sy=24, kind="sparks", rate=2.5, rgb=(0.78, 0.7, 1.0))])
def spell_tower(d, g, m):
    """The Unfinished Spell: the stump of a mage's round tower of pale stone, broken off jaggedly two people up, and
    where its top storey was a sphere of raw light, everything the blast threw out hanging frozen round it: its stones in
    a burst, two pieces of its slate roof, its gilt finial highest of all, the mage's hat tumbling and their book with
    its pages flying. Threads of light run from the sphere to every stone, holding them (on the glow)."""
    cx, base = m.at(0, 0)
    sx, sy = cx, base - SPHERE_Z
    stones = _burst(m)
    if g is not None:
        for (x, y, s, a) in stones:
            g.line([(sx, sy), (x, y)], fill=CYAN + (70,), width=1.0)
    # what hangs behind the sphere (up the picture) first, the stump, then the rest in front
    behind = [st for st in stones if st[1] < sy - 10]
    front = [st for st in stones if st[1] >= sy - 10]
    for (x, y, s, a) in sorted(behind, key=lambda t: t[2]):
        _block(d, x, y, s, a)
    # the roof's two pieces and its finial, high
    _roof_piece(d, [(cx - 158, sy - 34), (cx - 100, sy - 72), (cx - 74, sy - 42), (cx - 122, sy - 8)])
    _roof_piece(d, [(cx + 46, sy - 78), (cx + 124, sy - 68), (cx + 144, sy - 40), (cx + 68, sy - 50)], k_lines=4)
    _finial(d, cx - 36, sy - 70, -24)
    _stump(d, g, m)
    # its stones fallen round its foot, over the footing's edge
    _rubble(d, m, [c for c in _disc_cells(0, 0, 2.5) if math.hypot(*c) > 1.9 and c[0] + c[1] >= -1], 2, 0.8)
    _sphere(d, g, sx, sy, SPHERE_R)
    for (x, y, s, a) in sorted(front, key=lambda t: t[2]):
        _block(d, x, y, s, a)
    # the mage's hat, their book with its pages flying out of it, loose pages
    _hat(d, sx + 104, sy - 40, 1.15, 28)
    _flying_book(d, sx - 108, sy + 8, 16, -18, (120, 64, 140), open_=0.9)
    for (u, v, s_, a_) in ((-136, -14, 5, 20), (-88, -30, 4.4, -30), (-122, 34, 4.6, 60), (-70, 40, 4.0, 10), (122, 24, 4.4, -40),
                           (82, -4, 4.0, 70), (-40, -70, 3.6, 30)):
        _page(d, sx + u, sy + v, s_, a_)
    if g is not None:
        # the light catching every stone's lit face, the sphere's glints on the gilt
        for (x, y, s, a) in stones:
            over(g, Ell(x - s * 0.15, y - s * 0.3, s * 0.42, s * 0.24), CYAN + (90,))
        glow_dot(g, cx - 36, sy - 92, 10, GILT_LIT)


def _rubble(d, m, cells, seed, k=1.0):
    """A heap of the tower's stones on the ground, over `cells` of footing: blocks tumbled together, dust under them."""
    for (i, (x, y)) in enumerate(sorted(cells, key=lambda c: c[0] + c[1])):
        for j in range(3):
            u = x + 0.6 * (_h(seed + i, j) - 0.5)
            v = y + 0.6 * (_h(seed + j, i) - 0.5)
            px, py = m.at(u, v, 4 + 6 * _h(i, j + seed))
            _block(d, px, py, (9 + 7 * _h(seed * 3 + i, j)) * k, 360 * _h(i + seed, j * 7), col=mix(STONE, STONE_SHADE, 0.3 * _h(i, j)))


@landmark("spell_chunk", size=(150, 184), anchor=(75, 162), cells=rect(2, 2),
          glow=dict(period=2600, lo=0.4, hi=1.0),
          lights=[dict(x=-20, y=-6, w=110, rgb=(0.5, 0.88, 1.0), a=0.32, mode="pulse")],
          emit=[dict(x=-20, y=-40, sx=20, sy=10, kind="motes", rate=1.5, rgb=(0.7, 0.95, 1.0))])
def spell_chunk(d, g, m):
    """A chunk of the tower's wall thrown out by the blast and hanging over its own crater, tipped, a lancet window still
    in it with its violet glass; its stones tumbled on the ground under it, and the light holding it up."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 2, 34, 15, 80)
    # a scorched ring on the ground under it (inside the footing)
    over(d, Ell(cx, cy, 30, 14), (60, 40, 90, 70))
    if g is not None:
        over(g, Ell(cx, cy, 26, 11), CYAN + (90,))
        over(g, Ell(cx, cy, 14, 6), CYAN_PALE + (140,))
        for (u, v) in ((-14, -30), (0, -40), (16, -32)):
            g.line([(cx + u * 0.6, cy - 2), (cx + u, cy + v - 30)], fill=CYAN + (110,), width=1.4)
    _rubble(d, m, rect(2, 2), 5, 0.9)
    # the chunk: a curved piece of the wall, three courses of it and a window, tipped and turned
    hx, hy = cx, cy - 96
    w, h = 42.0, 54.0
    face = [(hx - w, hy - h * 0.5 + 8), (hx - w * 0.2, hy - h * 0.5 - 4), (hx + w * 0.4, hy - h * 0.5 + 2), (hx + w, hy - h * 0.5 - 6),
            (hx + w + 4, hy + h * 0.5 - 10), (hx + w * 0.3, hy + h * 0.5 + 4), (hx - w * 0.4, hy + h * 0.5 - 2), (hx - w - 2, hy + h * 0.5 + 6)]
    face = _rot(face, hx, hy, -14)
    top = _rot([(hx - w, hy - h * 0.5 + 8), (hx - w * 0.2, hy - h * 0.5 - 4), (hx + w * 0.4, hy - h * 0.5 + 2), (hx + w, hy - h * 0.5 - 6),
                (hx + w - 6, hy - h * 0.5 - 14), (hx + w * 0.4 - 6, hy - h * 0.5 - 6), (hx - w * 0.2 - 6, hy - h * 0.5 - 12),
                (hx - w - 6, hy - h * 0.5)], hx, hy, -14)
    shape = Poly(face)

    def lay(L):
        Poly(top).draw(L, fill=STONE_LIT)
        shape.draw(L, fill=STONE)

        def courses(C):
            for k in range(1, 4):
                y = hy - h * 0.5 + h * k / 4.0
                C.line(_rot([(hx - w - 6, y + 6), (hx + w + 6, y - 6)], hx, hy, -14), fill=mix(STONE_INK, STONE, 0.6), width=0.8)
                for j in range(-3, 4):
                    x = hx + j * 22 + (11 if k % 2 else 0)
                    C.line(_rot([(x, y - h / 4.0), (x, y)], hx, hy, -14), fill=mix(STONE_INK, STONE, 0.66), width=0.7)
            lan = Poly(_rot([(hx - 8, hy + 18), (hx - 8, hy - 6)] + arc_pts(hx, hy - 6, 8, 12, 180, 360, 8) + [(hx + 8, hy + 18)], hx, hy, -14))
            lan.draw(C, fill=GLASS)
            C.line(_rot([(hx, hy + 18), (hx, hy - 16)], hx, hy, -14), fill=STONE_DEEP, width=1.3)
            Poly(_rot([(hx - 6.5, hy + 16), (hx - 6.5, hy - 4), (hx - 1.5, hy - 12), (hx - 1.5, hy + 16)], hx, hy, -14)).draw(C, fill=GLASS_LIT)
            lan.draw(C, fill=None, outline=STONE_INK, width=1.3)
            # the gilt string course across it
            C.line(_rot([(hx - w - 6, hy + 24), (hx + w + 6, hy + 12)], hx, hy, -14), fill=GILT_DEEP, width=3.2)
            C.line(_rot([(hx - w - 6, hy + 23), (hx + w + 6, hy + 11)], hx, hy, -14), fill=GILT, width=1.6)
        clipped(L, shape, courses)
        M = L.sub()
        shape.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (14.0, 4.0), (4.0, 2.0), shade_rgb=(196, 186, 226), core_rgb=(196, 188, 228), reflect_rgb=(40, 70, 96),
                   lit_rgb=(40, 36, 28))
        band(L, M, (0.0, 1.0), 5.0, (190, 236, 255, 170))
    done(d, lay, rim=0, deep=0, lw=1.5, line=STONE_INK)
    for (u, v, s, a) in ((-46, -40, 9, 30), (50, -66, 7, 120), (36, 30, 8, 70), (-40, 26, 6, 200)):
        _block(d, hx + u, hy + v, s, a)
    if g is not None:
        over(g, Poly(_rot([(hx - 7, hy + 17), (hx - 7, hy - 6), (hx, hy - 17), (hx + 7, hy - 6), (hx + 7, hy + 17)], hx, hy, -14)), VIOLET + (190,))


@landmark("spell_desk", size=(140, 168), anchor=(70, 146), cells=rect(2, 2),
          glow=dict(period=1500, lo=0.5, hi=1.0),
          lights=[dict(x=-20, y=-6, w=110, rgb=(1.0, 0.8, 0.45), a=0.3, mode="flicker")],
          emit=[dict(x=-22, y=-96, sx=24, sy=16, kind="petals", rate=1.2, rgb=(0.96, 0.93, 0.85))])
def spell_desk(d, g, m):
    """The mage's writing desk, thrown out of the tower and hanging tipped over a heap of their books and a broken chair:
    their spellbook still open on it, its ink pot spilling in an arc that never lands, a quill, the candle still burning,
    its pages blowing off it."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 2, 34, 15, 80)
    # the heap under it: books tumbled on the ground, a chair on its side
    for (k, (u, v)) in enumerate(((-0.9, -0.3), (-0.2, -1.0), (0.0, 0.1), (-1.1, -1.1), (-0.5, -0.6))):
        px, py = m.at(-0.5 + u + 0.5, -0.5 + v + 0.5, 3 + 4 * (k % 2))
        col = SPINES[k % len(SPINES)]
        body = Poly(_rot([(px - 9, py - 3), (px + 9, py - 3), (px + 9, py + 3), (px - 9, py + 3)], px, py, 40 * _h(k, 2) - 20))
        cel(d, body, col, sh=(0.0, 1.6), tone=shade(col, 0.9), lw=1.0)
        d.line(_rot([(px - 8, py - 3.8), (px + 8, py - 3.8)], px, py, 40 * _h(k, 2) - 20), fill=PAGE, width=1.2)
    chx, chy = m.at(-1.2, 0.0)
    for (a, b) in (((chx - 10, chy - 2), (chx + 6, chy - 10)), ((chx - 6, chy + 2), (chx + 10, chy - 6)),
                   ((chx - 10, chy - 2), (chx - 6, chy + 2)), ((chx + 6, chy - 10), (chx + 4, chy - 22))):
        stroke(d, [a, b], 3.2, WOOD_DEEP)
        stroke(d, [a, b], 1.8, WOOD)
    if g is not None:
        over(g, Ell(cx, cy, 24, 10), CYAN + (70,))
    # the desk, tipped: its top and its front, two legs, a drawer hanging open
    hx, hy, tilt = cx - 4, cy - 80, 16
    top = _rot([(hx - 40, hy), (hx + 4, hy - 20), (hx + 46, hy - 4), (hx + 2, hy + 16)], hx, hy, tilt)
    front = _rot([(hx - 40, hy), (hx + 2, hy + 16), (hx + 2, hy + 30), (hx - 40, hy + 14)], hx, hy, tilt)
    side = _rot([(hx + 2, hy + 16), (hx + 46, hy - 4), (hx + 46, hy + 10), (hx + 2, hy + 30)], hx, hy, tilt)

    def desk(L):
        for (a, b) in (((hx - 36, hy + 14), (hx - 40, hy + 46)), ((hx - 2, hy + 30), (hx - 4, hy + 60)), ((hx + 42, hy + 10), (hx + 46, hy + 38))):
            stroke(L, _rot([a, b], hx, hy, tilt), 4.6, WOOD_SHADE)
        Poly(front).draw(L, fill=WOOD)
        Poly(side).draw(L, fill=WOOD_SHADE)
        Poly(top).draw(L, fill=WOOD_LIT)
        dr = _rot([(hx - 30, hy + 16), (hx - 8, hy + 26), (hx - 6, hy + 34), (hx - 28, hy + 24)], hx, hy, tilt)
        Poly(dr).draw(L, fill=WOOD_DEEP)
        Ell(*_rot([(hx - 18, hy + 23)], hx, hy, tilt)[0], 1.6, 1.6).draw(L, fill=GILT)
    done(d, desk, rim=1.2, rim_k=1.0, deep=1.6, deep_k=0.8, lw=1.4, line=WOOD_DEEP)
    # the spellbook open on it, its pages lit with runes; the ink spilling from its pot in an arc; the quill; the candle
    bx, by = _rot([(hx + 2, hy - 2)], hx, hy, tilt)[0]
    pages = Poly(_rot([(bx - 22, by - 2), (bx, by - 12), (bx + 22, by - 4), (bx, by + 6)], bx, by, 0))
    Poly([(px, py + 3) for (px, py) in pages.pts]).draw(d, fill=(120, 40, 60), outline=(70, 20, 40), width=1.0)
    pages.draw(d, fill=PAGE, outline=mix(INK_BLACK, PAGE, 0.4), width=1.0)
    d.line([(bx, by - 12), (bx, by + 6)], fill=PAGE_SHADE, width=1.0)
    for k in range(3):
        d.line([(bx - 18 + k * 2, by - 2 - k * 3), (bx - 6 + k * 2, by - 8 - k * 3)], fill=CYAN_DEEP, width=0.8)
        d.line([(bx + 4 + k * 2, by - 6 + k * 2.5), (bx + 16 + k * 2, by - 2 + k * 2.5)], fill=CYAN_DEEP, width=0.8)
    px, py = _rot([(hx + 30, hy - 6)], hx, hy, tilt)[0]
    cel(d, Ell(px, py - 4, 5, 5.6), (40, 40, 70), sh=(1.6, 1.0), lw=1.0)
    arc = bez((px + 4, py - 6), (px + 22, py - 18), (px + 30, py + 8), 10)
    stroke(d, arc, 2.4, INK_BLACK)
    stroke(d, arc[:5], 0.8, (90, 90, 150))
    for (k, (u, v)) in enumerate(((33, 18), (30, 26), (35, 32))):
        Ell(px + u, py + v, 2.2 - k * 0.4, 2.6 - k * 0.4).draw(d, fill=INK_BLACK)
    d.line([(px - 2, py - 8), (px - 14, py - 34)], fill=(240, 236, 226), width=1.6)
    Poly([(px - 8, py - 20), (px - 14, py - 34), (px - 4, py - 22)]).draw(d, fill=(220, 214, 236), outline=(120, 110, 150), width=0.6)
    qx, qy = _rot([(hx - 30, hy - 2)], hx, hy, tilt)[0]
    cel(d, RRect(qx - 3, qy - 18, qx + 3, qy, 1.2), CANDLE, sh=(1.4, 0.0), tone=shade(CANDLE, 0.6), lw=0.9)
    Poly([(qx - 3.4, qy - 1), (qx + 3.4, qy - 1), (qx + 4.4, qy + 2), (qx - 4.4, qy + 2)]).draw(d, fill=GILT, outline=GILT_DEEP, width=0.7)
    Poly([(qx, qy - 30), (qx + 3, qy - 22), (qx, qy - 19), (qx - 3, qy - 22)]).draw(d, fill=FLAME, outline=(200, 120, 40), width=0.6)
    for (u, v, s_, a_) in ((-48, -36, 4.6, 30), (34, -54, 4.2, -20), (52, -22, 4.0, 60)):
        _page(d, hx + u, hy + v, s_, a_)
    if g is not None:
        glow_dot(g, qx, qy - 24, 16, FLAME, (255, 250, 220))
        over(g, pages, CYAN + (110,))
        for k in range(3):
            g.line([(bx - 18 + k * 2, by - 2 - k * 3), (bx - 6 + k * 2, by - 8 - k * 3)], fill=CYAN_PALE + (255,), width=1.0)


# -- The Stacks ------------------------------------------------------------------------------------------------------
#
# A canyon of shelves: bookcases five people tall standing in a row along x (each a bay `SHELF_LEN` cells long and a
# cell deep, its books on its +y face, the face the camera sees), the canyon's way along their feet; on its near side
# bookcases fallen on their backs with their books spilt. Books fly off the tall ones over the way, as the Living Tomes
# of the library's ruins do.

SHELF_LEN = 5           # a bay of shelves, cells along x
SHELF_TOP = 214.0       # its top, under the cornice
CORNICE = 14.0
ROWS = (8, 34, 60, 86, 112, 138, 164, 190)        # its shelves' boards, units up


def _books(L, m, y, x0, x1, zb, zh, seed, gaps=0.12, lean=True):
    """A row of books standing on a board at `zb` along the face y (cells x0 to x1), up to `zh` tall: each a spine of
    its own colour and height, a gilt band or two, here and there one leaning, a gap."""
    u = x0
    k = 0
    while u < x1 - 0.06:
        w = 0.09 + 0.08 * _h(seed + k, 1)
        if _h(seed, k) < gaps:
            u += w * 1.4
            k += 1
            continue
        if u + w > x1:
            break
        h = zh * (0.62 + 0.36 * _h(k, seed + 2))
        col = SPINES[int(_h(k * 3, seed) * len(SPINES))]
        col = mix(col, lit(col, 0.6), 0.25 * _h(seed, k * 5))
        lean_ = (6.0 if (lean and _h(k + 7, seed) < 0.07) else 0.0)
        a, b = m.at(u, y, zb), m.at(u + w, y, zb)
        c, e = m.at(u + w, y, zb + h), m.at(u, y, zb + h)
        if lean_:
            c, e = (c[0] + lean_, c[1] + 1.5), (e[0] + lean_, e[1] + 1.5)
        spine = Poly([a, b, c, e])
        spine.draw(L, fill=col)
        # its shade down its right edge, a gilt band near its top and its foot, its title's mark
        Poly([b, (b[0] - 1.0, b[1]), (c[0] - 1.0, c[1]), c]).draw(L, fill=shade(col, 0.9))
        for t in (0.16, 0.82):
            p0 = (a[0] + (e[0] - a[0]) * t, a[1] + (e[1] - a[1]) * t)
            p1 = (b[0] + (c[0] - b[0]) * t, b[1] + (c[1] - b[1]) * t)
            L.line([p0, p1], fill=GILT if _h(k, 9) < 0.7 else PAGE, width=0.9)
        L.line([a, b, c, e, a], fill=ink(col), width=0.6)
        u += w
        k += 1


def _shelf(d, m, x0, x1, y0, y1, seed, spilled=(), ladder=None):
    """A bookcase standing on the ground from cell-corner (x0, y0) to (x1, y1), its face along y1 full of books on
    eight boards, its end along x1 in the wood's shade, a carved cornice with a gilt crest; `spilled`, the boards whose
    books have burst out (their row empty but for a few); `ladder`, where along it the library's ladder hangs (x)."""
    z1 = SHELF_TOP

    def carcass(L):
        tp, lf, rf = box(L, m, x0, y0, x1, y1, 0, z1, WOOD, top=WOOD_LIT, right=WOOD_SHADE, line=False)
        # the recess the books stand in, the boards across it, the uprights between the bays
        inner = Poly([m.at(x0 + 0.12, y1, 6), m.at(x1 - 0.12, y1, 6), m.at(x1 - 0.12, y1, z1 - 6), m.at(x0 + 0.12, y1, z1 - 6)])
        inner.draw(L, fill=WOOD_INSIDE)
        for i, zb in enumerate(ROWS):
            if i in spilled:
                _books(L, m, y1, x0 + 0.14, x1 - 0.14, zb + 3, 20, seed * 7 + i, gaps=0.7)
            else:
                _books(L, m, y1, x0 + 0.14, x1 - 0.14, zb + 3, 21, seed * 7 + i)
            L.line([m.at(x0 + 0.1, y1, zb + 2), m.at(x1 - 0.1, y1, zb + 2)], fill=WOOD_SHADE, width=3.0)
            L.line([m.at(x0 + 0.1, y1, zb + 3.2), m.at(x1 - 0.1, y1, zb + 3.2)], fill=WOOD_LIT, width=1.0)
        for xx in [x0 + (x1 - x0) * k / 2.0 for k in range(3)]:
            xx = min(max(xx, x0 + 0.06), x1 - 0.06)
            stroke(L, [m.at(xx, y1, 0), m.at(xx, y1, z1)], 4.2, WOOD_SHADE)
            stroke(L, [m.at(xx - 0.02, y1, 0), m.at(xx - 0.02, y1, z1)], 2.0, WOOD)
        # its plinth, and the grain of its end
        Poly([m.at(x0, y1, 0), m.at(x1, y1, 0), m.at(x1, y1, 7), m.at(x0, y1, 7)]).draw(L, fill=WOOD_SHADE)
        for k in range(1, 6):
            L.line([m.at(x1, y0 + (y1 - y0) * k / 6.0, 4), m.at(x1, y0 + (y1 - y0) * k / 6.0, z1 - 4)], fill=WOOD_DEEP, width=0.5)
        # the cornice: a step out at the top, a gilt crest (an open book under a star) in its middle
        box(L, m, x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, z1, z1 + CORNICE, WOOD, top=WOOD_LIT, right=WOOD_SHADE, line=False)
        L.line([m.at(x0 - 0.12, y1 + 0.12, z1 + 4), m.at(x1 + 0.12, y1 + 0.12, z1 + 4)], fill=GILT_DEEP, width=1.6)
        L.line([m.at(x0 - 0.12, y1 + 0.12, z1 + 5.2), m.at(x1 + 0.12, y1 + 0.12, z1 + 5.2)], fill=GILT, width=0.8)
        M = L.sub()
        for f in (tp, lf, rf):
            f.draw(M, fill=(255, 255, 255))
        band(L, mask_of(L, [rf]), (0.9, 0.5), 6.0, WOOD_DEEP + (255,))
    done(d, carcass, rim=0, deep=0, lw=1.6, line=WOOD_DEEP)
    # the crest
    cx_, cy_ = m.at((x0 + x1) / 2.0, y1 + 0.12, z1 + CORNICE * 0.5)
    cel(d, Poly([(cx_ - 9, cy_ + 2), (cx_, cy_ - 2), (cx_ + 9, cy_ + 6), (cx_, cy_ + 9)]), GILT, sh=(0.0, 1.6), tone=GILT_DEEP, lw=1.0,
        line_color=(110, 70, 30))
    Poly([(cx_, cy_ - 15), (cx_ + 2, cy_ - 9), (cx_ + 7, cy_ - 9), (cx_ + 3, cy_ - 6), (cx_ + 5, cy_ - 1), (cx_, cy_ - 4),
          (cx_ - 5, cy_ - 1), (cx_ - 3, cy_ - 6), (cx_ - 7, cy_ - 9), (cx_ - 2, cy_ - 9)]).draw(d, fill=GILT_LIT, outline=(110, 70, 30), width=0.8)
    if ladder is not None:
        # the library's ladder hung from a rail under the cornice, its foot on wheels at the shelf's foot
        lx = ladder
        rail = [m.at(x0 + 0.1, y1 + 0.2, z1 - 4), m.at(x1 - 0.1, y1 + 0.2, z1 - 4)]
        stroke(d, rail, 2.6, (110, 70, 30))
        stroke(d, rail, 1.2, GILT)
        for du in (-0.28, 0.28):
            a, b = m.at(lx + du, y1 + 0.42, 4), m.at(lx + du * 0.7, y1 + 0.22, z1 - 4)
            stroke(d, [a, b], 3.6, WOOD_DEEP)
            stroke(d, [a, b], 2.0, WOOD_LIT)
            Ell(a[0], a[1] + 1, 2.2, 2.2).draw(d, fill=GILT_DEEP)
        for k in range(1, 15):
            t = k / 15.0
            p0 = m.at(lx - 0.28 + 0.084 * t, y1 + 0.42 - 0.2 * t, 4 + (z1 - 8) * t)
            p1 = m.at(lx + 0.28 - 0.084 * t, y1 + 0.42 - 0.2 * t, 4 + (z1 - 8) * t)
            d.line([p0, p1], fill=WOOD_LIT, width=1.4)


def _books_flying(d, m, at, seed):
    """Books flying off a bookcase over the way: [(x, y, z) in cells from the anchor and units up]."""
    for (k, (x, y, z)) in enumerate(at):
        px, py = m.at(x, y, z)
        col = SPINES[int(_h(seed, k) * len(SPINES))]
        _flying_book(d, px, py, 13 + 4 * _h(k, seed), 40 * _h(seed + 1, k) - 20, col, open_=0.3 + 0.6 * _h(k, seed + 3))


@landmark("stacks_shelf", size=(236, 304), anchor=(178, 292), cells=rect(SHELF_LEN, 1),
          lights=[dict(x=-50, y=-4, w=150, rgb=(1.0, 0.78, 0.45), a=0.22, mode="flicker")],
          emit=[dict(x=-50, y=-226, sx=50, sy=8, kind="petals", rate=1.0, rgb=(0.96, 0.93, 0.85))])
def stacks_shelf(d, g, m):
    """A bookcase of the Stacks: five people tall and five cells long, eight boards of books in every colour, its
    cornice carved with a gilt crest, the library's ladder hung from its rail; books flying off its top boards out over
    the way in front of it, loose pages drifting down."""
    x0, y0, x1, y1 = -SHELF_LEN + 0.5, -0.5, 0.5, 0.5
    pool(d, *m.at(-2.0, 0.6), 60, 12, 70)
    _shelf(d, m, x0, x1, y0, y1, 3, spilled=(6,), ladder=-3.2)
    _books_flying(d, m, ((-1.6, 2.4, 150), (-3.4, 3.2, 196), (-0.4, 3.6, 120)), 11)


@landmark("stacks_shelf_spill", size=(236, 304), anchor=(178, 292), cells=rect(SHELF_LEN, 2),
          lights=[dict(x=-40, y=-4, w=150, rgb=(1.0, 0.78, 0.45), a=0.22, mode="flicker")],
          emit=[dict(x=-60, y=-180, sx=50, sy=30, kind="petals", rate=1.6, rgb=(0.96, 0.93, 0.85))])
def stacks_shelf_spill(d, g, m):
    """A bookcase of the Stacks whose books have burst out: three of its boards empty, its books pouring down its face
    into a heap at its foot, and the ones that got away flying off over the way, their covers beating."""
    x0, y0, x1, y1 = -SHELF_LEN + 0.5, -1.5, 0.5, -0.5
    pool(d, *m.at(-2.0, 0.2), 64, 16, 70)
    _shelf(d, m, x0, x1, y0, y1, 8, spilled=(3, 4, 5))
    # the cascade: books tumbling down its face from the burst boards to the heap
    for k in range(16):
        t = k / 15.0
        u = -3.4 + 1.6 * t + 0.4 * (_h(k, 4) - 0.5)
        z = 150 - 140 * t + 8 * (_h(k, 5) - 0.5)
        px, py = m.at(u, -0.3 + 0.3 * t, z)
        col = SPINES[int(_h(k, 6) * len(SPINES))]
        a = 360 * _h(k, 7)
        body = Poly(_rot([(px - 6, py - 2.6), (px + 6, py - 2.6), (px + 6, py + 2.6), (px - 6, py + 2.6)], px, py, a))
        cel(d, body, col, sh=(0.0, 1.2), tone=shade(col, 0.9), lw=0.9)
    # the heap in front of it, inside its footing's front row
    for k in range(22):
        u = -4.2 + 4.4 * _h(k, 11)
        v = -0.2 + 0.55 * _h(k, 12)
        hz = 2 + 16 * (1.0 - abs(u + 2.0) / 2.4) * _h(k, 13)
        px, py = m.at(u, v, max(2.0, hz))
        col = SPINES[int(_h(k, 14) * len(SPINES))]
        a = 50 * _h(k, 15) - 25
        body = Poly(_rot([(px - 8, py - 3), (px + 8, py - 3), (px + 8, py + 3), (px - 8, py + 3)], px, py, a))
        cel(d, body, col, sh=(0.0, 1.4), tone=shade(col, 0.9), lw=0.9)
        d.line(_rot([(px - 7, py - 3.6), (px + 7, py - 3.6)], px, py, a), fill=PAGE, width=1.1)
    _books_flying(d, m, ((-2.6, 2.0, 136), (-1.2, 3.0, 176), (-4.0, 2.8, 110), (0.2, 2.4, 200)), 17)


@landmark("stacks_heap", size=(220, 128), anchor=(170, 112), cells=rect(SHELF_LEN, 2))
def stacks_heap(d, g, m):
    """A bookcase of the Stacks fallen on its back along the canyon's near side, its boards up like a ladder laid flat and
    its books spilt in them and round it; a reading lamp knocked over, its glass cracked."""
    pool(d, *m.at(-2.0, -0.5), 70, 22, 70)
    x0, y0, x1, y1 = -SHELF_LEN + 0.6, -1.4, 0.4, 0.3

    def fallen(L):
        box(L, m, x0, y0, x1, y1, 0, 18, WOOD, top=WOOD_INSIDE, right=WOOD_SHADE, line=False)
        # its boards, now upright across it, and the books lying in its bays
        for k in range(1, 8):
            xx = x0 + (x1 - x0) * k / 8.0
            stroke(L, [m.at(xx, y0 + 0.08, 18), m.at(xx, y1 - 0.08, 18)], 3.0, WOOD_LIT)
        for k in range(8):
            for j in range(3):
                u = x0 + (x1 - x0) * (k + 0.2 + 0.3 * j) / 8.0
                v = y0 + 0.3 + (y1 - y0 - 0.6) * _h(k, j)
                px, py = m.at(u, v, 20)
                col = SPINES[int(_h(k * 3 + j, 2) * len(SPINES))]
                Poly(_rot([(px - 2.6, py - 6), (px + 2.6, py - 6), (px + 2.6, py + 6), (px - 2.6, py + 6)], px, py, 60 + 20 * _h(j, k))).draw(
                    L, fill=col, outline=ink(col), width=0.6)
        band(L, mask_of(L, [Poly([m.at(x0, y1, 0), m.at(x1, y1, 0), m.at(x1, y1, 18), m.at(x0, y1, 18)])]), (0.0, 1.0), 3.0,
             WOOD_DEEP + (255,))
    done(d, fallen, rim=1.2, rim_k=1.0, deep=1.6, deep_k=0.8, lw=1.5, line=WOOD_DEEP)
    # books spilt round it, on its footing
    for k in range(14):
        u = x0 + 0.2 + (x1 - x0 - 0.4) * _h(k, 21)
        v = y1 - 0.05 + 0.15 * _h(k, 22)
        px, py = m.at(u, v, 20 + 6 * _h(k, 23))
        col = SPINES[int(_h(k, 24) * len(SPINES))]
        a = 60 * _h(k, 25) - 30
        body = Poly(_rot([(px - 7, py - 2.6), (px + 7, py - 2.6), (px + 7, py + 2.6), (px - 7, py + 2.6)], px, py, a))
        cel(d, body, col, sh=(0.0, 1.2), tone=shade(col, 0.9), lw=0.9)
        d.line(_rot([(px - 6, py - 3.2), (px + 6, py - 3.2)], px, py, a), fill=PAGE, width=1.0)
    # the lamp knocked over on it, its brass and its cracked glass
    lx, ly = m.at(-1.0, -0.4, 24)
    cel(d, Poly([(lx - 10, ly - 4), (lx + 6, ly - 12), (lx + 12, ly - 4), (lx - 4, ly + 4)]), (200, 232, 236), sh=(2.0, 1.0),
        tone=(150, 186, 200), lw=1.0, line_color=(80, 100, 120))
    d.line([(lx - 4, ly - 6), (lx + 2, ly - 2), (lx + 4, ly - 8)], fill=(80, 100, 120), width=0.7)
    cel(d, Ell(lx + 13, ly - 6, 5, 4), GILT, sh=(1.6, 1.0), tone=GILT_DEEP, lw=1.0, line_color=(110, 70, 30))
    for (u, v, s_, a_) in ((-3.6, -0.2, 4.2, 30), (-0.8, 0.2, 4.0, -40), (-2.4, -1.2, 3.8, 70)):
        _page(d, *m.at(u, v, 22), s_, a_)


@landmark("stacks_lectern", size=(196, 214), anchor=(98, 194), cells=rect(3, 3),
          glow=dict(period=3000, lo=0.45, hi=1.0),
          lights=[dict(x=0, y=-16, w=200, rgb=(0.55, 0.9, 1.0), a=0.38, mode="pulse"),
                  dict(x=-40, y=-10, w=90, rgb=(1.0, 0.78, 0.45), a=0.28, mode="flicker")],
          emit=[dict(x=0, y=-110, sx=34, sy=20, kind="motes", rate=3, rgb=(0.7, 0.95, 1.0))])
def stacks_lectern(d, g, m):
    """The great lectern at the Stacks' end: a reading desk of carved wood on a dais of the library's stone, and open on
    it a book as wide as a door, its pages lit with runes that lift off them; a candelabrum at each of the dais's front
    corners, and books circling over it as if called."""
    cx, cy = m.at(-1, -1)
    pool(d, cx + 4, cy + 2, 70, 32, 80)
    # the dais: two steps of pale stone
    box(d, m, -2.45, -2.45, 0.45, 0.45, 0, 8, STONE, top=STONE_LIT, right=STONE_SHADE, lw=1.4)
    box(d, m, -1.95, -1.95, -0.05, -0.05, 8, 15, STONE, top=STONE_LIT, right=STONE_SHADE, lw=1.3)
    fy = cy - 15
    # the lectern: a broad carved foot, a stout post with gilt bands, the desk sloping toward us, its edge gilt
    def stand(L):
        Poly([(cx - 22, fy), (cx + 22, fy), (cx + 16, fy - 9), (cx - 16, fy - 9)]).draw(L, fill=WOOD)
        Poly([(cx - 9, fy - 9), (cx + 9, fy - 9), (cx + 7, fy - 56), (cx - 7, fy - 56)]).draw(L, fill=WOOD)
        Poly([(cx + 3, fy - 9), (cx + 9, fy - 9), (cx + 7, fy - 56), (cx + 2, fy - 56)]).draw(L, fill=WOOD_SHADE)
        for z in (14, 30, 48):
            L.line([(cx - 8, fy - z), (cx + 8, fy - z)], fill=GILT_DEEP, width=2.6)
            L.line([(cx - 8, fy - z - 1), (cx + 2, fy - z - 1)], fill=GILT, width=1.0)
        Poly([(cx - 54, fy - 52), (cx + 54, fy - 52), (cx + 44, fy - 80), (cx - 44, fy - 80)]).draw(L, fill=WOOD_SHADE)
        Poly([(cx - 54, fy - 52), (cx + 54, fy - 52), (cx + 54, fy - 57), (cx - 54, fy - 57)]).draw(L, fill=WOOD)
        L.line([(cx - 54, fy - 52), (cx + 54, fy - 52)], fill=GILT, width=1.4)
    done(d, stand, rim=1.2, rim_k=1.0, deep=1.6, deep_k=0.8, lw=1.6, line=WOOD_DEEP)
    # the great book, open on it: its covers, its pages curling up from the spine, lines of runes on them
    bx, by = cx, fy - 70
    for sd in (-1, 1):
        cover = Poly([(bx, by + 6), (bx + sd * 56, by + 3), (bx + sd * 52, by - 22), (bx, by - 18)])
        cover.draw(d, fill=(116, 40, 64), outline=(64, 20, 38), width=1.4)
        leaf = Poly([(bx, by + 2), (bx + sd * 51, by)] + [(bx + sd * (51 - 2 * k), by - 22 * k / 6.0 - 4 * math.sin(k / 6.0 * math.pi))
                                                        for k in range(7)] + [(bx, by - 21)])
        cel(d, leaf, PAGE, sh=(sd * 4.0, 0.0), tone=PAGE_SHADE, lw=1.1, line_color=mix(INK_BLACK, PAGE, 0.4))
        for k in range(5):
            y_ = by - 4 - k * 3.6
            d.line([(bx + sd * 7, y_ - 0.4 * sd), (bx + sd * 42, y_ - 1.6 * sd)], fill=CYAN_DEEP, width=1.0)
    d.line([(bx, by + 3), (bx, by - 22)], fill=PAGE_SHADE, width=1.6)
    # a ribbon marker hanging off it, a quill in its pot on the desk's corner
    d.line([(bx + 2, by + 4), (bx + 5, by + 20), (bx + 2, by + 27)], fill=(200, 50, 70), width=2.0)
    cel(d, Ell(cx + 44, fy - 58, 4.6, 4.6), (40, 40, 70), sh=(1.4, 1.0), lw=0.9)
    d.line([(cx + 44, fy - 60), (cx + 56, fy - 90)], fill=(240, 236, 226), width=1.8)
    Poly([(cx + 51, fy - 76), (cx + 56, fy - 90), (cx + 58, fy - 78)]).draw(d, fill=(220, 214, 236), outline=(120, 110, 150), width=0.6)
    # a candelabrum of three candles at each of the dais's front corners
    for (u, v) in ((-2.1, 0.1), (0.1, -2.1)):
        px, py = m.at(u, v, 8)
        stroke(d, [(px, py), (px, py - 34)], 3.4, (110, 70, 30))
        stroke(d, [(px, py), (px, py - 34)], 1.6, GILT)
        Ell(px, py, 6, 2.6).draw(d, fill=GILT, outline=(110, 70, 30), width=1)
        d.line(arc_pts(px, py - 34, 9, 6, 0, 180, 8), fill=(110, 70, 30), width=3.0)
        d.line(arc_pts(px, py - 34, 9, 6, 0, 180, 8), fill=GILT, width=1.4)
        for du in (-9, 0, 9):
            hz = 40 if du else 46
            cel(d, RRect(px + du - 2.4, py - hz - 12, px + du + 2.4, py - hz + 1, 1.0), CANDLE, sh=(1.2, 0.0), tone=shade(CANDLE, 0.6), lw=0.8)
            Poly([(px + du, py - hz - 20), (px + du + 2.6, py - hz - 14), (px + du, py - hz - 12), (px + du - 2.6, py - hz - 14)]).draw(
                d, fill=FLAME, outline=(200, 120, 40), width=0.5)
    # books circling over it
    for k in range(5):
        a = math.radians(-160 + k * 72)
        px, py = bx + 70 * math.cos(a), by - 56 + 20 * math.sin(a)
        _flying_book(d, px, py, 12, 25 * math.sin(a), SPINES[(k * 3) % len(SPINES)], open_=0.3 + 0.15 * k)
    if g is not None:
        # its pages lit, the runes lifting off them, the candles
        for sd in (-1, 1):
            over(g, Poly([(bx, by + 2), (bx + sd * 51, by), (bx + sd * 47, by - 22), (bx, by - 21)]), CYAN + (130,))
        glow_dot(g, bx, by - 10, 44, CYAN, CYAN_PALE)
        for k in range(8):
            gx, gy = bx - 36 + 72 * _h(k, 31), by - 30 - 40 * _h(k, 32)
            g.line([(gx - 3, gy), (gx, gy - 4), (gx + 3, gy)], fill=CYAN_PALE + (240,), width=1.3)
        for (u, v) in ((-2.1, 0.1), (0.1, -2.1)):
            px, py = m.at(u, v, 8)
            for du in (-9, 0, 9):
                hz = 40 if du else 46
                glow_dot(g, px + du, py - hz - 16, 9, FLAME, (255, 250, 220))
