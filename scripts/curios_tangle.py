"""The Tangle's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Tangle is
a jungle river's delta under the canopy: what stands in it is an explorer's, the jungle's own, or an old empire's.

- **The dugout**, out in the mangroves' black water: a canoe hewn from a log, tied to a post, bobbing (four frames),
  a paddle across it and a lantern hung on the post.
- **The flytrap**, in the glades: a plant as tall as a man, its jaws as big as a barrel opening and snapping shut
  (five frames).
- **The spore pod**, in the bog: a cluster of fat bulbs on a mossy stump, lit from inside (a glow, painted over),
  puffing spores.
- **The explorer's camp**, in the canopy: a hammock under a mosquito net slung between two bamboo posts (swaying), a
  crate and a lantern on it (a glow).
- **The fallen head**, at the temple: a colossal stone head tipped on its cheek, moss and a vine over it, a glyph on
  its brow faintly lit (a glow, painted over).
- **The weeping rock**, anywhere: a mossed boulder, water running off its lip into a little pool, mist off it."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, done, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lit, mix, over, pool, rect, shade, stroke)
from landmarks_tangle import (JADE, JADE_DEEP, JADE_PALE, LEAF, LEAF_DARK, LEAF_LIT, MOSS, MOSS_DARK, MOSS_LIT,  # noqa: F401
                              STONE, STONE_DEEP, STONE_LIT, STONE_SHADE, _clump, _h, _leafy)

BLACKWATER = (38, 54, 60)
WATER_PALE = (84, 112, 116)         # ripples on the black water
LOG = (124, 86, 58)                 # the dugout's hewn wood
LOG_DARK = (82, 56, 42)
BAMBOO = (196, 178, 104)
LAMP = (255, 206, 110)
LAMP_CORE = (255, 246, 210)
IRON = (70, 70, 80)
TRAP = (128, 190, 70)               # the flytrap's lobes, green outside...
TRAP_RED = (212, 62, 70)            # ...and red inside
BULB = (150, 220, 196)              # the spore pods' skin, pale and milky
BULB_GLOW = (150, 255, 210)
NET = (240, 244, 236)
CANVAS = (200, 120, 70)
CRATE = (170, 128, 80)
ROCK = (142, 146, 136)              # the weeping rock's grey, wet
POOL = (52, 92, 104)
FALL = (200, 236, 246)


def _lantern(d, g, x, y, s=1.0, glow=True):
    """A lantern hung by its ring at (x, y): an iron cap and foot, its glass lit warm (on the glow too, if it has one,
    painted over)."""
    d.line([(x, y - 2 * s), (x, y + 1)], fill=IRON, width=0.8)
    body = Poly([(x - 3.4 * s, y + 2), (x + 3.4 * s, y + 2), (x + 4.2 * s, y + 7 * s), (x + 3.4 * s, y + 12 * s), (x - 3.4 * s, y + 12 * s),
                 (x - 4.2 * s, y + 7 * s)])
    cel(d, body, LAMP, sh=(1.0, 0.0), tone=shade(LAMP, 0.6), lw=0.9, line_color=(90, 60, 40))
    Poly(arc_pts(x, y + 2, 4 * s, 3 * s, 180, 360, 6)).draw(d, fill=IRON)
    d.line([(x - 4 * s, y + 12 * s), (x + 4 * s, y + 12 * s)], fill=IRON, width=1.4)
    Ell(x, y + 7 * s, 1.4 * s, 2.2 * s).draw(d, fill=LAMP_CORE)
    if g is not None and glow:
        glow_dot(g, x, y + 7 * s, 8 * s, (255, 190, 90))
        glow_shape(g, body, LAMP, 220)
        Ell(x, y + 7 * s, 1.6 * s, 2.4 * s).draw(g, fill=LAMP_CORE + (255,))


# -- The dugout ---------------------------------------------------------------------------------------------

CANOE_MID, CANOE_HALF = -1.0, 1.3     # its middle along x from the anchor, and half its length, in cells


def _beam(s):
    """Half the dugout's beam in cells, `s` from its stern (-1) to its bow (1)."""
    return 0.32 * max(0.0, 1 - s * s) ** 0.55


@curio("tangle_canoe", size=(130, 104), anchor=(84, 80), cells=rect(3, 1), lands=("mangroves",), many=5, on="water",
       frames=4, fps=4, lights=[dict(x=-38, y=-20, w=60, rgb=(1.0, 0.8, 0.45), a=0.25, mode="flicker")])
def tangle_canoe(d, g, m):
    """A dugout canoe hewn from one log, tied by its stern to a mooring post, bobbing on the black water: a paddle
    lying across it, a lantern hung on the post."""
    bob = 1.3 * math.sin(2 * math.pi * m.phase)
    roll = 0.04 * math.cos(2 * math.pi * m.phase)
    cx, cy = m.at(CANOE_MID, 0)
    for (rx, ry, w) in ((56, 17, 1.4), (46, 13, 1.0)):
        Ell(cx, cy + 2, rx, ry).draw(d, fill=None, outline=WATER_PALE, width=w)

    def P(s, side, h):
        x, y = m.at(CANOE_MID + CANOE_HALF * s, side * _beam(s) + roll * side, h + 4.5 * abs(s) ** 6)
        return (x, y + bob)
    ss = [i / 16.0 * 2 - 1 for i in range(17)]
    # the post first (it stands behind the canoe's stern), the rope from it to the stern
    px, py = m.at(-2.3, -0.42)
    stroke(d, [(px, py + 2), (px, py - 46)], 4.4, ink(LOG))
    stroke(d, [(px, py + 2), (px, py - 46)], 3.0, shade(LOG, 0.3))
    d.line([(px - 1.2, py - 44), (px - 1.2, py)], fill=lit(LOG, 0.3), width=0.8)
    # the hull: its near side from the gunwale to the waterline, then the hollow inside it
    near = [P(s, 1, 9) for s in ss]
    water = [P(s, 0.7, 0) for s in ss]
    far = [P(s, -1, 9) for s in ss]
    hull = Poly(near + water[::-1])
    cel(d, hull, LOG, sh=(0.0, 4.0), tone=shade(LOG, 1.0), hi=(0, 1.6), hi_tone=lit(LOG, 0.5), lw=1.5, line_color=ink(LOG_DARK))
    inside = Poly(far + near[::-1])
    cel(d, inside, LOG_DARK, sh=None, lw=1.2, line_color=ink(LOG_DARK))
    clipped(d, inside, lambda L: Poly([P(s, -1, 9) for s in ss] + [P(s, -0.2, 3) for s in ss[::-1]]).draw(L, fill=shade(LOG_DARK, 0.5)))
    d.line(near, fill=lit(LOG, 0.5), width=1.6)
    d.line(far, fill=ink(LOG_DARK), width=1.0)
    # the day's catch in its bottom, two silver fish, and a coil of net
    for (s_, k_) in ((-0.35, 1), (-0.05, -1)):
        fx, fy = P(s_, 0.0, 6)
        cel(d, Poly([(fx - 6 * k_, fy), (fx - 1 * k_, fy - 2.6), (fx + 4 * k_, fy - 1), (fx + 7 * k_, fy - 3), (fx + 7 * k_, fy + 2),
                     (fx + 4 * k_, fy + 1), (fx - 1 * k_, fy + 2.2)]), (196, 214, 220), sh=(0, 1.0), tone=(130, 150, 166), lw=0.8)
    nx_, ny_ = P(0.5, 0.0, 6)
    blob(d, [Ell(nx_, ny_, 6, 3), Ell(nx_ + 4, ny_ - 1, 4, 2.4)], (176, 160, 120), sh=(1.0, 0.6), lw=0.8)
    for k_ in range(-2, 3):
        d.line([(nx_ + k_ * 2.4 - 2, ny_ - 2), (nx_ + k_ * 2.4 + 2, ny_ + 2)], fill=(120, 104, 80), width=0.5)
    # the paddle lying across it, its blade over the near side
    a, b = P(0.25, -1.3, 8), P(0.05, 1.5, 9)
    stroke(d, [a, b], 2.0, BAMBOO)
    bx, by = b
    cel(d, Poly([(bx - 1, by - 1), (bx + 3, by + 1), (bx + 2, by + 10), (bx - 3, by + 9)]), lit(LOG, 0.2), sh=(1.0, 0.0), lw=0.9)
    # the rope, from the post to the stern
    sx, sy = P(-1, 0, 8)
    d.line([(px, py - 30), ((px + sx) / 2, (py - 30 + sy) / 2 + 5), (sx, sy)], fill=(196, 178, 130), width=1.0)
    # foam lapping its waterline, and the lantern on its hook at the post's top
    for s in (-0.6, -0.1, 0.4, 0.8):
        x, y = P(s, 0.9, 0)
        Ell(x, y + 0.5, 4, 1.2).draw(d, fill=WATER_PALE)
    stroke(d, [(px, py - 44), (px + 8, py - 44)], 1.6, IRON)
    _lantern(d, None, px + 8, py - 43, 1.0)


# -- The flytrap --------------------------------------------------------------------------------------------

def _lobe(d, hx, hy, phi, up, L=30.0, W=12.0):
    """One jaw of the trap from its hinge at (hx, hy) along angle `phi` (degrees, the screen's): its green back, the
    red of its inside along the rim, and the long teeth on its rim."""
    ax, ay = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    nx, ny = (-ay, ax) if up else (ay, -ax)              # out from the mouth

    def at(u, v):
        return (hx + ax * u + nx * v, hy + ay * u + ny * v)
    ts = [i / 12.0 for i in range(13)]
    back = [at(L * t, W * math.sin(math.pi * t) ** 0.7) for t in ts]
    rim = [at(L * t, -1.0 * math.sin(math.pi * t)) for t in ts]
    shape = Poly(back + rim[::-1])
    cel(d, shape, TRAP, sh=(0.0, -2.5) if up else (0.0, 2.5), tone=shade(TRAP, 0.8), lw=1.3)
    inner = Poly([at(L * t, W * 0.42 * math.sin(math.pi * t) ** 0.8) for t in ts] + rim[::-1])
    cel(d, inner, TRAP_RED, sh=None, lw=0.0, line=False)
    for t in ts[1:-1]:
        cel(d, Ell(*at(L * t, W * 0.2 * math.sin(math.pi * t)), 0.9, 0.9), shade(TRAP_RED, 0.8), sh=None, line=False)
    d.line(rim, fill=ink(TRAP_RED), width=1.0)
    for t in [i / 9.0 for i in range(1, 9)]:
        p = at(L * t, -1.0 * math.sin(math.pi * t))
        q = at(L * t - 1.5, -1.0 * math.sin(math.pi * t) - 7.0 * math.sin(math.pi * t) ** 0.4)
        d.line([p, q], fill=lit(TRAP, 0.4), width=1.3)


@curio("tangle_flytrap", size=(100, 128), anchor=(50, 112), cells=rect(2, 2), lands=("glades",), many=5, frames=5, fps=4)
def tangle_flytrap(d, g, m):
    """A flytrap as tall as a man in a rosette of its broad leaves, its stem bowed and its trap, two lobes as big as a
    barrel fringed with long teeth, gaping red and snapping shut over the five frames."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 3, 32, 12, 60)
    # the rosette of leaves on the ground, the far ones first
    for (a, ln) in ((200, 26), (250, 22), (300, 25), (340, 22), (160, 24), (20, 22), (120, 20), (60, 24)):
        r = math.radians(a)
        tip = (cx + ln * math.cos(r), cy + ln * 0.45 * math.sin(r))
        mid = (cx + ln * 0.55 * math.cos(r), cy + ln * 0.25 * math.sin(r) - 4)
        cel(d, Limb([(cx, cy), mid, tip], [3.0, 5.4, 1.0]), LEAF if a > 180 or a < 0 else LEAF_LIT, sh=(1.2, 1.2), lw=1.1,
            line_color=LEAF_DARK)
    # the stem, bowed toward the light, and the trap on it
    hx, hy = cx + 8, cy - 64
    cel(d, Limb([(cx, cy - 2), (cx + 6, cy - 26), (cx + 13, cy - 48), (hx + 2, hy + 6)], [3.6, 3.2, 2.8, 3.0]), MOSS_DARK,
        sh=(1.4, 0.0), hi=(0.8, 0), hi_tone=MOSS, lw=1.2)
    for (u, v, s) in ((4, -30, 1), (11, -44, -1)):
        cel(d, Limb([(cx + u, cy + v), (cx + u - s * 10, cy + v - 6), (cx + u - s * 16, cy + v - 3)], [1.2, 3.4, 0.6]), LEAF_LIT,
            sh=None, lw=0.9, line_color=LEAF_DARK)
    t = 0.5 + 0.5 * math.cos(2 * math.pi * m.phase)       # 1 wide open, 0 shut
    gape = 4 + 36 * t
    _lobe(d, hx, hy, 180 - 10 + 6 * (1 - t), False)
    if t > 0.25:
        # the red throat seen between the lobes
        mx = hx - 14
        cel(d, Ell(mx, hy - gape * 0.26, 10, 2 + gape * 0.18), shade(TRAP_RED, 1.0), sh=None, lw=0.8)
    _lobe(d, hx, hy, 180 + gape - 10, True)
    cel(d, Ell(hx + 1, hy + 1, 3.6, 3.4), MOSS_DARK, sh=None, lw=1.0)
    if t > 0.4:
        # nectar dripping off its lower lip, and a fly coming in to it
        for (u, ln) in ((-12, 5 + 4 * t), (-20, 3 + 3 * t)):
            stroke(d, [(hx + u, hy + 1), (hx + u - 0.5, hy + 1 + ln)], 1.4, (240, 220, 120))
            Ell(hx + u - 0.5, hy + 2 + ln, 1.3, 1.6).draw(d, fill=(250, 236, 140))
    fx_, fy_ = hx - 30 + 8 * t, hy - 6 - 4 * math.sin(2 * math.pi * m.phase)
    Ell(fx_, fy_, 1.8, 1.4).draw(d, fill=(40, 40, 50))
    for k_ in (-1, 1):
        Ell(fx_ + k_ * 1.6, fy_ - 1.8, 1.4, 0.9).draw(d, fill=(220, 236, 250), outline=(120, 140, 160), width=0.4)


# -- The spore pod ------------------------------------------------------------------------------------------

PODS = ((-12, -26, 10, 12), (6, -36, 12, 14), (-2, -54, 9, 10), (18, -22, 8, 9), (-22, -14, 7, 8))   # (u, v, rx, ry)


@curio("tangle_sporepod", size=(90, 100), anchor=(46, 84), cells=rect(1, 1), lands=("bog",), many=5,
       glow=dict(period=2400, lo=0.25, hi=1.0, blend="over"),
       emit=[dict(x=0, y=-56, sx=14, sy=10, kind="wisps", rate=1.5, rgb=(0.70, 1.0, 0.86))])
def tangle_sporepod(d, g, m):
    """A cluster of fat milky bulbs on short stalks out of a mossy stump, veined and spotted, lit from inside with a
    pale green light that rises and falls (painted over), spores drifting off them."""
    cx, cy = m.at(0, 0)
    pool(d, cx + 3, cy + 2, 26, 9, 64)
    # the stump, moss over it
    done(d, lambda L: blob(L, [Ell(cx, cy - 6, 16, 8), Ell(cx - 6, cy - 3, 9, 5), Ell(cx + 8, cy - 2, 8, 4)], (110, 84, 64), sh=(5.0, 1.0),
                           line=False), rim=1.2, rim_k=0.8, deep=1.4, lw=1.4)
    blob(d, [Ell(cx - 2, cy - 11, 14, 5), Ell(cx + 6, cy - 9, 8, 4)], MOSS, sh=(0.0, 1.5), tone=MOSS_DARK, lw=1.0)
    for (u, v, rx, ry) in sorted(PODS, key=lambda p: p[1]):
        bx, by = cx + u, cy + v
        stroke(d, [(cx + u * 0.3, cy - 10), (bx, by + ry * 0.7)], 3.4, MOSS_DARK)
        bulb = Poly(arc_pts(bx, by, rx, ry, 0, 360, 20)[:-1])
        cel(d, bulb, BULB, sh=(rx * 0.35, 0.0), tone=mix(BULB, (90, 150, 140), 0.45), lw=1.3, line_color=(46, 110, 100))
        for k in (-0.45, 0.0, 0.45):
            d.line(arc_pts(bx + k * rx * 0.6, by, rx * 0.22 + 0.5, ry * 0.92, 200, 340, 8), fill=(110, 180, 160), width=0.6)
        Ell(bx - rx * 0.35, by - ry * 0.45, rx * 0.18, ry * 0.14).draw(d, fill=(250, 255, 250))
        cel(d, Poly(arc_pts(bx, by - ry + 1.5, 2.4, 1.6, 180, 360, 6) + [(bx, by - ry - 2.5)]), MOSS_DARK, sh=None, lw=0.6)
        if g is not None:
            glow_dot(g, bx + 1, by + 1, rx * 0.8, BULB_GLOW)
            Ell(bx + 1, by + 1.5, rx * 0.35, ry * 0.4).draw(g, fill=(200, 255, 226, 150))


# -- The explorer's camp ------------------------------------------------------------------------------------

@curio("tangle_camp", size=(140, 120), anchor=(80, 104), cells=rect(3, 2), lands=("canopy",), many=5, sway=3.0,
       glow=dict(period=1400, lo=0.45, hi=1.0, blend="over"))
def tangle_camp(d, g, m):
    """An explorer's camp: a canvas hammock slung between two bamboo posts under a mosquito net hung from a line over
    it, swaying; a crate before it, a lantern lit on it and a hat left beside."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 3, cy + 4, 56, 20, 50)
    x0, x1, y, top = -2.3, 0.3, -0.6, 62
    a0, a1 = m.at(x0, y), m.at(x1, y)
    for (px, py) in (a0, a1):
        stroke(d, [(px, py), (px, py - top)], 3.6, ink(BAMBOO))
        stroke(d, [(px, py), (px, py - top)], 2.4, BAMBOO)
        for k in (18, 38, 56):
            d.line([(px - 1.8, py - k), (px + 1.8, py - k)], fill=ink(BAMBOO), width=0.7)
    # the hammock: a sagging sling of canvas between the posts, its near edge a little lower than its far
    n = 14
    far = [m.at(x0 + (x1 - x0) * i / n, y - 0.18, 38 - 18 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    near = [m.at(x0 + (x1 - x0) * i / n, y + 0.18, 36 - 20 * math.sin(math.pi * i / n) ** 0.8) for i in range(n + 1)]
    sling = Poly(far + near[::-1])
    cel(d, sling, CANVAS, sh=(0.0, 3.0), tone=shade(CANVAS, 1.0), hi=(0, 1.4), hi_tone=lit(CANVAS, 0.5), lw=1.4)
    clipped(d, sling, lambda L: [L.line([far[i], near[i]], fill=shade(CANVAS, 0.6), width=0.6) for i in range(2, n, 2)])
    # the net, hung from a line between the post tops, falling round the hammock in a tent of gauze
    ridge = [m.at(x0 + (x1 - x0) * i / n, y, top - 2 - 3 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    hem = [m.at(x0 + 0.25 + (x1 - x0 - 0.5) * i / n, y + 0.34, 20 - 6 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    gauze = Poly(ridge + hem[::-1])
    over(d, gauze, NET + (70,))
    clipped(d, gauze, lambda L: [L.line([ridge[i], hem[i]], fill=(214, 220, 212, 160), width=0.6) for i in range(0, n + 1, 3)])
    d.line(ridge, fill=(170, 160, 130), width=1.0)
    d.line(hem, fill=(200, 206, 196), width=1.2)
    # the crate before it, the lantern on it and a pith helmet
    _, lf, _ = box(d, m, -0.85, -0.05, -0.2, 0.42, 0, 15, CRATE, lw=1.2)
    clipped(d, lf, lambda L: L.line([m.at(-0.85, 0.42, 7.5), m.at(-0.2, 0.42, 7.5)], fill=ink(CRATE), width=0.7))
    lx, ly = m.at(-0.45, 0.15, 15)
    _lantern(d, g, lx, ly - 15, 1.2)
    stroke(d, [(lx, ly - 17), (lx, ly - 21)], 1.0, IRON)
    # a map spread on the crate, weighted by the lantern, its route inked in red
    mp = Poly([m.at(-0.8, -0.0, 15.2), m.at(-0.5, -0.0, 15.2), m.at(-0.5, 0.36, 15.2), m.at(-0.8, 0.36, 15.2)])
    cel(d, mp, (236, 222, 180), sh=None, lw=0.7, line_color=(150, 120, 80))
    d.line([m.at(-0.76, 0.3, 15.4), m.at(-0.66, 0.15, 15.4), m.at(-0.56, 0.2, 15.4), m.at(-0.54, 0.05, 15.4)], fill=(200, 50, 40), width=0.8)
    # a machete chopped into the far post
    qx, qy = m.at(x0, y, 30)
    cel(d, Poly([(qx + 1, qy), (qx + 16, qy + 3), (qx + 18, qy + 6), (qx + 1, qy + 4)]), (200, 204, 214), sh=(0, 1.0),
        tone=(140, 146, 160), lw=0.9, line_color=(70, 72, 86))
    stroke(d, [(qx + 17, qy + 4.5), (qx + 25, qy + 6)], 2.6, (90, 60, 40))
    hx, hy = m.at(-0.75, 0.2, 15)
    cel(d, Ell(hx - 3, hy + 1, 7.5, 2.6), (220, 206, 160), sh=None, lw=0.9)
    cel(d, Poly(arc_pts(hx - 3, hy, 5, 5.5, 180, 360, 10)), (228, 216, 172), sh=(1.4, 0.0), lw=1.0)


# -- The fallen head ----------------------------------------------------------------------------------------

@curio("tangle_head", size=(120, 100), anchor=(60, 86), cells=rect(2, 2), lands=("temple",), many=4,
       glow=dict(period=3000, lo=0.15, hi=0.9, blend="over"))
def tangle_head(d, g, m):
    """A colossal stone head tipped over onto its cheek and sunk in the ground: its helmet's band over a heavy brow,
    eyes shut, a broad nose and thick lips; moss on its crown, a vine across it, and a glyph on its brow faintly lit
    in jade."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 42, 14, 60)
    th = math.radians(-24)                    # tipped toward the left

    def R(u, v):
        return (cx + 2 + u * math.cos(th) - v * math.sin(th), cy - 30 + u * math.sin(th) + v * math.cos(th))

    def P(pts):
        return Poly([R(u, v) for (u, v) in pts])
    # the head: a broad rounded block, its helmet over it
    head = P(arc_pts(0, -6, 30, 28, 180, 360, 16) + [(30, 6), (27, 24), (16, 33), (-16, 33), (-27, 24), (-30, 6)])
    cel(d, head, STONE, sh=(13.0, 2.0), tone=STONE_SHADE, hi=(3.0, 0), hi_tone=STONE_LIT, lw=1.7, line_color=STONE_DEEP)
    L_ = d.sub()
    head.draw(L_, fill=STONE_DEEP + (160,))
    head.shift(-5.0, -1.0).draw(L_, fill=(0, 0, 0, 0))
    d.merge(L_)
    head.draw(d, fill=None, outline=STONE_DEEP, width=1.7)
    d.line([R(18, -30), R(14, -18), R(20, -6), R(16, 6)], fill=STONE_DEEP, width=1.4)
    d.line([R(17, -30), R(13, -18), R(19, -6)], fill=STONE_LIT, width=0.6)
    band = P(arc_pts(0, -6, 30, 28, 180, 360, 16) + [(30, -2), (-30, -2)])
    cel(d, band, mix(STONE, STONE_SHADE, 0.35), sh=(5.0, 0.0), tone=STONE_SHADE, lw=1.2, line_color=STONE_DEEP)
    d.line([R(-30, -14), R(30, -14)], fill=STONE_DEEP, width=0.8)
    glyph = P([(-6, -26), (6, -26), (8, -20), (5, -16), (-5, -16), (-8, -20)])
    cel(d, glyph, STONE_SHADE, sh=None, lw=1.0, line_color=STONE_DEEP)
    for (a, b) in (((-3, -23), (3, -23)), ((0, -26), (0, -18)), ((-4, -19), (4, -19))):
        d.line([R(*a), R(*b)], fill=JADE_DEEP, width=1.0)
    # the brow, the shut eyes, the nose and the lips
    d.line([R(-22, 4), R(-5, 2)], fill=STONE_DEEP, width=1.8)
    d.line([R(5, 2), R(22, 4)], fill=STONE_DEEP, width=1.8)
    for s in (-1, 1):
        cel(d, P(arc_pts(s * 13, 9, 7, 3.4, 0, 360, 12)), STONE_SHADE, sh=None, lw=1.0, line_color=STONE_DEEP)
        d.line([R(s * 19, 9), R(s * 13, 11), R(s * 7, 9)], fill=STONE_DEEP, width=1.5)
    cel(d, P([(-3, 6), (3, 6), (8, 19), (4, 21), (-4, 21), (-8, 19)]), STONE, sh=(2.0, 0.0), tone=STONE_SHADE, lw=1.1,
        line_color=STONE_DEEP)
    cel(d, P(arc_pts(0, 26, 11, 3.2, 0, 360, 14)), mix(STONE, (170, 110, 90), 0.25), sh=(0.0, -1.0), tone=STONE_SHADE, lw=1.1,
        line_color=STONE_DEEP)
    d.line([R(-11, 26), R(11, 26)], fill=STONE_DEEP, width=0.9)
    # sunk in the ground: earth and moss heaped against its low side and its chin
    blob(d, [Ell(cx - 26, cy - 6, 18, 8), Ell(cx + 4, cy - 2, 26, 7), Ell(cx + 28, cy - 6, 12, 6)], MOSS_DARK, sh=(0.0, -2.0),
         tone=MOSS, lw=1.2, line_color=ink(MOSS_DARK))
    clipped(d, head, lambda L: blob(L, [Ell(*R(-12, -34), 20, 9), Ell(*R(8, -36), 16, 7), Ell(*R(-26, -22), 7, 10)], MOSS,
                                    sh=(0.0, 2.0), tone=MOSS_DARK, lw=1.1, line_color=ink(MOSS_DARK)))
    _leafy(d, [R(-26, -26), R(-18, -10), R(-24, 8), R(-20, 22), (cx - 18, cy - 2)], 3.0, size=3.6)
    if g is not None:
        glow_shape(g, glyph, JADE, 150)
        for (a, b) in (((-3, -23), (3, -23)), ((0, -26), (0, -18)), ((-4, -19), (4, -19))):
            g.line([R(*a), R(*b)], fill=JADE_PALE + (255,), width=1.4)


# -- The weeping rock ---------------------------------------------------------------------------------------

@curio("tangle_weeping", size=(110, 104), anchor=(56, 88), cells=rect(2, 2), lands=(), many=2,
       emit=[dict(x=-14, y=-44, sx=3, sy=2, kind="falls", rate=3.0, rgb=(0.80, 0.92, 0.96)),
             dict(x=-12, y=-6, sx=12, sy=4, kind="mist", rate=1.5, rgb=(0.86, 0.92, 0.92))])
def tangle_weeping(d, g, m):
    """A boulder grown over with moss and ferns, water welling over its lip and running down its face in a thin fall
    to a little pool at its foot."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 2, 38, 13, 56)
    # the rock: one rounded mass, a ledge forward on its left where the water spills
    rock = [Ell(cx + 6, cy - 26, 28, 24), Ell(cx - 12, cy - 16, 20, 18), Ell(cx + 18, cy - 12, 18, 12)]
    done(d, lambda L: blob(L, rock, ROCK, sh=(11.0, 4.0), tone=shade(ROCK, 1.0), line=False), rim=1.6, rim_k=0.9, deep=2.0, deep_k=0.7,
         lw=1.6, line=ink(ROCK))
    blob(d, [Ell(cx - 14, cy - 34, 12, 5), Ell(cx + 4, cy - 46, 18, 8), Ell(cx + 20, cy - 38, 10, 6)], MOSS, sh=(0.0, 2.0), tone=MOSS_DARK,
         lw=1.1, line_color=ink(MOSS_DARK))
    for (u, v) in ((22, -48), (28, -40)):
        for a in (-60, -100, -130):
            r = math.radians(a)
            cel(d, Limb([(cx + u, cy + v), (cx + u + 9 * math.cos(r), cy + v + 9 * math.sin(r))], [1.2, 2.4]), LEAF_LIT, sh=None, lw=0.8,
                line_color=LEAF_DARK)
    # a face carved in the rock long ago, worn soft, its eyes shut, and from under one of them the water comes: the
    # weeping rock
    fx_, fy_ = cx + 6, cy - 26
    for k_ in (-1, 1):
        d.line(arc_pts(fx_ + k_ * 8, fy_ - 2, 5, 3, 20, 160, 8), fill=shade(ROCK, 1.6), width=1.6)
        d.line(arc_pts(fx_ + k_ * 8, fy_ - 3.2, 5, 3, 30, 150, 8), fill=lit(ROCK, 0.6), width=0.7)
    d.line([(fx_ - 1, fy_ + 2), (fx_ + 2, fy_ + 8)], fill=shade(ROCK, 1.4), width=1.4)
    d.line(arc_pts(fx_, fy_ + 14, 6, 2.6, 200, 340, 8), fill=shade(ROCK, 1.6), width=1.6)
    stroke(d, [(fx_ - 9, fy_ + 1), (fx_ - 11, fy_ + 8), (fx_ - 14, fy_ + 12)], 1.8, FALL)
    # the pool at its foot, and the fall from the ledge into it
    px, py = cx - 14, cy - 2
    cel(d, Ell(px, py, 20, 7), POOL, sh=(0.0, 1.5), tone=shade(POOL, 0.6), lw=1.2)
    Ell(px, py + 0.5, 14, 4.4).draw(d, fill=None, outline=FALL, width=0.9)
    fall = Poly([(px - 4, cy - 40), (px + 1, cy - 40), (px + 3, py - 1), (px - 3, py - 1)])
    cel(d, fall, FALL, sh=(1.2, 0.0), tone=(150, 200, 220), lw=0.9, line_color=(110, 160, 180))
    d.line([(px - 1.5, cy - 38), (px - 0.5, py - 3)], fill=(255, 255, 255), width=0.7)
    cel(d, Ell(px - 1, cy - 41, 6, 2.2), FALL, sh=None, lw=0.8, line_color=(110, 160, 180))
    for k in (-1, 1):
        Ell(px + k * 5, py - 1, 3, 1.2).draw(d, fill=(240, 250, 255))
