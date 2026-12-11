"""The Acropolis's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Acropolis
is a country of marble and olives under a hard sun: what stands in it is the gods' and their makers'.

- **The fallen column**, in the ruins: its drums lying where they fell beside a piece of pediment, ivy over them, a
  bronze tripod beside them smoking with incense.
- **The unfinished god**, in the groves: a marble god half carved out of his block, scaffolding round him, mallet
  and chisels left on a plank, marble dust drifting.
- **The bull altar**, on the hills: a stone altar with a fire burning on it (painted over), a bronze bull's head on a
  pillar over it, embers rising.
- **The shrine to Pan**, in the meadows: a little round temple, four columns under a dome, garlands hung between them
  swaying, the goat-god piping inside.
- **The wine press**, on the terraces: a great vat under an awning that sways, baskets of grapes and amphorae.
- **The votive olive**, anywhere: an old olive hung with bronze discs and ribbons, leaning with the wind, the discs
  catching the sun."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, done, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from landmarks_acropolis import (BRONZE, BRONZE_DEEP, BRONZE_LIT, BRONZE_SHADE, FIRE, FIRE_CORE, FIRE_DEEP, FIRE_GOLD,
                                 GOLD, MARBLE, MARBLE_LIT, MARBLE_SHADE, PATINA, ROPE, WOOD, WOOD_DEEP, WOOD_LIT, WOOD_SHADE,
                                 _flame, _metal)

MARBLE_DEEP = (150, 142, 184)     # marble in its deepest shade, lilac (the tiles' MARBLE_TONES)
POPPY = (226, 44, 40)

IVY = (70, 132, 66)
IVY_LIT = (112, 172, 84)
ROUGH = (214, 208, 200)          # marble still in the block, chisel-marked
TERRACOTTA = (196, 104, 62)
TERRACOTTA_DARK = (130, 62, 44)
GRAPE = (110, 52, 104)
GRAPE_LIT = (156, 86, 140)
MUST = (96, 30, 60)
WICKER = (196, 150, 86)
LINEN = (240, 232, 210)
RED = (184, 52, 44)
OLIVE_BARK = (126, 112, 96)
OLIVE_LEAF = (124, 150, 102)
OLIVE_LIT = (168, 190, 134)
RIBBONS = ((206, 54, 50), (60, 96, 190), (246, 240, 226), (236, 190, 60))
FLOWERS = ((236, 84, 110), (250, 220, 90), (250, 250, 250))
PAN = (176, 120, 80)             # the goat-god's bronze, darker than the tripod's


def _ivy(d, pts, seed=0):
    """Ivy along a line of points: a run of small leaves, dark and lit by turns."""
    for (i, (x, y)) in enumerate(pts):
        a = (i * 2.3 + seed) % 6.28
        cel(d, Ell(x + math.cos(a) * 1.5, y + math.sin(a), 3.0, 2.4), IVY if i % 3 else IVY_LIT, sh=None, lw=0.6,
            line_color=ink(IVY))


def _hull(pts):
    """The convex hull of screen points, in order round."""
    pts = sorted(set(pts))

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out
    lo, hi = half(pts), half(pts[::-1])
    return lo[:-1] + hi[:-1]


def _cylinder(d, m, x0, x1, y, r, col, tone, flutes=0):
    """A drum lying on its side along x from cell x0 to x1 at y, `r` units round, its axis `r` up: its side, its near
    end's face, flutes along it."""
    def disk(x):
        return [m.at(x, y + r / 24.5 * math.cos(t), r + r * math.sin(t)) for t in (2 * math.pi * i / 24 for i in range(24))]
    near = disk(x1)
    side = Poly(_hull(disk(x0) + near))
    def lay(L):
        cel(L, side, col, sh=(0.0, r * 0.75), tone=tone, hi=(0, r * 0.35), hi_tone=MARBLE_LIT, line=False)
        for k in range(1, flutes):
            t = math.pi * (0.15 + 0.7 * k / flutes) + math.pi * 0.5
            a0 = m.at(x0, y + r / 24.5 * math.cos(t), r + r * math.sin(t) * -1)
            a1 = m.at(x1, y + r / 24.5 * math.cos(t), r + r * math.sin(t) * -1)
            L.line([a0, a1], fill=mix(tone, col, 0.2), width=1.1)
        cel(L, Poly(near), lit(col, 0.3), sh=None, lw=1.2, line_color=ink(tone))
        # the drum's broken edge, chipped
        nx_, ny_ = near[6]
        L.polygon([(nx_ - 3, ny_ - 2), (nx_ + 1, ny_ - 5), (nx_ + 3, ny_ + 1)], fill=MARBLE_DEEP)
    done(d, lay, rim=0, deep=1.2, deep_k=0.7, lw=1.5, line=ink(tone))


# -- The fallen column --------------------------------------------------------------------------------------

@curio("acropolis_column", size=(140, 104), anchor=(80, 88), cells=rect(3, 2), lands=("ruins",), many=5,
       emit=[dict(x=10, y=-36, sx=2, sy=2, kind="mist", rate=2.0, rgb=(0.86, 0.86, 0.90))])
def acropolis_column(d, g, m):
    """Three drums of a fluted column lying where it fell, a piece of its pediment beside them, ivy over both; a
    small bronze tripod at their end smoking with incense."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 52, 19, 54)
    # the piece of pediment, lying on its back behind them: its top a long low triangle, its raking edge toward us
    A, B, C = m.at(-2.4, -1.45, 8), m.at(-0.75, -1.45, 8), m.at(-1.55, -0.92, 8)
    dn = lambda p: (p[0], p[1] + 8)
    def ped(L):
        cel(L, Poly([A, C, B, dn(B), dn(C), dn(A)]), MARBLE_SHADE, sh=None, line=False)
        cel(L, Poly([A, B, C]), MARBLE, sh=None, line=False)
        L.line([A, C, B], fill=MARBLE_LIT, width=1.6)
    done(d, ped, rim=0, deep=1.6, deep_k=0.8, lw=1.5, line=ink(MARBLE_SHADE))
    cel(d, Limb([m.at(-2.0, -1.3, 9), m.at(-1.7, -1.22, 10), m.at(-1.4, -1.3, 9)], [2.6, 2.4, 2.0]), MARBLE_LIT, sh=None, lw=0.8,
        line_color=MARBLE_SHADE)
    cel(d, Ell(*m.at(-1.15, -1.32, 10), 3.2, 2.6), MARBLE_LIT, sh=None, lw=0.8, line_color=MARBLE_SHADE)
    _ivy(d, [m.at(-2.3 + k_ * 0.16, -1.42 + k_ * 0.07, 9) for k_ in range(7)], 1)
    # the drums, along x, a gap between each
    r = 11.5
    for (x0, x1) in ((-2.35, -1.6), (-1.48, -0.75), (-0.62, 0.05)):
        _cylinder(d, m, x0, x1, -0.35, r, MARBLE, MARBLE_SHADE, flutes=5)
    _ivy(d, [m.at(-2.2 + k * 0.18, -0.35 - 0.05 * math.sin(k), r * 2 - 1 + math.sin(k * 1.3) * 2) for k in range(9)], 3)
    # poppies grown up between the drums, red against the marble
    for (u, v, h) in ((-1.54, -0.1, 10), (-0.7, -0.05, 13), (-0.66, -0.55, 8), (0.1, -0.05, 9)):
        px_, py_ = m.at(u, v)
        stroke(d, [(px_, py_), (px_ + 1, py_ - h)], 1.0, (70, 120, 60))
        cel(d, Ell(px_ + 1, py_ - h - 1.5, 2.6, 2.0), POPPY, sh=(0.6, 0.6), tone=(170, 30, 36), lw=0.7)
        Ell(px_ + 1, py_ - h - 1.5, 0.8, 0.7).draw(d, fill=(40, 30, 40))
    # the capital broken off, lying on its own, its volute's scroll toward us
    done(d, lambda L: box(L, m, -2.35, 0.05, -1.85, 0.42, 0, 9, MARBLE, top=MARBLE_LIT, right=MARBLE_SHADE, lw=1.2), rim=0, deep=0, lw=1.4,
         line=ink(MARBLE_SHADE))
    vx_, vy_ = m.at(-2.1, 0.42, 4.5)
    d.line([(vx_ + 2.2 * math.cos(t * 0.5) * (1 - t / 14), vy_ + 2.2 * math.sin(t * 0.5) * (1 - t / 14)) for t in range(13)],
           fill=MARBLE_SHADE, width=1.1)
    # the tripod, an incense cup on it
    tx, ty = m.at(0.25, 0.1)
    for (u, v, col) in ((-6, -2, BRONZE_SHADE), (6, -2, BRONZE_SHADE), (0, 3, BRONZE)):
        stroke(d, [(tx + u, ty + v), (tx + u * 0.3, ty - 18)], 3.0, BRONZE_DEEP)
        stroke(d, [(tx + u, ty + v), (tx + u * 0.3, ty - 18)], 1.6, col)
    _metal(d, Poly(arc_pts(tx, ty - 20, 8, 4, 0, 180, 8) + arc_pts(tx, ty - 20, 8, 2.4, 180, 360, 8)), sh=(1.4, 0.0), hi=(0.8, 0),
           lw=1.2)
    Ell(tx, ty - 20.5, 6.5, 2.0).draw(d, fill=(90, 60, 50))
    Ell(tx, ty - 21, 2.6, 1.0).draw(d, fill=FIRE_GOLD)


# -- The unfinished god -------------------------------------------------------------------------------------

@curio("acropolis_unfinished", size=(104, 146), anchor=(52, 130), cells=rect(2, 2), lands=("groves",), many=5,
       emit=[dict(x=-4, y=-60, sx=16, sy=20, kind="motes", rate=1.5, rgb=(0.96, 0.95, 0.92))])
def acropolis_unfinished(d, g, m):
    """A god half carved out of his block of marble: from the waist down still the rough block, chisel-marked; above
    it his body finished, his head turned to the light and one arm raised high. Two poles of scaffolding behind with a
    plank across them, and before him a plank on trestles with a mallet and chisels left on it."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 4, 40, 15, 58)
    # the scaffolding behind: two poles and a plank, lashed
    for u in (-30, 30):
        stroke(d, [(cx + u, cy - 14), (cx + u, cy - 104)], 3.0, WOOD_SHADE)
    cel(d, RRect(cx - 34, cy - 72, cx + 34, cy - 67, 1.0), WOOD, sh=None, lw=1.0)
    for u in (-30, 30):
        d.line([(cx + u - 2, cy - 74), (cx + u + 2, cy - 64)], fill=ROPE, width=1.4)
    # the block: rough marble, its top broken into the beginnings of folds
    faces_ = []
    done(d, lambda L: faces_.extend(box(L, m, -0.95, -0.95, -0.05, -0.05, 0, 34, ROUGH, top=lit(ROUGH, 0.4), right=MARBLE_DEEP, lw=1.4)),
         rim=0, deep=0, lw=1.6, line=ink(MARBLE_SHADE))
    _, lf, rf = faces_
    for (face, a0, a1) in ((lf, (-0.95, -0.05), (-0.05, -0.05)), (rf, (-0.05, -0.05), (-0.05, -0.95))):
        def marks(L, a0=a0, a1=a1):
            for i in range(9):
                t = (i + 0.5) / 9
                px, py = a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t
                for zz in (6 + (i % 3) * 3, 18 + (i % 2) * 4, 28):
                    p = m.at(px, py, zz)
                    L.line([p, (p[0] + 2, p[1] - 3)], fill=MARBLE_SHADE, width=0.7)
        clipped(d, face, marks)
    # his body out of the block: hips in drapery, torso, shoulders turned three-quarters
    bx, by = m.at(-0.5, -0.5, 34)
    folds = Poly([(bx - 16, by + 4), (bx - 14, by - 10), (bx + 12, by - 12), (bx + 18, by + 2)])
    cel(d, folds, ROUGH, sh=(2.0, 0.0), tone=MARBLE_SHADE, lw=1.2)
    torso = Poly([(bx - 13, by - 8), (bx - 15, by - 26), (bx - 12, by - 38), (bx - 2, by - 42), (bx + 10, by - 39), (bx + 13, by - 26),
                  (bx + 11, by - 9)])
    done(d, lambda L: cel(L, torso, MARBLE_LIT, sh=(6.0, 1.0), tone=MARBLE_SHADE, line=False), rim=0, deep=1.4, deep_k=0.6, lw=1.5,
         line=ink(MARBLE_SHADE))
    d.line([(bx - 8, by - 30), (bx - 1, by - 27), (bx + 7, by - 30)], fill=MARBLE_SHADE, width=0.8)
    d.line([(bx - 1, by - 26), (bx - 1, by - 14)], fill=MARBLE_SHADE, width=0.7)
    # the arm left in the block: a rough lump down his right side
    cel(d, Limb([(bx + 10, by - 36), (bx + 16, by - 22), (bx + 16, by - 10)], [5.0, 5.4, 5.0]), ROUGH, sh=(1.6, 0.0),
        tone=MARBLE_SHADE, lw=1.2)
    # the arm raised: finished, open-handed
    cel(d, Limb([(bx - 11, by - 37), (bx - 22, by - 52), (bx - 24, by - 72)], [4.8, 3.8, 3.0]), MARBLE_LIT, sh=(1.2, 0.0),
        tone=MARBLE_SHADE, hi=(0.8, 0), lw=1.3)
    cel(d, Ell(bx - 24, by - 76, 3.4, 4.4), MARBLE_LIT, sh=None, lw=1.0, line_color=ink(MARBLE_SHADE))
    # his head turned up to the left, a bearded god's, his hair in curls
    hx, hy = bx - 3, by - 50
    cel(d, Ell(hx, hy, 7.5, 8.5), MARBLE_LIT, sh=(3.0, 1.0), tone=MARBLE_SHADE, lw=1.4)
    blob(d, [Ell(hx - 4 + k * 3, hy - 7 - (k % 2), 3.4, 3.0) for k in range(4)] + [Ell(hx + 5, hy - 2, 3.2, 3.6)], MARBLE,
         sh=(1.0, 0.0), tone=MARBLE_SHADE, lw=1.0)
    blob(d, [Ell(hx - 1, hy + 6, 5, 4), Ell(hx + 2, hy + 8, 3.5, 3.5)], MARBLE, sh=(1.0, 0.0), tone=MARBLE_SHADE, lw=1.0)
    cel(d, Poly([(hx - 7, hy - 1), (hx - 10, hy + 1), (hx - 7, hy + 2)]), MARBLE_LIT, sh=None, lw=0.8, line_color=ink(MARBLE_SHADE))
    d.line([(hx - 6, hy - 2), (hx - 3, hy - 2.6)], fill=MARBLE_SHADE, width=1.0)
    # the plank on trestles before him, the mallet and chisels on it, chips on the ground
    for xx in (-0.15, 0.35):
        stroke(d, [m.at(xx, 0.25, 0), m.at(xx, 0.25, 10)], 2.4, WOOD_DEEP)
    pl = Poly([m.at(-0.3, 0.15, 11), m.at(0.45, 0.15, 11), m.at(0.45, 0.38, 11), m.at(-0.3, 0.38, 11)])
    cel(d, pl, WOOD_LIT, sh=None, lw=1.0)
    mx, my = m.at(0.05, 0.27, 12)
    stroke(d, [(mx - 2, my), (mx + 10, my - 3)], 1.8, WOOD)
    cel(d, RRect(mx - 7, my - 4, mx - 1, my + 3, 1.2), WOOD_SHADE, sh=None, lw=0.9)
    for k in (0, 1):
        d.line([(mx + 12 + k * 4, my + 1), (mx + 18 + k * 4, my - 1)], fill=(110, 112, 126), width=1.3)
    # the sculptor's drawing of the god as he will be, chalked on a board leant on the trestle
    bx_, by_ = m.at(0.45, -0.25, 0)
    cel(d, Poly([(bx_ - 2, by_), (bx_ + 10, by_ - 3), (bx_ + 13, by_ - 24), (bx_ + 1, by_ - 21)]), (64, 70, 80), sh=None, lw=1.0,
        line_color=WOOD_DEEP)
    k_ = (236, 236, 226)
    Ell(bx_ + 6.5, by_ - 18, 1.8, 2.0).draw(d, fill=None, outline=k_, width=0.7)
    d.line([(bx_ + 6.5, by_ - 16), (bx_ + 6, by_ - 8), (bx_ + 4, by_ - 3)], fill=k_, width=0.7)
    d.line([(bx_ + 6, by_ - 8), (bx_ + 8.5, by_ - 3)], fill=k_, width=0.7)
    d.line([(bx_ + 6.4, by_ - 14), (bx_ + 3.5, by_ - 19.5)], fill=k_, width=0.7)
    d.line([(bx_ + 6.4, by_ - 14), (bx_ + 9, by_ - 11)], fill=k_, width=0.7)
    for (u, v) in ((-30, 10), (-18, 14), (26, 8), (-6, 16)):
        cel(d, Poly([(cx + u - 2, cy + v), (cx + u, cy + v - 2.5), (cx + u + 2.5, cy + v)]), MARBLE_LIT, sh=None, lw=0.6,
            line_color=MARBLE_SHADE)


# -- The bull altar -----------------------------------------------------------------------------------------

@curio("acropolis_bull", size=(100, 140), anchor=(60, 124), cells=rect(2, 1), lands=("hills",), many=5,
       glow=dict(period=800, lo=0.55, hi=1.0, blend="over"),
       emit=[dict(x=-10, y=-58, sx=6, sy=4, kind="embers", rate=2.0, rgb=(1.0, 0.58, 0.22))])
def acropolis_bull(d, g, m):
    """A stone altar, a frieze of red and a garland on its face, a fire burning on its top; over it on a pillar a bronze
    bull's head, horns wide, a ring in its nose, gone green in its creases."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 4, cy + 3, 38, 13, 58)
    # the pillar behind and the bull's head on it, facing us
    px, py = m.at(-0.5, -0.32, 0)
    cel(d, Poly([(px - 6, py), (px - 6, py - 56), (px + 6, py - 56), (px + 6, py)]), MARBLE, sh=(3.0, 0.0), tone=MARBLE_SHADE, lw=1.2)
    hx, hy = px, py - 68
    for side in (-1, 1):
        _metal(d, Limb([(hx + side * 10, hy - 6), (hx + side * 24, hy - 10), (hx + side * 28, hy - 24), (hx + side * 24, hy - 32)],
                       [4.6, 3.8, 2.6, 1.2]), sh=(1.0, 0.6), hi=(0.6, 0.4), lw=1.2)
        cel(d, Poly([(hx + side * 10, hy - 2), (hx + side * 20, hy + 2), (hx + side * 12, hy + 6)]), BRONZE, sh=None, lw=0.9,
            line_color=BRONZE_DEEP)
    head = Poly([(hx - 12, hy - 8), (hx - 4, hy - 13), (hx + 4, hy - 13), (hx + 12, hy - 8), (hx + 10, hy + 8), (hx + 8, hy + 18),
                 (hx - 8, hy + 18), (hx - 10, hy + 8)])
    _metal(d, head, sh=(3.0, 0.4), hi=(1.0, 0), lw=1.5)
    _metal(d, Ell(hx, hy + 16, 9, 5.5), sh=(1.4, 0.6), hi=(0.7, 0), lw=1.2, col=BRONZE_LIT)
    for u in (-3.5, 3.5):
        Ell(hx + u, hy + 15.5, 1.4, 1.8).draw(d, fill=BRONZE_DEEP)
        Ell(hx + u * 1.6, hy - 2, 1.8, 1.4).draw(d, fill=BRONZE_DEEP)
    Ell(hx, hy + 21, 4, 3.4).draw(d, fill=None, outline=GOLD, width=1.4)
    for (u, v) in ((-6, -10), (7, 4), (-8, 8)):
        Ell(hx + u, hy + v, 2.2, 1.2).draw(d, fill=PATINA)
    # the altar, before it
    faces_ = []
    done(d, lambda L: faces_.extend(box(L, m, -1.3, -0.25, 0.3, 0.32, 0, 26, MARBLE, top=MARBLE_LIT, right=MARBLE_DEEP, lw=1.4)),
         rim=0, deep=0, lw=1.6, line=ink(MARBLE_SHADE))
    _, lf, rf = faces_
    for face, a, b in ((lf, (-1.3, 0.32), (0.3, 0.32)), (rf, (0.3, 0.32), (0.3, -0.25))):
        clipped(d, face, lambda L, a=a, b=b: L.polygon([m.at(*a, 17), m.at(*b, 17), m.at(*b, 21), m.at(*a, 21)], fill=RED))
    gx, gy = m.at(-0.5, 0.32, 10)
    d.line(arc_pts(gx, gy - 4, 16, 6, 10, 170, 10), fill=IVY, width=2.6)
    for k in range(5):
        a = math.radians(20 + k * 35)
        Ell(gx + 16 * math.cos(a), gy - 4 + 6 * math.sin(a), 1.6, 1.6).draw(d, fill=FLOWERS[k % 3])
    # the fire on its top: a bed of coals, flames painted and on the glow
    fx, fy = m.at(-0.5, 0.03, 26)
    cel(d, Ell(fx, fy, 14, 5), (90, 50, 40), sh=None, lw=0.9)
    flame(d, fx - 3, fy + 1, 10, 22, line=True)
    flame(d, fx + 5, fy + 1, 7, 15, line=True)
    if g is not None:
        _flame(g, fx, fy + 1, 13, 28, sway=1.3)
        glow_dot(g, fx, fy - 8, 16, FIRE, FIRE_CORE)


# -- The shrine to Pan --------------------------------------------------------------------------------------

def _garland(d, a, b, sag):
    """A garland of leaves hung between two points, sagging `sag`, flowers in it."""
    pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)) for t in (i / 8.0 for i in range(9))]
    d.line(pts, fill=ink(IVY), width=3.6)
    d.line(pts, fill=IVY_LIT, width=2.2)
    for (i, p) in enumerate(pts[1:-1:2]):
        Ell(p[0], p[1] + 0.5, 1.5, 1.5).draw(d, fill=FLOWERS[i % 3])


@curio("acropolis_shrine", size=(104, 152), anchor=(52, 136), cells=rect(2, 2), lands=("meadows",), many=5, sway=2.0)
def acropolis_shrine(d, g, m):
    """A little round temple to Pan in the grass: a step of marble, four columns under a ring and a dome, garlands hung
    between the columns' heads; the goat-god in bronze inside, sitting and piping."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 40, 16, 56)
    drum(d, m, -0.5, -0.5, 0.88, 0, 7, MARBLE, lw=1.3)
    R = 0.58
    cols = [(-0.5 + R * math.cos(math.radians(a)), -0.5 + R * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
    back = [c for c in cols if c[0] + c[1] < -1.0 + 0.01]
    front = [c for c in cols if c not in back]
    for (x, y) in back:
        drum(d, m, x, y, 0.09, 7, 54, MARBLE, lw=1.1)
    # Pan on a little plinth inside, his goat's legs crossed, his pipes to his lips
    sx, sy = m.at(-0.5, -0.5, 7)
    cel(d, RRect(sx - 7, sy - 8, sx + 7, sy, 1.0), MARBLE_SHADE, sh=None, lw=1.0)
    cel(d, Limb([(sx - 4, sy - 10), (sx + 4, sy - 12), (sx + 6, sy - 6), (sx + 9, sy - 9)], [3.4, 3.0, 2.0, 1.4]), PAN, sh=(1.0, 0.0),
        lw=1.0, line_color=BRONZE_DEEP)
    _metal(d, Poly([(sx - 6, sy - 10), (sx - 5, sy - 26), (sx + 4, sy - 27), (sx + 5, sy - 11)]), sh=(1.6, 0.0), hi=(0.8, 0), lw=1.2,
           col=PAN)
    _metal(d, Ell(sx - 1, sy - 32, 4.6, 5.0), sh=(1.0, 0.3), hi=(0.6, 0), lw=1.1, col=PAN)
    for side in (-1, 1):
        cel(d, Poly([(sx - 1 + side * 3, sy - 36), (sx - 1 + side * 7, sy - 43), (sx - 1 + side * 4.5, sy - 35)]), BRONZE_LIT, sh=None,
            lw=0.8, line_color=BRONZE_DEEP)
    cel(d, Poly([(sx - 7, sy - 31), (sx - 4, sy - 31), (sx - 3, sy - 24), (sx - 8, sy - 25)]), GOLD, sh=None, lw=0.8)
    stroke(d, [(sx + 2, sy - 23), (sx - 4, sy - 28)], 2.4, PAN)
    for (x, y) in front:
        drum(d, m, x, y, 0.09, 7, 54, MARBLE, lw=1.1)
    # offerings at the step: a bowl of milk and a round of cheese
    ox_, oy_ = m.at(-0.02, 0.0, 7)
    cel(d, Poly(arc_pts(ox_, oy_ - 1, 5, 2.6, 0, 180, 8)), (196, 110, 70), sh=(1.0, 0), lw=0.8)
    Ell(ox_, oy_ - 1.2, 4.2, 1.4).draw(d, fill=(252, 250, 240))
    cel(d, Ell(ox_ + 8, oy_ - 1.5, 3.4, 2.2), (246, 220, 140), sh=(1.0, 0.6), tone=(214, 176, 96), lw=0.8)
    # the ring over the columns and the garlands hung from it
    drum(d, m, -0.5, -0.5, 0.74, 54, 61, MARBLE, lw=1.2)
    for (a, b) in ((cols[1], cols[0]), (cols[0], cols[3])):
        _garland(d, m.at(a[0], a[1], 53), m.at(b[0], b[1], 53), 9)
    # the dome
    lathe(d, m, -0.5, -0.5, [(61, 19), (61, 16), (66, 15), (72, 11), (76, 6), (78, 0)], MARBLE_LIT, lw=1.3, rings=(66,))
    tx, ty = m.at(-0.5, -0.5, 78)
    cel(d, Ell(tx, ty - 2, 2.4, 2.4), GOLD, sh=None, lw=0.8)


# -- The wine press -----------------------------------------------------------------------------------------

@curio("acropolis_winepress", size=(140, 132), anchor=(80, 116), cells=rect(3, 2), lands=("terraces",), many=5, sway=3.0)
def acropolis_winepress(d, g, m):
    """A great vat of staves full of crushed grapes, the beam of its press over it, under a linen awning on four poles
    that sways in the wind; baskets of grapes before it and amphorae stacked beside."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 54, 20, 50)
    xa, xb, ya, yb, z = -2.3, 0.0, -1.4, -0.15, 60
    for (x, y) in ((xa, ya), (xb, ya)):
        stroke(d, [m.at(x, y, 0), m.at(x, y, z)], 3.0, WOOD_SHADE)
    # the amphorae, stacked against the back
    for (k, (x, y)) in enumerate(((-2.1, -1.15), (-1.85, -1.2), (-1.6, -1.15))):
        lathe(d, m, x, y, [(0, 1), (3, 4), (10, 6.5), (18, 5), (22, 2.4), (25, 2.6)], TERRACOTTA, lw=1.1)
    # the vat and the press's frame over it
    vx, vy = -1.0, -0.6
    for u in (-0.55, 0.55):
        stroke(d, [m.at(vx + u, vy, 0), m.at(vx + u, vy, 44)], 3.6, WOOD_DEEP)
    done(d, lambda L: drum(L, m, vx, vy, 0.52, 0, 22, WOOD, lw=1.3), rim=0.8, rim_k=0.6, deep=2.0, deep_k=0.8, lw=1.5)
    # its staves stained purple where the must has run down them
    for k in range(5):
        a = math.radians(20 + k * 32)
        tx_, ty_ = m.at(vx, vy, 22)
        px_ = tx_ + 20.8 * math.cos(a) * 0.95
        stroke(d, [(px_, ty_ + 10.4 * math.sin(a) * 0.95), (px_, ty_ + 10.4 * math.sin(a) + 6 + 4 * (k % 2))], 1.6, (120, 40, 76))
    for zz in (5, 16):
        tx, ty = m.at(vx, vy, zz)
        d.line(arc_pts(tx, ty, 20.8, 10.4, 5, 175, 12), fill=(80, 80, 90), width=1.6)
    tx, ty = m.at(vx, vy, 22)
    cel(d, Ell(tx, ty, 18, 8.6), MUST, sh=None, lw=1.0)
    for (u, v) in ((-8, -1), (2, 2), (9, -2), (-2, -3)):
        Ell(tx + u, ty + v, 2.6, 1.6).draw(d, fill=GRAPE_LIT)
    stroke(d, [m.at(vx - 0.6, vy, 44), m.at(vx + 0.6, vy, 44)], 4.4, WOOD_DEEP)
    stroke(d, [m.at(vx - 0.6, vy, 44.5), m.at(vx + 0.6, vy, 44.5)], 2.0, WOOD)
    sx, sy = m.at(vx, vy, 44)
    stroke(d, [(sx, sy), (sx, ty - 4)], 3.0, WOOD_SHADE)
    cel(d, Ell(sx, ty - 4, 9, 3.6), WOOD_LIT, sh=None, lw=0.9)
    # the wine running from a spout in the vat's side into a jar set under it, splashes of it round
    spx, spy = m.at(vx + 0.36, vy + 0.36, 5)
    stroke(d, [(spx, spy), (spx + 5, spy + 1)], 2.6, WOOD_DEEP)
    stroke(d, [(spx + 5, spy + 1), (spx + 6.5, spy + 6), (spx + 6.8, spy + 11)], 2.0, MUST)
    jx_, jy_ = m.at(vx + 0.5, vy + 0.62, 0)
    lathe(d, m, vx + 0.5, vy + 0.62, [(0, 2), (2, 4), (7, 4.6), (9, 3), (10, 3.4)], TERRACOTTA, lw=1.0)
    for (u, v) in ((-0.3, 0.6), (0.1, 0.4), (-0.6, 0.75)):
        px_, py_ = m.at(vx + u, vy + v)
        Ell(px_, py_, 3.2, 1.4).draw(d, fill=(140, 40, 80))
    # baskets of grapes before it
    for (x, y) in ((-0.2, 0.0), (0.15, -0.35)):
        lathe(d, m, x, y, [(0, 7), (8, 9.5), (9, 9.5)], WICKER, lw=1.0, rings=(4,))
        bx, by = m.at(x, y, 9)
        blob(d, [Ell(bx + u, by + v, 3.2, 3.0) for (u, v) in ((-4, -1), (0, -3), (4, -1), (-2, 1), (2, 1), (0, -1))], GRAPE,
             sh=(1.0, 0.8), tone=MUST, lw=0.9)
        leaf_ = Poly([(bx + 3, by - 4), (bx + 9, by - 8), (bx + 7, by - 2)])
        cel(d, leaf_, IVY_LIT, sh=None, lw=0.7, line_color=ink(IVY))
    for (x, y) in ((xa, yb), (xb, yb)):
        stroke(d, [m.at(x, y, 0), m.at(x, y, z - 4)], 3.0, ink(WOOD))
        stroke(d, [m.at(x, y, 0), m.at(x, y, z - 4)], 1.6, WOOD)
    # the awning: linen sloping from the back down to the front, a red border along its edge
    aw = Poly([m.at(xa - 0.1, ya - 0.1, z + 2), m.at(xb + 0.1, ya - 0.1, z + 2), m.at(xb + 0.1, yb + 0.1, z - 6), m.at(xa - 0.1, yb + 0.1, z - 6)])
    cel(d, aw, LINEN, sh=None, lw=1.3)
    clipped(d, aw, lambda L: L.polygon([m.at(xa - 0.1, yb - 0.12, z - 5), m.at(xb + 0.1, yb - 0.12, z - 5), m.at(xb + 0.1, yb + 0.1, z - 6),
                                        m.at(xa - 0.1, yb + 0.1, z - 6)], fill=RED))
    for i in range(10):
        t = (i + 0.5) / 10
        p = m.at(xa - 0.1 + (xb - xa + 0.2) * t, yb + 0.1, z - 6)
        Poly(arc_pts(p[0], p[1], 6.0, 3.2, 0, 180, 6)).draw(d, fill=RED if i % 2 else LINEN, outline=ink(RED), width=0.7)


# -- The votive olive ---------------------------------------------------------------------------------------

@curio("acropolis_votive", size=(132, 156), anchor=(66, 140), cells=rect(1, 1), lands=(), many=2, sway=4.0,
       glow=dict(period=1900, lo=0.0, hi=1.0, blend="over"))
def acropolis_votive(d, g, m):
    """An old olive, its trunk twisted and split, its crown of silvery leaves hung with ribbons and little bronze discs
    on threads that turn and catch the sun (the glints painted over, on its glow)."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 2, 30, 11, 60)
    # the trunk: two twisted stems from a gnarled foot, forking into limbs
    for (u, v) in ((-12, 3), (11, 3), (-2, 6)):
        cel(d, Limb([(x, y - 6), (x + u * 0.7, y), (x + u, y + v * 0.5)], [6.0, 3.6, 1.4]), OLIVE_BARK, sh=None, lw=1.1)
    cel(d, Limb([(x - 2, y), (x - 9, y - 24), (x - 4, y - 46), (x - 18, y - 70)], [8.0, 6.5, 5.0, 3.2]), OLIVE_BARK, sh=(2.5, 0.0),
        hi=(1.0, 0), lw=1.4)
    cel(d, Limb([(x + 3, y), (x + 8, y - 26), (x + 4, y - 50), (x + 20, y - 74)], [7.0, 6.0, 4.6, 3.0]), OLIVE_BARK, sh=(2.5, 0.0),
        lw=1.4)
    cel(d, Limb([(x + 4, y - 50), (x + 34, y - 64)], [3.6, 2.0]), OLIVE_BARK, sh=(1.0, 0.0), lw=1.1)
    cel(d, Limb([(x - 4, y - 46), (x - 36, y - 60)], [3.6, 2.0]), OLIVE_BARK, sh=(1.0, 0.0), lw=1.1)
    # the crown: clumps of grey-green on the limbs
    clumps = [Ell(x - 40, y - 70, 20, 13), Ell(x - 18, y - 88, 24, 16), Ell(x + 8, y - 96, 24, 16), Ell(x + 34, y - 78, 22, 14),
              Ell(x - 2, y - 76, 18, 12), Ell(x + 18, y - 64, 14, 9), Ell(x - 30, y - 56, 12, 8)]
    done(d, lambda L: blob(L, clumps, OLIVE_LIT, sh=(7.0, 5.0), tone=OLIVE_LEAF, line=False), rim=1.6, rim_k=0.8, deep=3.0, deep_k=0.9,
         lw=1.5, line=ink(OLIVE_LEAF))
    for (u, v) in ((-30, -78), (-10, -98), (16, -104), (34, -88), (-2, -84)):
        for k in range(3):
            a = k * 2.1 + u * 0.1
            Ell(x + u + math.cos(a) * 6, y + v + math.sin(a) * 3, 3.0, 1.3).draw(d, fill=lit(OLIVE_LIT, 0.4))
    # the ribbons and the discs hung from the limbs
    hangs = ((-44, -62, 18), (-24, -76, 24), (-6, -66, 16), (12, -80, 22), (28, -66, 18), (40, -70, 14), (-34, -50, 12))
    for (i, (u, v, ln)) in enumerate(hangs):
        hx, hy = x + u, y + v
        if i % 2 == 0:
            col = RIBBONS[(i // 2) % 4]
            pts = [(hx, hy), (hx + 2, hy + ln * 0.5), (hx - 1, hy + ln)]
            stroke(d, pts, 3.4, ink(col))
            stroke(d, pts, 2.0, col)
        else:
            d.line([(hx, hy), (hx, hy + ln - 5)], fill=(120, 100, 80), width=0.6)
            cel(d, Ell(hx, hy + ln, 4.0, 4.6), BRONZE, sh=(1.2, 0.0), tone=BRONZE_SHADE, hi=(0.8, 0), hi_tone=BRONZE_LIT, lw=0.9,
                line_color=BRONZE_DEEP)
            if g is not None:
                glow_dot(g, hx - 1, hy + ln - 1, 7, (255, 236, 170), core=(255, 255, 240))
