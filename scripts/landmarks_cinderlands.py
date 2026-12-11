"""The Cinderlands' landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Titan's Forge, an anvil the size
of a house on an island in the caldera's lava, its hammer laid on it, chained down, its runes and the metal on it
glowing; and the Phoenix Roost, a spire of black basalt with a nest of scorched branches on top and a phoenix of
fire in it. The Cinderlands is dark under the volcano's grade: what is lit is what is seen, so both are made of
light as much as of iron and rock. The anvil is the kit's boxes (iron, basalt) and a horn of flat faces; the
phoenix is only on the spire's glow, and hides nobody."""

import math

from generate_landmarks import band, done  # noqa: E402
from generate_landmarks import (Ell, Limb, Poly, arc_pts, bez, blob, box, cel, clip_to, clipped, glow_dot, glow_shape,  # noqa: F401
                                hull, ink, landmark, lathe, lit, mask_of, mix, over, pool, rect, shade, solid, stroke, tones,
                                HW, HH)

IRON = (70, 72, 90)
IRON_LIT = (118, 122, 144)
IRON_DARK = (42, 42, 58)
IRON_FACE = (156, 160, 178)    # the anvil's face, worn bright
BASALT = (74, 66, 84)
BASALT_LIT = (112, 102, 120)
BASALT_DARK = (44, 38, 54)
WOOD = (96, 66, 50)
RUNE = (255, 150, 50)          # the runes' fire
RUNE_HOT = (255, 226, 150)
MOLTEN = (255, 120, 30)
MOLTEN_HOT = (255, 220, 120)
FIRE_RED = (230, 60, 30)
FIRE_ORANGE = (255, 140, 40)
FIRE_YELLOW = (255, 214, 90)
FIRE_WHITE = (255, 250, 210)
BRANCH = (58, 42, 38)
BRANCH_LIT = (96, 70, 56)

BASALT_TONES = tones(BASALT_LIT, BASALT, BASALT_DARK, hi=0.5, lo=0.1)
IRON_TONES = tones(IRON_LIT, IRON, IRON_DARK, hi=0.5, lo=0.1)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _rune(d, g, pts, w=1.6):
    """A rune cut in iron or stone: its strokes dark in the picture, fire on the glow."""
    for s in pts:
        d.line(s, fill=(60, 20, 16), width=w + 0.6)
    if g is not None:
        for s in pts:
            g.line(s, fill=RUNE + (240,), width=w + 1.4)
            g.line(s, fill=RUNE_HOT + (255,), width=w * 0.6)


def _glyph(x, y, s, kind):
    """The strokes of one of four runes, `s` units high, its middle at (x, y)."""
    h, w = s * 0.5, s * 0.32
    if kind == 0:
        return [[(x - w, y + h), (x, y - h), (x + w, y + h)], [(x - w * 0.5, y + h * 0.1), (x + w * 0.5, y + h * 0.1)]]
    if kind == 1:
        return [[(x, y - h), (x, y + h)], [(x - w, y - h * 0.4), (x + w, y + h * 0.4)], [(x + w, y - h * 0.4), (x - w, y + h * 0.4)]]
    if kind == 2:
        return [[(x - w, y - h), (x + w, y - h * 0.2), (x - w, y + h * 0.5), (x + w, y + h)]]
    return [[(x - w, y + h), (x - w, y - h), (x + w, y), (x - w, y)]]


def _chain(d, a, b, links, sag=10.0):
    """A chain of great iron links from a to b, sagging: links turned flat and edge on by turns."""
    pts = bez(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag), b, links)
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ang = math.atan2(y1 - y0, x1 - x0)
        ln = math.hypot(x1 - x0, y1 - y0) * 0.62
        wd = 4.6 if i % 2 == 0 else 1.8
        ring = Poly([(mx + ln * math.cos(ang) * math.cos(t) - wd * math.sin(ang) * math.sin(t),
                      my + ln * math.sin(ang) * math.cos(t) + wd * math.cos(ang) * math.sin(t)) for t in
                     [k * math.pi / 8 for k in range(16)]])
        ring.draw(d, fill=None, outline=IRON_DARK, width=3.4)
        ring.draw(d, fill=None, outline=IRON_LIT if i % 2 == 0 else IRON, width=1.6)


# -- The Titan's Forge ------------------------------------------------------------------------------------

def _rot(cx, cy):
    """The anvil's frame: `a` cells along it (straight across the screen, to the right), `b` across it (toward
    us, down the screen), `z` units up, from the cell point (cx, cy): to the kit's (x, y, z)."""
    k = 0.7071
    return lambda a, b, z: (cx + (a + b) * k, cy + (b - a) * k, z)


def _block(R, a0, a1, b0, b1, z0, z1, top=None):
    """A box in the anvil's frame (narrowing to `top` = (a0, a1, b0, b1) at z1 if given): its corners."""
    ta0, ta1, tb0, tb1 = top or (a0, a1, b0, b1)
    return [R(a0, b0, z0), R(a1, b0, z0), R(a1, b1, z0), R(a0, b1, z0),
            R(ta0, tb0, z1), R(ta1, tb0, z1), R(ta1, tb1, z1), R(ta0, tb1, z1)]


def _put(d, m, pts, tone, lw=1.5):
    return solid(d, m, pts, hull(pts), tone, lw=lw)


HOT_RED = (176, 52, 40)
HOT_ORANGE = (236, 110, 50)
BOUNCE = (255, 120, 50)       # the lava's light, thrown up on what faces it


def _lit_from_below(d, faces, bevel=None, k=1.0):
    """A solid finished by its tones' regions as the Cinderlands light it (the sprite quality pass, 2026-12-11): a
    bevel of the sky's dim light along the upper left of what is lit, and the lava's glow thrown up along the foot of
    what faces us and, stronger, of what is turned away."""
    lit_ = [p for (p, kk, _) in faces if kk >= 0.5 and len(p.pts) > 2]
    mid = [p for (p, kk, _) in faces if 0.1 <= kk < 0.5 and len(p.pts) > 2]
    dark = [p for (p, kk, _) in faces if kk < 0.1 and len(p.pts) > 2]
    if lit_ and bevel:
        band(d, mask_of(d, lit_), (-0.6, -0.8), 2.2, bevel + (255,))
    if mid:
        band(d, mask_of(d, mid), (0.0, 1.0), 9.0 * k, BOUNCE + (60,))
        band(d, mask_of(d, mid), (0.0, 1.0), 3.0 * k, BOUNCE + (110,))
    if dark:
        band(d, mask_of(d, dark), (0.0, 1.0), 7.0 * k, BOUNCE + (90,))
        band(d, mask_of(d, dark), (0.0, 1.0), 2.4 * k, BOUNCE + (170,))


def _put_lit(d, m, pts, tone, line, bevel=None, k=1.0, lw=1.6):
    """`_put`, finished: the solid on a layer of its own, lit from below, one bold line round it."""
    out = []

    def lay(L):
        out.extend(solid(L, m, pts, hull(pts), tone, lw=lw * 0.6, line=line))
        _lit_from_below(L, out, bevel, k)
    done(d, lay, rim=0, deep=0, lw=lw, line=line)
    return out


AC = (-1.5, -1.5)   # the anvil's middle, from its anchor: its plinth's front on the anchor's row
ANVIL_CELLS = [(x, y) for y in range(-6, 4) for x in range(-6, 4) if abs(x - y) <= 5 and -5 <= x + y <= 0]   # a band across the screen


@landmark("titan_anvil", size=(340, 300), anchor=(170, 262), cells=ANVIL_CELLS,
          glow=dict(period=2200, lo=0.5, hi=1.0),
          lights=[dict(x=10, y=-120, w=280, rgb=(1.0, 0.55, 0.2), a=0.7, mode="pulse"),
                  dict(x=20, y=-30, w=180, rgb=(1.0, 0.45, 0.15), a=0.5, mode="flicker"),
                  dict(x=40, y=-160, w=90, rgb=(1.0, 0.7, 0.3), a=0.5, mode="spark")],
          emit=[dict(x=40, y=-160, sx=20, sy=6, kind="embers", rate=4, rgb=(1.0, 0.6, 0.2)),
                dict(x=40, y=-158, sx=10, sy=4, kind="sparks", rate=2, rgb=(1.0, 0.8, 0.4))])
def titan_anvil(d, g, m):
    """The Titan's anvil, the size of a house, broadside to us on a plinth of basalt in two steps: black iron,
    its face worn bright, its horn reaching out to the right, its heel squared to the left, its waist narrow on
    a flared foot; runes of fire along its side and round its plinth; chained down to rings at the plinth's
    corners; the Titan's hammer laid along its face, head on the heel; metal still molten on the face by the
    horn, running down its side to a groove in the plinth and dripping off it."""
    R = _rot(*AC)
    px, py = m.at(*AC)
    pool(d, px + 10, py + 10, 170, 44, 80)
    iron_face = tones(IRON_FACE, IRON, IRON_DARK, hi=0.5, lo=0.1)
    BASALT_INK = (24, 18, 30)
    IRON_INK = (18, 18, 30)
    # the plinth: two steps of basalt, lit from below by the lava round its island; runes along the lower one's front
    _put_lit(d, m, _block(R, -3.7, 3.7, -1.9, 1.9, 0, 16), BASALT_TONES, BASALT_INK, bevel=lit(BASALT_LIT, 0.4))
    step = _put_lit(d, m, _block(R, -3.0, 3.0, -1.5, 1.5, 16, 30), BASALT_TONES, BASALT_INK, bevel=lit(BASALT_LIT, 0.4))
    for i in range(7):
        gx, gy = m.at(*R(-3.0 + i, 1.9, 8))
        _rune(d, g, _glyph(gx, gy, 10, i % 4), 1.3)
    groove = [m.at(*R(1.4, 0.7, 30)), m.at(*R(1.6, 1.1, 30)), m.at(*R(1.7, 1.5, 30))]
    d.line(groove, fill=(40, 20, 18), width=4.0)
    # the far chains, behind it
    for (a, b) in ((R(2.9, -1.4, 30), R(1.0, -0.6, 72)), (R(-2.9, -1.4, 30), R(-1.0, -0.6, 76))):
        _chain(d, m.at(*a), m.at(*b), 8, 6)
    # the anvil: its foot, its waist, its body, its heel, its horn; black iron, its face worn bright, the lava's light
    # under every ledge
    _put_lit(d, m, _block(R, -2.5, 2.5, -1.25, 1.25, 30, 50, top=(-1.6, 1.6, -0.85, 0.85)), IRON_TONES, IRON_INK, bevel=IRON_LIT)
    # its waist: drawn in a smooth curve, pinched in and flaring out to the body (broadside its ends are edge on, so
    # only its near side shows)
    zs = [50, 54, 60, 66, 72, 78, 84, 90, 95, 98]

    def half(z):
        t = (z - 50) / 48.0
        return 1.25 - 0.55 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.8 + 0.42 * t * t

    def waist(L):
        bw = lambda z: 0.72 + (z - 50) / 48.0 * 0.14
        near = Poly([m.at(*R(-half(z), bw(z), z)) for z in zs] + [m.at(*R(half(z) - (z - 50) / 480.0, bw(z), z)) for z in reversed(zs)])
        near.draw(L, fill=IRON)
        # its shade down the right of the pinch, its light down the left, the lava's glow up its foot
        Poly([m.at(*R(half(z) * 0.45, bw(z), z)) for z in zs] + [m.at(*R(half(z) - (z - 50) / 480.0, bw(z), z)) for z in reversed(zs)]).draw(
            L, fill=IRON_DARK)
        Poly([m.at(*R(-half(z), bw(z), z)) for z in zs] + [m.at(*R(-half(z) * 0.78, bw(z), z)) for z in reversed(zs)]).draw(L, fill=IRON_LIT)
        band(L, mask_of(L, [near]), (0.0, 1.0), 10.0, BOUNCE + (70,))
        band(L, mask_of(L, [near]), (0.0, 1.0), 3.0, BOUNCE + (130,))
    done(d, waist, rim=0, deep=0, lw=1.6, line=IRON_INK)
    body = _put_lit(d, m, _block(R, -2.5, 1.9, -1.0, 1.0, 98, 146), iron_face, IRON_INK, bevel=(214, 218, 232))
    _put_lit(d, m, _block(R, -3.3, -2.5, -0.9, 0.9, 114, 146), iron_face, IRON_INK, bevel=(214, 218, 232))
    horn = [R(1.9, -1.0, 146), R(1.9, 1.0, 146), R(1.9, -0.9, 106), R(1.9, 0.9, 106),
            R(3.1, -0.62, 143), R(3.1, 0.62, 143), R(3.1, -0.45, 124), R(3.1, 0.45, 124), R(4.6, 0.0, 138)]
    horn_faces = _put_lit(d, m, horn, iron_face, IRON_INK, bevel=(214, 218, 232))
    # the horn's point red-hot where the Titan left it in the fire: iron going to cherry and orange toward its tip
    tx, ty = m.at(*R(4.6, 0.0, 138))

    def hot(L):
        for (r, col) in ((60, (92, 60, 80)), (50, (120, 58, 62)), (42, (150, 56, 50)), (34, HOT_RED), (27, (204, 74, 44)),
                         (20, (228, 100, 48)), (13, HOT_ORANGE), (7, (255, 196, 120))):
            Ell(tx, ty, r, r * 0.62).draw(L, fill=col)
    clip_to(d, mask_of(d, [p for (p, _, _) in horn_faces]), hot)
    hx, hy = m.at(*R(-2.9, 0.0, 146))
    Poly([(hx - 5, hy), (hx, hy - 2.5), (hx + 5, hy), (hx, hy + 2.5)]).draw(d, fill=IRON_DARK)
    # the face worn bright: a gleam along it, scars of old blows
    fa, fb = m.at(*R(-2.3, 0.85, 146)), m.at(*R(1.6, 0.85, 146))
    d.line([fa, fb], fill=(232, 236, 246), width=1.4)
    for (a_, b_) in ((-1.6, 0.2), (-0.6, -0.3), (0.2, 0.4)):
        sx, sy = m.at(*R(a_, b_, 146))
        d.line([(sx - 5, sy + 1), (sx + 4, sy - 1)], fill=IRON, width=0.9)
    # runes along its side
    runes = []
    for i in range(5):
        gx, gy = m.at(*R(-2.0 + i * 0.85, 1.0, 122))
        runes += _glyph(gx, gy, 18, (i + 1) % 4)
    _rune(d, g, runes, 1.8)
    for st in runes:
        d.line(st, fill=(210, 90, 40), width=1.0)
    # the near chains, from rings at the plinth's corners up to its waist
    for (a, b) in ((R(3.3, 1.7, 16), R(1.1, 0.75, 76)), (R(-3.3, 1.7, 16), R(-1.1, 0.75, 70))):
        rx, ry = m.at(*a)
        Ell(rx, ry - 2, 7, 4).draw(d, fill=None, outline=IRON_DARK, width=3.0)
        _chain(d, m.at(*a), m.at(*b), 9, 10)
    # a blade the size of a door, half forged, laid on the upper step to cool: its edge still glowing at its point
    ba, bb = m.at(*R(-2.6, 1.3, 30)), m.at(*R(0.4, 1.3, 31))

    def blade(L):
        dx, dy = bb[0] - ba[0], bb[1] - ba[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln * 4.4, dx / ln * 4.4
        pts = [(ba[0] + nx, ba[1] + ny - 2), (bb[0] - dx * 0.12 + nx * 0.8, bb[1] - dy * 0.12 + ny * 0.8 - 2), (bb[0] + 4, bb[1] - 2),
               (bb[0] - dx * 0.12 - nx * 0.8, bb[1] - dy * 0.12 - ny * 0.8 - 2), (ba[0] - nx, ba[1] - ny - 2)]
        cel(L, Poly(pts), IRON, sh=(0, 1.2), tone=IRON_DARK, hi=(0, -0.8), hi_tone=IRON_LIT, line=False)
        clipped(L, Poly(pts), lambda Q: [Ell(bb[0] + 2, bb[1] - 2, r, r * 0.6).draw(Q, fill=c) for (r, c) in
                                          ((30, HOT_RED), (18, HOT_ORANGE), (8, (255, 200, 120)))])
        stroke(L, [(ba[0] - 9, ba[1] - 2), (ba[0], ba[1] - 2)], 3.0, (60, 46, 40))
    done(d, blade, rim=0, deep=0, lw=1.2, line=IRON_INK)
    # the metal molten on its face by the horn, running down its side to the groove and off the plinth
    mx_, my_ = m.at(*R(1.0, 0.1, 146))
    melt = Ell(mx_, my_, 20, 7)
    melt.draw(d, fill=MOLTEN)
    Ell(mx_ - 3, my_ - 1, 10, 3.2).draw(d, fill=MOLTEN_HOT)
    run = [m.at(*R(1.5, 1.0, 144)), m.at(*R(1.4, 1.0, 120)), m.at(*R(1.55, 1.0, 100)), m.at(*R(1.3, 0.86, 96)),
           m.at(*R(1.3, 1.2, 50)), m.at(*R(1.4, 1.25, 48)), m.at(*R(1.4, 0.7, 30))] + groove[1:]
    d.line(run, fill=(130, 40, 20), width=5.0)
    d.line(run, fill=MOLTEN, width=3.0)
    d.line(run, fill=MOLTEN_HOT, width=1.0)
    # the hammer laid along its face: its head on the heel, its haft along the face and out over the horn
    _put_lit(d, m, _block(R, -3.2, -1.5, -0.75, 0.75, 146, 176), IRON_TONES, IRON_INK, bevel=IRON_LIT)
    for a in (-2.9, -1.8):
        d.line([m.at(*R(a, 0.75, 146)), m.at(*R(a, 0.75, 176))], fill=IRON_DARK, width=1.4)
    a_, b_ = m.at(*R(-1.5, 0.0, 160)), m.at(*R(4.2, 0.1, 152))
    stroke(d, [a_, b_], 11.0, ink(WOOD))
    stroke(d, [a_, b_], 8.4, WOOD)
    d.line([(a_[0], a_[1] - 2.4), (b_[0], b_[1] - 2.4)], fill=lit(WOOD, 0.6), width=1.6)
    d.line([(a_[0], a_[1] + 2.6), (b_[0], b_[1] + 2.6)], fill=(160, 70, 40), width=1.2)
    for f in (0.12, 0.5, 0.92):
        x_, y_ = a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f
        d.line([(x_ - 1, y_ - 5), (x_ + 1, y_ + 5)], fill=IRON_LIT, width=2.6)
    if g is not None:
        over(g, melt, MOLTEN + (230,))
        over(g, Ell(mx_ - 3, my_ - 1, 10, 3.2), MOLTEN_HOT + (255,))
        g.line(run, fill=MOLTEN + (240,), width=5.0)
        g.line(run, fill=MOLTEN_HOT + (255,), width=1.8)
        glow_dot(g, mx_, my_, 38, MOLTEN, MOLTEN_HOT)
        ex, ey = groove[-1]
        glow_dot(g, ex, ey + 6, 16, MOLTEN, MOLTEN_HOT)
        g.line([(ex, ey), (ex + 1, ey + 14)], fill=MOLTEN_HOT + (255,), width=2.4)
        glow_dot(g, tx - 4, ty + 1, 16, HOT_ORANGE)
        glow_dot(g, bb[0], bb[1] - 2, 9, HOT_ORANGE)


@landmark("titan_hearth", size=(140, 180), anchor=(70, 160), cells=rect(3, 3),
          glow=dict(period=1500, lo=0.6, hi=1.0),
          lights=[dict(x=12, y=-44, w=200, rgb=(1.0, 0.5, 0.15), a=0.7, mode="flicker"),
                  dict(x=0, y=-138, w=70, rgb=(1.0, 0.6, 0.25), a=0.4, mode="flicker")],
          emit=[dict(x=0, y=-142, sx=6, sy=4, kind="embers", rate=5, rgb=(1.0, 0.55, 0.2)),
                dict(x=12, y=-40, sx=10, sy=6, kind="sparks", rate=2, rgb=(1.0, 0.8, 0.4))])
def titan_hearth(d, g, m):
    """The Titan's hearth beside the anvil: a dome of basalt blocks, its mouth open toward us in an arch of dressed
    stones with the fire still in it, a chimney of iron standing out of its back, embers going up; its great bellows
    lying by its mouth (redrawn in the sprite quality pass, 2026-12-11: its blocks lit on their tops, the fire's light
    on the stones round its mouth, the lava's under its foot)."""
    pool(d, *[v + o for (v, o) in zip(m.at(-1, -1), (6, 4))], 46, 20, 76)
    prof = [(0, 42.5), (26, 42.5), (40, 38.0), (52, 30.0), (60, 18.0), (64, 4.0)]
    cx, cy = m.at(-1, -1)
    mx, my = m.at(-0.2, -0.2, 0)

    def dome_(L):
        dome = lathe(L, m, -1, -1, prof, BASALT, dark=BASALT_DARK, top=BASALT_LIT, lw=0.1, rings=(), term=0.4)
        # its blocks in courses: each lit along its top, a joint between each two
        def blocks(Q):
            for (z, n) in ((0, 7), (14, 6), (30, 5), (46, 4)):
                r = 42 - z * 0.42
                Q.line(arc_pts(cx, cy - z, r, r * 0.5, 2, 178, 16), fill=BASALT_DARK, width=1.2)
                Q.line(arc_pts(cx, cy - z - 1.2, r - 0.6, r * 0.5 - 0.3, 150, 178, 6), fill=lit(BASALT_LIT, 0.4), width=0.8)
                for i in range(n):
                    a = math.radians(10 + i * 160.0 / max(1, n - 1) + (8 if z % 28 else 0))
                    x_, y_ = cx + r * math.cos(a), cy - z + r * 0.5 * math.sin(a)
                    Q.line([(x_, y_ - 1), (x_, y_ - 13)], fill=BASALT_DARK, width=1.0)
        clip_to(L, dome, blocks)
        band(L, dome, (0.0, 1.0), 8.0, BOUNCE + (60,))
        band(L, dome, (0.0, 1.0), 2.6, BOUNCE + (140,))
        band(L, dome, (-0.6, -0.8), 2.0, lit(BASALT_LIT, 0.5) + (255,))
    done(d, dome_, rim=0, deep=0, lw=1.6, line=(24, 18, 30))
    # the chimney, an iron stack out of its back, banded, its rim hot
    done(d, lambda L: (lathe(L, m, -1.5, -1.5, [(48, 9.0), (98, 8.0), (98, 10.5), (104, 10.5)], IRON, dark=IRON_DARK, top=IRON_LIT, lw=0.1,
                             rings=(62, 80), shine=IRON_LIT)),
         rim=0, deep=0, lw=1.4, line=(18, 18, 30))
    tx, ty = m.at(-1.5, -1.5, 104)
    Ell(tx, ty, 8.0, 3.4).draw(d, fill=(40, 20, 20))
    d.line(arc_pts(tx, ty, 8.0, 3.4, 0, 180, 10), fill=HOT_ORANGE, width=1.0)
    # its mouth, toward us: an arch of dressed stones lit by the fire, the fire inside
    def arch(L):
        outer = Poly([(mx - 20, my - 1)] + arc_pts(mx, my - 24, 20, 26, 180, 360, 14) + [(mx + 20, my - 1)])
        cel(L, outer, BASALT_LIT, sh=(2.0, 0), tone=BASALT, line=False)
        for i in range(9):
            a = math.radians(180 + i * 22.5)
            L.line([(mx + 16 * math.cos(a), my - 24 + 22 * math.sin(a)), (mx + 20 * math.cos(a), my - 24 + 26 * math.sin(a))], fill=BASALT_DARK,
                   width=1.0)
        # the fire's light on the stones' inner edges
        L.line(arc_pts(mx, my - 24, 16.5, 22.5, 200, 340, 12), fill=(220, 110, 60), width=1.4)
    done(d, arch, rim=0, deep=0, lw=1.3, line=(24, 18, 30))
    mouth = Poly([(mx - 16, my - 2)] + arc_pts(mx, my - 24, 16, 22, 180, 360, 12) + [(mx + 16, my - 2)])
    mouth.draw(d, fill=(40, 16, 14))
    inner = Poly([(mx - 11, my - 3)] + arc_pts(mx, my - 22, 11, 16, 180, 360, 10) + [(mx + 11, my - 3)])
    inner.draw(d, fill=MOLTEN)
    Ell(mx, my - 8, 8, 5).draw(d, fill=MOLTEN_HOT)
    # flames licking up inside it, coals at its foot
    for (u, h, w) in ((-6, 16, 3.6), (1, 22, 4.4), (7, 14, 3.2)):
        Poly([(mx + u - w, my - 4), (mx + u - w * 0.4, my - 4 - h * 0.6), (mx + u + 1, my - 4 - h), (mx + u + w, my - 4)]).draw(d, fill=FIRE_YELLOW)
    for (u, v) in ((-8, -3), (-2, -2), (5, -3), (9, -2.5)):
        Ell(mx + u, my + v, 2.6, 1.4).draw(d, fill=FIRE_WHITE)
    # the bellows, lying by the mouth: two boards, leather between them, an iron nozzle
    bx, by = m.at(0.2, -1.0)

    def bellows(L):
        cel(L, Poly([(bx - 13, by - 3), (bx + 6, by - 10), (bx + 10, by - 6), (bx - 9, by + 2)]), (120, 72, 46), sh=(0, 1.0), tone=(86, 52, 36),
            line=False)
        cel(L, Poly([(bx - 13, by - 3), (bx + 6, by - 10), (bx + 6, by - 13), (bx - 12, by - 7)]), (150, 98, 64), sh=None, line=False)
        stroke(L, [(bx + 6, by - 9), (bx + 15, by - 13)], 2.4, IRON)
        stroke(L, [(bx - 13, by - 3), (bx - 19, by - 1)], 1.6, (120, 72, 46))
    done(d, bellows, rim=0, deep=0, lw=1.1, line=(40, 24, 20))
    if g is not None:
        glow_shape(g, inner, MOLTEN, 255)
        glow_dot(g, mx, my - 12, 34, MOLTEN, MOLTEN_HOT)
        glow_dot(g, tx, ty - 2, 12, FIRE_ORANGE, FIRE_YELLOW)


# -- The Phoenix Roost ----------------------------------------------------------------------------------

SPIRE_TOP = 112.0     # the nest sits on the spire this high: the bird's wings must be in sight from beside it


def _column(x, y, r, h, turn, lean=(0.0, 0.0)):
    pts = []
    for i in range(6):
        a = math.radians(turn + i * 60)
        pts.append((x + r * math.cos(a), y + r * math.sin(a), -4))
        pts.append((x + lean[0] + r * 0.9 * math.cos(a), y + lean[1] + r * 0.9 * math.sin(a), h))
    return pts


def _feather(pts, w):
    """A feather along the points `pts` (its quill), `w` wide at its widest."""
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        t = i / float(n - 1)
        ww = w * math.sin(math.pi * min(1.0, 0.15 + t * 0.95)) ** 0.8
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        else:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        left.append((x + nx * ww, y + ny * ww))
        right.append((x - nx * ww, y - ny * ww))
    return Poly(left + right[::-1])


def _fire(g, shape_fn, layers=((FIRE_RED, 190, 1.0), (FIRE_ORANGE, 220, 0.72), (FIRE_YELLOW, 240, 0.46), (FIRE_WHITE, 255, 0.22))):
    """Something made of fire on a glow: the same shape in layers, red without to white within."""
    for (col, a, k) in layers:
        over(g, shape_fn(k), col + (a,))


# The phoenix is painted over (its glow `blend="over"`): the Cinderlands under the volcano's grade is a dusk, and
# fire added over its ground burned out to white; painted, it keeps its reds, and its light goes to the light map
BIRD_FIRE = (((196, 40, 22), 235, 1.0), ((242, 104, 30), 240, 0.74), ((255, 176, 52), 245, 0.5), ((255, 236, 160), 255, 0.2))


def _bird_fire(g, shape_fn):
    _fire(g, shape_fn, BIRD_FIRE)


def _shrunk(g, fn, cx, cy, k):
    """Draw fn(layer) on a layer of the glow and lay it on the glow shrunk by `k` about picture point (cx, cy)."""
    from PIL import Image
    layer = g.sub()
    fn(layer)
    s = g._s
    img = layer._img
    # the inverse map: an output pixel (u, v) takes the input pixel at the centre plus (u - centre) / k
    a, e = 1.0 / k, 1.0 / k
    c = cx * s - cx * s / k
    f = cy * s - cy * s / k
    small = img.transform(img.size, Image.AFFINE, (a, 0, c, 0, e, f), resample=Image.BICUBIC)
    g._img.alpha_composite(small)


@landmark("phoenix_spire", size=(270, 324), anchor=(126, 296), cells=rect(3, 3),
          glow=dict(period=1600, lo=0.8, hi=1.0, blend="over"),
          lights=[dict(x=-10, y=-190, w=460, rgb=(1.0, 0.55, 0.2), a=0.85, mode="flicker"),
                  dict(x=-10, y=-120, w=260, rgb=(1.0, 0.45, 0.15), a=0.5, mode="flicker"),
                  dict(x=-10, y=-10, w=200, rgb=(1.0, 0.5, 0.2), a=0.35, mode="pulse")],
          emit=[dict(x=-10, y=-206, sx=60, sy=40, kind="embers", rate=9, rgb=(1.0, 0.55, 0.2)),
                dict(x=-10, y=-186, sx=30, sy=20, kind="sparks", rate=3, rgb=(1.0, 0.8, 0.4))])
def phoenix_spire(d, g, m):
    """The Phoenix Roost: a spire of black basalt columns standing out of the ash, a nest of scorched branches on
    its top as wide as a house, and in the nest a phoenix of fire, its wings half spread and raised, its crest
    and its tail of flame trailing down over the nest's rim; all of the bird is light (on the glow: it hides
    nobody), and embers come off it."""
    cx, cy = m.at(-1, -1)
    pool(d, cx + 8, cy + 6, 62, 26, 84)
    # the spire: columns of basalt bundled, the back ones first, magma in the cracks between them
    cols = [(-1.7, -1.6, 0.5, SPIRE_TOP - 6, 0), (-0.4, -1.8, 0.45, SPIRE_TOP - 22, 20), (-1.8, -0.4, 0.45, SPIRE_TOP - 18, 40),
            (-1.0, -1.0, 0.6, SPIRE_TOP, 10), (-0.3, -0.6, 0.42, SPIRE_TOP - 46, 30), (-0.6, -0.2, 0.4, SPIRE_TOP - 64, 0),
            (-0.15, -0.15, 0.3, 30, 15)]
    # (the sprite quality pass, 2026-12-11: each column lit from below by the lava and bevelled on its lit face, the
    # magma between them lit, the nest's twigs lit along their tops and embers alive in it)
    for (x, y, r, h, turn) in sorted(cols, key=lambda c: c[0] + c[1]):
        pts = _column(x, y, r, h, turn, lean=(0.08 * (x + 1), 0.08 * (y + 1)))
        _put_lit(d, m, pts, BASALT_TONES, (24, 18, 30), bevel=lit(BASALT_LIT, 0.4), lw=1.5)
    cracks = (((-0.75, -0.25, 20), (-0.7, -0.3, 60)), ((-0.3, -0.95, 30), (-0.35, -0.9, 84)), ((-1.25, -0.5, 50), (-1.2, -0.55, 96)))
    if g is not None:
        for (a, b) in cracks:
            g.line([m.at(*a), m.at(*b)], fill=MOLTEN + (220,), width=2.2)
    # the nest: a bowl of scorched branches on the spire's top, sticks out of its rim
    nx, ny = m.at(-1, -1, SPIRE_TOP + 6)
    bowl = Poly(arc_pts(nx, ny - 4, 76, 20, 180, 360, 20) + arc_pts(nx, ny + 2, 70, 26, 0, 180, 20))
    cel(d, bowl, BRANCH, sh=(0.0, 4.0), tone=shade(BRANCH), lw=1.6, line_color=(30, 20, 20))
    # twigs woven round the bowl's face, lit along their tops; the lava's light under its rim
    clipped(d, bowl, lambda L: [L.line(arc_pts(nx, ny + 2 + k * 5, 70 - k * 3, 26 - k * 2, 10 + k * 7, 170 - k * 5, 14),
                                       fill=BRANCH_LIT if k % 2 else (30, 20, 20), width=1.6) for k in range(5)])
    clipped(d, bowl, lambda L: L.line(arc_pts(nx, ny + 2, 70, 26, 20, 160, 14), fill=(200, 90, 44), width=2.0))
    for i in range(26):
        a = math.radians(_h(i, 1.0) * 360)
        r = 0.55 + 0.45 * _h(i, 2.0)
        x0, y0 = nx + 70 * r * math.cos(a), ny + 18 * r * math.sin(a)
        ln = 22 + 26 * _h(i, 3.0)
        b_ = math.radians(_h(i, 4.0) * 60 - 30) + (0 if math.cos(a) > 0 else math.pi)
        x1, y1 = x0 + ln * math.cos(b_), y0 + ln * 0.35 * math.sin(b_) - 4
        stroke(d, [(x0, y0), (x1, y1)], 3.6, (30, 20, 20))
        stroke(d, [(x0, y0), (x1, y1)], 2.0, BRANCH_LIT if i % 3 else BRANCH)
        if i % 4 == 0:
            # a charred end still glowing
            stroke(d, [(x0 + (x1 - x0) * 0.8, y0 + (y1 - y0) * 0.8), (x1, y1)], 1.6, FIRE_ORANGE)
    # the bird: on the glow only. Its wings raised and half spread, each a fan of feathers flaring up and out
    # like flames; its body a teardrop sat in the nest, its neck curved up to a head turned to the left with a
    # hooked beak and a crest streaming back; its tail spilling down over the rim
    if g is not None:
        bx, by = nx - 2, ny - 6

        def bird(g):
            # a soft aura behind it first (painted over, so anything drawn over the bird would hide it)
            for (r, a) in ((70, 40), (52, 60), (36, 80)):
                over(g, Ell(bx, by - 66, r, r * 1.1), FIRE_ORANGE + (a,))
            for side in (-1, 1):
                sh = (bx + side * 10, by - 66)
                for (k, (ang, ln, w)) in enumerate(((-150, 96, 9), (-130, 112, 10), (-108, 118, 10), (-86, 104, 9), (-64, 82, 8))):
                    a = math.radians(ang if side < 0 else -180 - ang)
                    end = (sh[0] + ln * math.cos(a), sh[1] + ln * math.sin(a) * 0.86)
                    mid = (sh[0] + ln * 0.55 * math.cos(a) + side * 8, sh[1] + ln * 0.55 * math.sin(a) * 0.86 + 10)
                    q = bez(sh, mid, end, 10)
                    _bird_fire(g, lambda kk, q=q, w=w: _feather(q, w * kk + 2.5))
                # the wing's leading edge over its feathers
                arm = bez(sh, (bx + side * 40, by - 116), (bx + side * 72, by - 140), 8)
                _bird_fire(g, lambda kk, q=arm: _feather(q, 10 * kk + 3))
            for (dx, ln) in ((-34, 84), (-4, 100), (30, 90)):
                q = bez((bx, by - 34), (bx + dx * 0.4, by + 4), (bx + dx, by - 36 + ln), 10)
                _bird_fire(g, lambda kk, q=q: _feather(q, 11 * kk + 2))
            _bird_fire(g, lambda kk: _feather(bez((bx + 2, by - 24), (bx + 6, by - 64), (bx - 2, by - 92), 8), 22 * kk + 5))
            neck = bez((bx - 2, by - 86), (bx + 10, by - 114), (bx - 8, by - 130), 8)
            _bird_fire(g, lambda kk: _feather(neck, 8 * kk + 3))
            hx, hy = bx - 12, by - 132
            _bird_fire(g, lambda kk: Ell(hx, hy, 10 * kk + 3.5, 9 * kk + 3.5))
            _bird_fire(g, lambda kk: Poly([(hx - 8, hy - 4), (hx - 26, hy + 2), (hx - 14, hy + 6), (hx - 8, hy + 4)]).scaled(0.7 + 0.3 * kk, hx - 10, hy))
            for (dy, ln, sway) in ((-6, 34, 0.4), (-1, 42, 1.3), (4, 30, 2.2)):
                q = bez((hx + 4, hy + dy), (hx + 18, hy + dy - 10), (hx + 10 + ln * 0.8, hy + dy - ln * 0.6), 8)
                _bird_fire(g, lambda kk, q=q: _feather(q, 5 * kk + 1.5))
            over(g, Ell(hx - 3, hy - 1, 2.4, 2.4), (255, 255, 255, 255))
        _shrunk(g, bird, bx, by, 0.86)
        # embers glowing in the nest
        for i in range(9):
            a = math.radians(_h(i, 7.0) * 360)
            glow_dot(g, nx + 56 * math.cos(a) * _h(i, 8.0), ny + 14 * math.sin(a) * _h(i, 9.0), 8, FIRE_ORANGE, FIRE_YELLOW)


@landmark("phoenix_feather", size=(70, 46), anchor=(35, 30), cells=rect(1, 1),
          glow=dict(period=1900, lo=0.45, hi=1.0),
          lights=[dict(x=0, y=-6, w=70, rgb=(1.0, 0.5, 0.18), a=0.45, mode="flicker")],
          emit=[dict(x=0, y=-8, sx=8, sy=3, kind="embers", rate=1, rgb=(1.0, 0.55, 0.2))])
def phoenix_feather(d, g, m):
    """A feather of flame fallen at the spire's foot, still burning on the ash: red at its edge, orange, gold at its
    heart, its barbs swept back, its quill white-hot; the ash scorched round it (redrawn in the sprite quality pass,
    2026-12-11)."""
    x, y = m.at(0, 0)
    pool(d, x + 2, y + 2, 18, 6, 60)
    over(d, Ell(x, y + 1, 16, 4.5), (70, 50, 52, 70))
    q = bez((x - 22, y + 4), (x - 2, y - 12), (x + 22, y - 4), 10)

    def feather(L):
        cel(L, _feather(q, 7), (176, 44, 26), sh=(0, 1.2), tone=(130, 30, 22), line=False)
        _feather(q, 5.2).draw(L, fill=(236, 100, 34))
        _feather(q, 3.2).draw(L, fill=(255, 176, 60))
        barbs = L.sub()
        for i in range(2, 9):
            (ax, ay), (bx, by) = q[i], q[i + 1]
            dx, dy = bx - ax, by - ay
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            for side in (-1, 1):
                barbs.line([(ax, ay), (ax + side * nx * 6 - dx * 0.5, ay + side * ny * 6 - dy * 0.5)], fill=(150, 36, 22), width=0.6)
        clip = L.sub()
        _feather(q, 6.4).draw(clip, fill=(255, 255, 255))
        L.merge(barbs, clip=clip)
        L.line(q, fill=(255, 240, 190), width=1.2)
    done(d, feather, rim=0, deep=0, lw=1.0, line=(70, 18, 14))
    if g is not None:
        _fire(g, lambda kk: _feather(q, 7 * kk + 1.5))
        glow_dot(g, x, y - 4, 16, FIRE_ORANGE)
