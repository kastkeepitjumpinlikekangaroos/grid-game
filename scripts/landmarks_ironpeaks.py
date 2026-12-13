"""The Ironpeaks' landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): **the Great Lift**, in the quarry on the
middle terrace, a mine's headframe of riveted iron painted the red of old iron four characters tall over its shaft, its
wheel turning at its top and its rope running down into the dark of the shaft, its winding house of dressed stone beside
it with the rope going in at its gable and its chimney smoking; and **the Sleeping Giant**, against the giants' causeway's
back wall, a cliff of grey granite that is a giant's face, asleep, his beard the causeway's columns, firs for his hair,
snoring, and his hand open on the ground before his chin with a miners' shrine in its palm. The Ironpeaks are a cold
overcast (the `ironpeaks` grade, `Lit` at 0.62) over worked mountains: what is made is iron, stone and timber, what is lit
is a forge's orange."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                done, glow_dot, glow_shape, ink, landmark, light_mass, lit, mask_of, mix, over, pool,
                                rect, shade, stroke, tint, HW, HH)

CLEAR = (0, 0, 0, 0)

# the Ironpeaks' own (generate_tiles: PEAK_*)
OXIDE = (172, 74, 52)            # iron painted the red of red lead, gone dull
OXIDE_LIT = (214, 116, 80)
OXIDE_DEEP = (112, 44, 38)
OXIDE_INK = (62, 26, 30)
IRON = (82, 86, 100)             # bare iron
IRON_LIT = (140, 146, 160)
IRON_DEEP = (50, 52, 64)
IRON_INK = (32, 32, 44)
STEEL = (196, 196, 204)          # the wheel's groove, worn bright by the rope
ROPE = (58, 58, 66)              # a wire rope, tarred
TIMBER = (128, 92, 60)
TIMBER_LIT = (166, 126, 86)
TIMBER_DEEP = (84, 58, 42)
TIMBER_INK = (50, 34, 28)
STONE = (150, 146, 140)          # dressed stone, a forge's and a trough's grey
STONE_LIT = (186, 182, 174)
STONE_DEEP = (106, 102, 104)
STONE_INK = (60, 56, 62)
SLATE = (80, 90, 108)
SLATE_LIT = (118, 130, 150)
SLATE_DEEP = (52, 58, 74)
BRICK = (150, 82, 62)
BRICK_DEEP = (104, 54, 46)
FORGE = (255, 138, 48)           # a forge's mouth
FORGE_HOT = (255, 214, 140)
LAMP = (255, 200, 110)
SHAFT = (24, 22, 30)

LIGHT = (-0.6, -0.8)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _cr(pts, n=6, closed=False):
    """A smooth curve through `pts` (Catmull-Rom), `n` points to a span; open curves include both ends."""
    P = list(pts)
    m = len(P)
    out = []
    spans = range(m) if closed else range(m - 1)
    for i in spans:
        p0 = P[(i - 1) % m] if closed else P[max(i - 1, 0)]
        p1 = P[i]
        p2 = P[(i + 1) % m] if closed else P[i + 1]
        p3 = P[(i + 2) % m] if closed else P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    if not closed:
        out.append(P[-1])
    return out


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _girder(d, a, b, w, col, deep, ink_, lit_=None):
    """A girder of riveted iron from picture point a to b, `w` units across: inked, a stripe of light down its lit
    side, its rivets."""
    stroke(d, [a, b], w + 1.6, ink_)
    stroke(d, [a, b], w, col)
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    if nx > 0:
        nx, ny = -nx, -ny
    off = w * 0.28
    stroke(d, [(a[0] - nx * off, a[1] - ny * off), (b[0] - nx * off, b[1] - ny * off)], w * 0.34, deep)
    if lit_:
        stroke(d, [(a[0] + nx * off, a[1] + ny * off), (b[0] + nx * off, b[1] + ny * off)], w * 0.26, lit_)
    n = int(ln / 9)
    for k in range(1, n):
        p = _lerp(a, b, k / float(n))
        Ell(p[0], p[1], 0.55, 0.55, 6).draw(d, fill=deep)


# -- The Great Lift --------------------------------------------------------------------------------------------------
#
# A headframe standing over its shaft on a collar of timber three cells square (the anchor its nearest corner): four legs
# of lattice girder from the collar's corners leaning in to a head two thirds of a cell square, girts and braces between
# them, a deck on the head with the wheel standing on it broadside (a true circle on the screen, its plane the screen's),
# its rope down from the wheel's left into the shaft and away from its top to the winding house, which stands to the
# right and up the screen (`lift_house`, which draws that rope). Everything that turns (the wheel's eight spokes, the
# marks on the rope) comes round to itself after an eighth of a turn, which the frames go through.

LIFT_FEET = rect(3, 3)
LIFT_HEAD = 172.0          # the head's deck over the collar's foot
LIFT_COLLAR = 8.0          # the collar's top
WHEEL_R = 30.0             # the wheel
WHEEL_DX = 11.0            # ...its middle this far right of the shaft's middle, over the deck
WHEEL_Z = LIFT_HEAD + 12.0 + WHEEL_R * 0.55   # ...its axle this high: its lower part inside the head's frame
SPOKES = 8


def _lift_s(m):
    """The shaft's middle on the ground."""
    return m.at(-1, -1)


def lift_rope_top(m, to):
    """Where a rope from the wheel to picture point `to` leaves the wheel's top (its tangent there), in m's picture."""
    sx, sy = _lift_s(m)
    cx, cy = sx + WHEEL_DX, sy - WHEEL_Z
    dx, dy = to[0] - cx, to[1] - cy
    dist = math.hypot(dx, dy)
    # the tangent from `to` on the wheel's upper side: its point is R from the middle, at the angle off the line to
    # `to` whose cosine is R / dist
    a = math.atan2(dy, dx) - math.acos(min(1.0, WHEEL_R / dist))
    return (cx + WHEEL_R * math.cos(a), cy + WHEEL_R * math.sin(a))


def _wheel(d, m, theta):
    sx, sy = _lift_s(m)
    cx, cy = sx + WHEEL_DX, sy - WHEEL_Z
    R = WHEEL_R

    def pt(r, a):
        a = math.radians(a)
        return (cx + r * math.cos(a), cy + r * math.sin(a))
    # the spokes, red girders from the boss to the rim, under the rim
    for k in range(SPOKES):
        a = theta + k * 360.0 / SPOKES
        stroke(d, [pt(7, a), pt(R - 5, a)], 4.6, OXIDE_INK)
        stroke(d, [pt(7, a), pt(R - 5, a)], 3.0, OXIDE if k % 2 == 0 else mix(OXIDE, OXIDE_DEEP, 0.35))

    def rim(L):
        outer = Ell(cx, cy, R + 1.5, R + 1.5, 64)
        outer.draw(L, fill=IRON)
        Ell(cx, cy, R - 5.5, R - 5.5, 64).draw(L, fill=CLEAR)
        # the groove the rope runs in, worn bright
        L.line(arc_pts(cx, cy, R - 0.6, R - 0.6, 0, 360, 64), fill=STEEL, width=1.4)
        L.line(arc_pts(cx, cy, R - 3.6, R - 3.6, 0, 360, 64), fill=IRON_DEEP, width=0.8)
        # the rim's bolts where the spokes meet it, turning with it
        for k in range(SPOKES * 2):
            p = pt(R - 3.0, theta + k * 180.0 / SPOKES)
            Ell(p[0], p[1], 0.9, 0.9, 6).draw(L, fill=IRON_LIT if k % 2 == 0 else IRON_DEEP)
        M = L.sub()
        outer.draw(M, fill=(255, 255, 255))
        Ell(cx, cy, R - 5.5, R - 5.5, 64).draw(M, fill=CLEAR)
        band(L, M, LIGHT, 1.6, IRON_LIT + (255,))
        band(L, M, (0.6, 0.8), 1.6, IRON_DEEP + (255,))
    done(d, rim, rim=0, deep=0, lw=1.3, line=IRON_INK)
    # the boss: an iron drum with a red cap, a pin through it
    cel(d, Ell(cx, cy, 8.0, 8.0), IRON, sh=(2.4, 2.0), tone=IRON_DEEP, lw=1.2, line_color=IRON_INK, hi=(0.8, 0.8), hi_tone=IRON_LIT)
    cel(d, Ell(cx, cy, 3.6, 3.6), OXIDE, sh=(1.0, 0.8), tone=OXIDE_DEEP, lw=0.9, line_color=OXIDE_INK)
    # a mark of white paint on the rim, so the turn shows from the ground
    p, q = pt(R - 5.0, theta + 22.5), pt(R + 0.5, theta + 22.5)
    stroke(d, [p, q], 2.6, (240, 236, 226))


@landmark("great_lift", size=(146, 276), anchor=(72, 258), cells=LIFT_FEET, frames=4, fps=4,
          lights=[dict(x=0, y=-12, w=120, rgb=(1.0, 0.78, 0.45), a=0.3, mode="flicker")])
def great_lift(d, g, m):
    """The Great Lift: a mine's headframe four characters tall over its shaft, four legs of riveted lattice girder painted
    the red of old iron leaning in to a head, girts and cross-braces between them and a ladder up its front; a deck on
    the head with a rail, and on it the wheel, its rope running down from it into the dark of the shaft and away from its
    top to the winding house. The shaft's collar is a deck of timber three cells square, its opening fenced on two sides,
    a lamp hung over it, the shaft's signal bell on a post at its corner, and the miners' helmets and a lunch pail left on
    its boards; a raven sitting on the head's rail. It turns the wheel an eighth of a turn over its frames."""
    sx, sy = _lift_s(m)
    theta = m.phase * 360.0 / SPOKES
    zc = LIFT_COLLAR

    def g_at(cx, cy, z):
        return m.at(cx, cy, z)
    # the legs' feet at the collar's corners, the head's corners: (x, y) cells from the anchor
    k0, k1 = 1.16, 0.38
    feet = {"b": (-1 - k0, -1 - k0), "r": (-1 + k0, -1 - k0), "f": (-1 + k0, -1 + k0), "l": (-1 - k0, -1 + k0)}
    head = {n: (-1 + (x + 1) * k1 / k0, -1 + (y + 1) * k1 / k0) for (n, (x, y)) in feet.items()}

    def leg(n, z):
        """The point of leg `n` at height z."""
        t = (z - zc) / (LIFT_HEAD - zc)
        (fx, fy), (hx, hy) = feet[n], head[n]
        return g_at(fx + (hx - fx) * t, fy + (hy - fy) * t, z)
    pool(d, sx + 3, sy + 6, 64, 26, 70)
    girts = (50.0, 90.0, 130.0)
    # the back leg and the back faces' bracing, a step into the overcast
    back, back_deep = mix(OXIDE, OXIDE_DEEP, 0.55), mix(OXIDE_DEEP, IRON_INK, 0.3)
    for (a, b) in (("l", "b"), ("b", "r")):
        zs = (zc,) + girts + (LIFT_HEAD,)
        for (z0, z1) in zip(zs, zs[1:]):
            stroke(d, [leg(a, z0), leg(b, z1)], 1.6, back_deep)
            stroke(d, [leg(b, z0), leg(a, z1)], 1.6, back_deep)
        for z in girts:
            stroke(d, [leg(a, z), leg(b, z)], 2.4, back_deep)
    _girder(d, leg("b", zc), leg("b", LIFT_HEAD), 4.0, back, back_deep, OXIDE_INK)
    # the collar: a deck of timber over the three cells, its boards, its square opening on the shaft's dark
    def collar(L):
        top = [m.at(0.5, 0.5, zc), m.at(-2.5, 0.5, zc), m.at(-2.5, -2.5, zc), m.at(0.5, -2.5, zc)]
        Poly([m.at(-2.5, 0.5, zc), m.at(0.5, 0.5, zc), m.at(0.5, -2.5, zc), m.at(0.5, -2.5, 0), m.at(0.5, 0.5, 0),
              m.at(-2.5, 0.5, 0)]).draw(L, fill=TIMBER_DEEP)
        Poly([m.at(0.5, 0.5, zc), m.at(0.5, -2.5, zc), m.at(0.5, -2.5, 0), m.at(0.5, 0.5, 0)]).draw(L, fill=mix(TIMBER_DEEP, TIMBER_INK, 0.4))
        Poly(top).draw(L, fill=TIMBER)
        for k in range(1, 12):
            t = -2.5 + 3.0 * k / 12.0
            L.line([m.at(t, 0.5, zc), m.at(t, -2.5, zc)], fill=TIMBER_DEEP, width=0.6)
        # the boards' ends along its front faces
        for k in range(1, 6):
            t = -2.5 + 3.0 * k / 6.0
            L.line([m.at(t, 0.5, zc), m.at(t, 0.5, 0)], fill=TIMBER_INK, width=0.5)
        M = L.sub()
        Poly(top).draw(M, fill=(255, 255, 255))
        band(L, M, LIGHT, 1.6, TIMBER_LIT + (255,))
    done(d, collar, rim=0, deep=0, lw=1.3, line=TIMBER_INK)
    hole = [m.at(-0.3, -0.3, zc), m.at(-1.7, -0.3, zc), m.at(-1.7, -1.7, zc), m.at(-0.3, -1.7, zc)]
    Poly(hole).draw(d, fill=SHAFT, outline=TIMBER_INK, width=1.2)
    # the shaft's near walls going down into the dark: its timbering's first set, then nothing
    Poly([m.at(-1.7, -1.7, zc), m.at(-0.3, -1.7, zc), m.at(-0.3, -1.7, zc - 14), m.at(-1.7, -1.7, zc - 14)]).draw(
        d, fill=mix(TIMBER_DEEP, SHAFT, 0.55))
    Poly([m.at(-1.7, -1.7, zc), m.at(-1.7, -0.3, zc), m.at(-1.7, -0.3, zc - 14), m.at(-1.7, -1.7, zc - 14)]).draw(
        d, fill=mix(TIMBER_DEEP, SHAFT, 0.75))
    clipped(d, Poly(hole), lambda C: over(C, Ell(*m.at(-1.0, -1.0, zc - 10), 14, 7), (255, 180, 90, 40)))
    # the rope down into the shaft from the wheel's left, its marks running down with the turn
    rx = sx + WHEEL_DX - WHEEL_R + 0.8
    r_top = sy - WHEEL_Z
    r_bot = m.at(-1.0, -1.0, zc - 8)[1]
    stroke(d, [(rx, r_top), (rx, r_bot)], 2.4, ROPE)
    d.line([(rx - 0.4, r_top), (rx - 0.4, r_bot)], fill=(120, 120, 130), width=0.6)
    step = 26.0
    off = m.phase * step
    y = r_top + 18 + off
    while y < r_bot - 4:
        d.line([(rx, y), (rx, y + 3)], fill=(236, 226, 200), width=2.0)
        y += step
    # the side legs and the front faces' bracing
    for n in ("l", "r"):
        _girder(d, leg(n, zc), leg(n, LIFT_HEAD), 4.6, OXIDE, OXIDE_DEEP, OXIDE_INK, OXIDE_LIT)
    for (a, b) in (("l", "f"), ("f", "r")):
        zs = (zc,) + girts + (LIFT_HEAD,)
        for (z0, z1) in zip(zs, zs[1:]):
            for (p, q) in ((leg(a, z0), leg(b, z1)), (leg(b, z0), leg(a, z1))):
                stroke(d, [p, q], 2.6, OXIDE_INK)
                stroke(d, [p, q], 1.2, mix(OXIDE, OXIDE_DEEP, 0.3))
        for z in girts:
            _girder(d, leg(a, z), leg(b, z), 3.0, OXIDE, OXIDE_DEEP, OXIDE_INK)
    _girder(d, leg("f", zc), leg("f", LIFT_HEAD), 5.2, OXIDE, OXIDE_DEEP, OXIDE_INK, OXIDE_LIT)
    # the legs' feet on blocks of dressed stone at the collar's corners
    for n in ("l", "f", "r"):
        x, y = feet[n]

        def foot(L, x=x, y=y):
            box(L, m, x - 0.28, y - 0.28, x + 0.28, y + 0.28, zc, zc + 9, STONE, top=STONE_LIT, right=STONE_DEEP, line=False)
        done(d, foot, rim=0.8, rim_k=0.8, deep=1.0, deep_k=0.6, lw=1.1, line=STONE_INK)
    # a ladder up the front leg's left, its rungs
    a0, a1 = leg("f", zc + 10), leg("f", LIFT_HEAD - 6)
    for side in (-7.0, -1.5):
        stroke(d, [(a0[0] + side, a0[1]), (a1[0] + side * 0.6, a1[1])], 1.2, IRON_INK)
    nr = 16
    for k in range(nr):
        p = _lerp(a0, a1, (k + 0.5) / nr)
        sc = 1.0 - 0.4 * (k + 0.5) / nr
        d.line([(p[0] - 7.0 * sc, p[1]), (p[0] - 1.5 * sc, p[1])], fill=IRON_INK, width=1.0)
    # the head: a deck across its top, a rail round it, the wheel's two bearings on trestles
    hc = [m.at(*head[n], LIFT_HEAD) for n in ("b", "r", "f", "l")]
    ex = 0.24
    deck = [m.at(head["b"][0] - ex, head["b"][1] - ex, LIFT_HEAD), m.at(head["r"][0] + ex, head["r"][1] - ex, LIFT_HEAD),
            m.at(head["f"][0] + ex, head["f"][1] + ex, LIFT_HEAD), m.at(head["l"][0] - ex, head["l"][1] + ex, LIFT_HEAD)]

    def deck_(L):
        Poly(deck).draw(L, fill=TIMBER)
        drop = [deck[3], deck[2], deck[1], (deck[1][0], deck[1][1] + 5), (deck[2][0], deck[2][1] + 5), (deck[3][0], deck[3][1] + 5)]
        Poly(drop).draw(L, fill=TIMBER_DEEP)
        for k in range(1, 5):
            t = k / 5.0
            L.line([_lerp(deck[0], deck[3], t), _lerp(deck[1], deck[2], t)], fill=TIMBER_DEEP, width=0.5)
    done(d, deck_, rim=0.8, rim_k=0.8, deep=0, lw=1.2, line=TIMBER_INK)
    del hc
    # the back rail
    for (p, q) in ((deck[3], deck[0]), (deck[0], deck[1])):
        for z in (11.0, 5.5):
            stroke(d, [(p[0], p[1] - z), (q[0], q[1] - z)], 1.0, IRON_INK)
    for p in (deck[3], deck[0], deck[1]):
        stroke(d, [p, (p[0], p[1] - 11)], 1.2, IRON_INK)
    # the wheel's trestles: an A of girder either side of it to its axle
    wcx, wcy = sx + WHEEL_DX, sy - WHEEL_Z
    for (fx, k) in ((-9.0, 0), (9.0, 1)):
        base_y = _lerp(deck[3], deck[1], 0.5)[1] + (2 if k else -2)
        for dx in (-12.0, 12.0):
            stroke(d, [(wcx + fx + dx, base_y), (wcx + fx * 0.4, wcy + 2)], 3.0, OXIDE_INK)
            stroke(d, [(wcx + fx + dx, base_y), (wcx + fx * 0.4, wcy + 2)], 1.6, OXIDE if k else back)
    _wheel(d, m, theta)
    # the front rail
    for (p, q) in ((deck[3], deck[2]), (deck[2], deck[1])):
        for z in (11.0, 5.5):
            stroke(d, [(p[0], p[1] - z), (q[0], q[1] - z)], 1.6, IRON_INK)
            stroke(d, [(p[0], p[1] - z), (q[0], q[1] - z)], 0.6, IRON_LIT)
    for p in (deck[3], deck[2], deck[1]):
        stroke(d, [p, (p[0], p[1] - 11)], 1.6, IRON_INK)
    # a raven on the rail's corner, looking down at the shaft
    bx, by = deck[3][0] + 6, deck[3][1] - 12
    cel(d, Ell(bx, by - 4, 6.0, 4.0), (44, 42, 56), sh=(1.4, 1.2), tone=(30, 28, 40), lw=0.8, line_color=(20, 18, 28))
    cel(d, Ell(bx - 5, by - 8, 3.2, 3.0), (44, 42, 56), sh=(0.8, 0.6), tone=(30, 28, 40), lw=0.8, line_color=(20, 18, 28))
    Poly([(bx - 8, by - 8.6), (bx - 12, by - 7), (bx - 8, by - 7)]).draw(d, fill=(60, 56, 60))
    Ell(bx - 6, by - 9, 0.6, 0.6).draw(d, fill=(236, 220, 150))
    Poly([(bx + 5, by - 5), (bx + 12, by - 1), (bx + 4, by - 2)]).draw(d, fill=(36, 34, 46))
    # a lamp hung from the front leg over the shaft, lit
    lx, ly = leg("f", 72)
    stroke(d, [(lx, ly), (lx - 16, ly)], 1.4, IRON_INK)
    stroke(d, [(lx - 16, ly), (lx - 16, ly + 6)], 0.8, IRON_INK)
    cel(d, RRect(lx - 20, ly + 6, lx - 12, ly + 16, 2.0), LAMP, sh=(1.6, 0.0), tone=(236, 160, 80), lw=1.0, line_color=OXIDE_INK)
    Poly([(lx - 21, ly + 6), (lx - 11, ly + 6), (lx - 16, ly + 2)]).draw(d, fill=IRON, outline=IRON_INK, width=1)
    # the signal bell on its post at the collar's left corner, its pull-wire up the leg
    px, py = m.at(-2.3, 0.3, zc)
    stroke(d, [(px, py), (px, py - 34)], 2.4, TIMBER_INK)
    stroke(d, [(px, py), (px, py - 34)], 1.2, TIMBER_LIT)
    cel(d, Poly(arc_pts(px + 4, py - 30, 5.0, 5.4, 180, 360, 8) + [(px + 10, py - 27), (px - 2, py - 27)]), (206, 160, 70),
        sh=(1.6, 0.0), tone=(150, 106, 46), lw=1.0, line_color=(90, 60, 30))
    stroke(d, [(px, py - 34), (px + 4, py - 34)], 1.6, TIMBER_INK)
    # the fence along the opening's two near sides
    for (a, b) in ((m.at(-1.75, -0.25, zc), m.at(-0.25, -0.25, zc)), (m.at(-0.25, -0.25, zc), m.at(-0.25, -1.75, zc))):
        for t in (0.0, 0.5, 1.0):
            p = _lerp(a, b, t)
            stroke(d, [p, (p[0], p[1] - 14)], 1.6, TIMBER_INK)
        for z in (13.0, 7.0):
            stroke(d, [(a[0], a[1] - z), (b[0], b[1] - z)], 2.2, TIMBER_INK)
            stroke(d, [(a[0], a[1] - z), (b[0], b[1] - z)], 1.0, (220, 190, 60))
    # the miners' helmets and a lunch pail on the boards by the right foot
    for (hx_, hy_, col) in ((0.05, -1.7, (210, 170, 60)), (0.0, -1.2, (196, 90, 60))):
        x, y = m.at(hx_, hy_, zc)
        cel(d, Poly(arc_pts(x, y - 1, 5.0, 4.6, 180, 360, 10)), col, sh=(1.4, 0.0), lw=0.9, line_color=ink(col))
        d.line([(x - 6, y - 0.6), (x + 6, y - 0.6)], fill=ink(col), width=1.2)
        Ell(x - 1.5, y - 4.2, 1.2, 1.0).draw(d, fill=(255, 240, 200))
    x, y = m.at(-0.2, -0.6, zc)
    cel(d, RRect(x - 4, y - 7, x + 4, y, 1.6), IRON_LIT, sh=(1.4, 0.0), tone=IRON, lw=0.9, line_color=IRON_INK)
    d.line(arc_pts(x, y - 7, 3.4, 3.0, 180, 360, 8), fill=IRON_INK, width=0.8)


# -- The winding house -------------------------------------------------------------------------------------------------

HOUSE_FEET = rect(3, 3)
HOUSE_AT = (6, -5)         # its anchor from the Lift's (realm_wonders.LIFT_HOUSE says the same): to the right, down a row


@landmark("lift_house", size=(290, 278), anchor=(198, 260), cells=HOUSE_FEET,
          lights=[dict(x=-34, y=-2, w=90, rgb=(1.0, 0.62, 0.3), a=0.32, mode="flicker")],
          emit=[dict(x=0, y=-240, sx=3, sy=3, kind="mist", rate=1.6, rgb=(0.5, 0.5, 0.54))])
def lift_house(d, g, m):
    """The Great Lift's winding house: an engine house of dressed stone under a slate roof, its gable to the Lift, the
    rope coming in at the gable from the wheel's top; a tall stack of brick behind it smoking; on its front an arched
    window lit with the engine's fire, the winding drum seen through its wide door, a coal heap and a shovel by it."""
    # the rope, from the wheel's top to the gable (both stood by realm_wonders: the Lift's anchor is HOUSE_AT back)
    ox, oy = m.at(-HOUSE_AT[0], -HOUSE_AT[1])
    lx, ly = ox - m.ax, oy - m.ay

    class _Lift:
        ax, ay = m.ax + lx, m.ay + ly

        @staticmethod
        def at(x, y, h=0.0):
            return (_Lift.ax + (x - y) * HW, _Lift.ay + (x + y) * HH - h)
    x0, y0, x1, y1 = -2.5, -2.5, 0.5, 0.5
    zw, zr = 84.0, 128.0      # the walls' top, the ridge
    gx, gy = m.at(-1.0, y1, 104)
    rt = lift_rope_top(_Lift, (gx, gy))
    pool(d, *m.at(-1.0, -1.0), 70, 30, 70)
    # the stack behind it: brick, banded at its top
    sx, sy = m.at(-2.0, -2.0, 0)

    def stack(L):
        body = Poly([(sx - 10, sy), (sx + 10, sy), (sx + 7.5, sy - 196), (sx - 7.5, sy - 196)])
        body.draw(L, fill=BRICK)
        for k in range(1, 25):
            yy = sy - k * 8
            L.line([(sx - 9, yy), (sx + 9, yy)], fill=BRICK_DEEP, width=0.5)
        Poly([(sx - 8.2, sy - 184), (sx + 8.2, sy - 184), (sx + 8.4, sy - 198), (sx - 8.4, sy - 198)]).draw(L, fill=IRON)
        M = L.sub()
        body.draw(M, fill=(255, 255, 255))
        band(L, M, LIGHT, 2.2, lit(BRICK, 0.6) + (255,))
        band(L, M, (1.0, 0.0), 5.0, BRICK_DEEP + (255,))
    done(d, stack, rim=0, deep=0, lw=1.3, line=ink(BRICK))
    Ell(sx, sy - 198, 8.0, 3.0).draw(d, fill=(30, 26, 30))
    # the house: its walls
    def walls(L):
        tp, lf, rf = box(L, m, x0, y0, x1, y1, 0, zw, STONE, top=STONE_LIT, left=STONE, right=STONE_DEEP, line=False)
        # its gable on the left face (along y = y1), up to the ridge
        gab = Poly([m.at(x0, y1, zw), m.at(x1, y1, zw), m.at((x0 + x1) / 2, y1, zr)])
        gab.draw(L, fill=STONE)
        # courses of dressed stone
        for k in range(1, 7):
            z = zw * k / 7.0
            L.line([m.at(x0, y1, z), m.at(x1, y1, z), m.at(x1, y0, z)], fill=mix(STONE, STONE_INK, 0.35), width=0.6)
            for j in range(6):
                t = (j + (0.5 if k % 2 else 0.0)) / 6.0
                L.line([m.at(x0 + (x1 - x0) * t, y1, z - zw / 7.0), m.at(x0 + (x1 - x0) * t, y1, z)], fill=mix(STONE, STONE_INK, 0.3), width=0.5)
                L.line([m.at(x1, y1 + (y0 - y1) * t, z - zw / 7.0), m.at(x1, y1 + (y0 - y1) * t, z)], fill=mix(STONE_DEEP, STONE_INK, 0.3), width=0.5)
        # quoins at its front corner
        for k in range(7):
            z0, z1 = zw * k / 7.0, zw * (k + 1) / 7.0
            Poly([m.at(x1 - (0.3 if k % 2 else 0.18), y1, z0), m.at(x1, y1, z0), m.at(x1, y1, z1), m.at(x1 - (0.3 if k % 2 else 0.18), y1, z1)]).draw(
                L, fill=STONE_LIT)
        # the arched window in the gable end, lit by the engine's fire
        wc = m.at(-1.0, y1, 46)
        win = Poly([(wc[0] - 12, wc[1] + 16), (wc[0] + 12, wc[1] + 16)] + arc_pts(wc[0], wc[1] - 4, 12, 12, 0, -180, 12))
        win.draw(L, fill=FORGE)
        over(L, Poly([(wc[0] - 12, wc[1] + 16), (wc[0] + 12, wc[1] + 16), (wc[0] + 12, wc[1] + 4), (wc[0] - 12, wc[1] + 4)]), FORGE_HOT + (200,))
        for t in (-4.0, 4.0):
            L.line([(wc[0] + t, wc[1] + 16), (wc[0] + t, wc[1] - 15)], fill=IRON_INK, width=1.2)
        L.line([(wc[0] - 12, wc[1] + 2), (wc[0] + 12, wc[1] + 2)], fill=IRON_INK, width=1.2)
        L.line(arc_pts(wc[0], wc[1] - 4, 12, 12, 0, -180, 12), fill=STONE_LIT, width=2.4)
        # the wide door on its right face, the drum seen in the dark inside
        dc = m.at(x1, -1.0, 0)
        door = Poly([m.at(x1, -0.4, 0), m.at(x1, -1.6, 0), m.at(x1, -1.6, 34), m.at(x1, -0.4, 34)])
        door.draw(L, fill=(40, 34, 40))
        cx_, cy_ = m.at(x1, -1.0, 16)
        Ell(cx_ - 2, cy_ - 1, 9, 11).draw(L, fill=IRON_DEEP)
        for k in range(5):
            L.line([(cx_ - 10, cy_ - 8 + k * 4), (cx_ + 6, cy_ - 11 + k * 4)], fill=ROPE, width=1.2)
        over(L, door, (255, 140, 60, 50))
        del dc
        # the hole in the gable the rope goes in at
        Ell(gx, gy, 3.2, 3.6).draw(L, fill=(30, 26, 30))
        M = L.sub()
        for p in (tp, lf, rf, gab):
            p.draw(M, fill=(255, 255, 255))
        band(L, M, LIGHT, 2.0, STONE_LIT + (255,))
    done(d, walls, rim=0, deep=0, lw=1.4, line=STONE_INK)
    # its roof: slate, two pitches from the ridge over the gable end to the back
    e = 0.22
    rA0, rA1 = m.at(x0 - e, y1 + e, zw - 3), m.at(x0 - e, y0 - e, zw - 3)
    rB0, rB1 = m.at(x1 + e, y1 + e, zw - 3), m.at(x1 + e, y0 - e, zw - 3)
    k0, k1 = m.at((x0 + x1) / 2, y1 + e, zr + 2), m.at((x0 + x1) / 2, y0 - e, zr + 2)

    def roof(L):
        Poly([k0, k1, rB1, rB0]).draw(L, fill=SLATE_DEEP)
        Poly([k0, k1, rA1, rA0]).draw(L, fill=SLATE)
        for k in range(1, 7):
            t = k / 7.0
            L.line([_lerp(k0, rA0, t), _lerp(k1, rA1, t)], fill=SLATE_DEEP, width=0.6)
            L.line([_lerp(k0, rB0, t), _lerp(k1, rB1, t)], fill=mix(SLATE_DEEP, IRON_INK, 0.4), width=0.6)
        # the bargeboard along the gable's edges
        L.line([rA0, k0, rB0], fill=TIMBER_DEEP, width=2.6)
        M = L.sub()
        Poly([k0, k1, rA1, rA0]).draw(M, fill=(255, 255, 255))
        band(L, M, LIGHT, 2.0, SLATE_LIT + (255,))
    done(d, roof, rim=0, deep=0, lw=1.4, line=ink(SLATE))
    # the rope from the wheel's top to the hole in the gable, a little sag; a pulley on a post on the way
    pts = bez(rt, ((rt[0] + gx) / 2, (rt[1] + gy) / 2 + 6), (gx, gy), 10)
    stroke(d, pts, 2.4, ROPE)
    d.line(pts, fill=(120, 120, 130), width=0.5)
    # a coal heap by its front corner, a shovel in it
    cx_, cy_ = m.at(0.35, 0.1, 0)
    blob(d, [Ell(cx_ - 4, cy_ - 4, 12, 6), Ell(cx_ + 3, cy_ - 6, 8, 5), Ell(cx_ - 1, cy_ - 9, 6, 4)], (40, 40, 48), sh=(2.0, 1.4),
         tone=(28, 28, 36), line_color=(18, 18, 24), lw=1.0)
    for k in range(5):
        Ell(cx_ - 8 + k * 4, cy_ - 6 - (k % 2) * 3, 1.0, 0.8).draw(d, fill=(110, 110, 124))
    stroke(d, [(cx_ + 2, cy_ - 8), (cx_ + 12, cy_ - 28)], 1.8, TIMBER_DEEP)
    cel(d, Poly([(cx_ - 1, cy_ - 4), (cx_ + 5, cy_ - 4), (cx_ + 5, cy_ - 10), (cx_ - 1, cy_ - 10)]), IRON_LIT, sh=(1.2, 0.0), tone=IRON,
        lw=0.8, line_color=IRON_INK)


# -- The Sleeping Giant ------------------------------------------------------------------------------------------------
#
# A cliff of grey granite standing across the screen on a band of footing (its face along the band's front row, the
# anchor that row's middle, as the Laughing Gate's and the Jaguar Gate's), which is a giant's face asleep: his features
# kept low (scripts/CLAUDE.md: a face front on wants its features low) so the whole of it is in sight from his hand, his
# shoulders running down into the ground either side, his beard the causeway's basalt columns down to the ground, firs
# growing on his crown and in his brows. His hand lies open on the ground before his chin, a landmark of its own
# (`giant_hand`), its band of footing against his.

GRANITE = (148, 148, 158)
GRANITE_LIT = (186, 186, 194)
GRANITE_DEEP = (104, 104, 120)
GRANITE_DARK = (76, 76, 92)
GRANITE_INK = (42, 42, 58)
BASALT = (90, 96, 106)           # the causeway's columns (generate_tiles: PEAK_BASALT)
BASALT_LIT = (130, 136, 148)
BASALT_DEEP = (62, 66, 78)
BASALT_JOINT = (44, 46, 54)
SPRUCE = (46, 90, 60)            # a fir's boughs (PEAK_SPRUCE)
SPRUCE_LIT = (74, 126, 82)
SPRUCE_DEEP = (30, 62, 46)
SPRUCE_INK = (18, 40, 30)
LICHEN = (198, 166, 78)
LICHEN_SAGE = (150, 174, 122)


def _band_cells(u0, u1, v0, v1):
    """The cells whose u = x - y (across the screen) and v = x + y (down it) lie in the ranges given."""
    return [((u + v) // 2, (v - u) // 2) for v in range(v0, v1 + 1) for u in range(u0, u1 + 1) if (u + v) % 2 == 0]


def _mirror(pts):
    """A shape's right half (x, z), and its left as the mirror of it: the whole outline, in order."""
    return [(-x, z) for (x, z) in reversed(pts)] + list(pts)


def _fir(d, x, y, h, k=0.0, lean=0.0):
    """A small fir standing at picture point (x, y), `h` units tall: tiers of dark boughs, lit on their left."""
    w = h * 0.42
    stroke(d, [(x, y), (x, y - h * 0.2)], max(1.4, h * 0.07), (70, 50, 40))
    tiers = 4
    for i in range(tiers):
        t0 = 0.12 + 0.8 * i / tiers
        t1 = t0 + 0.42
        ww = w * (1.0 - 0.72 * i / tiers)
        tier = Poly([(x - ww + lean * t0, y - h * t0), (x + ww + lean * t0, y - h * t0), (x + lean * t1 * 1.4, y - h * min(1.0, t1))])
        cel(d, tier, SPRUCE, sh=(ww * 0.55, 0.0), tone=SPRUCE_DEEP, lw=1.0, line_color=SPRUCE_INK, hi=(ww * 0.25, 0.0),
            hi_tone=mix(SPRUCE_LIT, SPRUCE, 0.3 + 0.3 * k))


GIANT_FEET = _band_cells(-11, 11, -4, 0)


@landmark("sleeping_giant", size=(528, 300), anchor=(264, 284), cells=GIANT_FEET,
          emit=[dict(x=-12, y=-92, sx=3, sy=2, kind="mist", rate=0.5, rgb=(0.86, 0.88, 0.92)),
                dict(x=12, y=-92, sx=3, sy=2, kind="mist", rate=0.5, rgb=(0.86, 0.88, 0.92))])
def sleeping_giant(d, g, m):
    """The Sleeping Giant: a cliff of grey granite as wide as a street is long that is a giant's face, front on, asleep:
    his eyes shut under brows like ledges with firs growing in them, a nose like a crag, a moustache of rock drooping
    over a mouth a little open, snoring (two breaths of mist from his nostrils now and then), his beard the giants'
    causeway's own basalt columns running down to the ground in steps, his ears, his shoulders sloping away into the
    ground either side, firs for his hair on his crown, a bird's nest in his ear; lichen on him, gold and sage."""
    ox, oy = m.at(0, 0)

    def S(x, z, v=0.0):
        return (ox + x, oy - z + v * HH)

    def P(pts, v=0.0):
        return Poly([S(x, z, v) for (x, z) in pts])
    for side in (-1, 1):
        pool(d, *S(side * 150, 0, 1.0), 110, 22, 60)
    # the massif: shoulders down to the ground either side, the head rising between them
    right = [(0, 238), (52, 234), (100, 222), (138, 200), (160, 172), (170, 140), (176, 112), (196, 92), (222, 64),
             (244, 34), (256, 0)]
    mass_pts = [S(x, z) for (x, z) in _cr(_mirror(right), 4)]
    mass = Poly(mass_pts + [S(256, 0), S(-256, 0)])

    def rock(L):
        mass.draw(L, fill=GRANITE)
        # the shoulders: broad faces of the cliff turned from us, a step down
        for side in (-1, 1):
            sh_ = P([(side * 170, 0), (side * 176, 112), (side * 196, 92), (side * 222, 64), (side * 244, 34), (side * 256, 0)])
            sh_.draw(L, fill=GRANITE_DEEP if side > 0 else mix(GRANITE, GRANITE_DEEP, 0.3))
            # strata across them
            for (z, ln) in ((30, 70), (58, 52), (84, 30)):
                L.line([S(side * (176 + (z / 112.0) * 0), z), S(side * (176 + ln), z - 8)], fill=GRANITE_DARK, width=1.0)
        # the cheeks and the forehead: rounded masses lit on their left
        for (x, z, rx, rz, col) in ((-112, 104, 54, 40, GRANITE), (112, 104, 54, 40, GRANITE), (0, 196, 124, 40, GRANITE)):
            sx_, sy_ = S(x, z)
            Ell(sx_, sy_, rx, rz).draw(L, fill=col)
        M = L.sub()
        mass.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (40.0, 10.0), (10.0, 6.0), shade_rgb=(196, 196, 218), core_rgb=(214, 212, 230), reflect_rgb=(70, 66, 50),
                   lit_rgb=(54, 52, 44))
        # cracks: a few long ones down the faces
        for pts in (((-150, 196), (-140, 170), (-146, 150), (-138, 128)), ((150, 196), (156, 160), (148, 136)),
                    ((-60, 232), (-52, 214), (-58, 200)), ((70, 228), (78, 210)), ((-200, 70), (-186, 54), (-192, 30)),
                    ((206, 74), (198, 50), (210, 24))):
            L.line([S(x, z) for (x, z) in pts], fill=GRANITE_DARK, width=1.1)
        # the streaks the rain has left running down him from his brows and his crown
        for (x, z0, z1) in ((-150, 150, 60), (-84, 118, 92), (138, 152, 70), (92, 116, 96), (-36, 226, 206), (30, 230, 204),
                            (-196, 84, 20), (200, 82, 26)):
            over(L, Poly([S(x - 2.5, z0), S(x + 2.5, z0), S(x + 1.2, z1), S(x - 1.2, z1)]), GRANITE_DARK + (80,))
        # lichen, gold and sage, in patches
        for (k, (x, z, r)) in enumerate(((-132, 160, 7), (-180, 96, 6), (-96, 212, 5), (120, 178, 6), (170, 120, 5),
                                          (-226, 40, 6), (216, 50, 7), (40, 226, 4), (-40, 184, 4))):
            sx_, sy_ = S(x, z)
            col = LICHEN if k % 2 == 0 else LICHEN_SAGE
            over(L, Ell(sx_, sy_, r, r * 0.7, 10), col + (200,))
            over(L, Ell(sx_ + r * 0.6, sy_ + 1, r * 0.5, r * 0.4, 8), col + (200,))
    done(d, rock, rim=0, deep=0, lw=1.8, line=GRANITE_INK)
    # his ears, either side of the head, a bird's nest in the left one
    for side in (-1, 1):
        ear = P([(side * 166, 154), (side * 186, 160), (side * 196, 146), (side * 194, 120), (side * 182, 104), (side * 170, 108)])
        cel(d, ear, GRANITE if side < 0 else GRANITE_DEEP, sh=(side * 5.0 if side > 0 else 4.0, 3.0), tone=GRANITE_DARK, lw=1.5,
            line_color=GRANITE_INK, hi=(2.0, 1.0), hi_tone=GRANITE_LIT)
        d.line([S(side * 176, 146), S(side * 186, 136), S(side * 182, 118)], fill=GRANITE_DARK, width=1.4)
    nx_, ny_ = S(-184, 152)
    blob(d, [Ell(nx_, ny_, 9, 4), Ell(nx_ - 3, ny_ - 2, 6, 3)], (150, 116, 70), sh=(1.4, 1.0), tone=(110, 82, 52),
         line_color=(70, 50, 34), lw=0.9)
    for k in range(3):
        Ell(nx_ - 4 + k * 4, ny_ - 4, 1.8, 1.4).draw(d, fill=(214, 228, 236), outline=(110, 120, 130), width=1)
    # the brows: ledges of rock over the eyes, firs and grass growing along them
    for side in (-1, 1):
        brow = P([(side * 14, 168), (side * 50, 178), (side * 96, 178), (side * 128, 164), (side * 126, 156), (side * 92, 162),
                  (side * 50, 162), (side * 16, 154)])
        cel(d, brow, GRANITE_LIT if side < 0 else GRANITE, sh=(0.0, -6.0), tone=GRANITE_DEEP, lw=1.6, line_color=GRANITE_INK,
            hi=(0.0, 2.0), hi_tone=(214, 214, 220))
    # the eyes: shut, each a heavy lid of rock with its lashes, a bag of rock under it
    for side in (-1, 1):
        lid = P([(side * 26, 150), (side * 62, 156), (side * 104, 150), (side * 110, 140), (side * 90, 128), (side * 60, 124),
                 (side * 34, 132)])
        cel(d, lid, GRANITE, sh=(side * 6.0 if side > 0 else 3.0, -4.0), tone=GRANITE_DEEP, lw=1.4, line_color=GRANITE_INK,
            hi=(0.0, 2.0), hi_tone=GRANITE_LIT)
        # the lid's edge, shut, and the lashes
        edge = [S(x, z) for (x, z) in _cr([(side * 32, 134), (side * 60, 125), (side * 92, 130), (side * 108, 141)], 5)]
        stroke(d, edge, 3.2, GRANITE_INK)
        for k in range(6):
            t = (k + 0.5) / 6.0
            p = edge[int(t * (len(edge) - 1))]
            d.line([p, (p[0] + side * (2 - k * 0.6), p[1] + 6)], fill=GRANITE_INK, width=1.6)
        d.line([S(side * 40, 116), S(side * 66, 110), S(side * 94, 116)], fill=GRANITE_DARK, width=1.2)
    # the nose: a crag from the brows down, its tip round, its nostrils dark
    nose = P([(0, 162), (14, 156), (20, 128), (28, 104), (40, 96), (36, 84), (20, 80), (0, 84), (-20, 80), (-36, 84), (-40, 96),
              (-28, 104), (-20, 128), (-14, 156)])
    cel(d, nose, GRANITE, sh=(12.0, 3.0), tone=GRANITE_DEEP, lw=1.6, line_color=GRANITE_INK, hi=(4.0, 2.0), hi_tone=GRANITE_LIT)
    for side in (-1, 1):
        Ell(*S(side * 14, 86), 7.0, 3.4).draw(d, fill=GRANITE_INK)
    over(d, Ell(*S(-12, 110), 3.4, 6), (214, 214, 222, 150))
    # the moustache: two great drooping masses of rock under the nose
    for side in (-1, 1):
        mus = P([(side * 4, 80), (side * 40, 82), (side * 80, 74), (side * 116, 56), (side * 132, 30), (side * 124, 26),
                 (side * 100, 48), (side * 64, 60), (side * 30, 64), (side * 4, 70)])
        cel(d, mus, GRANITE_LIT if side < 0 else GRANITE, sh=(side * 8.0 if side > 0 else 4.0, 5.0), tone=GRANITE_DEEP, lw=1.6,
            line_color=GRANITE_INK, hi=(0.0, -2.0), hi_tone=(210, 210, 218))
        for k in range(3):
            d.line([S(side * (30 + k * 26), 70 - k * 4), S(side * (50 + k * 28), 62 - k * 9)], fill=GRANITE_DEEP, width=1.0)
    # the mouth, a little open: snoring
    mouth = P(_mirror([(0, 62), (24, 62), (40, 58), (36, 54), (20, 52), (0, 52)]))
    mouth.draw(d, fill=(30, 28, 40), outline=GRANITE_INK, width=1)
    # the beard: the causeway's basalt columns, standing in steps from his chin down to the ground, their tops lit
    cols = []
    for k in range(-9, 10):
        x = k * 11.0
        top = 50 - abs(k) * 1.6 - (6 if k % 2 else 0) - 4 * _h(k, 2.1)
        cols.append((x, top))
    for (x, top) in sorted(cols, key=lambda c: c[1]):
        w = 5.4
        face = P([(x - w, 0), (x + w, 0), (x + w, top), (x - w, top)])
        tone_ = mix(BASALT_LIT, BASALT, 0.4) if x < -30 else (BASALT if x < 40 else BASALT_DEEP)
        face.draw(d, fill=tone_)
        Poly([S(x - w, top), S(x + w, top)]).draw(d, outline=BASALT_JOINT, width=1)
        d.line([S(x + w * 0.45, 0), S(x + w * 0.45, top)], fill=BASALT_DEEP, width=1.2)
        d.line([S(x - w * 0.6, 2), S(x - w * 0.6, top - 2)], fill=BASALT_LIT, width=0.8)
        # its hexagonal top, seen a little from above
        tx, ty = S(x, top)
        hexa = Poly([(tx - w, ty), (tx - w * 0.5, ty - 2.6), (tx + w * 0.5, ty - 2.6), (tx + w, ty), (tx + w * 0.5, ty + 2.6),
                     (tx - w * 0.5, ty + 2.6)])
        hexa.draw(d, fill=BASALT_LIT, outline=BASALT_JOINT, width=1)
        d.line([S(x - w, 0), S(x - w, top)], fill=BASALT_JOINT, width=1.0)
        d.line([S(x + w, 0), S(x + w, top)], fill=BASALT_JOINT, width=1.0)
        # a joint across it here and there
        for zz in (top * 0.35, top * 0.7):
            if _h(x, zz) < 0.5:
                d.line([S(x - w, zz), S(x + w, zz - 1.5)], fill=BASALT_JOINT, width=0.8)
    # firs: his hair along his crown, a few in his brows and on his shoulders
    firs = [(-150, 196, 30), (-128, 212, 36), (-98, 224, 40), (-62, 232, 34), (-24, 238, 42), (16, 236, 38), (56, 232, 44),
            (92, 224, 36), (124, 210, 40), (150, 194, 30), (-80, 228, 26), (78, 230, 28), (-220, 60, 26), (-206, 74, 22),
            (214, 66, 24), (232, 44, 20), (-112, 170, 16), (112, 170, 14)]
    for (k, (x, z, h)) in enumerate(sorted(firs, key=lambda f: -f[1])):
        sx_, sy_ = S(x, z - 4)
        _fir(d, sx_, sy_, h, k=_h(k, 3.3), lean=(-1.0 if x < 0 else 1.0) * 2.0)
    # grass tufts along the brows
    for side in (-1, 1):
        for k in range(5):
            x = side * (30 + k * 20)
            sx_, sy_ = S(x, 176 - abs(k - 2) * 3)
            for j in (-2, 0, 2):
                d.line([(sx_ + j, sy_), (sx_ + j * 2.2, sy_ - 6)], fill=SPRUCE_LIT, width=1.0)
    # boulders fallen at his shoulders' feet
    for (x, z, r) in ((-236, 4, 9), (-200, 2, 6), (226, 4, 8), (190, 2, 5)):
        sx_, sy_ = S(x, z)
        cel(d, Poly(arc_pts(sx_, sy_, r, r * 0.8, 180, 360, 10) + [(sx_ + r, sy_ + 2), (sx_ - r, sy_ + 2)]), GRANITE, sh=(r * 0.4, 0.0),
            tone=GRANITE_DEEP, lw=1.1, line_color=GRANITE_INK)


# -- His hand --------------------------------------------------------------------------------------------------------
#
# The giant's hand lying open on the ground before his chin, palm up, its wrist going into the ground on its right, its
# fingers lying to the left and curled up, the thumb along its front; the miners' shrine standing in its palm.

HAND_FEET = _band_cells(-4, 4, -5, 0)
HAND_AT = (6, 6)           # its anchor from the giant's (realm_wonders.GIANT_HAND says the same): before his chin, three
                           # cells clear of it


@landmark("giant_hand", size=(212, 168), anchor=(106, 150), cells=HAND_FEET,
          glow=dict(period=2600, lo=0.6, hi=1.0),
          lights=[dict(x=0, y=-6, w=120, rgb=(1.0, 0.7, 0.36), a=0.38, mode="flicker")])
def giant_hand(d, g, m):
    """The Sleeping Giant's hand, open on the ground before his chin, palm up, a hall's floor across: granite, its lines
    and its knuckles, its fingers curled up along its front and its thumb on its right; and in its palm the miners'
    shrine, a little house of dressed stone under a slate roof, an iron lantern lit under its eave, candles burning on its
    step among what the miners have left there: a horseshoe, a hammer, a miner's lamp, coins."""
    ox, oy = m.at(0, 0)

    def S(x, z, v=0.0):
        """Picture point `x` across from the anchor, `v` rows of the band down the screen from its front row (each
        HH), `z` up."""
        return (ox + x, oy + v * HH - z)
    pool(d, *S(0, 0, -2.6), 96, 30, 70)
    # the fingers, lying to the left side by side from the back (the smallest) to the front, each going out along the
    # ground from its knuckle at the palm's edge and curling up at its end, its nail turned to the left; drawn from the
    # back
    fingers = [(-5.0, 12.5, 0.84), (-3.9, 14.0, 0.98), (-2.8, 15.0, 1.02), (-1.7, 14.0, 0.92)]
    for (v, w, ln) in fingers:
        knuck = S(-34, 13, v)
        low = S(-34 - 34 * ln, 7, v + 0.2)
        tip = S(-34 - 46 * ln, 22 + 4 * ln, v)
        shape = Limb([knuck, low, tip], [w, w * 0.94, w * 0.78], cap=True, cap0=True)

        def fing(L, shape=shape, knuck=knuck, low=low, tip=tip, w=w):
            cel(L, shape, GRANITE, sh=(0.0, w * 0.4), tone=GRANITE_DEEP, hi=(0.0, -w * 0.2), hi_tone=GRANITE_LIT, line=False)
            # its knuckles' creases across it, and its nail on the curled tip
            for t in (0.35, 0.72):
                p = _lerp(knuck, low, t)
                L.line([(p[0] - 1, p[1] - w * 0.45), (p[0] + 1.5, p[1] + w * 0.45)], fill=GRANITE_DARK, width=1.0)
            Ell(tip[0] - w * 0.18, tip[1] + 1, w * 0.26, w * 0.38).draw(L, fill=GRANITE_LIT)
        done(d, fing, rim=0, deep=0, lw=1.5, line=GRANITE_INK)
    # the palm: a broad pad of granite, the hand's heel going into the ground at its right (the wrist under the
    # rubble there), the ball of the thumb along its front
    rim_pts = [(-40, -5.6), (10, -6.0), (60, -5.6), (84, -4.4), (86, -2.4), (64, -0.8), (10, -0.6), (-34, -1.0), (-46, -2.6),
               (-46, -4.6)]
    top = Poly(_cr([S(x, 16, v) for (x, v) in rim_pts], 5, closed=True))
    foot = Poly(_cr([S(x, 0 if v > -5 else 16, v) for (x, v) in rim_pts], 5, closed=True))

    def palm(L):
        foot.draw(L, fill=GRANITE_DEEP)
        for (x, v) in rim_pts:
            if v > -5:
                stroke(L, [S(x, 0, v), S(x, 16, v)], 10.0, GRANITE_DEEP)
        top.draw(L, fill=GRANITE)
        # the palm's hollow, a shade deeper, the ball of the thumb along its front, and its lines
        Ell(*S(8, 16, -3.4), 40, 12).draw(L, fill=mix(GRANITE, GRANITE_DEEP, 0.3))
        Ell(*S(20, 18, -1.6), 34, 8).draw(L, fill=GRANITE)
        for pts in (((-36, -2.2), (-6, -2.6), (30, -2.2)), ((-38, -4.6), (0, -4.9), (40, -4.6), (66, -3.6)), ((40, -1.6), (56, -2.8), (70, -4.4))):
            L.line([S(x, 16, v) for (x, v) in pts], fill=GRANITE_DARK, width=1.2)
        M = L.sub()
        top.draw(M, fill=(255, 255, 255))
        foot.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (14.0, 4.0), (4.0, 2.0), shade_rgb=(200, 200, 220), core_rgb=None, reflect_rgb=(70, 66, 50), lit_rgb=(50, 48, 40))
    done(d, palm, rim=0, deep=0, lw=1.6, line=GRANITE_INK)
    # earth and stones heaped over the wrist where it goes into the ground
    hx, hy = S(80, 0, -3.2)
    blob(d, [Ell(hx, hy - 4, 14, 9), Ell(hx + 6, hy + 4, 10, 6), Ell(hx - 6, hy - 12, 9, 6)], (124, 104, 82), sh=(3.0, 2.0),
         tone=(94, 78, 64), line_color=(60, 48, 42), lw=1.2)
    for (x, y, r) in ((-6, -2, 4.0), (4, 2, 3.2), (-2, -12, 3.0), (8, -6, 2.6)):
        cel(d, Ell(hx + x, hy + y, r, r * 0.8), GRANITE, sh=(r * 0.4, r * 0.3), tone=GRANITE_DEEP, lw=0.9, line_color=GRANITE_INK)
    for k in range(5):
        gx_, gy_ = hx - 10 + k * 5, hy - 10 + (k % 2) * 6
        for j in (-1.5, 0, 1.5):
            d.line([(gx_ + j, gy_), (gx_ + j * 2, gy_ - 5)], fill=SPRUCE_LIT, width=0.9)
    # the shrine in the palm: a little house of dressed stone, its slate roof, its door with the light in it
    sx, sy = S(6, 16, -4.0)
    hw, hd, hh = 22.0, 9.0, 30.0

    def shrine(L):
        front = Poly([(sx - hw, sy), (sx + hw, sy), (sx + hw, sy - hh), (sx - hw, sy - hh)])
        front.draw(L, fill=STONE)
        side = Poly([(sx + hw, sy), (sx + hw + hd, sy - hd * 0.5), (sx + hw + hd, sy - hh - hd * 0.5), (sx + hw, sy - hh)])
        side.draw(L, fill=STONE_DEEP)
        for k in range(1, 4):
            yy = sy - hh * k / 4.0
            L.line([(sx - hw, yy), (sx + hw, yy)], fill=mix(STONE, STONE_INK, 0.35), width=0.6)
        door = Poly([(sx - 8, sy), (sx + 8, sy)] + arc_pts(sx, sy - 16, 8, 8, 0, -180, 10))
        door.draw(L, fill=(58, 34, 30))
        # the little anvil inside it, lit from below by the candles in there
        over(L, Poly([(sx - 8, sy), (sx + 8, sy), (sx + 8, sy - 8), (sx - 8, sy - 8)]), FORGE + (150,))
        Poly([(sx - 5, sy - 6), (sx + 6, sy - 6), (sx + 4, sy - 9), (sx - 3, sy - 9)]).draw(L, fill=IRON_DEEP)
        L.line([(sx - 1, sy - 6), (sx - 1, sy - 2)], fill=IRON_DEEP, width=1.6)
        # a hammer and pick crossed over its door, cut in the stone
        L.line([(sx - 14, sy - 29), (sx + 14, sy - 22)], fill=STONE_INK, width=1.2)
        L.line([(sx + 14, sy - 29), (sx - 14, sy - 22)], fill=STONE_INK, width=1.2)
        M = L.sub()
        front.draw(M, fill=(255, 255, 255))
        band(L, M, LIGHT, 1.6, STONE_LIT + (255,))
    done(d, shrine, rim=0, deep=0, lw=1.3, line=STONE_INK)
    ridge_l, ridge_r = (sx - hw - 4, sy - hh - 20), (sx + hw + 4, sy - hh - 20)

    def roof(L):
        Poly([(sx - hw - 6, sy - hh + 2), (sx + hw + 6, sy - hh + 2), ridge_r, ridge_l]).draw(L, fill=SLATE)
        Poly([(sx + hw + 6, sy - hh + 2), (sx + hw + hd + 6, sy - hh - hd * 0.5 + 2), (ridge_r[0] + hd, ridge_r[1] - hd * 0.5),
              ridge_r]).draw(L, fill=SLATE_DEEP)
        for k in range(1, 4):
            t = k / 4.0
            a = _lerp((sx - hw - 6, sy - hh + 2), ridge_l, t)
            b = _lerp((sx + hw + 6, sy - hh + 2), ridge_r, t)
            L.line([a, b], fill=SLATE_DEEP, width=0.6)
        L.line([ridge_l, ridge_r], fill=SLATE_LIT, width=1.4)
    done(d, roof, rim=0.8, rim_k=0.8, deep=0, lw=1.3, line=ink(SLATE))
    # its lantern, iron, hung under the eave's corner, lit
    lx, ly = sx - hw - 2, sy - hh + 4
    stroke(d, [(lx, ly), (lx, ly + 4)], 0.8, IRON_INK)
    cel(d, RRect(lx - 4, ly + 4, lx + 4, ly + 14, 1.6), LAMP, sh=(1.4, 0.0), tone=(236, 160, 80), lw=1.0, line_color=IRON_INK)
    Poly([(lx - 5, ly + 4), (lx + 5, ly + 4), (lx, ly)]).draw(d, fill=IRON, outline=IRON_INK, width=1)
    # what the miners have left before it: candles burning, a horseshoe, a hammer, a miner's lamp, coins
    cx, cy = S(6, 16, -2.4)
    for (k, x) in enumerate((-30, -22, 22, 30)):
        hgt = 7 + (k % 2) * 3
        cel(d, RRect(cx + x - 1.6, cy - hgt, cx + x + 1.6, cy, 0.8), (240, 230, 210), sh=(0.8, 0.0), tone=(200, 186, 160), lw=0.7,
            line_color=(120, 100, 80))
        Ell(cx + x, cy - hgt - 2.4, 1.2, 2.2).draw(d, fill=FORGE_HOT)
        if g is not None:
            glow_dot(g, cx + x, cy - hgt - 2.4, 6, FORGE, FORGE_HOT)
    d.line(arc_pts(cx - 10, cy - 2, 4.4, 3.6, 200, 520, 10), fill=IRON, width=2.0)
    d.line(arc_pts(cx - 10, cy - 2, 4.4, 3.6, 200, 520, 10), fill=IRON_LIT, width=0.7)
    stroke(d, [(cx + 6, cy - 1), (cx + 16, cy - 4)], 1.6, TIMBER_DEEP)
    cel(d, RRect(cx + 14, cy - 7, cx + 19, cy - 1, 0.8), IRON, sh=(1.0, 0.0), tone=IRON_DEEP, lw=0.7, line_color=IRON_INK)
    for k in range(4):
        Ell(cx - 18 + k * 3.4, cy + 1 - (k % 2), 1.6, 0.9).draw(d, fill=(236, 196, 80), outline=(150, 110, 40), width=1)
    # the thumb, from the ball of the thumb along the front, out to the left and curled up
    tb, tm, tt = S(-20, 12, -0.9), S(-48, 7, -0.4), S(-62, 22, -0.8)
    thumb = Limb([tb, tm, tt], [14.0, 12.5, 10.0], cap=True, cap0=True)

    def th(L):
        cel(L, thumb, GRANITE, sh=(0.0, 5.0), tone=GRANITE_DEEP, hi=(0.0, -2.0), hi_tone=GRANITE_LIT, line=False)
        Ell(tt[0] - 2, tt[1] + 1, 3.0, 4.2).draw(L, fill=GRANITE_LIT)
        L.line([(tm[0] + 4, tm[1] - 6), (tm[0] + 6, tm[1] + 6)], fill=GRANITE_DARK, width=1.0)
    done(d, th, rim=0, deep=0, lw=1.5, line=GRANITE_INK)
    # lichen on the knuckles
    for (x, z, v) in ((-60, 12, -2.6), (40, 16, -5.2), (70, 16, -2.0)):
        over(d, Ell(*S(x, z, v), 5, 3), LICHEN + (190,))
    if g is not None:
        over(g, Poly([(sx - 8, sy), (sx + 8, sy), (sx + 8, sy - 8), (sx - 8, sy - 8)]), FORGE + (160,))
        glow_dot(g, lx, ly + 9, 14, LAMP, (255, 246, 210))
