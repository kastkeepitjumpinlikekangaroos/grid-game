"""The Dunes' curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Dunes is
desert at noon: what stands in its sand is the old kings' wreckage, or the nomads' gear.

- **The colossus's hand**, in the ruin field: a great stone hand lying half buried, its fist round a broken sceptre,
  sand blowing off it.
- **The nomad's tent**, on the sand sea: a striped tent, its awning out on poles and a pennant over it, leaning with
  the wind; rugs and a water jar before it.
- **The beast's skull**, in the boneyard: a great horned skull bleached in the sand, sand in its eye sockets and
  blowing out of them.
- **The noria**, at the oases: a water wheel turning on its frame (four frames of an eighth of a turn), jars on its
  rim tipping into a trough, water spilling.
- **The wind pump**, on the mesas: a many-bladed wheel on a timber derrick turning (four frames), a trough at its
  foot.
- **The sand yacht**, anywhere: a land boat on three wheels run into a drift, its patched sail flapping."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from landmarks_dunes import GOLD, GOLD_LIT, GOLD_SHADE, GRANITE, LAPIS, SAND, SAND_LIT, SAND_SHADE

STONE = (232, 220, 198)          # the colossus's limestone, weathered
STONE_SHADE = (190, 170, 146)
DRIFT = (240, 204, 132)          # sand heaped against things, a little paler than the dunes
DRIFT_LIT = (250, 224, 164)
BONE = (244, 236, 214)
BONE_SHADE = (206, 190, 160)
HORN = (196, 176, 140)
CLOTH_RED = (196, 64, 52)
CLOTH_CREAM = (244, 230, 196)
CLOTH_INDIGO = (64, 74, 140)
WOOD = (150, 104, 62)
WOOD_DARK = (104, 70, 44)
WOOD_PALE = (196, 156, 104)
CLAY = (200, 112, 70)
WATER = (84, 170, 210)
WATER_PALE = (180, 228, 244)
SAIL = (240, 228, 200)
PATCH = (204, 150, 96)
IRON = (96, 96, 108)


def _drift(d, parts):
    """Sand heaped over something: one mass, lit along its top."""
    blob(d, parts, DRIFT, sh=(0.0, -2.0), tone=DRIFT_LIT, lw=1.0, line_color=mix(ink(DRIFT), DRIFT, 0.3))


# -- The colossus's hand ------------------------------------------------------------------------------------

@curio("dunes_hand", size=(130, 96), anchor=(76, 80), cells=rect(3, 2), lands=("ruinfield",), many=5,
       emit=[dict(x=-12, y=-40, sx=20, sy=6, kind="motes", rate=2.0, rgb=(0.95, 0.85, 0.6))])
def dunes_hand(d, g, m):
    """A stone hand the size of a cart lying on its side half buried, its wrist gone into a drift: its fist closed
    round the shaft of a sceptre, broken off behind it, the sceptre's gilt head lying in the sand before it."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 50, 18, 56)
    # the sceptre's broken end, behind the fist
    stroke(d, [(cx - 6, cy - 16), (cx - 36, cy - 30)], 6.0, ink(GOLD_SHADE))
    stroke(d, [(cx - 6, cy - 16), (cx - 36, cy - 30)], 4.0, GOLD_SHADE)
    cel(d, Poly([(cx - 34, cy - 33), (cx - 40, cy - 31), (cx - 37, cy - 28), (cx - 41, cy - 26), (cx - 35, cy - 26)]), GOLD_SHADE,
        sh=None, lw=0.9)
    # the forearm going back into its drift, then the back of the hand
    arm = Limb([(cx + 6, cy - 20), (cx + 26, cy - 22), (cx + 40, cy - 18)], [15, 14, 13])
    cel(d, arm, STONE, sh=(0.0, -4.0), tone=STONE_SHADE, lw=1.4)
    back = Poly([(cx - 22, cy - 8), (cx - 24, cy - 24), (cx - 16, cy - 36), (cx + 2, cy - 38), (cx + 14, cy - 30), (cx + 14, cy - 8),
                 (cx + 2, cy + 2), (cx - 14, cy + 2)])
    cel(d, back, STONE, sh=(0.0, -5.0), tone=STONE_SHADE, hi=(1.4, 0), lw=1.4)
    # the four fingers curled round the shaft, their knuckles toward us, a row of rounded rolls
    for (k, (u, v)) in enumerate(((-20, -26), (-21, -18), (-20, -10), (-17, -3))):
        roll = RRect(cx + u - 7, cy + v - 4.5, cx + u + 9, cy + v + 4.2, 4.0)
        cel(d, roll, STONE, sh=(0.0, -2.0), tone=STONE_SHADE, lw=1.1)
        d.line([(cx + u + 3, cy + v - 3.5), (cx + u + 3, cy + v + 3.5)], fill=STONE_SHADE, width=0.8)
    # the thumb, wrapped over the fingers
    cel(d, Limb([(cx + 6, cy - 30), (cx - 6, cy - 36), (cx - 16, cy - 32)], [6.0, 5.0, 4.4]), STONE, sh=(0.0, -2.0),
        tone=STONE_SHADE, hi=(0.8, 0), lw=1.2)
    # the sceptre's shaft out of the fist toward us, and its head lying in the sand
    stroke(d, [(cx - 18, cy + 4), (cx - 30, cy + 10)], 6.0, ink(GOLD))
    stroke(d, [(cx - 18, cy + 4), (cx - 30, cy + 10)], 4.0, GOLD)
    hx, hy = cx - 36, cy + 12
    cel(d, Poly([(hx + 4, hy - 4), (hx - 4, hy - 12), (hx - 12, hy - 10), (hx - 8, hy - 3)]), GOLD, sh=(1.0, 0), lw=1.0)
    cel(d, Poly([(hx + 4, hy + 2), (hx - 4, hy + 8), (hx - 12, hy + 6), (hx - 8, hy)]), GOLD_SHADE, sh=None, lw=1.0)
    cel(d, Ell(hx, hy, 6.5, 6.0), GOLD, sh=(2.0, 0.0), hi=(1.0, 0), hi_tone=GOLD_LIT, lw=1.1)
    cel(d, Ell(hx - 1, hy - 0.5, 2.6, 2.4), LAPIS, sh=None, lw=0.7)
    # cracks in the stone, and the drift over its wrist and along its foot
    d.line([(cx - 4, cy - 34), (cx + 2, cy - 24), (cx - 2, cy - 14)], fill=STONE_SHADE, width=0.9)
    d.line([(cx + 22, cy - 30), (cx + 26, cy - 20)], fill=STONE_SHADE, width=0.9)
    _drift(d, [Ell(cx + 40, cy - 14, 18, 14), Ell(cx + 30, cy - 4, 18, 7), Ell(cx + 2, cy + 6, 22, 5), Ell(cx + 46, cy - 2, 10, 6)])


# -- The nomad's tent ---------------------------------------------------------------------------------------

def _stripes(L, poly_pts_fn, n, cols):
    """Stripes across a cloth, each a band between two of `n + 1` lines (poly_pts_fn(t0, t1) gives a band's points)."""
    for i in range(n):
        L.polygon(poly_pts_fn(i / n, (i + 1) / n), fill=cols[i % len(cols)])


@curio("dunes_tent", size=(144, 120), anchor=(80, 104), cells=rect(3, 2), lands=("sandsea",), many=5, sway=3.0)
def dunes_tent(d, g, m):
    """A nomad's tent of striped cloth, low and long, its front awning stretched out on two poles, a pennant on its
    tallest pole; before it a rug laid on the sand, a cushion and a clay water jar."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 54, 20, 56)
    xa, xb, ya, ym, z, ridge = -2.4, 0.4, -1.45, -0.95, 14, 34

    # the back slope and the tent's dark inside under the awning
    back = Poly([m.at(xa, ya, z - 6), m.at(xb, ya, z - 6), m.at(xb, ym, ridge), m.at(xa, ym, ridge)])
    cel(d, back, shade(CLOTH_CREAM, 0.6), sh=None, lw=1.3)
    inside = Poly([m.at(xa + 0.15, ym, 0), m.at(xb - 0.15, ym, 0), m.at(xb - 0.15, ym, ridge - 2), m.at(xa + 0.15, ym, ridge - 2)])
    cel(d, inside, (70, 46, 50), sh=None, lw=1.0)
    # its end wall on the right, then the awning: a sheet from the ridge out over the front to two poles
    end = Poly([m.at(xb, ya, z - 6), m.at(xb, ym, ridge), m.at(xb, ym, 0), m.at(xb, ya, 0)])
    cel(d, end, shade(CLOTH_RED, 0.6), sh=None, lw=1.2)
    yf, zf = 0.15, 22
    for xx in (xa + 0.25, xb - 0.25):
        stroke(d, [m.at(xx, yf, 0), m.at(xx, yf, zf + 1)], 2.4, WOOD_DARK)
    awn = [m.at(xa, ym, ridge), m.at(xb, ym, ridge), m.at(xb, yf, zf), m.at(xa, yf, zf)]
    sheet = Poly(awn)

    def band(t0, t1):
        a0 = (awn[0][0] + (awn[1][0] - awn[0][0]) * t0, awn[0][1] + (awn[1][1] - awn[0][1]) * t0)
        a1 = (awn[0][0] + (awn[1][0] - awn[0][0]) * t1, awn[0][1] + (awn[1][1] - awn[0][1]) * t1)
        b0 = (awn[3][0] + (awn[2][0] - awn[3][0]) * t0, awn[3][1] + (awn[2][1] - awn[3][1]) * t0)
        b1 = (awn[3][0] + (awn[2][0] - awn[3][0]) * t1, awn[3][1] + (awn[2][1] - awn[3][1]) * t1)
        return [a0, a1, b1, b0]
    sheet.draw(d, fill=CLOTH_CREAM)
    clipped(d, sheet, lambda L: _stripes(L, band, 7, (CLOTH_RED, CLOTH_CREAM, CLOTH_INDIGO, CLOTH_CREAM)))
    sheet.draw(d, fill=None, outline=ink(CLOTH_RED), width=1.4)
    # its scalloped front edge
    for i in range(7):
        t = (i + 0.5) / 7
        p = (awn[3][0] + (awn[2][0] - awn[3][0]) * t, awn[3][1] + (awn[2][1] - awn[3][1]) * t)
        Poly(arc_pts(p[0], p[1], 5.6, 3.6, 0, 180, 6)).draw(d, fill=CLOTH_RED if i % 2 == 0 else CLOTH_INDIGO,
                                                              outline=ink(CLOTH_RED), width=0.8)
    # guy ropes from the poles' heads
    for (xx, dx) in ((xa + 0.25, -0.35), (xb - 0.25, 0.35)):
        d.line([m.at(xx, yf, zf + 1), m.at(xx + dx, yf + 0.35, 0)], fill=WOOD_DARK, width=0.7)
    # the tall pole through the ridge and its pennant
    px, py = m.at(xb - 0.4, ym, ridge)
    stroke(d, [(px, py), (px, py - 30)], 2.0, WOOD_DARK)
    cel(d, Poly([(px, py - 30), (px + 16, py - 27), (px + 11, py - 24.5), (px + 17, py - 22), (px, py - 21)]), CLOTH_RED, sh=None,
        lw=0.9)
    # the rug before it, a cushion and the water jar
    rug = Poly([m.at(-1.9, 0.12), m.at(-0.6, 0.12), m.at(-0.6, 0.45), m.at(-1.9, 0.45)])
    cel(d, rug, (170, 52, 56), sh=None, lw=1.0)
    clipped(d, rug, lambda L: [Poly([m.at(-1.8, 0.18), m.at(-0.7, 0.18), m.at(-0.7, 0.39), m.at(-1.8, 0.39)]).draw(L, fill=None,
                                                                                                                 outline=GOLD, width=1.2),
                               Poly([m.at(-1.35, 0.22), m.at(-1.15, 0.22), m.at(-1.15, 0.35), m.at(-1.35, 0.35)]).draw(L, fill=CLOTH_INDIGO)])
    ux, uy = m.at(-0.85, 0.28, 3)
    cel(d, Ell(ux, uy, 6, 3.4), CLOTH_INDIGO, sh=(1.2, 0.6), lw=0.9)
    lathe(d, m, 0.15, 0.2, [(0, 3), (3, 6), (9, 7), (14, 5), (17, 2.6), (20, 3.2)], CLAY, lw=1.1)


# -- The beast's skull --------------------------------------------------------------------------------------

def _horn(d, x, y, side, s=1.0):
    """A ram's horn curling out from (x, y) to the side (-1 left, 1 right), ridged, tapering."""
    r0 = 13.0 * s
    ox, oy = x + side * r0, y
    a0 = 180.0 if side > 0 else 0.0
    pts, ws = [], []
    for i in range(12):
        t = i / 11.0
        a = math.radians(a0 + side * 320 * t)
        r = r0 * (1 - 0.55 * t)
        pts.append((ox + math.cos(a) * r, oy + math.sin(a) * r * 0.85))
        ws.append((6.0 - 4.2 * t) * s)
    cel(d, Limb(pts, ws), HORN, sh=(1.5, 1.0), lw=1.2)
    for i in range(2, 11, 2):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        nx, ny = -(y1 - y0), x1 - x0
        n = math.hypot(nx, ny) or 1
        w = ws[i]
        d.line([(x0 + nx / n * w * 0.9, y0 + ny / n * w * 0.9), (x0 - nx / n * w * 0.9, y0 - ny / n * w * 0.9)], fill=shade(HORN, 0.7),
               width=0.7)


@curio("dunes_skull", size=(130, 104), anchor=(74, 88), cells=rect(3, 2), lands=("boneyard",), many=4,
       emit=[dict(x=-6, y=-28, sx=10, sy=4, kind="motes", rate=1.5, rgb=(0.95, 0.85, 0.6))])
def dunes_skull(d, g, m):
    """The skull of some great horned beast bleached white, lying on the sand looking toward us and the light: its long
    muzzle, its teeth, its great curled horns, sand drifted into its eye sockets and blowing out of them."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 50, 18, 58)
    sx, sy = cx - 2, cy - 14
    _horn(d, sx + 18, sy - 18, 1, 1.0)
    # the cranium and the long muzzle down toward us on the left
    skull = Poly([(sx - 26, sy + 16), (sx - 30, sy + 6), (sx - 22, sy - 6), (sx - 8, sy - 22), (sx + 10, sy - 26), (sx + 26, sy - 18),
                  (sx + 30, sy - 4), (sx + 24, sy + 8), (sx + 8, sy + 12), (sx - 10, sy + 18)])
    cel(d, skull, BONE, sh=(5.0, 0.0), tone=BONE_SHADE, hi=(1.4, 0), lw=1.5)
    # the nose holes at the muzzle's end, the teeth along its jaw
    for u in (-25, -20):
        cel(d, Ell(sx + u, sy + 8, 2.2, 3.0), (110, 90, 74), sh=None, lw=0.6)
    for k in range(6):
        tx = sx - 22 + k * 5.5
        cel(d, Poly([(tx - 2, sy + 15 - k * 0.6), (tx + 2, sy + 15 - k * 0.6), (tx, sy + 20 - k * 0.6)]), BONE, sh=None, lw=0.6)
    # the sockets: deep, sand drifted into their lower halves
    for (u, v, r) in ((-6, -6, 7.0), (14, -10, 6.0)):
        cel(d, Ell(sx + u, sy + v, r, r * 0.85), (96, 74, 64), sh=None, lw=1.0)
        clipped(d, Ell(sx + u, sy + v, r, r * 0.85), lambda L, u=u, v=v, r=r: L.polygon(
            arc_pts(sx + u, sy + v + r * 0.25, r, r * 0.5, 0, 180, 8), fill=DRIFT))
    # cracks, and the near horn over the brow
    d.line([(sx + 2, sy - 22), (sx + 4, sy - 14), (sx, sy - 8)], fill=BONE_SHADE, width=0.8)
    _horn(d, sx - 10, sy - 18, -1, 1.0)
    # sand drifted against its far side and round its jaw
    _drift(d, [Ell(sx + 34, sy + 12, 18, 7), Ell(sx + 10, sy + 20, 20, 5), Ell(sx - 32, sy + 22, 10, 4)])
    for (u, v) in ((-40, 14), (36, 2)):
        cel(d, Limb([(cx + u, cy + v), (cx + u + 12, cy + v - 3)], [3.0, 2.2]), BONE, sh=None, lw=0.9)


# -- The noria ----------------------------------------------------------------------------------------------

NORIA_R = 40.0


@curio("dunes_noria", size=(120, 132), anchor=(64, 116), cells=rect(2, 2), lands=("oases",), many=5,
       frames=4, fps=4,
       emit=[dict(x=-24, y=-86, sx=4, sy=2, kind="falls", rate=3.0, rgb=(0.7, 0.88, 0.96))])
def dunes_noria(d, g, m):
    """A water wheel of timber turning upright in a stone channel, clay jars along its rim scooping water up and
    tipping it into a trough at its top on the left; its frame of two posts either side of its axle (an eighth of a
    turn over the frames: its eight spokes come round)."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 4, 44, 16, 56)
    # the channel of water under it, between two stone kerbs
    ch = Poly([m.at(-1.45, -0.75), m.at(0.45, -0.75), m.at(0.45, -0.25), m.at(-1.45, -0.25)])
    cel(d, ch, WATER, sh=None, lw=1.0, line_color=shade(WATER, 1.2))
    for yy in (-0.82, -0.18):
        box(d, m, -1.45, yy - 0.07, 0.45, yy + 0.07, 0, 5, STONE, lw=1.0)
    wx, wy = cx, cy - 4 - NORIA_R
    # the far post, then the wheel, square to the eye
    stroke(d, [(wx + 6, cy - 6), (wx + 6, wy - 4)], 5.0, ink(WOOD))
    stroke(d, [(wx + 6, cy - 6), (wx + 6, wy - 4)], 3.4, WOOD_DARK)
    turn = m.phase * 2 * math.pi / 8
    for k in range(8):
        a = turn + k * math.pi / 4
        stroke(d, [(wx, wy), (wx + math.cos(a) * NORIA_R, wy + math.sin(a) * NORIA_R)], 2.6, WOOD_DARK)
        stroke(d, [(wx, wy), (wx + math.cos(a) * NORIA_R, wy + math.sin(a) * NORIA_R)], 1.2, WOOD)
    for r in (NORIA_R, NORIA_R - 6):
        Ell(wx, wy, r, r).draw(d, fill=None, outline=ink(WOOD), width=3.6)
        Ell(wx, wy, r, r).draw(d, fill=None, outline=WOOD, width=2.0)
    # the jars round its rim, each upright on its way up the right and tipped over at the top
    for k in range(8):
        a = turn + k * math.pi / 4 + math.pi / 8
        jx, jy = wx + math.cos(a) * (NORIA_R + 2), wy + math.sin(a) * (NORIA_R + 2)
        tilt = math.cos(a)
        body = Poly([(jx - 4 - tilt * 2, jy - 4), (jx + 4 - tilt * 2, jy - 4), (jx + 4.5, jy + 3), (jx - 4.5, jy + 3)])
        cel(d, body, CLAY, sh=(1.2, 0.0), lw=0.9)
        if math.sin(a) > 0.2:
            Ell(jx - tilt * 2, jy - 4, 3.6, 1.4).draw(d, fill=WATER)
    cel(d, Ell(wx, wy, 5, 5), WOOD_DARK, sh=None, lw=1.0)
    # the trough at its top left, on a post, water spilling from its end
    tx, ty = wx - 32, wy - NORIA_R + 4
    stroke(d, [(tx + 6, ty), (tx + 6, cy - 8)], 3.0, WOOD_DARK)
    cel(d, Poly([(tx - 6, ty - 4), (tx + 22, ty - 6), (tx + 22, ty + 1), (tx - 6, ty + 3)]), WOOD_PALE, sh=(0, -1.5), lw=1.1)
    Poly([(tx - 5, ty - 3.4), (tx + 21, ty - 5.4), (tx + 21, ty - 3.6), (tx - 5, ty - 1.6)]).draw(d, fill=WATER)
    k_ = (m.frame * 3) % 7
    stroke(d, [(tx - 6, ty - 1), (tx - 8, ty + 6), (tx - 8.5, ty + 18 + k_)], 2.4, WATER_PALE)
    # the near post over the axle's end, braced
    stroke(d, [(wx - 6, cy - 2), (wx - 6, wy - 4)], 5.0, ink(WOOD))
    stroke(d, [(wx - 6, cy - 2), (wx - 6, wy - 4)], 3.4, WOOD)
    stroke(d, [(wx - 22, cy - 2), (wx - 6, wy + 16)], 2.4, WOOD_DARK)


# -- The wind pump ------------------------------------------------------------------------------------------

WP_R = 26.0


@curio("dunes_windpump", size=(84, 176), anchor=(42, 160), cells=rect(2, 2), lands=("mesas",), many=5,
       frames=4, fps=6)
def dunes_windpump(d, g, m):
    """A wind pump: a timber derrick tapering to a head with a wheel of many tin blades turned to the wind and its tail
    vane behind, the pump rod down its middle to a trough of water at its foot (a twelfth of a turn over the frames)."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 30, 12, 56)
    top = cy - 106
    feet = ((-16, -2), (16, -2), (-10, 6), (10, 6))
    for (u, v) in feet[:2]:
        stroke(d, [(cx + u, cy + v), (cx + u * 0.2, top)], 3.0, WOOD_DARK)
    # braces across it
    for k in range(1, 5):
        t = k / 5.0
        z = cy + (top - cy) * t
        w = 16 * (1 - 0.8 * t)
        d.line([(cx - w, z), (cx + w, z - 10)], fill=WOOD_DARK, width=1.0)
        d.line([(cx - w, z - 10), (cx + w, z)], fill=WOOD_DARK, width=1.0)
    stroke(d, [(cx, cy - 4), (cx, top)], 1.2, IRON)
    for (u, v) in feet[2:]:
        stroke(d, [(cx + u, cy + v), (cx + u * 0.2, top)], 3.0, WOOD)
    # the trough at its foot
    _, lf, _ = box(d, m, -0.15, -0.1, 0.35, 0.4, 0, 9, WOOD_PALE, top=WATER, lw=1.0)
    # the head: its tail vane out behind on the right, then the wheel, square to the eye
    hx, hy = cx, top - 6
    stroke(d, [(hx, hy), (hx + 30, hy - 4)], 2.0, WOOD_DARK)
    cel(d, Poly([(hx + 22, hy - 16), (hx + 38, hy - 18), (hx + 38, hy + 6), (hx + 22, hy + 2)]), (210, 70, 56), sh=None, lw=1.0)
    turn = m.phase * 2 * math.pi / 12
    for k in range(12):
        a = turn + k * math.pi / 6
        ca, sa = math.cos(a), math.sin(a)
        pa, pb = -sa, ca
        blade = Poly([(hx + ca * 8, hy + sa * 8), (hx + ca * WP_R + pa * 2, hy + sa * WP_R + pb * 2),
                      (hx + ca * WP_R + pa * 7, hy + sa * WP_R + pb * 7), (hx + ca * 8 + pa * 3, hy + sa * 8 + pb * 3)])
        cel(d, blade, (206, 208, 214), sh=None, lw=0.8, line_color=(110, 112, 124))
    Ell(hx, hy, WP_R - 3, WP_R - 3).draw(d, fill=None, outline=(110, 112, 124), width=1.0)
    cel(d, Ell(hx, hy, 4.5, 4.5), IRON, sh=None, lw=0.9)


# -- The sand yacht -----------------------------------------------------------------------------------------

@curio("dunes_yacht", size=(132, 150), anchor=(76, 134), cells=rect(3, 1), lands=(), many=2, sway=4.0)
def dunes_yacht(d, g, m):
    """A land boat: a narrow hull on a cross-beam with a wheel at each end and one at its bow, its bow run into a drift
    and its wheel buried; its mast and patched sail up, flapping."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 4, cy + 3, 48, 13, 56)
    # the cross-beam and its far wheel
    stroke(d, [m.at(-1.6, -0.6, 8), m.at(-1.6, 0.4, 8)], 3.0, WOOD_DARK)
    fx, fy = m.at(-1.6, -0.6, 7)
    cel(d, Ell(fx, fy, 4, 7), IRON, sh=(1.0, 0.0), lw=1.0)
    # the hull, long along x, its bow down into the drift
    hull_ = Poly([m.at(-2.4, -0.18, 14), m.at(0.1, -0.12, 10), m.at(0.5, 0.0, 6), m.at(0.1, 0.12, 4), m.at(-2.4, 0.18, 8)])
    cel(d, hull_, (120, 150, 190), sh=(0, -3.0), lw=1.3)
    d.line([m.at(-2.3, 0.15, 10), m.at(0.3, 0.06, 5)], fill=CLOTH_RED, width=1.6)
    # the mast and boom, the sail between them
    mx, my = m.at(-1.2, 0.0, 12)
    stroke(d, [(mx, my), (mx + 2, my - 106)], 2.6, WOOD_DARK)
    bx, by = m.at(-2.4, 0.0, 22)
    stroke(d, [(mx + 0.5, my - 10), (bx, by)], 2.0, WOOD_DARK)
    sail = Poly([(mx + 1.5, my - 104), (mx - 12, my - 76), (mx - 26, my - 44), (bx - 4, by - 4), (mx + 0.5, my - 12)])
    cel(d, sail, SAIL, sh=(-5.0, 0.0), tone=shade(SAIL, 0.5), lw=1.3)
    clipped(d, sail, lambda L: [L.polygon([(mx - 6, my - 64), (mx + 2, my - 66), (mx + 2, my - 54), (mx - 8, my - 52)], fill=PATCH),
                                L.polygon([(mx - 18, my - 28), (mx - 10, my - 30), (mx - 10, my - 20), (mx - 20, my - 18)],
                                          fill=(150, 170, 200))])
    for t in (0.35, 0.6):
        d.line([(mx + 1, my - 104 + 92 * t), (mx + 1 - 40 * t, my - 104 + 80 * t)], fill=shade(SAIL, 0.5), width=0.6)
    cel(d, Poly([(mx + 2, my - 106), (mx + 14, my - 103), (mx + 2, my - 99)]), CLOTH_RED, sh=None, lw=0.8)
    # the near wheel at the cross-beam's end, and the drift over the bow and its wheel
    nx, ny = m.at(-1.6, 0.4, 7)
    cel(d, Ell(nx, ny, 4.5, 7.5), IRON, sh=(1.2, 0.0), lw=1.1)
    Ell(nx, ny, 1.6, 2.6).draw(d, fill=(170, 170, 180))
    _drift(d, [Ell(*m.at(0.3, 0.0, 2), 18, 7), Ell(*m.at(0.0, 0.25, 0), 12, 4)])
