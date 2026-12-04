"""The Necropolis's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The
Necropolis is a graveyard country under the moon: what stands in it is the dead's, or for them.

- **The gallows tree**, in the dead wood: a dead tree with iron cages hung from its limbs, a lantern lit in one,
  leaning with the wind.
- **The weeping angel**, in the fen: a stone angel half sunk in the water, her face in her hands, candles lit on
  her plinth, mist at her foot.
- **The gravedigger's cart**, among the cypresses: coffins stacked on a handcart, a lantern hung from its shaft, a
  spade stuck in the ground.
- **The gargoyle fountain**, in the ruins: a gargoyle on a broken wall spouting into a cracked basin, its water
  faintly lit.
- **The barrow door**, on the barrows: a low mound with a doorway of three great stones, a pale ghost-light rising
  and falling in it, wisps drifting out.
- **The ruined organ**, anywhere: an organ standing in the open, its pipes and its keys, ivy over it, ghost-notes
  drifting off it and a light in its pipes' mouths."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, hull, ink, lathe, lit, mix, over, pool, rect, shade, solid, stroke,
                                tones)
from landmarks_necropolis import BONE, SOUL, SOUL_DEEP, SOUL_PALE, STONE, STONE_DARK

STONE_LIT = (178, 174, 198)
DEADWOOD = (112, 100, 104)
DEADWOOD_DARK = (78, 70, 78)
IRON = (70, 72, 84)
RUST = (120, 80, 64)
LAMP = (255, 196, 104)
LAMP_CORE = (255, 246, 210)
CANDLE = (236, 226, 200)
FEN = (40, 70, 80)
FEN_PALE = (90, 130, 136)
MOSS = (92, 120, 80)
IVY = (70, 120, 74)
IVY_LIT = (104, 156, 92)
WOOD = (110, 84, 64)
WOOD_DARK = (76, 58, 48)
TURF = (96, 120, 92)           # the barrows' dead grass
GHOST = (170, 255, 220)
WARM = (255, 176, 90)


def _lantern(d, g, x, y, s=1.0):
    """A lantern hung by its ring at (x, y): an iron frame, its panes lit warm (and on the glow, with a halo)."""
    d.line([(x, y - 2 * s), (x, y + 1)], fill=IRON, width=0.8)
    body = Poly([(x - 3.6 * s, y + 2), (x + 3.6 * s, y + 2), (x + 4.4 * s, y + 7 * s), (x + 3.6 * s, y + 12 * s), (x - 3.6 * s, y + 12 * s),
                 (x - 4.4 * s, y + 7 * s)])
    cel(d, body, LAMP, sh=(1.0, 0.0), tone=(230, 150, 70), lw=0.9, line_color=(50, 40, 40))
    Poly(arc_pts(x, y + 2, 4 * s, 3 * s, 180, 360, 6)).draw(d, fill=IRON)
    d.line([(x - 4 * s, y + 12 * s), (x + 4 * s, y + 12 * s)], fill=IRON, width=1.4)
    Ell(x, y + 7 * s, 1.4 * s, 2.0 * s).draw(d, fill=LAMP_CORE)
    if g is not None:
        glow_dot(g, x, y + 7 * s, 14 * s, (255, 170, 80))
        glow_shape(g, body, (255, 190, 100), 200)


def _candle(d, g, x, y, h):
    """A candle on (x, y), `h` tall, lit."""
    cel(d, RRect(x - 1.5, y - h, x + 1.5, y + 0.6, 0.6), CANDLE, sh=(0.6, 0.0), lw=0.7)
    flame(d, x, y - h - 0.3, 2.6, 5.0, line=False)
    if g is not None:
        glow_dot(g, x, y - h - 2.5, 7, (255, 180, 90))
        flame(g, x, y - h - 0.3, 2.6, 5.0, line=False)


# -- The gallows tree ---------------------------------------------------------------------------------------

def _cage(d, x, y, w, h):
    """An iron gibbet cage hung by its chain from (x, y): a dome of bars over a round floor."""
    cy = y + 8
    d.line([(x, y), (x, cy)], fill=IRON, width=1.0)
    for k in range(5):
        u = (k - 2) / 2.0
        d.line([(x + u * w * 0.4, cy), (x + u * w, cy + h * 0.35), (x + u * w, cy + h)], fill=IRON, width=1.2)
    d.line(arc_pts(x, cy + h * 0.35, w, w * 0.3, 0, 180, 10), fill=IRON, width=1.2)
    cel(d, Ell(x, cy + h, w, w * 0.32), RUST, sh=None, lw=1.0)
    d.line(arc_pts(x, cy + h, w, w * 0.32, 0, 180, 10), fill=IRON, width=1.2)
    cel(d, Ell(x, cy + 1, 2.4, 1.8), IRON, sh=None, lw=0.6)
    return cy + h


@curio("necropolis_gallows", size=(150, 190), anchor=(72, 172), cells=rect(1, 1), lands=("deadwood",), many=5, sway=3.0,
       glow=dict(period=1800, lo=0.4, hi=1.0),
       lights=[dict(x=0, y=-2, w=110, rgb=(1.0, 0.7, 0.38), a=0.4, mode="flicker")])
def necropolis_gallows(d, g, m):
    """A dead tree, bare and grey, its limbs out over the way; two iron cages hung from them on chains, an old
    lantern lit inside one."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 2, 26, 10, 70)
    # roots, the trunk, its limbs
    for (u, v) in ((-14, 2), (12, 3), (-4, 5)):
        cel(d, Limb([(x, y - 6), (x + u * 0.6, y - 1), (x + u, y + v * 0.5)], [5.0, 3.0, 1.0]), DEADWOOD, sh=None, lw=1.1)
    trunk = Limb([(x, y), (x - 2, y - 40), (x + 3, y - 78), (x, y - 104)], [9.0, 7.0, 5.5, 3.0])
    cel(d, trunk, DEADWOOD, sh=(3.0, 0.0), tone=DEADWOOD_DARK, hi=(1.2, 0), hi_tone=lit(DEADWOOD, 0.3), lw=1.5)
    limbs = (([(x - 1, y - 62), (x - 30, y - 88), (x - 58, y - 96)], [4.5, 3.0, 1.2]),
             ([(x + 2, y - 74), (x + 30, y - 98), (x + 62, y - 104)], [4.2, 2.8, 1.2]),
             ([(x - 30, y - 88), (x - 38, y - 116), (x - 34, y - 140)], [2.4, 1.6, 0.6]),
             ([(x + 1, y - 102), (x + 8, y - 132), (x + 20, y - 158)], [2.6, 1.8, 0.6]),
             ([(x + 30, y - 98), (x + 42, y - 128), (x + 38, y - 146)], [2.2, 1.4, 0.6]),
             ([(x - 46, y - 92), (x - 64, y - 82)], [1.4, 0.6]))
    for (pts, ws) in limbs:
        cel(d, Limb(pts, ws), DEADWOOD, sh=(1.2, 0.0), tone=DEADWOOD_DARK, lw=1.2)
    # the cages: the empty one on the left limb, the one with the lantern on the right
    _cage(d, x - 46, y - 92, 10, 24)
    ax, ay = x + 44, y - 101
    bottom = _cage(d, ax, ay, 9, 22)
    _lantern(d, g, ax, bottom - 15, 0.9)
    if g is not None:
        glow_dot(g, ax, bottom - 8, 20, (255, 150, 70))


# -- The weeping angel --------------------------------------------------------------------------------------

@curio("necropolis_angel", size=(96, 130), anchor=(48, 114), cells=rect(2, 2), lands=("fen",), many=5,
       glow=dict(period=1100, lo=0.45, hi=1.0),
       lights=[dict(x=0, y=-6, w=90, rgb=(1.0, 0.72, 0.4), a=0.35, mode="flicker")],
       emit=[dict(x=0, y=-8, sx=22, sy=6, kind="mist", rate=2.0, rgb=(0.72, 0.80, 0.82))])
def necropolis_angel(d, g, m):
    """A stone angel sunk to her waist in the fen on a tilted plinth, her wings folded up behind her and her face
    in her hands; candles left burning on the plinth's corner, mist on the water at her foot."""
    cx, cy = m.at(-0.5, -0.5)
    # the fen's water round her, the plinth tilted into it
    cel(d, Ell(cx, cy + 2, 38, 15), FEN, sh=None, lw=1.0, line_color=FEN_PALE)
    plinth = Poly([(cx - 26, cy - 2), (cx - 22, cy - 16), (cx + 24, cy - 20), (cx + 28, cy - 6), (cx + 6, cy + 4)])
    cel(d, plinth, STONE, sh=(4.0, 0.0), tone=STONE_DARK, hi=(1.2, 1.2), hi_tone=STONE_LIT, lw=1.3)
    px, py = cx + 1, cy - 16
    k_ = STONE_LIT
    tilt = 0.12
    # her wings, folded up behind her shoulders
    for side in (-1, 1):
        wing = Poly([(px + side * 6, py - 36), (px + side * 20, py - 62 - 4 * side), (px + side * 22, py - 44), (px + side * 16, py - 14),
                     (px + side * 8, py - 22)])
        cel(d, wing, mix(k_, STONE, 0.4), sh=(2.0 * side, 0.0), tone=STONE_DARK, lw=1.3)
        for k in (0.35, 0.6):
            d.line([(px + side * (8 + 10 * k), py - 50 * k - 14), (px + side * (18 + 2 * k), py - 34 - 20 * k)], fill=STONE_DARK, width=0.6)
    # her body in its robe, down into the water
    robe = Poly([(px - 9, py - 34), (px + 9, py - 36), (px + 13 + tilt * 10, py), (px - 13, py + 2)])
    cel(d, robe, k_, sh=(3.0, 0.0), tone=STONE, lw=1.3)
    for u in (-5, 1, 7):
        d.line([(px + u * 0.8, py - 30), (px + u * 1.4, py)], fill=STONE, width=0.7)
    # her head bowed, her arms up and her hands over her face
    cel(d, Ell(px - 1, py - 40, 5.5, 6), k_, sh=(1.4, 0.0), tone=STONE, lw=1.2)
    for side in (-1, 1):
        cel(d, Limb([(px + side * 8, py - 33), (px + side * 9, py - 24), (px + side * 2, py - 34)], [2.8, 2.6, 2.4]), k_, sh=(0.8, 0),
            tone=STONE, lw=1.0)
    cel(d, Ell(px - 1, py - 37, 5, 3.6), k_, sh=None, lw=0.9)
    d.line([(px - 1, py - 40), (px - 1, py - 34)], fill=STONE_DARK, width=0.6)
    # moss on her, and the water lapping round her
    for (u, v, r) in ((-10, -6, 3), (8, -20, 2.2), (-18, -48, 2)):
        Ell(px + u, py + v, r, r * 0.6).draw(d, fill=MOSS)
    d.line(arc_pts(px, py + 1, 15, 4, 0, 180, 10), fill=FEN_PALE, width=1.4)
    d.line(arc_pts(cx, cy + 2, 32, 12, 20, 160, 12), fill=FEN_PALE, width=0.8)
    # candles on the plinth's raised corner
    for (u, v, h) in ((18, -16, 6), (22, -13, 4.5), (14, -11, 5)):
        _candle(d, g, cx + u, cy + v, h)
    if g is not None:
        glow_dot(g, cx + 18, cy - 20, 16, (255, 160, 70))


# -- The gravedigger's cart ---------------------------------------------------------------------------------

def _coffin(d, m, x0, x1, yc, z0, z1, col):
    """A coffin lying along x from x0 to x1 about y = yc, z0 to z1: broad at its shoulders, narrow at its feet."""
    L = x1 - x0
    outline = [(x0, 0.14), (x0 + L * 0.72, 0.24), (x1, 0.16), (x1, -0.16), (x0 + L * 0.72, -0.24), (x0, -0.14)]
    verts = [(x, yc + y, z) for (x, y) in outline for z in (z0, z1)]
    shown = solid(d, m, verts, hull(verts), tones(lit(col, 0.4), col, shade(col, 0.9)), lw=1.2)
    tp = Poly([m.at(x, yc + y * 0.75, z1) for (x, y) in outline])
    tp.draw(d, fill=None, outline=mix(ink(col), col, 0.5), width=0.6)
    a, b = m.at(x0 + L * 0.3, yc, z1), m.at(x0 + L * 0.45, yc, z1)
    d.line([a, b], fill=BONE, width=1.0)
    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    d.line([(c[0] - 3, c[1] + 1.5), (c[0] + 3, c[1] - 1.5)], fill=BONE, width=1.0)
    return shown


@curio("necropolis_digger", size=(150, 120), anchor=(86, 102), cells=rect(3, 1), lands=("cypresses",), many=5,
       glow=dict(period=1600, lo=0.4, hi=1.0),
       lights=[dict(x=0, y=-2, w=100, rgb=(1.0, 0.7, 0.38), a=0.4, mode="flicker")])
def necropolis_digger(d, g, m):
    """A gravedigger's handcart with two coffins on it and a third across them, a lantern hung from the end of its
    shaft, a spade stuck in the earth beside it."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 3, 52, 15, 70)
    x0, x1, y0, y1 = -2.25, -0.55, -0.34, 0.34
    # the spade behind it, stuck in a heap of earth
    sx, sy = m.at(-2.3, -0.3)
    blob(d, [Ell(sx, sy - 2, 10, 4), Ell(sx + 5, sy - 3, 6, 3)], (92, 80, 66), sh=None, lw=0.9)
    stroke(d, [(sx + 1, sy - 4), (sx - 4, sy - 46)], 2.2, WOOD)
    stroke(d, [(sx - 8, sy - 46), (sx, sy - 47)], 2.0, WOOD)
    cel(d, Poly([(sx - 3, sy - 2), (sx + 5, sy - 3), (sx + 5, sy - 12), (sx + 1, sy - 14), (sx - 3, sy - 12)]), IRON, sh=None, lw=0.9)
    # the far wheel, the shafts out to the front, the bed
    hub = m.at(-1.4, y0 - 0.04, 12)
    pts = [m.at(-1.4 + 12 / 24.5 * math.cos(t), y0 - 0.04, 12 + 12 * math.sin(t)) for t in (2 * math.pi * i / 20 for i in range(20))]
    for k in range(6):
        stroke(d, [hub, pts[k * 20 // 6]], 1.4, WOOD_DARK)
    d.line(pts + pts[:1], fill=WOOD_DARK, width=2.6)
    for yy in (y0 + 0.08, y1 - 0.08):
        stroke(d, [m.at(x1, yy, 16), m.at(0.35, yy, 3)], 2.6, WOOD_DARK)
    box(d, m, x0, y0, x1, y1, 14, 18, WOOD, lw=1.1)
    # the coffins: two side by side and one laid across them
    _coffin(d, m, x0 + 0.05, x1 - 0.05, -0.17, 18, 26, (92, 70, 62))
    _coffin(d, m, x0 + 0.1, x1 - 0.1, 0.17, 18, 26, (104, 80, 66))
    _coffin(d, m, x0 + 0.25, x1 - 0.4, 0.0, 26, 34, (86, 66, 62))
    # the near wheel
    hub = m.at(-1.4, y1 + 0.04, 12)
    pts = [m.at(-1.4 + 12 / 24.5 * math.cos(t), y1 + 0.04, 12 + 12 * math.sin(t)) for t in (2 * math.pi * i / 20 for i in range(20))]
    for k in range(6):
        stroke(d, [hub, pts[k * 20 // 6]], 1.8, ink(WOOD_DARK))
        stroke(d, [hub, pts[k * 20 // 6]], 1.0, WOOD)
    d.line(pts + pts[:1], fill=ink(WOOD_DARK), width=3.6)
    d.line(pts + pts[:1], fill=WOOD, width=2.0)
    cel(d, Ell(hub[0], hub[1], 2.4, 2.4), IRON, sh=None, lw=0.7)
    # the lantern hung from a hook at the shafts' end, near the ground
    lx, ly = m.at(0.2, y1 - 0.08, 7)
    d.line([(lx, ly), (lx, ly - 6)], fill=IRON, width=1.0)
    _lantern(d, g, lx, ly + 1, 1.0)


# -- The gargoyle fountain ----------------------------------------------------------------------------------

@curio("necropolis_fountain", size=(112, 120), anchor=(54, 104), cells=rect(2, 2), lands=("ruins",), many=4,
       glow=dict(period=2600, lo=0.35, hi=0.9),
       lights=[dict(x=0, y=-4, w=80, rgb=(0.45, 1.0, 0.85), a=0.3, mode="pulse")],
       emit=[dict(x=-4, y=-30, sx=2, sy=6, kind="falls", rate=3.0, rgb=(0.66, 0.96, 0.90))])
def necropolis_fountain(d, g, m):
    """A length of broken wall, a stone gargoyle crouched on its top spouting water from its jaws into a cracked
    basin before it; the water faintly lit from within."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 6, 40, 16, 66)
    # the wall along the back, broken off at each end
    x0, x1, y0, y1 = -1.45, 0.45, -1.45, -1.05
    _, lf, rf = box(d, m, x0, y0, x1, y1, 0, 46, STONE, top=STONE_LIT, lw=1.3)
    clipped(d, lf, lambda L: [L.line([m.at(x0, y1, z), m.at(x1, y1, z)], fill=STONE_DARK, width=0.6) for z in (12, 24, 36)] +
            [L.line([m.at(x0 + k * 0.32 + (0.16 if (k + j) % 2 else 0), y1, j * 12), m.at(x0 + k * 0.32 + (0.16 if (k + j) % 2 else 0), y1, j * 12 + 12)],
                    fill=STONE_DARK, width=0.6) for k in range(6) for j in range(4)])
    # the break at each end: notches out of its top
    for (xx, zz) in ((x0, 46), (x1, 46)):
        p = m.at(xx, y1, zz)
        cel(d, Poly([(p[0] - 1, p[1] - 1), (p[0] + 9 * (1 if xx == x0 else -1), p[1] - 1), (p[0], p[1] + 12)]), (60, 64, 80), sh=None, line=False)
    # ivy down its face
    for (u, z, r) in ((-1.2, 40, 5), (-1.0, 30, 4), (0.2, 38, 4)):
        p = m.at(u, y1, z)
        blob(d, [Ell(p[0], p[1], r, r * 0.8), Ell(p[0] + 3, p[1] + 5, r * 0.7, r * 0.6)], IVY, sh=(1.0, 0.8), lw=0.8)
    # the gargoyle crouched on top, its head thrust out over the basin
    gx, gy = m.at(-0.5, -1.25, 46)
    k_ = mix(STONE, STONE_DARK, 0.4)
    for side in (-1, 1):
        cel(d, Poly([(gx + side * 4, gy - 14), (gx + side * 18, gy - 26), (gx + side * 14, gy - 16), (gx + side * 20, gy - 12), (gx + side * 8, gy - 6)]),
            STONE_DARK, sh=None, lw=1.0)
    cel(d, Ell(gx, gy - 8, 9, 8), k_, sh=(2.0, 0.0), lw=1.2)
    for side in (-1, 1):
        cel(d, Limb([(gx + side * 6, gy - 6), (gx + side * 7, gy + 1)], 2.2), k_, sh=None, lw=0.9)
    head = Poly([(gx - 7, gy - 12), (gx + 7, gy - 12), (gx + 6, gy - 2), (gx + 2, gy + 4), (gx - 2, gy + 4), (gx - 6, gy - 2)])
    cel(d, head, k_, sh=(1.4, 0.0), lw=1.1)
    for side in (-1, 1):
        cel(d, Poly([(gx + side * 5, gy - 11), (gx + side * 9, gy - 18), (gx + side * 7, gy - 10)]), k_, sh=None, lw=0.8)
        Ell(gx + side * 3, gy - 7, 1.4, 1.0).draw(d, fill=SOUL)
    cel(d, Ell(gx, gy + 3, 2.6, 1.8), (30, 26, 40), sh=None, lw=0.7)
    # the basin, cracked, its water lit
    bx, by = m.at(-0.5, -0.1)
    basin = drum(d, m, -0.5, -0.1, 0.62, 0, 12, STONE, top=STONE_LIT, lw=1.3)
    water = Ell(bx, by - 12, 14, 7)
    cel(d, water, (60, 120, 120), sh=None, lw=0.9, line_color=STONE_DARK)
    d.line([(bx + 6, by - 4), (bx + 9, by + 2), (bx + 8, by + 6)], fill=(50, 50, 66), width=0.9)
    # the spout from its jaws down into the basin
    spout = [(gx, gy + 3), (gx - 0.5, gy + 12), (bx - 1, by - 12)]
    stroke(d, spout, 2.2, (150, 210, 206))
    Ell(bx - 1, by - 12, 5, 2).draw(d, fill=(190, 240, 230))
    if g is not None:
        glow_shape(g, Ell(bx, by - 12, 12, 6), SOUL_DEEP, 200)
        stroke(g, spout, 2.0, SOUL)
        glow_dot(g, bx, by - 12, 18, SOUL_DEEP)


# -- The barrow door ----------------------------------------------------------------------------------------

@curio("necropolis_barrow", size=(150, 110), anchor=(84, 94), cells=rect(3, 2), lands=("barrows",), many=5,
       glow=dict(period=3200, lo=0.2, hi=1.0),
       lights=[dict(x=0, y=-4, w=90, rgb=(0.55, 1.0, 0.85), a=0.45, mode="pulse")],
       emit=[dict(x=-2, y=-18, sx=5, sy=4, kind="wisps", rate=1.0, rgb=(0.70, 1.0, 0.88))])
def necropolis_barrow(d, g, m):
    """A low barrow of turf, its doorway in its front built of three great stones, two upright and one across, a
    pale ghost-light in its dark rising and falling."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 2, cy + 3, 62, 20, 56)
    mound = [Ell(cx, cy - 8, 58, 20), Ell(cx - 12, cy - 22, 38, 20), Ell(cx + 14, cy - 18, 34, 18), Ell(cx, cy - 30, 26, 12)]
    blob(d, mound, TURF, sh=(10.0, 4.0), tone=shade(TURF, 1.0), lw=1.5)
    for (u, v) in ((-40, -6), (-24, -22), (14, -24), (38, -8), (2, -28)):
        cel(d, Limb([(cx + u, cy + v), (cx + u - 1, cy + v - 5)], [1.2, 0.3]), lit(TURF, 0.3), sh=None, line=False)
    # the doorway: the dark, two uprights and the lintel over them
    dx, dy = m.at(-0.12, 0.12)
    dark = Poly([(dx - 11, dy), (dx - 11, dy - 22), (dx + 11, dy - 22), (dx + 11, dy)])
    cel(d, dark, (16, 20, 30), sh=None, lw=1.0)
    if g is not None:
        glow_shape(g, dark, (90, 200, 170), 170)
        glow_dot(g, dx, dy - 10, 16, GHOST, core=SOUL_PALE)
    for side in (-1, 1):
        cel(d, Poly([(dx + side * 11, dy + 1), (dx + side * 18, dy + 2), (dx + side * 17, dy - 24), (dx + side * 11, dy - 24)]), STONE,
            sh=(2.0, 0.0), tone=STONE_DARK, hi=(1.0, 0), hi_tone=STONE_LIT, lw=1.3)
    lintel = Poly([(dx - 21, dy - 23), (dx + 21, dy - 24), (dx + 20, dy - 32), (dx - 19, dy - 33)])
    cel(d, lintel, STONE, sh=(0.0, -2.0), tone=STONE_LIT, lw=1.4)
    for (u, v) in ((-6, -28), (8, -29)):
        d.line([(dx + u, dy + v), (dx + u + 3, dy + v - 2)], fill=STONE_DARK, width=0.7)


# -- The ruined organ ---------------------------------------------------------------------------------------

PIPES = ((-0.95, 0.04, 74), (-0.8, 0.0, 88), (-0.65, -0.03, 100), (-0.5, -0.05, 108), (-0.35, -0.03, 96), (-0.2, 0.0, 82),
         (-0.05, 0.04, 70))
TIN = (176, 180, 196)


@curio("necropolis_organ", size=(110, 160), anchor=(56, 144), cells=rect(2, 1), lands=(), many=2,
       glow=dict(period=2800, lo=0.3, hi=1.0),
       lights=[dict(x=-8, y=-4, w=90, rgb=(0.5, 1.0, 0.75), a=0.35, mode="pulse")],
       emit=[dict(x=-14, y=-110, sx=20, sy=10, kind="motes", rate=2.0, rgb=(0.62, 1.0, 0.72))])
def necropolis_organ(d, g, m):
    """A pipe organ standing ruined in the open: its case of dark wood, a rank of tin pipes over it, some bent, its
    keys yellowed, ivy grown over it; a green light in its pipes' mouths and ghost-notes drifting off."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 3, cy + 2, 36, 12, 70)
    # the case, and the console out before it
    _, lf, _ = box(d, m, -1.4, -0.42, 0.4, 0.1, 0, 40, WOOD_DARK, lw=1.3)
    clipped(d, lf, lambda L: [L.line([m.at(-1.4 + k * 0.3, 0.1, 2), m.at(-1.4 + k * 0.3, 0.1, 38)], fill=ink(WOOD_DARK), width=0.6) for k in range(1, 6)])
    box(d, m, -1.2, 0.1, 0.2, 0.42, 0, 16, WOOD, lw=1.2)
    tp, _, _ = box(d, m, -1.15, 0.12, 0.15, 0.32, 16, 19, (230, 220, 190), lw=0.9)
    clipped(d, tp, lambda L: [L.line([m.at(-1.15 + k * 0.1, 0.12, 19), m.at(-1.15 + k * 0.1, 0.32, 19)], fill=(30, 26, 30), width=0.9)
                              for k in range(1, 13) if k % 3])
    # the pipes, each a tin cylinder, its mouth a dark slit lit
    for (k, (px, py, h)) in enumerate(PIPES):
        bent = 6.0 if k == 5 else 0.0
        bx, by = m.at(px, py - 0.18, 38)
        r = 4.2 if 2 <= k <= 4 else 3.6
        top = (bx + bent, by - h + 38)
        pipe = Poly([(bx - r, by), (top[0] - r, top[1]), (top[0] + r, top[1]), (bx + r, by)])
        cel(d, pipe, TIN, sh=(r * 0.6, 0.0), hi=(0.8, 0), lw=1.0)
        cel(d, Ell(top[0], top[1], r, r * 0.4), (40, 40, 52), sh=None, lw=0.8, line_color=ink(TIN))
        mouth = Poly([(bx - r * 0.6, by - 10), (bx, by - 14), (bx + r * 0.6, by - 10), (bx + r * 0.6, by - 7), (bx - r * 0.6, by - 7)])
        cel(d, mouth, (24, 30, 36), sh=None, lw=0.6)
        if g is not None:
            glow_shape(g, mouth, (120, 255, 170))
            glow_dot(g, bx, by - 10, 7, (90, 230, 150))
    # ivy over the case and up a pipe
    for (u, v, r) in ((-30, -12, 7), (-22, -24, 5), (24, -18, 6), (20, -6, 5), (-10, -60, 4)):
        blob(d, [Ell(cx + u, cy + v, r, r * 0.8), Ell(cx + u + 4, cy + v + 4, r * 0.6, r * 0.5)], IVY, sh=(1.2, 1.0), lw=0.9)
        Ell(cx + u - 1.5, cy + v - 1.5, r * 0.35, r * 0.25).draw(d, fill=IVY_LIT)
