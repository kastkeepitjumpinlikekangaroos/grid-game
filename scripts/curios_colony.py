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
from landmarks_colony import (COOL_PANE, DARK_PANE, DUST, DUST_LIT, FRAME, FRAME_DARK, FRAME_LIT, GUN, GUN_DARK,
                              LIVERY, PLATE, PLATE_DARK, RED_LAMP, SOOT, WARM_PANE)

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
    three cups spinning at its top and a red lamp blinking over them (lit in one frame of four)."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 20, 8, 64)
    top = y - 116
    for (u, v) in ((-17, 1), (16, 2), (2, -7)):
        d.line([(x + u, y + v), (x, top + 14)], fill=(150, 150, 160), width=0.6)
        cel(d, Ell(x + u, y + v, 1.6, 0.9), GUN, sh=None, lw=0.6)
    # the mast: two rails and their zigzag of braces
    l0, l1, r0, r1 = (x - 5, y), (x - 1.8, top), (x + 5, y), (x + 1.8, top)
    zz = []
    for i in range(13):
        t = i / 12.0
        side = l0 if i % 2 == 0 else r0
        other = l1 if i % 2 == 0 else r1
        zz.append((side[0] + (other[0] - side[0]) * t, side[1] + (other[1] - side[1]) * t))
    d.line(zz, fill=FRAME_DARK, width=0.9)
    stroke(d, [l0, l1], 2.0, FRAME_DARK)
    stroke(d, [r0, r1], 2.0, FRAME_DARK)
    stroke(d, [(l0[0] + 0.4, l0[1]), (l1[0] + 0.3, l1[1])], 0.8, FRAME_LIT)
    # the instrument box at its foot, a little panel tilted to the sky, a vane on an arm
    box(d, m, -0.36, -0.1, 0.0, 0.3, 0, 14, PLATE, lw=1.1)
    bx, by = m.at(-0.16, 0.3, 9)
    _lamp(d, bx, by, (120, 255, 160), True, 1.2)
    cel(d, Poly([(x - 20, y - 62), (x - 4, y - 66), (x - 2, y - 56), (x - 18, y - 52)]), PANEL, sh=None, lw=1.0,
        line_color=(30, 36, 70))
    d.line([(x - 11, y - 64), (x - 10, y - 54)], fill=PANEL_LINE, width=0.6)
    stroke(d, [(x - 1, y - 92), (x + 20, y - 92)], 1.6, FRAME_DARK)
    cel(d, Poly([(x + 14, y - 98), (x + 24, y - 92), (x + 14, y - 86), (x + 17, y - 92)]), LIVERY, sh=None, lw=0.9)
    # the anemometer: its three arms on a hub, the cups turning (a third of a turn over the frames: they repeat)
    hx, hy = x, top - 2
    stroke(d, [(x, top + 2), (hx, hy)], 2.2, GUN)
    cups = []
    for k in range(3):
        a = m.phase * 2 * math.pi / 3 + k * 2 * math.pi / 3
        cups.append((math.sin(a), a))
    for (dep, a) in sorted(cups):
        cxp, cyp = hx + 13 * math.cos(a), hy + 4.5 * math.sin(a)
        d.line([(hx, hy), (cxp, cyp)], fill=GUN_DARK, width=1.0)
        cel(d, Ell(cxp, cyp, 3.6, 3.0), PLATE, sh=(0.8, 0.0), lw=0.8)
        if math.cos(a) > 0.1:      # its open side turned toward us
            Ell(cxp + 0.4, cyp, 2.2 * math.cos(a) + 0.3, 2.0).draw(d, fill=PLATE_DARK)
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
    its dish on its mast still turning round (a whole turn over six frames)."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 4, cy + 3, 40, 14, 60)
    x0, x1, y0, y1 = -1.3, 0.3, -0.38, 0.34
    for xx in (-1.1, -0.5, 0.1):
        wx, wy = m.at(xx, y0, 7)
        cel(d, Ell(wx, wy, 6.5, 7.5), SOOT, sh=None, lw=1.0)
    _, lf, rf = box(d, m, x0, y0, x1, y1, 6, 22, PLATE, lw=1.3)
    clipped(d, lf, lambda L: Poly([m.at(x0, y1, 14), m.at(x1, y1, 14), m.at(x1, y1, 18), m.at(x0, y1, 18)]).draw(L, fill=LIVERY))
    for xx in (-1.1, -0.5, 0.1):
        wx, wy = m.at(xx, y1 + 0.05, 7)
        cel(d, Ell(wx, wy, 6.5, 7.5), SOOT, sh=(1.5, 0.0), lw=1.1)
        Ell(wx, wy, 2.2, 2.6).draw(d, fill=GUN)
    # its nose's lamp, dim
    lx, ly = m.at(x1, -0.02, 15)
    _lamp(d, lx, ly, WARM_PANE, True, 2.0)
    # the panel: tilted up from its back toward the far side
    pan = Poly([m.at(-1.25, -0.32, 23), m.at(-0.35, -0.32, 23), m.at(-0.35, -0.55, 34), m.at(-1.25, -0.55, 34)])
    stroke(d, [m.at(-0.8, -0.3, 22), m.at(-0.8, -0.45, 29)], 1.6, GUN_DARK)
    cel(d, pan, PANEL, sh=None, lw=1.1, line_color=(30, 36, 70))
    clipped(d, pan, lambda L: [L.line([m.at(-1.25 + k * 0.225, -0.32, 23), m.at(-1.25 + k * 0.225, -0.55, 34)], fill=PANEL_LINE, width=0.6)
                               for k in (1, 2, 3)])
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
        cel(d, dish, PLATE, sh=None, lw=1.1)
        Ell(mx + side * 3.5 + 0.8, hy + 0.8, rx * 0.72, 8).draw(d, fill=PLATE_DARK)
        stroke(d, [(mx + side * 3.5, hy), (mx + side * 11, hy - 1)], 1.0, GUN_DARK)
        cel(d, Ell(mx + side * 11, hy - 1, 1.6, 1.6), GUN, sh=None, lw=0.6)
    else:
        stroke(d, [(mx + side * 11, hy - 1), (mx + side * 3.5, hy)], 1.0, GUN_DARK)
        cel(d, dish, PLATE_DARK, sh=(rx * 0.4, 0.0), lw=1.1)
    cel(d, Ell(mx, hy, 2.0, 2.0), GUN, sh=None, lw=0.7)


# -- The pumpjack -------------------------------------------------------------------------------------------

@curio("colony_pumpjack", size=(112, 104), anchor=(66, 88), cells=rect(3, 2), lands=("canyons",), many=5,
       frames=6, fps=6)
def colony_pumpjack(d, g, m):
    """A drilling pump nodding over its wellhead: its walking beam on an A-frame, a horse's head at its front over
    the rod, its crank and weights turning at its back; a squat tank behind."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 50, 19, 60)
    # the tank, behind on the right
    drum(d, m, -0.1, -1.0, 0.42, 0, 30, TANK, lw=1.3)
    tx, ty = m.at(-0.1, -1.0, 22)
    d.line(arc_pts(tx, ty, 16.8, 8.4, 10, 170, 12), fill=LIVERY, width=2.4)
    phi = m.phase * 2 * math.pi
    th = 0.28 * math.sin(phi)
    PX, PZ = -1.0, 44.0

    def beam(s, h=0.0):
        """The point `s` cells along the beam from its pivot (forward is +x) and `h` units off it."""
        return m.at(PX + s * math.cos(th) - h * math.sin(th) / CU, 0.0, PZ + s * CU * math.sin(th) + h * math.cos(th))
    # the far leg of the A-frame, then the gearbox, its crank (an arm with a weight at its end) turning
    stroke(d, [m.at(-1.0, -0.35, 0), m.at(PX, 0, PZ)], 3.0, FRAME_DARK)
    box(d, m, -2.3, -0.3, -1.8, 0.2, 0, 14, GUN, lw=1.1)
    kx, ky = m.at(-2.05, 0.2, 16)
    tail = beam(-1.05)
    pin = (kx + 10 * math.cos(phi + 1.2), ky - 10 * math.sin(phi + 1.2))
    wx_, wy_ = kx - 9 * math.cos(phi + 1.2), ky + 9 * math.sin(phi + 1.2)
    stroke(d, [(wx_, wy_), pin], 4.0, ink(LIVERY))
    stroke(d, [(wx_, wy_), pin], 2.4, LIVERY)
    cel(d, Ell(wx_, wy_, 6, 6), GUN_DARK, sh=(1.5, 1.0), lw=1.1)
    cel(d, Ell(kx, ky, 2.4, 2.4), GUN, sh=None, lw=0.7)
    # the pitman arm up to the beam's tail
    stroke(d, [pin, tail], 1.8, FRAME_DARK)
    cel(d, Ell(pin[0], pin[1], 1.6, 1.6), GUN, sh=None, lw=0.6)
    # the beam and its horse's head, drawn as one plate turned about its pivot
    pl = Poly([beam(-1.15, -2), beam(1.0, -2), beam(1.0, 3), beam(-1.15, 3)])
    cel(d, pl, LIVERY, sh=None, lw=1.2)
    head = Poly([beam(0.95, 5), beam(1.25, 3), beam(1.42, -4), beam(1.4, -14), beam(1.3, -22), beam(1.12, -22), beam(1.2, -10),
                 beam(0.95, -4)])
    cel(d, head, LIVERY, sh=(1.5, 0.0), lw=1.2)
    # the rod hanging straight down from the head's face to the wellhead
    rx_, ry_ = beam(1.33, -22)
    _, wy = m.at(0.32, 0.0, 6)
    d.line([(rx_, ry_), (rx_, wy)], fill=(60, 60, 70), width=1.1)
    box(d, m, 0.2, -0.12, 0.44, 0.12, 0, 6, GUN, lw=1.0)
    # the near leg of the A-frame and the bearing
    stroke(d, [m.at(-1.0, 0.35, 0), m.at(PX, 0, PZ)], 3.0, FRAME)
    stroke(d, [m.at(-1.0, 0.35, 0), m.at(PX, 0, PZ)], 1.0, FRAME_LIT)
    cel(d, Ell(*m.at(PX, 0, PZ), 2.6, 2.6), GUN, sh=None, lw=0.8)


# -- The survey scanner -------------------------------------------------------------------------------------

@curio("colony_scanner", size=(100, 104), anchor=(62, 90), cells=rect(2, 1), lands=("crystals",), many=4,
       glow=dict(period=1600, lo=0.2, hi=1.0),
       lights=[dict(x=-20, y=-4, w=80, rgb=(0.5, 0.85, 1.0), a=0.4, mode="pulse")],
       emit=[dict(x=-22, y=-24, sx=10, sy=6, kind="motes", rate=2.0, rgb=(0.6, 0.9, 1.0))])
def colony_scanner(d, g, m):
    """A clump of crystals grown out of the dust, and before it a survey scanner on a tripod, its beam fanned over
    them (the beam and the crystals lit on its glow)."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 10, cy + 3, 36, 12, 56)
    # the crystals: a clump of long shards, the tallest in the middle
    shards = ((-16, 2, 250, 32, 13, 0), (-3, 0, 272, 54, 16, 1), (11, 2, 292, 36, 13, 2), (-10, 6, 230, 22, 10, 1),
              (16, 5, 310, 20, 10, 0), (3, 6, 258, 24, 11, 2))
    for (u, v, ang, ln, wd, c) in shards:
        crystal(d, cx + u, cy + v, ang, ln, wd, CRYSTALS[c])
    # the tripod and its head, aimed up the screen at them
    sx, sy = m.at(0.1, 0.05)
    hx, hy = sx, sy - 30
    for (u, v) in ((-8, 2), (8, 1), (1, -5)):
        stroke(d, [(sx + u, sy + v), (hx, hy + 4)], 1.6, FRAME_DARK)
    head = Poly([(hx - 7, hy - 3), (hx + 6, hy - 6), (hx + 8, hy + 2), (hx - 5, hy + 5)])
    cel(d, head, PLATE, sh=(2.0, 0.0), lw=1.1)
    cel(d, Ell(hx - 6, hy + 0.5, 2.6, 3.6), GUN_DARK, sh=None, lw=0.8)
    Ell(hx - 6.4, hy + 0.5, 1.4, 2.0).draw(d, fill=COOL_PANE)
    stroke(d, [(hx + 4, hy - 5), (hx + 6, hy - 14)], 0.8, GUN_DARK)
    _lamp(d, hx + 6, hy - 15, (120, 255, 160), True, 1.3)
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
    hatch open on its side, a red beacon on it blinking and a torn cable sparking in the dust."""
    cx, cy = m.at(-0.5, -0.5)
    # the crater: a scorched hollow, its rim of thrown dust
    cel(d, Ell(cx, cy, 40, 17), SCORCH, sh=None, lw=1.0, line_color=shade(SCORCH, 1.2))
    _drift(d, [Ell(cx - 30, cy + 4, 14, 6), Ell(cx + 32, cy + 2, 12, 6), Ell(cx + 8, cy + 13, 18, 5)])
    pool(d, cx + 2, cy + 2, 26, 9, 70)
    # the pod: a blunt cone lying tipped, its heat shield to the upper left
    def P(u, v):
        return (cx + u, cy + v)
    shell = Poly([P(-30, -30), P(-20, -46), P(4, -26), P(22, -12), P(24, -2), P(14, 6), P(-6, 2), P(-28, -14)])
    cel(d, shell, PLATE, sh=(4.0, 0.0), hi=(1.2, 0), lw=1.4)
    clipped(d, shell, lambda L: Poly([P(-14, -42), P(-8, -38), P(-22, -14), P(-28, -18)]).draw(L, fill=LIVERY))
    clipped(d, shell, lambda L: [L.line([P(u, -40 + u * 0.4), P(u + 8, 4)], fill=PLATE_DARK, width=0.7) for u in (-4, 8)])
    # soot down it from the shield
    clipped(d, shell, lambda L: L.polygon([P(-30, -30), P(-20, -46), P(-12, -40), P(-16, -24), P(-24, -14)], fill=SOOT + (150,)))
    cel(d, Poly([P(-33, -28), P(-22, -50), P(-16, -44), P(-28, -12)]), SOOT, sh=None, lw=1.2)
    # the hatch: the dark way in, its door swung down into the dust
    hatch = Ell(cx + 4, cy - 12, 8, 7)
    cel(d, hatch, (30, 30, 44), sh=None, lw=1.1, line_color=GUN_DARK)
    cel(d, Poly([P(-2, -6), P(10, -6), P(14, 8), P(0, 10)]), PLATE_DARK, sh=(1.0, 0.0), lw=1.1)
    Ell(cx + 4, cy - 9, 4, 3).draw(d, fill=(60, 60, 84))
    # a port, and the beacon on its back
    cel(d, Ell(cx - 8, cy - 26, 3.5, 3), DARK_PANE, sh=None, lw=0.9)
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
    strip over its door, an antenna up from its crown, a vent pipe steaming."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 40, 16, 60)
    # the vent pipe, behind on the right
    vx, vy = m.at(-0.95, -0.9, 0)
    stroke(d, [(vx + 26, vy + 4), (vx + 26, vy - 34)], 4.0, ink(GUN))
    stroke(d, [(vx + 26, vy + 4), (vx + 26, vy - 34)], 2.6, GUN)
    cel(d, RRect(vx + 22.5, vy - 37, vx + 29.5, vy - 33, 1), GUN, sh=None, lw=0.8)
    # the dome
    mass = lathe(d, m, -0.5, -0.5, [(0, 32), (6, 32), (14, 29), (22, 23), (28, 15), (32, 6), (33, 0)], FRAME_LIT, lw=1.4,
                 rings=(6, 16, 25))
    clipped(d, Poly(arc_pts(cx, cy - 6, 32, 16, 0, 180, 18) + arc_pts(cx, cy - 1, 32, 16, 180, 0, 18)),
            lambda L: L.polygon(arc_pts(cx, cy - 6, 32, 16, 0, 180, 18) + arc_pts(cx, cy, 32, 16, 180, 0, 18), fill=LIVERY))
    for u in (-16, 10):
        d.line([(cx + u * 1.6, cy - 4), (cx + u * 0.6, cy - 30)], fill=mix(PLATE_DARK, PLATE, 0.4), width=0.7)
    # its port, warm
    port = Ell(cx + 12, cy - 15, 6.5, 6)
    Ell(cx + 12, cy - 15, 9, 8.5).draw(d, fill=GUN, outline=GUN_DARK, width=1.2)
    cel(d, port, WARM_PANE, sh=(2.0, 1.5), tone=(220, 150, 80), lw=1.0, line_color=GUN_DARK)
    # the airlock: a short box out toward us on the lit side, its door and lit strip
    _, lf, _ = box(d, m, -0.85, -0.1, -0.3, 0.45, 0, 18, PLATE_DARK, top=PLATE, lw=1.2)
    door = Poly([m.at(-0.75, 0.45, 2), m.at(-0.4, 0.45, 2), m.at(-0.4, 0.45, 14), m.at(-0.75, 0.45, 14)])
    cel(d, door, GUN, sh=None, lw=0.9)
    strip = Poly([m.at(-0.75, 0.45, 15), m.at(-0.4, 0.45, 15), m.at(-0.4, 0.45, 16.5), m.at(-0.75, 0.45, 16.5)])
    strip.draw(d, fill=WARM_PANE)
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
