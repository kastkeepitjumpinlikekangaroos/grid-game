"""The Wildwood's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Wildwood
is a fairy-tale forest in summer: what is out in it is a traveller's, or the wood's own.

- **The shepherd's caravan**, on the downs: a painted wagon with a round roof, steps down from its door, pots hung
  by it, its chimney smoking.
- **The rowing boat**, out on the lakes: at anchor, bobbing (four frames), a rod over its side, a lantern on its bow.
- **The stag stone**, in the old wood: a mossed stone stag on a plinth, lanterns hung in its antlers, glowing.
- **The snail-shell cottage**, in the glades: a great shell with a round door and window, a crooked chimney
  smoking, toadstools by its step.
- **The old jetty**, in the mire: planks on posts over the mud, crab pots stacked on it, a lantern on a leaning
  pole, reeds, all leaning with the wind.
- **The tinker's cart**, anywhere: a handcart hung with pots and wind chimes, two whirligigs spinning on poles over
  it (four frames)."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from landmarks_wildwood import (BARK, BARK_DARK, LAMP, LAMP_CORE, LEAF, LEAF_DARK, MOSS, MOSS_LIT, WARM, _lantern,
                                _toadstool)

WOOD = (150, 104, 62)
WOOD_DARK = (100, 68, 46)
GREEN = (70, 140, 96)          # the caravan's paint
RED = (200, 64, 54)
YELLOW = (244, 200, 80)
CREAM = (246, 234, 206)
COPPER = (200, 120, 70)
IRON = (84, 88, 100)
STONE = (160, 164, 150)        # the stag's stone, a little green
SHELL = (214, 164, 112)
SHELL_BAND = (176, 110, 80)
MUD = (110, 92, 64)
REED = (104, 150, 70)
RIPPLE = (156, 216, 246)
HULL = (176, 110, 66)


def _lamp_glow(g, x, y, r=11):
    """On the glow: the light of a lantern hung at (x, y) as `_lantern` draws it (its panes from y + 2 to y + 15)."""
    if g is not None:
        glow_dot(g, x + 0.5, y + 8.5, r, (255, 200, 110))
        glow_shape(g, Poly([(x - 4, y + 3), (x + 5, y + 3), (x + 5, y + 14), (x - 4, y + 14)]), LAMP)
        Ell(x + 0.5, y + 8.5, 1.8, 2.2).draw(g, fill=LAMP_CORE)


def _wheel_pts(m, cx, cy, hub, r, n=24):
    """A wheel standing in the plane along x through cell point (cx, cy), its hub `hub` up and `r` units round."""
    return [m.at(cx + r / 24.5 * math.cos(t), cy, hub + r * math.sin(t)) for t in (2 * math.pi * i / n for i in range(n))]


def _wheel(d, pts, hubp, col, spokes=6):
    """A cart's wheel from its rim's points: spokes, the rim and the hub."""
    n = len(pts)
    for k in range(spokes):
        p = pts[(k * n // spokes) % n]
        stroke(d, [hubp, p], 2.4, ink(col))
        stroke(d, [hubp, p], 1.2, col)
    ring = pts + pts[:1]
    d.line(ring, fill=ink(col), width=4.0)
    d.line(ring, fill=col, width=2.4)
    cel(d, Ell(hubp[0], hubp[1], 2.6, 2.6), WOOD_DARK, sh=None, lw=0.8)


def _pot(d, x, y, r, col=IRON):
    """A pot or a pan hung by its handle at (x, y)."""
    d.line([(x, y), (x, y + 3)], fill=(60, 50, 44), width=0.7)
    cel(d, Poly(arc_pts(x, y + 3 + r * 0.3, r, r * 1.0, 0, 180, 10) + [(x - r, y + 3 + r * 0.3)]), col, sh=(r * 0.3, 0.0), lw=0.8)
    d.line([(x - r - 0.5, y + 3 + r * 0.3), (x + r + 0.5, y + 3 + r * 0.3)], fill=ink(col), width=1.0)


# -- The shepherd's caravan ---------------------------------------------------------------------------------

@curio("wildwood_caravan", size=(142, 132), anchor=(80, 116), cells=rect(3, 2), lands=("downs",), many=5,
       emit=[dict(x=-28, y=-96, sx=2, sy=2, kind="mist", rate=2.5, rgb=(0.80, 0.80, 0.82))])
def wildwood_caravan(d, g, m):
    """A shepherd's caravan: a wagon body painted green with red and yellow trim on four wheels, a round roof, a
    door at its front end with steps down from it, pots hung beside it, a chimney smoking."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 56, 20, 60)
    x0, x1, y0, y1, z0, z1 = -2.3, -0.45, -1.2, -0.2, 16, 44
    # the far wheels, then the body
    for xx in (-1.95, -0.85):
        _wheel(d, _wheel_pts(m, xx, y0 + 0.05, 12, 12), m.at(xx, y0 + 0.05, 12), WOOD_DARK)
    _, lf, rf = box(d, m, x0, y0, x1, y1, z0, z1, GREEN, lw=1.3)
    clipped(d, lf, lambda L: [L.line([m.at(x0 + k * 0.26, y1, z0), m.at(x0 + k * 0.26, y1, z1)], fill=shade(GREEN, 0.5), width=0.6)
                              for k in range(1, 7)])
    for (face, a, b) in ((lf, (x0, y1), (x1, y1)), (rf, (x1, y1), (x1, y0))):
        d.line([m.at(a[0], a[1], z1 - 2), m.at(b[0], b[1], z1 - 2)], fill=YELLOW, width=1.6)
        d.line([m.at(a[0], a[1], z0 + 2), m.at(b[0], b[1], z0 + 2)], fill=RED, width=1.6)
    # a window in its side, shuttered red
    win = Poly([m.at(-1.75, y1, 26), m.at(-1.35, y1, 26), m.at(-1.35, y1, 37), m.at(-1.75, y1, 37)])
    cel(d, win, CREAM, sh=None, lw=0.9)
    for (u0, u1) in ((-1.92, -1.77), (-1.33, -1.18)):
        cel(d, Poly([m.at(u0, y1, 26), m.at(u1, y1, 26), m.at(u1, y1, 37), m.at(u0, y1, 37)]), RED, sh=None, lw=0.8)
    # its door in the front end, and the steps down from it
    door = Poly([m.at(x1, -0.9, z0 + 1), m.at(x1, -0.5, z0 + 1), m.at(x1, -0.5, z1 - 4), m.at(x1, -0.9, z1 - 4)])
    cel(d, door, RED, sh=None, lw=1.0)
    d.line([m.at(x1, -0.7, z0 + 2), m.at(x1, -0.7, z1 - 5)], fill=ink(RED), width=0.6)
    for k in range(3):
        xs = x1 + 0.12 + k * 0.17
        box(d, m, xs - 0.08, -0.88, xs + 0.08, -0.52, 0, z0 - 4 - k * 4.5, WOOD, lw=0.9)
    # the round roof along it, its end showing over the door
    def arch(xx, k=12):
        return [m.at(xx, y0 - 0.1 + (y1 - y0 + 0.2) * (0.5 - 0.5 * math.cos(math.pi * i / k)), z1 + 13 * math.sin(math.pi * i / k))
                for i in range(k + 1)]
    roof = Poly(arch(x0 - 0.12) + arch(x1 + 0.12)[::-1])
    cel(d, roof, RED, sh=(0.0, -4.0), tone=lit(RED, 0.3), lw=1.4)
    cel(d, Poly(arch(x1 + 0.12)), CREAM, sh=None, lw=1.1)
    # the chimney through the roof, back toward its rear
    sx, sy = m.at(-1.95, -0.7, z1 + 12)
    stroke(d, [(sx, sy + 2), (sx, sy - 14)], 3.6, ink(IRON))
    stroke(d, [(sx, sy + 2), (sx, sy - 14)], 2.2, IRON)
    # the near wheels
    for xx in (-1.95, -0.85):
        _wheel(d, _wheel_pts(m, xx, y1 + 0.05, 12, 12), m.at(xx, y1 + 0.05, 12), WOOD_DARK)
    # pots hung by the door on the side
    for (k, xx) in enumerate((-0.95, -0.7)):
        px, py = m.at(xx, y1 + 0.02, z1 - 6)
        _pot(d, px, py, 3.2 + k, (COPPER, IRON)[k])


# -- The rowing boat ----------------------------------------------------------------------------------------

def _beam(s):
    """Half the boat's beam, in cells, `s` along it from its stern (-1) to its bow (1)."""
    return 0.4 * max(0.0, 1 - ((s + 0.15) / 1.15) ** 2) ** 0.55 + (0.08 if s < -0.85 else 0.0)


@curio("wildwood_rowboat", size=(112, 84), anchor=(64, 64), cells=rect(2, 1), lands=("lakes",), many=5, on="water",
       frames=4, fps=4)
def wildwood_rowboat(d, g, m):
    """A rowing boat at anchor, bobbing: its oars shipped, a rod propped over its side, a lantern on a pole at its
    bow, ripples round it."""
    bob = 2.4 * math.sin(2 * math.pi * m.phase)
    roll = 1.2 * math.cos(2 * math.pi * m.phase)
    mx, L = -0.5, 0.95
    wx, wy = m.at(mx, 0)
    # ripples round its waterline (they swell and ease with it)
    for (rx, ry, w) in ((44 + bob, 15 + bob * 0.4, 1.4), (36, 12, 1.0)):
        Ell(wx, wy + 1, rx, ry).draw(d, fill=None, outline=RIPPLE, width=w)
    ss = [i / 12.0 * 2 - 1 for i in range(13)]

    def pt(s, side, z):
        return (lambda p: (p[0], p[1] - bob + side * roll * z / 12.0))(m.at(mx + s * L, side * _beam(s) * (0.82 if z < 6 else 1.0), z))
    gun_far = [pt(s, -1, 12) for s in ss]
    gun_near = [pt(s, 1, 12) for s in ss]
    water_near = [pt(s, 1, 0) for s in ss]
    # its inside, then its near side over it
    cel(d, Poly(gun_far + gun_near[::-1]), (126, 80, 52), sh=None, lw=1.2)
    for s in (-0.55, 0.05, 0.55):
        d.line([pt(s, -1, 10), pt(s, 1, 10)], fill=WOOD, width=2.4)
    for (k, s0) in enumerate((-0.4, -0.3)):
        stroke(d, [pt(s0, -0.4 + k * 0.3, 11), pt(s0 + 0.9, -0.5 + k * 0.3, 12)], 1.6, (210, 170, 110))
    side = Poly(gun_near + water_near[::-1])
    cel(d, side, HULL, sh=None, lw=1.3)
    clipped(d, side, lambda L_: [L_.line([pt(s, 1, z) for s in ss], fill=shade(HULL, 0.6), width=0.6) for z in (4, 8)])
    d.line(gun_near, fill=(236, 220, 180), width=1.6)
    # the waterline lapping its side
    lap = [(x, y + 1) for (x, y) in water_near]
    d.line(lap, fill=RIPPLE, width=1.4)
    # the rod, propped over the stern quarter, its line down to the water
    rb = pt(-0.7, 0.3, 12)
    tip = (rb[0] - 20, rb[1] - 16)
    stroke(d, [rb, tip], 1.2, WOOD_DARK)
    d.line([tip, (tip[0] - 2, wy + 10)], fill=(240, 240, 240), width=0.4)
    Ell(tip[0] - 2, wy + 10, 1.5, 0.8).draw(d, fill=RED)
    # the lantern on its little pole at the bow
    bx, by = pt(0.85, 0, 12)
    stroke(d, [(bx, by), (bx + 1, by - 22)], 1.6, WOOD_DARK)
    d.line([(bx + 1, by - 22), (bx + 6, by - 22)], fill=WOOD_DARK, width=1.2)
    _lantern(d, bx + 5.5, by - 22, 2)


# -- The stag stone -----------------------------------------------------------------------------------------

@curio("wildwood_stag", size=(124, 150), anchor=(66, 134), cells=rect(2, 1), lands=("oldwood",), many=5,
       glow=dict(period=2600, lo=0.45, hi=1.0, blend="over"))
def wildwood_stag(d, g, m):
    """A stag of mossed stone standing on a plinth, his head up, lanterns hung in the tines of his antlers."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 4, cy + 3, 34, 12, 60)
    box(d, m, -1.42, -0.42, 0.42, 0.42, 0, 14, mix(STONE, (120, 120, 110), 0.3), lw=1.3)
    px, py = m.at(-0.5, 0, 14)
    k_ = STONE
    # his far legs, his body, his near legs
    for (u, k) in ((-17, 0), (13, 0)):
        cel(d, Limb([(px + u + 3, py - 26), (px + u + 4, py - 12), (px + u + 3, py)], [3.0, 2.0, 1.8]), shade(k_, 0.4), sh=None, lw=1.0)
    body = Poly(arc_pts(px, py - 32, 26, 11, 0, 360, 24))
    cel(d, body, k_, sh=(4.0, 1.0), hi=(1.4, 1.2), lw=1.4)
    for (u, k) in ((-20, 0), (16, 0)):
        cel(d, Limb([(px + u, py - 28), (px + u - 1, py - 12), (px + u, py)], [3.4, 2.2, 2.0]), k_, sh=(1.0, 0.0), lw=1.1)
    # the neck up to his head, facing left, his ear, his muzzle
    neck = Limb([(px - 18, py - 36), (px - 24, py - 50), (px - 27, py - 60)], [7.0, 5.6, 4.8])
    cel(d, neck, k_, sh=(2.0, 0.0), hi=(1.0, 0), lw=1.3)
    head = Poly([(px - 31, py - 66), (px - 22, py - 66), (px - 22, py - 58), (px - 34, py - 54), (px - 40, py - 55), (px - 40, py - 59)])
    cel(d, head, k_, sh=(1.5, 0.0), hi=(1.0, 0), lw=1.3)
    cel(d, Poly([(px - 22, py - 64), (px - 15, py - 70), (px - 19, py - 62)]), k_, sh=None, lw=1.0)
    Ell(px - 31, py - 62, 1.2, 1.0).draw(d, fill=ink(k_))
    stroke(d, [(px + 25, py - 36), (px + 29, py - 30)], 3.0, k_)
    # his antlers: two beams, each with tines, a lantern hung in each
    tips = []
    for (side, bx) in ((-1, px - 29), (1, px - 25)):
        root = (bx, py - 67)
        beam = [root, (bx + side * 5 - 2, py - 78), (bx + side * 9, py - 89), (bx + side * 11 + 2, py - 99)]
        cel(d, Limb(beam, [2.4, 2.0, 1.6, 1.0]), lit(k_, 0.2), sh=None, lw=1.0)
        for (i, (tu, tv)) in enumerate(((side * 7 - 3, -6), (side * 7 + 2, -8), (side * 6 + 3, -6))):
            b = beam[i + 1]
            cel(d, Limb([b, (b[0] + tu * 0.6, b[1] + tv * 0.6), (b[0] + tu, b[1] + tv)], [1.6, 1.2, 0.6]), lit(k_, 0.2), sh=None, lw=0.9)
            tips.append((b[0] + tu * 0.5, b[1] + tv * 0.5))
    # moss on his back and the plinth
    for (u, v, r) in ((-6, -42, 6), (10, -41, 5), (-20, -46, 3), (8, -22, 3)):
        Ell(px + u, py + v, r, r * 0.5).draw(d, fill=MOSS, outline=ink(MOSS), width=0.5)
    for (x_, y_) in (m.at(-1.2, 0.42, 14), m.at(0.0, 0.42, 14)):
        blob(d, [Ell(x_, y_ - 1, 7, 3), Ell(x_ + 5, y_ + 2, 4, 3)], MOSS_LIT, sh=None, lw=0.7, line_color=ink(MOSS))
    for (k, (tx, ty)) in enumerate((tips[1], tips[4])):
        drop = 6 + 3 * k
        _lantern(d, tx, ty, drop)
        _lamp_glow(g, tx + 0.5, ty + drop)


# -- The snail-shell cottage --------------------------------------------------------------------------------

@curio("wildwood_snail", size=(116, 132), anchor=(58, 116), cells=rect(2, 2), lands=("glades",), many=5,
       glow=dict(period=2400, lo=0.4, hi=1.0, blend="over"),
       emit=[dict(x=16, y=-104, sx=2, sy=2, kind="mist", rate=2.0, rgb=(0.82, 0.82, 0.84))])
def wildwood_snail(d, g, m):
    """A snail's shell as big as a cottage lying on the grass, a round door and a round window in it, a crooked
    little chimney smoking out of its top and toadstools by its step."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 4, 40, 16, 62)
    sx, sy, R = cx - 2, cy - 38, 36
    shell = Ell(sx, sy, R, R * 0.96)
    cel(d, shell, SHELL, sh=(7.0, 3.0), tone=shade(SHELL, 0.9), hi=(2.0, 1.5), lw=1.5)
    # its spiral: bands winding in to its middle
    pts = []
    for i in range(80):
        a = math.radians(200 + i * 12)
        r = R * (0.92 - i * 0.0105)
        pts.append((sx + 4 + r * math.cos(a) * 0.95, sy - 2 + r * math.sin(a) * 0.92))
    clipped(d, shell, lambda L: L.line(pts, fill=SHELL_BAND, width=3.2))
    clipped(d, shell, lambda L: L.line([(x + 1.4, y + 1.4) for (x, y) in pts], fill=ink(SHELL), width=0.7))
    # the door at its foot, a round window over it
    door = Poly(arc_pts(sx - 6, cy - 14, 9, 11, 180, 360, 12) + [(sx + 3, cy - 2), (sx - 15, cy - 2)])
    cel(d, door, (130, 84, 60), sh=(1.4, 0.0), lw=1.2)
    d.line([(sx - 6, cy - 24), (sx - 6, cy - 3)], fill=ink((130, 84, 60)), width=0.6)
    Ell(sx - 2, cy - 12, 1.2, 1.2).draw(d, fill=YELLOW)
    wx, wy = sx + 14, sy - 6
    win = Ell(wx, wy, 6.5, 6.5)
    cel(d, win, LAMP, sh=None, lw=1.1, line_color=WOOD_DARK)
    d.line([(wx - 6.5, wy), (wx + 6.5, wy)], fill=WOOD_DARK, width=0.9)
    d.line([(wx, wy - 6.5), (wx, wy + 6.5)], fill=WOOD_DARK, width=0.9)
    if g is not None:
        glow_shape(g, win, LAMP)
        glow_dot(g, wx, wy, 11, (255, 200, 110))
    # its step
    cel(d, Ell(sx - 6, cy, 12, 4), (168, 160, 150), sh=(0.8, 0.6), lw=1.0)
    # the chimney, crooked, out of the shell's top
    ch = [(sx + 14, sy - 26), (sx + 16, sy - 36), (sx + 13, sy - 44), (sx + 16, sy - 52)]
    cel(d, Limb(ch, [3.4, 3.0, 2.8, 3.0]), (170, 110, 90), sh=(1.0, 0.0), lw=1.1)
    cel(d, RRect(ch[-1][0] - 4, ch[-1][1] - 3, ch[-1][0] + 4, ch[-1][1] + 1, 1), (150, 96, 80), sh=None, lw=0.9)
    # toadstools by the step
    for (x, y, h, r, seed) in ((0.3, -0.1, 14, 14, 2.0), (0.25, 0.3, 9, 10, 3.0), (-0.1, 0.35, 7, 8, 5.0)):
        _toadstool(d, None, m, x, y, h, r, seed)


# -- The old jetty ------------------------------------------------------------------------------------------

@curio("wildwood_jetty", size=(130, 128), anchor=(80, 108), cells=rect(3, 1), lands=("mire",), many=4, sway=2.0,
       glow=dict(period=1900, lo=0.4, hi=1.0, blend="over"))
def wildwood_jetty(d, g, m):
    """A few planks on posts over the mud, crab pots stacked on it, a lantern hung from a leaning pole at its end,
    reeds growing up round it."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 2, 54, 14, 40)
    over(d, Ell(cx, cy + 1, 44, 11), MUD + (170,))
    over(d, Ell(cx + 10, cy + 2, 20, 4.5), (140, 126, 96, 170))
    x0, x1, y0, y1, z = -2.4, 0.3, -0.35, 0.35, 10
    # the far posts, the deck, the near posts
    for xx in (-2.2, -1.2, -0.2):
        stroke(d, [m.at(xx, y0 + 0.05, 0), m.at(xx, y0 + 0.05, z + 4)], 3.4, WOOD_DARK)
    tp, lf, rf = box(d, m, x0, y0, x1, y1, z - 2, z, WOOD, top=(170, 130, 88), lw=1.2)
    for k in range(1, 9):
        xx = x0 + k * 0.3
        d.line([m.at(xx, y0, z), m.at(xx + 0.02, y1, z)], fill=shade((170, 130, 88), 0.6), width=0.7)
    for xx in (-2.2, -1.2, -0.2):
        stroke(d, [m.at(xx, y1 - 0.05, 0), m.at(xx, y1 - 0.05, z + 3)], 3.4, WOOD_DARK)
        stroke(d, [m.at(xx, y1 - 0.05, 0.5), m.at(xx, y1 - 0.05, z + 3)], 1.4, WOOD)
    # crab pots: three cages of withy and net, two side by side and one on them
    for (xa, za) in ((-2.15, z), (-1.65, z), (-1.92, z + 12)):
        tp, lf_, rf_ = box(d, m, xa, -0.28, xa + 0.42, 0.18, za, za + 12, (176, 140, 90), lw=1.0)
        for face in (lf_, rf_, tp):
            clipped(d, face, lambda L, xa=xa, za=za: [L.line([m.at(xa + k * 0.1, -0.3, za), m.at(xa + k * 0.1, 0.2, za + 12)], fill=(96, 70, 46), width=0.5)
                                                      for k in range(-5, 10)] + [L.line([m.at(xa + k * 0.1, 0.2, za), m.at(xa + k * 0.1, -0.3, za + 12)], fill=(96, 70, 46), width=0.5)
                                                                                 for k in range(-5, 10)])
        d.line([m.at(xa, 0.18, za + 6), m.at(xa + 0.42, 0.18, za + 6)], fill=(110, 80, 50), width=1.0)
    # the leaning pole and its lantern
    p0 = m.at(0.1, 0.2, z)
    p1 = (p0[0] - 12, p0[1] - 62)
    stroke(d, [p0, p1], 2.8, ink(WOOD_DARK))
    stroke(d, [p0, p1], 1.8, WOOD_DARK)
    stroke(d, [p1, (p1[0] + 12, p1[1] - 2)], 1.6, WOOD_DARK)
    _lantern(d, p1[0] + 11, p1[1] - 2, 5)
    _lamp_glow(g, p1[0] + 11, p1[1] + 3)
    # reeds out of the mud along its near side
    for (k, (xx, yy)) in enumerate(((-2.55, 0.4), (-2.4, 0.42), (-0.6, 0.42), (0.35, 0.1), (0.4, -0.2))):
        bx, by = m.at(xx, yy)
        for j in range(4):
            a = math.radians(-100 + (j - 1.5) * 12 + 5 * ((k * 3 + j) % 3))
            ln = 18 + 6 * ((k + j) % 3)
            tip = (bx + ln * math.cos(a), by + ln * math.sin(a))
            cel(d, Limb([(bx + j - 1.5, by), tip], [1.6, 0.4]), REED, sh=None, lw=0.7)
        cel(d, Limb([(bx, by - 10), (bx + 1, by - 22)], 1.8), (120, 84, 52), sh=None, lw=0.6)


# -- The tinker's cart --------------------------------------------------------------------------------------

WHIRL = ((214, 64, 60), (246, 204, 72), (72, 140, 210), (90, 176, 96))


def _whirligig(d, x, y, r, turn):
    """A whirligig seen face on, four sails round its hub at (x, y), `turn` radians round."""
    for k in range(4):
        a = turn + k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        pa, pb = -sa, ca
        pts = [(x + ca * 2, y + sa * 2), (x + ca * r, y + sa * r), (x + ca * r * 0.8 + pa * r * 0.42, y + sa * r * 0.8 + pb * r * 0.42),
               (x + ca * r * 0.25 + pa * r * 0.2, y + sa * r * 0.25 + pb * r * 0.2)]
        cel(d, Poly(pts), WHIRL[k], sh=None, lw=0.8)
    cel(d, Ell(x, y, 2.2, 2.2), WOOD_DARK, sh=None, lw=0.7)


@curio("wildwood_tinker", size=(128, 160), anchor=(74, 142), cells=rect(3, 1), lands=(), many=2, frames=4, fps=8)
def wildwood_tinker(d, g, m):
    """A tinker's handcart under a frame hung with pots, pans and a ring of wind chimes, two whirligigs on poles
    over it spinning in the wind."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 2, 48, 14, 58)
    x0, x1, y0, y1 = -2.1, -0.4, -0.32, 0.32
    turn = m.phase * math.pi / 2
    # the far wheel, the shafts to the ground, the box
    _wheel(d, _wheel_pts(m, -1.25, y0 - 0.02, 12, 12), m.at(-1.25, y0 - 0.02, 12), WOOD_DARK)
    for yy in (y0 + 0.08, y1 - 0.08):
        stroke(d, [m.at(x1, yy, 14), m.at(0.4, yy, 2)], 2.6, WOOD_DARK)
    _, lf, _ = box(d, m, x0, y0, x1, y1, 10, 26, (90, 120, 160), lw=1.3)
    clipped(d, lf, lambda L: L.line([m.at(x0, y1, 18), m.at(x1, y1, 18)], fill=YELLOW, width=1.4))
    # the frame over it: two uprights and a rail, pots and chimes hung along it
    for xx in (x0 + 0.1, x1 - 0.1):
        stroke(d, [m.at(xx, 0, 26), m.at(xx, 0, 64)], 2.4, WOOD_DARK)
    a, b = m.at(x0 + 0.1, 0, 62), m.at(x1 - 0.1, 0, 62)
    stroke(d, [a, b], 2.4, WOOD)
    for (k, t) in enumerate((0.15, 0.32, 0.5, 0.68, 0.85)):
        hx, hy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if k == 2:
            # the chimes: a ring and five tubes of brass
            d.line([(hx, hy), (hx, hy + 4)], fill=(60, 50, 44), width=0.6)
            cel(d, Ell(hx, hy + 5, 5, 1.6), (200, 170, 90), sh=None, lw=0.6)
            for j in range(5):
                u = (j - 2) * 2.2
                stroke(d, [(hx + u, hy + 6), (hx + u, hy + 14 + (j % 3) * 3)], 1.4, (214, 184, 100))
        else:
            _pot(d, hx, hy, 3.4 + (k % 2), (COPPER, IRON, COPPER, IRON, COPPER)[k])
    # goods in the box: a roll of cloth, a coil of wire, a bundle of brooms
    tx, ty = m.at(-1.25, 0, 26)
    cel(d, Limb([(tx - 18, ty + 2), (tx - 2, ty - 4)], 4.0), RED, sh=(0.8, 0.6), lw=1.0)
    cel(d, Ell(tx + 8, ty - 2, 6, 3.5), COPPER, sh=None, lw=0.9)
    # the near wheel
    _wheel(d, _wheel_pts(m, -1.25, y1 + 0.02, 12, 12), m.at(-1.25, y1 + 0.02, 12), WOOD_DARK)
    # the whirligigs on their poles at the back and the front, turning
    for (k, (xx, h)) in enumerate(((x0 + 0.05, 92), (x1 - 0.15, 84))):
        p0, p1 = m.at(xx, y0 + 0.05, 26), m.at(xx, y0 + 0.05, h)
        stroke(d, [p0, p1], 1.8, WOOD_DARK)
        _whirligig(d, p1[0], p1[1], 12 - k * 2, turn + k * 0.4)
