"""The Carnival's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Carnival is
a fair that never packs up: what stands about in it is the fair's own, left out where the crowds went home, and still
going.

- **The high striker**, on the midway: a post of a scale painted red to gold with a bell at its top and the strike pad
  at its foot, the puck shooting up it and the bell rung, then falling back (four frames); the mallet leant on it.
- **The cannon**, in the big top grounds: the human cannonball's cannon, a red barrel with gilt bands and stars on a
  wheeled carriage, aimed at the sky, a ladder against it and a whiff of smoke from its mouth now and then.
- **The empty carousel**, in the hall of mirrors' gardens: a little merry-go-round still turning under its striped
  canopy (four frames), its brass poles bare: its horses slipped them and galloped off into the gardens (the Carousel
  Horses' quest).
- **The handcar**, in the ghost train's yards: a railway handcar on a length of track at a buffer stop, its handle
  pumping up and down with nobody at it (four frames), its lantern blinking.
- **The candy-floss cart**, on the pier: a cart under a striped umbrella, the floss spinning pink in its drum (four
  frames), cones of it in a rack, a cloud of it got loose on the umbrella.
- **The balloons**, anywhere: a bunch of balloons tied to a sandbag, bobbing in the wind (`sway`)."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, bez, blob, box, cel, clipped, curio, done,  # noqa: F401
                                glow_dot, ink, light_mass, lit, mask_of, mix, over, pool, rect, shade, stroke, HW, HH)
from landmarks_carnival import (BLUE, BLUE_DEEP, BULBS, GLASS_WARM, GOLD, GOLD_DEEP, GOLD_INK, GOLD_LIT, PLUM, RED,  # noqa: F401
                                RED_DEEP, RED_INK, RED_LIT, STEEL_INK, TEAL, TEAL_DEEP, WHITE, WHITE_DEEP, WHITE_SHADE, WOOD,
                                WOOD_DEEP, WOOD_LIT, WOOD_SHADE, _h)

CLEAR = (0, 0, 0, 0)
IRON = (96, 92, 110)
IRON_LIT = (150, 146, 164)
IRON_DEEP = (58, 54, 72)
RAIL = (150, 152, 166)           # the ghost train's rails (generate_tiles: FAIR_RAIL)
SLEEPER = (104, 76, 56)
GHOST = (126, 84, 160)           # the ghost train's paint
GHOST_LIT = (170, 130, 200)
GHOST_DEEP = (80, 50, 110)
FLOSS = (255, 170, 206)
FLOSS_LIT = (255, 214, 232)
FLOSS_DEEP = (226, 116, 166)
CANVAS = (240, 232, 214)
SAND = (214, 190, 140)


def _stripes(L, shape, a, b, n, col_a, col_b):
    """`n` stripes between picture points a and b across `shape` (clipped to it), in two colours by turns."""
    def go(C):
        for k in range(n):
            t0, t1 = k / float(n), (k + 1) / float(n)
            p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            nx, ny = -(b[1] - a[1]), b[0] - a[0]
            ln = math.hypot(nx, ny) or 1.0
            nx, ny = nx / ln * 200, ny / ln * 200
            Poly([(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)]).draw(
                C, fill=col_a if k % 2 == 0 else col_b)
    clipped(L, shape, go)


# -- The high striker --------------------------------------------------------------------------------------------

@curio("carnival_striker", size=(72, 194), anchor=(36, 180), cells=rect(1, 1), lands=("midway",), many=5, frames=4, fps=3,
       lights=[dict(x=0, y=-4, w=70, rgb=(1.0, 0.8, 0.45), a=0.25, mode="pulse")])
def carnival_striker(d, g, m):
    """A high striker on the midway: a tall board painted in bands from red at its foot to gold at its top, a rail up
    its middle with the brass puck on it, the bell at its top; the strike pad at its foot under a little red roof. The
    puck goes up the rail, rings the bell (a burst round it, the bell lit), and falls back; the mallet leant against
    the pad."""
    x, y = m.at(0, 0)
    pool(d, x + 2, y + 1, 22, 8, 80)
    top, foot = y - 146, y - 20
    board = Poly([(x - 9, foot), (x + 9, foot), (x + 7, top), (x - 7, top)])

    def post(L):
        board.draw(L, fill=RED)
        for k in range(7):
            t0, t1 = k / 7.0, (k + 1) / 7.0
            col = mix(RED, GOLD, k / 6.0)
            Poly([(x - 9 + 2 * t0, foot + (top - foot) * t0), (x + 9 - 2 * t0, foot + (top - foot) * t0),
                  (x + 9 - 2 * t1, foot + (top - foot) * t1), (x - 9 + 2 * t1, foot + (top - foot) * t1)]).draw(L, fill=col)
            yy = foot + (top - foot) * t1
            L.line([(x - 8, yy), (x - 3, yy)], fill=WHITE, width=1.2)
            L.line([(x + 3, yy), (x + 8, yy)], fill=WHITE, width=1.2)
        # its side, a step into shade
        Poly([(x + 9, foot), (x + 12, foot - 2), (x + 10, top - 2), (x + 7, top)]).draw(L, fill=RED_DEEP)
        M = L.sub()
        board.draw(M, fill=(255, 255, 255))
        band(L, M, (-0.6, -0.8), 2.0, (255, 236, 200, 200))
    done(d, post, rim=0, deep=0, lw=1.3, line=RED_INK)
    # the rail up its middle
    stroke(d, [(x, foot - 2), (x, top + 6)], 2.6, STEEL_INK)
    stroke(d, [(x, foot - 2), (x, top + 6)], 1.0, (210, 210, 220))
    # the bell at its top on a gilt bracket, rung on the third frame
    rung = m.frame == 2
    stroke(d, [(x, top + 2), (x, top - 6)], 2.6, GOLD_INK)
    bx, by = x, top - 6
    bell = Poly(arc_pts(bx, by, 9.0, 9.0, 180, 360, 12) + [(bx + 10, by + 3), (bx - 10, by + 3)])
    cel(d, bell, GOLD_LIT if rung else GOLD, sh=(3.0, 0.0), tone=GOLD_DEEP, lw=1.2, line_color=GOLD_INK, hi=(1.0, 0.0), hi_tone=(255, 250, 220))
    if rung:
        for k in range(8):
            a = math.radians(-90 + k * 45)
            d.line([(bx + 13 * math.cos(a), by - 3 + 11 * math.sin(a)), (bx + 19 * math.cos(a), by - 3 + 16 * math.sin(a))],
                   fill=(255, 250, 200), width=1.6)
    # the puck: low, half way, at the bell, half way back
    t = (0.0, 0.55, 1.0, 0.45)[m.frame % 4]
    py = foot - 8 + (top + 14 - (foot - 8)) * t
    cel(d, RRect(x - 5, py - 3.4, x + 5, py + 3.4, 2.0), GOLD, sh=(1.6, 0.0), tone=GOLD_DEEP, lw=1.0, line_color=GOLD_INK)
    if m.frame in (1, 3):
        d.line([(x - 3, py + (6 if m.frame == 1 else -6)), (x - 3, py + (16 if m.frame == 1 else -16))], fill=(255, 250, 220), width=1.0)
        d.line([(x + 3, py + (6 if m.frame == 1 else -6)), (x + 3, py + (14 if m.frame == 1 else -14))], fill=(255, 250, 220), width=1.0)
    # the strike pad at its foot: a box of red under a little roof, the lever's plate
    def pad(L):
        box(L, m, -0.42, -0.1, 0.42, 0.42, 0, 12, RED, top=(80, 70, 90), right=RED_DEEP, line=False)
        Poly([m.at(-0.3, 0.05, 12.2), m.at(0.3, 0.05, 12.2), m.at(0.3, 0.3, 12.2), m.at(-0.3, 0.3, 12.2)]).draw(L, fill=(200, 200, 214))
    done(d, pad, rim=1.0, rim_k=0.9, deep=1.2, deep_k=0.7, lw=1.2, line=RED_INK)
    # the mallet leant against the pad: its long handle, its head of wood banded with iron
    hx, hy = m.at(0.38, 0.42, 1)
    stroke(d, [(hx + 2, hy), (hx + 12, hy - 34)], 3.0, WOOD_DEEP)
    stroke(d, [(hx + 2, hy), (hx + 12, hy - 34)], 1.6, WOOD_LIT)
    cel(d, Poly([(hx + 5, hy - 36), (hx + 19, hy - 30), (hx + 21, hy - 37), (hx + 8, hy - 44)]), WOOD, sh=(2.0, 1.0), tone=WOOD_SHADE, lw=1.0,
        line_color=WOOD_DEEP)
    d.line([(hx + 9, hy - 33.5), (hx + 12, hy - 41)], fill=IRON, width=1.4)


# -- The cannon --------------------------------------------------------------------------------------------------

@curio("carnival_cannon", size=(140, 112), anchor=(86, 96), cells=rect(3, 2), lands=("bigtop",), many=4,
       emit=[dict(x=34, y=-78, sx=6, sy=6, kind="mist", rate=0.6, rgb=(0.92, 0.9, 0.94))])
def carnival_cannon(d, g, m):
    """The human cannonball's cannon, left in the big top grounds: a great barrel painted red with gilt bands and stars,
    its mouth flared and gilt, aimed up at the sky on a carriage of red and gold with spoked wheels; a ladder leant
    against it up to its mouth, a whiff of smoke out of it now and then, and the cannonball's crash helmet left on the
    grass by its wheel."""
    x, y = m.at(-1.0, -0.5)
    pool(d, x + 4, y + 2, 52, 16, 80)
    # the carriage: a long box on two spoked wheels a side
    def carriage(L):
        box(L, m, -2.4, -1.2, 0.4, 0.2, 6, 20, RED, top=RED_LIT, right=RED_DEEP, line=False)
        L.line([m.at(-2.4, 0.2, 14), m.at(0.4, 0.2, 14)], fill=GOLD, width=1.4)
    done(d, carriage, rim=1.0, rim_k=0.9, deep=1.2, deep_k=0.7, lw=1.3, line=RED_INK)
    # the barrel: a long round thing aimed up and to the right, gilt bands, stars, a flared mouth
    bx0, by0 = m.at(-1.8, -0.5, 24)
    ang = math.radians(-34)
    L_ = 78.0
    ex, ey = bx0 + L_ * math.cos(ang), by0 + L_ * math.sin(ang)
    nx, ny = -math.sin(ang), math.cos(ang)

    def barrel(L):
        r0, r1 = 15.0, 11.0
        body = Poly([(bx0 + nx * r0, by0 + ny * r0), (ex + nx * r1, ey + ny * r1), (ex - nx * r1, ey - ny * r1), (bx0 - nx * r0, by0 - ny * r0)])
        cel(L, Ell(bx0, by0, r0, r0), RED, sh=None, lw=0)
        body.draw(L, fill=RED)
        for t in (0.12, 0.45, 0.8):
            px, py = bx0 + (ex - bx0) * t, by0 + (ey - by0) * t
            r = r0 + (r1 - r0) * t
            L.line([(px + nx * r, py + ny * r), (px - nx * r, py - ny * r)], fill=GOLD, width=3.4)
            L.line([(px + nx * r, py + ny * r), (px - nx * r, py - ny * r)], fill=GOLD_LIT, width=1.0)
        for t in (0.29, 0.62):
            px, py = bx0 + (ex - bx0) * t, by0 + (ey - by0) * t
            Poly([(px + 5 * math.cos(math.radians(-90 + k * 36)) * (1.0 if k % 2 == 0 else 0.45),
                   py + 5 * math.sin(math.radians(-90 + k * 36)) * (1.0 if k % 2 == 0 else 0.45)) for k in range(10)]).draw(L, fill=GOLD_LIT)
        M = L.sub()
        body.draw(M, fill=(255, 255, 255))
        Ell(bx0, by0, r0, r0).draw(M, fill=(255, 255, 255))
        light_mass(L, M, (0.0, 9.0), (0.0, 3.0), shade_rgb=(214, 170, 190), core_rgb=(200, 160, 180), reflect_rgb=(60, 40, 30),
                   lit_rgb=(70, 50, 30), spec_rgb=(90, 70, 50))
    done(d, barrel, rim=0, deep=0, lw=1.4, line=RED_INK)
    # its mouth: a flared gilt ring, dark inside
    mx, my = ex + 3 * math.cos(ang), ey + 3 * math.sin(ang)
    cel(d, Ell(mx, my, 9.0, 14.0), GOLD, sh=(2.0, 0.0), tone=GOLD_DEEP, lw=1.2, line_color=GOLD_INK)
    Ell(mx + 1.6, my, 5.6, 10.0).draw(d, fill=(40, 24, 36))
    # its wheels, spoked, red and gold
    for (u, v) in ((-1.9, 0.25), (-0.2, 0.25)):
        wx, wy = m.at(u, v, 12)
        cel(d, Ell(wx, wy, 12, 12), GOLD, sh=None, lw=1.2, line_color=GOLD_INK)
        Ell(wx, wy, 9, 9).draw(d, fill=RED_DEEP)
        for k in range(8):
            a = math.radians(k * 22.5)
            d.line([(wx, wy), (wx + 9 * math.cos(a), wy + 9 * math.sin(a))], fill=GOLD, width=1.4)
        Ell(wx, wy, 2.6, 2.6).draw(d, fill=GOLD_LIT, outline=GOLD_INK, width=1)
    # a ladder leant against it up to its mouth
    lx0, ly0 = m.at(0.55, -1.0, 0)
    for du in (0.0, 8.0):
        stroke(d, [(lx0 + du, ly0), (ex - 6 + du * 0.5, ey + 14)], 2.4, WOOD_DEEP)
        stroke(d, [(lx0 + du, ly0), (ex - 6 + du * 0.5, ey + 14)], 1.2, WOOD_LIT)
    for k in range(1, 6):
        t = k / 6.0
        p = (lx0 + (ex - 6 - lx0) * t, ly0 + (ey + 14 - ly0) * t)
        d.line([p, (p[0] + 8 - 4 * t, p[1])], fill=WOOD_LIT, width=1.4)
    # the cannonball's crash helmet, left on the grass by its wheel: white with a red star
    hx, hy = m.at(0.2, 0.15, 0)
    cel(d, Poly(arc_pts(hx, hy - 1, 7.0, 7.0, 180, 360, 10)), WHITE, sh=(2.4, 0.0), tone=WHITE_SHADE, lw=1.0, line_color=STEEL_INK)
    Poly([(hx - 1.5, hy - 5), (hx + 1.5, hy - 5), (hx + 2.5, hy - 2), (hx - 2.5, hy - 2)]).draw(d, fill=RED)
    d.line([(hx - 7, hy - 1), (hx + 7, hy - 1)], fill=STEEL_INK, width=1.0)


# -- The empty carousel ------------------------------------------------------------------------------------------

POLES = 8


@curio("carnival_carousel", size=(124, 154), anchor=(62, 144), cells=rect(3, 3), lands=("mirrors",), many=4, frames=4, fps=4,
       lights=[dict(x=0, y=-24, w=110, rgb=(1.0, 0.8, 0.5), a=0.3, mode="pulse")])
def carnival_carousel(d, g, m):
    """A little merry-go-round left in the hall of mirrors' gardens, still turning under its striped canopy with its
    bulbs lit and nobody on it: its brass poles bare, the horses that rode them gone off into the gardens (the Carousel
    Horses' quest). Round platform, the centre's mirrored drum, the canopy's scallops and its gilt crown with a pennant;
    it turns a pole's step over its frames."""
    cx, cy = m.at(-1, -1)
    rx, ry = 42.0, 21.0
    turn = m.phase * 360.0 / POLES
    pool(d, cx + 3, cy + 2, rx + 6, ry + 4, 80)
    # the platform: a round deck of boards with a red skirt, the far half of the poles behind the drum
    def deck(L):
        side = Poly(arc_pts(cx, cy - 4, rx, ry, 0, 180, 24) + arc_pts(cx, cy - 12, rx, ry, 180, 0, 24))
        side.draw(L, fill=RED)
        Ell(cx, cy - 12, rx, ry, 40).draw(L, fill=WOOD)
        for k in range(16):
            a = math.radians(turn + k * 22.5)
            L.line([(cx, cy - 12), (cx + rx * math.cos(a), cy - 12 + ry * math.sin(a))], fill=WOOD_SHADE, width=0.6)
        for k in range(12):
            a0 = 15 * k
            Poly(arc_pts(cx, cy - 4, rx, ry, a0 + 3, a0 + 12, 3) + arc_pts(cx, cy - 7, rx, ry, a0 + 12, a0 + 3, 3)).draw(L, fill=GOLD)
    done(d, deck, rim=0.8, rim_k=0.8, deep=1.0, deep_k=0.6, lw=1.3, line=RED_INK)
    top_y = cy - 76

    def poles(far):
        for k in range(POLES):
            a = math.radians(turn + k * 360.0 / POLES)
            if (math.sin(a) < 0) != far:
                continue
            px, py = cx + (rx - 7) * math.cos(a), cy - 12 + (ry - 4) * math.sin(a)
            stroke(d, [(px, py), (px, top_y + 10 + (ry - 4) * math.sin(a))], 3.0, GOLD_INK)
            stroke(d, [(px, py), (px, top_y + 10 + (ry - 4) * math.sin(a))], 1.6, GOLD_LIT)
            # the pole's twist, and the brass collar where a horse rode it
            hy = py - 26
            Ell(px, hy, 2.4, 1.4).draw(d, fill=GOLD, outline=GOLD_INK, width=1)
    poles(True)
    # the centre: a drum of mirrors and gilt panels
    def drum(L):
        body = Poly([(cx - 14, cy - 14), (cx + 14, cy - 14), (cx + 14, top_y + 8), (cx - 14, top_y + 8)])
        body.draw(L, fill=GOLD)
        for k in range(6):
            a = math.radians(turn + k * 60 + 30)
            u = math.cos(a)
            if math.sin(a) < 0:
                continue
            px = cx + 12 * u
            Ell(px, (cy - 14 + top_y + 8) / 2.0, 3.0 * max(0.3, math.sin(a)), 9).draw(L, fill=(200, 220, 240))
        M = L.sub()
        body.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (8.0, 0.0), (2.4, 0.0), shade_rgb=(220, 196, 170), core_rgb=None, reflect_rgb=(80, 30, 60), lit_rgb=(60, 50, 20))
    done(d, drum, rim=0, deep=0, lw=1.2, line=GOLD_INK)
    poles(False)
    # the canopy: a cone of sixteen panels red and white, scalloped at its eave, a gilt crown and a pennant
    peak = (cx, top_y - 30)

    def canopy(L):
        for k in range(16):
            a0 = math.radians(turn + k * 22.5)
            a1 = math.radians(turn + (k + 1) * 22.5)
            p0 = (cx + (rx + 4) * math.cos(a0), top_y + (ry + 2) * math.sin(a0))
            p1 = (cx + (rx + 4) * math.cos(a1), top_y + (ry + 2) * math.sin(a1))
            if math.sin((a0 + a1) * 0.5) < -0.05:
                continue
            Poly([p0, p1, peak]).draw(L, fill=RED if k % 2 == 0 else WHITE)
        eave = Poly(arc_pts(cx, top_y, rx + 4, ry + 2, 0, 180, 24) + arc_pts(cx, top_y + 7, rx + 4, ry + 2, 180, 0, 24))
        eave.draw(L, fill=GOLD)
        for k in range(16):
            a = turn + k * 22.5 + 11.25
            if math.sin(math.radians(a)) < 0:
                continue
            p = (cx + (rx + 4) * math.cos(math.radians(a)), top_y + 7 + (ry + 2) * math.sin(math.radians(a)))
            Poly(arc_pts(p[0], p[1], 4.2, 3.4, 0, 180, 6)).draw(L, fill=RED if k % 2 == 0 else WHITE)
        M = L.sub()
        Poly(arc_pts(cx, top_y, rx + 4, ry + 2, 0, 180, 24) + [peak]).draw(M, fill=(255, 255, 255))
        light_mass(L, M, (14.0, 2.0), (3.0, 1.0), shade_rgb=(226, 200, 216), core_rgb=None, reflect_rgb=(60, 30, 40), lit_rgb=(50, 40, 20))
    done(d, canopy, rim=0, deep=0, lw=1.3, line=RED_INK)
    # bulbs along its eave
    for k in range(16):
        a = math.radians(turn + k * 22.5)
        if math.sin(a) < -0.1:
            continue
        bx, by = cx + (rx + 4) * math.cos(a), top_y + 7 + (ry + 2) * math.sin(a)
        col = BULBS[k % 2 * 2]
        Ell(bx, by, 1.8, 1.8, 8).draw(d, fill=col, outline=mix(col, GOLD_INK, 0.5), width=1)
    cel(d, Ell(peak[0], peak[1] - 2, 5.0, 5.0), GOLD, sh=(1.8, 1.4), tone=GOLD_DEEP, lw=1.0, line_color=GOLD_INK)
    stroke(d, [(peak[0], peak[1] - 6), (peak[0], peak[1] - 12)], 1.2, GOLD_INK)
    Poly([(peak[0], peak[1] - 12), (peak[0] + 9, peak[1] - 10), (peak[0], peak[1] - 7.5)]).draw(d, fill=TEAL, outline=TEAL_DEEP, width=1)


# -- The handcar -------------------------------------------------------------------------------------------------

@curio("carnival_handcar", size=(124, 112), anchor=(80, 98), cells=rect(3, 1), lands=("yards",), many=5, frames=4, fps=2,
       lights=[dict(x=-48, y=-6, w=60, rgb=(0.7, 0.55, 1.0), a=0.28, mode="flicker")])
def carnival_handcar(d, g, m):
    """A railway handcar of the ghost train's yards on a length of track that ends at a buffer stop: a deck of boards on
    four iron wheels, its pump's walking beam see-sawing up and down with nobody at its handles (four frames), a
    lantern on a post at the stop blinking violet; a crow on the buffer."""
    x, y = m.at(-1.0, 0.0)
    pool(d, x + 4, y + 2, 50, 10, 80)
    # the track: two rails along x on sleepers, from the stop at its far end
    for k in range(7):
        u = -2.3 + k * 0.45
        Poly([m.at(u - 0.12, -0.38, 0.5), m.at(u + 0.12, -0.38, 0.5), m.at(u + 0.12, 0.38, 0.5), m.at(u - 0.12, 0.38, 0.5)]).draw(
            d, fill=SLEEPER, outline=mix(SLEEPER, (30, 20, 20), 0.5), width=1)
    for v in (-0.22, 0.22):
        stroke(d, [m.at(-2.45, v, 2), m.at(0.42, v, 2)], 2.6, STEEL_INK)
        stroke(d, [m.at(-2.45, v, 2.4), m.at(0.42, v, 2.4)], 1.2, RAIL)
    # the buffer stop at the far end: a block of timber on iron with a red lamp
    def stop(L):
        box(L, m, -2.5, -0.42, -2.1, 0.42, 0, 16, WOOD_SHADE, top=WOOD, right=WOOD_DEEP, line=False)
        Poly([m.at(-2.1, -0.3, 6), m.at(-2.1, 0.3, 6), m.at(-2.1, 0.3, 13), m.at(-2.1, -0.3, 13)]).draw(L, fill=RED)
    done(d, stop, rim=1.0, rim_k=0.8, deep=1.2, deep_k=0.7, lw=1.2, line=WOOD_DEEP)
    # the lantern on its post beside the stop, lit on two frames of four
    lx, ly = m.at(-2.3, -0.75, 0)
    stroke(d, [(lx, ly), (lx, ly - 44)], 2.6, IRON_DEEP)
    stroke(d, [(lx, ly), (lx, ly - 44)], 1.2, IRON_LIT)
    lit_ = m.frame in (0, 1)
    cel(d, RRect(lx - 4, ly - 56, lx + 4, ly - 44, 2), (210, 170, 255) if lit_ else (110, 90, 140), sh=(1.2, 0.0), tone=GHOST, lw=1.0,
        line_color=IRON_DEEP)
    Poly([(lx - 5, ly - 56), (lx + 5, ly - 56), (lx, ly - 61)]).draw(d, fill=IRON, outline=IRON_DEEP, width=1)
    if lit_:
        over(d, Ell(lx, ly - 50, 9, 9), (200, 160, 255, 60))
    # a crow on the buffer
    cx_, cy_ = m.at(-2.3, 0.0, 17)
    cel(d, Ell(cx_, cy_ - 4, 5.0, 3.6), (40, 36, 52), sh=(1.2, 1.0), tone=(26, 22, 36), lw=0.8, line_color=(20, 16, 28))
    cel(d, Ell(cx_ + 4, cy_ - 8, 2.8, 2.6), (40, 36, 52), sh=None, lw=0.8, line_color=(20, 16, 28))
    Poly([(cx_ + 6, cy_ - 8.6), (cx_ + 9.5, cy_ - 7.6), (cx_ + 6, cy_ - 7)]).draw(d, fill=GOLD_DEEP)
    Ell(cx_ + 4.6, cy_ - 8.6, 0.7, 0.7).draw(d, fill=(255, 220, 120))
    Poly([(cx_ - 5, cy_ - 4), (cx_ - 10, cy_ - 2), (cx_ - 5, cy_ - 2)]).draw(d, fill=(26, 22, 36))
    # the handcar: a deck on four wheels, painted the ghost train's purple
    def car(L):
        for (u, v) in ((-1.25, 0.22), (-0.15, 0.22)):
            wx, wy = m.at(u, v, 7)
            Ell(wx, wy, 6.5, 6.5).draw(L, fill=IRON_DEEP)
            Ell(wx, wy, 3.2, 3.2).draw(L, fill=IRON_LIT)
        box(L, m, -1.55, -0.4, 0.15, 0.4, 9, 15, GHOST, top=WOOD, right=GHOST_DEEP, line=False)
        for k in range(1, 5):
            u = -1.55 + 1.7 * k / 5.0
            L.line([m.at(u, -0.4, 15), m.at(u, 0.4, 15)], fill=WOOD_SHADE, width=0.7)
        L.line([m.at(-1.55, 0.4, 12), m.at(0.15, 0.4, 12)], fill=GOLD, width=1.0)
    done(d, car, rim=1.0, rim_k=0.9, deep=1.2, deep_k=0.7, lw=1.2, line=GHOST_DEEP)
    # its pump: an A of iron in the middle of its deck, and the walking beam on it see-sawing, a handle bar at each end
    px, py = m.at(-0.7, 0.0, 15)
    stroke(d, [(px - 7, py), (px, py - 24)], 2.4, IRON_DEEP)
    stroke(d, [(px + 7, py), (px, py - 24)], 2.4, IRON_DEEP)
    tilt = 16.0 * math.sin(2 * math.pi * m.phase)
    a = math.radians(-26 + tilt)
    L_ = 26.0
    e0 = (px - L_ * math.cos(a), py - 24 - L_ * math.sin(a))
    e1 = (px + L_ * math.cos(a), py - 24 + L_ * math.sin(a))
    stroke(d, [e0, e1], 3.8, IRON_DEEP)
    stroke(d, [e0, e1], 1.8, IRON_LIT)
    for (ex_, ey_) in (e0, e1):
        stroke(d, [(ex_, ey_ - 6), (ex_, ey_ + 6)], 3.0, WOOD_DEEP)
        stroke(d, [(ex_, ey_ - 6), (ex_, ey_ + 6)], 1.4, WOOD_LIT)
    Ell(px, py - 24, 2.6, 2.6).draw(d, fill=GOLD, outline=GOLD_INK, width=1)


# -- The candy-floss cart ----------------------------------------------------------------------------------------

@curio("carnival_flosscart", size=(104, 140), anchor=(62, 126), cells=rect(2, 1), lands=("pier",), many=7, frames=4, fps=5)
def carnival_flosscart(d, g, m):
    """A candy-floss cart on the pier: a cart of white boards with a pink skirt on two red wheels, a striped umbrella of
    pink and white over it, the floss spinning up pink in its drum (four frames), cones of it standing in a rack, and a
    puff of it got away and caught on the umbrella's edge."""
    x, y = m.at(-0.5, 0.0)
    pool(d, x + 3, y + 2, 34, 10, 80)

    def cart(L):
        box(L, m, -1.42, -0.36, 0.42, 0.36, 12, 36, WHITE, top=WHITE, right=WHITE_SHADE, line=False)
        Poly([m.at(-1.42, 0.36, 12), m.at(0.42, 0.36, 12), m.at(0.42, 0.36, 22), m.at(-1.42, 0.36, 22)]).draw(L, fill=FLOSS)
        Poly([m.at(0.42, 0.36, 12), m.at(0.42, -0.36, 12), m.at(0.42, -0.36, 22), m.at(0.42, 0.36, 22)]).draw(L, fill=FLOSS_DEEP)
        for k in range(6):
            u = -1.42 + (k + 0.5) * 1.84 / 6
            sx, sy = m.at(u, 0.36, 12)
            Poly(arc_pts(sx, sy, 4.0, 3.0, 0, 180, 6)).draw(L, fill=FLOSS if k % 2 else WHITE)
        L.line([m.at(-1.42, 0.36, 24), m.at(0.42, 0.36, 24)], fill=GOLD, width=1.2)
    done(d, cart, rim=1.0, rim_k=0.8, deep=1.2, deep_k=0.7, lw=1.2, line=(150, 80, 110))
    for (u, v) in ((-1.1, 0.4), (0.15, 0.4)):
        wx, wy = m.at(u, v, 8)
        cel(d, Ell(wx, wy, 8, 8), RED, sh=None, lw=1.1, line_color=RED_INK)
        Ell(wx, wy, 5.5, 5.5).draw(d, fill=WHITE)
        for k in range(6):
            a = math.radians(k * 30)
            d.line([(wx - 5.5 * math.cos(a), wy - 5.5 * math.sin(a)), (wx + 5.5 * math.cos(a), wy + 5.5 * math.sin(a))], fill=RED, width=1.0)
        Ell(wx, wy, 1.6, 1.6).draw(d, fill=GOLD)
    # the umbrella's pole, then its drum and the floss spinning in it
    ux, uy = m.at(-1.2, -0.1, 36)
    stroke(d, [(ux, uy), (ux, uy - 66)], 2.0, STEEL_INK)
    dx_, dy_ = m.at(-0.3, 0.0, 36)
    cel(d, Poly(arc_pts(dx_, dy_, 14, 6, 0, 180, 12) + arc_pts(dx_, dy_ - 9, 14, 6, 180, 0, 12)), (220, 224, 236), sh=(4.0, 0.0),
        tone=(170, 176, 196), lw=1.1, line_color=STEEL_INK)
    Ell(dx_, dy_ - 9, 14, 6).draw(d, fill=(110, 110, 130), outline=STEEL_INK, width=1)
    spin = m.phase * 360.0
    puff = []
    for k in range(7):
        a = math.radians(spin + k * 360.0 / 7)
        puff.append(Ell(dx_ + 8 * math.cos(a), dy_ - 15 + 3 * math.sin(a) - 4 * (k % 2), 6.0, 5.0))
    blob(d, puff + [Ell(dx_, dy_ - 18, 9, 7)], FLOSS, sh=(2.0, 1.6), tone=FLOSS_DEEP, lw=1.0, line_color=(170, 90, 130))
    for k in range(3):
        a = math.radians(spin * 2 + k * 120)
        d.line(arc_pts(dx_, dy_ - 16, 7, 3, math.degrees(a), math.degrees(a) + 80, 6), fill=FLOSS_LIT, width=1.2)
    # cones of it in a rack at the cart's end
    for k in range(3):
        cx_, cy_ = m.at(-1.25 + k * 0.22, 0.25, 36)
        Poly([(cx_ - 2, cy_ - 2), (cx_ + 2, cy_ - 2), (cx_, cy_ + 6)]).draw(d, fill=CANVAS, outline=(150, 120, 90), width=1)
        cel(d, Ell(cx_, cy_ - 6, 4.6, 4.6), FLOSS, sh=(1.2, 1.0), tone=FLOSS_DEEP, lw=0.8, line_color=(170, 90, 130))
    # the umbrella: eight panels pink and white, a gilt knob
    tx, ty = ux, uy - 70
    span, drop = 42.0, 14.0

    def umbrella(L):
        rim_ = arc_pts(tx, ty + drop, span, span * 0.38, 0, 180, 24)
        for k in range(8):
            a0, a1 = k * 22.5, (k + 1) * 22.5
            p = arc_pts(tx, ty + drop, span, span * 0.38, a0, a1, 4)
            Poly(p + [(tx, ty)]).draw(L, fill=FLOSS if k % 2 == 0 else WHITE)
        for k in range(8):
            p = (tx + span * math.cos(math.radians(k * 22.5 + 11.25)), ty + drop + span * 0.38 * math.sin(math.radians(k * 22.5 + 11.25)))
            Poly(arc_pts(p[0], p[1], 4.4, 3.0, 0, 180, 6)).draw(L, fill=FLOSS_DEEP if k % 2 == 0 else WHITE)
        M = L.sub()
        Poly(rim_ + [(tx, ty)]).draw(M, fill=(255, 255, 255))
        light_mass(L, M, (12.0, 3.0), (3.0, 1.0), shade_rgb=(226, 200, 216), core_rgb=None, reflect_rgb=(60, 30, 40), lit_rgb=(50, 40, 20))
    done(d, umbrella, rim=0, deep=0, lw=1.2, line=(150, 80, 110))
    Ell(tx, ty - 1, 2.6, 2.6).draw(d, fill=GOLD, outline=GOLD_INK, width=1)
    # a puff of floss got away and caught on the umbrella's edge
    fx, fy = tx + span * 0.9, ty + drop + 4
    blob(d, [Ell(fx, fy, 5, 4), Ell(fx + 4, fy - 2, 4, 3.4), Ell(fx + 2, fy + 3, 3.6, 3)], FLOSS_LIT, sh=(1.0, 1.0), tone=FLOSS,
         lw=0.8, line_color=(170, 90, 130))


# -- The balloons ------------------------------------------------------------------------------------------------

@curio("carnival_balloons", size=(76, 152), anchor=(38, 140), cells=rect(1, 1), lands=(), many=3, sway=3.0)
def carnival_balloons(d, g, m):
    """A bunch of balloons tied to a sandbag, got away from a seller and caught: seven balloons of the fair's colours on
    their strings, a heart among them, bobbing in the wind."""
    x, y = m.at(0, 0)
    pool(d, x + 2, y + 1, 12, 5, 80)
    cel(d, Poly([(x - 8, y - 2), (x + 8, y - 2), (x + 7, y - 12), (x, y - 16), (x - 7, y - 12)]), SAND, sh=(2.6, 0.0),
        tone=shade(SAND), lw=1.1, line_color=ink(SAND))
    d.line([(x - 3, y - 14), (x + 3, y - 14)], fill=ink(SAND), width=1.0)
    knot = (x, y - 18)
    balloons = ((-14, -104, RED), (8, -114, GOLD), (-2, -126, TEAL), (18, -98, (255, 140, 190)), (-22, -88, BLUE),
                (4, -92, WHITE), (-10, -116, (170, 120, 230)))
    for (dx, dy, col) in balloons:
        tip = (x + dx * 0.9, y + dy + 12)
        d.line(bez(knot, (x + dx * 0.3, y + dy * 0.6), tip, 8), fill=(236, 232, 222), width=0.6)
    for (k, (dx, dy, col)) in enumerate(sorted(balloons, key=lambda b: b[1])):
        bx, by = x + dx, y + dy
        if k == 3:
            heart = Poly([(bx, by + 10)] + arc_pts(bx - 5, by - 2, 6, 6, 135, 315, 8) + arc_pts(bx + 5, by - 2, 6, 6, 225, 405, 8))
            cel(d, heart, col, sh=(2.4, 1.6), tone=shade(col), lw=1.0, line_color=ink(col), hi=(0.8, 0.8), hi_tone=lit(col))
        else:
            cel(d, Ell(bx, by, 8.0, 9.6), col, sh=(2.6, 2.0), tone=shade(col), lw=1.0, line_color=ink(col), hi=(0.9, 0.9), hi_tone=lit(col))
        Ell(bx - 3, by - 4, 1.8, 2.6).draw(d, fill=(255, 255, 255, 220))
        Poly([(bx - 2, by + 9.4), (bx + 2, by + 9.4), (bx, by + 12)]).draw(d, fill=shade(col))
