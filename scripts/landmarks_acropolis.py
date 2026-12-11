"""The Acropolis's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Colossus, Helios in bronze as a
hoplite, standing astride the way on the terraces by the sea, a foot on a plinth of marble either side of it, a round
shield on one arm, his cloak streaming out behind him and a torch flung up and burning in his other hand; and the Wooden Horse, a horse of planks on wheels as tall as a temple, a hatch open in its belly and a
rope ladder hanging from it, the timber crane it was raised with still standing by it. The Acropolis is bright and
green by the sea at noon, where lights show little: both are carried by size, silhouette and colour (warm bronze
with a green patina in its folds against white marble and green grass, honey-coloured timber), and what burns in them
is painted over (`blend="over"`). The giant is drawn as the characters are, flat cel fills inked in their own hue,
front on, each mass a smooth outline through a few points (`_cr`); the horse in profile, broadside across the screen, its planks drawn along it."""

import math

from generate_landmarks import (CELL_UNITS, Ell, Limb, Poly, arc_pts, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                glow_dot, glow_shape, hull, ink, landmark, lathe, lit, mask_of, mix, over, pool, rect,
                                shade, solid, stroke, tones, HW, HH)

BRONZE_LIT = (236, 178, 98)
BRONZE = (194, 128, 62)
BRONZE_SHADE = (134, 82, 48)
BRONZE_DEEP = (92, 54, 38)
PATINA = (94, 170, 146)         # verdigris, in its folds
PATINA_DARK = (58, 122, 110)
MARBLE_LIT = (252, 250, 244)
MARBLE = (230, 226, 218)
MARBLE_SHADE = (184, 182, 196)
FIRE_DEEP = (214, 66, 26)
FIRE = (248, 132, 34)
FIRE_GOLD = (255, 200, 70)
FIRE_CORE = (255, 246, 200)

MARBLE_TONES = tones(MARBLE_LIT, MARBLE, MARBLE_SHADE, hi=0.55, lo=-0.2)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _uv(u, v):
    """Cell (x, y) from (u, v): `u` = x - y across the screen (two to a cell's width), `v` = x + y down it."""
    return ((u + v) // 2, (v - u) // 2)


def _band_cells(u0, u1, v0, v1):
    return [_uv(u, v) for v in range(v0, v1 + 1) for u in range(u0, u1 + 1) if (u + v) % 2 == 0]


def _flame(g, x, y, w, h, sway=0.0, layers=((FIRE_DEEP, 230, 1.0), (FIRE, 240, 0.74), (FIRE_GOLD, 250, 0.5), (FIRE_CORE, 255, 0.24))):
    """A fire standing at (x, y), `w` wide and `h` tall, in layers from red without to white within, painted on a
    glow (it is noon: painted over)."""
    for (col, a, k) in layers:
        ww, hh = w * k, h * (0.55 + 0.45 * k)
        pts = []
        n = 14
        for i in range(n + 1):
            t = i / float(n)
            z = hh * t
            half = ww * (1 - t) ** 0.7 * (1.0 + 0.16 * math.sin(t * 8 + sway))
            off = math.sin(t * 4.6 + sway) * 4.0 * t
            pts.append((x + off - half, y - z))
        right = []
        for i in range(n + 1):
            t = i / float(n)
            z = hh * t
            half = ww * (1 - t) ** 0.7 * (1.0 + 0.16 * math.sin(t * 8 + sway + 1.3))
            off = math.sin(t * 4.6 + sway) * 4.0 * t
            right.append((x + off + half, y - z))
        over(g, Poly(pts + right[::-1]), col + (a,))


# -- The Colossus -----------------------------------------------------------------------------------------

COLOSSUS_FEET = _band_cells(-8, -6, -1, 1) + _band_cells(6, 8, -1, 1)     # a plinth two cells square under either foot
COLOSSUS_WAY = _band_cells(-5, 5, -1, 1)                                   # ...and the way five wide between them
PLINTH = 34.0          # how tall a plinth stands


GOLD = (250, 206, 96)            # gilt: his crown of rays, the sun on his shield, the brooches
GOLD_SHADE = (214, 150, 56)
GOLD_DEEP = (130, 78, 30)
CLOAK = (104, 176, 150)          # his cloak, gone green all over with the sea air
CLOAK_SHADE = (66, 132, 120)
CLOAK_LIT = (150, 208, 178)
CLOAK_DEEP = (38, 88, 84)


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


CORE = (100, 56, 40)             # bronze in its deepest shade, the core of a shadow
REFLECT = (176, 112, 70)         # ...and the light thrown back up into it at its very edge
SPEC = (255, 236, 176)           # where polished bronze catches the sun


def _metal(d, shape, sh, hi, lw=1.7, col=BRONZE, tone=BRONZE_SHADE, lit_=BRONZE_LIT, line=BRONZE_DEEP):
    """A mass of polished bronze (the sprite quality pass, 2026-12-11): flat in `col`, on its side from the light a band
    of shade (`sh`, as `cel` has it) with a deep core in it and a rim of reflected light at its very edge, on its side to
    the light a lit band (`hi`) with a hot streak of the sun in it, inked round in `line`. What makes it read as metal
    and not as clay from a screen away."""
    shape.draw(d, fill=col)
    sh, hi = (sh[0] * 1.9, sh[1] * 1.9), (hi[0] * 1.6, hi[1] * 1.6) if hi else None
    for (k, c_) in ((1.0, tone), (0.55, CORE), (0.16, REFLECT)):
        L = d.sub()
        shape.draw(L, fill=c_)
        shape.shift(-sh[0] * k, -sh[1] * k).draw(L, fill=(0, 0, 0, 0))
        d.merge(L)
    if hi:
        for (k, c_) in ((1.0, lit_), (0.5, SPEC)):
            L = d.sub()
            shape.draw(L, fill=c_)
            shape.shift(hi[0] * k, hi[1] * k).draw(L, fill=(0, 0, 0, 0))
            d.merge(L)
    shape.draw(d, fill=None, outline=line, width=lw)


@landmark("colossus", size=(440, 530), anchor=(220, 500), cells=COLOSSUS_FEET, under=COLOSSUS_WAY,
          glow=dict(period=1300, lo=0.7, hi=1.0, blend="over"),
          lights=[dict(x=135, y=-452, w=220, rgb=(1.0, 0.6, 0.25), a=0.5, mode="flicker")],
          emit=[dict(x=135, y=-466, sx=10, sy=8, kind="embers", rate=6, rgb=(1.0, 0.55, 0.2)),
                dict(x=135, y=-458, sx=6, sy=4, kind="sparks", rate=2, rgb=(1.0, 0.8, 0.4))])
def colossus(d, g, m):
    """The Colossus: Helios in bronze, nine people high, standing astride the way front on with a foot on a
    plinth of white marble either side of it, as a hoplite: a cuirass cast with a hero's chest, a skirt of
    straps under it, greaves on his shins, a round shield on his right arm (our left) with the sun on it in gilt, a
    crown of gilt rays on his curls, and in his left hand (our right), flung up and out, a torch burning (on its glow,
    painted over: it is noon); his cloak, gone green with the sea air, streaming out behind him on the shield's side.
    He is a mirror of the usual hoplite so that the trail, which comes to him from behind on our right, passes his
    raised arm and not his shield and cloak: the whole of him fades while anything solid of him is over whoever walks
    in (scripts/CLAUDE.md, *A spur decides where a wonder is first seen from*).
    Drawn in the plane of the screen: `Q(x, z)` is `x` units across from the way's middle and `z` up from it."""
    ox, oy = m.at(0, 0)
    LW = 1.7                               # his outline
    k_in = mix(BRONZE_DEEP, BRONZE, 0.3)   # the lines cast in him

    def Q(x, z):
        return (ox + x, oy - z)

    def path(pts, n=6, closed=False):
        return [Q(x, z) for (x, z) in _cr(pts, n, closed)]

    def shape(pts, n=6):
        return Poly(path(pts, n, closed=True))

    def line(pts, w=1.2, col=None, n=6):
        d.line(path(pts, n), fill=col or k_in, width=w)

    def drip(x, z, ln, w=2.2, col=PATINA):
        cel(d, Limb([Q(x, z), Q(x + ln * 0.04, z - ln * 0.6), Q(x, z - ln)], [w, w * 0.8, w * 0.35], cap=True, cap0=True),
            col, sh=None, line=False)

    bronze = dict(tone=BRONZE_SHADE, lw=LW, line_color=BRONZE_DEEP, hi_tone=BRONZE_LIT)

    # -- the ground: his shadow, the plinths ------------------------------------------------------------------
    for u in (-7, 7):
        x_, y_ = m.at(*_uv(u, 0))
        pool(d, x_ + 14, y_ + 8, 50, 18, 60)
    pool(d, ox + 26, oy + 10, 130, 24, 26)
    for side in (-1, 1):
        cx, cy = _uv(side * 7, 0)
        box(d, m, cx - 1.05, cy - 1.05, cx + 1.05, cy + 1.05, 0, 6, MARBLE, top=MARBLE_LIT, right=MARBLE_SHADE, lw=1.3)
        tp, lf, rf = box(d, m, cx - 0.9, cy - 0.9, cx + 0.9, cy + 0.9, 6, PLINTH - 6, MARBLE, top=MARBLE_LIT,
                         right=MARBLE_SHADE, lw=1.3)
        box(d, m, cx - 1.05, cy - 1.05, cx + 1.05, cy + 1.05, PLINTH - 6, PLINTH, MARBLE, top=MARBLE_LIT,
            right=MARBLE_SHADE, lw=1.3)
        # a sun carved on each face
        for (fx, fy) in ((cx, cy + 0.9), (cx + 0.9, cy)):
            sx_, sy_ = m.at(fx, fy, PLINTH * 0.5)
            k = mix(ink(MARBLE), MARBLE, 0.45)
            d.ellipse([sx_ - 4, sy_ - 4, sx_ + 4, sy_ + 4], outline=k, width=1.0)
            for i in range(8):
                a = math.radians(i * 45)
                d.line([(sx_ + 6 * math.cos(a), sy_ + 6 * math.sin(a)), (sx_ + 9 * math.cos(a), sy_ + 9 * math.sin(a))],
                       fill=k, width=0.9)

    # -- his cloak, streaming out behind him to his right (our left), and a fold of it behind his raised arm ----
    def mir(pts):
        return [(-x, z) for (x, z) in pts]
    cloak_r = [(30, 300), (70, 318), (118, 326), (162, 314), (196, 288), (212, 252), (210, 214), (204, 182),
               (186, 194), (178, 170), (160, 188), (148, 166), (128, 188), (104, 182), (76, 196), (52, 214), (34, 262)]
    cel(d, shape(mir(cloak_r)), CLOAK, sh=(8.0, 4.0), tone=CLOAK_SHADE, lw=LW, line_color=CLOAK_DEEP,
        hi=(3.0, 2.0), hi_tone=CLOAK_LIT,
        regions=[(Poly(path(mir([(118, 322), (150, 296), (176, 250), (186, 196), (178, 172), (170, 214), (150, 264), (112, 306)]),
                            closed=True)), CLOAK_SHADE),
                 (Poly(path(mir([(64, 314), (96, 282), (132, 236), (150, 170), (140, 172), (118, 236), (84, 284), (58, 308)]),
                            closed=True)), CLOAK_SHADE)])
    for pts in (((150, 300), (176, 262), (192, 214), (196, 186)), ((96, 312), (128, 270), (154, 214), (160, 184))):
        line(mir(pts), 1.1, CLOAK_DEEP)
    cloak_l = [(-34, 296), (-62, 300), (-84, 286), (-98, 250), (-100, 214), (-92, 190), (-82, 206), (-72, 192), (-62, 214), (-46, 262)]
    cel(d, shape(mir(cloak_l)), CLOAK, sh=(5.0, 3.0), tone=CLOAK_SHADE, lw=LW, line_color=CLOAK_DEEP,
        regions=[(Poly(path(mir([(-76, 290), (-88, 250), (-86, 206), (-78, 210), (-74, 252), (-66, 288)]), closed=True)),
                  CLOAK_SHADE)])

    # -- the crown's rays, standing out from behind his head ----------------------------------------------------
    hz = 340                                # the middle of his head
    for i in range(11):
        th = math.radians(14 + i * 15.2)
        r0, r1 = 23.0, (66.0 if i % 2 == 0 else 53.0)
        w = 7.2 if i % 2 == 0 else 5.6
        c, s = math.cos(th), math.sin(th)
        ray = Poly([Q(r0 * c - w * s, hz + 4 + r0 * s + w * c), Q(r1 * c, hz + 4 + r1 * s), Q(r0 * c + w * s, hz + 4 + r0 * s - w * c)])
        cel(d, ray, GOLD, sh=(2.0, 1.0), tone=GOLD_SHADE, lw=1.3, line_color=GOLD_DEEP)

    # -- his legs, from the plinths up into the skirt -------------------------------------------------------------
    def leg_outline(side):
        ankle, hip = (side * 136.0, 54.0), (side * 42.0, 200.0)
        dx, dz = hip[0] - ankle[0], hip[1] - ankle[1]
        L = math.hypot(dx, dz)
        ux, uz = dx / L, dz / L
        nx, nz = uz, -ux
        if nx * side < 0:
            nx, nz = -nx, -nz

        def at(t, w):
            return (ankle[0] + ux * L * t + nx * w, ankle[1] + uz * L * t + nz * w)
        # (t, outer, inner): the ankle, the calf's swell (high outside, low inside), the knee, the thigh to the hip
        prof = [(0.0, 11, 11), (0.1, 15, 15), (0.24, 22, 19), (0.36, 20, 17), (0.47, 17, 16), (0.55, 21, 18),
                (0.7, 27, 22), (0.86, 32, 25), (1.0, 36, 28)]
        outer = [at(t, wo) for (t, wo, _) in prof]
        inner = [at(t, -wi) for (t, _, wi) in prof]
        return at, outer, inner

    for side in (-1, 1):
        at, outer, inner = leg_outline(side)
        top_o, top_i = outer[-1], inner[-1]
        pts = _cr(outer) + [(top_o[0] - side * 8, top_o[1] + 4), (top_i[0], top_i[1] + 16)] + _cr(inner)[::-1] + \
            [(at(0.0, 0)[0] - side * 2, at(0.0, 0)[1] - 6)]
        leg = Poly([Q(x, z) for (x, z) in pts])
        _metal(d, leg, sh=(7.0, 2.0), hi=(3.0, 0.0))
        # the thigh's muscles: the outer sweep, the inner one, above the knee
        line([at(0.92, 14), at(0.76, 12), at(0.6, 6)], 1.1)
        line([at(0.8, -14), at(0.66, -12), at(0.56, -8)], 1.0)
        # a greave over the shin: a shell of bronze cast with the calf, its rim lit, its top the knee's shape
        g_out = [at(t, wo + 2.0) for (t, wo) in ((0.04, 12), (0.12, 16.5), (0.24, 23), (0.34, 21), (0.42, 18.5))]
        g_in = [at(t, -(wi + 2.0)) for (t, wi) in ((0.04, 12), (0.12, 16), (0.24, 20), (0.34, 18), (0.42, 17.5))]
        rim_pts = _cr([g_out[-1], at(0.47, 15), at(0.51, 5), at(0.51, -5), at(0.47, -14), g_in[-1]], 5)
        greave = Poly([Q(x, z) for (x, z) in _cr(g_out) + rim_pts[1:-1] + _cr(g_in)[::-1]])
        cel(d, greave, mix(BRONZE, BRONZE_LIT, 0.3), sh=(7.0, 2.0), tone=BRONZE_SHADE, lw=1.5, line_color=BRONZE_DEEP,
            hi=(3.0, 0.0), hi_tone=BRONZE_LIT)
        clipped(d, greave, lambda layer: layer.line([Q(x, z - 2.4) for (x, z) in rim_pts], fill=BRONZE_LIT, width=1.8))
        line([at(0.42, 10), at(0.26, 13), at(0.1, 7)], 1.1)
        # the sandal: his foot front on, toes forward, its sole on the plinth, straps up to the greave
        fx, fz = side * 140.0, 40.0
        foot = Poly(path([(fx - 22, fz + 2), (fx - 20, fz + 12), (fx - 10, fz + 18), (fx + 10, fz + 18), (fx + 20, fz + 12),
                          (fx + 22, fz + 2)], 5) + [Q(fx + 22, fz), Q(fx - 22, fz)])
        cel(d, Poly([Q(fx - 24, fz + 3), Q(fx + 24, fz + 3), Q(fx + 25, fz - 2), Q(fx - 25, fz - 2)]), BRONZE_DEEP, sh=None,
            lw=1.2, line_color=BRONZE_DEEP)
        cel(d, foot, BRONZE, sh=(4.0, 1.0), tone=BRONZE_SHADE, lw=1.4, line_color=BRONZE_DEEP)
        for t in (-14, -6, 2, 10, 17):
            d.line([Q(fx + t, fz + 2), Q(fx + t * 0.9, fz + 7)], fill=k_in, width=1.0)
        d.line(path([(fx - 18, fz + 10), (fx, fz + 15), (fx + 18, fz + 10)]), fill=BRONZE_DEEP, width=2.0)

    # -- the skirt of straps under his cuirass, over the tops of his thighs ------------------------------------------
    for row, (z0, z1, n, half) in enumerate(((214, 164, 9, 74.0), (220, 190, 8, 66.0))):
        wdt = 2 * half / n
        for i in range(n):
            x0 = -half + i * wdt
            xc = x0 + wdt / 2
            flare = xc * 0.08
            r_, l_ = x0 + wdt - 0.6 + flare + 1.4, x0 + 0.6 + flare - 1.4
            strap = Poly([Q(x0 + 0.6, z0), Q(x0 + wdt - 0.6, z0)] +
                         path([(r_, z1 + 6), (xc + flare + wdt * 0.32, z1 + 0.8), (xc + flare, z1 - 0.6),
                               (xc + flare - wdt * 0.32, z1 + 0.8), (l_, z1 + 6)], 3))
            col = BRONZE if (i + row) % 2 == 0 else mix(BRONZE, BRONZE_SHADE, 0.35)
            cel(d, strap, col, sh=(3.0, 0.0) if xc > 0 else (1.5, 0.0), tone=BRONZE_SHADE, lw=1.2, line_color=BRONZE_DEEP)
            # a rivet near its top
            rx_, rz_ = Q(xc + flare * 0.15, z0 - 6)
            d.ellipse([rx_ - 1.6, rz_ - 1.6, rx_ + 1.6, rz_ + 1.6], fill=BRONZE_LIT if xc < 0 else BRONZE_DEEP)

    # -- the cuirass: a hero's chest and belly cast in bronze ------------------------------------------------------
    half = [(0, 202), (26, 205), (50, 212), (60, 220), (56, 238), (55, 252), (62, 268), (66, 282), (58, 294), (40, 302),
            (18, 306)]
    outline = half[:-1] + [(18, 306), (0, 300), (-18, 306)] + [(-x, z) for (x, z) in half[::-1][1:-1]]
    torso = shape(outline, 5)
    _metal(d, torso, sh=(10.0, 3.0), hi=(4.0, 0.0))
    # the chest: each side's shadow under it, the line down the middle, the belly's three rows, the flanks
    for side in (-1, 1):
        under_pec = [(side * 3, 266), (side * 22, 260), (side * 44, 263), (side * 60, 274)]
        lower = [(side * 4, 262), (side * 22, 254), (side * 44, 258), (side * 58, 272)]
        reg = Poly(path(under_pec) + path(lower)[::-1])
        reg.draw(d, fill=BRONZE_SHADE if side > 0 else mix(BRONZE, BRONZE_SHADE, 0.6))
        line(under_pec, 1.3)
        # the flank: a curve from under the arm down to the hip's edge
        line([(side * 56, 262), (side * 48, 240), (side * 46, 222), (side * 40, 210)], 1.1)
        # the iliac line toward the middle
        line([(side * 48, 226), (side * 30, 216), (side * 12, 206)], 1.1)
    line([(0, 296), (0, 270), (0, 206)], 1.2)
    for (z, w) in ((246, 26), (232, 24), (218, 20)):
        line([(-w, z + 1), (-w * 0.5, z - 1), (0, z), (w * 0.5, z - 1), (w, z + 1)], 1.1)
        Poly(path([(2, z), (w * 0.5, z - 1), (w, z + 1), (w * 0.5, z - 3), (2, z - 2.5)], 4, closed=True)).draw(d, fill=BRONZE_SHADE)
    for side in (-1, 1):
        d.ellipse([ox + side * 30 - 2.4, oy - 272 - 2.4, ox + side * 30 + 2.4, oy - 272 + 2.4], fill=BRONZE_SHADE)
    d.ellipse([ox - 2.2, oy - 226 - 2.6, ox + 2.2, oy - 226 + 2.6], fill=BRONZE_SHADE)
    # the light on his chest's lit side
    Poly(path([(-50, 286), (-36, 296), (-18, 296), (-30, 282), (-46, 272)], 4, closed=True)).draw(d, fill=BRONZE_LIT)
    # the cuirass's rim round its foot and its neck
    d.line(path([(-60, 222), (-50, 214), (-26, 207), (0, 204), (26, 207), (50, 214), (60, 222)]), fill=BRONZE_LIT, width=2.2)
    d.line(path([(-60, 220), (-50, 211), (-26, 204), (0, 201), (26, 204), (50, 211), (60, 220)]), fill=BRONZE_DEEP, width=1.2)

    # -- his right arm (our left), down at his side, the shield on it ---------------------------------------------
    _metal(d, Limb([Q(-58, 286), Q(-74, 268), Q(-84, 250), Q(-94, 232)], [21.0, 18.0, 15.0, 13.0], cap=True, cap0=True), sh=(6.0, 1.0), hi=(2.6, 0.0))
    line([(-56, 268), (-66, 262), (-78, 258)], 1.1)
    # -- his left arm (our right), flung up and out over the way in, the torch in his fist ---------------------------------
    _metal(d, Limb([Q(58, 288), Q(72, 300), Q(86, 314), Q(106, 334), Q(112, 346), Q(120, 360), Q(128, 380)],
                [21.0, 19.5, 18.5, 14.0, 15.0, 13.5, 10.5],
                cap=True, cap0=True), sh=(5.0, 3.0), hi=(2.6, -1.0))
    line([(54, 300), (66, 296), (80, 306)], 1.1)
    line([(98, 318), (104, 332), (112, 338)], 1.0)
    # a bracer round his wrist
    bp = [(126, 368), (130, 378)]
    cel(d, Limb([Q(*bp[0]), Q(*bp[1])], [12.5, 11.5], cap=False), BRONZE_LIT, sh=(2.0, 0.0), tone=BRONZE, lw=1.2,
        line_color=BRONZE_DEEP)
    # the torch: a haft of bronze through his fist, a cup on it, flared
    tx, tz = 133.0, 392.0
    stroke(d, [Q(tx - 2, tz - 22), Q(tx + 2, tz + 40)], 9.0, BRONZE_DEEP)
    stroke(d, [Q(tx - 2, tz - 22), Q(tx + 2, tz + 40)], 5.6, BRONZE)
    cel(d, Poly([Q(tx - 15, tz + 60), Q(tx + 19, tz + 60), Q(tx + 11, tz + 42), Q(tx - 9, tz + 42)]), BRONZE, sh=(3.0, 0.0),
        tone=BRONZE_SHADE, lw=1.3, line_color=BRONZE_DEEP, hi=(1.6, 0.0), hi_tone=BRONZE_LIT)
    cel(d, Ell(ox + tx + 1, oy - tz - 38, 7, 3.5), BRONZE_DEEP, sh=None, lw=1.0, line_color=BRONZE_DEEP)
    Ell(ox + tx + 2, oy - tz - 60, 17, 4.5).draw(d, fill=(110, 40, 24), outline=BRONZE_DEEP, width=1.2)
    _metal(d, Ell(ox + tx, oy - tz, 12, 13), sh=(3.0, 1.0), hi=(1.6, 0.0), lw=1.4)
    for dz in (-5, 0, 5):
        d.line([Q(tx - 3, tz + dz), Q(tx - 10, tz + dz - 1)], fill=k_in, width=1.0)

    # -- his neck and head, curls under a crown of rays, looking out over the sea ------------------------------------
    neck = Poly([Q(-16, 294), Q(16, 294), Q(14, 320), Q(-14, 320)])
    _metal(d, neck, sh=(5.0, 0.0), hi=(2.0, 0.0), lw=1.4)
    line([(-11, 298), (-5, 308)], 1.0)
    line([(11, 298), (5, 308)], 1.0)
    HK = 1.15                               # his head, a little bigger than a man's would be on him: it is seen from far

    def H(x, z):
        return Q(x * HK, hz + (z - hz) * HK)

    def hpath(pts, n=5, closed=False):
        return [H(x, z) for (x, z) in _cr(pts, n, closed)]
    for side in (-1, 1):
        ex, ey = H(side * 22.0, hz - 2)
        cel(d, Ell(ex, ey, 4.5, 8.0), BRONZE, sh=(1.5, 0.0), tone=BRONZE_SHADE, lw=1.2, line_color=BRONZE_DEEP)
    head = Poly(hpath([(0, 312), (11, 314), (18, 320), (22, 330), (23, 342), (21, 354), (13, 363), (0, 366), (-13, 363),
                       (-21, 354), (-23, 342), (-22, 330), (-18, 320), (-11, 314)], closed=True))
    _metal(d, head, sh=(6.0, 2.0), hi=(2.4, 0.0), lw=1.5)
    # the shadow his jaw casts on his neck
    Poly([Q(-13, 314), Q(-6, 309.5), Q(6, 309.5), Q(14, 313), Q(14, 303), Q(0, 300), Q(-11, 304)]).draw(d, fill=BRONZE_SHADE)
    # his curls: a cap of them over his head, rising over the crown's band, and down over his temples
    curls = [Poly(hpath([(-23, 344), (-22, 358), (-12, 368), (0, 371), (12, 368), (22, 358), (23, 344), (0, 352)], 4, closed=True))]
    tops = []
    for i in range(9):
        a = math.radians(168 - i * 19.5)
        tops.append((21.5 * math.cos(a), hz + 17 + 13 * math.sin(a)))
    tops += [(-23.5, 344), (23.5, 344), (-23, 336), (23, 336)]
    for (x, z) in tops:
        cx_, cy_ = H(x, z)
        curls.append(Ell(cx_, cy_, 6.4 * HK, 5.6 * HK))
    blob(d, curls, mix(BRONZE, BRONZE_SHADE, 0.55), sh=(2.6, 1.6), tone=BRONZE_SHADE, lw=1.4, line_color=BRONZE_DEEP)
    for (x, z) in tops:
        cx_, cy_ = H(x - 1.6, z + 1.4)
        d.line(arc_pts(cx_ + 1.0, cy_ + 1.2, 3.6, 3.0, 200, 340, 6), fill=BRONZE_DEEP, width=1.0)
        Ell(cx_ - 1.2, cy_ - 0.6, 1.8, 1.4).draw(d, fill=lit(BRONZE, 0.4))
    # the crown's band over his curls, across his brow
    d.line(hpath([(-23.5, 348), (-12, 354), (0, 356), (12, 354), (23.5, 348)]), fill=GOLD_DEEP, width=5.8)
    d.line(hpath([(-22.5, 348), (-12, 354), (0, 356), (12, 354), (22.5, 348)]), fill=GOLD, width=3.4)
    for x in (-14, 0, 14):
        cx_, cy_ = H(x, 355 if x == 0 else 353)
        Ell(cx_, cy_, 1.9, 1.9).draw(d, fill=lit(GOLD, 0.7))
    # his face: a stern brow, eyes cast blank as a statue's are, a straight nose, a set mouth
    for side in (-1, 1):
        d.line([H(side * 3.5, hz + 4), H(side * 9, hz + 6), H(side * 16, hz + 4.5)], fill=BRONZE_DEEP, width=2.4)
        ex, ey = H(side * 9, hz - 1)
        Ell(ex, ey, 5.2 * HK, 2.6 * HK).draw(d, fill=BRONZE_LIT)
        d.line(arc_pts(ex, ey + 0.6, 5.4 * HK, 3.0 * HK, 195, 345, 8), fill=BRONZE_DEEP, width=1.6)
    Poly([H(-1.5, hz + 2), H(1.5, hz + 2), H(4.5, hz - 12), H(-3.5, hz - 12)]).draw(d, fill=BRONZE_LIT)
    d.line([H(1.5, hz + 2), H(4.5, hz - 11)], fill=k_in, width=1.2)
    d.line(hpath([(-4.5, hz - 12.5), (0, hz - 14.5), (4.5, hz - 12.5)]), fill=BRONZE_DEEP, width=1.5)
    d.line(hpath([(-7, hz - 21), (0, hz - 20), (7, hz - 21.5)]), fill=BRONZE_DEEP, width=1.7)
    d.line(hpath([(-4, hz - 24), (0, hz - 25), (4, hz - 24)]), fill=BRONZE_LIT, width=1.5)

    # -- the shield on his right arm: a great round aspis, its rim lit, the sun on it in gilt ------------------------
    scx, scz, srx, sry = -116.0, 214.0, 43.0, 48.0
    rim = Ell(ox + scx, oy - scz, srx, sry, 48)
    _metal(d, rim, sh=(6.0, 3.0), hi=(3.0, 2.0))
    face = Ell(ox + scx + 1, oy - scz + 1, srx - 7.5, sry - 8, 44)
    cel(d, face, mix(BRONZE, BRONZE_LIT, 0.35), sh=(-5.0, -4.0), tone=BRONZE, lw=1.2, line_color=k_in,
        regions=[(Poly(path([(scx + 2, scz - 40), (scx + 26, scz - 30), (scx + 36, scz - 8), (scx + 32, scz - 26), (scx + 14, scz - 38)],
                            4, closed=True)), PATINA)])
    # the sun: a boss and its rays
    for i in range(12):
        a = math.radians(i * 30 + 15)
        r0, r1 = 11.0, (27.0 if i % 2 == 0 else 21.0)
        c, s = math.cos(a), math.sin(a)
        w = 4.6
        ray = Poly([Q(scx + r0 * c - w * s, scz + r0 * s * 1.1 + w * c), Q(scx + r1 * c, scz + r1 * s * 1.1),
                    Q(scx + r0 * c + w * s, scz + r0 * s * 1.1 - w * c)])
        cel(d, ray, GOLD, sh=(1.2, 0.6), tone=GOLD_SHADE, lw=1.0, line_color=GOLD_DEEP)
    cel(d, Ell(ox + scx, oy - scz, 11.5, 12.5), GOLD, sh=(3.0, 2.0), tone=GOLD_SHADE, lw=1.2, line_color=GOLD_DEEP,
        hi=(1.4, 1.0), hi_tone=lit(GOLD, 0.6))

    # -- the brooches at his shoulders that hold his cloak --------------------------------------------------------
    for (x, z) in ((-46, 300), (48, 300)):
        cel(d, Ell(ox + x, oy - z, 6.0, 5.4), GOLD, sh=(1.6, 1.0), tone=GOLD_SHADE, lw=1.1, line_color=GOLD_DEEP)

    # -- patina: green where the rain has run down him for a thousand years, gathered in every crease he has and run
    # down from it in streaks (bolder in the sprite quality pass, 2026-12-11: it is what says bronze by the sea) ----
    for side in (-1, 1):
        line([(side * 4, 262), (side * 22, 255), (side * 44, 259), (side * 58, 272)], 2.4, PATINA_DARK)
        line([(side * 6, 263), (side * 22, 256.5), (side * 42, 260)], 1.0, PATINA)
    for (x, z, ln, w) in ((30, 203, 22, 2.4), (-22, 203, 14, 2.0), (112, 104, 26, 2.6), (-102, 96, 20, 2.2), (-6, 232, 16, 2.0),
                          (44, 258, 20, 2.0), (16, 252, 12, 1.6), (-60, 166, 18, 2.0), (52, 162, 24, 2.2), (8, 164, 14, 1.8),
                          (-34, 164, 16, 1.8), (124, 96, 12, 1.6), (-118, 90, 14, 1.8),
                          (60, 290, 18, 2.0), (-110, 176, 16, 2.2), (-130, 196, 10, 1.6), (90, 312, 12, 1.6), (150, 56, 10, 1.8),
                          (-128, 58, 8, 1.6)):
        drip(x, z, ln, w)
        drip(x - w * 0.3, z, ln * 0.6, w * 0.4, PATINA_DARK)
    # the skirt's straps green along their feet where the wet gathers
    for row, (z1, n, half) in enumerate(((164, 9, 74.0), (190, 8, 66.0))):
        wdt = 2 * half / n
        for i in range(n):
            xc = -half + i * wdt + wdt / 2
            flare = xc * 0.08
            Ell(ox + xc + flare, oy - z1 - 2.5, wdt * 0.28, 1.6).draw(d, fill=PATINA)

    # -- gulls off the sea, perched on two of his crown's rays, white with grey backs -------------------------------
    for (i, face) in ((2, 1), (8, -1)):
        th = math.radians(14 + i * 15.2)
        gx, gy = Q(56.0 * math.cos(th), hz + 4 + 56.0 * math.sin(th))
        cel(d, Ell(gx, gy - 4.5, 5.2, 3.6), (250, 250, 246), sh=(0, 1.2), tone=(210, 214, 226), lw=1.0)
        cel(d, Poly([(gx - face * 5, gy - 6), (gx + face * 4, gy - 7.5), (gx + face * 7, gy - 4.5), (gx - face * 3, gy - 3.6)]),
            (170, 176, 192), sh=None, lw=0.8)
        cel(d, Ell(gx - face * 4.5, gy - 8.6, 2.6, 2.4), (252, 252, 250), sh=None, lw=0.8)
        d.polygon([(gx - face * 6.8, gy - 8.8), (gx - face * 9.6, gy - 8.2), (gx - face * 6.8, gy - 7.8)], fill=(250, 190, 60))
        Ell(gx - face * 4.9, gy - 9.2, 0.6, 0.6).draw(d, fill=(30, 30, 40))

    # -- offerings at his feet: a wreath of laurel hung on each plinth's face, and on the near one a jar of oil, a
    # bowl of figs and a scatter of red flowers left by sailors for a fair wind ---------------------------------------
    for side in (-1, 1):
        cx, cy = _uv(side * 7, 0)
        wx_, wy_ = m.at(cx, cy + 0.9, PLINTH * 0.5)
        for k in range(14):
            a = math.radians(k * 360 / 14)
            lx_, ly_ = wx_ + 8.5 * math.cos(a), wy_ + 8.5 * math.sin(a)
            cel(d, Poly([(lx_ - 2.4 * math.sin(a), ly_ + 2.4 * math.cos(a)), (lx_ + 2.6 * math.cos(a + 1.0), ly_ + 2.6 * math.sin(a + 1.0)),
                         (lx_ + 2.4 * math.sin(a), ly_ - 2.4 * math.cos(a))]), (92, 150, 72), sh=None, lw=0.6, line_color=(50, 96, 52))
        d.line([(wx_ - 2, wy_ + 8), (wx_ - 4, wy_ + 15)], fill=(196, 52, 50), width=1.6)
        d.line([(wx_ + 2, wy_ + 8), (wx_ + 4, wy_ + 15)], fill=(196, 52, 50), width=1.6)
    jx_, jy_ = m.at(_uv(-7, 0)[0] + 0.3, _uv(-7, 0)[1] + 1.35, 0)
    lathe(d, m, _uv(-7, 0)[0] + 0.3, _uv(-7, 0)[1] + 1.35, [(0, 2.5), (2, 5), (8, 6), (12, 4), (14, 2.2), (17, 2.6)], (196, 104, 62), lw=1.1)
    bx_, by_ = m.at(_uv(-7, 0)[0] + 1.0, _uv(-7, 0)[1] + 1.25, 0)
    cel(d, Poly(arc_pts(bx_, by_ - 3, 7, 3, 0, 180, 8)), (176, 96, 60), sh=(1.4, 0), lw=0.9)
    for (dx, dy) in ((-3, -4), (0, -5), (3, -4), (-1.5, -3)):
        cel(d, Ell(bx_ + dx, by_ + dy, 2.0, 1.7), (110, 60, 110), sh=None, lw=0.5)
    for (dx, dy) in ((-14, 4), (10, 6), (-6, 8), (16, 2)):
        Ell(bx_ + dx, by_ + dy, 1.7, 1.3).draw(d, fill=(214, 50, 56))

    # lit: the fire in the torch's cup
    if g is not None:
        _flame(g, ox + tx + 2, oy - tz - 60, 17, 56, sway=0.8)
        glow_dot(g, ox + tx + 2, oy - tz - 72, 32, FIRE, FIRE_CORE)


@landmark("colossus_tripod", size=(80, 150), anchor=(40, 128), cells=rect(1, 1),
          glow=dict(period=900, lo=0.75, hi=1.0, blend="over"),
          lights=[dict(x=0, y=-96, w=150, rgb=(1.0, 0.6, 0.25), a=0.45, mode="flicker")],
          emit=[dict(x=0, y=-104, sx=8, sy=4, kind="embers", rate=3, rgb=(1.0, 0.55, 0.2))])
def colossus_tripod(d, g, m):
    """A tripod of bronze two people high by the Colossus's feet, fire burning in its bowl."""
    x, y = m.at(0, 0)
    pool(d, x + 5, y + 2, 22, 8, 64)
    bz = 84
    for (dx, dy, col) in ((-16, -4, BRONZE_SHADE), (16, -4, BRONZE_SHADE), (2, 6, BRONZE)):
        foot = (x + dx, y + dy)
        stroke(d, [foot, (x + dx * 0.35, y - bz * 0.55), (x + dx * 0.55, y - bz + 4)], 6.0, BRONZE_DEEP)
        stroke(d, [foot, (x + dx * 0.35, y - bz * 0.55), (x + dx * 0.55, y - bz + 4)], 3.6, col)
        stroke(d, [(foot[0] - 1, foot[1]), (x + dx * 0.35 - 1, y - bz * 0.55), (x + dx * 0.55 - 1, y - bz + 4)], 1.0,
               SPEC if col == BRONZE else BRONZE)
        cel(d, Ell(foot[0], foot[1] - 2, 5, 3.5), BRONZE, sh=(1.0, 0.5), tone=BRONZE_SHADE, lw=1.0, line_color=BRONZE_DEEP)
    d.line([(x - 9, y - bz * 0.5), (x + 9, y - bz * 0.5)], fill=BRONZE_DEEP, width=2.4)
    bowl = Poly(arc_pts(x, y - bz, 24, 10, 0, 180, 14) + [(x - 24, y - bz - 2), (x + 24, y - bz - 2)])
    _metal(d, Poly(arc_pts(x, y - bz + 2, 24, 14, 0, 180, 14) + arc_pts(x, y - bz - 2, 24, 7, 180, 360, 14)), sh=(4.0, 0.0),
           hi=(2.0, 0.0), lw=1.5)
    # a band of laurel cast round the bowl, and green where the rain runs from it
    d.line(arc_pts(x, y - bz + 1, 23.5, 10, 10, 170, 12), fill=BRONZE_DEEP, width=2.4)
    d.line(arc_pts(x, y - bz + 1, 23.5, 10, 10, 170, 12), fill=GOLD, width=1.2)
    for (dx, ln) in ((-12, 10), (6, 14), (16, 8)):
        cel(d, Limb([(x + dx, y - bz + 9), (x + dx + 0.5, y - bz + 9 + ln * 0.6), (x + dx, y - bz + 9 + ln)], [1.8, 1.4, 0.6], cap=True,
                    cap0=True), PATINA, sh=None, line=False)
    Ell(x, y - bz - 2, 22, 6).draw(d, fill=(110, 40, 24), outline=BRONZE_DEEP, width=1.2)
    # coals heaped in it, glowing, under the flame
    for (dx, dy, r) in ((-10, -2, 4.5), (-3, -4, 5), (5, -3, 4.6), (12, -1, 3.8), (0, 0, 4)):
        cel(d, Ell(x + dx, y - bz - 2 + dy, r, r * 0.6), (70, 34, 30), sh=None, lw=0.6, line_color=(40, 20, 20))
        Ell(x + dx - 0.8, y - bz - 2 + dy - 0.6, r * 0.55, r * 0.3).draw(d, fill=(255, 140, 50))
    for a in (200, 270, 340):
        r = math.radians(a)
        Ell(x + 26 * math.cos(r), y - bz + 6 * math.sin(r), 3.4, 3.4).draw(d, fill=BRONZE_LIT, outline=BRONZE_DEEP, width=0.9)
    if g is not None:
        _flame(g, x, y - bz - 2, 18, 40, sway=2.1)
        glow_dot(g, x, y - bz - 10, 26, FIRE, FIRE_CORE)


# -- The Wooden Horse --------------------------------------------------------------------------------------

# (its `body`, what of it hides whoever is behind it, is from its belly up: someone under its belly, between its
# trolleys, is hidden by nothing, and the whole horse faded as they stepped past the middle of the way under it)

WOOD_LIT = (232, 186, 116)      # its planks, honey-coloured in the sun
WOOD = (198, 142, 80)
WOOD_SHADE = (150, 100, 62)
WOOD_DEEP = (102, 66, 46)
TROLLEY = (150, 104, 66)
IRON = (96, 96, 112)
ROPE = (196, 164, 110)
PAINT = (150, 46, 38)           # the red its makers painted on it, a Greek key along its flank

HORSE_FEET = _band_cells(-7, -4, -1, 1) + _band_cells(4, 7, -1, 1)      # a trolley on wheels under either pair of legs
HORSE_WAY = _band_cells(-3, 3, -1, 1)                                     # ...and the way under its belly between them
HORSE_DEPTH = 1.3     # half the horse's breadth, in units of v (a true cell is 1.41 of them)


def _planked(d, shape, col, rows, slope=0.0, seam=34.0, lw=1.6, sh=(3.0, 7.0), line=True, core=0.0, hi=None):
    """A part of the horse built of planks: `shape` filled and shaded, a plank's joint along it every `rows` units
    (each line falling `slope` units a unit across), their ends staggered, a nail at each end. `core` (a share of `sh`)
    deepens the shade at its very edge, `hi` lights a band along its edge toward the light (the sprite quality pass,
    2026-12-11: the body's belly in its own shadow, its back in the sun)."""
    cel(d, shape, col, sh=sh, tone=shade(col, 0.9), lw=lw, line_color=WOOD_DEEP, hi=hi, hi_tone=lit(col, 0.6))
    if core:
        L = d.sub()
        shape.draw(L, fill=shade(col, 1.7))
        shape.shift(-sh[0] * core, -sh[1] * core).draw(L, fill=(0, 0, 0, 0))
        d.merge(L)
        shape.draw(d, fill=None, outline=WOOD_DEEP, width=lw)
    k = mix(WOOD_DEEP, col, 0.35)
    xs = [p[0] for p in shape.pts]
    ys = [p[1] for p in shape.pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)

    def go(l):
        y = y0 + rows
        i = 0
        while y < y1 + abs(slope) * (x1 - x0):
            l.line([(x0 - 4, y), (x1 + 4, y + slope * (x1 - x0 + 8))], fill=k, width=1.0)
            x = x0 + (seam * 0.5 if i % 2 else seam * 0.9)
            while x < x1:
                yy = y + slope * (x - x0)
                l.line([(x, yy), (x, yy - rows)], fill=k, width=0.9)
                Ell(x - 2.5, yy - rows * 0.5, 0.9, 0.9).draw(l, fill=WOOD_DEEP)
                Ell(x + 2.5, yy - rows * 0.5, 0.9, 0.9).draw(l, fill=WOOD_DEEP)
                x += seam
            y += rows
            i += 1
    clipped(d, shape, go)


def _wheel(d, x, y, r, col=TROLLEY):
    """A spoked wheel standing broadside at (x, y) (its hub), `r` units in radius, an iron tyre."""
    rim = Ell(x, y, r, r)
    cel(d, rim, IRON, sh=(1.4, 1.0), tone=shade(IRON), lw=1.3, line_color=ink(IRON))
    Ell(x, y, r * 0.8, r * 0.8).draw(d, fill=col, outline=ink(col), width=1.0)
    Ell(x, y, r * 0.62, r * 0.62).draw(d, fill=shade(col, 1.2))
    for i in range(6):
        a = math.radians(15 + i * 60)
        d.line([(x, y), (x + r * 0.78 * math.cos(a), y + r * 0.78 * math.sin(a))], fill=col, width=3.0)
        d.line([(x, y), (x + r * 0.78 * math.cos(a), y + r * 0.78 * math.sin(a))], fill=ink(col), width=0.8)
    cel(d, Ell(x, y, r * 0.24, r * 0.24), IRON, sh=None, lw=1.0, line_color=ink(IRON))


@landmark("wooden_horse", size=(560, 364), anchor=(244, 344), cells=HORSE_FEET, under=HORSE_WAY,
          emit=[dict(x=-8, y=-120, sx=14, sy=4, kind="motes", rate=1, rgb=(1.0, 0.92, 0.7))])
def wooden_horse(d, g, m):
    """The Wooden Horse: a horse of planks seven people high standing broadside across the way in the olive groves,
    its head to the right: each pair of its legs on a trolley of timber with great spoked wheels, the way under its
    belly between them; its body planked and nailed, a Greek key painted red along its flank, a bridle of bronze, a
    mane of slats, a tail of rope; and in its belly a hatch hanging open, a rope ladder down from it to the ground."""
    ox, oy = m.at(0, 0)

    def P(u, z, v=0.0):
        return (ox + u * HW, oy + v * HH - z)

    # its shadow on the ground under it, faint where the trolleys' meet (overlapping pools add up past the contour's
    # threshold)
    for u in (-5.6, 5.6):
        x_, y_ = P(u, 0)
        pool(d, x_ + 10, y_ + 6, 62, 18, 58)
    pool(d, ox + 16, oy + 8, 150, 26, 26)
    deck = 32.0
    # the trolleys: a platform of beams on two axles, the far wheels behind the near
    for side in (-1, 1):
        u0, u1 = side * 3.7, side * 7.7
        lo, hi = min(u0, u1), max(u0, u1)
        for v in (-HORSE_DEPTH,):
            for u in (lo + 0.9, hi - 0.9):
                _wheel(d, *P(u, 15, v), 15, col=shade(TROLLEY, 0.5))
        top_ = Poly([P(lo, deck, -HORSE_DEPTH - 0.3), P(hi, deck, -HORSE_DEPTH - 0.3), P(hi, deck, HORSE_DEPTH + 0.3), P(lo, deck, HORSE_DEPTH + 0.3)])
        cel(d, top_, lit(TROLLEY, 0.5), sh=None, lw=1.3, line_color=WOOD_DEEP)
        front = Poly([P(lo, deck, HORSE_DEPTH + 0.3), P(hi, deck, HORSE_DEPTH + 0.3), P(hi, deck - 12, HORSE_DEPTH + 0.3), P(lo, deck - 12, HORSE_DEPTH + 0.3)])
        _planked(d, front, TROLLEY, 6.0, seam=26.0, lw=1.3, sh=(2.0, 2.0))
        for u in (lo + 0.9, hi - 0.9):
            _wheel(d, *P(u, 15, HORSE_DEPTH + 0.5), 16)
    # its legs: square posts of planks, a hoof block at each foot; the far ones darker
    def leg(u, v, col, lean=0.0):
        foot_l, foot_r = P(u - 0.75, deck, v), P(u + 0.75, deck, v)
        top_l, top_r = P(u - 0.95 + lean, 140, v), P(u + 0.95 + lean, 140, v)
        shape = Poly([foot_l, foot_r, P(u + 0.62 + lean * 0.4, 84, v), top_r, top_l, P(u - 0.62 + lean * 0.4, 84, v)])
        _planked(d, shape, col, 14.0, seam=60.0, lw=1.6, sh=(9.0, 0.0), core=0.4, hi=(3.0, 0.0))
        hoof = Poly([P(u - 0.95, deck, v), P(u + 0.95, deck, v), P(u + 0.85, deck + 14, v), P(u - 0.85, deck + 14, v)])
        cel(d, hoof, WOOD_DEEP, sh=None, lw=1.2, line_color=ink(WOOD_DEEP))
        for z in (60, 104):
            a, b = P(u - 0.66, z, v), P(u + 0.66, z, v)
            d.line([a, b], fill=ROPE, width=3.0)
            d.line([a, b], fill=ink(ROPE), width=0.8)
    for (u, lean) in ((-6.0, 0.3), (6.1, -0.3)):
        leg(u + 0.5, -0.8, WOOD_SHADE, lean)
    # its tail: strands of rope from its rump
    rx, ry = P(-8.8, 196)
    for i, (dx, ln) in enumerate(((-4, 92), (0, 104), (5, 96), (9, 84))):
        q = bez((rx + dx * 0.3, ry), (rx - 22 + dx, ry + ln * 0.4), (rx - 14 + dx, ry + ln), 8)
        d.line(q, fill=ink(ROPE), width=4.6)
        d.line(q, fill=ROPE if i % 2 else lit(ROPE, 0.4), width=2.8)
    # its body: a barrel of planks, its back seen over its near side, its rump round, its chest broad
    back = Poly([P(-8.6, 186, -HORSE_DEPTH)] + [P(u, 214 - 5 * math.sin((u + 8.6) / 17.2 * math.pi), -HORSE_DEPTH) for u in
                                                 [-8.0 + t * 1.0 for t in range(16)]] + [P(7.6, 200, -HORSE_DEPTH), P(8.0, 186, HORSE_DEPTH)]
                + [P(u, 214 - 5 * math.sin((u + 8.6) / 17.2 * math.pi), HORSE_DEPTH) for u in [7.0 - t * 1.0 for t in range(16)]]
                + [P(-8.6, 186, HORSE_DEPTH)])
    cel(d, back, WOOD_LIT, sh=None, lw=1.7, line_color=WOOD_DEEP)
    for t in range(1, 4):
        vv = -HORSE_DEPTH + 2 * HORSE_DEPTH * t / 4.0
        d.line([P(u, 214 - 5 * math.sin((u + 8.6) / 17.2 * math.pi), vv) for u in [-8.0 + k * 1.0 for k in range(16)]], fill=mix(WOOD_DEEP, WOOD_LIT, 0.5),
               width=0.9)
    side_pts = ([P(-9.2, 150, HORSE_DEPTH), P(-9.4, 172, HORSE_DEPTH), P(-8.6, 192, HORSE_DEPTH)]
                + [P(u, 214 - 5 * math.sin((u + 8.6) / 17.2 * math.pi), HORSE_DEPTH) for u in [-8.0 + t * 1.0 for t in range(16)]]
                + [P(7.8, 204, HORSE_DEPTH), P(8.9, 186, HORSE_DEPTH), P(9.3, 160, HORSE_DEPTH), P(8.4, 136, HORSE_DEPTH), P(6.6, 124, HORSE_DEPTH)]
                + [P(u, 120 + 6 * math.sin((u + 7.4) / 14.0 * math.pi) * 0.0 - 2 * math.cos((u + 7.4) / 14.0 * math.pi * 2), HORSE_DEPTH)
                   for u in [6.0 - t * 1.0 for t in range(14)]]
                + [P(-7.4, 124, HORSE_DEPTH), P(-8.8, 134, HORSE_DEPTH)])
    body = Poly(side_pts)
    _planked(d, body, WOOD, 12.0, seam=58.0, lw=1.9, sh=(5.0, 30.0), core=0.4, hi=(0.0, 6.0))
    # a Greek key painted along its flank, red
    def key(l):
        z0, z1 = 166, 180
        u = -7.6
        pts = []
        while u < 7.0:
            pts += [P(u, z0, HORSE_DEPTH), P(u, z1, HORSE_DEPTH), P(u + 0.9, z1, HORSE_DEPTH), P(u + 0.9, z0 + 5, HORSE_DEPTH),
                    P(u + 0.45, z0 + 5, HORSE_DEPTH), P(u + 0.45, z0 + 9, HORSE_DEPTH)]
            pts += [P(u + 0.45, z0 + 9, HORSE_DEPTH), P(u + 0.45, z0 + 5, HORSE_DEPTH), P(u + 0.9, z0 + 5, HORSE_DEPTH), P(u + 0.9, z0, HORSE_DEPTH),
                    P(u + 1.3, z0, HORSE_DEPTH)]
            u += 1.3
        l.line(pts, fill=PAINT, width=2.0)
        for z in (z0 - 4, z1 + 4):
            l.line([P(-7.8, z, HORSE_DEPTH), P(7.2, z, HORSE_DEPTH)], fill=PAINT, width=1.6)
    clipped(d, body, key)
    # the hatch in its belly, hanging open, the dark inside, a rope ladder down from it to the ground
    hatch = Poly([P(-1.6, 140, HORSE_DEPTH), P(1.4, 140, HORSE_DEPTH), P(1.5, 121, HORSE_DEPTH), P(-1.7, 121, HORSE_DEPTH)])
    hatch.draw(d, fill=(56, 36, 30), outline=WOOD_DEEP, width=1.5)
    # ...and in the dark of it, peering down, a soldier: the crest of his helmet, red horsehair, and its bronze dome, and
    # a spear's tip beside him; the horse was never empty
    hx_, hy_ = P(0.2, 128, HORSE_DEPTH)
    cel(d, Poly(arc_pts(hx_, hy_ + 4, 10, 9, 180, 360, 10)), BRONZE, sh=(3.0, 0), tone=BRONZE_SHADE, hi=(1.4, 0), hi_tone=SPEC, lw=1.3,
        line_color=BRONZE_DEEP)
    d.line([(hx_ - 10, hy_ + 3), (hx_ + 10, hy_ + 3)], fill=BRONZE_DEEP, width=2.0)
    blob(d, [Ell(hx_ - 2, hy_ - 7, 13, 4.5), Ell(hx_ - 12, hy_ - 4, 5, 4), Ell(hx_ + 8, hy_ - 5, 6, 4)], (204, 44, 40), sh=(0, 2.0),
         tone=(150, 30, 34), lw=1.2)
    for k_ in range(-3, 4):
        d.line([(hx_ + k_ * 3.4, hy_ - 10), (hx_ + k_ * 3.6 - 1, hy_ - 4)], fill=(240, 96, 80), width=0.8)
    sx_, sy_ = P(-1.2, 136, HORSE_DEPTH)
    stroke(d, [(sx_, sy_ + 6), (sx_ - 2, sy_ - 4)], 2.0, WOOD_DEEP)
    cel(d, Poly([(sx_ - 2, sy_ - 4), (sx_ - 5, sy_ - 9), (sx_ - 3.5, sy_ - 18), (sx_ + 0.5, sy_ - 9)]), BRONZE_LIT, sh=(1.0, 0), tone=BRONZE,
        lw=1.0, line_color=BRONZE_DEEP)
    door = Poly([P(-1.7, 121, HORSE_DEPTH), P(1.5, 121, HORSE_DEPTH), P(1.75, 98, HORSE_DEPTH + 0.6), P(-1.45, 98, HORSE_DEPTH + 0.6)])
    _planked(d, door, WOOD_SHADE, 7.0, seam=40.0, lw=1.3, sh=(2.0, 2.0))
    for u in (-0.9, 0.8):
        d.line([P(u, 121, HORSE_DEPTH), P(u + 0.15, 99, HORSE_DEPTH + 0.6)], fill=IRON, width=1.8)
    # the ladder: two ropes and its rungs, swaying a little
    lt = [P(-0.6, 132, HORSE_DEPTH - 0.2), P(0.7, 132, HORSE_DEPTH - 0.2)]
    lb = [P(-0.5, 2, HORSE_DEPTH - 0.2), P(0.9, 2, HORSE_DEPTH - 0.2)]
    for (a, b) in zip(lt, lb):
        q = bez(a, ((a[0] + b[0]) / 2 + 5, (a[1] + b[1]) / 2), b, 10)
        d.line(q, fill=ink(ROPE), width=2.8)
        d.line(q, fill=ROPE, width=1.6)
    for i in range(1, 11):
        t = i / 11.0
        a = (lt[0][0] + (lb[0][0] - lt[0][0]) * t + 5 * math.sin(t * math.pi) * 1.0, lt[0][1] + (lb[0][1] - lt[0][1]) * t)
        b = (lt[1][0] + (lb[1][0] - lt[1][0]) * t + 5 * math.sin(t * math.pi) * 1.0, lt[1][1] + (lb[1][1] - lt[1][1]) * t)
        d.line([a, b], fill=WOOD_DEEP, width=2.6)
        d.line([a, b], fill=WOOD, width=1.2)
    # its near legs, over its body's foot
    for (u, lean) in ((-5.6, 0.3), (5.6, -0.3)):
        leg(u, HORSE_DEPTH, WOOD, lean)
    # its neck: rising from its chest up and forward to its head, a mane of slats along its crest
    neck = Poly([P(4.8, 196, HORSE_DEPTH), P(6.6, 242, HORSE_DEPTH), P(8.0, 280, HORSE_DEPTH), P(9.6, 300, HORSE_DEPTH), P(11.6, 290, HORSE_DEPTH),
                 P(11.2, 254, HORSE_DEPTH), P(10.0, 214, HORSE_DEPTH), P(9.2, 170, HORSE_DEPTH), P(7.6, 160, HORSE_DEPTH)])
    _planked(d, neck, WOOD, 12.0, slope=0.18, seam=50.0, lw=1.9, sh=(9.0, 5.0), core=0.4, hi=(3.0, 0.0))
    for i in range(9):
        t = i / 8.0
        bu, bz = 5.0 + (9.9 - 5.0) * t, 202 + (300 - 202) * t ** 0.85
        a, b = P(bu, bz, HORSE_DEPTH - 0.5), P(bu - 1.4, bz + 16, HORSE_DEPTH - 0.5)
        stroke(d, [a, b], 7.0, WOOD_DEEP)
        stroke(d, [a, b], 4.6, WOOD_SHADE if i % 2 else WOOD)
    # its head: long, square-cut, its muzzle down to the right; ears up; a painted eye; a bridle of bronze
    head = Poly([P(9.2, 300, HORSE_DEPTH), P(11.6, 306, HORSE_DEPTH), P(14.6, 274, HORSE_DEPTH), P(15.8, 254, HORSE_DEPTH), P(15.2, 242, HORSE_DEPTH),
                 P(13.2, 240, HORSE_DEPTH), P(11.4, 256, HORSE_DEPTH), P(9.8, 268, HORSE_DEPTH)])
    _planked(d, head, WOOD, 11.0, slope=0.35, seam=44.0, lw=1.9, sh=(4.0, 9.0), core=0.4, hi=(2.0, 3.0))
    for (u, z, lean) in ((9.9, 300, -1), (10.9, 304, 1)):
        ear = Poly([P(u - 0.4, z, HORSE_DEPTH), P(u + 0.4, z + 2, HORSE_DEPTH), P(u + 0.05 * lean, z + 26, HORSE_DEPTH)])
        cel(d, ear, WOOD, sh=(1.5, 0.0), tone=WOOD_SHADE, lw=1.3, line_color=WOOD_DEEP)
    ex, ey = P(12.0, 282, HORSE_DEPTH)
    Ell(ex, ey, 6.5, 5.0).draw(d, fill=(250, 244, 226), outline=WOOD_DEEP, width=1.4)
    Ell(ex + 1.2, ey + 0.4, 3.0, 3.4).draw(d, fill=(40, 30, 34))
    nx, ny = P(15.0, 250, HORSE_DEPTH)
    Ell(nx, ny, 3.2, 2.4).draw(d, fill=WOOD_DEEP)
    d.line([P(13.4, 244, HORSE_DEPTH), P(15.0, 244, HORSE_DEPTH)], fill=WOOD_DEEP, width=1.5)
    for q in ([P(12.6, 296, HORSE_DEPTH), P(14.2, 262, HORSE_DEPTH)], [P(11.0, 262, HORSE_DEPTH), P(15.4, 258, HORSE_DEPTH)]):
        d.line(q, fill=BRONZE_DEEP, width=4.0)
        d.line(q, fill=BRONZE_LIT, width=2.2)
    for (u, z) in ((12.6, 296), (14.2, 262), (11.0, 262)):
        cel(d, Ell(*P(u, z, HORSE_DEPTH), 3.6, 3.6), BRONZE_LIT, sh=(0.8, 0.6), tone=BRONZE, lw=1.0, line_color=BRONZE_DEEP)
    # a breastplate of bronze on its chest
    bp = Poly([P(8.5, 180, HORSE_DEPTH), P(9.2, 172, HORSE_DEPTH), P(9.4, 150, HORSE_DEPTH), P(8.6, 140, HORSE_DEPTH), P(8.0, 150, HORSE_DEPTH)])
    _metal(d, bp, sh=(1.2, 0.0), hi=(0.8, 0.0), lw=1.3)
    # and the garland the city hung round its neck, taking it in: red and white flowers on a rope of green
    gpts = [P(5.6 + 4.6 * t, 214 - 48 * math.sin(t * math.pi) * 0.55 + 30 * t, HORSE_DEPTH) for t in [i / 14.0 for i in range(15)]]
    d.line(gpts, fill=(50, 100, 54), width=6.0)
    d.line(gpts, fill=(92, 150, 72), width=3.6)
    for i, (x_, y_) in enumerate(gpts[1:-1]):
        col = (214, 52, 56) if i % 2 else (250, 246, 236)
        cel(d, Ell(x_, y_, 3.2, 2.8), col, sh=(0.8, 0.8), lw=0.8)
        Ell(x_, y_, 1.0, 0.9).draw(d, fill=(250, 210, 80))


@landmark("horse_crane", size=(170, 250), anchor=(66, 226), cells=rect(1, 2))
def horse_crane(d, g, m):
    """The crane the horse was raised with, still standing by it: two tall poles of timber leaning together and
    lashed at their top, a pulley there with its rope running down to a hook and to the windlass between its feet."""
    fa, fb = m.at(0, -1), m.at(0, 0)
    pool(d, (fa[0] + fb[0]) / 2 + 8, (fa[1] + fb[1]) / 2 + 3, 40, 12, 66)
    topx, topy = (fa[0] + fb[0]) / 2 + 20, (fa[1] + fb[1]) / 2 - 206
    for (f, col) in ((fa, WOOD_SHADE), (fb, WOOD)):
        stroke(d, [f, (topx, topy)], 9.0, WOOD_DEEP)
        stroke(d, [f, (topx, topy)], 6.4, col)
        stroke(d, [(f[0] + 1.6, f[1]), (topx + 1.6, topy)], 2.2, shade(col, 0.9))
        d.line([(f[0] + (topx - f[0]) * 0.05 - 1.6, f[1] + (topy - f[1]) * 0.05), (f[0] + (topx - f[0]) * 0.95 - 1.6, f[1] + (topy - f[1]) * 0.95)],
               fill=lit(col, 0.7), width=1.4)
        for t in (0.3, 0.62):   # iron bands round the poles
            bx_, by_ = f[0] + (topx - f[0]) * t, f[1] + (topy - f[1]) * t
            d.line([(bx_ - 4, by_ + 1), (bx_ + 4, by_ - 1)], fill=IRON, width=2.4)
    # the lashing and the pulley at its head, the jib reaching out over the way
    for k in range(4):
        d.line([(topx - 6, topy + 6 + k * 3), (topx + 6, topy + 3 + k * 3)], fill=ROPE, width=1.6)
    jib = [(topx, topy + 4), (topx + 46, topy + 14)]
    stroke(d, jib, 7.0, WOOD_DEEP)
    stroke(d, jib, 4.6, WOOD)
    px, py = topx + 42, topy + 18
    cel(d, Ell(px, py, 6, 6), IRON, sh=(1.0, 0.8), tone=shade(IRON), lw=1.0, line_color=ink(IRON))
    # the rope: down from the pulley to a hook hanging, and back to the windlass
    hook = (px + 2, py + 120)
    d.line([(px + 5, py), hook], fill=ink(ROPE), width=2.4)
    d.line([(px + 5, py), hook], fill=ROPE, width=1.3)
    d.line([(hook[0], hook[1]), (hook[0] + 1, hook[1] + 8)], fill=IRON, width=2.4)
    d.line(arc_pts(hook[0] - 3, hook[1] + 10, 4, 4, 0, 200, 8), fill=IRON, width=2.2)
    # a bucket of pitch hung on it, left where they last caulked the horse, black drips down its side
    bkx, bky = hook[0] - 3, hook[1] + 14
    d.line([(bkx - 5, bky + 3), (bkx, bky - 1), (bkx + 5, bky + 3)], fill=IRON, width=1.0)
    cel(d, Poly([(bkx - 6, bky + 3), (bkx + 6, bky + 3), (bkx + 5, bky + 14), (bkx - 5, bky + 14)]), TROLLEY, sh=(2.0, 0),
        tone=shade(TROLLEY), lw=1.1, line_color=WOOD_DEEP)
    Ell(bkx, bky + 3, 6, 1.6).draw(d, fill=(40, 30, 30))
    d.line([(bkx + 2, bky + 4), (bkx + 2.4, bky + 9)], fill=(40, 30, 30), width=1.4)
    for yy in (6, 11):
        d.line([(bkx - 5.6, bky + yy), (bkx + 5.6, bky + yy)], fill=IRON, width=1.0)
    wx, wy = (fa[0] + fb[0]) / 2, (fa[1] + fb[1]) / 2 - 22
    d.line([(px - 5, py), (wx + 4, wy)], fill=ROPE, width=1.3)
    cel(d, Poly([(wx - 16, wy - 7), (wx + 16, wy - 7), (wx + 16, wy + 7), (wx - 16, wy + 7)]), TROLLEY, sh=(0.0, 2.0), tone=shade(TROLLEY), lw=1.2,
        line_color=WOOD_DEEP)
    for t in range(-12, 13, 6):
        d.line([(wx + t, wy - 7), (wx + t, wy + 7)], fill=ROPE, width=1.6)
    stroke(d, [(wx + 16, wy), (wx + 26, wy - 10)], 3.4, WOOD_DEEP)
