"""The Archipelago's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds
have standing about in them to come upon, each a landmark the world's generator scatters where its land is. The
Archipelago is islands in a bright sea: what lies on them is the fishers', the castaways', or the sea's.

- **The boat shelter**, in the grass dunes: a rowing boat turned over on trestles, nets hung to dry from poles
  beside it (leaning with the wind), glass floats in them.
- **The sounding shell**, on the tide flats: a conch as big as a hut lying on the sand, pink inside, sand drifted
  against it, a little sand blowing at its mouth.
- **The castaway's camp**, on the strand: a lean-to of palm fronds, a signal fire smoking thickly, a shirt for a
  flag on a pole.
- **The tiki**, in the jungle: a carved idol of dark wood, a torch burning either side of it.
- **The bell buoy**, out in the coves: rocking (six frames), a gull on her nest on its cage.
- **The whale**, out in the sea anywhere: its back and a little of its head out of the water, its spout rising
  and falling (five frames), ripples round it."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, leaf, lit, mix, over, pool, rect, shade, stroke)

WOOD = (150, 108, 70)
WOOD_DARK = (98, 70, 50)
DRIFT = (176, 160, 136)        # driftwood, grey
HULL_BLUE = (64, 124, 176)
WHITE = (244, 240, 230)
NET = (120, 104, 80)
FLOAT_GREEN = (110, 200, 170)
FLOAT_BLUE = (100, 160, 230)
SAND = (236, 214, 156)
SAND_SHADE = (214, 186, 126)
SHELL = (244, 224, 196)
SHELL_BAND = (206, 150, 110)
PINK = (246, 160, 162)
PINK_DEEP = (214, 104, 120)
FROND = (96, 164, 70)
FROND_DARK = (62, 120, 60)
TIKI = (110, 70, 46)
TIKI_LIT = (150, 102, 64)
RED = (210, 64, 54)
BRONZE = (214, 160, 70)
WATER_PALE = (164, 222, 248)
FOAM = (246, 252, 255)
WHALE = (72, 92, 124)
WHALE_LIT = (110, 134, 168)
BELLY = (196, 204, 214)


def _ripples(d, x, y, rings):
    """Rings of paler water round a waterline at (x, y): each (rx, ry, width)."""
    for (rx, ry, w) in rings:
        Ell(x, y, rx, ry).draw(d, fill=None, outline=WATER_PALE, width=w)


def _torch(d, g, x, y, h):
    """A bamboo torch standing on (x, y), `h` tall, its flame burning (painted, and on the glow, painted over)."""
    stroke(d, [(x, y), (x, y - h)], 3.0, ink((196, 170, 96)))
    stroke(d, [(x, y), (x, y - h)], 1.8, (196, 170, 96))
    for k in (0.3, 0.6):
        d.line([(x - 1.6, y - h * k), (x + 1.6, y - h * k)], fill=ink((196, 170, 96)), width=0.7)
    cel(d, Poly([(x - 3.5, y - h), (x + 3.5, y - h), (x + 2.5, y - h + 6), (x - 2.5, y - h + 6)]), (90, 64, 44), sh=None, lw=0.8)
    flame(d, x, y - h, 9, 16, line=True)
    if g is not None:
        glow_dot(g, x, y - h - 6, 12, (255, 170, 70))
        flame(g, x, y - h, 9, 16, line=False)


# -- The boat shelter ---------------------------------------------------------------------------------------

def _beam(s):
    """Half a boat's beam in cells, `s` along it from stern (-1) to bow (1)."""
    return 0.46 * max(0.0, 1 - ((s + 0.2) / 1.2) ** 2) ** 0.5 + (0.1 if s < -0.88 else 0.0)


@curio("archipelago_boatshelter", size=(150, 120), anchor=(84, 104), cells=rect(3, 2), lands=("grassdunes",), many=5,
       sway=3.0)
def archipelago_boatshelter(d, g, m):
    """An old rowing boat turned keel up on two trestles for a shelter, two poles before it with a net hung between
    them to dry, glass floats caught in it and lying at its foot."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 2, cy + 3, 58, 22, 56)
    mx, my, L, z = -1.1, -0.85, 1.25, 22
    ss = [i / 14.0 * 2 - 1 for i in range(15)]
    # the trestles under it
    for s in (-0.55, 0.55):
        for side in (-1, 1):
            stroke(d, [m.at(mx + s * L, my + side * 0.3, 0), m.at(mx + s * L, my, z)], 2.2, DRIFT if side < 0 else WOOD)
    # the hull, keel up: its far side, its near, the keel along its top
    keel = [m.at(mx + s * L, my, z + 14 * max(0.0, 1 - (s * 0.92) ** 8) ** 0.4) for s in ss]
    far = [m.at(mx + s * L, my - _beam(s), z) for s in ss]
    near = [m.at(mx + s * L, my + _beam(s), z) for s in ss]
    cel(d, Poly(far + keel[::-1]), lit(HULL_BLUE, 0.3), sh=None, lw=1.3)
    side = Poly(keel + near[::-1])
    cel(d, side, HULL_BLUE, sh=None, lw=1.4)
    clipped(d, side, lambda L_: [L_.line([m.at(mx + s * L, my + _beam(s) * f, z + 14 * (1 - f) * max(0.0, 1 - (s * 0.92) ** 8) ** 0.4)
                                          for s in ss], fill=c, width=w) for (f, c, w) in ((0.82, WHITE, 2.2), (0.5, shade(HULL_BLUE, 0.6), 0.6))])
    d.line(near, fill=ink(HULL_BLUE), width=1.6)
    stroke(d, keel, 1.6, WOOD_DARK)
    # the poles and the net between them, sagging, floats caught in it
    a0, a1 = m.at(-2.2, 0.3), m.at(0.3, 0.1)
    for (px, py) in (a0, a1):
        stroke(d, [(px, py), (px, py - 50)], 2.4, DRIFT)
    top = [(a0[0] + (a1[0] - a0[0]) * t, a0[1] - 48 + (a1[1] - a0[1]) * t + 6 * math.sin(math.pi * t)) for t in (i / 10.0 for i in range(11))]
    bot = [(x, y + 22 + 6 * math.sin(math.pi * i / 10.0)) for (i, (x, y)) in enumerate(top)]
    net = Poly(top + bot[::-1])
    over(d, net, NET + (60,))
    clipped(d, net, lambda L_: [L_.line([(top[0][0] + k * 6, top[0][1] - 20), (top[0][0] + k * 6 + 30, top[0][1] + 50)], fill=NET, width=0.6)
                                for k in range(-6, 20)] + [L_.line([(top[0][0] + k * 6, top[0][1] - 20), (top[0][0] + k * 6 - 30, top[0][1] + 50)],
                                                                   fill=NET, width=0.6) for k in range(0, 26)])
    d.line(top, fill=ink(NET), width=1.0)
    d.line(bot, fill=NET, width=0.8)
    for (i, col) in ((3, FLOAT_GREEN), (6, FLOAT_BLUE), (8, FLOAT_GREEN)):
        x, y = bot[i]
        cel(d, Ell(x, y - 3, 3.6, 3.6), col, sh=(0.8, 0.8), lw=0.8)
        Ell(x - 1.2, y - 4.2, 1.0, 0.8).draw(d, fill=(240, 255, 250))
    for ((u, v), col) in (((-1.5, 0.3), FLOAT_BLUE), ((-1.25, 0.32), FLOAT_GREEN)):
        x, y = m.at(u, v)
        cel(d, Ell(x, y - 3.5, 4, 4), col, sh=(0.8, 0.8), lw=0.8)
        Ell(x - 1.4, y - 4.8, 1.1, 0.9).draw(d, fill=(240, 255, 250))


# -- The sounding shell -------------------------------------------------------------------------------------

@curio("archipelago_conch", size=(140, 100), anchor=(80, 84), cells=rect(3, 2), lands=("tideflats",), many=5,
       emit=[dict(x=4, y=-16, sx=10, sy=4, kind="motes", rate=1.5, rgb=(0.96, 0.90, 0.72))])
def archipelago_conch(d, g, m):
    """A conch as big as a hut lying on its side on the flats, its spire to the back, its knobbed shoulder up and its
    mouth flared open toward us, pink inside; sand drifted against its back."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 58, 18, 50)
    # sand drifted up against its back
    blob(d, [Ell(cx - 30, cy - 6, 30, 10), Ell(cx - 6, cy - 12, 26, 9)], SAND, sh=(0.0, -2.0), tone=lit(SAND, 0.3), lw=1.0,
         line_color=ink(SAND_SHADE))
    # the spire, in rings shrinking to its point, back and up to the left
    for k in range(5):
        t = k / 5.0
        sx, sy = cx - 26 - 26 * t, cy - 24 - 12 * t
        cel(d, Ell(sx, sy, 16 * (1 - t * 0.75), 10 * (1 - t * 0.7)), SHELL, sh=(2.0, 1.2), tone=SHELL_BAND, lw=1.2)
    # the body: one great whorl
    body = Poly(arc_pts(cx - 4, cy - 18, 40, 22, 150, 390, 26) + [(cx + 30, cy - 4), (cx - 10, cy + 2), (cx - 40, cy - 6)])
    cel(d, body, SHELL, sh=(6.0, 3.0), tone=shade(SHELL, 0.7), hi=(1.5, 1.5), lw=1.5)
    clipped(d, body, lambda L: [L.line(arc_pts(cx - 4 - k * 2, cy - 14 + k * 4, 40, 18, 160, 330, 16), fill=SHELL_BAND, width=2.2)
                                for k in (0, 2, 4)])
    # the knobs along its shoulder
    for k in range(6):
        a = math.radians(205 + k * 24)
        x, y = cx - 4 + 38 * math.cos(a), cy - 18 + 21 * math.sin(a)
        cel(d, Poly(arc_pts(x, y + 1, 4, 5, 180, 360, 8)), SHELL, sh=(1.0, 0.0), tone=SHELL_BAND, lw=1.0)
    # the mouth, flared open toward us: its lip, and pink deep inside
    lip = Poly(arc_pts(cx + 26, cy - 12, 25, 17, 0, 360, 28))
    cel(d, lip, PINK, sh=(0.0, 0.0), lw=1.4, line_color=ink(PINK_DEEP))
    inner = Poly(arc_pts(cx + 29, cy - 10, 17, 11, 0, 360, 22))
    cel(d, inner, PINK_DEEP, sh=None, lw=0.8, line_color=ink(PINK_DEEP))
    over(d, Ell(cx + 32, cy - 8, 9, 6), (110, 40, 70, 140))
    d.line(arc_pts(cx + 26, cy - 12, 23, 15, 190, 300, 10), fill=lit(PINK, 0.6), width=1.6)
    # sand in its mouth's foot
    blob(d, [Ell(cx + 22, cy + 3, 16, 4), Ell(cx + 36, cy + 1, 10, 3)], SAND, sh=None, lw=0.9, line_color=ink(SAND_SHADE))


# -- The castaway's camp ------------------------------------------------------------------------------------

@curio("archipelago_castaway", size=(140, 132), anchor=(80, 112), cells=rect(3, 2), lands=("strand",), many=5, sway=3.0,
       glow=dict(period=600, lo=0.4, hi=1.0, blend="over"),
       emit=[dict(x=6, y=-34, sx=3, sy=3, kind="mist", rate=4.0, rgb=(0.72, 0.72, 0.74)),
             dict(x=6, y=-26, sx=4, sy=3, kind="embers", rate=1.5, rgb=(1.0, 0.62, 0.24))])
def archipelago_castaway(d, g, m):
    """A lean-to of palm fronds on driftwood poles, a signal fire of driftwood heaped high before it and smoking
    thickly, a shirt tied to a pole for a flag, a coconut or two."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 2, cy + 4, 56, 20, 52)
    # the flag pole at the back, its shirt
    fx, fy = m.at(-2.2, -1.3)
    stroke(d, [(fx, fy), (fx, fy - 84)], 2.2, DRIFT)
    shirt = Poly([(fx + 1, fy - 82), (fx + 18, fy - 80), (fx + 26, fy - 74), (fx + 22, fy - 70), (fx + 18, fy - 72), (fx + 19, fy - 60),
                  (fx + 3, fy - 62)])
    cel(d, shirt, WHITE, sh=(0.0, -1.6), lw=1.1)
    for k in (0, 1, 2):
        d.line([(fx + 2, fy - 78 + k * 6), (fx + 18, fy - 76 + k * 5)], fill=(90, 130, 200), width=1.6)
    # the lean-to: a slope of palm fronds from its ridge pole down toward us, on two forked poles, its end open
    x0, x1, y0, y1, z = -2.35, -1.0, -1.42, -0.2, 34
    ym = y0 + 0.25
    end = Poly([m.at(x1, y0), m.at(x1, y1), m.at(x1, ym, z)])
    cel(d, end, (70, 66, 50), sh=None, lw=1.2)
    for xx in (x0, x1):
        stroke(d, [m.at(xx, ym, 0), m.at(xx, ym, z + 3)], 2.4, DRIFT)
    slope = Poly([m.at(x0, ym, z), m.at(x1, ym, z), m.at(x1, y1), m.at(x0, y1)])
    cel(d, slope, FROND, sh=None, lw=1.3, line_color=ink(FROND_DARK))

    def leaflets(L):
        for k in range(16):
            xx = x0 + (x1 - x0) * (k + 0.5) / 16
            L.line([m.at(xx, ym, z), m.at(xx - 0.06, y1, 0)], fill=FROND_DARK if k % 2 else lit(FROND, 0.4), width=1.2)
    clipped(d, slope, leaflets)
    for k in range(9):
        xx = x0 + (x1 - x0) * (k + 0.5) / 9
        a_, b_ = m.at(xx - 0.07, y1), m.at(xx + 0.07, y1)
        cel(d, Poly([a_, b_, ((a_[0] + b_[0]) / 2 - 1, a_[1] + 5)]), FROND_DARK, sh=None, lw=0.6)
    stroke(d, [m.at(x0 - 0.1, ym, z + 1), m.at(x1 + 0.1, ym, z + 1)], 2.6, DRIFT)
    # the signal fire: a ring of stones, driftwood heaped in a cone, flames
    bx, by = m.at(-0.15, 0.0)
    for k in range(8):
        a = k * math.pi * 2 / 8
        cel(d, Ell(bx + math.cos(a) * 12, by + math.sin(a) * 5.5, 3.0, 2.0), (170, 164, 156), sh=(0.6, 0.4), lw=0.7)
    for (u, a) in ((-9, -62), (-4, -76), (3, -100), (8, -118), (-1, -88)):
        r = math.radians(a)
        stroke(d, [(bx + u, by + 2), (bx + u + 22 * math.cos(r), by + 2 + 22 * math.sin(r))], 2.6, DRIFT)
    flame(d, bx, by + 1, 16, 24, line=True)
    if g is not None:
        glow_dot(g, bx, by - 10, 16, (255, 170, 70))
        flame(g, bx, by + 1, 16, 24, line=False)
    # coconuts by the lean-to
    for (u, v) in ((-0.75, 0.2), (-0.55, 0.32)):
        x, y = m.at(u, v)
        cel(d, Ell(x, y - 3.5, 4, 3.6), (120, 84, 56), sh=(0.8, 0.6), lw=0.8)


# -- The tiki -----------------------------------------------------------------------------------------------

@curio("archipelago_tiki", size=(100, 126), anchor=(50, 110), cells=rect(2, 2), lands=("jungle",), many=5,
       glow=dict(period=700, lo=0.4, hi=1.0, blend="over"),
       emit=[dict(x=-30, y=-64, sx=3, sy=3, kind="embers", rate=1.2, rgb=(1.0, 0.62, 0.24)),
             dict(x=30, y=-64, sx=3, sy=3, kind="embers", rate=1.2, rgb=(1.0, 0.62, 0.24))])
def archipelago_tiki(d, g, m):
    """A tiki: a squat idol carved of dark wood, a great head over a little body, its mouth wide and its eyes round,
    a crest of feathers carved over its brow; a bamboo torch burning either side of it."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 3, 34, 13, 58)
    _torch(d, g, *m.at(-1.3, 0.2), 48)
    # its foot and body, its hands on its belly
    body = Poly([(cx - 13, cy + 2), (cx - 14, cy - 24), (cx + 14, cy - 24), (cx + 13, cy + 2)])
    cel(d, body, TIKI, sh=(4.0, 0.0), hi=(1.4, 0), hi_tone=TIKI_LIT, lw=1.4)
    for side in (-1, 1):
        cel(d, Limb([(cx + side * 12, cy - 22), (cx + side * 10, cy - 12), (cx + side * 3, cy - 11)], 2.6), TIKI_LIT, sh=None, lw=0.9)
    d.line([(cx - 13, cy - 4), (cx + 13, cy - 4)], fill=ink(TIKI), width=0.9)
    # the head: broad, its brow heavy, a crest of carved feathers over it
    head = RRect(cx - 18, cy - 62, cx + 18, cy - 22, 6)
    cel(d, head, TIKI, sh=(5.0, 0.0), hi=(1.6, 0), hi_tone=TIKI_LIT, lw=1.5)
    for k in range(5):
        u = (k - 2) * 7
        cel(d, Poly([(cx + u - 3.4, cy - 61), (cx + u, cy - 74 + abs(k - 2) * 3), (cx + u + 3.4, cy - 61)]), TIKI_LIT, sh=(1.0, 0.0),
            tone=TIKI, lw=1.0)
    d.line([(cx - 16, cy - 52), (cx + 16, cy - 52)], fill=ink(TIKI), width=1.6)
    for side in (-1, 1):
        ex, ey = cx + side * 8, cy - 46
        cel(d, Ell(ex, ey, 5.2, 4.4), (236, 220, 180), sh=None, lw=1.0, line_color=ink(TIKI))
        Ell(ex, ey + 0.5, 2.2, 2.2).draw(d, fill=(40, 26, 20))
    cel(d, Poly([(cx - 3, cy - 44), (cx + 3, cy - 44), (cx + 5, cy - 36), (cx - 5, cy - 36)]), TIKI_LIT, sh=None, lw=0.9, line_color=ink(TIKI))
    mouth = RRect(cx - 13, cy - 34, cx + 13, cy - 25, 3)
    cel(d, mouth, (60, 34, 26), sh=None, lw=1.1)
    for k in range(6):
        u = -10 + k * 4
        Poly([(cx + u - 1.5, cy - 34), (cx + u + 1.5, cy - 34), (cx + u, cy - 31)]).draw(d, fill=(236, 220, 180))
    _torch(d, g, *m.at(0.2, -1.3), 48)


# -- The bell buoy ------------------------------------------------------------------------------------------

@curio("archipelago_buoy", size=(76, 120), anchor=(38, 100), cells=rect(1, 1), lands=("coves",), many=5, on="water",
       frames=6, fps=5)
def archipelago_buoy(d, g, m):
    """A bell buoy rocking on the swell: a red float banded white, a cage of iron over it with its bell hung inside,
    a gull sitting on her nest on top."""
    wx, wy = m.at(0, 0)
    wy -= 2
    th = math.radians(9) * math.sin(2 * math.pi * m.phase)
    bob = 1.2 * math.cos(2 * math.pi * m.phase)

    def R(u, v):
        return (wx + u * math.cos(th) - v * math.sin(th), wy + bob + u * math.sin(th) + v * math.cos(th))

    def P(pts):
        return Poly([R(u, v) for (u, v) in pts])
    _ripples(d, wx, wy + 2, ((26, 9, 1.4), (34, 12, 1.0)))
    # the float, down to the water
    flt = P(arc_pts(0, 0, 15, 5, 0, 180, 10) + arc_pts(0, -14, 15, 5, 180, 360, 10))
    cel(d, flt, RED, sh=(4.0, 0.0), hi=(1.2, 0), lw=1.4)
    clipped(d, flt, lambda L: P(arc_pts(0, -6, 16, 5, 0, 180, 10) + arc_pts(0, -9, 16, 5, 180, 0, 10)).draw(L, fill=WHITE))
    cel(d, P(arc_pts(0, -14, 15, 5, 0, 360, 20)), lit(RED, 0.4), sh=None, lw=1.1)
    # the bell inside the cage, then the cage's bars
    bell = P([(-5, -24), (-4, -32), (-2, -35), (2, -35), (4, -32), (5, -24), (7, -22), (-7, -22)])
    cel(d, bell, BRONZE, sh=(2.0, 0.0), lw=1.1)
    for (u0, u1) in ((-12, -5), (12, 5), (-5, -2), (5, 2)):
        stroke(d, [R(u0, -15), R(u1, -48)], 2.0, (70, 74, 84))
    cel(d, P(arc_pts(0, -48, 7, 2.6, 0, 360, 14)), (90, 94, 106), sh=None, lw=1.0)
    # the nest on top, and the gull on it
    blob(d, [Ell(*R(0, -51), 9, 4), Ell(*R(-4, -50), 5, 3)], (150, 114, 70), sh=(1.0, 0.6), lw=1.0)
    gx, gy = R(1, -57)
    cel(d, Ell(gx, gy, 7, 4.4), WHITE, sh=(1.2, 0.8), lw=1.0, line_color=(120, 124, 140))
    cel(d, Poly([(gx - 2, gy - 3), (gx + 8, gy - 4), (gx + 6, gy + 1)]), (150, 160, 176), sh=None, lw=0.8)
    cel(d, Ell(gx - 6, gy - 5, 3.2, 3.0), WHITE, sh=None, lw=0.9, line_color=(120, 124, 140))
    Poly([(gx - 9, gy - 5), (gx - 13, gy - 4.2), (gx - 9, gy - 3.6)]).draw(d, fill=(246, 196, 60))
    Ell(gx - 6.5, gy - 5.6, 0.7, 0.7).draw(d, fill=(30, 30, 40))
    # the water lapping round its foot
    d.line(arc_pts(wx, wy + bob, 16, 5, 10, 170, 10), fill=FOAM, width=1.6)


# -- The whale ----------------------------------------------------------------------------------------------

@curio("archipelago_whale", size=(170, 124), anchor=(108, 96), cells=rect(3, 1), lands=(), many=3, on="water",
       frames=5, fps=5)
def archipelago_whale(d, g, m):
    """A whale at the surface: the long dark hump of its back and a little of its head out of the water, barnacles
    on it, its spout rising out of its blowhole and falling back, ripples and foam round it."""
    tail, head = m.at(-2.4, 0), m.at(0.35, 0)
    t = 0.5 - 0.5 * math.cos(2 * math.pi * m.phase)
    _ripples(d, (tail[0] + head[0]) / 2, (tail[1] + head[1]) / 2 + 2, ((70, 22, 1.4), (58, 17, 1.0)))
    n = 24
    water = [(tail[0] + (head[0] - tail[0]) * i / n, tail[1] + (head[1] - tail[1]) * i / n) for i in range(n + 1)]
    hump = lambda s: 26 * math.sin(math.pi * 0.86 * s ** 1.3) ** 0.7   # noqa: E731
    top = [(x, y - hump(i / n) - 3 * t * math.sin(math.pi * i / n)) for (i, (x, y)) in enumerate(water)]
    back = Poly(top + water[::-1])
    cel(d, back, WHALE, sh=(0.0, -3.5), tone=WHALE_LIT, lw=1.5)
    # its head's end, low and blunt, its eye and the line of its mouth at the water
    hx, hy = head
    cel(d, Poly(arc_pts(hx - 6, hy, 12, 14, 180, 360, 12)), WHALE, sh=(0.0, -2.0), tone=WHALE_LIT, lw=1.3)
    d.line([(hx - 18, hy - 1), (hx + 6, hy - 1)], fill=ink(WHALE), width=0.9)
    Ell(hx - 13, hy - 4, 1.6, 1.4).draw(d, fill=(20, 26, 40))
    for (s, u) in ((0.62, -1), (0.66, 3), (0.72, 0), (0.3, -2), (0.35, 2)):
        x, y = top[int(s * n)]
        Ell(x + u, y + 4, 1.6, 1.2).draw(d, fill=BELLY)
    # foam along its waterline
    for i in range(2, n - 1, 5):
        x, y = water[i]
        Ell(x, y + 0.5, 3.5, 1.2).draw(d, fill=FOAM)
    # the tip of its fluke breaking the water behind it
    tx, ty = m.at(-2.6, 0)
    fluke = Poly([(tx + 4, ty + 1), (tx - 2, ty - 6), (tx - 10, ty - 12), (tx - 6, ty - 4), (tx - 14, ty - 4), (tx - 2, ty + 1)])
    cel(d, fluke, WHALE, sh=(0.0, -1.5), tone=WHALE_LIT, lw=1.2)
    # the spout: two plumes from its blowhole, rising and falling
    bx, by = top[int(0.8 * n)]
    h = 8 + 44 * t
    for side in (-1, 1):
        pts = [(bx, by), (bx + side * 4 * (0.3 + t), by - h * 0.5), (bx + side * 10 * (0.3 + t), by - h)]
        cel(d, Limb(pts, [2.0, 3.2, 4.2]), (214, 240, 250), sh=None, lw=0.9, line_color=(120, 180, 210))
        blob(d, [Ell(bx + side * 11 * (0.3 + t), by - h, 4 + 4 * t, 3 + 3 * t), Ell(bx + side * 6 * (0.3 + t), by - h - 2, 3 + 3 * t, 3 + 2 * t)],
             FOAM, sh=(1.0, 0.0), tone=(210, 236, 248), lw=0.9, line_color=(120, 180, 210))
        if t > 0.4:
            for k in (0.4, 0.75):
                Ell(bx + side * (14 + 8 * k) * t, by - h * (1 - k) + 6, 1.4, 1.8).draw(d, fill=FOAM, outline=(120, 180, 210), width=0.5)
