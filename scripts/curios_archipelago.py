"""The Archipelago's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds
have standing about in them to come upon, each a landmark the world's generator scatters where its land is. The
Archipelago is islands in a bright sea: what lies on them is the fishers', the castaways', or the sea's.

- **The boat shelter**, in the grass dunes: a clinker rowing boat turned keel up on trestles, its red bottom up and
  a plank of it patched, an oar against it; a net hung between two driftwood poles to dry (leaning with the wind), glass floats caught in
  it and lying at its foot.
- **The sounding shell**, on the tide flats: a conch as big as a hut lying on the sand, its spire ridged and its
  shoulder knobbed, banded cream and amber, its flared lip pink and glossy; sand drifted against it, a starfish
  and a strand of weed beside it.
- **The castaway's camp**, on the strand: a lean-to thatched with palm fronds, a signal fire heaped with driftwood
  and smoking thickly, a striped shirt tied to a pole for a flag, a plank scored with the days, a bottle in the
  sand and coconuts.
- **The tiki**, in the jungle: an idol carved of dark wood, its great mouth wide with its tongue out and its eyes
  ringed in paint, a crest of carved feathers, a lei of flowers round its neck and fruit left at its feet, a bamboo
  torch burning either side of it.
- **The bell buoy**, out in the coves: a red float banded white rocking on the swell (six frames), its bell
  swinging the other way in its cage and ringing at each end, a gull sat on her nest on top.
- **The whale**, out in the sea anywhere: the long hump of its back out of the water, barnacled, streaming as it
  rises and sinks with its breath, its spout bursting in a V and falling back (five frames), its fluke breaking the
  water behind it.

Drawn on the finish (generate_landmarks `done`): each mass on a layer of its own, lit along its upper left edge,
shaded along its lower right and inked round whole, its own lines inside it lighter."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, bez, blob, box, cel, clipped, curio, done, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, leaf, lit, mix, over, pool, rect, shade, stroke)

WOOD = (156, 112, 72)
WOOD_LIT = (196, 152, 104)
WOOD_DARK = (98, 70, 50)
DRIFT = (190, 176, 150)        # driftwood, silvered
DRIFT_SHADE = (146, 132, 116)
HULL_BLUE = (58, 128, 190)
HULL_LIT = (100, 168, 222)
HULL_SHADE = (40, 88, 150)
WHITE = (246, 242, 232)
NET = (122, 104, 78)
FLOAT_GREEN = (96, 206, 170)
FLOAT_BLUE = (96, 160, 236)
SAND = (238, 216, 158)
SAND_SHADE = (214, 186, 126)
SHELL = (250, 234, 206)
SHELL_LIT = (255, 248, 230)
SHELL_SHADE = (222, 188, 170)
SHELL_BAND = (214, 140, 88)
PINK = (250, 168, 168)
PINK_LIT = (255, 214, 206)
PINK_DEEP = (220, 98, 122)
PINK_DARK = (150, 52, 92)
FROND = (100, 176, 70)
FROND_LIT = (150, 210, 96)
FROND_DARK = (56, 122, 62)
TIKI = (116, 74, 48)
TIKI_LIT = (164, 112, 70)
TIKI_DARK = (74, 46, 34)
PAINT_RED = (222, 72, 56)
PAINT_TEAL = (56, 186, 190)
BONE = (240, 226, 190)
RED = (214, 62, 52)
RED_LIT = (240, 110, 90)
RED_SHADE = (156, 40, 48)
BRONZE = (222, 168, 72)
IRON = (74, 80, 94)
WATER_PALE = (168, 226, 250)
WATER_INK = (60, 130, 186)
FOAM = (248, 253, 255)
SPRAY = (214, 242, 252)
WHALE = (66, 88, 126)
WHALE_LIT = (112, 138, 176)
WHALE_SHADE = (44, 60, 96)
BELLY = (210, 216, 226)
FLOWERS = ((250, 92, 120), (255, 206, 64), (250, 250, 240), (250, 140, 60))


def _ripples(d, x, y, rings):
    """Rings of paler water round a waterline at (x, y): each (rx, ry, width)."""
    for (rx, ry, w) in rings:
        Ell(x, y, rx, ry).draw(d, fill=None, outline=WATER_PALE, width=w)


def _torch(d, g, x, y, h):
    """A bamboo torch standing on (x, y), `h` tall, its basket burning (painted, and on the glow, painted over)."""
    def pole(L):
        cel(L, Limb([(x, y), (x, y - h)], 1.8), (206, 180, 100), sh=(1.0, 0.0), tone=(160, 132, 66), line=False)
        for k in (0.25, 0.5, 0.75):
            L.line([(x - 1.9, y - h * k), (x + 1.9, y - h * k)], fill=(130, 104, 52), width=0.8)
        cel(L, Poly([(x - 4, y - h), (x + 4, y - h), (x + 2.8, y - h + 6.5), (x - 2.8, y - h + 6.5)]), (96, 68, 46), sh=(1.0, 0.0), line=False)
        L.line([(x - 3.6, y - h + 2), (x + 3.6, y - h + 2)], fill=(150, 112, 70), width=0.7)
    done(d, pole, rim=0, deep=0, lw=1.0)
    flame(d, x, y - h, 9, 18, line=True)
    if g is not None:
        glow_dot(g, x, y - h - 7, 13, (255, 170, 70))
        flame(g, x, y - h, 9, 18, line=False)


def _glass_float(d, x, y, r, col):
    """A glass float lying at (x, y), `r` round: its colour, a darker belly, a hard white glint, a net round it."""
    def lay(L):
        cel(L, Ell(x, y - r, r, r), col, sh=(r * 0.3, r * 0.25), tone=shade(col, 1.2), line=False)
        Ell(x - r * 0.35, y - r * 1.35, r * 0.3, r * 0.22).draw(L, fill=(250, 255, 252))
        L.line([(x - r, y - r), (x + r, y - r)], fill=NET, width=0.5)
        L.line([(x, y - 2 * r), (x, y)], fill=NET, width=0.5)
    done(d, lay, rim=0, deep=0, lw=0.8)


# -- The boat shelter ---------------------------------------------------------------------------------------

def _beam(s):
    """Half a boat's beam in cells, `s` along it from stern (-1) to bow (1)."""
    return 0.46 * max(0.0, 1 - ((s + 0.2) / 1.2) ** 2) ** 0.5 + (0.1 if s < -0.88 else 0.0)


@curio("archipelago_boatshelter", size=(150, 120), anchor=(84, 104), cells=rect(3, 2), lands=("grassdunes",), many=5,
       sway=3.0)
def archipelago_boatshelter(d, g, m):
    """An old clinker rowing boat turned keel up on two trestles for a shelter, a plank of it patched and an oar
    leant against it; two poles before it with a net hung between them to dry, glass floats caught in it and lying
    at its foot."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 2, cy + 3, 58, 22, 60)
    mx, my, L, z = -1.1, -0.85, 1.25, 22
    ss = [i / 18.0 * 2 - 1 for i in range(19)]

    def keel_h(s):
        return 14 * max(0.0, 1 - (s * 0.92) ** 8) ** 0.4

    # the trestles under it
    def trestles(L_):
        for s in (-0.55, 0.55):
            for side in (-1, 1):
                stroke(L_, [m.at(mx + s * L, my + side * 0.32, 0), m.at(mx + s * L, my, z + 1)], 2.6, DRIFT if side < 0 else DRIFT_SHADE)
    done(d, trestles, rim=0, deep=0, lw=1.0)

    # the hull, keel up: its far side, its near side in strakes (clinker, each plank's edge lit over the one under
    # it), a patch of new wood on it, its keel along its top
    def hull(L_):
        keel = [m.at(mx + s * L, my, z + keel_h(s)) for s in ss]
        far = [m.at(mx + s * L, my - _beam(s), z) for s in ss]
        near = [m.at(mx + s * L, my + _beam(s), z) for s in ss]
        Poly(far + keel[::-1]).draw(L_, fill=lit(RED, 0.6))
        side = Poly(keel + near[::-1])
        side.draw(L_, fill=HULL_BLUE)

        def strakes(Q):
            Poly([m.at(mx + s * L, my + _beam(s) * 0.0, z + keel_h(s)) for s in ss] +
                 [m.at(mx + s * L, my + _beam(s) * 0.58, z + keel_h(s) * 0.42) for s in ss[::-1]]).draw(Q, fill=RED)
            Q.line([m.at(mx + s * L, my + _beam(s) * 0.6, z + keel_h(s) * 0.4) for s in ss], fill=WHITE, width=2.2)
            for (f, c, w) in ((0.86, WHITE, 1.8), (0.74, HULL_SHADE, 0.8), (0.44, RED_SHADE, 0.8), (0.24, RED_SHADE, 0.8)):
                pts = [m.at(mx + s * L, my + _beam(s) * f, z + keel_h(s) * (1 - f)) for s in ss]
                Q.line(pts, fill=c, width=w)
                if c != WHITE:
                    Q.line([(x, y + 1.0) for (x, y) in pts], fill=HULL_LIT if c == HULL_SHADE else RED_LIT, width=0.6)
            # the patch: a plank of raw wood nailed over a hole
            pa = [m.at(mx + s * L, my + _beam(s) * 0.58, z + keel_h(s) * 0.42) for s in (-0.3, -0.05)]
            pb = [m.at(mx + s * L, my + _beam(s) * 0.38, z + keel_h(s) * 0.62) for s in (-0.05, -0.3)]
            Poly(pa + pb).draw(Q, fill=WOOD_LIT)
            for p in (pa[0], pa[1], pb[0], pb[1]):
                Ell(p[0], p[1], 0.6, 0.6).draw(Q, fill=IRON)
            # its far end: the transom's lower edge in shade
            Q.line(near[:4], fill=HULL_SHADE, width=2.4)
        clipped(L_, side, strakes)
        L_.line(near, fill=ink(HULL_BLUE), width=1.4)
        stroke(L_, keel, 2.2, WOOD_DARK)
        stroke(L_, [(x - 0.3, y - 0.6) for (x, y) in keel[2:-2]], 0.8, WOOD_LIT)
    done(d, hull, rim=1.2, rim_k=0.8, deep=1.6, deep_k=0.6, lw=1.5)
    # an oar leant against its far end
    ox, oy = m.at(mx - L - 0.05, my + 0.42)
    stroke(d, [(ox, oy), (ox + 16, oy - 36)], 2.2, ink(WOOD))
    stroke(d, [(ox, oy), (ox + 16, oy - 36)], 1.2, WOOD_LIT)
    cel(d, Poly([(ox - 2.4, oy + 1), (ox + 2.6, oy - 1.4), (ox + 6.2, oy - 9), (ox + 1.4, oy - 7.6)]), WOOD_LIT, sh=(1.0, 0.0), tone=WOOD,
        lw=0.9)
    # the poles and the net between them, sagging, floats caught in it
    a0, a1 = m.at(-2.2, 0.3), m.at(0.3, 0.1)
    for (px, py) in (a0, a1):
        def pole(L_, px=px, py=py):
            cel(L_, Limb([(px + 0.5, py), (px + 1.0, py - 49.5)], [1.8, 1.4]), DRIFT, sh=(1.0, 0.0), tone=DRIFT_SHADE, line=False)
            cel(L_, Ell(px + 1.0, py - 50, 1.8, 1.2), lit(DRIFT, 0.6), sh=None, line=False)
        done(d, pole, rim=0, deep=0, lw=0.9)
    top = [(a0[0] + (a1[0] - a0[0]) * t, a0[1] - 48 + (a1[1] - a0[1]) * t + 6 * math.sin(math.pi * t)) for t in (i / 10.0 for i in range(11))]
    bot = [(x, y + 22 + 6 * math.sin(math.pi * i / 10.0)) for (i, (x, y)) in enumerate(top)]
    net = Poly(top + bot[::-1])
    over(d, net, NET + (56,))
    clipped(d, net, lambda L_: [L_.line([(top[0][0] + k * 6, top[0][1] - 20), (top[0][0] + k * 6 + 30, top[0][1] + 50)], fill=NET, width=0.65)
                                for k in range(-6, 20)] + [L_.line([(top[0][0] + k * 6, top[0][1] - 20), (top[0][0] + k * 6 - 30, top[0][1] + 50)],
                                                                   fill=NET, width=0.65) for k in range(0, 26)])
    d.line(top, fill=ink(NET), width=1.2)
    d.line(bot, fill=NET, width=0.9)
    for (i, col) in ((2, FLOAT_BLUE), (4, FLOAT_GREEN), (7, FLOAT_BLUE), (9, FLOAT_GREEN)):
        x, y = bot[i]
        _glass_float(d, x, y + 1, 3.6, col)
    for ((u, v), col) in (((-1.55, 0.3), FLOAT_BLUE), ((-1.3, 0.34), FLOAT_GREEN)):
        x, y = m.at(u, v)
        _glass_float(d, x, y, 4.0, col)


# -- The sounding shell -------------------------------------------------------------------------------------

def _starfish(d, x, y, r, col=(240, 120, 70), turn=0.0):
    """A starfish lying at (x, y): five fat arms, lit on its upper left, dotted."""
    pts = []
    for i in range(10):
        a = math.radians(turn - 90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * 0.6 * math.sin(a)))

    def lay(L):
        cel(L, Poly(pts), col, sh=(1.0, 0.8), hi=(0.6, 0.4), hi_tone=lit(col, 0.9), line=False)
        for i in range(0, 10, 2):
            a = math.radians(turn - 90 + i * 36)
            Ell(x + r * 0.5 * math.cos(a), y + r * 0.3 * math.sin(a), 0.7, 0.6).draw(L, fill=lit(col, 1.4))
    done(d, lay, rim=0, deep=0, lw=0.8)


@curio("archipelago_conch", size=(140, 100), anchor=(80, 84), cells=rect(3, 2), lands=("tideflats",), many=5,
       emit=[dict(x=4, y=-16, sx=10, sy=4, kind="motes", rate=1.5, rgb=(0.96, 0.90, 0.72))])
def archipelago_conch(d, g, m):
    """A conch as big as a hut lying on its side on the flats, its ridged spire to the back, its knobbed shoulder up
    and its mouth flared open toward us, glossy pink inside; sand drifted against its back, a starfish and a strand
    of weed beside it."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 58, 18, 56)
    # sand drifted up against its back
    blob(d, [Ell(cx - 30, cy - 6, 30, 10), Ell(cx - 6, cy - 12, 26, 9)], SAND, sh=(0.0, -2.0), tone=lit(SAND, 0.3), lw=1.0,
         line_color=ink(SAND_SHADE))

    # the spire, in ridged whorls shrinking to its point, back and up to the left
    def spire(L):
        for k in range(5):
            t = k / 5.0
            sx, sy = cx - 26 - 26 * t, cy - 24 - 12 * t
            rx, ry = 16 * (1 - t * 0.75), 10 * (1 - t * 0.7)
            whorl = Ell(sx, sy, rx, ry)
            cel(L, whorl, SHELL, sh=(rx * 0.22, ry * 0.2), tone=SHELL_SHADE, hi=(rx * 0.08, ry * 0.1), hi_tone=SHELL_LIT, line=False)
            L.line(arc_pts(sx + rx * 0.05, sy + ry * 0.1, rx * 0.8, ry * 0.75, 200, 330, 8), fill=SHELL_BAND, width=1.4)
            L.line(arc_pts(sx, sy, rx, ry, 10, 170, 10), fill=mix(ink(SHELL), SHELL, 0.4), width=0.8)
    done(d, spire, rim=0.9, rim_k=0.5, deep=1.2, deep_k=0.5, lw=1.4)

    # the body: one great whorl, banded, its shoulder knobbed
    body = Poly(arc_pts(cx - 4, cy - 18, 40, 22, 150, 390, 26) + [(cx + 30, cy - 4), (cx - 10, cy + 2), (cx - 40, cy - 6)])

    def whorl(L):
        cel(L, body, SHELL, sh=(7.0, 3.5), tone=SHELL_SHADE, hi=(1.8, 1.8), hi_tone=SHELL_LIT, line=False)
        clipped(L, body, lambda Q: [Q.line(arc_pts(cx - 4 - k * 2, cy - 14 + k * 4, 40, 18, 160, 330, 16), fill=c, width=w)
                                    for (k, c, w) in ((0, SHELL_BAND, 3.0), (2, mix(SHELL_BAND, SHELL, 0.4), 2.0), (4, SHELL_BAND, 2.6),
                                                      (6, mix(SHELL_BAND, SHELL, 0.5), 1.4))])
        clipped(L, body, lambda Q: [Q.line([(cx - 34 + k * 9, cy - 32 + abs(k - 3) * 2), (cx - 30 + k * 9, cy + 1)], fill=SHELL_SHADE, width=0.7)
                                    for k in range(7)])
        for k in range(6):
            a = math.radians(205 + k * 24)
            x, y = cx - 4 + 38 * math.cos(a), cy - 18 + 21 * math.sin(a)
            knob = Poly(arc_pts(x, y + 1, 4.4, 5.4, 180, 360, 8))
            cel(L, knob, SHELL_LIT, sh=(1.4, 0.0), tone=SHELL_SHADE, line=False)
            L.line([(x - 4.4, y + 1), (x + 4.4, y + 1)], fill=SHELL_SHADE, width=0.6)
    done(d, whorl, rim=1.3, rim_k=0.6, deep=1.8, deep_k=0.5, lw=1.6)

    # the mouth, flared open toward us: its glossy lip, deeper pink going in, the dark of its throat
    def mouth(L):
        lip = Poly(arc_pts(cx + 26, cy - 12, 25, 17, 0, 360, 28))
        cel(L, lip, PINK, sh=(3.0, 2.4), tone=PINK_DEEP, line=False)
        cel(L, Poly(arc_pts(cx + 29, cy - 10, 18, 11.5, 0, 360, 22)), PINK_DEEP, sh=None, line=False)
        Poly(arc_pts(cx + 31, cy - 9, 12, 7.5, 0, 360, 18)).draw(L, fill=PINK_DARK)
        Poly(arc_pts(cx + 33, cy - 8, 6, 3.6, 0, 360, 12)).draw(L, fill=(96, 30, 66))
        L.line(arc_pts(cx + 26, cy - 12, 22.5, 15, 196, 296, 10), fill=PINK_LIT, width=2.4)
        L.line(arc_pts(cx + 29, cy - 10, 18, 11.5, 200, 330, 10), fill=lit(PINK_DEEP, 0.6), width=0.8)
        Ell(cx + 12, cy - 20, 3.2, 1.6).draw(L, fill=(255, 246, 240))
        Ell(cx + 17, cy - 25, 1.6, 0.9).draw(L, fill=(255, 246, 240))
    done(d, mouth, rim=0, deep=0, lw=1.5, line=PINK_DARK)
    # sand in its mouth's foot, the starfish and a strand of weed
    blob(d, [Ell(cx + 22, cy + 3, 16, 4), Ell(cx + 36, cy + 1, 10, 3)], SAND, sh=(0.0, -1.2), tone=lit(SAND, 0.3), lw=0.9,
         line_color=ink(SAND_SHADE))
    _starfish(d, *m.at(-2.1, 0.05), 6.0, turn=14)
    wx, wy = m.at(0.12, -1.05)
    for (k, col) in enumerate(((70, 140, 80), (110, 168, 72))):
        cel(d, Limb(bez((wx - 8 + k * 4, wy + 1), (wx - 2 + k * 3, wy - 7), (wx + 6 + k * 2, wy - 1), 6), [1.4, 1.7, 1.9, 1.8, 1.6, 1.3, 1.0]), col, sh=None,
            lw=0.7)


# -- The castaway's camp ------------------------------------------------------------------------------------

@curio("archipelago_castaway", size=(140, 132), anchor=(80, 112), cells=rect(3, 2), lands=("strand",), many=5, sway=3.0,
       glow=dict(period=600, lo=0.4, hi=1.0, blend="over"),
       emit=[dict(x=6, y=-34, sx=3, sy=3, kind="mist", rate=4.0, rgb=(0.72, 0.72, 0.74)),
             dict(x=6, y=-26, sx=4, sy=3, kind="embers", rate=1.5, rgb=(1.0, 0.62, 0.24))])
def archipelago_castaway(d, g, m):
    """A lean-to thatched with palm fronds on driftwood poles, a signal fire of driftwood heaped high before it and
    smoking thickly, a striped shirt tied to a pole for a flag, a plank scored with the days, a bottle in the sand
    and a few coconuts."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 2, cy + 4, 56, 20, 56)
    # the flag pole at the back, its shirt flying
    fx, fy = m.at(-2.2, -1.3)

    def flag(L):
        cel(L, Limb([(fx, fy), (fx, fy - 84)], [1.6, 1.2]), DRIFT, sh=(0.8, 0.0), tone=DRIFT_SHADE, line=False)
        shirt = Poly([(fx + 1, fy - 82), (fx + 18, fy - 80), (fx + 27, fy - 74), (fx + 22, fy - 69.5), (fx + 18, fy - 72), (fx + 19, fy - 60),
                      (fx + 3, fy - 62)])
        cel(L, shirt, WHITE, sh=(0.0, -1.8), tone=(214, 220, 230), line=False)
        clipped(L, shirt, lambda Q: [Q.line([(fx, fy - 79 + k * 5), (fx + 30, fy - 77 + k * 4.4)], fill=(70, 120, 200), width=1.8)
                                     for k in range(5)])
        L.line([(fx + 1, fy - 81), (fx + 1, fy - 63)], fill=(196, 160, 104), width=1.2)
    done(d, flag, rim=0, deep=0, lw=1.0)
    # the lean-to: a slope of palm fronds from its ridge pole down toward us, on two forked poles, its end open
    x0, x1, y0, y1, z = -2.35, -1.0, -1.42, -0.2, 34
    ym = y0 + 0.25
    end = Poly([m.at(x1, y0), m.at(x1, y1), m.at(x1, ym, z)])
    cel(d, end, (64, 60, 48), sh=None, lw=1.2)
    for xx in (x0, x1):
        stroke(d, [m.at(xx, ym, 0), m.at(xx, ym, z + 3)], 2.6, DRIFT_SHADE)
    slope = Poly([m.at(x0, ym, z), m.at(x1, ym, z), m.at(x1, y1), m.at(x0, y1)])

    def thatch(L):
        slope.draw(L, fill=FROND_DARK)
        # the fronds laid in rows from the eave up, each row's leaflets hanging over the one under it
        rows = 5
        for r in range(rows):
            f0 = 1.0 - r / float(rows)
            f1 = f0 - 1.3 / rows
            col = (FROND, FROND_LIT, FROND, lit(FROND, 0.3), FROND)[r]
            for k in range(13):
                t0 = (k + 0.15 * (r % 2)) / 13.0
                t1 = t0 + 1.0 / 13
                xa_, xb_ = x0 + (x1 - x0) * t0, x0 + (x1 - x0) * min(1.0, t1)
                ya_ = ym + (y1 - ym) * f0
                yb_ = ym + (y1 - ym) * max(0.0, f1)
                za, zb = z * (1 - f0), z * (1 - max(0.0, f1))
                p0, p1 = m.at(xa_, ya_, za), m.at(xb_, ya_, za)
                p2, p3 = m.at(xb_, yb_, zb), m.at(xa_, yb_, zb)
                tip = ((p0[0] + p1[0]) / 2 - 0.5, (p0[1] + p1[1]) / 2 + (5.5 if r == 0 else 3.6))
                Poly([p3, p2, p1, tip, p0]).draw(L, fill=col if k % 3 else shade(col, 0.5))
                L.line([p0, tip], fill=FROND_LIT if r % 2 else lit(FROND_LIT, 0.4), width=0.6)
                L.line([((p2[0] + p3[0]) / 2, (p2[1] + p3[1]) / 2), tip], fill=shade(col, 0.9), width=0.5)
        L.line([m.at(x0, ym, z), m.at(x1, ym, z)], fill=FROND_LIT, width=1.0)
    done(d, thatch, rim=1.0, rim_k=0.6, deep=1.2, deep_k=0.5, lw=1.4, line=ink(FROND_DARK))
    stroke(d, [m.at(x0 - 0.1, ym, z + 1), m.at(x1 + 0.1, ym, z + 1)], 3.0, ink(DRIFT))
    stroke(d, [m.at(x0 - 0.1, ym, z + 1.4), m.at(x1 + 0.1, ym, z + 1.4)], 1.4, DRIFT)
    # the plank scored with the days, propped by the lean-to's open end
    px, py = m.at(-0.82, -1.05)

    def plank(L):
        board = Poly([(px - 3.5, py + 1), (px + 3.5, py - 0.5), (px + 6, py - 24), (px - 1, py - 23)])
        cel(L, board, DRIFT, sh=(1.6, 0.0), tone=DRIFT_SHADE, line=False)
        for k in range(4):
            yy = py - 20 + k * 4.6
            for j in range(4):
                L.line([(px - 0.6 + j * 1.3 + k * 0.3, yy), (px - 0.2 + j * 1.3 + k * 0.3, yy + 3)], fill=WOOD_DARK, width=0.55)
            L.line([(px - 1.2 + k * 0.3, yy + 2.6), (px + 4.2 + k * 0.3, yy + 0.4)], fill=WOOD_DARK, width=0.55)
    done(d, plank, rim=0, deep=0, lw=1.0)
    # the signal fire: a ring of stones, driftwood heaped in a cone, flames
    bx, by = m.at(-0.15, 0.0)

    def stones(L):
        for k in range(8):
            a = k * math.pi * 2 / 8
            cel(L, Ell(bx + math.cos(a) * 12, by + math.sin(a) * 5.5, 3.2, 2.2), (180, 172, 160), sh=(0.8, 0.6), tone=(140, 132, 124),
                line=False)
    done(d, stones, rim=0, deep=0, lw=0.8)

    def heap(L):
        for (u, a) in ((-9, -62), (-4, -76), (3, -100), (8, -118), (-1, -88), (5, -108)):
            r = math.radians(a)
            p0, p1 = (bx + u, by + 2), (bx + u + 22 * math.cos(r), by + 2 + 22 * math.sin(r))
            stroke(L, [p0, p1], 3.2, DRIFT_SHADE)
            stroke(L, [(p0[0] - 0.6, p0[1]), (p1[0] - 0.6, p1[1])], 1.2, DRIFT)
    done(d, heap, rim=0, deep=0, lw=1.0)
    flame(d, bx, by + 1, 17, 26, line=True)
    if g is not None:
        glow_dot(g, bx, by - 10, 17, (255, 170, 70))
        flame(g, bx, by + 1, 17, 26, line=False)
    # coconuts by the lean-to, one split, and the bottle in the sand
    for (u, v, split) in ((-0.78, 0.18, False), (-0.55, 0.32, True)):
        x, y = m.at(u, v)

        def nut(L, x=x, y=y, split=split):
            cel(L, Ell(x, y - 3.6, 4.2, 3.8), (126, 88, 58), sh=(1.0, 0.8), tone=(92, 62, 42), line=False)
            if split:
                Ell(x + 0.6, y - 4.4, 3.0, 2.0).draw(L, fill=(250, 246, 232))
            else:
                for (a, b) in ((-1.5, -5), (0, -6), (1.5, -5)):
                    Ell(x + a, y + b, 0.6, 0.6).draw(L, fill=(60, 40, 30))
        done(d, nut, rim=0, deep=0, lw=0.9)
    ox, oy = m.at(-1.45, 0.3)

    def bottle(L):
        cel(L, Limb([(ox - 6, oy + 1), (ox + 4, oy - 3)], [3.0, 3.0]), (120, 196, 150), sh=(0.0, -1.0), tone=(70, 150, 116), line=False)
        cel(L, Limb([(ox + 4, oy - 3), (ox + 8, oy - 4.5)], [1.4, 1.2]), (120, 196, 150), sh=None, line=False)
        Ell(ox + 8.6, oy - 4.7, 1.4, 1.2).draw(L, fill=(170, 120, 80))
        L.line([(ox - 3, oy - 1.4), (ox + 2, oy - 3.4)], fill=(250, 240, 210), width=1.4)
        L.line([(ox - 4, oy - 1.6), (ox + 3, oy - 4.2)], fill=(220, 250, 236), width=0.5)
    done(d, bottle, rim=0, deep=0, lw=0.8)


# -- The tiki -----------------------------------------------------------------------------------------------

@curio("archipelago_tiki", size=(100, 126), anchor=(50, 110), cells=rect(2, 2), lands=("jungle",), many=5,
       glow=dict(period=700, lo=0.4, hi=1.0, blend="over"),
       emit=[dict(x=-30, y=-64, sx=3, sy=3, kind="embers", rate=1.2, rgb=(1.0, 0.62, 0.24)),
             dict(x=30, y=-64, sx=3, sy=3, kind="embers", rate=1.2, rgb=(1.0, 0.62, 0.24))])
def archipelago_tiki(d, g, m):
    """A tiki: a squat idol carved of dark wood, a great head over a little body, its mouth wide with its tongue out
    and its eyes ringed in paint, a crest of carved feathers over its brow, a lei of flowers round its neck and fruit
    left at its feet; a bamboo torch burning either side of it."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 3, cy + 3, 34, 13, 62)
    _torch(d, g, *m.at(-1.3, 0.2), 48)

    def idol(L):
        # its foot and body, its hands on its belly
        body = Poly([(cx - 13, cy + 2), (cx - 14.5, cy - 24), (cx + 14.5, cy - 24), (cx + 13, cy + 2)])
        cel(L, body, TIKI, sh=(5.0, 0.0), tone=TIKI_DARK, hi=(1.6, 0), hi_tone=TIKI_LIT, line=False)
        for side in (-1, 1):
            cel(L, Limb([(cx + side * 12.5, cy - 22), (cx + side * 10.5, cy - 11), (cx + side * 2.5, cy - 10)], 2.9), TIKI_LIT, sh=(0.8, 0.8),
                tone=TIKI, line=False)
            for k in (-1, 0, 1):
                L.line([(cx + side * 3 + k * 1.4 * side, cy - 12), (cx + side * 3 + k * 1.4 * side, cy - 8.4)], fill=TIKI_DARK, width=0.5)
        L.line([(cx - 13, cy - 3), (cx + 13, cy - 3)], fill=TIKI_DARK, width=1.0)
        for k in range(5):
            L.line([(cx - 11 + k * 5.5, cy - 2), (cx - 9 + k * 5.5, cy + 1.5)], fill=TIKI_DARK, width=0.7)
        # the head: broad, its brow heavy, a crest of carved feathers over it
        for k in range(5):
            u = (k - 2) * 7.2
            feather = Poly([(cx + u - 3.8, cy - 60), (cx + u - 1.2, cy - 72 + abs(k - 2) * 3), (cx + u + 1.2, cy - 74 + abs(k - 2) * 3),
                            (cx + u + 3.8, cy - 60)])
            cel(L, feather, TIKI_LIT if k % 2 else TIKI, sh=(1.2, 0.0), tone=TIKI_DARK, line=False)
            L.line([(cx + u, cy - 61), (cx + u, cy - 70 + abs(k - 2) * 3)], fill=PAINT_TEAL if k % 2 == 0 else PAINT_RED, width=0.9)
        head = RRect(cx - 18.5, cy - 62, cx + 18.5, cy - 22, 6.5)
        cel(L, head, TIKI, sh=(6.0, 0.0), tone=TIKI_DARK, hi=(1.8, 0), hi_tone=TIKI_LIT, line=False)
        # grain down it
        for (u, k) in ((-12, 0), (-6, 1), (5, 2), (13, 3)):
            L.line([(cx + u, cy - 60), (cx + u + 1, cy - 50), (cx + u - 0.5, cy - 36)], fill=mix(TIKI, TIKI_DARK, 0.6), width=0.5)
        L.line([(cx - 17, cy - 53), (cx + 17, cy - 53)], fill=TIKI_DARK, width=1.8)
        L.line([(cx - 16, cy - 54.4), (cx + 14, cy - 54.4)], fill=TIKI_LIT, width=0.8)
        for side in (-1, 1):
            ex, ey = cx + side * 8.2, cy - 46
            Ell(ex, ey, 7.0, 6.0).draw(L, fill=PAINT_TEAL if side < 0 else PAINT_RED)
            cel(L, Ell(ex, ey, 5.2, 4.4), BONE, sh=None, line=False)
            Ell(ex, ey + 0.4, 2.4, 2.4).draw(L, fill=(36, 22, 18))
            Ell(ex - 0.8, ey - 0.6, 0.8, 0.8).draw(L, fill=(255, 255, 255))
        cel(L, Poly([(cx - 3, cy - 45), (cx + 3, cy - 45), (cx + 5.5, cy - 37), (cx - 5.5, cy - 37)]), TIKI_LIT, sh=(1.0, 0.0), tone=TIKI,
            line=False)
        # the mouth wide open, teeth, and the tongue out
        mouth = RRect(cx - 14, cy - 35, cx + 14, cy - 24.5, 3.6)
        cel(L, mouth, (60, 30, 24), sh=None, line=False)
        for k in range(7):
            u = -12 + k * 4
            Poly([(cx + u - 1.6, cy - 35), (cx + u + 1.6, cy - 35), (cx + u, cy - 31.8)]).draw(L, fill=BONE)
            Poly([(cx + u - 1.6, cy - 24.5), (cx + u + 1.6, cy - 24.5), (cx + u, cy - 27.4)]).draw(L, fill=BONE)
        cel(L, Poly(arc_pts(cx, cy - 28, 5.5, 6.5, 0, 180, 8)), PAINT_RED, sh=(1.0, 0.0), line=False)
        L.line([(cx, cy - 28), (cx, cy - 22.5)], fill=shade(PAINT_RED, 1.2), width=0.6)
    done(d, idol, rim=1.0, rim_k=0.7, deep=1.4, deep_k=0.5, lw=1.6)

    # the lei of flowers round its neck
    def lei(L):
        for k in range(11):
            t = k / 10.0
            x = cx - 16 + 32 * t
            y = cy - 23 + 4.5 * math.sin(math.pi * t)
            col = FLOWERS[k % len(FLOWERS)]
            for j in range(5):
                a = math.radians(j * 72 + k * 20)
                Ell(x + 1.6 * math.cos(a), y + 1.3 * math.sin(a), 1.5, 1.3).draw(L, fill=col)
            Ell(x, y, 0.8, 0.8).draw(L, fill=(255, 220, 90))
    done(d, lei, rim=0, deep=0, lw=0.7, line=(120, 40, 60))

    # fruit at its feet: a bunch of bananas and a halved papaya on a leaf
    fx, fy = m.at(0.15, 0.15)

    def fruit(L):
        leaf(L, fx - 12, fy + 1, 10, 22, 7, FROND, vein=True)
        for k in range(4):
            cel(L, Limb(bez((fx - 9 + k * 2.4, fy - 1), (fx - 7 + k * 2.4, fy - 8), (fx - 2 + k * 2.4, fy - 9), 5), [1.3, 1.8, 2.0, 1.9, 1.6, 1.1]),
                (250, 214, 74), sh=(0.6, 0.0), tone=(214, 170, 50), line=False)
        cel(L, Ell(fx + 5, fy - 3, 5, 3.4), (246, 150, 60), sh=(1.2, 0.6), line=False)
        Ell(fx + 5.4, fy - 3.4, 3.0, 1.8).draw(L, fill=(232, 96, 60))
        for (a, b) in ((4.4, -3.6), (5.8, -3.2), (5.2, -4.2)):
            Ell(fx + a, fy + b, 0.5, 0.5).draw(L, fill=(40, 30, 30))
    done(d, fruit, rim=0, deep=0, lw=0.9)
    _torch(d, g, *m.at(0.2, -1.3), 48)


# -- The bell buoy ------------------------------------------------------------------------------------------

@curio("archipelago_buoy", size=(76, 120), anchor=(38, 100), cells=rect(1, 1), lands=("coves",), many=5, on="water",
       frames=6, fps=5)
def archipelago_buoy(d, g, m):
    """A bell buoy rocking on the swell: a red float banded white, a cage of iron over it with its bell swinging the
    other way inside and ringing at each end of its swing, a gull sitting on her nest on top."""
    wx, wy = m.at(0, 0)
    wy -= 2
    sw = math.sin(2 * math.pi * m.phase)
    th = math.radians(10) * sw
    bob = 1.4 * math.cos(2 * math.pi * m.phase)

    def R(u, v):
        return (wx + u * math.cos(th) - v * math.sin(th), wy + bob + u * math.sin(th) + v * math.cos(th))

    def P(pts):
        return Poly([R(u, v) for (u, v) in pts])
    _ripples(d, wx, wy + 2, ((26 + 2 * abs(sw), 9, 1.4), (34, 12, 1.0)))

    # the float, down to the water, banded
    def float_(L):
        flt = P(arc_pts(0, 0, 15, 5, 0, 180, 10) + arc_pts(0, -14, 15, 5, 180, 360, 10))
        cel(L, flt, RED, sh=(4.6, 0.0), tone=RED_SHADE, hi=(1.4, 0), hi_tone=RED_LIT, line=False)
        clipped(L, flt, lambda Q: P(arc_pts(0, -5.5, 16, 5, 0, 180, 10) + arc_pts(0, -9.5, 16, 5, 180, 0, 10)).draw(Q, fill=WHITE))
        clipped(L, flt, lambda Q: P(arc_pts(0, -5.5, 16, 5, 30, 90, 6) + arc_pts(0, -9.5, 16, 5, 90, 30, 6)).draw(Q, fill=(214, 220, 232)))
        cel(L, P(arc_pts(0, -14, 15, 5, 0, 360, 20)), lit(RED, 0.5), sh=None, line=False)
        L.line([R(-13, -14.5), R(0, -18.6), R(12, -15.6)], fill=RED_LIT, width=0.8)
    done(d, float_, rim=0, deep=0, lw=1.4)
    # the bell inside the cage, swung the other way, its clapper
    bt = -2.2 * th
    bx_, by_ = R(0, -46)

    def B(u, v):
        return (bx_ + u * math.cos(bt) - v * math.sin(bt), by_ + u * math.sin(bt) + v * math.cos(bt))

    def bell(L):
        shp = Poly([B(*p) for p in ((-6, 22), (-4.6, 13), (-2.4, 10), (2.4, 10), (4.6, 13), (6, 22), (8, 24.5), (-8, 24.5))])
        cel(L, shp, BRONZE, sh=(2.4, 0.0), tone=shade(BRONZE, 1.0), hi=(1.0, 0), hi_tone=lit(BRONZE, 1.0), line=False)
        L.line([B(-7, 23), B(7, 23)], fill=shade(BRONZE, 1.2), width=0.7)
        cel(L, Ell(*B(0.5, 25.5), 1.8, 1.8), IRON, sh=None, line=False)
    done(d, bell, rim=0, deep=0, lw=1.1)

    def cage(L):
        for (u0, u1) in ((-12, -5), (12, 5), (-5, -2.4), (5, 2.4)):
            stroke(L, [R(u0, -15), R(u1, -48)], 2.2, IRON)
            stroke(L, [R(u0 - 0.6, -15), R(u1 - 0.6, -48)], 0.7, (130, 138, 156))
        cel(L, P(arc_pts(0, -48, 7.4, 2.8, 0, 360, 14)), (96, 100, 114), sh=None, line=False)
    done(d, cage, rim=0, deep=0, lw=0.9)
    # it rings at each end of its swing
    if abs(sw) > 0.8:
        side = 1 if sw > 0 else -1
        for k in (0, 1):
            d.line(arc_pts(bx_ - side * 2, by_ + 16, 14 + k * 5, 12 + k * 4, 180 - side * 150 - 25, 180 - side * 150 + 25, 6) if side > 0 else
                   arc_pts(bx_ - side * 2, by_ + 16, 14 + k * 5, 12 + k * 4, -25, 25, 6), fill=(255, 236, 160), width=1.2)
    # the nest on top, and the gull on it
    def nest(L):
        blob(L, [Ell(*R(0, -51), 9.4, 4.2), Ell(*R(-4, -50), 5, 3)], (156, 118, 72), sh=(1.0, 0.6), line=False)
        for k in range(4):
            L.line([R(-8 + k * 4, -50), R(-5 + k * 4, -53)], fill=(204, 168, 104), width=0.6)
    done(d, nest, rim=0, deep=0, lw=1.0)
    gx, gy = R(1, -57)

    def gull(L):
        cel(L, Ell(gx, gy, 7.4, 4.6), WHITE, sh=(1.4, 0.9), tone=(206, 212, 226), line=False)
        cel(L, Poly([(gx - 2, gy - 3.4), (gx + 8.6, gy - 4.4), (gx + 6.4, gy + 1.2)]), (150, 160, 178), sh=None, line=False)
        Poly([(gx + 6.4, gy - 4.2), (gx + 9.2, gy - 4.6), (gx + 7.6, gy - 2.6)]).draw(L, fill=(40, 44, 56))
        cel(L, Ell(gx - 6, gy - 5.4, 3.4, 3.2), WHITE, sh=None, line=False)
        Poly([(gx - 9, gy - 5.6), (gx - 13.5, gy - 4.6), (gx - 9, gy - 3.8)]).draw(L, fill=(246, 196, 60))
        Ell(gx - 6.8, gy - 6, 0.8, 0.8).draw(L, fill=(30, 30, 40))
    done(d, gull, rim=0, deep=0, lw=1.0, line=(110, 116, 136))
    # the water lapping round its foot
    d.line(arc_pts(wx, wy + bob, 16, 5, 10, 170, 10), fill=FOAM, width=1.8)
    for k in range(3):
        a = math.radians(30 + k * 55)
        Ell(wx + 18 * math.cos(a), wy + bob + 6 * math.sin(a), 2.4, 1.0).draw(d, fill=FOAM)


# -- The whale ----------------------------------------------------------------------------------------------

@curio("archipelago_whale", size=(170, 124), anchor=(108, 96), cells=rect(3, 1), lands=(), many=3, on="water",
       frames=5, fps=5)
def archipelago_whale(d, g, m):
    """A whale at the surface: the long hump of its back and a little of its head out of the water, barnacled and
    streaming, rising and sinking with its breath; its spout bursting from its blowhole in a V and falling back,
    ripples and foam round it, its fluke breaking the water behind."""
    tail, head = m.at(-2.4, 0), m.at(0.35, 0)
    t = 0.5 - 0.5 * math.cos(2 * math.pi * m.phase)
    _ripples(d, (tail[0] + head[0]) / 2, (tail[1] + head[1]) / 2 + 2, ((70, 22, 1.4), (58, 17, 1.0)))
    n = 24
    water = [(tail[0] + (head[0] - tail[0]) * i / n, tail[1] + (head[1] - tail[1]) * i / n) for i in range(n + 1)]
    hump = lambda s: 26 * math.sin(math.pi * 0.86 * s ** 1.3) ** 0.7   # noqa: E731
    top = [(x, y - hump(i / n) - 3 * t * math.sin(math.pi * i / n)) for (i, (x, y)) in enumerate(water)]
    back = Poly(top + water[::-1])
    hx, hy = head

    def body(L):
        cel(L, back, WHALE, sh=(0.0, -4.2), tone=WHALE_LIT, line=False)
        # its belly's pale edge at the waterline, and grooves along its flank
        L.line([(x, y - 2.2) for (x, y) in water[6:n - 2]], fill=WHALE_SHADE, width=3.0)
        for k in (0.35, 0.55):
            L.line([(x, y - hump(i / n) * k) for (i, (x, y)) in enumerate(water) if 4 <= i <= n - 4], fill=mix(WHALE, WHALE_SHADE, 0.6), width=0.6)
        # its head's end, low and blunt, its eye and the line of its mouth at the water
        cel(L, Poly(arc_pts(hx - 6, hy, 12.5, 14.5, 180, 360, 12)), WHALE, sh=(0.0, -2.4), tone=WHALE_LIT, line=False)
        L.line([(hx - 18, hy - 1.4), (hx - 4, hy - 2.2), (hx + 6, hy - 1)], fill=WHALE_SHADE, width=1.0)
        Ell(hx - 13, hy - 4.6, 2.2, 1.8).draw(L, fill=(250, 250, 255))
        Ell(hx - 12.6, hy - 4.4, 1.3, 1.3).draw(L, fill=(20, 26, 40))
        # barnacles, in clusters
        for (s, u, v) in ((0.62, -1, 4), (0.66, 3, 5), (0.7, 0, 3), (0.3, -2, 5), (0.34, 2, 6), (0.5, 0, 4), (0.86, 1, 5)):
            x, y = top[int(s * n)]
            cel(L, Ell(x + u, y + v, 1.9, 1.3), BELLY, sh=(0.5, 0.4), tone=(166, 174, 190), line=False)
            Ell(x + u, y + v - 0.2, 0.6, 0.4).draw(L, fill=(120, 126, 140))
    done(d, body, rim=1.4, rim_k=0.7, deep=0, lw=1.6)
    # water streaming off its back as it rises
    for (s, ln) in ((0.25, 8), (0.42, 11), (0.58, 10), (0.74, 8)):
        x, y = top[int(s * n)]
        yy = y + 3 + 3 * t
        d.line([(x, yy), (x + 0.6, yy + ln * (0.5 + 0.5 * t))], fill=FOAM, width=1.0)
    # foam along its waterline
    for i in range(2, n - 1, 4):
        x, y = water[i]
        Ell(x, y + 0.5, 3.8, 1.3).draw(d, fill=FOAM, outline=WATER_PALE, width=0.4)

    # the tip of its fluke breaking the water behind it
    tx, ty = m.at(-2.6, 0)

    def fluke(L):
        shp = Poly([(tx + 4, ty + 1), (tx - 2, ty - 6), (tx - 10, ty - 13), (tx - 7, ty - 5), (tx - 15, ty - 4.5), (tx - 2, ty + 1)])
        cel(L, shp, WHALE, sh=(0.0, -1.8), tone=WHALE_LIT, line=False)
    done(d, fluke, rim=0, deep=0, lw=1.3)
    d.line([(tx - 14, ty + 1), (tx - 6, ty + 1.8), (tx + 5, ty + 1.2)], fill=FOAM, width=1.6)
    # the spout: two plumes from its blowhole in a V, rising and falling, spray off their heads
    bx, by = top[int(0.8 * n)]
    h = 8 + 44 * t

    def spout(L):
        for side in (-1, 1):
            pts = [(bx, by), (bx + side * 4 * (0.3 + t), by - h * 0.5), (bx + side * 10 * (0.3 + t), by - h)]
            cel(L, Limb(pts, [2.0, 3.2, 4.2]), SPRAY, sh=(1.2, 0.0), tone=(176, 222, 240), line=False)
            blob(L, [Ell(bx + side * 11 * (0.3 + t), by - h, 4 + 4 * t, 3 + 3 * t), Ell(bx + side * 6 * (0.3 + t), by - h - 2, 3 + 3 * t, 3 + 2 * t)],
                 FOAM, sh=(1.2, 0.0), tone=(206, 234, 248), line=False)
    done(d, spout, rim=0, deep=0, lw=1.0, line=WATER_INK)
    if t > 0.4:
        for side in (-1, 1):
            for k in (0.4, 0.75):
                Ell(bx + side * (14 + 8 * k) * t, by - h * (1 - k) + 6, 1.5, 1.9).draw(d, fill=FOAM, outline=WATER_INK, width=0.5)
