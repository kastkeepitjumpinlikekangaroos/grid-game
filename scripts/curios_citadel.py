"""The Citadel's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The
Citadel is the hub at noon, a kingdom's home counties: what stands in them is somebody's work left out in the sun.

- **The windmill**, in the pastures: a whitewashed tower mill shaded lilac on its far side, a stage round it half
  way up, a shingled cap with a gilt knob, sacks of flour at its door, its four sails of cloth on their laths turning
  (six frames of a quarter turn: a mill of four sails looks the same every quarter).
- **The surveyor's balloon**, anywhere: a striped balloon in a net of rope tethered over its basket, a gloss of sun
  on its shoulder, leaning with the wind (`sway`), its burner flaring.
- **The woodcutters' camp**, in the woodlot: a patched lean-to, a stack of logs with a bucksaw on it, an axe in its
  block and a kettle over a fire going, its smoke rising.
- **The wayside shrine**, on the heath: a stone knight kneeling on a plinth, his shield leant on it, candles at his
  feet.
- **The hay wain**, in the fields: a cart loaded high, one wheel off and propped, the farmer's hat left on the load.
- **The apiary**, in the orchards: straw hives on a bench, a crock of honey and the keeper's veiled hat, their bees
  about them.

Drawn on the finish (generate_landmarks `done`): each mass on a layer of its own, lit along its upper left edge,
shaded along its lower right and inked round whole, its own lines inside it lighter."""

import math

from PIL import ImageDraw

from generate_landmarks import MarkDraw, done
from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, bez, blob, box, cel, clipped, curio, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lit, mix, over, pool, rect, shade, stroke, HW, HH)

WHITEWASH = (244, 238, 222)
WASH_LIT = (255, 252, 244)
WASH_SHADE = (196, 188, 212)    # a near white's shade is lilac (generate_tiles MARBLE_TONES)
STONE = (176, 170, 160)
STONE_LIT = (210, 206, 196)
STONE_SHADE = (132, 128, 132)
ROOF = (176, 88, 62)
ROOF_LIT = (214, 124, 88)
ROOF_SHADE = (126, 58, 54)
WOOD = (156, 108, 64)
WOOD_LIT = (198, 150, 98)
WOOD_DARK = (104, 70, 44)
BARK = (122, 86, 56)
END_GRAIN = (232, 196, 140)
CLOTH = (248, 240, 218)
CLOTH_SHADE = (214, 200, 186)
CANVAS = (230, 212, 172)
CANVAS_SHADE = (190, 168, 140)
RED = (218, 64, 56)
RED_SHADE = (156, 40, 50)
CREAM = (252, 240, 208)
CREAM_SHADE = (220, 200, 186)
GOLD = (246, 198, 72)
WICKER = (184, 134, 72)
STRAW = (234, 198, 104)
IRON = (96, 100, 112)
IRON_LIT = (150, 156, 172)
SACK = (230, 216, 182)


# -- The windmill -------------------------------------------------------------------------------------------

MILL = (-0.5, -0.5)      # the tower's middle, from the anchor: the middle of its footing of four cells
SAIL = 70.0              # a sail's length from the hub


def _sail(d, hx, hy, a):
    """One sail from the hub at (hx, hy), `a` radians round: its whip, and trailing it a lattice of laths with its
    cloth set, the cloth lit toward the whip and in shade toward its trailing edge."""
    ca, sa = math.cos(a) * 0.94, math.sin(a)
    pa, pb = -math.sin(a) * 0.94, math.cos(a)        # across the sail, the way it trails

    def at(r, t):
        return (hx + ca * r + pa * t, hy + sa * r + pb * t)

    def lay(L):
        frame = Poly([at(17, 1.5), at(SAIL, 1.5), at(SAIL, 15), at(17, 15)])
        frame.draw(L, fill=CLOTH)
        Poly([at(17, 8.2), at(SAIL, 8.2), at(SAIL, 15), at(17, 15)]).draw(L, fill=CLOTH_SHADE)
        for r in (28, 38, 48, 59):
            L.line([at(r, 1.5), at(r, 15)], fill=WOOD, width=0.9)
        L.line([at(17, 8.2), at(SAIL, 8.2)], fill=WOOD, width=0.8)
        L.line([at(17, 15), at(SAIL, 15)], fill=WOOD_DARK, width=1.0)
        stroke(L, [at(0, 0), at(SAIL + 2, 0)], 3.2, WOOD_DARK)
        stroke(L, [at(2, -0.5), at(SAIL, -0.5)], 1.3, WOOD_LIT)
    done(d, lay, rim=0, deep=0, lw=1.1, line=ink(WOOD))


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
    pool(d, cx + 8, cy + 6, 36, 14, 76)
    rb, rt = 0.8 * HW * 1.414, 0.54 * HW * 1.414

    # a course of grey stone at its foot, then the whitewashed tower tapering to its cap, its far side lilac
    def tower(L):
        lathe(L, m, MILL[0], MILL[1], [(0, 24.3), (11, 24.3)], STONE, dark=STONE_SHADE, top=STONE_LIT, lw=1.2)
        for k in range(7):
            a_ = math.radians(15 + k * 25)
            L.line([(cx + 24.3 * math.cos(a_), cy + 12.15 * math.sin(a_)), (cx + 24.3 * math.cos(a_), cy - 11 + 12.15 * math.sin(a_))],
                   fill=STONE_SHADE, width=0.6)
        body = lathe(L, m, MILL[0], MILL[1], [(9, rb), (94, rt)], WHITEWASH, dark=WASH_SHADE, top=WASH_LIT, lw=1.3, term=0.25,
                     shine=WASH_LIT)
        # courses showing through the wash, here and there, and the stain of rain under the cap
        clipped(L, Poly(arc_pts(cx, cy - 9, rb, rb / 2, 0, 180, 12) + arc_pts(cx, cy - 94, rt, rt / 2, 180, 360, 12)),
                lambda Q: [Q.line([(cx + k, cy - z), (cx + k + 9, cy - z + 1)], fill=mix(WHITEWASH, STONE, 0.55), width=0.8)
                           for (k, z) in ((-16, 22), (6, 30), (-10, 62), (8, 70), (-4, 84), (10, 12), (-14, 44))] +
                [Q.line([(cx - 12 + k * 6, cy - 90), (cx - 12 + k * 6 + 0.5, cy - 82 + (k % 2) * 3)], fill=(214, 206, 200), width=1.4)
                 for k in range(5)])
        # its door on the side the light is on, in a stone frame, and a window over it shuttered green
        Poly([(cx - 14.5, cy + 11), (cx - 14.5, cy - 9), (cx - 7.5, cy - 16), (cx - 0.5, cy - 9), (cx - 0.5, cy + 12)]).draw(L, fill=STONE_LIT)
        door = Poly([(cx - 13, cy + 10), (cx - 13, cy - 8), (cx - 7.5, cy - 14), (cx - 2, cy - 8), (cx - 2, cy + 11)])
        cel(L, door, (124, 80, 50), sh=(1.4, 0.0), tone=(92, 58, 40), lw=0.9)
        L.line([(cx - 7.5, cy - 12), (cx - 7.5, cy + 10)], fill=ink(WOOD), width=0.6)
        Ell(cx - 4.4, cy - 1, 0.9, 0.9).draw(L, fill=GOLD)
        win = Poly([(cx - 3, cy - 44), (cx - 3, cy - 52), (cx + 1, cy - 56), (cx + 5, cy - 52), (cx + 5, cy - 44)])
        cel(L, win, (74, 86, 124), sh=None, lw=0.9)
        L.line([(cx - 1.4, cy - 52), (cx + 3.4, cy - 52)], fill=(160, 184, 220), width=0.7)
        for (u, w) in ((-6.8, 3.2), (5.4, 3.2)):
            cel(L, Poly([(cx + u, cy - 44), (cx + u + w, cy - 44), (cx + u + w, cy - 53), (cx + u, cy - 53)]), (80, 150, 96), sh=None, lw=0.7)
    done(d, tower, rim=1.2, rim_k=0.4, deep=0, lw=1.6)

    # the stage round it, half way up: a deck on brackets and a rail
    def stage(L):
        z = 40
        rr = 0.8 + (0.54 - 0.8) * (z - 9) / 85.0
        R = rr * HW * 1.414 + 7
        Poly(arc_pts(cx, cy - z, R, R / 2, -8, 188, 18) + arc_pts(cx, cy - z + 2.5, R, R / 2, 188, -8, 18)).draw(L, fill=WOOD)
        L.line(arc_pts(cx, cy - z, R, R / 2, -8, 188, 18), fill=WOOD_LIT, width=1.0)
        for k in range(9):
            a_ = math.radians(5 + k * 21)
            x_, y_ = cx + R * math.cos(a_), cy - z + R / 2 * math.sin(a_)
            L.line([(x_, y_), (x_, y_ - 8)], fill=WOOD_DARK, width=1.0)
            L.line([(x_ - (R - 7) / R * 0 + (cx - x_) * 0.3, y_ + 2.5 + (cy - z - y_) * 0.3), (x_, y_ + 2.5)], fill=WOOD_DARK, width=0.8)
        L.line(arc_pts(cx, cy - z - 8, R, R / 2, -8, 188, 18), fill=WOOD_DARK, width=1.4)
        L.line(arc_pts(cx, cy - z - 8.6, R, R / 2, 200, 330, 10), fill=WOOD_LIT, width=0.6)
    done(d, stage, rim=0, deep=0, lw=1.0)
    # the cap: a shingled cone, its eave past the tower's top, lit on its left and in shade on its right
    _, ty = m.at(MILL[0], MILL[1], 94)

    def cap_(L):
        cap = Poly(arc_pts(cx, ty, 19.5, 8.5, 0, 180, 12) + [(cx - 6, ty - 26), (cx + 2, ty - 30), (cx + 8, ty - 26)])
        cel(L, cap, ROOF, sh=(6.0, 0.0), tone=ROOF_SHADE, hi=(2.0, 0.0), hi_tone=ROOF_LIT, line=False)
        clipped(L, cap, lambda Q: [Q.line(arc_pts(cx, ty - k, 19.5 - k * 0.45, 8.5 - k * 0.2, 10, 170, 10), fill=ROOF_SHADE, width=0.8)
                                   for k in (6, 12, 18, 24)])
        clipped(L, cap, lambda Q: [Q.line([(cx - 16 + j * 4 + (k % 2) * 2, ty + 6 - k), (cx - 16 + j * 4 + (k % 2) * 2, ty + 2 - k)],
                                          fill=ROOF_SHADE, width=0.5) for k in (6, 12, 18) for j in range(9)])
        cel(L, Ell(cx + 1, ty - 30, 2.4, 2.2), GOLD, sh=(0.6, 0.0), line=False)
    done(d, cap_, rim=0, deep=0, lw=1.5)
    # the sails, on their shaft out of the cap toward us
    hx, hy = cx + 3, ty - 9
    turn = phase * math.pi / 2
    for k in range(4):
        _sail(d, hx, hy, turn + k * math.pi / 2 + 0.3)
    cel(d, Ell(hx, hy, 4.8, 4.8), IRON, sh=(1.4, 1.2), hi=(0.6, 0.6), hi_tone=IRON_LIT, lw=1.1)
    Ell(hx - 1.2, hy - 1.2, 1.2, 1.2).draw(d, fill=IRON_LIT)

    # sacks of flour by the door, one slumped against the others
    def sacks(L):
        for (u, v, k) in ((-24, 2, 1.0), (-30, 6, 0.9), (-19, 8, 0.95)):
            x_, y_ = cx + u, cy + v
            sack = Poly([(x_ - 4.4 * k, y_ + 4), (x_ - 5.6 * k, y_ - 4), (x_ - 3 * k, y_ - 10 * k), (x_ + 3 * k, y_ - 10 * k),
                         (x_ + 5.6 * k, y_ - 4), (x_ + 4.4 * k, y_ + 4)])
            cel(L, sack, SACK, sh=(2.0, 0.6), tone=shade(SACK, 0.9), hi=(0.8, 0), hi_tone=lit(SACK, 0.8), lw=0.9)
            L.line([(x_ - 3 * k, y_ - 9.6 * k), (x_ + 3 * k, y_ - 9.6 * k)], fill=ink(WOOD), width=1.2)
            L.line([(x_ - 1.6, y_ - 4), (x_ + 0.4, y_ - 1), (x_ + 2.4, y_ - 4)], fill=(170, 130, 80), width=0.6)
    done(d, sacks, rim=0, deep=0, lw=1.1)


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
    """A balloon of red and cream gores in a net of rope over a wicker basket, a gold band round it and the crown on
    its front, a gloss of sun on its shoulder, its burner lit, sandbags hung on the basket: tethered to a stake, and
    leaning with the wind."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 3, 22, 9, 74)
    ys = [BAL_TOP + (BAL_MOUTH - BAL_TOP) * i / 40.0 for i in range(41)]
    env = Poly([(x - _half(v), v) for v in ys] + [(x + _half(v), v) for v in reversed(ys)])
    edges = [-1.0, -0.8, -0.48, -0.16, 0.16, 0.48, 0.8, 1.0]

    def envelope(L):
        env.draw(L, fill=CREAM)
        # seven gores seen, red and cream by turns, each between two meridians, the far right ones in shade
        for i in range(7):
            col = RED if i % 2 == 0 else CREAM
            if i >= 5:
                col = RED_SHADE if i % 2 == 0 else CREAM_SHADE
            L.polygon([(x + edges[i] * _half(v), v) for v in ys] + [(x + edges[i + 1] * _half(v), v) for v in reversed(ys)], fill=col)
        L2 = L.sub()
        L2.polygon([(x + 0.42 * _half(v), v) for v in ys] + [(x + 0.8 * _half(v), v) for v in reversed(ys)], fill=(70, 30, 70, 60))
        L.merge(L2)
        # the net of rope over it, the gold band round its widest, the crown on the gore toward us
        for k in range(1, 7):
            yy = BAL_TOP + (BAL_MID + 30 - BAL_TOP) * k / 7.0
            L.line([(x - _half(yy) * 0.98, yy), (x, yy + 6), (x + _half(yy) * 0.98, yy)], fill=(150, 110, 80), width=0.5)
        for e in edges[1:-1]:
            L.line([(x + e * _half(v), v) for v in ys], fill=(150, 110, 80), width=0.55)
        clipped(L, env, lambda Q: [Q.line(arc_pts(x, BAL_MID + 4, BAL_HALF, 9, 0, 180, 16), fill=GOLD, width=5.0),
                                   Q.line(arc_pts(x, BAL_MID + 2.6, BAL_HALF, 9, 0, 180, 16), fill=lit(GOLD, 0.8), width=1.0),
                                   Q.line(arc_pts(x, BAL_MID + 7.2, BAL_HALF, 9, 0, 180, 16), fill=ink(GOLD), width=0.8)])
        cr = (x - 2, 84)
        crown = Poly([(cr[0] - 9, cr[1] + 7), (cr[0] - 10, cr[1] - 6), (cr[0] - 5, cr[1] - 1), (cr[0], cr[1] - 9), (cr[0] + 5, cr[1] - 1),
                      (cr[0] + 10, cr[1] - 6), (cr[0] + 9, cr[1] + 7)])
        cel(L, crown, GOLD, sh=(1.6, 0.0), hi=(0.8, 0), hi_tone=lit(GOLD, 0.8), lw=0.9)
        for (u, v, c) in ((-5, 3, (220, 60, 70)), (0, 3, (70, 110, 220)), (5, 3, (220, 60, 70))):
            Ell(cr[0] + u, cr[1] + v, 1.2, 1.2).draw(L, fill=c)
        # a gloss of sun on its shoulder
        over(L, Ell(x - 28, 68, 12, 18), (255, 255, 250, 120))
        over(L, Ell(x - 30, 62, 5, 9), (255, 255, 255, 170))
    done(d, envelope, rim=1.2, rim_k=0.5, deep=2.4, deep_k=0.6, lw=1.7, line=ink(RED))
    # the mouth's skirt, the burner under it and its flame
    cel(d, Poly([(x - 9, BAL_MOUTH - 1), (x + 9, BAL_MOUTH - 1), (x + 7, BAL_MOUTH + 4), (x - 7, BAL_MOUTH + 4)]), (196, 150, 110),
        sh=(1.6, 0.0), lw=1.0)
    cel(d, RRect(x - 4.5, BAL_MOUTH + 14, x + 4.5, BAL_MOUTH + 18, 1), IRON, sh=None, lw=0.9)
    flame(d, x, BAL_MOUTH + 15, 8, 15, line=False)
    if g is not None:
        # the burner flaring, and its light up inside the mouth
        glow_dot(g, x, BAL_MOUTH + 8, 9, (255, 200, 110))
        glow_dot(g, x, BAL_MOUTH - 10, 13, (255, 196, 120), core=(255, 196, 120))
    # the basket, its ropes up to the mouth, a sandbag at each side and the tether's coil to its stake
    by = y - 4
    for sx in (-10, -4, 4, 10):
        d.line([(x + sx, by - 14), (x + sx * 0.75, BAL_MOUTH + 2)], fill=(120, 96, 70), width=0.9)

    def basket(L):
        bk = Poly([(x - 12, by - 15), (x + 12, by - 15), (x + 10, by + 6), (x - 10, by + 6)])
        cel(L, bk, WICKER, sh=(4.6, 0.0), tone=shade(WICKER, 1.0), hi=(1.2, 0), hi_tone=lit(WICKER, 0.8), line=False)
        for k in (-10, -5, 0, 4):
            L.line([(x - 11.5, by + k), (x + 11.5, by + k)], fill=shade(WICKER, 1.3), width=0.7)
        for k in range(-9, 10, 3):
            L.line([(x + k, by - 15), (x + k * 0.85, by + 6)], fill=shade(WICKER, 0.7), width=0.5)
        cel(L, RRect(x - 13.5, by - 18, x + 13.5, by - 13.5, 2), (210, 164, 100), sh=(2.0, 0.0), line=False)
        for sx_ in (-15, 15):
            cel(L, Ell(x + sx_, by - 3, 3.8, 5.2), (218, 200, 162), sh=(1.2, 0.8), tone=(180, 160, 126), line=False)
            L.line([(x + sx_ - 1.5, by - 7.6), (x + sx_ + 1.5, by - 7.6)], fill=(120, 96, 70), width=0.8)
    done(d, basket, rim=0, deep=0, lw=1.3)
    cel(d, Ell(x + 21, y + 5, 6.5, 3.0), (206, 176, 120), sh=None, lw=0.9)
    Ell(x + 21, y + 5, 3.0, 1.3).draw(d, fill=None, outline=ink(WOOD), width=0.6)
    stroke(d, [(x + 25, y + 4), (x + 27, y - 4)], 1.6, WOOD_DARK)


# -- The woodcutters' camp ----------------------------------------------------------------------------------

@curio("citadel_woodcamp", size=(136, 100), anchor=(76, 76), cells=rect(3, 2), lands=("woodlot",), many=5,
       glow=dict(period=700, lo=0.35, hi=1.0, blend="over"),
       lights=[dict(x=-28, y=-12, w=96, rgb=(1.0, 0.68, 0.32), a=0.4, mode="flicker")],
       emit=[dict(x=-26, y=-26, sx=3, sy=3, kind="mist", rate=3.0, rgb=(0.80, 0.80, 0.80)),
             dict(x=-26, y=-22, sx=4, sy=3, kind="embers", rate=1.2, rgb=(1.0, 0.62, 0.24))])
def citadel_woodcamp(d, g, m):
    """A lean-to of canvas, a stack of cut logs beside it with a bucksaw left on it, an axe left in its block, a
    kettle on the fire going before the lean-to, its smoke rising."""
    ax, ay = m.at(-1.0, -0.5)
    pool(d, ax + 4, ay + 4, 56, 21, 62)
    # the lean-to: a slope of canvas from its ridge down toward us, and its open end
    x0, x1, y0, y1, z = -2.42, -1.0, -1.42, -0.15, 31.0
    ym = y0 + 0.25

    def leanto(L):
        end = Poly([m.at(x1, y0), m.at(x1, y1), m.at(x1, ym, z)])
        cel(L, end, (84, 66, 58), sh=None, line=False)
        # a bedroll inside it, seen through its open end
        cel(L, Limb([m.at(x1 - 0.05, -0.9, 3), m.at(x1 - 0.05, -0.4, 3)], 2.6), (170, 70, 60), sh=None, line=False)
        slope = Poly([m.at(x0, ym, z), m.at(x1, ym, z), m.at(x1, y1), m.at(x0, y1)])
        cel(L, slope, CANVAS, sh=None, line=False)
        clipped(L, slope, lambda Q: [Q.line([m.at(x0 + k, ym, z), m.at(x0 + k - 0.02, y1)], fill=CANVAS_SHADE, width=1.0) for k in (0.47, 0.95)])
        clipped(L, slope, lambda Q: Poly([m.at(x0, ym, z), m.at(x1, ym, z), m.at(x1, ym + 0.2, z * 0.78), m.at(x0, ym + 0.2, z * 0.78)]).draw(
            Q, fill=lit(CANVAS, 0.6)))
        # a patch sewn on it
        pc = [m.at(-1.6, ym + 0.75, z * 0.4), m.at(-1.35, ym + 0.75, z * 0.4), m.at(-1.35, ym + 0.95, z * 0.25), m.at(-1.6, ym + 0.95, z * 0.25)]
        Poly(pc).draw(L, fill=(150, 170, 120))
        L.line(pc + pc[:1], fill=(110, 120, 90), width=0.4)
        for (px, py) in ((x0, y1), (x1, y1)):
            stroke(L, [m.at(px, py, 0), m.at(px, py + 0.06, 9)], 2.0, WOOD_DARK)
        stroke(L, [m.at(x0 - 0.03, ym, z + 1), m.at(x1 + 0.05, ym, z + 1)], 2.6, WOOD_DARK)
        stroke(L, [m.at(x0 - 0.03, ym, z + 1.6), m.at(x1 + 0.05, ym, z + 1.6)], 0.8, WOOD_LIT)
    done(d, leanto, rim=1.0, rim_k=0.6, deep=1.4, deep_k=0.6, lw=1.4)

    # the stack of logs: a low box of them, their cut ends toward the right, lit rings in them
    def logs(L):
        _, lf, rf = box(L, m, -0.72, -1.42, 0.38, -0.55, 0, 17, BARK, top=lit(BARK, 0.5), left=BARK, right=shade(BARK, 0.6), lw=1.0)
        clipped(L, lf, lambda Q: [Q.line([m.at(-0.72, -0.55, zz), m.at(0.38, -0.55, zz)], fill=ink(BARK), width=0.7) for zz in (6, 11.5)])
        for (py, zz) in ((-1.25, 4.5), (-0.98, 4.5), (-0.72, 4.5), (-1.12, 12.5), (-0.85, 12.5)):
            ex, ey = m.at(0.385, py, zz)
            Ell(ex, ey, 3.4, 4.2).draw(L, fill=END_GRAIN, outline=ink(BARK), width=0.8)
            Ell(ex - 0.6, ey - 0.6, 2.0, 2.6).draw(L, fill=None, outline=mix(BARK, END_GRAIN, 0.45), width=0.5)
            Ell(ex - 0.3, ey - 0.3, 0.7, 0.9).draw(L, fill=mix(BARK, END_GRAIN, 0.3))
        # the bucksaw laid on top of the stack
        s0, s1 = m.at(-0.6, -1.1, 18), m.at(0.2, -0.75, 18)
        L.line([s0, s1], fill=(230, 234, 240), width=1.6)
        L.line([(s0[0], s0[1] + 0.8), (s1[0], s1[1] + 0.8)], fill=(120, 126, 140), width=0.6)
        for p_ in (s0, s1):
            stroke(L, [p_, (p_[0] + 1, p_[1] - 9)], 1.6, WOOD)
        stroke(L, [(s0[0] + 1, s0[1] - 8), (s1[0] + 1, s1[1] - 8)], 1.2, WOOD)
    done(d, logs, rim=0.8, rim_k=0.5, deep=1.0, deep_k=0.5, lw=1.3)

    # the chopping block, the axe left in it, chips about it
    def block(L):
        lathe(L, m, 0.05, 0.08, [(0, 5.6), (9, 5.6)], (176, 132, 84), top=END_GRAIN, lw=1.0)
        bx, by = m.at(0.05, 0.08, 9)
        L.line(arc_pts(bx, by, 3.0, 1.4, 0, 360, 10), fill=mix(BARK, END_GRAIN, 0.5), width=0.4)
        stroke(L, [(bx + 1, by - 1), (bx + 12, by - 19)], 2.2, WOOD_LIT)
        cel(L, Poly([(bx - 3, by - 5), (bx + 3, by - 8), (bx + 4.5, by - 1), (bx - 1, by + 1.5)]), IRON, sh=(0.8, 0.6), hi=(0.4, 0.3),
            hi_tone=IRON_LIT, line=False)
        for (u, v) in ((-8, 6), (6, 7), (-3, 9)):
            cxp, cyp = m.at(0.05, 0.08)
            Poly([(cxp + u - 1.6, cyp + v - 1), (cxp + u + 1.6, cyp + v - 1.6), (cxp + u + 1, cyp + v + 0.6)]).draw(L, fill=END_GRAIN)
    done(d, block, rim=0, deep=0, lw=1.0)
    # the fire: a ring of stones, its logs, the flame, a kettle on a hook over it
    fx, fy = m.at(-1.72, 0.22)

    def ring(L):
        for k in range(7):
            a = k * math.pi * 2 / 7
            cel(L, Ell(fx + math.cos(a) * 7.5, fy + math.sin(a) * 3.6, 2.6, 1.9), STONE, sh=(0.6, 0.5), tone=STONE_SHADE, hi=(0.4, 0.3),
                hi_tone=(236, 180, 120) if math.sin(a) < 0 else STONE_LIT, line=False)
        stroke(L, [(fx - 6, fy + 1), (fx + 5, fy - 2)], 2.2, BARK)
        stroke(L, [(fx - 5, fy - 2), (fx + 6, fy + 1)], 2.2, shade(BARK, 0.4))
    done(d, ring, rim=0, deep=0, lw=0.8)
    flame(d, fx, fy + 1, 9, 14, line=True)
    stroke(d, [(fx + 9, fy + 2), (fx + 9, fy - 19)], 1.4, WOOD_DARK)
    stroke(d, [(fx + 9, fy - 19), (fx + 1, fy - 19)], 1.2, WOOD_DARK)
    d.line([(fx + 1, fy - 19), (fx + 1, fy - 15)], fill=IRON, width=0.7)
    cel(d, Poly(arc_pts(fx + 1, fy - 12, 3.6, 3.4, 0, 180, 8) + [(fx - 2.6, fy - 14), (fx + 4.6, fy - 14)]), IRON, sh=(1.0, 0.0), hi=(0.4, 0),
        hi_tone=IRON_LIT, lw=0.8)
    if g is not None:
        glow_dot(g, fx, fy - 5, 10, (255, 170, 70))
        flame(g, fx, fy + 1, 9, 14, line=False)


# -- The wayside shrine -------------------------------------------------------------------------------------

MOSSY = (118, 154, 84)
MOSS_LIT = (156, 192, 104)
CANDLE = (246, 236, 206)
FLOWERS = ((226, 72, 92), (250, 214, 84), (240, 240, 250), (150, 110, 220))
KNIGHT = (164, 160, 156)
KNIGHT_LIT = (204, 202, 198)
KNIGHT_SHADE = (118, 116, 124)


def _candle(d, g, x, y, h):
    """A candle standing on (x, y), `h` tall, its flame lit (on the glow too, painted over), wax run down it."""
    cel(d, RRect(x - 1.6, y - h, x + 1.6, y + 0.6, 0.6), CANDLE, sh=(0.7, 0.0), tone=(214, 200, 180), lw=0.7)
    d.line([(x - 1.0, y - h + 0.6), (x - 1.0, y - h + 2.6)], fill=(255, 252, 240), width=0.6)
    flame(d, x, y - h - 0.3, 2.8, 5.4, line=False)
    if g is not None:
        glow_dot(g, x, y - h - 2.5, 4.5, (255, 200, 110))
        flame(g, x, y - h - 0.3, 2.8, 5.4, line=False)


@curio("citadel_shrine", size=(80, 108), anchor=(40, 94), cells=rect(1, 1), lands=("heath",), many=5,
       glow=dict(period=900, lo=0.4, hi=1.0, blend="over"))
def citadel_shrine(d, g, m):
    """A stone knight kneeling on a plinth, his hands on the pommel of his sword set point-down before him, his
    shield leant on the plinth with its old paint showing; candles and flowers left at his feet, moss in his
    folds."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 24, 10, 74)

    # the plinth: a low step and a block on it, a wreath on its lit face
    def plinth(L):
        box(L, m, -0.48, -0.48, 0.48, 0.48, 0, 5, STONE_SHADE, top=STONE, left=mix(STONE, STONE_SHADE, 0.5), right=shade(STONE_SHADE, 0.6),
            lw=1.0)
        _, lf, rf = box(L, m, -0.4, -0.4, 0.4, 0.4, 5, 20, (198, 192, 180), top=STONE_LIT, left=(198, 192, 180), right=shade((198, 192, 180), 1.0),
                        lw=1.0)
        clipped(L, lf, lambda Q: Q.line([m.at(-0.4, 0.4, 12), m.at(0.4, 0.4, 12)], fill=mix(ink(STONE), STONE, 0.5), width=0.6))
        clipped(L, rf, lambda Q: Q.line([m.at(0.4, 0.4, 15), m.at(0.4, 0.0, 11), m.at(0.4, -0.2, 13)], fill=mix(ink(STONE), STONE, 0.5), width=0.5))
        wx, wy = m.at(0.0, 0.4, 12)
        L.line(arc_pts(wx, wy, 6.0, 5.0, 0, 360, 16), fill=MOSSY, width=2.8)
        L.line(arc_pts(wx, wy, 6.0, 5.0, 180, 280, 8), fill=MOSS_LIT, width=1.0)
        for k in range(5):
            a = math.radians(200 + k * 36)
            Ell(wx + math.cos(a) * 6, wy + math.sin(a) * 5, 1.5, 1.5).draw(L, fill=FLOWERS[k % 2])
        L.line([(wx - 1.5, wy + 5), (wx - 3, wy + 9)], fill=(214, 60, 70), width=1.0)
        L.line([(wx + 1.5, wy + 5), (wx + 3, wy + 9)], fill=(214, 60, 70), width=1.0)
    done(d, plinth, rim=1.0, rim_k=0.6, deep=1.2, deep_k=0.5, lw=1.4)
    px, py = m.at(0, 0, 20)
    k_ = KNIGHT

    def knight(L):
        # he kneels in profile, facing the light: his cloak behind him to the plinth
        cel(L, Poly([(px - 1, py - 35), (px + 6, py - 35), (px + 15, py - 2), (px + 2, py + 1)]), KNIGHT_SHADE, sh=(2.0, 0.0),
            tone=shade(KNIGHT_SHADE, 0.6), line=False)
        L.line([(px + 5, py - 30), (px + 10, py - 2)], fill=shade(KNIGHT_SHADE, 0.8), width=0.7)
        # the knee on the stone (back) and the one raised (front)
        cel(L, Limb([(px + 3, py - 16), (px + 5, py - 2), (px + 13, py - 1)], [4.8, 3.8, 2.8]), shade(k_, 0.3), sh=(1.2, 0.0), line=False)
        cel(L, Limb([(px - 1, py - 16), (px - 9, py - 14), (px - 8, py - 1)], [5.0, 4.0, 3.4]), k_, sh=(1.4, 0.0), tone=KNIGHT_SHADE,
            hi=(1.0, 0), hi_tone=KNIGHT_LIT, line=False)
        cel(L, Poly([(px - 12, py + 1), (px - 11, py - 3), (px - 5, py - 3), (px - 5, py + 1)]), k_, sh=None, line=False)
        # his body, upright, a belt at his waist, the mail of his coif
        body = Poly([(px - 4.5, py - 36), (px + 6.5, py - 36), (px + 7.5, py - 15), (px - 4.5, py - 15)])
        cel(L, body, k_, sh=(2.6, 0.0), tone=KNIGHT_SHADE, hi=(1.2, 0), hi_tone=KNIGHT_LIT, line=False)
        L.line([(px - 4.5, py - 19), (px + 7.5, py - 19)], fill=KNIGHT_SHADE, width=1.2)
        Ell(px - 1, py - 19, 1.4, 1.2).draw(L, fill=KNIGHT_LIT)
        L.line([(px - 2, py - 33), (px + 1, py - 22)], fill=KNIGHT_SHADE, width=0.6)
        # the sword, point down on the stone before his knee, and his arm out to its pommel
        sx = px - 14
        stroke(L, [(sx, py - 22), (sx, py + 2)], 3.2, KNIGHT_SHADE)
        stroke(L, [(sx - 0.4, py - 22), (sx - 0.4, py + 1.5)], 1.6, KNIGHT_LIT)
        cel(L, RRect(sx - 5.5, py - 24, sx + 5.5, py - 21.5, 1.0), k_, sh=None, line=False)
        stroke(L, [(sx, py - 24), (sx, py - 28)], 2.4, KNIGHT_SHADE)
        cel(L, Limb([(px + 1, py - 33), (px - 5, py - 26), (sx + 1, py - 28)], [3.4, 3.0, 2.8]), k_, sh=(1.0, 0.0), tone=KNIGHT_SHADE,
            line=False)
        cel(L, Ell(sx + 0.5, py - 28.5, 3.0, 2.8), KNIGHT_LIT, sh=None, line=False)
        # his great helm, bowed a little toward the sword, its visor's slit, a crest
        helm = Poly([(px - 6.5, py - 47), (px + 5.5, py - 48), (px + 6.5, py - 36), (px - 7.5, py - 37)])
        cel(L, helm, k_, sh=(2.2, 0.0), tone=KNIGHT_SHADE, hi=(1.0, 0), hi_tone=KNIGHT_LIT, line=False)
        L.line([(px - 7.5, py - 42), (px + 0.5, py - 42)], fill=(70, 70, 80), width=1.4)
        L.line([(px - 3, py - 40), (px - 3, py - 37.5)], fill=(70, 70, 80), width=0.8)
        # moss in his folds and on his shoulders
        for (u, v, r) in ((-8, -10, 2.2), (6, -30, 1.8), (11, -3, 2.4), (4, -46, 1.6), (-3, -36, 2.0)):
            Ell(px + u, py + v, r, r * 0.7).draw(L, fill=MOSSY)
            Ell(px + u - r * 0.3, py + v - r * 0.25, r * 0.5, r * 0.3).draw(L, fill=MOSS_LIT)
    done(d, knight, rim=1.0, rim_k=0.6, deep=1.2, deep_k=0.5, lw=1.4)

    # his shield leant on the plinth's lit face, its old paint
    sx_, sy_ = m.at(-0.08, 0.48, 0)

    def shield(L):
        sh_ = Poly([(sx_ - 6, sy_ - 15), (sx_ + 6, sy_ - 16), (sx_ + 5.5, sy_ - 6), (sx_, sy_), (sx_ - 5.5, sy_ - 6)])
        cel(L, sh_, (178, 172, 166), sh=(1.6, 0.0), tone=KNIGHT_SHADE, line=False)
        Poly([(sx_ - 0.8, sy_ - 15.3), (sx_ + 0.8, sy_ - 15.4), (sx_ + 0.8, sy_ - 1), (sx_ - 0.8, sy_ - 1)]).draw(L, fill=(196, 92, 88))
        Poly([(sx_ - 5.6, sy_ - 10.6), (sx_ + 5.6, sy_ - 11.2), (sx_ + 5.6, sy_ - 9.6), (sx_ - 5.6, sy_ - 9.2)]).draw(L, fill=(196, 92, 88))
    done(d, shield, rim=0.6, rim_k=0.5, deep=0, lw=1.0)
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

HAY = (238, 206, 110)
HAY_LIT = (252, 232, 150)
HAY_SHADE = (204, 160, 80)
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
    """A cart's wheel from its rim's points: six spokes, an iron tyre on the rim and the hub, inked round whole."""
    n = len(pts)

    def lay(L):
        for k in range(6):
            p = pts[(k * n // 6) % n]
            stroke(L, [hubp, p], 2.8, shade(col, 0.8))
            stroke(L, [(hubp[0] - 0.4, hubp[1] - 0.4), (p[0] - 0.4, p[1] - 0.4)], 1.0, lit(col, 0.6))
        ring = pts + pts[:1]
        L.line(ring, fill=col, width=4.4)
        L.line([(x * 0.94 + hubp[0] * 0.06, y * 0.94 + hubp[1] * 0.06) for (x, y) in ring], fill=lit(col, 0.6), width=1.0)
        L.line(ring, fill=None if False else IRON, width=1.2)
        cel(L, Ell(hubp[0], hubp[1], 3.2, 3.2), WOOD_DARK, sh=None, line=False)
        Ell(hubp[0] - 0.8, hubp[1] - 0.8, 1.2, 1.2).draw(L, fill=IRON_LIT)
    done(d, lay, rim=0, deep=0, lw=1.0)


@curio("citadel_haywain", size=(140, 130), anchor=(76, 112), cells=rect(3, 2), lands=("fields",), many=5,
       emit=[dict(x=-26, y=-78, sx=18, sy=6, kind="motes", rate=1.5, rgb=(0.93, 0.82, 0.48))])
def citadel_haywain(d, g, m):
    """A two-wheeled cart loaded high with hay, one wheel off and leant against its side, its axle propped on a
    log; a pitchfork stuck in the load and the farmer's straw hat left on it, straw blowing off it."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 54, 21, 68)
    x0, x1, y0, y1, z0, z1 = -2.2, -0.1, -1.25, 0.2, 14, 22
    # the far wheel, still on, under the bed
    _wheel(d, _wheel_pts(m, -1.15, y0 + 0.02, WHEEL_R, WHEEL_R), m.at(-1.15, y0 + 0.02, WHEEL_R), shade(WOOD, 0.5))
    # the shafts, forward to the ground
    for yy in (-1.05, 0.0):
        stroke(d, [m.at(x1 - 0.1, yy, z0 + 2), m.at(0.38, yy, 2)], 3.2, WOOD_DARK)
        stroke(d, [m.at(x1 - 0.1, yy, z0 + 2.6), m.at(0.38, yy, 2.6)], 1.4, WOOD_LIT)
    # the log the near end of the axle rests on, then the bed
    lx, ly = m.at(-1.15, y1 + 0.02, 5)
    cel(d, Limb([(lx - 7, ly + 3), (lx + 7, ly - 1)], 4.8), BARK, sh=(1.0, 1.0), hi=(0.4, 0.4), hi_tone=lit(BARK, 0.6), lw=1.0)
    Ell(lx + 7, ly - 1, 2.0, 4.4).draw(d, fill=END_GRAIN, outline=ink(BARK), width=0.7)

    def bed(L):
        _, lf, _ = box(L, m, x0, y0, x1, y1, z0, z1, WOOD, top=WOOD_LIT, lw=1.1)
        clipped(L, lf, lambda Q: [Q.line([m.at(x0, y1, zz), m.at(x1, y1, zz)], fill=shade(WOOD, 0.8), width=0.7) for zz in (18,)])
        for xx in (-1.9, -1.15, -0.4):
            stroke(L, [m.at(xx, y1, z0), m.at(xx, y1, z1)], 1.4, WOOD_DARK)
    done(d, bed, rim=0, deep=0, lw=1.3)

    # the load: a stack of hay a little past the bed's sides, its top heaped and its edges combed ragged
    hx0, hx1, hy0, hy1, hz = x0 - 0.05, x1 + 0.02, y0 - 0.08, y1 + 0.08, 46
    tx, ty = m.at((hx0 + hx1) / 2, (hy0 + hy1) / 2, hz)

    def load(L):
        tp, lf, rf = box(L, m, hx0, hy0, hx1, hy1, z1 - 1, hz, HAY, top=HAY_LIT, left=HAY, right=HAY_SHADE, lw=1.0)
        heap = [Ell(tx + u, ty + v, rx, ry) for (u, v, rx, ry) in ((-16, 2, 24, 9), (6, -2, 26, 11), (22, 4, 16, 8), (-2, -8, 18, 8))]
        blob(L, heap, HAY_LIT, sh=(0.0, -3.4), tone=HAY, line=False)
        for face, (a0, a1), col in ((lf, ((hx0, hy1), (hx1, hy1)), HAY_SHADE), (rf, ((hx1, hy1), (hx1, hy0)), shade(HAY_SHADE, 0.8))):
            def combs(Q, a0=a0, a1=a1, col=col):
                for i in range(1, 16):
                    t = i / 16.0
                    px_, py_ = a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t
                    for (zz, ln) in ((hz - 4, 7), (hz - 15 - 3 * (i % 2), 6), (z1 + 6, 5)):
                        p0 = m.at(px_, py_, zz)
                        Q.line([p0, (p0[0] + 0.6, p0[1] + ln)], fill=col, width=0.7)
                        Q.line([(p0[0] - 1.2, p0[1] + 1), (p0[0] - 0.8, p0[1] + ln - 1)], fill=HAY_LIT, width=0.4)
            clipped(L, face, combs)
        for (u, v) in ((-20, 0), (-4, -6), (14, -2), (24, 3)):
            L.line([(tx + u, ty + v), (tx + u + 5, ty + v - 2)], fill=HAY_SHADE, width=0.6)
    done(d, load, rim=1.0, rim_k=0.5, deep=1.4, deep_k=0.5, lw=1.5, line=ink(HAY))
    for (px_, py_) in ((hx0 + 0.3, hy1), (hx0 + 1.2, hy1), (hx1, hy0 + 0.6)):
        p0 = m.at(px_, py_, z1 - 1)
        stroke(d, [p0, (p0[0] - 1, p0[1] + 5)], 1.3, HAY)
    # the farmer's straw hat left on the load, a red band round it
    hx_, hy_ = tx - 14, ty - 3

    def hat(L):
        cel(L, Ell(hx_, hy_, 8.5, 3.4), (240, 212, 130), sh=(0.0, -1.2), tone=(214, 180, 96), line=False)
        cel(L, Poly(arc_pts(hx_, hy_ - 0.6, 4.6, 5.2, 180, 360, 10)), (246, 222, 140), sh=(1.4, 0.0), tone=(214, 180, 96), line=False)
        L.line(arc_pts(hx_, hy_ - 1.4, 4.6, 1.6, 0, 180, 8), fill=RED, width=1.4)
    done(d, hat, rim=0, deep=0, lw=1.0)
    # the pitchfork stuck in the top
    fx, fy = tx + 12, ty - 4
    stroke(d, [(fx, fy), (fx + 13, fy - 30)], 2.4, ink(WOOD))
    stroke(d, [(fx, fy), (fx + 13, fy - 30)], 1.2, WOOD_LIT)
    for k in (-1, 0, 1):
        d.line([(fx + k * 2.2, fy), (fx + k * 2.2 - 1.2, fy + 4)], fill=IRON, width=1.1)
    d.line([(fx - 3, fy), (fx + 3, fy)], fill=IRON, width=1.3)
    # the near wheel, off, leant against the bed's side; the axle's end bare over the log
    ex, ey = m.at(-1.15, y1 + 0.02, 9)
    cel(d, Ell(ex, ey, 2.4, 2.4), IRON, sh=None, lw=0.8)
    hx, hy = m.at(-0.5, y1 + 0.14, WHEEL_R - 1)
    pts = [(hx + 2.5 + WHEEL_R * 0.7 * math.cos(t) - 3 * math.sin(t), hy + WHEEL_R * math.sin(t))
           for t in (2 * math.pi * i / 24 for i in range(24))]
    _wheel(d, pts, (hx + 2.5, hy), WOOD)


# -- The apiary ---------------------------------------------------------------------------------------------

from generate_landmarks import lathe  # noqa: E402

SKEP = (226, 180, 92)
THATCH = (208, 170, 92)
THATCH_LIT = (234, 204, 128)
THATCH_SHADE = (164, 124, 68)
HONEY = (246, 168, 40)


@curio("citadel_apiary", size=(104, 120), anchor=(62, 104), cells=rect(2, 1), lands=("orchards",), many=5,
       emit=[dict(x=-20, y=-34, sx=24, sy=10, kind="motes", rate=3.0, rgb=(0.62, 0.46, 0.10))])
def citadel_apiary(d, g, m):
    """Three straw hives on a bench under a little thatched roof on four posts, a crock of honey by them and the
    keeper's veiled hat hung on a post, bees about them."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 4, cy + 3, 34, 14, 68)
    xa, xb, ya, yb = -1.38, 0.38, -0.36, 0.36
    posts = ((xa, ya), (xb, ya), (xa, yb), (xb, yb))

    def back(L):
        for (px, py) in posts[:2]:
            stroke(L, [m.at(px, py, 0), m.at(px, py, 52)], 3.0, WOOD_DARK)
        # the bench: a plank on two trestles
        for xx in (-1.1, 0.1):
            box(L, m, xx - 0.06, -0.26, xx + 0.06, 0.26, 0, 12, WOOD_DARK, lw=0.9)
        box(L, m, -1.3, -0.3, 0.3, 0.3, 12, 15, WOOD, top=WOOD_LIT, lw=1.0)
    done(d, back, rim=0, deep=0, lw=1.2)
    # the hives: skeps of coiled straw, each its little door at its foot, a bee or two at it
    for xx in (-1.0, -0.5, 0.0):
        def skep(L, xx=xx):
            lathe(L, m, xx, 0.0, [(15, 0), (15, 9.5), (22, 10), (29, 8.5), (34, 5.5), (37, 0)], SKEP, top=lit(SKEP, 0.7), lw=1.0,
                  rings=(18, 21, 24, 27, 30, 33), shine=lit(SKEP, 1.0))
            hx, hy = m.at(xx, 0.0, 15)
            cel(L, Poly(arc_pts(hx, hy + 2.5, 2.8, 3.2, 180, 360, 6)), (70, 44, 26), sh=None, line=False)
            for (u, v) in ((3, -3), (-2.5, -5)):
                Ell(hx + u, hy + v, 1.0, 0.7).draw(L, fill=(60, 40, 20))
                Ell(hx + u + 0.2, hy + v - 0.9, 0.8, 0.5).draw(L, fill=(240, 248, 255))
        done(d, skep, rim=0.8, rim_k=0.4, deep=1.2, deep_k=0.5, lw=1.2)
    # the crock of honey on the bench's end, its dipper
    kx, ky = m.at(0.28, 0.12, 15)

    def crock(L):
        lathe(L, m, 0.28, 0.12, [(15, 3.4), (18, 4.6), (22, 4.2), (23, 3.2), (23.5, 3.6)], (196, 120, 80), top=HONEY, lw=0.8)
        stroke(L, [(kx + 1, ky - 8), (kx + 4, ky - 14)], 1.0, WOOD_LIT)
    done(d, crock, rim=0, deep=0, lw=0.9)

    def front(L):
        for (px, py) in posts[2:]:
            stroke(L, [m.at(px, py, 0), m.at(px, py, 52)], 3.2, WOOD_DARK)
            stroke(L, [m.at(px, py, 0), m.at(px, py, 52)], 1.2, WOOD_LIT)
    done(d, front, rim=0, deep=0, lw=0.9)
    # the keeper's hat and veil hung on the near post
    hx, hy = m.at(xb, yb, 40)

    def hat(L):
        over(L, Poly([(hx - 6, hy + 1), (hx + 6, hy + 1), (hx + 7, hy + 12), (hx - 7, hy + 12)]), (250, 250, 244, 150))
        for k in range(4):
            L.line([(hx - 6 + k * 4, hy + 1), (hx - 7 + k * 4.6, hy + 12)], fill=(200, 200, 200), width=0.4)
        cel(L, Ell(hx, hy + 0.6, 7.2, 2.6), (240, 220, 160), sh=(0.0, -1.0), line=False)
        cel(L, Poly(arc_pts(hx, hy, 3.6, 3.8, 180, 360, 8)), (246, 228, 170), sh=(1.0, 0.0), line=False)
    done(d, hat, rim=0, deep=0, lw=0.9)

    # the roof: a gable of thatch along x, its ridge over the bench
    def roof(L):
        z, ridge, o, e = 50, 62, 0.1, 0.12
        near = Poly([m.at(xa - o, 0.0, ridge), m.at(xb + o, 0.0, ridge), m.at(xb + o, yb + e, z), m.at(xa - o, yb + e, z)])
        far = Poly([m.at(xa - o, ya - e, z), m.at(xb + o, ya - e, z), m.at(xb + o, 0.0, ridge), m.at(xa - o, 0.0, ridge)])
        gable = Poly([m.at(xb + o, ya - e, z), m.at(xb + o, 0.0, ridge), m.at(xb + o, yb + e, z)])
        far.draw(L, fill=THATCH_LIT)
        near.draw(L, fill=THATCH)
        gable.draw(L, fill=THATCH_SHADE)
        clipped(L, near, lambda Q: [Q.line([m.at(xa - o + k * 0.22, 0.0, ridge), m.at(xa - o + k * 0.22 - 0.02, yb + e, z)],
                                           fill=THATCH_SHADE, width=0.7) for k in range(1, 9)])
        clipped(L, near, lambda Q: [Q.line([m.at(xa - o + k * 0.22 + 0.06, 0.0, ridge), m.at(xa - o + k * 0.22 + 0.04, yb + e, z)],
                                           fill=THATCH_LIT, width=0.5) for k in range(1, 9)])
        clipped(L, near, lambda Q: Q.line([m.at(xa - o, yb + e - 0.08, z + 1.4), m.at(xb + o, yb + e - 0.08, z + 1.4)], fill=THATCH_SHADE,
                                          width=1.6))
        stroke(L, [m.at(xa - o - 0.02, 0.0, ridge + 1), m.at(xb + o + 0.02, 0.0, ridge + 1)], 2.6, THATCH_SHADE)
        stroke(L, [m.at(xa - o - 0.02, 0.0, ridge + 1.6), m.at(xb + o + 0.02, 0.0, ridge + 1.6)], 0.8, THATCH_LIT)
    done(d, roof, rim=0.8, rim_k=0.5, deep=1.0, deep_k=0.5, lw=1.4)
