"""The Reef's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): **the Maelstrom**, out in the trench off the kelp
woods' south shore, where the sea that went out stands up again as a wall of water turning round on itself, a tower of it
twice a house high, its mouth a whirlpool going down into the dark, its crest breaking white, and the wrecks of three
ships caught in it going round and round; with a fourth it threw out, broken across a coral head on the shore; and **the
Pearl**, in the drowned city's south-west arm, a clam the size of a hall lying open in the court of the city's old temple,
the pearl in it as big as a cart and glowing, its light on the mosaics, the temple's gate still standing before it. The
Reef is the sea's floor at the lowest tide there ever was, in full daylight (the `reef` grade, `Bright`): its colours are
turquoise, coral pink and pearl, and what was made there is marble and old timber under barnacles."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                done, glow_dot, glow_shape, ink, landmark, light_mass, lit, mask_of, mix, over, pool,
                                rect, shade, stroke, tint, HW, HH)

CLEAR = (0, 0, 0, 0)

# the sea's own (the sky's wall of water: BackgroundPainter.drawReefBg; the tiles' WATER and DEEP)
SEA_LIT = (150, 228, 226)        # turquoise water toward the light
SEA = (84, 190, 198)             # ...its body
SEA_MID = (52, 150, 172)
SEA_DEEP = (30, 104, 138)        # ...turned from the light, deep at a wall's foot
SEA_DARK = (18, 60, 96)          # ...a whirlpool's throat
SEA_NIGHT = (10, 30, 58)
SEA_INK = (14, 58, 80)
FOAM = (250, 252, 248)
FOAM_SHADE = (200, 230, 236)
FOAM_INK = (96, 160, 180)
# the Reef's (generate_tiles: REEF_*)
TIMBER = (108, 82, 60)           # old timbers gone grey-brown
TIMBER_LIT = (150, 120, 90)
TIMBER_DEEP = (74, 54, 44)
TIMBER_INK = (44, 32, 30)
SAILCLOTH = (232, 222, 200)
SAILCLOTH_DEEP = (186, 172, 150)
BARNACLE = (226, 222, 206)
PINK = (238, 116, 120)           # coral pink
PINK_LIT = (255, 170, 160)
PINK_DEEP = (186, 74, 92)
ORANGE = (250, 146, 86)
VIOLET = (170, 118, 214)
PEARL = (238, 232, 220)
MARBLE = (222, 218, 224)
MARBLE_LIT = (246, 244, 248)
MARBLE_DEEP = (170, 166, 184)
MARBLE_INK = (92, 90, 116)
TURQ = (92, 176, 180)            # the mosaics' turquoise
KELP = (118, 108, 46)
KELP_GOLD = (176, 146, 62)
IRON = (82, 78, 80)

LIGHT = (-0.6, -0.8)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _rot(pts, ox, oy, deg):
    """Points turned `deg` about (ox, oy) on the screen."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c) for (x, y) in pts]


# -- The Maelstrom ---------------------------------------------------------------------------------------------------
#
# A tower of water standing out of the trench on a footing of cells round its anchor (its middle, out in the water), a
# surface turned about its upright axis: narrowest a third of the way up, flaring to its mouth, which is seen from above,
# a whirlpool going down into the dark. A point of it at angle `a` round the axis (90 the side toward us) and `z` up is on
# the screen at (R(z) cos a, R(z) sin a / 2 - z) from the anchor. It turns with `a` growing (across its face from right to
# left); everything on it comes round to itself after the turn its frames go through: its three ships a third of a turn
# (TURN), its bands and its skirt's foam the same (a sixth of a turn apart: two steps of the frames' each), its crest's
# lobes half as fast (a twelfth apart, two steps of theirs).

MAEL_FEET = [(x, y) for y in range(-2, 3) for x in range(-2, 3) if x * x + y * y <= 5]
MAEL_TOP = 190.0           # the mouth's rim over the water
MAEL_FRAMES = 6
TURN = 120.0               # what the frames turn it through, in degrees
SHIPS = 3


def _mael_r(z):
    """The tower's half-width on the screen at height z: wide at the water, narrowest a third of the way up, flaring to
    its mouth."""
    t = min(max(z / MAEL_TOP, 0.0), 1.0)
    if t < 0.4:
        return 60.0 - 20.0 * (0.5 - 0.5 * math.cos(t / 0.4 * math.pi))
    return 40.0 + 34.0 * ((t - 0.4) / 0.6) ** 1.5


def _mael_pt(ox, oy, a, z, out=0.0):
    r = _mael_r(z) + out
    a = math.radians(a)
    return (ox + r * math.cos(a), oy + r * math.sin(a) * 0.5 - z)


def _ship(d, x, y, tilt, length, facing, sz=1.0, water=None, sails=True):
    """A wrecked ship at picture point (x, y) (her waterline's middle, or her keel's), `length` long (foreshortened as she
    turns end on), `sz` times as deep and her masts as tall as a ship caught in the Maelstrom's wall, her bow toward
    `facing` (+1 right, -1 left), heeled `tilt` degrees: a hull of old timber with a pale wale and a stove-in side, her
    mainmast standing with its yard and a torn sail, her foremast snapped short. `water`, the tower's outline: the wall's
    water racing over her lower side, inside it."""
    L = length
    f = facing

    def pts(pts_):
        return _rot([(x + f * px, y + py * sz) for (px, py) in pts_], x, y, tilt)

    def P(pts_):
        return Poly(pts(pts_))
    hull = [(-L * 0.5, -7.0), (-L * 0.2, -8.0), (L * 0.3, -9.0), (L * 0.52, -12.5), (L * 0.58, -11.0),
            (L * 0.46, -2.0), (L * 0.3, 5.0), (-L * 0.36, 5.0), (-L * 0.48, 0.0)]
    mx = -L * 0.04
    mast = [(mx, -8.0), (mx - 2.0 / sz, -44.0)]
    yard = [(mx - 15.0 * sz, -38.0), (mx + 12.0 * sz, -40.5)]
    sail = [(mx - 14.0 * sz, -37.5), (mx + 11.0 * sz, -40.0), (mx + 10.0 * sz, -26.0), (mx + 5.0 * sz, -29.0),
            (mx + 1.0 * sz, -20.0), (mx - 4.0 * sz, -25.0), (mx - 9.0 * sz, -19.0), (mx - 13.0 * sz, -24.0)]
    fore = [(L * 0.3, -9.0), (L * 0.31, -21.0)]
    lw = 1.0 + 0.4 * sz
    # her masts and the torn sail, behind the hull's near side
    for (a, w) in ((mast, 3.6), (fore, 3.2)):
        stroke(d, pts(a), w * sz + 1.6, TIMBER_INK)
        stroke(d, pts(a), w * sz, TIMBER)
    if sails:
        cel(d, P(sail), SAILCLOTH, sh=(1.8 * f * sz, 1.0 * sz), tone=SAILCLOTH_DEEP, lw=lw * 0.8, line_color=TIMBER_INK)
        stroke(d, pts(yard), 3.0 * sz, TIMBER_INK)
        stroke(d, pts(yard), 1.6 * sz, TIMBER_LIT)
    # the snapped foremast's splinters
    fx, fy = pts([fore[1]])[0]
    stroke(d, [(fx, fy), (fx + 2.0 * f * sz, fy - 4.0 * sz)], 1.4 * sz, TIMBER_LIT)
    cel(d, P(hull), TIMBER, sh=(0.0, 3.0 * sz), tone=TIMBER_DEEP, hi=(0.0, 1.2 * sz), hi_tone=TIMBER_LIT, lw=lw,
        line_color=TIMBER_INK)
    stroke(d, pts([(-L * 0.46, -4.6), (-L * 0.2, -5.4), (L * 0.3, -6.2), (L * 0.5, -9.4)]), 1.8 * sz, BARNACLE)
    # a hole stove in her side, its ribs across it
    hx, hy = pts([(L * 0.08, -1.0)])[0]
    cel(d, Ell(hx, hy, 5.0 * sz, 2.6 * sz), TIMBER_INK, sh=None, line=False)
    for j in (-2.4, 0.0, 2.4):
        d.line([(hx + j * sz, hy - 2.2 * sz), (hx + j * 0.8 * sz, hy + 2.2 * sz)], fill=TIMBER, width=0.8 * sz)
    if water is not None:
        # the wall's water over her lower side, its wash white along it
        wash = [(-L * 0.62, 0.5), (L * 0.66, 0.5), (L * 0.66, 9.0), (-L * 0.62, 9.0)]

        def wet(C):
            over(C, P(wash), SEA + (235,))
            stroke(C, pts([(-L * 0.62 + L * 0.12 * j, 0.5 - 1.2 * (j % 2)) for j in range(11)]), 2.6, FOAM)
        clipped(d, water, wet)
        for j in range(3):
            wx, wy = pts([(L * (0.55 - 0.08 * j), -1.5 - 2.5 * j)])[0]
            _foam_lobe(d, wx, wy, 3.6 - 0.8 * j)


def _foam_lobe(d, x, y, r, col=FOAM, tone=FOAM_SHADE, line=FOAM_INK):
    cel(d, Ell(x, y, r, r * 0.62), col, sh=(r * 0.25, r * 0.3), tone=tone, lw=0.9, line_color=line)


def _ring(ox, oy, r_out, r_in, a0, a1, lobes, spin, depth, n=96, squash=0.5):
    """A ring of foam on a level plane about (ox, oy): its outer edge scalloped (`lobes` round, `depth` deep, turned
    `spin` degrees), its inner a plain ellipse; the part of it between angles a0 and a1 (90 is toward us)."""
    outer, inner = [], []
    for j in range(n + 1):
        a = a0 + (a1 - a0) * j / float(n)
        r = r_out + depth * abs(math.cos(math.radians((a - spin) * lobes / 2.0)))
        outer.append((ox + r * math.cos(math.radians(a)), oy + r * squash * math.sin(math.radians(a))))
        inner.append((ox + r_in * math.cos(math.radians(a)), oy + r_in * squash * math.sin(math.radians(a))))
    return Poly(outer + list(reversed(inner)))


@landmark("maelstrom", size=(212, 320), anchor=(106, 266), cells=MAEL_FEET, frames=MAEL_FRAMES, fps=6,
          emit=[dict(x=-40, y=-214, sx=30, sy=6, kind="mist", rate=2.0, rgb=(0.92, 0.98, 1.0)),
                dict(x=36, y=-20, sx=40, sy=6, kind="mist", rate=1.5, rgb=(0.9, 0.97, 1.0))])
def maelstrom(d, g, m):
    """The Maelstrom: the sea standing up out of the trench as a wall of water turning round on itself, a tower of it
    four characters tall, turquoise lit on its left and deep on its right, bands of paler and deeper water and streaks of
    foam winding up it as it turns, its mouth a whirlpool going down into a dark throat with arms of foam wheeling in it,
    its crest breaking white all round its rim and spray flung off it; three wrecked ships caught in its wall going round,
    heeled over, dipping as they come across its face; a skirt of churning white water round its foot. It turns a third
    of a turn over its frames (the ships' step)."""
    ox, oy = m.at(0, 0)
    spin = m.phase * TURN
    slow = m.phase * TURN * 0.5

    def zs(n=40):
        return [MAEL_TOP * k / float(n) for k in range(n + 1)]
    r0 = _mael_r(0)
    # its shadow on the water, and the skirt of white water round its foot (the tower stands in it)
    pool(d, ox, oy + 4, 96, 44, 70)

    def skirt(L, a0, a1):
        ring = _ring(ox, oy + 1.0, 80.0, r0 - 6.0, a0, a1, 12, slow, 12.0)
        cel(L, ring, mix(FOAM_SHADE, SEA_LIT, 0.4), sh=(0.0, 4.0), tone=mix(FOAM_SHADE, SEA, 0.45), lw=1.1, line_color=FOAM_INK)
        # heaps of white foam churned up on it, turning with it
        for k in range(12):
            a = slow + k * 30.0 + 15.0
            if not (a0 <= ((a - a0) % 360.0) + a0 <= a1):
                continue
            rr = 70.0 + 6.0 * (k % 2)
            _foam_lobe(L, ox + rr * math.cos(math.radians(a)), oy + 1.0 + rr * 0.5 * math.sin(math.radians(a)), 9.0 - 2.0 * (k % 3))
        # the water's streaks drawn round into it
        for k in range(8):
            a = slow * 2.0 + k * 45.0 + 10.0
            if not (a0 <= ((a - a0) % 360.0) + a0 <= a1):
                continue
            pts_ = [(ox + (r0 + 6.0 + 2.0 * j) * math.cos(math.radians(a + j * 6.0)),
                     oy + 1.0 + (r0 + 6.0 + 2.0 * j) * 0.5 * math.sin(math.radians(a + j * 6.0))) for j in range(6)]
            stroke(L, pts_, 1.6, SEA_LIT)
    skirt(d, 180.0, 360.0)
    # the ships going round: where each is on its path, its tilt along it and which way it faces
    ships = []
    for i in range(SHIPS):
        a = (spin + 120.0 * i + 30.0) % 360.0
        s = math.sin(math.radians(a))
        z = 108.0 - 30.0 * s
        px, py = _mael_pt(ox, oy, a, z, out=4.0)
        a2 = a + 3.0
        qx, qy = _mael_pt(ox, oy, a2, 108.0 - 30.0 * math.sin(math.radians(a2)), out=4.0)
        facing = 1 if qx > px else -1
        tilt = max(-32.0, min(32.0, math.degrees(math.atan2(qy - py, abs(qx - px) + 1e-6)) * facing))
        length = 54.0 * (0.4 + 0.6 * abs(s))
        ships.append((s, px, py, tilt, length, facing, i))
    for (s, px, py, tilt, length, facing, i) in sorted(ships):
        if s < -0.05:
            _ship(d, px, py, tilt, length, facing)
    # the tower: its outline from its right edge up, over the back of its mouth, down its left edge, and across its foot
    right = [(ox + _mael_r(z), oy - z) for z in zs()]
    left = [(ox - _mael_r(z), oy - z) for z in reversed(zs())]
    rt = _mael_r(MAEL_TOP)
    back = arc_pts(ox, oy - MAEL_TOP, rt, rt * 0.5, 0, -180, 24)
    foot = arc_pts(ox, oy, r0, r0 * 0.5, 180, 0, 24)
    tower = Poly(right + back[1:-1] + left + foot[1:-1])

    def face(L):
        """What is on the tower's face, drawn on a layer clipped to it."""
        L.rectangle([ox - 120, oy - 320, ox + 120, oy + 60], fill=SEA)
        # the side away from the light in shade, deeper still at its edge; the side toward it lit
        for (k, col, side) in ((0.30, SEA_MID, 1), (0.70, SEA_DEEP, 1), (-0.60, SEA_LIT, -1)):
            edge = [(ox + _mael_r(z) * k + 4.0 * math.sin(z / 26.0), oy - z) for z in zs()]
            Poly([(ox + 140 * side, oy - 330)] + edge[::-1] + [(ox + 140 * side, oy + 60)]).draw(L, fill=col)
        # bands of paler and deeper water winding up it as it turns, each a strip whose angle grows with height
        for k in range(6):
            for (w, col, a0) in ((10.0, mix(SEA_LIT, SEA, 0.45), 0.0), (6.0, mix(SEA_DEEP, SEA_MID, 0.35), 30.0)):
                edge0, edge1 = [], []
                for z in zs(60):
                    a = spin + k * 60.0 + a0 - z * 0.95
                    s = math.sin(math.radians(a))
                    if s <= 0.0:
                        if edge0:
                            break
                        continue
                    edge0.append(_mael_pt(ox, oy, a - w * s, z))
                    edge1.append(_mael_pt(ox, oy, a + w * s, z))
                if len(edge0) > 2:
                    Poly(edge0 + list(reversed(edge1))).draw(L, fill=col)
        # streaks of foam racing round it, thin and white
        for k in range(6):
            pts_, ws = [], []
            for z in zs(60):
                a = spin + k * 60.0 + 15.0 - z * 0.95
                s = math.sin(math.radians(a))
                if s <= 0.08:
                    if pts_:
                        break
                    continue
                pts_.append(_mael_pt(ox, oy, a, z, out=-0.5))
                ws.append(s)
            for j in range(len(pts_) - 1):
                if (j + k) % 9 in (6, 7, 8):
                    continue
                stroke(L, [pts_[j], pts_[j + 1]], 0.6 + 2.0 * ws[j], FOAM if ws[j] > 0.45 else FOAM_SHADE)
        # the deep low down, where the trench's water is drawn into it, and the light in its upper left edge
        M = L.sub()
        tower.draw(M, fill=(255, 255, 255))
        band(L, M, (0.0, 1.0), 14.0, SEA_DEEP + (140,))
        band(L, M, LIGHT, 2.2, (206, 248, 244, 255))
    clipped(d, tower, face)
    tower.draw(d, fill=None, outline=SEA_INK, width=1.6)
    # the crest: a ring of breaking white water round the mouth, scalloped, turning slower than the wall
    crest = _ring(ox, oy - MAEL_TOP, rt + 7.0, 0.0, 0.0, 360.0, 12, slow, 6.0)
    cel(d, crest, FOAM, sh=(0.0, 3.5), tone=FOAM_SHADE, lw=1.3, line_color=FOAM_INK)
    # the mouth: a whirlpool seen from above, going down in rings to a dark throat, arms of foam wheeling in it
    mouth = Ell(ox, oy - MAEL_TOP, rt - 4.0, (rt - 4.0) * 0.5, 64)

    def whirl(L):
        mouth.draw(L, fill=SEA_MID)
        for (t, col) in ((0.80, SEA_DEEP), (0.58, mix(SEA_DEEP, SEA_DARK, 0.5)), (0.38, SEA_DARK), (0.20, SEA_NIGHT)):
            r = (rt - 4.0) * t
            # each ring deeper down the throat, so lower on the screen and toward its near side
            Ell(ox + 2.0 * (1 - t), oy - MAEL_TOP + (1 - t) * 14.0, r, r * 0.5, 48).draw(L, fill=col)
        for k in range(3):
            pts_ = []
            for j in range(26):
                t = j / 25.0
                a = math.radians(spin * 1.5 + k * 120.0 + t * 300.0)
                r = (rt - 6.0) * (1.0 - 0.82 * t)
                pts_.append((ox + 2.0 * t + r * math.cos(a), oy - MAEL_TOP + t * 14.0 + r * 0.5 * math.sin(a)))
            for j in range(len(pts_) - 1):
                stroke(L, [pts_[j], pts_[j + 1]], 3.4 * (1.0 - j / 26.0) + 0.6, FOAM_SHADE if j > 12 else FOAM)
        # the far inner wall, lit by the sky
        band(L, mask_of(L, [mouth]), (0.0, 1.0), 5.0, (120, 214, 214, 200))
    clipped(d, mouth, whirl)
    mouth.draw(d, fill=None, outline=SEA_INK, width=1.2)
    # breaking crests rising off the rim, and spray flung off them
    for k in range(6):
        a = slow + k * 60.0 + 15.0
        s = math.sin(math.radians(a))
        px = ox + (rt + 6.0) * math.cos(math.radians(a))
        py = oy - MAEL_TOP + (rt + 6.0) * 0.5 * s
        h = 7.0 + 3.0 * (k % 2)
        curl = Poly([(px - 7.0, py + 1.0), (px - 5.0, py - h), (px + 1.0, py - h - 3.0), (px + 6.0, py - h + 1.0),
                     (px + 3.0, py - h + 3.0), (px + 7.0, py + 1.0)])
        cel(d, curl, FOAM, sh=(1.5, 1.0), tone=FOAM_SHADE, lw=1.0, line_color=FOAM_INK)
        out_ = math.cos(math.radians(a))
        for j in range(3):
            Ell(px + out_ * (6.0 + 5.0 * j), py - h - 5.0 - 3.0 * j, 1.9 - 0.4 * j, 1.7 - 0.4 * j).draw(d, fill=FOAM)
    # the ships going round in front of it, over its face, the water racing past them
    for (s, px, py, tilt, length, facing, i) in sorted(ships):
        if s >= -0.05:
            _ship(d, px, py, tilt, length, facing, water=tower)
    # the skirt's near half, over the tower's foot
    skirt(d, 0.0, 180.0)


def _uv(u, v):
    """Cell (x, y) from (u, v): `u` = x - y across the screen (two to a cell's width), `v` = x + y down it."""
    return ((u + v) // 2, (v - u) // 2)


def _band_cells(u0, u1, v0, v1):
    return [_uv(u, v) for v in range(v0, v1 + 1) for u in range(u0, u1 + 1) if (u + v) % 2 == 0]


def _coral_head(d, x, y, rx, h, col=PINK, seed=0.0):
    """A head of coral at picture point (x, y), `rx` across and `h` tall: a lumpy mound, its knobs lit on their left."""
    pts = []
    n = 9
    for j in range(n + 1):
        t = j / float(n)
        a = math.pi * (1.0 - t)
        bump = 1.0 + 0.16 * math.sin(j * 2.7 + seed)
        pts.append((x + rx * math.cos(a), y - h * math.sin(a) * bump))
    shape = Poly(pts)

    def lay(L):
        cel(L, shape, col, sh=(rx * 0.3, h * 0.1), tone=shade(col, 0.8), hi=(rx * 0.1, h * 0.1), hi_tone=lit(col, 0.6), line=False)
        for j in range(5):
            px = x - rx * 0.6 + rx * 0.3 * j
            py = y - h * (0.35 + 0.3 * _h(seed, j))
            Ell(px, py, 1.6, 1.2).draw(L, fill=shade(col, 0.9))
    done(d, lay, rim=0, deep=0, lw=1.3, line=ink(col))


# -- The wreck the Maelstrom threw out -------------------------------------------------------------------------------
#
# A ship lying broadside across the screen on the shore by the trench, her keel on a band of footing three rows deep, her
# bow (to the left, toward the Maelstrom) up on a head of coral; her masts broken, her sails in rags, weed hung on her.

WRECK_FEET = _band_cells(-4, 4, -2, 0)


@landmark("maelstrom_wreck", size=(208, 168), anchor=(104, 150), cells=WRECK_FEET)
def maelstrom_wreck(d, g, m):
    """A ship the Maelstrom threw out: a merchantman of old timber lying on the shore across the screen, heeled over
    toward us, her bow up on a head of coral and toward the tower of water she came out of; her mainmast standing with
    a torn sail and its yard hanging, her foremast snapped, a hole stove in her side with her ribs across it, weed hung
    over her rail and barnacles along her wale; a spar and a barrel lying by her, a gull on her stern."""
    ox, oy = m.at(0, 0)
    oy -= 10.0
    pool(d, ox + 4, oy + 6, 98, 22, 70)
    # the head of coral under her bow
    _coral_head(d, ox - 66, oy + 2, 26, 22, PINK, 1.0)
    _coral_head(d, ox - 44, oy + 8, 14, 12, ORANGE, 2.0)
    _ship(d, ox + 2, oy - 6, 9.0, 178.0, -1, sz=2.6)
    # weed hung over her rail, in strands
    for (t, n) in ((-0.2, 3), (0.18, 4), (0.36, 2)):
        x0 = ox + 2 - 178.0 * t
        y0 = oy - 6 - 8.4 * 2.6 + 178.0 * t * math.tan(math.radians(9.0)) * -1
        for j in range(n):
            pts_ = [(x0 + 4 * j, y0), (x0 + 4 * j + 1.5, y0 + 6), (x0 + 4 * j - 0.5, y0 + 12 + 2 * (j % 2))]
            stroke(d, pts_, 2.2, ink(KELP))
            stroke(d, pts_, 1.2, KELP_GOLD if j % 2 else KELP)
    # a spar and a barrel lying by her, on her footing
    stroke(d, [(ox + 36, oy + 14), (ox + 86, oy + 4)], 4.6, TIMBER_INK)
    stroke(d, [(ox + 36, oy + 14), (ox + 86, oy + 4)], 3.0, TIMBER_LIT)
    cel(d, Ell(ox + 64, oy + 12, 8.0, 6.0), TIMBER, sh=(2.0, 1.0), tone=TIMBER_DEEP, lw=1.2, line_color=TIMBER_INK)
    for k in (-3.0, 3.0):
        d.line([(ox + 64 + k, oy + 6.5), (ox + 64 + k, oy + 17.5)], fill=IRON, width=1.0)
    # a gull on her stern, looking out at the Maelstrom
    sx, sy = ox + 2 + 178.0 * 0.47 * math.cos(math.radians(9.0)), oy - 6 - 8.0 * 2.6 + 178.0 * 0.47 * math.sin(math.radians(9.0))
    cel(d, Ell(sx, sy - 5.0, 5.4, 3.4), (246, 246, 244), sh=(1.0, 1.0), tone=(206, 210, 216), lw=0.8, line_color=(96, 100, 112))
    cel(d, Ell(sx - 4.2, sy - 8.0, 2.6, 2.4), (246, 246, 244), sh=(0.6, 0.6), tone=(206, 210, 216), lw=0.8, line_color=(96, 100, 112))
    Poly([(sx - 6.6, sy - 8.2), (sx - 9.6, sy - 7.4), (sx - 6.6, sy - 7.0)]).draw(d, fill=(240, 180, 60))
    Poly([(sx + 3.0, sy - 7.0), (sx + 8.0, sy - 4.2), (sx + 3.4, sy - 3.4)]).draw(d, fill=(120, 126, 140))
    Ell(sx - 4.8, sy - 8.6, 0.5, 0.5).draw(d, fill=(30, 30, 40))


# -- The Pearl -------------------------------------------------------------------------------------------------------
#
# A giant clam lying open on a band of footing across the screen thirteen halves wide and five rows deep, front on: its
# lower valve a bowl with a deep wavy lip toward us, its upper valve raised behind it like a fan with its inside (nacre)
# toward us, its mantle a frill of turquoise and violet between them, the pearl sitting on the mantle in its middle. Its
# glow (painted over, the zone being bright) is the pearl's light: a halo round it, on the nacre over it and on the ground
# before it.

CLAM_FEET = _band_cells(-6, 6, -4, 0)
NACRE = (246, 238, 240)
NACRE_PINK = (246, 206, 214)
NACRE_LILAC = (214, 204, 236)
NACRE_TEAL = (196, 236, 232)
NACRE_INK = (136, 112, 140)
SHELL = (236, 222, 200)          # a clam's outer shell, a creamy white banded in coral pink
SHELL_DEEP = (190, 166, 150)
SHELL_INK = (112, 86, 82)
MANTLE = (64, 168, 186)
MANTLE_LIT = (120, 214, 220)
MANTLE_DEEP = (44, 102, 150)
MANTLE_SPOT = (152, 108, 214)
PEARL_BODY = (250, 240, 242)
PEARL_SHADE = (218, 204, 226)
PEARL_GLOW = (255, 232, 236)


def _wave(x0, x1, yfn, waves, amp, n=80):
    """A wavy edge from x0 to x1 about the curve yfn(x): `waves` crests, `amp` deep (zigzag, as a giant clam's lip)."""
    out = []
    for j in range(n + 1):
        t = j / float(n)
        x = x0 + (x1 - x0) * t
        k = (t * waves) % 1.0
        out.append((x, yfn(x) + amp * (abs(k - 0.5) * 2.0 - 0.5) * 2.0))
    return out


@landmark("pearl_clam", size=(300, 262), anchor=(150, 222), cells=CLAM_FEET,
          glow=dict(period=4200, lo=0.55, hi=1.0, blend="over"),
          lights=[dict(x=0, y=-6, w=240, rgb=(1.0, 0.86, 0.9), a=0.3, mode="pulse")])
def pearl_clam(d, g, m):
    """The Pearl: a giant clam the size of a hall lying open, front on: its lower valve a great bowl of creamy shell banded
    in coral pink, ribbed, its lip a deep zigzag toward us; its upper valve raised behind it like a fan as tall as three
    people, its inside the colours of nacre (pearl white, pink, lilac, a green-blue sheen) in rings round its hinge, ribbed
    to a zigzag rim; its mantle a frill of turquoise spotted violet along the lips; and on the mantle in its middle the
    pearl, round and as big as a cart, pale pink-white and glowing, its light on the nacre over it and on the ground
    before it. Garlands of the drowned city's divers hung on its lip, and coins and shells left before it."""
    ox, oy = m.at(0, 0)
    oy -= 4.0
    hy = oy - 92.0                      # the hinge, at the back
    pool(d, ox, oy - 14, 150, 40, 70)
    # the upper valve, raised behind: a fan from the hinge, its inside toward us
    fan_top = lambda x: hy - 118.0 * math.sqrt(max(0.0, 1.0 - (x / 140.0) ** 2)) - 4.0      # noqa: E731
    rim = _wave(-138.0, 138.0, fan_top, 13, 7.0)
    fan = Poly([(ox + x, y) for (x, y) in rim] + [(ox + 64, hy + 4), (ox - 64, hy + 4)])

    def valve(L):
        fan.draw(L, fill=NACRE)

        def nacre(C):
            # rings of nacre's colours about the hinge, and its ribs radiating from it, a shade line and a lit one each
            for (r, col) in ((150, NACRE_PINK), (130, NACRE), (108, NACRE_LILAC), (86, NACRE_TEAL), (62, NACRE_PINK), (38, NACRE)):
                Ell(ox, hy + 4, r, r * 0.86).draw(C, fill=col)
            for k in range(13):
                a = math.radians(180.0 + 180.0 * (k + 0.5) / 13.0)
                C.line([(ox + 20.0 * math.cos(a), hy + 4 + 17.0 * math.sin(a)), (ox + 150.0 * math.cos(a), hy + 4 + 130.0 * math.sin(a))],
                       fill=mix(NACRE_LILAC, NACRE_INK, 0.35), width=1.6)
                a2 = a + math.radians(4.0)
                C.line([(ox + 24.0 * math.cos(a2), hy + 4 + 20.0 * math.sin(a2)), (ox + 150.0 * math.cos(a2), hy + 4 + 130.0 * math.sin(a2))],
                       fill=(255, 252, 252), width=1.0)
        clipped(L, fan, nacre)
        M = L.sub()
        fan.draw(M, fill=(255, 255, 255))
        # the shell's thickness along its rim, creamy and banded pink
        band(L, M, (0.0, -1.0), 5.0, SHELL + (255,))
        band(L, M, (0.0, -1.0), 2.0, PINK + (255,))
        band(L, M, (0.6, 0.4), 10.0, (200, 186, 214, 150))
    done(d, valve, rim=1.2, rim_k=0.6, deep=0, lw=1.6, line=NACRE_INK)
    # the light of the pearl on the nacre over it
    over(d, Ell(ox, oy - 112, 64, 46), (255, 236, 240, 60))
    # the mantle: a frill of turquoise spotted violet filling the clam's opening, its far lip against the fan
    far_lip = lambda x: hy + 6.0 + 14.0 * (x / 132.0) ** 2         # noqa: E731
    near_lip = lambda x: oy - 66.0 + 20.0 * math.sqrt(max(0.0, 1.0 - (x / 134.0) ** 2))   # noqa: E731
    far = _wave(-132.0, 132.0, far_lip, 11, 4.0)
    near = _wave(-134.0, 134.0, near_lip, 11, 6.0)
    mantle = Poly([(ox + x, y) for (x, y) in far] + [(ox + x, y) for (x, y) in reversed(near)])

    def frill(L):
        mantle.draw(L, fill=MANTLE)
        for j in range(4):
            t = (j + 1) / 5.0
            pts_ = [(ox + x, far_lip(x) + (near_lip(x) - far_lip(x)) * t + 3.0 * math.sin(x / 9.0 + j)) for x in range(-128, 129, 4)]
            L.line(pts_, fill=MANTLE_LIT if j % 2 == 0 else MANTLE_DEEP, width=2.0)
        for j in range(34):
            x = -124.0 + 248.0 * _h(j, 3.1)
            t = 0.15 + 0.7 * _h(j, 5.7)
            y = far_lip(x) + (near_lip(x) - far_lip(x)) * t
            Ell(ox + x, y, 2.2, 1.4).draw(L, fill=MANTLE_SPOT if j % 3 else (240, 220, 120))
        M = L.sub()
        mantle.draw(M, fill=(255, 255, 255))
        band(L, M, (0.0, -1.0), 4.0, MANTLE_DEEP + (255,))
    done(d, frill, rim=1.0, rim_k=0.6, deep=1.2, deep_k=0.5, lw=1.3, line=MANTLE_DEEP)
    # the pearl, sitting on the mantle in the middle
    px, py, pr = ox, oy - 80.0, 28.0
    pearl = Ell(px, py, pr, pr, 64)

    def orb(L):
        pearl.draw(L, fill=PEARL_BODY)
        over(L, Ell(px + 7, py + 8, pr * 0.86, pr * 0.82), PEARL_SHADE + (255,))
        over(L, Ell(px + 2, py + 2, pr * 0.84, pr * 0.84), PEARL_BODY + (255,))
        # the mantle's turquoise thrown up into its foot, a pink sheen across it
        over(L, Ell(px, py + pr * 0.9, pr * 0.8, pr * 0.3), MANTLE_LIT + (150,))
        over(L, Ell(px - 4, py - 2, pr * 0.7, pr * 0.5), (255, 226, 232, 120))
        Ell(px - 9, py - 11, 6.0, 4.4).draw(L, fill=(255, 255, 255))
        Ell(px - 13, py - 3, 1.8, 1.6).draw(L, fill=(255, 255, 255))
    done(d, orb, rim=0, deep=0, lw=1.3, line=(160, 132, 168))
    # the lower valve: a great bowl of shell toward us, ribbed, its lip a deep zigzag
    bowl_foot = lambda x: oy + 2.0 - 30.0 * (x / 140.0) ** 2       # noqa: E731
    lip = _wave(-140.0, 140.0, near_lip, 11, 6.0)
    bowl = Poly([(ox + x, y) for (x, y) in lip] + [(ox + x, bowl_foot(x)) for x in range(140, -141, -4)])

    def lower(L):
        bowl.draw(L, fill=SHELL)
        # bands of coral pink across it, the growth of years
        for (t, col) in ((0.22, PINK_LIT), (0.46, PINK), (0.72, PINK_LIT)):
            pts_ = [(ox + x, near_lip(x) + (bowl_foot(x) - near_lip(x)) * t) for x in range(-140, 141, 4)]
            stroke(L, pts_, 5.0, col)
        # its ribs, down from each crest of its lip toward its foot
        for k in range(12):
            x = -140.0 + 280.0 * (k + 0.5) / 11.0
            if abs(x) > 136:
                continue
            x2 = x * 0.82
            L.line([(ox + x, near_lip(x) + 2.0), (ox + x2, bowl_foot(x2) - 1.0)], fill=SHELL_DEEP, width=2.2)
            L.line([(ox + x - 3.0, near_lip(x - 3.0) + 3.0), (ox + x2 - 2.5, bowl_foot(x2) - 2.0)], fill=(252, 244, 232), width=1.0)
        M = L.sub()
        bowl.draw(M, fill=(255, 255, 255))
        band(L, M, (0.5, 0.8), 9.0, SHELL_DEEP + (200,))
        band(L, M, (0.0, 1.0), 4.0, (166, 140, 132, 230))
    done(d, lower, rim=1.2, rim_k=0.7, deep=0, lw=1.6, line=SHELL_INK)
    # the divers' garlands hung on its lip: flowers of the forum's colours on a cord
    for (x0, x1) in ((-112.0, -52.0), (52.0, 112.0)):
        cord = [(ox + x0 + (x1 - x0) * t / 10.0, near_lip(x0 + (x1 - x0) * t / 10.0) + 4.0 + 10.0 * math.sin(math.pi * t / 10.0))
                for t in range(11)]
        stroke(d, cord, 1.0, (120, 84, 60))
        for (j, (cx, cy)) in enumerate(cord[1:-1]):
            col = (PINK, (255, 236, 160), VIOLET, (255, 255, 250))[j % 4]
            cel(d, Ell(cx, cy, 2.8, 2.4), col, sh=(0.8, 0.8), tone=shade(col, 0.6), lw=0.7, line_color=ink(col))
    # coins and shells left before it
    for j in range(9):
        x = -70.0 + 140.0 * _h(j, 7.3)
        y = bowl_foot(x) + 2.0 + 4.0 * _h(j, 1.9)
        if j % 3 == 0:
            cel(d, Ell(ox + x, y, 3.0, 1.6), (236, 194, 80), sh=(0.8, 0.4), tone=(186, 140, 50), lw=0.7, line_color=(110, 80, 30))
        else:
            cel(d, Poly([(ox + x - 3.4, y), (ox + x, y - 3.6), (ox + x + 3.4, y)]), PINK_LIT, sh=(0.8, 0.4), tone=PINK,
                lw=0.7, line_color=PINK_DEEP)
    # the glow: the pearl's light, a halo round it, on the nacre over it and on the ground before it
    if g is not None:
        glow_dot(g, px, py, 50, PEARL_GLOW)
        over(g, Ell(px, py, pr + 2, pr + 2), (255, 246, 248, 120))
        over(g, Ell(ox, oy + 16, 120, 22), (255, 226, 234, 70))
        over(g, Ell(ox, oy + 16, 70, 13), (255, 232, 238, 70))


# -- The temple's gate -----------------------------------------------------------------------------------------------
#
# Two marble columns on a band of footing across the screen, the way between them five cells wide (`under`), a lintel
# over it with a pediment that has a scallop shell carved in it; barnacles and coral grown on it, kelp hanging from it.

ARCH_FEET = _band_cells(-7, -5, -1, 0) + _band_cells(5, 7, -1, 0)
ARCH_WAY = _band_cells(-4, 4, -1, 0)


@landmark("pearl_arch", size=(300, 232), anchor=(150, 212), cells=ARCH_FEET, under=ARCH_WAY)
def pearl_arch(d, g, m):
    """The drowned temple's gate: two fluted columns of marble on square plinths with a lintel across them and a pediment
    over it, a scallop shell carved in its face; one column cracked, the lintel's corner broken off and lying at its
    foot; barnacles crusting the columns' feet, heads of coral grown on the lintel's top, a sea fan up one column and
    kelp hanging from the lintel in strands, the whole of it the white of marble long under the sea."""
    ox, oy = m.at(0, 0)
    oy -= 5.0
    zl = 150.0                       # the lintel's foot
    cols = (-120.0, 120.0)
    for cx in cols:
        pool(d, ox + cx, oy + 2, 34, 12, 70)
    for (k, cx) in enumerate(cols):
        def col_(L, cx=cx, k=k):
            # the plinth
            Poly([(ox + cx - 26, oy - 2), (ox + cx + 26, oy - 2), (ox + cx + 26, oy - 16), (ox + cx - 26, oy - 16)]).draw(L, fill=MARBLE)
            Poly([(ox + cx - 26, oy - 16), (ox + cx + 26, oy - 16), (ox + cx + 20, oy - 24), (ox + cx - 32, oy - 24)]).draw(L, fill=MARBLE_LIT)
            Poly([(ox + cx + 26, oy - 2), (ox + cx + 26, oy - 16), (ox + cx + 20, oy - 24), (ox + cx + 20, oy - 10)]).draw(L, fill=MARBLE_DEEP)
            # the shaft, fluted, tapering a little
            sh_ = Poly([(ox + cx - 16, oy - 24), (ox + cx + 16, oy - 24), (ox + cx + 14, oy - zl + 12), (ox + cx - 14, oy - zl + 12)])
            sh_.draw(L, fill=MARBLE)
            Poly([(ox + cx + 6, oy - 24), (ox + cx + 16, oy - 24), (ox + cx + 14, oy - zl + 12), (ox + cx + 5, oy - zl + 12)]).draw(L, fill=MARBLE_DEEP)
            Poly([(ox + cx - 16, oy - 24), (ox + cx - 10, oy - 24), (ox + cx - 9, oy - zl + 12), (ox + cx - 14, oy - zl + 12)]).draw(L, fill=MARBLE_LIT)
            for j in range(-3, 4):
                L.line([(ox + cx + j * 4.2, oy - 26), (ox + cx + j * 3.7, oy - zl + 14)], fill=mix(MARBLE_DEEP, MARBLE, 0.4), width=0.8)
            # the capital
            Poly([(ox + cx - 22, oy - zl + 12), (ox + cx + 22, oy - zl + 12), (ox + cx + 26, oy - zl), (ox + cx - 26, oy - zl)]).draw(L, fill=MARBLE)
            for sx in (-1, 1):
                Ell(ox + cx + sx * 20, oy - zl + 7, 5.0, 4.4).draw(L, fill=MARBLE_LIT, outline=MARBLE_DEEP, width=1.0)
            if k == 0:
                # a crack down the left column
                L.line([(ox + cx - 4, oy - zl + 20), (ox + cx + 2, oy - 96), (ox + cx - 3, oy - 70), (ox + cx + 3, oy - 52)],
                       fill=MARBLE_INK, width=1.1)
        done(d, col_, rim=1.0, rim_k=0.6, deep=1.2, deep_k=0.5, lw=1.5, line=MARBLE_INK)
        # barnacles crusting its foot
        for j in range(10):
            bx = ox + cx - 24 + 48 * _h(j, k + 1.3)
            by = oy - 4 - 22 * _h(j, k + 4.1) ** 2
            cel(d, Ell(bx, by, 2.4, 1.8), BARNACLE, sh=(0.6, 0.6), tone=(190, 184, 170), lw=0.7, line_color=(130, 124, 116))
    # a sea fan up the right column, violet
    fx, fy = ox + 136, oy - 22
    for j in range(7):
        a = math.radians(-120 + j * 12)
        stroke(d, [(fx, fy), (fx + 30 * math.cos(a), fy + 46 * math.sin(a))], 2.0, ink(VIOLET))
        stroke(d, [(fx, fy), (fx + 30 * math.cos(a), fy + 46 * math.sin(a))], 1.0, VIOLET)
    # the lintel and the pediment over it
    lintel = Poly([(ox - 150 + 6, oy - zl), (ox + 150 - 6, oy - zl), (ox + 150 - 6, oy - zl - 22), (ox - 150 + 6, oy - zl - 22)])
    ped = Poly([(ox - 136, oy - zl - 22), (ox + 136, oy - zl - 22), (ox, oy - zl - 66)])

    def top(L):
        lintel.draw(L, fill=MARBLE)
        Poly([(ox - 144, oy - zl - 4), (ox + 144, oy - zl - 4), (ox + 144, oy - zl), (ox - 144, oy - zl)]).draw(L, fill=MARBLE_DEEP)
        for j in range(-6, 7):
            L.line([(ox + j * 20, oy - zl - 6), (ox + j * 20, oy - zl - 18)], fill=MARBLE_DEEP, width=1.0)
        ped.draw(L, fill=MARBLE_LIT)
        Poly([(ox - 120, oy - zl - 26), (ox + 120, oy - zl - 26), (ox, oy - zl - 60)]).draw(L, fill=MARBLE)
        # the scallop shell carved in the pediment's face
        sx, sy = ox, oy - zl - 30
        for k in range(9):
            a = math.radians(180 + 20 * k + 10)
            Poly([(sx, sy), (sx + 26 * math.cos(a - 0.17), sy + 20 * math.sin(a - 0.17)),
                  (sx + 27 * math.cos(a + 0.17), sy + 21 * math.sin(a + 0.17))]).draw(
                L, fill=MARBLE_LIT if k % 2 else mix(MARBLE, MARBLE_DEEP, 0.4))
        # the broken corner of the lintel, at its right end
        Poly([(ox + 150 - 6, oy - zl - 22), (ox + 124, oy - zl - 22), (ox + 132, oy - zl - 10), (ox + 150 - 6, oy - zl - 6)]).draw(L, fill=CLEAR)
    done(d, top, rim=1.2, rim_k=0.6, deep=1.4, deep_k=0.5, lw=1.6, line=MARBLE_INK)
    # heads of coral grown on its top, kelp hanging from it in strands
    _coral_head(d, ox - 70, oy - zl - 22, 20, 16, PINK, 3.0)
    _coral_head(d, ox + 62, oy - zl - 22, 14, 12, ORANGE, 4.0)
    _coral_head(d, ox - 96, oy - zl - 22, 10, 9, VIOLET, 5.0)
    for (x0, n) in ((-54.0, 3), (30.0, 2), (88.0, 3)):
        for j in range(n):
            ln = 24.0 + 10.0 * _h(x0, j)
            pts_ = [(ox + x0 + 5 * j, oy - zl + 1), (ox + x0 + 5 * j + 2.5, oy - zl + ln * 0.5), (ox + x0 + 5 * j - 1.0, oy - zl + ln)]
            stroke(d, pts_, 3.0, ink(KELP))
            stroke(d, pts_, 1.8, KELP_GOLD if j % 2 else KELP)
    # the lintel's broken corner lying at the right column's foot
    cel(d, Poly([(ox + 96, oy - 2), (ox + 116, oy - 4), (ox + 118, oy - 14), (ox + 100, oy - 13)]), MARBLE, sh=(3.0, 1.0),
        tone=MARBLE_DEEP, lw=1.3, line_color=MARBLE_INK)
