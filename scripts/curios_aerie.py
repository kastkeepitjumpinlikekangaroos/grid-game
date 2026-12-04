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

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from landmarks_aerie import (BRASS, BRASS_DEEP, BRASS_LIT, BRASS_SHADE, MARBLE, MARBLE_LIT, MARBLE_SHADE, SUN,  # noqa: F401
                             SUN_DEEP, SUN_LIT, _band, _h, _sphere)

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
    of a turn over the frames); off an arm halfway up a red and white windsock blowing out."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 16, 6, 70)
    box(d, m, -0.3, -0.3, 0.3, 0.3, 0, 9, STONE, lw=1.2)
    top = y - 132
    stroke(d, [(x, y - 8), (x, top)], 4.2, ink(POLE))
    stroke(d, [(x, y - 8), (x, top)], 2.6, POLE)
    d.line([(x - 0.7, y - 10), (x - 0.7, top)], fill=WHITE, width=0.7)
    # the windsock: an arm out to the right, its ring and the striped cone blowing off it
    wy = y - 86
    stroke(d, [(x, wy), (x + 12, wy)], 1.6, BRASS_DEEP)
    sock = [(x + 12, wy - 5), (x + 38, wy - 1), (x + 38, wy + 4), (x + 12, wy + 6)]
    cel(d, Poly(sock), WHITE, sh=(0.0, -1.5), tone=(214, 214, 224), lw=1.1, line_color=(150, 60, 56))
    for (a, b) in ((0.0, 0.22), (0.45, 0.67)):
        def lerp(p, q, t):
            return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        band = Poly([lerp(sock[0], sock[1], a), lerp(sock[0], sock[1], b), lerp(sock[3], sock[2], b), lerp(sock[3], sock[2], a)])
        band.draw(d, fill=RED)
    Poly(sock).draw(d, fill=None, outline=(150, 60, 56), width=1.1)
    cel(d, Ell(x + 12, wy + 0.5, 2.2, 5.6), BRASS, sh=None, lw=0.9, line_color=BRASS_DEEP)
    # the cups: three arms in a level round the hub, the far ones behind the pole
    hy = top + 12
    turn = m.phase * 2 * math.pi / 3

    def cup(k):
        a = turn + k * 2 * math.pi / 3
        px, py = x + 16 * math.cos(a), hy + 8 * math.sin(a)
        stroke(d, [(x, hy), (px, py)], 1.4, BRASS_DEEP)
        # the cup's open face is turned along its way round: seen open, a dark mouth; seen from behind, a round back
        face = math.cos(a + math.pi / 2)
        cel(d, Ell(px, py, 4.8, 4.4), BRASS, sh=(1.6, 1.2), lw=1.0, line_color=BRASS_DEEP)
        if face > -0.2:
            Ell(px + 1.6 * face, py, 3.2 * max(0.3, face), 3.2).draw(d, fill=BRASS_DEEP)
    order = sorted(range(3), key=lambda k: math.sin(turn + k * 2 * math.pi / 3))
    for k in order:
        if math.sin(turn + k * 2 * math.pi / 3) < 0:
            cup(k)
    cel(d, Ell(x, hy, 3.4, 2.6), BRASS, sh=None, lw=0.9, line_color=BRASS_DEEP)
    for k in order:
        if math.sin(turn + k * 2 * math.pi / 3) >= 0:
            cup(k)
    # the vane on the very top: an arrow into the wind, its tail fin behind
    vy = top - 2
    stroke(d, [(x, top + 4), (x, vy)], 2.0, BRASS_DEEP)
    stroke(d, [(x - 20, vy), (x + 18, vy)], 1.6, BRASS_DEEP)
    cel(d, Poly([(x - 26, vy), (x - 18, vy - 4), (x - 18, vy + 4)]), BRASS, sh=None, lw=1.0, line_color=BRASS_DEEP)
    cel(d, Poly([(x + 10, vy), (x + 22, vy - 9), (x + 24, vy - 1), (x + 20, vy + 3)]), BRASS, sh=(0.0, -1.2), tone=BRASS_SHADE, lw=1.0,
        line_color=BRASS_DEEP)
    _sphere(d, x, vy, 2.6, GOLD, lw=0.9)


# -- The kite -----------------------------------------------------------------------------------------------

@curio("aerie_kite", size=(112, 232), anchor=(36, 218), cells=rect(1, 1), lands=("meadows",), many=5, sway=6.0)
def aerie_kite(d, g, m):
    """A kite of red and sky blue flying high on a long line from a stake in the grass, a reel of line beside it, its
    tail of bows streaming off it; leaning and swinging with the wind."""
    x, y = m.at(0, 0)
    pool(d, x + 2, y + 2, 12, 5, 60)
    # the stake, the reel at its foot
    stroke(d, [(x - 2, y + 2), (x - 1, y - 14)], 2.4, TWIG_DARK)
    cel(d, Ell(x + 6, y - 3, 5, 5), TWIG, sh=(1.2, 0.8), lw=1.0)
    cel(d, Ell(x + 6, y - 3, 2.4, 2.4), (236, 226, 200), sh=None, lw=0.6)
    # the line, sagging a little, up to the kite
    kx, ky = x + 42, y - 178
    line = [((1 - t) ** 2 * (x - 1) + 2 * (1 - t) * t * (x + 34) + t * t * kx,
             (1 - t) ** 2 * (y - 13) + 2 * (1 - t) * t * (y - 70) + t * t * (ky + 6)) for t in (i / 16.0 for i in range(17))]
    d.line(line, fill=(120, 110, 100), width=0.9)
    # the tail, streaming off its foot down to the left, bows along it
    tail = [(kx + 1 + 22 * t, ky + 28 + 46 * t + 6 * math.sin(t * 7)) for t in (i / 12.0 for i in range(13))]
    d.line(tail, fill=(120, 110, 100), width=0.9)
    for (i, col) in ((3, GOLD), (6, RED), (9, SKY_BLUE), (12, GOLD)):
        bx, by = tail[i]
        for s in (-1, 1):
            cel(d, Poly([(bx, by), (bx + s * 5, by - 3), (bx + s * 5, by + 3)]), col, sh=None, lw=0.8)
    # the kite: a diamond in four panes, its spars across it
    T, Rr, B, L = (kx, ky - 24), (kx + 17, ky - 2), (kx + 1, ky + 28), (kx - 17, ky - 4)
    C = (kx, ky)
    for (pts, col) in (((T, Rr, C), lit(SKY_BLUE, 0.3)), ((T, C, L), RED), ((L, C, B), SKY_BLUE), ((C, Rr, B), shade(RED, 0.5))):
        Poly(pts).draw(d, fill=col)
    Poly([T, Rr, B, L]).draw(d, fill=None, outline=(70, 50, 70), width=1.4)
    d.line([T, B], fill=(120, 90, 60), width=1.0)
    d.line([L, Rr], fill=(120, 90, 60), width=1.0)
    _sphere(d, kx, ky - 1, 1.6, GOLD, lw=0.6)


# -- The roc's nest -----------------------------------------------------------------------------------------

def _sticks(d, cx, cy, rx, ry, a0, a1, seed, z=0.0):
    """Sticks laid crosswise round an arc of the nest's rim, from angle a0 to a1 (degrees, y down)."""
    n = int(abs(a1 - a0) / 9)
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        px, py = cx + rx * math.cos(a), cy + ry * math.sin(a) - z
        tilt = math.radians(-30 + 60 * _h(seed, i))
        ln = 12 + 8 * _h(i, seed)
        p0 = (px - ln * math.cos(tilt) * 0.5, py - ln * math.sin(tilt) * 0.3)
        p1 = (px + ln * math.cos(tilt) * 0.5, py + ln * math.sin(tilt) * 0.3)
        stroke(d, [p0, p1], 3.0, TWIG_DARK)
        stroke(d, [p0, p1], 1.6, TWIG if i % 3 else lit(TWIG, 0.5))


def _egg(d, x, y, r, col, cracked=False):
    egg = Poly(arc_pts(x, y - r * 1.25, r, r * 1.3, 180, 360, 14) + arc_pts(x, y - r * 1.25, r, r * 1.25, 0, 180, 14))
    cel(d, egg, col, sh=(r * 0.35, 0.0), tone=shade(col, 0.6), hi=(r * 0.15, 0), lw=1.3)
    for k in range(4):
        Ell(x - r * 0.4 + r * 0.6 * _h(x, k), y - r * 1.6 + r * 1.2 * _h(k, y), 0.9, 0.7).draw(d, fill=shade(col, 0.9))
    if cracked:
        zz = [(x - r, y - r * 1.5), (x - r * 0.5, y - r * 1.75), (x - r * 0.15, y - r * 1.45), (x + r * 0.25, y - r * 1.8),
              (x + r * 0.6, y - r * 1.5), (x + r, y - r * 1.7)]
        d.line(zz, fill=(70, 60, 60), width=1.4)
        Poly([zz[1], zz[2], zz[3], (x + r * 0.2, y - r * 1.62), (x - r * 0.1, y - r * 1.58)]).draw(d, fill=(60, 50, 54))


@curio("aerie_nest", size=(116, 84), anchor=(58, 72), cells=rect(2, 2), lands=("eyries",), many=4,
       emit=[dict(x=0, y=-28, sx=18, sy=6, kind="motes", rate=1.5, rgb=(1.0, 1.0, 1.0))])
def aerie_nest(d, g, m):
    """A roc's nest of whole branches laid crosswise, as big as a cart, lined with down; three great eggs in it, one
    of them cracked across, white feathers lying about."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 3, 40, 15, 60)
    rx, ry = 34, 15
    # the nest's bulk: a low ring of sticks, its hollow lined with down
    blob(d, [Ell(cx, cy - 8, rx + 4, ry + 6)], TWIG, sh=(6.0, 0.0), tone=TWIG_DARK, lw=1.4)
    _sticks(d, cx, cy - 10, rx, ry, 180, 360, 1.0, 4)
    cel(d, Ell(cx, cy - 15, rx - 7, ry - 6), DOWN, sh=(0.0, -3.0), tone=(206, 200, 196), lw=1.0, line_color=(150, 130, 110))
    _egg(d, cx - 10, cy - 12, 8.5, EGG)
    _egg(d, cx + 12, cy - 14, 8.0, EGG_BLUE, cracked=True)
    _egg(d, cx + 1, cy - 7, 9.0, EGG)
    _sticks(d, cx, cy - 6, rx + 1, ry + 1, 0, 180, 2.0, 2)
    # feathers about it
    for (u, v, a) in ((-36, -2, 20), (30, 2, -30), (-6, -32, 70)):
        r = math.radians(a)
        p0, p1 = (cx + u, cy + v), (cx + u + 12 * math.cos(r), cy + v - 12 * math.sin(r))
        cel(d, Limb([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), p1], [0.6, 2.6, 0.6]), WHITE, sh=None, lw=0.8,
            line_color=(140, 140, 160))


# -- The lightning coil -------------------------------------------------------------------------------------

@curio("aerie_coil", size=(80, 148), anchor=(40, 134), cells=rect(1, 1), lands=("stormfields",), many=5,
       frames=4, fps=8,
       lights=[dict(x=0, y=-2, w=70, rgb=(0.7, 0.88, 1.0), a=0.35, mode="spark")],
       emit=[dict(x=0, y=-100, sx=6, sy=4, kind="sparks", rate=2.0, rgb=(0.78, 0.92, 1.0))])
def aerie_coil(d, g, m):
    """A coil of copper wound round a column on a stone base, a copper ball on its top crackling with arcs of pale
    lightning that jump about it from frame to frame."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 18, 7, 70)
    box(d, m, -0.34, -0.34, 0.34, 0.34, 0, 14, STONE, lw=1.3)
    # the column, and the coil round it in turns
    z0, z1 = 14, 84
    cel(d, RRect(x - 5, y - z1, x + 5, y - z0, 2), (90, 80, 90), sh=(2.0, 0.0), lw=1.1)
    turns = 11
    for k in range(turns):
        zz = z0 + 4 + (z1 - z0 - 8) * k / (turns - 1)
        r = 10.5 - 2.5 * k / turns
        d.line(arc_pts(x, y - zz, r, r * 0.42, 0, 180, 12), fill=ink(COPPER), width=3.6)
        d.line(arc_pts(x, y - zz, r, r * 0.42, 0, 180, 12), fill=COPPER, width=2.2)
        d.line(arc_pts(x, y - zz - 0.6, r, r * 0.42, 110, 170, 5), fill=COPPER_LIT, width=1.0)
    # the ball on its top, and its ring
    by = y - z1 - 10
    cel(d, Ell(x, y - z1 - 2, 10, 3.6), COPPER, sh=None, lw=1.0)
    _sphere(d, x, by, 9.0, COPPER, lit_=COPPER_LIT, lw=1.2)
    # the arcs: three jagged forks off the ball, somewhere else each frame
    f = m.frame
    for k in range(3):
        a = math.radians(-160 + 140 * _h(f + 1, k) + k * 40)
        ln = 16 + 10 * _h(k, f + 3)
        pts = [(x + 9 * math.cos(a), by + 9 * math.sin(a))]
        for j in range(1, 5):
            t = j / 4.0
            jit = (8 * _h(f * 7 + k, j) - 4)
            pts.append((x + (9 + ln * t) * math.cos(a) - jit * math.sin(a), by + (9 + ln * t) * math.sin(a) + jit * math.cos(a)))
        d.line(pts, fill=(120, 170, 230), width=3.2)
        d.line(pts, fill=ARC, width=1.8)
        d.line(pts, fill=ARC_CORE, width=0.7)
    Ell(x - 2, by - 3, 3.0, 2.4).draw(d, fill=ARC_CORE)


# -- The star compass ---------------------------------------------------------------------------------------

@curio("aerie_compass", size=(96, 124), anchor=(48, 110), cells=rect(1, 1), lands=("court",), many=5, frames=4, fps=4)
def aerie_compass(d, g, m):
    """A marble plinth, and over it a gold star of eight points lying level, floating and turning slowly (an eighth of
    a turn over the frames), a ring of brass round it on three thin stays."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 20, 8, 70)
    box(d, m, -0.36, -0.36, 0.36, 0.36, 0, 6, MARBLE, top=MARBLE_LIT, right=MARBLE_SHADE, lw=1.2)
    box(d, m, -0.24, -0.24, 0.24, 0.24, 6, 30, MARBLE, top=MARBLE_LIT, right=MARBLE_SHADE, lw=1.3)
    box(d, m, -0.3, -0.3, 0.3, 0.3, 30, 35, MARBLE, top=MARBLE_LIT, right=MARBLE_SHADE, lw=1.2)
    bob = 2.0 * math.sin(2 * math.pi * m.phase)
    sz = 66 + bob
    R = 34
    # the ring of brass, level round the star: its far half, the star, its near half; and its three stays from the plinth
    far = arc_pts(x, y - 64, R, R * 0.5, 180, 360, 24)
    near = arc_pts(x, y - 64, R, R * 0.5, 0, 180, 24)
    for a in (210, 330, 90):
        r = math.radians(a)
        p = (x + R * math.cos(r), y - 64 + R * 0.5 * math.sin(r))
        stroke(d, [(x + 9 * math.cos(r), y - 35 + 4 * math.sin(r)), p], 1.6, BRASS_DEEP)
    _band(d, far, 2.4, BRASS_SHADE)
    # the star: eight points level, seen at half its depth, its edge in gold under it
    turn = m.phase * 2 * math.pi / 8
    pts = []
    for k in range(16):
        a = turn + k * math.pi / 8
        rr = 30 if k % 4 == 0 else (19 if k % 2 == 0 else 7.5)
        pts.append((x + rr * math.cos(a), y - sz + rr * 0.5 * math.sin(a)))
    Poly([(px, py + 3) for (px, py) in pts]).draw(d, fill=SUN_DEEP)
    star = Poly(pts)
    cel(d, star, SUN, sh=None, lw=1.2, line_color=BRASS_DEEP)
    for k in range(0, 16, 2):
        d.line([(x, y - sz), pts[k]], fill=SUN_DEEP if (k // 2) % 2 else SUN_LIT, width=1.0)
    _sphere(d, x, y - sz - 2, 3.2, SUN_LIT, lw=0.9)
    _band(d, near, 2.4, BRASS)


# -- The sky skiff ------------------------------------------------------------------------------------------

@curio("aerie_skiff", size=(104, 156), anchor=(60, 138), cells=rect(2, 1), lands=(), many=3, on="water",
       frames=4, fps=4, lights=[dict(x=6, y=-6, w=60, rgb=(1.0, 0.82, 0.5), a=0.2, mode="flicker")])
def aerie_skiff(d, g, m):
    """A sky skiff afloat on the sea of cloud: a little boat of planks hung under a balloon of patched sailcloth,
    moored by a line down into the cloud, bobbing; a lantern on its bow and a soft shadow on the cloud under it."""
    bx, by = m.at(-0.5, 0)
    bob = 2.5 * math.sin(2 * math.pi * m.phase)
    tilt = 0.05 * math.cos(2 * math.pi * m.phase)
    over(d, Ell(bx + 2, by + 2, 30 - bob, 9 - bob * 0.3), CLOUD_SHADOW + (110,))
    hy = by - 12 + bob

    def H(u, v):
        return (bx + u, hy + v + u * tilt)
    # the mooring line, down into the cloud
    d.line([H(-26, 0), (bx - 36, by + 6)], fill=(130, 110, 90), width=0.9)
    # the balloon over it: an envelope of sailcloth, patched, a band round it, ropes down to the hull
    ex, ey = H(0, -82)
    for u in (-18, -6, 6, 18):
        d.line([H(u, -6), (ex + u * 1.3, ey + 22)], fill=(130, 110, 90), width=0.8)
    env = Poly(arc_pts(ex, ey, 30, 26, 180, 360, 18) + [(ex + 30, ey + 4), (ex + 22, ey + 20), (ex, ey + 26), (ex - 22, ey + 20), (ex - 30, ey + 4)])
    cel(d, env, SAIL, sh=(7.0, 0.0), tone=shade(SAIL, 0.7), hi=(2.0, 0), lw=1.4, line_color=(140, 110, 80))
    clipped(d, env, lambda L: [L.line(arc_pts(ex, ey - 26, k, 52, 70, 110, 8), fill=shade(SAIL, 0.5), width=0.7) for k in (10, 22)])
    clipped(d, env, lambda L: L.line(arc_pts(ex, ey + 4, 30, 6, 0, 180, 14), fill=SKY_BLUE, width=3.0))
    cel(d, RRect(ex - 18, ey - 16, ex - 8, ey - 7, 1), lit(SAIL, 0.5), sh=None, lw=0.7, line_color=(160, 130, 100))
    # the hull: a little boat seen side on, its gunwale and a stripe
    hull = Poly([H(-30, -10), H(28, -10), H(34, -16), H(30, -6), H(20, 2), H(-22, 2), H(-32, -4)])
    cel(d, hull, HULL, sh=(0.0, -3.0), tone=shade(HULL, 0.8), lw=1.4)
    d.line([H(-31, -7), H(31, -7)], fill=RED, width=1.6)
    cel(d, Poly([H(-30, -10), H(28, -10), H(26, -13), H(-28, -13)]), shade(HULL, 0.9), sh=None, lw=1.0)
    # the lantern on a crook at the bow
    lx, ly = H(32, -16)
    stroke(d, [(lx, ly), (lx + 2, ly - 12), (lx + 7, ly - 12)], 1.4, BRASS_DEEP)
    _lamp(d, lx + 7, ly - 11, 0.9)
    # wisps of cloud along the hull's foot, on the near side
    for (u, r) in ((-18, 7), (-4, 6), (12, 8)):
        cel(d, Ell(bx + u, by + 1 + (2 if u > 0 else 0), r, r * 0.45), (248, 250, 255), sh=(0.0, -1.0), tone=(214, 222, 238), lw=0.8,
            line_color=(190, 200, 222))
