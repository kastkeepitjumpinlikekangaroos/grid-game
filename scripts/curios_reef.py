"""The Reef's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have standing
about in them to come upon, each a landmark the world's generator scatters where its land is. The Reef is the sea's floor
at the lowest tide there ever was: what stands about on it is what the sea left behind when it went out, some of it still
going as if the water were there.

- **The smoker**, in the coral forest: a chimney of the sea floor's minerals as tall as a man, crusted orange and white,
  still smoking from its mouth, tube worms in white tubes at its foot with their red plumes out, waving (four frames).
- **The kelp rack**, in the kelp woods: the kelp-cutters' rack of driftwood with the woods' blades hung over its pole to
  dry, swaying in the wind, a basket of them under it and a sickle stuck in the basket.
- **The sandcastle**, on the tide flats: the biggest anybody ever built, towers and a gate and a moat with water in it,
  shells pressed into its walls, a red bucket and a spade by it, its little pennant flapping (four frames).
- **The ship's wheel**, in the wreck field: a helm on its pedestal standing in the silt where its ship went to pieces, a
  plank of her deck still under it, the binnacle beside it, its wheel turning a little in the wind (four frames).
- **The fountain**, in the drowned city: a basin of marble ringed with mosaic, a shell held up in its middle on a fluted
  stem, a stone fish on it, and the sea's water still running out of the fish's mouth into the shell and spilling over
  into the basin (its `emit`).
- **The channel marker**, anywhere: a pile banded red and white with a lamp in a cage on its top, which marked a channel
  for ships when there was water and still blinks for them."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, bez, blob, box, cel, clipped, curio, done,  # noqa: F401
                                glow_dot, ink, light_mass, lit, mask_of, mix, over, pool, rect, shade, stroke, HW, HH)
from landmarks_reef import (BARNACLE, FOAM, FOAM_SHADE, IRON, KELP, KELP_GOLD, MARBLE, MARBLE_DEEP, MARBLE_INK,  # noqa: F401
                            MARBLE_LIT, ORANGE, PINK, PINK_DEEP, PINK_LIT, SEA, SEA_DEEP, SEA_INK, SEA_LIT, TIMBER,
                            TIMBER_DEEP, TIMBER_INK, TIMBER_LIT, TURQ, VIOLET, LIGHT, _h)

CLEAR = (0, 0, 0, 0)
SAND = (236, 214, 160)           # wet sand, the tide flats' (generate_tiles: SAND)
SAND_LIT = (250, 234, 190)
SAND_DEEP = (196, 168, 116)
SAND_INK = (126, 100, 64)
MINERAL = (206, 150, 110)        # a smoker's chimney: iron and sulphur on the sea floor's rock
MINERAL_LIT = (236, 196, 150)
MINERAL_DEEP = (140, 96, 84)
MINERAL_INK = (78, 52, 52)
TUBE = (244, 240, 226)
PLUME = (226, 50, 62)
PLUME_DEEP = (160, 30, 50)
DRIFT = (182, 166, 140)          # driftwood
DRIFT_LIT = (214, 202, 180)
DRIFT_DEEP = (130, 116, 98)
DRIFT_INK = (78, 68, 60)
WICKER = (196, 150, 86)
WICKER_DEEP = (146, 104, 56)
BRASS = (212, 170, 80)
BRASS_LIT = (246, 214, 130)
BRASS_DEEP = (150, 110, 46)
BRASS_INK = (92, 62, 30)
BUCKET = (226, 64, 58)
MARKER_RED = (214, 58, 52)
MARKER_WHITE = (240, 236, 226)
LAMP = (255, 214, 130)
LAMP_HOT = (255, 248, 220)


def _rock(d, x, y, rx, h, col, seed=0.0, lw=1.2):
    """A lump at picture point (x, y), `rx` across and `h` tall, lit on its left."""
    k = 0.15 * _h(seed, 1.7)
    pts = [(x - rx, y), (x - rx * 0.95, y - h * 0.45), (x - rx * 0.62, y - h * (0.92 + k)), (x - rx * 0.1, y - h),
           (x + rx * 0.5, y - h * (0.9 - k)), (x + rx * 0.92, y - h * 0.5), (x + rx, y)]
    cel(d, Poly(pts), col, sh=(rx * 0.4, 0.0), tone=shade(col, 0.7), hi=(rx * 0.14, h * 0.1), hi_tone=lit(col, 0.5), lw=lw,
        line_color=ink(col))


# -- The smoker ------------------------------------------------------------------------------------------------------

@curio("reef_smoker", size=(96, 140), anchor=(54, 124), cells=rect(2, 2), lands=("coral",), many=5, frames=4, fps=3,
       emit=[dict(x=-4, y=-112, sx=3, sy=2, kind="mist", rate=1.6, rgb=(0.52, 0.5, 0.56))],
       lights=[dict(x=-4, y=-6, w=50, rgb=(1.0, 0.6, 0.3), a=0.12, mode="flicker")])
def reef_smoker(d, g, m):
    """A smoker of the deep sea floor left standing in the coral forest: a chimney of minerals as tall as a man, knobbly,
    crusted orange and white, a glow of heat in its mouth and smoke going up from it; tube worms at its foot in white
    tubes, their red plumes out and waving (four frames), a crust of white on the rock round them."""
    ox, oy = m.at(-0.5, -0.5)
    pool(d, ox, oy + 2, 34, 12, 70)
    # the chimney: a knobbly cone, its knobs lit on their left
    top = oy - 104.0

    def chimney(L):
        pts = []
        for j in range(15):
            t = j / 14.0
            r = 22.0 - 15.0 * t + 3.0 * math.sin(t * 17.0)
            pts.append((ox - 4.0 * t + r, oy - 104.0 * t))
        for j in range(14, -1, -1):
            t = j / 14.0
            r = 22.0 - 15.0 * t + 3.0 * math.sin(t * 13.0 + 1.0)
            pts.append((ox - 4.0 * t - r, oy - 104.0 * t))
        body = Poly(pts)
        body.draw(L, fill=MINERAL)
        for j in range(7):
            t = 0.12 + j * 0.12
            cx = ox - 4.0 * t + (6.0 if j % 2 else -6.0)
            cy = oy - 104.0 * t
            Ell(cx, cy, 7.0 - 4.0 * t, 4.4 - 2.4 * t).draw(L, fill=MINERAL_LIT if j % 2 == 0 else MINERAL_DEEP)
        # crusts of white and rust down it
        for (t, col) in ((0.3, (240, 236, 226)), (0.55, (186, 90, 60)), (0.78, (240, 236, 226))):
            r = 22.0 - 15.0 * t
            Ell(ox - 4.0 * t - r * 0.3, oy - 104.0 * t, r * 0.5, 3.0).draw(L, fill=col)
        M = L.sub()
        body.draw(M, fill=(255, 255, 255))
        band(L, M, (0.8, 0.2), 6.0, MINERAL_DEEP + (255,))
        band(L, M, LIGHT, 2.0, MINERAL_LIT + (255,))
    done(d, chimney, rim=0, deep=0, lw=1.4, line=MINERAL_INK)
    # its mouth, a glow of heat in it
    Ell(ox - 4.0, top, 7.0, 3.2).draw(d, fill=(60, 36, 40), outline=MINERAL_INK, width=1.0)
    Ell(ox - 4.0, top + 0.4, 4.0, 1.6).draw(d, fill=(255, 150, 70))
    # the tube worms at its foot, their plumes waving
    sway = math.sin(m.phase * 2 * math.pi)
    for (j, (dx, h)) in enumerate(((-26.0, 22.0), (-18.0, 30.0), (14.0, 26.0), (22.0, 18.0), (-8.0, 16.0), (28.0, 12.0))):
        bx, by = ox + dx, oy + 4.0 - abs(dx) * 0.12
        tx, ty = bx + sway * 1.5 * (1 if j % 2 else -1), by - h
        stroke(d, [(bx, by), (tx, ty)], 5.0, ink(TUBE))
        stroke(d, [(bx, by), (tx, ty)], 3.4, TUBE)
        open_ = 0.75 + 0.25 * math.sin(m.phase * 2 * math.pi + j * 1.7)
        for k in range(5):
            a = math.radians(-90 + (k - 2) * 26.0 * open_ + sway * 8.0)
            px, py = tx + 9.0 * open_ * math.cos(a), ty + 9.0 * open_ * math.sin(a)
            stroke(d, [(tx, ty), (px, py)], 2.6, PLUME_DEEP)
            stroke(d, [(tx, ty), (px, py)], 1.4, PLUME)


# -- The kelp rack ---------------------------------------------------------------------------------------------------

@curio("reef_kelprack", size=(140, 122), anchor=(86, 108), cells=rect(3, 1), lands=("kelp",), many=5, sway=3.0)
def reef_kelprack(d, g, m):
    """The kelp-cutters' drying rack: two crossed legs of driftwood at each end of a pole along x, the woods' blades hung
    over it to dry in long brown-green and gold ribbons, a wicker basket of cut kelp under it and a sickle stuck in the
    basket's rim."""
    a0 = m.at(0, 0)
    a1 = m.at(-2, 0)
    pool(d, (a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2 + 2, 60, 14, 70)
    h = 66.0

    def legs(x, y):
        for (dx, dy) in ((-10.0, 4.0), (10.0, -4.0)):
            stroke(d, [(x + dx, y + dy), (x - dx * 0.2, y - h - dy * 0.2)], 4.8, DRIFT_INK)
            stroke(d, [(x + dx, y + dy), (x - dx * 0.2, y - h - dy * 0.2)], 3.2, DRIFT)
    legs(*a1)
    # the pole along the top
    p0, p1 = (a1[0], a1[1] - h + 4), (a0[0], a0[1] - h + 4)
    stroke(d, [p0, p1], 5.2, DRIFT_INK)
    stroke(d, [p0, p1], 3.6, DRIFT)
    stroke(d, [(p0[0], p0[1] - 0.8), (p1[0], p1[1] - 0.8)], 1.0, DRIFT_LIT)
    # the blades hung over it, a front fall and a back one each
    for j in range(9):
        t = 0.06 + 0.88 * j / 8.0
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        ln = 34.0 + 14.0 * _h(j, 2.2)
        col = KELP if j % 3 else KELP_GOLD
        w = 4.6 + 1.4 * _h(j, 4.4)
        for side in (-1, 1):
            pts = [(x, y), (x + side * 2.0, y + ln * 0.35), (x + side * 1.0 + 2.0 * math.sin(j), y + ln * 0.7), (x + side * 3.0, y + ln)]
            blade = Poly([(px - w / 2, py) for (px, py) in pts] + [(px + w / 2, py) for (px, py) in reversed(pts)])
            cel(d, blade, col if side > 0 else shade(col, 0.6), sh=(w * 0.3, 0.0), tone=shade(col, 0.7), lw=0.9, line_color=ink(col))
            # its bladders
            if side > 0 and j % 2 == 0:
                Ell(x + 3.0, y + ln * 0.5, 2.2, 2.6).draw(d, fill=KELP_GOLD, outline=ink(KELP), width=0.6)
    legs(*a0)
    # the basket of cut kelp under it, a sickle in its rim
    bx, by = (a0[0] + a1[0]) / 2 + 6, (a0[1] + a1[1]) / 2 + 2
    basket = Poly([(bx - 18, by - 22), (bx + 18, by - 22), (bx + 14, by), (bx - 14, by)])
    cel(d, Ell(bx, by - 24, 18, 6), mix(KELP, KELP_GOLD, 0.4), sh=(2.0, 1.0), tone=KELP, lw=1.0, line_color=ink(KELP))
    cel(d, basket, WICKER, sh=(6.0, 0.0), tone=WICKER_DEEP, lw=1.2, line_color=ink(WICKER))
    for k in range(4):
        y = by - 4 - 5 * k
        d.line([(bx - 15 + k * 0.6, y), (bx + 15 - k * 0.6, y)], fill=WICKER_DEEP, width=0.8)
    stroke(d, [(bx + 10, by - 22), (bx + 16, by - 36)], 2.4, TIMBER_INK)
    stroke(d, [(bx + 10, by - 22), (bx + 16, by - 36)], 1.4, TIMBER_LIT)
    d.line(arc_pts(bx + 22, by - 38, 7.0, 5.0, 180, 340, 10), fill=(196, 200, 210), width=1.6)


# -- The sandcastle --------------------------------------------------------------------------------------------------

@curio("reef_sandcastle", size=(116, 136), anchor=(62, 120), cells=rect(2, 2), lands=("flats",), many=5, frames=4, fps=5)
def reef_sandcastle(d, g, m):
    """The biggest sandcastle anybody ever built, out on the tide flats: a mound of wet sand walled round with a gate,
    three towers with crenels on their tops, the middle one tallest with a little pennant of red and white on a stick
    flapping in the wind (four frames), shells pressed into its walls, a moat round its foot with the sea's water still in
    it; a red bucket on its side and a spade stuck in the sand by it."""
    ox, oy = m.at(-0.5, -0.5)
    # the moat, its water
    cel(d, Ell(ox, oy + 2, 44, 20), SAND_DEEP, sh=None, lw=1.0, line_color=SAND_INK)
    cel(d, Ell(ox, oy + 2, 40, 17), SEA, sh=(0.0, 3.0), tone=SEA_LIT, lw=0.8, line_color=SEA_INK)
    # the mound and its wall
    mound = Poly(arc_pts(ox, oy, 32, 14, 0, 180, 16) + arc_pts(ox, oy - 26, 30, 12, 180, 360, 16))
    cel(d, mound, SAND, sh=(9.0, 0.0), tone=SAND_DEEP, hi=(3.0, 2.0), hi_tone=SAND_LIT, lw=1.3, line_color=SAND_INK)
    # the gate in the wall's front
    cel(d, Poly([(ox - 6, oy + 12), (ox - 6, oy + 2), (ox, oy - 3), (ox + 6, oy + 2), (ox + 6, oy + 12)]), SAND_INK, sh=None, line=False)

    def tower(x, y, r, h):
        body = Poly(arc_pts(x, y, r, r * 0.5, 0, 180, 10) + arc_pts(x, y - h, r, r * 0.5, 180, 360, 10))
        cel(d, body, SAND, sh=(r * 0.6, 0.0), tone=SAND_DEEP, hi=(r * 0.2, 0.0), hi_tone=SAND_LIT, lw=1.2, line_color=SAND_INK)
        cel(d, Ell(x, y - h, r, r * 0.5), SAND_LIT, sh=None, lw=1.0, line_color=SAND_INK)
        # crenels round its top
        for k in range(5):
            a = math.radians(20 + k * 35)
            cx, cy = x + r * 0.9 * math.cos(a), y - h + r * 0.45 * math.sin(a)
            cel(d, Poly([(cx - 2.6, cy), (cx - 2.6, cy - 5), (cx + 2.6, cy - 5), (cx + 2.6, cy)]), SAND, sh=(1.2, 0.0),
                tone=SAND_DEEP, lw=0.8, line_color=SAND_INK)
        # a shell pressed into it
        sx, sy = x - r * 0.2, y - h * 0.45
        cel(d, Poly([(sx - 3.4, sy + 1.6), (sx, sy - 3.4), (sx + 3.4, sy + 1.6)]), PINK_LIT, sh=(0.8, 0.0), tone=PINK, lw=0.7,
            line_color=PINK_DEEP)
    tower(ox - 22, oy - 18, 9.0, 24.0)
    tower(ox + 22, oy - 18, 9.0, 22.0)
    tower(ox, oy - 30, 11.0, 40.0)
    # the pennant on its stick, flapping
    sx, sy = ox + 1, oy - 30 - 40 - 2
    stroke(d, [(sx, sy), (sx, sy - 22)], 1.4, TIMBER_INK)
    ph = m.phase * 2 * math.pi
    pts = []
    for k in range(7):
        t = k / 6.0
        pts.append((sx + 16.0 * t, sy - 21.0 + 4.0 * t + 2.2 * math.sin(ph + t * 4.0) * t))
    low = [(x, y + 6.0 - 4.0 * (x - sx) / 16.0) for (x, y) in pts]
    flag = Poly(pts + list(reversed(low)))
    cel(d, flag, (250, 246, 240), sh=None, lw=0.9, line_color=(120, 40, 40),
        regions=[(Poly(pts[:3] + list(reversed(low[:3]))), BUCKET), (Poly(pts[4:6] + list(reversed(low[4:6]))), BUCKET)])
    # the shells pressed into the wall
    for k in range(6):
        a = math.radians(30 + k * 24)
        x, y = ox + 30 * math.cos(a), oy - 8 + 13 * math.sin(a)
        col = (PINK_LIT, (250, 246, 236), VIOLET)[k % 3]
        Ell(x, y, 2.2, 1.6).draw(d, fill=col, outline=ink(col), width=0.6)
    # the bucket on its side and the spade
    bx, by = ox + 44, oy + 14
    cel(d, Poly([(bx - 8, by - 10), (bx + 6, by - 13), (bx + 9, by), (bx - 6, by + 2)]), BUCKET, sh=(3.0, 0.0),
        tone=shade(BUCKET, 0.7), lw=1.0, line_color=ink(BUCKET))
    cel(d, Ell(bx + 7.5, by - 6.5, 2.8, 6.8), (150, 30, 34), sh=None, lw=0.8, line_color=ink(BUCKET))
    stroke(d, [(ox - 46, oy + 8), (ox - 40, oy - 16)], 2.0, TIMBER_INK)
    stroke(d, [(ox - 46, oy + 8), (ox - 40, oy - 16)], 1.0, (250, 200, 80))
    cel(d, Poly([(ox - 50, oy + 6), (ox - 42, oy + 8), (ox - 44, oy + 16), (ox - 50, oy + 14)]), (64, 150, 214), sh=(1.4, 0.0),
        tone=(40, 104, 170), lw=0.8, line_color=(24, 60, 110))


# -- The ship's wheel ------------------------------------------------------------------------------------------------

@curio("reef_helm", size=(104, 128), anchor=(52, 112), cells=rect(2, 1), lands=("wrecks",), many=5, frames=4, fps=3)
def reef_helm(d, g, m):
    """A ship's helm standing in the wreck field's silt: its wheel of old oak with eight spokes and brass on its hub on a
    pedestal of timber, a plank of the ship's deck still under it, the brass binnacle beside it with its glass cracked, a
    coil of rope on the deck; the wheel turning a little in the wind (an eighth of a turn round the frames, its spokes'
    step)."""
    ox, oy = m.at(-0.5, 0)
    pool(d, ox, oy + 2, 40, 12, 70)
    # the deck plank under it
    deck = Poly([m.at(-1.5, -0.5), m.at(0.5, -0.5), m.at(0.5, 0.5), m.at(-1.5, 0.5)])
    cel(d, deck, TIMBER, sh=(0.0, 1.4), tone=TIMBER_DEEP, lw=1.2, line_color=TIMBER_INK)
    for k in (1, 2, 3):
        t = k / 4.0
        d.line([m.at(-1.5 + 2.0 * t, -0.5), m.at(-1.5 + 2.0 * t, 0.5)], fill=TIMBER_DEEP, width=0.8)
    # the binnacle, brass, its glass cracked
    bx, by = ox - 22, oy - 8
    cel(d, RRect(bx - 7, by - 28, bx + 7, by, 2.0), BRASS, sh=(4.0, 0.0), tone=BRASS_DEEP, hi=(1.4, 0.0), hi_tone=BRASS_LIT, lw=1.0,
        line_color=BRASS_INK)
    cel(d, Ell(bx, by - 30, 9, 9), BRASS, sh=(3.0, 2.0), tone=BRASS_DEEP, hi=(1.2, 1.0), hi_tone=BRASS_LIT, lw=1.0, line_color=BRASS_INK)
    Ell(bx, by - 31, 5.4, 4.6).draw(d, fill=(170, 210, 220))
    d.line([(bx - 3, by - 34), (bx + 1, by - 30), (bx + 3, by - 33)], fill=(240, 250, 250), width=0.6)
    # a coil of rope on the deck
    for k in range(3):
        d.ellipse([ox + 16 - 7 + k, oy + 4 - 3 + k * 0.4, ox + 16 + 7 - k, oy + 4 + 3 - k * 0.4], outline=(186, 150, 96), width=1.4)
    # the pedestal
    cel(d, Poly([(ox - 6, oy), (ox + 6, oy), (ox + 4, oy - 48), (ox - 4, oy - 48)]), TIMBER, sh=(3.0, 0.0), tone=TIMBER_DEEP,
        hi=(1.0, 0.0), hi_tone=TIMBER_LIT, lw=1.2, line_color=TIMBER_INK)
    # the wheel, broadside, turning
    cx, cy, R = ox, oy - 66, 22.0
    th = m.phase * 45.0
    for k in range(8):
        a = math.radians(th + k * 45.0)
        p0 = (cx + 4.0 * math.cos(a), cy + 4.0 * math.sin(a))
        p1 = (cx + (R + 9.0) * math.cos(a), cy + (R + 9.0) * math.sin(a))
        stroke(d, [p0, p1], 3.6, TIMBER_INK)
        stroke(d, [p0, p1], 2.2, TIMBER_LIT)
        # the handle past the rim, a knob on it
        Ell(p1[0], p1[1], 2.4, 2.4).draw(d, fill=TIMBER, outline=TIMBER_INK, width=0.8)
    ring = Poly(arc_pts(cx, cy, R + 2.5, R + 2.5, 0, 360, 48)[:-1])
    cel(d, ring, TIMBER, sh=(1.4, 1.2), tone=TIMBER_DEEP, hi=(0.6, 0.6), hi_tone=TIMBER_LIT, lw=1.1, line_color=TIMBER_INK)
    Ell(cx, cy, R - 2.5, R - 2.5, 48).draw(d, fill=CLEAR)
    for k in range(8):
        a = math.radians(th + k * 45.0)
        stroke(d, [(cx + 4.0 * math.cos(a), cy + 4.0 * math.sin(a)), (cx + (R - 2.0) * math.cos(a), cy + (R - 2.0) * math.sin(a))],
               3.4, TIMBER_INK)
        stroke(d, [(cx + 4.0 * math.cos(a), cy + 4.0 * math.sin(a)), (cx + (R - 2.0) * math.cos(a), cy + (R - 2.0) * math.sin(a))],
               2.0, TIMBER_LIT)
    Ell(cx, cy, R - 2.5, R - 2.5, 48).draw(d, fill=None, outline=TIMBER_INK, width=1.0)
    # its rim's brass band and the hub
    d.line(arc_pts(cx, cy, R, R, 0, 360, 48), fill=BRASS, width=1.0)
    cel(d, Ell(cx, cy, 5.0, 5.0), BRASS, sh=(1.4, 1.2), tone=BRASS_DEEP, hi=(0.6, 0.6), hi_tone=BRASS_LIT, lw=1.0, line_color=BRASS_INK)
    # barnacles on the pedestal's foot
    for k in range(5):
        Ell(ox - 5 + 2.6 * k, oy - 3 - 3 * _h(k, 1.1), 1.6, 1.2).draw(d, fill=BARNACLE, outline=(140, 134, 120), width=0.5)


# -- The fountain ----------------------------------------------------------------------------------------------------

@curio("reef_fountain", size=(124, 128), anchor=(62, 110), cells=rect(2, 2), lands=("city",), many=5,
       emit=[dict(x=-14, y=-70, sx=6, sy=3, kind="falls", rate=4.0, rgb=(0.8, 0.95, 1.0)),
             dict(x=14, y=-70, sx=6, sy=3, kind="falls", rate=4.0, rgb=(0.8, 0.95, 1.0)),
             dict(x=0, y=-96, sx=4, sy=3, kind="mist", rate=1.2, rgb=(0.92, 0.98, 1.0))])
def reef_fountain(d, g, m):
    """A fountain of the drowned city: a round basin of marble, its rim set with the city's turquoise mosaic, water in it;
    a fluted stem in its middle holding up a scallop shell of marble, and on the shell a stone fish with its tail in the
    air, the sea's water still running out of its mouth into the shell and spilling over its edge into the basin (its
    `emit`), a crust of barnacles round the stem's foot and a sea star on the rim."""
    ox, oy = m.at(-0.5, -0.5)
    pool(d, ox, oy + 2, 48, 18, 70)
    # the basin: its outer wall, its rim of mosaic, its water
    wall = Poly(arc_pts(ox, oy, 46, 20, 0, 180, 24) + arc_pts(ox, oy - 12, 46, 20, 180, 0, 24))
    cel(d, wall, MARBLE, sh=(12.0, 0.0), tone=MARBLE_DEEP, hi=(4.0, 0.0), hi_tone=MARBLE_LIT, lw=1.3, line_color=MARBLE_INK)
    for k in range(14):
        a0, a1 = 8 + k * 12.0, 14 + k * 12.0
        seg = Poly(arc_pts(ox, oy - 6, 46, 20, a0, a1, 3) + arc_pts(ox, oy - 4, 46, 20, a1, a0, 3))
        seg.draw(d, fill=TURQ if k % 2 else (238, 232, 220))
    cel(d, Ell(ox, oy - 12, 46, 20), MARBLE_LIT, sh=None, lw=1.2, line_color=MARBLE_INK)
    cel(d, Ell(ox, oy - 13, 40, 16), SEA, sh=(0.0, -4.0), tone=SEA_DEEP, lw=1.0, line_color=SEA_INK)
    # rings on the water where the fall lands
    for (r, a) in ((14, 220), (24, 150), (32, 90)):
        d.ellipse([ox - r, oy - 13 - r * 0.4, ox + r, oy - 13 + r * 0.4], outline=SEA_LIT + (a,), width=1.0)
    # the stem, fluted, barnacles at its foot
    cel(d, Poly([(ox - 7, oy - 12), (ox + 7, oy - 12), (ox + 5, oy - 58), (ox - 5, oy - 58)]), MARBLE, sh=(4.0, 0.0),
        tone=MARBLE_DEEP, hi=(1.2, 0.0), hi_tone=MARBLE_LIT, lw=1.1, line_color=MARBLE_INK)
    for k in range(-1, 2):
        d.line([(ox + k * 2.8, oy - 14), (ox + k * 2.2, oy - 56)], fill=MARBLE_DEEP, width=0.7)
    for k in range(6):
        Ell(ox - 7 + 2.8 * k, oy - 13 - 2 * _h(k, 2.3), 1.6, 1.2).draw(d, fill=BARNACLE, outline=(140, 134, 120), width=0.5)
    # the scallop shell it holds up, the water in it
    sx, sy = ox, oy - 64
    shell = Poly(arc_pts(sx, sy, 26, 11, 0, 180, 16) + arc_pts(sx, sy - 2, 26, 11, 180, 360, 16))
    cel(d, shell, MARBLE, sh=(7.0, 0.0), tone=MARBLE_DEEP, hi=(2.0, 0.0), hi_tone=MARBLE_LIT, lw=1.1, line_color=MARBLE_INK)
    for k in range(9):
        a = math.radians(14 + k * 19)
        d.line([(sx, sy - 2), (sx + 26 * math.cos(a), sy - 2 + 11 * math.sin(a))], fill=MARBLE_DEEP, width=0.8)
    cel(d, Ell(sx, sy - 3, 20, 7), SEA, sh=(0.0, -2.0), tone=SEA_DEEP, lw=0.8, line_color=SEA_INK)
    # the water spilling over its lip into the basin, both sides
    for side in (-1, 1):
        pts = [(sx + side * 22, sy + 2), (sx + side * 28, sy + 14), (sx + side * 30, sy + 34), (sx + side * 30, sy + 50)]
        stroke(d, pts, 4.2, SEA_LIT + (200,))
        stroke(d, pts, 1.6, FOAM + (230,))
    # the stone fish on the shell, its tail in the air, the water out of its mouth
    fx, fy = sx + 2, sy - 10
    fish = Poly([(fx - 14, fy - 2), (fx - 8, fy - 9), (fx + 4, fy - 10), (fx + 10, fy - 6), (fx + 14, fy - 18), (fx + 20, fy - 22),
                 (fx + 18, fy - 12), (fx + 22, fy - 6), (fx + 12, fy - 2), (fx + 2, fy + 3), (fx - 10, fy + 3)])
    cel(d, fish, MARBLE, sh=(3.0, 2.0), tone=MARBLE_DEEP, hi=(1.0, 0.8), hi_tone=MARBLE_LIT, lw=1.1, line_color=MARBLE_INK)
    Ell(fx - 8, fy - 3, 1.6, 1.6).draw(d, fill=MARBLE_INK)
    for k in range(3):
        d.line([(fx - 2 + 5 * k, fy - 8), (fx + 5 * k, fy + 1)], fill=MARBLE_DEEP, width=0.7)
    spout = [(fx - 15, fy - 1), (fx - 24, fy - 6), (fx - 28, fy + 2), (fx - 22, fy + 8)]
    stroke(d, spout, 3.6, SEA_LIT + (220,))
    stroke(d, spout, 1.4, FOAM)
    # a sea star on the basin's rim
    star = []
    for k in range(10):
        a = math.radians(-90 + k * 36)
        r = 5.0 if k % 2 == 0 else 2.2
        star.append((ox - 30 + r * math.cos(a), oy - 2 + r * 0.7 * math.sin(a)))
    cel(d, Poly(star), ORANGE, sh=(1.0, 0.6), tone=shade(ORANGE, 0.7), lw=0.8, line_color=ink(ORANGE))


# -- The channel marker ----------------------------------------------------------------------------------------------

@curio("reef_marker", size=(64, 160), anchor=(32, 146), cells=rect(1, 1), lands=(), many=3,
       glow=dict(period=2400, lo=0.0, hi=1.0, blend="over"),
       lights=[dict(x=0, y=-4, w=60, rgb=(1.0, 0.85, 0.5), a=0.2, mode="pulse")])
def reef_marker(d, g, m):
    """A channel marker: a pile of old timber driven into the sea floor, banded red and white, a crust of barnacles and
    weed up to where the water used to come, an iron cage on its top with a lamp in it that still blinks for the ships
    that came this way when there was water (its glow), a red can on a rod over it for a topmark, a mooring ring and a
    frayed rope's end on the pile."""
    ox, oy = m.at(0, 0)
    pool(d, ox, oy + 2, 14, 6, 70)
    top = oy - 108.0
    pile = Poly([(ox - 7, oy), (ox + 7, oy), (ox + 6, top), (ox - 6, top)])

    def post(L):
        pile.draw(L, fill=MARKER_WHITE)
        for k in range(4):
            y0 = top + 4 + k * 26.0
            Poly([(ox - 8, y0), (ox + 8, y0), (ox + 8, y0 + 13), (ox - 8, y0 + 13)]).draw(L, fill=MARKER_RED)
        # the weed and barnacles up to the old water's line
        Poly([(ox - 8, oy + 1), (ox + 8, oy + 1), (ox + 8, oy - 26), (ox + 2, oy - 22), (ox - 3, oy - 28), (ox - 8, oy - 24)]).draw(
            L, fill=mix(KELP, TIMBER, 0.4))
        for k in range(8):
            Ell(ox - 5 + 10 * _h(k, 3.3), oy - 4 - 20 * _h(k, 5.5), 1.6, 1.2).draw(L, fill=BARNACLE)
        M = L.sub()
        pile.draw(M, fill=(255, 255, 255))
        band(L, M, (1.0, 0.0), 4.0, (40, 30, 40, 90))
        band(L, M, LIGHT, 1.6, (255, 255, 255, 120))
    done(d, post, rim=0, deep=0, lw=1.3, line=(70, 40, 44))
    # the mooring ring and the rope's end
    d.ellipse([ox + 5, oy - 52, ox + 11, oy - 44], outline=IRON, width=1.4)
    stroke(d, [(ox + 9, oy - 45), (ox + 12, oy - 36), (ox + 10, oy - 28)], 1.6, (186, 150, 96))
    # the cage and its lamp
    cy = top - 14.0
    cel(d, Ell(ox, top, 10, 4), IRON, sh=(2.0, 1.0), tone=shade(IRON, 0.7), lw=1.0, line_color=ink(IRON))
    cel(d, RRect(ox - 5, cy - 7, ox + 5, cy + 9, 3.0), LAMP, sh=(2.4, 0.0), tone=(232, 170, 90), hi=(1.0, 0.0), hi_tone=LAMP_HOT,
        lw=1.0, line_color=(120, 80, 40))
    for k in (-8.0, -3.0, 3.0, 8.0):
        stroke(d, [(ox + k, top - 1), (ox + k * 0.9, cy - 10)], 1.2, ink(IRON))
    cel(d, Poly([(ox - 10, cy - 10), (ox + 10, cy - 10), (ox, cy - 18)]), IRON, sh=(3.0, 0.0), tone=shade(IRON, 0.7), lw=1.0,
        line_color=ink(IRON))
    # the topmark: a red can on a rod
    stroke(d, [(ox, cy - 18), (ox, cy - 26)], 1.2, ink(IRON))
    cel(d, Poly([(ox - 5, cy - 26), (ox + 5, cy - 26), (ox + 5, cy - 38), (ox - 5, cy - 38)]), MARKER_RED, sh=(2.4, 0.0),
        tone=shade(MARKER_RED, 0.7), lw=1.0, line_color=ink(MARKER_RED))
    # the lamp's light, blinking: its glow
    if g is not None:
        glow_dot(g, ox, cy, 22, LAMP, core=LAMP_HOT)
        over(g, RRect(ox - 5, cy - 7, ox + 5, cy + 9, 3.0), LAMP_HOT + (255,))
