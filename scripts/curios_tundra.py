"""The Tundra's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Tundra
is the far north in a white noon: what stands out on its snow is somebody wintering, or something the ice kept.

- **The geyser**, at the springs: a mound of crusted sinter in scalloped terraces, rust and gold runs down them and
  warm pools on their ledges, round a turquoise vent; its spout bubbling up, bursting, standing and falling back in
  spray (six frames), steam rolling off it.
- **The ice-fisher's shanty**, on the icefield: a red board-and-batten hut on runners, snow heaped on its roof and
  icicles off its eaves, its stovepipe smoking and its window lit; before it a hole cut in the ice, a rod on its
  forked stick, a tip-up's flag sprung (a bite), and a bucket of the day's fish.
- **The trapper's sled**, in the taiga: loaded with pelts (a fox's brush hanging over its side), a bundle lashed
  in canvas, a coil of rope and an axe, skis and snowshoes stuck in the snow behind it, a lantern on a crooked pole
  at its front, leaning with the wind.
- **The igloo**, on the snowfield: a dome of snow blocks in courses, its tunnel's doorway glowing warm under a hide
  pulled aside, a wisp of smoke out of its top; beside it a rack of fish hung to dry and a harpoon stuck in a drift.
- **The cairn**, in the crags: flat stones stacked high and capped in snow, a pole out of its top with a red cloth and
  a gold one knotted to it, and three lines of coloured flags strung from it to stones on the ground, flying in the
  wind.
- **The sunken ship's mast**, anywhere: a mast and crow's nest standing out of the snow where she went under the ice,
  her frozen sail furled on the yard and hung with icicles, a torn pennant flying, ratlines hanging broken, slabs
  of ice heaved up round its foot.

Drawn on the finish (generate_landmarks `done`): each mass on a layer of its own, lit along its upper left edge,
shaded along its lower right and inked round whole, its own lines inside it lighter."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, bez, blob, box, cel, clipped, curio, done, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from landmarks_tundra import ICE, ICE_PALE, ICE_SHADE, ROCK, ROCK_DARK, SNOW, SNOW_SHADE

SINTER = (240, 228, 198)     # the geyser's crust of minerals
SINTER_LIT = (255, 250, 234)
SINTER_TOP = (250, 242, 220)
SINTER_SHADE = (204, 186, 192)
RUST = (222, 124, 62)
GOLD_RUN = (240, 194, 74)
TURQ = (48, 190, 206)
TURQ_DEEP = (22, 112, 170)
TURQ_LIT = (156, 238, 240)
SPRAY = (214, 246, 252)
SPRAY_SHADE = (150, 210, 232)
FOAM = (250, 254, 255)
WATER_INK = (88, 150, 192)
STEAM = (236, 242, 248)
RED = (204, 58, 48)
RED_LIT = (232, 98, 80)
RED_SHADE = (150, 38, 46)
TRIM = (246, 238, 220)
WOOD = (150, 104, 64)
WOOD_LIT = (192, 146, 96)
WOOD_DARK = (98, 66, 44)
IRON = (84, 90, 106)
IRON_LIT = (140, 148, 166)
LAMP = (255, 212, 116)
LAMP_CORE = (255, 248, 214)
FUR = (150, 104, 70)
FUR_GREY = (176, 170, 168)
FOX = (226, 112, 46)
CANVAS = (214, 198, 160)
ROPE = (196, 160, 104)
DEEP_WATER = (26, 64, 120)
SNOW_DEEP = (176, 198, 232)
ROCK_LIT = (166, 162, 186)
FISH = (156, 176, 196)
SALMON = (232, 138, 108)


def _lamp(d, g, x, y, s=1.0):
    """A small lantern hung at (x, y) by its ring: an iron cap and foot, its panes lit (and on the glow, painted
    over)."""
    d.line([(x, y - 3.5 * s), (x, y)], fill=WOOD_DARK, width=0.9)
    body = Poly([(x - 3.8 * s, y + 2 * s), (x + 3.8 * s, y + 2 * s), (x + 4.4 * s, y + 7 * s), (x + 3.8 * s, y + 12 * s),
                 (x - 3.8 * s, y + 12 * s), (x - 4.4 * s, y + 7 * s)])
    cel(d, body, LAMP, sh=(1.4 * s, 0.0), tone=(244, 168, 76), lw=1.0, line_color=(70, 46, 36))
    d.line([(x, y + 2 * s), (x, y + 12 * s)], fill=(120, 80, 50), width=0.7)
    Ell(x - 1, y + 7 * s, 1.6 * s, 2.4 * s).draw(d, fill=LAMP_CORE)
    cel(d, Poly([(x - 4.8 * s, y + 2.4 * s), (x - 2 * s, y - 1 * s), (x + 2 * s, y - 1 * s), (x + 4.8 * s, y + 2.4 * s)]), IRON,
        sh=(1.0, 0.0), lw=0.9)
    cel(d, RRect(x - 4.6 * s, y + 11.5 * s, x + 4.6 * s, y + 13.8 * s, 0.8), IRON, sh=None, lw=0.9)
    if g is not None:
        glow_dot(g, x, y + 7 * s, 12 * s, (255, 196, 100))
        glow_shape(g, body, LAMP)
        Ell(x - 1, y + 7 * s, 1.8 * s, 2.6 * s).draw(g, fill=LAMP_CORE)


def _snowcap(d, pts, lift=3.0, w=3.2, seed=0.0):
    """A cap of snow lying along a line (points left to right): heaped over it, rounded and lumpy underneath, its
    underside in blue shade, inked."""
    up = [(x, y - lift - 0.8 * math.sin(i * 2.3 + seed)) for (i, (x, y)) in enumerate(pts)]
    down = [(x, y + w * (0.6 + 0.4 * math.sin(i * 1.9 + seed))) for (i, (x, y)) in enumerate(pts)]
    shp = Poly(up + down[::-1])

    def lay(L):
        cel(L, shp, SNOW, sh=(0.0, -1.4), tone=SNOW_SHADE, line=False)
    done(d, lay, rim=0, deep=0.9, deep_k=0.6, lw=1.0, line=ink(SNOW_SHADE))


def _drift(d, parts, lw=1.1):
    """Snow drifted on the ground: a few lobes as one mass, lit on top, blue in its lee."""
    def lay(L):
        blob(L, parts, SNOW, sh=(2.4, 0.0), tone=SNOW_SHADE, line=False)
    done(d, lay, rim=0, deep=1.0, deep_k=0.5, lw=lw, line=ink(SNOW_SHADE))


def _stone(d, x, y, rx, h, col=ROCK, seed=0.0, snow=False, lw=1.3):
    """A chunky stone lying on (x, y), `rx` across and `h` high: its top lit, its left face its tone, its right in
    shade, a crack, maybe snow on its top; inked round whole."""
    j = [0.85 + 0.3 * abs(math.sin(seed * 3.1 + i * 1.7)) for i in range(8)]
    ry = rx * 0.42
    top = [(x + rx * 0.86 * j[i] * math.cos(math.radians(i * 45 + 10)), y - h + ry * 0.8 * j[i] * math.sin(math.radians(i * 45 + 10)))
           for i in range(8)]
    foot = [(x + rx * math.cos(math.radians(a)), y + ry * 0.55 * math.sin(math.radians(a))) for a in (0, 40, 90, 140, 180)]
    sil = Poly(foot + [top[4], top[5], top[6], top[7], top[0]])

    def lay(L):
        sil.draw(L, fill=col)
        Poly([foot[2], foot[1], foot[0], top[0], top[1], top[2]]).draw(L, fill=shade(col, 1.0))
        Poly(top).draw(L, fill=lit(col, 0.9))
        L.line(top[:4], fill=mix(ink(col), col, 0.5), width=0.7)
        L.line([top[2], foot[2]], fill=mix(ink(col), col, 0.5), width=0.7)
        L.line([(x - rx * 0.3, y - h * 0.5), (x - rx * 0.1, y - h * 0.15), (x - rx * 0.22, y + 1)], fill=ink(col), width=0.6)
        if snow:
            cel(L, Poly([top[3], top[4], top[5], top[6], top[7], (top[7][0], top[7][1] + 2), (top[3][0], top[3][1] + 2.5)]),
                SNOW, sh=(0.0, -1.0), tone=SNOW_SHADE, lw=0.7, line_color=ink(SNOW_SHADE))
    done(d, lay, rim=0.8, rim_k=0.8, deep=1.0, deep_k=0.6, lw=lw)


# -- The geyser ---------------------------------------------------------------------------------------------

GEYSER_TIERS = ((39.5, 0, 7), (30, 7, 14), (20, 14, 20))    # (half-width, from, to): the terraces from the foot up
VENT = 13.0
SPOUT = (0.0, 0.42, 1.0, 0.86, 0.52, 0.16)                   # how high the spout stands in each frame, of its most


def _tier(d, cx, cy, r, z0, z1, inner, seed):
    """One terrace of sinter round (cx, cy): a short drum `r` across from `z0` to `z1`, lit down its left, shaded
    down its right, its ledge on top out to `inner` (the next terrace's foot) with warm pools on it, its lip hanging
    in drips, rust and gold runs down its face."""
    ry = r * 0.5

    def lay(L):
        body = Poly(arc_pts(cx, cy - z0, r, ry, 0, 180, 24) + arc_pts(cx, cy - z1, r, ry, 180, 360, 24))
        body.draw(L, fill=SINTER)
        Poly(arc_pts(cx, cy - z0, r, ry, 58, 0, 8) + arc_pts(cx, cy - z1, r, ry, 0, 58, 8)).draw(L, fill=SINTER_SHADE)
        Poly(arc_pts(cx, cy - z0, r, ry, 170, 142, 5) + arc_pts(cx, cy - z1, r, ry, 142, 170, 5)).draw(L, fill=SINTER_LIT)
        # runs of colour down the face, from the lip
        for (k, a) in enumerate((152, 118, 96, 74, 40)):
            if (k + seed) % 3 == 2:
                continue
            col = RUST if k % 2 else GOLD_RUN
            t = math.radians(a)
            x0, y0 = cx + r * math.cos(t), cy - z1 + ry * math.sin(t)
            ln = (z1 - z0) * (0.7 + 0.3 * math.sin(k + seed))
            L.line([(x0, y0 + 1), (x0 + 0.6, y0 + ln * 0.5), (x0 - 0.3, y0 + ln + 2)], fill=col, width=2.4 if k % 2 else 1.8)
        # the ledge, and the drips hanging off its front lip
        Ell(cx, cy - z1, r, ry).draw(L, fill=SINTER_TOP)
        for i in range(12):
            a = math.radians(22 + i * 12.5)
            dx, dy = cx + r * 0.985 * math.cos(a), cy - z1 + ry * 0.985 * math.sin(a)
            ln = 2.6 + 1.8 * abs(math.sin(i * 2.1 + seed))
            Poly(arc_pts(dx, dy, 2.6, ln, 0, 180, 6) + [(dx - 2.6, dy - 1), (dx + 2.6, dy - 1)]).draw(
                L, fill=SINTER_SHADE if math.cos(a) > 0.55 else SINTER_LIT)
        # warm pools lying on the ledge, its front left, each with a pale rim
        mid = (r + inner) / 2.0
        for (a, w) in ((122, 0.62), (150, 0.5), (96, 0.42)):
            t = math.radians(a)
            px, py = cx + mid * math.cos(t), cy - z1 + mid * 0.5 * math.sin(t)
            rx = (r - inner) * w
            Ell(px, py, rx, rx * 0.42).draw(L, fill=TURQ_LIT)
            Ell(px + 0.4, py + 0.3, rx * 0.78, rx * 0.3).draw(L, fill=TURQ)
        L.line(arc_pts(cx, cy - z1, r, ry, 0, 180, 24), fill=mix(ink(SINTER), SINTER, 0.55), width=0.7)
    done(d, lay, rim=1.0, rim_k=0.6, deep=1.4, deep_k=0.6, lw=1.3, line=(150, 112, 110))


def _spout_at(t, cx, top):
    """The spout's shapes standing `t` (0 to 1) of its height over the vent at (cx, top): its column, and the crown
    of foam at its head."""
    h = 6 + 62 * t
    w0 = 6.0 + 2.0 * t
    col = [(cx - w0, top + 1)]
    right = [(cx + w0, top + 1)]
    for k in range(1, 7):
        s = k / 6.0
        wob = math.sin(k * 2.2 + t * 7.0) * (1.2 + 1.4 * t)
        w = w0 * (1 - 0.45 * s) + 0.6
        col.append((cx - w + wob, top - h * s))
        right.append((cx + w + wob * 0.6, top - h * s))
    column = Poly(col + right[::-1])
    puffs = [column]
    for k in range(1, 6):
        s = k / 6.0
        r = 3.4 + 2.6 * (1 - s) + 2.0 * t
        puffs.append(Ell(cx + (1.6 if k % 2 else -1.6), top - h * s, r, r * 1.05))
    crown = []
    spread = 0.5 + 0.9 * t
    for (u, v, r) in ((0, -3, 7.5), (-8, 1, 6), (8, 1.5, 6), (-4, -7, 5), (5, -6.5, 5), (-12, 5, 4), (12, 5.5, 4)):
        crown.append(Ell(cx + u * spread, top - h + v * (0.6 + 0.6 * t), r * (0.65 + 0.5 * t), r * (0.6 + 0.45 * t)))
    return h, puffs, crown


@curio("tundra_geyser", size=(104, 140), anchor=(52, 120), cells=rect(2, 2), lands=("springs",), many=5,
       frames=6, fps=5,
       emit=[dict(x=0, y=-68, sx=8, sy=12, kind="mist", rate=2.5, rgb=(0.94, 0.97, 1.0))])
def tundra_geyser(d, g, m):
    """A mound of mineral-crusted sinter in scalloped terraces round a turquoise vent, warm pools on its ledges and
    rust and gold running down it, stones capped in snow at its foot; a spout of water bubbling up out of it,
    bursting, standing and falling back in spray, round and round, steam rolling off it."""
    cx, cy = m.at(-0.5, -0.5)
    cx -= 0.5
    f = m.frame
    t = SPOUT[f]
    pool(d, cx + 4, cy + 5, 44, 17, 56)
    # stones at its foot, half in the snow, behind the mound's flanks
    _stone(d, cx - 30, cy - 6, 7, 6, seed=1.0, snow=True)
    _stone(d, cx + 31, cy - 5, 6, 5, seed=2.0, snow=True)
    for i, (r, z0, z1) in enumerate(GEYSER_TIERS):
        inner = GEYSER_TIERS[i + 1][0] if i + 1 < len(GEYSER_TIERS) else VENT
        _tier(d, cx, cy, r, z0, z1, inner, i)
    top = cy - GEYSER_TIERS[-1][2]

    # the vent: a deep turquoise well, its rim lit, rings on it as the water heaves
    def vent(L):
        Ell(cx, top, VENT, VENT * 0.5).draw(L, fill=TURQ)
        Ell(cx + 1.5, top + 0.6, VENT * 0.62, VENT * 0.3).draw(L, fill=TURQ_DEEP)
        Poly(arc_pts(cx, top, VENT, VENT * 0.5, 195, 300, 8) + arc_pts(cx, top, VENT * 0.78, VENT * 0.38, 300, 195, 8)).draw(L, fill=TURQ_LIT)
        rr = VENT * (0.45 + 0.35 * ((f / 6.0 + 0.5) % 1.0))
        L.line(arc_pts(cx, top, rr, rr * 0.46, 0, 360, 18), fill=TURQ_LIT, width=0.7)
    done(d, vent, rim=0, deep=0, lw=1.0, line=WATER_INK)
    # drops still falling from the spout's last burst (in front of the column's foot once it is down)
    h, puffs, crown = _spout_at(t, cx, top)

    def spout(L):
        blob(L, puffs, SPRAY, sh=(3.0, 0.0), tone=SPRAY_SHADE, line=False)
        L.line([(cx - 3.0, top - 2), (cx - 2.2, top - h * 0.8)], fill=FOAM, width=1.6)
    done(d, spout, rim=0.9, rim_k=0.5, deep=0, lw=1.2, line=WATER_INK)

    def head(L):
        blob(L, crown, FOAM, sh=(2.2, 0.0), tone=(204, 236, 248), line=False)
    done(d, head, rim=0, deep=0, lw=1.2, line=WATER_INK)
    # the foam where it leaves the vent
    blob(d, [Ell(cx - 6, top - 1, 6, 3.5), Ell(cx + 5, top - 1, 6, 3.5), Ell(cx, top - 3, 6.5, 4)], FOAM, sh=(1.6, 0.0),
         tone=(204, 236, 248), lw=1.0, line_color=WATER_INK)
    # spray flung out once it is high, falling back in arcs
    if t > 0.3:
        for (k, (u, v)) in enumerate(((-14, 0.32), (15, 0.4), (-20, 0.66), (19, 0.74), (-9, 0.52), (10, 0.6))):
            fy = top - h * (1 - v) + 10 * (1 - t)
            Ell(cx + u * (0.6 + 0.6 * t), fy, 1.8, 2.5).draw(d, fill=SPRAY, outline=WATER_INK, width=0.6)


# -- The ice-fisher's shanty --------------------------------------------------------------------------------

def _pail(d, kx, ky):
    """A wooden pail of the day's fish standing at (kx, ky): staves and two iron hoops, three tails up out of it."""
    def lay(L):
        for (u, c, a) in ((-2.6, FISH, -0.8), (1.8, SALMON, 0.6), (-0.3, FISH, 0.1)):
            fx, fy = kx + u, ky - 10
            Poly([(fx - 1.6, fy + 2), (fx + 1.6, fy + 2), (fx + 1.1 + a, fy - 4), (fx + 4.0 + a, fy - 7.5), (fx + a, fy - 5.6),
                  (fx - 4.0 + a, fy - 7.5), (fx - 1.1 + a, fy - 4)]).draw(L, fill=c)
            L.line([(fx + a - 2.5, fy - 6.4), (fx + a, fy - 5)], fill=lit(c, 0.8), width=0.5)
        b = Poly(arc_pts(kx, ky, 5.0, 2.2, 0, 180, 8) + [(kx - 6.0, ky - 10), (kx + 6.0, ky - 10)])
        cel(L, b, WOOD_LIT, sh=(2.2, 0.0), tone=WOOD, line=False)
        for u in (-3, 0, 3):
            L.line([(kx + u * 1.15, ky - 10 + abs(u) * 0.2), (kx + u * 0.9, ky + 2 - abs(u) * 0.2)], fill=ink(WOOD), width=0.45)
        for z in (2.5, 7.5):
            L.line(arc_pts(kx, ky - z, 5.0 + z * 0.1, 2.2, 0, 180, 8), fill=IRON, width=1.0)
        Ell(kx, ky - 10, 6.0, 2.4).draw(L, fill=None, outline=WOOD_DARK, width=0.9)
    done(d, lay, rim=0, deep=0, lw=1.1)


@curio("tundra_shanty", size=(100, 112), anchor=(48, 96), cells=rect(2, 2), lands=("icefield",), many=5,
       glow=dict(period=1500, lo=0.4, hi=1.0, blend="over"),
       emit=[dict(x=0, y=-86, sx=2, sy=2, kind="mist", rate=2.5, rgb=(0.78, 0.78, 0.80))])
def tundra_shanty(d, g, m):
    """A little red hut of boards and battens on runners, snow heaped on its roof and icicles off its eaves, its
    stovepipe smoking, its window lit and a lantern by its door; before it a hole cut in the ice with a rod propped
    over it on a forked stick, a tip-up's flag sprung (something has bitten) and a pail of the day's fish."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 2, 40, 15, 58)
    xa, xb, ya, yb = -1.36, -0.3, -1.3, -0.5
    ym = (ya + yb) / 2
    # the tip-up, behind the hole: a cross of sticks over the ice, its flag sprung up orange
    tx, ty = m.at(0.0, -1.42)
    stroke(d, [(tx - 5, ty + 1), (tx + 3.6, ty - 1)], 1.6, WOOD_DARK)
    stroke(d, [(tx, ty + 1), (tx - 0.6, ty - 17)], 1.4, WOOD_DARK)
    cel(d, Poly([(tx - 0.6, ty - 17), (tx - 8.6, ty - 15.4), (tx - 7.0, ty - 14), (tx - 8.4, ty - 12.6), (tx - 0.6, ty - 12.4)]),
        (250, 120, 40), sh=(0.0, -1.0), tone=(214, 84, 30), lw=0.7)
    # the runners, curling up at the front
    for yy in (ya + 0.08, yb - 0.08):
        stroke(d, [m.at(xa - 0.05, yy, 1.5), m.at(xb + 0.05, yy, 1.5), m.at(xb + 0.22, yy, 5.5)], 3.0, ink(WOOD))
        stroke(d, [m.at(xa - 0.05, yy, 1.9), m.at(xb + 0.05, yy, 1.9), m.at(xb + 0.2, yy, 5.4)], 1.4, WOOD_LIT)

    def hut(L):
        _, lf, rf = box(L, m, xa, ya, xb, yb, 4, 30, RED, top=RED_LIT, left=RED, right=RED_SHADE, lw=1.2)
        # boards and battens on both faces
        clipped(L, lf, lambda Q: [Q.line([m.at(xa + k, yb, 4), m.at(xa + k, yb, 30)], fill=shade(RED, 1.2), width=1.2)
                                  for k in (0.13, 0.31, 0.49, 0.67, 0.85)])
        clipped(L, lf, lambda Q: [Q.line([m.at(xa + k + 0.03, yb, 4), m.at(xa + k + 0.03, yb, 30)], fill=RED_LIT, width=0.6)
                                  for k in (0.13, 0.31, 0.49, 0.67, 0.85)])
        clipped(L, rf, lambda Q: [Q.line([m.at(xb, ya + k, 4), m.at(xb, ya + k, 30)], fill=shade(RED_SHADE, 0.8), width=1.0)
                                  for k in (0.16, 0.34, 0.52, 0.7)])
        # white trim up its corners and along its foot
        for (px, py) in ((xa, yb), (xb, yb), (xb, ya)):
            stroke(L, [m.at(px, py, 4), m.at(px, py, 30)], 2.2, TRIM)
        L.line([m.at(xa, yb, 5), m.at(xb, yb, 5), m.at(xb, ya, 5)], fill=TRIM, width=1.8)
        # the door on the lit face in its white frame, a heart cut in it, and its latch
        frame_ = Poly([m.at(-1.04, yb, 4.5), m.at(-0.58, yb, 4.5), m.at(-0.58, yb, 26.5), m.at(-1.04, yb, 26.5)])
        frame_.draw(L, fill=TRIM)
        door = Poly([m.at(-0.99, yb, 5), m.at(-0.63, yb, 5), m.at(-0.63, yb, 25), m.at(-0.99, yb, 25)])
        cel(L, door, (176, 50, 42), sh=None, lw=0.8)
        L.line([m.at(-0.81, yb, 5), m.at(-0.81, yb, 25)], fill=(120, 34, 34), width=0.6)
        hx, hy = m.at(-0.81, yb, 19.5)
        Poly([(hx, hy + 2.4), (hx - 2.4, hy - 0.2), (hx - 1.3, hy - 1.8), (hx, hy - 0.9), (hx + 1.3, hy - 1.8), (hx + 2.4, hy - 0.2)]).draw(
            L, fill=(255, 206, 116))
        lx, ly = m.at(-0.67, yb, 13)
        Ell(lx, ly, 1.1, 1.1).draw(L, fill=IRON_LIT)
        # the window in the gable end, lit, glazing bars and a blue curtain drawn back
        win = Poly([m.at(xb, -1.08, 12), m.at(xb, -0.72, 12), m.at(xb, -0.72, 24), m.at(xb, -1.08, 24)])
        Poly([m.at(xb, -1.13, 11), m.at(xb, -0.67, 11), m.at(xb, -0.67, 25), m.at(xb, -1.13, 25)]).draw(L, fill=TRIM)
        cel(L, win, LAMP, sh=None, lw=0.9, line_color=(70, 40, 34))
        Ell(*m.at(xb, -0.84, 17), 2.2, 3.0).draw(L, fill=LAMP_CORE)
        L.line([m.at(xb, -0.9, 12), m.at(xb, -0.9, 24)], fill=(110, 60, 40), width=0.8)
        L.line([m.at(xb, -1.08, 18), m.at(xb, -0.72, 18)], fill=(110, 60, 40), width=0.8)
        Poly([m.at(xb, -1.08, 24), m.at(xb, -0.95, 24), m.at(xb, -1.08, 14)]).draw(L, fill=(80, 124, 196))
        if g is not None:
            glow_shape(g, win, LAMP)
            gx, gy = m.at(xb, -0.9, 18)
            glow_dot(g, gx, gy, 9, (255, 200, 110))
            Ell(*m.at(xb, -0.84, 17), 2.2, 3.0).draw(g, fill=LAMP_CORE)
    done(d, hut, rim=1.0, rim_k=0.8, deep=1.2, deep_k=0.6, lw=1.5)
    # the gable end over the window, then the stovepipe and the roof heaped in snow
    gable = Poly([m.at(xb, ya, 30), m.at(xb, ym, 42), m.at(xb, yb, 30)])
    cel(d, gable, RED_SHADE, sh=None, lw=1.2)
    sx_, sy_ = m.at(-1.02, -1.1, 37)

    def pipe(L):
        stroke(L, [(sx_, sy_), (sx_, sy_ - 19)], 4.6, IRON)
        stroke(L, [(sx_ - 1.2, sy_), (sx_ - 1.2, sy_ - 19)], 1.2, IRON_LIT)
        cel(L, Poly([(sx_ - 4.8, sy_ - 19), (sx_ + 4.8, sy_ - 19), (sx_ + 2.6, sy_ - 22.6), (sx_ - 2.6, sy_ - 22.6)]), IRON, sh=(1.2, 0.0),
            line=False)
        L.line([(sx_ - 2.2, sy_ - 8), (sx_ + 2.2, sy_ - 8)], fill=(56, 60, 72), width=1.0)
    done(d, pipe, rim=0, deep=0, lw=1.0)

    def roof(L):
        o, e = 0.08, 0.12
        near = Poly([m.at(xa - o, ym, 42), m.at(xb + o, ym, 42), m.at(xb + o, yb + e, 29), m.at(xa - o, yb + e, 29)])
        end = Poly([m.at(xb + o, ya - e, 29), m.at(xb + o, ym, 42), m.at(xb + o, yb + e, 29), m.at(xb + o, yb + e, 27),
                    m.at(xb + o, ym, 40), m.at(xb + o, ya - e, 27)])
        near.draw(L, fill=SNOW)
        end.draw(L, fill=SNOW_SHADE)
        # a soft lee of blue down the slope under the ridge, the snow rolled over the eave in lumps
        Poly([m.at(xa - o + 0.1, ym, 41), m.at(xb + o, ym, 41), m.at(xb + o, ym + 0.12, 38.5), m.at(xa - o + 0.1, ym + 0.12, 38.5)]).draw(L, fill=SNOW_SHADE)
        blob(L, [Ell(*m.at(xa - o + 0.2 + k * 0.22, yb + e, 29.4), 4.0, 2.8) for k in range(6)], SNOW, sh=(0.0, -1.8), tone=SNOW_SHADE,
             line=False)
    done(d, roof, rim=0, deep=1.0, deep_k=0.5, lw=1.3, line=ink(SNOW_SHADE))
    # icicles off its eave
    for k in range(6):
        ix, iy = m.at(xa + 0.02 + k * 0.2, yb + 0.14, 27)
        ln = 4.5 + 4 * abs(math.sin(k * 1.9))
        cel(d, Poly([(ix - 1.6, iy), (ix + 1.6, iy), (ix + 0.3, iy + ln)]), ICE_PALE, sh=(0.8, 0.0), tone=ICE, lw=0.6, line_color=ink(ICE))
    # the lantern by the door, on a hook
    hx, hy = m.at(-0.44, yb + 0.02, 27)
    d.line([(hx, hy), (hx + 5, hy - 2)], fill=IRON, width=1.3)
    _lamp(d, g, hx + 5, hy + 1, 0.9)
    # the hole in the ice: a rim of broken ice round dark water, a chunk afloat in it
    hx, hy = m.at(0.12, -0.98)

    def hole(L):
        cel(L, Ell(hx, hy, 10.8, 5.4), (190, 226, 246), sh=None, line=False)
        cel(L, Ell(hx + 0.5, hy + 0.7, 8.0, 3.7), DEEP_WATER, sh=None, line=False)
        Poly(arc_pts(hx + 0.5, hy + 0.7, 8.0, 3.7, 200, 290, 6) + arc_pts(hx + 0.5, hy + 0.7, 6.0, 2.5, 290, 200, 6)).draw(L, fill=(70, 120, 180))
        for (u, v) in ((-9.5, -1.5), (8.5, 2), (3, -5.2), (-4, 4.3)):
            cel(L, Poly([(hx + u - 2.8, hy + v), (hx + u - 0.5, hy + v - 2.8), (hx + u + 2.8, hy + v - 0.5), (hx + u + 1, hy + v + 1.2)]),
                ICE_PALE, sh=(0.8, 0.0), tone=ICE, lw=0.6, line_color=ink(ICE))
    done(d, hole, rim=0, deep=0, lw=1.1, line=ink(ICE))
    # the rod on its forked stick, its line down into the water
    bx, by = m.at(0.3, -0.35)
    stroke(d, [(bx - 1, by), (bx - 2, by - 9)], 1.8, WOOD_DARK)
    stroke(d, [(bx - 2, by - 9), (bx - 4, by - 12)], 1.3, WOOD_DARK)
    stroke(d, [(bx - 2, by - 9), (bx, by - 12)], 1.3, WOOD_DARK)
    stroke(d, [(bx + 7, by + 3), (hx + 2, hy - 19)], 1.8, WOOD)
    Ell(bx + 4.5, by + 1.4, 1.8, 1.8).draw(d, fill=IRON, outline=ink(IRON), width=0.5)
    d.line([(hx + 2, hy - 19), (hx + 1.4, hy + 0.5)], fill=(60, 60, 70), width=0.5)
    # the pail of fish by the hole
    _pail(d, *m.at(-0.12, 0.25))


# -- The trapper's sled -------------------------------------------------------------------------------------

@curio("tundra_sled", size=(130, 116), anchor=(80, 100), cells=rect(3, 1), lands=("taiga",), many=5, sway=2.0,
       glow=dict(period=1700, lo=0.4, hi=1.0, blend="over"))
def tundra_sled(d, g, m):
    """A trapper's sled loaded with pelts (a fox's brush hanging over its side), a bundle lashed in canvas, a coil
    of rope and an axe, skis and snowshoes stuck upright in the snow beside it, a lantern on a crooked pole at its
    front."""
    cx, cy = m.at(-1.0, 0)
    pool(d, cx + 3, cy + 3, 52, 14, 58)
    # skis and a snowshoe stuck in the snow behind it
    for (k, (px, py)) in enumerate(((-2.35, -0.22), (-2.18, -0.36))):
        bx, by = m.at(px, py)
        bx += 1.5
        tip = (bx - 3 + 4 * k, by - 46 + 2 * k)

        def ski(L, bx=bx, by=by, tip=tip):
            cel(L, Limb([(bx, by), tip], [2.3, 1.8]), (190, 62, 50), sh=(1.0, 0.0), line=False)
            L.line([(bx - 0.6, by - 4), (tip[0] - 0.6, tip[1] + 4)], fill=(236, 110, 90), width=0.6)
        done(d, ski, rim=0, deep=0, lw=1.0)
    sx, sy = m.at(-2.0, 0.32)
    sx += 1.0

    def shoe(L):
        frame = Ell(sx, sy - 13, 6.0, 13)
        cel(L, frame, (216, 190, 140), sh=(1.6, 0.0), line=False)
        clipped(L, frame, lambda Q: [Q.line([(sx - 7, sy - 26 + j), (sx + 7, sy - 22 + j)], fill=WOOD_DARK, width=0.55)
                                     for j in [q * 3.5 for q in range(9)]])
        clipped(L, frame, lambda Q: [Q.line([(sx - 7 + j, sy - 27), (sx - 5 + j, sy + 1)], fill=WOOD_DARK, width=0.55)
                                     for j in [q * 3.5 for q in range(5)]])
        L.line(arc_pts(sx, sy - 13, 6.0, 13, 0, 360, 24), fill=WOOD, width=1.6)
    done(d, shoe, rim=0, deep=0, lw=1.0)
    # the runners, curled up at the front, the stanchions and the bed of slats
    x0, x1, y0, y1 = -2.15, -0.05, -0.32, 0.32
    for yy in (y0 + 0.04, y1 - 0.04):
        pts = [m.at(x0 - 0.06, yy, 1.5), m.at(x1, yy, 1.5), m.at(x1 + 0.2, yy, 5), m.at(x1 + 0.22, yy, 12), m.at(x1 + 0.1, yy, 14),
               m.at(x1 + 0.03, yy, 11.5)]
        stroke(d, pts, 2.8, ink(WOOD))
        stroke(d, pts[:5], 1.4, WOOD_LIT)
        for k in range(4):
            xx = x0 + 0.15 + k * 0.6
            stroke(d, [m.at(xx, yy, 2), m.at(xx, yy, 8)], 1.8, ink(WOOD))
            stroke(d, [m.at(xx, yy, 2), m.at(xx, yy, 8)], 0.8, WOOD)

    def bed(L):
        _, lf, _ = box(L, m, x0, y0, x1, y1, 7, 10, WOOD, top=WOOD_LIT, lw=1.0)
        clipped(L, lf, lambda Q: [Q.line([m.at(x0 + k * 0.3, y1, 7), m.at(x0 + k * 0.3, y1, 10)], fill=ink(WOOD), width=0.5) for k in range(1, 7)])
    done(d, bed, rim=0, deep=0, lw=1.2)

    # the load: a heap of pelts lashed under two ropes, a fox's pelt thrown over it, a sack and a coil of rope at its
    # front, an axe stuck in the heap
    def load(L):
        hx, hy = m.at(-1.36, 0.0, 10)
        # pelts folded and stacked: brown, grey, white, each a soft slab with its fur fringed over the one under it
        z = 10
        for (k, (h, col)) in enumerate(((6, (164, 112, 72)), (5, FUR_GREY), (5, (238, 234, 226)))):
            o = 0.05 * k
            x0_, x1_, y0_, y1_ = -1.95 + o, -0.78 - o, -0.27 + o * 0.5, 0.27 - o * 0.5
            tp = Poly([m.at(x0_, y0_, z + h), m.at(x1_, y0_, z + h), m.at(x1_, y1_, z + h), m.at(x0_, y1_, z + h)])
            lf = Poly([m.at(x0_, y1_, z + h), m.at(x1_, y1_, z + h), m.at(x1_, y1_, z), m.at(x0_, y1_, z)])
            rf = Poly([m.at(x1_, y1_, z + h), m.at(x1_, y0_, z + h), m.at(x1_, y0_, z), m.at(x1_, y1_, z)])
            lf.draw(L, fill=col)
            rf.draw(L, fill=shade(col, 1.0))
            tp.draw(L, fill=lit(col, 0.5))
            for i in range(7):
                p = m.at(x0_ + (x1_ - x0_) * (i + 0.5) / 7, y1_, z)
                Poly([(p[0] - 2.4, p[1] - 1.2), (p[0] + 2.4, p[1] - 1.2), (p[0] + 0.4, p[1] + 2.4)]).draw(L, fill=col)
            L.line([m.at(x0_, y1_, z + h), m.at(x1_, y1_, z + h)], fill=lit(col, 1.0), width=0.9)
            z += h
        # the fox's pelt laid over the top, its brush down the near side
        fox = Poly([m.at(-1.75, -0.2, z + 1), m.at(-1.05, -0.2, z + 1), m.at(-1.0, 0.24, z), m.at(-1.8, 0.24, z)])
        cel(L, fox, FOX, sh=(1.4, 0.8), tone=(196, 84, 36), line=False)
        L.line([m.at(-1.7, 0.0, z + 1.2), m.at(-1.1, 0.0, z + 1.2)], fill=(250, 170, 110), width=1.0)
        bx_, by_ = m.at(-1.2, 0.27, z - 1)
        cel(L, Limb([(bx_, by_), (bx_ + 2, by_ + 6), (bx_ - 1, by_ + 12)], [2.6, 3.6, 2.8]), FOX, sh=(1.0, 0.0), tone=(196, 84, 36), line=False)
        cel(L, Ell(bx_ - 0.2, by_ + 13, 2.6, 2.6), (250, 246, 236), sh=None, line=False)
        # two ropes lashing it down
        for xx in (-1.62, -1.08):
            L.line([m.at(xx, 0.3, 10), m.at(xx, 0.3, z + 0.5), m.at(xx, -0.25, z + 0.5)], fill=(96, 66, 44), width=1.2)
        # the sack at the front, tied at its neck
        sx, sy = m.at(-0.44, 0.0, 10)
        sack = Poly([(sx - 8, sy + 3), (sx - 10, sy - 6), (sx - 7, sy - 14), (sx - 2, sy - 17), (sx + 2, sy - 17), (sx + 7, sy - 14),
                     (sx + 10, sy - 6), (sx + 8, sy + 3)])
        cel(L, sack, CANVAS, sh=(2.6, 0.0), tone=shade(CANVAS, 0.9), hi=(1.0, 0.0), hi_tone=lit(CANVAS, 0.9), line=False)
        L.line([(sx - 3, sy - 17), (sx + 3, sy - 17)], fill=ROPE, width=1.6)
        cel(L, Poly([(sx - 3, sy - 17), (sx - 4, sy - 22), (sx, sy - 19), (sx + 4, sy - 22), (sx + 3, sy - 17)]), CANVAS, sh=None, line=False)
        L.line([(sx - 4, sy - 8), (sx - 1, sy - 4), (sx + 4, sy - 9)], fill=shade(CANVAS, 1.0), width=0.6)
        # the axe stuck in the stack
        ax_, ay_ = m.at(-1.75, -0.05, z)
        stroke(L, [(ax_, ay_), (ax_ - 5, ay_ - 16)], 2.0, WOOD_LIT)
        cel(L, Poly([(ax_ - 3, ay_ - 12), (ax_ - 9, ay_ - 15), (ax_ - 9.5, ay_ - 9), (ax_ - 4.4, ay_ - 8.5)]), IRON_LIT, sh=(1.0, 0.0),
            tone=IRON, line=False)
    done(d, load, rim=1.0, rim_k=0.7, deep=1.0, deep_k=0.5, lw=1.4)
    tx, ty = m.at(-1.55, -0.1, 27)
    _snowcap(d, [(tx - 10, ty + 2), (tx - 3, ty - 0.5), (tx + 4, ty + 1)], lift=1.2, w=1.5)
    # the lantern's pole at the front, and the lantern hung from its crook
    px, py = m.at(0.28, 0.2)

    def pole(L):
        stroke(L, [(px, py), (px - 1, py - 54)], 2.8, WOOD_DARK)
        stroke(L, [(px - 1, py - 54), (px - 8, py - 58.5)], 2.0, WOOD_DARK)
    done(d, pole, rim=0, deep=0, lw=0.8)
    _lamp(d, g, px - 8, py - 56, 1.05)


# -- The igloo ----------------------------------------------------------------------------------------------

IGLOO_PROF = ((0, 36), (8, 35), (16, 31.5), (24, 25), (30, 15), (33, 6.5), (34, 0))


@curio("tundra_igloo", size=(130, 104), anchor=(70, 88), cells=rect(3, 2), lands=("snowfield",), many=5,
       glow=dict(period=2200, lo=0.5, hi=1.0, blend="over"),
       emit=[dict(x=-16, y=-56, sx=2, sy=2, kind="mist", rate=1.5, rgb=(0.86, 0.86, 0.88))])
def tundra_igloo(d, g, m):
    """A dome of snow blocks in courses, the doorway of its little tunnel glowing warm under a hide pulled aside, a
    wisp of smoke out of its top; beside it a rack of fish hung to dry and a harpoon stuck in a drift."""
    ix, iy = -1.3, -0.5
    cx, cy = m.at(ix, iy)
    pool(d, cx + 8, cy + 4, 46, 17, 52)

    # the fish rack, behind the dome's right shoulder: crossed poles, a bar, fish hung along it
    p0, p1 = m.at(0.25, -1.25), m.at(0.25, -0.2)

    def rack(L):
        for (px, py) in (p0, p1):
            stroke(L, [(px - 4, py), (px + 3, py - 34)], 2.2, WOOD_DARK)
            stroke(L, [(px + 4, py), (px - 3, py - 34)], 2.2, WOOD)
        a, b = (p0[0], p0[1] - 30), (p1[0], p1[1] - 30)
        stroke(L, [a, b], 2.6, WOOD_LIT)
        for k in range(5):
            t = (k + 0.6) / 5.4
            fx, fy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            col = FISH if k % 2 else SALMON
            fish = Poly([(fx, fy), (fx + 3.0, fy + 4), (fx + 2.6, fy + 12), (fx, fy + 15), (fx - 2.6, fy + 12), (fx - 3.0, fy + 4)])
            cel(L, fish, col, sh=(1.0, 0.0), hi=(0.6, 0.0), line=False)
            Poly([(fx, fy + 14), (fx + 3.4, fy + 18.5), (fx - 3.4, fy + 18.5)]).draw(L, fill=shade(col, 0.6))
            Ell(fx - 0.8, fy + 3.2, 0.8, 0.8).draw(L, fill=(30, 30, 40))
            L.line([(fx, fy + 0.5), (fx, fy - 1.5)], fill=ROPE, width=0.6)
    done(d, rack, rim=0, deep=0, lw=1.1)

    def dome(L):
        lathe(L, m, ix, iy, list(IGLOO_PROF), SNOW, dark=SNOW_SHADE, top=SNOW, lw=1.2, rings=(8, 16, 24, 30))
        # each course's blocks: the joints staggered round it, a block's foot shaded where it sits on the next
        rs = [p[1] for p in IGLOO_PROF]
        zs = [p[0] for p in IGLOO_PROF]
        for c in range(len(zs) - 2):
            z0, z1, r0, r1 = zs[c], zs[c + 1], rs[c], rs[c + 1]
            n = 7 - c
            for k in range(n):
                a = math.pi * (k + (0.5 if c % 2 else 0.0) + 0.5) / n
                xa, ya = cx - r0 * math.cos(a), cy - z0 + r0 * 0.5 * math.sin(a)
                xb, yb = cx - r1 * math.cos(a), cy - z1 + r1 * 0.5 * math.sin(a)
                L.line([(xa, ya - 0.5), (xb, yb + 0.4)], fill=mix(ink(SNOW_SHADE), SNOW_SHADE, 0.45), width=0.7)
                if math.cos(a) < -0.35:
                    L.line([(xa + 0.8, ya - 1.2), (xb + 0.8, yb + 0.6)], fill=SNOW_DEEP, width=0.9)
        # a blue shade down its far side, deeper toward the foot
        L.line(arc_pts(cx, cy - 1, 35, 17, 20, 70, 10), fill=SNOW_DEEP, width=2.0)
    done(d, dome, rim=1.2, rim_k=0.4, deep=2.4, deep_k=0.9, lw=1.5, line=ink(SNOW_SHADE))
    # the vent at its top, sooty
    vx, vy = m.at(ix, iy, 33.4)
    cel(d, Ell(vx, vy - 1, 4.6, 2.2), (96, 104, 126), sh=None, lw=0.9, line_color=ink(SNOW_SHADE))
    Ell(vx + 0.8, vy - 0.6, 2.4, 1.0).draw(d, fill=(56, 60, 76))
    # snow drifted at its foot, round to the tunnel
    _drift(d, [Ell(cx - 26, cy + 3, 9.5, 4), Ell(cx - 14, cy + 6, 11, 4.2), Ell(cx + 27, cy + 1, 9, 4)])
    # the tunnel out toward us, its blocks, its doorway lit and the hide hung back from it
    tx, ty = m.at(ix + 0.78, iy + 0.78)

    def tunnel(L):
        tun = Poly(arc_pts(tx, ty - 2, 14, 17, 180, 360, 14) + [(tx + 14, ty + 2), (tx - 14, ty + 2)])
        cel(L, tun, SNOW, sh=(3.6, 0.0), tone=SNOW_SHADE, line=False)
        for (a0, a1) in ((200, 236), (250, 290), (304, 340)):
            p = arc_pts(tx, ty - 2, 14, 17, a0, a1, 4)
            L.line([p[0], (p[0][0] * 0.55 + tx * 0.45, p[0][1] * 0.55 + (ty - 2) * 0.45)], fill=mix(ink(SNOW_SHADE), SNOW_SHADE, 0.45), width=0.7)
        L.line(arc_pts(tx, ty - 2, 10.5, 13, 185, 355, 12), fill=SNOW_SHADE, width=1.0)
        door = Poly(arc_pts(tx - 1, ty - 1, 7.5, 11, 180, 360, 10) + [(tx + 6.5, ty + 2), (tx - 8.5, ty + 2)])
        cel(L, door, (255, 178, 84), sh=None, lw=1.0, line_color=(150, 90, 60))
        Ell(tx - 1.5, ty - 2, 3.8, 5.5).draw(L, fill=(255, 234, 176))
        # the hide pulled aside to the right, its fur edge
        cel(L, Poly([(tx + 1.5, ty - 11), (tx + 6.8, ty - 7), (tx + 7.2, ty + 2), (tx + 2.5, ty + 2), (tx + 3.5, ty - 6)]), FUR, sh=(1.0, 0.0),
            lw=0.8)
        if g is not None:
            glow_dot(g, tx - 1, ty - 3, 17, (255, 180, 90))
            glow_shape(g, door, (255, 196, 110))
            Ell(tx - 1.5, ty - 2, 3.8, 5.5).draw(g, fill=(255, 234, 176))
    done(d, tunnel, rim=0.9, rim_k=0.4, deep=1.8, deep_k=0.8, lw=1.4, line=ink(SNOW_SHADE))
    # warm light spilled on the snow before the door
    over(d, Poly(arc_pts(tx - 1, ty + 4, 9, 3.2, 0, 360, 14)), (255, 206, 130, 110))
    # the harpoon stuck in a drift by the door
    hx, hy = m.at(ix + 1.45, iy + 0.15)
    _drift(d, [Ell(hx, hy, 7, 3), Ell(hx + 5, hy + 1, 5, 2.4)], lw=1.0)
    stroke(d, [(hx, hy - 1), (hx - 5, hy - 40)], 2.0, ink(WOOD))
    stroke(d, [(hx, hy - 1), (hx - 5, hy - 40)], 1.1, WOOD_LIT)
    cel(d, Poly([(hx - 5.2, hy - 40), (hx - 7.6, hy - 44), (hx - 6.2, hy - 51), (hx - 3.6, hy - 44)]), IRON_LIT, sh=(0.8, 0.0), tone=IRON, lw=0.8)
    d.line([(hx - 4.5, hy - 34), (hx - 2.5, hy - 31), (hx - 3.8, hy - 28)], fill=ROPE, width=0.8)


# -- The cairn ----------------------------------------------------------------------------------------------

FLAGS = ((64, 120, 214), (246, 246, 240), (216, 60, 54), (82, 170, 90), (246, 204, 64))
CAIRN_STONES = ((0, 21, 8, ROCK), (7, 17, 7, ROCK_LIT), (13.5, 14.5, 6.5, ROCK_DARK), (19.5, 11.5, 5.5, ROCK),
                (24.5, 9.5, 5, (150, 132, 128)), (29, 7, 4.5, ROCK_LIT), (33, 5, 3.6, ROCK))


@curio("tundra_cairn", size=(92, 112), anchor=(46, 96), cells=rect(2, 2), lands=("crags",), many=4, sway=4.0)
def tundra_cairn(d, g, m):
    """A cairn of flat stones piled high, capped in snow, a pole out of its top with cloths knotted to it and lines
    of small coloured flags strung from it to stones on the ground, flying in the wind."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 28, 11, 62)
    top = (cx + 1, cy - 64.5)
    ends = [m.at(-1.3, 0.3), m.at(0.3, -1.3), m.at(-1.32, -1.25)]
    # the far lines first, behind the cairn
    _flagline(d, top, ends[2], 2, sag=6)
    _flagline(d, top, ends[1], 1)
    for (i, (z, rx, h, col)) in enumerate(CAIRN_STONES):
        u = (-2, 2, -1, 1.5, -1, 0.5, 0)[i]
        _stone(d, cx + u, cy - z + 1, rx, h, col=col, seed=i * 1.37, snow=(i in (1, 3, 5, 6)), lw=1.25)
    # the pole, a knob carved at its top and a red cloth and a gold one knotted under it, their ends flying
    stroke(d, [(cx, cy - 34), top], 3.2, ink(WOOD))
    stroke(d, [(cx - 0.4, cy - 34), (top[0] - 0.4, top[1])], 1.6, WOOD_LIT)
    kx, ky = top[0], top[1] + 7

    def knot(L):
        for (col, dy, ln) in (((236, 186, 60), 1.6, 15), ((214, 52, 46), 0.0, 19)):
            tail = Poly([(kx, ky + dy - 1.6), (kx + ln * 0.5, ky + dy - 0.4), (kx + ln, ky + dy + 1.4), (kx + ln * 0.8, ky + dy + 2.6),
                         (kx + ln * 0.45, ky + dy + 2.2), (kx, ky + dy + 2.2)])
            cel(L, tail, col, sh=(0.0, -1.0), line=False)
        cel(L, Ell(kx, ky + 0.4, 2.6, 2.4), (214, 52, 46), sh=(0.8, 0.0), line=False)
        cel(L, Ell(top[0] - 0.2, top[1] - 0.6, 2.2, 2.0), WOOD_LIT, sh=(0.8, 0.0), tone=WOOD, line=False)
    done(d, knot, rim=0, deep=0, lw=0.9)
    _flagline(d, top, ends[0], 0)
    for (ex, ey) in ends:
        _stone(d, ex, ey, 4.4, 3.4, seed=ex, snow=True, lw=1.0)


def _flagline(d, a, b, seed, sag=9):
    """A line from a to b, sagging, small flags hung along it in their colours, each a little lit on its left."""
    pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * math.sin(math.pi * t)) for t in (i / 9.0 for i in range(10))]
    d.line(pts, fill=(80, 70, 60), width=0.8)
    for i in range(1, 9):
        x, y = pts[i]
        col = FLAGS[(i + seed) % len(FLAGS)]
        flag = Poly([(x - 2.2, y), (x + 2.2, y), (x + 2.6, y + 5.0), (x + 0.2, y + 4.2), (x - 2.0, y + 5.2)])
        cel(d, flag, col, sh=(1.0, 0.0), lw=0.55)


# -- The sunken ship's mast ---------------------------------------------------------------------------------

@curio("tundra_mast", size=(124, 230), anchor=(56, 214), cells=rect(1, 1), lands=(), many=2, sway=5.0)
def tundra_mast(d, g, m):
    """The top of a ship's mast standing out of the snow where she went under the ice: her sail frozen furled on its
    yard, crusted with snow and hung with icicles, its crow's nest, a torn red pennant flying from its truck, its
    ratlines hanging broken, slabs of ice heaved up round its foot."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 21, 8, 62)
    lean = 0.06
    at = lambda z: (x + z * lean, y - z)     # noqa: E731
    yx, yy = at(132)
    nx, ny = at(160)
    # the slabs heaved up behind it
    for (u, v, w, h, k) in ((-12, -2, 10, 10, 0), (8, -4, 11, 9, 1)):
        slab = Poly([(x + u - w, y + v), (x + u - w * 0.5, y + v - h), (x + u + w * 0.6, y + v - h * 0.8), (x + u + w, y + v)])

        def lay(L, slab=slab, k=k, u=u, v=v, w=w, h=h):
            cel(L, slab, ICE_PALE if k else ICE, sh=(2.6, 0.0), tone=ICE_SHADE, line=False)
            L.line([(x + u - w * 0.5, y + v - h), (x + u - w * 0.2, y + v)], fill=(230, 248, 255), width=0.8)
        done(d, lay, rim=0, deep=0, lw=1.1, line=ink(ICE))
    # the ratlines: a net of rope hanging from the crow's nest, broken off short of the snow
    for side in (-1, 1):
        top_ = [(nx + side * 4, ny + 4), (nx + side * 10, ny + 4)]
        foot = [(nx + side * 24, ny + 58), (nx + side * 36, ny + 50)]
        for k in range(3):
            t = k / 2.0
            p0 = (top_[0][0] + (top_[1][0] - top_[0][0]) * t, top_[0][1])
            p1 = (foot[0][0] + (foot[1][0] - foot[0][0]) * t, foot[0][1] + (foot[1][1] - foot[0][1]) * t)
            d.line([p0, p1], fill=(70, 58, 48), width=0.9)
        for j in range(1, 6):
            s = j / 6.0
            a = (top_[0][0] + (foot[0][0] - top_[0][0]) * s, top_[0][1] + (foot[0][1] - top_[0][1]) * s)
            b = (top_[1][0] + (foot[1][0] - top_[1][0]) * s, top_[1][1] + (foot[1][1] - top_[1][1]) * s)
            d.line([a, b], fill=(96, 80, 64), width=0.7)
    # the mast, its iron bands
    def mast(L):
        cel(L, Limb([at(0), at(196)], [4.8, 3.0], cap=True), WOOD, sh=(2.2, 0.0), hi=(1.0, 0), tone=WOOD_DARK, hi_tone=WOOD_LIT, line=False)
        for z in (40, 90, 150, 186):
            p = at(z)
            w_ = 4.9 - 1.8 * z / 198
            L.line([(p[0] - w_, p[1]), (p[0] + w_, p[1] - 0.4)], fill=IRON, width=1.6)
        cel(L, Ell(*at(196.6), 3.2, 2.2), WOOD_DARK, sh=None, line=False)
    done(d, mast, rim=0, deep=0, lw=1.3)
    # broken shrouds hanging from the yard's ends
    for (u, ln) in ((-36, 56), (-22, 40), (26, 48), (38, 30)):
        d.line([(yx + u, yy + 2), (yx + u * 0.9 + 2, yy + ln)], fill=(70, 58, 48), width=0.9)

    # the yard, the sail frozen furled along it: a fat roll of grey canvas lashed in gaskets, snow along its top
    def yard(L):
        cel(L, Limb([(yx - 42, yy + 3), (yx + 42, yy - 3)], 2.6), WOOD_DARK, sh=(0.8, 0.0), line=False)
        roll = [(yx - 38 + 76 * t, yy + 6 - 6 * t + 1.6 * math.sin(t * 9)) for t in (i / 8.0 for i in range(9))]
        cel(L, Limb(roll, [4.4, 5.6, 6.2, 6.0, 6.4, 6.0, 5.8, 5.2, 4.0], cap=True, cap0=True), (206, 200, 184), sh=(0.0, 2.2),
            tone=(160, 156, 152), line=False)
        for t in (0.15, 0.38, 0.62, 0.85):
            p = (yx - 38 + 76 * t, yy + 6 - 6 * t)
            L.line([(p[0] - 1, p[1] - 6), (p[0] + 1, p[1] + 6)], fill=(120, 96, 70), width=1.2)
    done(d, yard, rim=0.8, rim_k=0.5, deep=0, lw=1.2)
    _snowcap(d, [(yx - 42 + 7 * i, yy + 0.5 - 0.0714 * 7 * i) for i in range(13)], lift=3.4, w=2.8, seed=1.0)
    for (k, u) in enumerate((-36, -27, -17, -7, 4, 13, 22, 31, 40)):
        ln = 6 + 6 * ((k * 7) % 3)
        ix, iy = yx + u, yy + 10 - u * 0.07
        cel(d, Poly([(ix - 1.8, iy), (ix + 1.8, iy), (ix + 0.2, iy + ln)]), ICE_PALE, sh=(0.8, 0.0), tone=ICE, lw=0.7, line_color=ink(ICE))

    # the crow's nest: a tub of staves round the mast, its rim and a snow cap
    def nest(L):
        tub = Poly([(nx - 12, ny - 9), (nx + 12, ny - 9), (nx + 9.5, ny + 5), (nx - 9.5, ny + 5)])
        cel(L, tub, WOOD, sh=(3.4, 0.0), hi=(1.4, 0), tone=WOOD_DARK, hi_tone=WOOD_LIT, line=False)
        for k in (-6.5, -2, 2.5, 7):
            L.line([(nx + k, ny - 9), (nx + k * 0.82, ny + 5)], fill=ink(WOOD), width=0.55)
        L.line([(nx - 11.6, ny - 4), (nx + 11.4, ny - 4)], fill=IRON, width=1.4)
        L.line([(nx - 10.2, ny + 2), (nx + 10.2, ny + 2)], fill=IRON, width=1.4)
    done(d, nest, rim=0, deep=0, lw=1.3)
    _snowcap(d, [(nx - 13, ny - 9), (nx - 4, ny - 10), (nx + 5, ny - 10), (nx + 13, ny - 9)], lift=2.8, w=2.2, seed=2.0)
    # the pennant: a long tail of red, torn, flying out to the right from the truck
    px, py = at(192)
    pen = Poly([(px, py - 3.4), (px + 18, py - 1.4), (px + 34, py + 2.6), (px + 50, py + 0.6), (px + 42, py + 5), (px + 50, py + 9.4),
                (px + 30, py + 8.4), (px + 16, py + 6.4), (px, py + 5.4)])

    def pennant(L):
        cel(L, pen, (214, 52, 46), sh=(0.0, -1.8), tone=(156, 34, 44), hi=(0.0, 1.0), hi_tone=(240, 96, 80), line=False)
        L.line([(px + 8, py + 1), (px + 26, py + 3.4)], fill=(156, 34, 44), width=0.6)
    done(d, pennant, rim=0, deep=0, lw=1.1)
    cel(d, Ell(px, py - 4, 3.2, 2.4), WOOD_DARK, sh=None, lw=0.8)
    # snow drifted round its foot
    _drift(d, [Ell(x - 4, y - 1, 12.5, 4.6), Ell(x + 6, y, 9, 3.6)])
