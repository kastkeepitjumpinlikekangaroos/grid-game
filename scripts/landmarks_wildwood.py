"""The Wildwood's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Elder Oak, the one colossal
tree of the world, in the old wood, with a lit doorway in its roots and lanterns hung in its boughs; and the
Fairy Ring, toadstools as tall as houses in a ring on the downs, their gills lit from beneath. The Wildwood is
bright, green and shaded in its woods: the oak is carried by its size and the warm light at its foot, the ring
by its reds against the grass and the light under its caps. The oak's picture is too big to carry a glow
(a texture as large again): its lit doorway is a landmark of its own (`elder_door`), standing before it."""

import math

from generate_landmarks import RRect, done, finish  # noqa: E402
from generate_landmarks import (Ell, Limb, Poly, arc_pts, bez, blob, cel, clip_to, clipped, glow_dot, glow_shape, ink,  # noqa: F401
                                landmark, lit, mask_of, mix, over, pool, rect, shade, stroke, HW, HH)

BARK = (128, 96, 70)
BARK_LIT = (160, 124, 88)
BARK_DARK = (90, 64, 52)
MOSS = (112, 154, 70)
MOSS_LIT = (150, 190, 92)
LEAF = (92, 156, 70)          # the oak's leaves: a deep summer green
LEAF_LIT = (138, 196, 88)
LEAF_DARK = (58, 112, 66)
LEAF_DEEP = (40, 82, 60)      # the inside of its crown
LAMP = (255, 214, 120)        # a lantern's light
LAMP_CORE = (255, 246, 210)
WARM = (255, 188, 92)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _clump(d, cx, cy, rx, ry, col, seed, n=7, sh=(5.0, 5.0), lw=1.4):
    """A clump of leaves: a cluster of rounds made one mass, lit on its upper left, a hard shade under it."""
    shapes = [Ell(cx, cy, rx * 0.72, ry * 0.72)]
    for i in range(n):
        a = math.radians(i * 360.0 / n + 25 * _h(seed, i))
        k = 0.55 + 0.3 * _h(i, seed + 1.3)
        shapes.append(Ell(cx + rx * k * math.cos(a), cy + ry * k * math.sin(a) * 0.9, rx * (0.36 + 0.14 * _h(seed + 2, i)),
                          ry * (0.4 + 0.16 * _h(i, seed + 3))))
    blob(d, shapes, col, sh=sh, tone=shade(col, 1.2), lw=lw, line_color=ink(col))
    # leaves lit along its top
    for i in range(3):
        a = math.radians(200 + i * 40 + 20 * _h(seed, i + 9))
        x, y = cx + rx * 0.62 * math.cos(a), cy + ry * 0.6 * math.sin(a)
        Ell(x, y, rx * 0.16, ry * 0.12).draw(d, fill=lit(col, 0.9))


def _lantern(d, x, y, drop):
    """A lantern hung on a cord `drop` long from a bough at (x, y): a frame of dark wood, its panes lit."""
    d.line([(x, y), (x + 0.5, y + drop)], fill=(70, 50, 40), width=0.9)
    lx, ly = x + 0.5, y + drop
    cel(d, Poly([(lx - 4.5, ly + 2), (lx + 4.5, ly + 2), (lx + 5.5, ly + 9), (lx + 4.5, ly + 15), (lx - 4.5, ly + 15), (lx - 5.5, ly + 9)]),
        LAMP, sh=(1.4, 0.0), tone=WARM, lw=1.0, line_color=(96, 58, 36))
    d.line([(lx - 6, ly + 2), (lx + 6, ly + 2)], fill=(80, 52, 38), width=1.6)
    d.line([(lx - 5, ly + 15), (lx + 5, ly + 15)], fill=(80, 52, 38), width=1.6)
    d.line([(lx, ly + 3), (lx, ly + 14)], fill=(150, 96, 54), width=0.7)
    Ell(lx, ly + 8.5, 1.8, 2.2).draw(d, fill=LAMP_CORE)


# -- The Elder Oak ---------------------------------------------------------------------------------------

OAK_N = 4        # its trunk stands on a square of cells this many across
TRUNK_V = 0.6    # its trunk's height, of what it was first drawn at: it forks under the crown, low, and spreads


class _At:
    """`Mark.at`'s projection, about an anchor at (ax, ay) of a picture."""

    def __init__(self, ax=0.0, ay=0.0):
        self.ax, self.ay = ax, ay

    def at(self, x, y, h=0.0):
        return (self.ax + (x - y) * HW, self.ay + (x + y) * HH - h)


def _fitted(kind, size, anchor, pad=6, **kw):
    """`landmark`, its picture cut down to what its function draws and `pad` units round it: the function is drawn
    once, small, about a provisional anchor in a picture of a provisional size, to find out where it draws."""
    def deco(fn):
        from PIL import Image, ImageDraw
        from generate_landmarks import MarkDraw
        s = 0.5
        layers = []

        def layer():
            im = Image.new("RGBA", (int(size[0] * s), int(size[1] * s)), (0, 0, 0, 0))
            layers.append(im)
            return MarkDraw(ImageDraw.Draw(im), s, im)
        d = layer()
        g = layer() if kw.get("glow") else None
        fn(d, g, _At(*anchor))
        boxes = [b for b in (im.getchannel("A").getbbox() for im in layers) if b]
        x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
        x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
        assert x0 > 0 and y0 > 0 and x1 < size[0] * s and y1 < size[1] * s, f"{kind}: draws past its provisional picture"
        x0, y0, x1, y1 = x0 / s - pad, y0 / s - pad, x1 / s + pad, y1 / s + pad
        w, h = int(math.ceil(x1 - x0)), int(math.ceil(y1 - y0))
        return landmark(kind, size=(w + w % 2, h + h % 2), anchor=(int(round(anchor[0] - x0)), int(round(anchor[1] - y0))),
                        **kw)(fn)
    return deco


# Its crown, in the round: each clump of leaves over a point of the ground (dx, dy cells from the trunk's middle) and
# h units up, rx by ry across on the screen. Spread wide and low rather than tall, so it is in sight from where people
# come at it: two great arms sweeping down either side of the trunk, one out over the way to the door (+x) and one over
# the pool (+y), the crown's back behind and over the trunk, and nothing in front of the trunk, whose door is there.
CROWN = (
    # its back, behind the trunk
    (-6, -6, 206, 120, 62), (-10, 0, 196, 92, 54), (0, -10, 196, 92, 54), (-7, -1, 226, 104, 58), (-1, -7, 226, 104, 58),
    (-4, -4, 256, 112, 62),
    # over the trunk's fork and either side of it
    (-2, 0, 244, 100, 56), (0, -2, 244, 100, 56), (-4, 3, 222, 86, 50), (3, -4, 222, 86, 50),
    # the arm over the way: leaves along the top of the limb, the limb and its lanterns seen under them
    (4.2, -0.6, 222, 74, 40), (7.6, 1.2, 224, 72, 40), (10.6, -0.4, 214, 68, 38), (13.6, 1.4, 198, 60, 34),
    # the arm over the pool
    (-0.6, 4.2, 222, 74, 40), (1.2, 7.6, 222, 70, 40), (-0.4, 10.6, 210, 64, 36),
    # out to either side, across the screen
    (-6, 5.5, 214, 78, 44), (-9.5, 8, 196, 70, 40), (5.5, -6, 214, 78, 44), (8, -9.5, 196, 70, 40),
    # its top, in the sun
    (-2, -2, 274, 92, 48), (2, -5, 256, 74, 42), (-5, 2, 256, 74, 42), (6, -2.5, 240, 54, 32), (-2.5, 6, 238, 54, 32),
    # leaves hanging over its fork, in front
    (0.8, 0.8, 214, 78, 40),
)
# its limbs: from the fork, each a curve through the ground under it and how high it is (dx, dy, h), how thick it is at the
# fork, and whether it goes back into the crown (drawn behind the trunk)
LIMBS = (
    (((-0.5, -0.5, 150), (-5, -1, 184), (-10, 0, 186)), 18, True),
    (((-0.5, -0.5, 150), (-1, -5, 184), (0, -10, 186)), 18, True),
    (((-0.6, -0.6, 156), (-2.5, -2.5, 210), (-4, -4, 240)), 17, True),
    (((0.8, 0.2, 140), (6, 0.6, 178), (11, 0.8, 170), (15, 1.0, 154)), 26, False),
    (((0.2, 0.8, 140), (0.4, 5.5, 178), (0.5, 9, 172), (0.4, 11.8, 160)), 24, False),
    (((0.5, -0.4, 150), (3, -4, 204)), 15, False),
    (((-0.4, 0.5, 150), (-4, 3, 204)), 15, False),
    (((-0.6, 0.3, 146), (-4.5, 4, 204), (-9.8, 8.2, 172)), 18, False),
    (((0.3, -0.6, 146), (4, -4.5, 204), (8.2, -9.8, 172)), 18, False),
)
# lanterns hung from the two arms, where they are seen: (dx, dy) of the point on the limb, how far it hangs
LANTERNS = ((4.5, 0.48, 34), (8.6, 0.7, 30), (12.6, 0.88, 24), (0.42, 4.6, 30), (0.5, 8.2, 26), (0.45, 10.8, 22))


def _limb_h(pts, dx, dy):
    """How high the limb running through `pts` is over the ground point nearest (dx, dy) along it."""
    best = None
    for i in range(len(pts) - 1):
        (x0, y0, h0), (x1, y1, h1) = pts[i], pts[i + 1]
        for k in range(21):
            t = k / 20.0
            x, y, h = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h0 + (h1 - h0) * t
            dd = (x - dx) ** 2 + (y - dy) ** 2
            if best is None or dd < best[0]:
                best = (dd, h)
    return best[1]


def _lantern_h(dx, dy):
    """How high the arm a lantern at (dx, dy) hangs from is over it."""
    def near(pts):
        return min((x - dx) ** 2 + (y - dy) ** 2 for (x, y, _) in pts)
    arms = [p for (p, _, back) in LIMBS if not back and abs(p[-1][0]) + abs(p[-1][1]) > 8]
    return _limb_h(min(arms, key=near), dx, dy)


_OC = -(OAK_N - 1) / 2.0
_OM = _At()
_OAK_LIGHTS = [_OM.at(_OC + dx, _OC + dy) for (dx, dy, _) in LANTERNS]


@_fitted("elder_oak", size=(1100, 700), anchor=(550, 580), cells=rect(OAK_N, OAK_N),
         lights=[dict(x=round(x), y=round(y), w=90, rgb=(1.0, 0.8, 0.45), a=0.35, mode="flicker") for (x, y) in _OAK_LIGHTS],
         emit=[dict(x=150, y=-150, sx=120, sy=40, kind="motes", rate=3, rgb=(1.0, 0.92, 0.6)),
               dict(x=-130, y=-160, sx=100, sy=40, kind="motes", rate=2, rgb=(1.0, 0.92, 0.6)),
               dict(x=0, y=-300, sx=240, sy=60, kind="petals", rate=2, rgb=(0.62, 0.8, 0.32))])
def elder_oak(d, g, m):
    """The Elder Oak: one colossal tree, its trunk four cells across on a flare of roots gone into the ground, moss up
    its lit side, forking low into limbs as thick as a man that spread its crown wide over the clearing: an arm of it
    reaching out over the way to its door and another over the pool, sweeping down either side of the trunk, the crown's
    back high behind it, and lanterns hung along both arms where somebody keeps them lit. The doorway in its roots is
    `elder_door`'s."""
    c = _OC
    bx, by = m.at(c, c)
    V = TRUNK_V
    pool(d, bx + 8, by + 6, 70, 32, 80)

    def at3(dx, dy, h):
        return m.at(c + dx, c + dy, h)

    def depth(dx, dy, h):
        return (dx + dy) * 24.5 + 0.816 * h

    def limb(pts, w, col=BARK):
        def mid(p, q_, lift=0.0):
            return tuple((a + b) / 2 for (a, b) in zip(p, q_))[:2] + ((p[2] + q_[2]) / 2 + lift,)
        if len(pts) == 2:
            q = bez(at3(*pts[0]), at3(*mid(pts[0], pts[1], 14)), at3(*pts[1]), n=6)
        elif len(pts) == 3:
            q = bez(at3(*pts[0]), at3(*pts[1]), at3(*pts[2]), n=8)
        else:
            m12 = mid(pts[1], pts[2])
            q = bez(at3(*pts[0]), at3(*pts[1]), at3(*m12), n=6) + bez(at3(*m12), at3(*pts[2]), at3(*pts[3]), n=6)[1:]
        n = len(q)
        widths = [w * (1.0 - 0.72 * i / (n - 1)) for i in range(n)]
        cel(d, Limb(q, widths, cap=True), col, sh=(3.0, 3.0), tone=BARK_DARK, lw=1.5)
        # its bark: a line along its top, lit
        d.line([(x, y - wd * 0.55) for ((x, y), wd) in zip(q[1:-1], widths[1:-1])], fill=BARK_LIT, width=1.4)

    def clump(dx, dy, h, rx, ry, seed):
        dep = depth(dx, dy, h)
        if h >= 245:
            col = LEAF_LIT
        elif dep < -40:
            col = LEAF_DARK
        else:
            col = LEAF
        done(d, lambda L: _clump(L, *at3(dx, dy, h), rx, ry, col, seed, n=8, sh=(rx * 0.08, ry * 0.12), lw=1.5), rim=1.8, rim_k=0.7, deep=0,
             lw=0)
    trunk_depth = depth(1.4, 1.4, 80)
    order = sorted(range(len(CROWN)), key=lambda i: depth(*CROWN[i][:3]))
    back = [i for i in order if depth(*CROWN[i][:3]) < trunk_depth]
    front = [i for i in order if depth(*CROWN[i][:3]) >= trunk_depth]
    # the crown's dark inside, behind everything
    blob(d, [Ell(*at3(-4, -4, 210), 230, 92), Ell(*at3(-8, 1, 180), 110, 70), Ell(*at3(1, -8, 180), 110, 70),
             Ell(*at3(-1, 6, 170), 90, 56), Ell(*at3(7, -1, 176), 96, 56)],
         LEAF_DEEP, sh=None, lw=1.6, line_color=ink(LEAF_DEEP))
    # the limbs going back into the crown, and the crown behind the trunk
    for (pts, w, behind) in LIMBS:
        if behind:
            limb(pts, w, BARK_DARK)
    for i in back:
        clump(*CROWN[i], 11.0 + i)
    # the trunk: broad on its roots, a waist, forking into its limbs
    def at(x, y):
        return (bx + x, by + y * V)

    def P(pts):
        return Poly([at(x, y) for (x, y) in pts])
    trunk = P([(-84, -4), (-72, -40), (-62, -100), (-58, -160), (-64, -206), (-86, -246), (-54, -238), (-26, -266), (4, -276), (30, -262),
               (62, -244), (88, -248), (62, -206), (54, -150), (58, -92), (72, -38), (86, -4), (44, 8), (0, 12), (-44, 8)])
    lit_side = P([(-84, -4), (-72, -40), (-62, -100), (-58, -160), (-64, -206), (-86, -246), (-60, -240), (-42, -200), (-40, -150),
                  (-46, -96), (-56, -40), (-62, -2)])
    cel(d, trunk, BARK, sh=(16.0, 0.0), tone=BARK_DARK, lw=1.7, regions=[(lit_side, BARK_LIT)])
    k = mix(ink(BARK), BARK, 0.35)
    for i in range(8):
        x0 = -46 + i * 12 + 5 * _h(i, 2.0)
        d.line([at(x0, -4), at(x0 + 8, -60), at(x0 - 2, -120), at(x0 + 10, -180), at(x0 + 4, -226)], fill=k, width=1.0)
    for (ox, oy, r) in ((-18, -136, 10), (30, -196, 7), (12, -70, 6)):
        Ell(*at(ox, oy), r, r * 1.2).draw(d, fill=BARK_DARK, outline=ink(BARK), width=1.0)
        x_, y_ = at(ox, oy)
        Ell(x_ + 1, y_ + 1.5, r * 0.5, r * 0.62).draw(d, fill=(60, 42, 36))
    cel(d, P([(-82, -6), (-70, -44), (-60, -104), (-56, -160), (-48, -140), (-50, -96), (-58, -46), (-66, -6)]), MOSS, sh=None, lw=0.9)
    # its roots, flaring from the trunk into the ground, over its foot
    for i, ((x0, y0), (x1, y1), (x2, y2), w) in enumerate((((-60, -44), (-80, -10), (-84, 2), 20), ((-34, -26), (-44, 6), (-42, 20), 18),
                                                            ((-6, -22), (-4, 14), (-2, 30), 17), ((30, -26), (40, 6), (42, 20), 18),
                                                            ((56, -46), (80, -12), (84, 2), 20))):
        q = bez((bx + x0, by + y0), (bx + x1, by + y1), (bx + x2, by + y2), 6)
        cel(d, Limb(q, [w, w * 0.96, w * 0.88, w * 0.78, w * 0.66, w * 0.54, w * 0.44], cap=True, cap0=True), BARK if i < 3 else BARK_DARK,
            sh=(3.0, 2.0), tone=BARK_DARK, lw=1.4)
        d.line([(x, y - wd * 0.5) for ((x, y), wd) in zip(q[1:-1], [w * 0.96, w * 0.88, w * 0.78, w * 0.66, w * 0.54])],
               fill=BARK_LIT if i < 3 else BARK, width=1.4)
        if i < 2:
            cel(d, Limb([(x, y - w * 0.5) for (x, y) in q[:4]], [7, 6.5, 5.5, 4], cap=True, cap0=True), MOSS, sh=None, lw=0.8)
    # the limbs spreading from its fork: out over the way, out over the pool, and either side
    for (pts, w, behind) in LIMBS:
        if not behind:
            limb(pts, w)
    # the crown in front of the trunk's top, its arms, and its top, nearest last
    for i in front:
        clump(*CROWN[i], 11.0 + i)
    # lanterns hung along its arms
    for (dx, dy, drop) in LANTERNS:
        x_, y_ = at3(dx, dy, _lantern_h(dx, dy) - 6)
        _lantern(d, x_, y_, drop)


@landmark("elder_door", size=(120, 130), anchor=(64, 112), cells=[(0, 0), (0, -1)],
          glow=dict(period=2400, lo=0.55, hi=1.0),
          lights=[dict(x=-8, y=-34, w=130, rgb=(1.0, 0.78, 0.4), a=0.55, mode="flicker")],
          emit=[dict(x=-8, y=-30, sx=12, sy=10, kind="motes", rate=2, rgb=(1.0, 0.9, 0.55))])
def elder_door(d, g, m):
    """The doorway in the Elder Oak's roots, on the face of its trunk turned from the light: an arch of stones set
    between two of its roots, a round-topped door of planks painted green swung open on iron hinges, the warm light of
    somebody's hearth inside on a red rug and a chair, boots left on the step and a lantern hung by it."""
    x0, y0 = m.at(0.2, -0.5)
    # the roots either side of it, gnarled, their bark in ridges, moss on the lit one
    for (sx, lean) in ((-1, -1), (1, 1)):
        pts = [(x0 + sx * 34, y0 + 4), (x0 + sx * 30, y0 - 30), (x0 + sx * 20, y0 - 64), (x0 + sx * 6, y0 - 82)]
        ws = [16, 14, 11, 8]

        def root(L, pts=pts, ws=ws, sx=sx):
            cel(L, Limb(pts, ws, cap=True, cap0=True), BARK if sx < 0 else BARK_DARK, sh=(3.0, 2.0), tone=BARK_DARK, hi=(1.2, 0.6),
                hi_tone=BARK_LIT if sx < 0 else BARK, line=False)
            for f in (-0.45, 0.0, 0.4):
                L.line([(x + w * f, y + 2) for ((x, y), w) in zip(pts, ws)], fill=mix(ink(BARK), BARK_DARK, 0.5), width=0.8)
            if sx < 0:
                cel(L, Limb([(x - w * 0.5, y) for ((x, y), w) in zip(pts[1:], ws[1:])], [3.6, 3.0, 2.0], cap=True, cap0=True), MOSS,
                    sh=(0.0, -0.8), tone=MOSS_LIT, line=False)
        done(d, root, rim=0, deep=0, lw=1.5)

    # the arch of stones round the opening, dark inside, the light of the hearth in it
    def arch_(L):
        outer = Poly([(x0 - 25, y0 + 2)] + arc_pts(x0, y0 - 44, 25, 37, 180, 360, 16) + [(x0 + 25, y0 + 2)])
        cel(L, outer, (168, 160, 150), sh=(2.0, 0.0), tone=(130, 124, 120), line=False)
        for k in range(9):
            a = math.radians(180 + k * 22.5)
            L.line([(x0 + 22 * math.cos(a), y0 - 44 + 34 * math.sin(a)), (x0 + 25 * math.cos(a), y0 - 44 + 37 * math.sin(a))],
                   fill=(110, 104, 100), width=0.8)
        for yy in (-10, -24):
            L.line([(x0 - 25, y0 + yy), (x0 - 22, y0 + yy)], fill=(110, 104, 100), width=0.8)
            L.line([(x0 + 22, y0 + yy), (x0 + 25, y0 + yy)], fill=(110, 104, 100), width=0.8)
        arch = Poly([(x0 - 22, y0 + 2)] + arc_pts(x0, y0 - 44, 22, 34, 180, 360, 14) + [(x0 + 22, y0 + 2)])
        cel(L, arch, (70, 40, 30), sh=None, line=False)
        inner = Poly([(x0 - 16, y0 + 1)] + arc_pts(x0, y0 - 42, 16, 28, 180, 360, 12) + [(x0 + 16, y0 + 1)])
        inner.draw(L, fill=(255, 196, 108))
        Poly([(x0 - 10, y0 + 1)] + arc_pts(x0 - 2, y0 - 36, 9, 20, 180, 360, 10) + [(x0 + 7, y0 + 1)]).draw(L, fill=LAMP_CORE)
        # a red rug on the floor inside, the back of a chair by the fire
        Poly([(x0 - 12, y0 + 1), (x0 + 12, y0 + 1), (x0 + 8, y0 - 6), (x0 - 8, y0 - 6)]).draw(L, fill=(200, 70, 60))
        L.line([(x0 - 9, y0 - 3), (x0 + 9, y0 - 3)], fill=(240, 200, 100), width=0.8)
        cel(L, RRect(x0 + 4, y0 - 26, x0 + 11, y0 - 8, 2), (120, 70, 44), sh=None, line=False)
    done(d, arch_, rim=1.0, rim_k=0.5, deep=0, lw=1.4)
    # its door, round-topped, of planks, swung open against the arch's left, its hinges and its ring
    door = Poly([(x0 - 30, y0 + 4)] + arc_pts(x0 - 22, y0 - 38, 10, 30, 180, 360, 10) + [(x0 - 12, y0 + 6)])

    def door_(L):
        cel(L, door, (88, 150, 92), sh=(2.4, 0.0), tone=(60, 112, 72), hi=(0.8, 0), hi_tone=(126, 186, 120), line=False)
        for t in (0.3, 0.6):
            L.line([(x0 - 30 + 18 * t, y0 - 60 + 10 * t), (x0 - 30 + 18 * t, y0 + 4)], fill=(52, 96, 64), width=0.8)
        for yy in (-46, -14):
            L.line([(x0 - 30, y0 + yy), (x0 - 19, y0 + yy + 1)], fill=(60, 60, 70), width=1.6)
        Ell(x0 - 15, y0 - 24, 2.2, 2.2).draw(L, fill=None, outline=(236, 196, 90), width=1.0)
    done(d, door_, rim=0, deep=0, lw=1.2)
    # a step of root at its sill, boots left on it, and a lantern hung by it
    cel(d, Limb([(x0 - 26, y0 + 4), (x0, y0 + 8), (x0 + 26, y0 + 4)], [5, 6, 5], cap=True, cap0=True), BARK, sh=(1.0, 1.2), tone=BARK_DARK,
        hi=(0.5, 0.5), hi_tone=BARK_LIT, lw=1.2)
    for (u, k) in ((14, 0), (19, 1)):
        bx_, by_ = x0 + u, y0 + 4 - k

        def boot(L, bx_=bx_, by_=by_):
            cel(L, Poly([(bx_ - 2, by_), (bx_ - 2, by_ - 9), (bx_ + 1.6, by_ - 9), (bx_ + 1.8, by_ - 3), (bx_ + 4.6, by_ - 2), (bx_ + 4.6, by_)]),
                (110, 66, 40), sh=(1.0, 0.0), tone=(80, 48, 32), line=False)
            L.line([(bx_ - 2, by_ - 7.4), (bx_ + 1.6, by_ - 7.4)], fill=(150, 100, 60), width=0.8)
        done(d, boot, rim=0, deep=0, lw=0.9)
    _lantern(d, x0 + 30, y0 - 70, 16)
    # lit: the doorway, the window and the lantern
    inner = Poly([(x0 - 16, y0 + 1)] + arc_pts(x0, y0 - 42, 16, 28, 180, 360, 12) + [(x0 + 16, y0 + 1)])
    glow_shape(g, inner, (255, 190, 100), 200)
    glow_dot(g, x0, y0 - 30, 28, WARM, LAMP_CORE)
    glow_dot(g, x0 + 30.5, y0 - 45, 14, LAMP)


ROOT_SPAN = 3      # a root arch's feet are this many cells either side of the way under it


@landmark("elder_root", size=(200, 200), anchor=(100, 158), cells=[(0, ROOT_SPAN), (0, -ROOT_SPAN)],
          under=[(0, y) for y in range(-ROOT_SPAN + 1, ROOT_SPAN)])
def elder_root(d, g, m):
    """One of the Elder Oak's roots, come up out of the ground and gone down into it again across the way to
    its door: an arch of gnarled bark as high as two people, its ridges running along it, lit along its top and
    dark underneath, moss along its top hanging in drips, a knot with a rootlet hanging, ferns and toadstools at its
    feet. One stands on the cell either side of a way five wide."""
    for side in (-1, 1):
        fx, fy = m.at(0, side * ROOT_SPAN)
        pool(d, fx + 3, fy + 3, 20, 8, 74)
    prof = ((3.3, 0), (3.2, 30), (2.8, 62), (2.0, 88), (0.9, 102), (-0.3, 104), (-1.4, 96), (-2.3, 76), (-2.9, 46), (-3.2, 16), (-3.3, 0))
    pts = [m.at(0, y, z) for (y, z) in prof]
    widths = [12, 11, 10, 9, 8.5, 8.5, 9, 9.5, 10.5, 11.5, 12.5]
    nrm = []
    for i in range(len(pts)):
        (ax_, ay_), (bx_, by_) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        ln = math.hypot(bx_ - ax_, by_ - ay_) or 1.0
        nx, ny = (by_ - ay_) / ln, -(bx_ - ax_) / ln
        if ny > 0:
            nx, ny = -nx, -ny
        nrm.append((nx, ny))

    def root(L):
        body = Limb(pts, widths, cap=True, cap0=True)
        cel(L, body, BARK, sh=(2.6, 2.0), tone=BARK_DARK, line=False)
        # its underside in shade, its top lit
        clipped(L, body, lambda Q: Poly([(x - nx * w * 0.35, y - ny * w * 0.35) for ((x, y), (nx, ny), w) in zip(pts, nrm, widths)] +
                                        [(x - nx * w * 1.2, y - ny * w * 1.2) for ((x, y), (nx, ny), w) in zip(pts, nrm, widths)][::-1]).draw(
            Q, fill=BARK_DARK))
        clipped(L, body, lambda Q: Q.line([(x + nx * w * 0.5, y + ny * w * 0.5) for ((x, y), (nx, ny), w) in zip(pts, nrm, widths)],
                                          fill=BARK_LIT, width=3.0))
        # ridges of bark running along it
        for f in (0.15, -0.2):
            L.line([(x + nx * w * f, y + ny * w * f) for ((x, y), (nx, ny), w) in zip(pts, nrm, widths)], fill=mix(ink(BARK), BARK, 0.45),
                   width=0.9)
        # a knot, and a rootlet hanging from it
        kx, ky = pts[3]
        Ell(kx + 2, ky + 3, 4.4, 5.4).draw(L, fill=BARK_DARK, outline=ink(BARK), width=1.0)
        Ell(kx + 2.6, ky + 3.8, 2.0, 2.6).draw(L, fill=(60, 42, 36))
        L.line([(pts[6][0], pts[6][1] + 8), (pts[6][0] + 2, pts[6][1] + 24), (pts[6][0] - 1, pts[6][1] + 34)], fill=BARK_DARK, width=2.2)
    done(d, root, rim=0.8, rim_k=0.6, deep=0, lw=1.7)
    # moss along its top, hanging in drips
    top = [(x + nx * w * 0.62, y + ny * w * 0.62) for ((x, y), (nx, ny), w) in list(zip(pts, nrm, widths))[2:9]]

    def moss(L):
        cel(L, Limb(top, [3.2, 4.4, 5.2, 5.6, 5.2, 4.4, 3.2], cap=True, cap0=True), MOSS, sh=(0.0, -1.2), tone=MOSS_LIT, line=False)
        for (x, y) in top[1:6]:
            L.line([(x, y + 2), (x + 0.6, y + 9 + 4 * ((int(x) % 3)))], fill=MOSS, width=1.8)
        for (x, y) in top[1:6:2]:
            Ell(x - 1, y - 2, 2.0, 1.0).draw(L, fill=MOSS_LIT)
    done(d, moss, rim=0, deep=0, lw=1.0, line=ink(MOSS))
    # ferns and a toadstool at its feet
    for side in (-1, 1):
        fx, fy = m.at(0, side * ROOT_SPAN)
        for (a, ln) in ((-150, 18), (-110, 22), (-70, 20), (-30, 16)):
            r = math.radians(a)
            tip = (fx + ln * math.cos(r), fy + ln * math.sin(r) * 0.8)

            def frond(L, tip=tip, fx=fx, fy=fy):
                cel(L, Limb([(fx, fy), ((fx + tip[0]) / 2, (fy + tip[1]) / 2 - 3), tip], [2.8, 2.4, 0.6], cap=True), MOSS_LIT, sh=None,
                    line=False)
                L.line([(fx, fy), ((fx + tip[0]) / 2, (fy + tip[1]) / 2 - 3), tip], fill=MOSS, width=0.6)
            done(d, frond, rim=0, deep=0, lw=0.8, line=ink(MOSS))
        _toadstool(d, None, m, -0.3, side * ROOT_SPAN + 0.3 * side, 10, 11, 4.0 + side)



# -- The Fairy Ring --------------------------------------------------------------------------------------

CAP = (210, 54, 48)
CAP_DARK = (156, 32, 46)
CAP_LIT = (236, 96, 78)
SPOT = (250, 246, 236)
STEM = (238, 230, 212)
STEM_DARK = (200, 186, 172)
GILLS = (250, 226, 160)
FAIRY = (255, 234, 140)       # the light under their caps
FAIRY_PALE = (255, 252, 220)


def _toadstool(d, g, m, cx, cy, h, r, seed, lean=0.0, stem=None):
    """A toadstool standing at cell point (cx, cy), `h` units tall to its cap's crown and its cap `r` units
    across its rim: a stem with a skirt and a bulb at its foot, a red cap spotted white, and under its rim
    its gills, lit from beneath. `lean` units to the right at its top."""
    bx, by = m.at(cx, cy)
    sw = stem or r * 0.17
    rim_y = by - h + r * 0.6
    tx = bx + lean
    # the stem, bulbed at its foot, a skirt under the cap; lit down its left, a gleam on it, inked round whole
    stem_pts = [(bx, by - 2), (bx + lean * 0.3, by - (by - rim_y) * 0.4), (tx - lean * 0.05, rim_y + 4)]
    sy = rim_y + (by - rim_y) * 0.22
    sx = tx - lean * 0.2

    def stem(L):
        cel(L, Limb(stem_pts, [sw * 1.0, sw * 0.82, sw * 0.74], cap=False, cap0=False), STEM, sh=(sw * 0.6, 0.0), tone=STEM_DARK,
            hi=(sw * 0.22, 0.0), hi_tone=(255, 252, 244), line=False)
        cel(L, Ell(bx, by - sw * 0.3, sw * 1.0, sw * 0.42), STEM, sh=(sw * 0.45, sw * 0.16), tone=STEM_DARK, line=False)
        L.line([(x - sw * 0.5, y) for (x, y) in stem_pts[:2]], fill=STEM_DARK, width=max(0.6, sw * 0.06))
        skirt = Poly(arc_pts(sx, sy - 2, sw * 1.05, sw * 0.32, 180, 360, 8) + [(sx + sw * 1.25, sy + 9), (sx, sy + 12), (sx - sw * 1.25, sy + 9)])
        cel(L, skirt, STEM, sh=(sw * 0.35, 0.0), tone=STEM_DARK, line=False)
        L.line([(sx - sw * 1.2, sy + 9), (sx, sy + 11.4), (sx + sw * 1.2, sy + 9)], fill=STEM_DARK, width=max(0.6, sw * 0.05))
    done(d, stem, rim=0, deep=0, lw=1.3, line=(150, 120, 110))
    # the gills: the underside of the cap, seen under its rim, lit
    gills = Poly(arc_pts(tx, rim_y, r * 0.5, r * 0.16, 0, 180, 14) + arc_pts(tx, rim_y + 1, r * 0.46, r * 0.06, 180, 0, 10))
    cel(d, Poly(arc_pts(tx, rim_y, r * 0.5, r * 0.17, 0, 180, 14) + arc_pts(tx, rim_y - 2, r * 0.5, r * 0.08, 180, 0, 10)), GILLS,
        sh=None, lw=1.0, line_color=(190, 150, 90))
    k = (214, 178, 110)
    for i in range(1, 10):
        a = math.radians(10 + i * 16)
        d.line([(tx + r * 0.46 * math.cos(a), rim_y + r * 0.15 * math.sin(a)), (tx + r * 0.2 * math.cos(a), rim_y + r * 0.06 * math.sin(a))],
               fill=k, width=0.7)
    # the cap: a dome over its rim, spotted, lit on its upper left
    cap = Poly(arc_pts(tx, rim_y, r * 0.52, r * 0.62, 180, 360, 20) + arc_pts(tx, rim_y - 1, r * 0.52, r * 0.12, 0, 180, 12))
    capl = d.sub()
    cel(capl, cap, CAP, sh=(r * 0.12, r * 0.07), tone=CAP_DARK, line=False)
    clipped(capl, cap, lambda l: Ell(tx - r * 0.2, rim_y - r * 0.38, r * 0.26, r * 0.18).draw(l, fill=CAP_LIT))
    clipped(capl, cap, lambda l: Ell(tx - r * 0.24, rim_y - r * 0.44, r * 0.1, r * 0.06).draw(l, fill=(255, 214, 200)))
    clipped(capl, cap, lambda l: l.line(arc_pts(tx, rim_y - 1, r * 0.52, r * 0.12, 10, 170, 12), fill=CAP_DARK, width=max(1.0, r * 0.03)))
    spots = []
    for i in range(9):
        a = math.radians(190 + i * 19 + 12 * (_h(seed, i) - 0.5))
        f = 0.35 + 0.55 * _h(i, seed + 1.7)
        x, y = tx + r * 0.48 * f * math.cos(a), rim_y - r * 0.12 + r * 0.5 * f * math.sin(a) * 0.95
        sr = r * (0.035 + 0.04 * _h(seed + 3, i)) * (1.25 - f * 0.4)
        spots.append((x, y, sr))
    spots.append((tx - r * 0.05, rim_y - r * 0.5, r * 0.07))
    clipped(capl, cap, lambda l: [Ell(x, y, sr, sr * 0.72).draw(l, fill=SPOT) for (x, y, sr) in spots])
    clipped(capl, cap, lambda l: [Poly(arc_pts(x, y, sr, sr * 0.72, -20, 120, 6) + arc_pts(x - sr * 0.2, y - sr * 0.16, sr * 0.8, sr * 0.6, 120, -20, 6)).draw(
        l, fill=(226, 214, 214)) for (x, y, sr) in spots])
    finish(capl, rim=1.0, rim_k=0.5, deep=0, lw=1.6)
    d.merge(capl)
    # lit: its gills, the light falling down its stem, and a little round its foot
    if g is not None:
        glow_shape(g, gills, FAIRY, 230)
        glow_dot(g, tx, rim_y + r * 0.08, r * 0.24, FAIRY, FAIRY_PALE)
        g.line([(tx, rim_y + 10), (bx + lean * 0.2, by - 16)], fill=FAIRY + (60,), width=sw * 0.5)
    return tx, rim_y


def _fairy_door(d, g, x, y, k=1.0):
    """A tiny round-topped door at (x, y) in a toadstool's stem, a step before it and its light under it."""
    def lay(L):
        door = Poly([(x - 5 * k, y)] + arc_pts(x, y - 8 * k, 5 * k, 6 * k, 180, 360, 8) + [(x + 5 * k, y)])
        cel(L, door, (196, 92, 60), sh=(1.4 * k, 0.0), tone=(150, 64, 48), line=False)
        L.line([(x, y - 13 * k), (x, y)], fill=(130, 56, 44), width=0.7)
        Ell(x + 2.6 * k, y - 6 * k, 0.9 * k, 0.9 * k).draw(L, fill=(246, 204, 90))
        cel(L, Ell(x, y + 0.6, 6.6 * k, 1.8 * k), (176, 168, 156), sh=None, line=False)
    done(d, lay, rim=0, deep=0, lw=1.0)
    if g is not None:
        g.line([(x - 4 * k, y - 0.4), (x + 4 * k, y - 0.4)], fill=FAIRY + (220,), width=1.2)


def _toadstool_window(d, g, x, y, r):
    """A round window lit in a toadstool's stem at (x, y), `r` across, its cross of bars and a frame of bark."""
    def lay(L):
        Ell(x, y, r * 1.3, r * 1.3).draw(L, fill=(150, 100, 64))
        cel(L, Ell(x, y, r, r), LAMP, sh=None, line=False)
        L.line([(x - r, y), (x + r, y)], fill=(120, 74, 44), width=0.8)
        L.line([(x, y - r), (x, y + r)], fill=(120, 74, 44), width=0.8)
    done(d, lay, rim=0, deep=0, lw=0.9)
    if g is not None:
        glow_shape(g, Ell(x, y, r, r), LAMP, 230)
        glow_dot(g, x, y, r * 2.2, WARM)


@landmark("toadstool_great", size=(190, 236), anchor=(95, 214), cells=rect(2, 2),
          glow=dict(period=3000, lo=0.35, hi=1.0),
          lights=[dict(x=0, y=-120, w=150, rgb=(1.0, 0.92, 0.55), a=0.4, mode="pulse")],
          emit=[dict(x=0, y=-130, sx=40, sy=20, kind="motes", rate=2, rgb=(1.0, 0.95, 0.6))])
def toadstool_great(d, g, m):
    """One of the toadstools of the Fairy Ring, as tall as a house: its cap as wide as three people, its gills
    lit from beneath, a round door at its stem's foot and a window lit over it, a few small ones at its foot."""
    pool(d, *[v + o for (v, o) in zip(m.at(-0.5, -0.5), (6, 4))], 44, 18, 66)
    _toadstool(d, g, m, -0.5, -0.5, 176, 150, 1.0, lean=4)
    # somebody small lives in it: a round door at its stem's foot, a window lit over it, a lantern by the door
    bx, by = m.at(-0.5, -0.5)
    _fairy_door(d, g, bx - 6, by - 4, 1.0)
    _toadstool_window(d, g, bx + 3, by - 52, 4.2)
    for (x, y, h, r, seed) in ((0.15, -0.95, 30, 26, 2.0), (-1.1, 0.2, 22, 20, 3.0), (0.25, 0.25, 16, 14, 4.0)):
        _toadstool(d, g, m, x, y, h, r, seed)


@landmark("toadstool_tall", size=(150, 200), anchor=(70, 182), cells=rect(1, 1),
          glow=dict(period=3700, lo=0.3, hi=1.0),
          emit=[dict(x=0, y=-110, sx=26, sy=16, kind="motes", rate=1, rgb=(1.0, 0.95, 0.6))])
def toadstool_tall(d, g, m):
    """...one taller than it is broad, leaning as it grew toward the light."""
    pool(d, *[v + o for (v, o) in zip(m.at(0, 0), (4, 3))], 24, 10, 66)
    _toadstool(d, g, m, 0, 0, 150, 112, 5.0, lean=-14, stem=17)
    bx, by = m.at(0, 0)
    _toadstool_window(d, g, bx - 5, by - 44, 3.6)
    _fairy_door(d, g, bx - 2, by - 3, 0.75)


@landmark("toadstool_pair", size=(160, 160), anchor=(84, 140), cells=rect(1, 2),
          glow=dict(period=3300, lo=0.3, hi=1.0))
def toadstool_pair(d, g, m):
    """...two grown up together, a tall one and a lesser."""
    pool(d, *[v + o for (v, o) in zip(m.at(0, -0.5), (4, 3))], 32, 14, 66)
    _toadstool(d, g, m, 0, -1, 112, 92, 6.0, lean=6, stem=15)
    _toadstool(d, g, m, 0, 0.05, 70, 66, 7.0, lean=-6, stem=11)


@landmark("toadstool_small", size=(80, 72), anchor=(40, 58), cells=rect(1, 1),
          glow=dict(period=2600, lo=0.3, hi=1.0))
def toadstool_small(d, g, m):
    """...and a clump of little ones, a person high, between the great ones."""
    for (x, y, h, r, seed, lean) in ((-0.25, -0.2, 42, 36, 8.0, -2), (0.2, 0.0, 30, 28, 9.0, 3), (-0.1, 0.25, 20, 20, 10.0, 0)):
        _toadstool(d, g, m, x, y, h, r, seed, lean=lean)
