"""The Citadel's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Kingsblade, a sword the height
of a tower driven into a mound of rock on the heath, banners tied to its guard and a shaft of light on it, the
shields of those who tried laid round it; and the King's Game, a chess board laid in the pastures with pieces
three and four characters tall in the middle of a game, white marble against black. The Citadel is the hub at
noon, green and bright, where lights show nothing and an added glow little: both are carried by size and by
silhouette (a sword, a king, a knight read at a glance), and what is lit in them is painted over (`blend="over"`).
A chess piece is turned on a lathe (the kit's `lathe`: a round solid from its outline); one lies toppled in the
meadow, its sections laid along the ground (`_lying`)."""

import math

from generate_landmarks import band, done  # noqa: E402
from generate_landmarks import (CELL_UNITS, TOWARD_LIGHT, TOWARD_VIEW, Ell, Limb, Poly, arc_pts, bez, blob, cel,  # noqa: F401
                                clip_to, clipped, glow_dot, glow_shape, hull, ink, landmark, lathe, lit, mask_of, mix,
                                over, pool, rect, shade, solid, stroke, tones, HW, HH)

# -- The King's Game -------------------------------------------------------------------------------------

WHITE = (240, 236, 224)        # white marble, a little warm
WHITE_DARK = (190, 190, 210)   # ...its shade, cool
WHITE_TOP = (253, 251, 245)
WHITE_SHINE = (255, 255, 252)
BLACK = (70, 66, 86)           # black marble, a little violet
BLACK_DARK = (42, 38, 54)
BLACK_TOP = (122, 118, 142)
BLACK_SHINE = (140, 136, 162)
GLINT = (255, 250, 228)

SIDES = {"white": (WHITE, WHITE_DARK, WHITE_TOP, WHITE_SHINE), "black": (BLACK, BLACK_DARK, BLACK_TOP, BLACK_SHINE)}

# every piece's foot: a disc, a ledge, a bevel, then in toward its stem (out to its cell's corners: a piece of
# a cell's width was a stick)
BASE = [(0, 19.5), (8, 19.5), (8, 17.4), (12, 16.8), (16, 14.6)]


def _side(colour):
    col, dark, top, shine = SIDES[colour]
    return dict(col=col, dark=dark, top=top, shine=shine)


GILT = (236, 186, 72)
GILT_LIT = (255, 230, 140)
VEIN = {"white": ((196, 192, 214), (218, 196, 150)), "black": ((132, 126, 160), (106, 100, 132))}
BOUNCE = {"white": (222, 220, 236), "black": (104, 100, 130)}


def _turned(d, m, prof, colour, x=0.0, y=0.0, rings=(), gilt=()):
    """A piece turned on the lathe in its marble (2026-12-11): veined, a bounce of light up its shaded side, its
    lit side's edge beveled, and gilt bands at the heights `gilt` ((z, half-width at it, thickness))."""
    s = _side(colour)
    mass = lathe(d, m, x, y, prof, s["col"], dark=s["dark"], top=s["top"], shine=s["shine"], lw=1.6, rings=rings, term=0.36)
    cx, cy = m.at(x, y)
    top = max(z for (z, _) in prof)
    v0, v1 = VEIN[colour]

    def veins(L):
        for (k, (u, z0, z1, col)) in enumerate(((-9, 6, 0.55, v0), (6, 0.2, 0.9, v1), (-2, 0.45, 1.0, v0))):
            za, zb = (z0 if z0 > 1 else z0 * top), z1 * top
            pts = [(cx + u + 7 * math.sin(t * 5.0 + k) * (1 - t * 0.5) + (t - 0.5) * 12, cy - za - (zb - za) * t) for t in (i / 10.0 for i in range(11))]
            L.line(pts, fill=col, width=0.8)
            L.line(pts[3:7], fill=col, width=1.4)
    clip_to(d, mass, veins)
    band(d, mass, (0.95, 0.3), 2.2, BOUNCE[colour] + (255,))
    band(d, mass, (-0.9, -0.4), 1.2, s["shine"] + (255,))
    for (z, r, t) in gilt:
        def ring_(L, z=z, r=r, t=t):
            Poly(arc_pts(cx, cy - z, r, r * 0.5, 0, 180, 16) + arc_pts(cx, cy - z - t, r, r * 0.5, 180, 0, 16)).draw(L, fill=GILT)
            L.line(arc_pts(cx, cy - z - t * 0.6, r, r * 0.5, 100, 170, 6), fill=GILT_LIT, width=1.0)
            L.line(arc_pts(cx, cy - z, r, r * 0.5, 0, 50, 6), fill=shade(GILT, 1.0), width=1.2)
        clip_to(d, mass, ring_)
    return mass


def _ball(d, m, z, r, colour, x=0.0, y=0.0):
    """A ball on a piece: round on the screen, lit on its upper left."""
    s = _side(colour)
    cx, cy = m.at(x, y, z)
    cel(d, Ell(cx, cy, r, r), s["col"], sh=(r * 0.38, r * 0.3), tone=s["dark"], lw=1.5)
    Ell(cx - r * 0.38, cy - r * 0.4, r * 0.3, r * 0.22).draw(d, fill=s["shine"])


def _pool(d, m, r=21):
    x, y = m.at(0, 0)
    pool(d, x + 5, y + 2, r, r * 0.46, 74)


def _glint(g, x, y, r):
    """The sun caught on marble: a four-pointed twinkle, painted over (it is noon)."""
    if g is None:
        return
    k = r * 0.22
    for (rr, a) in ((r * 1.9, 70), (r, 255)):
        kk = rr * 0.22
        over(g, Poly([(x, y - rr), (x + kk, y - kk), (x + rr, y), (x + kk, y + kk), (x, y + rr), (x - kk, y + kk), (x - rr, y),
                      (x - kk, y - kk)]), GLINT + (a,))
    over(g, Ell(x, y, k * 1.4, k * 1.4), (255, 255, 255, 255))


PAWN = BASE + [(22, 12.2), (32, 10.8), (42, 10.6), (46, 11.6), (48, 16.0), (54, 16.0), (54, 11.0), (57, 10.0)]
ROOK = BASE + [(22, 15.2), (84, 13.6), (86, 16.4), (93, 16.4), (93, 15.0), (98, 17.4), (112, 18.4)]
BISHOP = BASE + [(22, 12.0), (38, 10.0), (62, 9.4), (70, 10.6), (73, 16.2), (79, 16.2), (79, 12.0),
                 (84, 12.6), (92, 15.2), (102, 16.4), (112, 16.0), (122, 13.8), (131, 10.2), (139, 5.6), (143, 1.5)]
QUEEN = BASE + [(22, 12.6), (42, 10.4), (70, 9.8), (86, 11.0), (89, 16.6), (96, 16.6), (96, 12.0),
                (104, 12.4), (114, 13.8), (124, 16.8), (132, 19.0), (136, 19.2), (136, 15.0), (141, 12.6), (146, 8.0)]
KING = BASE + [(22, 12.8), (44, 10.8), (76, 10.2), (92, 11.4), (95, 17.2), (102, 17.2), (102, 12.2),
               (110, 12.6), (126, 16.4), (138, 19.0), (138, 19.8), (143, 19.8), (143, 16.0), (148, 14.4), (152, 10.8), (156, 5.0)]


def pawn(d, g, m, colour):
    _pool(d, m)
    _turned(d, m, PAWN, colour, gilt=((48, 16.0, 2.4),))
    _ball(d, m, 75, 18.5, colour)


def rook(d, g, m, colour):
    """A tower: a body, a band, and its crown of battlements, the inside of it dark."""
    s = _side(colour)
    _pool(d, m)
    _turned(d, m, ROOK, colour, rings=(98,), gilt=((93, 15.0, 2.6),))
    cx, cy = m.at(0, 0)
    R, Rin, z0, z1 = 18.4, 12.0, 112.0, 127.0

    def ring_part(a0, a1, r, z):
        return arc_pts(cx, cy - z, r, r * 0.5, a0, a1, 6)
    # the floor inside the crown, dark, and the back merlons' inner faces round it
    Ell(cx, cy - z0, R, R * 0.5).draw(d, fill=s["top"], outline=ink(s["col"]), width=1.0)
    Ell(cx, cy - z0 + 0.5, Rin, Rin * 0.5).draw(d, fill=shade(s["dark"], 0.8))
    k = ink(s["col"])
    for (a0, a1) in [(196, 244), (268, 316)]:                # the back ones: their inner faces show
        face = Poly(ring_part(a0, a1, Rin, z0) + ring_part(a1, a0, Rin, z1))
        face.draw(d, fill=s["dark"], outline=k, width=1.0)
        tp = Poly(ring_part(a0, a1, R, z1) + ring_part(a1, a0, Rin, z1))
        tp.draw(d, fill=s["top"], outline=k, width=1.0)
    for (a0, a1) in [(-20, 28), (66, 114), (152, 200)]:       # the front ones
        side = Poly(ring_part(a0, a1, R, z0) + ring_part(a1, a0, R, z1))
        side.draw(d, fill=s["col"] if a0 > 50 else s["dark"], outline=k, width=1.3)
        tp = Poly(ring_part(a0, a1, R, z1) + ring_part(a1, a0, Rin, z1))
        tp.draw(d, fill=s["top"], outline=k, width=1.0)
    # a loophole
    Poly([(cx - 2.0, cy - 66), (cx + 2.0, cy - 66), (cx + 2.0, cy - 50), (cx - 2.0, cy - 50)]).draw(d, fill=shade(s["dark"], 0.6))


def bishop(d, g, m, colour):
    """A mitre on a stem, a slit cut across it, a little ball on its point."""
    s = _side(colour)
    _pool(d, m)
    mass = _turned(d, m, BISHOP, colour, gilt=((73, 16.2, 3.0),))
    cx, cy = m.at(0, 0)
    # the slit: a cut across the mitre's front, high on the left down to the right
    slit = Poly([(cx - 5.5, cy - 128), (cx - 0.5, cy - 130), (cx + 15.0, cy - 104), (cx + 10.4, cy - 100)])
    clip_to(d, mass, lambda l: (slit.draw(l, fill=shade(s["dark"], 0.8)),
                                l.line([(cx - 5.5, cy - 128), (cx + 10.4, cy - 100)], fill=s["shine"], width=1.2)))
    _ball(d, m, 149, 6.6, colour)
    if colour == "white":
        _glint(g, cx - 7, cy - 112, 5)


def queen(d, g, m, colour):
    """A tall stem, a collar, a crown flaring to a coronet of points, a ball on top."""
    s = _side(colour)
    _pool(d, m)
    _turned(d, m, QUEEN, colour, rings=(104,), gilt=((89, 16.6, 3.4), (132, 19.0, 2.6)))
    cx, cy = m.at(0, 0)
    k = ink(s["col"])
    # the coronet: points standing round the rim, the back ones first
    for i in sorted(range(8), key=lambda i: math.sin(math.radians(i * 45 + 22.5))):
        a = math.radians(i * 45 + 22.5)
        x_, y_ = cx + 17.6 * math.cos(a), cy - 136 + 8.8 * math.sin(a)
        front = math.sin(a) > 0
        col = (s["col"] if math.cos(a) < 0.2 else s["dark"]) if front else s["top"]
        cel(d, Poly([(x_ - 5.6, y_ + 1.5), (x_ + 5.6, y_ + 1.5), (x_ + 0.6, y_ - 12.5)]), col, sh=None, lw=1.1, line_color=k)
    _ball(d, m, 154, 8.6, colour)
    if g is not None:
        _glint(g, cx - 3, cy - 157, 6 if colour == "white" else 4.5)


def king(d, g, m, colour):
    """The tallest: a stem, a collar, a crown flaring to a rim, a dome, and on it a cross."""
    s = _side(colour)
    _pool(d, m)
    _turned(d, m, KING, colour, rings=(110,), gilt=((95, 17.2, 3.4), (138, 19.4, 2.8)))
    cx, cy = m.at(0, 0)

    def block(x0, z0, x1, z1):
        cel(d, Poly([(cx + x0, cy - z0), (cx + x1, cy - z0), (cx + x1, cy - z1), (cx + x0, cy - z1)]), GILT, sh=(3.0, 0.0),
            tone=shade(GILT, 1.0), hi=(1.0, 0.0), hi_tone=GILT_LIT, lw=1.4)
    # the cross: an upright and its arm, each a little block with its side in shade
    block(-5.0, 153, 5.0, 188)
    block(-15.0, 168, 15.0, 178)
    d.line([(cx - 3.0, cy - 186), (cx - 3.0, cy - 155)], fill=(255, 246, 200), width=1.2)
    cel(d, Ell(cx, cy - 173, 3.0, 3.0), (214, 56, 70) if colour == "white" else (70, 110, 214), sh=(0.8, 0.8), lw=0.8)
    if g is not None:
        _glint(g, cx - 1, cy - 180, 7 if colour == "white" else 5)


def knight(d, g, m, colour, facing=-1):
    """A horse's head and neck on a foot, facing across the screen (`facing` -1 to the left, 1 to the right),
    a mane of ridges down its neck."""
    s = _side(colour)
    prof = BASE + [(20, 15.6), (24, 16.4), (28, 16.4), (28, 13.6)]
    _pool(d, m)
    _turned(d, m, prof, colour)
    cx, cy = m.at(0, 0)
    f = facing
    W = 1.22     # how much wider than it was first drawn

    def P(pts):
        return Poly([(cx + f * x * W, cy - z) for (x, z) in pts])
    head = [(-11, 28), (-15, 44), (-13, 63), (-21, 75), (-31, 81), (-42, 84), (-47.5, 90), (-48.5, 98), (-43, 105), (-31, 112),
            (-19, 125), (-11, 133), (-9, 148), (-4, 138), (1, 146), (6, 133), (13, 125), (18.5, 109), (20.6, 91), (19.6, 71), (17, 49),
            (13, 28)]
    shade_side = [(4, 28), (10, 51), (12, 73), (12, 93), (9, 111), (6, 125), (6, 133), (13, 125), (18.5, 109), (20.6, 91), (19.6, 71),
                  (17, 49), (13, 28)]
    cheek = [(-24, 79), (-33, 83), (-42, 85), (-40, 91), (-30, 93), (-21, 89)]
    hp = P(head)
    k = ink(s["col"])
    v0, v1 = VEIN[colour]

    def headl(L):
        hp.draw(L, fill=s["col"])
        clipped(L, hp, lambda l: (P(shade_side).draw(l, fill=s["dark"]), P(cheek).draw(l, fill=s["dark"])))
        clipped(L, hp, lambda l: [l.line([(cx + f * (x + 3 * math.sin(z * 0.08 + j)) * W, cy - z) for (x, z) in
                                          ((-6 + j * 6, 34), (-4 + j * 6, 60), (-10 + j * 7, 86), (-16 + j * 6, 110))], fill=(v0, v1)[j % 2], width=0.8)
                                  for j in range(3)])
        # the mane: carved locks down the back of its neck, each lit along its top and in shade under it
        def mane(Q):
            for i in range(7):
                t = i / 6.0
                z = 131 - t * 96
                xr = (8 + 11 * math.sin(math.pi * min(1.0, 0.25 + t * 0.85)) + t * 2) * W
                lock = Poly([(cx + f * (xr - 13), cy - z + 6), (cx + f * (xr + 6), cy - z - 5), (cx + f * (xr + 6), cy - z + 7),
                             (cx + f * (xr - 10), cy - z + 11)])
                lock.draw(Q, fill=s["dark"] if f > 0 else shade(s["dark"], 0.4))
                Q.line([(cx + f * (xr - 13), cy - z + 6), (cx + f * (xr + 6), cy - z - 5)], fill=s["top"], width=1.3)
                Q.line([(cx + f * (xr - 10), cy - z + 11), (cx + f * (xr + 6), cy - z + 7)], fill=mix(k, s["dark"], 0.3), width=1.0)
        clipped(L, hp, mane)
    headl_ = done(d, headl, rim=0, deep=0, lw=0)
    band(d, headl_, (-0.9 * f if f > 0 else 0.9, 0.2), 2.2, BOUNCE[colour] + (255,))
    band(d, headl_, (0.9 * f if f > 0 else -0.9, -0.3), 1.4, s["shine"] + (255,))
    # its face: an eye, a nostril, the line of its mouth, a lit stroke down its nose
    Ell(cx + f * -18 * W, cy - 109, 2.8, 3.2).draw(d, fill=shade(s["dark"], 0.8))
    Ell(cx + f * -44 * W, cy - 97, 2.2, 1.7).draw(d, fill=shade(s["dark"], 0.8))
    d.line([(cx + f * -47 * W, cy - 89), (cx + f * -35 * W, cy - 87)], fill=k, width=1.0)
    d.line([(cx + f * -40 * W, cy - 106), (cx + f * -22 * W, cy - 121)], fill=s["shine"], width=1.6)
    hp.draw(d, fill=None, outline=k, width=1.5)
    if g is not None and colour == "white":
        _glint(g, cx + f * -36 * W, cy - 107, 5)


def _lying(d, m, prof, colour, x0=0.0, y0=0.0, felt=(70, 136, 88)):
    """A piece knocked over, lying along the cells (k, -k) from (x0, y0), its foot at that end: straight across
    the screen, so it is seen from the side, its outline its profile laid on its side (a round section of it is
    edge on), lit along its top, in shade along its foot, the felt of its base at its end. Returns its mass."""
    s = _side(colour)
    H0 = 0.866 * max(r for (_, r) in prof)
    bx, by = m.at(x0, y0, H0)
    K = 1.155            # how far across the screen a unit along it is
    n = len(prof)
    mass = d.sub()
    for i in range(n - 1):
        (s0, r0), (s1, r1) = prof[i], prof[i + 1]
        if s1 - s0 < 0.01:
            continue
        x0_, x1_ = bx + s0 * K, bx + s1 * K

        def band(f0, f1):
            return Poly([(x0_, by - r0 * f0), (x1_, by - r1 * f0), (x1_, by - r1 * f1), (x0_, by - r0 * f1)])
        band(1.0, -1.0).draw(mass, fill=s["col"])
        band(1.0, 0.42).draw(mass, fill=s["top"])
        band(-0.38, -1.0).draw(mass, fill=s["dark"])
    k_in = mix(ink(s["col"]), s["col"], 0.45)
    for i in range(1, n - 1):
        (s0, r0), (s1, r1) = prof[i], prof[i + 1]
        if s1 - s0 < 0.01:
            r = max(r0, r1)
            mass.line(arc_pts(bx + s0 * K - r * 0.12, by, r * 0.24, r, -90, 90, 10), fill=k_in, width=0.9)
    # the felt under its foot
    Poly(arc_pts(bx + 1.2, by, 3.2, prof[0][1], 90, 270, 12)).draw(mass, fill=felt)
    al = mass._img.getchannel("A")
    kk = max(1, int(round(1.5 * mass._s)))
    from PIL import Image, ImageChops, ImageFilter
    ring = ImageChops.subtract(al, al.filter(ImageFilter.MinFilter(2 * kk + 1)))
    mass._img.paste(Image.new("RGBA", mass._img.size, tuple(ink(s["col"])) + (255,)), (0, 0), ring)
    d.merge(mass)
    return bx, by, K


@landmark("chess_queen_fallen", size=(236, 86), anchor=(24, 62), cells=[(k, -k) for k in range(5)])
def chess_queen_fallen(d, g, m):
    """Black's queen, taken and knocked over in the meadow beside the board: lying on her side across the
    screen, her coronet to the right, the felt of her base to the left."""
    s = _side("black")
    k = ink(s["col"])
    x, y = m.at(2.0, -2.0)
    pool(d, x + 6, y + 3, 104, 12, 70)
    bx, by, K = _lying(d, m, QUEEN, "black")
    # her coronet's points, out past the rim, and the ball at her crown's end
    for (t, up) in ((-0.9, 1), (-0.45, 1), (0.0, 1), (0.45, -1), (0.9, -1)):
        x0 = bx + 136 * K
        yy = by - 18.6 * t
        cel(d, Poly([(x0, yy - 5.2), (x0, yy + 5.2), (x0 + 13, yy + 0.6 * up)]), s["top"] if t < 0 else s["col"], sh=None, lw=1.1,
            line_color=k)
    cx = bx + 154 * K
    cel(d, Ell(cx, by, 8.6, 8.6), s["col"], sh=(3.2, 2.6), tone=s["dark"], lw=1.5)
    Ell(cx - 3.2, by - 3.4, 2.6, 1.9).draw(d, fill=s["shine"])
    # gilt bands round her collar and her crown's foot, veins in her marble, a shine along her top
    def bands(L):
        for (s0, r, t) in ((89, 16.6, 3.4), (132, 19.0, 2.6)):
            x_ = bx + s0 * K
            Poly(arc_pts(x_, by, r * 0.24, r, -90, 90, 10) + arc_pts(x_ + t * K, by, r * 0.24, r, 90, -90, 10)).draw(L, fill=GILT)
            L.line(arc_pts(x_ + t * K * 0.5, by, r * 0.24, r, -90, -40, 4), fill=GILT_LIT, width=1.0)
        for (k_, (y_, col)) in enumerate(((-4, VEIN["black"][0]), (5, VEIN["black"][1]))):
            L.line([(bx + 20 + i * 18, by + y_ + 3 * math.sin(i * 1.3 + k_)) for i in range(9)], fill=col, width=0.8)
        L.line([(bx + 14, by - 9), (bx + 80, by - 8), (bx + 120, by - 9.5)], fill=s["shine"], width=1.4)
    _queen_dressing(d, m, bx, by, K, bands)


def _queen_dressing(d, m, bx, by, K, bands):
    """The fallen queen's marble dressed (her gilt bands, veins and shine, clipped to her), the meadow grown up round
    her: tufts of grass against her flank and a daisy by her crown."""
    from generate_landmarks import mask_of
    body = Poly([(bx, by - 20), (bx + 150 * K, by - 20), (bx + 150 * K, by + 20), (bx, by + 20)])
    clip_to(d, mask_of(d, [body]), bands)
    for (u, h) in ((30, 7), (58, 9), (96, 6), (124, 8)):
        x_ = bx + u * K
        for j in range(4):
            a = math.radians(-120 + j * 20)
            cel(d, Limb([(x_ + j * 1.6, by + 18), (x_ + j * 1.6 + h * math.cos(a) * 0.5, by + 18 + h * math.sin(a))], [1.4, 0.3]),
                (96, 178, 72) if j % 2 else (130, 200, 90), sh=None, lw=0.6, line_color=(50, 110, 56))
    fx, fy = bx + 6 * K, by + 21
    stroke(d, [(fx, fy + 6), (fx + 1, fy)], 1.0, (80, 150, 70))
    for j in range(8):
        a = math.radians(j * 45)
        Ell(fx + 2.4 * math.cos(a), fy + 1.8 * math.sin(a), 1.6, 1.2).draw(d, fill=(250, 250, 246), outline=(170, 170, 190), width=0.4)
    Ell(fx, fy, 1.2, 1.0).draw(d, fill=(250, 210, 70))


# The pieces as the board has them: each kind on a cell of footing, its glint (where the sun catches it) on a
# glow painted over
_PIECES = (("pawn", pawn, 60, 112, None), ("rook", rook, 60, 146, None), ("bishop", bishop, 60, 170, dict(period=3800, lo=0.0, hi=1.0, blend="over")),
           ("queen", queen, 64, 180, dict(period=4200, lo=0.0, hi=1.0, blend="over")),
           ("king", king, 64, 204, dict(period=3600, lo=0.0, hi=1.0, blend="over")))


def _register(kind, fn, w, h, glow, colour, **kw):
    @landmark(f"chess_{kind}_{colour}", size=(w, h), anchor=(w // 2, h - 14), cells=rect(1, 1), glow=glow)
    def _draw(d, g, m):
        fn(d, g, m, colour, **kw)


for _colour in ("white", "black"):
    for (_kind, _fn, _w, _h, _glow) in _PIECES:
        if _colour == "black" and _kind == "queen":
            continue        # Black's queen is taken: she lies beside the board (chess_queen_fallen)
        _register(_kind, _fn, _w, _h, None if (_colour == "black" and _kind == "bishop") else _glow, _colour)
_register("knight", knight, 132, 168, dict(period=4000, lo=0.0, hi=1.0, blend="over"), "white", facing=1)
_register("knight", knight, 132, 168, None, "black", facing=-1)


# -- The Kingsblade --------------------------------------------------------------------------------------

STONE = (164, 160, 172)        # the heath's old grey stone
STONE_LIT = (204, 202, 208)
STONE_DARK = (112, 108, 132)
MOSS = (112, 172, 72)
STEEL = (178, 190, 212)
STEEL_LIT = (228, 234, 244)
STEEL_DARK = (128, 142, 174)
GOLD = (228, 180, 64)
GOLD_LIT = (252, 224, 132)
GOLD_DARK = (168, 114, 42)
LEATHER = (110, 56, 48)
LEATHER_DARK = (78, 38, 40)
RUBY = (204, 38, 62)
SAPPHIRE = (58, 108, 226)
CRIMSON = (176, 40, 54)
ROYAL = (46, 78, 170)
SUN = (255, 246, 212)          # the shaft of light
RUNE = (255, 214, 110)

STONE_TONES = tones(STONE_LIT, STONE, STONE_DARK, hi=0.5, lo=0.1)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _boulder(d, m, x, y, r, z0, h, seed, squat=1.0):
    """A boulder of the heath's stone as a solid of flat faces: a ring of corners on its foot, a narrower one
    up its flanks, a few on its top. Returns its faces."""
    pts = []
    for i in range(7):
        a = 2 * math.pi * (i + _h(seed, i) * 0.6) / 7
        k = r * (0.86 + 0.2 * _h(i, seed))
        pts.append((x + k * math.cos(a), y + k * math.sin(a) * squat, z0))
    for i in range(6):
        a = 2 * math.pi * (i + 0.5 + _h(seed + 1, i) * 0.5) / 6
        k = r * (0.74 + 0.16 * _h(i, seed + 2))
        pts.append((x + k * math.cos(a), y + k * math.sin(a) * squat, z0 + h * (0.5 + 0.14 * _h(seed + 3, i))))
    for i in range(4):
        a = 2 * math.pi * (i + _h(seed + 4, i)) / 4
        k = r * (0.3 + 0.18 * _h(i, seed + 5))
        pts.append((x + k * math.cos(a), y + k * math.sin(a) * squat, z0 + h * (0.9 + 0.1 * _h(seed + 6, i))))
    faces = solid(d, m, pts, hull(pts), STONE_TONES, lw=1.5)
    _stone_finish(d, faces, seed)
    return faces


def _stone_finish(d, faces, seed):
    """Old stone finished by its tones' regions (2026-12-11): a bevel of light along the upper left of what is lit and
    a cushion of moss on it, the foot of what faces us sunk in shade, a bounce of the heath's green along the foot of
    what is turned away, and a crack."""
    from generate_landmarks import mask_of
    lit_ = [p for (p, k, _) in faces if k >= 0.5 and len(p.pts) > 2]
    mid = [p for (p, k, _) in faces if 0.1 <= k < 0.5 and len(p.pts) > 2]
    dark = [p for (p, k, _) in faces if k < 0.1 and len(p.pts) > 2]
    if lit_:
        mk = mask_of(d, lit_)
        band(d, mk, (-0.6, -0.8), 2.2, (236, 234, 240, 255))
        pts = [q for p in lit_ for q in p.pts]
        x0, x1 = min(x for (x, _) in pts), max(x for (x, _) in pts)
        y0, y1 = min(y for (_, y) in pts), max(y for (_, y) in pts)
        if _h(seed, 9.1) < 0.6 and (x1 - x0) > 20:
            def moss(L):
                mx, my = x0 + (x1 - x0) * (0.3 + 0.3 * _h(seed, 1.2)), y0 + (y1 - y0) * 0.45
                blob(L, [Ell(mx, my, 9, 4), Ell(mx + 6, my + 1, 6, 3), Ell(mx - 6, my + 1.5, 5, 2.6)], MOSS, sh=(0.0, -1.0),
                     tone=(150, 200, 96), line=False)
            clip_to(d, mk, moss)
    if mid:
        mk = mask_of(d, mid)
        band(d, mk, (0.0, 1.0), 12.0, STONE_DARK + (90,))
        pts = [q for p in mid for q in p.pts]
        x0, x1 = min(x for (x, _) in pts), max(x for (x, _) in pts)
        y0, y1 = min(y for (_, y) in pts), max(y for (_, y) in pts)
        cx_, cy_ = x0 + (x1 - x0) * (0.3 + 0.4 * _h(seed, 3.3)), y0 + (y1 - y0) * 0.3
        clip_to(d, mk, lambda L: (L.line([(cx_, cy_), (cx_ + 4, cy_ + 7), (cx_ + 1, cy_ + 13), (cx_ + 5, cy_ + 20)], fill=ink(STONE), width=1.0),
                                  L.line([(cx_ - 1, cy_ + 0.5), (cx_ + 3, cy_ + 7.5)], fill=STONE_LIT, width=0.6)))
    if dark:
        band(d, mask_of(d, dark), (0.0, 1.0), 2.6, (150, 170, 140, 220))


def _tuft(d, x, y, w=1.0):
    """A tuft of grass in a crack of the rock."""
    for (a, ln) in ((-150, 8), (-115, 10), (-80, 11), (-45, 9)):
        r = math.radians(a)
        tip = (x + ln * w * math.cos(r), y + ln * w * math.sin(r))
        cel(d, Limb([(x, y), ((x + tip[0]) / 2, (y + tip[1]) / 2 - 1), tip], [1.8 * w, 1.4 * w, 0.4], cap=True), MOSS, sh=None, lw=0.7,
            line_color=ink(MOSS))


def _kite(d, x, y, w, h, field, device, lean=0.0, rim=STEEL_DARK):
    """A kite shield, its point at (x, y) (in the ground), `h` tall and `w` across, leaning `lean` units to the right
    at its top: its field, a chevron of `device`, a rim."""
    def P(pts):
        return Poly([(x + px + lean * (-py) / h, y + py) for (px, py) in pts])
    outline = P([(0, 0), (w * 0.42, -h * 0.42), (w * 0.5, -h * 0.82), (w * 0.36, -h), (-w * 0.36, -h), (-w * 0.5, -h * 0.82),
                 (-w * 0.42, -h * 0.42)])
    cel(d, outline, field, sh=(w * 0.12, 0.0), tone=shade(field), lw=1.3, line_color=ink(field))
    clipped(d, outline, lambda l: P([(-w, -h * 0.34), (0, -h * 0.66), (w, -h * 0.34), (w, -h * 0.2), (0, -h * 0.52),
                                     (-w, -h * 0.2)]).draw(l, fill=device))
    # a gleam down its lit side, dents and scratches of the blows it took, rivets round its rim
    clipped(d, outline, lambda l: (P([(-w * 0.3, -h * 0.95), (-w * 0.18, -h * 0.95), (-w * 0.08, -h * 0.3), (-w * 0.16, -h * 0.3)]).draw(
        l, fill=lit(field, 1.2)), l.line([(x + w * 0.1, y - h * 0.8), (x + w * 0.26, y - h * 0.72)], fill=shade(field, 1.4), width=0.8),
        l.line([(x - w * 0.24, y - h * 0.46), (x - w * 0.1, y - h * 0.52)], fill=shade(field, 1.4), width=0.8)))
    outline.draw(d, fill=None, outline=rim, width=1.8)
    for (px, py) in ((-w * 0.36, -h * 0.9), (w * 0.36, -h * 0.9), (-w * 0.4, -h * 0.5), (w * 0.4, -h * 0.5), (0, -h * 0.12)):
        Ell(x + px + lean * (-py) / h, y + py, 1.0, 1.0).draw(d, fill=STEEL_LIT)


def _round_shield(d, x, y, rx, ry, field, boss=GOLD):
    cel(d, Ell(x, y, rx, ry), field, sh=(rx * 0.14, ry * 0.1), tone=shade(field), lw=1.3, line_color=ink(field))
    Ell(x, y, rx, ry).draw(d, fill=None, outline=GOLD_DARK, width=1.6)
    for a in range(0, 360, 45):
        r = math.radians(a)
        d.line([(x + rx * 0.26 * math.cos(r), y + ry * 0.26 * math.sin(r)), (x + rx * 0.9 * math.cos(r), y + ry * 0.9 * math.sin(r))],
               fill=shade(field, 0.6), width=0.9)
    cel(d, Ell(x, y, rx * 0.26, ry * 0.26), boss, sh=(1.2, 1.0), tone=GOLD_DARK, lw=1.0)
    Ell(x - rx * 0.09, y - ry * 0.09, rx * 0.08, ry * 0.08).draw(d, fill=GOLD_LIT)
    for a in range(0, 360, 40):
        r = math.radians(a + 20)
        Ell(x + rx * 0.84 * math.cos(r), y + ry * 0.84 * math.sin(r), 0.9, 0.9).draw(d, fill=GOLD_LIT)
    d.line(arc_pts(x, y, rx * 0.88, ry * 0.88, 200, 250, 6), fill=lit(field, 1.2), width=1.2)


def _banner(d, x, y, length, w, col, device, sway, seed):
    """An old banner tied by its top to a sword's guard at (x, y), hanging `length` down, `w` across, its tail
    blown `sway` to the right, its foot cut in two tails and torn."""
    def at(t, f):
        # t down it (0 at the guard, 1 at its foot), f across it (-1 its left edge, 1 its right)
        return (x + f * w * 0.5 + sway * t ** 1.6 + 2.5 * math.sin(t * 5.0 + f + seed), y + length * t)
    left = [at(t / 10.0, -1) for t in range(11)]
    right = [at(t / 10.0, 1) for t in range(11)]
    # its two tails: the notch between them, its edge ragged
    notch = [at(0.8, 0.2), at(0.86, 0.0), at(0.8, -0.2)]
    rag = [(px + 2 * (_h(seed, i) - 0.5), py - 4 * _h(i, seed)) for (i, (px, py)) in enumerate(notch)]
    shape = Poly(left + rag[::-1] + right[::-1])
    fold = Poly([at(0.05, 0.25), at(0.5, 0.35), at(0.95, 0.15), at(0.95, 1.0), at(0.5, 1.0), at(0.05, 1.0)])
    cel(d, shape, col, sh=None, lw=1.3, line_color=ink(col), regions=[(fold, shade(col))])
    # its device: a crown, or a star, in gold
    cx, cy = at(0.36, -0.05)
    if device == "crown":
        Poly([(cx - 9, cy + 6), (cx - 10, cy - 6), (cx - 5, cy - 1), (cx, cy - 9), (cx + 5, cy - 1), (cx + 10, cy - 6),
              (cx + 9, cy + 6)]).draw(d, fill=GOLD, outline=GOLD_DARK, width=1.0)
    else:
        k = 3.2
        Poly([(cx, cy - 11), (cx + k, cy - k), (cx + 11, cy), (cx + k, cy + k), (cx, cy + 11), (cx - k, cy + k), (cx - 11, cy),
              (cx - k, cy - k)]).draw(d, fill=GOLD, outline=GOLD_DARK, width=1.0)
    # a band of trim across its top, and a hole worn through it
    d.line([at(0.04, -1), at(0.04, 1)], fill=GOLD_DARK, width=2.6)
    hx, hy = at(0.68, 0.45)
    Ell(hx, hy, 3.6, 4.6).draw(d, fill=(0, 0, 0, 0))
    Ell(hx, hy, 3.6, 4.6).draw(d, fill=None, outline=ink(col), width=0.8)


KB = (-1.5, -1.5)      # the sword's cell, from the mound's anchor: the middle of its footing
BLADE_Z = (74.0, 186.0)  # its blade from the rock to the guard: the camera shows ~280 units over our feet, and its
                         # pommel must be in sight from beside it


@landmark("kingsblade", size=(284, 384), anchor=(142, 358), cells=rect(4, 4),
          glow=dict(period=5600, lo=0.55, hi=1.0, blend="over"),
          lights=[dict(x=0, y=-60, w=180, rgb=(1.0, 0.94, 0.7), a=0.25, mode="pulse")],
          emit=[dict(x=-14, y=-190, sx=30, sy=110, kind="motes", rate=4, rgb=(1.0, 0.94, 0.7))])
def kingsblade(d, g, m):
    """The Kingsblade: a sword the height of a tower driven to its fuller into a heap of old stone on the heath,
    two old banners tied to its guard and blown out to the right, a shaft of light falling on it (on its glow,
    painted over), runes down its fuller that catch the light, and the shields of some who tried left at its
    foot."""
    cx, cy = m.at(*KB)
    pool(d, cx + 10, cy + 8, 96, 44, 76)
    # the heap: boulders from the back to the front, then its cap, which the blade split
    for (bx, by, r, z0, h, seed) in ((-2.7, -2.6, 1.12, 0, 60, 1.0), (-1.0, -3.0, 1.02, 0, 50, 2.0), (-3.0, -1.0, 1.02, 0, 48, 3.0),
                                     (-2.0, -2.0, 1.18, 22, 44, 4.0), (-0.65, -1.75, 1.02, 0, 38, 5.0), (-1.75, -0.65, 1.02, 0, 34, 6.0),
                                     (-0.35, -0.4, 0.66, 0, 18, 7.0)):
        _boulder(d, m, bx, by, r, z0, h, seed)
    cap = _boulder(d, m, -1.45, -1.45, 1.0, 40, 40, 8.0)
    # grass in its cracks
    for (bx, by, z) in ((-0.6, -1.0, 30), (-1.1, -0.2, 22), (-2.6, -1.5, 46), (-0.9, -2.4, 40)):
        _tuft(d, *m.at(bx, by, z))
    # the blade: its flat to us, a ridge down its middle (its left lit), a fuller with runes cut in it
    z0, z1 = BLADE_Z

    def bx(z, f):
        w = 14.5 + 3.5 * (z - z0) / (z1 - z0)
        return cx + f * w
    left = Poly([(bx(z0, -1), cy - z0), (cx, cy - z0 + 2), (cx, cy - z1), (bx(z1, -1), cy - z1)])
    right = Poly([(cx, cy - z0 + 2), (bx(z0, 1), cy - z0), (bx(z1, 1), cy - z1), (cx, cy - z1)])
    left.draw(d, fill=STEEL_LIT)
    right.draw(d, fill=STEEL)
    fuller = Poly([(cx - 3.6, cy - z0 - 14), (cx + 3.6, cy - z0 - 14), (cx + 3.8, cy - z1 + 16), (cx - 3.8, cy - z1 + 16)])
    fuller.draw(d, fill=STEEL_DARK)
    d.line([(cx + 3.7, cy - z0 - 14), (cx + 3.9, cy - z1 + 16)], fill=STEEL_LIT, width=0.9)
    blade = Poly([(bx(z0, -1), cy - z0), (bx(z0, 1), cy - z0), (bx(z1, 1), cy - z1), (bx(z1, -1), cy - z1)])
    blade.draw(d, fill=None, outline=ink(STEEL), width=1.5)
    d.line([(bx(z0, -1) + 1.4, cy - z0 - 2), (bx(z1, -1) + 1.4, cy - z1 + 2)], fill=(250, 252, 255), width=1.6)
    d.line([(bx(z0, -1) + 4.4, cy - z0 - 2), (bx(z1, -1) + 4.4, cy - z1 + 2)], fill=(206, 216, 234), width=1.2)
    d.line([(bx(z0, 1) - 1.6, cy - z0 - 2), (bx(z1, 1) - 1.6, cy - z1 + 2)], fill=STEEL_DARK, width=1.6)
    d.line([(cx - 1.4, cy - z0 - 4), (cx - 1.4, cy - z1 + 4)], fill=(250, 252, 255), width=0.8)
    over(d, Poly([(bx(z0, -1) + 2, cy - z0 - 40), (cx - 1, cy - z0 - 58), (cx - 1, cy - z0 - 50), (bx(z0, -1) + 2, cy - z0 - 32)]),
         (255, 255, 255, 150))
    runes = []
    for i in range(4):
        z = z0 + 26 + i * 22
        kind = i % 3
        if kind == 0:
            runes.append([(cx - 1.6, cy - z - 6), (cx + 1.6, cy - z), (cx - 1.6, cy - z + 6)])
        elif kind == 1:
            runes.append([(cx, cy - z - 7), (cx, cy - z + 7)])
            runes.append([(cx - 1.8, cy - z - 3), (cx + 1.8, cy - z + 1)])
        else:
            runes.append([(cx - 1.8, cy - z - 6), (cx + 1.8, cy - z - 6), (cx - 1.8, cy - z + 6), (cx + 1.8, cy - z + 6)])
    for r in runes:
        d.line(r, fill=shade(STEEL_DARK, 0.8), width=1.0)
    # where it went in: the cap split, the rock chipped round it
    for (dx, dz, ln, a) in ((-12, 2, 16, 200), (12, 1, 18, -20), (-6, -4, 12, 120), (8, -5, 12, 60)):
        r_ = math.radians(a)
        x0_, y0_ = cx + dx, cy - z0 + 3 + dz
        d.line([(x0_, y0_), (x0_ + ln * 0.5 * math.cos(r_) + 2, y0_ + ln * 0.3 * math.sin(r_)), (x0_ + ln * math.cos(r_), y0_ + ln * 0.5 * math.sin(r_))],
               fill=ink(STONE), width=1.1)
    Poly([(bx(z0, -1) - 4, cy - z0 + 1), (bx(z0, 1) + 4, cy - z0 + 1), (bx(z0, 1) + 1, cy - z0 + 5), (bx(z0, -1) - 1, cy - z0 + 5)]).draw(
        d, fill=shade(STONE_DARK, 0.6))
    # the guard: a bar of gold, its quillons swept down to round ends, a block at its middle set with a ruby
    gz = z1
    guard = Poly([(cx - 86, cy - gz + 12), (cx - 93, cy - gz + 2), (cx - 89, cy - gz - 8), (cx - 32, cy - gz - 10), (cx, cy - gz - 12),
                  (cx + 32, cy - gz - 10), (cx + 89, cy - gz - 8), (cx + 93, cy - gz + 2), (cx + 86, cy - gz + 12), (cx + 79, cy - gz + 3),
                  (cx + 30, cy - gz + 2), (cx, cy - gz + 3), (cx - 30, cy - gz + 2), (cx - 79, cy - gz + 3)])
    cel(d, guard, GOLD, sh=(0.0, -3.5), tone=GOLD_DARK, lw=1.6, regions=[(Poly([(cx - 93, cy - gz - 10), (cx + 93, cy - gz - 10),
                                                                                (cx + 93, cy - gz - 6), (cx - 93, cy - gz - 6)]), GOLD_LIT)])
    for s_ in (-1, 1):
        cel(d, Ell(cx + s_ * 87, cy - gz + 13, 7.2, 7.2), GOLD, sh=(2.0, 1.8), tone=GOLD_DARK, lw=1.4)
    block = Poly([(cx - 20, cy - gz + 7), (cx + 20, cy - gz + 7), (cx + 16, cy - gz - 21), (cx, cy - gz - 26), (cx - 16, cy - gz - 21)])
    cel(d, block, GOLD, sh=(3.6, 0.0), tone=GOLD_DARK, lw=1.5)
    cel(d, Ell(cx, cy - gz - 7, 7.4, 8.4), RUBY, sh=(2.2, 2.2), tone=shade(RUBY), lw=1.2)
    Ell(cx - 2.4, cy - gz - 10, 2.2, 2.6).draw(d, fill=(255, 170, 180))
    # the grip, bound in leather, a ferrule of gold at each end
    gz0, gz1 = gz + 22, gz + 56
    grip = Poly([(cx - 10.5, cy - gz0), (cx + 10.5, cy - gz0), (cx + 9.5, cy - gz1), (cx - 9.5, cy - gz1)])
    cel(d, grip, LEATHER, sh=(4.4, 0.0), tone=LEATHER_DARK, lw=1.5)
    for i in range(5):
        z = gz0 + 4 + i * 7
        clipped(d, grip, lambda l, z=z: l.line([(cx - 11, cy - z + 3), (cx + 11, cy - z - 3)], fill=LEATHER_DARK, width=1.2))
    for z in (gz0, gz1):
        cel(d, Poly([(cx - 12.5, cy - z + 3.5), (cx + 12.5, cy - z + 3.5), (cx + 12.5, cy - z - 3.5), (cx - 12.5, cy - z - 3.5)]), GOLD,
            sh=(2.4, 0.0), tone=GOLD_DARK, lw=1.2)
    # the pommel: a wheel of gold, a sapphire in it
    pz = gz1 + 19
    cel(d, Ell(cx, cy - pz, 20, 18.5), GOLD, sh=(4.6, 3.4), tone=GOLD_DARK, lw=1.6)
    Ell(cx, cy - pz, 14.5, 13.5).draw(d, fill=None, outline=GOLD_DARK, width=1.1)
    cel(d, Ell(cx, cy - pz, 7.6, 7.6), SAPPHIRE, sh=(2.4, 2.4), tone=shade(SAPPHIRE), lw=1.2)
    Ell(cx - 2.6, cy - pz - 2.8, 2.2, 2.2).draw(d, fill=(200, 220, 255))
    cel(d, Ell(cx, cy - pz - 19.5, 4.6, 3.8), GOLD, sh=(1.4, 1.1), tone=GOLD_DARK, lw=1.1)
    # the banners, tied to its quillons, blown out to the right
    for (s_, col, dev, sway, seed) in ((-1, CRIMSON, "crown", 16, 1.0), (1, ROYAL, "star", 22, 2.0)):
        x_ = cx + s_ * 64
        _banner(d, x_, cy - gz + 6, 96, 36, col, dev, sway, seed)
        for k_ in range(3):
            d.line([(x_ - 6 + k_ * 5, cy - gz - 5), (x_ - 3 + k_ * 5, cy - gz + 9)], fill=(120, 90, 60), width=1.6)
    # the shields of some who tried, left at its foot: one leaning on the rock, one fallen flat, a round one
    _kite(d, *m.at(-0.1, -2.6), 24, 34, (200, 60, 58), (246, 240, 226), lean=-6)
    _round_shield(d, *m.at(-2.55, 0.05, 12), 13, 12.5, (60, 128, 86))
    fx, fy = m.at(-0.15, -0.2)
    flat = Poly([(fx - 16, fy - 2), (fx - 2, fy - 9), (fx + 15, fy - 4), (fx + 4, fy + 6)])
    cel(d, flat, (226, 196, 76), sh=(0.0, 1.6), tone=GOLD_DARK, lw=1.2)
    d.line([(fx - 9, fy - 5.5), (fx + 9.5, fy + 1)], fill=CRIMSON, width=2.4)
    # lit: the shaft of light (painted over: it is noon), the runes catching it, the gems and the edge glinting
    if g is not None:
        top_x = cx - 36
        for (wt, wb, a) in ((44, 84, 46), (30, 58, 52), (14, 28, 60)):
            glow_shape(g, Poly([(top_x - wt, 0), (top_x + wt, 0), (cx + wb, cy - 30), (cx - wb, cy - 30)]), SUN, a)
        over(g, Ell(cx, cy - 22, 92, 36), SUN + (40,))
        for r in runes:
            g.line(r, fill=RUNE + (230,), width=1.6)
        _glint(g, cx - 2, cy - pz - 2, 9)
        _glint(g, cx - 12, cy - z1 + 30, 7)
        _glint(g, cx - 1, cy - gz - 7, 5)


def _planted_sword(d, x, y, h, lean):
    """A sword stuck in the ground at (x, y), its hilt `h` up, leaning `lean` units to the right at its top."""
    top = (x + lean, y - h)
    stroke(d, [(x, y), top], 5.0, ink(STEEL))
    stroke(d, [(x, y), top], 3.2, STEEL_LIT)
    gx, gy = x + lean * 0.78, y - h * 0.78
    stroke(d, [(gx - 9, gy + 1), (gx + 9, gy - 1)], 3.6, GOLD_DARK)
    stroke(d, [(gx + lean * 0.05, gy), (top[0], top[1])], 3.6, LEATHER)
    cel(d, Ell(top[0], top[1] - 1, 3.2, 3.2), GOLD, sh=None, lw=0.9)


@landmark("kingsblade_shield_kite", size=(64, 76), anchor=(32, 62), cells=rect(1, 1))
def kingsblade_shield_kite(d, g, m):
    """A kite shield of one who tried the Kingsblade, its point driven into the heath and leaning: red, a white
    chevron, a sword stuck in the ground beside it."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 17, 7, 70)
    _planted_sword(d, x + 9, y + 1, 48, 5)
    _kite(d, x - 2, y + 3, 26, 44, (196, 52, 54), (246, 240, 226), lean=-7)


@landmark("kingsblade_shield_round", size=(64, 64), anchor=(32, 50), cells=rect(1, 1))
def kingsblade_shield_round(d, g, m):
    """...a round shield, blue with a boss of gold, leaning on a helm left in the grass."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 17, 7, 70)
    # the helm: a pot of steel, its slit, a crest of red
    hx, hy = x + 8, y - 1
    cel(d, Poly(arc_pts(hx, hy - 9, 9, 10, 180, 360, 12) + [(hx + 9, hy), (hx - 9, hy)]), STEEL, sh=(2.4, 0.0), tone=STEEL_DARK, lw=1.2)
    d.line([(hx - 7, hy - 6), (hx + 7, hy - 6)], fill=shade(STEEL_DARK, 0.8), width=1.6)
    cel(d, Limb([(hx - 2, hy - 19), (hx + 4, hy - 24), (hx + 10, hy - 20)], [2.6, 3.4, 1.4], cap=True, cap0=True), CRIMSON, sh=None, lw=0.9)
    _round_shield(d, x - 5, y - 13, 13, 14, (54, 94, 172))


@landmark("kingsblade_shield_heater", size=(64, 70), anchor=(32, 56), cells=rect(1, 1))
def kingsblade_shield_heater(d, g, m):
    """...a heater shield, green, a bend of gold, fallen against a spear's broken shaft."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 17, 7, 70)
    stroke(d, [(x + 10, y + 2), (x + 2, y - 44)], 3.6, (122, 86, 56))
    cel(d, Poly([(x + 2, y - 44), (x + 6, y - 40), (x + 1, y - 37)]), (196, 168, 120), sh=None, lw=0.9)
    sh_ = Poly([(x - 16, y - 34), (x + 8, y - 30), (x + 7, y - 14), (x - 2, y), (x - 12, y - 6), (x - 17, y - 18)])
    cel(d, sh_, (62, 140, 82), sh=(2.4, 0.0), tone=shade((62, 140, 82)), lw=1.3)
    clipped(d, sh_, lambda l: Poly([(x - 18, y - 30), (x - 12, y - 34), (x + 9, y - 6), (x + 3, y - 2)]).draw(l, fill=GOLD))
    clipped(d, sh_, lambda l: (l.line([(x - 15, y - 31), (x - 6, y - 30)], fill=lit((62, 140, 82), 1.2), width=1.6),
                               l.line([(x - 14, y - 26), (x - 15.5, y - 18)], fill=lit((62, 140, 82), 1.2), width=1.2),
                               l.line([(x + 1, y - 24), (x + 4, y - 21), (x + 2, y - 18)], fill=shade((62, 140, 82), 1.4), width=0.8)))
    sh_.draw(d, fill=None, outline=STEEL_DARK, width=1.7)
    for (px, py) in ((-14, -31), (5, -28), (-15, -17), (5, -14), (-3, -4)):
        Ell(x + px, y + py, 0.9, 0.9).draw(d, fill=STEEL_LIT)
