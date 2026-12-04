"""The Tundra's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Tundra
is the far north in a white noon: what stands out on its snow is somebody wintering, or something the ice kept.

- **The geyser**, at the springs: a low cone of crusted rock round a turquoise pool, its spout rising and falling
  (six frames), steam off it.
- **The ice-fisher's shanty**, on the icefield: a red hut on runners, its stovepipe smoking, a hole cut in the ice
  before it with a rod propped over it, a lantern lit by the door.
- **The trapper's sled**, in the taiga: loaded with furs and bundles, skis and snowshoes stuck in the snow beside
  it, a lantern on a pole, leaning with the wind.
- **The igloo**, on the snowfield: its doorway glowing warm, a wisp of smoke from its top, a rack of fish drying.
- **The cairn**, in the crags: stacked stones on a pole strung with lines of coloured flags, flying in the wind.
- **The sunken ship's mast**, anywhere: a mast and crow's nest standing out of the snow, ice on its yard, its torn
  pennant flying."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from landmarks_tundra import ICE, ICE_PALE, ICE_SHADE, ROCK, ROCK_DARK, SNOW, SNOW_SHADE

CRUST = (230, 204, 150)      # the geyser's mineral crust
CRUST_RUST = (206, 140, 88)
TURQ = (56, 196, 204)
SPRAY = (206, 246, 250)
FOAM = (244, 253, 255)
RED = (192, 56, 46)
WOOD = (140, 98, 62)
WOOD_DARK = (96, 66, 46)
IRON = (84, 90, 104)
LAMP = (255, 212, 116)
LAMP_CORE = (255, 248, 214)
FUR = (138, 100, 70)
FUR_GREY = (170, 162, 156)
CANVAS = (206, 192, 160)


def _lamp(d, g, x, y, s=1.0):
    """A small lantern hung at (x, y) by its ring: a dark frame, its panes lit (and on the glow, painted over)."""
    d.line([(x, y - 3 * s), (x, y)], fill=WOOD_DARK, width=0.8)
    body = Poly([(x - 3.6 * s, y + 1), (x + 3.6 * s, y + 1), (x + 4.2 * s, y + 6 * s), (x + 3.6 * s, y + 11 * s),
                 (x - 3.6 * s, y + 11 * s), (x - 4.2 * s, y + 6 * s)])
    cel(d, body, LAMP, sh=(1.0, 0.0), tone=(240, 170, 80), lw=0.9, line_color=(70, 50, 40))
    d.line([(x - 4.5 * s, y + 1), (x + 4.5 * s, y + 1)], fill=(60, 50, 46), width=1.5)
    d.line([(x - 4 * s, y + 11 * s), (x + 4 * s, y + 11 * s)], fill=(60, 50, 46), width=1.5)
    Ell(x, y + 6 * s, 1.5 * s, 2.0 * s).draw(d, fill=LAMP_CORE)
    if g is not None:
        glow_dot(g, x, y + 6 * s, 11 * s, (255, 196, 100))
        glow_shape(g, body, LAMP)
        Ell(x, y + 6 * s, 1.6 * s, 2.2 * s).draw(g, fill=LAMP_CORE)


def _snowcap(d, pts, lift=3.0, w=3.2):
    """A cap of snow lying along a line (points left to right): a pale band, rounded underneath."""
    up = [(x, y - lift) for (x, y) in pts]
    down = [(x, y + w * (0.6 + 0.4 * math.sin(i * 1.9))) for (i, (x, y)) in enumerate(pts)]
    cel(d, Poly(up + down[::-1]), SNOW, sh=None, lw=1.0, line_color=ink(SNOW_SHADE))


# -- The geyser ---------------------------------------------------------------------------------------------

@curio("tundra_geyser", size=(104, 140), anchor=(52, 120), cells=rect(2, 2), lands=("springs",), many=5,
       frames=6, fps=5,
       emit=[dict(x=0, y=-68, sx=8, sy=12, kind="mist", rate=2.5, rgb=(0.94, 0.97, 1.0))])
def tundra_geyser(d, g, m):
    """A low cone of mineral-crusted rock in terraces round a turquoise pool, a spout of water rising out of it and
    falling back, round and round."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 4, 42, 17, 50)
    lathe(d, m, -0.5, -0.5, [(0, 40), (5, 38), (5, 31), (10, 29), (10, 21), (14, 19)], CRUST, lw=1.4)
    # rust-coloured runs down the terraces
    for (u, v) in ((-30, 2), (-14, 9), (18, 8), (30, 1)):
        d.line([(cx + u, cy - 13 + v * 0.4), (cx + u * 1.08, cy - 4 + v * 0.6)], fill=CRUST_RUST, width=1.4)
    top = cy - 14
    cel(d, Ell(cx, top, 15, 7.2), TURQ, sh=None, lw=1.0, line_color=shade(TURQ, 1.4))
    Ell(cx - 3, top - 1.5, 7, 3).draw(d, fill=lit(TURQ, 0.6))
    # the spout: up from nothing to its height and back down
    t = 0.5 - 0.5 * math.cos(2 * math.pi * m.phase)
    h = 10 + 72 * t
    parts = [Poly([(cx - 5.5, top), (cx - 4.5, top - h), (cx + 4.5, top - h), (cx + 5.5, top)])]
    for k in range(1, 7):
        s_ = k / 6.0
        r = 4.0 + 3.0 * s_ * (0.4 + t)
        parts.append(Ell(cx + (1.2 if k % 2 else -1.2), top - h * s_, r, r * 1.1))
    blob(d, parts, SPRAY, sh=(2.4, 0.0), tone=(150, 222, 232), lw=1.1, line_color=(110, 176, 196))
    crown = [Ell(cx + u * (0.6 + t), top - h + v, r * (0.7 + 0.5 * t), r * (0.6 + 0.4 * t))
             for (u, v, r) in ((0, -2, 8), (-7, 2, 6), (7, 2, 6), (-3, -6, 5), (4, -5, 5))]
    blob(d, crown, FOAM, sh=(2.0, 0.0), tone=(196, 236, 244), lw=1.1, line_color=(120, 186, 204))
    # drops falling off it once it is high, and the foam where it leaves the pool
    for (k, (u, v)) in enumerate(((-13, 0.35), (13, 0.42), (-18, 0.7), (17, 0.78))):
        if t > 0.35:
            fy = top - h * (1 - v) + 8 * t
            Ell(cx + u * t, fy, 1.8, 2.4).draw(d, fill=SPRAY, outline=(110, 176, 196), width=0.6)
    blob(d, [Ell(cx - 6, top - 1, 6, 3.5), Ell(cx + 5, top - 1, 6, 3.5), Ell(cx, top - 3, 6, 4)], FOAM, sh=None, lw=0.9,
         line_color=(120, 186, 204))


# -- The ice-fisher's shanty --------------------------------------------------------------------------------

def _gable(d, m, xa, xb, ya, yb, z, ridge, col, o=0.1, e=0.12):
    """A gabled roof, its ridge along x over the middle of ya..yb: its far slope, its near and its gable end."""
    ym = (ya + yb) / 2
    far = Poly([m.at(xa - o, ya - e, z), m.at(xb + o, ya - e, z), m.at(xb + o, ym, ridge), m.at(xa - o, ym, ridge)])
    near = Poly([m.at(xa - o, ym, ridge), m.at(xb + o, ym, ridge), m.at(xb + o, yb + e, z), m.at(xa - o, yb + e, z)])
    cel(d, far, lit(col, 0.3), sh=None, lw=1.3)
    cel(d, near, col, sh=None, lw=1.3)
    return near


@curio("tundra_shanty", size=(100, 112), anchor=(48, 96), cells=rect(2, 2), lands=("icefield",), many=5,
       glow=dict(period=1500, lo=0.4, hi=1.0, blend="over"),
       emit=[dict(x=0, y=-86, sx=2, sy=2, kind="mist", rate=2.5, rgb=(0.78, 0.78, 0.80))])
def tundra_shanty(d, g, m):
    """A tiny red hut on runners, snow on its roof, its stovepipe smoking and a lantern lit by its door; before it
    a hole cut in the ice with a rod propped over it."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 2, 38, 15, 50)
    xa, xb, ya, yb = -1.35, -0.3, -1.3, -0.5
    # the runners, curling up at the front
    for yy in (ya + 0.08, yb - 0.08):
        stroke(d, [m.at(xa - 0.05, yy, 1.5), m.at(xb + 0.05, yy, 1.5), m.at(xb + 0.2, yy, 5)], 2.6, ink(WOOD))
        stroke(d, [m.at(xa - 0.05, yy, 1.8), m.at(xb + 0.05, yy, 1.8), m.at(xb + 0.2, yy, 5.2)], 1.2, WOOD)
    _, lf, rf = box(d, m, xa, ya, xb, yb, 4, 30, RED, lw=1.3)
    clipped(d, lf, lambda L: [L.line([m.at(xa + k, yb, 4), m.at(xa + k, yb, 30)], fill=shade(RED, 0.6), width=0.6)
                              for k in (0.18, 0.36, 0.54, 0.72, 0.9)])
    # the door on the lit face, the window in the gable end lit
    door = Poly([m.at(-0.95, yb, 5), m.at(-0.6, yb, 5), m.at(-0.6, yb, 24), m.at(-0.95, yb, 24)])
    cel(d, door, (120, 40, 36), sh=None, lw=0.9)
    win = Poly([m.at(xb, -1.05, 15), m.at(xb, -0.75, 15), m.at(xb, -0.75, 24), m.at(xb, -1.05, 24)])
    cel(d, win, LAMP, sh=None, lw=0.9, line_color=(70, 40, 34))
    if g is not None:
        glow_shape(g, win, LAMP)
    # the roof, snow-covered, and the stovepipe through it
    near = _gable(d, m, xa, xb, ya, yb, 29, 42, SNOW_SHADE)
    gable = Poly([m.at(xb, ya, 30), m.at(xb, (ya + yb) / 2, 42), m.at(xb, yb, 30)])
    cel(d, gable, shade(RED, 0.9), sh=None, lw=1.1)
    sx_, sy_ = m.at(-1.0, -1.0, 36)
    stroke(d, [(sx_, sy_), (sx_, sy_ - 22)], 4.0, ink(IRON))
    stroke(d, [(sx_, sy_), (sx_, sy_ - 22)], 2.6, IRON)
    cel(d, RRect(sx_ - 3, sy_ - 25, sx_ + 3, sy_ - 21, 1), IRON, sh=None, lw=0.8)
    # the lantern by the door, on a hook
    hx, hy = m.at(-0.42, yb + 0.02, 27)
    d.line([(hx, hy), (hx + 5, hy - 2)], fill=IRON, width=1.2)
    _lamp(d, g, hx + 5, hy + 1, 0.9)
    # the hole in the ice, a rim of broken ice round it, and the rod on its forked stick
    hx, hy = m.at(0.12, -0.95)
    cel(d, Ell(hx, hy, 11, 5.4), (176, 220, 244), sh=None, lw=1.0, line_color=ICE_SHADE)
    cel(d, Ell(hx, hy + 0.6, 8, 3.6), (36, 84, 140), sh=None, lw=0.8)
    for (u, v) in ((-10, -1), (9, 2), (2, -5)):
        cel(d, Poly([(hx + u - 2.5, hy + v), (hx + u, hy + v - 2.5), (hx + u + 3, hy + v)]), ICE_PALE, sh=None, lw=0.6)
    bx, by = m.at(0.3, -0.35)
    stroke(d, [(bx - 1, by), (bx - 2, by - 9)], 1.6, WOOD_DARK)
    stroke(d, [(bx - 2, by - 9), (bx - 4, by - 12)], 1.2, WOOD_DARK)
    stroke(d, [(bx - 2, by - 9), (bx, by - 12)], 1.2, WOOD_DARK)
    stroke(d, [(bx + 8, by + 3), (hx + 2, hy - 18)], 1.6, WOOD)
    d.line([(hx + 2, hy - 18), (hx + 1, hy + 1)], fill=(60, 60, 70), width=0.5)


# -- The trapper's sled -------------------------------------------------------------------------------------

@curio("tundra_sled", size=(130, 116), anchor=(80, 100), cells=rect(3, 1), lands=("taiga",), many=5, sway=2.0,
       glow=dict(period=1700, lo=0.4, hi=1.0, blend="over"))
def tundra_sled(d, g, m):
    """A trapper's sled loaded with furs and bundles under a lashing, skis and a pair of snowshoes stuck upright in
    the snow beside it, a lantern hung on a pole at its front."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 2, 50, 14, 52)
    # skis and snowshoes stuck in the snow behind it
    for (k, (px, py)) in enumerate(((-2.35, -0.2), (-2.2, -0.35))):
        bx, by = m.at(px, py)
        tip = (bx - 3 + 4 * k, by - 46 + 2 * k)
        cel(d, Limb([(bx, by), tip], [2.0, 1.6]), (176, 58, 48), sh=(0.8, 0.0), lw=0.9)
    sx, sy = m.at(-2.05, 0.3)
    shoe = Ell(sx, sy - 12, 5.5, 12)
    cel(d, shoe, (214, 190, 140), sh=None, lw=1.2, line_color=WOOD_DARK)
    clipped(d, shoe, lambda L: [L.line([(sx - 6, sy - 24 + j), (sx + 6, sy - 22 + j)], fill=WOOD_DARK, width=0.5)
                                for j in range(0, 26, 4)])
    # the runners, curled up at the front, and the bed on its stanchions
    x0, x1, y0, y1 = -2.15, -0.05, -0.32, 0.32
    for yy in (y0 + 0.04, y1 - 0.04):
        pts = [m.at(x0, yy, 1.5), m.at(x1, yy, 1.5), m.at(x1 + 0.2, yy, 5), m.at(x1 + 0.22, yy, 12), m.at(x1 + 0.1, yy, 14)]
        stroke(d, pts, 2.8, ink(WOOD))
        stroke(d, pts, 1.4, WOOD)
        for k in range(4):
            xx = x0 + 0.15 + k * 0.6
            stroke(d, [m.at(xx, yy, 2), m.at(xx, yy, 8)], 1.4, WOOD_DARK)
    box(d, m, x0, y0, x1, y1, 7, 10, WOOD, lw=1.1)
    # the load: a stack of pelts, a bundle in canvas, a rolled pelt, lashed down
    _, lf, _ = box(d, m, -1.95, -0.28, -0.75, 0.28, 10, 20, FUR, lw=1.2)
    clipped(d, lf, lambda L: L.line([m.at(-1.95, 0.28, 15), m.at(-0.75, 0.28, 15)], fill=ink(FUR), width=0.6))
    box(d, m, -1.85, -0.22, -0.9, 0.2, 20, 26, FUR_GREY, lw=1.1)
    box(d, m, -0.7, -0.26, -0.15, 0.26, 10, 26, CANVAS, lw=1.2)
    rx_, ry_ = m.at(-0.42, 0.26, 18)
    d.line([m.at(-0.7, 0.26, 18), m.at(-0.15, 0.26, 18)], fill=ink(CANVAS), width=0.9)
    cel(d, Limb([m.at(-1.8, 0.05, 29), m.at(-0.95, 0.05, 29)], 3.6), (110, 74, 52), sh=(0.8, 0.6), lw=1.0)
    for xx in (-1.6, -1.1, -0.45):
        d.line([m.at(xx, 0.29, 10), m.at(xx, 0.29, 26 if xx < -0.6 else 26), m.at(xx, -0.25, 26)], fill=(70, 52, 40), width=0.9)
    tx, ty = m.at(-1.35, 0.0, 26)
    _snowcap(d, [(tx - 16, ty + 1), (tx - 6, ty - 2), (tx + 6, ty + 1)], lift=1.5, w=1.6)
    # the lantern's pole at the front, and the lantern hung from its crook
    px, py = m.at(0.28, 0.2)
    stroke(d, [(px, py), (px - 1, py - 56)], 2.4, WOOD_DARK)
    stroke(d, [(px - 1, py - 56), (px - 8, py - 60)], 1.8, WOOD_DARK)
    _lamp(d, g, px - 8, py - 57, 1.0)


# -- The igloo ----------------------------------------------------------------------------------------------

@curio("tundra_igloo", size=(130, 104), anchor=(70, 88), cells=rect(3, 2), lands=("snowfield",), many=5,
       glow=dict(period=2200, lo=0.5, hi=1.0, blend="over"),
       emit=[dict(x=-16, y=-56, sx=2, sy=2, kind="mist", rate=1.5, rgb=(0.86, 0.86, 0.88))])
def tundra_igloo(d, g, m):
    """A dome of snow blocks, the doorway of its little tunnel glowing warm, a wisp of smoke out of its top; beside
    it a rack of fish hung to dry."""
    ix, iy = -1.3, -0.5
    cx, cy = m.at(ix, iy)
    pool(d, cx + 6, cy + 3, 44, 16, 46)
    dome = lathe(d, m, ix, iy, [(0, 36), (8, 35), (16, 31), (24, 24), (30, 15), (34, 0)], SNOW, dark=SNOW_SHADE,
                 top=SNOW, lw=1.4, rings=(8, 16, 24, 30))
    # the joints between the blocks, staggered round each course
    for (z0, z1, n, off) in ((0, 8, 7, 0), (8, 16, 6, 0.5), (16, 24, 5, 0), (24, 30, 4, 0.5)):
        for k in range(n):
            a = math.pi * (k + off + 0.5) / n
            r = [36, 35, 31, 24, 15][[0, 8, 16, 24, 30].index(z0)]
            d.line([(cx - r * math.cos(a), cy - z0 + r * 0.5 * math.sin(a) - 1), (cx - r * math.cos(a) * 0.95, cy - z1 + r * 0.45 * math.sin(a))],
                   fill=mix(ink(SNOW_SHADE), SNOW_SHADE, 0.5), width=0.6)
    # the tunnel out toward us, its doorway lit
    tx, ty = m.at(ix + 0.75, iy + 0.75)
    tun = Poly(arc_pts(tx, ty - 2, 13, 16, 180, 360, 12) + [(tx + 13, ty + 2), (tx - 13, ty + 2)])
    cel(d, tun, SNOW, sh=(3.0, 0.0), tone=SNOW_SHADE, lw=1.3, line_color=ink(SNOW_SHADE))
    door = Poly(arc_pts(tx - 1, ty - 1, 7, 10, 180, 360, 10) + [(tx + 6, ty + 2), (tx - 8, ty + 2)])
    cel(d, door, (255, 186, 92), sh=None, lw=0.9, line_color=(150, 90, 60))
    Ell(tx - 1, ty - 2, 3.5, 5).draw(d, fill=(255, 232, 170))
    if g is not None:
        glow_dot(g, tx - 1, ty - 3, 16, (255, 180, 90))
        glow_shape(g, door, (255, 196, 110))
    # the vent at its top
    vx, vy = m.at(ix, iy, 34)
    cel(d, Ell(vx, vy, 4, 2), (120, 130, 150), sh=None, lw=0.8)
    # the fish rack: two crossed-pole ends and a bar, fish hung along it
    p0, p1 = m.at(0.25, -1.25), m.at(0.25, -0.2)
    for (px, py) in (p0, p1):
        stroke(d, [(px - 4, py), (px + 3, py - 34)], 1.8, WOOD_DARK)
        stroke(d, [(px + 4, py), (px - 3, py - 34)], 1.8, WOOD_DARK)
    a, b = (p0[0], p0[1] - 30), (p1[0], p1[1] - 30)
    stroke(d, [a, b], 2.2, WOOD)
    for k in range(5):
        t = (k + 0.6) / 5.4
        fx, fy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        fish = Poly([(fx, fy), (fx + 2.6, fy + 4), (fx + 2.2, fy + 12), (fx, fy + 15), (fx - 2.2, fy + 12), (fx - 2.6, fy + 4)])
        cel(d, fish, (150, 168, 186) if k % 2 else (196, 150, 120), sh=(0.8, 0.0), lw=0.8)
        Poly([(fx, fy + 14), (fx + 3, fy + 18), (fx - 3, fy + 18)]).draw(d, fill=(130, 140, 160))


# -- The cairn ----------------------------------------------------------------------------------------------

FLAGS = ((64, 120, 214), (246, 246, 240), (216, 60, 54), (82, 170, 90), (246, 204, 64))


@curio("tundra_cairn", size=(92, 112), anchor=(46, 96), cells=rect(2, 2), lands=("crags",), many=4, sway=4.0)
def tundra_cairn(d, g, m):
    """A cairn of flat stones piled on one another, a pole out of its top and lines of small coloured flags strung
    from it to stones on the ground."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 2, 26, 10, 56)
    top = (cx + 1, cy - 66)
    ends = [m.at(-1.3, 0.3), m.at(0.3, -1.3)]
    # the far line first, behind the cairn
    _flagline(d, top, ends[1], 1)
    stones = ((0, 22, 9), (5, 18, 8), (13, 15, 7), (20, 12, 6), (27, 9, 5), (33, 6, 4))
    for (i, (z, rx, ry)) in enumerate(stones):
        u = (-2, 2, -1, 1.5, -1, 0)[i]
        col = (ROCK, mix(ROCK, SNOW_SHADE, 0.3), ROCK_DARK, ROCK, mix(ROCK, (150, 130, 120), 0.4), ROCK)[i]
        cel(d, Ell(cx + u, cy - z - ry * 0.5, rx, ry * 0.8), col, sh=(2.0, 1.2), lw=1.2)
    _snowcap(d, [(cx - 10, cy - 12), (cx - 2, cy - 14), (cx + 8, cy - 13)], lift=2.0, w=1.8)
    stroke(d, [(cx, cy - 36), top], 2.4, WOOD_DARK)
    _flagline(d, top, ends[0], 0)
    for (ex, ey) in ends:
        cel(d, Ell(ex, ey - 2, 4, 2.6), ROCK, sh=(1.0, 0.6), lw=0.9)


def _flagline(d, a, b, seed):
    """A line from a to b, sagging, small flags hung along it in their colours."""
    pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 8 * math.sin(math.pi * t)) for t in (i / 9.0 for i in range(10))]
    d.line(pts, fill=(80, 70, 60), width=0.7)
    for i in range(1, 9):
        x, y = pts[i]
        col = FLAGS[(i + seed) % len(FLAGS)]
        Poly([(x - 1.8, y), (x + 1.8, y), (x + 2.0, y + 4.2), (x - 1.6, y + 4.2)]).draw(d, fill=col, outline=ink(col), width=0.5)


# -- The sunken ship's mast ---------------------------------------------------------------------------------

@curio("tundra_mast", size=(124, 230), anchor=(56, 214), cells=rect(1, 1), lands=(), many=2, sway=5.0)
def tundra_mast(d, g, m):
    """The top of a ship's mast standing out of the snow where she went under the ice: its yard crusted with ice
    and hung with icicles, its crow's nest, a torn red pennant flying from its truck, slabs of ice heaved up round
    its foot."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 20, 8, 56)
    lean = 0.06
    at = lambda z: (x + z * lean, y - z)     # noqa: E731
    # the slabs heaved up behind it, then the mast
    for (u, v, w, h, k) in ((-12, -2, 10, 9, 0), (8, -4, 11, 8, 1)):
        cel(d, Poly([(x + u - w, y + v), (x + u - w * 0.5, y + v - h), (x + u + w * 0.6, y + v - h * 0.8), (x + u + w, y + v)]),
            ICE_PALE if k else ICE, sh=(2.0, 0.0), tone=ICE_SHADE, lw=1.1)
    mast = Limb([at(0), at(196)], [4.6, 3.0], cap=True)
    cel(d, mast, WOOD, sh=(2.0, 0.0), hi=(1.0, 0), lw=1.3)
    # broken shrouds hanging from the yard
    yx, yy = at(132)
    for (u, ln) in ((-34, 60), (-20, 44), (24, 52), (36, 34)):
        d.line([(yx + u, yy + 2), (yx + u * 0.9 + 2, yy + ln)], fill=(70, 58, 48), width=0.8)
    # the yard, iced over and hung with icicles
    cel(d, Limb([(yx - 42, yy + 3), (yx + 42, yy - 3)], 2.6), WOOD_DARK, sh=(0.8, 0.0), lw=1.1)
    _snowcap(d, [(yx - 42 + 7 * i, yy + 1 - 0.0714 * 7 * i) for i in range(13)], lift=3.0, w=2.6)
    for (k, u) in enumerate((-36, -26, -15, -6, 9, 18, 30, 39)):
        ln = 6 + 5 * ((k * 7) % 3)
        ix, iy = yx + u, yy + 4 - u * 0.07
        cel(d, Poly([(ix - 1.6, iy), (ix + 1.6, iy), (ix + 0.2, iy + ln)]), ICE_PALE, sh=None, lw=0.6, line_color=ICE_SHADE)
    # the crow's nest
    nx, ny = at(160)
    cel(d, Poly([(nx - 11, ny - 8), (nx + 11, ny - 8), (nx + 9, ny + 4), (nx - 9, ny + 4)]), WOOD, sh=(3.0, 0.0), hi=(1.2, 0), lw=1.2)
    for k in (-6, 0, 6):
        d.line([(nx + k, ny - 8), (nx + k * 0.85, ny + 4)], fill=ink(WOOD), width=0.5)
    _snowcap(d, [(nx - 12, ny - 8), (nx - 4, ny - 9), (nx + 4, ny - 9), (nx + 12, ny - 8)], lift=2.6, w=2.0)
    # the pennant: a long tail of red, torn, flying out to the right from the truck
    px, py = at(192)
    pen = Poly([(px, py - 3), (px + 18, py - 1), (px + 34, py + 3), (px + 50, py + 1), (px + 42, py + 5), (px + 50, py + 9),
                (px + 30, py + 8), (px + 16, py + 6), (px, py + 5)])
    cel(d, pen, (206, 52, 46), sh=(0.0, -1.4), lw=1.0)
    cel(d, Ell(px, py - 4, 3, 2.2), WOOD_DARK, sh=None, lw=0.8)
    # snow drifted round its foot
    blob(d, [Ell(x - 4, y - 1, 12, 4.5), Ell(x + 6, y, 9, 3.5)], SNOW, sh=(2.0, 0.0), tone=SNOW_SHADE, lw=1.0,
         line_color=ink(SNOW_SHADE))
