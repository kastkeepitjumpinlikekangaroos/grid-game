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
from generate_landmarks import band, bez, clip_to, done, mask_of  # noqa: F401
from landmarks_necropolis import BONE, SOUL, SOUL_DEEP, SOUL_PALE, STONE, STONE_DARK, STONE_DEEP  # noqa: F401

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
TURF_LIT = (132, 156, 110)
TURF_SHADE = (66, 84, 76)
STONE_INK = (52, 48, 74)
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

def _cage(d, x, y, w, h, skull=False):
    """An iron gibbet cage hung by its chain from (x, y): a dome of bars over a round floor, the bars lit along their
    left, rust on its floor (a skull sitting on it, in the one whose tenant is long gone)."""
    cy = y + 8
    for k in range(4):
        Ell(x, y + 1 + k * 2, 0.9, 1.2).draw(d, fill=None, outline=IRON, width=0.7)
    # the far half of the floor and the bars behind
    cel(d, Ell(x, cy + h, w, w * 0.32), RUST, sh=(0, -1.0), tone=lit(RUST, 0.5), lw=1.0, line_color=(40, 34, 40))
    if skull:
        sx, sy = x + 1, cy + h - 1
        cel(d, Ell(sx, sy - 3.6, 4.2, 3.8), BONE, sh=(1.1, 0.8), tone=(176, 170, 180), lw=0.7, line_color=(70, 62, 80))
        for e in (-1, 1):
            Ell(sx + e * 1.3, sy - 3.2, 0.9, 1.1).draw(d, fill=(30, 26, 40))
        d.line([(sx - 1.6, sy - 1.0), (sx + 1.6, sy - 1.0)], fill=(70, 62, 80), width=0.6)
    for k in range(5):
        u = (k - 2) / 2.0
        pts = [(x + u * w * 0.4, cy), (x + u * w, cy + h * 0.35), (x + u * w, cy + h)]
        d.line(pts, fill=(36, 34, 46), width=2.0)
        d.line([(px - 0.4, py) for (px, py) in pts], fill=(120, 122, 140), width=0.7)
    d.line(arc_pts(x, cy + h * 0.35, w, w * 0.3, 0, 180, 10), fill=(36, 34, 46), width=1.8)
    d.line(arc_pts(x, cy + h, w, w * 0.32, 0, 180, 10), fill=(36, 34, 46), width=2.0)
    d.line(arc_pts(x, cy + h - 0.6, w - 0.5, w * 0.3, 20, 160, 10), fill=(120, 122, 140), width=0.7)
    cel(d, Ell(x, cy + 1, 2.4, 1.8), IRON, sh=None, lw=0.6)
    return cy + h


BARK = (124, 110, 112)
BARK_LIT = (166, 154, 152)
BARK_DARK = (78, 66, 76)
ROPE = (176, 150, 104)


@curio("necropolis_gallows", size=(150, 190), anchor=(72, 172), cells=rect(1, 1), lands=("deadwood",), many=5, sway=3.0,
       glow=dict(period=1800, lo=0.4, hi=1.0),
       lights=[dict(x=0, y=-2, w=110, rgb=(1.0, 0.7, 0.38), a=0.4, mode="flicker")])
def necropolis_gallows(d, g, m):
    """A dead tree, bare and grey, its limbs out over the way; two iron cages hung from them on chains, an old
    lantern lit inside one and a skull in the other, a frayed rope's end hanging from a low limb (redrawn in the sprite
    quality pass, 2026-12-11: one gnarled mass of bark, lit down its left and dark down its right, ridged, a hollow in
    its trunk, its roots gripping a mound with moss on it)."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 2, 26, 10, 70)
    trunk_pts = [(x, y), (x - 2, y - 40), (x + 3, y - 78), (x, y - 104)]
    limbs = (([(x - 1, y - 62), (x - 30, y - 88), (x - 58, y - 96)], [6.0, 3.8, 1.2]),
             ([(x + 2, y - 74), (x + 30, y - 98), (x + 62, y - 104)], [5.6, 3.6, 1.2]),
             ([(x - 30, y - 88), (x - 38, y - 116), (x - 34, y - 140)], [3.2, 2.0, 0.6]),
             ([(x + 1, y - 102), (x + 8, y - 132), (x + 20, y - 158)], [3.6, 2.2, 0.6]),
             ([(x + 30, y - 98), (x + 42, y - 128), (x + 38, y - 146)], [3.0, 1.8, 0.6]),
             ([(x - 46, y - 92), (x - 64, y - 82)], [1.4, 0.6]),
             ([(x - 3, y - 30), (x - 14, y - 40), (x - 20, y - 39)], [2.2, 1.5, 0.8]))

    def tree(L):
        # roots spread and gripping the ground, the trunk, its limbs: one mass
        for (u, v) in ((-14, 2), (12, 3), (-4, 5), (8, -2)):
            cel(L, Limb([(x, y - 6), (x + u * 0.6, y - 1), (x + u, y + v * 0.5)], [5.0, 3.0, 1.0]), BARK, sh=(1.2, 0.6), tone=BARK_DARK,
                line=False)
        cel(L, Limb(trunk_pts, [11.0, 8.4, 6.6, 4.0]), BARK, sh=(3.4, 0.0), tone=BARK_DARK, hi=(1.6, 0), hi_tone=BARK_LIT, line=False)
        for (pts, ws) in limbs:
            cel(L, Limb(pts, ws), BARK, sh=(ws[0] * 0.5, ws[0] * 0.4), tone=BARK_DARK, hi=(ws[0] * 0.3, ws[0] * 0.3), hi_tone=BARK_LIT,
                line=False)
        # ridges of bark twisting up the trunk
        for (u, k) in ((-4.0, 0.0), (-0.5, 1.0), (3.0, 2.0)):
            L.line([(x + u, y - 4), (x + u - 2 + k, y - 26), (x + u - 2.5, y - 46), (x + u + 1, y - 66), (x + u * 0.6 + 2, y - 86)],
                   fill=BARK_DARK, width=0.9)
        # a hollow in it, dark, its lower lip lit
        Ell(x - 0.5, y - 52, 2.8, 5.0).draw(L, fill=(30, 24, 36))
        L.line(arc_pts(x - 0.5, y - 52, 2.8, 5.0, 20, 160, 6), fill=BARK_LIT, width=0.8)
    done(d, tree, rim=0.8, rim_k=0.6, deep=1.0, deep_k=0.6, lw=1.4, line=(44, 36, 48))
    # moss round its foot
    for (u, v, r) in ((-11, 2.5, 4.5), (9, 3.5, 4.0), (-2, 5.5, 3.5)):
        Ell(x + u, y + v, r, r * 0.55).draw(d, fill=(62, 92, 70), outline=(34, 54, 44), width=0.7)
        Ell(x + u - 0.6, y + v - 0.6, r * 0.55, r * 0.28).draw(d, fill=(118, 150, 92))
    # a frayed rope's end hung from the low limb
    rx_, ry_ = x - 14, y - 40
    stroke(d, [(rx_, ry_), (rx_ - 0.6, ry_ + 10), (rx_ + 0.4, ry_ + 20)], 2.4, (90, 70, 50))
    stroke(d, [(rx_ - 0.4, ry_), (rx_ - 1.0, ry_ + 10), (rx_, ry_ + 20)], 1.2, ROPE)
    for k in (-1.2, 0, 1.2):
        d.line([(rx_ + 0.4, ry_ + 20), (rx_ + 0.4 + k, ry_ + 24)], fill=ROPE, width=0.6)
    # the cages: the one with a skull in it on the left limb, the one with the lantern on the right
    _cage(d, x - 46, y - 92, 10, 24, skull=True)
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
    in her hands; candles left burning on the plinth's corner and a lily laid by them, reeds and a lily pad round her,
    mist on the water at her foot (redrawn in the sprite quality pass, 2026-12-11: her wings in tiers of feathers, her
    robe in folds, the stone lit on her left, moss in her folds)."""
    cx, cy = m.at(-0.5, -0.5)
    # the fen's water round her: dark, its near edge lit, rings out from where she stands
    def water(L):
        cel(L, Ell(cx, cy + 2, 38, 15), FEN, sh=(-6.0, -3.0), tone=mix(FEN, FEN_PALE, 0.3), line=False)
        L.line(arc_pts(cx, cy + 2, 32, 12, 20, 160, 12), fill=FEN_PALE, width=0.9)
        L.line(arc_pts(cx + 2, cy + 3, 24, 8.5, 30, 150, 10), fill=mix(FEN, FEN_PALE, 0.6), width=0.8)
        # a lily pad and its flower, near
        cel(L, Poly(arc_pts(cx - 22, cy + 8, 6.5, 3.0, 30, 350, 10) + [(cx - 22, cy + 8)]), (70, 120, 80), sh=(0, 0.8), tone=(50, 90, 66),
            line=False)
        Ell(cx - 23, cy + 7, 1.6, 1.0).draw(L, fill=(236, 220, 240))
    done(d, water, rim=0, deep=0, lw=1.0, line=(24, 44, 56))
    plinth = Poly([(cx - 26, cy - 2), (cx - 22, cy - 16), (cx + 24, cy - 20), (cx + 28, cy - 6), (cx + 6, cy + 4)])

    def stone_plinth(L):
        cel(L, plinth, STONE, sh=(5.0, 0.0), tone=STONE_DARK, line=False)
        Poly([(cx - 22, cy - 16), (cx + 24, cy - 20), (cx + 22, cy - 15), (cx - 20, cy - 11.5)]).draw(L, fill=STONE_LIT)
        L.line([(cx - 4, cy - 1), (cx - 2, cy - 7), (cx + 2, cy - 9)], fill=STONE_DEEP, width=0.9)
        Ell(cx + 18, cy - 4, 5, 2.4).draw(L, fill=MOSS)
    done(d, stone_plinth, rim=0.8, rim_k=0.6, deep=1.4, deep_k=0.6, lw=1.4, line=STONE_INK)
    px, py = cx + 1, cy - 16
    tilt = 0.12

    # her wings, folded up behind her shoulders: a broad mass each, tiers of feathers down it, the near (left) one lit
    def wing(L, side):
        # from her shoulder up its leading edge to its tip, down its outside, the long feathers' ends scalloped back in
        top = (px + side * 20, py - 62 - 4 * side)
        lead = bez((px + side * 5, py - 34), (px + side * 11, py - 52 - 2 * side), top, 6)
        outer = bez(top, (px + side * 23, py - 46), (px + side * 21, py - 30), 6)[1:]
        ends = []
        for (k, (fx, fy)) in enumerate(((21, -30), (19, -20), (16, -12))):
            nx, ny = ((19, -20), (16, -12), (10, -18))[k]
            ends += arc_pts(px + side * (fx + nx) / 2, py + (fy + ny) / 2, 3.2, 3.2, (-40 if side > 0 else 220), (140 if side > 0 else 40), 5)
        shape = Poly(lead + outer + ends + [(px + side * 8, py - 22)])
        col = STONE_LIT if side < 0 else mix(STONE_LIT, STONE, 0.55)
        cel(L, shape, col, sh=(3.0 * side, 1.2), tone=STONE if side < 0 else STONE_DARK, line=False)
        # the coverts: a scalloped row across the wing, and the long feathers' shafts below it
        L.line(bez((px + side * 8, py - 40), (px + side * 15, py - 36), (px + side * 22, py - 42), 6), fill=STONE_DARK if side < 0 else STONE_DEEP,
               width=0.9)
        for (fx, fy) in ((12, -24), (16, -26), (19, -31)):
            L.line([(px + side * (fx - 2), py - 38), (px + side * fx, py + fy)], fill=STONE if side < 0 else STONE_DARK, width=0.8)
    for side in (1, -1):
        done(d, lambda L, side=side: wing(L, side), rim=0.9, rim_k=0.6, deep=1.2, deep_k=0.6, lw=1.4, line=STONE_INK)

    # her body in its robe, down into the water: folds falling from her shoulders, moss in them
    def body(L):
        robe = Poly([(px - 9, py - 34), (px + 9, py - 36), (px + 13 + tilt * 10, py), (px - 13, py + 2)])
        cel(L, robe, STONE_LIT, sh=(4.0, 0.0), tone=STONE, line=False)
        for (u, w) in ((-6, 0.9), (0, 0.8), (6, 0.9)):
            L.line([(px + u * 0.8, py - 30), (px + u * 1.4 - 1, py - 14), (px + u * 1.5, py)], fill=STONE, width=1.2 * w)
            L.line([(px + u * 0.8 - 1.2, py - 30), (px + u * 1.4 - 2.2, py - 14)], fill=(214, 210, 230), width=0.6)
        # moss in the robe's folds
        for (u, v, r) in ((-10, -6, 3.2), (8, -18, 2.2), (4, -4, 2.6)):
            Ell(px + u, py + v, r, r * 0.6).draw(L, fill=MOSS)
            Ell(px + u - 0.6, py + v - 0.5, r * 0.5, r * 0.3).draw(L, fill=(130, 160, 104))
    done(d, body, rim=1.0, rim_k=0.6, deep=1.4, deep_k=0.6, lw=1.4, line=STONE_INK)

    def head(L):
        # her head bowed, hair gathered in a knot, her arms up and her hands over her face
        cel(L, Ell(px - 1, py - 40, 5.6, 6.0), STONE_LIT, sh=(1.6, 0.0), tone=STONE, line=False)
        cel(L, Ell(px - 2, py - 45.5, 3.0, 2.4), STONE, sh=(1.0, 0), tone=STONE_DARK, line=False)
        for side in (-1, 1):
            cel(L, Limb([(px + side * 8, py - 33), (px + side * 9, py - 24), (px + side * 2.5, py - 34)], [2.9, 2.7, 2.4]),
                STONE_LIT if side < 0 else mix(STONE_LIT, STONE, 0.4), sh=(0.9, 0), tone=STONE, line=False)
        cel(L, Ell(px - 1, py - 37, 5, 3.6), STONE_LIT, sh=(1.2, 0.6), tone=STONE, line=False)
        L.line([(px - 1, py - 40), (px - 1, py - 34)], fill=STONE_DARK, width=0.7)
        L.line([(px - 4, py - 35.5), (px + 2, py - 35.5)], fill=STONE, width=0.6)
        # a dark tear run down from under her hands
        L.line([(px + 1.5, py - 34), (px + 2, py - 29)], fill=STONE_DARK, width=0.8)
    done(d, head, rim=0.6, rim_k=0.6, deep=0.8, deep_k=0.6, lw=1.1, line=STONE_INK)
    # the water lapping round her waist
    d.line(arc_pts(px, py + 1, 15, 4, 0, 180, 10), fill=FEN_PALE, width=1.4)
    # reeds at the water's edge, behind and before her
    for (u, v, h, lean) in ((-30, 0, 20, -3), (-27, 2, 16, -1), (30, -2, 18, 3), (27, 2, 14, 1)):
        x0, y0 = cx + u, cy + v
        stroke(d, [(x0, y0), (x0 + lean, y0 - h)], 1.4, (96, 120, 70))
        cel(d, RRect(x0 + lean - 1.3, y0 - h - 1, x0 + lean + 1.3, y0 - h + 5, 1.2), (120, 80, 52), sh=(0.6, 0), lw=0.6)
    # candles on the plinth's raised corner, and a white lily laid by them
    for (u, v, h) in ((18, -16, 6), (22, -13, 4.5), (14, -11, 5)):
        _candle(d, g, cx + u, cy + v, h)
    lx, ly = cx + 6, cy - 14
    stroke(d, [(lx - 8, ly + 1), (lx + 2, ly - 1)], 1.0, (90, 140, 80))
    cel(d, Poly([(lx + 2, ly - 1), (lx + 6, ly - 4), (lx + 7, ly - 1), (lx + 6, ly + 2)]), (246, 242, 236), sh=(0, 0.8),
        tone=(210, 204, 220), lw=0.6, line_color=(120, 110, 130))
    if g is not None:
        glow_dot(g, cx + 18, cy - 20, 16, (255, 160, 70))


# -- The gravedigger's cart ---------------------------------------------------------------------------------

def _coffin(d, m, x0, x1, yc, z0, z1, col):
    """A coffin lying along x from x0 to x1 about y = yc, z0 to z1: broad at its shoulders, narrow at its feet, its lid
    lit and bevelled, brass handles down its side, a cross of bone on its lid."""
    L_ = x1 - x0
    outline = [(x0, 0.14), (x0 + L_ * 0.72, 0.24), (x1, 0.16), (x1, -0.16), (x0 + L_ * 0.72, -0.24), (x0, -0.14)]
    verts = [(x, yc + y, z) for (x, y) in outline for z in (z0, z1)]

    def lay(L):
        shown = solid(L, m, verts, hull(verts), tones(lit(col, 0.7), col, shade(col, 0.9)), lw=0, inner=0.5)
        tp = Poly([m.at(x, yc + y * 0.72, z1) for (x, y) in outline])
        tp.draw(L, fill=lit(col, 1.0))
        tp.draw(L, fill=None, outline=shade(col, 0.4), width=0.6)
        # brass handles along the near side
        for f in (0.25, 0.55, 0.8):
            hx, hy = m.at(x0 + L_ * f, yc + 0.2, (z0 + z1) / 2)
            Ell(hx, hy, 0.9, 0.7).draw(L, fill=(176, 140, 80))
        a, b = m.at(x0 + L_ * 0.3, yc, z1), m.at(x0 + L_ * 0.45, yc, z1)
        L.line([a, b], fill=BONE, width=1.2)
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        L.line([(c[0] - 3, c[1] + 1.5), (c[0] + 3, c[1] - 1.5)], fill=BONE, width=1.2)
        return shown
    done(d, lay, rim=0.6, rim_k=0.5, deep=0.8, deep_k=0.5, lw=1.2, line=(44, 30, 34))


def _wheel(d, m, x, y, r, col, near):
    """A cart's wheel standing in the plane y (its hub at height r): spokes, a felloe of wood lit along its upper left,
    an iron tyre round it."""
    hub = m.at(x, y, r)
    pts = [m.at(x + r / 24.5 * math.cos(t), y, r + r * math.sin(t)) for t in (2 * math.pi * i / 24 for i in range(24))]
    k = ink(WOOD_DARK)
    for i in range(6):
        stroke(d, [hub, pts[i * 24 // 6]], 2.0 if near else 1.6, k)
        stroke(d, [hub, pts[i * 24 // 6]], 1.0 if near else 0.8, col)
    d.line(pts + pts[:1], fill=k, width=4.0 if near else 3.4)
    d.line(pts + pts[:1], fill=col, width=2.2 if near else 1.8)
    d.line(pts[13:21], fill=lit(col, 0.8), width=0.9)
    cel(d, Ell(hub[0], hub[1], 2.4, 2.4), IRON, sh=(0.8, 0.6), lw=0.7)


@curio("necropolis_digger", size=(150, 120), anchor=(86, 102), cells=rect(3, 1), lands=("cypresses",), many=5,
       glow=dict(period=1600, lo=0.4, hi=1.0),
       lights=[dict(x=0, y=-2, w=100, rgb=(1.0, 0.7, 0.38), a=0.4, mode="flicker")])
def necropolis_digger(d, g, m):
    """A gravedigger's handcart with two coffins on it and a third across them, a wreath of white flowers laid on the
    top one, a lantern hung from the end of its shaft, a spade stuck in a heap of fresh earth behind it and a pick
    leant on the heap (redrawn in the sprite quality pass, 2026-12-11)."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 3, 52, 15, 70)
    x0, x1, y0, y1 = -2.25, -0.55, -0.34, 0.34
    # the spade behind it, stuck in a heap of fresh earth, the pick leant against the heap
    sx, sy = m.at(-2.3, -0.3)

    def heap(L):
        blob(L, [Ell(sx, sy - 2, 10, 4), Ell(sx + 5, sy - 3, 6, 3), Ell(sx - 4, sy - 1, 6, 3)], (104, 84, 64), sh=(2.0, 1.2),
             tone=(74, 60, 52), line=False)
        for (u, v) in ((-5, -3), (2, -4.5), (7, -2.5)):
            Ell(sx + u, sy + v, 1.6, 0.9).draw(L, fill=(134, 110, 84))
    done(d, heap, rim=0, deep=0, lw=1.0, line=(50, 38, 36))

    def spade(L):
        stroke(L, [(sx + 1, sy - 4), (sx - 4, sy - 46)], 2.4, WOOD)
        stroke(L, [(sx + 0.4, sy - 6), (sx - 4.6, sy - 44)], 0.8, lit(WOOD, 0.7))
        stroke(L, [(sx - 8, sy - 46), (sx, sy - 47)], 2.2, WOOD)
        cel(L, Poly([(sx - 3, sy - 2), (sx + 5, sy - 3), (sx + 5, sy - 12), (sx + 1, sy - 14), (sx - 3, sy - 12)]), (150, 152, 166),
            sh=(2.0, 0), tone=IRON, line=False)
    done(d, spade, rim=0, deep=0, lw=0.6, line=(40, 34, 40))
    # the far wheel, the shafts out to the front, the bed
    _wheel(d, m, -1.4, y0 - 0.04, 12, WOOD_DARK, False)
    for yy in (y0 + 0.08, y1 - 0.08):
        done(d, lambda L, yy=yy: (stroke(L, [m.at(x1, yy, 16), m.at(0.35, yy, 3)], 2.6, WOOD),
                                  stroke(L, [m.at(x1, yy, 16.6), m.at(0.35, yy, 3.6)], 0.8, lit(WOOD, 0.6))),
             rim=0, deep=0, lw=0.6, line=(44, 32, 30))

    def bed(L):
        _, lf, _ = box(L, m, x0, y0, x1, y1, 14, 18, WOOD, top=lit(WOOD, 0.6), lw=0, line=False)
        clipped(L, lf, lambda Q: [Q.line([m.at(x0, y1, z), m.at(x1, y1, z)], fill=WOOD_DARK, width=0.6) for z in (16,)])
    done(d, bed, rim=0.6, rim_k=0.5, deep=0.8, deep_k=0.5, lw=1.1, line=(44, 32, 30))
    # the coffins: two side by side and one laid across them, a wreath on the top one
    _coffin(d, m, x0 + 0.05, x1 - 0.05, -0.17, 18, 26, (98, 72, 66))
    _coffin(d, m, x0 + 0.1, x1 - 0.1, 0.17, 18, 26, (176, 152, 124))
    _coffin(d, m, x0 + 0.25, x1 - 0.4, 0.0, 26, 34, (138, 74, 60))
    wx, wy = m.at(x0 + 0.95, 0.02, 34)

    def wreath(L):
        Ell(wx, wy, 6.0, 3.0).draw(L, fill=(64, 108, 70))
        Ell(wx, wy, 3.2, 1.4).draw(L, fill=(0, 0, 0, 0))
        for k in range(7):
            a = math.radians(k * 51 + 10)
            Ell(wx + 4.6 * math.cos(a), wy + 2.2 * math.sin(a), 1.2, 1.0).draw(L, fill=(246, 242, 236))
        Ell(wx + 4.4, wy + 1.6, 1.0, 0.8).draw(L, fill=(200, 60, 70))
    done(d, wreath, rim=0, deep=0, lw=0.8, line=(30, 50, 36))
    # the near wheel
    _wheel(d, m, -1.4, y1 + 0.04, 12, WOOD, True)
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
    basin before it; the water faintly lit from within, coins thrown in it glinting on its floor, ivy down the wall
    (redrawn in the sprite quality pass, 2026-12-11: the wall in courses of stones each lit on its top, the gargoyle a
    crouched beast with its wings half spread, finished whole)."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 6, 40, 16, 66)
    # the wall along the back, broken off at each end
    x0, x1, y0, y1 = -1.45, 0.45, -1.45, -1.05

    def wall(L):
        _, lf, rf = box(L, m, x0, y0, x1, y1, 0, 46, STONE, top=STONE_LIT, lw=0, line=False)
        # courses of stones, each lit along its top, joints staggered
        def courses(Q):
            for j in range(4):
                z = j * 12
                Q.line([m.at(x0, y1, z + 11), m.at(x1, y1, z + 11)], fill=STONE_LIT, width=0.8)
                Q.line([m.at(x0, y1, z + 12), m.at(x1, y1, z + 12)], fill=STONE_DEEP, width=0.8)
                for k in range(6):
                    u = x0 + k * 0.32 + (0.16 if (k + j) % 2 else 0)
                    Q.line([m.at(u, y1, z), m.at(u, y1, z + 12)], fill=STONE_DEEP, width=0.7)
        clipped(L, lf, courses)
        clipped(L, rf, lambda Q: [Q.line([m.at(x1, y0, z), m.at(x1, y1, z)], fill=STONE_DEEP, width=0.7) for z in (12, 24, 36)])
        # the damp up its foot
        clipped(L, lf, lambda Q: Poly([m.at(x0, y1, 0), m.at(x1, y1, 0), m.at(x1, y1, 7), m.at(x0, y1, 5)]).draw(Q, fill=shade(STONE, 0.6)))
    done(d, wall, rim=1.0, rim_k=0.6, deep=1.4, deep_k=0.6, lw=1.5, line=STONE_INK)
    # the break at each end: notches out of its top
    for (xx, zz) in ((x0, 46), (x1, 46)):
        p = m.at(xx, y1, zz)
        cel(d, Poly([(p[0] - 1, p[1] - 1), (p[0] + 9 * (1 if xx == x0 else -1), p[1] - 1), (p[0], p[1] + 12)]), (60, 64, 80), sh=None, line=False)
    # ivy down its face, leaves lit on their upper left
    for (u, z, r) in ((-1.2, 40, 5), (-1.0, 30, 4), (-1.1, 20, 3.4), (0.2, 38, 4), (0.25, 28, 3.2)):
        p = m.at(u, y1, z)
        blob(d, [Ell(p[0], p[1], r, r * 0.8), Ell(p[0] + 3, p[1] + 5, r * 0.7, r * 0.6)], IVY, sh=(1.0, 0.8), lw=0.8,
             line_color=(30, 60, 40))
        Ell(p[0] - r * 0.3, p[1] - r * 0.3, r * 0.4, r * 0.3).draw(d, fill=IVY_LIT)
    # the gargoyle crouched on top, its wings half spread, its head thrust out over the basin
    gx, gy = m.at(-0.5, -1.25, 46)
    k_ = mix(STONE, STONE_DARK, 0.3)

    def beast(L):
        for side in (-1, 1):
            wing = Poly([(gx + side * 4, gy - 14), (gx + side * 14, gy - 24), (gx + side * 18, gy - 26), (gx + side * 16, gy - 20),
                         (gx + side * 20, gy - 16), (gx + side * 16, gy - 13), (gx + side * 17, gy - 9), (gx + side * 8, gy - 6)])
            cel(L, wing, STONE_DARK if side > 0 else k_, sh=(1.4 * side, 0.6), tone=STONE_DEEP, line=False)
            L.line([(gx + side * 5, gy - 13), (gx + side * 16, gy - 22)], fill=STONE_DEEP, width=0.7)
        cel(L, Ell(gx, gy - 8, 9, 8), k_, sh=(2.4, 0.6), tone=STONE_DARK, hi=(1.2, 1.0), hi_tone=STONE_LIT, line=False)
        for side in (-1, 1):
            cel(L, Limb([(gx + side * 6, gy - 6), (gx + side * 7, gy + 1)], 2.4), k_, sh=(0.8, 0), tone=STONE_DARK, line=False)
            for c in (-1, 0, 1):
                L.line([(gx + side * 7 + c, gy + 1), (gx + side * 7 + c * 1.4, gy + 3)], fill=STONE_DEEP, width=0.6)
    done(d, beast, rim=0.8, rim_k=0.6, deep=1.0, deep_k=0.6, lw=1.3, line=STONE_INK)

    def face(L):
        head = Poly([(gx - 7, gy - 12), (gx + 7, gy - 12), (gx + 6, gy - 2), (gx + 2, gy + 4), (gx - 2, gy + 4), (gx - 6, gy - 2)])
        cel(L, head, k_, sh=(1.8, 0.0), tone=STONE_DARK, hi=(1.0, 0.8), hi_tone=STONE_LIT, line=False)
        for side in (-1, 1):
            cel(L, Poly([(gx + side * 5, gy - 11), (gx + side * 9, gy - 18), (gx + side * 7, gy - 10)]), k_, sh=None, line=False)
            Ell(gx + side * 3, gy - 7, 1.6, 1.1).draw(L, fill=SOUL)
        L.line([(gx - 5, gy - 9.5), (gx - 1, gy - 8)], fill=STONE_DEEP, width=0.8)
        L.line([(gx + 5, gy - 9.5), (gx + 1, gy - 8)], fill=STONE_DEEP, width=0.8)
        cel(L, Ell(gx, gy + 3, 2.6, 1.8), (30, 26, 40), sh=None, line=False)
        for side in (-1, 1):
            Poly([(gx + side * 2.2, gy + 1.6), (gx + side * 1.4, gy + 3.6), (gx + side * 0.8, gy + 1.8)]).draw(L, fill=STONE_LIT)
    done(d, face, rim=0, deep=0, lw=1.2, line=STONE_INK)
    # the basin, cracked, moss at its foot, its water lit and coins on its floor
    bx, by = m.at(-0.5, -0.1)
    done(d, lambda L: drum(L, m, -0.5, -0.1, 0.62, 0, 12, STONE, top=STONE_LIT, lw=0), rim=1.0, rim_k=0.6, deep=1.2, deep_k=0.6,
         lw=1.4, line=STONE_INK)
    water = Ell(bx, by - 12, 14, 7)
    cel(d, water, (56, 116, 118), sh=(-3.0, -1.5), tone=(84, 150, 146), lw=0.9, line_color=STONE_DARK)
    for (u, v) in ((-6, -1), (4, 2), (-1, 3), (7, -2)):
        Ell(bx + u, by - 12 + v, 1.4, 0.8).draw(d, fill=(226, 190, 96))
        d.point((bx + u - 0.6, by - 12 + v - 0.3), fill=(255, 246, 200))
    d.line([(bx + 6, by - 4), (bx + 9, by + 2), (bx + 8, by + 6)], fill=(50, 50, 66), width=0.9)
    d.line([(bx + 6.6, by - 3.6), (bx + 9.6, by + 2.2)], fill=STONE_LIT, width=0.5)
    for (u, r) in ((-12, 3.2), (-4, 2.6), (10, 2.8)):
        Ell(bx + u, by + 4 - abs(u) * 0.12, r, r * 0.55).draw(d, fill=MOSS, outline=(40, 60, 46), width=0.6)
    # the spout from its jaws down into the basin, splashing
    spout = [(gx, gy + 3), (gx - 0.5, gy + 12), (bx - 1, by - 12)]
    stroke(d, spout, 2.6, (120, 190, 190))
    stroke(d, spout, 1.2, (200, 246, 240))
    Ell(bx - 1, by - 12, 5, 2).draw(d, fill=(190, 240, 230))
    for (u, v) in ((-4, -3), (3, -4), (-6, -1), (5, -1.5)):
        Ell(bx - 1 + u, by - 12 + v, 0.8, 0.8).draw(d, fill=(214, 250, 244))
    if g is not None:
        glow_shape(g, Ell(bx, by - 12, 12, 6), SOUL_DEEP, 200)
        stroke(g, spout, 2.0, SOUL)
        glow_dot(g, bx, by - 12, 18, SOUL_DEEP)
        for side in (-1, 1):
            Ell(gx + side * 3, gy - 7, 1.2, 0.9).draw(g, fill=SOUL + (255,))


# -- The barrow door ----------------------------------------------------------------------------------------

@curio("necropolis_barrow", size=(150, 110), anchor=(84, 94), cells=rect(3, 2), lands=("barrows",), many=5,
       glow=dict(period=3200, lo=0.2, hi=1.0),
       lights=[dict(x=0, y=-4, w=90, rgb=(0.55, 1.0, 0.85), a=0.45, mode="pulse")],
       emit=[dict(x=-2, y=-18, sx=5, sy=4, kind="wisps", rate=1.0, rgb=(0.70, 1.0, 0.88))])
def necropolis_barrow(d, g, m):
    """A long barrow of turf, grass on its crest and a kerb of old stones round its foot, its doorway in its front built
    of three great stones (two uprights and a capstone carved with spirals), a pale ghost-light in its dark rising and
    falling, a skull looking out of it and bones on the threshold (redrawn in the sprite quality pass, 2026-12-11)."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 2, cy + 3, 62, 20, 56)
    mound = [Ell(cx, cy - 8, 58, 20), Ell(cx - 12, cy - 22, 38, 20), Ell(cx + 14, cy - 18, 34, 18), Ell(cx, cy - 30, 26, 12)]

    def turf(L):
        blob(L, mound, TURF, sh=(16.0, 8.0), tone=TURF_SHADE, line=False)
        # the crest lit where the moon is on it
        mk, hl = L.sub(), L.sub()
        for s_ in mound:
            s_.draw(mk, fill=(255, 255, 255))
        Ell(cx - 10, cy - 24, 46, 16).draw(hl, fill=mix(TURF, TURF_LIT, 0.5))
        for (u, v, rx, ry) in ((-18, -32, 24, 8), (0, -36, 16, 5), (-38, -18, 10, 6)):
            Ell(cx + u, cy + v, rx, ry).draw(hl, fill=TURF_LIT)
        L.merge(hl, clip=mk)
        # tufts of long grass along the crest and the flanks, each a few blades
        for (u, v, k) in ((-40, -10, 1.0), (-30, -26, 1.1), (-14, -33, 0.8), (6, -34, 0.7), (22, -28, 1.0), (40, -14, 1.0),
                          (-48, -2, 0.9), (30, -6, 0.8), (-22, -16, 0.8)):
            for (du, h, lean) in ((-2.2, 6.5, -1.6), (0, 8.5, 0.4), (2.2, 6, 1.8)):
                L.line([(cx + u + du, cy + v), (cx + u + du + lean * k, cy + v - h * k)], fill=TURF_LIT if du < 1 else TURF_SHADE, width=1.1)
    done(d, turf, rim=1.6, rim_k=0.7, deep=2.4, deep_k=0.8, lw=1.6, line=(40, 56, 44))
    # the kerb: old stones standing round the barrow's foot, each lit on its left
    for (a, h) in ((168, 9), (150, 11), (132, 8), (55, 9), (36, 12), (16, 8)):
        ar = math.radians(a)
        kx, ky = cx + 55 * math.cos(ar), cy - 8 + 19 * math.sin(ar)

        def kerb(L, kx=kx, ky=ky, h=h):
            Poly([(kx - 4.5, ky + 1.5), (kx - 4, ky - h), (kx - 1, ky - h - 2), (kx + 4, ky - h + 1), (kx + 4.5, ky + 2)]).draw(L, fill=STONE)
            Poly([(kx + 0.5, ky + 2), (kx + 1, ky - h - 1.5), (kx + 4, ky - h + 1), (kx + 4.5, ky + 2)]).draw(L, fill=STONE_DARK)
            L.line([(kx - 3.2, ky), (kx - 3, ky - h + 0.5)], fill=STONE_LIT, width=1.0)
        done(d, kerb, rim=0, deep=0, lw=1.1, line=STONE_INK)
    # the doorway: the dark, two uprights and the capstone over them
    dx, dy = m.at(-0.12, 0.12)
    dark = Poly([(dx - 11, dy), (dx - 11, dy - 22), (dx + 11, dy - 22), (dx + 11, dy)])
    dark.draw(d, fill=(14, 18, 28))
    # a passage going back into it: its floor a step down, its walls' stones dim in the ghost-light
    Poly([(dx - 11, dy), (dx - 6, dy - 8), (dx + 6, dy - 8), (dx + 11, dy)]).draw(d, fill=(30, 40, 50))
    Poly([(dx - 6, dy - 8), (dx - 6, dy - 18), (dx + 6, dy - 18), (dx + 6, dy - 8)]).draw(d, fill=(10, 14, 22))
    # a skull looking out of the dark, lit from within the barrow
    sx, sy = dx + 1, dy - 6

    def skull(L):
        cel(L, Ell(sx, sy - 4, 3.8, 3.5), (150, 190, 176), sh=(1.2, 0.8), tone=(96, 130, 126), line=False)
        cel(L, Poly([(sx - 2.4, sy - 2), (sx + 2.4, sy - 2), (sx + 1.9, sy + 0.6), (sx - 1.9, sy + 0.6)]), (150, 190, 176), sh=None, line=False)
        for e in (-1, 1):
            Ell(sx + e * 1.5, sy - 3.6, 1.1, 1.3).draw(L, fill=(10, 14, 22))
    done(d, skull, rim=0, deep=0, lw=0.8, line=(24, 40, 44))
    if g is not None:
        glow_shape(g, dark, (90, 200, 170), 170)
        glow_dot(g, dx, dy - 10, 16, GHOST, core=SOUL_PALE)
        for e in (-1, 1):
            Ell(sx + e * 1.5, sy - 3.6, 0.8, 0.9).draw(g, fill=GHOST + (255,))

    def door(L):
        for side in (-1, 1):
            up = Poly([(dx + side * 11, dy + 1), (dx + side * 18, dy + 2), (dx + side * 17, dy - 24), (dx + side * 11, dy - 24)])
            cel(L, up, STONE if side < 0 else STONE_DARK, sh=(2.4, 0.0), tone=STONE_DARK if side < 0 else STONE_DEEP, hi=(1.2, 0),
                hi_tone=STONE_LIT, line=False)
            L.line([(dx + side * 14, dy - 6), (dx + side * 15.5, dy - 12)], fill=STONE_DEEP, width=0.8)
        lintel = Poly([(dx - 21, dy - 23), (dx + 21, dy - 24), (dx + 20, dy - 32), (dx - 19, dy - 33)])
        cel(L, lintel, STONE, sh=(0.0, -2.4), tone=STONE_LIT, line=False)
        Poly([(dx - 21, dy - 23), (dx + 21, dy - 24), (dx + 21, dy - 25.5), (dx - 21, dy - 24.5)]).draw(L, fill=STONE_DARK)
        # spirals cut in the capstone
        for (u, r) in ((-9, 3.2), (0, 3.6), (9, 3.2)):
            L.line(arc_pts(dx + u, dy - 28.5, r, r * 0.62, 200, 520, 14), fill=STONE_DEEP, width=0.9)
            L.line(arc_pts(dx + u, dy - 28.5, r * 0.45, r * 0.3, 200, 470, 8), fill=STONE_DEEP, width=0.8)
    done(d, door, rim=1.0, rim_k=0.6, deep=1.2, deep_k=0.6, lw=1.4, line=STONE_INK)
    # bones on the threshold: a thigh bone and a jaw
    bx, by = dx + 4, dy + 3
    done(d, lambda L: (cel(L, Limb([(bx - 8, by + 1), (bx + 3, by - 1)], [1.3, 1.3], cap=True, cap0=True), BONE, sh=(0, 0.6),
                           tone=(176, 170, 180), line=False),
                       Ell(bx - 8, by + 1, 1.9, 1.6).draw(L, fill=BONE), Ell(bx + 3, by - 1, 1.9, 1.6).draw(L, fill=BONE),
                       L.line([(bx + 7, by + 2), (bx + 9, by - 0.5), (bx + 12, by + 1.5)], fill=BONE, width=1.4)),
         rim=0, deep=0, lw=0.8, line=(70, 62, 80))


# -- The ruined organ ---------------------------------------------------------------------------------------

PIPES = ((-0.95, 0.04, 74), (-0.8, 0.0, 88), (-0.65, -0.03, 100), (-0.5, -0.05, 108), (-0.35, -0.03, 96), (-0.2, 0.0, 82),
         (-0.05, 0.04, 70))
TIN = (176, 180, 196)
GILT = (196, 160, 84)


@curio("necropolis_organ", size=(110, 160), anchor=(56, 144), cells=rect(2, 1), lands=(), many=2,
       glow=dict(period=2800, lo=0.3, hi=1.0),
       lights=[dict(x=-8, y=-4, w=90, rgb=(0.5, 1.0, 0.75), a=0.35, mode="pulse")],
       emit=[dict(x=-14, y=-110, sx=20, sy=10, kind="motes", rate=2.0, rgb=(0.62, 1.0, 0.72))])
def necropolis_organ(d, g, m):
    """A pipe organ standing ruined in the open: its case of dark wood panelled and trimmed in tarnished gilt, a rank of
    tin pipes over it (one bent over), its keys yellowed, a candelabra still burning on its music desk and pages of
    music blown about its foot, ivy grown over it; a green light in its pipes' mouths and ghost-notes drifting off
    (redrawn in the sprite quality pass, 2026-12-11)."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 3, cy + 2, 36, 12, 70)
    # the case, and the console out before it
    def case(L):
        _, lf, _ = box(L, m, -1.4, -0.42, 0.4, 0.1, 0, 40, WOOD_DARK, top=lit(WOOD_DARK, 0.5), lw=0, line=False)
        def panels(Q):
            for k in range(1, 6):
                Q.line([m.at(-1.4 + k * 0.3, 0.1, 3), m.at(-1.4 + k * 0.3, 0.1, 37)], fill=ink(WOOD_DARK), width=0.7)
                Q.line([m.at(-1.4 + k * 0.3 + 0.03, 0.1, 3), m.at(-1.4 + k * 0.3 + 0.03, 0.1, 37)], fill=lit(WOOD_DARK, 0.6), width=0.5)
            Q.line([m.at(-1.4, 0.1, 36), m.at(0.4, 0.1, 36)], fill=GILT, width=1.2)
            Q.line([m.at(-1.4, 0.1, 4), m.at(0.4, 0.1, 4)], fill=GILT, width=1.0)
        clipped(L, lf, panels)
    done(d, case, rim=0.8, rim_k=0.6, deep=1.2, deep_k=0.6, lw=1.4, line=(34, 24, 26))

    def console(L):
        box(L, m, -1.2, 0.1, 0.2, 0.42, 0, 16, WOOD, top=lit(WOOD, 0.5), lw=0, line=False)
        tp, _, _ = box(L, m, -1.15, 0.12, 0.15, 0.32, 16, 19, (230, 216, 178), lw=0, line=False)
        clipped(L, tp, lambda Q: [Q.line([m.at(-1.15 + k * 0.1, 0.12, 19), m.at(-1.15 + k * 0.1, 0.32, 19)], fill=(30, 26, 30), width=0.9)
                                  for k in range(1, 13) if k % 3])
        L.line([m.at(-1.2, 0.42, 15), m.at(0.2, 0.42, 15)], fill=GILT, width=1.0)
    done(d, console, rim=0.6, rim_k=0.5, deep=0.8, deep_k=0.5, lw=1.2, line=(34, 24, 26))
    # the pipes, each a tin cylinder lit down its left, its mouth a dark slit lit green
    for (k, (px, py, h)) in enumerate(PIPES):
        bent = 6.0 if k == 5 else 0.0
        bx, by = m.at(px, py - 0.18, 38)
        r = 4.2 if 2 <= k <= 4 else 3.6
        top = (bx + bent, by - h + 38)

        def pipe(L, bx=bx, by=by, r=r, top=top):
            body = Poly([(bx - r, by), (top[0] - r, top[1]), (top[0] + r, top[1]), (bx + r, by)])
            cel(L, body, TIN, sh=(r * 0.7, 0.0), tone=(126, 128, 150), hi=(r * 0.35, 0), hi_tone=(232, 234, 244), line=False)
            Ell(top[0], top[1], r, r * 0.4).draw(L, fill=(40, 40, 52))
            L.line([(bx - r, by - 3), (bx + r, by - 3)], fill=(126, 128, 150), width=0.8)
        done(d, pipe, rim=0, deep=0, lw=1.0, line=(58, 58, 74))
        mouth = Poly([(bx - r * 0.6, by - 10), (bx, by - 14), (bx + r * 0.6, by - 10), (bx + r * 0.6, by - 7), (bx - r * 0.6, by - 7)])
        cel(d, mouth, (24, 30, 36), sh=None, lw=0.6)
        if g is not None:
            glow_shape(g, mouth, (120, 255, 170))
            glow_dot(g, bx, by - 10, 7, (90, 230, 150))
    # the candelabra on the music desk, three candles burning
    kx, ky = m.at(-0.95, 0.2, 19)
    stroke(d, [(kx, ky), (kx, ky - 6)], 1.2, GILT)
    stroke(d, [(kx - 4, ky - 6), (kx + 4, ky - 6)], 1.2, GILT)
    for u in (-4, 0, 4):
        _candle(d, g, kx + u, ky - 6.5 - (1.5 if u == 0 else 0), 3.2)
    # pages of music blown about its foot
    for (u, v, a) in ((-30, 6, -0.3), (20, 7, 0.4), (-6, 10, 0.1)):
        px_, py_ = cx + u, cy + v
        ca, sa = math.cos(a), math.sin(a)
        corners = [(-4, -2.4), (4, -2.4), (4, 2.4), (-4, 2.4)]
        page = Poly([(px_ + x_ * ca - y_ * sa, py_ + (x_ * sa + y_ * ca) * 0.55) for (x_, y_) in corners])
        cel(d, page, (234, 226, 204), sh=(0, 0.5), tone=(200, 190, 176), lw=0.6, line_color=(110, 100, 96))
        for j in (-1, 0, 1):
            d.line([(px_ - 3 * ca, py_ + j * 1.0 - 3 * sa * 0.55), (px_ + 3 * ca, py_ + j * 1.0 + 3 * sa * 0.55)], fill=(150, 140, 130), width=0.4)
    # ivy over the case and up a pipe
    for (u, v, r) in ((-30, -12, 7), (-22, -24, 5), (24, -18, 6), (20, -6, 5), (-10, -60, 4)):
        blob(d, [Ell(cx + u, cy + v, r, r * 0.8), Ell(cx + u + 4, cy + v + 4, r * 0.6, r * 0.5)], IVY, sh=(1.2, 1.0), lw=0.9,
             line_color=(30, 60, 40))
        Ell(cx + u - 1.5, cy + v - 1.5, r * 0.35, r * 0.25).draw(d, fill=IVY_LIT)
