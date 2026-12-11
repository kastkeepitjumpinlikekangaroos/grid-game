"""The Tangle's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Jaguar Gate, a colossal jaguar's
head of the temple's stone set in the wall of a court of the sunken temple, its open jaws the court's gate, its eyes
of jade lit green, a strangler fig rooted on its crown and its roots poured down over it, vines hanging from its brow;
and the Moon Lotus, a flower as wide as a house held up on its stalk over the black water of the delta, luminous, the
moon in its heart, its buds and its great leaves standing round it in the water. The Tangle is bright under its
canopy (lights show a little, an added glow a little more over dark ground): the head is carried by its size, its
ochre stone against the green and the jade of its eyes; the lotus by its pale petals against the black water and
the light it sheds on it. Both are drawn front on, the head in flat cel-shaded parts as the characters are, carved
rather than furred; the lotus in rings of petals, each a flat tone, the inside of each cup lit."""

import math

from generate_landmarks import (done, CELL_UNITS, Ell, Limb, Poly, arc_pts, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                glow_dot, glow_shape, hull, ink, landmark, lathe, lit, mask_of, mix, over, pool, rect,
                                shade, solid, stroke, tones, HW, HH)

CLEAR = (0, 0, 0, 0)

STONE_LIT = (228, 210, 160)      # the temple's sandstone, weathered to ochre where the old paint was
STONE = (198, 176, 122)
STONE_SHADE = (152, 130, 94)
STONE_DEEP = (100, 84, 64)
ROSETTE = (112, 92, 70)          # a jaguar's rosettes, carved in
MOSS = (132, 196, 62)
MOSS_LIT = (176, 226, 96)
MOSS_DARK = (84, 146, 52)
JADE = (110, 236, 186)           # its eyes
JADE_DEEP = (30, 140, 104)
JADE_PALE = (214, 255, 236)
MOUTH = (104, 50, 46)            # the inside of its mouth: old red paint gone dark
MOUTH_DEEP = (62, 32, 36)
FANG = (240, 232, 206)
ROOT = (128, 104, 86)            # the fig's roots, grey-brown
ROOT_LIT = (164, 140, 116)
ROOT_SHADE = (92, 74, 66)
LEAF = (62, 150, 72)
LEAF_LIT = (112, 196, 92)
LEAF_DARK = (36, 102, 58)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _uv(u, v):
    """Cell (x, y) from (u, v): `u` = x - y across the screen (two to a cell's width), `v` = x + y down it."""
    return ((u + v) // 2, (v - u) // 2)


def _band_cells(u0, u1, v0, v1):
    return [_uv(u, v) for v in range(v0, v1 + 1) for u in range(u0, u1 + 1) if (u + v) % 2 == 0]


def _mirror(pts):
    """A shape's right half (x, z), and its left as the mirror of it: the whole outline, in order."""
    return [(-x, z) for (x, z) in reversed(pts)] + list(pts)


def _leafy(d, pts, seed, col=LEAF, every=9.0, size=4.2):
    """A vine along `pts`: a thin stem, and small leaves along it, turned this way and that."""
    d.line(pts, fill=LEAF_DARK, width=1.3)
    acc, k = 0.0, 0
    for i in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        seg = math.hypot(x1 - x0, y1 - y0)
        acc += seg
        while acc > every:
            acc -= every
            t = 1 - acc / seg if seg else 0
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            side = 1 if k % 2 else -1
            a = math.radians(90 + side * (40 + 30 * _h(seed, k)))
            lx, ly = x + side * size * 0.9, y + size * 0.3
            leaf = Poly([(x, y), (lx + size * 0.6 * math.cos(a), ly - size * 0.4), (x + side * size * 1.9, y + size * 0.5),
                         (lx, ly + size * 0.7)])
            cel(d, leaf, col if k % 3 else lit(col, 0.5), sh=None, lw=0.8, line_color=LEAF_DARK)
            k += 1




def _clump(d, cx, cy, rx, ry, col, seed, n=7):
    """A clump of leaves at picture point (cx, cy): a cluster of rounds made one mass, a hard shade under it, a few
    leaves lit along its top."""
    shapes = [Ell(cx, cy, rx * 0.72, ry * 0.72)]
    for i in range(n):
        a = math.radians(i * 360.0 / n + 25 * _h(seed, i))
        k = 0.55 + 0.3 * _h(i, seed + 1.3)
        shapes.append(Ell(cx + rx * k * math.cos(a), cy + ry * k * math.sin(a) * 0.9, rx * (0.34 + 0.14 * _h(seed + 2, i)),
                          ry * (0.42 + 0.16 * _h(i, seed + 3))))
    done(d, lambda L: blob(L, shapes, col, sh=(5.0, 5.0), tone=shade(col, 1.2), line=False), rim=1.6, rim_k=0.9, deep=0, lw=1.5,
         line=ink(col))
    for i in range(3):
        a = math.radians(200 + i * 40 + 20 * _h(seed, i + 9))
        Ell(cx + rx * 0.6 * math.cos(a), cy + ry * 0.55 * math.sin(a), rx * 0.16, ry * 0.18).draw(d, fill=lit(col, 0.9))


def _rosette(d, x, y, r, seed, col=ROSETTE, inner=None):
    """A jaguar's rosette carved in the stone at picture point (x, y): a broken ring of four or five dark marks round a
    spot a tone darker than the stone, a little wider than it is tall (it lies on a face turned to us)."""
    n = 4 + int(_h(seed, 1) * 2)
    a0 = 360 * _h(seed, 2)
    for k in range(n):
        a = a0 + k * 360.0 / n
        span = 360.0 / n * 0.62
        pts = arc_pts(x, y, r, r * 0.82, a, a + span, 5) + arc_pts(x, y, r * 0.58, r * 0.46, a + span, a, 5)
        Poly(pts).draw(d, fill=col)
    if inner:
        Ell(x, y, r * 0.42, r * 0.34).draw(d, fill=inner)


def _root(d, pts, w0, w1, col=ROOT):
    """A root of the fig, through `pts` (picture points), `w0` wide at its start and `w1` at its end: lit down its
    left, a tone darker down its right, inked in its own brown."""
    n = len(pts)
    widths = [w0 + (w1 - w0) * (i / (n - 1)) ** 0.8 for i in range(n)]
    cel(d, Limb(pts, widths, cap=True, cap0=True), col, sh=(max(1.2, w0 * 0.28), 0.0), tone=ROOT_SHADE, lw=1.2,
        line_color=ink(col), hi=(max(0.8, w0 * 0.16), 0.0), hi_tone=ROOT_LIT)


# -- The Jaguar Gate --------------------------------------------------------------------------------------

# The head stands across the screen on a band of cells either side of a way through its mouth, its face along the
# band's front row: the way four and five wide (u -4..4), the cheeks and the skull's footing either side of it
JAG_FEET = _band_cells(-11, -5, -5, 0) + _band_cells(5, 11, -5, 0)
JAG_WAY = _band_cells(-4, 4, -5, 0)


JAG_LIP = 92.0       # the head is drawn as tall as it was first drawn up to its upper lip...
JAG_SQUASH = 0.76    # ...and over that at three quarters, so its brow and its ears are in sight from its forecourt


def _jz(z):
    return z if z <= JAG_LIP else JAG_LIP + (z - JAG_LIP) * JAG_SQUASH


@landmark("jaguar_gate", size=(540, 300), anchor=(270, 280), cells=JAG_FEET, under=JAG_WAY,
          glow=dict(period=3000, lo=0.45, hi=1.0),
          lights=[dict(x=-74, y=-145, w=90, rgb=(0.45, 1.0, 0.75), a=0.45, mode="pulse"),
                  dict(x=74, y=-145, w=90, rgb=(0.45, 1.0, 0.75), a=0.45, mode="pulse"),
                  dict(x=0, y=-24, w=200, rgb=(0.45, 1.0, 0.75), a=0.2, mode="pulse")],
          emit=[dict(x=-36, y=-226, sx=80, sy=22, kind="motes", rate=2, rgb=(0.8, 1.0, 0.45)),
                dict(x=0, y=-14, sx=50, sy=8, kind="mist", rate=2, rgb=(0.8, 0.95, 0.88))])
def jaguar_gate(d, g, m):
    """The Jaguar Gate: a jaguar's head of the temple's stone, front on, as wide as a house is long, its jaws open
    down to the ground and the way through them into the court: a scowling brow, eyes of jade lit green, a broad
    nose, the whisker pads heavy over the jaws, fangs as long as a man, rosettes carved over it and spools of jade in
    its ears; a strangler fig rooted on its crown, its roots poured down over the brow and both sides to the ground,
    vines hanging from its brow, moss on whatever faces up."""
    ox, oy = m.at(0, 0)

    def S(x, z, v=0.0):
        return (ox + x, oy - _jz(z) + v * HH)

    def P(pts, v=0.0):
        return Poly([S(x, z, v) for (x, z) in pts])

    # its shadow on the ground down the screen to the right of each cheek
    for side in (-1, 1):
        x_, y_ = S(side * 168, 0)
        pool(d, x_ + 16, y_ + 6, 92, 20, 56)
    # the ears, behind the skull: rounded, set wide, the inside of each dark with moss in it, a spool of jade in each
    for side in (-1, 1):
        ear = P([(side * 104, 214), (side * 112, 244), (side * 132, 266), (side * 158, 272), (side * 182, 258), (side * 198, 230),
                 (side * 204, 196)])
        cel(d, ear, STONE if side < 0 else STONE_SHADE, sh=(8.0, 0.0) if side < 0 else None, tone=STONE_SHADE, lw=1.7, line_color=STONE_DEEP)
        inner = P([(side * 122, 220), (side * 128, 244), (side * 144, 258), (side * 164, 256), (side * 178, 238), (side * 182, 214)])
        cel(d, inner, STONE_DEEP, sh=None, lw=1.0, line_color=mix(STONE_DEEP, (30, 24, 20), 0.5))
        cel(d, P([(side * 130, 224), (side * 136, 238), (side * 150, 248), (side * 164, 246), (side * 172, 232), (side * 172, 218)]),
            MOSS_DARK, sh=None, lw=0.8, line_color=ink(MOSS_DARK))
        sx_, sy_ = S(side * 190, 204)
        cel(d, Ell(sx_, sy_, 13, 13), JADE_DEEP, sh=(2.0, 2.0), tone=shade(JADE_DEEP), lw=1.3, line_color=ink(JADE_DEEP))
        cel(d, Ell(sx_, sy_, 6, 6), mix(JADE, JADE_DEEP, 0.4), sh=None, lw=0.8, line_color=ink(JADE_DEEP))
    # the skull and the cheeks: a dome over the eyes, the cheeks' ruff scalloped out over the ground either side
    right = [(94, 0), (160, 0), (222, 0), (240, 14), (250, 34), (240, 48), (252, 66), (240, 84), (246, 104), (230, 118), (232, 138),
             (214, 152), (210, 172), (196, 194), (172, 214), (138, 232), (96, 244), (48, 250), (0, 252)]
    head = P(_mirror(right))
    cel(d, head, STONE, sh=(30.0, 8.0), tone=STONE_SHADE, lw=1.9, line_color=STONE_DEEP, hi=(6.0, 4.0), hi_tone=STONE_LIT)

    # built of the temple's blocks (the sprite quality pass, 2026-12-11): courses across its face, each block lit along
    # its top and dark at its joints, the deepest shade at its right and the jungle's green thrown back along that edge
    def blocks(l):
        for i, z in enumerate(range(14, 250, 19)):
            l.line([S(-260, z), S(260, z)], fill=STONE_DEEP + (200,), width=1.3)
            l.line([S(-260, z + 2.2), S(260, z + 2.2)], fill=STONE_LIT + (150,), width=1.1)
            x = -260 + (17 if i % 2 else 0)
            while x < 260:
                l.line([S(x, z), S(x, z - 19)], fill=STONE_DEEP + (190,), width=1.1)
                x += 34
        L_ = l.sub()
        head.draw(L_, fill=STONE_DEEP + (170,))
        head.shift(-13.0, -3.0).draw(L_, fill=(0, 0, 0, 0))
        l.merge(L_)
        L_ = l.sub()
        head.draw(L_, fill=(96, 150, 92, 200))
        head.shift(-4.0, 0.0).draw(L_, fill=(0, 0, 0, 0))
        l.merge(L_)
    clipped(d, head, blocks)
    head.draw(d, fill=None, outline=STONE_DEEP, width=1.9)
    # its crown, lit from above, and the moss on it
    cap = [S(-200, 190), S(-172, 212), S(-138, 230), S(-96, 242), S(-48, 248), S(0, 250), S(48, 248), S(96, 242), S(138, 230),
           S(172, 212), S(200, 190)]
    edge = []
    for i in range(19):
        t = i / 18.0
        x = 196 - 392 * t
        z = 190 + 34 * math.sin(math.pi * t) - (10 if i % 2 else 2) - 6 * _h(i, 3)
        edge.append(S(x, z))
    clipped(d, head, lambda l: cel(l, Poly(cap + edge), MOSS, sh=(0.0, -4.0), tone=MOSS_LIT, lw=1.2, line_color=MOSS_DARK))
    # a band carved across its brow, stepped as the temple's friezes are
    band_lo = 206
    d.line([S(-150, band_lo - 3), S(150, band_lo - 3)], fill=mix(STONE_DEEP, STONE, 0.35), width=1.2)
    d.line([S(-146, band_lo - 15), S(146, band_lo - 15)], fill=mix(STONE_DEEP, STONE, 0.35), width=1.2)
    for k in range(-6, 7):
        x0 = k * 22
        d.line([S(x0 - 7, band_lo - 12), S(x0 - 7, band_lo - 6), S(x0 + 3, band_lo - 6), S(x0 + 3, band_lo - 12), S(x0 + 13, band_lo - 12)],
               fill=mix(STONE_DEEP, STONE, 0.3), width=1.1)
    # rosettes carved over its brow and down its cheeks
    for i, (x, z, r) in enumerate(((-128, 222, 9), (-82, 234, 8), (-34, 238, 7), (34, 238, 7), (82, 234, 8), (128, 222, 9),
                                   (-176, 166, 10), (-196, 128, 10), (-170, 98, 11), (-212, 82, 9), (-180, 56, 10), (-210, 28, 9),
                                   (-150, 132, 8), (-146, 24, 8), (174, 166, 10), (194, 128, 10), (168, 98, 11), (210, 82, 9),
                                   (178, 56, 10), (208, 28, 9), (148, 132, 8), (144, 24, 8))):
        _rosette(d, *S(x, z), r, i * 7 + 3, inner=shade(STONE, 0.3 if x < 0 else 1.2))
    # the brows: heavy, scowling, cut square at their outer ends
    for side in (-1, 1):
        brow = P([(side * 14, 168), (side * 34, 188), (side * 80, 202), (side * 128, 194), (side * 140, 180), (side * 100, 182),
                  (side * 52, 174), (side * 26, 160)])
        cel(d, brow, STONE_LIT if side < 0 else STONE, sh=(0.0, -5.0), tone=STONE_SHADE, lw=1.6, line_color=STONE_DEEP)
    # the eyes: sockets cut deep under the brows, almonds of jade slanting up and out, slit pupils
    for side in (-1, 1):
        socket = P([(side * 22, 160), (side * 48, 176), (side * 86, 182), (side * 124, 176), (side * 122, 158), (side * 84, 144), (side * 44, 146)])
        cel(d, socket, STONE_DEEP, sh=None, lw=1.4, line_color=mix(STONE_DEEP, (40, 30, 30), 0.5))
        eye = P([(side * 32, 158), (side * 54, 171), (side * 86, 175), (side * 114, 170), (side * 108, 158), (side * 82, 150), (side * 52, 151)])
        cel(d, eye, JADE, sh=(0.0, -4.0), tone=JADE_DEEP, lw=1.3, line_color=mix(JADE_DEEP, (10, 40, 30), 0.5))
        px, py = S(side * 76, 162)
        Poly([(px, py - 11), (px + 3.6, py - 2), (px + 3.0, py + 5), (px, py + 9), (px - 3.0, py + 5), (px - 3.6, py - 2)]).draw(d, fill=(18, 34, 30))
        Ell(px - side * 7, py - 5, 3.6, 2.8).draw(d, fill=JADE_PALE)
        Ell(px - side * 7 - 1, py - 5.6, 1.4, 1.1).draw(d, fill=(255, 255, 255))
        if g is not None:
            glow_shape(g, eye, JADE, 160)
            glow_dot(g, px, py, 20, JADE, JADE_PALE)
            glow_dot(g, px, py, 38, JADE_DEEP)
    # the nose: a broad bridge from between the brows, the pad heavy over the whisker pads, its nostrils cut
    bridge = P([(-22, 166), (-14, 190), (14, 190), (22, 166), (34, 144), (40, 134), (-40, 134), (-34, 144)])
    cel(d, bridge, STONE, sh=(10.0, 0.0), tone=STONE_SHADE, lw=1.3, line_color=STONE_DEEP, hi=(6.0, 0.0), hi_tone=STONE_LIT)
    pad = P([(-46, 138), (-30, 142), (0, 140), (30, 142), (46, 138), (42, 126), (18, 110), (0, 106), (-18, 110), (-42, 126)])
    cel(d, pad, (160, 104, 90), sh=(8.0, -2.0), tone=(120, 74, 68), lw=1.5, line_color=MOUTH_DEEP, hi=(4.0, 2.0), hi_tone=(190, 132, 112))
    for side in (-1, 1):
        nx, ny = S(side * 20, 120)
        Poly([(nx - 8, ny - 2), (nx, ny - 5), (nx + 8, ny - 1), (nx + side * 2, ny + 4)]).draw(d, fill=MOUTH_DEEP)
    d.line([S(0, 106), S(0, 92)], fill=STONE_DEEP, width=1.6)
    # the whisker pads: two heavy lobes over the jaws, their lower edge the upper lip, the whiskers' roots in rows
    for side in (-1, 1):
        lobe = P([(side * 2, 106), (side * 22, 122), (side * 60, 128), (side * 100, 122), (side * 126, 102), (side * 128, 80),
                  (side * 112, 66), (side * 86, 70), (side * 56, 82), (side * 22, 88), (side * 4, 92)])
        cel(d, lobe, STONE_LIT if side < 0 else STONE, sh=(10.0, 6.0) if side > 0 else (4.0, 5.0), tone=STONE_SHADE, lw=1.6,
            line_color=STONE_DEEP)
        for row, zz in enumerate((116, 106, 96)):
            for kk in range(4):
                wx, wy = S(side * (40 + kk * 20 + row * 5), zz - kk * 3)
                Ell(wx, wy, 2.6, 2.2).draw(d, fill=ROSETTE)
    # the jaws: open to the ground and the way through them; the mouth's dark round the opening, red where the paint was
    jaws = P(_mirror([(0, 92), (22, 90), (56, 84), (86, 70), (104, 50), (108, 26), (106, 0)]))
    cel(d, jaws, MOUTH, sh=(0.0, -6.0), tone=MOUTH_DEEP, lw=1.7, line_color=MOUTH_DEEP)
    opening = P(_mirror([(0, 78), (22, 77), (52, 72), (76, 60), (90, 40), (94, 18), (94, 0)]))
    opening.draw(d, fill=CLEAR)
    # the way's floor in its shade under the jaws
    over(d, Poly([S(-92, 0), S(92, 0), S(76, 0, -4.5), S(-76, 0, -4.5)]), (20, 30, 50, 64))
    # the teeth: small ones along the upper lip, the great fangs at its corners, the lower fangs out of the ground
    for kk in (-3, -2, -1, 1, 2, 3):
        tx, ty = S(kk * 13, 86 - abs(kk) * 1.5)
        cel(d, Poly([(tx - 5, ty - 3), (tx + 5, ty - 3), (tx + 1, ty + 10)]), FANG, sh=None, lw=0.9, line_color=STONE_DEEP)
    for side in (-1, 1):
        fang = P([(side * 52, 88), (side * 80, 80), (side * 78, 56), (side * 70, 30), (side * 64, 26), (side * 60, 52)])
        cel(d, fang, FANG, sh=(4.0, 0.0) if side > 0 else (2.0, 0.0), tone=(204, 192, 164), lw=1.4, line_color=STONE_DEEP,
            hi=(2.0, 0.0), hi_tone=(255, 252, 238))
        low = P([(side * 104, 0), (side * 82, 0), (side * 84, 20), (side * 92, 42), (side * 98, 22)])
        cel(d, low, FANG, sh=(3.0, 0.0), tone=(204, 192, 164), lw=1.3, line_color=STONE_DEEP)
    # moss at its foot, and cracks
    for side in (-1, 1):
        foot = P([(side * 112, 0), (side * 226, 0), (side * 244, 16), (side * 226, 30), (side * 196, 20), (side * 168, 28), (side * 138, 18),
                  (side * 118, 14)])
        clipped(d, head, lambda l, foot=foot: cel(l, foot, MOSS_DARK, sh=None, lw=1.0, line_color=ink(MOSS_DARK)))
    k = mix(STONE_DEEP, STONE, 0.25)
    d.line([S(-158, 152), S(-150, 138), S(-160, 124), S(-152, 112)], fill=k, width=1.2)
    d.line([S(128, 64), S(138, 50), S(130, 36), S(136, 20)], fill=k, width=1.2)
    d.line([S(60, 228), S(70, 214), S(64, 206)], fill=k, width=1.1)
    # the fig rooted on its crown: its roots poured over the skull and down the face either side of the eyes to the
    # ground, gripping; a short gnarled trunk on a flare of them, a low crown of leaves
    _root(d, [S(-52, 248), S(-92, 238), S(-128, 220), S(-148, 200), S(-160, 176), S(-170, 148), S(-178, 118), S(-186, 88), S(-190, 56),
              S(-196, 26), S(-200, 0)], 13.0, 6.5)
    _root(d, [S(-170, 148), S(-200, 138), S(-224, 112), S(-238, 76), S(-246, 36), S(-250, 0)], 7.5, 4.5)
    _root(d, [S(-24, 252), S(18, 248), S(58, 238), S(100, 224), S(130, 208), S(148, 190), S(158, 164), S(166, 134), S(176, 104), S(190, 72),
              S(200, 38), S(206, 0)], 12.0, 6.0)
    _root(d, [S(158, 164), S(192, 158), S(218, 136), S(232, 104), S(240, 70)], 6.5, 3.0)
    _root(d, [S(-32, 250), S(-26, 232), S(-14, 216), S(-8, 200), S(-10, 190)], 6.5, 2.6)
    _root(d, [S(-46, 252), S(-80, 258), S(-108, 254), S(-126, 246)], 6.0, 2.6)
    _root(d, [S(100, 224), S(112, 240), S(128, 250)], 4.5, 2.2)
    _root(d, [S(-186, 88), S(-160, 74), S(-150, 56)], 4.0, 2.0)
    _root(d, [S(190, 72), S(168, 58), S(164, 40)], 4.0, 2.0)
    trunk = [S(-36, 244), S(-44, 258), S(-34, 272), S(-38, 284)]
    cel(d, Limb(trunk, [24, 16, 12, 10], cap=True, cap0=True), ROOT, sh=(6.0, 0.0), tone=ROOT_SHADE, lw=1.4, line_color=ink(ROOT),
        hi=(3.0, 0.0), hi_tone=ROOT_LIT)
    for (b0, b1, w) in (((-40, 276), (-96, 286), 6.0), ((-36, 280), (10, 292), 6.0), ((-38, 282), (-60, 298), 4.5)):
        cel(d, Limb([S(*b0), S(*b1)], [w, w * 0.6], cap=True, cap0=True), ROOT, sh=None, lw=1.1, line_color=ink(ROOT))
    for (cx, cz, rx, ry, col, sd) in ((-112, 288, 40, 14, LEAF_DARK, 1), (20, 292, 42, 14, LEAF_DARK, 2), (-46, 300, 60, 17, LEAF, 3)):
        _clump(d, *S(cx, cz), rx, ry, col, sd)
    # knots where the roots part
    for (x, z, r) in ((-170, 148, 6.5), (158, 164, 6.0), (-186, 88, 4.5), (190, 72, 4.5)):
        cel(d, Ell(*S(x, z), r, r * 0.8), ROOT_LIT, sh=(1.5, 0.0), tone=ROOT, lw=1.0, line_color=ink(ROOT))
    # vines hanging from its brow and the sides of its skull, and over the corners of its jaws
    for (x, z, ln, sd) in ((-212, 186, 110, 1), (-176, 214, 70, 2), (-134, 232, 40, 3), (-96, 242, 24, 9), (118, 236, 34, 4),
                           (156, 220, 64, 5), (198, 192, 116, 6), (232, 140, 60, 7), (-118, 74, 38, 8), (122, 72, 30, 10)):
        pts = [S(x + 3 * math.sin(t * 1.3 + sd), z - t * ln / 8.0) for t in range(9)]
        _leafy(d, pts, sd, size=5.0, every=8.0)


def _stela(d, g, m, lean=0.0, broken=False, seed=0):
    """A stela of the temple's stone on one cell, front on: a slab three people tall, its face carved with a jaguar's
    mask at its head and columns of glyphs below, a step at its foot, moss on its top and a vine up its side; leaning
    `lean` units to the right at its top, or snapped off and its top lying at its foot."""
    ox, oy = m.at(0, 0)
    top_z = 98.0 if broken else 142.0
    W, D = 21.0, 8.0          # half its width; how deep its top shows

    def S(x, z):
        return (ox + x + lean * z / 142.0, oy - z)
    pool(d, ox + 8, oy + 3, 30, 10, 70)
    # its step
    box(d, m, -0.48, -0.48, 0.48, 0.48, 0, 8, STONE, top=STONE_LIT, right=STONE_SHADE, lw=1.2)
    # the slab: its face, its right side in shade, its top
    face = Poly([S(-W, 6), S(W, 6), S(W, top_z), S(-W, top_z)])
    side = Poly([S(W, 6), S(W + D * 0.7, 6 + D), S(W + D * 0.7, top_z + D), S(W, top_z)])
    if broken:
        crown = Poly([S(-W, top_z), S(-W * 0.4, top_z + 9), S(W * 0.1, top_z + 3), S(W, top_z + 12), S(W + D * 0.7, top_z + D + 10),
                      S(W * 0.2 + D, top_z + D + 6), S(-W + D * 0.6, top_z + D + 2)])
        face = Poly([S(-W, 6), S(W, 6), S(W, top_z + 12), S(W * 0.1, top_z + 3), S(-W * 0.4, top_z + 9), S(-W, top_z)])
    else:
        crown = Poly([S(-W, top_z)] + [S(W * math.cos(math.radians(a)), top_z + 9 * math.sin(math.radians(a))) for a in range(180, -1, -20)]
                     + [S(W + D * 0.7, top_z + D), S(W * 0.4 + D * 0.7, top_z + D + 8), S(-W + D * 0.7, top_z + D + 3)])
    cel(d, side, STONE_SHADE, sh=None, lw=1.4, line_color=STONE_DEEP)
    cel(d, face, STONE, sh=(10.0, 0.0), tone=STONE_SHADE, lw=1.7, line_color=STONE_DEEP, hi=(4.0, 0.0), hi_tone=STONE_LIT)
    L_ = d.sub()
    face.draw(L_, fill=STONE_DEEP + (150,))
    face.shift(-4.0, 0).draw(L_, fill=(0, 0, 0, 0))
    d.merge(L_)
    cel(d, crown, MOSS, sh=(0.0, -2.0), tone=MOSS_LIT, lw=1.2, line_color=MOSS_DARK)
    # the jaguar's mask at its head (on a whole one): round ears, a scowl, eyes of jade, a muzzle and fangs
    k = STONE_DEEP
    if not broken:
        mz = top_z - 24
        for sd in (-1, 1):
            cel(d, Ell(*S(sd * 12, mz + 16), 6.0, 5.0), STONE_SHADE, sh=None, lw=1.0, line_color=k)
            Ell(*S(sd * 12, mz + 15), 2.8, 2.4).draw(d, fill=MOSS_DARK)
        mask = Poly([S(-17, mz + 12), S(17, mz + 12), S(16, mz - 6), S(9, mz - 18), S(-9, mz - 18), S(-16, mz - 6)])
        cel(d, mask, STONE_SHADE, sh=(3.0, 0.0), tone=mix(STONE_SHADE, STONE_DEEP, 0.35), lw=1.2, line_color=k)
        for sd in (-1, 1):
            d.line([S(sd * 2, mz + 6), S(sd * 14, mz + 9)], fill=k, width=1.6)
            e = Poly([S(sd * 3, mz + 3), S(sd * 13, mz + 6), S(sd * 12, mz), S(sd * 4, mz - 1)])
            e.draw(d, fill=JADE, outline=k, width=0.9)
            if g is not None:
                glow_shape(g, e, JADE, 200)
            d.line([S(sd * 6, mz - 12), S(sd * 6.5, mz - 20)], fill=FANG, width=2.2)
        Ell(*S(0, mz - 5), 4.5, 3.0).draw(d, fill=(150, 98, 86))
        d.line([S(-8, mz - 11), S(0, mz - 9), S(8, mz - 11)], fill=k, width=1.1)
    # columns of glyphs: blocks with rounded corners, each carved with a face, a curl, a knot or a shell
    rows = 3 if broken else 4
    z0 = 16
    for r in range(rows):
        for c in (-1, 1):
            zc = z0 + r * 22 + 9
            xc = c * 10
            blk = Poly(arc_pts(S(xc, zc)[0], S(xc, zc)[1], 8.4, 8.4, 0, 360, 12)[:-1])
            blk = Poly([S(xc - 8, zc - 5), S(xc - 5, zc - 8), S(xc + 5, zc - 8), S(xc + 8, zc - 5), S(xc + 8, zc + 5), S(xc + 5, zc + 8),
                        S(xc - 5, zc + 8), S(xc - 8, zc + 5)])
            blk.draw(d, fill=shade(STONE, 0.45), outline=mix(k, STONE, 0.15), width=1.1)
            d.line([S(xc - 5, zc - 8.6), S(xc + 5, zc - 8.6), S(xc + 8.6, zc - 5)], fill=STONE_LIT, width=1.0)
            kind = int(_h(seed + r * 3.3, c + 1.7) * 4)
            cx_, cy_ = S(xc, zc)
            if kind == 0:      # a face: two eyes and a mouth
                Ell(cx_ - 3, cy_ - 1.5, 1.6, 1.6).draw(d, fill=k)
                Ell(cx_ + 3, cy_ - 1.5, 1.6, 1.6).draw(d, fill=k)
                d.line(arc_pts(cx_, cy_ + 1, 3.5, 2.5, 20, 160, 6), fill=k, width=1.0)
            elif kind == 1:    # a curl
                d.line(arc_pts(cx_, cy_, 4.5, 4.5, 200, 520, 14), fill=k, width=1.1)
                Ell(cx_ + 0.8, cy_ + 0.4, 1.4, 1.4).draw(d, fill=k)
            elif kind == 2:    # a knot of three dots under a bar
                d.line([(cx_ - 5, cy_ - 3), (cx_ + 5, cy_ - 3)], fill=k, width=1.2)
                for dx in (-3.5, 0, 3.5):
                    Ell(cx_ + dx, cy_ + 2, 1.5, 1.5).draw(d, fill=k)
            else:              # a shell
                d.line(arc_pts(cx_, cy_ + 3, 5, 6, 180, 360, 8), fill=k, width=1.1)
                d.line([(cx_, cy_ + 3), (cx_, cy_ - 3)], fill=k, width=0.9)
    # moss at its foot, a vine up its side
    cel(d, Poly([S(-W, 6), S(W, 6), S(W, 14), S(8, 18), S(-6, 12), S(-W, 16)]), MOSS_DARK, sh=None, lw=0.9, line_color=ink(MOSS_DARK))
    if not broken:
        # offerings on its step: a clay bowl heaped with cacao pods and a cob of maize, left this morning
        bx, by = m.at(0.3, 0.3, 8)
        cel(d, Poly(arc_pts(bx, by - 1, 7, 3.6, 0, 180, 8)), (190, 104, 62), sh=(1.6, 0), tone=(140, 70, 50), lw=1.0)
        for (dx, col) in ((-3, (170, 80, 40)), (2, (200, 120, 50))):
            cel(d, Ell(bx + dx, by - 3, 3.0, 2.0), col, sh=(0.8, 0.6), lw=0.7)
        cel(d, Ell(bx + 5, by - 4, 2.0, 3.6), (250, 210, 80), sh=(0.6, 0), tone=(220, 170, 50), lw=0.7)
    _leafy(d, [S(-W + 2, 8), S(-W - 2, 30), S(-W + 3, 52), S(-W - 1, 74), S(-W + 4, 90)], seed + 4, size=3.6, every=7.0)
    if broken:
        # its top, lying at its foot
        tx, ty = ox + 18, oy + 6
        cel(d, Poly([(tx - 14, ty - 2), (tx + 22, ty - 8), (tx + 26, ty - 1), (tx - 10, ty + 5)]), STONE, sh=(0.0, -2.0), tone=STONE_LIT, lw=1.2,
            line_color=STONE_DEEP)


@landmark("jaguar_stela", size=(76, 176), anchor=(36, 162), cells=rect(1, 1), glow=dict(period=3600, lo=0.3, hi=1.0))
def jaguar_stela(d, g, m):
    """A stela of the temple's court: a slab three people tall, a jaguar's mask with eyes of jade at its head and
    glyphs carved down its face."""
    _stela(d, g, m, seed=1)


@landmark("jaguar_stela_leaning", size=(84, 176), anchor=(36, 162), cells=rect(1, 1), glow=dict(period=4200, lo=0.25, hi=0.9))
def jaguar_stela_leaning(d, g, m):
    """...one leaning, its foot lifted by a root."""
    _stela(d, g, m, lean=12.0, seed=2)


@landmark("jaguar_stela_broken", size=(84, 130), anchor=(36, 116), cells=rect(1, 1))
def jaguar_stela_broken(d, g, m):
    """...and one snapped off, its top lying at its foot."""
    _stela(d, g, m, broken=True, seed=3)


# -- The Moon Lotus ---------------------------------------------------------------------------------------

PETAL_LIT = (255, 248, 252)      # the inside of a petal, moon-white
PETAL = (246, 222, 238)
PETAL_SHADE = (214, 184, 222)    # lilac where it turns from the light
PETAL_TIP = (244, 158, 198)      # the lotus's pink at its tips
PETAL_BACK = (236, 150, 192)     # the outside of a petal
PETAL_BACK_SHADE = (196, 112, 164)
PETAL_INK = (150, 70, 120)
POD = (252, 226, 150)            # the seed pod: the moon in its heart, a harvest moon's gold, its seeds its craters
POD_LIT = (255, 244, 196)
POD_SHADE = (220, 180, 104)
STAMEN = (255, 206, 84)
PAD = (70, 150, 84)              # its leaves: giant pads, the rims turned up
PAD_LIT = (118, 192, 98)
PAD_SHADE = (42, 108, 70)
PAD_RIM = (164, 62, 92)          # the underside of a pad's rim, red as a giant water lily's
STALK = (92, 156, 84)
STALK_SHADE = (60, 118, 70)
MOON = (226, 236, 255)           # its light
MOON_WARM = (255, 236, 246)


def _soft(g, x, y, r, col, a=1.0):
    """On a glow's picture: a soft round light at (x, y) fading out to nothing at `r`, `a` its strength (glow_dot's
    at 1)."""
    for i in range(6):
        t = i / 5.0
        over(g, Ell(x, y, r * (1 - 0.8 * t), r * (1 - 0.8 * t)), tuple(col) + (int((40 + 150 * t * t) * a),))


def _disc_cells(cx, cy, r):
    """The cells whose middles are within `r` of cell point (cx, cy): a round foot."""
    k = int(math.ceil(r)) + 1
    return [(x, y) for y in range(int(cy) - k, int(cy) + k + 1) for x in range(int(cx) - k, int(cx) + k + 1)
            if math.hypot(x - cx, y - cy) <= r]


def _proj(cx, cy, X, Y, Z):
    """A point of a round thing about picture point (cx, cy) at its foot: `X` across the screen, `Y` toward us over the
    ground and `Z` up, all in units (the ground's depth seen at half, as a cell's diamond is)."""
    return (cx + X, cy + Y * 0.5 - Z)


def _petal(cx, cy, th, r0, z0, r1, z1, w, cup=0.0, n=7):
    """A petal about (cx, cy): from its foot `r0` out from the axis and `z0` up, at `th` degrees round it (90 toward
    us), to its tip `r1` out and `z1` up, `w` at its widest, its edges raised `cup` (a petal is a spoon). Its outline on
    the picture, and its middle line."""
    a = math.radians(th)
    ux, uy = math.cos(a), math.sin(a)          # out along the ground
    tx, ty = -uy, ux                          # across it
    prof = [(0.0, 0.3), (0.14, 0.78), (0.34, 1.0), (0.56, 0.94), (0.76, 0.68), (0.9, 0.36), (1.0, 0.0)]
    left, right, mid = [], [], []
    for (t, k) in prof:
        r = r0 + (r1 - r0) * t
        z = z0 + (z1 - z0) * t + cup * 0.15 * math.sin(math.pi * t)
        hw = w * k
        X, Y = r * ux, r * uy
        mid.append(_proj(cx, cy, X, Y, z))
        left.append(_proj(cx, cy, X + tx * hw, Y + ty * hw, z + cup * k))
        right.append(_proj(cx, cy, X - tx * hw, Y - ty * hw, z + cup * k))
    return Poly(left + right[::-1]), mid


def _draw_petal(d, g, cx, cy, th, r0, z0, r1, z1, w, cup, inside, glow=0):
    """One petal drawn: its inside (moon-white, its tip pink) when it is turned to us, or its outside (pink); a tone of
    shade down the side away from the light, a vein along it, and on the glow its inside lit."""
    shape, mid = _petal(cx, cy, th, r0, z0, r1, z1, w, cup)
    if inside:
        cel(d, shape, PETAL_LIT, sh=(w * 0.22, w * 0.1), tone=PETAL_SHADE, lw=1.3, line_color=PETAL_INK)
        tip, _ = _petal(cx, cy, th, r0 + (r1 - r0) * 0.66, z0 + (z1 - z0) * 0.66, r1, z1, w * 0.62, cup * 0.6)
        clipped(d, shape, lambda l: tip.draw(l, fill=PETAL_TIP + (200,)))
        d.line(mid[1:-1], fill=mix(PETAL_SHADE, PETAL_INK, 0.25), width=0.9)
        if g is not None and glow:
            over(g, shape, PETAL_LIT + (glow,))
    else:
        cel(d, shape, PETAL_BACK, sh=(w * 0.26, w * 0.08), tone=PETAL_BACK_SHADE, lw=1.3, line_color=PETAL_INK,
            hi=(w * 0.1, w * 0.06), hi_tone=lit(PETAL_BACK, 0.6))
        d.line(mid[1:-1], fill=PETAL_BACK_SHADE, width=1.0)
        if g is not None and glow:
            over(g, shape, PETAL_TIP + (glow // 2,))
    shape.draw(d, fill=None, outline=PETAL_INK, width=1.3)


def _lotus(d, g, cx, cy, s=1.0, rings=None, pod=True):
    """A lotus open about picture point (cx, cy), its foot on the water: rings of petals (each (count, turn, r0, z0, r1,
    z1, w, cup)), the far side of each drawn before the pod and the near side after, the near ones of the cupped rings
    showing their pink outsides; the pod in its heart, the moon, ringed with gold."""
    rings = rings or ((10, 18, 30, 8, 160, 40, 36, 8), (9, 0, 26, 12, 118, 78, 32, 10), (7, 26, 20, 16, 60, 90, 22, 8))
    parts = []
    for ri, (n, turn, r0, z0, r1, z1, w, cup) in enumerate(rings):
        for i in range(n):
            th = turn + i * 360.0 / n
            parts.append((ri, th, r0 * s, z0 * s, r1 * s, z1 * s, w * s, cup * s))
    far = [p for p in parts if math.sin(math.radians(p[1])) < 0.05]
    near = [p for p in parts if math.sin(math.radians(p[1])) >= 0.05]
    # the far side: the outer ring first, then in toward the heart, each seen from inside
    for (ri, th, r0, z0, r1, z1, w, cup) in sorted(far, key=lambda p: (p[0], math.sin(math.radians(p[1])))):
        _draw_petal(d, g, cx, cy, th, r0, z0, r1, z1, w, cup, True, glow=(0, 34, 60)[ri])
    if pod:
        # the stamens, a fringe of gold round the pod, and the pod: a drum, its top the moon, seeds set in it
        for i in range(22):
            a = math.radians(i * 360 / 22.0 + 4)
            x0, y0 = _proj(cx, cy, 20 * s * math.cos(a), 20 * s * math.sin(a), 40 * s)
            x1, y1 = _proj(cx, cy, 38 * s * math.cos(a), 38 * s * math.sin(a), 60 * s + 6 * s * _h(i, 2))
            d.line([(x0, y0), (x1, y1)], fill=shade(STAMEN, 0.5), width=1.6 * s)
            Ell(x1, y1, 2.2 * s, 1.8 * s).draw(d, fill=STAMEN)
        top = _proj(cx, cy, 0, 0, 70 * s)
        foot = _proj(cx, cy, 0, 0, 54 * s)
        body = Poly(arc_pts(foot[0], foot[1], 28 * s, 14 * s, 0, 180, 12) + arc_pts(top[0], top[1], 32 * s, 16 * s, 180, 360, 14))
        cel(d, body, POD, sh=(8 * s, 0.0), tone=POD_SHADE, lw=1.3, line_color=ink(POD_SHADE))
        face = Ell(top[0], top[1], 32 * s, 16 * s)
        cel(d, face, POD_LIT, sh=(-5 * s, -3 * s), tone=POD, lw=1.3, line_color=ink(POD_SHADE))
        for (sx, sy, r) in ((0, 0, 4.0), (-15, -3, 3.4), (14, 2, 3.0), (-7, 8, 2.8), (9, 8, 3.2), (-6, -8, 2.6), (8, -7, 2.4), (-22, 5, 2.4),
                            (22, -4, 2.6), (19, 9, 2.0)):
            Ell(top[0] + sx * s, top[1] + sy * s * 0.5, r * s, r * 0.55 * s).draw(d, fill=POD_SHADE)
            Ell(top[0] + sx * s + 0.6 * s, top[1] + sy * s * 0.5 + 0.5 * s, r * 0.6 * s, r * 0.3 * s).draw(d, fill=POD_LIT)
        if g is not None:
            _soft(g, top[0], top[1] + 14 * s, 130 * s, MOON, 0.32)
            glow_shape(g, body, POD_SHADE, 150)
            glow_shape(g, face, POD, 200)
            _soft(g, top[0], top[1] - 2 * s, 46 * s, POD_LIT, 0.55)
    for (ri, th, r0, z0, r1, z1, w, cup) in sorted(near, key=lambda p: (-p[0], math.sin(math.radians(p[1])))):
        _draw_petal(d, g, cx, cy, th, r0, z0, r1, z1, w, cup, ri == 0, glow=(0, 26, 40)[ri])


def _pad(d, cx, cy, rx, notch=0.0, rim=7.0, seed=0):
    """A giant pad lying on the water about picture point (cx, cy), `rx` across: its rim turned up all round (the red of
    its underside on the far side, inside it on the near side) but for a notch at `notch` degrees, ribs from its
    middle, lit on its upper left."""
    ry = rx * 0.5
    # the rim: a band standing up round the edge, its outside red where it faces us, its inside green where it is far
    pool(d, cx + 6, cy + 4, rx * 1.02, ry * 1.0, 50)
    far_rim = Poly(arc_pts(cx, cy - rim, rx, ry, 180, 360, 24) + arc_pts(cx, cy, rx, ry, 360, 180, 24))
    cel(d, far_rim, PAD_LIT, sh=None, lw=1.2, line_color=ink(PAD_SHADE))
    face = Poly(arc_pts(cx, cy, rx, ry, 0, 360, 48)[:-1])
    cel(d, face, PAD, sh=(rx * 0.12, ry * 0.1), tone=PAD_SHADE, lw=1.3, line_color=ink(PAD_SHADE), hi=(rx * 0.06, ry * 0.06),
        hi_tone=PAD_LIT)

    # its ribs raised from its middle, each lit along one side and dark along the other; the shadow the far rim throws
    # in; the wet gloss on it and beads of water sitting in it, glinting (the sprite quality pass, 2026-12-11)
    def ribs(l):
        Poly(arc_pts(cx, cy - rim * 0.4, rx * 0.98, ry * 0.98, 180, 360, 24) + arc_pts(cx, cy + ry * 0.16, rx * 0.98, ry * 0.8, 360, 180, 24)).draw(
            l, fill=PAD_SHADE + (120,))
        for i in range(9):
            a = math.radians(i * 40 + 10)
            tip = (cx + rx * 0.95 * math.cos(a), cy + ry * 0.95 * math.sin(a))
            l.line([(cx, cy), tip], fill=PAD_SHADE, width=2.2)
            l.line([(cx - 1.0, cy - 0.8), (tip[0] - 1.0, tip[1] - 0.8)], fill=PAD_LIT, width=1.0)
        for (u, v, r) in ((-0.42, -0.2, 3.2), (0.3, 0.25, 2.4), (-0.1, 0.45, 2.0), (0.5, -0.3, 1.8)):
            bx_, by_ = cx + rx * u, cy + ry * v
            Ell(bx_, by_, r, r * 0.7).draw(l, fill=(176, 220, 214))
            Ell(bx_ + r * 0.25, by_ + r * 0.2, r * 0.6, r * 0.4).draw(l, fill=(110, 170, 150))
            Ell(bx_ - r * 0.35, by_ - r * 0.25, r * 0.35, r * 0.25).draw(l, fill=(255, 255, 255))
    clipped(d, face, ribs)
    Ell(cx, cy, rx * 0.06, ry * 0.08).draw(d, fill=PAD_SHADE)
    near_rim = Poly(arc_pts(cx, cy, rx, ry, 0, 180, 24) + arc_pts(cx, cy - rim, rx, ry, 180, 0, 24))
    cel(d, near_rim, PAD_RIM, sh=(rx * 0.1, 0.0), tone=shade(PAD_RIM, 0.8), lw=1.3, line_color=ink(PAD_RIM))
    d.line(arc_pts(cx, cy - rim, rx, ry, 0, 180, 24), fill=PAD_LIT, width=1.6)
    d.line(arc_pts(cx, cy - rim + 1.6, rx, ry, 10, 170, 24), fill=lit(PAD_RIM, 0.5), width=0.9)
    # the notch: a cut in the rim and the face, where the water shows
    a, da = math.radians(notch), math.radians(9)
    Poly([(cx + rx * 0.4 * math.cos(a), cy + ry * 0.4 * math.sin(a)), (cx + rx * 1.02 * math.cos(a - da), cy + ry * 1.02 * math.sin(a - da)),
          (cx + rx * 1.02 * math.cos(a - da), cy + ry * 1.02 * math.sin(a - da) - rim - 1),
          (cx + rx * 1.02 * math.cos(a + da), cy + ry * 1.02 * math.sin(a + da) - rim - 1),
          (cx + rx * 1.02 * math.cos(a + da), cy + ry * 1.02 * math.sin(a + da))]).draw(d, fill=CLEAR)


LOTUS_C = (-2.0, -2.0)       # its middle, from its anchor (the nearest cell of its round foot)


@landmark("moon_lotus", size=(380, 240), anchor=(190, 214), cells=_disc_cells(LOTUS_C[0], LOTUS_C[1], 2.9),
          glow=dict(period=4200, lo=0.55, hi=1.0),
          lights=[dict(x=0, y=-80, w=360, rgb=(0.86, 0.9, 1.0), a=0.6, mode="pulse"),
                  dict(x=0, y=-20, w=220, rgb=(1.0, 0.86, 0.96), a=0.35, mode="pulse")],
          emit=[dict(x=0, y=-96, sx=60, sy=26, kind="motes", rate=4, rgb=(0.92, 0.94, 1.0)),
                dict(x=0, y=-40, sx=120, sy=20, kind="mist", rate=2, rgb=(0.9, 0.92, 1.0))])
def moon_lotus(d, g, m):
    """The Moon Lotus: a lotus as wide as a house open on the black water, three rings of petals moon-white inside and
    pink without, the near ones of the cupped rings showing their pink outsides, and in its heart its pod, which is the
    moon: pale gold, ringed with gold stamens, and all of it lit from within, its light on the water round it."""
    cx, cy = m.at(*LOTUS_C)
    # its light on the black water round it, and its shadow under it
    if g is not None:
        for (k, a) in ((1.0, 26), (0.74, 30), (0.5, 34)):
            over(g, Ell(cx, cy + 6, 190 * k, 70 * k), MOON + (a,))
        for i in range(6):
            yy = cy + 22 + i * 8
            over(g, Ell(cx + (i % 2) * 8 - 4, yy, 64 - i * 8, 2.6), MOON_WARM + (150 - i * 20,))
    pool(d, cx + 10, cy + 8, 150, 52, 54)
    # ripples where its petals meet the water
    for (k, a) in ((1.08, 90), (1.22, 60)):
        d.line(arc_pts(cx, cy + 4, 158 * k, 60 * k, 10, 170, 30), fill=(150, 196, 200, a), width=1.2)
    _lotus(d, g, cx, cy)


def _stalk(d, pts, w):
    """A lotus's stalk through `pts`, from the water up, `w` thick: green, a tone darker down its right."""
    cel(d, Limb(pts, [w] * len(pts), cap=True, cap0=False), STALK, sh=(w * 0.5, 0.0), tone=STALK_SHADE, lw=1.2, line_color=ink(STALK_SHADE))
    # the ring of ripples where it stands in the water
    x, y = pts[0]
    d.line(arc_pts(x, y, w * 3.2, w * 1.3, 0, 360, 20), fill=(150, 196, 200, 110), width=1.0)


def _bud(d, g, x, y, h, w, tilt=0.0, part=0.0):
    """A lotus bud standing on its stalk out of the water at picture point (x, y): its foot `h` up, `w` across at its
    widest, a teardrop of pink petals closed to a point over its light, its point leaning `tilt` units; `part` how far
    its outer petals have opened (0 shut), the light inside showing between them."""
    bx, by = x + tilt * 0.35, y - h
    L = w * 1.7                                   # how tall the bud is
    tip = (bx + tilt, by - L)
    _stalk(d, [(x, y), (x + tilt * 0.08, y - h * 0.5), (bx, by + 4)], max(2.6, w * 0.12))

    def drop(cx, half, tipx, tipy, foot=0.0):
        """A teardrop from (cx, by + foot) bulging `half` either side to a point at (tipx, tipy)."""
        left = bez((cx, by + foot), (cx - half * 1.5, by - L * 0.34), (tipx, tipy), 10)
        right = bez((tipx, tipy), (cx + half * 1.5, by - L * 0.34), (cx, by + foot), 10)
        return Poly(left + right[1:])
    if part > 0:
        # the inner petals still closed, lit, the outer ones parted from them
        inner = drop(bx, w * 0.3, tip[0], tip[1] + L * 0.1)
        cel(d, inner, PETAL_LIT, sh=(w * 0.1, 0.0), tone=PETAL, lw=1.1, line_color=PETAL_INK)
        if g is not None:
            over(g, inner, POD_LIT + (230,))
        for sd in (-1, 1):
            ox_ = bx + sd * w * 0.5 * part
            pt = Poly(bez((bx, by + 3), (ox_ + sd * w * 0.5, by - L * 0.3), (ox_ + sd * w * 0.36 * part, by - L * 0.86), 8)
                      + bez((ox_ + sd * w * 0.36 * part, by - L * 0.86), (ox_ - sd * w * 0.06, by - L * 0.36), (bx, by + 3), 8)[1:])
            cel(d, pt, PETAL_BACK, sh=(w * 0.12, 0.0), tone=PETAL_BACK_SHADE, lw=1.2, line_color=PETAL_INK)
            clipped(d, pt, lambda l, ox_=ox_: Ell(ox_ + sd * w * 0.3 * part, by - L * 0.85, w * 0.4, w * 0.4).draw(l, fill=PETAL_TIP))
    else:
        body = drop(bx, w * 0.5, tip[0], tip[1])
        cel(d, body, PETAL_BACK, sh=(w * 0.16, 0.0), tone=PETAL_BACK_SHADE, lw=1.3, line_color=PETAL_INK, hi=(w * 0.08, 0.0),
            hi_tone=PETAL)
        # the outer petals' edges curving up it, its tip a deeper pink
        clipped(d, body, lambda l: Ell(tip[0] - tilt * 0.1, tip[1] + L * 0.16, w * 0.42, L * 0.26).draw(l, fill=PETAL_TIP))
        for sd in (-0.55, 0.3):
            d.line(bez((bx + sd * w * 0.3, by - 2), (bx + sd * w * 0.9, by - L * 0.45), (tip[0] - sd * 2, tip[1] + L * 0.1), 8),
                   fill=PETAL_INK, width=1.0)
    # its sepals, green, under it
    for sd in (-1, 1):
        cel(d, Poly([(bx, by + 6), (bx + sd * w * 0.46, by - L * 0.12), (bx + sd * w * 0.2, by + 4)]), STALK, sh=None, lw=0.9,
            line_color=ink(STALK_SHADE))
    if g is not None:
        _soft(g, bx + tilt * 0.4, by - L * 0.45, w * 0.95, PETAL, 0.45)
        _soft(g, tip[0] - tilt * 0.2, tip[1] + L * 0.22, w * 0.42, MOON_WARM, 0.75)


@landmark("lotus_bud", size=(84, 186), anchor=(42, 174), cells=rect(1, 1), glow=dict(period=3300, lo=0.35, hi=1.0),
          lights=[dict(x=0, y=-120, w=70, rgb=(1.0, 0.86, 0.96), a=0.3, mode="pulse")])
def lotus_bud(d, g, m):
    """One of the Moon Lotus's buds, standing out of the black water on its stalk as tall as three people, shut, pink,
    its light glowing through the tip of it."""
    x, y = m.at(0, 0)
    _bud(d, g, x, y, 104, 32, tilt=5.0)


@landmark("lotus_bud_bent", size=(96, 160), anchor=(40, 148), cells=rect(1, 1), glow=dict(period=3900, lo=0.3, hi=0.9),
          lights=[dict(x=10, y=-92, w=60, rgb=(1.0, 0.86, 0.96), a=0.25, mode="pulse")])
def lotus_bud_bent(d, g, m):
    """...a shorter one, its stalk bent and its bud nodding."""
    x, y = m.at(0, 0)
    _bud(d, g, x, y, 80, 28, tilt=14.0)


@landmark("lotus_bud_open", size=(100, 180), anchor=(50, 168), cells=rect(1, 1), glow=dict(period=2800, lo=0.4, hi=1.0),
          lights=[dict(x=0, y=-112, w=90, rgb=(0.9, 0.92, 1.0), a=0.35, mode="pulse")],
          emit=[dict(x=0, y=-120, sx=6, sy=4, kind="motes", rate=1, rgb=(0.92, 0.94, 1.0))])
def lotus_bud_open(d, g, m):
    """...and one opening, its petals parting on the light inside it."""
    x, y = m.at(0, 0)
    _bud(d, g, x, y, 96, 36, tilt=-3.0, part=0.8)


@landmark("lotus_pad", size=(150, 86), anchor=(74, 56), cells=_disc_cells(-1.0, -1.0, 1.6))
def lotus_pad(d, g, m):
    """A pad of the Moon Lotus's, lying on the black water: three people across, its rim turned up all round but for
    its notch, red under the rim, its ribs from its middle."""
    cx, cy = m.at(-1.0, -1.0)
    _pad(d, cx, cy + 4, 62, notch=60, rim=8.0, seed=1)


@landmark("lotus_pad_small", size=(110, 66), anchor=(54, 44), cells=_disc_cells(-0.5, -0.5, 1.1))
def lotus_pad_small(d, g, m):
    """...and a smaller one, its notch turned the other way."""
    cx, cy = m.at(-0.5, -0.5)
    _pad(d, cx, cy + 3, 42, notch=150, rim=6.0, seed=2)
