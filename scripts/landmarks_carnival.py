"""The Carnival's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): **the Grand Wheel**, at the pier's end out
in the bay, a great wheel of white steel turning slowly on its two A-frames, two dozen red cabins hanging from its rim
and its rim strung with bulbs, over a boarding deck with its operator's lever; and **the Laughing Gate**, in the ghost
train's yards, a funhouse's face as wide as a house is long, laughing, its mouth open down to the ground and the way
into the funhouse's court through it. The Carnival is a rose dusk going to indigo (the `carnival` grade, `Lit` at 0.58)
lit by its festoons: what is made is painted wood and steel in the fair's red and white, gilt, and what is lit is the
bulbs' warm gold."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                done, glow_dot, glow_shape, ink, landmark, light_mass, lit, mask_of, mix, over, pool,
                                rect, shade, stroke, tint, HW, HH)

CLEAR = (0, 0, 0, 0)

# the fair's own colours (generate_tiles: FAIR_*)
RED = (222, 58, 62)
RED_LIT = (246, 112, 104)
RED_DEEP = (150, 30, 48)
RED_INK = (96, 20, 38)
WHITE = (252, 246, 232)
WHITE_SHADE = (206, 196, 214)
WHITE_DEEP = (150, 140, 170)
STEEL_INK = (70, 60, 96)
GOLD = (246, 196, 76)
GOLD_LIT = (255, 234, 150)
GOLD_DEEP = (176, 118, 40)
GOLD_INK = (110, 66, 30)
TEAL = (60, 170, 170)
TEAL_DEEP = (30, 104, 120)
BLUE = (60, 104, 168)
BLUE_DEEP = (36, 62, 120)
WOOD = (168, 126, 84)            # the pier's boards (FAIR_BOARD)
WOOD_LIT = (204, 164, 116)
WOOD_SHADE = (124, 88, 62)
WOOD_DEEP = (82, 56, 46)
GLASS_WARM = (255, 222, 140)
BULBS = ((255, 214, 96), (255, 120, 110), (255, 248, 222), (120, 230, 220))
PLUM = (78, 40, 84)              # the HUD's face's ink: a deep plum

LIGHT = (-0.6, -0.8)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _uv(u, v):
    """Cell (x, y) from (u, v): `u` = x - y across the screen (two to a cell's width), `v` = x + y down it."""
    return ((u + v) // 2, (v - u) // 2)


def _band_cells(u0, u1, v0, v1):
    return [_uv(u, v) for v in range(v0, v1 + 1) for u in range(u0, u1 + 1) if (u + v) % 2 == 0]


def _p(m, u, v, z=0.0):
    """The point of the picture at (u, v) from the anchor (u across the screen, v down it, in cells' halves) and `z`
    units up."""
    return (m.ax + u * HW, m.ay + v * HH - z)


# -- The Grand Wheel -------------------------------------------------------------------------------------------------
#
# The wheel stands broadside, its rim a circle on the screen in the plane of the middle row of a band of footing three
# rows deep (v -2 to 0) and eleven halves across (u -5 to 5), on a boarding deck of the pier's boards that is the whole
# footing; an A-frame of steel before it and one behind it carry its axle. Everything that turns has the symmetry of
# a cabin's step (WHEEL_STEP): two dozen cabins, four dozen spokes, eight dozen bulbs in four colours, so the turn
# through one step over its frames loops.

WHEEL_FEET = _band_cells(-5, 5, -2, 0)
WHEEL_H = 140.0          # the hub over the deck's foot
WHEEL_R = 102.0          # the rim
WHEEL_RIN = 92.0         # ...and its inner ring
CABINS = 24
WHEEL_STEP = 360.0 / CABINS
DECK_Z = 7.0
DECK = [(-5.8, -1.0), (-4.4, -2.5), (4.4, -2.5), (5.8, -1.0), (4.4, 0.5), (-4.4, 0.5)]


def _wheel_xy(m):
    return _p(m, 0, -1, WHEEL_H)


def _deck(d, g, m):
    """The boarding deck: the pier's boards raised a step, its planks along it, a rail along its back and its two ends,
    steps down from its front, a lantern on a striped post at each end; the operator's box and its lever at its right."""
    top = [_p(m, u, v, DECK_Z) for (u, v) in DECK]
    front = [_p(m, -5.8, -1.0, DECK_Z), _p(m, -4.4, 0.5, DECK_Z), _p(m, 4.4, 0.5, DECK_Z), _p(m, 5.8, -1.0, DECK_Z),
             _p(m, 5.8, -1.0, 0), _p(m, 4.4, 0.5, 0), _p(m, -4.4, 0.5, 0), _p(m, -5.8, -1.0, 0)]
    pool(d, *_p(m, 0, -0.8), 132, 24, 80)

    def lay(L):
        Poly(front).draw(L, fill=WOOD_SHADE)
        Poly(top).draw(L, fill=WOOD)
        # planks along it, the joins staggered
        for k in range(1, 10):
            v = -2.5 + 3.0 * k / 10.0
            span = 4.4 + 1.4 * (1.0 - abs(v + 1.0) / 1.5)
            L.line([_p(m, -span, v, DECK_Z), _p(m, span, v, DECK_Z)], fill=WOOD_SHADE, width=0.6)
            for j in range(-4, 5):
                u = j * 1.1 + (0.55 if k % 2 else 0.0)
                if abs(u) < span - 0.3:
                    L.line([_p(m, u, v, DECK_Z), _p(m, u, v + 0.3, DECK_Z)], fill=WOOD_DEEP, width=0.5)
        # its posts down the front
        for u in (-4.4, -2.2, 0.0, 2.2, 4.4):
            L.line([_p(m, u, 0.5, DECK_Z), _p(m, u, 0.5, 0)], fill=WOOD_DEEP, width=1.0)
        # the steps up in the middle of its front
        for (k, z) in enumerate((4.6, 2.3)):
            vv = 0.5 + 0.22 * (k + 1)
            Poly([_p(m, -1.4, vv - 0.22, z), _p(m, 1.4, vv - 0.22, z), _p(m, 1.4, vv, z), _p(m, -1.4, vv, z)]).draw(L, fill=WOOD_LIT)
            Poly([_p(m, -1.4, vv, z), _p(m, 1.4, vv, z), _p(m, 1.4, vv, z - 2.3), _p(m, -1.4, vv, z - 2.3)]).draw(L, fill=WOOD_SHADE)
        M = L.sub()
        Poly(top).draw(M, fill=(255, 255, 255))
        band(L, M, (-0.6, -0.8), 2.0, WOOD_LIT + (255,))
    done(d, lay, rim=0, deep=0, lw=1.3, line=WOOD_DEEP)


def _rail(d, m, pts, z=18.0):
    """A rail of white steel on posts along (u, v) points on the deck."""
    for (u, v) in pts:
        stroke(d, [_p(m, u, v, DECK_Z), _p(m, u, v, DECK_Z + z)], 2.0, STEEL_INK)
        stroke(d, [_p(m, u, v, DECK_Z), _p(m, u, v, DECK_Z + z)], 0.9, WHITE)
    for (a, b) in zip(pts, pts[1:]):
        for zz in (z, z * 0.5):
            stroke(d, [_p(m, a[0], a[1], DECK_Z + zz), _p(m, b[0], b[1], DECK_Z + zz)], 2.0, STEEL_INK)
            stroke(d, [_p(m, a[0], a[1], DECK_Z + zz), _p(m, b[0], b[1], DECK_Z + zz)], 0.9, WHITE)


def _leg(d, m, foot, top, w=5.0, back=False):
    """A leg of an A-frame: a lattice girder of white steel from its foot on the deck to the axle, its cross-bracing
    showing; the ones behind the wheel a step into the dusk."""
    col = mix(WHITE, WHITE_DEEP, 0.45) if back else WHITE
    (x0, y0), (x1, y1) = foot, top
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln, dx / ln
    a = [(x0 + nx * w, y0 + ny * w), (x1 + nx * w * 0.45, y1 + ny * w * 0.45)]
    b = [(x0 - nx * w, y0 - ny * w), (x1 - nx * w * 0.45, y1 - ny * w * 0.45)]
    ink_ = mix(STEEL_INK, (40, 30, 60), 0.4) if back else STEEL_INK
    for side in (a, b):
        stroke(d, side, 3.0, ink_)
    n = int(ln / 11)
    for k in range(n):
        t0, t1 = k / float(n), (k + 1) / float(n)
        p = (a[0][0] + (a[1][0] - a[0][0]) * t0, a[0][1] + (a[1][1] - a[0][1]) * t0)
        q = (b[0][0] + (b[1][0] - b[0][0]) * t1, b[0][1] + (b[1][1] - b[0][1]) * t1)
        stroke(d, [p, q], 1.6, ink_)
        stroke(d, [p, q], 0.6, col)
    for side in (a, b):
        stroke(d, side, 1.4, col)


def _cabin(d, g, x, y):
    """A cabin of the wheel hanging from its pivot at (x, y): a hanger, a canopy of red and white stripes scalloped at
    its eave with a gilt knob, a red car with a lit window and a gilt band."""
    stroke(d, [(x, y), (x, y + 6)], 2.4, STEEL_INK)
    stroke(d, [(x, y), (x, y + 6)], 1.0, WHITE)
    Ell(x, y, 2.0, 2.0).draw(d, fill=GOLD, outline=GOLD_INK, width=1)
    cy = y + 6
    # the canopy
    can = Poly([(x - 1.5, cy - 1.0), (x + 1.5, cy - 1.0), (x + 10.5, cy + 4.5), (x - 10.5, cy + 4.5)])
    can.draw(d, fill=WHITE)
    for k in (-1, 1):
        Poly([(x + k * 0.5, cy - 1.0), (x + k * 1.5, cy - 1.0), (x + k * 10.5, cy + 4.5), (x + k * 5.5, cy + 4.5)]).draw(d, fill=RED)
    for k in range(5):
        sx = x - 10.5 + k * 5.25 + 2.6
        Poly(arc_pts(sx, cy + 4.5, 2.6, 2.0, 0, 180, 6)).draw(d, fill=RED if k % 2 else WHITE)
    can.draw(d, fill=None, outline=RED_INK, width=1)
    # the car
    body = RRect(x - 8.5, cy + 5.0, x + 8.5, cy + 17.0, 3.0)
    cel(d, body, RED, sh=(3.0, 0.0), tone=RED_DEEP, lw=1.0, line_color=RED_INK, hi=(1.2, 0.0), hi_tone=RED_LIT)
    win = RRect(x - 6.0, cy + 6.6, x + 4.4, cy + 11.4, 1.4)
    win.draw(d, fill=GLASS_WARM, outline=RED_INK, width=1)
    d.line([(x - 0.8, cy + 6.6), (x - 0.8, cy + 11.4)], fill=RED_INK, width=0.7)
    d.line([(x - 8.0, cy + 13.6), (x + 8.0, cy + 13.6)], fill=GOLD, width=1.1)
    if g is not None:
        over(g, win, GLASS_WARM + (200,))


def _wheel(d, g, m, theta):
    """The wheel at `theta` degrees through its turn: its rim of white steel, a lattice between its two rings, its
    spokes, its gilt hub and sunburst, its bulbs, and its cabins hanging straight down from their pivots."""
    cx, cy = _wheel_xy(m)
    R, Ri = WHEEL_R, WHEEL_RIN

    def pt(r, a):
        a = math.radians(a)
        return (cx + r * math.cos(a), cy + r * math.sin(a))
    # the spokes, under the rim, in pairs crossing from the hub's two faces
    for j in range(CABINS * 2):
        a = theta + j * WHEEL_STEP / 2.0
        stroke(d, [pt(13, a - 3.0), pt(Ri, a)], 1.5, mix(STEEL_INK, WHITE_DEEP, 0.5))
        stroke(d, [pt(13, a - 3.0), pt(Ri, a)], 0.8, WHITE_SHADE if j % 2 else WHITE)

    def rim(L):
        ring = Poly(arc_pts(cx, cy, R + 2.0, R + 2.0, 0, 360, 120)[:-1])
        ring.draw(L, fill=WHITE)
        Ell(cx, cy, Ri - 2.0, Ri - 2.0, 120).draw(L, fill=CLEAR)
        # the lattice between its rings
        pts = [pt(R - 1.0 if i % 2 == 0 else Ri - 0.5, theta + i * WHEEL_STEP / 4.0) for i in range(CABINS * 4 + 1)]
        for (p, q) in zip(pts, pts[1:]):
            L.line([p, q], fill=WHITE_DEEP, width=1.1)
        for r in (R - 1.0, Ri - 0.5):
            L.line(arc_pts(cx, cy, r, r, 0, 360, 120), fill=WHITE_SHADE, width=1.0)
        # the lattice's gaps show the dusk through it
        for i in range(CABINS * 4):
            a0 = theta + i * WHEEL_STEP / 4.0
            a1 = a0 + WHEEL_STEP / 4.0
            tri = [pt(R - 2.2 if i % 2 == 0 else Ri + 1.0, a0), pt(R - 2.2 if i % 2 else Ri + 1.0, a1),
                   pt(Ri + 1.0 if i % 2 == 0 else R - 2.2, (a0 + a1) * 0.5)]
            Poly(tri).draw(L, fill=CLEAR)
        M = L.sub()
        ring.draw(M, fill=(255, 255, 255))
        Ell(cx, cy, Ri - 2.0, Ri - 2.0, 120).draw(M, fill=CLEAR)
        # lit along its upper left, the dusk's rose in its lower right
        band(L, M, (-0.6, -0.8), 3.0, (255, 252, 240, 255))
        band(L, M, (0.6, 0.8), 3.0, (214, 168, 196, 255))
    done(d, rim, rim=0, deep=0, lw=1.3, line=STEEL_INK)
    # the hub: a gilt drum with a sunburst of two dozen rays round it and a red boss
    for j in range(CABINS):
        a = theta + j * WHEEL_STEP
        Poly([pt(12, a - 5), pt(27, a), pt(12, a + 5)]).draw(d, fill=GOLD if j % 2 else GOLD_LIT, outline=GOLD_INK, width=1)
    cel(d, Ell(cx, cy, 13, 13), GOLD, sh=(4.0, 3.0), tone=GOLD_DEEP, lw=1.3, line_color=GOLD_INK, hi=(1.4, 1.4), hi_tone=GOLD_LIT)
    cel(d, Ell(cx, cy, 5.5, 5.5), RED, sh=(1.8, 1.4), tone=RED_DEEP, lw=1.0, line_color=RED_INK)
    Ell(cx - 1.6, cy - 1.8, 1.6, 1.2).draw(d, fill=(255, 230, 220))
    # its bulbs along the outer ring, in fours of colour
    for i in range(CABINS * 4):
        x, y = pt(R + 0.5, theta + i * WHEEL_STEP / 4.0 + WHEEL_STEP / 8.0)
        col = BULBS[i % 4]
        Ell(x, y, 1.9, 1.9, 8).draw(d, fill=col, outline=mix(col, STEEL_INK, 0.55), width=1)
        if g is not None:
            over(g, Ell(x, y, 4.2, 4.2, 10), col + (90,))
            over(g, Ell(x, y, 2.0, 2.0, 8), col + (255,))
    if g is not None:
        glow_dot(g, cx, cy, 17, GOLD, GOLD_LIT)
    # the cabins, each hanging straight down from its pivot past the rim, the high ones first
    piv = sorted((pt(R + 3.0, theta + k * WHEEL_STEP) for k in range(CABINS)), key=lambda p: p[1])
    for (x, y) in piv:
        _cabin(d, g, x, y)


@landmark("grand_wheel", size=(272, 288), anchor=(136, 270), cells=WHEEL_FEET, frames=4, fps=4,
          glow=dict(period=1600, lo=0.7, hi=1.0),
          lights=[dict(x=0, y=-8, w=300, rgb=(1.0, 0.82, 0.5), a=0.42, mode="pulse"),
                  dict(x=0, y=-4, w=150, rgb=(1.0, 0.5, 0.55), a=0.22)])
def grand_wheel(d, g, m):
    """The Grand Wheel: a great wheel of white steel turning slowly on two A-frames over its boarding deck at the pier's
    end, two dozen red cabins with striped canopies hanging from its rim, its rim strung with bulbs of gold, coral,
    white and teal; the operator's box and its great red lever at the deck's end, a red balloon tied to its rail and
    straining at its string. It turns a cabin's step over its frames."""
    theta = m.phase * WHEEL_STEP
    ax_back = _p(m, 0, -2.0, WHEEL_H)
    ax_front = _p(m, 0, 0.0, WHEEL_H)
    # the A-frame behind the wheel
    for su in (-1, 1):
        _leg(d, m, _p(m, su * 4.6, -2.3, DECK_Z), ax_back, back=True)
    _deck(d, g, m)
    _rail(d, m, [(-5.2, -1.6), (-4.2, -2.3), (4.2, -2.3), (5.2, -1.6)])
    # the axle, back to front
    stroke(d, [ax_back, ax_front], 9.0, STEEL_INK)
    stroke(d, [ax_back, ax_front], 6.4, WHITE_SHADE)
    _wheel(d, g, m, theta)
    # the A-frame before it, and the axle's cap
    for su in (-1, 1):
        _leg(d, m, _p(m, su * 4.6, 0.2, DECK_Z), ax_front)
    cel(d, Ell(ax_front[0], ax_front[1], 7.0, 7.0), WHITE, sh=(2.4, 2.0), tone=WHITE_SHADE, lw=1.2, line_color=STEEL_INK)
    Ell(ax_front[0], ax_front[1], 2.6, 2.6).draw(d, fill=GOLD, outline=GOLD_INK, width=1)
    # the front rail's two ends, either side of the boarding gap
    _rail(d, m, [(-5.2, -0.4), (-4.2, 0.3), (-1.8, 0.3)])
    _rail(d, m, [(1.8, 0.3), (4.2, 0.3), (5.2, -0.4)])
    # the operator's box at the deck's right end, its great red lever
    ox, oy = _p(m, 3.6, -0.6, DECK_Z)

    def opbox(L):
        Poly([(ox - 9, oy), (ox + 9, oy), (ox + 9, oy - 20), (ox - 9, oy - 20)]).draw(L, fill=RED)
        Poly([(ox + 9, oy), (ox + 14, oy - 4), (ox + 14, oy - 24), (ox + 9, oy - 20)]).draw(L, fill=RED_DEEP)
        Poly([(ox - 9, oy - 20), (ox + 9, oy - 20), (ox + 14, oy - 24), (ox - 4, oy - 24)]).draw(L, fill=RED_LIT)
        L.line([(ox - 9, oy - 6), (ox + 9, oy - 6)], fill=GOLD, width=1.4)
        for (k, col) in enumerate(((120, 230, 120), (255, 214, 96), (255, 110, 100))):
            Ell(ox - 5 + k * 5, oy - 13, 1.6, 1.6).draw(L, fill=col)
    done(d, opbox, rim=1.0, rim_k=0.9, deep=1.2, deep_k=0.7, lw=1.2, line=RED_INK)
    lx, ly = ox + 4, oy - 22
    stroke(d, [(lx, ly), (lx - 7, ly - 18)], 3.4, STEEL_INK)
    stroke(d, [(lx, ly), (lx - 7, ly - 18)], 1.8, (200, 200, 210))
    cel(d, Ell(lx - 7.6, ly - 19.6, 4.0, 4.0), RED, sh=(1.4, 1.2), tone=RED_DEEP, lw=1.0, line_color=RED_INK, hi=(0.6, 0.6),
        hi_tone=RED_LIT)
    # the lanterns on striped posts at the deck's two ends
    for su in (-1, 1):
        px, py = _p(m, su * 5.2, -0.6, DECK_Z)
        for k in range(5):
            col = RED if k % 2 == 0 else WHITE
            stroke(d, [(px, py - k * 7), (px, py - k * 7 - 7)], 3.2, col)
        d.line([(px - 1.6, py), (px - 1.6, py - 35)], fill=RED_INK, width=0.6)
        d.line([(px + 1.6, py), (px + 1.6, py - 35)], fill=RED_INK, width=0.6)
        cel(d, RRect(px - 4, py - 46, px + 4, py - 35, 2.0), GLASS_WARM, sh=(1.4, 0.0), tone=(240, 180, 90), lw=1.0, line_color=GOLD_INK)
        Poly([(px - 5, py - 46), (px + 5, py - 46), (px, py - 51)]).draw(d, fill=GOLD, outline=GOLD_INK, width=1)
        if g is not None:
            glow_dot(g, px, py - 40, 14, GLASS_WARM, (255, 250, 230))
    # a child's red balloon tied to the front rail, straining up at its string
    bx, by = _p(m, -3.0, 0.3, DECK_Z + 18)
    tip = (bx - 6, by - 52)
    d.line(bez((bx, by), (bx - 8, by - 26), tip, 8), fill=(240, 236, 226), width=0.7)
    cel(d, Ell(tip[0] - 1, tip[1] - 9, 7.0, 8.4), RED, sh=(2.4, 1.6), tone=RED_DEEP, lw=1.0, line_color=RED_INK,
        hi=(0.8, 0.8), hi_tone=RED_LIT)
    Ell(tip[0] - 3.4, tip[1] - 12.6, 1.6, 2.2).draw(d, fill=(255, 236, 230))
    Poly([(tip[0] - 2, tip[1] - 0.6), (tip[0] + 1, tip[1] - 0.6), (tip[0] - 0.5, tip[1] + 1.6)]).draw(d, fill=RED_DEEP)


@landmark("wheel_booth", size=(108, 156), anchor=(54, 140), cells=rect(2, 2),
          lights=[dict(x=-10, y=-4, w=90, rgb=(1.0, 0.82, 0.5), a=0.3, mode="pulse")])
def wheel_booth(d, g, m):
    """The Grand Wheel's ticket booth: a little kiosk of painted boards, red with gilt pilasters, a striped roof in a
    peak with scallops at its eave and a gilt star on its top, its window lit warm over a counter with a roll of tickets
    on it and a bell; a gull standing on its roof's ridge, looking out to sea."""
    x0, y0, x1, y1 = -1.4, -1.4, 0.4, 0.4
    pool(d, *m.at(-0.5, -0.5), 34, 14, 80)
    zt = 50.0

    def kiosk(L):
        tp, lf, rf = box(L, m, x0, y0, x1, y1, 0, zt, RED, top=RED_LIT, left=RED, right=RED_DEEP, line=False)
        # gilt pilasters at its corners, a skirt of darker boards
        for (u, v) in ((x0, y1), (x1, y1), (x1, y0)):
            stroke(L, [m.at(u, v, 2), m.at(u, v, zt - 2)], 3.0, GOLD)
        Poly([m.at(x0, y1, 0), m.at(x1, y1, 0), m.at(x1, y1, 12), m.at(x0, y1, 12)]).draw(L, fill=RED_DEEP)
        Poly([m.at(x1, y1, 0), m.at(x1, y0, 0), m.at(x1, y0, 12), m.at(x1, y1, 12)]).draw(L, fill=mix(RED_DEEP, RED_INK, 0.4))
        L.line([m.at(x0, y1, 12), m.at(x1, y1, 12), m.at(x1, y0, 12)], fill=GOLD, width=1.2)
        # the window on its left face, lit, its counter
        win = Poly([m.at(x0 + 0.25, y1, 22), m.at(x1 - 0.25, y1, 22), m.at(x1 - 0.25, y1, 42), m.at(x0 + 0.25, y1, 42)])
        win.draw(L, fill=GLASS_WARM)
        Poly([m.at(x0 + 0.2, y1 + 0.18, 20), m.at(x1 - 0.2, y1 + 0.18, 20), m.at(x1 - 0.2, y1, 22), m.at(x0 + 0.2, y1, 22)]).draw(L, fill=WOOD_LIT)
        L.line([m.at(x0 + 0.25, y1, 42), m.at(x1 - 0.25, y1, 42)], fill=RED_INK, width=1.0)
        L.line([m.at((x0 + x1) / 2.0, y1, 22), m.at((x0 + x1) / 2.0, y1, 42)], fill=RED_INK, width=0.8)
        # a painted star on its right face
        sx, sy = m.at(x1, (y0 + y1) / 2.0, 30)
        Poly([(sx + 7 * math.cos(math.radians(-90 + k * 36)) * (1.0 if k % 2 == 0 else 0.45) * 0.8,
               sy + 7 * math.sin(math.radians(-90 + k * 36)) * (1.0 if k % 2 == 0 else 0.45)) for k in range(10)]).draw(L, fill=GOLD)
    done(d, kiosk, rim=1.0, rim_k=0.9, deep=1.4, deep_k=0.8, lw=1.3, line=RED_INK)
    # a roll of tickets and a bell on the counter
    tx, ty = m.at(-0.9, y1 + 0.1, 22)
    cel(d, Ell(tx, ty - 2, 3.2, 2.2), (240, 120, 120), sh=(1.0, 0.6), lw=0.8, line_color=RED_INK)
    d.line([(tx + 2, ty - 1), (tx + 6, ty + 4)], fill=(240, 120, 120), width=1.6)
    bx, by = m.at(-0.1, y1 + 0.1, 22)
    cel(d, Poly(arc_pts(bx, by - 1, 3.0, 3.4, 180, 360, 8)), GOLD, sh=(1.0, 0.0), tone=GOLD_DEEP, lw=0.8, line_color=GOLD_INK)
    # the roof: four striped faces up to a peak, scalloped at its eave, a gilt star on top
    peak = m.at((x0 + x1) / 2.0, (y0 + y1) / 2.0, zt + 34)
    e = 0.25
    corners = [m.at(x0 - e, y0 - e, zt), m.at(x1 + e, y0 - e, zt), m.at(x1 + e, y1 + e, zt), m.at(x0 - e, y1 + e, zt)]

    def roof(L):
        for (i, (a, b)) in enumerate(((corners[3], corners[2]), (corners[2], corners[1]))):
            face = Poly([a, b, peak])
            face.draw(L, fill=WHITE if i == 0 else WHITE_SHADE)
            for k in range(4):
                t0, t1 = (2 * k) / 8.0, (2 * k + 1) / 8.0
                p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
                p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
                Poly([p0, p1, peak]).draw(L, fill=RED if i == 0 else RED_DEEP)
        # scallops along the near eaves
        for (a, b) in ((corners[3], corners[2]), (corners[2], corners[1])):
            for k in range(6):
                t = (k + 0.5) / 6.0
                p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                Poly(arc_pts(p[0], p[1], 3.2, 2.8, 0, 180, 6)).draw(L, fill=RED if k % 2 == 0 else WHITE)
    done(d, roof, rim=1.0, rim_k=0.9, deep=1.2, deep_k=0.6, lw=1.3, line=RED_INK)
    px, py = peak
    stroke(d, [(px, py), (px, py - 8)], 1.6, GOLD_INK)
    Poly([(px + 6 * math.cos(math.radians(-90 + k * 36)) * (1.0 if k % 2 == 0 else 0.45),
           py - 13 + 6 * math.sin(math.radians(-90 + k * 36)) * (1.0 if k % 2 == 0 else 0.45)) for k in range(10)]).draw(
        d, fill=GOLD_LIT, outline=GOLD_INK, width=1)
    # a gull on the ridge, looking out to sea
    gx, gy = (corners[2][0] + px) * 0.5 + 6, (corners[2][1] + py) * 0.5 - 1
    cel(d, Ell(gx, gy - 5, 7.0, 4.4), WHITE, sh=(1.6, 1.4), tone=WHITE_SHADE, lw=0.9, line_color=STEEL_INK)
    Poly([(gx - 7, gy - 7), (gx + 1, gy - 8), (gx - 2, gy - 3)]).draw(d, fill=(150, 156, 176), outline=STEEL_INK, width=1)
    cel(d, Ell(gx + 6, gy - 10, 3.4, 3.2), WHITE, sh=(1.0, 0.8), tone=WHITE_SHADE, lw=0.9, line_color=STEEL_INK)
    Poly([(gx + 9, gy - 10.6), (gx + 13, gy - 9.6), (gx + 9, gy - 9)]).draw(d, fill=GOLD, outline=GOLD_INK, width=1)
    Ell(gx + 7, gy - 11, 0.7, 0.7).draw(d, fill=STEEL_INK)
    for k in (-1, 1):
        d.line([(gx + k * 1.5, gy - 1), (gx + k * 1.5, gy + 2)], fill=GOLD_DEEP, width=0.8)
    if g is not None:
        over(g, Poly([m.at(x0 + 0.25, y1, 22), m.at(x1 - 0.25, y1, 22), m.at(x1 - 0.25, y1, 42), m.at(x0 + 0.25, y1, 42)]),
             GLASS_WARM + (190,))
        glow_dot(g, px, py - 13, 10, GOLD, GOLD_LIT)


# -- The Laughing Gate -----------------------------------------------------------------------------------------------
#
# A funhouse's face standing across the screen on a band of footing either side of the way through its mouth, its face
# along the band's front row, as the Jaguar Gate's head stands (landmarks_tangle): the way five wide (u -4 to 4), its
# cheeks and jowls down to the ground either side of it. Everything over the mouth is over heads; its features are kept
# low, so the whole face is in sight from its forecourt.

LAUGH_FEET = _band_cells(-10, -5, -3, 0) + _band_cells(5, 10, -3, 0)
LAUGH_WAY = _band_cells(-4, 4, -3, 0)

FACE = (255, 240, 236)           # greasepaint, a little rosy
FACE_SHADE = (220, 190, 206)
FACE_DEEP = (170, 136, 170)
FACE_INK = (110, 60, 96)
CHEEK = (255, 150, 160)
HAIR = (255, 138, 56)
HAIR_LIT = (255, 190, 110)
HAIR_DEEP = (196, 82, 40)
MOUTH = (110, 30, 56)
MOUTH_DEEP = (60, 16, 40)
TONGUE = (236, 96, 120)


def _mirror(pts):
    """A shape's right half (x, z), and its left as the mirror of it: the whole outline, in order."""
    return [(-x, z) for (x, z) in reversed(pts)] + list(pts)


def _curl(d, x, y, r, col, lit_, deep, k):
    """A curl of the clown's hair at picture point (x, y): a round lock with a spiral of its deep tone in it."""
    cel(d, Ell(x, y, r, r * 0.9), col, sh=(r * 0.3, r * 0.25), tone=deep, lw=1.2, line_color=ink(col), hi=(r * 0.12, r * 0.12),
        hi_tone=lit_)
    d.line(arc_pts(x + 0.5, y, r * 0.5, r * 0.45, 30 + 40 * k, 300 + 40 * k, 10), fill=deep, width=1.1)


@landmark("laughing_gate", size=(452, 276), anchor=(226, 258), cells=LAUGH_FEET, under=LAUGH_WAY,
          glow=dict(period=1400, lo=0.55, hi=1.0),
          lights=[dict(x=0, y=-12, w=260, rgb=(1.0, 0.8, 0.5), a=0.35, mode="pulse"),
                  dict(x=0, y=-6, w=120, rgb=(1.0, 0.4, 0.45), a=0.25, mode="pulse")])
def laughing_gate(d, g, m):
    """The Laughing Gate: the face of a funhouse as wide as a house is long, front on, laughing, its mouth open down to
    the ground and the way into the funhouse through it under a row of great teeth: white greasepaint, rosy cheeks, a red
    ball of a nose, eyes screwed shut with laughing under arched brows in harlequin diamonds of teal, a mop of orange
    curls out either side, a jester's cap of red and teal with gilt bells flopped over its brow, a marquee of bulbs round
    the top of its head and two barber-striped towers either side with gilt balls on them."""
    ox, oy = m.at(0, 0)

    def S(x, z, v=0.0):
        return (ox + x, oy - z + v * HH)

    def P(pts, v=0.0):
        return Poly([S(x, z, v) for (x, z) in pts])

    for side in (-1, 1):
        x_, y_ = S(side * 160, 0)
        pool(d, x_ + 14, y_ + 4, 84, 18, 60)
    # the towers either side, behind the curls: posts striped red and white in a twist, a gilt ball and a pennant on top
    for side in (-1, 1):
        tx = side * 204
        base_, top_ = S(tx, 0, -1.5), S(tx, 196, -1.5)

        def tower(L, tx=tx, base_=base_, top_=top_):
            body = Poly([(base_[0] - 8, base_[1]), (base_[0] + 8, base_[1]), (top_[0] + 6, top_[1]), (top_[0] - 6, top_[1])])
            body.draw(L, fill=WHITE)

            def stripes(C):
                for k in range(-2, 14):
                    y0 = base_[1] - k * 16
                    C.line([(base_[0] - 12, y0), (base_[0] + 12, y0 - 12)], fill=RED, width=6.0)
            clipped(L, body, stripes)
            M = L.sub()
            body.draw(M, fill=(255, 255, 255))
            light_mass(L, M, (5.0, 0.0), (1.6, 0.0), shade_rgb=(214, 196, 224), core_rgb=None, reflect_rgb=(70, 40, 60), lit_rgb=(50, 44, 30))
        done(d, tower, rim=0, deep=0, lw=1.3, line=RED_INK)
        cel(d, Ell(top_[0], top_[1] - 8, 9, 9), GOLD, sh=(3.0, 2.4), tone=GOLD_DEEP, lw=1.1, line_color=GOLD_INK, hi=(1.0, 1.0),
            hi_tone=GOLD_LIT)
        stroke(d, [(top_[0], top_[1] - 16), (top_[0], top_[1] - 40)], 1.6, GOLD_INK)
        Poly([(top_[0], top_[1] - 40), (top_[0] + side * 20, top_[1] - 35), (top_[0], top_[1] - 29)]).draw(
            d, fill=TEAL if side < 0 else RED, outline=ink(TEAL if side < 0 else RED), width=1)
        if g is not None:
            glow_dot(g, top_[0], top_[1] - 8, 16, GOLD, GOLD_LIT)
    # the hair: a mop of orange curls out either side of the head, behind it
    for side in (-1, 1):
        for (k, (x, z, r)) in enumerate(((150, 96, 22), (172, 120, 24), (180, 150, 22), (166, 176, 20), (144, 190, 18),
                                         (134, 72, 18), (190, 96, 16))):
            _curl(d, *S(side * x, z), r, HAIR, HAIR_LIT, HAIR_DEEP, k + (3 if side > 0 else 0))
    # the head: broad jowls down to the ground either side of the mouth, its cheeks full, its crown under the cap
    right = [(92, 0), (150, 0), (184, 0), (196, 18), (196, 46), (186, 80), (178, 112), (166, 146), (146, 172), (116, 192),
             (78, 204), (38, 210), (0, 212)]
    head = P(_mirror(right))

    def face(L):
        head.draw(L, fill=FACE)
        # the cheeks, rosy; the jowls' crease down to the jaw's corners
        for side in (-1, 1):
            cx_, cy_ = S(side * 128, 92)
            over(L, Ell(cx_, cy_, 30, 22), CHEEK + (200,))
            over(L, Ell(cx_ - side * 4, cy_ - 4, 14, 9), (255, 214, 214, 160))
            L.line([S(side * 110, 126), S(side * 132, 100), S(side * 126, 60), S(side * 110, 36)], fill=FACE_SHADE, width=2.0)
        M = L.sub()
        head.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (40.0, 6.0), (8.0, 4.0), shade_rgb=(226, 204, 226), core_rgb=(236, 220, 236), reflect_rgb=(80, 40, 50),
                   lit_rgb=(40, 34, 26))
    done(d, face, rim=0, deep=0, lw=1.8, line=FACE_INK)
    # the mouth: a grin as wide as the face's middle, open to the ground; red lips, the mouth's dark round the opening
    lips = P(_mirror([(0, 96), (40, 94), (78, 98), (112, 112), (126, 104), (118, 76), (106, 38), (104, 0)]))
    cel(d, lips, RED, sh=(0.0, -5.0), tone=RED_DEEP, lw=1.7, line_color=RED_INK, hi=(0.0, 2.0), hi_tone=RED_LIT)
    inside = P(_mirror([(0, 86), (40, 84), (74, 86), (100, 96), (108, 90), (100, 66), (92, 34), (90, 0)]))
    cel(d, inside, MOUTH, sh=(0.0, -8.0), tone=MOUTH_DEEP, lw=1.2, line_color=MOUTH_DEEP)
    opening = P(_mirror([(0, 66), (30, 66), (56, 64), (76, 58), (84, 40), (84, 18), (84, 0)]))
    opening.draw(d, fill=CLEAR)
    over(d, Poly([S(-84, 0), S(84, 0), S(70, 0, -4.5), S(-70, 0, -4.5)]), (30, 20, 50, 60))
    # the teeth: a row of great square ones along the top of the opening, a gap in the middle
    for kk in (-3, -2, -1, 1, 2, 3):
        x0 = kk * 22 - (11 if kk > 0 else -11) - 9
        tooth = P([(x0, 84 - abs(kk) * 1.6), (x0 + 18, 84 - abs(kk) * 1.6), (x0 + 17, 66 - abs(kk) * 0.6), (x0 + 1, 66 - abs(kk) * 0.6)])
        cel(d, tooth, WHITE, sh=(3.0, 0.0), tone=WHITE_SHADE, lw=1.1, line_color=FACE_INK)
    # the nose: a red ball over the grin, lit
    nx, ny = S(0, 118)
    cel(d, Ell(nx, ny, 22, 20), RED, sh=(8.0, 6.0), tone=RED_DEEP, lw=1.6, line_color=RED_INK, hi=(2.0, 2.0), hi_tone=RED_LIT)
    over(d, Ell(nx - 8, ny - 8, 6, 4.4), (255, 236, 232, 230))
    # the eyes, screwed shut with laughing: arcs under arched brows, each in a harlequin diamond of teal, crinkles out
    for side in (-1, 1):
        ex, ey = S(side * 58, 150)
        Poly([(ex, ey - 34), (ex + 26, ey), (ex, ey + 24), (ex - 26, ey)]).draw(d, fill=TEAL, outline=TEAL_DEEP, width=1)
        Poly([(ex, ey - 28), (ex + 20, ey), (ex, ey + 18), (ex - 20, ey)]).draw(d, fill=mix(TEAL, WHITE, 0.25))
        stroke(d, arc_pts(ex, ey + 6, 15, 11, 200, 340, 10), 4.4, PLUM)
        for (a, ln) in ((200, 8), (180, 7), (340, 8), (0, 7)):
            p = (ex + 15 * math.cos(math.radians(a)), ey + 6 + 11 * math.sin(math.radians(a)))
            q = (p[0] + ln * math.cos(math.radians(a)), p[1] + ln * 0.6 * math.sin(math.radians(a)) + 2)
            d.line([p, q], fill=PLUM, width=1.4)
        brow = arc_pts(ex + side * 2, ey - 26, 30, 16, 200, 340, 12)
        stroke(d, brow, 5.0, PLUM)
    # the jester's cap on its crown: a gilt band, a point of teal up and over to the right and one of red flopped down
    # either side over the curls, a gilt bell at each point's end
    band_ = P([(-118, 190), (118, 190), (112, 206), (-112, 206)])
    for side in (-1, 1):
        flap = P([(side * 40, 204), (side * 104, 220), (side * 168, 214), (side * 204, 190), (side * 214, 160), (side * 206, 150),
                  (side * 190, 172), (side * 160, 192), (side * 116, 196), (side * 84, 192)])
        cel(d, flap, RED, sh=(side * 8.0 if side > 0 else 4.0, 5.0), tone=RED_DEEP, lw=1.5, line_color=RED_INK, hi=(2.0, 2.0),
            hi_tone=RED_LIT)
    top = P([(-62, 202), (-40, 230), (-10, 248), (24, 256), (54, 250), (70, 236), (62, 228), (40, 236), (24, 230), (48, 202)])
    cel(d, top, TEAL, sh=(10.0, 4.0), tone=TEAL_DEEP, lw=1.5, line_color=ink(TEAL), hi=(3.0, 2.0), hi_tone=lit(TEAL, 0.6))
    cel(d, band_, GOLD, sh=(0.0, 3.0), tone=GOLD_DEEP, lw=1.3, line_color=GOLD_INK, hi=(0.0, -1.0), hi_tone=GOLD_LIT)
    for k in range(-5, 6):
        x_, y_ = S(k * 20, 198)
        Poly([(x_, y_ - 4), (x_ + 3, y_), (x_, y_ + 4), (x_ - 3, y_)]).draw(d, fill=RED if k % 2 else TEAL)
    for (x, z) in ((-210, 150), (66, 224), (210, 150)):
        bx, by = S(x, z)
        cel(d, Ell(bx, by + 6, 7.0, 7.0), GOLD, sh=(2.4, 2.0), tone=GOLD_DEEP, lw=1.1, line_color=GOLD_INK, hi=(0.8, 0.8),
            hi_tone=GOLD_LIT)
        d.line([(bx - 3, by + 8), (bx + 3, by + 8)], fill=GOLD_INK, width=1.0)
        if g is not None:
            glow_dot(g, bx, by + 6, 12, GOLD, GOLD_LIT)
    # the marquee: bulbs along the edge of its face from its jowls up to its cap, either side
    edge = []
    for (a, b) in zip(right, right[1:]):
        for t in (0.0, 0.5):
            edge.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    k = 0
    for (x, z) in edge:
        if 30 <= z <= 186:
            for side in (-1, 1):
                bx, by = S(side * (x - 10), z)
                col = BULBS[k % 4]
                Ell(bx, by, 3.2, 3.2, 10).draw(d, fill=col, outline=mix(col, FACE_INK, 0.55), width=1)
                if g is not None:
                    over(g, Ell(bx, by, 7.0, 7.0, 12), col + (110,))
                    over(g, Ell(bx, by, 3.4, 3.4, 10), col + (255,))
            k += 1
    # the paint peeled off its left jowl's foot, the boards of the funhouse showing under it
    peel = P([(-188, 8), (-150, 6), (-140, 20), (-150, 34), (-170, 40), (-184, 30)])
    cel(d, peel, WOOD, sh=(0.0, 3.0), tone=WOOD_SHADE, lw=1.1, line_color=FACE_INK)
    for z in (16, 26):
        d.line([S(-184, z), S(-146, z)], fill=WOOD_DEEP, width=0.8)
    if g is not None:
        # its nose lit from inside, the mouth's dark lit warm from the funhouse
        glow_dot(g, nx, ny, 26, (255, 90, 90), (255, 200, 190))
        over(g, Poly([S(-84, 0), S(84, 0), S(80, 30), S(-80, 30)]), (255, 170, 90, 50))


# -- The funhouse's mirrors, in its court behind the face --------------------------------------------------------------

ROSE = (240, 150, 170)
INDIGO = (70, 60, 140)


def _glass(d, shape, x0, y0, x1, y1, wave, seed, squat=False):
    """A funhouse mirror's glass, clipped to `shape`: the rose dusk and its indigo in wavy bands, a reflection pulled
    out of true (a tall thin figure, or a squat wide one), a sheen across it."""
    def go(C):
        n = 7
        for k in range(n + 1):
            t = k / float(n)
            col = mix(ROSE, INDIGO, t)
            y = y0 + (y1 - y0) * t
            pts = [(x, y + wave * math.sin((x - x0) * 0.22 + k + seed)) for x in [x0 - 4 + i * 3.0 for i in range(int((x1 - x0) / 3) + 4)]]
            Poly(pts + [(x1 + 4, y1 + 8), (x0 - 4, y1 + 8)]).draw(C, fill=col)
        # the reflection: someone pulled thin and tall, or squashed wide and short, in the plum of a shadow
        cx = (x0 + x1) * 0.5
        if squat:
            body = Ell(cx, y1 - (y1 - y0) * 0.34, (x1 - x0) * 0.34, (y1 - y0) * 0.24)
            head = Ell(cx, y1 - (y1 - y0) * 0.66, (x1 - x0) * 0.2, (y1 - y0) * 0.14)
        else:
            body = Poly([(cx - 4, y1), (cx + 4, y1), (cx + 5, y0 + (y1 - y0) * 0.45), (cx + 2, y0 + (y1 - y0) * 0.3),
                         (cx - 2, y0 + (y1 - y0) * 0.3), (cx - 5, y0 + (y1 - y0) * 0.45)])
            head = Ell(cx, y0 + (y1 - y0) * 0.22, 4.0, 9.0)
        body.draw(C, fill=PLUM + (170,))
        head.draw(C, fill=PLUM + (170,))
        # a sheen across it
        Poly([(x0 + 4, y1), (x0 + 12, y1), (x1 - 2, y0 + 6), (x1 - 8, y0)]).draw(C, fill=(255, 255, 255, 70))
        Poly([(x0 + 15, y1), (x0 + 18, y1), (x1, y0 + 16), (x1, y0 + 11)]).draw(C, fill=(255, 255, 255, 50))
    clipped(d, shape, go)


@landmark("laughing_mirror", size=(76, 186), anchor=(38, 174), cells=rect(1, 1))
def laughing_mirror(d, g, m):
    """A funhouse mirror three people tall in the court behind the Laughing Gate: an oval of glass in a gilt frame on two
    curled feet, wavy, whoever looks in it pulled out tall and thin; a laughing mask of gilt on its crest."""
    x, y = m.at(0, 0)
    pool(d, x + 2, y + 1, 20, 8, 80)
    cx, top, bot = x, y - 160, y - 18
    oval = Ell(cx, (top + bot) * 0.5, 22, (bot - top) * 0.5, 40)
    inner = Ell(cx, (top + bot) * 0.5, 17, (bot - top) * 0.5 - 5, 40)

    def frame(L):
        oval.draw(L, fill=GOLD)
        # its feet, curled, and its stand
        for k in (-1, 1):
            L.line(bez((cx + k * 6, bot - 4), (cx + k * 16, y - 6), (cx + k * 20, y - 2), 6), fill=GOLD_DEEP, width=4.0)
            Ell(cx + k * 20, y - 3, 3.0, 2.4).draw(L, fill=GOLD)
        M = L.sub()
        oval.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (7.0, 0.0), (2.4, 0.0), shade_rgb=(220, 196, 170), core_rgb=None, reflect_rgb=(80, 30, 60), lit_rgb=(60, 50, 20))
    done(d, frame, rim=0, deep=0, lw=1.3, line=GOLD_INK)
    inner.draw(d, fill=INDIGO)
    _glass(d, inner, cx - 17, top + 5, cx + 17, bot - 5, 3.0, 1)
    inner.draw(d, fill=None, outline=GOLD_INK, width=1)
    # the mask on its crest: a round gilt face laughing
    mx, my = cx, top - 4
    cel(d, Ell(mx, my, 9.0, 8.0), GOLD, sh=(2.6, 2.0), tone=GOLD_DEEP, lw=1.1, line_color=GOLD_INK, hi=(0.8, 0.8), hi_tone=GOLD_LIT)
    for k in (-1, 1):
        d.line(arc_pts(mx + k * 3.4, my - 1.6, 2.2, 1.6, 200, 340, 6), fill=GOLD_INK, width=1.0)
    Poly(arc_pts(mx, my + 2.0, 4.4, 3.4, 0, 180, 8)).draw(d, fill=MOUTH, outline=GOLD_INK, width=1)
    if g is not None:
        over(g, Poly([(cx - 10, bot - 10), (cx - 4, bot - 10), (cx + 14, top + 20), (cx + 8, top + 20)]), (255, 230, 240, 120))


@landmark("laughing_mirror_wide", size=(118, 130), anchor=(80, 114), cells=rect(2, 2))
def laughing_mirror_wide(d, g, m):
    """A wide funhouse mirror, squat, in a gilt frame of curls standing on its two feet, whoever looks in it squashed
    short and round; a fringe of bulbs along its top."""
    x, y = m.at(-0.5, -0.5)
    pool(d, x + 3, y + 2, 40, 14, 80)
    x0, x1, top, bot = x - 40, x + 40, y - 92, y - 22
    pane = RRect(x0, top, x1, bot, 18)
    inner = RRect(x0 + 6, top + 6, x1 - 6, bot - 6, 13)

    def frame(L):
        pane.draw(L, fill=GOLD)
        for k in (-1, 1):
            L.line([(x + k * 28, bot - 2), (x + k * 32, y - 4)], fill=GOLD_DEEP, width=5.0)
            Ell(x + k * 33, y - 4, 4.0, 2.6).draw(L, fill=GOLD)
        # curls at its corners
        for (cx_, cy_, k) in ((x0, top, 0), (x1, top, 1), (x0, bot, 2), (x1, bot, 3)):
            L.line(arc_pts(cx_, cy_, 6, 6, k * 90, k * 90 + 270, 10), fill=GOLD_DEEP, width=2.4)
        M = L.sub()
        pane.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (9.0, 2.0), (3.0, 1.0), shade_rgb=(220, 196, 170), core_rgb=None, reflect_rgb=(80, 30, 60), lit_rgb=(60, 50, 20))
    done(d, frame, rim=0, deep=0, lw=1.3, line=GOLD_INK)
    inner.draw(d, fill=INDIGO)
    _glass(d, inner, x0 + 6, top + 6, x1 - 6, bot - 6, 4.0, 3, squat=True)
    inner.draw(d, fill=None, outline=GOLD_INK, width=1)
    for k in range(7):
        bx = x0 + 10 + k * 10
        col = BULBS[k % 4]
        Ell(bx, top - 1, 2.6, 2.6, 8).draw(d, fill=col, outline=mix(col, GOLD_INK, 0.5), width=1)
        if g is not None:
            over(g, Ell(bx, top - 1, 5.6, 5.6, 10), col + (110,))
            over(g, Ell(bx, top - 1, 2.6, 2.6, 8), col + (255,))
    if g is not None:
        over(g, Poly([(x0 + 10, bot - 8), (x0 + 22, bot - 8), (x1 - 16, top + 10), (x1 - 28, top + 10)]), (255, 230, 240, 110))
