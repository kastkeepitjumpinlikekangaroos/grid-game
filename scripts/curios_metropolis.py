"""The Metropolis's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Metropolis
is a city at night in the rain: what stands about in it is lit, steaming, or both.

- **The ad pylon**, on the strip: a tall screen on a mast cycling through its pictures, a face, a bottle, a bowl of
  noodles, a car (four frames, painted lit), its light on the wet street.
- **The server kiosk**, in the stacks: a black monolith of racks, its lamps blinking (a glow), cables out of its
  foot, a vent on its top steaming.
- **The vent stack**, at the reactor: a squat cooling tower steaming, a hazard lamp on its rim turning (four frames).
- **The sprinkler**, in the green belt: a planter of shrubs, its sprinkler head spinning (four frames), water flung
  out in arcs and falling, lit from below.
- **The dock crane**, at the docks: a small gantry, its hook swinging on its cable with the wind (swaying), a warning
  lamp on its beam (a glow).
- **The noodle cart**, anywhere: a street stall under a striped awning, a paper lantern lit (a glow), steam off its
  pots."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, blob, box, cel, clipped, curio, done, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, light_mass, lit, mask_of, mix, over, pool, rect, shade, stroke)
from landmarks_metropolis import (CITY, COOLANT, GLASS_DARK, GUNMETAL, HAZARD, HOLO, HOLO_PALE, HOLO_PINK,  # noqa: F401
                                  HOLO_PINK_PALE, NEON_AMBER, STEEL, STEEL_DEEP, STEEL_LIT, STEEL_SHADE)

# light_mass's words for the night city's stuffs: steel and concrete in the cold city light, a third in shade
STEEL_LM = dict(shade_rgb=(170, 170, 200), core_rgb=(176, 176, 210), reflect_rgb=(30, 70, 110), lit_rgb=(60, 70, 90))

CONCRETE = (120, 122, 134)
RACK = (34, 36, 50)
LED_GREEN = (110, 255, 160)
LED_CYAN = (110, 236, 255)
LED_AMBER = (255, 190, 80)
LEAF = (70, 150, 96)
LEAF_DARK = (40, 100, 70)
SPRAY = (190, 230, 255)
CRANE_YELLOW = (236, 176, 52)
RED_LAMP = (255, 70, 60)
CART_RED = (196, 50, 56)
AWNING_A = (226, 70, 80)
AWNING_B = (244, 232, 210)
LANTERN = (255, 120, 70)
POT = (170, 176, 190)
WOOD = (140, 96, 64)


def _wet(d, x, y, rx, col, a=70):
    """A smear of light on the wet street at (x, y): what is lit, mirrored in the rain."""
    over(d, Ell(x, y, rx, rx * 0.3), tuple(col) + (a,))


# -- The ad pylon -------------------------------------------------------------------------------------------

def _picture(d, k, x0, y0, x1, y1):
    """The `k`th of the screen's four pictures inside its box, bold and inked as a poster: the Idol's own face winking,
    a bottle of soda fizzing, a bowl of noodles steaming, a car racing. No words. A sheen of the glass across each."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bgs = ((255, 76, 196), (60, 200, 255), (255, 170, 60), (140, 110, 255))
    dark = (40, 20, 60)
    box_ = Poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    box_.draw(d, fill=bgs[k])

    def art(L):
        # rays behind it, a step lighter
        for j in range(8):
            a = math.radians(j * 45 + 10)
            Poly([(cx, cy), (cx + 40 * math.cos(a - 0.18), cy + 40 * math.sin(a - 0.18)), (cx + 40 * math.cos(a + 0.18), cy + 40 * math.sin(a + 0.18))]).draw(
                L, fill=lit(bgs[k], 0.35))
        if k == 0:
            # the Idol's face, front on, winking: cyan, pink tails, a pink mouth open
            for sd in (-1, 1):
                Ell(cx + sd * 13, cy + 3, 5, 9).draw(L, fill=HOLO_PINK, outline=dark, width=1.0)
            Ell(cx, cy + 2, 11, 10.5).draw(L, fill=(170, 246, 255), outline=dark, width=1.2)
            Poly([(cx - 12, cy - 1), (cx - 11, cy - 8), (cx - 4, cy - 11), (cx + 4, cy - 11), (cx + 11, cy - 8), (cx + 12, cy - 1), (cx + 6, cy - 5),
                  (cx, cy - 2), (cx - 6, cy - 5)]).draw(L, fill=HOLO_PINK, outline=dark, width=1.0)
            Ell(cx - 4.5, cy + 2, 2.2, 3.0).draw(L, fill=dark)
            Ell(cx - 5.0, cy + 1, 0.8, 0.8).draw(L, fill=(255, 255, 255))
            L.line(arc_pts(cx + 4.5, cy + 3, 2.6, 1.6, 200, 340, 6), fill=dark, width=1.2)
            Ell(cx, cy + 8, 2.4, 2.0).draw(L, fill=(220, 30, 90), outline=dark, width=0.7)
            for sd in (-1, 1):
                Ell(cx + sd * 7.5, cy + 6, 2.0, 1.1).draw(L, fill=(255, 150, 200))
        elif k == 1:
            # a bottle, a fizz of bubbles off it
            Poly([(cx - 2.4, cy - 13), (cx + 2.4, cy - 13), (cx + 2.4, cy - 7), (cx + 6, cy - 2), (cx + 6, cy + 11), (cx - 6, cy + 11), (cx - 6, cy - 2),
                  (cx - 2.4, cy - 7)]).draw(L, fill=(30, 140, 90), outline=dark, width=1.2)
            Poly([(cx - 6, cy + 1), (cx + 6, cy + 1), (cx + 6, cy + 6), (cx - 6, cy + 6)]).draw(L, fill=(255, 250, 220), outline=dark, width=0.8)
            Ell(cx, cy + 3.5, 2.0, 1.6).draw(L, fill=(255, 76, 120))
            L.line([(cx - 3.6, cy - 1), (cx - 3.6, cy + 9)], fill=(150, 240, 190), width=1.2)
            Poly([(cx - 3, cy - 13), (cx + 3, cy - 13), (cx + 3, cy - 16), (cx - 3, cy - 16)]).draw(L, fill=(230, 60, 60), outline=dark, width=0.7)
            for (u, v, r) in ((-10, -6, 1.8), (-12, 1, 1.2), (9, -11, 1.6), (12, -3, 1.2), (-8, -13, 1.0)):
                Ell(cx + u, cy + v, r, r).draw(L, fill=(255, 255, 255), outline=dark, width=0.5)
        elif k == 2:
            # a bowl of noodles, steam over it, chopsticks
            Poly(arc_pts(cx, cy + 2, 12, 9, 0, 180, 12)).draw(L, fill=(230, 50, 50), outline=dark, width=1.2)
            L.line(arc_pts(cx, cy + 4, 10, 6, 20, 160, 10), fill=(255, 230, 120), width=1.2)
            Ell(cx, cy + 2, 12, 3.0).draw(L, fill=(255, 230, 160), outline=dark, width=1.0)
            for u in (-6, -2, 2, 6):
                L.line(arc_pts(cx + u, cy + 2, 2, 1.4, 180, 360, 4), fill=(240, 200, 100), width=0.8)
            Ell(cx + 4, cy + 1, 2.6, 1.2).draw(L, fill=(255, 255, 255), outline=dark, width=0.5)
            L.line([(cx + 2, cy), (cx + 12, cy - 12)], fill=dark, width=1.4)
            L.line([(cx + 4.5, cy), (cx + 14, cy - 11)], fill=dark, width=1.4)
            for u in (-6, -1):
                L.line([(cx + u, cy - 4), (cx + u - 2.4, cy - 8), (cx + u, cy - 12), (cx + u - 1.6, cy - 15)], fill=(255, 255, 255), width=1.4)
        else:
            # a sports car, side on, its wheels, lines of its speed behind it
            for (v, ln) in ((-3, 8), (1, 12), (5, 7)):
                L.line([(x0 + 2, cy + v), (x0 + 2 + ln, cy + v)], fill=(255, 255, 255), width=1.2)
            Poly([(cx - 12, cy + 6), (cx - 12, cy + 1), (cx - 4, cy - 1), (cx, cy - 6), (cx + 7, cy - 6), (cx + 12, cy), (cx + 15, cy + 2),
                  (cx + 15, cy + 6)]).draw(L, fill=(255, 236, 60), outline=dark, width=1.2)
            Poly([(cx - 2, cy - 1), (cx + 1, cy - 5), (cx + 6, cy - 5), (cx + 9, cy - 1)]).draw(L, fill=(60, 120, 200), outline=dark, width=0.8)
            L.line([(cx - 10, cy + 2), (cx + 13, cy + 2)], fill=(255, 140, 40), width=1.0)
            for u in (-7, 9):
                Ell(cx + u, cy + 6, 3.0, 3.0).draw(L, fill=dark)
                Ell(cx + u, cy + 6, 1.2, 1.2).draw(L, fill=(200, 200, 210))
            L.line([(x0 + 2, cy + 10), (x1 - 2, cy + 10)], fill=(255, 255, 255), width=1.0)
        # the sheen of the glass, a diagonal band across it
        Poly([(x0 + 6, y0), (x0 + 16, y0), (x0 + 2, y1), (x0 - 8, y1)]).draw(L, fill=(255, 255, 255, 60))
    clipped(d, box_, art)


@curio("metropolis_pylon", size=(68, 158), anchor=(34, 144), cells=rect(1, 1), lands=("strip",), many=5, frames=4, fps=1.5,
       lights=[dict(x=0, y=-2, w=90, rgb=(1.0, 0.45, 0.85), a=0.4, mode="pulse")])
def metropolis_pylon(d, g, m):
    """An ad pylon: a mast of dark steel on a concrete foot, stickers slapped on it, a screen on its top in a frame of
    neon cycling through its four pictures, one a frame (the Idol winking among them), the light of it on the wet street
    at its foot. Redrawn in the sprite quality pass (2026-12-11): the pictures bold posters, the mast lit in the screen's
    light and the city's."""
    x, y = m.at(0, 0)
    _wet(d, x, y + 2, 24, HOLO_PINK, 50)
    pool(d, x + 2, y + 2, 12, 5, 70)
    box(d, m, -0.25, -0.25, 0.25, 0.25, 0, 8, CONCRETE, top=lit(CONCRETE, 0.5), right=shade(CONCRETE, 0.9), lw=1.3)
    stroke(d, [(x, y - 6), (x, y - 92)], 5.0, ink(GUNMETAL))
    stroke(d, [(x, y - 6), (x, y - 92)], 3.4, GUNMETAL)
    stroke(d, [(x + 0.9, y - 6), (x + 0.9, y - 92)], 1.4, shade(GUNMETAL, 0.6))
    d.line([(x - 1, y - 8), (x - 1, y - 90)], fill=HOLO_PINK_PALE, width=0.8)
    for (z, col) in ((30, (255, 220, 60)), (38, (110, 236, 255)), (52, (255, 120, 200))):
        Poly([(x - 1.8, y - z), (x + 1.8, y - z - 0.6), (x + 1.8, y - z - 4.6), (x - 1.8, y - z - 4)]).draw(d, fill=col, outline=(40, 30, 50), width=0.5)
    # the screen in its case, a tube of neon round it
    x0, y0, x1, y1 = x - 28, y - 138, x + 28, y - 92
    cel(d, RRect(x0 - 3, y0 - 3, x1 + 3, y1 + 3, 3), STEEL_DEEP, sh=(0.0, -3.0), tone=GUNMETAL, lw=1.5, hi=(0.0, 1.0), hi_tone=STEEL)
    _picture(d, m.frame, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    RRect(x0 - 1, y0 - 1, x1 + 1, y1 + 1, 2).draw(d, fill=None, outline=HOLO, width=1.8)
    RRect(x0 - 1, y0 - 1, x1 + 1, y1 + 1, 2).draw(d, fill=None, outline=HOLO_PALE, width=0.7)
    # its bracing struts
    for s_ in (-1, 1):
        stroke(d, [(x, y - 76), (x + s_ * 18, y1 + 3)], 2.2, ink(GUNMETAL))
        stroke(d, [(x, y - 76), (x + s_ * 18, y1 + 3)], 1.2, GUNMETAL)


# -- The server kiosk ---------------------------------------------------------------------------------------

@curio("metropolis_kiosk", size=(76, 128), anchor=(40, 112), cells=rect(1, 1), lands=("stacks",), many=5,
       glow=dict(period=700, lo=0.2, hi=1.0),
       lights=[dict(x=0, y=-2, w=70, rgb=(0.45, 1.0, 0.75), a=0.35, mode="flicker")],
       emit=[dict(x=6, y=-96, sx=3, sy=2, kind="mist", rate=2.0, rgb=(0.62, 0.66, 0.74))])
def metropolis_kiosk(d, g, m):
    """A black monolith of server racks on a plinth, three columns of lamps green, cyan and amber blinking down its
    face, cables coiled out of its foot; a vent on its top steaming in the rain, and a ginger cat curled up asleep on the
    plinth's warm step. Redrawn in the sprite quality pass (2026-12-11): the rack's edges caught in its own lamps' light,
    its panels seamed, the cat its story."""
    x, y = m.at(0, 0)
    _wet(d, x, y + 2, 22, LED_GREEN, 40)
    pool(d, x + 3, y + 2, 18, 7, 74)
    box(d, m, -0.42, -0.42, 0.42, 0.42, 0, 6, CONCRETE, top=lit(CONCRETE, 0.5), right=shade(CONCRETE, 0.9), lw=1.3)
    _, lf, rf = box(d, m, -0.34, -0.34, 0.34, 0.34, 6, 86, RACK, top=GUNMETAL, left=RACK, right=shade(RACK, 0.6), lw=1.5)
    # its panels' seams, and its edges caught in the lamps' light
    clipped(d, lf, lambda L: [L.line([m.at(-0.34, 0.34, zz), m.at(0.34, 0.34, zz)], fill=(62, 66, 86), width=0.8) for zz in (34, 60)])
    d.line([m.at(-0.34, 0.34, 86), m.at(-0.34, 0.34, 7)], fill=(80, 150, 130), width=1.2)
    d.line([m.at(-0.34, 0.34, 86), m.at(0.34, 0.34, 86), m.at(0.34, -0.34, 86)], fill=(110, 120, 150), width=1.0)
    # the lamps down its lit face (left) and a few on its right, in rows
    for row in range(12):
        zz = 14 + row * 6
        for (k, t) in enumerate((0.2, 0.45, 0.7)):
            col = (LED_GREEN, LED_CYAN, LED_AMBER)[(row + k * 2) % 3]
            px, py = m.at(-0.34 + 0.68 * t, 0.34, zz)
            on = (row * 5 + k * 3) % 4 != 0
            Poly([(px - 2.6, py - 0.8), (px + 1.4, py + 1.2), (px + 1.4, py + 2.4), (px - 2.6, py + 0.4)]).draw(
                d, fill=col if on else shade(col, 1.6))
            if g is not None and on:
                glow_dot(g, px - 0.6, py + 0.8, 3.4, col)
        qx, qy = m.at(0.34, 0.0, zz)
        if row % 3 == 1:
            Ell(qx, qy, 1.0, 1.0).draw(d, fill=LED_CYAN)
    clipped(d, rf, lambda L: [L.line([m.at(0.34, 0.34 - 0.17 * k, 8), m.at(0.34, 0.34 - 0.17 * k, 84)], fill=GUNMETAL, width=0.8) for k in range(1, 4)])
    # the vent on the top
    vx, vy = m.at(0.08, -0.05, 86)
    cel(d, RRect(vx - 6, vy - 8, vx + 6, vy, 1.5), GUNMETAL, sh=(2.4, 0.0), tone=STEEL_DEEP, lw=1.1, hi=(0.8, 0.0), hi_tone=STEEL)
    for k in (-3, 0, 3):
        d.line([(vx + k, vy - 7), (vx + k, vy - 1)], fill=STEEL_DEEP, width=1.0)
    # cables out of its foot, coiling on the ground
    for (col, a, b) in (((60, 60, 72), (-0.2, 0.36), (-0.55, 0.45)), ((200, 60, 60), (0.0, 0.36), (0.3, 0.48)),
                        ((60, 110, 200), (0.15, 0.36), (0.45, 0.2))):
        p0, p1 = m.at(a[0], a[1], 4), m.at(b[0], b[1])
        stroke(d, [p0, ((p0[0] + p1[0]) / 2, p1[1] + 2), p1], 2.4, ink(col))
        stroke(d, [p0, ((p0[0] + p1[0]) / 2, p1[1] + 2), p1], 1.4, col)
    # the cat, curled up asleep on the plinth's step in the warmth off the racks
    cx_, cy_ = m.at(-0.12, 0.41, 6)
    _cat(d, cx_, cy_)


CAT = (236, 150, 70)


def _cat(d, x, y):
    """A ginger cat curled up asleep at (x, y) (its middle, where it lies): a round of fur, its tail round its nose, its
    ears up, its eyes shut."""
    def lay(L):
        Ell(x, y - 3.2, 7.4, 4.2).draw(L, fill=CAT)
        for k in range(3):
            L.line(arc_pts(x - 1 + k * 2.6, y - 4, 2.0, 3.2, 200, 340, 5), fill=shade(CAT, 0.6), width=0.8)
        Ell(x - 5.2, y - 4.6, 3.6, 3.2).draw(L, fill=CAT)
        for sd in (-1, 1):
            Poly([(x - 5.2 + sd * 1.0 - 1.4, y - 7), (x - 5.2 + sd * 1.0 + 0.4 * sd, y - 9.6), (x - 5.2 + sd * 1.0 + 1.4, y - 7)]).draw(L, fill=CAT)
        L.line(arc_pts(x - 6.4, y - 4.6, 0.9, 0.5, 20, 160, 4), fill=(80, 40, 20), width=0.6)
        L.line(arc_pts(x - 4.0, y - 4.6, 0.9, 0.5, 20, 160, 4), fill=(80, 40, 20), width=0.6)
        Poly(arc_pts(x + 2, y - 0.6, 8.0, 2.4, 0, 180, 10) + arc_pts(x + 2, y - 0.6, 6.2, 1.2, 180, 0, 10)).draw(L, fill=CAT)
        Ell(x - 6, y - 0.4, 1.8, 1.2).draw(L, fill=(255, 236, 214))
        M = L.sub()
        Ell(x, y - 3.2, 7.4, 4.2).draw(M, fill=(255, 255, 255))
        light_mass(L, M, (4.0, 2.0), (1.4, 1.0), shade_rgb=(200, 170, 190), core_rgb=None, reflect_rgb=(40, 90, 70), lit_rgb=(60, 50, 30))
    done(d, lay, rim=0, deep=0, lw=0.9, line=ink(CAT))


# -- The vent stack -----------------------------------------------------------------------------------------

@curio("metropolis_vent", size=(100, 128), anchor=(50, 112), cells=rect(2, 2), lands=("reactor",), many=4, frames=4, fps=6,
       lights=[dict(x=0, y=-4, w=100, rgb=(1.0, 0.7, 0.2), a=0.4, mode="pulse")],
       emit=[dict(x=0, y=-88, sx=10, sy=4, kind="mist", rate=3.0, rgb=(0.78, 0.80, 0.84))])
def metropolis_vent(d, g, m):
    """A squat cooling tower of stained concrete, its waist drawn in, hazard stripes round its foot, a smiling face
    sprayed on it in magenta paint and run, steam rolling off its mouth; a hazard lamp on its rim turning, its beam
    sweeping round over the four frames. Redrawn in the sprite quality pass (2026-12-11): the concrete a third in shade
    with the city's cold light at its edge and the stains run down it, the graffiti its story."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 38, 14, 70)
    prof = [(0, 30), (10, 26), (30, 21), (48, 19), (62, 21), (70, 23)]
    mass = lathe(d, m, -0.5, -0.5, prof, CONCRETE, dark=shade(CONCRETE, 0.8), lw=1.5, term=0.15, shine=lit(CONCRETE, 0.5))

    def marks(L):
        # streaks of rain and stain down it, the hazard stripes round its foot, the face sprayed on it
        for u in (-14, -6, 4, 12):
            L.line([(cx + u * 0.75, cy - 64), (cx + u, cy - 16)], fill=shade(CONCRETE, 0.5), width=1.0)
            L.line([(cx + u * 0.75 + 1.2, cy - 64), (cx + u + 1.2, cy - 30)], fill=(150, 112, 80, 120), width=0.8)
        for k in range(9):
            a0 = 10 + k * 18
            if k % 2 == 0:
                Poly(arc_pts(cx, cy - 4, 30, 15, a0, a0 + 12, 4) + arc_pts(cx, cy - 12, 27, 13.5, a0 + 12, a0, 4)).draw(L, fill=HAZARD)
            else:
                Poly(arc_pts(cx, cy - 4, 30, 15, a0, a0 + 6, 3) + arc_pts(cx, cy - 12, 27, 13.5, a0 + 6, a0, 3)).draw(L, fill=(40, 40, 46))
        sx, sy = cx - 6, cy - 36
        L.line(arc_pts(sx, sy, 7.6, 7.6, 0, 360, 20), fill=HOLO_PINK, width=1.6)
        for sd in (-1, 1):
            Ell(sx + sd * 2.8, sy - 2.2, 1.1, 1.6).draw(L, fill=HOLO_PINK)
        L.line(arc_pts(sx, sy + 0.6, 4.4, 3.6, 20, 160, 8), fill=HOLO_PINK, width=1.4)
        for (u, ln) in ((-5, 6), (1, 9), (6, 4)):
            L.line([(sx + u, sy + 6.6), (sx + u, sy + 6.6 + ln)], fill=HOLO_PINK, width=0.8)
    L = d.sub()
    marks(L)
    d.merge(L, clip=mass)
    light_mass(d, mass, (16.0, 0.0), None, shade_rgb=(196, 196, 220), core_rgb=None, reflect_rgb=(30, 60, 100), lit_rgb=None)
    # its mouth: dark inside, steam lit faintly
    mx, my = cx, cy - 70
    cel(d, Ell(mx, my, 21, 10.5), (40, 42, 54), sh=None, lw=1.3, line_color=ink(CONCRETE))
    cel(d, Ell(mx, my + 2, 15, 6), (180, 186, 200), sh=(0.0, -2.0), tone=(150, 156, 176), lw=0.0, line=False)
    d.line(arc_pts(mx, my, 20, 10, 200, 340, 12), fill=lit(CONCRETE, 0.4), width=1.0)
    # the lamp on its rim at the front, its beam sweeping round
    lx, ly = mx + 14, my + 7
    a = m.phase * 2 * math.pi
    s_ = math.cos(a)
    beam = Poly([(lx, ly - 5), (lx + 34 * s_ - 4, ly - 12), (lx + 34 * s_ + 4, ly + 2)])
    over(d, beam, (255, 200, 80, int(60 + 50 * abs(math.sin(a)))))
    cel(d, RRect(lx - 3.4, ly - 2, lx + 3.4, ly + 2, 0.8), STEEL_DEEP, sh=None, lw=0.8)
    cel(d, Poly(arc_pts(lx, ly - 2, 3.2, 4.4, 180, 360, 8)), NEON_AMBER if s_ > -0.3 else shade(NEON_AMBER, 0.8), sh=None, lw=0.8,
        line_color=(120, 70, 20))
    Ell(lx + 1.4 * s_, ly - 4, 1.2, 1.4).draw(d, fill=(255, 250, 220))


# -- The sprinkler ------------------------------------------------------------------------------------------

@curio("metropolis_sprinkler", size=(104, 96), anchor=(52, 82), cells=rect(2, 2), lands=("greenbelt",), many=5, frames=4, fps=8,
       lights=[dict(x=0, y=-6, w=90, rgb=(0.45, 0.9, 1.0), a=0.35, mode="pulse")],
       emit=[dict(x=0, y=-44, sx=20, sy=8, kind="falls", rate=3.0, rgb=(0.74, 0.90, 1.0))])
def metropolis_sprinkler(d, g, m):
    """A square planter of concrete with neon strips along its foot, shrubs in it with pink flowers out, and in its middle
    a sprinkler head on a stalk spinning its three arms (a third of a turn over the frames), water flung out in arcs and
    falling; lit from below. Redrawn in the sprite quality pass (2026-12-11): the shrubs in lit clumps with the neon's
    cyan along their undersides, the planter a third in shade, the drops bright."""
    cx, cy = m.at(-0.5, -0.5)
    _wet(d, cx, cy + 6, 40, HOLO, 46)
    pool(d, cx + 3, cy + 3, 38, 14, 60)

    def planter(L):
        tp, lf, rf = box(L, m, -1.4, -1.4, 0.4, 0.4, 0, 12, CONCRETE, top=(70, 54, 46), right=shade(CONCRETE, 0.9), line=False)
        L.line([m.at(-1.4, 0.4, 12), m.at(0.4, 0.4, 12), m.at(0.4, -1.4, 12)], fill=lit(CONCRETE, 0.6), width=1.4)
        band(L, mask_of(L, [rf]), (0.9, 0.4), 8.0, shade(CONCRETE, 1.3) + (255,))
        for (a, b) in (((-1.4, 0.4), (0.4, 0.4)), ((0.4, 0.4), (0.4, -1.4))):
            L.line([m.at(a[0], a[1], 2.4), m.at(b[0], b[1], 2.4)], fill=HOLO, width=1.8)
            L.line([m.at(a[0], a[1], 2.4), m.at(b[0], b[1], 2.4)], fill=HOLO_PALE, width=0.7)
    done(d, planter, rim=0, deep=0, lw=1.3, line=ink(CONCRETE))
    # shrubs round its rim, lit from under by the neon, pink flowers out on them
    for (u, v) in ((-1.1, -1.1), (0.1, -1.1), (-1.1, 0.1), (0.1, 0.1)):
        bx, by = m.at(u, v, 12)
        parts = [Ell(bx, by - 6, 9, 7), Ell(bx - 5, by - 3, 6, 5), Ell(bx + 5, by - 3, 6, 5)]

        def shrub(L, parts=parts, bx=bx, by=by):
            for p in parts:
                p.draw(L, fill=LEAF)
            M = L.sub()
            for p in parts:
                p.draw(M, fill=(255, 255, 255))
            light_mass(L, M, (4.0, -3.0), (2.0, 2.0), shade_rgb=(150, 170, 190), core_rgb=None, reflect_rgb=None, lit_rgb=(60, 90, 60))
            band(L, M, (0.0, 1.0), 2.4, (110, 230, 220, 230))
            for (fu, fv) in ((-3, -9), (3, -6), (-6, -4)):
                Ell(bx + fu, by + fv, 1.6, 1.4).draw(L, fill=(255, 130, 200))
                Ell(bx + fu, by + fv, 0.6, 0.6).draw(L, fill=(255, 240, 160))
        done(d, shrub, rim=0, deep=0, lw=1.1, line=ink(LEAF_DARK))
    # the sprinkler: its stalk, the head and three arms spinning, arcs of water off their ends
    hx, hy = m.at(-0.5, -0.5, 34)
    stroke(d, [m.at(-0.5, -0.5, 12), (hx, hy)], 3.0, STEEL_DEEP)
    stroke(d, [m.at(-0.5, -0.5, 12), (hx, hy)], 1.6, STEEL)
    turn = m.phase * 2 * math.pi / 3
    for k in range(3):
        a = turn + k * 2 * math.pi / 3
        ex, ey = hx + 9 * math.cos(a), hy + 4.5 * math.sin(a)
        stroke(d, [(hx, hy), (ex, ey)], 2.4, STEEL_DEEP)
        stroke(d, [(hx, hy), (ex, ey)], 1.2, STEEL_LIT)
        # the arc: out and down, bending with the spin
        pts = []
        for j in range(1, 9):
            t = j / 8.0
            r = 9 + 34 * t
            b = a + 0.5 * t
            pts.append((hx + r * math.cos(b), hy + r * 0.5 * math.sin(b) - 18 * t * (1 - t) * 2 + 22 * t * t))
        for (j, (px, py)) in enumerate(pts):
            rr = 1.8 - j * 0.1
            Ell(px, py, rr, rr).draw(d, fill=(90, 160, 220))
            Ell(px - 0.3, py - 0.3, rr * 0.6, rr * 0.6).draw(d, fill=(240, 252, 255))
    cel(d, Ell(hx, hy, 3.2, 2.2), STEEL_LIT, sh=(1.2, 0.8), tone=STEEL_SHADE, lw=0.9)


# -- The dock crane -----------------------------------------------------------------------------------------

@curio("metropolis_crane", size=(128, 180), anchor=(70, 162), cells=rect(3, 1), lands=("docks",), many=5, sway=4.0,
       glow=dict(period=1200, lo=0.1, hi=1.0),
       lights=[dict(x=-20, y=-4, w=110, rgb=(1.0, 0.35, 0.3), a=0.35, mode="pulse")])
def metropolis_crane(d, g, m):
    """A small gantry crane: two legs of yellow steel braced across, a beam over them with a trolley on it, a crate of
    blue steel slung from the hook on its cable, a warning lamp blinking on the beam's end. Redrawn in the sprite quality
    pass (2026-12-11): the paint a third in shade with the city's cold light at its edge, the beam's ends striped, the
    crate its story."""
    cx, cy = m.at(-1.0, 0)
    _wet(d, cx, cy + 3, 46, CRANE_YELLOW, 30)
    pool(d, cx + 3, cy + 3, 54, 12, 64)
    top = 112
    legs = (-2.25, 0.25)
    for xx in legs:
        p0, p1 = m.at(xx, 0), m.at(xx, 0, top)
        box(d, m, xx - 0.12, -0.12, xx + 0.12, 0.12, 0, 6, STEEL_DEEP, top=STEEL, lw=1.0)
        stroke(d, [p0, p1], 5.6, ink(CRANE_YELLOW))
        stroke(d, [p0, p1], 4.0, shade(CRANE_YELLOW, 0.7))
        stroke(d, [(p0[0] - 0.6, p0[1]), (p1[0] - 0.6, p1[1])], 2.4, CRANE_YELLOW)
        d.line([(p0[0] - 1.3, p0[1] - 4), (p1[0] - 1.3, p1[1] + 2)], fill=lit(CRANE_YELLOW, 0.6), width=0.8)
        d.line([(p0[0] + 1.6, p0[1] - 4), (p1[0] + 1.6, p1[1] + 2)], fill=mix(shade(CRANE_YELLOW, 0.7), CITY, 0.4), width=0.6)
    # the cross-bracing between the legs
    a0, a1 = m.at(legs[0], 0, 20), m.at(legs[1], 0, 70)
    b0, b1 = m.at(legs[0], 0, 70), m.at(legs[1], 0, 20)
    for (p, q) in ((a0, a1), (b0, b1)):
        stroke(d, [p, q], 2.6, ink(CRANE_YELLOW))
        stroke(d, [p, q], 1.4, shade(CRANE_YELLOW, 0.6))
    # the beam over them, and its stripes at the ends
    beam = Poly([m.at(legs[0] - 0.3, 0, top + 10), m.at(legs[1] + 0.3, 0, top + 10), m.at(legs[1] + 0.3, 0, top - 2),
                 m.at(legs[0] - 0.3, 0, top - 2)])

    def girder(L):
        beam.draw(L, fill=CRANE_YELLOW)
        clipped(L, beam, lambda l: [l.line([m.at(legs[1] + 0.3 - k * 0.1, 0, top + 12), m.at(legs[1] + 0.2 - k * 0.1, 0, top - 4)],
                                           fill=(40, 40, 50), width=2.2) for k in range(0, 4)])
        clipped(L, beam, lambda l: [l.line([m.at(legs[0] - 0.3 + k * 0.1, 0, top + 12), m.at(legs[0] - 0.2 + k * 0.1, 0, top - 4)],
                                           fill=(40, 40, 50), width=2.2) for k in range(0, 4)])
        M = L.sub()
        beam.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (0.0, 6.0), (0.0, 2.0), shade_rgb=(200, 176, 190), core_rgb=None, reflect_rgb=(30, 50, 90), lit_rgb=(70, 60, 30))
        for k in range(1, 9):
            px, py = m.at(legs[0] + 2.5 * k / 9.0, 0, top + 4)
            Ell(px, py, 0.9, 0.9).draw(L, fill=shade(CRANE_YELLOW, 0.8))
    done(d, girder, rim=0, deep=0, lw=1.5, line=ink(CRANE_YELLOW))
    # the trolley, the cable and the hook, and the crate slung from it
    tx, ty = m.at(-1.2, 0, top - 2)
    cel(d, RRect(tx - 8, ty - 2, tx + 8, ty + 6, 1.5), STEEL, sh=(4.0, 0.0), tone=STEEL_SHADE, lw=1.2, hi=(1.4, 0.0), hi_tone=STEEL_LIT)
    hy = ty + 62
    for s_ in (-2, 2):
        d.line([(tx + s_, ty + 6), (tx + s_ * 0.5, hy - 6)], fill=STEEL_DEEP, width=1.0)
    cel(d, RRect(tx - 6, hy - 7, tx + 6, hy, 1.5), HAZARD, sh=(3.0, 0.0), tone=shade(HAZARD, 0.7), lw=1.2)
    d.line(arc_pts(tx + 1, hy + 6, 4.4, 5.4, 300, 600, 12)[:10], fill=STEEL_DEEP, width=3.0)
    d.line(arc_pts(tx + 1, hy + 6, 4.4, 5.4, 300, 600, 12)[:10], fill=STEEL_LIT, width=1.6)
    ky = hy + 11
    cx0, cy0 = tx + 1, ky + 18
    for u in (-11, 11):
        d.line([(tx + 1, ky), (cx0 + u, cy0 - 9)], fill=STEEL_DEEP, width=0.9)
    crate = Poly([(cx0 - 13, cy0 - 9), (cx0 + 9, cy0 - 9), (cx0 + 14, cy0 - 12), (cx0 + 14, cy0 + 4), (cx0 + 9, cy0 + 8), (cx0 - 13, cy0 + 8)])

    def steel_box(L):
        crate.draw(L, fill=(60, 110, 180))
        Poly([(cx0 + 9, cy0 - 9), (cx0 + 14, cy0 - 12), (cx0 + 14, cy0 + 4), (cx0 + 9, cy0 + 8)]).draw(L, fill=(36, 70, 130))
        Poly([(cx0 - 13, cy0 - 9), (cx0 + 9, cy0 - 9), (cx0 + 14, cy0 - 12), (cx0 - 8, cy0 - 12)]).draw(L, fill=(110, 160, 220))
        for k in range(1, 8):
            u = -13 + k * 22 / 8.0
            L.line([(cx0 + u, cy0 - 8), (cx0 + u, cy0 + 7)], fill=(40, 80, 140), width=0.9)
            L.line([(cx0 + u - 0.9, cy0 - 8), (cx0 + u - 0.9, cy0 + 7)], fill=(110, 160, 220), width=0.5)
        Poly([(cx0 - 6, cy0 - 3), (cx0 + 2, cy0 - 3), (cx0 + 2, cy0 + 2), (cx0 - 6, cy0 + 2)]).draw(L, fill=(250, 250, 244))
    done(d, steel_box, rim=0, deep=0, lw=1.3, line=(24, 40, 80))
    # the warning lamp on the beam's end
    lx, ly = m.at(legs[0] - 0.2, 0, top + 10)
    cel(d, RRect(lx - 2.4, ly - 2, lx + 2.4, ly + 1, 0.6), STEEL_DEEP, sh=None, lw=0.7)
    cel(d, Poly(arc_pts(lx, ly - 2, 3.0, 4.2, 180, 360, 8)), RED_LAMP, sh=None, lw=0.8, line_color=(110, 20, 20))
    if g is not None:
        glow_dot(g, lx, ly - 4, 12, RED_LAMP, core=(255, 220, 210))


# -- The noodle cart ----------------------------------------------------------------------------------------

@curio("metropolis_cart", size=(128, 116), anchor=(72, 100), cells=rect(3, 1), lands=(), many=4,
       glow=dict(period=2200, lo=0.55, hi=1.0),
       lights=[dict(x=-20, y=-4, w=110, rgb=(1.0, 0.55, 0.35), a=0.45, mode="flicker")],
       emit=[dict(x=-10, y=-40, sx=8, sy=3, kind="mist", rate=2.5, rgb=(0.86, 0.86, 0.88))])
def metropolis_cart(d, g, m):
    """A street stall on wheels: a red cart with a counter and stools before it, steaming pots on its top and a bowl
    waiting on the counter with its chopsticks laid across, a striped awning over it on two poles with short curtains of
    indigo hung from its edge, a fish on them in white, and a red paper lantern hung from the awning's corner, lit.
    Redrawn in the sprite quality pass (2026-12-11): the lacquer a third in shade with the lantern's warmth on its front,
    the awning's stripes lit and shaded, the curtains its story."""
    cx, cy = m.at(-1.0, 0)
    _wet(d, cx, cy + 3, 46, LANTERN, 46)
    pool(d, cx + 3, cy + 3, 54, 13, 66)
    x0, x1, y0, y1 = -2.3, 0.3, -0.35, 0.2
    # the poles at the back, then the cart
    for xx in (x0 + 0.1, x1 - 0.1):
        stroke(d, [m.at(xx, y0), m.at(xx, y0, 70)], 2.6, STEEL_DEEP)
        stroke(d, [m.at(xx, y0), m.at(xx, y0, 70)], 1.2, STEEL)

    def cart(L):
        tp, lf, rf = box(L, m, x0, y0, x1, y1, 6, 32, CART_RED, right=shade(CART_RED, 0.9), line=False)
        L.line([m.at(x0, y1, 26), m.at(x1, y1, 26)], fill=NEON_AMBER, width=1.6)
        L.line([m.at(x0, y1, 12), m.at(x1, y1, 12)], fill=shade(CART_RED, 0.6), width=1.2)
        for k in range(1, 5):
            u = x0 + (x1 - x0) * k / 5.0
            L.line([m.at(u, y1, 13), m.at(u, y1, 25)], fill=shade(CART_RED, 0.4), width=0.8)
        band(L, mask_of(L, [lf]), (0.0, -1.0), 5.0, (255, 150, 110, 140))
        band(L, mask_of(L, [rf]), (0.9, 0.3), 5.0, shade(CART_RED, 1.3) + (255,))
    done(d, cart, rim=0, deep=0, lw=1.4, line=ink(CART_RED))
    for xx in (x0 + 0.4, x1 - 0.4):
        wx, wy = m.at(xx, y1, 6)
        cel(d, Ell(wx, wy, 5, 6), (40, 40, 50), sh=(1.6, 1.0), tone=(24, 24, 32), lw=1.1, hi=(0.6, 0.6), hi_tone=(80, 80, 96))
        Ell(wx, wy, 1.8, 2.2).draw(d, fill=STEEL_LIT)
    box(d, m, x0 - 0.05, y0, x1 + 0.05, y1 + 0.18, 32, 35, WOOD, top=lit(WOOD, 0.6), lw=1.1)
    # the pots on its top, steaming; the bowl waiting on the counter, its chopsticks across it
    for (u, r) in ((-1.6, 0.22), (-1.0, 0.18)):
        drum(d, m, u, -0.1, r, 35, 45, POT, lw=1.1)
    for u in (-0.4, -0.15):
        bx, by = m.at(u, 0.05, 35)
        cel(d, Poly(arc_pts(bx, by - 3, 5, 3.6, 0, 180, 8)), (240, 240, 236), sh=(1.4, 0.0), tone=(200, 200, 214), lw=0.9)
        Ell(bx, by - 3, 4.4, 1.4).draw(d, fill=(214, 120, 60) if u < -0.2 else (250, 230, 170))
    bx, by = m.at(-0.15, 0.05, 35)
    d.line([(bx - 6, by - 6), (bx + 5, by - 3)], fill=(140, 96, 60), width=0.9)
    d.line([(bx - 6, by - 5), (bx + 5, by - 2)], fill=(140, 96, 60), width=0.9)
    # stools before it
    for xx in (-1.7, -0.6):
        sx, sy = m.at(xx, 0.42)
        stroke(d, [(sx, sy), (sx, sy - 12)], 1.8, STEEL_DEEP)
        cel(d, Ell(sx, sy - 12, 4.6, 2.0), CART_RED, sh=(0.0, 0.8), tone=shade(CART_RED, 0.7), lw=0.9)
    # the awning: a slope of stripes from the poles' tops down toward us, a scalloped edge, curtains hung from it
    z0, z1 = 70, 58
    aw = Poly([m.at(x0 - 0.1, y0, z0), m.at(x1 + 0.1, y0, z0), m.at(x1 + 0.1, y1 + 0.35, z1), m.at(x0 - 0.1, y1 + 0.35, z1)])

    def awning(L):
        aw.draw(L, fill=AWNING_B)
        clipped(L, aw, lambda l: [Poly([m.at(x0 - 0.1 + k * 0.4, y0, z0), m.at(x0 + 0.1 + k * 0.4, y0, z0), m.at(x0 + 0.1 + k * 0.4, y1 + 0.35, z1),
                                        m.at(x0 - 0.1 + k * 0.4, y1 + 0.35, z1)]).draw(l, fill=AWNING_A) for k in range(0, 7)])
        M = L.sub()
        aw.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (14.0, 0.0), (0.0, 4.0), shade_rgb=(200, 186, 214), core_rgb=None, reflect_rgb=None, lit_rgb=(60, 50, 40))
    done(d, awning, rim=0, deep=0, lw=1.3, line=ink(AWNING_A))
    # the curtains: four short panels of indigo, a white fish on the middle two
    for k in range(4):
        u0 = x0 + 0.15 + k * 0.62
        u1 = u0 + 0.52
        p0, p1 = m.at(u0, y1 + 0.35, z1), m.at(u1, y1 + 0.35, z1)
        cur = Poly([p0, p1, (p1[0], p1[1] + 9), (p0[0], p0[1] + 9)])
        cel(d, cur, (46, 56, 110), sh=(2.0, 0.0), tone=(30, 36, 80), lw=0.9, line_color=(20, 24, 56))
        if k in (1, 2):
            fx_, fy_ = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + 4.5
            Poly(arc_pts(fx_, fy_, 3.0, 1.6, 0, 360, 10)).draw(d, fill=(240, 240, 236))
            Poly([(fx_ + 2.6, fy_), (fx_ + 4.6, fy_ - 1.6), (fx_ + 4.6, fy_ + 1.6)]).draw(d, fill=(240, 240, 236))
            Ell(fx_ - 1.6, fy_ - 0.3, 0.4, 0.4).draw(d, fill=(46, 56, 110))
    for k in range(13):
        px, py = m.at(x0 - 0.1 + k * 0.2, y1 + 0.35, z1)
        cel(d, Poly(arc_pts(px + 2, py, 2.0, 2.6, 0, 180, 5)), AWNING_A if k % 2 == 0 else AWNING_B, sh=None, lw=0.6)
    # the paper lantern hung from the awning's near edge
    lx, ly = m.at(-1.75, y1 + 0.35, z1)
    d.line([(lx, ly), (lx, ly + 4)], fill=(40, 30, 30), width=0.8)
    lan = Ell(lx, ly + 11, 6.4, 7.4)
    cel(d, lan, LANTERN, sh=(2.6, 0.0), tone=shade(LANTERN, 0.6), lw=1.1, line_color=(110, 30, 20), hi=(1.0, 0.0), hi_tone=(255, 200, 150))
    for k in (-3, 0, 3):
        d.line(arc_pts(lx, ly + 11 + k, 6.2 * math.sqrt(1 - (k / 7.4) ** 2), 1.0, 0, 180, 6), fill=shade(LANTERN, 0.8), width=0.6)
    for k in (3.6, 18.4):
        cel(d, RRect(lx - 3, ly + k - 1, lx + 3, ly + k + 1, 0.5), (40, 30, 30), sh=None, lw=0.5)
    if g is not None:
        glow_dot(g, lx, ly + 11, 18, (255, 120, 70))
        Ell(lx, ly + 11, 5.4, 6.4).draw(g, fill=(255, 200, 150, 200))
        glow_dot(g, m.at(-1.3, 0.05, 50)[0], m.at(-1.3, 0.05, 50)[1], 10, (255, 200, 140))
