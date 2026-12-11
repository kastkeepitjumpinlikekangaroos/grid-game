"""The Colony's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Colony
is a frontier world at night: what stands out in its dust is gear the settlers left running, or what came down.

- **The weather station**, in the scrub: a lattice mast, its anemometer's cups spinning (four frames of a third of
  a turn), a red lamp at its top blinking.
- **The rover**, on the dust plain: a six-wheeled rover half buried in a drift, its dish still turning (six frames),
  a solar panel on its back, a dim lamp.
- **The pumpjack**, in the canyons: a drilling pump nodding over its wellhead (six frames), its crank and weights
  turning, a tank beside it.
- **The survey scanner**, among the crystals: a scanner on a tripod, its beam fanned over a clump of crystals, the
  crystals lit by it and giving off motes.
- **The escape pod**, in the salvage: a pod come down hard in a scorched crater, its hatch open, a red beacon
  blinking, a torn cable sparking.
- **The prospector's hab**, anywhere: a small dome, its port lit, an airlock, an antenna, a vent steaming."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, crystal, curio, drum,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from generate_landmarks import band, bez, clip_to, done, mask_of  # noqa: F401
from landmarks_colony import (COOL_PANE, DARK_PANE, DUST, DUST_LIT, FRAME, FRAME_DARK, FRAME_LIT, GUN, GUN_DARK, GUN_LIT,
                              LIVERY, PLATE, PLATE_DARK, PLATE_LIT, RED_LAMP, SOOT, WARM_PANE)

CU = 24.5                      # a cell's length in the units heights are in
SCORCH = (92, 70, 62)
PANEL = (52, 66, 120)
PANEL_LINE = (96, 120, 186)
TANK = (170, 150, 120)
BEAM = (110, 236, 255)
CRYSTALS = ((150, 110, 230), (110, 200, 240), (190, 140, 250))
CABLE = (40, 40, 50)


def _lamp(d, x, y, col, lit_=True, r=2.6):
    """A small round lamp at (x, y): lit, a bright bead with a paler core; out, a dark one."""
    if lit_:
        cel(d, Ell(x, y, r, r), col, sh=None, lw=0.8, line_color=shade(col, 2.0))
        Ell(x - r * 0.3, y - r * 0.3, r * 0.45, r * 0.45).draw(d, fill=(255, 236, 220))
    else:
        cel(d, Ell(x, y, r, r), shade(col, 2.2), sh=None, lw=0.8)


def _drift(d, parts):
    """A drift of the plain's dust heaped over something: one mass of mounds, lit along its top."""
    blob(d, parts, DUST, sh=(0.0, -2.0), tone=DUST_LIT, lw=1.0, line_color=mix(ink(DUST), DUST, 0.45))


# -- The weather station ------------------------------------------------------------------------------------

@curio("colony_weather", size=(72, 162), anchor=(36, 148), cells=rect(1, 1), lands=("scrub",), many=5,
       frames=4, fps=6,
       lights=[dict(x=0, y=-2, w=60, rgb=(1.0, 0.3, 0.25), a=0.3, mode="pulse")])
def colony_weather(d, g, m):
    """A lattice mast on guy wires, an instrument box at its foot, a vane and a little panel on it, an anemometer's
    three cups spinning at its top and a red lamp blinking over them (lit in one frame of four). Redrawn (the sprite
    quality pass, 2026-12-11): the mast's rails bolder and lit down their left, the box and the panel finished, the
    cups bigger, and an orange windsock on its arm filling and flapping with the gusts."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 20, 8, 64)
    top = y - 116
    for (u, v) in ((-17, 1), (16, 2), (2, -7)):
        d.line([(x + u, y + v), (x, top + 14)], fill=(150, 150, 160), width=0.6)
        cel(d, Ell(x + u, y + v, 1.6, 0.9), GUN, sh=None, lw=0.6)
    # the mast: two rails and their zigzag of braces
    l0, l1, r0, r1 = (x - 5, y), (x - 1.8, top), (x + 5, y), (x + 1.8, top)

    def mast(L):
        zz = []
        for i in range(13):
            t = i / 12.0
            side = l0 if i % 2 == 0 else r0
            other = l1 if i % 2 == 0 else r1
            zz.append((side[0] + (other[0] - side[0]) * t, side[1] + (other[1] - side[1]) * t))
        L.line(zz, fill=FRAME, width=1.2)
        stroke(L, [l0, l1], 2.6, FRAME)
        stroke(L, [r0, r1], 2.6, FRAME_DARK)
        stroke(L, [(l0[0] - 0.3, l0[1]), (l1[0] - 0.3, l1[1])], 0.9, FRAME_LIT)
    done(d, mast, rim=0, deep=0, lw=0.8, line=(36, 40, 58))
    # the instrument box at its foot, a little panel tilted to the sky
    def kit(L):
        box(L, m, -0.36, -0.1, 0.0, 0.3, 0, 14, PLATE, top=PLATE_LIT, right=PLATE_DARK, lw=0, line=False)
        L.line([m.at(-0.36, 0.3, 11), m.at(0.0, 0.3, 11)], fill=LIVERY, width=1.6)
        cel(L, Poly([(x - 20, y - 62), (x - 4, y - 66), (x - 2, y - 56), (x - 18, y - 52)]), PANEL, sh=(0, 1.2), tone=(36, 44, 92), line=False)
        L.line([(x - 11, y - 64), (x - 10, y - 54)], fill=PANEL_LINE, width=0.7)
        L.line([(x - 19, y - 57), (x - 3, y - 61)], fill=PANEL_LINE, width=0.7)
        L.line([(x - 17, y - 61.5), (x - 13, y - 62.5)], fill=(200, 220, 255), width=1.0)
    done(d, kit, rim=0.6, rim_k=0.5, deep=0.6, deep_k=0.5, lw=1.1, line=(36, 40, 58))
    bx, by = m.at(-0.16, 0.3, 7)
    _lamp(d, bx, by, (120, 255, 160), True, 1.2)
    # the windsock on its arm: a cone of orange and white hoops, filled out or slack by the beat of the gusts
    stroke(d, [(x - 1, y - 92), (x + 14, y - 92)], 1.8, FRAME_DARK)
    sx, sy = x + 14, y - 92
    gust = (1.0, 0.75, 0.9, 0.6)[m.frame]
    flap = (0.0, 1.6, -1.0, 2.4)[m.frame]
    ln = 7.4 + 2.6 * gust

    def sock(L):
        prev = None
        for i in range(5):
            t0, t1 = i / 5.0, (i + 1) / 5.0
            def at(t, side):
                r = 3.6 * (1 - 0.45 * t)
                droop = (1 - gust) * 9 * t * t
                return (sx + ln * t, sy + side * r + droop + flap * t * math.sin(t * 3.0))
            seg = Poly([at(t0, -1), at(t1, -1), at(t1, 1), at(t0, 1)])
            cel(L, seg, LIVERY if i % 2 == 0 else (246, 242, 236), sh=(0, 1.2), tone=shade(LIVERY if i % 2 == 0 else (246, 242, 236), 0.7),
                line=False)
        cel(L, Ell(sx, sy, 1.2, 3.8), GUN, sh=None, line=False)
    done(d, sock, rim=0, deep=0, lw=0.9, line=(70, 40, 30))
    # the anemometer: its three arms on a hub, the cups turning (a third of a turn over the frames: they repeat)
    hx, hy = x, top - 2
    stroke(d, [(x, top + 2), (hx, hy)], 2.4, GUN)
    cups = []
    for k in range(3):
        a = m.phase * 2 * math.pi / 3 + k * 2 * math.pi / 3
        cups.append((math.sin(a), a))
    for (dep, a) in sorted(cups):
        cxp, cyp = hx + 13 * math.cos(a), hy + 4.5 * math.sin(a)
        d.line([(hx, hy), (cxp, cyp)], fill=GUN_DARK, width=1.2)
        cel(d, Ell(cxp, cyp, 3.8, 3.2), PLATE, sh=(1.0, 0.4), tone=PLATE_DARK, hi=(0.6, 0.6), hi_tone=PLATE_LIT, lw=0.9,
            line_color=(36, 40, 58))
        if math.cos(a) > 0.1:      # its open side turned toward us
            Ell(cxp + 0.4, cyp, 2.2 * math.cos(a) + 0.3, 2.0).draw(d, fill=GUN_DARK)
    cel(d, Ell(hx, hy, 2.6, 1.8), GUN, sh=None, lw=0.8)
    # the lamp on its spike over the hub: on in the first frame, out in the rest
    stroke(d, [(hx, hy), (hx, hy - 8)], 1.2, GUN_DARK)
    _lamp(d, hx, hy - 10, RED_LAMP, m.frame == 0, 2.6)


# -- The rover ----------------------------------------------------------------------------------------------

@curio("colony_rover", size=(116, 96), anchor=(68, 80), cells=rect(2, 1), lands=("dustplain",), many=5,
       frames=6, fps=4,
       lights=[dict(x=4, y=-4, w=60, rgb=(1.0, 0.78, 0.45), a=0.25)])
def colony_rover(d, g, m):
    """A six-wheeled rover sunk to its axles in a drift of dust, a solar panel on its back, a dim lamp on its nose,
    its dish on its mast still turning round (a whole turn over six frames). Redrawn (the sprite quality pass,
    2026-12-11): its body finished in white plate and livery, its wheels treaded, its panel catching the light, and
    its arm still out before it, holding up a crystal it picked from the dust."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 4, cy + 3, 40, 14, 60)
    x0, x1, y0, y1 = -1.3, 0.3, -0.38, 0.34
    INK = (34, 36, 52)

    def wheel(L, wx, wy, near):
        cel(L, Ell(wx, wy, 6.5, 7.5), SOOT, sh=(1.6, 0.0) if near else None, tone=(44, 40, 50), line=False)
        for k in range(8):
            a = math.radians(k * 45)
            L.line([(wx + 5.0 * math.cos(a), wy + 6.0 * math.sin(a)), (wx + 6.5 * math.cos(a), wy + 7.5 * math.sin(a))], fill=(30, 28, 36), width=1.0)
        Ell(wx, wy, 2.4, 2.8).draw(L, fill=GUN_LIT if near else GUN)
        Ell(wx - 0.6, wy - 0.8, 0.8, 0.9).draw(L, fill=PLATE_LIT)
    for xx in (-1.1, -0.5, 0.1):
        done(d, lambda L, xx=xx: wheel(L, *m.at(xx, y0, 7), False), rim=0, deep=0, lw=1.0, line=INK)

    def body(L):
        _, lf, rf = box(L, m, x0, y0, x1, y1, 6, 22, PLATE, top=PLATE_LIT, right=PLATE_DARK, lw=0, line=False)
        clipped(L, lf, lambda Q: Poly([m.at(x0, y1, 14), m.at(x1, y1, 14), m.at(x1, y1, 18), m.at(x0, y1, 18)]).draw(Q, fill=LIVERY))
        clipped(L, lf, lambda Q: [Q.line([m.at(x0 + k * 0.4, y1, 6), m.at(x0 + k * 0.4, y1, 22)], fill=PLATE_DARK, width=0.7) for k in (1, 2, 3)])
        clipped(L, rf, lambda Q: Poly([m.at(x1, y0, 14), m.at(x1, y1, 14), m.at(x1, y1, 18), m.at(x1, y0, 18)]).draw(Q, fill=shade(LIVERY, 0.6)))
    done(d, body, rim=0.8, rim_k=0.6, deep=0.8, deep_k=0.5, lw=1.4, line=INK)
    for xx in (-1.1, -0.5, 0.1):
        done(d, lambda L, xx=xx: wheel(L, *m.at(xx, y1 + 0.05, 7), True), rim=0, deep=0, lw=1.1, line=INK)
    # its nose's lamp, dim
    lx, ly = m.at(x1, -0.02, 15)
    _lamp(d, lx, ly, WARM_PANE, True, 2.0)
    # the panel: tilted up from its back toward the far side, cells in a grid, the sky's light along its top
    pan = Poly([m.at(-1.25, -0.32, 23), m.at(-0.35, -0.32, 23), m.at(-0.35, -0.55, 34), m.at(-1.25, -0.55, 34)])
    stroke(d, [m.at(-0.8, -0.3, 22), m.at(-0.8, -0.45, 29)], 1.6, GUN_DARK)

    def panel(L):
        cel(L, pan, PANEL, sh=None, line=False)
        clipped(L, pan, lambda Q: [Q.line([m.at(-1.25 + k * 0.225, -0.32, 23), m.at(-1.25 + k * 0.225, -0.55, 34)], fill=PANEL_LINE, width=0.7)
                                   for k in (1, 2, 3)])
        clipped(L, pan, lambda Q: Q.line([m.at(-1.25, -0.435, 28.5), m.at(-0.35, -0.435, 28.5)], fill=PANEL_LINE, width=0.7))
        clipped(L, pan, lambda Q: Poly([m.at(-1.1, -0.5, 33), m.at(-0.9, -0.5, 33), m.at(-1.05, -0.36, 25), m.at(-1.2, -0.36, 25)]).draw(
            Q, fill=(170, 196, 250)))
    done(d, panel, rim=0, deep=0, lw=1.1, line=(26, 30, 64))
    # its arm, out before it, holding up a crystal it picked from the dust
    sh_ = m.at(x1, 0.2, 12)
    el = m.at(x1 + 0.22, 0.32, 22)
    hd = m.at(x1 + 0.4, 0.4, 12)

    def arm(L):
        stroke(L, [sh_, el], 2.4, FRAME)
        stroke(L, [el, hd], 2.0, FRAME)
        stroke(L, [(sh_[0] - 0.5, sh_[1] - 0.5), (el[0] - 0.5, el[1] - 0.5)], 0.8, FRAME_LIT)
        cel(L, Ell(el[0], el[1], 1.8, 1.8), GUN, sh=None, line=False)
        L.line([(hd[0] - 2.6, hd[1] - 1), (hd[0] - 2.6, hd[1] + 3)], fill=GUN, width=1.2)
        L.line([(hd[0] + 2.6, hd[1] - 1), (hd[0] + 2.6, hd[1] + 3)], fill=GUN, width=1.2)
    done(d, arm, rim=0, deep=0, lw=0.8, line=INK)
    cel(d, Poly([(hd[0] - 2.2, hd[1] + 2), (hd[0] - 1, hd[1] - 5), (hd[0] + 1.6, hd[1] - 3.5), (hd[0] + 2.2, hd[1] + 2)]), (130, 220, 250),
        sh=(1.0, 0), tone=(70, 150, 210), lw=0.8, line_color=(30, 60, 110))
    d.point((hd[0] - 1.0, hd[1] - 2.6), fill=(240, 255, 255))
    # dust drifted up its side and over its wheels
    mound = [m.at(-1.45, y1 + 0.12, 0)]
    for (k, xx) in enumerate((-1.4, -1.2, -0.95, -0.7, -0.45, -0.2, 0.05)):
        mound.append(m.at(xx, y1 + 0.02, (13, 11, 12, 9, 8, 6, 4)[k]))
    mound += [m.at(0.15, y1 + 0.12, 0), m.at(-0.6, y1 + 0.3, 0)]
    _drift(d, [Poly(mound), Ell(*m.at(-1.42, -0.05, 4), 7, 8)])
    # the mast and its dish, turning
    mx, my = m.at(0.0, 0.0, 22)
    hy = my - 26
    stroke(d, [(mx, my), (mx, hy)], 2.4, GUN_DARK)
    a = m.phase * 2 * math.pi
    face, side = math.cos(a), math.sin(a)       # how much of its bowl is turned toward us; which way it leans
    rx = 1.8 + 10.5 * abs(face)
    dish = Ell(mx + side * 3.5, hy, rx, 11)
    if face > 0:
        cel(d, dish, PLATE_LIT, sh=(rx * 0.25, 0), tone=PLATE, lw=1.2, line_color=INK)
        Ell(mx + side * 3.5 + 0.8, hy + 0.8, rx * 0.72, 8).draw(d, fill=PLATE_DARK)
        Ell(mx + side * 3.5 - rx * 0.2, hy - 2.5, rx * 0.25, 2.0).draw(d, fill=PLATE)
        stroke(d, [(mx + side * 3.5, hy), (mx + side * 11, hy - 1)], 1.0, GUN_DARK)
        cel(d, Ell(mx + side * 11, hy - 1, 1.6, 1.6), GUN, sh=None, lw=0.6)
    else:
        stroke(d, [(mx + side * 11, hy - 1), (mx + side * 3.5, hy)], 1.0, GUN_DARK)
        cel(d, dish, PLATE_DARK, sh=(rx * 0.4, 0.0), tone=GUN, lw=1.2, line_color=INK)
    cel(d, Ell(mx, hy, 2.0, 2.0), GUN, sh=None, lw=0.7)


# -- The pumpjack -------------------------------------------------------------------------------------------

@curio("colony_pumpjack", size=(112, 104), anchor=(66, 88), cells=rect(3, 2), lands=("canyons",), many=5,
       frames=6, fps=6)
def colony_pumpjack(d, g, m):
    """A drilling pump nodding over its wellhead: its walking beam on an A-frame, a horse's head at its front over
    the rod, its crank and weights turning at its back; a squat tank behind with a ladder up it. Redrawn (the sprite
    quality pass, 2026-12-11): every part finished and inked, the beam in the settlers' orange with its light along
    its top, its nod deeper, and a black pool of what it pumps glistening round the wellhead, a drum of it beside."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 50, 19, 60)
    INK = (34, 36, 52)
    # the tank, behind on the right, a ladder up its side
    def tank(L):
        drum(L, m, -0.1, -1.0, 0.42, 0, 30, TANK, top=lit(TANK, 0.6), lw=0)
        tx, ty = m.at(-0.1, -1.0, 22)
        L.line(arc_pts(tx, ty, 16.8, 8.4, 10, 170, 12), fill=LIVERY, width=2.4)
        lx, ly = m.at(-0.1, -0.58, 0)
        for u in (-2.6, 2.6):
            L.line([(lx + u - 4, ly), (lx + u - 4, ly - 30)], fill=GUN_DARK, width=0.9)
        for z in range(4, 30, 5):
            L.line([(lx - 6.6, ly - z), (lx - 1.4, ly - z)], fill=GUN_DARK, width=0.8)
    done(d, tank, rim=0.8, rim_k=0.6, deep=1.0, deep_k=0.5, lw=1.3, line=INK)
    # the black pool round the wellhead, glistening, and a drum of it by the frame
    wx0, wy0 = m.at(0.32, 0.05)
    cel(d, Ell(wx0 - 2, wy0 + 1, 13, 4.6), (28, 24, 34), sh=None, lw=0.6, line_color=(18, 16, 22))
    d.line(arc_pts(wx0 - 4, wy0 + 0.5, 8, 2.6, 200, 300, 6), fill=(120, 130, 170), width=0.8)
    d.point((wx0 + 3, wy0 + 2), fill=(200, 210, 240))
    phi = m.phase * 2 * math.pi
    th = 0.34 * math.sin(phi)
    PX, PZ = -1.0, 44.0

    def beam(s, h=0.0):
        """The point `s` cells along the beam from its pivot (forward is +x) and `h` units off it."""
        return m.at(PX + s * math.cos(th) - h * math.sin(th) / CU, 0.0, PZ + s * CU * math.sin(th) + h * math.cos(th))
    # the far leg of the A-frame, then the gearbox, its crank (an arm with a weight at its end) turning
    stroke(d, [m.at(-1.0, -0.35, 0), m.at(PX, 0, PZ)], 3.0, FRAME_DARK)
    done(d, lambda L: box(L, m, -2.3, -0.3, -1.8, 0.2, 0, 14, GUN, top=GUN_LIT, right=GUN_DARK, lw=0, line=False), rim=0.6, rim_k=0.5,
         deep=0.6, deep_k=0.5, lw=1.2, line=INK)
    kx, ky = m.at(-2.05, 0.2, 16)
    tail = beam(-1.05)
    pin = (kx + 10 * math.cos(phi + 1.2), ky - 10 * math.sin(phi + 1.2))
    wx_, wy_ = kx - 9 * math.cos(phi + 1.2), ky + 9 * math.sin(phi + 1.2)

    def crank(L):
        stroke(L, [(wx_, wy_), pin], 3.0, LIVERY)
        cel(L, Ell(wx_, wy_, 6, 6), GUN_DARK, sh=(1.5, 1.0), tone=(40, 42, 60), hi=(0.8, 0.8), hi_tone=GUN, line=False)
        cel(L, Ell(kx, ky, 2.4, 2.4), GUN_LIT, sh=None, line=False)
    done(d, crank, rim=0, deep=0, lw=1.0, line=INK)
    # the pitman arm up to the beam's tail
    stroke(d, [pin, tail], 2.6, INK)
    stroke(d, [pin, tail], 1.4, FRAME)
    cel(d, Ell(pin[0], pin[1], 1.6, 1.6), GUN, sh=None, lw=0.6)

    # the beam and its horse's head, drawn as one plate turned about its pivot
    def walker(L):
        pl = Poly([beam(-1.15, -2), beam(1.0, -2), beam(1.0, 3), beam(-1.15, 3)])
        cel(L, pl, LIVERY, sh=None, line=False)
        L.line([beam(-1.1, 2.2), beam(1.0, 2.2)], fill=lit(LIVERY, 0.7), width=1.0)
        L.line([beam(-1.1, -1.2), beam(1.0, -1.2)], fill=shade(LIVERY, 0.6), width=1.0)
        head = Poly([beam(0.95, 5), beam(1.25, 3), beam(1.42, -4), beam(1.4, -14), beam(1.3, -22), beam(1.12, -22), beam(1.2, -10),
                     beam(0.95, -4)])
        cel(L, head, LIVERY, sh=(1.8, 0.0), tone=shade(LIVERY, 0.6), hi=(0.8, 0), hi_tone=lit(LIVERY, 0.7), line=False)
        cel(L, Ell(*beam(-1.0, 0.5), 2.4, 2.4), GUN_DARK, sh=None, line=False)
    done(d, walker, rim=0.8, rim_k=0.6, deep=0.8, deep_k=0.5, lw=1.3, line=(80, 36, 20))
    # the rod hanging straight down from the head's face to the wellhead
    rx_, ry_ = beam(1.33, -22)
    _, wy = m.at(0.32, 0.0, 6)
    d.line([(rx_, ry_), (rx_, wy)], fill=(60, 60, 70), width=1.2)
    d.line([(rx_ - 0.4, ry_), (rx_ - 0.4, wy)], fill=(150, 150, 166), width=0.4)
    done(d, lambda L: box(L, m, 0.2, -0.12, 0.44, 0.12, 0, 6, GUN, top=GUN_LIT, right=GUN_DARK, lw=0, line=False), rim=0, deep=0, lw=1.0,
         line=INK)
    # the near leg of the A-frame and the bearing
    stroke(d, [m.at(-1.0, 0.35, 0), m.at(PX, 0, PZ)], 3.6, INK)
    stroke(d, [m.at(-1.0, 0.35, 0), m.at(PX, 0, PZ)], 2.4, FRAME)
    stroke(d, [m.at(-1.02, 0.35, 0), m.at(PX - 0.02, 0, PZ)], 0.8, FRAME_LIT)
    cel(d, Ell(*m.at(PX, 0, PZ), 2.8, 2.8), GUN, sh=None, lw=0.9, line_color=INK)
    # the drum by the frame
    def barrel(L):
        drum(L, m, -0.35, 0.3, 0.2, 0, 13, (60, 90, 140), top=(100, 130, 180), lw=0)
        bx, by = m.at(-0.35, 0.3, 4)
        L.line(arc_pts(bx, by, 5.6, 2.8, 10, 170, 8), fill=(40, 60, 100), width=0.9)
        bx, by = m.at(-0.35, 0.3, 10)
        L.line(arc_pts(bx, by, 5.6, 2.8, 10, 170, 8), fill=(40, 60, 100), width=0.9)
    done(d, barrel, rim=0.6, rim_k=0.5, deep=0.6, deep_k=0.5, lw=1.1, line=INK)


# -- The survey scanner -------------------------------------------------------------------------------------

@curio("colony_scanner", size=(100, 104), anchor=(62, 90), cells=rect(2, 1), lands=("crystals",), many=4,
       glow=dict(period=1600, lo=0.2, hi=1.0),
       lights=[dict(x=-20, y=-4, w=80, rgb=(0.5, 0.85, 1.0), a=0.4, mode="pulse")],
       emit=[dict(x=-22, y=-24, sx=10, sy=6, kind="motes", rate=2.0, rgb=(0.6, 0.9, 1.0))])
def colony_scanner(d, g, m):
    """A clump of crystals grown out of the dust, and before it a survey scanner on a tripod, its beam fanned over
    them (the beam and the crystals lit on its glow). Redrawn (the sprite quality pass, 2026-12-11): the crystals inked
    as one clump with a bevel of light down their faces and a glint in each, the scanner finished, its open case on the
    dust and a surveyor's orange flag stuck by the clump."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 10, cy + 3, 36, 12, 56)
    INK = (34, 36, 52)
    # the surveyor's flag, stuck in the dust behind the clump
    fx, fy = cx + 20, cy - 2
    stroke(d, [(fx, fy), (fx, fy - 30)], 1.2, GUN_DARK)
    cel(d, Poly([(fx, fy - 30), (fx + 9, fy - 27), (fx, fy - 23)]), LIVERY, sh=(0, 1.0), tone=shade(LIVERY, 0.6), lw=0.7, line_color=(80, 36, 20))
    # the crystals: a clump of long shards, the tallest in the middle
    shards = ((-16, 2, 250, 32, 13, 0), (-3, 0, 272, 54, 16, 1), (11, 2, 292, 36, 13, 2), (-10, 6, 230, 22, 10, 1),
              (16, 5, 310, 20, 10, 0), (3, 6, 258, 24, 11, 2))

    def clump(L):
        for (u, v, ang, ln, wd, c) in shards:
            crystal(L, cx + u, cy + v, ang, ln, wd, CRYSTALS[c])
            tipx = cx + u + math.cos(math.radians(ang)) * ln * 0.55
            tipy = cy + v + math.sin(math.radians(ang)) * ln * 0.55
            L.line([(tipx - 1.6, tipy + 4), (tipx - 1.0, tipy - 3)], fill=(240, 236, 255), width=0.9)
    done(d, clump, rim=1.0, rim_k=0.7, deep=1.0, deep_k=0.6, lw=1.3, line=(40, 26, 78))
    # the tripod and its head, aimed up the screen at them
    sx, sy = m.at(0.1, 0.05)
    hx, hy = sx, sy - 30

    def tripod(L):
        for (u, v) in ((-8, 2), (8, 1), (1, -5)):
            stroke(L, [(sx + u, sy + v), (hx, hy + 4)], 1.8, FRAME)
        head = Poly([(hx - 7, hy - 3), (hx + 6, hy - 6), (hx + 8, hy + 2), (hx - 5, hy + 5)])
        cel(L, head, PLATE, sh=(2.4, 0.0), tone=PLATE_DARK, hi=(0.8, 0.8), hi_tone=PLATE_LIT, line=False)
        L.line([(hx - 4, hy + 3.6), (hx + 7, hy + 0.6)], fill=LIVERY, width=1.2)
        cel(L, Ell(hx - 6, hy + 0.5, 2.6, 3.6), GUN_DARK, sh=None, line=False)
        Ell(hx - 6.4, hy + 0.5, 1.4, 2.0).draw(L, fill=COOL_PANE)
        stroke(L, [(hx + 4, hy - 5), (hx + 6, hy - 14)], 0.8, GUN_DARK)
    done(d, tripod, rim=0.6, rim_k=0.5, deep=0.6, deep_k=0.5, lw=1.0, line=INK)
    _lamp(d, hx + 6, hy - 15, (120, 255, 160), True, 1.3)
    # its case, open on the dust beside it
    def case(L):
        box(L, m, -0.25, 0.15, 0.05, 0.4, 0, 5, (70, 74, 96), top=(96, 102, 128), right=(52, 56, 76), lw=0, line=False)
        Poly([m.at(-0.25, 0.15, 5), m.at(0.05, 0.15, 5), m.at(0.05, 0.1, 13), m.at(-0.25, 0.1, 13)]).draw(L, fill=(60, 64, 86))
        Poly([m.at(-0.22, 0.13, 6), m.at(0.02, 0.13, 6), m.at(0.02, 0.1, 12), m.at(-0.22, 0.1, 12)]).draw(L, fill=(150, 60, 60))
    done(d, case, rim=0, deep=0, lw=1.0, line=INK)
    if g is not None:
        # its beam, fanned from the lens over the clump, and the light in the crystals it strikes
        fan = Poly([(hx - 7, hy + 0.5), (cx - 22, cy - 40), (cx + 16, cy - 30)])
        glow_shape(g, fan, BEAM, 50)
        for (u, v, ang, ln, wd, c) in shards:
            tipx = cx + u + math.cos(math.radians(ang)) * ln * 0.6
            tipy = cy + v + math.sin(math.radians(ang)) * ln * 0.6
            glow_dot(g, tipx, tipy, 6, CRYSTALS[c])
        glow_dot(g, hx - 6, hy + 0.5, 6, BEAM, core=(230, 255, 255))


# -- The escape pod -----------------------------------------------------------------------------------------

@curio("colony_pod", size=(116, 96), anchor=(58, 80), cells=rect(2, 2), lands=("salvage",), many=5,
       glow=dict(period=900, lo=0.0, hi=1.0),
       lights=[dict(x=0, y=-12, w=90, rgb=(1.0, 0.25, 0.2), a=0.45, mode="pulse")],
       emit=[dict(x=26, y=-10, sx=2, sy=2, kind="sparks", rate=2.0, rgb=(1.0, 0.86, 0.55))])
def colony_pod(d, g, m):
    """An escape pod come down hard, nose first into a scorched crater: its burnt heat shield up at the back, its
    hatch open on its side, a red beacon on it blinking and a torn cable sparking in the dust. Redrawn (the sprite
    quality pass, 2026-12-11): its shell turned and lit as a solid, seamed, scorched black from its shield; its hatch
    open on a lit seat inside; and its parachute lying collapsed over the crater's rim in orange and white, its cords
    still running to the pod."""
    cx, cy = m.at(-0.5, -0.5)
    INK = (34, 36, 52)
    # the crater: a scorched hollow, its rim of thrown dust
    cel(d, Ell(cx, cy, 40, 17), SCORCH, sh=(-6.0, -2.0), tone=shade(SCORCH, 0.6), lw=1.0, line_color=shade(SCORCH, 1.2))
    _drift(d, [Ell(cx - 30, cy + 4, 14, 6), Ell(cx + 32, cy + 2, 12, 6), Ell(cx + 8, cy + 13, 18, 5)])
    pool(d, cx + 2, cy + 2, 26, 9, 70)
    # the parachute collapsed over the crater's right rim: folds of orange and white panels
    def chute(L):
        folds = [(18, 0, 30, -4, 36, 4, 22, 8), (26, 6, 38, 2, 40, 10, 28, 13), (14, 8, 26, 10, 30, 16, 16, 15)]
        for (i, f) in enumerate(folds):
            pl = Poly([(cx + f[0], cy + f[1]), (cx + f[2], cy + f[3]), (cx + f[4], cy + f[5]), (cx + f[6], cy + f[7])])
            col = LIVERY if i % 2 == 0 else (244, 240, 232)
            cel(L, pl, col, sh=(1.6, 1.2), tone=shade(col, 0.6), line=False)
        L.line([(cx + 22, cy + 3), (cx + 32, cy + 9)], fill=shade(LIVERY, 0.8), width=0.8)
    done(d, chute, rim=0.6, rim_k=0.5, deep=0, lw=1.0, line=(90, 50, 34))
    for (u, v) in ((20, 2), (24, 10), (17, 13)):
        d.line([(cx + u, cy + v), (cx + 14, cy - 8)], fill=(220, 214, 200), width=0.5)

    def P(u, v):
        return (cx + u, cy + v)
    shell = Poly([P(-30, -30), P(-20, -46), P(4, -26), P(22, -12), P(24, -2), P(14, 6), P(-6, 2), P(-28, -14)])

    def pod(L):
        cel(L, shell, PLATE, sh=(5.0, 1.0), tone=PLATE_DARK, hi=(1.6, 0.6), hi_tone=PLATE_LIT, line=False)
        clipped(L, shell, lambda Q: Poly([P(-14, -42), P(-8, -38), P(-22, -14), P(-28, -18)]).draw(Q, fill=LIVERY))
        clipped(L, shell, lambda Q: [Q.line([P(u, -40 + u * 0.4), P(u + 8, 4)], fill=PLATE_DARK, width=0.8) for u in (-4, 8)])
        clipped(L, shell, lambda Q: [Ell(*P(u + 4 * k, -30 + u * 0.4 + 9 * k), 0.7, 0.7).draw(Q, fill=PLATE_DARK) for u in (-4, 8) for k in range(4)])
        # soot down it from the shield, streaked
        clipped(L, shell, lambda Q: Q.polygon([P(-30, -30), P(-20, -46), P(-12, -40), P(-16, -24), P(-24, -14)], fill=SOOT + (170,)))
        clipped(L, shell, lambda Q: [Q.line([P(-16 + k * 3, -36 + k * 2), P(-6 + k * 4, -14 + k * 3)], fill=SOOT + (110,), width=1.4)
                                     for k in range(3)])
        # a port
        cel(L, Ell(cx - 8, cy - 26, 3.5, 3), DARK_PANE, sh=None, line=False)
        Ell(cx - 9, cy - 27, 1.2, 1.0).draw(L, fill=(150, 168, 206))
    done(d, pod, rim=0.8, rim_k=0.6, deep=1.0, deep_k=0.6, lw=1.5, line=INK)

    def shield(L):
        cel(L, Poly([P(-33, -28), P(-22, -50), P(-16, -44), P(-28, -12)]), SOOT, sh=(1.4, 0), tone=(44, 40, 48), line=False)
        for (u, v) in ((-27, -32), (-24, -40), (-25, -22)):
            Ell(*P(u, v), 1.2, 0.9).draw(L, fill=(220, 100, 50))
    done(d, shield, rim=0, deep=0, lw=1.2, line=INK)
    # the hatch: the dark way in, a seat lit inside it, its door swung down into the dust
    hatch = Ell(cx + 4, cy - 12, 8, 7)
    cel(d, hatch, (30, 30, 44), sh=None, lw=1.1, line_color=GUN_DARK)
    clipped(d, hatch, lambda L: (Ell(cx + 6, cy - 9, 7, 5).draw(L, fill=(120, 90, 70)),
                                 RRect(cx + 1, cy - 14, cx + 7, cy - 7, 1.5).draw(L, fill=LIVERY),
                                 Ell(cx + 4, cy - 15, 5, 2).draw(L, fill=(255, 214, 128, 120))))
    done(d, lambda L: cel(L, Poly([P(-2, -6), P(10, -6), P(14, 8), P(0, 10)]), PLATE_DARK, sh=(1.2, 0.0), tone=GUN, hi=(0.6, 0.6),
                          hi_tone=PLATE, line=False), rim=0, deep=0, lw=1.1, line=INK)
    # the beacon on its back
    bx, by = cx + 2, cy - 33
    stroke(d, [(bx, by + 5), (bx, by)], 2.0, GUN_DARK)
    _lamp(d, bx, by - 2, RED_LAMP, True, 3.0)
    # the torn cable out of it, its end in the dust
    stroke(d, [P(20, -6), P(26, -2), P(28, 6), P(25, 10)], 1.6, CABLE)
    if g is not None:
        glow_dot(g, bx, by - 2, 10, (255, 70, 50), core=(255, 200, 190))
        glow_dot(g, cx + 25, cy + 9, 5, (255, 220, 150))


# -- The prospector's hab -----------------------------------------------------------------------------------

@curio("colony_hab", size=(124, 110), anchor=(62, 94), cells=rect(2, 2), lands=(), many=3,
       glow=dict(period=2600, lo=0.55, hi=1.0),
       lights=[dict(x=-10, y=-2, w=90, rgb=(1.0, 0.78, 0.45), a=0.4, mode="pulse")],
       emit=[dict(x=26, y=-50, sx=2, sy=2, kind="mist", rate=2.5, rgb=(0.78, 0.80, 0.84))])
def colony_hab(d, g, m):
    """A prospector's hab: a small dome of panels, a round port lit warm, an airlock out of its front with a lit
    strip over its door, an antenna up from its crown, a vent pipe steaming. Redrawn (the sprite quality pass,
    2026-12-11): the dome's panels lit on its left and in shade on its right, inked whole, and by its airlock the
    prospector's garden, a planter of green shoots under a glass bell."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 40, 16, 60)
    INK = (34, 36, 52)
    # the vent pipe, behind on the right
    vx, vy = m.at(-0.95, -0.9, 0)

    def vent(L):
        stroke(L, [(vx + 26, vy + 4), (vx + 26, vy - 34)], 3.0, GUN)
        stroke(L, [(vx + 25.4, vy + 4), (vx + 25.4, vy - 34)], 0.8, GUN_LIT)
        cel(L, RRect(vx + 22.5, vy - 37, vx + 29.5, vy - 33, 1), GUN, sh=(1.0, 0), tone=GUN_DARK, line=False)
    done(d, vent, rim=0, deep=0, lw=0.9, line=INK)

    # the dome: its panels in rings, lit on its left, its livery band round its foot
    def dome(L):
        mass = lathe(L, m, -0.5, -0.5, [(0, 32.5), (6, 32.5), (14, 29.3), (22, 23), (28, 15), (32, 6), (33, 0)], FRAME_LIT, dark=FRAME,
                     top=PLATE_LIT, lw=0.1, rings=(6, 16, 25), shine=PLATE_LIT)
        clipped(L, Poly(arc_pts(cx, cy - 6, 32, 16, 0, 180, 18) + arc_pts(cx, cy - 1, 32, 16, 180, 0, 18)),
                lambda Q: Q.polygon(arc_pts(cx, cy - 6, 32, 16, 0, 180, 18) + arc_pts(cx, cy, 32, 16, 180, 0, 18), fill=LIVERY))
        for u in (-16, -4, 10, 22):
            clip_to(L, mass, lambda Q, u=u: Q.line([(cx + u * 1.6, cy - 4), (cx + u * 0.6, cy - 30)], fill=mix(PLATE_DARK, FRAME, 0.4), width=0.8))
        band(L, mass, (-0.6, -0.8), 2.0, PLATE_LIT + (255,))
    done(d, dome, rim=0, deep=0, lw=1.5, line=INK)
    # its port, warm
    port = Ell(cx + 12, cy - 15, 6.5, 6)
    Ell(cx + 12, cy - 15, 9, 8.5).draw(d, fill=GUN, outline=GUN_DARK, width=1.2)
    cel(d, port, WARM_PANE, sh=(2.0, 1.5), tone=(220, 150, 80), lw=1.0, line_color=GUN_DARK)
    d.line([(cx + 8, cy - 18), (cx + 10, cy - 20)], fill=(255, 246, 220), width=1.0)
    # the airlock: a short box out toward us on the lit side, its door and lit strip
    def lock(L):
        box(L, m, -0.85, -0.1, -0.3, 0.45, 0, 18, PLATE_DARK, top=PLATE, left=mix(PLATE, PLATE_DARK, 0.4), right=FRAME, lw=0, line=False)
        door = Poly([m.at(-0.75, 0.45, 2), m.at(-0.4, 0.45, 2), m.at(-0.4, 0.45, 14), m.at(-0.75, 0.45, 14)])
        cel(L, door, GUN, sh=(1.0, 0), tone=GUN_DARK, line=False)
        L.line([m.at(-0.75, 0.45, 2), m.at(-0.75, 0.45, 14), m.at(-0.4, 0.45, 14)], fill=GUN_LIT, width=0.8)
        Ell(*m.at(-0.47, 0.45, 8), 0.9, 0.9).draw(L, fill=(120, 255, 160))
    done(d, lock, rim=0.6, rim_k=0.5, deep=0.6, deep_k=0.5, lw=1.2, line=INK)
    strip = Poly([m.at(-0.75, 0.45, 15), m.at(-0.4, 0.45, 15), m.at(-0.4, 0.45, 16.5), m.at(-0.75, 0.45, 16.5)])
    strip.draw(d, fill=WARM_PANE)
    # the prospector's garden by the airlock: a planter of shoots under a glass bell
    gx, gy = m.at(-0.15, 0.35, 0)

    def garden(L):
        box(L, m, -0.3, 0.2, 0.0, 0.42, 0, 5, (120, 84, 56), top=(80, 60, 50), right=(92, 64, 44), lw=0, line=False)
    done(d, garden, rim=0, deep=0, lw=0.9, line=INK)
    tx, ty = m.at(-0.15, 0.31, 5)
    for (u, h) in ((-3, 4), (0, 6), (3, 4.5)):
        d.line([(tx + u, ty), (tx + u, ty - h)], fill=(50, 120, 60), width=1.0)
        cel(d, Ell(tx + u - 1, ty - h, 1.6, 1.0), (120, 210, 96), sh=None, lw=0.5, line_color=(40, 90, 50))
    d.line(arc_pts(tx, ty - 1, 6, 8, 185, 355, 10), fill=(210, 240, 252), width=0.8)
    d.line([(tx - 3.4, ty - 5), (tx - 2.2, ty - 7.4)], fill=(255, 255, 255), width=0.9)
    # the antenna from its crown
    ax_, ay_ = cx - 2, cy - 33
    stroke(d, [(ax_, ay_), (ax_ - 2, ay_ - 30)], 1.2, GUN_DARK)
    d.line([(ax_ - 6, ay_ - 22), (ax_ + 3, ay_ - 23)], fill=GUN_DARK, width=0.9)
    _lamp(d, ax_ - 2, ay_ - 32, RED_LAMP, True, 1.6)
    if g is not None:
        glow_shape(g, port, WARM_PANE)
        glow_dot(g, cx + 12, cy - 15, 11, (255, 170, 80))
        glow_shape(g, strip, WARM_PANE)
        dx, dy = m.at(-0.57, 0.45, 15)
        glow_dot(g, dx, dy, 9, (255, 190, 100))
        glow_dot(g, ax_ - 2, ay_ - 32, 6, (255, 80, 60))
