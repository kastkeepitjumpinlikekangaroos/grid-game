"""The Hollow's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): Old Jack, a carved pumpkin the size of a
house in a clearing of the russet wood, candlelight coming and going in its eyes and its grin, smaller ones round it
and crows on it and in the dead tree over it; and the Rose Window, a ruined abbey in the manor grounds, the pointed
arches of its nave standing over the way, and at its head a wall standing alone with its rose window still glazed and
lit, throwing its colours on the nave's floor. The Hollow is at dusk, under a dark grade: what is lit in them is
light, added (the candle inside the pumpkin, the sky behind the glass), and their `lights` pool on the ground round
them, where they show. The pumpkin is drawn as a cartoon one is, in lobes, front on; the abbey's stone in courses,
grey-violet as the Hollow's castle stone is."""

import math

from generate_landmarks import (CELL_UNITS, Ell, Limb, Poly, arc_pts, band, bez, blob, box, cel, clip_to, clipped,  # noqa: F401
                                done, glow_dot, glow_shape, hull, ink, landmark, lathe, lit, mask_of, mix, over, pool, rect,
                                shade, solid, stroke, tones, HW, HH)

PUMPKIN_LIT = (252, 160, 56)
PUMPKIN = (230, 112, 30)
PUMPKIN_SHADE = (176, 70, 30)
PUMPKIN_DEEP = (120, 42, 28)
STEM = (104, 112, 52)
STEM_DARK = (66, 72, 40)
LEAF = (96, 128, 52)
LEAF_DARK = (62, 88, 42)
INSIDE = (120, 40, 18)          # the inside of a cut, where the candle's light doesn't reach
CANDLE = (255, 176, 60)         # the candle's light through the cuts
CANDLE_HOT = (255, 232, 140)
CANDLE_CORE = (255, 250, 214)
CROW = (40, 36, 52)
CROW_LIT = (78, 72, 98)
BARK = (74, 62, 70)
BARK_LIT = (110, 96, 104)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _disc_cells(cx, cy, r):
    """The cells whose middles are within `r` of cell point (cx, cy): a round foot."""
    k = int(math.ceil(r)) + 1
    return [(x, y) for y in range(int(cy) - k, int(cy) + k + 1) for x in range(int(cx) - k, int(cx) + k + 1)
            if math.hypot(x - cx, y - cy) <= r]


def _pumpkin(d, x, y, w, h, col=PUMPKIN, lobes=7, lw=1.5):
    """A pumpkin's body standing on the ground at picture point (x, y) (the middle of its foot), `w` wide and `h`
    tall, front on: a squat round of it with a dip where its stem goes in and lobes bulging along its sides; its
    grooves curving from top to bottom like a globe's meridians, the far ones closer together; lit on its upper left,
    a tone darker down its right. Returns its outline."""
    cy = y - h * 0.5
    rx, ry = w * 0.5, h * 0.5
    pts = []
    n = 72
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s_ = math.cos(a), math.sin(a)
        # a lobe's bulge along its rim, and a dimple at its top and bottom where the stem and the blossom end are
        bump = 1.0 + 0.035 * math.cos(a * lobes * 1.0) * (abs(c) ** 0.5)
        dip = 1.0 - 0.1 * max(0.0, -s_) ** 12 - 0.05 * max(0.0, s_) ** 12
        pts.append((x + rx * c * bump, cy + ry * s_ * bump * dip))
    body = Poly(pts)
    # redrawn in the sprite quality pass (2026-12-11): each lobe a rib of its own, bulging, lit on its left and turning
    # into the groove on its right; the lobes toward the light bright, those turned from it in shade and the last one
    # deep with the dusk's cool light thrown back along its edge; a gloss on the lit shoulder; the underside dark
    body.draw(d, fill=col)
    deep = mix(ink(col), shade(col, 1.0), 0.45)

    def meridian(bow, k=1.0):
        gx = x + rx * 0.96 * bow * k
        return bez((x + rx * 0.16 * bow, cy - ry * 0.92), (gx + rx * 0.06 * bow, cy), (x + rx * 0.16 * bow, cy + ry * 0.94), 16)

    bows = [math.cos(math.pi * (1 - i / float(lobes))) for i in range(lobes + 1)]
    bows[0], bows[-1] = -1.25, 1.25

    def ribs(l):
        for j in range(lobes):
            b0, b1 = bows[j], bows[j + 1]
            bm = max(-1.0, min(1.0, (b0 + b1) / 2))
            if bm < -0.45:
                base = lit(col, 0.55)
            elif bm < 0.1:
                base = lit(col, 0.2)
            elif bm < 0.6:
                base = shade(col, 0.7)
            else:
                base = shade(col, 1.25)
            left, right = meridian(b0), meridian(b1)
            Poly(left + right[::-1]).draw(l, fill=base)
            # the rib's light down its left, its shade down its right into the groove
            mid = [((a[0] * 0.62 + c[0] * 0.38), (a[1] * 0.62 + c[1] * 0.38)) for (a, c) in zip(left, right)]
            if bm < 0.6:
                Poly(left + mid[::-1]).draw(l, fill=lit(base, 0.45))
            near = [((a[0] * 0.2 + c[0] * 0.8), (a[1] * 0.2 + c[1] * 0.8)) for (a, c) in zip(left, right)]
            Poly(near + right[::-1]).draw(l, fill=shade(base, 0.6))
        for j in range(1, lobes):
            l.line(meridian(bows[j]), fill=deep, width=lw * 1.1)
        # the underside in its own shadow, and the cool dusk light thrown back along the far edge
        sub = l.sub()
        body.draw(sub, fill=shade(col, 1.5) + (200,))
        body.shift(0, -h * 0.16).draw(sub, fill=(0, 0, 0, 0))
        l.merge(sub)
        rim_ = l.sub()
        body.draw(rim_, fill=(196, 120, 120))
        body.shift(-w * 0.025, 0).draw(rim_, fill=(0, 0, 0, 0))
        l.merge(rim_)
        # the gloss on its lit shoulder
        gx_, gy_ = x - rx * 0.5, cy - ry * 0.52
        l.polygon([(gx_ - rx * 0.1, gy_ + ry * 0.1), (gx_ - rx * 0.02, gy_ - ry * 0.12), (gx_ + rx * 0.14, gy_ - ry * 0.2),
                   (gx_ + rx * 0.04, gy_ - ry * 0.02)], fill=lit(col, 1.4))
    clipped(d, body, ribs)
    body.draw(d, fill=None, outline=ink(col), width=lw * 1.15)
    return body


def _cut(d, g, shape, hot=1.0):
    """A cut through a pumpkin's rind: the candle's glow inside it on the picture, its rim of rind dark, and on the
    glow the candle's light through it, hottest in the middle (it comes and goes)."""
    xs = [p[0] for p in shape.pts]
    ys = [p[1] for p in shape.pts]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    shape.draw(d, fill=(236, 146, 44), outline=PUMPKIN_DEEP, width=1.4)
    # the cut's far wall, lit less, along its top edge
    clipped(d, shape, lambda l: shape.shift(0, 3.0).draw(l, fill=(0, 0, 0, 0)) or None)
    sub = d.sub()
    shape.draw(sub, fill=(196, 96, 34))
    shape.shift(0, 2.4).draw(sub, fill=(0, 0, 0, 0))
    d.merge(sub)
    if g is not None:
        over(g, shape, CANDLE + (int(220 * hot),))
        over(g, shape.scaled(0.6, cx, cy + 1), CANDLE_HOT + (int(250 * hot),))


def _face(d, g, x, y, s, kind=0, hot=1.0):
    """A carved face on a pumpkin, its middle at (x, y), `s` its size: eyes, a nose and a grin, cut through."""
    if kind == 0:     # Old Jack's: sly eyes slanted in, a nose, a wide grin of jags with two teeth left
        for side in (-1, 1):
            ex = x + side * s * 0.42
            _cut(d, g, Poly([(ex - side * s * 0.24, y - s * 0.2), (ex + side * s * 0.2, y - s * 0.44), (ex + side * s * 0.2, y - s * 0.12)]), hot)
        _cut(d, g, Poly([(x, y - s * 0.12), (x + s * 0.11, y + s * 0.06), (x - s * 0.11, y + s * 0.06)]), hot)
        grin = [(x - s * 0.66, y + s * 0.12)]
        n = 7
        for i in range(n + 1):
            t = i / float(n)
            gx = x - s * 0.6 + t * s * 1.2
            top = y + s * 0.2 + math.sin(t * math.pi) * s * 0.16
            grin.append((gx, top - (s * 0.1 if i % 2 else 0.0)))
        grin.append((x + s * 0.66, y + s * 0.12))
        for i in range(n, -1, -1):
            t = i / float(n)
            gx = x - s * 0.6 + t * s * 1.2
            grin.append((gx, y + s * 0.3 + math.sin(t * math.pi) * s * 0.3 + (s * 0.08 if i % 2 else 0.0)))
        _cut(d, g, Poly(grin), hot)
    elif kind == 1:   # round eyes, startled, a little O of a mouth
        for side in (-1, 1):
            _cut(d, g, Ell(x + side * s * 0.36, y - s * 0.2, s * 0.17, s * 0.2), hot)
        _cut(d, g, Ell(x, y + s * 0.3, s * 0.16, s * 0.2), hot)
    else:             # half-moon eyes, smiling, a grin with one tooth
        for side in (-1, 1):
            ex = x + side * s * 0.36
            _cut(d, g, Poly(arc_pts(ex, y - s * 0.1, s * 0.2, s * 0.2, 180, 360, 8)), hot)
        _cut(d, g, Poly(arc_pts(x, y + s * 0.14, s * 0.5, s * 0.36, 0, 180, 12) + [(x + s * 0.1, y + s * 0.14), (x + s * 0.06, y + s * 0.26),
                                                                                    (x - s * 0.06, y + s * 0.26), (x - s * 0.1, y + s * 0.14)]), hot)


def _stem(d, x, y, h, lean=1.0, w=9.0):
    """A pumpkin's stem from its top at (x, y), `h` tall, bent over, its end cut."""
    pts = [(x - lean * 2, y + 2), (x + lean * 2, y - h * 0.45), (x + lean * 8, y - h * 0.85), (x + lean * 15, y - h)]
    cel(d, Limb(pts, [w, w * 0.85, w * 0.7, w * 0.6], cap=True, cap0=True), STEM, sh=(w * 0.35, 0.0), tone=STEM_DARK, lw=1.3)
    ex, ey = pts[-1]
    cel(d, Ell(ex + lean * 1.5, ey, w * 0.62, w * 0.38), lit(STEM, 0.6), sh=None, lw=1.0, line_color=ink(STEM))


def _leaf(d, x, y, r, ang):
    """A pumpkin leaf lying on the ground at (x, y): five-lobed, `r` across, turned `ang` degrees."""
    pts = []
    for i in range(10):
        a = math.radians(ang + i * 36)
        rr = r * (1.0 if i % 2 == 0 else 0.62)
        pts.append((x + rr * math.cos(a), y + rr * 0.5 * math.sin(a)))
    cel(d, Poly(pts), LEAF, sh=(r * 0.12, r * 0.06), tone=LEAF_DARK, lw=1.1)
    for i in range(0, 10, 2):
        a = math.radians(ang + i * 36)
        d.line([(x, y), (x + r * 0.8 * math.cos(a), y + r * 0.4 * math.sin(a))], fill=LEAF_DARK, width=0.9)


def _crow(d, x, y, s=1.0, face=1, g=None):
    """A crow perched at (x, y) (its feet), `s` its size, facing right (`face` 1) or left (-1)."""
    f = face
    body = Poly([(x - f * 9 * s, y - 5 * s), (x - f * 3 * s, y - 13 * s), (x + f * 6 * s, y - 14 * s), (x + f * 10 * s, y - 9 * s),
                 (x + f * 7 * s, y - 3 * s), (x - f * 2 * s, y - 1 * s)])
    tail = Poly([(x - f * 8 * s, y - 6 * s), (x - f * 19 * s, y + 1 * s), (x - f * 17 * s, y + 4 * s), (x - f * 6 * s, y - 2 * s)])
    cel(d, tail, CROW, sh=None, lw=1.0, line_color=(20, 18, 28))
    cel(d, body, CROW, sh=(0.0, -2.0 * s), tone=CROW_LIT, lw=1.1, line_color=(20, 18, 28))
    hx, hy = x + f * 9 * s, y - 15 * s
    cel(d, Ell(hx, hy, 5 * s, 4.6 * s), CROW, sh=None, lw=1.0, line_color=(20, 18, 28))
    cel(d, Poly([(hx + f * 4 * s, hy - 1.4 * s), (hx + f * 11 * s, hy + 1 * s), (hx + f * 4 * s, hy + 2 * s)]), (70, 66, 74), sh=None, lw=0.8,
        line_color=(20, 18, 28))
    Ell(hx + f * 1.6 * s, hy - 1.0 * s, 1.3 * s, 1.3 * s).draw(d, fill=(236, 222, 160))
    d.line([(x - 1, y - 1), (x - 1, y + 2)], fill=(40, 36, 30), width=1.0)
    d.line([(x + 3, y - 1), (x + 3, y + 2)], fill=(40, 36, 30), width=1.0)
    if g is not None:
        glow_dot(g, hx + f * 1.6 * s, hy - 1.0 * s, 3.2 * s, (255, 210, 120))


# -- Old Jack ---------------------------------------------------------------------------------------------

JACK_C = (-2.5, -2.5)          # its middle, from its anchor (the nearest cell of its round foot)
JACK_R = 3.3                   # the round of cells it stands on


@landmark("old_jack", size=(340, 300), anchor=(170, 270), cells=_disc_cells(JACK_C[0], JACK_C[1], JACK_R),
          glow=dict(period=1400, lo=0.45, hi=1.0),
          lights=[dict(x=0, y=-110, w=360, rgb=(1.0, 0.62, 0.2), a=0.75, mode="flicker"),
                  dict(x=0, y=-30, w=240, rgb=(1.0, 0.55, 0.18), a=0.45, mode="flicker")],
          emit=[dict(x=4, y=-228, sx=10, sy=6, kind="embers", rate=1, rgb=(1.0, 0.6, 0.25))])
def old_jack(d, g, m):
    """Old Jack: a pumpkin the size of a house carved with a sly face, a candle inside it, its light coming and going
    through its eyes, its nose and its jagged grin (on its glow, added: it is dusk); its lid cut round its stem, its
    leaves and vines spread round its foot, two crows perched on it."""
    cx, cy = m.at(*JACK_C)
    pool(d, cx + 18, cy + 6, 150, 50, 66)
    # its vines and leaves round its foot, behind it and beside it
    for (dx, dy, r, a) in ((-118, -8, 26, 10), (112, -6, 24, 40), (-92, 22, 22, 70), (96, 24, 22, 20), (-30, 36, 20, 50), (40, 40, 18, 5)):
        _leaf(d, cx + dx, cy + dy, r, a)
    d.line(bez((cx - 140, cy + 2), (cx - 60, cy + 40), (cx + 10, cy + 34), 10), fill=LEAF_DARK, width=2.4)
    d.line(bez((cx + 136, cy + 4), (cx + 80, cy + 44), (cx + 20, cy + 40), 10), fill=LEAF_DARK, width=2.4)
    W, H = 258.0, 162.0
    _pumpkin(d, cx, cy + 22, W, H)
    top = cy + 22 - H
    # the lid's cut: a zigzag ring round its stem, the light showing through the crack
    lid = []
    for i in range(17):
        a = math.radians(180 + i * 180 / 16.0)
        r = 1.0 if i % 2 == 0 else 0.86
        lid.append((cx + 52 * r * math.cos(a), top + 26 + 14 * r * math.sin(a)))
    d.line(lid, fill=PUMPKIN_DEEP, width=2.6)
    if g is not None:
        g.line(lid, fill=CANDLE + (220,), width=2.2)
    _stem(d, cx + 2, top + 12, 34, lean=1.0, w=11)
    # a curl of tendril off the stem
    d.line([(cx + 10, top + 4) ] + [(cx + 20 + 10 * math.cos(t * 0.9), top - 6 - 6 * math.sin(t * 0.9) - t * 1.4) for t in range(9)],
           fill=STEM_DARK, width=1.8)
    # its face
    _face(d, g, cx - 4, top + 88, 100, kind=0)
    # the carvers' things, left where they stopped: a ladder leant against his flank, a knife as long as an arm stuck in
    # his lid's cut, and a bucket brimming with his seeds and strings (the sprite quality pass, 2026-12-11)
    WOODL, WOODL_D = (150, 110, 72), (96, 66, 50)
    rails = (((cx - 112, cy + 26), (cx - 76, top + 40)), ((cx - 94, cy + 32), (cx - 58, top + 46)))
    for (a_, b_) in rails:
        stroke(d, [a_, b_], 5.0, ink(WOODL))
        stroke(d, [a_, b_], 3.0, WOODL)
        stroke(d, [(a_[0] - 0.8, a_[1]), (b_[0] - 0.8, b_[1])], 1.0, lit(WOODL, 0.6))
    for i in range(1, 8):
        t = i / 8.0
        p0 = (rails[0][0][0] + (rails[0][1][0] - rails[0][0][0]) * t, rails[0][0][1] + (rails[0][1][1] - rails[0][0][1]) * t)
        p1 = (rails[1][0][0] + (rails[1][1][0] - rails[1][0][0]) * t, rails[1][0][1] + (rails[1][1][1] - rails[1][0][1]) * t)
        stroke(d, [p0, p1], 3.6, ink(WOODL))
        stroke(d, [p0, p1], 2.0, WOODL_D if i % 2 else WOODL)
    kx, ky = cx + 44, top + 30
    cel(d, Poly([(kx, ky), (kx + 3, ky - 4), (kx + 22, ky - 30), (kx + 18, ky - 32)]), (214, 216, 226), sh=(1.0, 0), tone=(150, 150, 170),
        lw=1.0, line_color=(70, 70, 86))
    cel(d, Limb([(kx - 1, ky + 1), (kx - 9, ky + 12)], [3.2, 3.0], cap=True, cap0=True), (90, 58, 40), sh=(1.0, 0), lw=1.0)
    bx, by = cx + 84, cy + 44
    cel(d, Poly([(bx - 13, by - 18), (bx + 13, by - 18), (bx + 10, by), (bx - 10, by)]), (120, 110, 120), sh=(4.0, 0),
        tone=(84, 76, 94), hi=(1.5, 0), hi_tone=(160, 152, 168), lw=1.3)
    for yy in (-13, -5):
        d.line([(bx - 12.4 + (yy + 18) * 0.16, by + yy), (bx + 12.4 - (yy + 18) * 0.16, by + yy)], fill=(70, 64, 80), width=1.2)
    blob(d, [Ell(bx, by - 19, 12.5, 4.6), Ell(bx - 4, by - 22, 6, 4), Ell(bx + 5, by - 21, 5, 3.6)], (236, 140, 50), sh=(1.6, 1.0),
         tone=(196, 96, 34), lw=1.0)
    for (dx, dy) in ((-6, -21), (-1, -23), (4, -20), (8, -22), (-3, -19), (2, -25)):
        cel(d, Ell(bx + dx, by + dy, 1.6, 1.0), (250, 236, 196), sh=None, lw=0.5, line_color=(170, 130, 80))
    d.line([(bx + 9, by - 19), (bx + 15, by - 14), (bx + 14, by - 8)], fill=(236, 140, 50), width=1.6)
    # two crows on it: one on its shoulder, one on its stem
    _crow(d, cx - 76, top + 34, 1.25, face=-1, g=g)
    _crow(d, cx + 20, top - 16, 1.1, face=1, g=g)
    if g is not None:
        glow_dot(g, cx - 4, top + 100, 46, (230, 100, 24))


@landmark("jack_small", size=(80, 84), anchor=(40, 66), cells=rect(1, 1),
          glow=dict(period=1100, lo=0.4, hi=1.0),
          lights=[dict(x=0, y=-18, w=90, rgb=(1.0, 0.6, 0.2), a=0.5, mode="flicker")])
def jack_small(d, g, m):
    """One of the smaller pumpkins round Old Jack, carved and lit, startled."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 2, 26, 9, 66)
    _pumpkin(d, x, y + 4, 52, 40, lobes=5, lw=1.3)
    _stem(d, x + 1, y - 34, 12, lean=-1.0, w=4.5)
    _face(d, g, x, y - 16, 28, kind=1)
    if g is not None:
        glow_dot(g, x, y - 14, 20, (255, 130, 30))


@landmark("jack_grin", size=(86, 90), anchor=(42, 72), cells=rect(1, 1),
          glow=dict(period=1700, lo=0.35, hi=1.0),
          lights=[dict(x=0, y=-20, w=90, rgb=(1.0, 0.6, 0.2), a=0.5, mode="flicker")])
def jack_grin(d, g, m):
    """...another, taller, smiling, a tooth in its grin."""
    x, y = m.at(0, 0)
    pool(d, x + 4, y + 2, 28, 9, 66)
    _pumpkin(d, x, y + 4, 54, 50, col=(222, 124, 36), lobes=5, lw=1.3)
    _stem(d, x - 1, y - 44, 14, lean=1.0, w=4.8)
    _face(d, g, x, y - 20, 30, kind=2)
    if g is not None:
        glow_dot(g, x, y - 18, 22, (255, 130, 30))


@landmark("jack_pair", size=(120, 92), anchor=(62, 72), cells=rect(1, 2))
def jack_pair(d, g, m):
    """...and two not carved yet, a great one and a little one, lying in their leaves."""
    x0, y0 = m.at(0, -1)
    x1, y1 = m.at(0, 0)
    pool(d, (x0 + x1) / 2 + 4, (y0 + y1) / 2 + 3, 44, 12, 62)
    _leaf(d, x0 - 26, y0 + 2, 16, 30)
    _leaf(d, x1 + 22, y1 + 4, 14, 60)
    _pumpkin(d, x0, y0 + 2, 64, 48, lobes=7, lw=1.3)
    _stem(d, x0 + 1, y0 - 42, 13, lean=1.0, w=5.0)
    _pumpkin(d, x1 + 4, y1 + 6, 40, 30, col=(236, 136, 40), lobes=5, lw=1.2)
    _stem(d, x1 + 5, y1 - 21, 9, lean=-1.0, w=3.6)


@landmark("crow_tree", size=(200, 230), anchor=(96, 210), cells=rect(1, 1))
def crow_tree(d, g, m):
    """A dead tree over Old Jack's clearing, bare and crooked, and in it the crows of the russet wood."""
    x, y = m.at(0, 0)
    pool(d, x + 6, y + 2, 30, 10, 70)
    trunk = [(x, y + 2), (x + 3, y - 50), (x - 4, y - 96), (x + 2, y - 140)]

    def trunk_(L):
        cel(L, Limb(trunk, [11, 9, 7, 5], cap=True, cap0=True), BARK, sh=(5.0, 0.0), tone=shade(BARK), hi=(2.0, 0), hi_tone=BARK_LIT,
            line=False)
        for (dx, dy) in ((-14, 4), (14, 3), (-4, 6)):
            stroke(L, [(x, y - 2), (x + dx, y + dy)], 5.0, BARK)
        # the bark's long splits, and a hollow in the trunk with a lit lip
        for (u, v0, v1) in ((-3, -20, -44), (4, -60, -84), (-2, -104, -126)):
            L.line([(x + u, y + v0), (x + u + 1.5, y + (v0 + v1) / 2), (x + u, y + v1)], fill=shade(BARK, 1.3), width=1.2)
        cel(L, Ell(x + 1, y - 66, 4.4, 7), (34, 26, 36), sh=None, line=False)
        L.line(arc_pts(x + 1, y - 66, 4.4, 7, 20, 160, 8), fill=BARK_LIT, width=1.2)
    done(d, trunk_, rim=0, deep=0, lw=1.5, line=ink(BARK))
    branches = (((x + 2, y - 60), (x + 40, y - 92), (x + 70, y - 96)), ((x - 3, y - 84), (x - 44, y - 118), (x - 74, y - 112)),
                ((x - 2, y - 120), (x + 30, y - 160), (x + 60, y - 168)), ((x + 1, y - 134), (x - 22, y - 176), (x - 42, y - 196)),
                ((x + 40, y - 92), (x + 52, y - 120), (x + 48, y - 134)), ((x - 44, y - 118), (x - 58, y - 140), (x - 54, y - 156)))
    for b in branches:
        q = bez(b[0], b[1], b[2], 8)
        cel(d, Limb(q, [5.0, 4.4, 3.8, 3.2, 2.6, 2.2, 1.8, 1.4, 1.0], cap=True, cap0=True), BARK, sh=(1.0, 1.8), tone=shade(BARK),
            hi=(0, 1.0), hi_tone=BARK_LIT, lw=1.2)
        for t in (0.6, 1.0):
            px, py = q[int(t * (len(q) - 1))]
            d.line([(px, py), (px + 8 * (1 if t > 0.8 else -1), py - 10)], fill=BARK, width=1.6)
    # a swing hung from the low branch long ago, one rope rotted through, its seat hanging by the other
    sx_, sy_ = x + 34, y - 88
    d.line([(sx_, sy_), (sx_ + 3, sy_ + 56)], fill=(150, 128, 96), width=1.6)
    d.line([(sx_ + 14, sy_ - 5), (sx_ + 15, sy_ + 14)], fill=(150, 128, 96), width=1.6)
    cel(d, Poly([(sx_ + 1, sy_ + 54), (sx_ + 5, sy_ + 52), (sx_ + 12, sy_ + 70), (sx_ + 8, sy_ + 72)]), (128, 96, 70), sh=(1.0, 0),
        lw=1.0)
    for (px, py, s, f) in ((x + 58, y - 98, 1.0, -1), (x - 60, y - 114, 1.0, 1), (x + 44, y - 165, 0.95, -1), (x - 36, y - 188, 0.9, 1),
                           (x + 20, y - 76, 0.9, 1)):
        _crow(d, px, py, s, face=f, g=g)


# -- The Rose Window --------------------------------------------------------------------------------------

ABBEY_LIT = (206, 198, 218)     # the abbey's stone, the Hollow's castle stone in the dusk: grey with violet in it
ABBEY = (164, 154, 182)
ABBEY_SHADE = (116, 106, 138)
ABBEY_DEEP = (74, 66, 94)
IVY = (70, 104, 66)
IVY_DARK = (44, 70, 50)
GLASS = ((222, 54, 70), (56, 92, 214), (250, 196, 64), (70, 170, 96), (150, 76, 196))   # red, blue, gold, green, violet
GLASS_LIT = ((255, 120, 120), (120, 160, 255), (255, 236, 140), (130, 236, 150), (210, 140, 255))


def _uv(u, v):
    """Cell (x, y) from (u, v): `u` = x - y across the screen (two to a cell's width), `v` = x + y down it."""
    return ((u + v) // 2, (v - u) // 2)


def _band_cells(u0, u1, v0, v1):
    return [_uv(u, v) for v in range(v0, v1 + 1) for u in range(u0, u1 + 1) if (u + v) % 2 == 0]


def _courses(d, shape, x0, x1, z_of, rows, every=22.0, col=ABBEY):
    """Courses of the stone across a face (`shape`, which they are clipped to): `z_of(i)` the screen y of the i-th
    joint, `rows` of them, a joint every `every` units, every other course half a stone along."""
    k = mix(ink(col), col, 0.5)

    def go(l):
        for i in range(rows):
            y = z_of(i)
            l.line([(x0, y), (x1, y)], fill=k, width=0.9)
            yb = z_of(i + 1)
            x = x0 + (every * 0.5 if i % 2 else 0.0)
            while x < x1:
                l.line([(x, y), (x, yb)], fill=k, width=0.8)
                x += every
    clipped(d, shape, go)


def _ivy(d, x, y, h, w, seed):
    """Ivy climbing from the ground at (x, y), `h` up and wandering `w` either way: vines, and small leaves of three
    points along them, dark and lit by turns."""
    for j in range(3):
        pts = []
        n = int(h / 7)
        for i in range(n + 1):
            t = i / float(n)
            pts.append((x + w * 0.5 * math.sin(t * 5.0 + seed + j * 2.1) * t + (j - 1) * 4, y - h * t * (1.0 - 0.18 * j)))
        d.line(pts, fill=(40, 56, 36), width=1.3)
        for i, (px, py) in enumerate(pts[1:]):
            side = 1 if (i + j) % 2 else -1
            r = 4.2 - 1.6 * (i / float(len(pts)))
            lx, ly = px + side * r * 0.9, py - 1
            leaf = Poly([(lx - r, ly), (lx - r * 0.3, ly - r * 0.9), (lx, ly - r * 0.4), (lx + r * 0.3, ly - r * 0.9), (lx + r, ly),
                         (lx, ly + r * 0.8)])
            cel(d, leaf, IVY if (i + j) % 3 else lit(IVY, 0.5), sh=None, lw=0.8, line_color=(30, 48, 36))


ROSE_WALL = (_band_cells(-10, -3, -1, 0) + _band_cells(3, 10, -1, 0)      # the wall either side of its door, two cells thick
             + _band_cells(-11, -9, 1, 1) + _band_cells(9, 11, 1, 1))     # ...and its buttresses' feet, standing out toward us
ROSE_DOOR = _band_cells(-2, 2, -1, 0)
ROSE_R = 58.0          # the rose window's radius, its middle ROSE_Z up
ROSE_Z = 154.0


@landmark("rose_window", size=(470, 380), anchor=(235, 270), cells=ROSE_WALL, under=ROSE_DOOR,
          glow=dict(period=4600, lo=0.55, hi=1.0),
          lights=[dict(x=0, y=-154, w=230, rgb=(0.85, 0.55, 1.0), a=0.45, mode="pulse"),
                  dict(x=-36, y=46, w=170, rgb=(1.0, 0.3, 0.4), a=0.5, mode="pulse"),
                  dict(x=40, y=50, w=170, rgb=(0.35, 0.5, 1.0), a=0.5, mode="pulse"),
                  dict(x=0, y=76, w=170, rgb=(1.0, 0.82, 0.3), a=0.45, mode="pulse"),
                  dict(x=0, y=22, w=120, rgb=(0.5, 1.0, 0.6), a=0.3, mode="pulse")],
          emit=[dict(x=0, y=-150, sx=60, sy=60, kind="motes", rate=2, rgb=(1.0, 0.85, 0.6)),
                dict(x=40, y=-220, sx=120, sy=10, kind="petals", rate=2, rgb=(0.86, 0.36, 0.16))])
def rose_window(d, g, m):
    """The Rose Window: the west wall of a ruined abbey standing alone at the head of its nave, front on: a gable of
    grey stone, its right shoulder broken away, buttresses stepped at its corners, ivy up its left side; a pointed
    doorway through its foot, and over it the great rose, still glazed, its glass red and blue and gold and green
    in tracery of stone, lit from behind by the dusk (on its glow, added); and on the nave's floor in front of it,
    the rose's colours, thrown there through the glass."""
    ox, oy = m.at(0, 0)
    fv = 0.6           # the wall's front face, in v

    def P(u, z, v=fv):
        return (ox + u * HW, oy + v * HH - z)

    pool(d, ox + 30, oy + 10, 200, 26, 54)
    # the wall: its face, the gable over it, the right shoulder broken away, the doorway through its foot
    eave = 150.0
    apex = 252.0
    outline = [P(-9.4, 0), P(-9.4, eave), P(-8.6, eave + 6), P(0.0, apex), P(1.2, apex - 14), P(2.0, apex - 30), P(3.4, apex - 40),
               P(4.0, apex - 64), P(5.4, apex - 70), P(6.2, eave + 18), P(7.6, eave + 6), P(8.4, eave - 18), P(9.4, eave - 22), P(9.4, 0)]
    wall = Poly(outline)
    door = Poly([P(-1.45, 0), P(-1.45, 54)] + [P(-1.45 + 1.45 * (1 - math.cos(math.radians(a))), 54 + 38 * math.sin(math.radians(a)))
                                              for a in range(0, 91, 10)]
                + [P(1.45 - 1.45 * (1 - math.cos(math.radians(a))), 54 + 38 * math.sin(math.radians(a))) for a in range(90, -1, -10)]
                + [P(1.45, 54), P(1.45, 0)])
    face = d.sub()
    wall.draw(face, fill=ABBEY)
    # the wall's thickness seen along its broken top: the top of its stones, lit
    top = d.sub()
    Poly([p for p in outline[3:13]] + [(x, y - 16) for (x, y) in outline[12:2:-1]]).draw(top, fill=ABBEY_LIT)
    door.draw(face, fill=(0, 0, 0, 0))
    # light and shade on the face: lighter toward its left, a band of shade down its right
    def tone(l):
        Poly([P(5.6, 0), P(9.4, 0), P(9.4, 260), P(5.6, 260)]).draw(l, fill=ABBEY_SHADE + (255,))
        Poly([P(-9.4, 0), P(-7.6, 0), P(-7.6, 260), P(-9.4, 260)]).draw(l, fill=ABBEY_LIT + (200,))
    mask = d.sub()
    wall.draw(mask, fill=(255, 255, 255))
    door.draw(mask, fill=(0, 0, 0, 0))
    layer = d.sub()
    tone(layer)
    face.merge(layer, clip=mask)
    lines = d.sub()
    _courses(lines, wall, ox - 200, ox + 200, lambda i: oy + fv * HH - i * 13.0, 22, every=24.0)
    # each course's stones lit along their top edge, the joints under them dark: masonry that reads from a screen away
    # (the sprite quality pass, 2026-12-11); the wall damp and dark along its foot, moss in streaks under the rose
    for i in range(1, 22):
        y_ = oy + fv * HH - i * 13.0
        lines.line([(ox - 200, y_ + 1.4), (ox + 200, y_ + 1.4)], fill=ABBEY_LIT + (150,), width=1.4)
        lines.line([(ox - 200, y_ - 0.4), (ox + 200, y_ - 0.4)], fill=ABBEY_DEEP + (160,), width=1.0)
    Poly([P(-9.6, 0), P(9.6, 0), P(9.6, 18), P(4, 22), P(-3, 16), P(-9.6, 21)]).draw(lines, fill=ABBEY_DEEP + (110,))
    for (u, ln) in ((-1.6, 40), (-0.4, 58), (0.8, 46), (1.9, 30)):
        x_, y_ = P(u, ROSE_Z - ROSE_R - 10)
        lines.line([(x_, y_), (x_ + 1, y_ + ln * 0.5), (x_, y_ + ln)], fill=(88, 112, 80, 200), width=3.0)
    face.merge(lines, clip=mask)
    d.merge(top)
    d.merge(face)
    wall.draw(d, fill=None, outline=ABBEY_DEEP, width=1.6)
    # the doorway's orders: two arches of moulding round it, the inner dark, its jambs
    for (k, col) in ((1.3, ABBEY_LIT), (1.0, ABBEY_SHADE)):
        pts = ([P(-1.45 * k, 0), P(-1.45 * k, 54)] + [P(-1.45 * k + 1.45 * k * (1 - math.cos(math.radians(a))), 54 + 38 * k * math.sin(math.radians(a)))
                                                      for a in range(0, 91, 10)]
               + [P(1.45 * k - 1.45 * k * (1 - math.cos(math.radians(a))), 54 + 38 * k * math.sin(math.radians(a))) for a in range(90, -1, -10)]
               + [P(1.45 * k, 54), P(1.45 * k, 0)])
        d.line(pts, fill=col, width=4.0 if k > 1.1 else 2.4)
        d.line(pts, fill=ABBEY_DEEP, width=0.9)
    # buttresses: stepped piers at its corners, standing out toward us
    for side in (-1, 1):
        u0, u1 = side * 9.0, side * 10.6
        lo, hi = min(u0, u1), max(u0, u1)
        for (z0, z1, inset) in ((0, 70, 0.0), (70, 128, 0.3), (128, 168, 0.6)):
            fr = Poly([P(lo + inset * (1 if side < 0 else 0), z0, fv + 1.4 - inset), P(hi - inset * (1 if side > 0 else 0), z0, fv + 1.4 - inset),
                       P(hi - inset * (1 if side > 0 else 0), z1, fv + 1.4 - inset), P(lo + inset * (1 if side < 0 else 0), z1, fv + 1.4 - inset)])
            cel(d, fr, ABBEY if side < 0 else ABBEY_SHADE, sh=None, lw=1.3, line_color=ABBEY_DEEP)
            cap = Poly([P(lo + inset * (1 if side < 0 else 0), z1, fv + 1.4 - inset), P(hi - inset * (1 if side > 0 else 0), z1, fv + 1.4 - inset),
                        P(hi - inset * (1 if side > 0 else 0), z1 + 6, fv - 0.2), P(lo + inset * (1 if side < 0 else 0), z1 + 6, fv - 0.2)])
            cel(d, cap, ABBEY_LIT, sh=None, lw=1.1, line_color=ABBEY_DEEP)
    # the rose: a ring of stone, its glass in petals and foils, tracery over it
    rx, ry = P(0, ROSE_Z)
    R = ROSE_R
    # its recess, splayed in three orders, each a ring lit on its lower right (the light falls into it from the upper
    # left) and in shade on its upper left; voussoirs round the outermost
    for (k, col) in ((R + 20, ABBEY), (R + 13, ABBEY_SHADE), (R + 7, ABBEY)):
        cel(d, Ell(rx, ry, k, k), col, sh=(-k * 0.08, -k * 0.08), tone=shade(col, 0.9), lw=1.5, line_color=ABBEY_DEEP)
        L_ = d.sub()
        Ell(rx, ry, k, k).draw(L_, fill=lit(col, 0.6))
        Ell(rx - 2.4, ry - 2.4, k, k).draw(L_, fill=(0, 0, 0, 0))
        d.merge(L_)
    for i in range(24):
        a_ = math.radians(i * 15)
        d.line([(rx + (R + 13) * math.cos(a_), ry + (R + 13) * math.sin(a_)), (rx + (R + 20) * math.cos(a_), ry + (R + 20) * math.sin(a_))],
               fill=ABBEY_DEEP, width=1.0)
    Ell(rx, ry, R + 20, R + 20).draw(d, fill=None, outline=ABBEY_DEEP, width=1.8)
    Ell(rx, ry, R, R).draw(d, fill=(40, 30, 60))
    panes = []
    for i in range(12):
        a0 = math.radians(i * 30 - 90 - 13)
        a1 = math.radians(i * 30 - 90 + 13)
        am = math.radians(i * 30 - 90)
        r0, r1 = R * 0.3, R * 0.78
        petal = Poly([(rx + r0 * math.cos(am), ry + r0 * math.sin(am))] + [(rx + r1 * math.cos(a), ry + r1 * math.sin(a)) for a in
                                                                       [a0 + (a1 - a0) * t / 6.0 for t in range(7)]])
        panes.append((petal, i % 5))
        foil = Ell(rx + R * 0.89 * math.cos(am + math.radians(15)), ry + R * 0.89 * math.sin(am + math.radians(15)), R * 0.09, R * 0.09)
        panes.append((foil, (i + 2) % 5))
    panes.append((Ell(rx, ry, R * 0.22, R * 0.22), 2))
    for (shape, c) in panes:
        shape.draw(d, fill=mix(GLASS[c], (40, 30, 60), 0.35), outline=ABBEY_LIT, width=2.2)
    for i in range(12):
        am = math.radians(i * 30 - 90 + 15)
        d.line([(rx + R * 0.24 * math.cos(am), ry + R * 0.24 * math.sin(am)), (rx + R * math.cos(am), ry + R * math.sin(am))], fill=ABBEY_LIT,
               width=2.0)
    Ell(rx, ry, R, R).draw(d, fill=None, outline=ABBEY_DEEP, width=1.4)
    # a niche in the gable over it, a cross of stone on what is left of its apex
    nx, ny = P(0, 222)
    Poly([(nx - 7, ny + 10), (nx - 7, ny - 4), (nx, ny - 12), (nx + 7, ny - 4), (nx + 7, ny + 10)]).draw(d, fill=ABBEY_DEEP, outline=ABBEY_DEEP, width=1)
    # ...a saint in it, worn faceless, hands together
    cel(d, Poly([(nx - 4, ny + 10), (nx - 3, ny - 1), (nx + 3, ny - 1), (nx + 4, ny + 10)]), ABBEY_LIT, sh=(1.4, 0), tone=ABBEY, lw=0.8,
        line_color=ABBEY_DEEP)
    cel(d, Ell(nx, ny - 4, 2.6, 2.8), ABBEY_LIT, sh=(0.8, 0), tone=ABBEY, lw=0.8, line_color=ABBEY_DEEP)
    d.line(arc_pts(nx, ny - 4, 3.6, 3.6, 200, 340, 6), fill=(236, 210, 120), width=1.0)
    cx_, cy_ = P(-0.6, apex - 4)
    stroke(d, [(cx_, cy_), (cx_, cy_ - 26)], 5.0, ABBEY_DEEP)
    stroke(d, [(cx_, cy_), (cx_, cy_ - 26)], 3.0, ABBEY_LIT)
    stroke(d, [(cx_ - 8, cy_ - 18), (cx_ + 8, cy_ - 18)], 5.0, ABBEY_DEEP)
    stroke(d, [(cx_ - 8, cy_ - 18), (cx_ + 8, cy_ - 18)], 3.0, ABBEY_LIT)
    # ivy up its left side and over the buttress there; cracks
    _ivy(d, ox - 9.6 * HW, oy + 8, 150, 40, 3.0)
    _ivy(d, ox - 6.0 * HW, oy + 6, 64, 22, 5.0)
    # candles left burning at the door's foot, and a wreath of autumn leaves hung on its jamb
    for (u, h) in ((-2.0, 9), (-2.35, 6), (2.0, 7), (2.3, 10), (1.75, 5)):
        x_, y_ = P(u, 0, fv + 0.5)
        cel(d, Poly([(x_ - 1.6, y_), (x_ + 1.6, y_), (x_ + 1.6, y_ - h), (x_ - 1.6, y_ - h)]), (244, 236, 214), sh=(0.8, 0), lw=0.8)
        cel(d, Poly([(x_, y_ - h - 6), (x_ + 1.8, y_ - h - 1.5), (x_, y_ - h), (x_ - 1.8, y_ - h - 1.5)]), (255, 210, 100), sh=None, lw=0.5,
            line_color=(200, 110, 40))
        if g is not None:
            glow_dot(g, x_, y_ - h - 3, 8, (255, 180, 80))
    wx_, wy_ = P(-1.95, 44)
    for k_ in range(12):
        a_ = math.radians(k_ * 30)
        cel(d, Ell(wx_ + 6 * math.cos(a_), wy_ + 6 * math.sin(a_), 2.6, 2.0), ((200, 80, 40), (220, 150, 50), (150, 60, 40))[k_ % 3],
            sh=None, lw=0.6)
    # crows on its broken shoulder
    for (u, z, f) in ((3.0, 207, 1), (4.7, 186, -1)):
        x_, y_ = P(u, z)
        _crow(d, x_, y_, 0.8, face=f)
    k = ABBEY_DEEP
    for (u, z, dx) in ((4.6, 120, 1), (-5.2, 90, -1), (6.6, 40, 1)):
        x_, y_ = P(u, z)
        d.line([(x_, y_), (x_ + 4 * dx, y_ + 7), (x_ + dx, y_ + 13), (x_ + 5 * dx, y_ + 21)], fill=k, width=1.0)
    # lit: the glass, the sky behind it coming through; its colours thrown on the floor in front of the door
    if g is not None:
        for (shape, c) in panes:
            over(g, shape, GLASS_LIT[c] + (235,))
        glow_dot(g, rx, ry, R * 1.3, (210, 150, 255))
        over(g, Ell(rx, ry, R * 0.12, R * 0.12), (255, 255, 240, 255))
        # through the door, the dusk
        over(g, door, (255, 170, 110, 160))
        # the rose's colours on the floor: its petals stretched toward us along the nave
        fx, fy = ox, oy + 56
        for i in range(12):
            am = math.radians(i * 30 - 90)
            c = GLASS_LIT[i % 5]
            px_, py_ = fx + 74 * math.cos(am), fy + 30 * math.sin(am)
            over(g, Ell(px_, py_, 24, 10), c + (90,))
        over(g, Ell(fx, fy, 30, 12), GLASS_LIT[2] + (110,))


def _pointed(P, half, z0, c, n=14):
    """A pointed arch's curve over a way, as the masons strike it: from its springing at u = -half (at `z0`) up to
    its point and down to u = half, each half an arc of a circle struck from a centre `c` cells inside the far half
    (c over the half-span: 0 is a round arch). Returns its points, left to right."""
    r = (half + c) * HW
    cx = c * HW
    top = math.acos(cx / r)
    left = []
    for i in range(n + 1):
        th = top * i / float(n)
        x, z = cx - r * math.cos(th), r * math.sin(th)
        left.append((x / HW, z0 + z))
    right = [(-u, z) for (u, z) in left[::-1]]
    return [P(u, z) for (u, z) in left + right[1:]]


ARCH_FEET = _band_cells(-8, -6, -1, 1) + _band_cells(6, 8, -1, 1)
ARCH_WAY = _band_cells(-5, 5, -1, 1)


# (an arch's `body`, what of it hides whoever is behind it, is a rectangle: from its point down to its feet it took in
# the opening, and the whole arch faded for anyone walking the nave behind it, whom nothing hid. So it is the band over
# the opening's point alone: the arch fades for whoever is behind its point, and someone hidden behind one of its
# piers' tops is not faded for)


def _pier(d, P, u, z1, broken=False):
    """A clustered pier of the nave: three shafts bundled, a capital, standing from the ground to `z1`."""
    w = 1.15
    body = Poly([P(u - w, 0), P(u + w, 0), P(u + w, z1), P(u - w, z1)] if not broken else
                [P(u - w, 0), P(u + w, 0), P(u + w, z1 - 6), P(u + w * 0.3, z1 + 4), P(u - w * 0.4, z1 - 4), P(u - w, z1 + 2)])
    cel(d, body, ABBEY, sh=(13.0, 0.0), tone=ABBEY_SHADE, lw=1.6, line_color=ABBEY_DEEP, hi=(4.0, 0), hi_tone=ABBEY_LIT)
    L_ = d.sub()
    body.draw(L_, fill=ABBEY_DEEP)
    body.shift(-5.0, 0).draw(L_, fill=(0, 0, 0, 0))
    d.merge(L_)
    body.draw(d, fill=None, outline=ABBEY_DEEP, width=1.6)
    # its three shafts, each lit on its left, and the courses of its stones
    for du in (-0.45, 0.45):
        d.line([P(u + du, 4), P(u + du, z1 - (8 if not broken else 14))], fill=ABBEY_DEEP, width=1.3)
        d.line([P(u + du - 0.12, 4), P(u + du - 0.12, z1 - (8 if not broken else 14))], fill=ABBEY_LIT, width=1.0)
    for z in range(22, int(z1) - 8, 16):
        d.line([P(u - w, z), P(u + w, z)], fill=mix(ABBEY_DEEP, ABBEY, 0.4), width=0.9)
    base = Poly([P(u - w - 0.3, 0), P(u + w + 0.3, 0), P(u + w + 0.3, 12), P(u - w - 0.3, 12)])
    cel(d, base, ABBEY_LIT, sh=(3.0, 0.0), tone=ABBEY, lw=1.3, line_color=ABBEY_DEEP)
    if not broken:
        cap = Poly([P(u - w - 0.35, z1), P(u + w + 0.35, z1), P(u + w + 0.15, z1 - 9), P(u - w - 0.15, z1 - 9)])
        cel(d, cap, ABBEY_LIT, sh=(3.0, 0.0), tone=ABBEY, lw=1.3, line_color=ABBEY_DEEP)


@landmark("abbey_arch", size=(400, 300), anchor=(200, 282), cells=ARCH_FEET, under=ARCH_WAY)
def abbey_arch(d, g, m):
    """One of the arches of the abbey's nave, standing over the way with its roof long gone: two clustered piers and
    a pointed arch of two orders of moulding between them, ivy hanging from it, a stone fallen out of it."""
    ox, oy = m.at(0, 0)

    def P(u, z, v=0.3):
        return (ox + u * HW, oy + v * HH - z)

    for u in (-7, 7):
        x_, y_ = P(u, 0, 0)
        pool(d, x_ + 10, y_ + 4, 34, 12, 66)
    spring = 80.0
    for side in (-1, 1):
        _pier(d, P, side * 7.0, spring)
    # the arch: its outer order and inner, a band of voussoirs between them, pointed
    outer = _pointed(P, 8.2, spring, 1.6)
    inner = _pointed(P, 5.9, spring, 2.5)
    band = Poly(outer + inner[::-1])
    # its top, seen over it: the arch's back, lit
    cel(d, Poly(outer + [(x, y - 9) for (x, y) in outer[::-1]]), ABBEY_LIT, sh=None, lw=1.3, line_color=ABBEY_DEEP)
    cel(d, band, ABBEY, sh=(0.0, -6.0), tone=ABBEY_SHADE, lw=1.6, line_color=ABBEY_DEEP)
    # its voussoirs in two tones by turns, the keystone lit, the inner order in shade under the outer
    def vous(l):
        for i in range(28):
            col = ABBEY_LIT if i in (13, 14) else (ABBEY if i % 2 else mix(ABBEY, ABBEY_SHADE, 0.45))
            Poly([outer[i], outer[i + 1], inner[i + 1], inner[i]]).draw(l, fill=col)
        mid = _pointed(P, 7.05, spring, 2.05)
        Poly(mid + inner[::-1]).draw(l, fill=ABBEY_SHADE + (150,))
        l.line(mid, fill=ABBEY_LIT, width=2.2)
    clipped(d, band, vous)
    band.draw(d, fill=None, outline=ABBEY_DEEP, width=1.6)
    # the joints of its voussoirs
    for i in range(1, 28):
        if i == 14:
            continue
        d.line([outer[i], inner[i]], fill=ABBEY_DEEP, width=1.0)
    # moss along its back, and a lantern hung from its keystone on a chain, lit for whoever walks the nave
    for i in range(3, 25, 2):
        x_, y_ = outer[i]
        cel(d, Ell(x_, y_ - 3, 4.4, 2.2), (96, 128, 80), sh=None, lw=0.6, line_color=(56, 80, 56))
    kx, ky = inner[14]
    d.line([(kx, ky), (kx, ky + 22)], fill=(60, 56, 70), width=1.2)
    cel(d, Poly([(kx - 5, ky + 24), (kx + 5, ky + 24), (kx + 6, ky + 34), (kx, ky + 38), (kx - 6, ky + 34)]), (255, 200, 110), sh=None,
        lw=1.2, line_color=(60, 56, 70))
    cel(d, Poly([(kx - 6, ky + 22), (kx + 6, ky + 22), (kx + 4, ky + 25), (kx - 4, ky + 25)]), (60, 56, 70), sh=None, lw=0.8,
        line_color=(40, 36, 50))
    Ell(kx, ky + 30, 2.2, 3.0).draw(d, fill=(255, 250, 220))
    d.line([(kx, ky + 24), (kx, ky + 37)], fill=(60, 56, 70), width=0.8)
    # a stone fallen out of it, the sky through the gap
    gx, gy = outer[18]
    hx, hy = inner[18]
    Poly([(gx - 4, gy + 1), (gx + 5, gy - 3), (hx + 4, hy - 2), (hx - 5, hy + 2)]).draw(d, fill=(0, 0, 0, 0))
    # ivy hanging from it
    _ivy(d, outer[9][0] + 2, outer[9][1] + 40, 40, 12, 7.0)
    _ivy(d, ox + 7.6 * HW, oy + 4, 70, 20, 9.0)


@landmark("abbey_arch_broken", size=(400, 270), anchor=(200, 252), cells=ARCH_FEET, under=ARCH_WAY)
def abbey_arch_broken(d, g, m):
    """...and one broken: its left pier standing with the stump of its arch reaching out over the way and stopping
    short, its right pier snapped off above a person's head, its stones heaped at its foot."""
    ox, oy = m.at(0, 0)

    def P(u, z, v=0.3):
        return (ox + u * HW, oy + v * HH - z)

    for u in (-7, 7):
        x_, y_ = P(u, 0, 0)
        pool(d, x_ + 10, y_ + 4, 34, 12, 66)
    spring = 80.0
    _pier(d, P, -7.0, spring)
    _pier(d, P, 7.0, 58.0, broken=True)
    outer = _pointed(P, 8.2, spring, 1.6)
    inner = _pointed(P, 5.9, spring, 2.5)
    n = 9                      # how much of its left half still stands
    stub = Poly(outer[:n + 1] + [((outer[n][0] + inner[n][0]) / 2 + 6, (outer[n][1] + inner[n][1]) / 2 + 3)] + inner[:n + 1][::-1])
    cel(d, Poly(outer[:n + 1] + [(x, y - 9) for (x, y) in outer[:n + 1][::-1]]), ABBEY_LIT, sh=None, lw=1.3, line_color=ABBEY_DEEP)
    cel(d, stub, ABBEY, sh=(0.0, -6.0), tone=ABBEY_SHADE, lw=1.6, line_color=ABBEY_DEEP)

    def vous(l):
        for i in range(n):
            col = ABBEY if i % 2 else mix(ABBEY, ABBEY_SHADE, 0.45)
            Poly([outer[i], outer[i + 1], inner[i + 1], inner[i]]).draw(l, fill=col)
        mid = _pointed(P, 7.05, spring, 2.05)[:n + 1]
        Poly(mid + inner[:n + 1][::-1]).draw(l, fill=ABBEY_SHADE + (150,))
        l.line(mid, fill=ABBEY_LIT, width=2.2)
        # the break: fresh pale stone
        l.polygon([outer[n], (outer[n][0] + 6, outer[n][1] + 4), inner[n]], fill=ABBEY_LIT)
    clipped(d, stub, vous)
    stub.draw(d, fill=None, outline=ABBEY_DEEP, width=1.6)
    for i in range(1, n):
        d.line([outer[i], inner[i]], fill=ABBEY_DEEP, width=1.0)
    for i in range(2, n, 2):
        x_, y_ = outer[i]
        cel(d, Ell(x_, y_ - 3, 4.4, 2.2), (96, 128, 80), sh=None, lw=0.6, line_color=(56, 80, 56))
    # its fallen stones, heaped at the broken pier's foot (inside the pier's cells)
    for (u, z, r) in ((6.2, 4, 9), (7.8, 6, 8), (7.0, 13, 7), (8.4, 1, 6)):
        x_, y_ = P(u, z, 0.6)
        cel(d, Poly([(x_ - r, y_ + 3), (x_ - r * 0.6, y_ - r * 0.8), (x_ + r * 0.7, y_ - r * 0.7), (x_ + r, y_ + 2), (x_ + r * 0.2, y_ + r * 0.5)]),
            ABBEY, sh=(2.0, 1.0), tone=ABBEY_SHADE, lw=1.2, line_color=ABBEY_DEEP)
    _ivy(d, ox - 7.8 * HW, oy + 4, 96, 22, 11.0)
