"""The Metropolis's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Idol, a hologram many storeys tall
over a plaza of the neon strip, a singer made of light standing on the beam of her dais, the projectors that throw her
round her; and the Sun Engine, a torus of steel on pylons in the reactor park with a caged sun burning in it, pulsing,
coolant round it. The Metropolis is a night city in the rain under the dark grade, where lights and glows are what is
seen: the Idol is all glow but her dais and her projectors (she hides nobody), and the Sun Engine's sun is light added
over its steel."""

import math

from PIL import Image

from generate_landmarks import (CELL_UNITS, Ell, Limb, Poly, RRect, arc_pts, band, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                done, glow_dot, glow_shape, hull, ink, landmark, lathe, light_mass, lit, mask_of, mix, over,
                                pool, rect, shade, solid, stroke, tint, tones, HW, HH)

CLEAR = (0, 0, 0, 0)

STEEL_LIT = (158, 168, 196)
STEEL = (112, 120, 148)        # the towers' steel (generate_tiles: TOWER_STEEL), a step lighter
STEEL_SHADE = (76, 82, 108)
STEEL_DEEP = (40, 44, 64)
GUNMETAL = (62, 68, 92)
GLASS_DARK = (40, 50, 78)
HOLO = (70, 226, 255)          # the hologram's cyan (the signs' cyan, a step bluer)
HOLO_PALE = (196, 250, 255)
HOLO_DEEP = (30, 120, 210)
HOLO_PINK = (255, 76, 196)     # the signs' magenta
HOLO_PINK_PALE = (255, 190, 236)
NEON_AMBER = (255, 179, 71)
COOLANT = (146, 232, 72)       # the reactor's coolant (generate_tiles: COOLANT_ACID)
COOLANT_HOT = (222, 255, 146)
HAZARD = (244, 196, 52)
SUN_CORE = (255, 252, 232)
SUN = (255, 222, 110)
SUN_HOT = (255, 168, 58)
SUN_DEEP = (236, 96, 40)
ARC = (140, 236, 255)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _disc_cells(cx, cy, r):
    """The cells whose middles are within `r` of cell point (cx, cy): a round foot."""
    k = int(math.ceil(r)) + 1
    return [(x, y) for y in range(int(cy) - k, int(cy) + k + 1) for x in range(int(cx) - k, int(cx) + k + 1)
            if math.hypot(x - cx, y - cy) <= r]


# -- The Idol ------------------------------------------------------------------------------------------------
#
# All of her is on the glow (light, added), so she hides nobody: the picture's solid part is her dais alone, and
# the game fades a landmark only where its picture is solid over whoever is behind it.

IDOL_C = (-1, -1)       # the dais's middle, from the anchor (its footing three cells square)
DAIS_H = 24.0
FLOAT = 8.0             # she stands this far over her dais, on its beam
SING = 0.92             # ...and is drawn at this of the size her figure is written in (her raised hand 208 over her feet)


def _fig(fx, fy, pts):
    """Points of the figure (u across, v up from her feet, as written) on the picture."""
    return [(fx + u * SING, fy - v * SING) for (u, v) in pts]


def _note(g, x, y, s, col):
    """A note of music floating off her, on the glow."""
    over(g, Ell(x, y, 3.2 * s, 2.4 * s), col + (230,))
    over(g, Poly([(x + 2.4 * s, y - 0.5 * s), (x + 3.4 * s, y - 0.5 * s), (x + 3.4 * s, y - 13 * s), (x + 2.4 * s, y - 13 * s)]), col + (230,))
    over(g, Poly([(x + 3.0 * s, y - 13 * s), (x + 8.0 * s, y - 9.5 * s), (x + 7.4 * s, y - 7.2 * s), (x + 3.0 * s, y - 10.2 * s)]), col + (230,))


def _sparkle(g, x, y, r, col):
    k = r * 0.26
    over(g, Poly([(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k), (x, y + r), (x - k, y + k), (x - r, y), (x - k, y - k)]),
         col + (240,))


def _cr(pts, n=6, closed=True):
    """A smooth outline through `pts` (Catmull-Rom), `n` points a span."""
    out = []
    k = len(pts)
    spans = k if closed else k - 1
    for i in range(spans):
        p0, p1 = pts[(i - 1) % k] if closed or i > 0 else pts[0], pts[i]
        p2 = pts[(i + 1) % k]
        p3 = pts[(i + 2) % k] if closed or i + 2 < k else pts[-1]
        for j in range(n):
            t = j / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 +
                                    (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in range(2)))
    if not closed:
        out.append(pts[-1])
    return out


def _singer(g, fx, fy):
    """The singer (redrawn in the sprite quality pass, 2026-12-11): a chibi idol of light half as tall again as a house,
    a big round head with big shining eyes and a mouth open in song, twin tails streaming out to either side in long
    curls, one arm flung up to the sky with two fingers raised, the microphone at her lips in the other hand, a flared
    dress over petticoats, a bow, boots; each part cel-shaded in the hologram's own light (its fill, a third of it deeper
    blue on its right, a pale rim on its left), inked in white light, broken by scanlines and one band slipped sideways."""
    L = g.sub()                                   # she is drawn on a layer of her own, then cut and slipped
    line = HOLO_PALE + (255,)
    lw = 1.6

    def F(pts):
        return [(fx + u * SING, fy - v * SING) for (u, v) in pts]

    def part(pts, col, shade_=None, rim=None, sh=6.0, smooth=True, w=lw, closed=True):
        q = F(_cr(pts, 6, closed) if smooth else pts)
        shape = Poly(q)
        cel(L, shape, col, sh=(sh, 0.0) if shade_ else None, tone=shade_, hi=(sh * 0.4, 0.0) if rim else None, hi_tone=rim,
            line_color=line, lw=w)
        return shape

    body = HOLO + (140,)
    body_sh = HOLO_DEEP + (175,)
    body_rim = HOLO_PALE + (150,)
    skin = HOLO_PALE + (110,)
    skin_sh = HOLO + (150,)
    hair = HOLO_PINK + (170,)
    hair_sh = (176, 40, 150, 200)
    hair_rim = HOLO_PINK_PALE + (190,)
    # her twin tails behind her: from the bobbles high on her head out to either side and down in long curls
    for sd in (-1, 1):
        outer = [(sd * 30, 178), (sd * 52, 182), (sd * 70, 164), (sd * 74, 132), (sd * 66, 100), (sd * 72, 72), (sd * 86, 50),
                 (sd * 80, 40)]
        inner = [(sd * 74, 56), (sd * 60, 72), (sd * 54, 100), (sd * 58, 130), (sd * 52, 158), (sd * 36, 166)]
        part(outer + inner, hair, hair_sh if sd > 0 else (210, 56, 170, 190), hair_rim, sh=8.0)
        L.line(F(_cr([(sd * 46, 172), (sd * 62, 150), (sd * 64, 122), (sd * 60, 98), (sd * 68, 72)], 5, False)), fill=HOLO_PINK_PALE + (220,),
               width=1.2)
    # her legs and boots
    for (s_, knee, foot) in ((-1, (-9, 36), (-10, 2)), (1, (11, 38), (14, 4))):
        part([(s_ * 4 - 6, 64), (s_ * 4 + 6, 64), (knee[0] + 5, knee[1]), (knee[0] - 5, knee[1])], skin, skin_sh, None, sh=3.0, smooth=False)
        part([(knee[0] - 7, knee[1] + 2), (knee[0] + 7, knee[1] + 2), (foot[0] + 7, foot[1] + 6), (foot[0] + 9 * s_ + 4, foot[1] + 2),
              (foot[0] + 9 * s_ + 4, foot[1] - 2), (foot[0] - 7, foot[1] - 2)], HOLO_DEEP + (190,), (20, 70, 160, 210), HOLO + (180,), sh=4.0,
             smooth=False)
        Poly(F([(knee[0] - 8, knee[1] + 3), (knee[0] + 8, knee[1] + 3), (knee[0] + 8, knee[1] - 2), (knee[0] - 8, knee[1] - 2)])).draw(
            L, fill=HOLO_PINK + (230,))
    # the dress: petticoats under a skirt flared like a bell with a scalloped hem, a bodice, a bow at her breast
    hem = []
    for i in range(9):
        u = -46 + i * 11.5
        hem += [(u, 58 + (3 if i % 2 else 0))]
    part([(-50, 60), (-36, 54), (-18, 56), (0, 53), (18, 56), (36, 54), (50, 60), (44, 66), (-44, 66)], HOLO_PINK + (200,), None, None)
    part([(-44, 62), (-30, 80), (-16, 92), (16, 92), (30, 80), (44, 62), (30, 58), (15, 61), (0, 58), (-15, 61), (-30, 58)],
         body, body_sh, body_rim, sh=14.0)
    for u in (-26, -13, 0, 13, 26):
        L.line(F([(u * 0.42, 90), (u, 62)]), fill=HOLO_PALE + (170,), width=1.2)
    part([(-15, 90), (15, 90), (17, 104), (13, 116), (-13, 116), (-17, 104)], body, body_sh, body_rim, sh=7.0)
    part([(-11, 108), (0, 103), (11, 108), (11, 98), (0, 102), (-11, 98)], HOLO_PINK + (235,), None, None, smooth=False)
    Ell(*F([(0, 103)])[0], 2.6, 2.6).draw(L, fill=HOLO_PINK_PALE + (255,))
    # her arms: the right (on our left) flung up to the sky past her head, two fingers raised; the left (on our right)
    # bringing the microphone to her lips; puffed sleeves at their shoulders
    arm_up = Limb(F([(-15, 110), (-36, 128), (-46, 158), (-48, 192)]), [4.6, 4.2, 3.8, 3.6], cap=True, cap0=True)
    cel(L, arm_up, skin, sh=(2.4, 0.0), tone=skin_sh, line_color=line, lw=lw)
    hx, hy = F([(-48, 196)])[0]
    for (a, ln) in ((-112, 11), (-78, 11)):
        r = math.radians(a)
        L.line([(hx, hy), (hx + ln * math.cos(r), hy + ln * math.sin(r))], fill=line, width=2.6)
    cel(L, Ell(hx, hy + 1, 4.8, 4.4), skin, sh=None, line_color=line, lw=1.4)
    arm_mic = Limb(F([(15, 110), (34, 100), (28, 118), (14, 126)]), [4.6, 4.2, 3.8, 3.8], cap=True, cap0=True)
    cel(L, arm_mic, skin, sh=(2.4, 0.0), tone=skin_sh, line_color=line, lw=lw)
    for sd in (-1, 1):
        part([(sd * 9, 116), (sd * 20, 120), (sd * 24, 110), (sd * 18, 102), (sd * 10, 106)], body, body_sh, body_rim, sh=4.0)
    # her head: a big round face under a fringe, big shining eyes, a mouth open in song, a blush
    cx, cy = F([(0, 150)])[0]
    hr = 34.0 * SING
    back = part([(-40, 150), (-36, 178), (-20, 190), (0, 194), (20, 190), (36, 178), (40, 150), (36, 128), (24, 122), (-24, 122), (-36, 128)],
                hair, hair_sh, hair_rim, sh=10.0)
    face = Ell(cx, cy + 3, hr * 0.9, hr * 0.86)
    cel(L, face, skin, sh=(6.0, 0.0), tone=skin_sh, line_color=line, lw=lw)
    part([(-36, 152), (-34, 176), (-18, 188), (0, 190), (18, 188), (34, 176), (36, 152), (30, 158), (22, 150), (14, 160), (4, 150),
          (-6, 160), (-14, 150), (-24, 160), (-30, 152)], hair, hair_sh, hair_rim, sh=8.0, smooth=False)
    for sd in (-1, 1):
        ex, ey = F([(sd * 13, 144)])[0]
        Ell(ex, ey, 5.0, 6.8).draw(L, fill=HOLO_PALE + (255,))
        Ell(ex, ey + 0.8, 3.8, 5.4).draw(L, fill=HOLO_PINK + (255,))
        Ell(ex, ey + 1.6, 2.2, 3.4).draw(L, fill=(120, 20, 120, 255))
        Ell(ex - 1.4, ey - 1.8, 1.6, 1.8).draw(L, fill=(255, 255, 255, 255))
        Ell(ex + 1.4, ey + 2.6, 0.8, 0.8).draw(L, fill=(255, 255, 255, 255))
        L.line([(ex - 5.4, ey - 6.6), (ex + 5.4 * sd * 0.2, ey - 7.6), (ex + 5.4, ey - 6.0)], fill=line, width=1.6)
        over(L, Ell(*F([(sd * 22, 134)])[0], 4.4, 2.6), HOLO_PINK + (170,))
    mx, my = F([(2, 128)])[0]
    cel(L, Ell(mx, my, 3.6, 3.0), (120, 20, 110, 255), sh=None, line_color=line, lw=1.0)
    Ell(mx, my + 1.0, 2.0, 1.2).draw(L, fill=HOLO_PINK + (255,))
    # the bobbles that tie her tails, and the microphone at her lips
    for sd in (-1, 1):
        b = F([(sd * 34, 182)])[0]
        cel(L, Ell(b[0], b[1], 6.0, 6.0), HOLO_PINK_PALE + (240,), sh=(2.0, 0.0), tone=HOLO_PINK + (240,), line_color=line, lw=1.2)
    mk = F([(12, 124)])[0]
    L.line([(mk[0] + 4, mk[1] + 10), mk], fill=line, width=3.0)
    cel(L, Ell(mk[0] - 1, mk[1] - 2, 4.2, 4.2), HOLO_PINK_PALE + (255,), sh=None, line_color=line, lw=1.0)
    # scanlines: thin gaps across her every few units
    W, H = L._img.size
    s = L._s
    y = 0.0
    while y * s < H:
        L._d.rectangle([0, int(y * s), W, int((y + 0.8) * s)], fill=CLEAR)
        y += 6.5
    # one band of her slipped sideways and tinted, as a hologram glitches
    by0, by1 = int((fy - 82 * SING) * s), int((fy - 72 * SING) * s)
    band_ = L._img.crop((0, by0, W, by1))
    r_, g_, b_, a_ = band_.split()
    tint_ = Image.merge("RGBA", (r_.point(lambda v: min(255, v + 90)), g_.point(lambda v: v // 2), b_, a_))
    L._d.rectangle([0, by0, W, by1], fill=CLEAR)
    L._img.paste(tint_, (int(7 * s), by0), tint_)
    g.merge(L)


def _dais(d, g, m):
    """Her dais: a round plinth of dark steel in two steps, the emitter's ring and its lens on top, light strips round
    it, the hologram's cyan caught along its rims; and at its foot what her fans have left her, a bear with a bow, a
    bouquet in pink paper, light sticks crossed (the sprite quality pass, 2026-12-11)."""
    cx, cy = m.at(*IDOL_C)
    pool(d, cx + 4, cy + 3, 64, 30, 70)
    mass = lathe(d, m, IDOL_C[0], IDOL_C[1], [(0, 60.0), (10, 60.0), (10, 50.0), (DAIS_H - 4, 46.0), (DAIS_H - 4, 40.0), (DAIS_H, 38.0)],
                 GUNMETAL, dark=STEEL_DEEP, top=STEEL, lw=1.5, rings=(5,), shine=STEEL_LIT, term=0.25)
    band(d, mass, (-0.7, -0.7), 1.8, HOLO_DEEP + (220,))
    tx, ty = cx, cy - DAIS_H
    Ell(tx, ty, 30, 15).draw(d, fill=GLASS_DARK, outline=STEEL_DEEP, width=1.4)
    Ell(tx, ty, 20, 10).draw(d, fill=(30, 60, 96), outline=HOLO_DEEP, width=1.2)
    Ell(tx - 5, ty - 3, 7, 3).draw(d, fill=(70, 110, 150))
    # the emitters round its rim
    for k in range(10):
        a = math.radians(k * 36 + 18)
        ex, ey = tx + 34 * math.cos(a), ty + 17 * math.sin(a)
        Ell(ex, ey, 2.8, 1.8).draw(d, fill=HOLO_DEEP, outline=STEEL_DEEP, width=0.6)
    # the fans' offerings at its foot, on the front of its lower step
    bx, by = m.at(IDOL_C[0] + 0.95, IDOL_C[1] + 0.95, 0)
    _bear(d, bx - 22, by - 8)
    _bouquet(d, bx + 4, by - 5)
    for (u, a, col) in ((20, -30, HOLO), (24, 20, HOLO_PINK)):
        r = math.radians(a)
        p0, p1 = (bx + u - 7 * math.cos(r), by - 3 - 7 * math.sin(r)), (bx + u + 7 * math.cos(r), by - 3 + 7 * math.sin(r))
        stroke(d, [p0, p1], 3.4, STEEL_DEEP)
        stroke(d, [p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)], 2.0, col)
        stroke(d, [((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), p1], 2.0, (60, 60, 70))
        if g is not None:
            g.line([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)], fill=col + (230,), width=2.4)
            glow_dot(g, (p0[0] * 3 + p1[0]) / 4, (p0[1] * 3 + p1[1]) / 4, 6, col)
    if g is not None:
        # the light strips round its steps, the lens, the ring of emitters
        for (z, r) in ((10, 60.0), (DAIS_H - 4, 46.0)):
            over(g, Poly(arc_pts(cx, cy - z, r, r * 0.5, 0, 180, 24) + arc_pts(cx, cy - z - 2.4, r, r * 0.5, 180, 0, 24)), HOLO + (230,))
        glow_dot(g, tx, ty, 26, HOLO, HOLO_PALE)
        for k in range(10):
            a = math.radians(k * 36 + 18)
            glow_dot(g, tx + 34 * math.cos(a), ty + 17 * math.sin(a), 4.5, HOLO)


BEAR = (196, 140, 96)


def _bear(d, x, y):
    """A plush bear sitting at (x, y) (its seat), a pink bow at its neck."""
    def lay(L):
        for (u, v) in ((-6, -1), (6, -1)):
            cel(L, Ell(x + u, y + v, 4.2, 3.4), BEAR, sh=(1.2, 1.0), line=False)
            Ell(x + u, y + v + 0.4, 2.2, 1.8).draw(L, fill=(240, 210, 176))
        cel(L, Ell(x, y - 7, 7.0, 7.6), BEAR, sh=(2.6, 1.6), tone=shade(BEAR, 0.6), line=False)
        for u in (-8, 8):
            cel(L, Ell(x + u, y - 9, 2.6, 4.0), BEAR, sh=(1.0, 0.8), line=False)
        cel(L, Ell(x, y - 19, 7.4, 6.6), BEAR, sh=(2.4, 1.6), tone=shade(BEAR, 0.6), line=False, hi=(1.0, 1.0), hi_tone=lit(BEAR, 0.5))
        for u in (-6, 6):
            Ell(x + u, y - 25, 3.0, 3.0).draw(L, fill=BEAR)
            Ell(x + u, y - 25, 1.6, 1.6).draw(L, fill=(240, 186, 170))
        Ell(x, y - 17, 3.4, 2.6).draw(L, fill=(240, 214, 180))
        Ell(x, y - 18, 1.2, 0.9).draw(L, fill=(50, 30, 30))
        for u in (-3, 3):
            Ell(x + u, y - 21, 1.0, 1.2).draw(L, fill=(30, 20, 30))
        for sd in (-1, 1):
            Poly([(x, y - 13), (x + sd * 5, y - 16), (x + sd * 5, y - 10)]).draw(L, fill=HOLO_PINK)
        Ell(x, y - 13, 1.4, 1.4).draw(L, fill=HOLO_PINK_PALE)
    done(d, lay, rim=0, deep=0, lw=1.1, line=ink(BEAR))


def _bouquet(d, x, y):
    """A bouquet of flowers in pink paper lying at (x, y), its heads to the left."""
    paper = Poly([(x - 4, y - 3), (x + 14, y - 6), (x + 15, y + 1), (x - 3, y + 4)])
    cel(d, paper, (255, 150, 206), sh=(0.0, 2.0), tone=(214, 96, 168), lw=1.0, line_color=(120, 40, 100))
    for (u, v, col) in ((-6, -4, (255, 90, 120)), (-8, 1, (255, 236, 120)), (-3, -1, (255, 255, 250)), (-5, 3, (255, 140, 190)),
                        (-1, -5, (255, 236, 120))):
        cel(d, Ell(x + u, y + v, 3.0, 2.6), col, sh=(0.8, 0.8), lw=0.8, line_color=ink(col))
        Ell(x + u, y + v, 0.9, 0.9).draw(d, fill=shade(col, 0.6))
    for k in range(3):
        d.line([(x + 15, y - 2 + k), (x + 18, y - 3 + 2 * k)], fill=(90, 150, 80), width=0.9)


def _beam(g, tx, ty, top, w0, w1):
    """The beam she stands on: a cone of light up from the dais's lens, scan rings round it."""
    over(g, Poly([(tx - w0, ty), (tx + w0, ty), (tx + w1, ty - top), (tx - w1, ty - top)]), HOLO + (70,))
    over(g, Poly([(tx - w0 * 0.5, ty), (tx + w0 * 0.5, ty), (tx + w1 * 0.4, ty - top), (tx - w1 * 0.4, ty - top)]), HOLO_PALE + (60,))


@landmark("idol", size=(240, 300), anchor=(120, 280), cells=rect(3, 3),
          glow=dict(period=2400, lo=0.72, hi=1.0),
          lights=[dict(x=0, y=-14, w=250, rgb=(0.35, 0.88, 1.0), a=0.42, mode="pulse"),
                  dict(x=0, y=-10, w=170, rgb=(1.0, 0.35, 0.8), a=0.28, mode="pulse")],
          emit=[dict(x=0, y=-120, sx=60, sy=90, kind="motes", rate=5, rgb=(0.5, 0.95, 1.0)),
                dict(x=0, y=-40, sx=26, sy=8, kind="sparks", rate=2, rgb=(0.7, 0.95, 1.0))])
def idol(d, g, m):
    """The Idol: on a round dais of dark steel, its emitters lit, a singer made of light standing on its beam half as
    tall again as a house, one arm flung up, the microphone at her lips, her twin tails streaming; scan rings round her
    and notes floating off her. All of her is light (the glow), so she hides nobody."""
    _dais(d, g, m)
    if g is None:
        return
    cx, cy = m.at(*IDOL_C)
    tx, ty = cx, cy - DAIS_H
    fy = ty - FLOAT
    _beam(g, tx, ty, FLOAT + 30, 22, 42)
    # the scan rings round her, the low one behind her feet first
    rings = [(v * SING, rx * SING) for (v, rx) in ((14, 46), (96, 54))]
    for (v, rx) in rings:
        over(g, Poly(arc_pts(tx, fy - v, rx, rx * 0.28, 180, 360, 20) + arc_pts(tx, fy - v - 1.6, rx, rx * 0.28, 360, 180, 20)), HOLO + (150,))
    _singer(g, tx, fy)
    for (v, rx) in rings:
        over(g, Poly(arc_pts(tx, fy - v, rx, rx * 0.28, 0, 180, 20) + arc_pts(tx, fy - v - 1.6, rx, rx * 0.28, 180, 0, 20)), HOLO + (190,))
    # notes floating off her song, sparkles
    for (u, v, k, col) in ((30, 188, 1.2, HOLO_PINK_PALE), (52, 208, 1.0, HOLO_PALE), (66, 228, 0.9, HOLO_PINK_PALE), (70, 176, 0.8, HOLO_PALE)):
        _note(g, tx + u * SING, fy - v * SING, k, col)
    for (u, v, r) in ((-62, 210, 6), (-50, 120, 4), (58, 130, 5), (-74, 160, 3.5), (82, 150, 4)):
        _sparkle(g, tx + u * SING, fy - v * SING, r, HOLO_PALE)


def _projector(d, g, m, side):
    """A projector that throws her: a mast of steel on a footing of plate, a gimbal at its top and on it the projector's
    housing, its great lens turned toward her and lit, a cone of light thrown from it at her; a fan's pink pennant tied
    to its mast. `side` -1 stands on her left (its beam thrown to the right), 1 on her right. Finished in the sprite
    quality pass (2026-12-11): the steel a third in shade with the city's cold light at its edge, her cyan on its rims."""
    x, y = m.at(0, 0)
    s = -side                                       # the way it throws
    pool(d, x + 3, y + 2, 20, 8, 70)

    def plate(L):
        tp, lf, rf = box(L, m, -0.45, -0.45, 0.45, 0.45, 0, 7, GUNMETAL, top=STEEL, right=STEEL_DEEP, line=False)
        L.line([m.at(-0.45, 0.45, 7), m.at(0.45, 0.45, 7), m.at(0.45, -0.45, 7)], fill=HOLO_DEEP, width=1.3)
        for (u, v) in ((-0.3, 0.45), (0.3, 0.45)):
            Ell(*m.at(u, v, 3.5), 1.0, 1.0).draw(L, fill=STEEL_LIT)
    done(d, plate, rim=0, deep=0, lw=1.2, line=STEEL_DEEP)
    top = 118.0
    mast = Poly([(x - 4.5, y - 7), (x + 4.5, y - 7), (x + 3.0, y - top), (x - 3.0, y - top)])

    def steel(L):
        mast.draw(L, fill=STEEL)
        for z in (36, 70, 100):
            L.line([(x - 3.8, y - z), (x + 3.8, y - z)], fill=STEEL_DEEP, width=1.2)
            L.line([(x - 3.8, y - z - 1.2), (x, y - z - 1.2)], fill=STEEL_LIT, width=0.8)
        M = L.sub()
        mast.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (5.4, 0.0), (1.6, 0.0), shade_rgb=(170, 170, 200), core_rgb=(176, 176, 210), reflect_rgb=(30, 70, 110),
                   lit_rgb=(60, 70, 90))
    done(d, steel, rim=0, deep=0, lw=1.3, line=STEEL_DEEP)
    # a fan's pink pennant tied to the mast, a heart on it
    py0 = y - 64
    pen = Poly([(x + 2.5 * s, py0 - 7), (x + 16 * s, py0 - 3), (x + 13 * s, py0 + 1), (x + 16 * s, py0 + 5), (x + 2.5 * s, py0 + 7)])
    cel(d, pen, HOLO_PINK, sh=(0.0, 3.0), tone=(186, 40, 150), lw=1.0, line_color=(110, 20, 90), hi=(0.0, 1.0), hi_tone=HOLO_PINK_PALE)
    hx_, hy_ = x + 8 * s, py0
    Poly([(hx_, hy_ + 3.2), (hx_ - 3.4, hy_ - 0.4), (hx_ - 2.2, hy_ - 2.6), (hx_, hy_ - 1.2), (hx_ + 2.2, hy_ - 2.6), (hx_ + 3.4, hy_ - 0.4)]).draw(
        d, fill=(255, 250, 252))
    for k in (-6, 6):
        d.line([(x - 3.6, py0 + k), (x + 3.6, py0 + k)], fill=(60, 50, 60), width=1.0)
    # the gimbal's fork, and the housing tipped toward her
    fork = [(x - 9, y - top - 2), (x - 9, y - top - 14), (x + 9, y - top - 14), (x + 9, y - top - 2)]
    d.line(fork, fill=STEEL_DEEP, width=3.4)
    d.line([(px_ - 0.6, py_) for (px_, py_) in fork], fill=STEEL, width=1.4)
    hx, hy = x, y - top - 14
    housing = Poly([(hx - 14 * s, hy - 9), (hx + 6 * s, hy - 13), (hx + 13 * s, hy - 4), (hx + 13 * s, hy + 6), (hx + 6 * s, hy + 9),
                    (hx - 14 * s, hy + 7)])

    def case(L):
        housing.draw(L, fill=GUNMETAL)
        for k in range(3):
            xx = hx - (9 - k * 4) * s
            L.line([(xx, hy - 7), (xx, hy + 5)], fill=STEEL_DEEP, width=1.2)
            L.line([(xx - 1.0, hy - 7), (xx - 1.0, hy + 5)], fill=STEEL_LIT, width=0.7)
        M = L.sub()
        housing.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (0.0, 7.0), (0.0, 2.4), shade_rgb=(170, 170, 200), core_rgb=(180, 180, 214), reflect_rgb=(30, 80, 120),
                   lit_rgb=(70, 80, 100))
        band(L, M, (0.0, -1.0), 1.4, HOLO + (220,))
    done(d, case, rim=0, deep=0, lw=1.3, line=STEEL_DEEP)
    lx, ly = hx + 13 * s, hy + 1
    Ell(lx, ly, 3.6, 9.0).draw(d, fill=(30, 60, 96), outline=STEEL_DEEP, width=1.4)
    Ell(lx, ly, 2.2, 6.4).draw(d, fill=(70, 170, 220))
    Ell(lx - 0.6, ly - 2.6, 0.9, 2.0).draw(d, fill=(220, 250, 255))
    if g is not None:
        # the lens lit, and the cone thrown from it toward her, fading
        over(g, Ell(lx, ly, 3.0, 8.0), HOLO_PALE + (255,))
        for (k, a) in ((1.0, 50), (0.6, 70), (0.3, 90)):
            over(g, Poly([(lx, ly - 8 * k), (lx + 150 * s, ly - 34 - 26 * k), (lx + 150 * s, ly - 34 + 26 * k), (lx, ly + 8 * k)]), HOLO + (a,))
        glow_dot(g, lx, ly, 12, HOLO, HOLO_PALE)
        # its lamp at the mast's foot
        glow_dot(g, x, y - 9, 6, HOLO_PINK)


@landmark("idol_projector", size=(196, 168), anchor=(26, 154), cells=rect(1, 1),
          glow=dict(period=2400, lo=0.6, hi=1.0),
          lights=[dict(x=0, y=-8, w=110, rgb=(0.35, 0.88, 1.0), a=0.25, mode="pulse")])
def idol_projector(d, g, m):
    """A projector on the plaza's left, its beam thrown to the right at the Idol."""
    _projector(d, g, m, -1)


@landmark("idol_projector_r", size=(196, 168), anchor=(170, 154), cells=rect(1, 1),
          glow=dict(period=2400, lo=0.6, hi=1.0),
          lights=[dict(x=0, y=-8, w=110, rgb=(0.35, 0.88, 1.0), a=0.25, mode="pulse")])
def idol_projector_r(d, g, m):
    """...and one on its right, its beam thrown to the left."""
    _projector(d, g, m, 1)


# -- The Sun Engine ------------------------------------------------------------------------------------------
#
# A torus of steel lying on four pylons, and in its hole, held in a cage of four ribs that rise from the torus and
# meet over it, a sun burning. The torus is drawn in two halves (the far half before what is inside it, the near half
# after), the sun on the glow, and the glow cut away where the near rib and the near half pass in front of it.

ENGINE_R = 4.0          # the torus's ring, cells from its middle (the anchor's cell)
ENGINE_TUBE = 0.62      # ...and its tube's radius, in cells
ENGINE_Z = 64.0         # the tube's middle over the ground
CROWN_Z = 206.0         # where the cage's ribs meet
SUN_Z = 124.0
SUN_R = 46.0
ENGINE_FOOT = [(4, 0), (0, 4), (-4, 0), (0, -4)]
ENGINE_UNDER = [(x, y) for y in range(-5, 6) for x in range(-5, 6)
                if abs(math.hypot(x, y) - ENGINE_R) <= 0.8 and (x, y) not in ENGINE_FOOT]


def _rp(m, r, t, z):
    """A point of the ring `r` cells round, at grid angle `t` (radians: 0 along +x, turning toward +y), `z` up."""
    return m.at(r * math.cos(t), r * math.sin(t), z)


def _ring_band(d, m, r0, r1, z0, z1, t0, t1, col, n=28):
    """The band between ring r0 at height z0 and ring r1 at z1, from grid angle t0 to t1 (degrees)."""
    a = [_rp(m, r0, math.radians(t0 + (t1 - t0) * i / n), z0) for i in range(n + 1)]
    b = [_rp(m, r1, math.radians(t1 - (t1 - t0) * i / n), z1) for i in range(n + 1)]
    Poly(a + b).draw(d, fill=col)
    return a, b


SUNLIT = (255, 170, 80)          # the caged sun's light on the steel turned to it
SUNLIT_HOT = (255, 224, 150)
CITY = (120, 150, 210)           # the night city's cold light on the steel turned from it
LADDER = (196, 204, 220)


def _torus_half(d, m, near):
    """One half of the torus: the near half (grid angles -45 to 135, through the point nearest us) shows its top and its
    outer wall; the far half its top and its inner wall, seen through the hole, lit by the sun in it. Finished in the
    sprite quality pass (2026-12-11): the outer wall deep at its foot with the city's cold light along its lip, the inner
    wall and the top's inner edge warm with the sun."""
    R, r, z = ENGINE_R, ENGINE_TUBE, ENGINE_Z
    h = r * CELL_UNITS
    t0, t1 = (-45, 135) if near else (135, 315)
    if near:
        _ring_band(d, m, R + r, R + r, z - h * 0.8, z + h * 0.35, t0, t1, STEEL_SHADE)       # its outer wall
        _ring_band(d, m, R + r, R + r, z - h * 0.8, z - h * 0.25, t0, t1, STEEL_DEEP)
        _ring_band(d, m, R + r, R + r, z - h * 0.8, z - h * 0.62, t0, t1, mix(STEEL_DEEP, CITY, 0.35))
        _ring_band(d, m, R + r * 0.55, R + r, z + h * 0.85, z + h * 0.35, t0, t1, STEEL)     # its shoulder
    else:
        _ring_band(d, m, R - r, R - r, z - h * 0.8, z + h * 0.35, t0, t1, mix(STEEL_SHADE, SUNLIT, 0.45))       # its inner wall
        _ring_band(d, m, R - r, R - r, z - h * 0.1, z + h * 0.35, t0, t1, mix(STEEL, SUNLIT, 0.6))
        _ring_band(d, m, R - r, R - r * 0.55, z + h * 0.35, z + h * 0.85, t0, t1, mix(STEEL, SUNLIT, 0.4))
    _ring_band(d, m, R - r * 0.55, R + r * 0.55, z + h * 0.85, z + h * 0.85, t0, t1, STEEL_LIT)   # its top
    _ring_band(d, m, R - r * 0.55, R - r * 0.15, z + h * 0.85, z + h * 0.85, t0, t1, mix(STEEL_LIT, SUNLIT_HOT, 0.55))
    # the field coils round its tube, every thirty degrees: dark bands across it, a lit edge each
    for k in range(12):
        t = 15 + k * 30
        if not (t0 < t < t1 or t0 < t - 360 < t1 or t0 < t + 360 < t1):
            continue
        tt = math.radians(t)
        dt = math.radians(4.5)
        if near:
            pts = [_rp(m, R + r * 1.08, tt - dt, z - h * 0.85), _rp(m, R + r * 1.08, tt - dt, z + h * 0.4),
                   _rp(m, R + r * 0.6, tt - dt, z + h * 0.95), _rp(m, R - r * 0.6, tt - dt, z + h * 0.95),
                   _rp(m, R - r * 0.6, tt + dt, z + h * 0.95), _rp(m, R + r * 0.6, tt + dt, z + h * 0.95),
                   _rp(m, R + r * 1.08, tt + dt, z + h * 0.4), _rp(m, R + r * 1.08, tt + dt, z - h * 0.85)]
        else:
            pts = [_rp(m, R - r * 1.08, tt - dt, z - h * 0.85), _rp(m, R - r * 1.08, tt - dt, z + h * 0.4),
                   _rp(m, R - r * 0.6, tt - dt, z + h * 0.95), _rp(m, R + r * 0.6, tt - dt, z + h * 0.95),
                   _rp(m, R + r * 0.6, tt + dt, z + h * 0.95), _rp(m, R - r * 0.6, tt + dt, z + h * 0.95),
                   _rp(m, R - r * 1.08, tt + dt, z + h * 0.4), _rp(m, R - r * 1.08, tt + dt, z - h * 0.85)]
        Poly(pts).draw(d, fill=GUNMETAL, outline=STEEL_DEEP, width=1.1)
        d.line(pts[1:4], fill=STEEL_LIT if near else mix(STEEL_LIT, SUNLIT, 0.5), width=0.9)
    # its outline, and a lit lip along the top's outer edge
    if near:
        out = [_rp(m, R + r, math.radians(t0 + (t1 - t0) * i / 28), z - h * 0.8) for i in range(29)]
        top = [_rp(m, R - r * 0.55, math.radians(t1 - (t1 - t0) * i / 28), z + h * 0.85) for i in range(29)]
        lip = [_rp(m, R + r * 0.98, math.radians(t0 + (t1 - t0) * i / 28), z + h * 0.32) for i in range(29)]
        d.line(lip, fill=(196, 206, 232), width=1.2)
        d.line(out, fill=STEEL_DEEP, width=1.6)
        d.line(top, fill=STEEL_DEEP, width=1.2)
    else:
        top = [_rp(m, R + r * 0.55, math.radians(t0 + (t1 - t0) * i / 28), z + h * 0.85) for i in range(29)]
        d.line(top, fill=STEEL_DEEP, width=1.5)


def _rib_pts(m, t, n=16):
    """A rib of the cage in the upright plane at grid angle `t` (degrees): from the torus's top up and over to the
    crown, bowed outward as a dome's rib is."""
    tt = math.radians(t)
    z0 = ENGINE_Z + ENGINE_TUBE * CELL_UNITS * 0.85
    pts = []
    for i in range(n + 1):
        ph = math.radians(90.0 * i / n)
        rr = ENGINE_R * 0.92 * math.cos(ph) ** 0.85
        pts.append(m.at(rr * math.cos(tt), rr * math.sin(tt), z0 + (CROWN_Z - z0) * math.sin(ph)))
    return pts


def _rib(d, m, t, col=STEEL, w=4.2, toward=None):
    """A rib of the cage: steel, inked, its side turned to the sun (`toward`, a picture point) warm with its light and its
    other side in the city's cold light; rivets along it."""
    pts = _rib_pts(m, t)
    stroke(d, pts, w + 2.6, STEEL_DEEP)
    stroke(d, pts, w, col)
    if toward is not None:
        def off(k):
            out = []
            for (x, y) in pts:
                dx, dy = toward[0] - x, toward[1] - y
                n = math.hypot(dx, dy) or 1.0
                out.append((x + dx / n * k, y + dy / n * k))
            return out
        d.line(off(w * 0.3), fill=SUNLIT, width=max(1.0, w * 0.34))
        d.line(off(-w * 0.32), fill=mix(STEEL_SHADE, CITY, 0.4), width=max(0.8, w * 0.26))
    # rivets of its bands
    for (x, y) in pts[2:-2:3]:
        Ell(x, y, 1.4, 1.4).draw(d, fill=STEEL_DEEP)
        Ell(x - 0.3, y - 0.3, 0.8, 0.8).draw(d, fill=STEEL_LIT)


def _pylon(d, g, m, x, y, ladder=False):
    """A pylon the torus stands on: a tapered trestle of steel, a third of it in shade with the city's cold light at its
    edge, warm at its top under the sun, hazard bands at its foot, a warning lamp; `ladder`, a technician's ladder up its
    face with their hard hat hung on it."""
    fx, fy = m.at(x, y)
    pool(d, fx + 5, fy + 3, 26, 10, 70)
    top = ENGINE_Z - ENGINE_TUBE * CELL_UNITS * 0.6
    body = Poly([(fx - 15, fy - 2), (fx + 15, fy - 2), (fx + 8, fy - top), (fx - 8, fy - top)])

    def steel(L):
        body.draw(L, fill=STEEL)
        for z in (26, 42):
            w = 15 - 7 * z / top
            L.line([(fx - w, fy - z), (fx + w, fy - z)], fill=STEEL_DEEP, width=1.2)
            L.line([(fx - w, fy - z - 1.2), (fx + w * 0.2, fy - z - 1.2)], fill=STEEL_LIT, width=0.8)
        M = L.sub()
        body.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (13.0, 0.0), (4.0, 0.0), shade_rgb=(170, 170, 200), core_rgb=(170, 170, 204), reflect_rgb=(40, 60, 110),
                   lit_rgb=(60, 60, 70))
        band(L, M, (0.0, -1.0), 7.0, SUNLIT + (120,))
        band(L, M, (0.0, -1.0), 2.4, SUNLIT_HOT + (200,))
    done(d, steel, rim=0, deep=0, lw=1.4, line=STEEL_DEEP)

    # hazard bands at its foot
    def bands(layer):
        for k in range(-4, 6):
            x0 = fx - 22 + k * 7
            Poly([(x0, fy + 2), (x0 + 3.5, fy + 2), (x0 + 10.5, fy - 12), (x0 + 7, fy - 12)]).draw(layer, fill=(30, 30, 36))
    foot = Poly([(fx - 15, fy - 2), (fx + 15, fy - 2), (fx + 13.6, fy - 13), (fx - 13.6, fy - 13)])
    foot.draw(d, fill=HAZARD)
    clipped(d, foot, bands)
    clipped(d, foot, lambda l: Poly([(fx + 4, fy + 2), (fx + 16, fy + 2), (fx + 15, fy - 14), (fx + 3, fy - 14)]).draw(l, fill=(0, 0, 0, 90)))
    d.line([(fx - 15, fy - 2), (fx + 15, fy - 2), (fx + 13.6, fy - 13), (fx - 13.6, fy - 13), (fx - 15, fy - 2)], fill=STEEL_DEEP, width=1.2)
    Ell(fx, fy - 34, 3.0, 3.0).draw(d, fill=(255, 90, 60), outline=STEEL_DEEP, width=0.8)
    if ladder:
        l0, l1 = fy - 6, fy - top + 2
        for u in (-5.0, 5.0):
            stroke(d, [(fx + u, l0), (fx + u * 0.7, l1)], 2.4, STEEL_DEEP)
            stroke(d, [(fx + u, l0), (fx + u * 0.7, l1)], 1.2, LADDER)
        for k in range(1, 8):
            yy = l0 + (l1 - l0) * k / 8.0
            w = 5.0 - 1.5 * k / 8.0
            d.line([(fx - w, yy), (fx + w, yy)], fill=LADDER, width=1.2)
        # the hard hat hung on its top rung
        hx, hy = fx + 3, l0 + (l1 - l0) * 0.32
        cel(d, Poly(arc_pts(hx, hy, 6.0, 5.4, 180, 360, 12) + [(hx + 8, hy + 0.5), (hx - 8, hy + 0.5)]), HAZARD, sh=(2.2, 0.0),
            tone=shade(HAZARD, 0.7), lw=1.0, line_color=(110, 80, 20), hi=(0.8, 0.8), hi_tone=(255, 240, 160))
        d.line([(hx - 0.5, hy - 5), (hx - 0.5, hy)], fill=shade(HAZARD, 0.6), width=1.0)
    if g is not None:
        glow_dot(g, fx, fy - 34, 9, (255, 90, 60), (255, 220, 200))


def _sun(g, sx, sy):
    """The caged sun: a ball of fire white at its heart, gold, orange at its rim, a corona round it, and arcs of plasma
    leaping off it to the cage."""
    glow_dot(g, sx, sy, SUN_R * 2.1, SUN_DEEP)
    glow_dot(g, sx, sy, SUN_R * 1.5, SUN_HOT)
    over(g, Ell(sx, sy, SUN_R, SUN_R), SUN_HOT + (255,))
    over(g, Ell(sx - 3, sy - 3, SUN_R * 0.82, SUN_R * 0.82), SUN + (255,))
    over(g, Ell(sx - 6, sy - 6, SUN_R * 0.5, SUN_R * 0.5), SUN_CORE + (255,))
    # its surface churning: a few darker loops of flame across it
    for (dx, dy, rx, ry, a0, a1) in ((10, 12, 20, 12, 200, 340), (-14, 4, 14, 18, 260, 400), (16, -14, 12, 8, 120, 280)):
        g.line(arc_pts(sx + dx, sy + dy, rx, ry, a0, a1, 12), fill=SUN_HOT + (255,), width=2.0)
    # prominences off its rim
    for (a, ln) in ((200, 16), (320, 12), (60, 14), (140, 10)):
        r = math.radians(a)
        bx, by = sx + SUN_R * math.cos(r), sy + SUN_R * math.sin(r)
        tx, ty = sx + (SUN_R + ln) * math.cos(r + 0.25), sy + (SUN_R + ln) * math.sin(r + 0.25)
        g.line(bez((bx, by), (tx, ty), (sx + SUN_R * math.cos(r + 0.5), sy + SUN_R * math.sin(r + 0.5)), 8), fill=SUN + (230,), width=3.0)


def _arcs(g, sx, sy, ends):
    """Plasma leaping from the sun to the cage: jagged arcs of cyan light, a white core in each."""
    for k, (ex, ey) in enumerate(ends):
        pts = []
        n = 7
        for i in range(n + 1):
            t = i / float(n)
            x = sx + (ex - sx) * t
            y = sy + (ey - sy) * t
            if 0 < i < n:
                j = (_h(k, i) - 0.5) * 16
                x += j * (ey - sy) / max(1.0, math.hypot(ex - sx, ey - sy))
                y -= j * (ex - sx) / max(1.0, math.hypot(ex - sx, ey - sy))
            pts.append((x, y))
        g.line(pts, fill=ARC + (200,), width=4.0)
        g.line(pts, fill=(240, 252, 255, 255), width=1.6)


@landmark("sun_engine", size=(300, 300), anchor=(150, 254), cells=ENGINE_FOOT, under=ENGINE_UNDER,
          glow=dict(period=1900, lo=0.6, hi=1.0),
          lights=[dict(x=0, y=-12, w=500, rgb=(1.0, 0.76, 0.42), a=0.5, mode="pulse"),
                  dict(x=0, y=-12, w=240, rgb=(0.55, 0.92, 1.0), a=0.28, mode="spark")],
          emit=[dict(x=0, y=-124, sx=34, sy=34, kind="sparks", rate=5, rgb=(1.0, 0.85, 0.5)),
                dict(x=0, y=-124, sx=40, sy=40, kind="embers", rate=3, rgb=(1.0, 0.7, 0.3))])
def sun_engine(d, g, m):
    """The Sun Engine: a torus of steel as wide as a house is long lying on four pylons, its field coils dark round its
    tube; a cage of four steel ribs rising from it over the pylons and meeting high over it in a crown; and in the cage,
    held in the torus's hole over the ground, a sun burning white at its heart, arcs of plasma leaping off it to the
    ribs. The sun is a disc of fire in the picture (it hides the far side of the torus) and its light on the glow. Finished
    in the sprite quality pass (2026-12-11): the steel lit from within, warm on every face turned to the sun and in the
    city's cold light on the rest, a third of each pylon in shade; a technician's ladder up the near pylon, their hard
    hat hung on it."""
    cx, cy = m.at(0, 0)
    pool(d, cx + 10, cy + 6, 150, 70, 50)
    # the back pylons, the far half of the torus, the back ribs (each rising over its pylon)
    sx, sy = m.at(0, 0, SUN_Z)
    for (x, y) in ((-4, 0), (0, -4)):
        _pylon(d, g, m, x, y)
    _torus_half(d, m, near=False)
    for t in (180, 270):
        _rib(d, m, t, col=STEEL_SHADE, w=3.6, toward=(sx, sy))
    # the sun's disc of fire, in front of all that
    Ell(sx, sy, SUN_R, SUN_R).draw(d, fill=SUN_HOT)
    Ell(sx - 3, sy - 3, SUN_R * 0.82, SUN_R * 0.82).draw(d, fill=SUN)
    Ell(sx - 6, sy - 6, SUN_R * 0.5, SUN_R * 0.5).draw(d, fill=SUN_CORE)
    # the near pylons, the near half of the torus, the near ribs crossing in front of the sun, the crown
    for (x, y) in ((4, 0), (0, 4)):
        _pylon(d, g, m, x, y, ladder=(x == 0))
    _torus_half(d, m, near=True)
    for t in (0, 90):
        _rib(d, m, t, w=4.4, toward=(sx, sy))
    kx, ky = m.at(0, 0, CROWN_Z)
    cel(d, Ell(kx, ky, 14, 7), GUNMETAL, sh=(7.0, 2.0), tone=STEEL_DEEP, lw=1.4, line_color=STEEL_DEEP, hi=(2.0, 1.4), hi_tone=STEEL_LIT)
    d.line(arc_pts(kx, ky + 1.2, 12.5, 5.8, 30, 150, 12), fill=SUNLIT, width=1.4)
    cel(d, Poly([(kx - 8, ky - 2), (kx + 8, ky - 2), (kx + 5, ky - 12), (kx - 5, ky - 12)]), STEEL, sh=(5.0, 0.0), tone=STEEL_SHADE,
        lw=1.3, line_color=STEEL_DEEP, hi=(1.6, 0.0), hi_tone=STEEL_LIT)
    stroke(d, [(kx, ky - 12), (kx, ky - 30)], 3.0, STEEL_DEEP)
    stroke(d, [(kx, ky - 12), (kx, ky - 30)], 1.6, STEEL_LIT)
    Ell(kx, ky - 32, 3.0, 3.0).draw(d, fill=(255, 90, 60), outline=STEEL_DEEP, width=0.8)
    if g is None:
        return
    # the sun's light, and the plasma leaping off it to the ribs and the torus
    _sun(g, sx, sy)
    ends = [_rib_pts(m, 180)[7], _rib_pts(m, 270)[6], _rib_pts(m, 0)[5], _rib_pts(m, 90)[8],
            _rp(m, ENGINE_R - ENGINE_TUBE, math.radians(225), ENGINE_Z + 12)]
    _arcs(g, sx, sy, ends)
    glow_dot(g, kx, ky - 32, 8, (255, 90, 60), (255, 220, 200))
    # the light strip round the torus's top, and the glow cut away where the near ribs pass in front of the sun
    for (t0, t1) in ((-45, 135), (135, 315)):
        pts = [_rp(m, ENGINE_R, math.radians(t0 + (t1 - t0) * i / 40), ENGINE_Z + ENGINE_TUBE * CELL_UNITS * 0.86) for i in range(41)]
        g.line(pts, fill=COOLANT + (200,), width=1.6)
    for t in (0, 90):
        g.line(_rib_pts(m, t), fill=CLEAR, width=6.6)
    # the sun's light on the steel turned to it, rising and falling with it: the ribs' inner edges, the torus's inner rim
    for t in (0, 90, 180, 270):
        pts = _rib_pts(m, t)
        warm = []
        for (x, y) in pts[1:-1]:
            dx, dy = sx - x, sy - y
            n = math.hypot(dx, dy) or 1.0
            warm.append((x + dx / n * 1.6, y + dy / n * 1.6))
        g.line(warm, fill=SUNLIT + (170,), width=1.8)
    for (t0, t1) in ((-45, 135), (135, 315)):
        pts = [_rp(m, ENGINE_R - ENGINE_TUBE * 0.4, math.radians(t0 + (t1 - t0) * i / 40), ENGINE_Z + ENGINE_TUBE * CELL_UNITS * 0.86)
               for i in range(41)]
        g.line(pts, fill=SUNLIT + (130,), width=3.0)


def _coil(d, g, m, seed):
    """A capacitor coil by the Sun Engine's yard: a steel plinth banded black and yellow, a column of white insulators,
    a toroid of steel crowning it, arcs crackling off the toroid."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 3, 24, 10, 70)
    box(d, m, -0.46, -0.46, 0.46, 0.46, 0, 16, GUNMETAL, top=STEEL, right=STEEL_DEEP, lw=1.2)
    fz = 16.0

    def stripes(layer):
        for k in range(-3, 4):
            x0 = x - 18 + k * 7
            Poly([(x0, y + 4), (x0 + 3.5, y + 4), (x0 + 13, y - 18), (x0 + 9.5, y - 18)]).draw(layer, fill=(30, 30, 36))
    face = Poly([m.at(-0.46, 0.46, 2), m.at(0.46, 0.46, 2), m.at(0.46, 0.46, 9), m.at(-0.46, 0.46, 9)])
    face.draw(d, fill=HAZARD)
    clipped(d, face, stripes)
    face2 = Poly([m.at(0.46, 0.46, 2), m.at(0.46, -0.46, 2), m.at(0.46, -0.46, 9), m.at(0.46, 0.46, 9)])
    face2.draw(d, fill=shade(HAZARD, 0.8))
    clipped(d, face2, stripes)
    # the insulators, stacked
    prof = [(fz, 7.0)]
    z = fz
    for k in range(7):
        prof += [(z + 2, 7.0), (z + 2, 11.0), (z + 5, 11.0), (z + 5, 7.0)]
        z += 9.0
    prof += [(z, 6.0), (z + 10, 5.0)]
    ins = lathe(d, m, 0, 0, prof, (226, 226, 220), dark=(150, 156, 180), top=(250, 250, 246), lw=1.3, term=0.2, shine=(255, 255, 255))
    band(d, ins, (-0.7, -0.7), 1.4, ARC + (200,))
    top = z + 10
    # a warning sign on the plinth's face: a yellow triangle, a bolt in it
    wx, wy = m.at(0.0, 0.46, 12.5)
    cel(d, Poly([(wx - 5.5, wy + 4.5), (wx + 5.5, wy + 4.5), (wx, wy - 5.5)]), HAZARD, sh=None, lw=1.0, line_color=(40, 34, 20))
    Poly([(wx + 0.6, wy - 3.2), (wx - 1.6, wy + 0.8), (wx + 0.2, wy + 0.6), (wx - 0.8, wy + 3.6), (wx + 1.8, wy - 0.4), (wx, wy - 0.2)]).draw(
        d, fill=(30, 30, 36))
    # the toroid crowning it
    tx, ty = x, y - top - 6
    tor = Ell(tx, ty, 22, 10)

    def steel(L):
        tor.draw(L, fill=STEEL)
        M = L.sub()
        tor.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (12.0, 4.0), (4.0, 2.4), shade_rgb=(170, 170, 200), core_rgb=(176, 176, 210), reflect_rgb=(60, 110, 150),
                   lit_rgb=(80, 90, 110), spec_rgb=(150, 160, 180))
        Ell(tx + 1, ty - 1, 9, 3.6).draw(L, fill=STEEL_DEEP)
        L.line(arc_pts(tx + 1, ty - 1, 9, 3.6, 20, 160, 10), fill=ARC, width=1.0)
    done(d, steel, rim=0, deep=0, lw=1.5, line=STEEL_DEEP)
    cel(d, Ell(tx, ty - 8, 5, 5), STEEL_LIT, sh=(2.6, 1.6), tone=STEEL_SHADE, lw=1.1, line_color=STEEL_DEEP, hi=(1.0, 1.0), hi_tone=(230, 240, 255))
    if g is not None:
        # arcs crackling off it, jagged, a white core in each
        for k in range(4):
            a = math.radians(-160 + k * 46 + (_h(seed, k) - 0.5) * 30)
            ln = 26 + 18 * _h(seed, k + 9)
            pts = [(tx + 20 * math.cos(a), ty + 9 * math.sin(a))]
            for i in range(1, 5):
                t = i / 4.0
                j = (_h(seed + k, i) - 0.5) * 12
                pts.append((tx + (20 + ln * t) * math.cos(a) + j * math.sin(a), ty + (9 + ln * t) * math.sin(a) - j * math.cos(a)))
            g.line(pts, fill=ARC + (200,), width=3.6)
            g.line(pts, fill=(240, 252, 255, 255), width=1.4)
        glow_dot(g, tx, ty, 30, ARC)
        glow_dot(g, tx, ty - 8, 10, ARC, (240, 252, 255))


@landmark("sun_coil", size=(110, 170), anchor=(55, 156), cells=rect(1, 1),
          glow=dict(period=700, lo=0.35, hi=1.0),
          lights=[dict(x=0, y=-10, w=150, rgb=(0.55, 0.92, 1.0), a=0.32, mode="spark")],
          emit=[dict(x=0, y=-128, sx=18, sy=8, kind="sparks", rate=4, rgb=(0.7, 0.95, 1.0))])
def sun_coil(d, g, m):
    """One of the two capacitor coils at the way into the Sun Engine's yard, three people high, crackling."""
    _coil(d, g, m, 3)
