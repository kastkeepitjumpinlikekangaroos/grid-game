"""The Shogunate's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Nine-Roof Pagoda, a pagoda of
vermilion nine roofs high on the shrine steps, its roofs of dark tile with their eaves turned up and a lantern hung
at every corner of every one, a bronze spire on its top, and beside it the temple's bell in its tower and the great
lanterns of bronze at its court's gate; and the Sea Gate, a torii of vermilion as tall as a tower standing in the sea
off the shrine steps' tip, a pier of red planks out to it and on under it, stone lanterns standing in the water along
the pier and the wedded rocks off it, roped together. The Shogunate is bright spring noon, where lights show little:
they are carried by vermilion against dark tile, green grass and blue sea, and what is lit in them (the lanterns) is
painted over (`blend="over"`)."""

import math

from PIL import Image, ImageChops  # noqa: F401

from generate_landmarks import (CELL_UNITS, Ell, Limb, Poly, RRect, arc_pts, band, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                done, glow_dot, glow_shape, hull, ink, landmark, lathe, light_mass, lit, mask_of, mix, over,
                                pool, rect, shade, solid, stroke, tint, tones, HW, HH)

CLEAR = (0, 0, 0, 0)

VERMILION = (217, 66, 43)        # the torii's and the bridges' (generate_tiles: Tile.Torii.color)
VERMILION_LIT = (240, 104, 70)
VERMILION_SHADE = (164, 42, 40)
VERMILION_DEEP = (104, 26, 34)
TORII_BLACK = (52, 44, 50)
TORII_BLACK_LIT = (92, 82, 92)
PLASTER = (243, 239, 230)        # the town's white walls
PLASTER_SHADE = (204, 200, 204)
TILE_LIT = (112, 132, 166)       # roof tiles: the town's blue-grey slate, a step darker for a temple's
TILE = (82, 98, 132)
TILE_SHADE = (60, 70, 102)
TILE_DEEP = (36, 40, 64)
ROOF_LIT = (136, 156, 196)       # a roof's face to the sun, its tiles' blue-grey lifted, and the face from it
ROOF_DARK = (50, 58, 92)
ROOF_BEVEL = (206, 220, 244)
BLOSSOM = (255, 186, 208)        # a cherry in bloom (the Shogunate's groves' trees)
BLOSSOM_LIT = (255, 228, 236)
BLOSSOM_SHADE = (226, 128, 166)
BARK = (110, 74, 70)
STONE_LIT = (222, 218, 208)      # the stone lanterns' and the flagstones' grey
STONE = (190, 186, 176)
STONE_SHADE = (150, 148, 150)
BRONZE_LIT = (246, 204, 112)
BRONZE = (206, 150, 64)
BRONZE_SHADE = (150, 98, 46)
BRONZE_DEEP = (94, 58, 34)
VERDIGRIS = (98, 168, 146)
GLOW_WARM = (255, 214, 140)      # a stone lantern's light (Tile.StoneLantern.color)
GLOW_CORE = (255, 248, 222)
LANTERN_RED = (226, 58, 46)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


# -- The Nine-Roof Pagoda ----------------------------------------------------------------------------------
#
# Nine roofs in the height the camera reaches (about 260 units over its foot) is a storey every eighteen units, and a
# pagoda's roofs reach out far past its storeys: drawn as the camera truly sees it from above, each roof hid the storey
# under the next and the nine stacked into one cone. So the tower over its platform is drawn as if seen from lower down
# (its depth `SQUASH` of the truth, the ground's own at its platform), the storeys between the roofs in sight.

PAGODA_AXIS = (-1.5, -1.5)     # its middle, from the anchor: a footing four cells square, the anchor its nearest corner
PLATFORM = 1.95                # the stone platform's half-side, in cells
PLAT_TOP = 8.0
EAVE0, STEP = 40.0, 17.0       # the first roof's eave, and each roof above it this much higher
ROOFS = 9
SQUASH = 0.32


def _a(k):
    """Roof k's half-side at its eave, in cells: each a little smaller than the one under it."""
    return 2.15 - 0.09 * k


def _b(k):
    """The half-side of the storey under roof k."""
    return 1.32 if k == 0 else 1.3 - 0.065 * k


def _q(h):
    return SQUASH if h > PLAT_TOP + 0.5 else 1.0


def _P(m, x, y, h):
    """A point of the tower `x`, `y` cells from its axis and `h` up, its depth squashed over the platform."""
    ax, ay = m.at(*PAGODA_AXIS)
    return (ax + (x - y) * HW, ay + (x + y) * HH * _q(h) - h)


def _storey(d, m, k, z0, z1):
    """The storey under roof k: a box of vermilion with white plaster between its posts, a railing round its foot,
    the shadow of the roof over it across its top; on the ground storey a door of studded boards in each face."""
    b = _b(k)
    ground = k == 0
    P = lambda x, y, h: _P(m, x, y, h)  # noqa: E731
    left = Poly([P(-b, b, z0), P(b, b, z0), P(b, b, z1), P(-b, b, z1)])
    right = Poly([P(b, b, z0), P(b, -b, z0), P(b, -b, z1), P(b, b, z1)])
    left.draw(d, fill=VERMILION)
    right.draw(d, fill=mix(VERMILION_SHADE, VERMILION_DEEP, 0.3))
    posts = 4 if ground else 3
    for face in ("L", "R"):
        for i in range(posts - 1):
            u0 = -b + 2 * b * (i + 0.2) / (posts - 1)
            u1 = -b + 2 * b * (i + 0.8) / (posts - 1)
            lo, hi = z0 + (5 if ground else 4), z1 - (6 if ground else 3)
            if hi <= lo:
                continue
            if face == "L":
                q = Poly([P(u0, b, lo), P(u1, b, lo), P(u1, b, hi), P(u0, b, hi)])
            else:
                q = Poly([P(b, -u0, lo), P(b, -u1, lo), P(b, -u1, hi), P(b, -u0, hi)])
            door = ground and i == (posts - 1) // 2
            col = ((150, 96, 62) if face == "L" else (104, 62, 48)) if door else (PLASTER if face == "L" else (178, 170, 190))
            q.draw(d, fill=col)
            if door:
                for (uu, zz) in ((0.3, 0.3), (0.7, 0.3), (0.3, 0.62), (0.7, 0.62)):
                    u = u0 + (u1 - u0) * uu
                    zp = lo + (hi - lo) * zz
                    p = P(u, b, zp) if face == "L" else P(b, -u, zp)
                    Ell(p[0], p[1], 1.0, 1.0).draw(d, fill=BRONZE_LIT)
                mid = (u0 + u1) / 2
                d.line([P(mid, b, lo), P(mid, b, hi)] if face == "L" else [P(b, -mid, lo), P(b, -mid, hi)], fill=VERMILION_DEEP, width=0.8)
    # a railing round its foot (the balcony of the storey), the roof's shadow across its top
    if not ground:
        for (pts, col) in (([P(-b - 0.12, b + 0.12, z0 + 4), P(b + 0.12, b + 0.12, z0 + 4), P(b + 0.12, -b - 0.12, z0 + 4)], VERMILION_LIT),):
            d.line(pts, fill=VERMILION_DEEP, width=2.2)
            d.line(pts, fill=col, width=1.0)
    sh = 6.0 if ground else 4.0
    over(d, Poly([P(-b, b, z1 - sh), P(b, b, z1 - sh), P(b, -b, z1 - sh), P(b, -b, z1), P(b, b, z1), P(-b, b, z1)]), (40, 20, 40, 110))
    # its outline, and the post at its front corner
    Poly([P(-b, b, z0), P(b, b, z0), P(b, -b, z0), P(b, -b, z1), P(-b, b, z1)]).draw(d, fill=None, outline=VERMILION_DEEP, width=1.1)
    d.line([P(b, b, z0), P(b, b, z1)], fill=VERMILION_DEEP, width=0.9)


def _roof(d, g, m, k):
    """Roof k: its tiles from the eave up to the storey on it, the face to the light lit and the other in shade, its
    eave turned up at the corners, its fascia vermilion, its hips ridged, a lantern hung from each corner's tip. The
    top one is whole, a pyramid up to the spire's foot."""
    z = EAVE0 + STEP * k
    a = _a(k)
    top = k == ROOFS - 1
    b = 0.16 if top else _b(k + 1)
    rise = 18.0 if top else 4.0
    flick = 11.0 - 0.4 * k
    P = lambda x, y, h: _P(m, x, y, h)  # noqa: E731
    corners = {"F": (a, a), "R": (a, -a), "B": (-a, -a), "L": (-a, a)}
    tops = {"F": (b, b), "R": (b, -b), "B": (-b, -b), "L": (-b, b)}

    def eave(c0, c1, n=16):
        """The eave from corner c0 to c1: lowest in the middle of the edge, sweeping up toward each corner, and the
        corners reaching out past the square."""
        (x0, y0), (x1, y1) = corners[c0], corners[c1]
        pts = []
        for i in range(n + 1):
            t = i / float(n)
            w = abs(2 * t - 1) ** 2.6
            out = 1.0 + 0.12 * w ** 1.5
            pts.append(P((x0 + (x1 - x0) * t) * out, (y0 + (y1 - y0) * t) * out, z + flick * w))
        return pts

    faces = [("L", "F", ROOF_LIT), ("F", "R", ROOF_DARK)]
    if top:
        faces = [("R", "B", TILE), ("B", "L", ROOF_LIT)] + faces
    for (c0, c1, col) in faces:
        e = eave(c0, c1)
        Poly(e + [P(*tops[c1], z + rise), P(*tops[c0], z + rise)]).draw(d, fill=col)
        # the channels of the tiles, running up the slope
        for i in range(3, len(e) - 2, 3):
            t = i / float(len(e) - 1)
            tx = tops[c0][0] + (tops[c1][0] - tops[c0][0]) * t
            ty = tops[c0][1] + (tops[c1][1] - tops[c0][1]) * t
            d.line([e[i], P(tx, ty, z + rise)], fill=mix(col, TILE_DEEP, 0.3) if col != ROOF_DARK else mix(col, TILE, 0.4), width=0.9)
    # a bevel of the sun along the lit face's eave, and the shade deepening toward the dark face's far corner
    el = eave("L", "F")
    d.line([(x + 0.3, y - 1.4) for (x, y) in el[1:-1]], fill=ROOF_BEVEL, width=1.7)
    # the fascia under the front eaves: vermilion, lit on the left; the rafters' ends picked out on it
    fh = 3.6
    for (c0, c1, col) in (("L", "F", VERMILION), ("F", "R", mix(VERMILION_SHADE, VERMILION_DEEP, 0.35))):
        e = eave(c0, c1)
        Poly(e + [(x, y + fh) for (x, y) in e[::-1]]).draw(d, fill=col)
        d.line([(x, y + fh) for (x, y) in e], fill=VERMILION_DEEP, width=1.0)
        for (x, y) in e[1:-1:2]:
            Ell(x, y + fh * 0.5, 0.8, 0.8).draw(d, fill=(246, 222, 160))
    # the hips: ridges of capping tile from each corner up to the storey on it, an end tile curling up at the tip
    for c in ("L", "F", "R") + (("B",) if top else ()):
        (x0, y0), (x1, y1) = corners[c], tops[c]
        p0 = P(x0 * 1.12, y0 * 1.12, z + flick)
        p1 = P(x1, y1, z + rise)
        stroke(d, [p0, p1], 3.2, TILE_DEEP)
        stroke(d, [p0, p1], 1.7, TILE_LIT)
        cel(d, Poly([(p0[0] - 2.4, p0[1] + 1.5), (p0[0] + (-3 if c == "L" else 3 if c == "R" else 0), p0[1] - 5.5),
                     (p0[0] + 2.4, p0[1] + 1.5)]), TILE_SHADE, sh=None, lw=0.9, line_color=TILE_DEEP)
    out = eave("L", "F") + eave("F", "R")[1:]
    d.line(out, fill=TILE_DEEP, width=1.3)
    if top:
        d.line(eave("R", "B") + eave("B", "L")[1:], fill=TILE_DEEP, width=1.3)
    # a lantern at each corner's tip
    for c in ("L", "R", "F") + (("B",) if top else ()):
        x0, y0 = corners[c]
        tx, ty = P(x0 * 1.12, y0 * 1.12, z + flick)
        _corner_lantern(d, g, tx, ty + 1.5, 1.08 - 0.03 * k)


def _corner_lantern(d, g, x, y, s=1.0):
    """A lantern hung from a roof's corner: a short cord, a red paper lantern between black caps, its light on the
    glow."""
    stroke(d, [(x, y - 1), (x, y + 3.5 * s)], 0.9, TORII_BLACK)
    ly = y + 3.5 * s
    cel(d, RRect(x - 3.2 * s, ly + 1.2 * s, x + 3.2 * s, ly + 9.4 * s, 2.8 * s), LANTERN_RED, sh=(1.3 * s, 0.0), lw=0.8,
        line_color=VERMILION_DEEP)
    for yy in (ly + 0.4 * s, ly + 9.0 * s):
        Poly([(x - 2.3 * s, yy), (x + 2.3 * s, yy), (x + 2.3 * s, yy + 1.5 * s), (x - 2.3 * s, yy + 1.5 * s)]).draw(d, fill=TORII_BLACK)
    d.line([(x - 1.1 * s, ly + 3.2 * s), (x - 1.1 * s, ly + 7.6 * s)], fill=(255, 190, 150), width=0.9)
    if g is not None:
        glow_dot(g, x, ly + 5.3 * s, 6.5 * s, GLOW_WARM, GLOW_CORE)


def _spire(d, g, m, z0):
    """The spire on the top roof: a basin and a bowl of bronze, the nine rings on their mast, the water-flame gone
    green and the jewel on it; the bronze lit down its left and deep down its right."""
    x, y = _P(m, 0, 0, z0)
    cel(d, Poly([(x - 8, y + 2), (x + 8, y + 2), (x + 6.5, y - 4), (x - 6.5, y - 4)]), BRONZE, sh=(6.0, 0.0), tone=BRONZE_SHADE, lw=1.1,
        line_color=BRONZE_DEEP, hi=(2.0, 0.0), hi_tone=BRONZE_LIT)
    cel(d, Poly(arc_pts(x, y - 4, 6.8, 6.4, 180, 360, 12)), BRONZE, sh=(4.6, 0.0), tone=BRONZE_SHADE, lw=1.1,
        line_color=BRONZE_DEEP, hi=(1.6, 0.0), hi_tone=BRONZE_LIT)
    top = y - 42
    stroke(d, [(x, y - 8), (x, top)], 3.4, BRONZE_DEEP)
    stroke(d, [(x, y - 8), (x, top)], 2.0, BRONZE)
    for i in range(9):
        ry = y - 12 - i * 3.0
        r = 5.2 - i * 0.18
        Ell(x, ry + 0.9, r, r * 0.42).draw(d, fill=BRONZE_DEEP)
        Ell(x, ry, r, r * 0.42).draw(d, fill=BRONZE, outline=BRONZE_DEEP, width=0.7)
        Poly(arc_pts(x, ry, r, r * 0.42, 100, 260, 8)).draw(d, fill=BRONZE_LIT)
        Poly(arc_pts(x, ry, r, r * 0.42, -60, 60, 8)).draw(d, fill=BRONZE_SHADE)
    fy = y - 41
    flame = Poly([(x, fy + 4), (x - 6, fy + 1), (x - 8, fy - 5), (x - 5, fy - 4), (x - 6, fy - 10), (x - 2, fy - 7),
                  (x, fy - 14), (x + 2, fy - 7), (x + 6, fy - 10), (x + 5, fy - 4), (x + 8, fy - 5), (x + 6, fy + 1)])
    cel(d, flame, VERDIGRIS, sh=(3.0, 0.0), tone=(62, 124, 112), lw=1.0, line_color=(36, 80, 72), hi=(1.2, 0.0), hi_tone=(160, 220, 196))
    cel(d, Ell(x, fy - 15, 2.8, 2.8), BRONZE_LIT, sh=(1.0, 0.8), tone=BRONZE, lw=0.9, line_color=BRONZE_DEEP)
    cel(d, Poly([(x - 2.2, fy - 16), (x, fy - 22), (x + 2.2, fy - 16)]), BRONZE_LIT, sh=None, lw=0.8, line_color=BRONZE_DEEP)
    if g is not None:
        glow_dot(g, x - 1, fy - 16, 5.0, (255, 236, 170), (255, 255, 240))


def _platform(d, m):
    """The stone platform it stands on: two steps of dressed stone, each lit along its top's front edges and deep down
    its shaded face, a flight up the middle of each face we see."""
    cx, cy = PAGODA_AXIS
    for (h, z0, z1) in ((PLATFORM, 0, 5), (PLATFORM - 0.25, 5, PLAT_TOP)):
        def lay(L, h=h, z0=z0, z1=z1):
            tp, lf, rf = box(L, m, cx - h, cy - h, cx + h, cy + h, z0, z1, STONE, top=STONE_LIT, left=STONE, right=STONE_SHADE, line=False)
            L.line([m.at(cx - h, cy + h, z1), m.at(cx + h, cy + h, z1), m.at(cx + h, cy - h, z1)], fill=(246, 244, 238), width=1.5)
            band(L, mask_of(L, [rf]), (0.0, 1.0), 2.0, mix(STONE_SHADE, (110, 108, 124), 0.5) + (255,))
            for k in range(1, 6):
                L.line([m.at(cx - h + 2 * h * k / 6, cy + h, z0), m.at(cx - h + 2 * h * k / 6, cy + h, z1)], fill=mix(STONE, STONE_SHADE, 0.6), width=0.7)
                L.line([m.at(cx + h, cy + h - 2 * h * k / 6, z0), m.at(cx + h, cy + h - 2 * h * k / 6, z1)], fill=mix(STONE_SHADE, (110, 108, 124), 0.5),
                       width=0.7)
        done(d, lay, rim=0, deep=0, lw=1.3, line=ink(STONE_SHADE))
    for face in ("L", "R"):
        for s_ in range(3):
            zt = PLAT_TOP - s_ * 3.3
            w = 0.5
            out = PLATFORM - 0.25 + s_ * 0.3 + 0.3
            if face == "L":
                box(d, m, cx - w, cy + out - 0.3, cx + w, cy + out, 0, zt, STONE, top=STONE_LIT, right=STONE_SHADE, lw=0.9)
            else:
                box(d, m, cx + out - 0.3, cy - w, cx + out, cy + w, 0, zt, STONE, top=STONE_LIT, right=STONE_SHADE, lw=0.9)


def _cherry(d, m, x, y, z0):
    """A cherry in bloom growing at cell point (x, y) from `z0` up: a crooked trunk and its limbs, and the blossom on them
    in clumps, each lit on its upper left and deep pink underneath; petals fallen round its foot."""
    bx, by = m.at(x, y, z0)
    for (u, v) in ((-14, 4), (6, 7), (-4, 10), (12, 3), (-20, 8)):
        Ell(bx + u, by + v * 0.5, 1.6, 1.0).draw(d, fill=BLOSSOM)
    limbs = [[(bx, by), (bx - 3, by - 14), (bx + 1, by - 26), (bx - 4, by - 36)],
             [(bx - 2, by - 18), (bx - 14, by - 30), (bx - 24, by - 34)],
             [(bx + 0, by - 24), (bx + 12, by - 34), (bx + 18, by - 44)]]
    for i, lb in enumerate(limbs):
        cel(d, Limb(lb, [3.4 - i * 0.8] + [2.4 - i * 0.5] * (len(lb) - 2) + [1.0], cap=True, cap0=True), BARK, sh=(1.4, 0.0),
            tone=shade(BARK, 0.7), lw=1.0, line_color=ink(BARK))
    clumps = [(-23, -38, 13, 11), (-7, -44, 17, 12), (11, -48, 14, 11), (22, -38, 11, 9), (-17, -28, 12, 8), (3, -32, 13, 9), (-4, -54, 11, 8)]

    def lay(L):
        for (u, v, rx, ry) in clumps:
            Ell(bx + u, by + v, rx, ry).draw(L, fill=BLOSSOM)
        M = L.sub()
        for (u, v, rx, ry) in clumps:
            Ell(bx + u, by + v, rx, ry).draw(M, fill=(255, 255, 255))
        light_mass(L, M, (4.0, 5.0), (3.0, 3.0), shade_rgb=(236, 168, 196), core_rgb=(240, 196, 214), reflect_rgb=None, lit_rgb=(70, 60, 50))
        for (u, v, rx, ry) in clumps:
            for k in range(4):
                fx = bx + u + rx * (0.6 * _h(u, k) - 0.3)
                fy = by + v + ry * (0.5 * _h(k, v) - 0.25)
                Ell(fx, fy, 1.4, 1.1).draw(L, fill=BLOSSOM_LIT if k % 2 else (255, 248, 250))
    done(d, lay, rim=0, deep=0, lw=1.2, line=ink(BLOSSOM_SHADE))


@landmark("pagoda", size=(220, 304), anchor=(110, 288), cells=rect(4, 4),
          glow=dict(period=3200, lo=0.55, hi=1.0, blend="over"),
          lights=[dict(x=0, y=-120, w=260, rgb=(1.0, 0.8, 0.55), a=0.25, mode="pulse")],
          emit=[dict(x=0, y=-170, sx=90, sy=70, kind="petals", rate=2, rgb=(1.0, 0.78, 0.84))])
def pagoda(d, g, m):
    """The Nine-Roof Pagoda: a pagoda of vermilion and white on a platform of stone, nine roofs of dark tile one over
    the other, each a little smaller than the one under it, their eaves turned up at the corners and a red lantern hung
    at every corner of every one; a spire of bronze on its top, its nine rings on their mast, its water-flame gone
    green; a cherry in bloom grown at the platform's corner. Redrawn in the sprite quality pass (2026-12-11): each roof
    and storey lit on its left face and deep on its right, a bevel of the sun along each lit eave."""
    ax, ay = m.at(*PAGODA_AXIS)
    pool(d, ax + 12, ay + 6, 100, 42, 60)
    _platform(d, m)
    z0 = PLAT_TOP
    for k in range(ROOFS):
        z = EAVE0 + STEP * k
        _storey(d, m, k, z0, z + 1.5)
        _roof(d, g, m, k)
        z0 = z + 4.0
    _spire(d, g, m, EAVE0 + STEP * (ROOFS - 1) + 17.0)
    _cherry(d, m, -3.05, 0.05, PLAT_TOP)


# -- The pagoda's court: the bell in its tower, the great lanterns at the gate ----------------------------

def _hip_roof(d, m, cx, cy, z, a, rise, flick, ridge=0.0, col=TILE, lit_col=TILE_LIT, shade_col=TILE_SHADE, fascia=True):
    """A small hipped roof of tile over cell point (cx, cy): its eave `a` cells either way at height `z`, rising
    `rise` to a ridge `ridge` cells long along y (0: a point), its corners turned up by `flick`; a vermilion fascia."""
    def P(x, y, h):
        return m.at(cx + x, cy + y, h)
    corners = {"F": (a, a), "R": (a, -a), "B": (-a, -a), "L": (-a, a)}
    tops = {"F": (0, ridge), "R": (0, -ridge), "B": (0, -ridge), "L": (0, ridge)}

    def eave(c0, c1, n=12):
        (x0, y0), (x1, y1) = corners[c0], corners[c1]
        pts = []
        for i in range(n + 1):
            t = i / float(n)
            w = abs(2 * t - 1) ** 2.6
            out = 1.0 + 0.12 * w ** 1.5
            pts.append(P((x0 + (x1 - x0) * t) * out, (y0 + (y1 - y0) * t) * out, z + flick * w))
        return pts
    for (c0, c1, tone) in (("R", "B", col), ("B", "L", lit_col), ("L", "F", lit_col), ("F", "R", shade_col)):
        Poly(eave(c0, c1) + [P(*tops[c1], z + rise), P(*tops[c0], z + rise)]).draw(d, fill=tone)
    if lit_col == ROOF_LIT:
        for (c0, c1, tone) in (("L", "F", lit_col), ("F", "R", shade_col)):
            e = eave(c0, c1)
            for i in range(2, len(e) - 1, 2):
                t = i / float(len(e) - 1)
                tx = tops[c0][0] + (tops[c1][0] - tops[c0][0]) * t
                ty = tops[c0][1] + (tops[c1][1] - tops[c0][1]) * t
                d.line([e[i], P(tx, ty, z + rise)], fill=mix(tone, TILE_DEEP, 0.3) if tone == lit_col else mix(tone, TILE, 0.4), width=0.9)
        d.line([(x + 0.3, y - 1.4) for (x, y) in eave("L", "F")[1:-1]], fill=ROOF_BEVEL, width=1.6)
    if fascia:
        for (c0, c1, fc) in (("L", "F", VERMILION), ("F", "R", VERMILION_SHADE)):
            e = eave(c0, c1)
            Poly(e + [(x, y + 3.0) for (x, y) in e[::-1]]).draw(d, fill=fc)
            d.line([(x, y + 3.0) for (x, y) in e], fill=VERMILION_DEEP, width=0.9)
    for c in ("L", "F", "R"):
        (x0, y0), (x1, y1) = corners[c], tops[c]
        stroke(d, [P(x0 * 1.12, y0 * 1.12, z + flick), P(x1, y1, z + rise)], 2.6, TILE_DEEP)
        stroke(d, [P(x0 * 1.12, y0 * 1.12, z + flick), P(x1, y1, z + rise)], 1.3, lit_col)
    if ridge:
        stroke(d, [P(0, -ridge, z + rise), P(0, ridge, z + rise)], 3.4, TILE_DEEP)
        stroke(d, [P(0, -ridge, z + rise + 0.6), P(0, ridge, z + rise + 0.6)], 1.8, lit_col)
        for s in (-1, 1):
            x, y = P(0, s * ridge, z + rise)
            cel(d, Poly([(x - 2.6, y + 1.5), (x + s * -1.5, y - 6.5), (x + 2.6, y + 1.5)]), TILE_SHADE, sh=None, lw=0.9, line_color=TILE_DEEP)
    d.line(eave("R", "B") + eave("B", "L")[1:] + eave("L", "F")[1:] + eave("F", "R")[1:], fill=TILE_DEEP, width=1.2)


@landmark("pagoda_bell", size=(128, 150), anchor=(64, 132), cells=rect(2, 2),
          glow=dict(period=4400, lo=0.3, hi=0.9, blend="over"))
def pagoda_bell(d, g, m):
    """The temple's bell in its tower beside the pagoda: four vermilion posts on a stone base two cells square under a
    hipped roof of tile, and hung from its beam a great bell of bronze gone green in its folds, the log that strikes it
    slung on ropes beside it and the red and white rope that swings it hanging off it. Finished in the sprite quality
    pass (2026-12-11): the bronze a third in shade with a shine, lacquered posts, the roof lit on its left."""
    cx, cy = -0.5, -0.5
    x0, y0 = m.at(cx, cy)
    pool(d, x0 + 8, y0 + 4, 48, 20, 66)
    box(d, m, cx - 0.98, cy - 0.98, cx + 0.98, cy + 0.98, 0, 7, STONE, top=STONE_LIT, right=STONE_SHADE, lw=1.1)
    zt = 70.0
    posts = ((-0.75, -0.75), (0.75, -0.75), (-0.75, 0.75), (0.75, 0.75))

    def post(px, py, near):
        a, b = m.at(cx + px, cy + py, 7), m.at(cx + px * 0.9, cy + py * 0.9, zt)
        if near:
            _lacquer(d, Limb([a, b], [3.4, 3.0], cap=False), (4.4, 0.0), (1.8, 0.0), lw=1.3)
        else:
            _lacquer(d, Limb([a, b], [3.3, 2.9], cap=False), (4.4, 0.0), (1.4, 0.0), col=VERMILION_SHADE, tone=LACQUER_CORE, core=None,
                     reflect=None, lit_=VERMILION, spec=None, lw=1.3)
    # the far posts, then the bell, then the near ones
    for (px, py) in posts[:2]:
        post(px, py, False)
    # the beam the bell hangs from, and the bell
    bx, by = m.at(cx, cy, zt - 6)
    stroke(d, [m.at(cx - 0.7, cy, zt - 6), m.at(cx + 0.7, cy, zt - 6)], 4.4, VERMILION_DEEP)
    stroke(d, [m.at(cx - 0.7, cy, zt - 6.6), m.at(cx + 0.7, cy, zt - 6.6)], 2.0, VERMILION_SHADE)
    stroke(d, [(bx, by), (bx, by + 5)], 2.6, BRONZE_DEEP)
    top_y, foot_y = by + 4, by + 46
    bell = Poly([(bx - 8, top_y), (bx - 12, top_y + 5), (bx - 13, top_y + 18), (bx - 14, top_y + 32), (bx - 16, foot_y),
                 (bx + 16, foot_y), (bx + 14, top_y + 32), (bx + 13, top_y + 18), (bx + 12, top_y + 5), (bx + 8, top_y)])

    def bronze(L):
        bell.draw(L, fill=BRONZE)
        # its bands, its bosses in rows, the boss it is struck on, verdigris run down its folds
        for t in (0.36, 0.7):
            yy = top_y + (foot_y - top_y) * t
            stroke(L, [(bx - 13.2 - 1.6 * t, yy), (bx + 13.2 + 1.6 * t, yy)], 2.0, BRONZE_SHADE)
            L.line([(bx - 13.2 - 1.6 * t, yy - 1.0), (bx + 13.2 + 1.6 * t, yy - 1.0)], fill=BRONZE_LIT, width=0.8)
        for (ox, oy) in ((-9, 8), (-4.5, 8), (0, 8), (4.5, 8), (-9, 12.5), (-4.5, 12.5), (0, 12.5), (4.5, 12.5)):
            Ell(bx + ox, top_y + oy, 1.4, 1.4).draw(L, fill=BRONZE_DEEP)
            Ell(bx + ox - 0.4, top_y + oy - 0.4, 0.8, 0.8).draw(L, fill=BRONZE_LIT)
        Ell(bx + 5, top_y + 34, 4.2, 4.2).draw(L, fill=BRONZE_LIT, outline=BRONZE_DEEP, width=1.0)
        for (x0, x1, w_) in ((9.5, 12.5, 2.4), (4.5, 6, 1.6), (-3, -2.2, 1.4)):
            stroke(L, [(bx + x0, top_y + 6), (bx + (x0 + x1) / 2, top_y + 24), (bx + x1, foot_y - 3)], w_, VERDIGRIS)
        M = L.sub()
        bell.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (17.0, 0.0), (7.0, 0.0), shade_rgb=(196, 168, 186), core_rgb=(176, 150, 186), reflect_rgb=(80, 60, 30),
                   lit_rgb=(110, 90, 40), spec_rgb=(190, 170, 110))
        Ell(bx, foot_y, 16, 4.0).draw(L, fill=BRONZE_DEEP)
    done(d, bronze, rim=0, deep=0, lw=1.4, line=BRONZE_DEEP)
    # the striking log on its ropes, its end to the bell's boss; the red and white bell-rope hanging off it to be pulled
    sx0, sy0 = bx + 19, top_y + 30
    for xx in (sx0 + 4, sx0 + 16):
        d.line([(xx, by), (xx, sy0)], fill=(206, 180, 120), width=1.0)
    cel(d, Limb([(sx0, sy0 + 2), (sx0 + 22, sy0 - 1)], [3.4, 3.4], cap=True, cap0=True), (186, 140, 96), sh=(0.0, 2.2), tone=(132, 92, 64),
        lw=1.1, hi=(0.0, 0.8), hi_tone=(226, 186, 140))
    Ell(sx0 + 22, sy0 - 1, 2.4, 3.2).draw(d, fill=(226, 196, 150), outline=(110, 76, 54), width=0.8)
    rp = [(sx0 + 10, sy0 + 2), (sx0 + 11, sy0 + 14), (sx0 + 10, sy0 + 26)]
    stroke(d, rp, 3.0, (120, 30, 36))
    for i in range(6):
        y0 = sy0 + 3 + i * 4
        stroke(d, [(sx0 + 9.2, y0), (sx0 + 11.4, y0 + 2.4)], 1.6, (236, 64, 52) if i % 2 == 0 else (250, 246, 240))
    cel(d, Poly([(sx0 + 7.5, sy0 + 25), (sx0 + 12.5, sy0 + 25), (sx0 + 13.5, sy0 + 33), (sx0 + 6.5, sy0 + 33)]), (236, 64, 52), sh=(1.6, 0.0),
        lw=0.9, line_color=(110, 24, 30))
    for (px, py) in posts[2:]:
        post(px, py, True)
    # the tie-beams under the roof
    tie = [m.at(cx - 0.72, cy + 0.72, zt - 3), m.at(cx + 0.72, cy + 0.72, zt - 3), m.at(cx + 0.72, cy - 0.72, zt - 3)]
    d.line(tie, fill=VERMILION_DEEP, width=3.4)
    d.line(tie, fill=VERMILION, width=1.8)
    d.line([(x, y - 0.8) for (x, y) in tie], fill=VERMILION_LIT, width=0.7)
    _hip_roof(d, m, cx, cy, zt, 1.45, 26.0, 8.0, ridge=0.45, lit_col=ROOF_LIT, shade_col=ROOF_DARK)
    if g is not None:
        over(g, Poly([(bx - 10.5, top_y + 7), (bx - 8.0, top_y + 7), (bx - 10.0, foot_y - 3), (bx - 13.0, foot_y - 3)]), (255, 240, 180, 200))
        glow_dot(g, bx - 10, top_y + 20, 6.0, (255, 236, 170))


def _bronze_lantern(d, g, m, tall=96.0):
    """A great lantern of bronze on a stone foot: an eight-sided post, a deck, a fire-box with its lattice lit, a roof
    with its corners curled up and a jewel on it."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 3, 20, 8, 70)
    box(d, m, -0.42, -0.42, 0.42, 0.42, 0, 6, STONE, top=STONE_LIT, right=STONE_SHADE, lw=1.0)
    lathe(d, m, 0, 0, [(6, 12.0), (11, 11.0), (14, 7.0), (18, 6.0), (tall * 0.46, 5.4), (tall * 0.46, 13.0), (tall * 0.51, 13.0),
                       (tall * 0.51, 10.0)], BRONZE, dark=mix(BRONZE_SHADE, BRONZE_DEEP, 0.3), top=BRONZE_LIT, lw=1.4, rings=(9, 30, tall * 0.3),
          shine=BRONZE_LIT, term=0.2)
    # verdigris run down the post from the deck
    for (u, w_) in ((-2.4, 1.6), (3.2, 1.2)):
        stroke(d, [(x + u, y - tall * 0.46), (x + u * 1.1, y - tall * 0.3), (x + u * 1.2, y - 22)], w_, VERDIGRIS)
    # the fire-box: a drum with its lattice, lit
    fz0, fz1 = tall * 0.51, tall * 0.74
    body = Poly([(x - 10, y - fz0), (x + 10, y - fz0), (x + 10, y - fz1), (x - 10, y - fz1)])
    cel(d, body, BRONZE_SHADE, sh=(4.0, 0.0), tone=BRONZE_DEEP, lw=1.3, line_color=BRONZE_DEEP, hi=(1.4, 0.0), hi_tone=BRONZE)
    win = Poly([(x - 7.0, y - fz0 - 2.5), (x + 4.4, y - fz0 - 2.5), (x + 4.4, y - fz1 + 2.5), (x - 7.0, y - fz1 + 2.5)])
    win.draw(d, fill=GLOW_WARM)
    Poly([(x - 7.0, y - fz0 - 2.5), (x + 4.4, y - fz0 - 2.5), (x + 4.4, y - fz0 - 6), (x - 7.0, y - fz0 - 6)]).draw(d, fill=(255, 176, 90))
    Ell(x - 1.5, y - (fz0 + fz1) / 2 + 1, 2.2, 3.6).draw(d, fill=GLOW_CORE)
    for xx in (x - 3.2, x + 0.6):
        d.line([(xx, y - fz0 - 2.5), (xx, y - fz1 + 2.5)], fill=BRONZE_DEEP, width=1.1)
    d.line([(x - 7.0, y - (fz0 + fz1) / 2), (x + 4.4, y - (fz0 + fz1) / 2)], fill=BRONZE_DEEP, width=1.1)
    # the roof: broad, its six corners curled up, verdigris on it
    ry = y - fz1
    roof = Poly([(x - 23, ry - 1), (x - 26, ry - 6), (x - 21, ry - 5), (x - 12, ry - 11), (x - 4, ry - 15), (x + 4, ry - 15),
                 (x + 12, ry - 11), (x + 21, ry - 5), (x + 26, ry - 6), (x + 23, ry - 1), (x + 12, ry + 2), (x - 12, ry + 2)])
    cel(d, roof, VERDIGRIS, sh=(9.0, 0.0), tone=(62, 120, 112), lw=1.4, line_color=(36, 74, 70), hi=(3.0, 1.6), hi_tone=(160, 220, 194))
    d.line([(x - 21, ry - 5.5), (x - 12, ry - 10.5), (x - 4, ry - 14.2)], fill=(200, 240, 220), width=1.1)
    d.line([(x - 23, ry - 1), (x - 12, ry + 2), (x + 12, ry + 2), (x + 23, ry - 1)], fill=BRONZE_SHADE, width=1.8)
    cel(d, Ell(x, ry - 17, 3.8, 3.4), BRONZE, sh=(1.0, 0.6), tone=BRONZE_SHADE, lw=0.9, line_color=BRONZE_DEEP)
    cel(d, Poly([(x - 3.2, ry - 19.5), (x, ry - 27), (x + 3.2, ry - 19.5)]), BRONZE_LIT, sh=None, lw=0.9, line_color=BRONZE_DEEP)
    if g is not None:
        glow_dot(g, x - 1.2, y - (fz0 + fz1) / 2, 14.0, GLOW_WARM, GLOW_CORE)
        over(g, win, GLOW_CORE + (220,))


@landmark("pagoda_lantern", size=(64, 128), anchor=(32, 116), cells=rect(1, 1),
          glow=dict(period=2700, lo=0.6, hi=1.0, blend="over"),
          lights=[dict(x=0, y=-70, w=90, rgb=(1.0, 0.82, 0.55), a=0.3, mode="flicker")])
def pagoda_lantern(d, g, m):
    """One of the two great lanterns of bronze flanking the way into the pagoda's court, two people high, lit."""
    _bronze_lantern(d, g, m)


# -- The Sea Gate ------------------------------------------------------------------------------------------
#
# The torii stands across the pier, which runs along x out from the shore (down the screen to the right), so it spans
# along y: seen three-quarters, its far end up the screen to the right. Its two pillars stand in the water either side
# of the pier, each braced by two smaller legs along the pier (the gate of Itsukushima, which stands in the sea on its
# own feet), and the pier's cells between them are open ground under it.

TORII_SPAN = 3          # each pillar this many cells out from the pier's middle
TORII_H = 172.0         # the upper lintel's foot over the water
TORII_FOOT = [(dx, s * TORII_SPAN) for s in (-1, 1) for dx in (-1, 0, 1)]
TORII_WAY = [(0, y) for y in range(-TORII_SPAN + 1, TORII_SPAN)]


LACQUER_CORE = (122, 30, 36)     # vermilion lacquer in its deepest shade
LACQUER_REFLECT = (196, 84, 96)  # ...and the sea's light thrown back into it at its very edge
LACQUER_SPEC = (255, 196, 170)   # where the lacquer shines
GILT = (240, 196, 92)
GILT_SHADE = (176, 124, 54)
WEED = (78, 132, 82)
BARNACLE = (214, 206, 190)
HERON = (250, 250, 246)
HERON_SHADE = (196, 204, 222)


def _lacquer(d, shape, sh, hi, col=VERMILION, tone=VERMILION_SHADE, core=LACQUER_CORE, reflect=LACQUER_REFLECT,
             lit_=VERMILION_LIT, spec=LACQUER_SPEC, line=VERMILION_DEEP, lw=1.4):
    """A mass of glossy lacquer (the sprite quality pass, 2026-12-11): flat in `col`, a third of it in shade on its side
    from the light (`sh`, a shift as `cel` has it) with a deep core and the sea's light at its very edge, a lit band
    `hi` on its side to the light with a shine down it; inked round."""
    shape.draw(d, fill=col)
    for (k, c_) in ((1.0, tone), (0.55, core), (0.16, reflect)):
        if c_ is None:
            continue
        L = d.sub()
        shape.draw(L, fill=c_)
        shape.shift(-sh[0] * k, -sh[1] * k).draw(L, fill=CLEAR)
        d.merge(L)
    if hi:
        for (k, c_) in ((1.0, lit_), (0.4, spec)):
            if c_ is None:
                continue
            L = d.sub()
            shape.draw(L, fill=c_)
            shape.shift(hi[0] * k, hi[1] * k).draw(L, fill=CLEAR)
            d.merge(L)
    if lw:
        shape.draw(d, fill=None, outline=line, width=lw)


def _pillar(d, a, b, w0, w1, col=VERMILION, shade_col=VERMILION_SHADE, foot=26.0, line=VERMILION_DEEP, wet=True):
    """A round pillar of lacquer from `a` (its foot) to `b`, `w0` wide at its foot and `w1` at its top: lit and shining
    down its left, a third of it in shade down its right; black at its foot where the sea laps it, weed and barnacles
    along the waterline."""
    _lacquer(d, Limb([a, b], [w0 / 2, w1 / 2], cap=False), (w0 * 0.66, 0.0), (w0 * 0.3, 0.0), col=col, tone=shade_col, line=line,
             lw=1.4)
    if foot:
        t = foot / max(1.0, a[1] - b[1])
        fb = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        black = Limb([a, fb], [w0 / 2 + 1.0, w0 / 2 + 0.8], cap=False)
        _lacquer(d, black, (w0 * 0.66, 0.0), (w0 * 0.3, 0.0), col=TORII_BLACK, tone=(34, 28, 36), core=(22, 18, 26),
                 reflect=(70, 80, 100), lit_=TORII_BLACK_LIT, spec=(150, 150, 166), line=(24, 18, 26), lw=1.3)
        # a gilt band where the lacquer meets the black
        r = w0 / 2 + 1.4
        stroke(d, [(fb[0] - r, fb[1]), (fb[0] + r, fb[1])], 3.6, GILT_SHADE)
        stroke(d, [(fb[0] - r + 0.4, fb[1] - 0.6), (fb[0] + r * 0.2, fb[1] - 0.6)], 1.4, GILT)
        if wet:
            # the waterline: weed hanging, barnacles, the wet dark under it
            wy = a[1] - 6
            stroke(d, [(a[0] - r + 0.6, wy - 0.5), (a[0] + r - 0.6, wy - 0.5)], 3.4, WEED)
            for k in range(5):
                u = -0.8 + 0.4 * k
                x0 = a[0] + u * r
                ln = 2.5 + 3.5 * _h(w0, k)
                stroke(d, [(x0, wy), (x0 + 0.3, wy + ln)], 2.2, shade(WEED, 0.4))
            for k in range(4):
                u = -0.7 + 0.45 * k
                Ell(a[0] + u * r, wy - 3.5 - 2 * _h(k, w0), 1.5, 1.2).draw(d, fill=BARNACLE)


def _beam(d, m, x, y0, y1, z, hgt, depth, col=VERMILION, top=VERMILION_LIT, face=None, line=VERMILION_DEEP):
    """A square beam along y from y0 to y1 at cell x, its foot at `z`, `hgt` tall and `depth` cells thick along x: its
    face to us (+x) with a shine along it and a shade under it, its top lit, its end."""
    face = face or mix(VERMILION, VERMILION_SHADE, 0.3)
    h = depth / 2.0
    tp = Poly([m.at(x - h, y0, z + hgt), m.at(x + h, y0, z + hgt), m.at(x + h, y1, z + hgt), m.at(x - h, y1, z + hgt)])
    fc = Poly([m.at(x + h, y0, z), m.at(x + h, y1, z), m.at(x + h, y1, z + hgt), m.at(x + h, y0, z + hgt)])
    end = Poly([m.at(x - h, y1, z), m.at(x + h, y1, z), m.at(x + h, y1, z + hgt), m.at(x - h, y1, z + hgt)])
    end.draw(d, fill=col)
    fc.draw(d, fill=face)
    # the face: a shine along its upper part, a shade along its foot
    sh = Poly([m.at(x + h, y0, z), m.at(x + h, y1, z), m.at(x + h, y1, z + hgt * 0.38), m.at(x + h, y0, z + hgt * 0.38)])
    sh.draw(d, fill=shade(face, 0.55))
    ln = Poly([m.at(x + h, y0, z + hgt * 0.7), m.at(x + h, y1, z + hgt * 0.7), m.at(x + h, y1, z + hgt * 0.84), m.at(x + h, y0, z + hgt * 0.84)])
    ln.draw(d, fill=lit(face, 0.55))
    tp.draw(d, fill=top)
    Poly([m.at(x - h, y0, z + hgt), m.at(x + h, y0, z + hgt), m.at(x + h, y0, z), m.at(x + h, y1, z), m.at(x - h, y1, z),
          m.at(x - h, y1, z + hgt)]).draw(d, fill=None, outline=line, width=1.3)
    d.line([m.at(x + h, y0, z + hgt), m.at(x + h, y1, z + hgt)], fill=mix(line, face, 0.4), width=0.8)


def _heron(d, x, y, s=1.0):
    """A white heron resting on one leg at picture point (x, y) (its foot), hunched, its neck folded down on its
    shoulders and its yellow bill pointing out to sea on the left, its plumes trailing; about 24 units tall at s 1."""
    def P(u, v):
        return (x + u * s, y - v * s)
    stroke(d, [P(0.5, 0), P(0.8, 8.5)], 1.5, (60, 56, 52))
    stroke(d, [P(1.8, 5.5), P(3.8, 3), P(1.0, 1.6)], 1.2, (60, 56, 52))
    body = Poly([P(-6, 10.5), P(-4, 15.5), P(2, 17.5), P(8, 15.5), P(15, 10.5), P(8, 8.2), P(1, 8.0), P(-4, 8.8)])
    cel(d, body, HERON, sh=(0.0, 2.8 * s), tone=HERON_SHADE, lw=1.2, line_color=(90, 96, 120), hi=(0.0, 1.0 * s), hi_tone=(255, 255, 255))
    d.line([P(-1, 14.0), P(6, 13.2), P(12, 10.8)], fill=HERON_SHADE, width=1.0)
    neck = Limb([P(-4.5, 14.5), P(-7.0, 17.5), P(-5.5, 20.0)], [2.6 * s, 2.3 * s, 2.2 * s], cap=True, cap0=True)
    cel(d, neck, HERON, sh=(1.2 * s, 0.0), tone=HERON_SHADE, lw=1.1, line_color=(90, 96, 120))
    cel(d, Ell(*P(-6, 21.2), 3.0 * s, 2.4 * s), HERON, sh=(0.8, 0.8), tone=HERON_SHADE, lw=1.1, line_color=(90, 96, 120))
    cel(d, Poly([P(-8.5, 22.0), P(-17.5, 20.6), P(-8.5, 20.0)]), (246, 196, 66), sh=None, lw=0.9, line_color=(150, 100, 30))
    stroke(d, [P(-4.5, 22.8), P(0.5, 24.2), P(3.5, 22.8)], 0.9 * s, (40, 40, 50))
    Ell(*P(-6.8, 21.8), 0.7 * s, 0.7 * s).draw(d, fill=(30, 30, 40))


@landmark("sea_torii", size=(300, 356), anchor=(150, 300), cells=TORII_FOOT, under=TORII_WAY,
          emit=[dict(x=-60, y=8, sx=14, sy=5, kind="mist", rate=2, rgb=(0.92, 0.97, 1.0)),
                dict(x=60, y=-52, sx=14, sy=5, kind="mist", rate=2, rgb=(0.92, 0.97, 1.0))])
def sea_torii(d, g, m):
    """The Sea Gate: a torii of vermilion as tall as a tower standing in the sea, the pier passing under it: its two
    great pillars black at the foot where the water laps them, weed and barnacles along the waterline, a gilt band over
    the black, each braced by two smaller legs along the pier and tied to them by short beams, the lower lintel through
    them standing out past them and a white heron standing on its near end, the plaque between the lintels in black and
    gilt, and over all the upper lintel, black-capped, swept up at both ends against the sky, gilt at its tips.
    Redrawn in the sprite quality pass (2026-12-11): glossy lacquer a third in shade (`_lacquer`), the heron its story."""
    S = TORII_SPAN
    # the ripples and the shadow on the water round each foot
    for s in (-1, 1):
        for dx in (-1, 0, 1):
            fx, fy = m.at(dx, s * S)
            pool(d, fx + 4, fy + 2, 13 if dx else 17, 6 if dx else 7.5, 46)
            Ell(fx, fy + 0.5, 10 if dx else 15, 4.2 if dx else 6.0).draw(d, fill=(56, 120, 150))
        cx_, cy_ = m.at(0, s * S)
        d.line(arc_pts(cx_, cy_ + 1, 22, 8, 10, 170, 14), fill=(236, 248, 255), width=1.6)
        d.line(arc_pts(cx_ + 18, cy_ + 9, 12, 4, 20, 160, 8), fill=(236, 248, 255), width=1.2)
        d.line(arc_pts(cx_ - 20, cy_ - 8, 12, 4, 20, 160, 8), fill=(236, 248, 255), width=1.2)
    lean = 0.18                                       # the pillars lean in toward the gate's middle at their tops
    zt = TORII_H
    zn = TORII_H - 44.0                               # the lower lintel (nuki)

    def side(s):
        """One pillar with its two legs and their tie-beams: the back leg (toward -x, further), the beams, the pillar,
        then the front leg (+x, nearer)."""
        a, b = m.at(-1.0, s * S, 0), m.at(-0.95, s * S, 104)
        _pillar(d, a, b, 11.0, 9.0, foot=20.0)
        _lacquer(d, Poly([(b[0] - 9, b[1] + 2), (b[0] - 6, b[1] - 5), (b[0] + 6, b[1] - 5), (b[0] + 9, b[1] + 2)]), (6.0, 0.0), (2.0, 0.0),
                 col=TORII_BLACK, tone=(34, 28, 36), core=None, reflect=None, lit_=TORII_BLACK_LIT, spec=None, line=(24, 18, 26), lw=1.1)
        # the tie-beams from the legs to the pillar, at two heights
        for z in (44.0, 92.0):
            p0, p1 = m.at(-1.0, s * S, z), m.at(1.0, s * S, z)
            stroke(d, [p0, p1], 7.4, VERMILION_DEEP)
            stroke(d, [p0, p1], 5.0, VERMILION_SHADE)
            stroke(d, [(p0[0], p0[1] - 1.0), (p1[0], p1[1] - 1.0)], 2.6, VERMILION)
            stroke(d, [(p0[0], p0[1] - 1.8), (p1[0], p1[1] - 1.8)], 0.9, VERMILION_LIT)
        a, b = m.at(0, s * S, 0), m.at(0, s * (S - lean), zt)
        _pillar(d, a, b, 22.0, 18.0, foot=30.0)
        a, b = m.at(1.0, s * S, 0), m.at(0.95, s * S, 104)
        _pillar(d, a, b, 11.0, 9.0, foot=20.0)
        _lacquer(d, Poly([(b[0] - 9, b[1] + 2), (b[0] - 6, b[1] - 5), (b[0] + 6, b[1] - 5), (b[0] + 9, b[1] + 2)]), (6.0, 0.0), (2.0, 0.0),
                 col=TORII_BLACK, tone=(34, 28, 36), core=None, reflect=None, lit_=TORII_BLACK_LIT, spec=None, line=(24, 18, 26), lw=1.1)

    # the far pillar (toward -y, up the screen to the right) and its legs
    side(-1)
    # the lower lintel, through both pillars and out past them
    _beam(d, m, 0, -S - 0.9, S + 0.9, zn, 12.0, 0.42)
    # the plaque's post between the lintels, and the plaque on it
    _beam(d, m, 0, -0.3, 0.3, zn + 12, zt - zn - 12, 0.36)
    plaque = Poly([m.at(0.24, -0.62, zn + 34), m.at(0.24, 0.62, zn + 34), m.at(0.24, 0.62, zn + 14), m.at(0.24, -0.62, zn + 14)])
    cel(d, plaque, TORII_BLACK, sh=(0.0, 3.0), tone=(30, 24, 32), lw=1.3, line_color=(24, 18, 26), hi=(0.0, 1.0), hi_tone=TORII_BLACK_LIT)
    inner = Poly([m.at(0.25, -0.46, zn + 31), m.at(0.25, 0.46, zn + 31), m.at(0.25, 0.46, zn + 17), m.at(0.25, -0.46, zn + 17)])
    inner.draw(d, fill=(66, 50, 58), outline=GILT, width=1.4)
    for t in (0.3, 0.55, 0.8):
        a, b = m.at(0.26, -0.18, zn + 17 + 14 * t), m.at(0.26, 0.18, zn + 17 + 14 * t)
        d.line([a, b], fill=GILT, width=1.6)
    # the near pillar and its legs
    side(1)
    # the heron on the lower lintel's near end, over the sea
    hx, hy = m.at(0.0, S + 0.78, zn + 12)
    _heron(d, hx, hy + 0.6, 1.25)
    # the upper lintel: a vermilion beam under it (the shimaki), and over it the cap of black swept up at the ends
    _beam(d, m, 0, -S - 1.4, S + 1.4, zt, 10.0, 0.5)
    L = S + 2.6

    def cap_pt(y, up, out=0.0):
        t = abs(y) / L
        sweep = 14.0 * t ** 3.0
        return m.at(0.32 + out, y, zt + 10 + up + sweep)
    n = 24
    ys = [-L + 2 * L * i / n for i in range(n + 1)]
    top_edge = [cap_pt(y, 12.0) for y in ys]
    low_edge = [cap_pt(y, 0.0) for y in ys[::-1]]
    mid_edge = [cap_pt(y, 4.0) for y in ys[::-1]]
    shine = [cap_pt(y, 8.6) for y in ys]
    # its top, seen from above, then its face: a shade along its foot, a shine along it, a bevel of light on its top edge
    back = [m.at(-0.36, y, zt + 10 + 12 + 14.0 * (abs(y) / L) ** 3.0) for y in ys]
    cel(d, Poly(back + top_edge[::-1]), TORII_BLACK_LIT, sh=None, lw=1.2, line_color=(30, 24, 30))
    Poly(top_edge + low_edge).draw(d, fill=TORII_BLACK)
    Poly([cap_pt(y, 4.0) for y in ys] + low_edge).draw(d, fill=(30, 24, 32))
    d.line(shine, fill=(120, 110, 126), width=1.8)
    d.line([cap_pt(y, 11.2) for y in ys], fill=(150, 140, 156), width=1.0)
    Poly(top_edge + low_edge).draw(d, fill=None, outline=(30, 24, 30), width=1.4)
    # the ends of the cap, cut square and turned up, sheathed in gilt
    for s in (-1, 1):
        e0, e1 = cap_pt(s * L, 0.0), cap_pt(s * L, 12.0)
        f0, f1 = cap_pt(s * (L - 1.0), 0.0), cap_pt(s * (L - 1.0), 12.0)
        cel(d, Poly([e0, e1, f1, f0]), GILT, sh=(0.0, 2.6), tone=GILT_SHADE, lw=1.1, line_color=(110, 70, 30))
        d.line([e0, e1], fill=(30, 24, 30), width=1.6)


STONE_CORE = (116, 112, 124)
STONE_REFLECT = (176, 196, 204)  # the sea's light thrown up into a stone's shade
MOSS = (112, 164, 84)
CRAB = (226, 74, 52)


def _stone(d, shape, w, line=None, lw=1.2, k=1.0):
    """A piece of a stone lantern, `w` across: a third of it in shade down its right with a deep core and the sea's
    light at its edge, lit down its left; inked round."""
    _lacquer(d, shape, (w * 0.62 * k, 0.0), (w * 0.22, 0.0), col=STONE, tone=STONE_SHADE, core=STONE_CORE, reflect=STONE_REFLECT,
             lit_=STONE_LIT, spec=None, line=line or ink(STONE_SHADE), lw=lw)


def _crab(d, x, y, s=1.0):
    """A little red crab sitting on the stones at (x, y), its claws up."""
    for sd in (-1, 1):
        for k in range(3):
            stroke(d, [(x + sd * 2.5 * s, y - 1 * s), (x + sd * (5.5 + k) * s, y + (-1.5 + k * 1.4) * s), (x + sd * (6.5 + k) * s, y + (1 + k) * s)], 0.9,
                   shade(CRAB, 0.8))
        cel(d, Ell(x + sd * 5.0 * s, y - 4.6 * s, 2.0 * s, 1.6 * s), CRAB, sh=None, lw=0.8)
    cel(d, Ell(x, y - 1.6 * s, 4.2 * s, 2.8 * s), CRAB, sh=(0.0, 1.2 * s), tone=shade(CRAB, 0.6), lw=0.9, hi=(0.0, 0.5), hi_tone=lit(CRAB, 0.6))
    for sd in (-1, 1):
        Ell(x + sd * 1.5 * s, y - 4.6 * s, 1.0 * s, 1.0 * s).draw(d, fill=(255, 255, 255))
        Ell(x + sd * 1.5 * s, y - 4.6 * s, 0.5 * s, 0.5 * s).draw(d, fill=(30, 20, 30))


def _stone_lantern(d, g, m, moss=False, lean=0.0):
    """A stone lantern two people high standing in the sea on a heap of stones: a square foot, a round post, a deck, the
    fire-box with its window lit, a broad hat of a roof with its corners turned up, a jewel on top; each stone a third
    in shade with the sea's light in its edge (the sprite quality pass, 2026-12-11), and a little crab sitting on the
    stones of the plain one."""
    x, y = m.at(0, 0)

    def L(z):
        return x + lean * z / 100.0
    pool(d, x + 3, y + 2, 20, 8, 50)
    # the stones it stands on, wet and dark at the waterline, the water lapping them
    blob(d, [Ell(x - 6, y - 2, 10, 6), Ell(x + 6, y - 1, 9, 5.5), Ell(x, y + 1, 11, 6)], STONE_SHADE, sh=(5.0, 3.0), tone=STONE_CORE, lw=1.2,
         regions=[(Ell(x - 8, y - 5, 5, 2.4), STONE), (Poly([(x - 20, y + 2), (x + 20, y + 2), (x + 20, y + 10), (x - 20, y + 10)]), (84, 92, 104))])
    if moss:
        blob(d, [Ell(x - 9, y - 6, 5, 2.2), Ell(x + 4, y - 5.5, 4, 1.8)], MOSS, sh=(0.8, 0.6), lw=0.8)
    d.line(arc_pts(x, y + 2, 15, 5, 10, 170, 12), fill=(236, 248, 255), width=1.4)
    d.line(arc_pts(x + 14, y + 6, 8, 3, 30, 150, 8), fill=(236, 248, 255), width=1.0)
    # the foot and the post
    _stone(d, Poly([(L(4) - 9, y - 4), (L(4) + 9, y - 4), (L(12) + 8, y - 12), (L(12) - 8, y - 12)]), 18)
    _stone(d, Poly([(L(12) - 4.5, y - 12), (L(12) + 4.5, y - 12), (L(52) + 4.0, y - 52), (L(52) - 4.0, y - 52)]), 9)
    for z in (24, 40):
        d.line([(L(z) - 4.2, y - z), (L(z) + 4.2, y - z)], fill=STONE_CORE, width=1.0)
        d.line([(L(z) - 4.0, y - z + 1), (L(z) + 0.5, y - z + 1)], fill=STONE_LIT, width=0.7)
    # the deck
    _stone(d, Poly([(L(52) - 13, y - 52), (L(52) + 13, y - 52), (L(58) + 10, y - 58), (L(58) - 10, y - 58)]), 26)
    d.line([(L(58) - 10, y - 57.4), (L(58) + 4, y - 57.4)], fill=(240, 238, 230), width=1.0)
    # the fire-box and its window
    fz0, fz1 = 58, 78
    _stone(d, Poly([(L(fz0) - 9, y - fz0), (L(fz0) + 9, y - fz0), (L(fz1) + 9, y - fz1), (L(fz1) - 9, y - fz1)]), 18)
    win = Poly([(L(fz0 + 3) - 5.5, y - fz0 - 3), (L(fz0 + 3) + 4.0, y - fz0 - 3), (L(fz1 - 3) + 4.0, y - fz1 + 3), (L(fz1 - 3) - 5.5, y - fz1 + 3)])
    win.draw(d, fill=GLOW_WARM, outline=STONE_CORE, width=1.0)
    Ell(L(68) - 1.5, y - 68, 2.0, 4.0).draw(d, fill=GLOW_CORE)
    # the roof: a broad hat, its corners turned up
    ry = y - fz1
    rx = L(fz1)
    roof = Poly([(rx - 24, ry - 1), (rx - 18, ry + 2), (rx, ry + 3), (rx + 18, ry + 2), (rx + 24, ry - 1), (rx + 16, ry - 6),
                 (rx + 6, ry - 12), (rx - 6, ry - 12), (rx - 16, ry - 6)])
    _lacquer(d, roof, (16.0, 1.0), (5.0, 2.0), col=STONE, tone=STONE_SHADE, core=STONE_CORE, reflect=STONE_REFLECT, lit_=STONE_LIT, spec=None,
             line=ink(STONE_SHADE), lw=1.3)
    d.line([(rx - 22, ry - 1.6), (rx - 14, ry - 6.4), (rx - 5, ry - 11)], fill=(244, 242, 236), width=1.1)
    if moss:
        blob(d, [Ell(rx - 9, ry - 6, 8, 3.4), Ell(rx, ry - 9, 7, 3.0), Ell(rx + 8, ry - 4, 6, 2.8), Ell(rx - 17, ry - 2, 4, 2)], MOSS,
             sh=(1.8, 1.2), tone=shade(MOSS, 0.6), lw=0.9)
        for (u, ln) in ((-15, 5), (-4, 7), (10, 4)):
            stroke(d, [(rx + u, ry + 1), (rx + u + 0.4, ry + 1 + ln)], 1.4, shade(MOSS, 0.4))
    _stone(d, Ell(rx, ry - 15, 3.6, 3.4), 7.2, lw=1.0)
    cel(d, Poly([(rx - 2.6, ry - 17.5), (rx, ry - 23), (rx + 2.6, ry - 17.5)]), STONE_LIT, sh=(1.2, 0.0), tone=STONE_SHADE, lw=0.9)
    if not moss:
        _crab(d, x - 9, y - 6, 1.0)
    if g is not None:
        glow_dot(g, L(68) - 0.7, y - 68, 13.0, GLOW_WARM, GLOW_CORE)
        over(g, win, GLOW_CORE + (210,))


@landmark("sea_lantern", size=(64, 118), anchor=(32, 108), cells=rect(1, 1),
          glow=dict(period=3000, lo=0.55, hi=1.0, blend="over"),
          lights=[dict(x=0, y=-68, w=96, rgb=(1.0, 0.84, 0.55), a=0.3, mode="flicker")])
def sea_lantern(d, g, m):
    """A stone lantern standing in the sea beside the pier to the Sea Gate, two people high, its window lit."""
    _stone_lantern(d, g, m)


@landmark("sea_lantern_moss", size=(64, 118), anchor=(32, 108), cells=rect(1, 1),
          glow=dict(period=3700, lo=0.5, hi=1.0, blend="over"),
          lights=[dict(x=0, y=-68, w=96, rgb=(1.0, 0.84, 0.55), a=0.3, mode="flicker")])
def sea_lantern_moss(d, g, m):
    """...one with moss on its roof, leaning a little where the sea has worked at its stones."""
    _stone_lantern(d, g, m, moss=True, lean=-3.0)


ROCK = (160, 146, 134)
ROCK_LIT = (206, 192, 174)
ROCK_SHADE = (106, 96, 100)
ROCK_DEEP = (66, 58, 66)
PINE = (64, 128, 92)
SHIMENAWA = (222, 196, 128)
WEDDED_FOOT = [(0, 0), (-1, 0), (0, -1), (-1, -1), (2, -3)]


def _rock(d, cx, cy, rx, h, seed):
    """A rock standing out of the sea: a rounded mass, its lit face to the upper left, a third of it in shade with a deep
    core and the sea's light in its edge, its beds a lit ledge over a crack, dark and glossy where the sea wets its foot
    (the sprite quality pass, 2026-12-11)."""
    parts = [Ell(cx, cy - h * 0.42, rx, h * 0.48), Ell(cx - rx * 0.35, cy - h * 0.7, rx * 0.62, h * 0.36),
             Ell(cx + rx * 0.3, cy - h * 0.58, rx * 0.7, h * 0.4), Ell(cx + rx * 0.1, cy - h * 0.12, rx * 1.05, h * 0.2)]

    def lay(L):
        for p in parts:
            p.draw(L, fill=ROCK)
        M = L.sub()
        for p in parts:
            p.draw(M, fill=(255, 255, 255))
        # its beds and cracks: a lit ledge over a dark seam
        for i in range(3):
            t = 0.3 + i * 0.2
            y0 = cy - h * t
            path = [(cx - rx * (0.95 - 0.2 * i) + _h(seed, i) * 6, y0), (cx - rx * 0.1, y0 + 3 - i), (cx + rx * (0.8 - 0.1 * i), y0 - 2)]
            clip_to(L, M, lambda l, path=path: (l.line([(x, y + 1.2) for (x, y) in path], fill=ROCK_DEEP, width=1.6),
                                                l.line([(x, y - 0.6) for (x, y) in path], fill=ROCK_LIT, width=1.0)))
        # the wet foot, dark and glossy
        clip_to(L, M, lambda l: (Poly([(cx - rx * 1.3, cy - h * 0.14), (cx + rx * 1.3, cy - h * 0.18), (cx + rx * 1.3, cy + 6),
                                       (cx - rx * 1.3, cy + 6)]).draw(l, fill=(84, 80, 92)),
                                 l.line([(cx - rx * 0.9, cy - h * 0.1), (cx - rx * 0.2, cy - h * 0.12)], fill=(150, 160, 176), width=1.0)))
        light_mass(L, M, (rx * 0.9, h * 0.12), (rx * 0.3, h * 0.12), shade_rgb=(196, 186, 214), core_rgb=(190, 180, 212), reflect_rgb=(60, 90, 96),
                   lit_rgb=(90, 80, 60))
    done(d, lay, rim=0, deep=0, lw=1.5, line=ROCK_DEEP)


def _shide(d, x, y, s=1.0):
    """A paper streamer hung from a sacred rope: a white zigzag."""
    cel(d, Poly([(x - 1.6 * s, y), (x + 1.4 * s, y), (x - 0.2 * s, y + 3.0 * s), (x + 1.8 * s, y + 3.0 * s), (x - 0.4 * s, y + 6.4 * s),
                 (x - 2.2 * s, y + 6.4 * s), (x - 0.6 * s, y + 3.4 * s), (x - 2.4 * s, y + 3.4 * s)]), (252, 252, 248), sh=None, lw=0.6)


@landmark("wedded_rocks", size=(220, 160), anchor=(86, 146), cells=WEDDED_FOOT,
          emit=[dict(x=0, y=0, sx=30, sy=6, kind="mist", rate=1, rgb=(0.92, 0.97, 1.0))])
def wedded_rocks(d, g, m):
    """The wedded rocks off the pier: a great rock and a small one standing in the sea side by side, roped together by a
    sacred rope of straw with paper streamers hung from it, a small torii and a pine on the great one."""
    bx, by = m.at(-0.5, -0.5)
    sx, sy = m.at(2, -3)
    pool(d, bx + 6, by + 4, 40, 14, 54)
    pool(d, sx + 4, sy + 3, 22, 8, 54)
    for (x, y, r) in ((bx, by, 34), (sx, sy, 20)):
        d.line(arc_pts(x, y + 3, r + 6, r * 0.32, 10, 170, 14), fill=(236, 248, 255), width=1.3)
    _rock(d, sx, sy, 17.0, 50.0, 3)
    _rock(d, bx, by, 31.0, 96.0, 1)
    # on the great rock: a pine leaning out, and a small torii
    tx, ty = bx - 4, by - 92
    cel(d, Limb([(tx + 10, ty + 6), (tx + 18, ty - 8), (tx + 30, ty - 14)], [2.4, 1.8, 1.0], cap=True, cap0=True), (110, 74, 62),
        sh=(0.0, 1.0), tone=(76, 50, 46), lw=1.0)
    clumps = [Ell(tx + 26, ty - 18, 12, 5), Ell(tx + 36, ty - 15, 9, 4), Ell(tx + 18, ty - 13, 8, 3.6)]

    def pine(L):
        for c in clumps:
            c.draw(L, fill=PINE)
        M = L.sub()
        for c in clumps:
            c.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (0.0, 3.2), (2.0, 1.6), shade_rgb=(150, 170, 190), core_rgb=None, reflect_rgb=None, lit_rgb=(90, 120, 80))
    done(d, pine, rim=0, deep=0, lw=1.1, line=ink(PINE))
    for px in (tx - 7, tx + 5):
        _lacquer(d, Limb([(px, ty + 4), (px, ty - 14)], [1.5, 1.4], cap=False), (1.8, 0.0), (0.8, 0.0), lw=1.0)
    d.line([(tx - 10, ty - 9), (tx + 8, ty - 9)], fill=VERMILION_DEEP, width=2.6)
    d.line([(tx - 10, ty - 9.4), (tx + 8, ty - 9.4)], fill=VERMILION, width=1.4)
    cel(d, Poly([(tx - 12, ty - 17), (tx - 1, ty - 15), (tx + 10, ty - 17), (tx + 9, ty - 14), (tx - 1, ty - 12.5), (tx - 11, ty - 14)]),
        TORII_BLACK, sh=(0.0, 1.2), tone=(30, 24, 32), lw=0.9)
    # the sacred rope between them: two strands twisted, sagging, its streamers hanging
    a = (bx + 26, by - 58)
    b = (sx - 12, sy - 34)
    mid = ((a[0] + b[0]) / 2, max(a[1], b[1]) + 14)
    pts = bez(a, mid, b, 14)
    cel(d, Limb(pts, [4.0] * len(pts), cap=True, cap0=True), SHIMENAWA, sh=(0.0, 2.6), tone=(176, 140, 80), lw=1.2,
        line_color=(110, 80, 40), hi=(0.0, 1.0), hi_tone=(246, 228, 170))
    for (x1, y1) in pts[1:-1]:
        d.line([(x1 - 2.0, y1 - 3.6), (x1 + 2.0, y1 + 3.6)], fill=(150, 112, 60), width=1.1)
        d.line([(x1 - 1.6, y1 - 3.6), (x1 + 0.2, y1 - 0.4)], fill=(250, 236, 186), width=0.7)
    for i in (2, 5, 8, 11):
        x, y = pts[i]
        _shide(d, x, y + 3.5, 1.5)
    # the rope's end coiled round the small rock's head
    stroke(d, arc_pts(sx, sy - 36, 9, 3, 180, 360, 10), 4.0, (110, 80, 40))
    stroke(d, arc_pts(sx, sy - 36, 9, 3, 180, 360, 10), 2.6, SHIMENAWA)
