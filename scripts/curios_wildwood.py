"""The Wildwood's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Wildwood
is a fairy-tale forest in summer: what is out in it is a traveller's, or the wood's own.

- **The shepherd's caravan**, on the downs: a bow-topped wagon painted green with gold scrolls, red wheels with gold
  rims, a lit window with a box of flowers under it, steps down from its door, a crook leant by them, pots hung by
  it, its chimney smoking.
- **The rowing boat**, out on the lakes: varnished, a white stripe along it, at anchor and bobbing (four frames), its
  oars shipped, a rod over its side with its float bobbing, a lantern on its bow.
- **The stag stone**, in the old wood: a stag carved in stone standing proud on a plinth, moss down his back and ivy
  up the plinth, lanterns hung in his antlers, glowing.
- **The snail-shell cottage**, in the glades: a great banded shell with a round green door and a round window lit,
  a flower box, a crooked chimney smoking, a lantern by the door and toadstools by its step.
- **The old jetty**, in the mire: weathered planks on mossy posts over the mud, wicker creels and a coil of rope
  on it, a lantern on a leaning pole, reeds and bulrushes, all leaning with the wind.
- **The tinker's cart**, anywhere: a handcart painted blue and gold, a frame over it hung with copper pots and a ring
  of wind chimes, bolts of cloth in it, two whirligigs spinning on poles over it (four frames).

Drawn on the finish (generate_landmarks `done`): each mass on a layer of its own, lit along its upper left edge,
shaded along its lower right and inked round whole, its own lines inside it lighter."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, bez, blob, box, cel, clipped, curio, done, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, leaf, lit, mix, over, pool, rect, shade, stroke)
from landmarks_wildwood import (BARK, BARK_DARK, LAMP, LAMP_CORE, LEAF, LEAF_DARK, MOSS, MOSS_LIT, WARM, _lantern,
                                _toadstool)

WOOD = (156, 108, 66)
WOOD_LIT = (196, 150, 100)
WOOD_DARK = (100, 68, 46)
WEATHERED = (170, 150, 120)     # the jetty's planks, silvered
WEATHERED_LIT = (204, 188, 158)
GREEN = (60, 140, 92)           # the caravan's paint
GREEN_LIT = (96, 178, 116)
GREEN_SHADE = (40, 100, 80)
RED = (204, 62, 52)
RED_LIT = (236, 104, 84)
RED_SHADE = (150, 40, 46)
YELLOW = (246, 204, 80)
GOLD = (236, 186, 70)
CREAM = (248, 236, 208)
COPPER = (214, 128, 72)
IRON = (84, 88, 100)
BLUE = (70, 116, 186)
BLUE_LIT = (110, 156, 220)
BLUE_SHADE = (48, 80, 146)
STONE = (168, 172, 158)         # the stag's stone, a little green
STONE_LIT = (208, 212, 196)
STONE_SHADE = (122, 128, 122)
SHELL = (222, 170, 112)
SHELL_LIT = (246, 206, 150)
SHELL_SHADE = (180, 122, 88)
SHELL_BAND = (176, 102, 74)
MUD = (110, 92, 64)
REED = (104, 154, 70)
RIPPLE = (156, 216, 246)
HULL = (188, 118, 66)
HULL_LIT = (224, 160, 100)
HULL_SHADE = (138, 82, 50)
WICKER = (196, 156, 96)
ROPE = (204, 170, 112)
FLOWERS = ((240, 80, 96), (250, 210, 70), (250, 250, 244), (170, 120, 230))


def _lamp_glow(g, x, y, r=11):
    """On the glow: the light of a lantern hung at (x, y) as `_lantern` draws it (its panes from y + 2 to y + 15)."""
    if g is not None:
        glow_dot(g, x + 0.5, y + 8.5, r, (255, 200, 110))
        glow_shape(g, Poly([(x - 4, y + 3), (x + 5, y + 3), (x + 5, y + 14), (x - 4, y + 14)]), LAMP)
        Ell(x + 0.5, y + 8.5, 1.8, 2.2).draw(g, fill=LAMP_CORE)


def _wheel_pts(m, cx, cy, hub, r, n=24):
    """A wheel standing in the plane along x through cell point (cx, cy), its hub `hub` up and `r` units round."""
    return [m.at(cx + r / 24.5 * math.cos(t), cy, hub + r * math.sin(t)) for t in (2 * math.pi * i / n for i in range(n))]


def _wheel(d, pts, hubp, col, spokes=8, rim=None):
    """A painted cart wheel from its rim's points: spokes in `col`, its rim (in `rim`), a hub, inked round whole."""
    rim = rim or col
    n = len(pts)

    def lay(L):
        for k in range(spokes):
            p = pts[(k * n // spokes) % n]
            stroke(L, [hubp, p], 2.4, shade(col, 1.0))
            stroke(L, [(hubp[0] - 0.3, hubp[1] - 0.3), (p[0] - 0.3, p[1] - 0.3)], 1.0, lit(col, 0.6))
        ring = pts + pts[:1]
        L.line(ring, fill=shade(rim, 1.0), width=4.2)
        L.line([(x - 0.4, y - 0.5) for (x, y) in ring[n // 2:]], fill=lit(rim, 0.6), width=1.4)
        L.line([(x - 0.2, y - 0.2) for (x, y) in ring[:n // 2 + 1]], fill=rim, width=2.0)
        cel(L, Ell(hubp[0], hubp[1], 3.0, 3.0), WOOD_DARK, sh=None, line=False)
        Ell(hubp[0] - 0.6, hubp[1] - 0.6, 1.2, 1.2).draw(L, fill=GOLD)
    done(d, lay, rim=0, deep=0, lw=1.0)


def _pot(d, x, y, r, col=IRON):
    """A pot or a pan hung by its handle at (x, y): round-bellied, a glint on its lit side, its rim."""
    def lay(L):
        L.line([(x, y), (x, y + 3)], fill=(60, 50, 44), width=0.8)
        belly = Poly(arc_pts(x, y + 3 + r * 0.3, r, r * 1.0, 0, 180, 10) + [(x - r, y + 3 + r * 0.3)])
        cel(L, belly, col, sh=(r * 0.4, 0.0), tone=shade(col, 1.1), line=False)
        L.line([(x - r - 0.6, y + 3 + r * 0.3), (x + r + 0.6, y + 3 + r * 0.3)], fill=shade(col, 1.4), width=1.2)
        Ell(x - r * 0.45, y + 3 + r * 0.8, r * 0.2, r * 0.32).draw(L, fill=lit(col, 1.6))
    done(d, lay, rim=0, deep=0, lw=0.9)


def _flowerbox(L, a, b, h=4.0):
    """A box of flowers under a window, from (a) to (b) on the screen: its planks and the blooms heaped over it."""
    box_ = Poly([a, b, (b[0], b[1] + h), (a[0], a[1] + h)])
    cel(L, box_, WOOD, sh=None, line=False)
    L.line([(a[0], a[1] + h * 0.5), (b[0], b[1] + h * 0.5)], fill=WOOD_DARK, width=0.5)
    n = 7
    for i in range(n):
        t = (i + 0.5) / n
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        Ell(x, y - 0.6, 2.2, 1.6).draw(L, fill=LEAF)
        Ell(x + 0.6 * ((i % 2) * 2 - 1), y - 2.0, 1.5, 1.3).draw(L, fill=FLOWERS[i % len(FLOWERS)])



# -- The shepherd's caravan ---------------------------------------------------------------------------------

def _scroll(L, x, y, s, col):
    """A painted scroll (a pair of curls) centred at (x, y), `s` across."""
    for side in (-1, 1):
        pts = [(x + side * s * (0.1 + 0.4 * t) + side * s * 0.18 * math.sin(t * 6.0), y - s * 0.25 * math.cos(t * 6.0) * (1 - t))
               for t in (i / 8.0 for i in range(9))]
        L.line(pts, fill=col, width=0.8)
    Ell(x, y, s * 0.08, s * 0.08).draw(L, fill=col)


@curio("wildwood_caravan", size=(142, 132), anchor=(80, 116), cells=rect(3, 2), lands=("downs",), many=5,
       emit=[dict(x=-28, y=-96, sx=2, sy=2, kind="mist", rate=2.5, rgb=(0.80, 0.80, 0.82))])
def wildwood_caravan(d, g, m):
    """A shepherd's caravan: a wagon body painted green with gold scrolls on four red wheels, a bowed roof, a lit
    window with flowers under it, a door at its front end with steps down from it and a crook leant there, pots
    hung beside it, a chimney smoking."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 56, 20, 64)
    x0, x1, y0, y1, z0, z1 = -2.3, -0.45, -1.2, -0.2, 16, 44
    # the far wheels, then the body
    for xx in (-1.95, -0.85):
        _wheel(d, _wheel_pts(m, xx, y0 + 0.05, 12, 12), m.at(xx, y0 + 0.05, 12), RED_SHADE, rim=shade(GOLD, 0.6))

    def body(L):
        _, lf, rf = box(L, m, x0, y0, x1, y1, z0, z1, GREEN, top=GREEN_LIT, left=GREEN, right=GREEN_SHADE, lw=1.2)
        clipped(L, lf, lambda Q: [Q.line([m.at(x0 + k * 0.26, y1, z0), m.at(x0 + k * 0.26, y1, z1)], fill=shade(GREEN, 0.5), width=0.6)
                                  for k in range(1, 7)])
        for (a, b, faces) in (((x0, y1), (x1, y1), lf), ((x1, y1), (x1, y0), rf)):
            L.line([m.at(a[0], a[1], z1 - 2), m.at(b[0], b[1], z1 - 2)], fill=YELLOW, width=1.8)
            L.line([m.at(a[0], a[1], z0 + 2), m.at(b[0], b[1], z0 + 2)], fill=RED, width=2.0)
        # gold scrolls painted on its side
        for xx in (-2.08, -1.0):
            _scroll(L, *m.at(xx, y1, 22), 10, GOLD)
        # a window in its side, lit, shuttered red, a box of flowers under it
        win = Poly([m.at(-1.75, y1, 26), m.at(-1.35, y1, 26), m.at(-1.35, y1, 37), m.at(-1.75, y1, 37)])
        cel(L, win, LAMP, sh=None, lw=0.9, line_color=(96, 58, 36))
        L.line([m.at(-1.55, y1, 26), m.at(-1.55, y1, 37)], fill=(110, 70, 40), width=0.7)
        L.line([m.at(-1.75, y1, 31.5), m.at(-1.35, y1, 31.5)], fill=(110, 70, 40), width=0.7)
        for (u0, u1) in ((-1.92, -1.77), (-1.33, -1.18)):
            cel(L, Poly([m.at(u0, y1, 26), m.at(u1, y1, 26), m.at(u1, y1, 37), m.at(u0, y1, 37)]), RED, sh=None, lw=0.8)
        _flowerbox(L, m.at(-1.8, y1 + 0.02, 25.5), m.at(-1.3, y1 + 0.02, 25.5), 3.6)
        # its door in the front end, its frame gold
        door = Poly([m.at(x1, -0.9, z0 + 1), m.at(x1, -0.5, z0 + 1), m.at(x1, -0.5, z1 - 4), m.at(x1, -0.9, z1 - 4)])
        Poly([m.at(x1, -0.95, z0 + 0.5), m.at(x1, -0.45, z0 + 0.5), m.at(x1, -0.45, z1 - 3), m.at(x1, -0.95, z1 - 3)]).draw(L, fill=GOLD)
        cel(L, door, RED, sh=None, lw=0.9)
        L.line([m.at(x1, -0.7, z0 + 2), m.at(x1, -0.7, z1 - 5)], fill=RED_SHADE, width=0.6)
        Ell(*m.at(x1, -0.84, 29), 0.9, 0.9).draw(L, fill=GOLD)
    done(d, body, rim=1.0, rim_k=0.7, deep=1.4, deep_k=0.5, lw=1.5)
    # the steps down from it
    def steps(L):
        for k in range(3):
            xs = x1 + 0.12 + k * 0.17
            box(L, m, xs - 0.08, -0.88, xs + 0.08, -0.52, 0, z0 - 4 - k * 4.5, WOOD, top=WOOD_LIT, lw=0.9)
    done(d, steps, rim=0, deep=0, lw=1.1)

    # the bowed roof along it, red with a gold edge, its end over the door carved with a sunburst
    def arch(xx, k=12):
        return [m.at(xx, y0 - 0.1 + (y1 - y0 + 0.2) * (0.5 - 0.5 * math.cos(math.pi * i / k)), z1 + 13 * math.sin(math.pi * i / k))
                for i in range(k + 1)]

    def roof(L):
        top = Poly(arch(x0 - 0.12) + arch(x1 + 0.12)[::-1])
        cel(L, top, RED, sh=(0.0, -4.4), tone=RED_LIT, line=False)
        for k in range(1, 6):
            L.line(arch(x0 - 0.12 + k * (x1 - x0 + 0.24) / 6.0), fill=RED_SHADE, width=0.6)
        end = Poly(arch(x1 + 0.12))
        cel(L, end, CREAM, sh=None, line=False)
        ex, ey = m.at(x1 + 0.12, (y0 + y1) / 2, z1 + 1)
        for k in range(7):
            a = math.radians(196 + k * 25)
            L.line([(ex, ey), (ex + 8.5 * math.cos(a), ey + 8.5 * math.sin(a))], fill=GOLD, width=1.0)
        Ell(ex, ey, 2.2, 2.0).draw(L, fill=RED)
        L.line(arch(x1 + 0.12), fill=GOLD, width=1.4)
    done(d, roof, rim=0.8, rim_k=0.5, deep=0, lw=1.5)
    # the chimney through the roof, back toward its rear
    sx, sy = m.at(-1.95, -0.7, z1 + 12)

    def chim(L):
        stroke(L, [(sx, sy + 2), (sx, sy - 14)], 3.4, IRON)
        stroke(L, [(sx - 0.9, sy + 2), (sx - 0.9, sy - 14)], 0.9, (140, 146, 160))
        cel(L, RRect(sx - 3, sy - 16, sx + 3, sy - 13, 0.8), IRON, sh=None, line=False)
    done(d, chim, rim=0, deep=0, lw=0.9)
    # the near wheels
    for xx in (-1.95, -0.85):
        _wheel(d, _wheel_pts(m, xx, y1 + 0.05, 12, 12), m.at(xx, y1 + 0.05, 12), RED, rim=GOLD)
    # pots hung by the door on the side, and the crook leant by the steps
    for (k, xx) in enumerate((-0.95, -0.7)):
        px, py = m.at(xx, y1 + 0.02, z1 - 6)
        _pot(d, px, py, 3.2 + k, (COPPER, IRON)[k])
    kx, ky = m.at(-0.3, -0.25)

    def crook(L):
        stroke(L, [(kx, ky), (kx - 4, ky - 40)], 1.8, WOOD_DARK)
        L.line(arc_pts(kx - 7.4, ky - 40, 3.4, 3.6, 0, 200, 8), fill=WOOD_DARK, width=1.8)
        stroke(L, [(kx - 0.4, ky), (kx - 4.4, ky - 40)], 0.6, WOOD_LIT)
    done(d, crook, rim=0, deep=0, lw=0.7)


# -- The rowing boat ----------------------------------------------------------------------------------------

def _beam(s):
    """Half the boat's beam, in cells, `s` along it from its stern (-1) to its bow (1)."""
    return 0.4 * max(0.0, 1 - ((s + 0.15) / 1.15) ** 2) ** 0.55 + (0.08 if s < -0.85 else 0.0)


@curio("wildwood_rowboat", size=(112, 84), anchor=(64, 64), cells=rect(2, 1), lands=("lakes",), many=5, on="water",
       frames=4, fps=4)
def wildwood_rowboat(d, g, m):
    """A varnished rowing boat with a white stripe along her, at anchor and bobbing: her oars shipped, a rod propped
    over her side with its float bobbing, a lantern on a pole at her bow, ripples round her."""
    bob = 2.4 * math.sin(2 * math.pi * m.phase)
    roll = 1.2 * math.cos(2 * math.pi * m.phase)
    mx, L = -0.5, 0.95
    wx, wy = m.at(mx, 0)
    # ripples round its waterline (they swell and ease with it)
    for (rx, ry, w) in ((44 + bob, 15 + bob * 0.4, 1.4), (36, 12, 1.0)):
        Ell(wx, wy + 1, rx, ry).draw(d, fill=None, outline=RIPPLE, width=w)
    ss = [i / 14.0 * 2 - 1 for i in range(15)]

    def pt(s, side, z):
        return (lambda p: (p[0], p[1] - bob + side * roll * z / 12.0))(m.at(mx + s * L, side * _beam(s) * (0.82 if z < 6 else 1.0), z))
    gun_far = [pt(s, -1, 12) for s in ss]
    gun_near = [pt(s, 1, 12) for s in ss]
    water_near = [pt(s, 1, 0) for s in ss]

    def boat(L_):
        # its inside: the far side's planks, the bottom boards, the thwarts across
        inside = Poly(gun_far + gun_near[::-1])
        cel(L_, inside, HULL_SHADE, sh=None, line=False)
        clipped(L_, inside, lambda Q: [Q.line([pt(s, -1, z) for s in ss], fill=HULL, width=0.8) for z in (6, 9)])
        for s in (-0.55, 0.05, 0.55):
            stroke(L_, [pt(s, -1, 10), pt(s, 1, 10)], 2.8, HULL_LIT)
            stroke(L_, [pt(s, -1, 9.2), pt(s, 1, 9.2)], 0.8, HULL_SHADE)
        # the oars shipped along it, their blades over the stern
        for (k, s0) in enumerate((-0.42, -0.3)):
            stroke(L_, [pt(s0, -0.4 + k * 0.3, 11.5), pt(s0 + 0.95, -0.5 + k * 0.3, 12.5)], 1.6, (226, 188, 126))
            a = pt(s0 - 0.02, -0.4 + k * 0.3, 11.5)
            cel(L_, Ell(a[0] - 1.6, a[1] + 0.6, 3.6, 1.6), (226, 188, 126), sh=None, line=False)
        side = Poly(gun_near + water_near[::-1])
        cel(L_, side, HULL, sh=None, line=False)
        clipped(L_, side, lambda Q: [Q.line([pt(s, 1, z) for s in ss], fill=c, width=w) for (z, c, w) in
                                     ((3.5, HULL_SHADE, 0.7), (7.5, HULL_SHADE, 0.7), (9.6, CREAM, 1.8))])
        clipped(L_, side, lambda Q: [Q.line([(x, y + 0.9) for (x, y) in [pt(s, 1, z) for s in ss]], fill=HULL_LIT, width=0.6) for z in (3.5, 7.5)])
        stroke(L_, gun_near, 1.8, HULL_LIT)
    done(d, boat, rim=0.8, rim_k=0.6, deep=1.2, deep_k=0.5, lw=1.4)
    # the waterline lapping its side
    lap = [(x, y + 1) for (x, y) in water_near]
    d.line(lap, fill=RIPPLE, width=1.6)
    for i in range(1, len(lap) - 1, 3):
        Ell(lap[i][0], lap[i][1] + 0.6, 2.6, 0.9).draw(d, fill=(236, 248, 255))
    # the rod, propped over the stern quarter, its line down to the float
    rb = pt(-0.7, 0.3, 12)
    tip = (rb[0] - 20, rb[1] - 16)
    stroke(d, [rb, tip], 1.4, WOOD_DARK)
    fy = wy + 10 + 0.8 * math.sin(2 * math.pi * m.phase + 1.4)
    d.line([tip, (tip[0] - 2, fy)], fill=(240, 240, 240), width=0.45)
    cel(d, Ell(tip[0] - 2, fy, 1.8, 1.2), RED, sh=None, lw=0.6)
    Ell(tip[0] - 2.3, fy - 0.7, 0.8, 0.5).draw(d, fill=(255, 255, 255))
    # the lantern on its little pole at the bow
    bx, by = pt(0.85, 0, 12)
    stroke(d, [(bx, by), (bx + 1, by - 22)], 1.8, WOOD_DARK)
    d.line([(bx + 1, by - 22), (bx + 6, by - 22)], fill=WOOD_DARK, width=1.3)
    _lantern(d, bx + 5.5, by - 22, 2)


# -- The stag stone -----------------------------------------------------------------------------------------

def _moss_drip(L, x, y, w, ln, col=MOSS):
    """Moss lying over an edge at (x, y), `w` across, hanging down in drips `ln` long."""
    Ell(x, y, w * 0.5, w * 0.22).draw(L, fill=col)
    for k in range(3):
        u = (k - 1) * w * 0.3
        Poly(arc_pts(x + u, y + 0.5, w * 0.14, ln * (0.6 + 0.4 * ((k + 1) % 2)), 0, 180, 6) + [(x + u - w * 0.14, y), (x + u + w * 0.14, y)]).draw(
            L, fill=col)
    Ell(x - w * 0.15, y - w * 0.08, w * 0.2, w * 0.08).draw(L, fill=MOSS_LIT)


@curio("wildwood_stag", size=(124, 150), anchor=(66, 134), cells=rect(2, 1), lands=("oldwood",), many=5,
       glow=dict(period=2600, lo=0.45, hi=1.0, blend="over"))
def wildwood_stag(d, g, m):
    """A stag carved in stone standing proud on a plinth, his head up, moss down his back and ivy up the plinth,
    lanterns hung in the tines of his antlers."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 4, cy + 3, 34, 12, 64)

    def plinth(L):
        _, lf, rf = box(L, m, -1.42, -0.42, 0.42, 0.42, 0, 14, STONE, top=STONE_LIT, left=mix(STONE, STONE_SHADE, 0.2), right=STONE_SHADE,
                        lw=1.2)
        clipped(L, lf, lambda Q: [Q.line([m.at(-1.42, 0.42, 7), m.at(0.42, 0.42, 7)], fill=STONE_SHADE, width=0.7)] +
                [Q.line([m.at(xx, 0.42, 7 * (k % 2)), m.at(xx, 0.42, 7 + 7 * (k % 2))], fill=STONE_SHADE, width=0.7)
                 for (k, xx) in enumerate((-1.0, -0.55, -0.1, 0.2))])
        clipped(L, rf, lambda Q: Q.line([m.at(0.42, 0.42, 7), m.at(0.42, -0.42, 7)], fill=shade(STONE_SHADE, 0.6), width=0.7))
        # a stag's head carved in a roundel on its face
        rx_, ry_ = m.at(-0.5, 0.42, 7)
        L.line(arc_pts(rx_, ry_, 4.4, 4.2, 0, 360, 16), fill=STONE_SHADE, width=0.8)
        L.line([(rx_ - 1.6, ry_ + 1.6), (rx_ - 2.8, ry_ - 2.6)], fill=STONE_SHADE, width=0.6)
        L.line([(rx_ + 1.6, ry_ + 1.6), (rx_ + 2.8, ry_ - 2.6)], fill=STONE_SHADE, width=0.6)
        # moss along its top edge, ivy up its corner
        for (u, w) in ((-1.15, 11), (-0.2, 8)):
            _moss_drip(L, *m.at(u, 0.42, 14), w, 3.5)
        vx, vy = m.at(0.42, 0.42, 0)
        L.line([(vx - 1, vy), (vx + 1, vy - 5), (vx - 0.5, vy - 9), (vx + 1, vy - 13)], fill=LEAF_DARK, width=0.8)
        for (u, v) in ((0, -3), (1.4, -7), (-0.6, -10), (1.2, -12.5)):
            leaf(L, vx + u, vy + v, 200 if u < 0.5 else -20, 4.4, 3.0, LEAF, vein=False)
    done(d, plinth, rim=1.0, rim_k=0.7, deep=1.4, deep_k=0.5, lw=1.5)
    px, py = m.at(-0.5, 0, 14)
    k_ = STONE

    def far_legs(L):
        cel(L, Limb([(px - 13, py - 28), (px - 12, py - 13), (px - 13, py - 1)], [4.2, 2.9, 2.6]), STONE_SHADE, sh=None, line=False)
        cel(L, Limb([(px + 17, py - 30), (px + 21, py - 15), (px + 18, py - 1)], [5.2, 3.0, 2.6]), STONE_SHADE, sh=None, line=False)
    done(d, far_legs, rim=0, deep=0, lw=1.1)

    body = Poly([(px - 24, py - 39), (px - 14, py - 45), (px, py - 46), (px + 14, py - 45.5), (px + 25, py - 42), (px + 29, py - 34),
                 (px + 26, py - 24), (px + 14, py - 20.5), (px, py - 21), (px - 14, py - 20), (px - 25, py - 24), (px - 29, py - 32)])

    def stag(L):
        cel(L, body, k_, sh=(5.0, 2.0), tone=STONE_SHADE, hi=(1.6, 1.4), hi_tone=STONE_LIT, line=False)
        # his near legs: the hind with its big thigh, the fore straight, hooves
        cel(L, Limb([(px + 18, py - 32), (px + 23, py - 15), (px + 20, py - 1.5)], [7.4, 3.4, 2.9]), k_, sh=(1.8, 0.0), tone=STONE_SHADE,
            hi=(0.6, 0), hi_tone=STONE_LIT, line=False)
        cel(L, Limb([(px - 19, py - 30), (px - 20, py - 14), (px - 19, py - 1.5)], [5.2, 3.2, 2.9]), k_, sh=(1.6, 0.0), tone=STONE_SHADE,
            hi=(0.6, 0), hi_tone=STONE_LIT, line=False)
        for hx in (px + 20, px - 19):
            Poly([(hx - 3.0, py - 3.8), (hx + 3.0, py - 3.8), (hx + 3.4, py), (hx - 3.4, py)]).draw(L, fill=STONE_SHADE)
        # his tail, a white scut carved
        cel(L, Ell(px + 27.6, py - 37.5, 2.4, 2.0), STONE_LIT, sh=None, line=False)
        # the neck up to his head, a ruff at his throat
        cel(L, Limb([(px - 18, py - 36), (px - 25, py - 50), (px - 28, py - 60)], [8.0, 6.2, 5.2]), k_, sh=(2.4, 0.0), tone=STONE_SHADE,
            hi=(1.0, 0), hi_tone=STONE_LIT, line=False)
        for k in range(3):
            Poly([(px - 26 + k * 0.6, py - 44 + k * 4), (px - 31 + k, py - 41 + k * 4), (px - 26.5 + k, py - 38 + k * 4)]).draw(L, fill=k_)
        head = Poly([(px - 31, py - 68), (px - 23, py - 67), (px - 22, py - 59), (px - 34, py - 54), (px - 42, py - 54.5), (px - 45, py - 57),
                     (px - 43, py - 60.5), (px - 36, py - 64)])
        cel(L, head, k_, sh=(1.8, 0.0), tone=STONE_SHADE, hi=(1.0, 0.6), hi_tone=STONE_LIT, line=False)
        Ell(px - 44, py - 57.8, 1.5, 1.2).draw(L, fill=(70, 74, 72))
        cel(L, Poly([(px - 23, py - 65), (px - 13, py - 72), (px - 15, py - 67), (px - 20, py - 61)]), STONE_LIT, sh=None, line=False)
        L.line([(px - 22, py - 65), (px - 15.5, py - 69.5)], fill=STONE_SHADE, width=0.6)
        Ell(px - 32, py - 61.5, 1.6, 1.3).draw(L, fill=(70, 74, 72))
        L.line([(px - 34.5, py - 63.4), (px - 29.5, py - 63.6)], fill=STONE_SHADE, width=0.6)
        # cracks and chips in the stone
        L.line([(px + 4, py - 44), (px + 6, py - 37), (px + 3, py - 32)], fill=STONE_SHADE, width=0.6)
        L.line([(px - 8, py - 25), (px - 6, py - 29)], fill=STONE_SHADE, width=0.6)
        # moss down his back and on his shoulder
        for (u, v, w, ln) in ((-4, -44.6, 14, 4.5), (13, -44, 10, 3.5), (-17, -42, 7, 2.6), (24, -40.5, 5, 2.2)):
            _moss_drip(L, px + u, py + v, w, ln)
    done(d, stag, rim=1.2, rim_k=0.7, deep=1.4, deep_k=0.5, lw=1.5)

    # his antlers: two beams, each with three tines, a lantern hung in each
    tips = []

    def antlers(L):
        for (side, bx) in ((-1, px - 29), (1, px - 25)):
            root = (bx, py - 67)
            beam = [root, (bx + side * 5 - 2, py - 78), (bx + side * 9, py - 89), (bx + side * 11 + 2, py - 99)]
            cel(L, Limb(beam, [2.6, 2.1, 1.7, 1.1]), STONE_LIT, sh=(0.8, 0.0), tone=k_, line=False)
            for (i, (tu, tv)) in enumerate(((side * 7 - 3, -6), (side * 7 + 2, -8), (side * 6 + 3, -6))):
                b = beam[i + 1]
                cel(L, Limb([b, (b[0] + tu * 0.6, b[1] + tv * 0.6), (b[0] + tu, b[1] + tv)], [1.7, 1.3, 0.7]), STONE_LIT, sh=None, line=False)
                tips.append((b[0] + tu * 0.5, b[1] + tv * 0.5))
        _moss_drip(L, px - 28, py - 67.5, 6, 1.6)
    done(d, antlers, rim=0, deep=0, lw=1.1)
    for (k, (tx, ty)) in enumerate((tips[1], tips[4])):
        drop = 6 + 3 * k
        _lantern(d, tx, ty, drop)
        _lamp_glow(g, tx + 0.5, ty + drop)


# -- The snail-shell cottage --------------------------------------------------------------------------------

@curio("wildwood_snail", size=(116, 132), anchor=(58, 116), cells=rect(2, 2), lands=("glades",), many=5,
       glow=dict(period=2400, lo=0.4, hi=1.0, blend="over"),
       emit=[dict(x=16, y=-104, sx=2, sy=2, kind="mist", rate=2.0, rgb=(0.82, 0.82, 0.84))])
def wildwood_snail(d, g, m):
    """A snail's shell as big as a cottage lying on the grass, banded in its spiral, a round green door and a round
    window lit with a box of flowers under it, a crooked little chimney smoking out of its top, a lantern by the door
    and toadstools by its step."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 4, 40, 16, 64)
    sx, sy, R = cx - 2, cy - 38, 36
    shell = Ell(sx, sy, R, R * 0.96)
    # its spiral: a band winding in to its middle
    pts = []
    for i in range(80):
        a = math.radians(200 + i * 12)
        r = R * (0.92 - i * 0.0105)
        pts.append((sx + 4 + r * math.cos(a) * 0.95, sy - 2 + r * math.sin(a) * 0.92))

    def lay(L):
        cel(L, shell, SHELL, sh=(9.0, 4.0), tone=SHELL_SHADE, hi=(2.4, 2.0), hi_tone=SHELL_LIT, line=False)
        clipped(L, shell, lambda Q: Q.line(pts, fill=SHELL_BAND, width=4.4))
        clipped(L, shell, lambda Q: Q.line([(x - 1.2, y - 1.4) for (x, y) in pts], fill=SHELL_LIT, width=1.0))
        clipped(L, shell, lambda Q: Q.line([(x + 1.8, y + 1.8) for (x, y) in pts], fill=ink(SHELL), width=0.8))
        # growth lines across the whorls
        clipped(L, shell, lambda Q: [Q.line([(sx + R * 0.95 * math.cos(math.radians(a)), sy + R * 0.92 * math.sin(math.radians(a))),
                                             (sx + 4 + R * 0.6 * math.cos(math.radians(a)), sy - 2 + R * 0.55 * math.sin(math.radians(a)))],
                                            fill=SHELL_SHADE, width=0.5) for a in range(0, 360, 24)])
    done(d, lay, rim=1.2, rim_k=0.6, deep=1.6, deep_k=0.5, lw=1.6)

    # the door at its foot in a frame of stones, a round window over it with flowers under it
    def front(L):
        frame_ = Poly(arc_pts(sx - 6, cy - 14, 11.5, 13.5, 180, 360, 14) + [(sx + 5.5, cy - 1), (sx - 17.5, cy - 1)])
        cel(L, frame_, (176, 168, 156), sh=(1.4, 0.0), line=False)
        for k in range(7):
            a = math.radians(185 + k * 28)
            L.line([(sx - 6 + 9.5 * math.cos(a), cy - 14 + 11 * math.sin(a)), (sx - 6 + 11.5 * math.cos(a), cy - 14 + 13.5 * math.sin(a))],
                   fill=(120, 114, 108), width=0.6)
        door = Poly(arc_pts(sx - 6, cy - 14, 9, 11, 180, 360, 12) + [(sx + 3, cy - 2), (sx - 15, cy - 2)])
        cel(L, door, (70, 150, 96), sh=(1.8, 0.0), tone=(46, 110, 76), line=False)
        for u in (-10, -6, -2):
            L.line([(sx + u, cy - 24 + abs(u + 6) * 0.5), (sx + u, cy - 3)], fill=(46, 110, 76), width=0.6)
        for v in (-18, -8):
            L.line([(sx - 14, cy + v), (sx - 4, cy + v)], fill=(150, 130, 100), width=1.0)
        Ell(sx - 1.6, cy - 12, 1.3, 1.3).draw(L, fill=GOLD)
        wx, wy = sx + 14, sy - 6
        win = Ell(wx, wy, 6.8, 6.8)
        Ell(wx, wy, 8.4, 8.4).draw(L, fill=(120, 84, 56))
        cel(L, win, LAMP, sh=None, lw=0.9, line_color=WOOD_DARK)
        Ell(wx - 1.2, wy - 1.2, 2.6, 2.6).draw(L, fill=LAMP_CORE)
        L.line([(wx - 6.8, wy), (wx + 6.8, wy)], fill=WOOD_DARK, width=0.9)
        L.line([(wx, wy - 6.8), (wx, wy + 6.8)], fill=WOOD_DARK, width=0.9)
        _flowerbox(L, (wx - 8.5, wy + 8.6), (wx + 8.5, wy + 8.6), 3.4)
        if g is not None:
            glow_shape(g, win, LAMP)
            glow_dot(g, wx, wy, 12, (255, 200, 110))
            Ell(wx - 1.2, wy - 1.2, 2.6, 2.6).draw(g, fill=LAMP_CORE)
    done(d, front, rim=0, deep=0, lw=1.1)
    # its step
    cel(d, Ell(sx - 6, cy, 12, 4), (176, 168, 158), sh=(1.0, 0.8), tone=(140, 134, 126), lw=1.1)
    # the chimney, crooked, out of the shell's top, bricks on it
    ch = [(sx + 14, sy - 26), (sx + 16, sy - 36), (sx + 13, sy - 44), (sx + 16, sy - 52)]

    def chim(L):
        cel(L, Limb(ch, [3.6, 3.2, 3.0, 3.2]), (182, 112, 88), sh=(1.4, 0.0), tone=(140, 82, 70), line=False)
        for (k, (x, y)) in enumerate(ch[1:]):
            L.line([(x - 3, y), (x + 3, y - 0.6)], fill=(140, 82, 70), width=0.6)
        cel(L, RRect(ch[-1][0] - 4.4, ch[-1][1] - 3, ch[-1][0] + 4.4, ch[-1][1] + 1, 1), (150, 96, 80), sh=None, line=False)
    done(d, chim, rim=0, deep=0, lw=1.1)
    # the lantern on a hook by the door
    hx, hy = sx - 20, cy - 26
    d.line([(hx + 4, hy - 2), (hx, hy - 1)], fill=WOOD_DARK, width=1.2)
    _lantern(d, hx, hy - 1, 1)
    _lamp_glow(g, hx + 0.5, hy)
    # toadstools by the step
    for (x, y, h, r, seed) in ((0.3, -0.1, 14, 14, 2.0), (0.25, 0.3, 9, 10, 3.0), (-0.1, 0.35, 7, 8, 5.0)):
        _toadstool(d, None, m, x, y, h, r, seed)


# -- The old jetty ------------------------------------------------------------------------------------------

def _crabpot(d, m, x, y, z, ln=0.42, r=7.0, w=0.2):
    """A creel lying along x at cell point (x, y) `z` up, `ln` cells long and `w` either side: a half-round of withy
    hoops over a flat foot, netting along it, its funnel's dark mouth in its end."""
    x0, x1 = x - ln / 2, x + ln / 2

    def P(xx, j):
        t = math.pi * j / 8.0
        return m.at(xx, y + w * math.cos(t), z + r * math.sin(t))

    def lay(L):
        for j in range(7, -1, -1):
            col = lit(WICKER, 0.7) if 2 <= j <= 5 else (WICKER if j < 2 else shade(WICKER, 0.6))
            Poly([P(x0, j), P(x1, j), P(x1, j + 1), P(x0, j + 1)]).draw(L, fill=col)
        for j in (1, 2, 3, 4, 5, 6):
            L.line([P(x0, j), P(x1, j)], fill=shade(WICKER, 1.2), width=0.45)
        for k in range(1, 4):
            xx = x0 + (x1 - x0) * k / 4.0
            L.line([P(xx, j) for j in range(9)], fill=shade(WICKER, 1.4), width=0.9)
        end = Poly([P(x1, j) for j in range(9)])
        cel(L, end, shade(WICKER, 1.0), sh=None, line=False)
        ex, ey = m.at(x1, y, z + r * 0.42)
        cel(L, Ell(ex, ey, r * 0.3, r * 0.32), (64, 44, 30), sh=None, line=False)
        for j in range(0, 9, 2):
            L.line([P(x1, j), (ex, ey)], fill=shade(WICKER, 1.5), width=0.4)
    done(d, lay, rim=0, deep=0, lw=1.0)


@curio("wildwood_jetty", size=(130, 128), anchor=(80, 108), cells=rect(3, 1), lands=("mire",), many=4, sway=2.0,
       glow=dict(period=1900, lo=0.4, hi=1.0, blend="over"))
def wildwood_jetty(d, g, m):
    """A few weathered planks on mossy posts over the mud, wicker creels and a coil of rope on it, a lantern hung
    from a leaning pole at its end, reeds and bulrushes growing up round it."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 2, 54, 14, 40)
    over(d, Ell(cx, cy + 1, 44, 11), MUD + (180,))
    over(d, Ell(cx - 2, cy, 38, 8.5), (126, 106, 74, 160))
    over(d, Ell(cx + 12, cy + 2, 18, 4), (150, 170, 160, 170))
    d.line(arc_pts(cx + 12, cy + 2, 16, 3.4, 190, 300, 8), fill=(210, 230, 230), width=0.8)
    x0, x1, y0, y1, z = -2.4, 0.3, -0.35, 0.35, 10

    # the far posts, the deck of planks, the near posts
    def far(L):
        for xx in (-2.2, -1.2, -0.2):
            stroke(L, [m.at(xx, y0 + 0.05, 0), m.at(xx, y0 + 0.05, z + 4)], 3.6, WOOD_DARK)
    done(d, far, rim=0, deep=0, lw=0.9)

    def deck(L):
        tp, lf, rf = box(L, m, x0, y0, x1, y1, z - 2, z, WEATHERED, top=WEATHERED_LIT, left=WEATHERED, right=shade(WEATHERED, 1.0), lw=1.0)
        for k in range(9):
            xa = x0 + k * 0.3
            col = WEATHERED_LIT if k % 3 else lit(WEATHERED_LIT, 0.3)
            if k == 5:
                col = mix(WEATHERED_LIT, (130, 112, 86), 0.5)
            Poly([m.at(xa + 0.02, y0, z), m.at(xa + 0.28, y0, z), m.at(xa + 0.28, y1, z), m.at(xa + 0.02, y1, z)]).draw(L, fill=col)
            L.line([m.at(xa + 0.15, y0 + 0.1, z), m.at(xa + 0.14, y1 - 0.12, z)], fill=shade(WEATHERED_LIT, 0.4), width=0.4)
            for yy in (y0 + 0.08, y1 - 0.08):
                Ell(*m.at(xa + 0.08, yy, z), 0.5, 0.4).draw(L, fill=IRON)
    done(d, deck, rim=0.8, rim_k=0.5, deep=1.0, deep_k=0.5, lw=1.3)

    def near(L):
        for xx in (-2.2, -1.2, -0.2):
            a, b = m.at(xx, y1 - 0.05, 0), m.at(xx, y1 - 0.05, z + 3)
            stroke(L, [a, b], 3.8, WOOD_DARK)
            stroke(L, [(a[0] - 0.8, a[1]), (b[0] - 0.8, b[1])], 1.2, WOOD)
            cel(L, Ell(b[0], b[1] - 0.4, 2.2, 1.0), MOSS_LIT, sh=None, line=False)
            L.line([(a[0] - 1.6, a[1] - 3), (a[0] + 1.6, a[1] - 3.4)], fill=MOSS, width=1.6)
    done(d, near, rim=0, deep=0, lw=0.9)
    # crab pots: two side by side and one on them; a coil of rope by them
    _crabpot(d, m, -1.95, -0.14, z, 0.55, 7.0)
    _crabpot(d, m, -1.95, 0.16, z, 0.55, 7.0)
    _crabpot(d, m, -1.92, 0.01, z + 6.4, 0.5, 6.4)
    cel(d, Ell(*m.at(-1.45, 0.3, z), 2.4, 2.0), (236, 120, 60), sh=(0.6, 0.4), lw=0.8)
    d.line([m.at(-1.62, 0.2, z + 3), m.at(-1.45, 0.3, z + 2)], fill=ROPE, width=0.7)
    rx, ry = m.at(-0.8, 0.05, z)

    def rope(L):
        for k in range(3):
            L.line(arc_pts(rx, ry - k * 1.2, 6.2 - k * 0.5, 2.6 - k * 0.2, 0, 360, 16), fill=ROPE, width=1.4)
        L.line(arc_pts(rx, ry, 6.2, 2.6, 20, 160, 10), fill=shade(ROPE, 1.0), width=0.6)
        L.line([(rx + 5, ry + 1), (rx + 10, ry + 3.5), (rx + 13, ry + 3)], fill=ROPE, width=1.2)
    done(d, rope, rim=0, deep=0, lw=0.8)
    # the leaning pole and its lantern
    p0 = m.at(0.1, 0.2, z)
    p1 = (p0[0] - 12, p0[1] - 62)

    def pole(L):
        stroke(L, [p0, p1], 3.0, WOOD_DARK)
        stroke(L, [(p0[0] - 0.6, p0[1]), (p1[0] - 0.6, p1[1])], 1.0, WOOD)
        stroke(L, [p1, (p1[0] + 12, p1[1] - 2)], 1.8, WOOD_DARK)
    done(d, pole, rim=0, deep=0, lw=0.8)
    _lantern(d, p1[0] + 11, p1[1] - 2, 5)
    _lamp_glow(g, p1[0] + 11, p1[1] + 3)
    # reeds out of the mud along its near side, bulrushes among them
    for (k, (xx, yy)) in enumerate(((-2.55, 0.4), (-2.3, 0.45), (0.38, 0.12), (0.42, -0.22))):
        bx, by = m.at(xx, yy)

        def reeds(L, bx=bx, by=by, k=k):
            for j in range(4):
                a = math.radians(-100 + (j - 1.5) * 12 + 5 * ((k * 3 + j) % 3))
                ln = 18 + 6 * ((k + j) % 3)
                tip = (bx + ln * math.cos(a), by + ln * math.sin(a))
                cel(L, Limb([(bx + j - 1.5, by), tip], [1.7, 0.4]), REED if j % 2 else lit(REED, 0.6), sh=None, line=False)
            stroke(L, [(bx, by), (bx + 1, by - 24)], 0.8, (90, 120, 60))
            cel(L, Limb([(bx + 0.5, by - 13), (bx + 0.9, by - 21)], [1.6, 1.7]), (130, 86, 52), sh=(0.6, 0.0), tone=(96, 62, 40), line=False)
        done(d, reeds, rim=0, deep=0, lw=0.7, line=ink(REED))


# -- The tinker's cart --------------------------------------------------------------------------------------

WHIRL = ((222, 64, 60), (250, 210, 72), (72, 146, 220), (96, 186, 100))


def _whirligig(d, x, y, r, turn):
    """A whirligig seen face on, four sails round its hub at (x, y), `turn` radians round, each sail lit on its
    leading edge."""
    def lay(L):
        for k in range(4):
            a = turn + k * math.pi / 2
            ca, sa = math.cos(a), math.sin(a)
            pa, pb = -sa, ca
            pts = [(x + ca * 2, y + sa * 2), (x + ca * r, y + sa * r), (x + ca * r * 0.8 + pa * r * 0.46, y + sa * r * 0.8 + pb * r * 0.46),
                   (x + ca * r * 0.25 + pa * r * 0.22, y + sa * r * 0.25 + pb * r * 0.22)]
            cel(L, Poly(pts), WHIRL[k], sh=None, line=False)
            L.line([pts[0], pts[1]], fill=lit(WHIRL[k], 1.0), width=1.0)
            Poly([pts[0], pts[3], pts[2], (x + ca * r * 0.6 + pa * r * 0.3, y + sa * r * 0.6 + pb * r * 0.3)]).draw(L, fill=shade(WHIRL[k], 0.8))
        cel(L, Ell(x, y, 2.4, 2.4), GOLD, sh=None, line=False)
    done(d, lay, rim=0, deep=0, lw=0.9)


@curio("wildwood_tinker", size=(128, 160), anchor=(74, 142), cells=rect(3, 1), lands=(), many=2, frames=4, fps=8)
def wildwood_tinker(d, g, m):
    """A tinker's handcart painted blue and gold under a frame hung with copper pots, pans and a ring of wind chimes,
    bolts of cloth and a basket in it, two whirligigs on poles over it spinning in the wind."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 2, 48, 14, 62)
    x0, x1, y0, y1 = -2.1, -0.4, -0.32, 0.32
    turn = m.phase * math.pi / 2
    # the far wheel, the shafts to the ground, the box
    _wheel(d, _wheel_pts(m, -1.25, y0 - 0.02, 12, 12), m.at(-1.25, y0 - 0.02, 12), RED_SHADE, rim=shade(GOLD, 0.6))
    for yy in (y0 + 0.08, y1 - 0.08):
        stroke(d, [m.at(x1, yy, 14), m.at(0.4, yy, 2)], 2.8, ink(WOOD))
        stroke(d, [m.at(x1, yy, 14.4), m.at(0.4, yy, 2.4)], 1.2, WOOD_LIT)

    def cart(L):
        _, lf, rf = box(L, m, x0, y0, x1, y1, 10, 26, BLUE, top=BLUE_LIT, left=BLUE, right=BLUE_SHADE, lw=1.2)
        clipped(L, lf, lambda Q: Q.line([m.at(x0, y1, 18), m.at(x1, y1, 18)], fill=YELLOW, width=1.6))
        clipped(L, lf, lambda Q: Q.line([m.at(x0, y1, 12), m.at(x1, y1, 12)], fill=RED, width=1.2))
        for xx in (-1.75, -0.8):
            _scroll(L, *m.at(xx, y1, 22.5), 8, GOLD)
        # goods heaped in the box: bolts of cloth, a basket of spoons
        tx, ty = m.at(-1.25, 0, 26)
        for (k, (u, col)) in enumerate(((-15, RED), (-8, (120, 186, 110)), (-1, (236, 196, 80)))):
            cel(L, Limb([(tx + u - 4, ty + 2 - k), (tx + u + 6, ty - 4 - k)], 3.4), col, sh=(0.8, 0.8), tone=shade(col, 1.0), line=False)
            cel(L, Ell(tx + u + 6.2, ty - 4 - k, 2.0, 3.4), lit(col, 0.6), sh=None, line=False)
        bx_, by_ = tx + 10, ty - 1
        cel(L, Poly(arc_pts(bx_, by_, 6, 2.6, 0, 180, 8) + [(bx_ - 6.4, by_ - 6), (bx_ + 6.4, by_ - 6)]), WICKER, sh=(1.4, 0.0), line=False)
        for k in range(3):
            stroke(L, [(bx_ - 3 + k * 3, by_ - 5), (bx_ - 4 + k * 3.4, by_ - 12)], 0.8, (220, 224, 230))
    done(d, cart, rim=1.0, rim_k=0.7, deep=1.2, deep_k=0.5, lw=1.4)

    # the frame over it: two uprights and a rail, pots and chimes hung along it
    a, b = m.at(x0 + 0.1, 0, 62), m.at(x1 - 0.1, 0, 62)

    def frame_(L):
        for xx in (x0 + 0.1, x1 - 0.1):
            stroke(L, [m.at(xx, 0, 26), m.at(xx, 0, 64)], 2.6, WOOD_DARK)
            stroke(L, [m.at(xx, 0, 26), m.at(xx, 0, 64)], 0.9, WOOD)
        stroke(L, [a, b], 2.6, WOOD)
        stroke(L, [(a[0], a[1] - 0.6), (b[0], b[1] - 0.6)], 0.8, WOOD_LIT)
    done(d, frame_, rim=0, deep=0, lw=0.9)
    for (k, t) in enumerate((0.15, 0.32, 0.5, 0.68, 0.85)):
        hx, hy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if k == 2:
            # the chimes: a ring and five tubes of brass, swinging a little with the wind
            sw = 1.4 * math.sin(2 * math.pi * m.phase)

            def chimes(L, hx=hx, hy=hy, sw=sw):
                L.line([(hx, hy), (hx, hy + 4)], fill=(60, 50, 44), width=0.6)
                cel(L, Ell(hx, hy + 5, 5, 1.6), (200, 170, 90), sh=None, line=False)
                for j in range(5):
                    u = (j - 2) * 2.2
                    ln = 8 + (j % 3) * 3
                    stroke(L, [(hx + u, hy + 6), (hx + u + sw * (1 + j % 2), hy + 6 + ln)], 1.6, (214, 184, 100))
                    stroke(L, [(hx + u - 0.4, hy + 6.5), (hx + u - 0.4 + sw, hy + 4 + ln)], 0.5, (255, 240, 180))
            done(d, chimes, rim=0, deep=0, lw=0.6)
        else:
            _pot(d, hx, hy, 3.4 + (k % 2), (COPPER, IRON, COPPER, IRON, COPPER)[k])
    # the near wheel
    _wheel(d, _wheel_pts(m, -1.25, y1 + 0.02, 12, 12), m.at(-1.25, y1 + 0.02, 12), RED, rim=GOLD)
    # the whirligigs on their poles at the back and the front, turning
    for (k, (xx, h)) in enumerate(((x0 + 0.05, 92), (x1 - 0.15, 84))):
        p0, p1 = m.at(xx, y0 + 0.05, 26), m.at(xx, y0 + 0.05, h)
        stroke(d, [p0, p1], 2.0, ink(WOOD))
        stroke(d, [p0, p1], 0.9, WOOD_LIT)
        _whirligig(d, p1[0], p1[1], 12 - k * 2, turn + k * 0.4)
