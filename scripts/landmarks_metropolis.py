"""The Metropolis's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Idol, a hologram many storeys tall
over a plaza of the neon strip, a singer made of light standing on the beam of her dais, the projectors that throw her
round her; and the Sun Engine, a torus of steel on pylons in the reactor park with a caged sun burning in it, pulsing,
coolant round it. The Metropolis is a night city in the rain under the dark grade, where lights and glows are what is
seen: the Idol is all glow but her dais and her projectors (she hides nobody), and the Sun Engine's sun is light added
over its steel."""

import math

from PIL import Image

from generate_landmarks import (CELL_UNITS, Ell, Limb, Poly, RRect, arc_pts, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                glow_dot, glow_shape, hull, ink, landmark, lathe, lit, mask_of, mix, over, pool, rect,
                                shade, solid, stroke, tones, HW, HH)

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


def _singer(g, fx, fy):
    """The singer: a girl of light half as tall again as a house, her twin tails streaming, one arm flung up to the
    sky and the microphone at her lips in the other hand, a flared dress and boots; drawn in the hologram's cyan,
    her hair its magenta, inked in white light, broken by scanlines and one band of her slipped sideways."""
    L = g.sub()                                   # she is drawn on a layer of her own, then cut and slipped
    fill = HOLO + (135,)
    fill2 = HOLO_DEEP + (165,)
    skin = HOLO_PALE + (105,)
    hair = HOLO_PINK + (165,)
    line = HOLO_PALE + (255,)
    lw = 1.5

    def part(pts, col, outline=True, w=lw):
        p = Poly(_fig(fx, fy, pts))
        p.draw(L, fill=col)
        if outline:
            L.line(p.pts + p.pts[:1], fill=line, width=w)

    # her twin tails behind her, streaming out to either side and down in waves, tapering to their tips
    for sd in (-1, 1):
        spine = [(sd * 16, 190), (sd * 32, 194), (sd * 46, 180), (sd * 50, 156), (sd * 46, 130), (sd * 50, 104), (sd * 60, 82),
                 (sd * 72, 62)]
        widths = [4.0, 6.0, 7.6, 8.4, 8.0, 7.0, 5.0, 1.2]
        tail = Limb(_fig(fx, fy, spine), [w * SING for w in widths], cap=True, cap0=True)
        tail.draw(L, fill=hair)
        L.line(tail.pts + tail.pts[:1], fill=line, width=lw)
        L.line(_fig(fx, fy, [(sd * 34, 188), (sd * 44, 172), (sd * 46, 146), (sd * 44, 124), (sd * 50, 100), (sd * 62, 76)]),
               fill=HOLO_PINK_PALE + (220,), width=1.0)
        # the bobbles that tie them
        p = _fig(fx, fy, [(sd * 17, 190)])[0]
        Ell(p[0], p[1], 5.0, 5.0).draw(L, fill=HOLO_PINK_PALE + (240,))
    # her legs, one bearing her and one bent, boots to below the knee
    for (s, knee, foot) in ((-1, (-10, 44), (-8, 0)), (1, (13, 47), (12, 2))):
        hip = (s * 7, 90)
        thigh = Limb(_fig(fx, fy, [hip, knee]), [7.5, 6.0], cap=True, cap0=True)
        thigh.draw(L, fill=skin)
        L.line(thigh.pts + thigh.pts[:1], fill=line, width=lw)
        boot = Limb(_fig(fx, fy, [(knee[0], knee[1] + 4), ((knee[0] + foot[0]) / 2, (knee[1] + foot[1]) / 2), (foot[0], foot[1] + 4)]),
                    [6.6, 5.4, 5.2], cap=True, cap0=False)
        boot.draw(L, fill=fill2)
        L.line(boot.pts + boot.pts[:1], fill=line, width=lw)
        sole = _fig(fx, fy, [(foot[0] - 6, foot[1] - 1), (foot[0] + 9 * s if s > 0 else foot[0] + 7, foot[1] - 1),
                             (foot[0] + 8 * s if s > 0 else foot[0] + 6, foot[1] + 4), (foot[0] - 5, foot[1] + 4)])
        Poly(sole).draw(L, fill=line)
        cuff = _fig(fx, fy, [(knee[0] - 7, knee[1]), (knee[0] + 7, knee[1]), (knee[0] + 7, knee[1] + 4), (knee[0] - 7, knee[1] + 4)])
        Poly(cuff).draw(L, fill=HOLO_PINK + (220,))
    # the dress: a skirt flared like a bell over petticoats, a bodice, a bow at her waist
    part([(-38, 86), (-30, 92), (-20, 89), (-10, 93), (0, 89), (10, 93), (20, 89), (30, 92), (38, 86), (24, 110), (13, 116),
          (-13, 116), (-24, 110)], fill)
    part([(-40, 82), (-26, 86), (-14, 83), (0, 87), (14, 83), (26, 86), (40, 82), (36, 88), (0, 92), (-36, 88)], HOLO_PINK + (200,))
    for u in (-24, -12, 0, 12, 24):
        L.line(_fig(fx, fy, [(u * 0.42, 114), (u, 90)]), fill=HOLO_PALE + (170,), width=1.0)
    part([(-13, 116), (13, 116), (16, 136), (19, 150), (11, 156), (-11, 156), (-19, 150), (-16, 136)], fill)
    part([(-9, 116), (0, 121), (9, 116), (0, 111)], HOLO_PINK + (230,))
    L.line(_fig(fx, fy, [(-12, 150), (0, 140), (12, 150)]), fill=HOLO_PALE + (200,), width=1.0)
    # her arms: the right (on our left) flung up to the sky, the left (on our right) bringing the microphone to her lips
    for pts, ws in (([(-16, 148), (-30, 168), (-36, 200), (-34, 222)], [5.0, 4.4, 3.8, 3.4]),
                    ([(16, 148), (30, 132), (24, 150), (10, 164)], [5.0, 4.4, 3.8, 3.6])):
        arm = Limb(_fig(fx, fy, pts), ws, cap=True, cap0=True)
        arm.draw(L, fill=skin)
        L.line(arm.pts + arm.pts[:1], fill=line, width=lw)
    # the puffed sleeves
    for s in (-1, 1):
        c = _fig(fx, fy, [(s * 18, 150)])[0]
        p = Ell(c[0], c[1], 8.0, 6.5)
        p.draw(L, fill=fill)
        L.line(p.pts + p.pts[:1], fill=line, width=lw)
    # her raised hand, open, and the microphone
    hx, hy = _fig(fx, fy, [(-34, 226)])[0]
    for k, a in enumerate((-150, -120, -95, -70, -40)):
        r = math.radians(a)
        L.line([(hx, hy), (hx + 7.5 * math.cos(r), hy + 7.5 * math.sin(r))], fill=line, width=2.0 if k else 2.2)
    Ell(hx, hy, 4.2, 4.2).draw(L, fill=HOLO_PALE + (230,))
    mx, my = _fig(fx, fy, [(8, 168)])[0]
    L.line([(mx + 3, my + 9), (mx, my)], fill=line, width=2.6)
    Ell(mx - 1, my - 2, 3.6, 3.6).draw(L, fill=HOLO_PINK_PALE + (255,))
    # her head: a round face under her fringe, her eyes, a mouth open in song, her headset
    cx, cy = _fig(fx, fy, [(0, 174)])[0]
    face = Ell(cx, cy, 15.5, 17.0)
    face.draw(L, fill=fill)
    L.line(face.pts + face.pts[:1], fill=line, width=lw)
    bangs = Poly([(cx - 17, cy - 2), (cx - 16, cy - 12), (cx - 9, cy - 19), (cx, cy - 21), (cx + 9, cy - 19), (cx + 16, cy - 12),
                  (cx + 17, cy - 2), (cx + 12, cy - 9), (cx + 7, cy - 5), (cx + 3, cy - 10), (cx - 2, cy - 5), (cx - 7, cy - 10),
                  (cx - 12, cy - 4)])
    bangs.draw(L, fill=hair)
    L.line(bangs.pts + bangs.pts[:1], fill=line, width=lw)
    for s in (-1, 1):
        Ell(cx + s * 6.0, cy + 2.0, 2.6, 3.6).draw(L, fill=HOLO_PALE + (255,))
        Ell(cx + s * 6.0, cy + 2.8, 1.4, 2.2).draw(L, fill=HOLO_DEEP + (255,))
        L.line([(cx + s * 9.5, cy - 3.5), (cx + s * 3.5, cy - 3.0)], fill=line, width=1.0)
    Ell(cx, cy + 10.0, 2.6, 2.2).draw(L, fill=HOLO_PINK + (255,))
    L.line(arc_pts(cx, cy - 4, 18, 18, 200, 340, 10), fill=HOLO_PINK_PALE + (220,), width=1.6)
    # scanlines: thin gaps across her every few units
    W, H = L._img.size
    s = L._s
    y = 0.0
    while y * s < H:
        L._d.rectangle([0, int(y * s), W, int((y + 0.8) * s)], fill=CLEAR)
        y += 6.5
    # one band of her slipped sideways and tinted, as a hologram glitches
    by0, by1 = int((fy - 128 * SING) * s), int((fy - 118 * SING) * s)
    band = L._img.crop((0, by0, W, by1))
    r_, g_, b_, a_ = band.split()
    tint = Image.merge("RGBA", (r_.point(lambda v: min(255, v + 90)), g_.point(lambda v: v // 2), b_, a_))
    L._d.rectangle([0, by0, W, by1], fill=CLEAR)
    L._img.paste(tint, (int(7 * s), by0), tint)
    g.merge(L)


def _dais(d, g, m):
    """Her dais: a round plinth of dark steel in two steps, the emitter's ring and its lens on top, light strips round
    it."""
    cx, cy = m.at(*IDOL_C)
    pool(d, cx + 4, cy + 3, 64, 30, 70)
    lathe(d, m, IDOL_C[0], IDOL_C[1], [(0, 60.0), (10, 60.0), (10, 50.0), (DAIS_H - 4, 46.0), (DAIS_H - 4, 40.0), (DAIS_H, 38.0)],
          GUNMETAL, dark=STEEL_DEEP, top=STEEL, lw=1.4, rings=(5,))
    tx, ty = cx, cy - DAIS_H
    Ell(tx, ty, 30, 15).draw(d, fill=GLASS_DARK, outline=STEEL_DEEP, width=1.2)
    Ell(tx, ty, 20, 10).draw(d, fill=(30, 60, 96), outline=HOLO_DEEP, width=1.0)
    # the emitters round its rim
    for k in range(10):
        a = math.radians(k * 36 + 18)
        ex, ey = tx + 34 * math.cos(a), ty + 17 * math.sin(a)
        Ell(ex, ey, 2.6, 1.6).draw(d, fill=HOLO_DEEP)
    if g is not None:
        # the light strips round its steps, the lens, the ring of emitters
        for (z, r) in ((10, 60.0), (DAIS_H - 4, 46.0)):
            over(g, Poly(arc_pts(cx, cy - z, r, r * 0.5, 0, 180, 24) + arc_pts(cx, cy - z - 2.4, r, r * 0.5, 180, 0, 24)), HOLO + (230,))
        glow_dot(g, tx, ty, 26, HOLO, HOLO_PALE)
        for k in range(10):
            a = math.radians(k * 36 + 18)
            glow_dot(g, tx + 34 * math.cos(a), ty + 17 * math.sin(a), 4.5, HOLO)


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
    housing, its great lens turned toward her and lit, a cone of light thrown from it at her. `side` -1 stands on her
    left (its beam thrown to the right), 1 on her right."""
    x, y = m.at(0, 0)
    s = -side                                       # the way it throws
    pool(d, x + 3, y + 2, 20, 8, 70)
    box(d, m, -0.45, -0.45, 0.45, 0.45, 0, 7, GUNMETAL, top=STEEL, right=STEEL_DEEP, lw=1.1)
    top = 118.0
    cel(d, Poly([(x - 4.5, y - 7), (x + 4.5, y - 7), (x + 3.0, y - top), (x - 3.0, y - top)]), STEEL, sh=(2.0, 0.0), tone=STEEL_SHADE,
        lw=1.1, line_color=STEEL_DEEP)
    for z in (36, 70, 100):
        d.line([(x - 3.8, y - z), (x + 3.8, y - z)], fill=STEEL_DEEP, width=1.0)
    # the gimbal's fork, and the housing tipped toward her
    d.line([(x - 9, y - top - 2), (x - 9, y - top - 14), (x + 9, y - top - 14), (x + 9, y - top - 2)], fill=STEEL_DEEP, width=2.4)
    hx, hy = x, y - top - 14
    housing = Poly([(hx - 14 * s, hy - 9), (hx + 6 * s, hy - 13), (hx + 13 * s, hy - 4), (hx + 13 * s, hy + 6), (hx + 6 * s, hy + 9),
                    (hx - 14 * s, hy + 7)])
    cel(d, housing, GUNMETAL, sh=(0.0, 2.4), tone=STEEL_DEEP, lw=1.2, line_color=STEEL_DEEP, hi=(0.0, 1.2), hi_tone=STEEL_LIT)
    for k in range(3):
        xx = hx - (9 - k * 4) * s
        d.line([(xx, hy - 7), (xx, hy + 5)], fill=STEEL_DEEP, width=0.9)
    lx, ly = hx + 13 * s, hy + 1
    Ell(lx, ly, 3.6, 9.0).draw(d, fill=(30, 60, 96), outline=STEEL_DEEP, width=1.2)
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


def _torus_half(d, m, near):
    """One half of the torus: the near half (grid angles -45 to 135, through the point nearest us) shows its top and its
    outer wall; the far half its top and its inner wall, seen through the hole."""
    R, r, z = ENGINE_R, ENGINE_TUBE, ENGINE_Z
    h = r * CELL_UNITS
    t0, t1 = (-45, 135) if near else (135, 315)
    if near:
        _ring_band(d, m, R + r, R + r, z - h * 0.8, z + h * 0.35, t0, t1, STEEL_SHADE)       # its outer wall
        _ring_band(d, m, R + r * 0.55, R + r, z + h * 0.85, z + h * 0.35, t0, t1, STEEL)     # its shoulder
    else:
        _ring_band(d, m, R - r, R - r, z - h * 0.8, z + h * 0.35, t0, t1, STEEL_SHADE)       # its inner wall
        _ring_band(d, m, R - r, R - r * 0.55, z + h * 0.35, z + h * 0.85, t0, t1, STEEL)
    _ring_band(d, m, R - r * 0.55, R + r * 0.55, z + h * 0.85, z + h * 0.85, t0, t1, STEEL_LIT)   # its top
    # the field coils round its tube, every thirty degrees: dark bands across it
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
        Poly(pts).draw(d, fill=GUNMETAL, outline=STEEL_DEEP, width=0.9)
    # its outline
    if near:
        out = [_rp(m, R + r, math.radians(t0 + (t1 - t0) * i / 28), z - h * 0.8) for i in range(29)]
        top = [_rp(m, R - r * 0.55, math.radians(t1 - (t1 - t0) * i / 28), z + h * 0.85) for i in range(29)]
        d.line(out, fill=STEEL_DEEP, width=1.4)
        d.line(top, fill=STEEL_DEEP, width=1.1)
    else:
        top = [_rp(m, R + r * 0.55, math.radians(t0 + (t1 - t0) * i / 28), z + h * 0.85) for i in range(29)]
        d.line(top, fill=STEEL_DEEP, width=1.4)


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


def _rib(d, m, t, col=STEEL, w=4.2):
    pts = _rib_pts(m, t)
    stroke(d, pts, w + 2.4, STEEL_DEEP)
    stroke(d, pts, w, col)
    # rivets of its bands
    for (x, y) in pts[2:-2:3]:
        Ell(x, y, 1.3, 1.3).draw(d, fill=STEEL_LIT)


def _pylon(d, g, m, x, y):
    """A pylon the torus stands on: a tapered trestle of steel with hazard bands at its foot, a warning lamp."""
    fx, fy = m.at(x, y)
    pool(d, fx + 5, fy + 3, 26, 10, 70)
    top = ENGINE_Z - ENGINE_TUBE * CELL_UNITS * 0.6
    body = Poly([(fx - 15, fy - 2), (fx + 15, fy - 2), (fx + 8, fy - top), (fx - 8, fy - top)])
    cel(d, body, STEEL, sh=(6.0, 0.0), tone=STEEL_SHADE, lw=1.3, line_color=STEEL_DEEP, hi=(2.0, 0.0), hi_tone=STEEL_LIT)
    # hazard bands at its foot
    def band(layer):
        for k in range(-4, 6):
            x0 = fx - 22 + k * 7
            Poly([(x0, fy + 2), (x0 + 3.5, fy + 2), (x0 + 10.5, fy - 12), (x0 + 7, fy - 12)]).draw(layer, fill=(30, 30, 36))
    foot = Poly([(fx - 15, fy - 2), (fx + 15, fy - 2), (fx + 13.6, fy - 13), (fx - 13.6, fy - 13)])
    foot.draw(d, fill=HAZARD)
    clipped(d, foot, band)
    d.line([(fx - 15, fy - 2), (fx + 15, fy - 2), (fx + 13.6, fy - 13), (fx - 13.6, fy - 13), (fx - 15, fy - 2)], fill=STEEL_DEEP, width=1.0)
    # its cross-braces and a lamp
    for z in (26, 42):
        w = 15 - 7 * z / top
        d.line([(fx - w, fy - z), (fx + w, fy - z)], fill=STEEL_DEEP, width=1.0)
    Ell(fx, fy - 34, 3.0, 3.0).draw(d, fill=(255, 90, 60), outline=STEEL_DEEP, width=0.8)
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
    ribs. The sun is a disc of fire in the picture (it hides the far side of the torus) and its light on the glow."""
    cx, cy = m.at(0, 0)
    pool(d, cx + 10, cy + 6, 150, 70, 50)
    # the back pylons, the far half of the torus, the back ribs (each rising over its pylon)
    for (x, y) in ((-4, 0), (0, -4)):
        _pylon(d, g, m, x, y)
    _torus_half(d, m, near=False)
    for t in (180, 270):
        _rib(d, m, t, col=STEEL_SHADE, w=3.6)
    # the sun's disc of fire, in front of all that
    sx, sy = m.at(0, 0, SUN_Z)
    Ell(sx, sy, SUN_R, SUN_R).draw(d, fill=SUN_HOT)
    Ell(sx - 3, sy - 3, SUN_R * 0.82, SUN_R * 0.82).draw(d, fill=SUN)
    Ell(sx - 6, sy - 6, SUN_R * 0.5, SUN_R * 0.5).draw(d, fill=SUN_CORE)
    # the near pylons, the near half of the torus, the near ribs crossing in front of the sun, the crown
    for (x, y) in ((4, 0), (0, 4)):
        _pylon(d, g, m, x, y)
    _torus_half(d, m, near=True)
    for t in (0, 90):
        _rib(d, m, t, w=4.4)
    kx, ky = m.at(0, 0, CROWN_Z)
    cel(d, Ell(kx, ky, 14, 7), GUNMETAL, sh=(3.0, 0.0), tone=STEEL_DEEP, lw=1.3, line_color=STEEL_DEEP, hi=(1.4, 1.0), hi_tone=STEEL_LIT)
    cel(d, Poly([(kx - 8, ky - 2), (kx + 8, ky - 2), (kx + 5, ky - 12), (kx - 5, ky - 12)]), STEEL, sh=(2.4, 0.0), tone=STEEL_SHADE,
        lw=1.2, line_color=STEEL_DEEP)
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


def _coil(d, g, m, seed):
    """A capacitor coil by the Sun Engine's yard: a steel plinth banded black and yellow, a column of white insulators,
    a toroid of steel crowning it, arcs crackling off the toroid."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 3, 24, 10, 70)
    box(d, m, -0.46, -0.46, 0.46, 0.46, 0, 16, GUNMETAL, top=STEEL, right=STEEL_DEEP, lw=1.2)
    fz = 16.0

    def band(layer):
        for k in range(-3, 4):
            x0 = x - 18 + k * 7
            Poly([(x0, y + 4), (x0 + 3.5, y + 4), (x0 + 13, y - 18), (x0 + 9.5, y - 18)]).draw(layer, fill=(30, 30, 36))
    face = Poly([m.at(-0.46, 0.46, 2), m.at(0.46, 0.46, 2), m.at(0.46, 0.46, 9), m.at(-0.46, 0.46, 9)])
    face.draw(d, fill=HAZARD)
    clipped(d, face, band)
    face2 = Poly([m.at(0.46, 0.46, 2), m.at(0.46, -0.46, 2), m.at(0.46, -0.46, 9), m.at(0.46, 0.46, 9)])
    face2.draw(d, fill=shade(HAZARD, 0.8))
    clipped(d, face2, band)
    # the insulators, stacked
    prof = [(fz, 7.0)]
    z = fz
    for k in range(7):
        prof += [(z + 2, 7.0), (z + 2, 11.0), (z + 5, 11.0), (z + 5, 7.0)]
        z += 9.0
    prof += [(z, 6.0), (z + 10, 5.0)]
    lathe(d, m, 0, 0, prof, (226, 226, 220), dark=(170, 172, 182), top=(250, 250, 246), lw=1.1)
    top = z + 10
    # the toroid crowning it
    tx, ty = x, y - top - 6
    cel(d, Ell(tx, ty, 22, 10), STEEL, sh=(4.0, 0.0), tone=STEEL_SHADE, lw=1.4, line_color=STEEL_DEEP, hi=(2.0, 1.4), hi_tone=STEEL_LIT)
    Ell(tx + 1, ty - 1, 9, 3.6).draw(d, fill=STEEL_DEEP)
    cel(d, Ell(tx, ty - 8, 5, 5), STEEL_LIT, sh=(1.4, 0.8), tone=STEEL, lw=1.0, line_color=STEEL_DEEP)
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
