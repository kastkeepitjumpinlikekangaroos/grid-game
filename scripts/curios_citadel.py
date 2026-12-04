"""The Citadel's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The
Citadel is the hub at noon, a kingdom's home counties: what stands in them is somebody's work left out in the sun.

- **The windmill**, in the pastures: a whitewashed tower mill, its four sails turning (six frames of a quarter
  turn: a mill of four sails looks the same every quarter).
- **The surveyor's balloon**, anywhere: a striped balloon tethered over its basket, leaning with the wind (`sway`),
  its burner flaring.
- **The woodcutters' camp**, in the woodlot: a lean-to, a stack of logs, an axe in its block and a fire going,
  its smoke rising.
- **The wayside shrine**, on the heath: a stone knight kneeling on a plinth, candles at his feet.
- **The hay wain**, in the fields: a cart loaded high, one wheel off and propped.
- **The apiary**, in the orchards: straw hives on a bench, their bees about them."""

import math

from PIL import ImageDraw

from generate_landmarks import MarkDraw
from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, bez, blob, box, cel, clipped, curio, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lit, mix, over, pool, rect, shade, stroke, HW, HH)

WHITEWASH = (244, 238, 222)
STONE = (176, 170, 160)
ROOF = (168, 92, 66)
WOOD = (150, 104, 62)
WOOD_DARK = (104, 70, 44)
BARK = (122, 86, 56)
CLOTH = (246, 238, 214)
CANVAS = (228, 210, 172)
RED = (214, 66, 58)
CREAM = (250, 238, 204)
GOLD = (244, 196, 72)
WICKER = (176, 128, 70)
STRAW = (232, 196, 104)
IRON = (96, 100, 112)


# -- The windmill -------------------------------------------------------------------------------------------

MILL = (-0.5, -0.5)      # the tower's middle, from the anchor: the middle of its footing of four cells
SAIL = 70.0              # a sail's length from the hub


def _sail(d, hx, hy, a):
    """One sail from the hub at (hx, hy), `a` radians round: its spar, and trailing it a frame of laths with its
    cloth set."""
    ca, sa = math.cos(a) * 0.94, math.sin(a)
    pa, pb = -math.sin(a) * 0.94, math.cos(a)        # across the sail, the way it trails

    def at(r, t):
        return (hx + ca * r + pa * t, hy + sa * r + pb * t)
    frame = Poly([at(17, 1.5), at(SAIL, 1.5), at(SAIL, 15), at(17, 15)])
    cel(d, frame, CLOTH, sh=None, lw=1.0, line_color=ink(WOOD))
    for r in (28, 38, 48, 59):
        d.line([at(r, 1.5), at(r, 15)], fill=mix(WOOD, CLOTH, 0.25), width=0.7)
    d.line([at(17, 8.2), at(SAIL, 8.2)], fill=mix(WOOD, CLOTH, 0.25), width=0.7)
    stroke(d, [at(0, 0), at(SAIL + 2, 0)], 3.0, WOOD_DARK)
    stroke(d, [at(2, -0.4), at(SAIL, -0.4)], 1.2, WOOD)


MILL_K = 0.84           # the mill is drawn at this much of the size it was laid out at (184 by 216, its anchor at
                        # (92, 196)): six frames of that were five megabytes of texture


class _MillAt:
    """Where things are in the mill's first layout, which `citadel_windmill` draws through a smaller scale."""

    def at(self, x, y, h=0.0):
        return (92 + (x - y) * HW, 196 + (x + y) * HH - h)


@curio("citadel_windmill", size=(156, 182), anchor=(77, 165), cells=rect(2, 2), lands=("pasture", "fields"), many=5,
       frames=6, fps=5)
def citadel_windmill(d, g, m):
    """A tower mill, whitewashed, its cap shingled red, a door and a window, a sack at its foot; its four sails
    turning a quarter in its six frames."""
    phase = m.phase
    d = MarkDraw(ImageDraw.Draw(d._img), d._s * MILL_K, d._img)
    m = _MillAt()
    cx, cy = m.at(*MILL)
    pool(d, cx + 8, cy + 6, 36, 14, 72)
    # a course of grey stone at its foot, then the whitewashed tower tapering to its cap
    drum(d, m, MILL[0], MILL[1], 0.86, 0, 11, STONE, lw=1.3)
    body = drum(d, m, MILL[0], MILL[1], 0.8, 9, 94, WHITEWASH, lw=1.4, r1=0.54)
    # its door, on the side the light is on, and a window over it
    door = Poly([(cx - 13, cy + 10), (cx - 13, cy - 8), (cx - 7.5, cy - 14), (cx - 2, cy - 8), (cx - 2, cy + 11)])
    cel(d, door, (112, 76, 50), sh=None, lw=1.0)
    d.line([(cx - 7.5, cy - 12), (cx - 7.5, cy + 10)], fill=ink(WOOD), width=0.6)
    win = Poly([(cx - 3, cy - 44), (cx - 3, cy - 52), (cx + 1, cy - 56), (cx + 5, cy - 52), (cx + 5, cy - 44)])
    cel(d, win, (74, 86, 120), sh=None, lw=0.9)
    # courses showing through the wash, here and there
    clipped(d, body, lambda L: [L.line([(cx + k, cy - z), (cx + k + 9, cy - z + 1)], fill=mix(WHITEWASH, STONE, 0.6), width=0.7)
                                for (k, z) in ((-16, 22), (6, 30), (-10, 62), (8, 70), (-4, 84), (10, 12))])
    # the cap: a shingled cone, its eave past the tower's top
    _, ty = m.at(MILL[0], MILL[1], 94)
    cap = Poly(arc_pts(cx, ty, 19.5, 8.5, 0, 180, 12) + [(cx - 6, ty - 26), (cx + 2, ty - 30), (cx + 8, ty - 26)])
    cel(d, cap, ROOF, sh=(5.0, 0.0), lw=1.4)
    clipped(d, cap, lambda L: [L.line(arc_pts(cx, ty - k, 19.5 - k * 0.45, 8.5 - k * 0.2, 10, 170, 10), fill=ink(ROOF), width=0.6)
                               for k in (7, 14, 21)])
    # the sails, on their shaft out of the cap toward us
    hx, hy = cx + 3, ty - 9
    turn = phase * math.pi / 2
    for k in range(4):
        _sail(d, hx, hy, turn + k * math.pi / 2 + 0.3)
    cel(d, Ell(hx, hy, 4.6, 4.6), IRON, sh=(1.2, 1.0), lw=1.0)
    # a sack of flour by the door
    sack = Poly([(cx - 27, cy + 12), (cx - 30, cy + 3), (cx - 26, cy - 3), (cx - 20, cy - 3), (cx - 17, cy + 4), (cx - 19, cy + 12)])
    cel(d, sack, (226, 212, 180), sh=(1.4, 1.0), lw=1.0)
    d.line([(cx - 26, cy - 3), (cx - 20, cy - 3)], fill=ink(WOOD), width=1.2)


# -- The surveyor's balloon ---------------------------------------------------------------------------------

BAL_TOP, BAL_MID, BAL_MOUTH = 40.0, 104.0, 170.0     # its envelope's top, its widest and its mouth, down the picture
BAL_HALF = 56.0


def _half(y):
    """Half the envelope's width at `y` down the picture: a dome over its widest, drawn in to its mouth."""
    if y <= BAL_MID:
        t = (BAL_MID - y) / (BAL_MID - BAL_TOP)
        return BAL_HALF * math.sqrt(max(0.0, 1.0 - t * t))
    t = (y - BAL_MID) / (BAL_MOUTH - BAL_MID)
    return BAL_HALF + (8.0 - BAL_HALF) * (t ** 1.7)


@curio("citadel_balloon", size=(150, 262), anchor=(75, 238), cells=rect(1, 1), lands=(), many=2, sway=5.0,
       glow=dict(period=1300, lo=0.25, hi=1.0, blend="over"),
       lights=[dict(x=0, y=-4, w=80, rgb=(1.0, 0.8, 0.5), a=0.2, mode="flicker")])
def citadel_balloon(d, g, m):
    """A balloon of red and cream gores over a wicker basket, a gold band round it and the crown on its front,
    its burner lit: tethered, and leaning with the wind."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 3, 22, 9, 70)
    ys = [BAL_TOP + (BAL_MOUTH - BAL_TOP) * i / 40.0 for i in range(41)]
    env = Poly([(x - _half(v), v) for v in ys] + [(x + _half(v), v) for v in reversed(ys)])

    def gores(L):
        # seven gores seen, red and cream by turns, each between two meridians
        edges = [-1.0, -0.8, -0.48, -0.16, 0.16, 0.48, 0.8, 1.0]
        for i in range(7):
            col = RED if i % 2 == 0 else CREAM
            L.polygon([(x + edges[i] * _half(v), v) for v in ys] + [(x + edges[i + 1] * _half(v), v) for v in reversed(ys)], fill=col)
        # the side away from the light
        L2 = L.sub()
        L2.polygon([(x + 0.42 * _half(v), v) for v in ys] + [(x + 1.0 * _half(v), v) for v in reversed(ys)], fill=(60, 30, 60, 70))
        L.merge(L2)
    env.draw(d, fill=CREAM)
    clipped(d, env, gores)
    # its gold band round the widest, and the crown on the gore toward us
    clipped(d, env, lambda L: L.line(arc_pts(x, BAL_MID + 4, BAL_HALF, 9, 0, 180, 16), fill=GOLD, width=5.0))
    clipped(d, env, lambda L: L.line(arc_pts(x, BAL_MID + 7.2, BAL_HALF, 9, 0, 180, 16), fill=ink(GOLD), width=0.8))
    cr = (x - 2, 84)
    Poly([(cr[0] - 9, cr[1] + 7), (cr[0] - 10, cr[1] - 6), (cr[0] - 5, cr[1] - 1), (cr[0], cr[1] - 9), (cr[0] + 5, cr[1] - 1),
          (cr[0] + 10, cr[1] - 6), (cr[0] + 9, cr[1] + 7)]).draw(d, fill=GOLD, outline=ink(GOLD), width=0.9)
    env.draw(d, fill=None, outline=ink(RED), width=1.5)
    # the mouth's ring, the burner under it and its flame
    cel(d, Ell(x, BAL_MOUTH, 8.5, 3.2), (120, 84, 60), sh=None, lw=1.0)
    flame(d, x, BAL_MOUTH + 16, 8, 15, line=False)
    if g is not None:
        # the burner flaring, and its light up inside the mouth
        glow_dot(g, x, BAL_MOUTH + 8, 9, (255, 200, 110))
        glow_dot(g, x, BAL_MOUTH - 10, 13, (255, 196, 120), core=(255, 196, 120))
    # the basket, its ropes up to the mouth, a sandbag at each side and the tether's coil
    by = y - 4
    for sx in (-10, -4, 4, 10):
        d.line([(x + sx, by - 14), (x + sx * 0.75, BAL_MOUTH + 2)], fill=(120, 96, 70), width=0.8)
    cel(d, Poly([(x - 12, by - 15), (x + 12, by - 15), (x + 10, by + 6), (x - 10, by + 6)]), WICKER, sh=(4.0, 0.0), lw=1.3)
    for k in (-10, -4, 2):
        d.line([(x - 11, by + k), (x + 11, by + k)], fill=ink(WICKER), width=0.6)
    cel(d, RRect(x - 13.5, by - 18, x + 13.5, by - 13.5, 2), (206, 160, 98), sh=None, lw=1.0)
    for sx in (-15, 15):
        cel(d, Ell(x + sx, by - 4, 3.6, 5.0), (214, 196, 160), sh=(1.0, 0.8), lw=0.9)
    cel(d, Ell(x + 21, y + 5, 6.5, 3.0), (206, 176, 120), sh=None, lw=0.9)
    Ell(x + 21, y + 5, 3.0, 1.3).draw(d, fill=None, outline=ink(WOOD), width=0.6)


# -- The woodcutters' camp ----------------------------------------------------------------------------------

@curio("citadel_woodcamp", size=(136, 100), anchor=(76, 76), cells=rect(3, 2), lands=("woodlot",), many=5,
       glow=dict(period=700, lo=0.35, hi=1.0, blend="over"),
       lights=[dict(x=-28, y=-12, w=96, rgb=(1.0, 0.68, 0.32), a=0.4, mode="flicker")],
       emit=[dict(x=-26, y=-26, sx=3, sy=3, kind="mist", rate=3.0, rgb=(0.80, 0.80, 0.80)),
             dict(x=-26, y=-22, sx=4, sy=3, kind="embers", rate=1.2, rgb=(1.0, 0.62, 0.24))])
def citadel_woodcamp(d, g, m):
    """A lean-to of canvas, a stack of cut logs beside it, an axe left in its block, and a fire going before the
    lean-to, its smoke rising."""
    ax, ay = m.at(-1.0, -0.5)
    pool(d, ax + 4, ay + 4, 56, 21, 58)
    # the lean-to: a slope of canvas from its ridge down toward us, and its open end
    x0, x1, y0, y1, z = -2.42, -1.0, -1.42, -0.15, 31.0
    ym = y0 + 0.25
    end = Poly([m.at(x1, y0), m.at(x1, y1), m.at(x1, ym, z)])
    cel(d, end, (88, 70, 60), sh=None, lw=1.2)
    slope = Poly([m.at(x0, ym, z), m.at(x1, ym, z), m.at(x1, y1), m.at(x0, y1)])
    cel(d, slope, CANVAS, sh=None, lw=1.3)
    clipped(d, slope, lambda L: [L.line([m.at(x0 + k, ym, z), m.at(x0 + k, y1)], fill=mix(CANVAS, ink(CANVAS), 0.35), width=0.7)
                                 for k in (0.5, 1.0)])
    for (px, py) in ((x0, y1), (x1, y1)):
        stroke(d, [m.at(px, py, 0), m.at(px, py + 0.06, 9)], 1.8, WOOD_DARK)
    stroke(d, [m.at(x0 - 0.03, ym, z + 1), m.at(x1 + 0.05, ym, z + 1)], 2.4, WOOD_DARK)
    # the stack of logs: a low box of them, their cut ends toward the right
    _, lf, rf = box(d, m, -0.72, -1.42, 0.38, -0.55, 0, 17, BARK, top=lit(BARK, 0.4), lw=1.2)
    clipped(d, lf, lambda L: [L.line([m.at(-0.72, -0.55, zz), m.at(0.38, -0.55, zz)], fill=ink(BARK), width=0.7) for zz in (6, 11.5)])
    for (py, zz) in ((-1.25, 4.5), (-0.98, 4.5), (-0.72, 4.5), (-1.12, 12.5), (-0.85, 12.5)):
        ex, ey = m.at(0.385, py, zz)
        Ell(ex, ey, 3.2, 4.0).draw(d, fill=(226, 190, 132), outline=ink(BARK), width=0.7)
        Ell(ex, ey, 1.1, 1.5).draw(d, fill=None, outline=mix(BARK, (226, 190, 132), 0.4), width=0.5)
    # the chopping block, the axe left in it
    drum(d, m, 0.05, 0.08, 0.2, 0, 9, (176, 132, 84), lw=1.0)
    bx, by = m.at(0.05, 0.08, 9)
    stroke(d, [(bx + 1, by - 1), (bx + 12, by - 19)], 2.0, WOOD)
    cel(d, Poly([(bx - 3, by - 5), (bx + 3, by - 8), (bx + 4.5, by - 1), (bx - 1, by + 1.5)]), IRON, sh=(0.8, 0.6), lw=0.9)
    # the fire: a ring of stones, the flame, a pot hung over it
    fx, fy = m.at(-1.72, 0.22)
    for k in range(7):
        a = k * math.pi * 2 / 7
        cel(d, Ell(fx + math.cos(a) * 7.5, fy + math.sin(a) * 3.6, 2.4, 1.7), STONE, sh=(0.5, 0.4), lw=0.7)
    flame(d, fx, fy + 1, 9, 14, line=True)
    if g is not None:
        glow_dot(g, fx, fy - 5, 10, (255, 170, 70))
        flame(g, fx, fy + 1, 9, 14, line=False)


# -- The wayside shrine -------------------------------------------------------------------------------------

MOSSY = (118, 150, 84)
CANDLE = (246, 236, 206)
FLOWERS = ((226, 72, 92), (250, 214, 84), (240, 240, 250), (150, 110, 220))


def _candle(d, g, x, y, h):
    """A candle standing on (x, y), `h` tall, its flame lit (on the glow too, painted over)."""
    cel(d, RRect(x - 1.5, y - h, x + 1.5, y + 0.6, 0.6), CANDLE, sh=(0.6, 0.0), lw=0.7)
    flame(d, x, y - h - 0.3, 2.6, 5.0, line=False)
    if g is not None:
        glow_dot(g, x, y - h - 2.5, 4.5, (255, 200, 110))
        flame(g, x, y - h - 0.3, 2.6, 5.0, line=False)


@curio("citadel_shrine", size=(80, 108), anchor=(40, 94), cells=rect(1, 1), lands=("heath",), many=5,
       glow=dict(period=900, lo=0.4, hi=1.0, blend="over"))
def citadel_shrine(d, g, m):
    """A stone knight kneeling on a plinth, his hands on the pommel of his sword set point-down before him;
    candles and flowers left at his feet."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 24, 10, 70)
    # the plinth: a low step and a block on it, a wreath on its lit face
    box(d, m, -0.48, -0.48, 0.48, 0.48, 0, 5, mix(STONE, (130, 126, 120), 0.3), lw=1.3)
    _, lf, _ = box(d, m, -0.4, -0.4, 0.4, 0.4, 5, 20, (196, 190, 178), lw=1.3)
    clipped(d, lf, lambda L: L.line([m.at(-0.4, 0.4, 12), m.at(0.4, 0.4, 12)], fill=mix(ink(STONE), STONE, 0.5), width=0.6))
    wx, wy = m.at(0.0, 0.4, 12)
    Ell(wx, wy, 6.0, 5.0).draw(d, fill=None, outline=MOSSY, width=2.6)
    for k in range(5):
        a = math.radians(200 + k * 36)
        Ell(wx + math.cos(a) * 6, wy + math.sin(a) * 5, 1.4, 1.4).draw(d, fill=FLOWERS[k % 2])
    px, py = m.at(0, 0, 20)
    k_ = (150, 146, 142)
    # he kneels in profile, facing the light: his cloak behind him to the plinth
    cel(d, Poly([(px - 1, py - 35), (px + 6, py - 35), (px + 14, py - 2), (px + 2, py + 1)]), shade(k_, 0.5), sh=(2.0, 0.0), lw=1.2)
    # the knee on the stone (back) and the one raised (front)
    cel(d, Limb([(px + 3, py - 16), (px + 5, py - 2), (px + 13, py - 1)], [4.6, 3.6, 2.6]), shade(k_, 0.3), sh=(1.2, 0.0), lw=1.2)
    cel(d, Limb([(px - 1, py - 16), (px - 9, py - 14), (px - 8, py - 1)], [4.8, 3.8, 3.2]), k_, sh=(1.4, 0.0), hi=(1.0, 0), lw=1.2)
    cel(d, Poly([(px - 12, py + 1), (px - 11, py - 3), (px - 5, py - 3), (px - 5, py + 1)]), k_, sh=None, lw=1.0)
    # his body, upright, a belt at his waist
    body = Poly([(px - 4, py - 36), (px + 6, py - 36), (px + 7, py - 15), (px - 4, py - 15)])
    cel(d, body, k_, sh=(2.4, 0.0), hi=(1.2, 0), lw=1.3)
    d.line([(px - 4, py - 19), (px + 7, py - 19)], fill=ink(k_), width=1.0)
    # the sword, point down on the stone before his knee, and his arm out to its pommel
    sx = px - 14
    stroke(d, [(sx, py - 22), (sx, py + 2)], 3.0, ink(k_))
    stroke(d, [(sx, py - 22), (sx, py + 1.5)], 1.8, lit(k_, 0.5))
    cel(d, RRect(sx - 5, py - 24, sx + 5, py - 21.5, 1.0), k_, sh=None, lw=0.9)
    stroke(d, [(sx, py - 24), (sx, py - 28)], 2.2, ink(k_))
    cel(d, Limb([(px + 1, py - 33), (px - 5, py - 26), (sx + 1, py - 28)], [3.2, 2.8, 2.6]), k_, sh=(1.0, 0.0), lw=1.1)
    cel(d, Ell(sx + 0.5, py - 28.5, 2.8, 2.6), k_, sh=None, lw=0.9)
    # his great helm, bowed a little toward the sword, its visor's slit
    helm = Poly([(px - 6, py - 47), (px + 5, py - 48), (px + 6, py - 36), (px - 7, py - 37)])
    cel(d, helm, k_, sh=(2.0, 0.0), hi=(1.0, 0), lw=1.3)
    d.line([(px - 7, py - 42), (px, py - 42)], fill=ink(k_), width=1.3)
    d.line([(px - 6.5, py - 47.5), (px + 5, py - 48.5)], fill=lit(k_, 0.4), width=1.0)
    # moss in his folds
    for (u, v, r) in ((-8, -10, 2.0), (6, -30, 1.6), (11, -3, 2.2), (4, -46, 1.4)):
        Ell(px + u, py + v, r, r * 0.7).draw(d, fill=MOSSY)
    # candles and flowers on the plinth's top, before him
    for (cx_, cy_, h) in ((0.3, 0.2, 5), (0.32, -0.16, 4), (-0.14, 0.32, 4.5)):
        ax_, ay_ = m.at(cx_, cy_, 20)
        _candle(d, g, ax_, ay_, h)
    for (i, (cx_, cy_)) in enumerate(((0.1, 0.34), (0.34, 0.02))):
        fx, fy = m.at(cx_, cy_, 20)
        for j in range(3):
            a = math.radians(j * 120 + i * 40)
            Ell(fx + math.cos(a) * 1.8, fy - 1.5 + math.sin(a) * 1.2, 1.5, 1.4).draw(d, fill=FLOWERS[(i + j) % 4], outline=(110, 60, 70), width=0.4)


# -- The hay wain -------------------------------------------------------------------------------------------

HAY = (236, 204, 110)
WHEEL_R = 15.0


def _wheel_pts(m, cx, cy, hub, r, along="x", n=24):
    """A wheel standing upright in the plane along x (or y) through cell point (cx, cy), its hub `hub` up and
    `r` units round, as the screen sees it."""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        u = r / 24.5 * math.cos(t)
        out.append(m.at(cx + u, cy, hub + r * math.sin(t)) if along == "x" else m.at(cx, cy + u, hub + r * math.sin(t)))
    return out


def _wheel(d, pts, hubp, col):
    """A cart's wheel from its rim's points: the rim, six spokes and the hub."""
    n = len(pts)
    for k in range(6):
        p = pts[(k * n // 6) % n]
        stroke(d, [hubp, p], 2.6, ink(col))
        stroke(d, [hubp, p], 1.4, col)
    ring = pts + pts[:1]
    d.line(ring, fill=ink(col), width=4.4)
    d.line(ring, fill=col, width=2.6)
    cel(d, Ell(hubp[0], hubp[1], 3.0, 3.0), WOOD_DARK, sh=None, lw=0.9)


@curio("citadel_haywain", size=(140, 130), anchor=(76, 112), cells=rect(3, 2), lands=("fields",), many=5,
       emit=[dict(x=-26, y=-78, sx=18, sy=6, kind="motes", rate=1.5, rgb=(0.93, 0.82, 0.48))])
def citadel_haywain(d, g, m):
    """A two-wheeled cart loaded high with hay, one wheel off and leant against its side, its axle propped on a
    log; a pitchfork stuck in the load, straw blowing off it."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 54, 21, 64)
    x0, x1, y0, y1, z0, z1 = -2.2, -0.1, -1.25, 0.2, 14, 22
    # the far wheel, still on, under the bed
    _wheel(d, _wheel_pts(m, -1.15, y0 + 0.02, WHEEL_R, WHEEL_R), m.at(-1.15, y0 + 0.02, WHEEL_R), WOOD)
    # the shafts, forward to the ground
    for yy in (-1.05, 0.0):
        stroke(d, [m.at(x1 - 0.1, yy, z0 + 2), m.at(0.38, yy, 2)], 3.0, WOOD_DARK)
        stroke(d, [m.at(x1 - 0.1, yy, z0 + 2.5), m.at(0.38, yy, 2.5)], 1.4, WOOD)
    # the log the near end of the axle rests on, then the bed
    lx, ly = m.at(-1.15, y1 + 0.02, 5)
    cel(d, Limb([(lx - 7, ly + 3), (lx + 7, ly - 1)], 4.6), BARK, sh=(1.0, 1.0), lw=1.0)
    box(d, m, x0, y0, x1, y1, z0, z1, WOOD, lw=1.3)
    # the load: a stack of hay a little past the bed's sides, its top heaped and its edges combed ragged
    hx0, hx1, hy0, hy1, hz = x0 - 0.05, x1 + 0.02, y0 - 0.08, y1 + 0.08, 46
    tp, lf, rf = box(d, m, hx0, hy0, hx1, hy1, z1 - 1, hz, HAY, top=lit(HAY, 0.35), left=HAY, right=shade(HAY, 0.8), lw=1.3)
    tx, ty = m.at((hx0 + hx1) / 2, (hy0 + hy1) / 2, hz)
    heap = [Ell(tx + u, ty + v, rx, ry) for (u, v, rx, ry) in ((-16, 2, 24, 9), (6, -2, 26, 11), (22, 4, 16, 8), (-2, -8, 18, 8))]
    blob(d, heap, lit(HAY, 0.35), sh=(0.0, -3.0), tone=HAY, lw=1.3, line_color=ink(HAY))
    for face, (a0, a1) in ((lf, ((hx0, hy1), (hx1, hy1))), (rf, ((hx1, hy1), (hx1, hy0)))):
        def combs(L, a0=a0, a1=a1):
            for i in range(1, 14):
                t = i / 14.0
                px_, py_ = a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t
                for (zz, ln) in ((hz - 4, 7), (hz - 15 - 3 * (i % 2), 6), (z1 + 6, 5)):
                    p0 = m.at(px_, py_, zz)
                    L.line([p0, (p0[0] + 0.6, p0[1] + ln)], fill=shade(HAY, 1.0), width=0.6)
        clipped(d, face, combs)
    for (px_, py_) in ((hx0 + 0.3, hy1), (hx0 + 1.2, hy1), (hx1, hy0 + 0.6)):
        p0 = m.at(px_, py_, z1 - 1)
        stroke(d, [p0, (p0[0] - 1, p0[1] + 5)], 1.2, HAY)
    # the pitchfork stuck in the top
    fx, fy = tx + 12, ty - 4
    stroke(d, [(fx, fy), (fx + 13, fy - 30)], 2.0, WOOD)
    for k in (-1, 0, 1):
        d.line([(fx + k * 2.2, fy), (fx + k * 2.2 - 1.2, fy + 4)], fill=IRON, width=1.0)
    d.line([(fx - 3, fy), (fx + 3, fy)], fill=IRON, width=1.2)
    # the near wheel, off, leant against the bed's side; the axle's end bare over the log
    ex, ey = m.at(-1.15, y1 + 0.02, 9)
    cel(d, Ell(ex, ey, 2.4, 2.4), IRON, sh=None, lw=0.8)
    hx, hy = m.at(-0.5, y1 + 0.14, WHEEL_R - 1)
    pts = [(hx + 2.5 + WHEEL_R * 0.7 * math.cos(t) - 3 * math.sin(t), hy + WHEEL_R * math.sin(t))
           for t in (2 * math.pi * i / 24 for i in range(24))]
    _wheel(d, pts, (hx + 2.5, hy), WOOD)


# -- The apiary ---------------------------------------------------------------------------------------------

from generate_landmarks import lathe  # noqa: E402

SKEP = (220, 176, 92)
THATCH = (206, 168, 92)


@curio("citadel_apiary", size=(104, 120), anchor=(62, 104), cells=rect(2, 1), lands=("orchards",), many=5,
       emit=[dict(x=-20, y=-34, sx=24, sy=10, kind="motes", rate=3.0, rgb=(0.62, 0.46, 0.10))])
def citadel_apiary(d, g, m):
    """Three straw hives on a bench under a little thatched roof on four posts, bees about them."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 4, cy + 3, 34, 14, 64)
    xa, xb, ya, yb = -1.38, 0.38, -0.36, 0.36
    posts = ((xa, ya), (xb, ya), (xa, yb), (xb, yb))
    for (px, py) in posts[:2]:
        stroke(d, [m.at(px, py, 0), m.at(px, py, 52)], 3.0, WOOD_DARK)
    # the bench: a plank on two trestles
    for xx in (-1.1, 0.1):
        box(d, m, xx - 0.06, -0.26, xx + 0.06, 0.26, 0, 12, WOOD_DARK, lw=0.9)
    box(d, m, -1.3, -0.3, 0.3, 0.3, 12, 15, WOOD, lw=1.1)
    # the hives: skeps of coiled straw, each its little door at its foot
    for xx in (-1.0, -0.5, 0.0):
        lathe(d, m, xx, 0.0, [(15, 0), (15, 9.5), (22, 10), (29, 8.5), (34, 5.5), (37, 0)], SKEP, lw=1.1,
              rings=(19, 23, 27, 31))
        hx, hy = m.at(xx, 0.0, 15)
        cel(d, Poly(arc_pts(hx, hy + 2.5, 2.6, 3.0, 180, 360, 6)), (70, 44, 26), sh=None, lw=0.6)
    for (px, py) in posts[2:]:
        stroke(d, [m.at(px, py, 0), m.at(px, py, 52)], 3.0, WOOD_DARK)
        stroke(d, [m.at(px, py, 0), m.at(px, py, 52)], 1.2, WOOD)
    # the roof: a gable of thatch along x, its ridge over the bench
    z, ridge, o, e = 50, 62, 0.1, 0.12
    near = Poly([m.at(xa - o, 0.0, ridge), m.at(xb + o, 0.0, ridge), m.at(xb + o, yb + e, z), m.at(xa - o, yb + e, z)])
    far = Poly([m.at(xa - o, ya - e, z), m.at(xb + o, ya - e, z), m.at(xb + o, 0.0, ridge), m.at(xa - o, 0.0, ridge)])
    gable = Poly([m.at(xb + o, ya - e, z), m.at(xb + o, 0.0, ridge), m.at(xb + o, yb + e, z)])
    cel(d, far, lit(THATCH, 0.3), sh=None, lw=1.3)
    cel(d, near, THATCH, sh=None, lw=1.3)
    cel(d, gable, shade(THATCH, 0.9), sh=None, lw=1.2)
    clipped(d, near, lambda L: [L.line([m.at(xa - o + k * 0.22, 0.0, ridge), m.at(xa - o + k * 0.22 - 0.02, yb + e, z)],
                                       fill=shade(THATCH, 0.5), width=0.6) for k in range(1, 9)])
    stroke(d, [m.at(xa - o - 0.02, 0.0, ridge + 1), m.at(xb + o + 0.02, 0.0, ridge + 1)], 2.4, shade(THATCH, 0.9))
