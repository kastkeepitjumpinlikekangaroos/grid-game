"""The Shogunate's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Shogunate
is a country in spring: what stands in it is the farmers', the shrines', the craftsmen's and the bathers'.

- **The water wheel**, by the paddies: a wheel of paddles turning in a channel beside a little thatched pump hut
  (four frames of an eighth of a turn), water spilling off it.
- **The fox shrine**, at the shrines: a tiny shrine on a stone step between two stone foxes in red bibs, candles
  lit before it (a glow, painted over).
- **The deer scarer**, in the bamboo: a bamboo pipe filling from a spout, tipping to pour and knocking back onto its
  stone (six frames), over a stone basin.
- **The bath**, at the springs: a great wooden tub steaming, a bucket and a stool, a towel on a rail before a screen
  of bamboo (the towel swaying).
- **The umbrella maker's rack**, in the groves: paper umbrellas, red and cream, open and drying on a rack, turning
  a little in the wind (swaying).
- **The carp streamers**, anywhere: a tall pole with three carp of cloth flying from it, waving (four frames)."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lit, mix, over, pool, rect, shade, stroke)
from landmarks_shogunate import (PLASTER, STONE, STONE_LIT, STONE_SHADE, TILE, TILE_LIT, TILE_SHADE, TORII_BLACK,  # noqa: F401
                                 VERMILION, VERMILION_LIT, VERMILION_SHADE, GLOW_WARM, GLOW_CORE)

WOOD = (170, 120, 76)
WOOD_DARK = (112, 78, 52)
CEDAR = (196, 150, 104)            # the tub's pale cedar
THATCH = (196, 160, 96)
WATER = (120, 196, 220)
WATER_PALE = (196, 236, 248)
BAMBOO = (150, 196, 96)
BAMBOO_DRY = (206, 194, 130)
PAPER_RED = (222, 66, 60)
PAPER_CREAM = (246, 232, 200)
FOX = (232, 228, 218)              # the foxes' pale stone
BIB = (226, 52, 44)
CANDLE = (250, 244, 226)
TOWEL = (240, 246, 250)
TOWEL_BLUE = (70, 110, 180)
CARP = ((52, 52, 66), (222, 60, 52), (70, 130, 210))     # the father, the mother, the child
GOLD = (246, 200, 80)


def _candle(d, g, x, y, h):
    """A candle standing on (x, y), `h` tall, its flame lit (on the glow too, painted over)."""
    cel(d, RRect(x - 1.5, y - h, x + 1.5, y + 0.6, 0.6), CANDLE, sh=(0.6, 0.0), lw=0.7)
    flame(d, x, y - h - 0.3, 2.6, 5.0, line=False)
    if g is not None:
        glow_dot(g, x, y - h - 2.5, 4.5, (255, 200, 110))
        flame(g, x, y - h - 0.3, 2.6, 5.0, line=False)


# -- The water wheel ----------------------------------------------------------------------------------------

WHEEL_R = 30.0


@curio("shogunate_wheel", size=(128, 124), anchor=(70, 108), cells=rect(3, 2), lands=("paddies",), many=5,
       frames=4, fps=4,
       emit=[dict(x=-52, y=-34, sx=4, sy=3, kind="falls", rate=3.0, rgb=(0.74, 0.90, 0.96))])
def shogunate_wheel(d, g, m):
    """A wheel of paddles on a timber axle, square to the eye, turning in a channel of water (an eighth of a turn over
    the frames), water running off its paddles; beside it a little pump hut of plaster and timber under thatch."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 56, 20, 54)
    # the hut on the right, its door to us
    tp, lf, rf = box(d, m, -0.7, -1.4, 0.4, -0.1, 0, 26, PLASTER, lw=1.2)
    clipped(d, lf, lambda L: [L.line([m.at(xx, -0.1, 0), m.at(xx, -0.1, 26)], fill=WOOD_DARK, width=1.6) for xx in (-0.7, -0.15, 0.4)])
    door = Poly([m.at(-0.1, -0.1, 0), m.at(0.25, -0.1, 0), m.at(0.25, -0.1, 18), m.at(-0.1, -0.1, 18)])
    cel(d, door, WOOD_DARK, sh=None, lw=0.9)
    z, ridge = 24, 46
    near = Poly([m.at(-0.85, -0.75, ridge), m.at(0.55, -0.75, ridge), m.at(0.55, 0.05, z), m.at(-0.85, 0.05, z)])
    gable = Poly([m.at(0.55, -1.55, z), m.at(0.55, -0.75, ridge), m.at(0.55, 0.05, z)])
    cel(d, gable, shade(THATCH, 0.9), sh=None, lw=1.2)
    cel(d, near, THATCH, sh=None, lw=1.3)
    clipped(d, near, lambda L: [L.line([m.at(-0.85 + k * 0.18, -0.75, ridge), m.at(-0.87 + k * 0.18, 0.05, z)], fill=shade(THATCH, 0.5),
                                       width=0.6) for k in range(1, 8)])
    stroke(d, [m.at(-0.88, -0.75, ridge + 1), m.at(0.58, -0.75, ridge + 1)], 2.4, shade(THATCH, 1.0))
    # the channel before it, and the wheel in it, on the left
    ch = Poly([m.at(-2.45, -0.75), m.at(-0.9, -0.75), m.at(-0.9, 0.4), m.at(-2.45, 0.4)])
    cel(d, ch, WATER, sh=None, lw=1.0, line_color=shade(WATER, 1.2))
    wx, wy = m.at(-1.7, -0.15, 4 + WHEEL_R)
    stroke(d, [(wx + 30, wy + 2), (wx, wy)], 3.6, WOOD_DARK)        # the axle into the hut
    turn = m.phase * 2 * math.pi / 8
    for k in range(8):
        a = turn + k * math.pi / 4
        p = (wx + math.cos(a) * WHEEL_R * 0.8, wy + math.sin(a) * WHEEL_R)
        stroke(d, [(wx, wy), p], 2.6, WOOD_DARK)
        stroke(d, [(wx, wy), p], 1.2, WOOD)
    for r in (WHEEL_R, WHEEL_R - 7):
        Ell(wx, wy, r * 0.8, r).draw(d, fill=None, outline=ink(WOOD), width=3.6)
        Ell(wx, wy, r * 0.8, r).draw(d, fill=None, outline=WOOD, width=2.0)
    for k in range(8):
        a = turn + k * math.pi / 4
        px, py = wx + math.cos(a) * (WHEEL_R - 8) * 0.8, wy + math.sin(a) * (WHEEL_R - 8)
        qx, qy = wx + math.cos(a) * (WHEEL_R + 5) * 0.8, wy + math.sin(a) * (WHEEL_R + 5)
        ta, tb = -math.sin(a) * 4.2 * 0.8, math.cos(a) * 4.2
        cel(d, Poly([(px - ta, py - tb), (qx - ta, qy - tb), (qx + ta, qy + tb), (px + ta, py + tb)]), lit(WOOD, 0.3), sh=None, lw=1.0)
        if math.sin(a) < -0.3 and math.cos(a) < 0:
            d.line([(qx, qy), (qx - 1.5, qy + 10)], fill=WATER_PALE, width=1.4)
    cel(d, Ell(wx, wy, 4, 5), WOOD_DARK, sh=None, lw=1.0)
    # the water broken white where the paddles dip
    bx, by = m.at(-1.7, -0.15)
    for u in (-14, 0, 12):
        Ell(bx + u, by + 1, 5, 1.6).draw(d, fill=WATER_PALE)


# -- The fox shrine -----------------------------------------------------------------------------------------

def _fox(d, x, y, face):
    """A stone fox sitting on a little plinth at (x, y), turned three-quarters toward `face` (+1 right, -1 left): its
    brush curled up behind it, its ears up, a red bib at its throat."""
    cel(d, RRect(x - 9, y - 7, x + 9, y + 1, 1.5), STONE, sh=(2.0, 0.0), tone=STONE_SHADE, lw=1.1)
    y -= 7

    def F(pts):
        return Poly([(x + face * u * 1.2, y + v * 1.2) for (u, v) in pts])
    tail = F([(-4, -2), (-11, -10), (-12, -24), (-7, -30), (-5, -22), (-7, -12), (-1, -4)])
    cel(d, tail, FOX, sh=(1.6, 0.0), tone=shade(FOX, 0.6), lw=1.1)
    body = F([(-6, 0), (-7, -12), (-3, -22), (3, -24), (6, -18), (5, -8), (7, 0)])
    cel(d, body, FOX, sh=(2.4, 0.0) if face > 0 else (-0.0, 0.0), tone=shade(FOX, 0.6), hi=(1.0, 0), lw=1.2)
    cel(d, F([(3, 0), (4, -10), (7, -10), (7, 0)]), lit(FOX, 0.3), sh=None, lw=0.9)          # the near foreleg
    head = F([(-2, -24), (-2, -31), (0, -38), (3, -32), (6, -33), (8, -38), (9, -30), (15, -26), (13, -23), (4, -21)])
    cel(d, head, FOX, sh=None, lw=1.2)
    d.line([(x + face * 4.8, y - 33.6), (x + face * 7.8, y - 34.2)], fill=TORII_BLACK, width=1.1)
    Ell(x + face * 17.4, y - 30.6, 1.2, 1.1).draw(d, fill=TORII_BLACK)
    cel(d, F([(-3, -22), (7, -22), (6, -16), (2, -13), (-2, -16)]), BIB, sh=None, lw=0.9)


@curio("shogunate_fox", size=(120, 100), anchor=(64, 86), cells=rect(3, 1), lands=("shrines",), many=5,
       glow=dict(period=900, lo=0.4, hi=1.0, blend="over"))
def shogunate_fox(d, g, m):
    """A tiny shrine of timber painted vermilion under a roof of blue-grey tile, on a stone step, a stone fox in a red bib
    sitting either side of it facing in, candles lit on the step before its doors."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 3, 50, 14, 58)
    _fox(d, *m.at(-2.0, 0.0), 1)
    # the step and the shrine on it
    box(d, m, -1.42, -0.42, -0.58, 0.42, 0, 7, STONE, top=STONE_LIT, right=STONE_SHADE, lw=1.2)
    _, lf, _ = box(d, m, -1.3, -0.3, -0.7, 0.18, 7, 30, VERMILION, top=VERMILION_LIT, right=VERMILION_SHADE, lw=1.2)
    doors = Poly([m.at(-1.2, 0.18, 9), m.at(-0.8, 0.18, 9), m.at(-0.8, 0.18, 26), m.at(-1.2, 0.18, 26)])
    cel(d, doors, (90, 60, 50), sh=None, lw=0.9)
    d.line([m.at(-1.0, 0.18, 9), m.at(-1.0, 0.18, 26)], fill=GOLD, width=0.8)
    z, ridge = 29, 42
    far = Poly([m.at(-1.45, -0.45, z), m.at(-0.55, -0.45, z), m.at(-0.55, -0.06, ridge), m.at(-1.45, -0.06, ridge)])
    near = Poly([m.at(-1.45, -0.06, ridge), m.at(-0.55, -0.06, ridge), m.at(-0.5, 0.38, z - 2), m.at(-1.5, 0.38, z - 2)])
    gable = Poly([m.at(-0.55, -0.45, z), m.at(-0.55, -0.06, ridge), m.at(-0.5, 0.38, z - 2)])
    cel(d, far, TILE_LIT, sh=None, lw=1.2)
    cel(d, gable, VERMILION_SHADE, sh=None, lw=1.1)
    cel(d, near, TILE, sh=None, lw=1.3)
    clipped(d, near, lambda L: [L.line([m.at(-1.45 + k * 0.15, -0.06, ridge), m.at(-1.5 + k * 0.165, 0.38, z - 2)], fill=TILE_SHADE, width=0.7)
                                for k in range(1, 7)])
    stroke(d, [m.at(-1.5, -0.06, ridge + 1), m.at(-0.5, -0.06, ridge + 1)], 2.4, TILE_SHADE)
    for (u, v, h) in ((-1.25, 0.33, 5), (-0.75, 0.33, 5), (-1.0, 0.36, 3.5)):
        _candle(d, g, *m.at(u, v, 7), h)
    _fox(d, *m.at(0.0, 0.0), -1)


# -- The deer scarer ----------------------------------------------------------------------------------------

TIPS = (22.0, 16.0, 10.0, 4.0, -30.0, 28.0)      # the pipe's mouth's rise in degrees, frame by frame: filling, pouring, knocked back


@curio("shogunate_scarer", size=(110, 96), anchor=(64, 78), cells=rect(2, 1), lands=("bamboo",), many=5,
       frames=6, fps=3,
       emit=[dict(x=-34, y=-52, sx=2, sy=2, kind="falls", rate=2.5, rgb=(0.74, 0.90, 0.96))])
def shogunate_scarer(d, g, m):
    """A shishi-odoshi: a length of bamboo on a pivot between two posts, filling from a spout until it tips to pour
    into a stone basin, and swinging back to knock its end on a stone (six frames)."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 3, cy + 3, 42, 13, 58)
    # the stone basin under its mouth, water in it
    bx, by = m.at(-1.1, 0.05)
    cel(d, Poly(arc_pts(bx, by - 6, 15, 6, 0, 180, 12) + [(bx - 15, by - 10), (bx + 15, by - 10)]), STONE, sh=(3.0, 0.0),
        tone=STONE_SHADE, lw=1.2)
    cel(d, Ell(bx, by - 10, 15, 6), STONE_LIT, sh=None, lw=1.1)
    cel(d, Ell(bx, by - 10, 11, 4), WATER, sh=None, lw=0.8, line_color=shade(WATER, 1.0))
    # the spout on its post, feeding the pipe's mouth
    sx, sy = m.at(-1.45, -0.3)
    stroke(d, [(sx, sy), (sx, sy - 42)], 3.6, ink(BAMBOO))
    stroke(d, [(sx, sy), (sx, sy - 42)], 2.4, BAMBOO)
    stroke(d, [(sx + 3, sy - 40), (sx - 11, sy - 36)], 3.0, BAMBOO_DRY)
    cel(d, Ell(sx - 11, sy - 36, 1.6, 1.8), (120, 110, 70), sh=None, lw=0.6)
    # the stone it knocks on, and the posts of its pivot
    kx, ky = m.at(0.35, 0.05)
    cel(d, Ell(kx, ky - 3, 8, 4), STONE, sh=(2.0, 1.0), tone=STONE_SHADE, lw=1.1)
    px, py = m.at(-0.35, 0.0)
    hy = py - 20
    stroke(d, [(px + 3, py - 2), (px + 3, hy - 3)], 2.6, WOOD_DARK)
    # the pipe, pivoted at (px, hy): its mouth (cut slant) to the left, its closed end over the stone
    a = math.radians(TIPS[m.frame])
    ux, uy = -math.cos(a), -math.sin(a)
    mouth = (px + ux * 30, hy + uy * 30)
    end = (px - ux * 20, hy - uy * 20)
    cel(d, Limb([end, mouth], 4.2, cap=False), BAMBOO, sh=(0.0, -1.5), tone=shade(BAMBOO, 0.8), lw=1.2)
    for t in (0.15, 0.55):
        q = (px - ux * 20 + (ux * 50) * t, hy - uy * 20 + (uy * 50) * t)
        d.line([(q[0] - uy * 4.2, q[1] + ux * 4.2), (q[0] + uy * 4.2, q[1] - ux * 4.2)], fill=ink(BAMBOO), width=1.0)
    cel(d, Ell(mouth[0], mouth[1], 2.6, 4.2), (90, 110, 60), sh=None, lw=0.8)
    if TIPS[m.frame] < 0:
        d.line([mouth, (mouth[0] - 1, mouth[1] + 8), (mouth[0] - 1.5, by - 12)], fill=WATER_PALE, width=2.0)
    else:
        d.line([(sx - 11.5, sy - 35), (sx - 11.5, mouth[1] - 2)], fill=WATER_PALE, width=1.2)
    stroke(d, [(px - 3, py + 1), (px - 3, hy - 3)], 2.6, WOOD)
    cel(d, Ell(px, hy, 1.8, 1.8), WOOD_DARK, sh=None, lw=0.6)


# -- The bath -----------------------------------------------------------------------------------------------

@curio("shogunate_bath", size=(124, 108), anchor=(66, 92), cells=rect(2, 2), lands=("springs",), many=5, sway=2.0,
       emit=[dict(x=-6, y=-36, sx=14, sy=5, kind="mist", rate=3.0, rgb=(0.94, 0.95, 0.96))])
def shogunate_bath(d, g, m):
    """A great round tub of pale cedar hooped in bamboo, full and steaming, before a screen of bamboo; a towel hung on
    a rail beside it, a bucket and a little stool."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 44, 16, 56)
    # the screen of bamboo behind, along the far side
    for i in range(14):
        u = -1.45 + i * 0.105
        p0, p1 = m.at(u, -1.42), m.at(u, -1.42, 52 + 4 * ((i * 7) % 3))
        stroke(d, [p0, p1], 4.2, ink(BAMBOO_DRY))
        stroke(d, [p0, p1], 2.8, BAMBOO_DRY if i % 2 else lit(BAMBOO_DRY, 0.3))
    for zz in (14, 40):
        stroke(d, [m.at(-1.5, -1.42, zz), m.at(0.0, -1.42, zz)], 2.0, WOOD_DARK)
    # the tub
    tx, ty = -0.6, -0.6
    body = drum(d, m, tx, ty, 0.72, 0, 24, CEDAR, top=CEDAR, lw=1.4)
    clipped(d, body, lambda L: [L.line([(m.at(tx, ty)[0] + k * 5, m.at(tx, ty)[1] + 8), (m.at(tx, ty)[0] + k * 5, m.at(tx, ty, 24)[1] - 6)],
                                       fill=shade(CEDAR, 0.5), width=0.6) for k in range(-4, 5)])
    wx, wy = m.at(tx, ty, 24)
    for zz in (5, 18):
        clipped(d, body, lambda L, zz=zz: L.line(arc_pts(wx, wy + 24 - zz, 20.4, 10.2, 0, 180, 14), fill=BAMBOO, width=2.4))
    cel(d, Ell(wx, wy, 17.5, 8.6), WATER, sh=(0.0, -2.0), tone=lit(WATER, 0.4), lw=1.0, line_color=shade(WATER, 1.0))
    d.line(arc_pts(wx, wy, 19.5, 9.6, 180, 360, 14), fill=lit(CEDAR, 0.4), width=1.2)
    # the towel rail on the right, a towel over it
    r0, r1 = m.at(0.1, -1.2), m.at(0.1, -0.2)
    for (x_, y_) in (r0, r1):
        stroke(d, [(x_, y_), (x_, y_ - 34)], 2.4, WOOD_DARK)
    stroke(d, [(r0[0], r0[1] - 32), (r1[0], r1[1] - 32)], 2.0, WOOD)
    t0 = (r0[0] + (r1[0] - r0[0]) * 0.25, r0[1] + (r1[1] - r0[1]) * 0.25 - 32)
    t1 = (r0[0] + (r1[0] - r0[0]) * 0.75, r0[1] + (r1[1] - r0[1]) * 0.75 - 32)
    towel = Poly([t0, t1, (t1[0], t1[1] + 18), (t0[0] + 1, t0[1] + 20)])
    cel(d, towel, TOWEL, sh=(2.0, 0.0), tone=(206, 214, 226), lw=1.1)
    clipped(d, towel, lambda L: L.line([(t0[0], t0[1] + 15), (t1[0], t1[1] + 13)], fill=TOWEL_BLUE, width=2.0))
    # a bucket and a stool before it
    drum(d, m, 0.05, 0.1, 0.18, 0, 9, CEDAR, lw=1.0)
    bx, by = m.at(0.05, 0.1, 9)
    d.line(arc_pts(bx, by, 4.8, 6, 180, 360, 8), fill=WOOD_DARK, width=0.9)
    box(d, m, -1.0, 0.12, -0.6, 0.42, 0, 8, WOOD, lw=1.0)


# -- The umbrella maker's rack ------------------------------------------------------------------------------

def _umbrella(d, x, y, r, tilt, col, ribs=10):
    """An open paper umbrella, its canopy's rim centred on (x, y), `r` round, its tip tilted `tilt` degrees from up and
    its handle down through the rim's middle."""
    t = math.radians(tilt)
    tipx, tipy = x + math.sin(t) * r * 0.45, y - math.cos(t) * r * 0.45
    rim = [(x + r * math.cos(a) * math.cos(t) * 1.0 - 0.0, y + r * 0.42 * math.sin(a) + r * math.cos(a) * math.sin(t) * 0.3)
           for a in (math.radians(k * 360.0 / 40) for k in range(41))]
    stroke(d, [(x, y), (x - math.sin(t) * r * 0.9, y + math.cos(t) * r * 0.9)], 1.6, WOOD_DARK)
    back = Poly([rim[i] for i in range(20, 41)] + [(tipx, tipy)])
    cel(d, back, shade(col, 0.6), sh=None, lw=1.0)
    front = Poly([rim[i] for i in range(0, 21)] + [(tipx, tipy)])
    cel(d, front, col, sh=None, lw=1.2)
    for k in range(ribs):
        p = rim[int(k * 20 / (ribs - 1))]
        d.line([(tipx, tipy), p], fill=ink(col), width=0.6)
    d.line(rim[:21], fill=ink(col), width=1.2)
    cel(d, Ell(tipx, tipy, 1.8, 1.8), WOOD_DARK, sh=None, lw=0.6)


@curio("shogunate_umbrellas", size=(128, 104), anchor=(72, 90), cells=rect(3, 1), lands=("groves",), many=5, sway=3.0)
def shogunate_umbrellas(d, g, m):
    """A maker's drying rack of bamboo: paper umbrellas, red and cream, open and propped along it on their handles at
    their own tilts, two more open on the grass before it; they sway as the wind turns them."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 3, 56, 14, 52)
    # the rack: two trestles and a pole along x
    for xx in (-2.2, 0.2):
        for s in (-0.25, 0.25):
            stroke(d, [m.at(xx, s), m.at(xx, 0, 28)], 2.4, BAMBOO_DRY)
    stroke(d, [m.at(-2.35, 0, 27), m.at(0.35, 0, 27)], 3.0, ink(BAMBOO_DRY))
    stroke(d, [m.at(-2.35, 0, 27), m.at(0.35, 0, 27)], 1.8, BAMBOO_DRY)
    for (u, tilt, col) in ((-2.0, -20, PAPER_CREAM), (-1.45, 10, PAPER_RED), (-0.85, -8, PAPER_CREAM), (-0.25, 18, PAPER_RED)):
        x, y = m.at(u, -0.15, 44)
        _umbrella(d, x, y, 18, tilt, col)
    for (u, v, tilt, col) in ((-1.7, 0.3, -60, PAPER_RED), (-0.5, 0.32, 55, PAPER_CREAM)):
        x, y = m.at(u, v, 10)
        _umbrella(d, x, y, 13, tilt, col, ribs=8)


# -- The carp streamers -------------------------------------------------------------------------------------

def _carp(d, x, y, ln, w, col, phase, seed):
    """A carp of cloth flying from the pole at (x, y) out to the right, `ln` long and `w` round at its mouth, its body
    rippling along its length with `phase`."""
    n = 10
    pts = []
    for i in range(n + 1):
        t = i / n
        wave = math.sin(2 * math.pi * (t * 1.1 - phase) + seed) * (1.0 + 4.0 * t)
        pts.append((x + 4 + ln * t, y + 2 * t + wave))
    widths = [w * (1 - 0.6 * (i / n) ** 1.4) for i in range(n + 1)]
    body = Limb(pts, widths, cap=False, cap0=True)
    cel(d, body, col, sh=(0.0, -2.0), tone=shade(col, 0.7), lw=1.2)
    for i in range(2, n - 1, 2):
        px, py = pts[i]
        d.line(arc_pts(px - 1, py, 3.2, widths[i] * 0.8, 300, 420, 6), fill=lit(col, 0.6), width=0.8)
    tx, ty = pts[-1]
    tw = widths[-1]
    cel(d, Poly([(tx - 1, ty - tw), (tx + 9, ty - tw - 5 + pts[-2][1] - ty), (tx + 5, ty), (tx + 9, ty + tw + 4), (tx - 1, ty + tw)]), col,
        sh=None, lw=1.0)
    mx, my = pts[0]
    cel(d, Ell(mx - 1, my, 2.4, w), PAPER_CREAM, sh=None, lw=0.9, line_color=ink(col))
    cel(d, Ell(mx + 6, my - w * 0.35, 2.6, 2.6), (250, 250, 250), sh=None, lw=0.8, line_color=ink(col))
    Ell(mx + 6.4, my - w * 0.35, 1.2, 1.2).draw(d, fill=(30, 30, 40))


@curio("shogunate_carp", size=(108, 186), anchor=(24, 172), cells=rect(1, 1), lands=(), many=3, frames=4, fps=5)
def shogunate_carp(d, g, m):
    """A tall pole with a gilt ball and a pinwheel on its top and a streamer under them, three carp of cloth flying out
    from it on the wind, black over red over blue, rippling."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 12, 5, 64)
    top = y - 156
    stroke(d, [(x, y), (x, top)], 4.0, ink(BAMBOO_DRY))
    stroke(d, [(x, y), (x, top)], 2.6, BAMBOO_DRY)
    for k in range(1, 8):
        d.line([(x - 2, y - k * 20), (x + 2, y - k * 20)], fill=ink(BAMBOO_DRY), width=0.7)
    ph = m.phase
    # the streamer of five colours under the top
    sw = [(x + 3 + 52 * t, top + 10 + 3 * math.sin(2 * math.pi * (t - ph)) * t * 2) for t in (i / 8.0 for i in range(9))]
    for (k, col) in enumerate(((70, 130, 210), (250, 250, 240), (222, 60, 52), (246, 200, 80), (60, 160, 90))):
        d.line([(px, py + k * 1.8) for (px, py) in sw], fill=col, width=2.0)
    for (k, (ln, w)) in enumerate(((62, 9.0), (52, 7.6), (40, 6.2))):
        _carp(d, x, top + 30 + k * 26, ln, w, CARP[k], ph, k * 1.3)
    # the ball and the pinwheel on the top
    for k in range(6):
        a = math.radians(k * 60 + 15)
        cel(d, Poly([(x, top - 4), (x + 7 * math.cos(a), top - 4 + 7 * math.sin(a)), (x + 7 * math.cos(a + 0.6), top - 4 + 7 * math.sin(a + 0.6))]),
            GOLD, sh=None, lw=0.7)
    cel(d, Ell(x, top - 4, 2.4, 2.4), GOLD, sh=None, lw=0.8)
