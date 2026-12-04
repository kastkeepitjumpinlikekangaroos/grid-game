"""The Cinderlands' curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The
Cinderlands lie under a volcano's smoke: what stands in them was thrown up by the fire, or is what it left.

- **The obsidian shard**, on the glass: a blade of black glass as tall as a house leaning out of the ground, a glint
  running down its edge, heat shimmering off it.
- **The fumarole**, on the basalt: a cone of yellow-crusted rock, a dull fire in its throat, puffing smoke and embers.
- **The ashen sentinel**, in the ash dunes: a figure of ash and stone sunk to its waist, its face and one arm raised
  to the sky, ash blowing off it.
- **The spatter cone**, out in the lava: a small black cone, a fountain of lava rising out of it and falling back
  (five frames), embers off it.
- **The burnt-out hut**, in the burnt land: charred posts, a fallen roof beam, a kettle on a hearth still
  smouldering, smoke and embers rising.
- **The ember clutch**, anywhere: a nest of black glass with three great eggs in it, each glowing from inside in
  turn (six frames)."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from landmarks_cinderlands import (BASALT, BASALT_DARK, BASALT_LIT, FIRE_ORANGE, FIRE_RED, FIRE_WHITE, FIRE_YELLOW,
                                   IRON, IRON_DARK, IRON_LIT, MOLTEN, MOLTEN_HOT)

GLASS = (44, 36, 58)            # obsidian
GLASS_LIT = (96, 84, 124)
GLASS_DARK = (24, 20, 34)
GLASS_SHEEN = (176, 164, 214)
SULPHUR = (226, 204, 84)
SULPHUR_DARK = (170, 140, 52)
ASH = (150, 140, 142)
ASH_LIT = (186, 178, 178)
ASH_DARK = (110, 100, 108)
STONE = (112, 102, 110)
CHAR = (46, 36, 36)
CHAR_LIT = (84, 64, 56)
LAVA_PALE = (255, 170, 80)
CRUST = (60, 40, 40)
HEAT = (1.0, 0.56, 0.24)


def _shard(d, x, y, half, h, lean, col=GLASS):
    """A blade of obsidian standing on (x, y), `half` wide at its foot, `h` tall, its tip `lean` to the side: its lit
    face to the left of its ridge, its dark one to the right, a sheen down its ridge. Returns its ridge (foot, tip)."""
    tip = (x + lean, y - h)
    foot = (x - half * 0.15, y + half * 0.25)
    left = Poly([(x - half, y), foot, tip])
    right = Poly([foot, (x + half, y - half * 0.2), tip])
    cel(d, left, mix(col, GLASS_LIT, 0.6), sh=None, lw=1.2, line_color=GLASS_DARK)
    cel(d, right, GLASS_DARK, sh=None, lw=1.2, line_color=GLASS_DARK)
    d.line([foot, tip], fill=GLASS_SHEEN, width=1.0)
    return foot, tip


# -- The obsidian shard -------------------------------------------------------------------------------------

@curio("cinderlands_shard", size=(80, 144), anchor=(40, 128), cells=rect(1, 1), lands=("glass",), many=5,
       glow=dict(period=2600, lo=0.0, hi=1.0),
       lights=[dict(x=0, y=-2, w=60, rgb=(0.8, 0.6, 1.0), a=0.25, mode="pulse")],
       emit=[dict(x=4, y=-60, sx=8, sy=30, kind="motes", rate=1.5, rgb=HEAT)])
def cinderlands_shard(d, g, m):
    """A blade of obsidian as tall as a house standing out of the ground, leaning, two lesser shards at its foot and
    chips of glass round it; a glint running down its edge (its glow)."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 20, 8, 66)
    _shard(d, x - 11, y - 2, 8, 38, -12)
    foot, tip = _shard(d, x + 1, y, 18, 104, 12)
    # a facet split across its lit face
    d.line([(x - 10, y - 20), (x + 8, y - 72)], fill=GLASS, width=0.9)
    _shard(d, x + 13, y + 3, 7, 26, 8)
    for (u, v) in ((-14, 4), (15, 6), (-3, 8)):
        cel(d, Poly([(x + u - 2.5, y + v), (x + u, y + v - 4), (x + u + 2.5, y + v)]), GLASS_LIT, sh=None, lw=0.7,
            line_color=GLASS_DARK)
    if g is not None:
        # the glint: a line of light down its ridge and a star of it two thirds of the way up
        d_ = [(foot[0] + (tip[0] - foot[0]) * t, foot[1] + (tip[1] - foot[1]) * t) for t in (0.1, 0.9)]
        g.line(d_, fill=(220, 200, 255), width=1.4)
        gx, gy = foot[0] + (tip[0] - foot[0]) * 0.62, foot[1] + (tip[1] - foot[1]) * 0.62
        glow_dot(g, gx, gy, 9, (210, 180, 255), core=(255, 255, 255))
        g.line([(gx - 6, gy), (gx + 6, gy)], fill=(255, 255, 255), width=0.8)
        g.line([(gx, gy - 8), (gx, gy + 8)], fill=(255, 255, 255), width=0.8)


# -- The fumarole -------------------------------------------------------------------------------------------

@curio("cinderlands_fumarole", size=(96, 92), anchor=(48, 76), cells=rect(2, 2), lands=("basalt",), many=5,
       glow=dict(period=1700, lo=0.3, hi=1.0),
       lights=[dict(x=0, y=-12, w=80, rgb=(1.0, 0.55, 0.25), a=0.35, mode="flicker")],
       emit=[dict(x=0, y=-46, sx=4, sy=3, kind="mist", rate=3.0, rgb=(0.80, 0.78, 0.62)),
             dict(x=0, y=-42, sx=4, sy=3, kind="embers", rate=1.2, rgb=(1.0, 0.6, 0.22))])
def cinderlands_fumarole(d, g, m):
    """A squat cone of basalt crusted yellow round its mouth, a dull fire in its throat, smoke and embers puffing out
    of it."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 36, 14, 60)
    lathe(d, m, -0.5, -0.5, [(0, 34), (8, 28), (18, 19), (30, 12), (36, 10), (36, 7)], BASALT, lw=1.4, rings=(12,))
    top = cy - 36
    # sulphur crust lapping down from the mouth, and a few streaks of it lower
    blob(d, [Ell(cx - 8, top + 3, 9, 4), Ell(cx + 6, top + 4, 10, 4.5), Ell(cx - 1, top + 6, 8, 4)], SULPHUR, sh=(2.0, 0.0),
         tone=SULPHUR_DARK, lw=1.0)
    for (u, v, r) in ((-20, 14, 3.5), (16, 12, 3.0), (-6, 18, 2.4), (24, 20, 2.2)):
        cel(d, Ell(cx + u, top + v, r, r * 0.6), SULPHUR, sh=None, lw=0.7)
    # the throat: dark, a fire low in it
    mouth = Ell(cx, top, 9, 4.2)
    cel(d, mouth, (40, 24, 30), sh=None, lw=1.0)
    Ell(cx + 1, top + 1, 5.5, 2.4).draw(d, fill=(170, 60, 30))
    Ell(cx + 1, top + 1.2, 3.0, 1.2).draw(d, fill=FIRE_ORANGE)
    if g is not None:
        glow_shape(g, Ell(cx + 1, top + 1, 6.5, 2.8), FIRE_ORANGE, 220)
        glow_dot(g, cx, top - 3, 13, (255, 110, 40))


# -- The ashen sentinel -------------------------------------------------------------------------------------

@curio("cinderlands_sentinel", size=(110, 126), anchor=(66, 110), cells=rect(2, 1), lands=("ashdunes",), many=5,
       emit=[dict(x=-30, y=-80, sx=10, sy=24, kind="motes", rate=2.0, rgb=(0.66, 0.62, 0.62))])
def cinderlands_sentinel(d, g, m):
    """A figure of ash and stone sunk to its waist in a dune, turned three-quarters to the light, its head thrown back
    and one arm raised high, its hand open to the sky; its other hand on the ash, ash blowing off it."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 4, cy + 3, 40, 14, 56)
    # the arm on the ash, behind the body
    cel(d, Limb([(cx + 6, cy - 40), (cx + 18, cy - 24), (cx + 26, cy - 9)], [4.6, 3.8, 3.4]), shade(STONE, 0.6), sh=(1.2, 0),
        lw=1.2)
    cel(d, Poly([(cx + 21, cy - 9), (cx + 32, cy - 10), (cx + 33, cy - 6), (cx + 22, cy - 5)]), shade(STONE, 0.6), sh=None, lw=1.0)
    # the body leaning back, its chest to the left
    body = Poly([(cx - 18, cy - 2), (cx - 20, cy - 20), (cx - 17, cy - 38), (cx - 8, cy - 48), (cx + 4, cy - 47),
                 (cx + 10, cy - 36), (cx + 11, cy - 16), (cx + 12, cy - 2)])
    cel(d, body, STONE, sh=(5.0, 0.0), hi=(1.4, 0), hi_tone=ASH_LIT, lw=1.4)
    d.line([(cx - 12, cy - 40), (cx - 4, cy - 30), (cx - 8, cy - 18)], fill=shade(STONE, 0.6), width=0.8)
    # the head thrown back, its face up to the left
    head = Poly([(cx - 14, cy - 50), (cx - 18, cy - 58), (cx - 17, cy - 66), (cx - 10, cy - 71), (cx - 2, cy - 68),
                 (cx + 1, cy - 59), (cx - 3, cy - 50)])
    cel(d, head, STONE, sh=(2.4, 0.0), hi=(1.0, 0), hi_tone=ASH_LIT, lw=1.3)
    cel(d, Poly([(cx - 17, cy - 64), (cx - 22, cy - 63), (cx - 18, cy - 60)]), STONE, sh=None, lw=0.9)
    d.line([(cx - 16, cy - 61), (cx - 12, cy - 62)], fill=ink(STONE), width=1.0)
    # the arm raised high, its hand open
    arm = Limb([(cx - 10, cy - 44), (cx - 22, cy - 66), (cx - 28, cy - 92)], [5.4, 4.2, 3.4])
    cel(d, arm, STONE, sh=(1.6, 0.0), hi=(1.0, 0), hi_tone=ASH_LIT, lw=1.3)
    hx, hy = cx - 29, cy - 96
    for (a, ln) in ((-150, 9), (-115, 11), (-90, 11.5), (-65, 10), (-20, 7)):
        t = math.radians(a)
        stroke(d, [(hx, hy), (hx + math.cos(t) * ln, hy + math.sin(t) * ln)], 2.6, ink(STONE))
        stroke(d, [(hx, hy), (hx + math.cos(t) * ln, hy + math.sin(t) * ln)], 1.4, STONE)
    cel(d, Ell(hx, hy, 4.2, 4.2), STONE, sh=None, lw=1.0)
    # ash lying on its shoulders and in its folds
    # the dune it is sunk in, over its waist
    dune = [Ell(cx - 4, cy - 2, 34, 11), Ell(cx - 22, cy + 1, 18, 8), Ell(cx + 20, cy + 1, 18, 8), Ell(cx + 2, cy - 8, 18, 7)]
    blob(d, dune, ASH, sh=(0.0, -2.5), tone=ASH_LIT, lw=1.2, line_color=ink(ASH))
    for (u, v) in ((-18, -2), (6, 2), (20, -3)):
        d.line([(cx + u - 6, cy + v), (cx + u + 6, cy + v - 1)], fill=ASH_DARK, width=0.7)


# -- The spatter cone ---------------------------------------------------------------------------------------

@curio("cinderlands_spatter", size=(80, 124), anchor=(40, 106), cells=rect(1, 1), lands=("lavafield",), many=4,
       on="water", frames=5, fps=6,
       lights=[dict(x=0, y=-4, w=90, rgb=(1.0, 0.5, 0.2), a=0.45, mode="flicker")],
       emit=[dict(x=0, y=-60, sx=10, sy=14, kind="embers", rate=2.5, rgb=(1.0, 0.62, 0.24))])
def cinderlands_spatter(d, g, m):
    """A small black cone standing in the lava, a crust round its foot, a fountain of lava rising out of its mouth and
    falling back in gobbets (the fountain painted in the fire's colours: lit in its own picture)."""
    x, y = m.at(0, 0)
    # the crust ring on the lava round its foot
    Ell(x, y + 1, 26, 10).draw(d, fill=None, outline=LAVA_PALE, width=1.4)
    cel(d, Ell(x, y, 21, 8.5), CRUST, sh=None, lw=1.1)
    lathe(d, m, 0, 0, [(0, 19), (6, 15), (13, 9), (17, 6.5), (17, 4.5)], BASALT, lw=1.3)
    top = y - 17
    Ell(x, top, 4.5, 2.0).draw(d, fill=MOLTEN)
    # streaks of fresh lava down the cone
    for (u, ln) in ((-5, 9), (4, 12)):
        stroke(d, [(x + u * 0.6, top + 1), (x + u, top + ln)], 1.6, MOLTEN)
    # the fountain: up from its mouth to its height and back, gobbets thrown off it
    t = 0.5 - 0.5 * math.cos(2 * math.pi * m.phase)
    h = 14 + 52 * t
    col = Limb([(x, top), (x + 1, top - h * 0.5), (x - 1, top - h)], [3.2, 3.6 + 1.5 * t, 3.0 + 3 * t])
    cel(d, col, FIRE_RED, sh=None, lw=1.0, line_color=(140, 30, 20))
    Limb([(x, top), (x + 1, top - h * 0.5), (x - 1, top - h)], [2.0, 2.8 + t, 1.6 + 2 * t]).draw(d, fill=FIRE_ORANGE)
    Limb([(x, top - 2), (x + 0.5, top - h * 0.5)], [1.0, 1.4]).draw(d, fill=FIRE_YELLOW)
    blob(d, [Ell(x - 1, top - h, 4 + 5 * t, 3.5 + 3 * t), Ell(x - 3 - 7 * t, top - h + 3 + 2 * t, 3 + 2 * t, 2.8),
             Ell(x + 2 + 7 * t, top - h + 2 + 2 * t, 3 + 2 * t, 2.8)], FIRE_ORANGE, sh=(0, -1.0), tone=FIRE_YELLOW, lw=1.0,
         line_color=(150, 40, 20))
    for (k, (u, v)) in enumerate(((-14, 0.3), (13, 0.42), (-9, 0.7), (16, 0.75))):
        if t > 0.3:
            gx, gy = x + u * t, top - h * (1 - v) + 10 * t
            cel(d, Ell(gx, gy, 2.0, 2.4), FIRE_ORANGE, sh=None, lw=0.6, line_color=(150, 40, 20))
            Ell(gx - 0.4, gy - 0.4, 0.8, 0.8).draw(d, fill=FIRE_WHITE)


# -- The burnt-out hut --------------------------------------------------------------------------------------

@curio("cinderlands_hut", size=(136, 112), anchor=(78, 96), cells=rect(3, 2), lands=("burnt",), many=5,
       glow=dict(period=1500, lo=0.35, hi=1.0),
       lights=[dict(x=16, y=-8, w=80, rgb=(1.0, 0.5, 0.22), a=0.35, mode="flicker")],
       emit=[dict(x=16, y=-36, sx=4, sy=3, kind="mist", rate=2.0, rgb=(0.55, 0.52, 0.52)),
             dict(x=-40, y=-30, sx=16, sy=8, kind="embers", rate=1.5, rgb=(1.0, 0.56, 0.22))])
def cinderlands_hut(d, g, m):
    """What the fire left of a hut: its corner posts charred to stumps of all heights, a stub of plank wall, its ridge
    beam fallen across it, ash heaped on its floor; on its stone hearth a kettle, the embers under it still alive."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 52, 20, 50)
    # the floor of ash and cinders
    cel(d, Poly([m.at(-2.4, -1.4), m.at(0.4, -1.4), m.at(0.4, 0.4), m.at(-2.4, 0.4)]), mix(ASH_DARK, CHAR, 0.4), sh=None, lw=1.0,
        line_color=ink(ASH_DARK))
    # the far posts and the stub of the back wall between them
    def post(px, py, h, w=3.2):
        stroke(d, [m.at(px, py, 0), m.at(px, py, h)], w * 2, CHAR)
        stroke(d, [m.at(px, py, 0), m.at(px, py, h * 0.9)], w * 0.6, CHAR_LIT)
        tx, ty = m.at(px, py, h)
        Poly([(tx - w, ty + 1), (tx - w * 0.3, ty - 3), (tx + w * 0.6, ty), (tx + w, ty + 1)]).draw(d, fill=CHAR)
    post(-2.3, -1.3, 44)
    post(0.3, -1.3, 30)
    wall = Poly([m.at(-2.3, -1.3, 0), m.at(-0.6, -1.3, 0), m.at(-0.6, -1.3, 10), m.at(-1.2, -1.3, 16), m.at(-1.8, -1.3, 24),
                 m.at(-2.3, -1.3, 30)])
    cel(d, wall, CHAR_LIT, sh=None, lw=1.2, line_color=CHAR)
    clipped(d, wall, lambda L: [L.line([m.at(-2.3, -1.3, z), m.at(-0.6, -1.3, z)], fill=CHAR, width=0.7) for z in (7, 14, 21)])
    # the roof fallen in: a slope of charred rafters from the back wall's top down across the floor, broken off short
    roof = Poly([m.at(-2.35, -1.2, 40), m.at(-1.1, -1.2, 22), m.at(-0.3, -0.2, 2), m.at(-1.2, 0.0, 2), m.at(-2.35, -0.1, 8)])
    cel(d, roof, CHAR_LIT, sh=None, lw=1.3, line_color=CHAR)
    clipped(d, roof, lambda L: [L.line([m.at(-2.35 + k * 0.32, -1.2, 40 - k * 5), m.at(-2.35 + k * 0.32 + 0.4, 0.1, 2)], fill=CHAR,
                                       width=2.2) for k in range(5)])
    for (bx, by_, z) in ((-1.9, -0.7, 20), (-1.5, -0.35, 9), (-0.9, -0.4, 8)):
        p = m.at(bx, by_, z)
        Ell(p[0], p[1], 1.6, 1.0).draw(d, fill=MOLTEN)
    # the hearth: a box of stones, embers in it, the kettle on it
    hx0, hx1, hy0, hy1 = -0.4, 0.15, -1.2, -0.7
    box(d, m, hx0, hy0, hx1, hy1, 0, 8, BASALT_LIT, lw=1.1)
    ex, ey = m.at((hx0 + hx1) / 2, (hy0 + hy1) / 2, 8)
    cel(d, Ell(ex, ey, 9, 4), (60, 30, 28), sh=None, lw=0.8)
    for (u, v) in ((-4, 0), (3, 1), (0, -1.5), (5, -1)):
        Ell(ex + u, ey + v, 2.0, 1.1).draw(d, fill=MOLTEN)
    kx, ky = ex, ey - 4
    stroke(d, [(kx + 6, ky - 4), (kx + 12, ky - 10)], 2.0, IRON_DARK)
    cel(d, Poly(arc_pts(kx, ky - 4, 8, 7, 180, 360, 10) + [(kx + 7, ky + 1), (kx - 7, ky + 1)]), IRON, sh=(2.0, 0.0), lw=1.1)
    d.line(arc_pts(kx, ky - 11, 5, 6, 200, 340, 8), fill=IRON_DARK, width=1.0)
    cel(d, Ell(kx, ky - 11, 2.0, 1.2), IRON_LIT, sh=None, lw=0.7)
    # the near posts, short and broken, and a heap of ash
    post(-2.3, 0.3, 18)
    post(0.3, 0.3, 12)
    blob(d, [Ell(*m.at(-0.3, -0.6), 14, 5), Ell(*m.at(-0.6, -0.3), 10, 4)], ASH, sh=(0.0, -1.5), tone=ASH_LIT, lw=1.0)
    if g is not None:
        glow_dot(g, ex, ey, 9, (255, 110, 40))
        for (u, v) in ((-4, 0), (3, 1), (0, -1.5), (5, -1)):
            Ell(ex + u, ey + v, 2.0, 1.1).draw(g, fill=MOLTEN_HOT)
        for (bx, by_, z) in ((-1.9, -0.7, 20), (-1.5, -0.35, 9), (-0.9, -0.4, 8)):
            p = m.at(bx, by_, z)
            glow_dot(g, p[0], p[1], 5, (255, 120, 40))


# -- The ember clutch ---------------------------------------------------------------------------------------

EGGS = ((-14, -3, 1.0), (10, -6, 1.1), (-1, 4, 0.92))       # from the nest's middle: across, down, size


@curio("cinderlands_clutch", size=(104, 84), anchor=(62, 70), cells=rect(2, 1), lands=(), many=2,
       frames=6, fps=4, glow=dict(period=2000, lo=0.6, hi=1.0),
       lights=[dict(x=-20, y=-4, w=90, rgb=(1.0, 0.5, 0.2), a=0.4, mode="pulse")],
       emit=[dict(x=-20, y=-22, sx=14, sy=5, kind="embers", rate=1.5, rgb=(1.0, 0.6, 0.22))])
def cinderlands_clutch(d, g, m):
    """A nest of broken black glass, and in it three great eggs, dark shells cracked with fire, each in turn glowing
    from inside (two frames each, the cracks and its light on the glow)."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 3, cy + 3, 38, 13, 60)
    # the nest's far rim of shards
    for (u, h, lean) in ((-30, 14, -4), (-20, 18, -2), (-8, 20, 1), (6, 19, 2), (18, 16, 4), (28, 12, 5)):
        _shard(d, cx + u, cy - 6, 4.5, h, lean)
    cel(d, Ell(cx, cy - 2, 32, 10), GLASS_DARK, sh=None, lw=1.0)
    lit_egg = m.frame // 2
    for (k, (u, v, s)) in sorted(enumerate(EGGS), key=lambda e: e[1][1]):
        ex, ey = cx + u, cy + v - 2
        egg = Poly(arc_pts(ex, ey - 13 * s, 10 * s, 14 * s, 180, 360, 12) + arc_pts(ex, ey - 13 * s, 10 * s, 13 * s, 0, 180, 12))
        hot = k == lit_egg
        cel(d, egg, (78, 48, 52) if hot else (58, 40, 48), sh=(3.0 * s, 0.0), hi=(1.0, 0), hi_tone=(110, 74, 76), lw=1.3,
            line_color=(30, 20, 26))
        crack = [(ex - 6 * s, ey - 18 * s), (ex - 2 * s, ey - 14 * s), (ex - 4 * s, ey - 9 * s), (ex + 2 * s, ey - 6 * s),
                 (ex + 1 * s, ey - 2 * s)]
        crack2 = [(ex + 7 * s, ey - 20 * s), (ex + 4 * s, ey - 15 * s), (ex + 6 * s, ey - 11 * s)]
        for c in (crack, crack2):
            d.line(c, fill=MOLTEN_HOT if hot else (170, 60, 30), width=1.6 if hot else 1.0)
        if g is not None and hot:
            glow_dot(g, ex, ey - 12 * s, 18 * s, (255, 120, 40))
            for c in (crack, crack2):
                g.line(c, fill=MOLTEN_HOT, width=2.0)
        elif g is not None:
            for c in (crack, crack2):
                g.line(c, fill=(200, 70, 30), width=1.0)
    # the near rim of shards, low
    for (u, h, lean) in ((-34, 9, -5), (-22, 7, -3), (-6, 8, -1), (12, 9, 2), (26, 8, 4), (36, 7, 6)):
        _shard(d, cx + u, cy + 6 - abs(u) * 0.12, 4.0, h, lean)
