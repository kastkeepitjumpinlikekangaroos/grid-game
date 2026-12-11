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

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, blob, box, cel, clipped, curio, done, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, light_mass, lit, mask_of, mix, over, pool, rect, shade, stroke)
from landmarks_shogunate import (LACQUER_CORE, PLASTER, ROOF_BEVEL, ROOF_DARK, ROOF_LIT, STONE, STONE_CORE, STONE_LIT,  # noqa: F401
                                 STONE_SHADE, TILE, TILE_LIT, TILE_SHADE, TORII_BLACK, VERMILION, VERMILION_DEEP, VERMILION_LIT,
                                 VERMILION_SHADE, GLOW_WARM, GLOW_CORE, _lacquer, _stone)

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
    the frames), water pouring off its paddles as they come over; beside it a little pump hut of white plaster in a frame
    of dark timber under a deep thatch, bales of rice stacked at its door. Redrawn in the sprite quality pass (2026-12-11):
    the hut lit on its left and deep on its right, the thatch in lit and shaded courses, the wood lit along its edges."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 56, 20, 54)

    # the hut on the right, its door to us
    def hut(L):
        tp, lf, rf = box(L, m, -0.7, -1.4, 0.4, -0.1, 0, 26, PLASTER, right=(200, 194, 206), line=False)
        for xx in (-0.7, -0.15, 0.4):
            L.line([m.at(xx, -0.1, 0), m.at(xx, -0.1, 26)], fill=WOOD_DARK, width=2.0)
        for yy in (-1.4, -0.75, -0.1):
            L.line([m.at(0.4, yy, 0), m.at(0.4, yy, 26)], fill=shade(WOOD_DARK, 0.6), width=2.0)
        for zz in (2, 13):
            L.line([m.at(-0.7, -0.1, zz), m.at(0.4, -0.1, zz), m.at(0.4, -1.4, zz)], fill=WOOD_DARK, width=1.6)
        door = Poly([m.at(-0.1, -0.1, 0), m.at(0.25, -0.1, 0), m.at(0.25, -0.1, 18), m.at(-0.1, -0.1, 18)])
        door.draw(L, fill=(84, 58, 44))
        L.line([m.at(0.075, -0.1, 1), m.at(0.075, -0.1, 17)], fill=(120, 86, 60), width=0.8)
        band(L, mask_of(L, [rf]), (0.9, 0.4), 6.0, (176, 168, 190, 255))
    done(d, hut, rim=0, deep=0, lw=1.3, line=ink(WOOD_DARK))
    z, ridge = 24, 46
    near = Poly([m.at(-0.85, -0.75, ridge), m.at(0.55, -0.75, ridge), m.at(0.55, 0.05, z), m.at(-0.85, 0.05, z)])
    gable = Poly([m.at(0.55, -1.55, z), m.at(0.55, -0.75, ridge), m.at(0.55, 0.05, z)])

    def thatch(L):
        gable.draw(L, fill=shade(THATCH, 0.9))
        near.draw(L, fill=THATCH)
        for k in range(1, 4):
            t = k / 4.0
            a = (m.at(-0.85, -0.75 + 0.8 * t, ridge - (ridge - z) * t))
            b = (m.at(0.55, -0.75 + 0.8 * t, ridge - (ridge - z) * t))
            L.line([(a[0], a[1] + 1.2), (b[0], b[1] + 1.2)], fill=shade(THATCH, 0.7), width=2.2)
            L.line([a, b], fill=lit(THATCH, 0.5), width=1.0)
        for k in range(1, 8):
            L.line([m.at(-0.85 + k * 0.18, -0.75, ridge), m.at(-0.87 + k * 0.18, 0.05, z)], fill=shade(THATCH, 0.45), width=0.6)
        L.line([m.at(-0.85, 0.05, z), m.at(0.55, 0.05, z)], fill=lit(THATCH, 0.7), width=1.4)
        M = L.sub()
        gable.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (6.0, 0.0), None, shade_rgb=(196, 180, 200), core_rgb=None, reflect_rgb=None, lit_rgb=None)
    done(d, thatch, rim=0, deep=0, lw=1.4, line=ink(THATCH))
    stroke(d, [m.at(-0.88, -0.75, ridge + 1), m.at(0.58, -0.75, ridge + 1)], 3.0, ink(THATCH))
    stroke(d, [m.at(-0.88, -0.75, ridge + 1.3), m.at(0.58, -0.75, ridge + 1.3)], 1.8, shade(THATCH, 0.6))
    # bales of rice stacked at its door
    for (u, v, zz) in ((0.18, 0.12, 0), (-0.1, 0.18, 0), (0.04, 0.15, 7)):
        bx, by = m.at(u, v, zz + 4)
        bale = Ell(bx, by, 6.0, 4.2)
        cel(d, bale, (226, 198, 128), sh=(2.4, 1.4), tone=(180, 150, 90), lw=1.0, line_color=(120, 90, 50), hi=(1.0, 0.8), hi_tone=(246, 226, 166))
        for k in (-3, 3):
            d.line([(bx + k, by - 4), (bx + k, by + 4)], fill=(120, 90, 50), width=0.9)
    # the channel before it, and the wheel in it, on the left
    ch = Poly([m.at(-2.45, -0.75), m.at(-0.9, -0.75), m.at(-0.9, 0.4), m.at(-2.45, 0.4)])
    cel(d, ch, WATER, sh=(0.0, -3.0), tone=shade(WATER, 0.5), lw=1.1, line_color=shade(WATER, 1.2))
    d.line([m.at(-2.4, 0.38), m.at(-0.95, 0.38)], fill=(172, 160, 150), width=2.2)
    wx, wy = m.at(-1.7, -0.15, 4 + WHEEL_R)
    stroke(d, [(wx + 30, wy + 2), (wx, wy)], 4.0, WOOD_DARK)        # the axle into the hut
    stroke(d, [(wx + 30, wy + 1), (wx, wy - 1)], 1.4, WOOD)
    turn = m.phase * 2 * math.pi / 8
    for k in range(8):
        a = turn + k * math.pi / 4
        p = (wx + math.cos(a) * WHEEL_R * 0.8, wy + math.sin(a) * WHEEL_R)
        stroke(d, [(wx, wy), p], 3.0, WOOD_DARK)
        stroke(d, [(wx, wy), p], 1.4, lit(WOOD, 0.2))
    for (r, w_) in ((WHEEL_R, 4.0), (WHEEL_R - 7, 3.0)):
        Ell(wx, wy, r * 0.8, r).draw(d, fill=None, outline=ink(WOOD), width=w_)
        Ell(wx, wy, r * 0.8, r).draw(d, fill=None, outline=WOOD, width=w_ - 1.6)
        d.line(arc_pts(wx, wy, r * 0.8 - 0.4, r - 0.4, 150, 260, 10), fill=lit(WOOD, 0.6), width=1.0)
    for k in range(8):
        a = turn + k * math.pi / 4
        px, py = wx + math.cos(a) * (WHEEL_R - 8) * 0.8, wy + math.sin(a) * (WHEEL_R - 8)
        qx, qy = wx + math.cos(a) * (WHEEL_R + 5) * 0.8, wy + math.sin(a) * (WHEEL_R + 5)
        ta, tb = -math.sin(a) * 4.2 * 0.8, math.cos(a) * 4.2
        lit_side = math.cos(a) < 0.2
        cel(d, Poly([(px - ta, py - tb), (qx - ta, qy - tb), (qx + ta, qy + tb), (px + ta, py + tb)]), lit(WOOD, 0.4) if lit_side else shade(WOOD, 0.3),
            sh=None, lw=1.1)
        if math.sin(a) < -0.3 and math.cos(a) < 0.3:
            # water pouring off the paddles as they come over
            stroke(d, [(qx - 0.5, qy + 3), (qx - 2, qy + 8), (qx - 2.5, qy + 14)], 2.2, (150, 210, 236))
            d.line([(qx - 1, qy + 4), (qx - 2, qy + 12)], fill=WATER_PALE, width=0.9)
    _sphere_wood(d, wx, wy)
    # the water broken white where the paddles dip
    bx, by = m.at(-1.7, -0.15)
    for u in (-14, 0, 12):
        Ell(bx + u, by + 1, 5, 1.6).draw(d, fill=WATER_PALE)
        Ell(bx + u + 2 * math.sin(m.phase * 6.28 + u), by - 0.5, 2.0, 0.8).draw(d, fill=(255, 255, 255))


def _sphere_wood(d, x, y):
    """The wheel's hub: a boss of dark timber with an iron cap."""
    cel(d, Ell(x, y, 4, 5), WOOD_DARK, sh=(1.6, 1.0), tone=shade(WOOD_DARK, 0.6), lw=1.1)
    Ell(x - 0.6, y - 0.8, 1.6, 2.0).draw(d, fill=(110, 110, 120))


# -- The fox shrine -----------------------------------------------------------------------------------------

def _fox(d, x, y, face, holds="key"):
    """A stone fox sitting on a little plinth at (x, y), turned three-quarters toward `face` (+1 right, -1 left): its
    brush curled up behind it, its ears up, a red bib at its throat, and in its mouth what an Inari fox holds (`holds`:
    a gilt key or a jewel); lit whole, the stone a third in shade (the sprite quality pass, 2026-12-11)."""
    _stone(d, RRect(x - 9, y - 7, x + 9, y + 1, 1.5), 18, lw=1.1)
    y -= 7

    def F(pts):
        return Poly([(x + face * u * 1.2, y + v * 1.2) for (u, v) in pts])
    tail = F([(-4, -2), (-11, -10), (-12, -24), (-7, -30), (-5, -22), (-7, -12), (-1, -4)])
    body = F([(-6, 0), (-7, -12), (-3, -22), (3, -24), (6, -18), (5, -8), (7, 0)])
    leg = F([(3, 0), (4, -10), (7, -10), (7, 0)])
    head = F([(-2, -24), (-2, -31), (0, -38), (3, -32), (6, -33), (8, -38), (9, -30), (15, -26), (13, -23), (4, -21)])

    def lay(L):
        for p in (tail, body, leg, head):
            p.draw(L, fill=FOX)
        L.line(F([(4, -10), (5, -1)]).pts, fill=shade(FOX, 0.5), width=0.8)
        M = L.sub()
        for p in (tail, body, leg, head):
            p.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (6.0 * (1 if face > 0 else 0.6), 2.0), (2.4, 1.6), shade_rgb=(210, 204, 226), core_rgb=(214, 208, 230), reflect_rgb=(50, 60, 40),
                   lit_rgb=(40, 36, 30))
        # the tail's white tip, the inside of its ears
        F([(-12, -24), (-7, -30), (-5, -24), (-9, -21)]).draw(L, fill=(252, 250, 244))
        for (u0, u1) in ((0, 2.4), (7.6, 8.4)):
            F([(u0, -36), (u1 + 0.6, -32), (u0 + 0.8, -32)]).draw(L, fill=(230, 150, 150))
    done(d, lay, rim=0, deep=0, lw=1.2, line=ink(shade(FOX, 0.8)))
    d.line([(x + face * 4.8, y - 33.6), (x + face * 7.8, y - 34.2)], fill=TORII_BLACK, width=1.3)
    Ell(x + face * 17.4, y - 30.6, 1.3, 1.2).draw(d, fill=TORII_BLACK)
    cel(d, F([(-4, -22), (8, -22), (7, -15), (2, -11), (-3, -15)]), BIB, sh=(0.0, 1.6), tone=shade(BIB, 0.7), lw=1.0, hi=(0.0, 0.6),
        hi_tone=lit(BIB, 0.5))
    mx, my = x + face * 15.5, y - 28.5
    if holds == "key":
        stroke(d, [(mx - face * 4, my), (mx + face * 4, my)], 1.6, (130, 90, 30))
        stroke(d, [(mx - face * 4, my - 0.3), (mx + face * 4, my - 0.3)], 0.8, GOLD)
        cel(d, Ell(mx + face * 5, my, 2.0, 2.0), GOLD, sh=None, lw=0.8, line_color=(130, 90, 30))
    else:
        cel(d, Ell(mx + face * 1.0, my + 1.0, 2.6, 2.6), (120, 210, 230), sh=(0.8, 0.8), tone=(60, 140, 180), lw=0.8, line_color=(30, 80, 110))
        Ell(mx + face * 0.4, my + 0.2, 0.8, 0.8).draw(d, fill=(255, 255, 255))


@curio("shogunate_fox", size=(120, 100), anchor=(64, 86), cells=rect(3, 1), lands=("shrines",), many=5,
       glow=dict(period=900, lo=0.4, hi=1.0, blend="over"))
def shogunate_fox(d, g, m):
    """A tiny shrine of timber lacquered vermilion under a roof of blue-grey tile, on a stone step, a stone fox in a red
    bib sitting either side of it facing in, a key in one's mouth and a jewel in the other's, candles lit on the step
    before its gilt doors and a dish of the foxes' fried tofu offered there. Redrawn in the sprite quality pass
    (2026-12-11)."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 3, 50, 14, 58)
    _fox(d, *m.at(-2.0, 0.0), 1, holds="key")

    # the step and the shrine on it
    def shrine(L):
        box(L, m, -1.42, -0.42, -0.58, 0.42, 0, 7, STONE, top=STONE_LIT, right=STONE_SHADE, line=False)
        L.line([m.at(-1.42, 0.42, 7), m.at(-0.58, 0.42, 7), m.at(-0.58, -0.42, 7)], fill=(246, 244, 238), width=1.2)
    done(d, shrine, rim=0, deep=0, lw=1.2, line=ink(STONE_SHADE))

    def body(L):
        tp, lf, rf = box(L, m, -1.3, -0.3, -0.7, 0.18, 7, 30, VERMILION, top=VERMILION_LIT, right=mix(VERMILION_SHADE, VERMILION_DEEP, 0.3), line=False)
        doors = Poly([m.at(-1.2, 0.18, 9), m.at(-0.8, 0.18, 9), m.at(-0.8, 0.18, 26), m.at(-1.2, 0.18, 26)])
        doors.draw(L, fill=(110, 70, 50))
        L.line([m.at(-1.0, 0.18, 9), m.at(-1.0, 0.18, 26)], fill=GOLD, width=1.2)
        for zz in (13, 22):
            L.line([m.at(-1.2, 0.18, zz), m.at(-0.8, 0.18, zz)], fill=GOLD, width=0.9)
        Ell(*m.at(-1.0, 0.18, 17.5), 1.6, 1.6).draw(L, fill=GOLD)
        band(L, mask_of(L, [lf]), (-0.9, 0.0), 1.6, VERMILION_LIT + (255,))
    done(d, body, rim=0, deep=0, lw=1.2, line=VERMILION_DEEP)
    z, ridge = 29, 42
    far = Poly([m.at(-1.45, -0.45, z), m.at(-0.55, -0.45, z), m.at(-0.55, -0.06, ridge), m.at(-1.45, -0.06, ridge)])
    near = Poly([m.at(-1.45, -0.06, ridge), m.at(-0.55, -0.06, ridge), m.at(-0.5, 0.38, z - 2), m.at(-1.5, 0.38, z - 2)])
    gable = Poly([m.at(-0.55, -0.45, z), m.at(-0.55, -0.06, ridge), m.at(-0.5, 0.38, z - 2)])

    def roof(L):
        far.draw(L, fill=ROOF_LIT)
        gable.draw(L, fill=VERMILION_SHADE)
        near.draw(L, fill=ROOF_LIT)
        clipped(L, near, lambda l: [l.line([m.at(-1.45 + k * 0.15, -0.06, ridge), m.at(-1.5 + k * 0.165, 0.38, z - 2)], fill=TILE, width=0.8)
                                    for k in range(1, 7)])
        L.line([m.at(-1.5, 0.38, z - 2.6), m.at(-0.5, 0.38, z - 2.6)], fill=ROOF_BEVEL, width=1.4)
        M = L.sub()
        near.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (7.0, 0.0), None, shade_rgb=(150, 150, 190), core_rgb=None, reflect_rgb=None, lit_rgb=None)
    done(d, roof, rim=0, deep=0, lw=1.3, line=ink(TILE_SHADE))
    stroke(d, [m.at(-1.5, -0.06, ridge + 1), m.at(-0.5, -0.06, ridge + 1)], 2.8, ink(TILE))
    stroke(d, [m.at(-1.5, -0.06, ridge + 1.3), m.at(-0.5, -0.06, ridge + 1.3)], 1.4, TILE_LIT)
    for (u, v, h) in ((-1.28, 0.33, 5), (-0.72, 0.33, 5)):
        _candle(d, g, *m.at(u, v, 7), h)
    # the dish of fried tofu, golden, on the step before the doors
    tx, ty = m.at(-1.0, 0.36, 7)
    cel(d, Ell(tx, ty + 0.5, 5.6, 2.2), (250, 248, 240), sh=(0.0, 0.8), tone=(206, 204, 216), lw=0.8)
    for u in (-2.2, 1.6):
        cel(d, Poly([(tx + u - 2.2, ty), (tx + u + 2.0, ty - 0.4), (tx + u + 1.4, ty - 2.8), (tx + u - 1.6, ty - 2.6)]), (226, 160, 70),
            sh=(0.0, 0.8), tone=(180, 110, 40), lw=0.7)
    _fox(d, *m.at(0.0, 0.0), -1, holds="jewel")


# -- The deer scarer ----------------------------------------------------------------------------------------

TIPS = (22.0, 16.0, 10.0, 4.0, -30.0, 28.0)      # the pipe's mouth's rise in degrees, frame by frame: filling, pouring, knocked back


@curio("shogunate_scarer", size=(110, 96), anchor=(64, 78), cells=rect(2, 1), lands=("bamboo",), many=5,
       frames=6, fps=3,
       emit=[dict(x=-34, y=-52, sx=2, sy=2, kind="falls", rate=2.5, rgb=(0.74, 0.90, 0.96))])
def shogunate_scarer(d, g, m):
    """A shishi-odoshi: a length of bamboo on a pivot between two posts, filling from a spout until it tips to pour
    into a stone basin, and swinging back to knock its end on a stone (six frames); a frog sitting on the basin's rim
    jumps at the knock. Redrawn in the sprite quality pass (2026-12-11): the bamboo lit down its top with its nodes, the
    stone lit whole, the frog its story."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 3, cy + 3, 42, 13, 58)
    # the stone basin under its mouth, water in it
    bx, by = m.at(-1.1, 0.05)
    _stone(d, Poly(arc_pts(bx, by - 6, 15, 6, 0, 180, 12) + [(bx - 15, by - 10), (bx + 15, by - 10)]), 30, lw=1.2)
    cel(d, Ell(bx, by - 10, 15, 6), STONE_LIT, sh=None, lw=1.1)
    cel(d, Ell(bx, by - 10, 11, 4), WATER, sh=(0.0, -1.6), tone=shade(WATER, 0.5), lw=0.9, line_color=shade(WATER, 1.0))
    ring = 2.0 + 3.0 * (m.frame % 3) / 2.0
    d.line(arc_pts(bx - 2, by - 10, ring * 1.4, ring * 0.5, 0, 360, 14), fill=WATER_PALE, width=0.7)
    # the spout on its post, feeding the pipe's mouth
    sx, sy = m.at(-1.45, -0.3)
    stroke(d, [(sx, sy), (sx, sy - 42)], 3.8, ink(BAMBOO))
    stroke(d, [(sx, sy), (sx, sy - 42)], 2.6, BAMBOO)
    d.line([(sx - 0.6, sy), (sx - 0.6, sy - 42)], fill=lit(BAMBOO, 0.6), width=0.8)
    for zz in (14, 28):
        d.line([(sx - 1.8, sy - zz), (sx + 1.8, sy - zz)], fill=ink(BAMBOO), width=1.0)
    stroke(d, [(sx + 3, sy - 40), (sx - 11, sy - 36)], 3.2, ink(BAMBOO_DRY))
    stroke(d, [(sx + 3, sy - 40.3), (sx - 11, sy - 36.3)], 2.0, BAMBOO_DRY)
    cel(d, Ell(sx - 11, sy - 36, 1.6, 1.8), (120, 110, 70), sh=None, lw=0.6)
    # the stone it knocks on, and the posts of its pivot
    kx, ky = m.at(0.35, 0.05)
    _stone(d, Ell(kx, ky - 3, 8, 4), 16, lw=1.1)
    px, py = m.at(-0.35, 0.0)
    hy = py - 20
    stroke(d, [(px + 3, py - 2), (px + 3, hy - 3)], 2.8, ink(WOOD_DARK))
    stroke(d, [(px + 3, py - 2), (px + 3, hy - 3)], 1.6, WOOD_DARK)
    # the pipe, pivoted at (px, hy): its mouth (cut slant) to the left, its closed end over the stone
    a = math.radians(TIPS[m.frame])
    ux, uy = -math.cos(a), -math.sin(a)
    mouth = (px + ux * 30, hy + uy * 30)
    end = (px - ux * 20, hy - uy * 20)
    nx, ny = -uy, ux
    pipe = Limb([end, mouth], 4.2, cap=False)
    cel(d, pipe, BAMBOO, sh=(0.0, 3.0), tone=shade(BAMBOO, 0.8), lw=1.3, hi=(0.0, 1.2), hi_tone=lit(BAMBOO, 0.6))
    d.line([(end[0] - nx * 2.4, end[1] - ny * 2.4), (mouth[0] - nx * 2.4, mouth[1] - ny * 2.4)], fill=(236, 248, 200), width=0.7)
    for t in (0.15, 0.55):
        q = (px - ux * 20 + (ux * 50) * t, hy - uy * 20 + (uy * 50) * t)
        d.line([(q[0] - uy * 4.2, q[1] + ux * 4.2), (q[0] + uy * 4.2, q[1] - ux * 4.2)], fill=ink(BAMBOO), width=1.3)
        d.line([(q[0] - uy * 4.0 + 0.8, q[1] + ux * 4.0), (q[0] + uy * 4.0 + 0.8, q[1] - ux * 4.0)], fill=lit(BAMBOO, 0.4), width=0.7)
    cel(d, Ell(mouth[0], mouth[1], 2.6, 4.2), (90, 110, 60), sh=None, lw=0.8)
    if TIPS[m.frame] < 0:
        stroke(d, [mouth, (mouth[0] - 1, mouth[1] + 8), (mouth[0] - 1.5, by - 12)], 2.2, (150, 210, 236))
        d.line([mouth, (mouth[0] - 1, mouth[1] + 8), (mouth[0] - 1.5, by - 12)], fill=WATER_PALE, width=1.0)
    else:
        d.line([(sx - 11.5, sy - 35), (sx - 11.5, mouth[1] - 2)], fill=WATER_PALE, width=1.4)
    stroke(d, [(px - 3, py + 1), (px - 3, hy - 3)], 2.8, ink(WOOD))
    stroke(d, [(px - 3, py + 1), (px - 3, hy - 3)], 1.6, WOOD)
    cel(d, Ell(px, hy, 1.8, 1.8), WOOD_DARK, sh=None, lw=0.6)
    if m.frame == 5:
        for (u, v) in ((6, -6), (10, -2), (9, -9)):
            d.line([(kx + u, ky + v), (kx + u * 1.3, ky + v * 1.3)], fill=(255, 255, 255), width=0.9)
    # the frog on the basin's rim, jumping at the knock
    jump = 4.0 if m.frame == 5 else 0.0
    _frog(d, bx + 9, by - 10 - jump, jump > 0)


def _frog(d, x, y, startled=False):
    """A little green frog sitting at (x, y), big glossy eyes; `startled`, its legs flung out in a hop."""
    col = (110, 186, 80)
    if startled:
        for sd in (-1, 1):
            stroke(d, [(x + sd * 2, y - 1), (x + sd * 5.5, y + 2.4)], 1.4, shade(col, 0.6))
    cel(d, Ell(x, y - 2.6, 4.2, 3.0), col, sh=(1.4, 1.0), tone=shade(col, 0.6), lw=0.9, hi=(0.6, 0.6), hi_tone=lit(col, 0.6))
    Ell(x, y - 1.6, 2.4, 1.2).draw(d, fill=(230, 240, 190))
    for sd in (-1, 1):
        ex, ey = x + sd * 2.0, y - 5.2
        cel(d, Ell(ex, ey, 1.7, 1.7), col, sh=None, lw=0.8)
        Ell(ex, ey, 1.1, 1.2 if not startled else 1.5).draw(d, fill=(255, 255, 250))
        Ell(ex + 0.2, ey + 0.1, 0.6, 0.7).draw(d, fill=(30, 30, 30))


# -- The bath -----------------------------------------------------------------------------------------------

@curio("shogunate_bath", size=(124, 108), anchor=(66, 92), cells=rect(2, 2), lands=("springs",), many=5, sway=2.0,
       emit=[dict(x=-6, y=-36, sx=14, sy=5, kind="mist", rate=3.0, rgb=(0.94, 0.95, 0.96))])
def shogunate_bath(d, g, m):
    """A great round tub of pale cedar hooped in bamboo, full and steaming, before a screen of bamboo; a little yellow
    duck afloat in it, a towel hung on a rail beside it, a bucket and a little stool. Redrawn in the sprite quality pass
    (2026-12-11): the tub's staves lit down its left and deep down its right, the screen's canes each lit, the duck its
    story."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 44, 16, 56)
    # the screen of bamboo behind, along the far side
    for i in range(14):
        u = -1.45 + i * 0.105
        p0, p1 = m.at(u, -1.42), m.at(u, -1.42, 52 + 4 * ((i * 7) % 3))
        col = BAMBOO_DRY if i % 2 else lit(BAMBOO_DRY, 0.3)
        stroke(d, [p0, p1], 4.2, ink(BAMBOO_DRY))
        stroke(d, [p0, p1], 2.8, shade(col, 0.4))
        stroke(d, [(p0[0] - 0.4, p0[1]), (p1[0] - 0.4, p1[1])], 1.6, col)
        for zz in (20, 36):
            q = m.at(u, -1.42, zz + (i % 3) * 2)
            d.line([(q[0] - 1.4, q[1]), (q[0] + 1.4, q[1])], fill=ink(BAMBOO_DRY), width=0.8)
    for zz in (14, 40):
        stroke(d, [m.at(-1.5, -1.42, zz), m.at(0.0, -1.42, zz)], 2.0, ink(WOOD_DARK))
        stroke(d, [m.at(-1.5, -1.42, zz + 0.3), m.at(-0.05, -1.42, zz + 0.3)], 1.0, WOOD)
    # the tub
    tx, ty = -0.6, -0.6
    fx, fy = m.at(tx, ty)
    wx, wy = m.at(tx, ty, 24)
    body = Poly(arc_pts(fx, fy, 20.4, 10.2, 0, 180, 18) + arc_pts(wx, wy, 20.4, 10.2, 180, 360, 18))

    def tub(L):
        body.draw(L, fill=CEDAR)
        for k in range(-4, 5):
            L.line([(fx + k * 4.6, fy + 10 * math.sqrt(max(0.0, 1 - (k * 4.6 / 20.4) ** 2))), (fx + k * 4.6, wy + 2)], fill=shade(CEDAR, 0.45), width=0.8)
            L.line([(fx + k * 4.6 - 1.0, fy + 9), (fx + k * 4.6 - 1.0, wy + 4)], fill=lit(CEDAR, 0.25), width=0.5)
        for zz in (5, 18):
            L.line(arc_pts(wx, wy + 24 - zz, 20.4, 10.2, 0, 180, 14), fill=ink(BAMBOO), width=3.2)
            L.line(arc_pts(wx, wy + 24 - zz - 0.4, 20.4, 10.2, 0, 180, 14), fill=BAMBOO, width=2.0)
            L.line(arc_pts(wx, wy + 24 - zz - 0.9, 20.4, 10.2, 110, 170, 6), fill=lit(BAMBOO, 0.6), width=0.7)
        M = L.sub()
        body.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (26.0, 0.0), (7.0, 0.0), shade_rgb=(214, 196, 206), core_rgb=(210, 196, 214), reflect_rgb=(60, 50, 40), lit_rgb=(60, 50, 30))
        Ell(wx, wy, 20.4, 10.2).draw(L, fill=lit(CEDAR, 0.4))
        Ell(wx, wy, 17.5, 8.6).draw(L, fill=WATER)
        Poly(arc_pts(wx, wy, 17.5, 8.6, 180, 360, 14) + arc_pts(wx, wy - 1.8, 17.5, 7.0, 360, 180, 14)).draw(L, fill=shade(WATER, 0.4))
        for (u, v, r_) in ((-7, 2, 4.0), (5, -2, 3.0)):
            L.line(arc_pts(wx + u, wy + v, r_, r_ * 0.4, 0, 360, 10), fill=WATER_PALE, width=0.7)
    done(d, tub, rim=0, deep=0, lw=1.4, line=ink(CEDAR))
    # the little duck afloat in it
    dx_, dy_ = wx + 6, wy + 1
    cel(d, Ell(dx_, dy_, 4.6, 2.8), (255, 214, 60), sh=(1.4, 1.0), tone=(226, 160, 40), lw=0.9, line_color=(140, 90, 20))
    cel(d, Ell(dx_ - 2.4, dy_ - 3.6, 2.6, 2.4), (255, 220, 70), sh=(0.8, 0.6), tone=(226, 160, 40), lw=0.9, line_color=(140, 90, 20))
    Poly([(dx_ - 4.6, dy_ - 3.6), (dx_ - 7.4, dy_ - 3.2), (dx_ - 4.6, dy_ - 2.6)]).draw(d, fill=(250, 120, 40))
    Ell(dx_ - 2.8, dy_ - 4.2, 0.6, 0.6).draw(d, fill=(30, 20, 20))
    # the towel rail on the right, a towel over it
    r0, r1 = m.at(0.1, -1.2), m.at(0.1, -0.2)
    for (x_, y_) in (r0, r1):
        stroke(d, [(x_, y_), (x_, y_ - 34)], 2.4, ink(WOOD_DARK))
        stroke(d, [(x_, y_), (x_, y_ - 34)], 1.2, WOOD_DARK)
    stroke(d, [(r0[0], r0[1] - 32), (r1[0], r1[1] - 32)], 2.2, WOOD)
    t0 = (r0[0] + (r1[0] - r0[0]) * 0.25, r0[1] + (r1[1] - r0[1]) * 0.25 - 32)
    t1 = (r0[0] + (r1[0] - r0[0]) * 0.75, r0[1] + (r1[1] - r0[1]) * 0.75 - 32)
    towel = Poly([t0, t1, (t1[0], t1[1] + 18), (t0[0] + 1, t0[1] + 20)])
    cel(d, towel, TOWEL, sh=(3.0, 0.0), tone=(196, 206, 224), lw=1.2, hi=(0.8, 0.0), hi_tone=(255, 255, 255))
    clipped(d, towel, lambda L: (L.line([(t0[0], t0[1] + 15), (t1[0], t1[1] + 13)], fill=TOWEL_BLUE, width=2.2),
                                 L.line([(t0[0], t0[1] + 11.5), (t1[0], t1[1] + 9.5)], fill=TOWEL_BLUE, width=0.9)))
    # a bucket and a stool before it
    drum(d, m, 0.05, 0.1, 0.18, 0, 9, CEDAR, lw=1.1)
    bx, by = m.at(0.05, 0.1, 9)
    d.line(arc_pts(bx, by, 4.8, 6, 180, 360, 8), fill=WOOD_DARK, width=1.0)
    Ell(bx, by, 4.0, 2.0).draw(d, fill=WATER)
    box(d, m, -1.0, 0.12, -0.6, 0.42, 0, 8, WOOD, lw=1.1)


# -- The umbrella maker's rack ------------------------------------------------------------------------------

def _umbrella(d, x, y, r, tilt, col, ribs=10, ring=None, bare=False):
    """An open paper umbrella, its canopy's rim centred on (x, y), `r` round, its tip tilted `tilt` degrees from up and
    its handle down through the rim's middle: its paper in panels between the ribs, each lit or in shade by how it turns
    to the sun, a ring of another colour round it (`ring`: the snake's-eye of a janome umbrella); `bare`, the maker's
    frame of ribs with no paper on it yet."""
    t = math.radians(tilt)
    tipx, tipy = x + math.sin(t) * r * 0.45, y - math.cos(t) * r * 0.45
    rim = [(x + r * math.cos(a) * math.cos(t) * 1.0 - 0.0, y + r * 0.42 * math.sin(a) + r * math.cos(a) * math.sin(t) * 0.3)
           for a in (math.radians(k * 360.0 / 40) for k in range(41))]
    stroke(d, [(x, y), (x - math.sin(t) * r * 0.9, y + math.cos(t) * r * 0.9)], 1.8, WOOD_DARK)
    if bare:
        for k in range(0, 40, 3):
            d.line([(tipx, tipy), rim[k]], fill=BAMBOO_DRY, width=0.8)
        d.line(rim[20:], fill=shade(BAMBOO_DRY, 0.6), width=0.6)
        d.line(rim[:21], fill=BAMBOO_DRY, width=0.8)
        cel(d, Ell(tipx, tipy, 1.8, 1.8), WOOD_DARK, sh=None, lw=0.6)
        return
    back = Poly([rim[i] for i in range(20, 41)] + [(tipx, tipy)])
    cel(d, back, shade(col, 0.9), sh=None, lw=1.0)
    front = Poly([rim[i] for i in range(0, 21)] + [(tipx, tipy)])

    def paper(L):
        front.draw(L, fill=col)
        step = 20.0 / ribs
        for k in range(ribs):
            i0, i1 = int(round(k * step)), int(round((k + 1) * step))
            a = rim[i0]
            # panels on the far right in shade, on the left lit, every other one a step off its neighbour
            side = (a[0] - x) / max(1.0, r)
            tone = lit(col, 0.35) if side < -0.3 else (shade(col, 0.55) if side > 0.35 else col)
            if k % 2:
                tone = mix(tone, shade(col, 0.4), 0.35)
            Poly([(tipx, tipy)] + rim[i0:i1 + 1]).draw(L, fill=tone)
        if ring is not None:
            outer = [(tipx + (px - tipx) * 0.82, tipy + (py - tipy) * 0.82) for (px, py) in rim[:21]]
            inner = [(tipx + (px - tipx) * 0.6, tipy + (py - tipy) * 0.6) for (px, py) in rim[:21]]
            Poly(outer + inner[::-1]).draw(L, fill=ring)
        for k in range(ribs):
            p = rim[int(k * 20 / (ribs - 1))]
            L.line([(tipx, tipy), p], fill=ink(col), width=0.6)
    done(d, paper, rim=0, deep=0, lw=1.2, line=ink(col))
    d.line(rim[:21], fill=ink(col), width=1.2)
    cel(d, Ell(tipx, tipy, 1.8, 1.8), WOOD_DARK, sh=None, lw=0.6)


@curio("shogunate_umbrellas", size=(128, 104), anchor=(72, 90), cells=rect(3, 1), lands=("groves",), many=5, sway=3.0)
def shogunate_umbrellas(d, g, m):
    """A maker's drying rack of bamboo: paper umbrellas, red and cream, open and propped along it on their handles at
    their own tilts, two more open on the grass before it, the snake's-eye ring round the red ones; the maker's bare frame
    of ribs lying with them, a pot of oil and its brush. They sway as the wind turns them. Redrawn in the sprite quality
    pass (2026-12-11): each panel lit or shaded."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 3, 56, 14, 52)
    # the rack: two trestles and a pole along x
    for xx in (-2.2, 0.2):
        for s_ in (-0.25, 0.25):
            stroke(d, [m.at(xx, s_), m.at(xx, 0, 28)], 3.0, ink(BAMBOO_DRY))
            stroke(d, [m.at(xx, s_), m.at(xx, 0, 28)], 1.8, BAMBOO_DRY)
    stroke(d, [m.at(-2.35, 0, 27), m.at(0.35, 0, 27)], 3.0, ink(BAMBOO_DRY))
    stroke(d, [m.at(-2.35, 0, 27), m.at(0.35, 0, 27)], 1.8, BAMBOO_DRY)
    d.line([m.at(-2.3, 0, 27.6), m.at(0.3, 0, 27.6)], fill=lit(BAMBOO_DRY, 0.6), width=0.6)
    for (u, tilt, col) in ((-2.0, -20, PAPER_CREAM), (-1.45, 10, PAPER_RED), (-0.85, -8, PAPER_CREAM), (-0.25, 18, PAPER_RED)):
        x, y = m.at(u, -0.15, 44)
        _umbrella(d, x, y, 18, tilt, col, ring=(250, 246, 236) if col == PAPER_RED else (222, 66, 60))
    # the bare frame, the pot of oil and its brush
    fx, fy = m.at(-1.1, 0.28, 3)
    _umbrella(d, fx, fy, 11, 70, PAPER_CREAM, bare=True)
    px, py = m.at(-0.15, 0.3)
    cel(d, Poly(arc_pts(px, py - 3, 4.0, 2.4, 0, 180, 8) + [(px - 3.6, py - 7), (px + 3.6, py - 7)]), (120, 80, 60), sh=(1.4, 0.0), lw=0.9)
    Ell(px, py - 7, 3.6, 1.4).draw(d, fill=(170, 120, 40))
    stroke(d, [(px + 1, py - 7), (px + 4, py - 14)], 1.2, (190, 150, 100))
    for (u, v, tilt, col) in ((-1.7, 0.3, -60, PAPER_RED), (-0.5, 0.32, 55, PAPER_CREAM)):
        x, y = m.at(u, v, 10)
        _umbrella(d, x, y, 13, tilt, col, ribs=8, ring=(250, 246, 236) if col == PAPER_RED else (222, 66, 60))


# -- The carp streamers -------------------------------------------------------------------------------------

def _carp(d, x, y, ln, w, col, phase, seed):
    """A carp of cloth flying from the pole at (x, y) out to the right, `ln` long and `w` round at its mouth, its body
    rippling along its length with `phase`: scales in scallops down it, lit along its back and in shade along its belly,
    a pale belly, a fin, a big eye ringed in gold at its open mouth."""
    n = 10
    pts = []
    for i in range(n + 1):
        t = i / n
        wave = math.sin(2 * math.pi * (t * 1.1 - phase) + seed) * (1.0 + 4.0 * t)
        pts.append((x + 4 + ln * t, y + 2 * t + wave))
    widths = [w * (1 - 0.6 * (i / n) ** 1.4) for i in range(n + 1)]
    body = Limb(pts, widths, cap=False, cap0=True)
    tx, ty = pts[-1]
    tw = widths[-1]
    tail = Poly([(tx - 1, ty - tw), (tx + 9, ty - tw - 5 + pts[-2][1] - ty), (tx + 5, ty), (tx + 9, ty + tw + 4), (tx - 1, ty + tw)])
    belly = lit(col, 0.9) if col[0] + col[1] + col[2] < 300 else lit(col, 0.7)

    def lay(L):
        tail.draw(L, fill=shade(col, 0.3))
        L.line([(tx + 1, ty - tw * 0.5), (tx + 7, ty - tw - 2)], fill=lit(col, 0.4), width=0.7)
        L.line([(tx + 1, ty + tw * 0.5), (tx + 7, ty + tw + 2)], fill=lit(col, 0.4), width=0.7)
        body.draw(L, fill=col)
        # its belly, pale, along its underside
        Poly([(px, py + widths[i] * 0.35) for i, (px, py) in enumerate(pts)] + [(px, py + widths[i]) for i, (px, py) in list(enumerate(pts))[::-1]]).draw(
            L, fill=belly)
        # scales in scallops
        for i in range(2, n - 1):
            px, py = pts[i]
            for j in (-1, 0, 1):
                L.line(arc_pts(px - 1.2, py + j * widths[i] * 0.45, 2.6, widths[i] * 0.3, 270, 450, 6), fill=lit(col, 0.55), width=0.7)
        # a fin under it
        fx, fy = pts[4]
        Poly([(fx - 3, fy + widths[4] * 0.8), (fx + 4, fy + widths[4] + 4 + 1.5 * math.sin(2 * math.pi * phase)), (fx + 6, fy + widths[4] * 0.8)]).draw(
            L, fill=shade(col, 0.3))
        M = L.sub()
        body.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (0.0, w * 0.9), (0.0, w * 0.32), shade_rgb=(200, 190, 220), core_rgb=None, reflect_rgb=None, lit_rgb=(70, 64, 50))
    done(d, lay, rim=0, deep=0, lw=1.3, line=ink(col))
    mx, my = pts[0]
    cel(d, Ell(mx - 1, my, 2.6, w), PAPER_CREAM, sh=(0.8, 0.0), tone=shade(PAPER_CREAM, 0.6), lw=1.0, line_color=ink(col))
    Ell(mx - 0.2, my, 1.2, w * 0.7).draw(d, fill=shade(col, 0.9))
    cel(d, Ell(mx + 6, my - w * 0.35, 3.0, 3.0), (250, 250, 250), sh=None, lw=0.9, line_color=GOLD)
    Ell(mx + 6.6, my - w * 0.35, 1.5, 1.6).draw(d, fill=(30, 30, 40))
    Ell(mx + 6.0, my - w * 0.35 - 0.8, 0.6, 0.6).draw(d, fill=(255, 255, 255))


@curio("shogunate_carp", size=(108, 186), anchor=(24, 172), cells=rect(1, 1), lands=(), many=3, frames=4, fps=5)
def shogunate_carp(d, g, m):
    """A tall pole of bamboo with a gilt ball and a pinwheel turning on its top and a streamer of five colours under
    them, three carp of cloth flying out from it on the wind, black over red over blue, rippling. Redrawn in the sprite
    quality pass (2026-12-11): the carp scaled, lit along their backs, pale-bellied, wide-eyed; the pinwheel turns."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 12, 5, 64)
    top = y - 156
    stroke(d, [(x, y), (x, top)], 4.0, ink(BAMBOO_DRY))
    stroke(d, [(x, y), (x, top)], 2.6, BAMBOO_DRY)
    d.line([(x - 0.7, y), (x - 0.7, top)], fill=lit(BAMBOO_DRY, 0.6), width=0.7)
    for k in range(1, 8):
        d.line([(x - 2, y - k * 20), (x + 2, y - k * 20)], fill=ink(BAMBOO_DRY), width=0.9)
    ph = m.phase
    # the streamer of five colours under the top
    sw = [(x + 3 + 52 * t, top + 10 + 3 * math.sin(2 * math.pi * (t - ph)) * t * 2) for t in (i / 8.0 for i in range(9))]
    for (k, col) in enumerate(((70, 130, 210), (250, 250, 240), (222, 60, 52), (246, 200, 80), (60, 160, 90))):
        d.line([(px, py + k * 1.8) for (px, py) in sw], fill=col, width=2.0)
    d.line([(px, py - 0.9) for (px, py) in sw], fill=(60, 60, 80), width=0.5)
    d.line([(px, py + 8.1) for (px, py) in sw], fill=(40, 90, 60), width=0.5)
    for (k, (ln, w)) in enumerate(((62, 9.0), (52, 7.6), (40, 6.2))):
        _carp(d, x, top + 30 + k * 26, ln, w, CARP[k], ph, k * 1.3)
    # the ball and the pinwheel on the top, turning
    spin = ph * math.pi / 3 * 2
    for k in range(6):
        a = math.radians(k * 60 + 15) + spin
        cel(d, Poly([(x, top - 4), (x + 7 * math.cos(a), top - 4 + 7 * math.sin(a)), (x + 7 * math.cos(a + 0.6), top - 4 + 7 * math.sin(a + 0.6))]),
            GOLD if k % 2 else (230, 80, 60), sh=None, lw=0.7)
    cel(d, Ell(x, top - 4, 2.4, 2.4), GOLD, sh=(0.8, 0.8), tone=shade(GOLD, 0.6), lw=0.8)
