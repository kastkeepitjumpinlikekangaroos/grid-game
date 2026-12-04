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

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from landmarks_metropolis import (COOLANT, GLASS_DARK, GUNMETAL, HAZARD, HOLO, HOLO_PALE, HOLO_PINK, HOLO_PINK_PALE,  # noqa: F401
                                  NEON_AMBER, STEEL, STEEL_DEEP, STEEL_LIT, STEEL_SHADE)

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
    """The `k`th of the screen's four pictures inside its box: a face, a bottle, a bowl of noodles, a car. No words."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bgs = ((255, 76, 196), (60, 200, 255), (255, 170, 60), (140, 110, 255))
    Poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]).draw(d, fill=bgs[k])
    dark = (40, 20, 60)
    if k == 0:
        # a face in profile, looking right, its lips red
        Poly([(cx - 8, y1), (cx - 9, cy + 2), (cx - 6, cy - 8), (cx, cy - 10), (cx + 5, cy - 7), (cx + 6, cy - 2), (cx + 8, cy + 1),
              (cx + 6, cy + 3), (cx + 6, cy + 6), (cx + 2, cy + 8), (cx + 1, y1)]).draw(d, fill=(255, 226, 236))
        Poly([(cx - 9, cy - 9), (cx + 2, cy - 12), (cx + 6, cy - 6), (cx - 4, cy - 4), (cx - 11, y1)]).draw(d, fill=dark)
        Ell(cx + 5, cy + 4.5, 1.6, 0.9).draw(d, fill=(220, 20, 70))
        Ell(cx + 3, cy - 3, 1.0, 0.8).draw(d, fill=dark)
    elif k == 1:
        # a bottle, a fizz of bubbles off it
        Poly([(cx - 2, cy - 11), (cx + 2, cy - 11), (cx + 2, cy - 6), (cx + 5, cy - 2), (cx + 5, cy + 10), (cx - 5, cy + 10), (cx - 5, cy - 2),
              (cx - 2, cy - 6)]).draw(d, fill=(30, 120, 80))
        Poly([(cx - 5, cy + 1), (cx + 5, cy + 1), (cx + 5, cy + 6), (cx - 5, cy + 6)]).draw(d, fill=(255, 250, 220))
        for (u, v, r) in ((-9, -6, 1.4), (-11, 0, 1.0), (8, -9, 1.2), (10, -2, 0.9)):
            Ell(cx + u, cy + v, r, r).draw(d, fill=(255, 255, 255))
    elif k == 2:
        # a bowl of noodles, steam over it, chopsticks
        Poly(arc_pts(cx, cy + 1, 10, 8, 0, 180, 10)).draw(d, fill=(230, 50, 50))
        Ell(cx, cy + 1, 10, 2.4).draw(d, fill=(255, 230, 160))
        d.line([(cx + 2, cy - 1), (cx + 10, cy - 10)], fill=dark, width=1.0)
        d.line([(cx + 4, cy - 1), (cx + 12, cy - 9)], fill=dark, width=1.0)
        for u in (-5, 0):
            d.line([(cx + u, cy - 3), (cx + u - 2, cy - 7), (cx + u, cy - 11)], fill=(255, 255, 255), width=1.0)
    else:
        # a sports car, side on, its wheels
        Poly([(cx - 12, cy + 5), (cx - 12, cy + 1), (cx - 5, cy - 1), (cx - 1, cy - 5), (cx + 6, cy - 5), (cx + 11, cy), (cx + 13, cy + 5)]).draw(d, fill=(255, 240, 80))
        Poly([(cx - 3, cy - 1), (cx, cy - 4), (cx + 5, cy - 4), (cx + 8, cy - 1)]).draw(d, fill=(40, 60, 120))
        for u in (-7, 7):
            Ell(cx + u, cy + 5, 2.6, 2.6).draw(d, fill=dark)
        d.line([(x0 + 2, cy + 8), (x1 - 2, cy + 8)], fill=(255, 255, 255), width=0.8)


@curio("metropolis_pylon", size=(68, 158), anchor=(34, 144), cells=rect(1, 1), lands=("strip",), many=5, frames=4, fps=1.5,
       lights=[dict(x=0, y=-2, w=90, rgb=(1.0, 0.45, 0.85), a=0.4, mode="pulse")])
def metropolis_pylon(d, g, m):
    """An ad pylon: a mast of dark steel on a concrete foot, a screen on its top in a frame of neon cycling through its
    four pictures, one a frame, the light of it on the wet street at its foot."""
    x, y = m.at(0, 0)
    _wet(d, x, y + 2, 24, HOLO_PINK, 50)
    pool(d, x + 2, y + 2, 12, 5, 70)
    box(d, m, -0.25, -0.25, 0.25, 0.25, 0, 8, CONCRETE, lw=1.2)
    stroke(d, [(x, y - 6), (x, y - 92)], 5.0, ink(GUNMETAL))
    stroke(d, [(x, y - 6), (x, y - 92)], 3.4, GUNMETAL)
    d.line([(x - 1, y - 8), (x - 1, y - 90)], fill=STEEL, width=0.8)
    # the screen in its case, a tube of neon round it
    x0, y0, x1, y1 = x - 28, y - 138, x + 28, y - 92
    cel(d, RRect(x0 - 3, y0 - 3, x1 + 3, y1 + 3, 3), STEEL_DEEP, sh=(0.0, -2.0), tone=GUNMETAL, lw=1.4)
    _picture(d, m.frame, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    RRect(x0 - 1, y0 - 1, x1 + 1, y1 + 1, 2).draw(d, fill=None, outline=HOLO, width=1.6)
    RRect(x0 - 1, y0 - 1, x1 + 1, y1 + 1, 2).draw(d, fill=None, outline=HOLO_PALE, width=0.6)
    # its bracing struts
    for s in (-1, 1):
        stroke(d, [(x, y - 76), (x + s * 18, y1 + 3)], 1.6, GUNMETAL)


# -- The server kiosk ---------------------------------------------------------------------------------------

@curio("metropolis_kiosk", size=(76, 128), anchor=(40, 112), cells=rect(1, 1), lands=("stacks",), many=5,
       glow=dict(period=700, lo=0.2, hi=1.0),
       lights=[dict(x=0, y=-2, w=70, rgb=(0.45, 1.0, 0.75), a=0.35, mode="flicker")],
       emit=[dict(x=6, y=-96, sx=3, sy=2, kind="mist", rate=2.0, rgb=(0.62, 0.66, 0.74))])
def metropolis_kiosk(d, g, m):
    """A black monolith of server racks on a plinth, three columns of lamps green, cyan and amber blinking down its
    face, cables coiled out of its foot; a vent on its top steaming in the rain."""
    x, y = m.at(0, 0)
    _wet(d, x, y + 2, 22, LED_GREEN, 40)
    pool(d, x + 3, y + 2, 18, 7, 74)
    box(d, m, -0.42, -0.42, 0.42, 0.42, 0, 6, CONCRETE, lw=1.2)
    _, lf, rf = box(d, m, -0.34, -0.34, 0.34, 0.34, 6, 86, RACK, top=GUNMETAL, left=RACK, right=shade(RACK, 0.6), lw=1.4)
    # the lamps down its lit face (left) and a few on its right, in rows
    for row in range(12):
        zz = 14 + row * 6
        for (k, t) in enumerate((0.2, 0.45, 0.7)):
            col = (LED_GREEN, LED_CYAN, LED_AMBER)[(row + k * 2) % 3]
            px, py = m.at(-0.34 + 0.68 * t, 0.34, zz)
            on = (row * 5 + k * 3) % 4 != 0
            Poly([(px - 2.4, py - 0.6), (px + 1.2, py + 1.2), (px + 1.2, py + 2.2), (px - 2.4, py + 0.4)]).draw(
                d, fill=col if on else shade(col, 1.6))
            if g is not None and on:
                glow_dot(g, px - 0.6, py + 0.8, 3.4, col)
        qx, qy = m.at(0.34, 0.0, zz)
        if row % 3 == 1:
            Ell(qx, qy, 0.9, 0.9).draw(d, fill=LED_CYAN)
    clipped(d, rf, lambda L: [L.line([m.at(0.34, 0.34 - 0.17 * k, 8), m.at(0.34, 0.34 - 0.17 * k, 84)], fill=GUNMETAL, width=0.6) for k in range(1, 4)])
    # the vent on the top
    vx, vy = m.at(0.08, -0.05, 86)
    cel(d, RRect(vx - 6, vy - 8, vx + 6, vy, 1.5), GUNMETAL, sh=(1.5, 0.0), lw=1.0)
    for k in (-3, 0, 3):
        d.line([(vx + k, vy - 7), (vx + k, vy - 1)], fill=STEEL_DEEP, width=0.8)
    # cables out of its foot, coiling on the ground
    for (col, a, b) in (((60, 60, 72), (-0.2, 0.36), (-0.55, 0.45)), ((200, 60, 60), (0.0, 0.36), (0.3, 0.48)),
                        ((60, 110, 200), (0.15, 0.36), (0.45, 0.2))):
        p0, p1 = m.at(a[0], a[1], 4), m.at(b[0], b[1])
        stroke(d, [p0, ((p0[0] + p1[0]) / 2, p1[1] + 2), p1], 1.8, col)


# -- The vent stack -----------------------------------------------------------------------------------------

@curio("metropolis_vent", size=(100, 128), anchor=(50, 112), cells=rect(2, 2), lands=("reactor",), many=4, frames=4, fps=6,
       lights=[dict(x=0, y=-4, w=100, rgb=(1.0, 0.7, 0.2), a=0.4, mode="pulse")],
       emit=[dict(x=0, y=-88, sx=10, sy=4, kind="mist", rate=3.0, rgb=(0.78, 0.80, 0.84))])
def metropolis_vent(d, g, m):
    """A squat cooling tower of stained concrete, its waist drawn in, hazard stripes round its foot, steam rolling off
    its mouth; a hazard lamp on its rim turning, its beam sweeping round over the four frames."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 38, 14, 70)
    prof = [(0, 30), (10, 26), (30, 21), (48, 19), (62, 21), (70, 23)]
    lathe(d, m, -0.5, -0.5, prof, CONCRETE, lw=1.4)
    # hazard stripes round its foot
    for k in range(9):
        a0 = 10 + k * 18
        if k % 2 == 0:
            Poly(arc_pts(cx, cy - 4, 28.4, 14.2, a0, a0 + 12, 4) + arc_pts(cx, cy - 12, 25.6, 12.8, a0 + 12, a0, 4)).draw(d, fill=HAZARD)
    # streaks of rain and stain down it
    for u in (-14, -6, 4, 12):
        d.line([(cx + u * 0.75, cy - 64), (cx + u, cy - 16)], fill=shade(CONCRETE, 0.4), width=0.7)
    # its mouth: dark inside, steam lit faintly
    mx, my = cx, cy - 70
    cel(d, Ell(mx, my, 21, 10.5), (40, 42, 54), sh=None, lw=1.2, line_color=ink(CONCRETE))
    cel(d, Ell(mx, my + 2, 15, 6), (180, 186, 200), sh=None, lw=0.0, line=False)
    # the lamp on its rim at the front, its beam sweeping round
    lx, ly = mx + 14, my + 7
    a = m.phase * 2 * math.pi
    s = math.cos(a)
    beam = Poly([(lx, ly - 5), (lx + 34 * s - 4, ly - 12), (lx + 34 * s + 4, ly + 2)])
    over(d, beam, (255, 200, 80, int(60 + 50 * abs(math.sin(a)))))
    cel(d, RRect(lx - 3.4, ly - 2, lx + 3.4, ly + 2, 0.8), STEEL_DEEP, sh=None, lw=0.8)
    cel(d, Poly(arc_pts(lx, ly - 2, 3.2, 4.4, 180, 360, 8)), NEON_AMBER if s > -0.3 else shade(NEON_AMBER, 0.8), sh=None, lw=0.8,
        line_color=(120, 70, 20))
    Ell(lx + 1.4 * s, ly - 4, 1.2, 1.4).draw(d, fill=(255, 250, 220))


# -- The sprinkler ------------------------------------------------------------------------------------------

@curio("metropolis_sprinkler", size=(104, 96), anchor=(52, 82), cells=rect(2, 2), lands=("greenbelt",), many=5, frames=4, fps=8,
       lights=[dict(x=0, y=-6, w=90, rgb=(0.45, 0.9, 1.0), a=0.35, mode="pulse")],
       emit=[dict(x=0, y=-44, sx=20, sy=8, kind="falls", rate=3.0, rgb=(0.74, 0.90, 1.0))])
def metropolis_sprinkler(d, g, m):
    """A square planter of concrete with neon strips along its foot, shrubs in it, and in its middle a sprinkler head
    on a stalk spinning its three arms (a third of a turn over the frames), water flung out in arcs and falling;
    lit from below."""
    cx, cy = m.at(-0.5, -0.5)
    _wet(d, cx, cy + 6, 40, HOLO, 46)
    pool(d, cx + 3, cy + 3, 38, 14, 60)
    tp, lf, rf = box(d, m, -1.4, -1.4, 0.4, 0.4, 0, 12, CONCRETE, top=(70, 54, 46), lw=1.3)
    for (a, b) in (((-1.4, 0.4), (0.4, 0.4)), ((0.4, 0.4), (0.4, -1.4))):
        d.line([m.at(a[0], a[1], 2), m.at(b[0], b[1], 2)], fill=HOLO, width=1.6)
        d.line([m.at(a[0], a[1], 2), m.at(b[0], b[1], 2)], fill=HOLO_PALE, width=0.6)
    # shrubs round its rim, lit from under
    for (u, v) in ((-1.1, -1.1), (0.1, -1.1), (-1.1, 0.1), (0.1, 0.1)):
        bx, by = m.at(u, v, 12)
        blob(d, [Ell(bx, by - 6, 9, 7), Ell(bx - 5, by - 3, 6, 5), Ell(bx + 5, by - 3, 6, 5)], LEAF, sh=(2.4, -1.6), tone=LEAF_DARK,
             lw=1.1)
        Ell(bx + 2, by - 1, 5, 1.6).draw(d, fill=(110, 220, 210))
    # the sprinkler: its stalk, the head and three arms spinning, arcs of water off their ends
    hx, hy = m.at(-0.5, -0.5, 34)
    stroke(d, [m.at(-0.5, -0.5, 12), (hx, hy)], 2.4, STEEL)
    turn = m.phase * 2 * math.pi / 3
    for k in range(3):
        a = turn + k * 2 * math.pi / 3
        ex, ey = hx + 9 * math.cos(a), hy + 4.5 * math.sin(a)
        stroke(d, [(hx, hy), (ex, ey)], 1.8, STEEL_LIT)
        # the arc: out and down, bending with the spin
        pts = []
        for j in range(1, 9):
            t = j / 8.0
            r = 9 + 34 * t
            b = a + 0.5 * t
            pts.append((hx + r * math.cos(b), hy + r * 0.5 * math.sin(b) - 18 * t * (1 - t) * 2 + 22 * t * t))
        for (j, (px, py)) in enumerate(pts):
            Ell(px, py, 1.6 - j * 0.08, 1.6 - j * 0.08).draw(d, fill=SPRAY)
    cel(d, Ell(hx, hy, 3.2, 2.2), STEEL_LIT, sh=None, lw=0.8)


# -- The dock crane -----------------------------------------------------------------------------------------

@curio("metropolis_crane", size=(128, 180), anchor=(70, 162), cells=rect(3, 1), lands=("docks",), many=5, sway=4.0,
       glow=dict(period=1200, lo=0.1, hi=1.0),
       lights=[dict(x=-20, y=-4, w=110, rgb=(1.0, 0.35, 0.3), a=0.35, mode="pulse")])
def metropolis_crane(d, g, m):
    """A small gantry crane: two legs of yellow steel braced across, a beam over them with a trolley on it, a hook
    hanging on its cable from the trolley, a warning lamp blinking on the beam's end."""
    cx, cy = m.at(-1.0, 0)
    _wet(d, cx, cy + 3, 46, CRANE_YELLOW, 30)
    pool(d, cx + 3, cy + 3, 54, 12, 64)
    top = 112
    legs = (-2.25, 0.25)
    for xx in legs:
        p0, p1 = m.at(xx, 0), m.at(xx, 0, top)
        box(d, m, xx - 0.12, -0.12, xx + 0.12, 0.12, 0, 6, STEEL_DEEP, lw=1.0)
        stroke(d, [p0, p1], 5.6, ink(CRANE_YELLOW))
        stroke(d, [p0, p1], 4.0, CRANE_YELLOW)
        d.line([(p0[0] - 1, p0[1] - 4), (p1[0] - 1, p1[1] + 2)], fill=lit(CRANE_YELLOW, 0.5), width=0.9)
    # the cross-bracing between the legs
    a0, a1 = m.at(legs[0], 0, 20), m.at(legs[1], 0, 70)
    b0, b1 = m.at(legs[0], 0, 70), m.at(legs[1], 0, 20)
    for (p, q) in ((a0, a1), (b0, b1)):
        stroke(d, [p, q], 2.0, shade(CRANE_YELLOW, 0.8))
    # the beam over them, and its stripes at the ends
    beam = Poly([m.at(legs[0] - 0.3, 0, top + 10), m.at(legs[1] + 0.3, 0, top + 10), m.at(legs[1] + 0.3, 0, top - 2),
                 m.at(legs[0] - 0.3, 0, top - 2)])
    cel(d, beam, CRANE_YELLOW, sh=(0.0, -3.0), tone=shade(CRANE_YELLOW, 0.8), lw=1.4)
    clipped(d, beam, lambda L: [L.line([m.at(legs[1] + 0.3 - k * 0.1, 0, top + 12), m.at(legs[1] + 0.2 - k * 0.1, 0, top - 4)],
                                       fill=(40, 40, 50), width=2.2) for k in range(0, 4)])
    # the trolley, the cable and the hook
    tx, ty = m.at(-1.2, 0, top - 2)
    cel(d, RRect(tx - 8, ty - 2, tx + 8, ty + 6, 1.5), STEEL, sh=(2.0, 0.0), lw=1.1)
    hy = ty + 62
    for s in (-2, 2):
        d.line([(tx + s, ty + 6), (tx + s * 0.5, hy - 6)], fill=STEEL_DEEP, width=0.9)
    cel(d, RRect(tx - 6, hy - 7, tx + 6, hy, 1.5), HAZARD, sh=(2.0, 0.0), lw=1.1)
    d.line(arc_pts(tx + 1, hy + 6, 4.4, 5.4, 300, 600, 12)[:10], fill=STEEL_DEEP, width=3.0)
    d.line(arc_pts(tx + 1, hy + 6, 4.4, 5.4, 300, 600, 12)[:10], fill=STEEL_LIT, width=1.6)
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
    """A street stall on wheels: a red cart with a counter and stools before it, steaming pots on its top, a striped
    awning over it on two poles and a red paper lantern hung from the awning's edge, lit."""
    cx, cy = m.at(-1.0, 0)
    _wet(d, cx, cy + 3, 46, LANTERN, 46)
    pool(d, cx + 3, cy + 3, 54, 13, 66)
    x0, x1, y0, y1 = -2.3, 0.3, -0.35, 0.2
    # the poles at the back, then the cart
    for xx in (x0 + 0.1, x1 - 0.1):
        stroke(d, [m.at(xx, y0), m.at(xx, y0, 70)], 2.2, STEEL_DEEP)
    _, lf, rf = box(d, m, x0, y0, x1, y1, 6, 32, CART_RED, lw=1.3)
    clipped(d, lf, lambda L: L.line([m.at(x0, y1, 26), m.at(x1, y1, 26)], fill=NEON_AMBER, width=1.4))
    for xx in (x0 + 0.4, x1 - 0.4):
        wx, wy = m.at(xx, y1, 6)
        cel(d, Ell(wx, wy, 5, 6), (40, 40, 50), sh=None, lw=1.0)
        Ell(wx, wy, 1.6, 2.0).draw(d, fill=STEEL)
    box(d, m, x0 - 0.05, y0, x1 + 0.05, y1 + 0.18, 32, 35, WOOD, lw=1.0)
    # the pots on its top, steaming
    for (u, r) in ((-1.6, 0.22), (-1.0, 0.18)):
        drum(d, m, u, -0.1, r, 35, 45, POT, lw=1.0)
    for u in (-0.4, -0.15):
        bx, by = m.at(u, 0.05, 35)
        cel(d, Poly(arc_pts(bx, by - 3, 5, 3.6, 0, 180, 8)), (240, 240, 236), sh=None, lw=0.8)
    # stools before it
    for xx in (-1.7, -0.6):
        sx, sy = m.at(xx, 0.42)
        stroke(d, [(sx, sy), (sx, sy - 12)], 1.6, STEEL_DEEP)
        cel(d, Ell(sx, sy - 12, 4.6, 2.0), CART_RED, sh=None, lw=0.9)
    # the awning: a slope of stripes from the poles' tops down toward us
    z0, z1 = 70, 58
    aw = Poly([m.at(x0 - 0.1, y0, z0), m.at(x1 + 0.1, y0, z0), m.at(x1 + 0.1, y1 + 0.35, z1), m.at(x0 - 0.1, y1 + 0.35, z1)])
    cel(d, aw, AWNING_B, sh=None, lw=1.3)
    clipped(d, aw, lambda L: [Poly([m.at(x0 - 0.1 + k * 0.4, y0, z0), m.at(x0 + 0.1 + k * 0.4, y0, z0), m.at(x0 + 0.1 + k * 0.4, y1 + 0.35, z1),
                                    m.at(x0 - 0.1 + k * 0.4, y1 + 0.35, z1)]).draw(L, fill=AWNING_A) for k in range(0, 7)])
    for k in range(13):
        px, py = m.at(x0 - 0.1 + k * 0.2, y1 + 0.35, z1)
        cel(d, Poly(arc_pts(px + 2, py, 2.0, 2.6, 0, 180, 5)), AWNING_A if k % 2 == 0 else AWNING_B, sh=None, lw=0.6)
    # the paper lantern hung from the awning's near edge
    lx, ly = m.at(-1.75, y1 + 0.35, z1)
    d.line([(lx, ly), (lx, ly + 4)], fill=(40, 30, 30), width=0.8)
    lan = Ell(lx, ly + 11, 6.4, 7.4)
    cel(d, lan, LANTERN, sh=(1.6, 0.0), tone=shade(LANTERN, 0.6), lw=1.0, line_color=(110, 30, 20))
    for k in (-3, 0, 3):
        d.line(arc_pts(lx, ly + 11 + k, 6.2 * math.sqrt(1 - (k / 7.4) ** 2), 1.0, 0, 180, 6), fill=shade(LANTERN, 0.8), width=0.5)
    for k in (3.6, 18.4):
        cel(d, RRect(lx - 3, ly + k - 1, lx + 3, ly + k + 1, 0.5), (40, 30, 30), sh=None, lw=0.5)
    if g is not None:
        glow_dot(g, lx, ly + 11, 18, (255, 120, 70))
        Ell(lx, ly + 11, 5.4, 6.4).draw(g, fill=(255, 200, 150, 200))
        glow_dot(g, m.at(-1.3, 0.05, 50)[0], m.at(-1.3, 0.05, 50)[1], 10, (255, 200, 140))
