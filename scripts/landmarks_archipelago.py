"""The Archipelago's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Drowned Galleon, a great
ship broken in two on the tide flats, and the Kraken's Reach, colossal tentacles risen out of the lagoon in a
ring round a deck. The Archipelago is a beach at noon, where lights show nothing and an added glow little, so
both are carried by colour and size against the pale sand and the bright water: dark wet timber and red sails,
the kraken's deep purple-red hide. A ship is drawn from its lines (`_ship`): points along its keel and across
it, pitched and rolled as it lies, then laid on the picture."""

import math

from generate_landmarks import (Ell, Limb, Poly, arc_pts, bez, blob, cel, clip_to, clipped, done, glow_dot, glow_shape, ink,  # noqa: F401
                                landmark, lit, mask_of, mix, over, pool, rect, shade, stroke, HW, HH)

HULL = (84, 60, 48)           # wet timber
HULL_DARK = (56, 40, 38)
HULL_LIT = (112, 82, 60)
WEED = (88, 112, 66)          # weed and barnacles along its waterline
DECK = (156, 118, 80)
DECK_DARK = (120, 88, 64)
TRIM = (196, 150, 66)         # its gilt, faded
SAIL = (196, 58, 48)
SAIL_DARK = (148, 38, 44)
SAIL_LIT = (222, 96, 74)
ROPE = (74, 58, 46)
WINDOW = (255, 206, 120)
WINDOW_CORE = (255, 244, 200)
GOLD = (246, 198, 72)
GOLD_LIT = (255, 236, 150)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


class _Ship:
    """A ship's frame: `s` cells along its keel from its stern, `b` across it (+ toward +y), `z` units up;
    laid with its stern at cell (x0, y0) from the anchor, its keel along +x, pitched `pitch` degrees (its bow
    up) about s = `pivot` and rolled `roll` degrees (its deck turned toward +y)."""

    def __init__(self, m, x0, y0, pitch=0.0, roll=0.0, pivot=0.0, sink=0.0):
        self.m, self.x0, self.y0 = m, x0, y0
        self.p, self.r = math.radians(pitch), math.radians(roll)
        self.pivot, self.sink = pivot, sink

    def at(self, s, b, z):
        C = 24.5
        # roll about the keel, then pitch about s = pivot, in true lengths
        bb, zz = b * C, z
        bb, zz = bb * math.cos(self.r) - zz * math.sin(self.r), bb * math.sin(self.r) + zz * math.cos(self.r)
        ss = (s - self.pivot) * C
        ss, zz = ss * math.cos(self.p) - zz * math.sin(self.p), ss * math.sin(self.p) + zz * math.cos(self.p)
        return self.m.at(self.x0 + self.pivot + ss / C, self.y0 + bb / C, zz - self.sink)


def _beam(s, length, bow):
    """Half the ship's breadth at `s` along it: full amidships, narrowing to a point at its bow (if this part
    of it has the bow) and a little at its stern."""
    t = s / length
    if bow:
        return 1.6 * min(1.0, (1.0 - t) * 2.2) ** 0.7 if t < 1 else 0.0
    return 1.6 * (0.8 + 0.2 * min(1.0, t * 3.0))


def _hull(d, sh, s0, s1, length, bow, sheer, keel, broken=None, ports=True):
    """The hull of a ship from s0 to s1 (its whole length `length`), its sheer (the deck's edge) at `sheer(s)`
    units up and its keel at `keel(s)`: the near side in wet timber, planked, weed along its foot, a band of
    gilt under its rail, gunports; its deck seen over the rail; its broken end (`broken`: 's0' or 's1') a
    jagged edge of planks with its ribs standing out of it. Returns the outline of its side and deck."""
    n = 14
    ss = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    near_top = [sh.at(s, _beam(s, length, bow), sheer(s)) for s in ss]
    far_top = [sh.at(s, -_beam(s, length, bow), sheer(s)) for s in ss]
    near_foot = [sh.at(s, _beam(s, length, bow) * 0.8, keel(s) + 6) for s in ss]
    # the deck, over the rail
    deck = Poly(near_top + far_top[::-1])
    cel(d, deck, DECK, sh=None, lw=1.2, line_color=ink(DECK))
    for i in range(1, 5):
        f = i / 5.0
        d.line([((a[0] * f + b_[0] * (1 - f)), (a[1] * f + b_[1] * (1 - f))) for (a, b_) in zip(near_top, far_top)],
               fill=mix(ink(DECK), DECK, 0.5), width=0.7)
    # the far rail, a strip of bulwark
    far_rail = Poly(far_top + [(x, y - 8) for (x, y) in far_top[::-1]])
    cel(d, far_rail, HULL_LIT, sh=None, lw=1.0, line_color=ink(HULL))
    # its near side
    side = Poly(near_top + near_foot[::-1])
    cel(d, side, HULL, sh=None, lw=1.5, line_color=ink(HULL),
        regions=[(Poly(near_foot + [(x, y - 14) for (x, y) in near_foot[::-1]]), WEED)])
    k = mix(ink(HULL), HULL, 0.4)
    # its strakes: each plank's seam dark, the plank under it lit along its top edge, wet gleams along them
    for f in (0.22, 0.42, 0.62, 0.8):
        pts = [((a[0] * (1 - f) + b_[0] * f), (a[1] * (1 - f) + b_[1] * f)) for (a, b_) in zip(near_top, near_foot)]
        clipped(d, side, lambda l, pts=pts: (l.line(pts, fill=k, width=0.9), l.line([(x, y + 1.3) for (x, y) in pts], fill=HULL_LIT, width=0.8)))
    for (j, f) in enumerate((0.32, 0.52, 0.72)):
        pts = [((a[0] * (1 - f) + b_[0] * f), (a[1] * (1 - f) + b_[1] * f)) for (a, b_) in zip(near_top, near_foot)]
        seg = pts[2 + j * 3:5 + j * 3]
        clipped(d, side, lambda l, seg=seg: l.line([(x, y - 2.4) for (x, y) in seg], fill=(156, 122, 92), width=1.2))
    band = [(x, y + 6) for (x, y) in near_top]
    clipped(d, side, lambda l: (l.line(band, fill=TRIM, width=3.0), l.line([(x, y - 0.9) for (x, y) in band], fill=GOLD_LIT, width=0.9)))
    # barnacles in the weed along its foot
    for i in range(1, n):
        (x, y) = near_foot[i]
        for (u, v) in ((-2, -5), (2.5, -9), (0, -3)):
            if _h(i, u + v) < 0.55:
                clipped(d, side, lambda l, x=x, y=y, u=u, v=v: (Ell(x + u, y + v, 1.6, 1.2).draw(l, fill=(214, 210, 196)),
                                                                Ell(x + u, y + v - 0.2, 0.6, 0.4).draw(l, fill=(110, 106, 100))))
    if ports:
        for i in range(1, n, 2):
            (x, y) = band[i]
            if broken and ((broken == "s0" and i < 3) or (broken == "s1" and i > n - 3)):
                continue
            clipped(d, side, lambda l, x=x, y=y: Poly([(x - 3.5, y + 6), (x + 3.5, y + 9.5), (x + 3.5, y + 17), (x - 3.5, y + 13.5)]).draw(
                l, fill=(30, 22, 22)))
            # its lid, painted red, hung open over it
            clipped(d, side, lambda l, x=x, y=y: Poly([(x - 4.5, y + 5.6), (x + 4.5, y + 9.4), (x + 4.5, y + 7.4), (x - 4.5, y + 3.4)]).draw(
                l, fill=SAIL))
    # its broken end: ribs standing out of the torn planks
    if broken:
        s = s0 if broken == "s0" else s1
        sgn = 1 if broken == "s0" else -1
        for j in range(4):
            sj = s + sgn * j * 0.28
            b = _beam(sj, length, bow)
            pts = [sh.at(sj, b * f, keel(sj) + 6 + (sheer(sj) + 14 * _h(j, 2) - keel(sj) - 6) * (1 - abs(f) ** 2) ** 0.5)
                   for f in (1.0, 0.7, 0.3, 0.0, -0.3, -0.7, -1.0)]
            cel(d, Limb(pts, [3.2] * len(pts), cap=True, cap0=True), HULL_LIT if j % 2 else HULL, sh=None, lw=1.0)
        # the torn planks: a jagged end to the side
        top, foot = sh.at(s, _beam(s, length, bow), sheer(s)), sh.at(s, _beam(s, length, bow) * 0.8, keel(s) + 6)
        jag = []
        for i in range(7):
            f = i / 6.0
            x = top[0] * (1 - f) + foot[0] * f + sgn * (6 + 9 * _h(i, 5.5)) * (1 if i % 2 else 0.3)
            y = top[1] * (1 - f) + foot[1] * f
            jag.append((x, y))
        cel(d, Poly([top] + jag + [foot]), HULL_DARK, sh=None, lw=1.2, line_color=ink(HULL))
    return side, deck


def _mast(d, sh, s, z0, height, yards, sails, torn=0.0, lean=0.0):
    """A mast stepped at `s` on the deck (at `z0` up), `height` tall: its yards across it at each of `yards`
    (fractions of its height, each with its half-span in cells), a red sail hung from each that `sails` says,
    torn (`torn`, 0 to 1) and shrouds down to the rail. Returns its top."""
    foot = sh.at(s, 0, z0)
    top = sh.at(s + lean, 0, z0 + height)
    stroke(d, [foot, top], 5.0, HULL_DARK)
    stroke(d, [foot, top], 3.4, HULL_LIT)
    tops = []
    for i, (f, span) in enumerate(yards):
        z = z0 + height * f
        a, b = sh.at(s + lean * f, span, z), sh.at(s + lean * f, -span, z)
        tops.append((a, b, z, span))
    for i, ((a, b, z, span), sail) in enumerate(zip(tops, sails)):
        if not sail:
            continue
        lower = tops[i + 1] if i + 1 < len(tops) else None
        drop = (z - (lower[2] if lower else z0 + 26)) * 0.92
        sa, sb = sh.at(s, span * 0.95, z - drop), sh.at(s, -span * 0.95, z - drop)
        belly = 7 + 4 * i
        rag = [(sa[0] * (1 - t) + sb[0] * t, sa[1] * (1 - t) + sb[1] * t + belly * math.sin(t * math.pi)
                - (10 * _h(i, t * 9) if torn and 0.2 < t < 0.9 else 0)) for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        shape = Poly([a] + [((a[0] * (1 - t) + b[0] * t), (a[1] * (1 - t) + b[1] * t) + 3 * math.sin(t * math.pi)) for t in (0.25, 0.5, 0.75)]
                     + [b] + rag[::-1])
        cel(d, shape, SAIL, sh=(0.0, -3.0), tone=SAIL_DARK, lw=1.4, hi=(0.0, 2.2), hi_tone=SAIL_LIT)
        # its cloths, seamed down it, and on the great sail the ship's sun in gold
        for t in (0.2, 0.4, 0.6, 0.8):
            pa = (a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t + 3 * math.sin(t * math.pi))
            pb = (rag[int(round(t * 5))][0], rag[int(round(t * 5))][1] - 2)
            clipped(d, shape, lambda l, pa=pa, pb=pb: l.line([pa, pb], fill=SAIL_DARK, width=0.7))
        if i == 0 and span > 2.0:
            sx_, sy_ = (a[0] + b[0]) / 2 + 2, (a[1] + b[1]) / 2 + drop * 0.42
            clipped(d, shape, lambda l, sx_=sx_, sy_=sy_: ([l.line([(sx_, sy_), (sx_ + 15 * math.cos(math.radians(q)), sy_ + 15 * math.sin(math.radians(q)))],
                                                                    fill=GOLD, width=2.2) for q in range(0, 360, 30)],
                                                            Ell(sx_, sy_, 8, 8).draw(l, fill=GOLD, outline=shade(GOLD, 1.0), width=1.0),
                                                            Ell(sx_ - 2, sy_ - 2, 3, 3).draw(l, fill=GOLD_LIT)))
        if torn:
            hx, hy = (a[0] + b[0]) / 2 + 6, (a[1] + b[1]) / 2 + drop * 0.45
            Ell(hx, hy, 6, 4).draw(d, fill=(0, 0, 0, 0))
        d.line([(a[0] * 0.6 + b[0] * 0.4, a[1] * 0.6 + b[1] * 0.4 + 3), (rag[2][0], rag[2][1] - 4)], fill=SAIL_LIT, width=1.2)
    for (a, b, z, span) in tops:
        stroke(d, [a, b], 3.2, HULL_DARK)
    return top


# -- The Drowned Galleon ---------------------------------------------------------------------------------

SHIP = 16.0      # the galleon's length, in cells: its stern half the first 8 of it, its bow half the last 7


def _stern_sheer(s):
    return 92 + 50 * max(0.0, 1.0 - s / 3.0) ** 1.4


@landmark("galleon_stern", size=(320, 470), anchor=(186, 430), cells=rect(8, 3),
          glow=dict(period=2200, lo=0.5, hi=1.0),
          lights=[dict(x=-118, y=-160, w=110, rgb=(1.0, 0.78, 0.42), a=0.5, mode="flicker")])
def galleon_stern(d, g, m):
    """The galleon's stern half, settled on the flats and leaning: its castle at its far end with its windows
    and a lantern on its taffrail still lit, its mainmast standing with its red sails torn, its timbers wet and
    weeded where the tide comes up them, its planks torn off at the break and its ribs standing out of them."""
    sh = _Ship(m, -7.5, -1.0, roll=10.0)
    pool(d, *[v + o for (v, o) in zip(m.at(-3.5, -1.0), (8, 6))], 90, 28, 70)
    keel = (lambda s: 0.0)
    side, deck = _hull(d, sh, 0.0, 8.0, SHIP, False, _stern_sheer, keel, broken="s1")
    # its castle: a house on its deck at its stern, its windows lit, a lantern on its rail
    c0, c1, ch = 0.15, 2.8, 62
    zc = (lambda s: _stern_sheer(s))
    face = Poly([sh.at(c0, 1.45, zc(c0) + ch), sh.at(c1, 1.45, zc(c1) + ch), sh.at(c1, 1.45, zc(c1)), sh.at(c0, 1.45, zc(c0))])
    roof = Poly([sh.at(c0, 1.45, zc(c0) + ch), sh.at(c1, 1.45, zc(c1) + ch), sh.at(c1, -1.45, zc(c1) + ch), sh.at(c0, -1.45, zc(c0) + ch)])
    front = Poly([sh.at(c1, 1.45, zc(c1) + ch), sh.at(c1, -1.45, zc(c1) + ch), sh.at(c1, -1.45, zc(c1)), sh.at(c1, 1.45, zc(c1))])
    cel(d, front, HULL_DARK, sh=None, lw=1.3, line_color=ink(HULL))
    # a door into the castle off the deck, and a window over it, dim
    door = Poly([sh.at(c1, 0.5, zc(c1)), sh.at(c1, 0.5, zc(c1) + 34), sh.at(c1, -0.1, zc(c1) + 38), sh.at(c1, -0.6, zc(c1) + 34), sh.at(c1, -0.6, zc(c1))])
    door.draw(d, fill=(40, 26, 24), outline=(110, 80, 56), width=1.2)
    win2 = Poly([sh.at(c1, 1.15, zc(c1) + 26), sh.at(c1, 0.75, zc(c1) + 26), sh.at(c1, 0.75, zc(c1) + 44), sh.at(c1, 1.15, zc(c1) + 44)])
    win2.draw(d, fill=(214, 150, 84), outline=(60, 40, 30), width=1.1)
    cel(d, face, HULL, sh=None, lw=1.4, line_color=ink(HULL))
    cel(d, roof, DECK_DARK, sh=None, lw=1.2, line_color=ink(DECK))
    clipped(d, face, lambda l: l.line([sh.at(c0, 1.45, zc(c0) + ch - 6), sh.at(c1, 1.45, zc(c1) + ch - 6)], fill=TRIM, width=2.6))
    wins = []
    for i in range(3):
        s = c0 + 0.45 + i * 0.75
        z = zc(s) + 14
        w = Poly([sh.at(s, 1.46, z + 20), sh.at(s + 0.42, 1.46, z + 20), sh.at(s + 0.42, 1.46, z), sh.at(s, 1.46, z)])
        w.draw(d, fill=WINDOW, outline=(60, 40, 30), width=1.2)
        a, b = sh.at(s + 0.21, 1.46, z + 20), sh.at(s + 0.21, 1.46, z)
        d.line([a, b], fill=(90, 60, 40), width=0.9)
        wins.append(w)
    # the gallery's rail round the castle's roof
    for t in range(6):
        s = c0 + (c1 - c0) * t / 5
        d.line([sh.at(s, 1.45, zc(s) + ch), sh.at(s, 1.45, zc(s) + ch + 10)], fill=HULL_DARK, width=1.4)
    d.line([sh.at(c0, 1.45, zc(c0) + ch + 10), sh.at(c1, 1.45, zc(c1) + ch + 10)], fill=HULL_DARK, width=1.8)
    # its lantern, on a post at the taffrail
    lp, lt = sh.at(0.4, 0.9, zc(0.4) + ch), sh.at(0.4, 0.9, zc(0.4) + ch + 34)
    stroke(d, [lp, lt], 2.4, HULL_DARK)
    lx, ly = lt
    cel(d, Poly([(lx - 5, ly + 2), (lx + 5, ly + 2), (lx + 6, ly + 10), (lx + 5, ly + 18), (lx - 5, ly + 18), (lx - 6, ly + 10)]),
        WINDOW, sh=(1.4, 0.0), tone=(255, 170, 80), lw=1.0, line_color=(90, 56, 34))
    d.line([(lx - 6.5, ly + 2), (lx + 6.5, ly + 2)], fill=(70, 48, 36), width=1.8)
    Ell(lx, ly + 10, 2.2, 2.8).draw(d, fill=WINDOW_CORE)
    # its masts: the mizzen on the castle, the main amidships, both leaning with it
    _mast(d, sh, 1.6, zc(1.6) + ch, 130, [(0.62, 1.3), (0.95, 1.0)], [True, False], torn=0.6)
    top = _mast(d, sh, 5.6, 92, 268, [(0.42, 2.4), (0.74, 1.85), (0.97, 1.2)], [True, True, False], torn=0.8)
    # its rigging: shrouds from the masts' tops to its rails, a stay forward broken and trailing
    for (s, z, mt) in ((5.6, 92, top),):
        for (rs, rb) in ((4.4, 1.55), (6.6, 1.55), (4.6, -1.55), (6.8, -1.55)):
            d.line([mt, sh.at(rs, rb, _stern_sheer(rs))], fill=ROPE, width=0.9)
    d.line([top, sh.at(8.6, 0.2, 40), sh.at(8.9, 0.5, 6)], fill=ROPE, width=0.9)
    # lit: its windows and its lantern
    for w in wins + [win2]:
        glow_shape(g, w, WINDOW, 220)
    glow_dot(g, lx, ly + 10, 22, WINDOW, WINDOW_CORE)
    glow_dot(g, *sh.at(1.2, 1.5, zc(1.2) + 24), 34, (255, 170, 80))


def _bow_sheer(s):
    return 90 + 36 * max(0.0, (s - 13.0) / 3.0) ** 1.6


BOW_FOOT = 4    # the bow half stands on its broken end, this many cells along x: the rest of it is reared up over
                # heads, and the ground under it is open (`under`), to walk under its keel


@landmark("galleon_bow", size=(340, 400), anchor=(130, 350), cells=rect(BOW_FOOT, 3),
          under=[(x, y) for x in (1, 2) for y in (0, -1, -2)])
def galleon_bow(d, g, m):
    """The galleon's bow half, reared up off the flats where it broke, its broken end dug into the sand and
    its stem high over the heads of whoever walks under it: its figurehead (a gilded maiden, her arms back)
    under its bowsprit, its foremast snapped off with a yard hung askew from it and a rag of red sail, its
    planks torn at the break and its ribs standing out of them."""
    sh = _Ship(m, -BOW_FOOT + 0.5 - 9.0, -1.0, pitch=31.0, pivot=9.0, sink=4.0)
    pool(d, *[v + o for (v, o) in zip(m.at(-1.5, -1.0), (6, 4))], 52, 22, 70)
    keel = (lambda s: 0.0)
    _hull(d, sh, 9.0, 15.6, SHIP, True, _bow_sheer, keel, broken="s0")
    # its stem, curving up to its bow
    stem = [sh.at(15.4, 0, 6), sh.at(15.9, 0, 40), sh.at(16.1, 0, _bow_sheer(16.0) + 10)]
    cel(d, Limb(stem, [5, 5, 4], cap=True, cap0=True), HULL_DARK, sh=None, lw=1.2)
    # its bowsprit, and its figurehead under it
    bs0, bs1 = sh.at(15.4, 0, _bow_sheer(15.4) + 4), sh.at(18.0, 0, _bow_sheer(16.0) + 44)
    stroke(d, [bs0, bs1], 6.0, HULL_DARK)
    stroke(d, [bs0, bs1], 4.0, HULL_LIT)
    fx, fy = sh.at(16.1, 0, _bow_sheer(16.0) - 12)
    body = Poly([(fx - 4, fy + 18), (fx - 2, fy + 2), (fx + 4, fy - 12), (fx + 12, fy - 22), (fx + 16, fy - 16), (fx + 10, fy - 6), (fx + 8, fy + 8),
                 (fx + 4, fy + 22)])
    cel(d, body, TRIM, sh=(1.6, 0.0), tone=shade(TRIM, 1.2), lw=1.2)
    cel(d, Ell(fx + 14, fy - 26, 5.5, 6.5), TRIM, sh=(1.4, 1.0), tone=shade(TRIM, 1.2), lw=1.1)
    d.line([(fx + 12, fy - 18), (fx + 2, fy - 30), (fx - 6, fy - 26)], fill=shade(TRIM, 1.4), width=2.4)
    d.line([(fx + 13, fy - 30), (fx + 6, fy - 38), (fx + 2, fy - 36)], fill=shade(TRIM, 1.0), width=2.0)
    # its foremast, snapped off, a yard hung askew from it, a rag of sail
    foot, snap = sh.at(12.2, 0, 90), sh.at(12.2, 0, 184)
    stroke(d, [foot, snap], 5.0, HULL_DARK)
    stroke(d, [foot, snap], 3.4, HULL_LIT)
    sx, sy = snap
    cel(d, Poly([(sx - 3, sy + 2), (sx - 2, sy - 9), (sx + 1, sy - 3), (sx + 3, sy - 12), (sx + 4, sy + 2)]), HULL_LIT, sh=None, lw=0.9)
    ya, yb = sh.at(12.2, 2.0, 172), sh.at(12.2, -1.7, 122)
    rag = Poly([ya, ((ya[0] + yb[0]) / 2, (ya[1] + yb[1]) / 2 + 2), (yb[0] + 4, yb[1] + 30), ((ya[0] + yb[0]) / 2 - 4, (ya[1] + yb[1]) / 2 + 40),
                (ya[0] - 2, ya[1] + 34)])
    cel(d, rag, SAIL, sh=(0.0, -3.0), tone=SAIL_DARK, lw=1.2)
    stroke(d, [ya, yb], 3.2, HULL_DARK)
    for (rs, rb) in ((11.0, 1.55), (13.2, 1.45), (11.2, -1.55)):
        d.line([snap, sh.at(rs, rb, _bow_sheer(rs))], fill=ROPE, width=0.9)
    d.line([snap, ((snap[0] + bs1[0]) / 2, (snap[1] + bs1[1]) / 2 + 30), bs1], fill=ROPE, width=0.9)


@landmark("galleon_cargo", size=(150, 120), anchor=(80, 100), cells=rect(2, 2),
          glow=dict(period=1900, lo=0.4, hi=1.0, blend="over"))
def galleon_cargo(d, g, m):
    """Its cargo, spilled at the break: chests burst open with their gold gleaming, a barrel stove in."""
    pool(d, *[v + o for (v, o) in zip(m.at(-0.5, -0.5), (4, 3))], 46, 18, 60)
    # a barrel on its side
    bx, by = m.at(-1.0, -0.4)
    cel(d, Poly(arc_pts(bx - 12, by - 12, 7, 12, 90, 270, 10) + arc_pts(bx + 12, by - 12, 7, 12, 270, 450, 10)), HULL_LIT, sh=(2.0, 1.5),
        tone=HULL, lw=1.2)
    for ox in (-6, 6):
        d.line([(bx + ox, by - 24), (bx + ox, by)], fill=(60, 54, 50), width=1.6)
    cel(d, Ell(bx + 12, by - 12, 7, 12), DECK_DARK, sh=None, lw=1.1)

    def chest(cx, cy, w, open_=True, tilt=0.0):
        x, y = m.at(cx, cy)
        body = Poly([(x - w, y - 4 + tilt), (x + w, y - 4 - tilt), (x + w, y - 18 - tilt), (x - w, y - 18 + tilt)])
        cel(d, body, (120, 76, 44), sh=(2.0, 0.0), tone=(92, 58, 38), lw=1.2)
        d.line([(x - w, y - 11 + tilt), (x + w, y - 11 - tilt)], fill=TRIM, width=1.6)
        heap = Poly(arc_pts(x, y - 18, w * 0.92, 7, 180, 360, 10))
        cel(d, heap, GOLD, sh=(1.0, 0.0), tone=shade(GOLD, 0.8), lw=1.0)
        for i in range(5):
            Ell(x - w * 0.6 + i * w * 0.3, y - 21 - 2 * _h(i, cx), 2.2, 1.4).draw(d, fill=GOLD_LIT)
        if open_:
            lid = Poly([(x - w, y - 18 + tilt), (x + w, y - 18 - tilt), (x + w + 2, y - 34 - tilt), (x - w + 2, y - 34 + tilt)])
            cel(d, lid, (132, 84, 50), sh=(1.6, 0.0), tone=(100, 64, 40), lw=1.2)
            d.line([(x - w + 1, y - 26 + tilt), (x + w + 1, y - 26 - tilt)], fill=TRIM, width=1.4)
        return x, y - 21
    g1 = chest(-0.45, -0.95, 17, tilt=1.0)
    g2 = chest(0.25, 0.1, 14, tilt=-1.5)
    # a string of pearls spilled out of the near chest, and a jewelled cup lying on its side
    px_, py_ = m.at(0.35, 0.45)
    for i in range(9):
        t = i / 8.0
        x_, y_ = px_ - 14 + 18 * t, py_ - 3 + 4 * math.sin(t * 5.0)
        cel(d, Ell(x_, y_, 1.6, 1.4), (246, 242, 236), sh=(0.4, 0.4), tone=(196, 200, 216), lw=0.5, line_color=(130, 130, 150))
    cx_, cy_ = m.at(-0.8, 0.35)
    cel(d, Poly([(cx_ - 7, cy_ - 4), (cx_ + 3, cy_ - 7), (cx_ + 4, cy_ - 1), (cx_ - 6, cy_ + 2)]), GOLD, sh=(0.0, -1.2), tone=shade(GOLD, 0.8),
        hi=(0.0, 0.8), hi_tone=GOLD_LIT, lw=1.0)
    cel(d, Ell(cx_ + 3.6, cy_ - 4, 2.0, 3.4), shade(GOLD, 0.6), sh=None, lw=0.9)
    Ell(cx_ - 2, cy_ - 2.4, 1.2, 1.0).draw(d, fill=(220, 50, 70))
    # coins spilled on the sand
    coins = []
    for i in range(9):
        x, y = m.at(-0.2 + 0.7 * (_h(i, 1.1) - 0.5) * 2, 0.15 + 0.4 * (_h(i, 2.2) - 0.5))
        Ell(x, y - 1, 2.6, 1.5).draw(d, fill=GOLD, outline=shade(GOLD, 1.6), width=0.6)
        Ell(x - 0.8, y - 1.5, 1.0, 0.5).draw(d, fill=GOLD_LIT)
        coins.append((x, y - 1))
    # lit: the gold's gleam
    for (x, y) in (g1, g2):
        glow_dot(g, x, y, 14, GOLD_LIT, (255, 255, 230))
    for (x, y) in coins[::3]:
        glow_dot(g, x, y, 5, GOLD_LIT)


# -- The Kraken's Reach ----------------------------------------------------------------------------------

HIDE = (146, 50, 92)          # the kraken's hide: a deep purple-red
HIDE_LIT = (190, 82, 120)
HIDE_DARK = (98, 30, 72)
BELLY = (236, 150, 168)       # its underside, where the suckers are
BELLY_SHADE = (204, 110, 140)
SUCKER = (250, 210, 214)
SUCKER_DARK = (172, 74, 112)
FOAM = (244, 252, 255)
FOAM_SHADE = (190, 224, 242)
FOAM_INK = (96, 156, 196)
IRON = (70, 74, 84)
IRON_LIT = (122, 128, 142)
IRON_DARK = (48, 50, 60)
RUST = (170, 92, 56)


def _foam(d, x, y, rx, ry, half=None):
    """The water churned white about something standing up out of it: its far half (`half="back"`, before
    the thing is drawn), its near half ("front", after), or all of it; droplets flung off its near edge."""
    angles = range(0, 360, 40) if half is None else (range(180, 361, 30) if half == "back" else range(0, 181, 30))

    def lay(L):
        blob(L, [Ell(x + rx * 0.72 * math.cos(math.radians(a)), y + ry * 0.72 * math.sin(math.radians(a)), rx * 0.42 * (0.85 + 0.15 * _h(a, x)),
                     ry * 0.52) for a in angles], FOAM, sh=(0.0, -1.6), tone=FOAM_SHADE, line=False)
        if half != "back":
            for k in range(3):
                a = math.radians(55 + k * 35)
                Ell(x + rx * 0.95 * math.cos(a), y + ry * 1.1 * math.sin(a) + 1, 1.6, 1.2).draw(L, fill=FOAM)
    done(d, lay, rim=0, deep=0, lw=1.0, line=FOAM_INK)


def _normals(pts):
    out = []
    n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        out.append((-dy / ln, dx / ln))
    return out


def _tentacle(d, pts, w0, side, suckers=9, tip_curl=True, widths=None):
    """A tentacle along `pts` (a curve from the water up), `w0` units across at its foot and tapering to a
    point: its back in the kraken's purple-red, lit down its left with a wet gloss and freckled darker, its
    pale underside along the side `side` (+1 its right, -1 its left as it rises) with its suckers in a row, rings
    lit round a dark cup, smaller toward its tip; inked round whole."""
    n = len(pts)
    widths = widths or [w0 * (1.0 - 0.92 * (i / (n - 1)) ** 1.15) for i in range(n)]
    nm = _normals(pts)
    body = Limb(pts, widths, cap=True, cap0=False)

    def lay(L):
        cel(L, body, HIDE, sh=(w0 * 0.22, 0.0), tone=HIDE_DARK, line=False)
        # its underside: a band along the `side` edge
        inner = [(x + nx * side * w * 0.38, y + ny * side * w * 0.38) for ((x, y), (nx, ny), w) in zip(pts, nm, widths)]
        outer = [(x + nx * side * w * 1.1, y + ny * side * w * 1.1) for ((x, y), (nx, ny), w) in zip(pts, nm, widths)]
        clipped(L, body, lambda Q: Poly(inner + outer[::-1]).draw(Q, fill=BELLY))
        clipped(L, body, lambda Q: Poly([(x + nx * side * w * 0.86, y + ny * side * w * 0.86) for ((x, y), (nx, ny), w) in zip(pts, nm, widths)] +
                                        outer[::-1]).draw(Q, fill=BELLY_SHADE))
        # a lit band down its back's left, and a wet gloss in it
        back = -side
        lit_l = [(x + nx * back * w * 0.3, y + ny * back * w * 0.3) for ((x, y), (nx, ny), w) in zip(pts, nm, widths)]
        lit_o = [(x + nx * back * w * 0.8, y + ny * back * w * 0.8) for ((x, y), (nx, ny), w) in zip(pts, nm, widths)]
        if side > 0:
            clipped(L, body, lambda Q: Poly(lit_l + lit_o[::-1]).draw(Q, fill=HIDE_LIT))
            L.line([(x + nx * back * w * 0.5, y + ny * back * w * 0.5) for ((x, y), (nx, ny), w) in list(zip(pts, nm, widths))[1:n // 2]],
                   fill=(250, 200, 220), width=max(1.0, w0 * 0.08))
        # freckles on its back
        for i in range(2, n - 3, 2):
            (x, y), (nx, ny), w = pts[i], nm[i], widths[i]
            for (f, r) in ((-0.35, 0.12), (-0.62, 0.08)):
                Ell(x + nx * side * w * f, y + ny * side * w * f + (i % 3), w * r, w * r * 0.8).draw(L, fill=HIDE_DARK)
        # its suckers, down its underside, smaller toward its tip
        for k in range(suckers):
            t = 0.06 + 0.86 * k / max(1, suckers - 1)
            i = min(n - 2, int(t * (n - 1)))
            f = t * (n - 1) - i
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            w = widths[i] * (1 - f) + widths[i + 1] * f
            nx, ny = nm[i]
            sx, sy = x + nx * side * w * 0.68, y + ny * side * w * 0.68
            r = max(1.5, w * 0.3)
            cel(L, Ell(sx, sy, r, r * 0.82), SUCKER, sh=(r * 0.2, r * 0.2), tone=BELLY, line=False)
            L.line(arc_pts(sx, sy, r, r * 0.82, 0, 360, 12), fill=SUCKER_DARK, width=max(0.5, r * 0.18))
            Ell(sx + r * 0.1, sy + r * 0.1, r * 0.42, r * 0.34).draw(L, fill=SUCKER_DARK)
            Ell(sx - r * 0.4, sy - r * 0.36, r * 0.22, r * 0.16).draw(L, fill=(255, 250, 250))
    done(d, lay, rim=1.0, rim_k=0.6, deep=0, lw=1.6, line=ink(HIDE_DARK))


def _curl(x, y, h, side, sway=18.0, r=None, turn=300.0):
    """The line a tentacle rises along from (x, y), `h` high to the top of its curl: swaying one way and the
    other as it rises, then curling over toward `side` (+1 right, -1 left) in a spiral that tightens to its
    tip. Returns its points and the spiral's middle."""
    r = r or h * 0.15
    top = (x + side * sway * 0.6, y - h + r)
    stem = bez((x, y), (x - side * sway, y - h * 0.45), top, 10)
    cx, cy = top[0] + side * r, top[1]
    spiral = []
    for i in range(1, 15):
        t = i / 14.0
        a = math.radians(180.0 + turn * t)          # from the stem's top, over the spiral's crown and round
        rr = r * (1 - 0.68 * t)
        spiral.append((cx + side * rr * math.cos(a) * -1 * -1 if side > 0 else cx - rr * math.cos(a), cy + rr * math.sin(a)))
    return stem + spiral, (cx, cy)


def _rise(x, y, h, lean, curl, n=12):
    """The curve a tentacle rises along from (x, y), `h` high: leaning `lean` units sideways by its top,
    and curling over by `curl` units at its tip (the sign the way it curls)."""
    pts = []
    for i in range(n):
        t = i / (n - 1)
        px = x + lean * t ** 1.6 + curl * max(0.0, t - 0.6) ** 2 * 6.0
        py = y - h * math.sin(t * math.pi * 0.5) ** 0.85 + (abs(curl) * 1.6 * max(0.0, t - 0.78) ** 2 * 18)
        pts.append((px, py))
    return pts


@landmark("kraken_tentacle", size=(180, 300), anchor=(70, 282), cells=rect(1, 1),
          emit=[dict(x=20, y=-200, sx=20, sy=50, kind="falls", rate=2, rgb=(0.8, 0.92, 1.0))])
def kraken_tentacle(d, g, m):
    """One of the kraken's arms risen out of the lagoon as tall as a mast, swaying as it rises and curled over
    at its top, its suckers on the inside of its curl, water streaming off it and foaming white about its foot."""
    x, y = m.at(0, 0)
    _foam(d, x + 2, y - 1, 28, 9, half="back")
    pts, _ = _curl(x, y + 2, 262, 1, sway=22)
    _tentacle(d, pts, 25, 1, suckers=13)
    _streams(d, pts[2:7], -1)
    _foam(d, x + 2, y - 1, 28, 9, half="front")


def _streams(d, pts, side):
    """Water streaming down a tentacle's lit side as it rises: thin runs and drops."""
    for (k, (x, y)) in enumerate(pts):
        u = side * (6 + 3 * (k % 2))
        d.line([(x + u, y), (x + u + 0.5, y + 9 + 3 * (k % 3))], fill=(230, 246, 255), width=1.2)
        Ell(x + u + 0.6, y + 12 + 3 * (k % 3), 1.0, 1.4).draw(d, fill=(230, 246, 255))


@landmark("kraken_tentacle_left", size=(180, 280), anchor=(110, 262), cells=rect(1, 1),
          emit=[dict(x=-20, y=-180, sx=20, sy=50, kind="falls", rate=2, rgb=(0.8, 0.92, 1.0))])
def kraken_tentacle_left(d, g, m):
    """...and one curling the other way, a little lower."""
    x, y = m.at(0, 0)
    _foam(d, x - 2, y - 1, 25.2, 9, half="back")
    pts, _ = _curl(x, y + 2, 228, -1, sway=18)
    _tentacle(d, pts, 22, -1, suckers=12)
    _streams(d, pts[2:7], -1)
    _foam(d, x - 2, y - 1, 25.2, 9, half="front")


@landmark("kraken_arch", size=(240, 190), anchor=(120, 150), cells=[(0, 3), (0, -3)], under=[(0, y) for y in range(-2, 3)],
          emit=[dict(x=0, y=-120, sx=40, sy=10, kind="falls", rate=2, rgb=(0.8, 0.92, 1.0))])
def kraken_arch(d, g, m):
    """...and a loop of one, out of the water and back into it either side of a way five wide (the pier into
    the Reach): its back an arch of hide to walk under, its suckers along its underside."""
    a, b = m.at(0, 3), m.at(0, -3)
    for (x, y) in (a, b):
        _foam(d, x, y - 1, 26, 8, half="back")
    cxm, cym = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    half = math.hypot(b[0] - a[0], b[1] - a[1]) / 2
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    pts = []
    for i in range(15):
        t = math.pi * i / 14
        u, v = -half * math.cos(t), -112 * math.sin(t) ** 0.75
        pts.append((cxm + u * math.cos(ang), cym + u * math.sin(ang) + v))
    n = len(pts)
    widths = [18 + 6 * math.sin(math.pi * i / (n - 1)) for i in range(n)]
    nm = _normals(pts)
    body = Limb(pts, widths, cap=False, cap0=False)

    def lay(L):
        cel(L, body, HIDE, sh=(5.0, 0.0), tone=HIDE_DARK, line=False)
        # its underside, inside the arch, pale, its suckers down it
        inner = [(x + nx * w * 0.35, y + ny * w * 0.35) for ((x, y), (nx, ny), w) in zip(pts, nm, widths)]
        outer = [(x + nx * w * 1.1, y + ny * w * 1.1) for ((x, y), (nx, ny), w) in zip(pts, nm, widths)]
        clipped(L, body, lambda Q: Poly(inner + outer[::-1]).draw(Q, fill=BELLY))
        clipped(L, body, lambda Q: Poly([(x + nx * w * 0.85, y + ny * w * 0.85) for ((x, y), (nx, ny), w) in zip(pts, nm, widths)] +
                                        outer[::-1]).draw(Q, fill=BELLY_SHADE))
        # its back lit along its top, a gloss of wet, freckles
        L.line([(x - nx * w * 0.55, y - ny * w * 0.55) for ((x, y), (nx, ny), w) in list(zip(pts, nm, widths))[1:-1]], fill=HIDE_LIT, width=5.0)
        L.line([(x - nx * w * 0.6, y - ny * w * 0.6) for ((x, y), (nx, ny), w) in list(zip(pts, nm, widths))[3:8]], fill=(250, 200, 220), width=1.6)
        for i in range(1, n - 1):
            (x, y), (nx, ny), w = pts[i], nm[i], widths[i]
            Ell(x - nx * w * 0.1, y - ny * w * 0.1 + (i % 2) * 2, w * 0.1, w * 0.08).draw(L, fill=HIDE_DARK)
            sx, sy = x + nx * w * 0.68, y + ny * w * 0.68
            r = 4.6
            cel(L, Ell(sx, sy, r, r * 0.8), SUCKER, sh=(0.9, 0.9), tone=BELLY, line=False)
            L.line(arc_pts(sx, sy, r, r * 0.8, 0, 360, 12), fill=SUCKER_DARK, width=0.8)
            Ell(sx + 0.4, sy + 0.4, 1.9, 1.5).draw(L, fill=SUCKER_DARK)
            Ell(sx - 1.8, sy - 1.6, 1.0, 0.7).draw(L, fill=(255, 250, 250))
    done(d, lay, rim=1.0, rim_k=0.6, deep=0, lw=1.6, line=ink(HIDE_DARK))
    for (x, y) in (a, b):
        _foam(d, x, y - 1, 26, 8, half="front")


@landmark("kraken_anchor", size=(200, 300), anchor=(100, 282), cells=rect(2, 1, x=0, y=0),
          emit=[dict(x=0, y=-150, sx=30, sy=40, kind="falls", rate=2, rgb=(0.8, 0.92, 1.0))])
def kraken_anchor(d, g, m):
    """An arm of the kraken risen out of the lagoon coiled about a ship's anchor, holding it up out of the
    water as if to show it: an anchor of iron as tall as two people, rusted and hung with weed, the arm wound
    three times about its shank."""
    x, y = m.at(-0.5, 0)
    # the anchor: its shank up from its crown, its arms and flukes, its stock across its top, its ring
    ax, top, bot = x + 6, y - 230, y - 96
    arms = bez((ax - 46, bot - 34), (ax, bot + 26), (ax + 46, bot - 34), 10)

    def anchor(L):
        stroke(L, [(ax, top + 14), (ax, bot)], 9.0, IRON)
        stroke(L, [(ax - 2.2, top + 16), (ax - 2.2, bot - 4)], 2.6, IRON_LIT)
        stroke(L, [(ax + 2.6, top + 16), (ax + 2.6, bot - 4)], 2.0, IRON_DARK)
        cel(L, Limb(arms, [5.5] * len(arms), cap=True, cap0=True), IRON, sh=(1.4, 1.2), tone=IRON_DARK, line=False)
        L.line([(px_ - 1.2, py_ - 2.4) for (px_, py_) in arms[1:-1]], fill=IRON_LIT, width=1.4)
        for sx_ in (-1, 1):
            fx, fy = ax + sx_ * 46, bot - 34
            cel(L, Poly([(fx - sx_ * 2, fy + 8), (fx + sx_ * 10, fy - 6), (fx + sx_ * 2, fy - 18), (fx - sx_ * 8, fy - 2)]), IRON,
                sh=(1.6 * sx_, 0.0), tone=IRON_DARK, line=False)
            Ell(fx + sx_ * 2, fy - 4, 2.4, 1.6).draw(L, fill=RUST)
        stroke(L, [(ax - 30, top + 30), (ax + 30, top + 22)], 6.4, IRON)
        stroke(L, [(ax - 30, top + 28.4), (ax + 30, top + 20.4)], 1.6, IRON_LIT)
        for (u, v) in ((-30, 30), (30, 22)):
            cel(L, Ell(ax + u, top + v, 3.8, 4.2), IRON, sh=None, line=False)
        L.ellipse([ax - 9, top - 6, ax + 9, top + 12], outline=IRON, width=4.4)
        L.line(arc_pts(ax, top + 3, 7.6, 7.6, 190, 260, 6), fill=IRON_LIT, width=1.0)
        # rust down it
        for (u, v, ln) in ((-1, 40, 20), (1, 110, 16), (-30, 32, 8), (24, 26, 6)):
            L.line([(ax + u, top + v), (ax + u + 0.4, top + v + ln)], fill=RUST, width=1.4)
    done(d, anchor, rim=0.8, rim_k=0.6, deep=0, lw=1.4)
    for sx_ in (-1, 1):
        fx, fy = ax + sx_ * 46, bot - 34
        cel(d, Limb([(fx, fy + 4), (fx + sx_ * 2, fy + 18), (fx - sx_, fy + 30)], [2.0, 1.8, 1.0]), (78, 120, 70), sh=None, lw=0.8)
        cel(d, Limb([(fx + sx_ * 4, fy + 2), (fx + sx_ * 6, fy + 12)], [1.6, 0.8]), (110, 150, 80), sh=None, lw=0.7)
    # the arm, up out of the water and wound about the shank
    rise = [(x - 30, y - 2), (x - 34, y - 40), (x - 22, y - 80), (x - 6, y - 108)]
    _foam(d, x - 30, y - 1, 24, 8, half="back")
    _tentacle(d, rise, 20, 1, suckers=4)
    for k in range(3):
        cy = bot - 22 - k * 34
        w = 15 - k * 3
        back = Limb(arc_pts(ax, cy, 16, 7, 200, 340, 8), [w * 0.6] * 9, cap=True, cap0=True)
        cel(d, back, HIDE_DARK, sh=None, lw=1.3, line_color=ink(HIDE_DARK))
    stroke(d, [(ax, top + 14), (ax, bot)], 9.0, IRON)
    stroke(d, [(ax - 2.2, top + 16), (ax - 2.2, bot - 4)], 2.6, IRON_LIT)
    for k in range(3):
        cy = bot - 22 - k * 34
        w = 15 - k * 3

        def coil(L, cy=cy, w=w):
            front = Limb(arc_pts(ax, cy + 6, 18, 9, 10, 170, 10), [w * 0.62] * 11, cap=True, cap0=True)
            cel(L, front, HIDE, sh=(0.0, 2.4), tone=HIDE_DARK, hi=(0.0, -1.2), hi_tone=HIDE_LIT, line=False)
            L.line(arc_pts(ax - 1, cy + 6 - w * 0.25, 16, 8, 120, 160, 4), fill=(250, 200, 220), width=1.2)
            for t in (40, 90, 140):
                sx, sy = ax + 18 * math.cos(math.radians(t)), cy + 6 + 9 * math.sin(math.radians(t)) + w * 0.4
                cel(L, Ell(sx, sy, 2.8, 2.0), SUCKER, sh=None, line=False)
                Ell(sx + 0.3, sy + 0.2, 1.1, 0.8).draw(L, fill=SUCKER_DARK)
        done(d, coil, rim=0, deep=0, lw=1.4, line=ink(HIDE_DARK))
    tip = bez((ax + 14, top + 60), (ax + 40, top + 40), (ax + 30, top + 14), 6)
    _tentacle(d, tip, 7, -1, suckers=3)
    _foam(d, x - 30, y - 1, 24, 8, half="front")


@landmark("kraken_eye", size=(170, 90), anchor=(85, 56), cells=rect(3, 2, x=1, y=0),
          glow=dict(period=4600, lo=0.15, hi=1.0, blend="over"),
          lights=[dict(x=0, y=-8, w=150, rgb=(1.0, 0.86, 0.3), a=0.4, mode="pulse")])
def kraken_eye(d, g, m):
    """The kraken's eye under the lagoon's surface, as long as three people, by the deck: the dark of its bulk
    under the water round it, heavy lids of its hide, its iris gold rayed with amber round a slit of black, a hard
    gleam on it, ripples over it; and now and then it opens wide and lights."""
    x, y = m.at(0, -0.5)
    over(d, Ell(x, y, 80, 34), (40, 20, 70, 150))
    over(d, Ell(x - 4, y - 2, 64, 26), (66, 24, 84, 170))
    lid = Poly(arc_pts(x, y + 8, 50, 24, 200, 340, 14) + arc_pts(x, y - 8, 50, 24, 20, 160, 14))

    def lids(L):
        Poly(arc_pts(x, y + 3, 58, 30, 196, 344, 16) + arc_pts(x, y - 3, 58, 30, 16, 164, 16)).draw(L, fill=HIDE_DARK)
        L.line(arc_pts(x, y + 4, 56, 28, 205, 335, 14), fill=HIDE, width=3.0)
        L.line(arc_pts(x, y + 4, 56, 28, 210, 260, 8), fill=HIDE_LIT, width=1.4)
        L.line(arc_pts(x, y - 4, 56, 28, 25, 155, 14), fill=HIDE, width=2.4)
    done(d, lids, rim=0, deep=0, lw=1.4, line=(60, 20, 50))

    def eye(L):
        cel(L, lid, (226, 168, 52), sh=None, line=False)
        clipped(L, lid, lambda Q: [Ell(x, y, 26, 26).draw(Q, fill=(246, 204, 70)),
                                   Ell(x, y, 20, 20).draw(Q, fill=(252, 222, 96))] +
                [Q.line([(x + 8 * math.cos(math.radians(a)), y + 8 * math.sin(math.radians(a))),
                         (x + 25 * math.cos(math.radians(a)), y + 25 * math.sin(math.radians(a)))], fill=(214, 132, 40), width=1.0)
                 for a in range(0, 360, 20)])
        clipped(L, lid, lambda Q: Poly([(x - 3, y - 18), (x + 3, y - 18), (x + 5.5, y), (x + 3, y + 18), (x - 3, y + 18), (x - 5.5, y)]).draw(
            Q, fill=(20, 10, 24)))
        clipped(L, lid, lambda Q: Poly(arc_pts(x, y + 8, 50, 24, 200, 340, 14) + arc_pts(x, y + 1, 50, 20, 340, 200, 14)).draw(
            Q, fill=(150, 90, 40, 120)))
        Ell(x - 12, y - 8, 4.6, 3.2).draw(L, fill=(255, 250, 226))
        Ell(x + 9, y + 6, 1.8, 1.2).draw(L, fill=(255, 250, 226))
    done(d, eye, rim=0, deep=0, lw=1.6, line=(70, 30, 50))
    for (ox, oy, ln) in ((-40, -18, 22), (18, 20, 26), (36, -14, 16), (-24, 22, 14)):
        d.line([(x + ox, y + oy), (x + ox + ln, y + oy - 2)], fill=(220, 240, 255), width=1.5)
    glow_shape(g, lid, (255, 214, 90), 200)
    glow_dot(g, x, y, 30, (255, 220, 110), (255, 250, 220))
