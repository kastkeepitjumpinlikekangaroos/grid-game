"""The Tundra's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Frozen Leviathan, a sea-beast
frozen whole in a berg of blue ice out on the bay, and the Frostfall, a waterfall frozen as it fell from the
crags. The Tundra is snow at noon, where lights show nothing and an added glow little, so both are carried by
size and by colour: deep blue ice against white snow, a curtain of it hanging from dark rock. Ice is drawn as
solids of flat faces (the kit's `hull` and `solid`), each face one of three tones by how it is turned to the
light: lit, the blue of ice, the deep blue of its shade."""

import math

from generate_landmarks import band, done  # noqa: E402
from generate_landmarks import (Ell, Limb, Poly, arc_pts, bez, blob, cel, clip_to, clipped, glow_dot, glow_shape, hull,  # noqa: F401
                                ink, landmark, lit, mask_of, mix, over, pool, rect, shade, solid, solid_faces,
                                stroke, tones, HW, HH)

SOCKET = (44, 62, 108)
ICE_DEEP = (52, 124, 204)     # the blue inside thick ice
ICE = (112, 186, 236)
ICE_PALE = (188, 230, 250)
ICE_LIT = (222, 244, 253)
ICE_SHADE = (60, 118, 200)
ICE_CORE = (30, 70, 156)      # the deepest of it, in its cracks
SNOW = (248, 251, 255)
SNOW_SHADE = (206, 222, 242)
COLD = (170, 250, 255)        # the light inside the ice
COLD_CORE = (236, 255, 255)
ROCK = (124, 120, 146)        # the crags' rock, as the Tundra's mountains are
ROCK_DARK = (86, 82, 112)
HIDE = (108, 126, 158)        # the leviathan's hide: grey-blue
HIDE_DARK = (74, 88, 124)
BEAST = (16, 30, 74)          # its bulk seen through the ice

ICE_TONES = tones(ICE_LIT, ICE, ICE_SHADE, hi=0.5, lo=0.08)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _icicle(d, x, y, ln, w=3.0, col=ICE_PALE, lean=0.6):
    """An icicle hanging from (x, y), `ln` long."""
    cel(d, Poly([(x - w, y - 0.5), (x + w, y - 0.5), (x + lean, y + ln)]), col, sh=(0.9, 0.0), tone=ICE, lw=0.9, line_color=ink(ICE))


def _shards(d, cx, cy, spec, snow=True):
    """A cluster of shards of ice standing on the ground at (cx, cy): each of `spec` is (dx, half width, height,
    lean), drawn in the order given (the back ones first). A shard is two faces, the left one lit."""
    k = ink(ICE)
    for (dx, w, h, lean) in spec:
        bx, by = cx + dx, cy
        apex = (bx + lean, by - h)
        left = Poly([(bx - w, by), (bx + w * 0.15, by + w * 0.28), apex])
        right = Poly([(bx + w * 0.15, by + w * 0.28), (bx + w, by - w * 0.1), apex])
        left.draw(d, fill=ICE_PALE)
        right.draw(d, fill=ICE)
        clipped(d, right, lambda l: Poly([(bx + w * 0.5, by + 2), (bx + w + 2, by - 2), (apex[0] + 1.2, apex[1] + h * 0.42)]).draw(l, fill=ICE_DEEP))
        Poly([(bx - w, by), (bx + w * 0.15, by + w * 0.28), (bx + w, by - w * 0.1), apex]).draw(d, fill=None, outline=k, width=1.1)
        d.line([(bx + w * 0.15, by + w * 0.28), apex], fill=mix(k, ICE, 0.45), width=0.8)
        if snow and h > 14:
            cel(d, Poly([apex, (apex[0] - w * 0.36, apex[1] + h * 0.26), (apex[0] + 0.5, apex[1] + h * 0.2), (apex[0] + w * 0.4, apex[1] + h * 0.3)]),
                SNOW, sh=None, lw=0.8, line_color=ink(SNOW_SHADE))


def _snow_on(d, pts, widths, lift):
    """Snow lying along the top of something that runs through `pts`: a strip `lift` units above its middle."""
    cel(d, Limb([(x, y - lift) for (x, y) in pts], widths, cap=True, cap0=True), SNOW, sh=(0.0, -1.2), tone=SNOW_SHADE, lw=0.9,
        line_color=ink(SNOW_SHADE))


SLAB_TONES = tones(ICE_PALE, ICE, ICE_SHADE, hi=0.5, lo=0.08)


def _ice(d, m, pts, lw=1.5, snow=0.86, palette=None):
    """A mass of ice, the convex hull of `pts` ((x, y, h)): its faces lit, ice blue or deep blue by how each is
    turned, the ones that face straight up snow, then finished as ice (`_ice_finish`). Returns its faces
    (`solid_faces`)."""
    pal = palette or ICE_TONES
    t = (lambda k: SNOW if k >= snow else pal(k))
    faces = solid(d, m, pts, hull(pts), t, lw=lw, line=ink(ICE_SHADE))
    _ice_finish(d, faces, snow)
    return faces


def _ice_finish(d, faces, snow=0.86):
    """Ice made to read as ice (2026-12-11), each tone's faces taken as one region (a hull's faces are triangles,
    and a line round each was a crazed pane): a bright bevel inside the upper left edge of what is lit, a band
    of deep blue low in what faces us and a bounce of paler blue along the foot of what is in shade, bubbles in
    the ice, and a twinkle by the highest corner lit."""
    lit_, mid, dark = [], [], []
    for (p, k, _) in faces:
        if len(p.pts) < 3 or k >= snow:
            continue
        (lit_ if k >= 0.45 else (mid if k >= 0.08 else dark)).append(p)
    if lit_:
        mk = mask_of(d, lit_)
        band(d, mk, (-0.6, -0.8), 2.4, (248, 253, 255, 255))
        band(d, mk, (0.5, 0.86), 1.4, ICE + (200,))
    if mid:
        mk = mask_of(d, mid)
        band(d, mk, (0.0, 1.0), 9.0, ICE_DEEP + (120,))
        band(d, mk, (-0.7, -0.7), 1.4, (176, 226, 250, 255))
        pts = [q for p in mid for q in p.pts]
        x0, x1 = min(x for (x, _) in pts), max(x for (x, _) in pts)
        y0, y1 = min(y for (_, y) in pts), max(y for (_, y) in pts)
        bub = d.sub()
        for i in range(int((x1 - x0) * (y1 - y0) / 900) + 2):
            u, v = _h(i, x0 + 0.3), _h(y0 + 0.7, i)
            r = 0.8 + 1.0 * _h(i, 3.3)
            bub.line(arc_pts(x0 + (x1 - x0) * u, y0 + (y1 - y0) * (0.25 + 0.6 * v), r, r, 0, 360, 8), fill=ICE_LIT, width=0.5)
        d.merge(bub, clip=mk)
    if dark:
        mk = mask_of(d, dark)
        band(d, mk, (0.0, 1.0), 2.0, (140, 206, 244, 255))
        band(d, mk, (0.0, -1.0), 6.0, ICE_CORE + (90,))
    if lit_:
        top = min((q for p in lit_ for q in p.pts), key=lambda q: q[1])
        x, y = top[0] + 3.0, top[1] + 5.0
        Poly([(x, y - 4.4), (x + 1.1, y - 1.1), (x + 4.4, y), (x + 1.1, y + 1.1), (x, y + 4.4), (x - 1.1, y + 1.1), (x - 4.4, y),
              (x - 1.1, y - 1.1)]).draw(d, fill=(255, 255, 255))


def _ring(cx, cy, r, h, n, seed, jag=0.18, turn=0.0):
    """`n` points round (cx, cy) about `r` cells out at `h` up (a list of heights or one), each a little in or
    out of the round."""
    out = []
    for i in range(n):
        a = math.radians(turn + i * 360.0 / n + 14 * (_h(seed, i) - 0.5))
        rr = r * (1 + jag * (_h(i, seed + 3.1) - 0.5) * 2)
        hh = h[i] if isinstance(h, (list, tuple)) else h
        out.append((cx + rr * math.cos(a), cy + rr * math.sin(a), hh))
    return out


# -- The Frozen Leviathan --------------------------------------------------------------------------------

def _inside(poly, x, y):
    """Whether (x, y) is inside the polygon `poly` (points in order round it)."""
    n, c = len(poly), False
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def _cells_in(poly):
    """The cells whose middles are inside a polygon of cell points: what a foot that shape stands on."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    return [(x, y) for y in range(int(math.floor(min(ys))), int(math.ceil(max(ys))) + 1)
            for x in range(int(math.floor(min(xs))), int(math.ceil(max(xs))) + 1) if _inside(poly, x, y)]


def _oval(cx, cy, rx, ry, h, n, seed, jag=0.12, turn=0.0):
    """`n` points round an oval about (cx, cy), `rx` cells along x and `ry` along y, at `h` up (a list of
    heights or one), each a little in or out of it."""
    out = []
    for i in range(n):
        a = math.radians(turn + i * 360.0 / n + 12 * (_h(seed, i) - 0.5))
        k = 1 + jag * (_h(i, seed + 3.1) - 0.5) * 2
        hh = h[i] if isinstance(h, (list, tuple)) else h
        out.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a), hh))
    return out


BERG_V = 0.86      # the berg's heights, of those it was first drawn at: its fluke at its far end, ten cells up the
                   # screen from its near end, must be in sight from beside it


def _mass(cx, cy, rx, ry, rings, peak, seed, lean=(0.0, 0.0)):
    """A mass of ice standing on an oval about (cx, cy): its foot, then each of `rings` ((k, heights): the oval
    shrunk by k at those heights, a point each), leaning `lean` cells by its top, and a `peak` (x, y, h)."""
    rings = [(k, [h * BERG_V for h in hs]) for (k, hs) in rings]
    peak = (peak[0], peak[1], peak[2] * BERG_V)
    top = max(max(hs) for (_, hs) in rings)
    pts = _oval(cx, cy, rx, ry, 0, 9, seed, jag=0.04)
    for i, (k, hs) in enumerate(rings):
        ring = _oval(cx, cy, rx * k, ry * k, hs, len(hs), seed + i + 1, jag=0.14, turn=17 * (i + 1))
        pts += [(x + lean[0] * h / top, y + lean[1] * h / top, h) for (x, y, h) in ring]
    return pts + [peak]


def _berg_parts():
    """The berg: three broad masses along x standing into one, the tallest at its far end, where the tail
    rises, and the lowest at its near end, over the head."""
    far = _mass(-7.4, -2.0, 3.15, 2.45, ((0.9, [120, 150, 104, 166, 132, 140, 112]), (0.66, [214, 236, 200, 244, 226, 208]),),
                (-8.1, -1.7, 268), 1.0, lean=(-0.4, 0.1))
    mid = _mass(-4.6, -2.0, 2.85, 2.45, ((0.9, [100, 124, 92, 134, 110, 118, 96]), (0.7, [176, 190, 168, 200, 186, 172]),),
                (-3.9, -3.4, 226), 4.0)
    near = _mass(-1.9, -2.0, 2.45, 2.4, ((0.9, [78, 96, 70, 102, 88, 92, 74]), (0.7, [136, 150, 128, 156, 142, 132]),),
                 (-2.2, -1.6, 168), 7.0, lean=(0.2, 0.0))
    return far, mid, near


BERG_PARTS = _berg_parts()
BERG_CELLS = _cells_in([(x, y) for (x, y, h) in _oval(-4.95, -2.0, 5.3, 2.42, 0, 24, 1.0, jag=0.0)])


@landmark("leviathan_berg", size=(340, 410), anchor=(214, 392), cells=BERG_CELLS,
          glow=dict(period=3200, lo=0.3, hi=1.0),
          lights=[dict(x=-14, y=-96, w=150, rgb=(0.6, 0.95, 1.0), a=0.35, mode="pulse")],
          emit=[dict(x=-60, y=-50, sx=110, sy=24, kind="mist", rate=3, rgb=(0.86, 0.95, 1.0))])
def leviathan_berg(d, g, m):
    """A berg of blue ice out on the bay's ice, long and as tall as a tower, and frozen in it whole a sea-beast
    lying along it: its dark bulk seen through the ice, its head at the near end with its jaws open and one eye
    open with a cold light in it, its fin and its tail's fluke standing out of the berg's top crusted in snow."""
    pool(d, *[v + o for (v, o) in zip(m.at(-4.6, -2.0), (14, 8))], 120, 50, 64)
    faces = []
    for pts in BERG_PARTS:
        faces += _ice(d, m, pts)
    berg = mask_of(d, [p for (p, _, _) in faces])

    # the beast inside it, lying along its middle: a profile of it in (s, z), s cells back from the berg's near
    # end and z up
    def B(s, z):
        return m.at(0.2 - s, -2.0, z * BERG_V)
    upper = [(0.5, 74), (1.0, 98), (1.8, 120), (2.8, 136), (3.8, 150), (4.8, 160), (5.8, 166), (6.8, 170), (7.5, 178), (8.0, 196),
             (8.3, 220), (8.4, 250)]
    lower = [(9.1, 250), (9.15, 214), (9.0, 180), (8.6, 140), (8.0, 102), (7.1, 66), (6.1, 40), (5.0, 26), (3.9, 22), (2.9, 20),
             (2.0, 18), (1.1, 24)]
    body = Poly([B(*p) for p in upper + lower])
    jaw = Poly([B(1.1, 24), B(0.6, 34), B(0.35, 46), B(1.0, 48), B(1.9, 50), B(2.9, 56), B(3.3, 44), B(2.6, 20)])
    fin_in = Poly([B(4.6, 158), B(5.2, 200), B(5.9, 236), B(6.3, 164)])
    flipper = Poly([B(3.1, 34), B(3.9, 30), B(5.3, 2), B(4.7, -2), B(3.4, 18)])
    spikes = [Poly([B(s - 0.25, z - 2), B(s + 0.12, z + 16), B(s + 0.32, z - 1)]) for (s, z) in ((2.9, 134), (3.9, 148), (7.0, 170), (7.7, 182))]
    mouth = Poly([B(0.5, 60), B(1.3, 58), B(2.3, 56), B(3.0, 58), B(2.2, 52), B(1.2, 50), B(0.45, 50)])
    ex_, ey_ = B(2.15, 96)

    def beast(layer):
        b = layer.sub()
        for shp in [body, jaw, fin_in, flipper] + spikes:
            shp.draw(b, fill=BEAST + (255,))
        # its jaws a little open, teeth in them, its throat pale, a ridge over its eye
        mouth.draw(b, fill=(4, 10, 30, 255))
        for i in range(7):
            s = 0.6 + i * 0.34
            x0, y0 = B(s, 58.5 - i * 0.3)
            Poly([(x0 - 2.6, y0 - 0.5), (x0 + 0.5, y0 + 6.5 - (i % 2) * 2), (x0 + 3.0, y0 + 0.2)]).draw(b, fill=(210, 232, 248, 255))
            x1, y1 = B(s + 0.12, 51)
            Poly([(x1 - 2.4, y1 + 0.5), (x1 + 0.4, y1 - 5.5 + (i % 2) * 1.5), (x1 + 2.8, y1 + 0.2)]).draw(b, fill=(210, 232, 248, 255))
        Poly([B(1.1, 26), B(1.8, 20), B(2.6, 22), B(3.4, 30), B(4.2, 44), B(3.2, 40), B(2.0, 34), B(1.3, 33)]).draw(b, fill=(50, 74, 128, 255))
        b.line([B(1.6, 108), B(2.15, 112), B(2.8, 106)], fill=(6, 14, 40, 255), width=2.2)
        # its eye, open
        Ell(ex_, ey_, 8.5, 6.5).draw(b, fill=(18, 40, 70, 255))
        Ell(ex_, ey_, 5.6, 4.4).draw(b, fill=COLD + (255,))
        Poly([(ex_ - 1, ey_ - 4.5), (ex_ + 2, ey_), (ex_ - 1, ey_ + 4.5), (ex_ - 2, ey_)]).draw(b, fill=(10, 30, 50, 255))
        for shp in (body, jaw):
            shp.draw(b, fill=None, outline=(4, 10, 34, 255), width=1.6)
        b._img.putalpha(b._img.getchannel("A").point(lambda v: int(v * 0.8)))
        layer.merge(b)
    clip_to(d, berg, beast)
    # the ice in front of it: its lit faces a little milky, and glints on its edges
    for (p, kk, _) in faces:
        if kk >= 0.5:
            clip_to(d, berg, lambda l, p=p: p.draw(l, fill=ICE_LIT + (50,)))

    # out of its top: the fin, and the tail with its fluke, grey-blue hide crusted in snow
    fx, fy = B(5.3, 196)
    fin = Poly([(fx - 22, fy + 14), (fx - 20, fy - 16), (fx - 22, fy - 44), (fx - 30, fy - 70), (fx - 20, fy - 66), (fx - 2, fy - 44),
                (fx + 14, fy - 16), (fx + 26, fy + 14)])
    cel(d, fin, HIDE, sh=(3.0, 0.0), tone=HIDE_DARK, lw=1.4)
    d.line([(fx - 4, fy + 8), (fx - 12, fy - 40)], fill=mix(ink(HIDE), HIDE, 0.4), width=0.9)
    cel(d, Poly([(fx - 21, fy - 40), (fx - 30, fy - 70), (fx - 20, fy - 66), (fx - 4, fy - 46), (fx - 10, fy - 40), (fx - 16, fy - 36)]),
        SNOW, sh=None, lw=0.8, line_color=ink(SNOW_SHADE))
    _shards(d, fx + 2, fy + 18, ((-24, 9, 18, -3), (20, 10, 20, 4), (-6, 8, 12, 0), (8, 7, 10, 1)))
    tx, ty = B(8.65, 240)
    stalk = [(tx, ty + 14), (tx - 3, ty - 14), (tx - 1, ty - 40)]
    cel(d, Limb(stalk, (16, 12, 8.5), cap=True), HIDE, sh=(2.6, 0.0), tone=HIDE_DARK, lw=1.4)
    ex, ey = stalk[-1]
    fluke = Poly([(ex, ey + 6), (ex - 30, ey - 6), (ex - 64, ey - 30), (ex - 58, ey - 16), (ex - 40, ey + 2), (ex - 24, ey + 10), (ex - 8, ey + 12),
                  (ex, ey + 4), (ex + 8, ey + 12), (ex + 24, ey + 10), (ex + 40, ey + 2), (ex + 58, ey - 16), (ex + 64, ey - 30), (ex + 30, ey - 6)])
    cel(d, fluke, HIDE, sh=(2.4, 2.0), tone=HIDE_DARK, lw=1.4)
    cel(d, Poly([(ex - 2, ey + 2), (ex - 30, ey - 8), (ex - 62, ey - 30), (ex - 44, ey - 22), (ex - 20, ey - 14), (ex, ey - 8),
                 (ex + 20, ey - 14), (ex + 44, ey - 22), (ex + 62, ey - 30), (ex + 30, ey - 8)]), SNOW, sh=None, lw=0.8,
        line_color=ink(SNOW_SHADE))
    _shards(d, tx, ty + 22, ((-20, 9, 20, -4), (18, 8, 16, 3), (-2, 7, 12, 0)))
    for (ix, iy, ln) in ((ex - 46, ey + 0, 14), (ex - 22, ey + 10, 10), (ex + 26, ey + 10, 12), (ex + 50, ey - 4, 9)):
        _icicle(d, ix, iy, ln, w=2.2)

    # lit: its eye under the ice, and the cold light about it
    glow_dot(g, ex_, ey_, 16, COLD, COLD_CORE)
    glow_dot(g, ex_, ey_, 32, (90, 200, 255))


# -- The slabs tumbled round it ----------------------------------------------------------------------------

def _plate(x0, x1, y, t, h, lean, tops):
    """A slab of ice standing on its edge from (x0, y) to (x1, y), `t` cells thick and `h` high, its top
    leaning `lean` cells back (toward -y) and broken to the heights `tops` along it."""
    pts = [(x0, y, 0), (x1, y, 0), (x0, y + t, 0), (x1, y + t, 0)]
    n = len(tops)
    for i, hh in enumerate(tops):
        x = x0 + (x1 - x0) * i / (n - 1)
        pts += [(x, y - lean * hh / h, hh), (x, y + t - lean * hh / h, hh)]
    return pts


def _strata(d, m, faces, x0, x1, y, lean, h, bands):
    """Bands of deeper blue across the front of a slab standing from x0 to x1 at y (its front face), leaning
    `lean` cells back over its height `h`: the layers the bay froze in."""
    mask = mask_of(d, [p for (p, _, _) in faces])
    for (hb, w) in bands:
        pts = [m.at(x0 + (x1 - x0) * i / 6.0, y - lean * hb / h, hb + 3 * math.sin(i * 1.7 + hb)) for i in range(7)]
        clip_to(d, mask, lambda l, pts=pts, w=w: l.line(pts, fill=ICE_SHADE + (150,), width=w))


def _cap(d, pts, lift=2.0, w=4.0):
    """Snow lying along a broken top that runs through `pts`."""
    cel(d, Limb([(x, y - lift) for (x, y) in pts], [w * (0.6 + 0.4 * math.sin(i * 1.3)) for i in range(len(pts))], cap=True, cap0=True),
        SNOW, sh=(0.0, -1.2), tone=SNOW_SHADE, lw=0.9, line_color=ink(SNOW_SHADE))


def _tilted(x0, x1, y, t, w, ang, tops=None):
    """A plate of ice heaved up on its edge: standing from (x0, y) to (x1, y) along x, `t` cells thick and `w`
    cells across (true length), tipped back from the upright by `ang` degrees (toward -y), its far edge broken
    to the fractions `tops` of its width along it."""
    a = math.radians(ang)
    tops = tops or [1.0, 1.0]
    n = len(tops)
    pts = [(x0, y, 0), (x1, y, 0), (x0, y + t, 0), (x1, y + t, 0)]
    for i, f in enumerate(tops):
        x = x0 + (x1 - x0) * i / (n - 1)
        up, back = w * f * math.cos(a) * 24.5, w * f * math.sin(a)
        pts += [(x, y - back, up), (x, y + t - back, up)]
    return pts


def _crack(d, mask, pts):
    """A crack through ice along `pts`, clipped to `mask`: a white line, its far lip in blue shade."""
    def go(L):
        L.line([(x + 0.9, y + 0.9) for (x, y) in pts], fill=ICE_SHADE, width=1.0)
        L.line(pts, fill=(250, 254, 255), width=1.2)
        for (x, y) in pts[1:-1:2]:
            L.line([(x, y), (x + 3.5, y - 2.5)], fill=(236, 248, 255), width=0.7)
    clip_to(d, mask, go)


def _fish_in(d, mask, x, y, s, flip=1, col=(30, 64, 120)):
    """A fish frozen in the ice at (x, y), `s` units long, seen through it: dark, a veil of the ice over it."""
    def go(L):
        body = Poly([(x - s * 0.5 * flip, y), (x - s * 0.2 * flip, y - s * 0.2), (x + s * 0.25 * flip, y - s * 0.16), (x + s * 0.4 * flip, y),
                     (x + s * 0.25 * flip, y + s * 0.15), (x - s * 0.2 * flip, y + s * 0.18)])
        body.draw(L, fill=col + (170,))
        Poly([(x + s * 0.36 * flip, y), (x + s * 0.58 * flip, y - s * 0.16), (x + s * 0.52 * flip, y), (x + s * 0.58 * flip, y + s * 0.16)]).draw(
            L, fill=col + (170,))
        Ell(x - s * 0.32 * flip, y - s * 0.04, s * 0.04, s * 0.04).draw(L, fill=(200, 240, 255, 200))
        L.line([(x - s * 0.15 * flip, y - s * 0.12), (x - s * 0.15 * flip, y + s * 0.12)], fill=(10, 30, 70, 150), width=0.6)
    clip_to(d, mask, go)


@landmark("ice_slab", size=(150, 150), anchor=(96, 130), cells=rect(3, 2))
def ice_slab(d, g, m):
    """A slab of the bay's ice heaved up on its edge where the berg rolled, tipped back, the layers it froze in
    across it, snow on its broken edge, shards of it at its foot."""
    pool(d, *[v + o for (v, o) in zip(m.at(-1.0, -0.4), (6, 4))], 52, 20, 60)
    x0, x1, y, t = -2.35, 0.35, 0.05, 0.4
    tops = [0.7, 1.0, 0.8, 0.95, 0.6]
    pts = _tilted(x0, x1, y, t, 3.4, 38, tops)
    faces = _ice(d, m, pts, lw=1.3, palette=SLAB_TONES)
    mask = mask_of(d, [p for (p, _, _) in faces])
    for (f, w) in ((0.3, 2.6), (0.62, 3.0)):
        line = [m.at(x0 + (x1 - x0) * i / 6.0, y + t - 3.4 * f * math.sin(math.radians(38)), 3.4 * f * math.cos(math.radians(38)) * 24.5)
                for i in range(7)]
        clip_to(d, mask, lambda l, line=line, w=w: l.line(line, fill=ICE_SHADE + (170,), width=w))
    fx, fy = m.at(-1.2, y + t - 3.4 * 0.46 * math.sin(math.radians(38)), 3.4 * 0.46 * math.cos(math.radians(38)) * 24.5)
    _fish_in(d, mask, fx, fy, 22, flip=-1)
    cx_, cy_ = m.at(-0.3, y + t - 3.4 * 0.8 * math.sin(math.radians(38)), 3.4 * 0.8 * math.cos(math.radians(38)) * 24.5)
    _crack(d, mask, [(cx_, cy_ - 6), (cx_ - 4, cy_ + 4), (cx_ + 1, cy_ + 12), (cx_ - 5, cy_ + 22), (cx_ - 2, cy_ + 30)])
    _cap(d, [m.at(x0 + (x1 - x0) * i / 4.0, y + t * 0.5 - 3.4 * f * math.sin(math.radians(38)), 3.4 * f * math.cos(math.radians(38)) * 24.5)
             for i, f in enumerate(tops)], lift=0.5, w=3.4)
    _shards(d, *m.at(0.2, 0.3), ((-10, 6, 20, -2), (4, 5, 13, 2)))
    _shards(d, *m.at(-2.2, 0.35), ((-2, 5, 15, -1),))


@landmark("ice_slab_turned", size=(150, 150), anchor=(54, 130), cells=rect(2, 3))
def ice_slab_turned(d, g, m):
    """...and one heaved up the other way, along y, tipped back toward -x: its shaded face to us."""
    pool(d, *[v + o for (v, o) in zip(m.at(-0.4, -1.0), (6, 4))], 52, 20, 60)
    tops = [0.85, 1.0, 0.7, 0.9]
    a = math.radians(42)
    pts = [(0.05, -2.35, 0), (0.05, 0.35, 0), (0.45, -2.35, 0), (0.45, 0.35, 0)]
    for i, f in enumerate(tops):
        yy = -2.35 + 2.7 * i / 3.0
        up, back = 3.0 * f * math.cos(a) * 24.5, 3.0 * f * math.sin(a)
        pts += [(0.05 - back, yy, up), (0.45 - back, yy, up)]
    faces = _ice(d, m, pts, lw=1.3, palette=SLAB_TONES)
    mask = mask_of(d, [p for (p, _, _) in faces])
    for (f, w) in ((0.3, 2.6), (0.6, 3.0)):
        line = [m.at(0.45 - 3.0 * f * math.sin(a), -2.35 + 2.7 * i / 6.0, 3.0 * f * math.cos(a) * 24.5) for i in range(7)]
        clip_to(d, mask, lambda l, line=line, w=w: l.line(line, fill=ICE_CORE + (140,), width=w))
    fx, fy = m.at(0.45 - 3.0 * 0.45 * math.sin(a), -1.0, 3.0 * 0.45 * math.cos(a) * 24.5)
    _fish_in(d, mask, fx, fy, 18, flip=1, col=(20, 44, 100))
    _fish_in(d, mask, fx + 14, fy + 12, 12, flip=1, col=(20, 44, 100))
    cx_, cy_ = m.at(0.45 - 3.0 * 0.75 * math.sin(a), -1.9, 3.0 * 0.75 * math.cos(a) * 24.5)
    _crack(d, mask, [(cx_, cy_), (cx_ + 6, cy_ + 5), (cx_ + 4, cy_ + 12), (cx_ + 12, cy_ + 18)])
    _cap(d, [m.at(0.25 - 3.0 * f * math.sin(a), -2.35 + 2.7 * i / 3.0, 3.0 * f * math.cos(a) * 24.5) for i, f in enumerate(tops)],
         lift=0.5, w=3.2)
    _shards(d, *m.at(0.4, 0.2), ((-6, 6, 18, -2), (8, 5, 12, 2)))


@landmark("ice_jumble", size=(130, 130), anchor=(62, 112), cells=rect(2, 2))
def ice_jumble(d, g, m):
    """Slabs of the bay's ice the berg threw up as it heaved, fallen across each other, shards stood up round
    them."""
    pool(d, *[v + o for (v, o) in zip(m.at(-0.5, -0.5), (4, 3))], 42, 18, 60)
    faces = _ice(d, m, _tilted(-1.4, 0.35, -1.2, 0.35, 2.4, 30, [0.8, 1.0, 0.7]), lw=1.3, palette=SLAB_TONES)
    _cap(d, [m.at(-1.4 + 0.875 * i, -1.2 - 2.4 * f * math.sin(math.radians(30)) + 0.17, 2.4 * f * math.cos(math.radians(30)) * 24.5)
             for i, f in enumerate([0.8, 1.0, 0.7])], lift=0.5, w=2.8)
    tip = [(-1.35, 0.4, 0), (0.35, 0.4, 0), (-1.35, 0.05, 0), (0.35, 0.05, 0), (-1.3, -0.7, 52), (0.3, -0.75, 46), (-1.3, -0.45, 58), (0.3, -0.5, 52)]
    faces2 = _ice(d, m, tip, lw=1.3, palette=SLAB_TONES)
    mask = mask_of(d, [p for (p, _, _) in faces2])
    for (a, w) in ((0.35, 1.6), (0.6, 2.2)):
        pts = [m.at(-1.35 + 1.7 * i / 4.0, 0.4 - 1.1 * a, 56 * a) for i in range(5)]
        clip_to(d, mask, lambda l, pts=pts, w=w: l.line(pts, fill=ICE_SHADE + (150,), width=w))
    cx_, cy_ = m.at(-0.6, 0.4 - 1.1 * 0.7, 56 * 0.7)
    _crack(d, mask, [(cx_ - 2, cy_ - 4), (cx_ + 3, cy_ + 4), (cx_ - 1, cy_ + 11), (cx_ + 4, cy_ + 18)])
    _shards(d, *m.at(0.35, 0.3), ((-12, 6, 22, -3), (8, 5, 14, 3)))


# -- The Frostfall ---------------------------------------------------------------------------------------

ROCK_LIT = (150, 146, 172)
ROCK_TONES = tones(ROCK_LIT, ROCK, ROCK_DARK, hi=0.5, lo=0.1)


def _rock(d, m, pts, lw=1.5, snow=0.8):
    """A mass of the crags' dark rock, the hull of `pts`, snow lying on whatever of it faces straight up; each tone's
    faces finished as one: a rim of light along the upper left of what is lit, the foot of what faces us sunk in
    shade, a cold bounce of the snow's light along the foot of what is turned away."""
    t = (lambda k: SNOW if k >= snow else ROCK_TONES(k))
    faces = solid(d, m, pts, hull(pts), t, lw=lw, line=ink(ROCK_DARK))
    lit_ = [p for (p, k, _) in faces if 0.5 <= k < snow and len(p.pts) > 2]
    mid = [p for (p, k, _) in faces if 0.1 <= k < 0.5 and len(p.pts) > 2]
    dark = [p for (p, k, _) in faces if k < 0.1 and len(p.pts) > 2]
    snowy = [p for (p, k, _) in faces if k >= snow and len(p.pts) > 2]
    if lit_:
        band(d, mask_of(d, lit_), (-0.6, -0.8), 2.0, (196, 194, 220, 255))
    if mid:
        band(d, mask_of(d, mid), (0.0, 1.0), 14.0, ROCK_DARK + (110,))
        band(d, mask_of(d, mid), (-0.6, -0.8), 1.4, ROCK_LIT + (255,))
    if dark:
        band(d, mask_of(d, dark), (0.0, 1.0), 3.0, (150, 160, 196, 200))
    if snowy:
        band(d, mask_of(d, snowy), (0.0, 1.0), 2.4, SNOW_SHADE + (255,))
    return faces


def _crag(x0, x1, y0, y1, tops, seed, h_lo=0.0):
    """The points of a crag standing on the cells from (x0, y0) to (x1, y1): its foot's corners and a few
    along its sides, steep shoulders a little in from them, and a broken top at about the heights `tops` (a
    point each, spread over it), where the snow lies."""
    pts = [(x0, y0, h_lo), (x1, y0, h_lo), (x1, y1, h_lo), (x0, y1, h_lo),
           ((x0 + x1) / 2, y0, h_lo), ((x0 + x1) / 2, y1, h_lo), (x0, (y0 + y1) / 2, h_lo), (x1, (y0 + y1) / 2, h_lo)]
    top = max(tops)
    for (fx, fy) in ((0.08, 0.1), (0.5, 0.04), (0.92, 0.12), (0.95, 0.5), (0.9, 0.92), (0.5, 0.96), (0.1, 0.9), (0.04, 0.5)):
        k = 0.72 + 0.2 * _h(seed, fx * 7 + fy * 3)
        pts.append((x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy, top * k))
    for i, h in enumerate(tops):
        u, v = _h(seed, i), _h(i, seed + 2.3)
        pts.append((x0 + 0.2 * (x1 - x0) + 0.6 * (x1 - x0) * u, y0 + 0.2 * (y1 - y0) + 0.6 * (y1 - y0) * v, h))
    return pts


# The cirque stands on an L of cells, its corner at the anchor (the far corner, up the screen), one arm along
# +x and one along +y, the frozen fall hanging in the corner between them and its heap on the floor there
FALL_ARM = 6
FALL_CELLS = ([(x, y) for x in range(-1, FALL_ARM + 1) for y in (-1, 0)] + [(x, y) for x in (-1, 0) for y in range(1, FALL_ARM + 1)]
              + [(1, 1), (2, 1), (1, 2)])


@landmark("frostfall", size=(380, 460), anchor=(190, 360), cells=FALL_CELLS,
          glow=dict(period=4200, lo=0.25, hi=1.0),
          lights=[dict(x=0, y=-120, w=220, rgb=(0.6, 0.95, 1.0), a=0.3, mode="pulse")],
          emit=[dict(x=0, y=-10, sx=40, sy=10, kind="mist", rate=4, rgb=(0.86, 0.95, 1.0)),
                dict(x=0, y=-150, sx=60, sy=90, kind="motes", rate=3, rgb=(0.8, 0.97, 1.0))])
def frostfall(d, g, m):
    """A waterfall frozen as it fell: a curtain of blue ice many characters tall hanging in the corner of a
    cirque of dark rock, fluted as the water fell, icicles fringing its lip, the pile of it at its foot where
    the plunge pool froze, and light inside it."""
    A = FALL_ARM
    pool(d, *[v + o for (v, o) in zip(m.at(1.6, 1.6), (4, 2))], 70, 30, 60)
    # the cirque's rock in two tiers: a broad one along both arms, and on it a narrower one set back, tallest
    # in the corner, the snow lying on the ledges between them
    lower = [(_crag(-1.5, 0.5, -1.5, 0.5, [150, 142, 146], 1.0), 0, -1.5, -1.5),
             (_crag(0.5, 3.6, -1.5, 0.5, [132, 140, 126], 2.0), 1, 0.5, -1.5), (_crag(-1.5, 0.5, 0.5, 3.6, [128, 136, 122], 3.0), 1, -1.5, 0.5),
             (_crag(3.6, A + 0.5, -1.5, 0.5, [104, 92, 98], 4.0), 2, 3.6, -1.5), (_crag(-1.5, 0.5, 3.6, A + 0.5, [98, 88, 94], 5.0), 2, -1.5, 3.6)]
    upper = [(_crag(-1.5, 0.3, -1.5, 0.3, [292, 276, 284], 6.0, h_lo=100), 0),
             (_crag(0.3, 3.0, -1.5, -0.1, [250, 258, 240], 7.0, h_lo=90), 1), (_crag(-1.5, -0.1, 0.3, 3.0, [246, 254, 236], 8.0, h_lo=90), 1),
             (_crag(3.0, 5.2, -1.5, -0.3, [178, 166, 172], 9.0, h_lo=70), 2), (_crag(-1.5, -0.3, 3.0, 5.0, [170, 160, 166], 10.0, h_lo=70), 2)]
    for (pts, _, _, _) in sorted(lower, key=lambda t: t[1]):
        faces = _rock(d, m, pts)
    for (pts, _) in sorted(upper, key=lambda t: t[1]):
        faces = _rock(d, m, pts)
        mask = mask_of(d, [p for (p, _, _) in faces])
        hi = max(h for (_, _, h) in pts)
        for f in (0.45, 0.7):
            xs_ = [x for (x, _, _) in pts]
            ys_ = [y for (_, y, _) in pts]
            band = [m.at(max(xs_) + 0.02, min(ys_) + (max(ys_) - min(ys_)) * t, hi * f + 6 * math.sin(t * 9)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
            band2 = [m.at(min(xs_) + (max(xs_) - min(xs_)) * t, max(ys_) + 0.02, hi * f + 6 * math.sin(t * 7)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
            for b_ in (band, band2):
                clip_to(d, mask, lambda l, b_=b_: l.line(b_, fill=mix(ink(ROCK_DARK), ROCK_DARK, 0.5) + (200,), width=1.2))
    # the fall: hung from the lip in the corner and along both arms, down to the floor, where it heaps
    lip = [m.at(3.5, 0.55, 226), m.at(2.4, 0.55, 234), m.at(1.3, 0.55, 230), m.at(0.55, 0.55, 238), m.at(0.55, 1.3, 228),
           m.at(0.55, 2.4, 232), m.at(0.55, 3.5, 222)]
    foot = [m.at(0.55, 4.4, 0), m.at(1.5, 3.4, 0), m.at(2.6, 2.6, 0), m.at(3.4, 1.5, 0), m.at(4.4, 0.55, 0)]
    curtain = Poly(lip + foot)
    curtain.draw(d, fill=ICE)
    xs = sorted([lip[0][0], lip[-1][0]])
    width = xs[1] - xs[0]

    def along(pts, x):
        pts = sorted(pts)
        for i in range(len(pts) - 1):
            (ax_, ay_), (bx_, by_) = pts[i], pts[i + 1]
            if ax_ <= x <= bx_:
                return ay_ + (by_ - ay_) * (x - ax_) / ((bx_ - ax_) or 1)
        return pts[0][1] if x < pts[0][0] else pts[-1][1]
    # its flutes, where the water ran thickest: each a column lit on its left, in shade on its right, some
    # reaching the floor, some ending in a point in the air
    n = 9
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    flutes = []
    for i in order:
        x = xs[0] + width * (i + 0.5) / n + 4 * (_h(i, 1.3) - 0.5)
        top, floor = along(lip, x) + 2, along(foot, x) - 4
        short = _h(i, 6.6) < 0.3
        bot = top + (floor - top) * (0.62 + 0.15 * _h(i, 3.3)) if short else floor
        w = width / n * (0.55 + 0.55 * _h(i, 4.4))
        sway = 4 * math.sin(i * 1.9)
        pts = [(x + sway * t * (1 - t) * 4, top + (bot - top) * t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
        flutes.append((x, top, bot, w))
        ends = [w * 0.6, w * 0.7, w * 0.62, w * 0.5, w * 0.12] if short else [w * 0.55, w * 0.66, w * 0.6, w * 0.74, w * 0.9]
        shape = Limb(pts, ends, cap=not short, cap0=True)
        cel(d, shape, ICE_PALE, sh=(w * 0.5, 0.0), tone=ICE, lw=0.9, line_color=mix(ink(ICE), ICE, 0.35))
        d.line([(x - w * 0.2, top + 10), (x - w * 0.22, bot - (4 if short else 14))], fill=ICE_LIT, width=1.2)
    # the deep blue where the curtain hangs off the rock, between the flutes
    clipped(d, curtain, lambda l: [l.line([(x + w * 0.64, top + 6), (x + w * 0.66, bot - 20)], fill=ICE_SHADE, width=2.4)
                                   for (x, top, bot, w) in flutes if bot - top > 60])
    curtain.draw(d, fill=None, outline=ink(ICE_SHADE), width=1.4)
    # its heap: the plunge pool frozen up into lumps of ice at its foot
    _splash(d, m, 1.5, 1.5, 1.45, 30, 4.0)
    # icicles fringing its lip, and snow along it
    for i in range(14):
        t = (i + 0.5) / 14
        x = xs[0] + width * t
        y = along(lip, x)
        _icicle(d, x, y - 1, 10 + 22 * _h(i, 9.1), w=2.4 + 1.2 * _h(i, 2.2))
    _snow_on(d, lip, [3.0, 4.0, 4.4, 5.0, 4.4, 4.0, 3.0], lift=3.0)
    # lit: the cold light inside it, down each flute, brightest at its foot
    for (x, top, bot, w) in flutes:
        g.line([(x, top + 20), (x + 1, bot - 24)], fill=COLD + (150,), width=w * 0.35)
        glow_dot(g, x, bot - 20, w * 0.9, COLD)
    hx, hy = m.at(1.5, 1.5, 24)
    glow_dot(g, hx, hy, 48, (120, 220, 255), COLD_CORE)


def _splash(d, m, cx, cy, r, h, seed):
    """Frozen splash heaped on the floor about (cx, cy), `r` cells round and `h` high: lumps of ice, the near
    ones over the far, lit on their left."""
    lumps = []
    for i in range(9):
        a = math.radians(i * 40 + 30 * _h(seed, i))
        k = 0.25 + 0.55 * _h(i, seed + 1.1)
        lumps.append((cx + r * k * math.cos(a), cy + r * k * math.sin(a), 0.4 + 0.6 * (1 - k)))
    lumps.sort(key=lambda t: t[0] + t[1])
    for (x, y, f) in lumps:
        bx, by = m.at(x, y)
        rx, ry = r * 13 * (0.55 + 0.4 * f), h * f
        cel(d, Poly(arc_pts(bx, by, rx, ry, 180, 360, 12) + arc_pts(bx, by, rx, rx * 0.42, 0, 180, 10)), ICE_PALE, sh=(rx * 0.35, 0.0),
            tone=ICE, lw=1.0, line_color=ink(ICE))


def _column(d, m, cx, cy, h, w, seed, lean=0.0):
    """A column of ice standing free where an icicle met the floor, as the fall's flutes are: a bundle of
    them grown into one, broadest at its foot where the splash froze, rounded at its top with a drip on it,
    lit on its left and in shade on its right."""
    bx, by = m.at(cx, cy)
    n = 3
    for i in sorted(range(n), key=lambda i: -abs(i - 1)):
        dx = (i - 1) * w * 0.42
        hh = h * (1.0 if i == 1 else 0.72 + 0.12 * _h(seed, i))
        ww = w * (0.5 if i == 1 else 0.36)
        top = (bx + dx * 0.6 + lean, by - hh)
        pts = [(bx + dx, by), (bx + dx * 0.9 + lean * 0.3, by - hh * 0.35), (bx + dx * 0.75 + lean * 0.7, by - hh * 0.7), top]
        widths = [ww * 1.35, ww * 1.0, ww * 0.86, ww * 0.62]
        shape = Limb(pts, widths, cap=True, cap0=True)

        def lay(L, shape=shape, dx=dx, ww=ww, top=top, hh=hh):
            cel(L, shape, ICE, sh=(ww * 0.7, 0.0), tone=ICE_SHADE, hi=(ww * 0.45, 0.0), hi_tone=ICE_PALE, line=False)
            # the deep blue down its core, a white gleam down its lit side, bubbles risen in it
            clipped(L, shape, lambda Q: Q.line([(bx + dx + ww * 0.25, by - 4), (top[0] + ww * 0.18, top[1] + ww * 1.6)], fill=ICE_DEEP + (150,),
                                               width=ww * 0.5))
            L.line([(bx + dx - ww * 0.4, by - 6), (top[0] - ww * 0.28, top[1] + ww)], fill=(250, 254, 255), width=1.8)
            L.line([(bx + dx + ww * 0.62, by - 10), (top[0] + ww * 0.34, top[1] + ww * 2)], fill=ICE_SHADE, width=1.4)
            for j in range(4):
                t = 0.2 + 0.18 * j
                Ell(bx + dx + ww * (0.1 * (j % 2)), by - hh * t, 0.9 + 0.3 * (j % 2), 0.9 + 0.3 * (j % 2)).draw(L, fill=None, outline=ICE_LIT,
                                                                                                                  width=0.5)
            Ell(top[0] - ww * 0.25, top[1] + ww * 0.6, ww * 0.22, ww * 0.3).draw(L, fill=(255, 255, 255))
        done(d, lay, rim=0, deep=0, lw=1.3, line=ink(ICE))
    _splash(d, m, cx, cy, w / 26.0, 12, seed + 3)
    return bx, by


@landmark("ice_column", size=(130, 230), anchor=(64, 210), cells=rect(2, 2),
          glow=dict(period=3600, lo=0.2, hi=0.9))
def ice_column(d, g, m):
    """Columns of ice standing free on the frozen pool before the fall, where its icicles met the floor: one
    four people tall, two lesser beside it, the cold light in them."""
    pool(d, *[v + o for (v, o) in zip(m.at(-0.5, -0.5), (4, 3))], 40, 17, 60)
    for (x, y, h, w, seed, lean) in ((-0.8, -0.75, 176, 30, 2.0, 2), (-1.0, 0.1, 108, 20, 1.0, -2), (0.1, -0.6, 128, 22, 3.0, 3)):
        bx, by = _column(d, m, x, y, h, w, seed, lean)
        g.line([(bx, by - 14), (bx + lean * 0.6, by - h * 0.7)], fill=COLD + (120,), width=w * 0.22)
        glow_dot(g, bx, by - 16, w * 0.8, COLD)


@landmark("ice_column_lone", size=(90, 170), anchor=(44, 152), cells=rect(1, 1),
          glow=dict(period=2900, lo=0.2, hi=0.9))
def ice_column_lone(d, g, m):
    """...and one standing alone, three people tall."""
    pool(d, *[v + o for (v, o) in zip(m.at(0, 0), (3, 2))], 22, 10, 60)
    bx, by = _column(d, m, 0.0, 0.0, 136, 22, 7.0, -2)
    g.line([(bx, by - 14), (bx - 1, by - 96)], fill=COLD + (120,), width=5)
    glow_dot(g, bx, by - 16, 16, COLD)
