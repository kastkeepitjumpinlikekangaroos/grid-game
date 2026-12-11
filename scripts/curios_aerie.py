"""The Aerie's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Aerie is
peaks over a sea of cloud in the wind and the sun: what stands on them is the sky-folk's instruments and toys, and the
rocs'.

- **The wind mast**, on the steps: a tall pole on a stone foot, a vane on its top and three cups spinning under it
  (four frames of a third of a turn), a windsock off its arm, all of it leaning with the wind.
- **The kite**, in the meadows: staked to the ground on a long line and flying high over it, its tail of bows,
  swaying in the wind.
- **The roc's nest**, in the eyries: a nest of branches as big as a cart, three great eggs in it, one cracked,
  down drifting off it.
- **The lightning coil**, in the storm fields: a copper coil on a stone base, its ball crackling with arcs (four
  frames), sparks off it.
- **The star compass**, in the court: a marble plinth, a gold star floating over it and turning (four frames), a
  ring of brass round it.
- **The sky skiff**, out in the sea of cloud anywhere: a little boat under a balloon sail, moored off the edge,
  bobbing (four frames), a lantern at its bow."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, blob, box, cel, clipped, curio, done, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, light_mass, lit, mask_of, mix, over, pool, rect, shade, stroke)
from landmarks_aerie import (BRASS, BRASS_CORE, BRASS_DEEP, BRASS_LIT, BRASS_LM, BRASS_SHADE, MARBLE, MARBLE_DEEP,  # noqa: F401
                             MARBLE_LIT, MARBLE_LM, MARBLE_SHADE, SUN, SUN_DEEP, SUN_LIT, _band, _globe, _h, _mbox, _metal,
                             _sphere, _star, _tube)

STONE = (176, 176, 192)            # the peaks' pale rock
POLE = (226, 222, 214)             # painted white
RED = (222, 70, 56)
WHITE = (248, 246, 240)
SKY_BLUE = (90, 170, 230)
GOLD = (250, 200, 80)
TWIG = (138, 104, 72)
TWIG_DARK = (96, 70, 54)
DOWN = (240, 236, 226)
EGG = (238, 230, 206)
EGG_BLUE = (190, 222, 232)
COPPER = (206, 118, 66)
COPPER_LIT = (240, 170, 110)
ARC = (196, 236, 255)
ARC_CORE = (250, 254, 255)
HULL = (150, 100, 66)
SAIL = (246, 230, 190)
LAMP = (255, 206, 110)
CLOUD_SHADOW = (150, 164, 196)
STAR_GOLD = (240, 200, 96)


def _lamp(d, x, y, s=1.0):
    """A small brass lantern hung by its ring at (x, y), its glass lit (painted: it is in frames)."""
    d.line([(x, y - 2 * s), (x, y + 1)], fill=BRASS_DEEP, width=0.8)
    body = Poly([(x - 3 * s, y + 2), (x + 3 * s, y + 2), (x + 3.8 * s, y + 6.5 * s), (x + 3 * s, y + 11 * s), (x - 3 * s, y + 11 * s),
                 (x - 3.8 * s, y + 6.5 * s)])
    cel(d, body, LAMP, sh=(1.0, 0.0), tone=shade(LAMP, 0.6), lw=0.9, line_color=BRASS_DEEP)
    Poly(arc_pts(x, y + 2, 3.6 * s, 2.6 * s, 180, 360, 6)).draw(d, fill=BRASS)
    d.line([(x - 3.6 * s, y + 11 * s), (x + 3.6 * s, y + 11 * s)], fill=BRASS_DEEP, width=1.3)
    Ell(x, y + 6.5 * s, 1.3 * s, 2.0 * s).draw(d, fill=(255, 248, 220))


# -- The wind mast ------------------------------------------------------------------------------------------

@curio("aerie_windmast", size=(72, 168), anchor=(32, 156), cells=rect(1, 1), lands=("steps",), many=5,
       frames=4, fps=8, sway=3.0)
def aerie_windmast(d, g, m):
    """A white pole on a stone foot: on its top a brass vane, under it three cups on arms spinning in the wind (a third
    of a turn over the frames); off an arm halfway up a red and white windsock blowing out, its tail flapping; a brass
    barometer on the pole, its needle at storm. Redrawn in the sprite quality pass (2026-12-11): the pole painted white
    with a lilac shade, the brass a metal, the sock lit and shaded."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 16, 6, 70)
    _mbox(d, m, -0.3, -0.3, 0.3, 0.3, 0, 9, col=STONE, top=lit(STONE, 0.5), right=shade(STONE, 0.9), lw=1.3)
    top = y - 132
    stroke(d, [(x, y - 8), (x, top)], 4.4, ink(POLE))
    stroke(d, [(x, y - 8), (x, top)], 2.8, POLE)
    stroke(d, [(x + 0.7, y - 8), (x + 0.7, top)], 1.2, (190, 186, 210))
    d.line([(x - 0.8, y - 10), (x - 0.8, top)], fill=WHITE, width=0.7)
    for zz in (30, 70, 110):
        d.line([(x - 1.6, y - zz), (x + 1.6, y - zz)], fill=(170, 166, 190), width=0.8)
    # the barometer on the pole: a brass rim, a white face, its needle swung over to storm
    bx, by = x - 0.5, y - 58
    _sphere(d, bx, by, 6.4, BRASS, lit_=BRASS_LIT, shade_=BRASS_SHADE, lw=1.1, line=BRASS_DEEP)
    Ell(bx, by, 4.6, 4.6).draw(d, fill=(250, 248, 240))
    for k in range(7):
        a = math.radians(200 + k * 23)
        d.line([(bx + 3.4 * math.cos(a), by + 3.4 * math.sin(a)), (bx + 4.4 * math.cos(a), by + 4.4 * math.sin(a))], fill=(90, 80, 90), width=0.6)
    d.line([(bx, by), (bx + 3.6 * math.cos(math.radians(325)), by + 3.6 * math.sin(math.radians(325)))], fill=RED, width=0.9)
    Ell(bx, by, 0.9, 0.9).draw(d, fill=BRASS_DEEP)
    # the windsock: an arm out to the right, its ring and the striped cone blowing off it, its tail flapping
    wy = y - 86
    ph = 2 * math.pi * m.phase
    flap = 2.2 * math.sin(ph)
    stroke(d, [(x, wy), (x + 12, wy)], 2.2, BRASS_DEEP)
    stroke(d, [(x, wy - 0.4), (x + 12, wy - 0.4)], 0.9, BRASS)
    sock = [(x + 12, wy - 5), (x + 38, wy - 1 + flap), (x + 38, wy + 4 + flap * 1.2), (x + 12, wy + 6)]

    def lerp(p, q, t):
        return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

    def sock_lay(L):
        Poly(sock).draw(L, fill=WHITE)
        for (a, b) in ((0.0, 0.22), (0.45, 0.67)):
            Poly([lerp(sock[0], sock[1], a), lerp(sock[0], sock[1], b), lerp(sock[3], sock[2], b), lerp(sock[3], sock[2], a)]).draw(L, fill=RED)
        Poly([lerp(sock[0], sock[1], 0.9), sock[1], sock[2], lerp(sock[3], sock[2], 0.9)]).draw(L, fill=RED)
        M = L.sub()
        Poly(sock).draw(M, fill=(255, 255, 255))
        light_mass(L, M, (0.0, 4.6), (0.0, 1.6), shade_rgb=(210, 196, 226), core_rgb=None, reflect_rgb=None, lit_rgb=(60, 50, 40))
        L.line([lerp(sock[0], sock[1], t) for t in (0.3, 0.6)], fill=(255, 255, 255), width=0.8)
    done(d, sock_lay, rim=0, deep=0, lw=1.1, line=(150, 60, 56))
    cel(d, Ell(x + 12, wy + 0.5, 2.2, 5.6), BRASS, sh=(1.0, 0.0), tone=BRASS_SHADE, lw=0.9, line_color=BRASS_DEEP)
    # the cups: three arms in a level round the hub, the far ones behind the pole
    hy = top + 12
    turn = m.phase * 2 * math.pi / 3

    def cup(k):
        a = turn + k * 2 * math.pi / 3
        px, py = x + 16 * math.cos(a), hy + 8 * math.sin(a)
        _tube(d, [(x, hy), (px, py)], 1.2, ink_w=1.2, glint=False)
        # the cup's open face is turned along its way round: seen open, a dark mouth; seen from behind, a round back
        face = math.cos(a + math.pi / 2)
        _sphere(d, px, py, 4.6, BRASS, lit_=BRASS_LIT, shade_=BRASS_SHADE, lw=1.0, line=BRASS_DEEP)
        if face > -0.2:
            Ell(px + 1.6 * face, py, 3.2 * max(0.3, face), 3.2).draw(d, fill=BRASS_CORE)
    order = sorted(range(3), key=lambda k: math.sin(turn + k * 2 * math.pi / 3))
    for k in order:
        if math.sin(turn + k * 2 * math.pi / 3) < 0:
            cup(k)
    _metal(d, Ell(x, hy, 3.4, 2.6), (2.4, 1.0), (1.0, 0.6), lw=0.9)
    for k in order:
        if math.sin(turn + k * 2 * math.pi / 3) >= 0:
            cup(k)
    # the vane on the very top: an arrow into the wind, its tail fin behind
    vy = top - 2
    stroke(d, [(x, top + 4), (x, vy)], 2.0, BRASS_DEEP)
    _tube(d, [(x - 20, vy), (x + 17.4, vy)], 1.0, ink_w=0.9, glint=False)
    _metal(d, Poly([(x - 26, vy), (x - 18, vy - 4), (x - 18, vy + 4)]), (0.0, 2.4), (0.0, 1.0), lw=1.0)
    _metal(d, Poly([(x + 10, vy), (x + 22, vy - 9), (x + 24, vy - 1), (x + 20, vy + 3)]), (0.0, 3.2), (0.0, 1.2), lw=1.0)
    _sphere(d, x, vy, 2.6, GOLD, lw=0.9)


# -- The kite -----------------------------------------------------------------------------------------------

@curio("aerie_kite", size=(112, 232), anchor=(36, 218), cells=rect(1, 1), lands=("meadows",), many=5, sway=6.0)
def aerie_kite(d, g, m):
    """A kite of red and sky blue with a grinning face painted on it, flying high on a long line from a stake in the
    grass, a reel of line beside it, its tail of bows streaming off it; leaning and swinging with the wind. Redrawn in
    the sprite quality pass (2026-12-11): each pane lit or shaded by how it turns to the sun, the face its story."""
    x, y = m.at(0, 0)
    pool(d, x + 2, y + 2, 12, 5, 60)
    # the stake, the reel at its foot
    cel(d, Limb([(x - 2, y + 2), (x - 1, y - 14)], [1.2, 1.0], cap=True, cap0=True), TWIG, sh=(0.8, 0.0), tone=TWIG_DARK, lw=0.9)
    cel(d, Ell(x + 6, y - 3, 5, 5), TWIG, sh=(2.0, 1.4), tone=TWIG_DARK, lw=1.1, hi=(0.8, 0.8), hi_tone=lit(TWIG, 0.5))
    Ell(x + 6, y - 3, 3.0, 3.0).draw(d, fill=(236, 226, 200))
    for r_ in (2.2, 1.4):
        d.line(arc_pts(x + 6, y - 3, r_, r_, 0, 360, 10), fill=(176, 160, 130), width=0.5)
    # the line, sagging a little, up to the kite
    kx, ky = x + 42, y - 178
    line = [((1 - t) ** 2 * (x - 1) + 2 * (1 - t) * t * (x + 34) + t * t * kx,
             (1 - t) ** 2 * (y - 13) + 2 * (1 - t) * t * (y - 70) + t * t * (ky + 6)) for t in (i / 16.0 for i in range(17))]
    d.line(line, fill=(120, 110, 100), width=1.0)
    # the tail, streaming off its foot down to the left, bows along it
    tail = [(kx + 1 + 22 * t, ky + 28 + 46 * t + 6 * math.sin(t * 7)) for t in (i / 12.0 for i in range(13))]
    d.line(tail, fill=(120, 110, 100), width=1.0)
    for (i, col, k) in ((3, GOLD, 1.3), (6, RED, 1.3), (9, SKY_BLUE, 1.3), (12, GOLD, 1.0)):
        bx, by = tail[i]
        for sd in (-1, 1):
            cel(d, Poly([(bx, by), (bx + sd * 5 * k, by - 3 * k), (bx + sd * 5 * k, by + 3 * k)]), col, sh=(0.0, 1.2 * k), tone=shade(col, 0.7),
                lw=0.8)
        Ell(bx, by, 1.2 * k, 1.2 * k).draw(d, fill=shade(col, 0.9))
    # the kite: a diamond in four panes, each lit or in shade, its spars across it, a grinning face on it
    T, Rr, B, L = (kx, ky - 24), (kx + 17, ky - 2), (kx + 1, ky + 28), (kx - 17, ky - 4)
    C = (kx, ky)

    def kite(Ld):
        for (pts, col) in (((T, Rr, C), lit(SKY_BLUE, 0.5)), ((T, C, L), lit(RED, 0.25)), ((L, C, B), SKY_BLUE), ((C, Rr, B), shade(RED, 0.6))):
            Poly(pts).draw(Ld, fill=col)
        Ld.line([T, B], fill=(140, 100, 66), width=1.3)
        Ld.line([L, Rr], fill=(140, 100, 66), width=1.3)
        for sd in (-1, 1):
            ex, ey = kx + sd * 5.5, ky - 6
            Ell(ex, ey, 3.4, 3.8).draw(Ld, fill=(255, 255, 250))
            Ell(ex + 0.6, ey + 0.6, 1.8, 2.2).draw(Ld, fill=(40, 30, 50))
            Ell(ex - 0.2, ey - 0.6, 0.7, 0.7).draw(Ld, fill=(255, 255, 255))
        Poly(arc_pts(kx, ky + 3, 8.0, 6.5, 10, 170, 12)).draw(Ld, fill=(60, 30, 50))
        Poly(arc_pts(kx, ky + 5.5, 4.4, 3.4, 20, 160, 8)).draw(Ld, fill=(240, 100, 110))
        for sd in (-1, 1):
            Ell(kx + sd * 10, ky + 1, 2.4, 1.4).draw(Ld, fill=(255, 150, 160))
    done(d, kite, rim=0, deep=0, lw=1.5, line=(70, 40, 60))
    _sphere(d, kx, ky - 15, 1.8, GOLD, lw=0.6)


# -- The roc's nest -----------------------------------------------------------------------------------------

def _sticks(d, cx, cy, rx, ry, a0, a1, seed, z=0.0):
    """Sticks laid crosswise round an arc of the nest's rim, from angle a0 to a1 (degrees, y down): each inked, lit along
    its top, its cut end pale."""
    n = int(abs(a1 - a0) / 9)
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        px, py = cx + rx * math.cos(a), cy + ry * math.sin(a) - z
        tilt = math.radians(-30 + 60 * _h(seed, i))
        ln = 12 + 8 * _h(i, seed)
        p0 = (px - ln * math.cos(tilt) * 0.5, py - ln * math.sin(tilt) * 0.3)
        p1 = (px + ln * math.cos(tilt) * 0.5, py + ln * math.sin(tilt) * 0.3)
        col = TWIG if i % 3 else lit(TWIG, 0.5)
        stroke(d, [p0, p1], 3.0, TWIG_DARK)
        stroke(d, [p0, p1], 1.6, col)
        d.line([(p0[0] + 0.5, p0[1] - 0.5), ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 0.5)], fill=lit(col, 0.6), width=0.6)
        Ell(p1[0], p1[1], 0.9, 0.9).draw(d, fill=(226, 200, 160))


def _egg(d, x, y, r, col, cracked=False):
    """A great egg standing in the down: speckled, glossy, lit whole; `cracked`, its top broken open and a chick's head
    poking out of it, its beak wide."""
    egg = Poly(arc_pts(x, y - r * 1.25, r, r * 1.3, 180, 360, 14) + arc_pts(x, y - r * 1.25, r, r * 1.25, 0, 180, 14))

    def spots(L):
        for k in range(6):
            Ell(x - r * 0.5 + r * 0.9 * _h(x, k), y - r * 2.0 + r * 1.7 * _h(k, y), 1.2, 0.9).draw(L, fill=shade(col, 0.7))
    if cracked:
        zz = [(x - r * 1.05, y - r * 1.45), (x - r * 0.5, y - r * 1.75), (x - r * 0.15, y - r * 1.45), (x + r * 0.25, y - r * 1.8),
              (x + r * 0.6, y - r * 1.5), (x + r * 1.05, y - r * 1.7)]
        # the chick: a fuzzy yellow head and a wing up out of the shell
        hx, hy = x - r * 0.05, y - r * 2.1
        blob(d, [Ell(hx, hy, r * 0.62, r * 0.56), Ell(hx - r * 0.3, hy - r * 0.5, r * 0.22, r * 0.2), Ell(hx + r * 0.1, hy - r * 0.6, r * 0.2, r * 0.22)],
             (255, 222, 96), sh=(1.4, 1.2), tone=(232, 176, 60), lw=1.0, line_color=(150, 100, 40))
        Ell(hx + r * 0.15, hy - r * 0.08, 1.1, 1.3).draw(d, fill=(40, 30, 40))
        Ell(hx + r * 0.05, hy - r * 0.2, 0.5, 0.5).draw(d, fill=(255, 255, 255))
        cel(d, Poly([(hx - r * 0.4, hy + r * 0.05), (hx - r * 1.05, hy + r * 0.05), (hx - r * 0.4, hy + r * 0.32)]), (250, 150, 60), sh=None, lw=0.8,
            line_color=(150, 80, 30))
        cel(d, Poly([(hx - r * 0.4, hy - r * 0.04), (hx - r * 1.0, hy - r * 0.2), (hx - r * 0.45, hy - r * 0.2)]), (250, 170, 70), sh=None, lw=0.7,
            line_color=(150, 80, 30))
        clipped(d, Poly(zz + [(x + r * 1.1, y + 2), (x - r * 1.1, y + 2)]),
                lambda L: (cel(L, egg, col, sh=(r * 0.65, 0.0), tone=shade(col, 0.7), hi=(r * 0.25, 0), hi_tone=lit(col, 0.6), lw=1.3), spots(L)))
        d.line(zz, fill=(70, 60, 60), width=1.2)
        for (u, v, a) in ((-1.4, -1.2, 30), (1.3, -1.0, -20)):
            Poly([(x + u * r, y - r + v), (x + u * r + 3.5, y - r + v - 1.6), (x + u * r + 2.4, y - r + v + 1.8)]).draw(d, fill=lit(col, 0.4),
                                                                                                             outline=(110, 100, 100), width=0.6)
        return
    cel(d, egg, col, sh=(r * 0.65, 0.0), tone=shade(col, 0.7), hi=(r * 0.25, 0), hi_tone=lit(col, 0.6), lw=1.3)
    clipped(d, egg, spots)
    Ell(x - r * 0.4, y - r * 1.85, r * 0.22, r * 0.3).draw(d, fill=(255, 255, 252))


@curio("aerie_nest", size=(116, 84), anchor=(58, 72), cells=rect(2, 2), lands=("eyries",), many=4,
       emit=[dict(x=0, y=-28, sx=18, sy=6, kind="motes", rate=1.5, rgb=(1.0, 1.0, 1.0))])
def aerie_nest(d, g, m):
    """A roc's nest of whole branches laid crosswise, as big as a cart, lined with down; three great eggs in it, one of
    them hatching, a chick's head poking out of its broken top, white feathers lying about. Redrawn in the sprite quality
    pass (2026-12-11): the bulk of sticks lit and deep, the eggs glossy, the chick its story."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 3, 40, 15, 60)
    rx, ry = 34, 15
    # the nest's bulk: a low ring of sticks, its hollow lined with down
    blob(d, [Ell(cx, cy - 8, rx + 4, ry + 6)], TWIG, sh=(14.0, 4.0), tone=TWIG_DARK, lw=1.5, regions=[(Ell(cx - 14, cy - 12, 18, 6), lit(TWIG, 0.4))])
    _sticks(d, cx, cy - 10, rx, ry, 180, 360, 1.0, 4)
    cel(d, Ell(cx, cy - 15, rx - 7, ry - 6), DOWN, sh=(0.0, -4.0), tone=(196, 190, 200), lw=1.1, line_color=(150, 130, 110))
    for k in range(7):
        a = math.radians(200 + k * 20)
        Ell(cx + (rx - 9) * math.cos(a), cy - 15 + (ry - 7) * math.sin(a), 3.2, 1.6).draw(d, fill=(255, 255, 255))
    _egg(d, cx - 10, cy - 12, 8.5, EGG)
    _egg(d, cx + 12, cy - 14, 8.0, EGG_BLUE, cracked=True)
    _egg(d, cx + 1, cy - 7, 9.0, EGG)
    _sticks(d, cx, cy - 6, rx + 1, ry + 1, 0, 180, 2.0, 2)
    # feathers about it
    for (u, v, a) in ((-36, -2, 20), (30, 2, -30), (-6, -32, 70)):
        r = math.radians(a)
        p0, p1 = (cx + u, cy + v), (cx + u + 12 * math.cos(r), cy + v - 12 * math.sin(r))
        cel(d, Limb([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), p1], [0.6, 2.6, 0.6]), WHITE, sh=(0.0, 1.0), tone=(206, 208, 226), lw=0.8,
            line_color=(140, 140, 160))
        d.line([p0, p1], fill=(196, 194, 210), width=0.5)


# -- The lightning coil -------------------------------------------------------------------------------------

@curio("aerie_coil", size=(80, 148), anchor=(40, 134), cells=rect(1, 1), lands=("stormfields",), many=5,
       frames=4, fps=8,
       lights=[dict(x=0, y=-2, w=70, rgb=(0.7, 0.88, 1.0), a=0.35, mode="spark")],
       emit=[dict(x=0, y=-100, sx=6, sy=4, kind="sparks", rate=2.0, rgb=(0.78, 0.92, 1.0))])
def aerie_coil(d, g, m):
    """A coil of copper wound round a column on a stone base, a copper ball on its top crackling with arcs of pale
    lightning that jump about it from frame to frame, the stones round its foot scorched where they have struck. Redrawn
    in the sprite quality pass (2026-12-11): each turn of copper a lit bar, the ball a metal, a pale flash round it."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 18, 7, 70)
    # scorch marks on the ground round it
    for (u, v, r_) in ((-13, 3, 4.5), (12, 5, 3.6)):
        over(d, Poly([(x + u + r_ * math.cos(math.radians(a)) * (1.0 if k % 2 else 0.45), y + v + r_ * 0.5 * math.sin(math.radians(a)) *
                       (1.0 if k % 2 else 0.45)) for k, a in enumerate(range(0, 360, 30))]), (40, 36, 50, 90))

    def scorch(L, faces):
        tp, lf, rf = faces
        for (u, z) in ((-0.15, 9), (0.2, 4)):
            px, py = m.at(u, 0.34, z)
            Poly([(px + 3.4 * math.cos(math.radians(a)) * (1.0 if k % 2 else 0.4), py + 3.4 * math.sin(math.radians(a)) * (1.0 if k % 2 else 0.4))
                  for k, a in enumerate(range(0, 360, 36))]).draw(L, fill=(70, 66, 84))
    _mbox(d, m, -0.34, -0.34, 0.34, 0.34, 0, 14, col=STONE, top=lit(STONE, 0.5), right=shade(STONE, 0.9), lw=1.3, detail=scorch)
    # the column, and the coil round it in turns
    z0, z1 = 14, 84
    cel(d, RRect(x - 5, y - z1, x + 5, y - z0, 2), (90, 80, 90), sh=(3.0, 0.0), tone=(60, 52, 66), lw=1.2)
    turns = 11
    for k in range(turns):
        zz = z0 + 4 + (z1 - z0 - 8) * k / (turns - 1)
        r = 10.5 - 2.5 * k / turns
        d.line(arc_pts(x, y - zz, r, r * 0.42, 0, 180, 12), fill=ink(COPPER), width=3.8)
        d.line(arc_pts(x, y - zz, r, r * 0.42, 0, 180, 12), fill=shade(COPPER, 0.6), width=2.4)
        d.line(arc_pts(x, y - zz - 0.5, r, r * 0.42, 15, 160, 10), fill=COPPER, width=1.5)
        d.line(arc_pts(x, y - zz - 0.9, r, r * 0.42, 110, 165, 5), fill=(255, 220, 180), width=0.9)
    # the ball on its top, its ring, and the flash round it
    by = y - z1 - 10
    f = m.frame
    over(d, Ell(x, by, 15 + 3 * (f % 2), 15 + 3 * (f % 2)), (200, 230, 255, 46))
    cel(d, Ell(x, y - z1 - 2, 10, 3.6), COPPER, sh=(3.0, 0.0), tone=shade(COPPER, 0.6), lw=1.1)
    _sphere(d, x, by, 9.0, COPPER, lit_=COPPER_LIT, shade_=shade(COPPER, 0.6), lw=1.3)
    # the arcs: three jagged forks off the ball, somewhere else each frame
    for k in range(3):
        a = math.radians(-160 + 140 * _h(f + 1, k) + k * 40)
        ln = 16 + 10 * _h(k, f + 3)
        pts = [(x + 9 * math.cos(a), by + 9 * math.sin(a))]
        for j in range(1, 5):
            t = j / 4.0
            jit = (8 * _h(f * 7 + k, j) - 4)
            pts.append((x + (9 + ln * t) * math.cos(a) - jit * math.sin(a), by + (9 + ln * t) * math.sin(a) + jit * math.cos(a)))
        d.line(pts, fill=(110, 160, 236), width=3.2)
        d.line(pts, fill=ARC, width=1.8)
        d.line(pts, fill=ARC_CORE, width=0.8)
        # a twig of it off its second kink
        q = pts[2]
        d.line([q, (q[0] + 5 * math.cos(a + 0.9), q[1] + 5 * math.sin(a + 0.9))], fill=ARC, width=1.0)
    Ell(x - 2, by - 3, 3.0, 2.4).draw(d, fill=ARC_CORE)


# -- The star compass ---------------------------------------------------------------------------------------

@curio("aerie_compass", size=(96, 124), anchor=(48, 110), cells=rect(1, 1), lands=("court",), many=5, frames=4, fps=4)
def aerie_compass(d, g, m):
    """A marble plinth with the court's stars set in gold in its face, and over it a gold star of eight points lying level,
    floating and turning slowly (an eighth of a turn over the frames) and bobbing, a ring of brass round it on three thin
    stays. Redrawn in the sprite quality pass (2026-12-11): the star cut in facets, each lit or shaded by how it turns to
    the sun, its edge in gold under it; the ring a brass bar; the plinth finished in lilac."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 20, 8, 70)
    _mbox(d, m, -0.36, -0.36, 0.36, 0.36, 0, 6, lw=1.2)

    def stars(L, faces):
        for (u, z, r_) in ((-0.12, 22, 2.4), (0.05, 15, 1.8), (-0.04, 10, 1.4)):
            px, py = m.at(u, 0.24, z)
            Poly([(px, py - r_), (px + r_ * 0.3, py - r_ * 0.3), (px + r_, py), (px + r_ * 0.3, py + r_ * 0.3), (px, py + r_),
                  (px - r_ * 0.3, py + r_ * 0.3), (px - r_, py), (px - r_ * 0.3, py - r_ * 0.3)]).draw(L, fill=STAR_GOLD)
    _mbox(d, m, -0.24, -0.24, 0.24, 0.24, 6, 30, lw=1.3, detail=stars)
    _mbox(d, m, -0.3, -0.3, 0.3, 0.3, 30, 35, lw=1.2)
    bob = 2.0 * math.sin(2 * math.pi * m.phase)
    sz = 66 + bob
    R = 34
    # the ring of brass, level round the star: its far half, the star, its near half; and its three stays from the plinth
    far = arc_pts(x, y - 64, R, R * 0.5, 180, 360, 24)
    near = arc_pts(x, y - 64, R, R * 0.5, 0, 180, 24)
    for a in (210, 330, 90):
        r = math.radians(a)
        p = (x + R * math.cos(r), y - 64 + R * 0.5 * math.sin(r))
        _tube(d, [(x + 9 * math.cos(r), y - 35 + 4 * math.sin(r)), p], 0.9, ink_w=1.0, glint=False)
    _tube(d, far, 2.4, col=BRASS_SHADE, tone=BRASS_CORE, lit_=BRASS, ink_w=2.4, glint=False)
    # the star: eight points level, seen at half its depth, cut in facets, its edge in gold under it
    turn = m.phase * 2 * math.pi / 8
    pts = []
    for k in range(16):
        a = turn + k * math.pi / 8
        rr = 30 if k % 4 == 0 else (19 if k % 2 == 0 else 7.5)
        pts.append((x + rr * math.cos(a), y - sz + rr * 0.5 * math.sin(a)))
    Poly([(px, py + 3) for (px, py) in pts]).draw(d, fill=SUN_DEEP)
    cx_, cy_ = x, y - sz - 3.5
    for i in range(16):
        p_, q_ = pts[i], pts[(i + 1) % 16]
        mx, my = (p_[0] + q_[0]) / 2 - x, ((p_[1] + q_[1]) / 2 - (y - sz)) * 2
        n = math.hypot(mx, my) or 1.0
        facing = (mx * -0.55 + my * -0.83) / n
        tone = SUN_LIT if facing > 0.2 else (SUN if facing > -0.4 else SUN_DEEP)
        if i % 2 == 1 and facing > -0.4:
            tone = mix(tone, SUN_DEEP, 0.35)
        Poly([(cx_, cy_), p_, q_]).draw(d, fill=tone)
    Poly(pts).draw(d, fill=None, outline=BRASS_DEEP, width=1.2)
    _sphere(d, x, y - sz - 4, 3.2, SUN_LIT, lw=0.9)
    _tube(d, near, 2.4, ink_w=2.4)


# -- The sky skiff ------------------------------------------------------------------------------------------

@curio("aerie_skiff", size=(104, 156), anchor=(60, 138), cells=rect(2, 1), lands=(), many=3, on="water",
       frames=4, fps=4, lights=[dict(x=6, y=-6, w=60, rgb=(1.0, 0.82, 0.5), a=0.2, mode="flicker")])
def aerie_skiff(d, g, m):
    """A sky skiff afloat on the sea of cloud: a little boat of planks hung under a balloon of patched sailcloth, moored
    by a line down into the cloud, bobbing, its little propeller at the stern turning over; a lantern on its bow and a
    soft shadow on the cloud under it. Redrawn in the sprite quality pass (2026-12-11): the envelope in gores lit whole,
    the hull's planks lit along their edges, the propeller its motion."""
    bx, by = m.at(-0.5, 0)
    bob = 2.5 * math.sin(2 * math.pi * m.phase)
    tilt = 0.05 * math.cos(2 * math.pi * m.phase)
    over(d, Ell(bx + 2, by + 2, 30 - bob, 9 - bob * 0.3), CLOUD_SHADOW + (110,))
    hy = by - 12 + bob

    def H(u, v):
        return (bx + u, hy + v + u * tilt)
    # the mooring line, down into the cloud
    d.line([H(-26, 0), (bx - 36, by + 6)], fill=(130, 110, 90), width=1.0)
    # the balloon over it: an envelope of sailcloth in gores, patched, a band round it, ropes down to the hull
    ex, ey = H(0, -82)
    for u in (-18, -6, 6, 18):
        d.line([H(u, -6), (ex + u * 1.3, ey + 22)], fill=(130, 110, 90), width=0.9)
    env = Poly(arc_pts(ex, ey, 30, 26, 180, 360, 18) + [(ex + 30, ey + 4), (ex + 22, ey + 20), (ex, ey + 26), (ex - 22, ey + 20), (ex - 30, ey + 4)])

    def envelope(L):
        env.draw(L, fill=SAIL)
        def gores(l):
            for k in (-20, -8, 4, 16):
                Poly(arc_pts(ex + k + 6, ey - 26, 3.0, 52, 90, 270, 8) + arc_pts(ex + k, ey - 26, 3.0, 52, 270, 90, 8)).draw(l, fill=(232, 210, 164))
            for k in (-14, -2, 10, 22):
                l.line(arc_pts(ex + k * 0.8, ey - 26, max(2.0, abs(k) * 0.9), 52, 70, 110, 8), fill=shade(SAIL, 0.5), width=0.8)
            Poly(arc_pts(ex, ey + 4, 30, 6, 0, 180, 14) + arc_pts(ex, ey + 1, 30, 6, 180, 0, 14)).draw(l, fill=SKY_BLUE)
        clipped(L, env, gores)
        cel(L, RRect(ex - 18, ey - 16, ex - 8, ey - 7, 1), lit(SAIL, 0.5), sh=None, lw=0.7, line_color=(160, 130, 100))
        cel(L, RRect(ex + 10, ey - 4, ex + 18, ey + 3, 1), (226, 120, 100), sh=None, lw=0.7, line_color=(130, 70, 60))
        for (sx_, sy_) in ((ex - 18, ey - 12), (ex - 8, ey - 12), (ex + 10, ey), (ex + 18, ey)):
            d_ = 1.4
            L.line([(sx_ - d_, sy_ - d_), (sx_ + d_, sy_ + d_)], fill=(140, 110, 90), width=0.6)
        M = L.sub()
        env.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (20.0, 6.0), (7.0, 6.0), shade_rgb=(214, 200, 220), core_rgb=(214, 204, 226), reflect_rgb=(70, 70, 80), lit_rgb=(60, 56, 40))
    done(d, envelope, rim=0, deep=0, lw=1.5, line=(140, 110, 80))
    # the propeller at the stern, behind the hull: two blades turning over the frames
    px, py = H(-33, -5)
    a = m.phase * math.pi
    for sd in (0.0, math.pi):
        ln = 8.0 * math.cos(a + sd)
        w_ = 1.2 + 2.0 * abs(math.sin(a + sd))
        cel(d, Poly([(px - w_, py), (px - w_ * 0.6, py + ln), (px + w_ * 0.6, py + ln), (px + w_, py)]), (200, 206, 220), sh=None, lw=0.8,
            line_color=(80, 84, 100))
    _sphere(d, px, py, 1.8, BRASS, lw=0.8)
    # the hull: a little boat seen side on, its planks, its gunwale and a stripe
    hull = Poly([H(-30, -10), H(28, -10), H(34, -16), H(30, -6), H(20, 2), H(-22, 2), H(-32, -4)])

    def wood(L):
        hull.draw(L, fill=HULL)
        for v in (-5.5, -1.5):
            L.line([H(-31, v), H(31, v)], fill=shade(HULL, 0.9), width=0.9)
            L.line([H(-31, v + 0.9), H(31, v + 0.9)], fill=lit(HULL, 0.4), width=0.6)
        L.line([H(-31, -7), H(31, -7)], fill=RED, width=1.8)
        M = L.sub()
        hull.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (0.0, 6.0), (0.0, 1.6), shade_rgb=(200, 180, 200), core_rgb=(206, 190, 210), reflect_rgb=(70, 70, 80), lit_rgb=(70, 50, 30))
    done(d, wood, rim=0, deep=0, lw=1.4, line=ink(HULL))
    cel(d, Poly([H(-30, -10), H(28, -10), H(26, -13), H(-28, -13)]), lit(HULL, 0.3), sh=(0.0, 1.4), tone=shade(HULL, 0.9), lw=1.0)
    # the lantern on a crook at the bow
    lx, ly = H(32, -16)
    stroke(d, [(lx, ly), (lx + 2, ly - 12), (lx + 7, ly - 12)], 1.4, BRASS_DEEP)
    _lamp(d, lx + 7, ly - 11, 0.9)
    # wisps of cloud along the hull's foot, on the near side
    for (u, r) in ((-18, 7), (-4, 6), (12, 8)):
        cel(d, Ell(bx + u, by + 1 + (2 if u > 0 else 0), r, r * 0.45), (248, 250, 255), sh=(0.0, -1.0), tone=(214, 222, 238), lw=0.8,
            line_color=(190, 200, 222))
