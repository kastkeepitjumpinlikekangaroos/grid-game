"""The Colony's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Fallen Ark, a starship come down
in the salvage fields long ago, and the Singing Shards, crystals many characters tall round the crater that grew
them in the crystal flats. The Colony is drawn under the space grade, where lights show and glows carry: the
Ark's engine core still burning, its portholes lit here and there, sparks off the cables at its tear, a lamp
blinking on its fin; the Shards lit from inside, violet and cyan by turns.

The Ark is a broken length of its hull lying sunk a third of its depth in the dust it ploughed (`ark_hull`), its
axis turned a little from across the screen (`ARK_TURN`) so that its stern is nearer us than its broken end: so
its frames are seen as rings, narrow ones, and its length still reads as a length. The bell of its engine
(`ark_engine`, with the glow) is swung over on its mount toward us, so its mouth and its core face whoever comes
down the furrow behind it; the frames left standing past its broken end (`ark_rib`, `ark_rib_bare`) are arches
to walk under, and pieces of its plating stand stuck in the furrow's banks (`ark_plate`, `ark_plate_bent`). Each
picture is cut to what it draws (`_fitted`), its parts placed from the one geometry (`AD`, `AN`, `_hp`), so
scripts/realm_wonders.py's `fallen_ark` stands them by the anchors that geometry gives. A point of the hull is (s, a, r): s units along it from its broken end toward its stern, `a`
degrees round its axis from the side toward us (0) over its top (90), r units out from the axis (`_hp`)."""

import math

from generate_landmarks import band, done  # noqa: E402
from generate_landmarks import (SHADOW, Ell, Limb, Poly, arc_pts, bez, blob, cel, clip_to, clipped, glow_dot,  # noqa: F401
                                glow_shape, hull, ink, landmark, lit, mask_of, mix, over, pool, rect, shade, solid,
                                solid_faces, stroke, tones, HW, HH)

# The Ark: a white hull in a faded orange livery, steel frames, a gunmetal engine
PLATE = (214, 216, 222)
PLATE_DARK = (160, 164, 182)
PLATE_LIT = (236, 238, 242)
PLATE_OLD = (200, 202, 212)      # plates put on since it was built, a shade apart
LIVERY = (226, 124, 52)
SOOT = (70, 64, 72)
FRAME = (118, 128, 152)
FRAME_DARK = (78, 84, 110)
FRAME_LIT = (168, 178, 200)
GUN = (92, 100, 122)             # the engine's bell and the stern's plate
GUN_DARK = (60, 64, 86)
GUN_LIT = (138, 146, 168)
BELL_MID = (118, 110, 140)       # the bell, tempered violet by its own heat
BELL_LIT = (150, 140, 168)
BELL_DARK = (84, 78, 108)
INSIDE = (44, 44, 62)            # its dark inside, through the tear
INSIDE_FAR = (66, 70, 94)        # ...the inside of its far side, lit through the tear
CORE = (120, 236, 255)           # what burns in it still
CORE_PALE = (220, 255, 255)
CORE_DEEP = (30, 90, 170)
RED_LAMP = (255, 70, 60)
SPARK = (255, 220, 140)
WARM_PANE = (255, 214, 128)      # a porthole with a light on behind it
COOL_PANE = (150, 232, 255)
DARK_PANE = (52, 62, 92)
DUST = (192, 142, 94)            # the dust plain's own (the tile `dirt`), drifted against it
DUST_LIT = (212, 168, 118)


def _h(a, b):
    """A stable number in [0, 1) from two."""
    n = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - math.floor(n)


def _hull2(pts):
    """The outline of a cloud of points on the picture (its convex hull)."""
    pts = sorted(set((round(x, 3), round(y, 3)) for (x, y) in pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return Poly(lo[:-1] + hi[:-1])


# -- The Fallen Ark: where its parts are ------------------------------------------------------------------

CU = 24.5                 # a cell's length in the units heights are in (generate_landmarks.CELL_UNITS)
ARK_TURN = 22.0           # degrees its axis is turned from across the screen toward x: its stern is nearer us
ARK_R = 100.0             # its hull's radius
ARK_ZC = 34.0             # its axis's height: it lies sunk a third of its depth
ARK_L = 560.0             # its length, from its broken end (s = 0) to its stern plate
ARK_STATION = 46.0        # its frames are this far apart (the seams of its plating)
_AT = math.radians(-45.0 + ARK_TURN)
AD = (math.cos(_AT), math.sin(_AT))       # along it toward its stern, a unit in cells
AN = (-AD[1], AD[0])                      # across it toward us
A_LOW = -math.degrees(math.asin(ARK_ZC / ARK_R))     # where its side goes into the dust toward us
SPREAD = math.sqrt(ARK_R ** 2 - ARK_ZC ** 2)         # how far either side of its axis it meets the dust
_SNY = (AN[0] + AN[1]) * HH / CU
A_TOP = 180.0 - math.degrees(math.atan(1.0 / _SNY))  # the line along its top that is its outline on the screen
# its engine's bell: swung over on its mount toward us by GIMBAL degrees; (b, r) its outline from its throat out
GIMBAL = 34.0
_BT = _AT + math.radians(GIMBAL)
BD = (math.cos(_BT), math.sin(_BT))
BN = (-BD[1], BD[0])
BELL = ((0.0, 52.0), (14.0, 54.0), (30.0, 52.0), (66.0, 62.0), (104.0, 82.0))
# the frames left standing past its broken end: where each is, along it (units, back from its broken end)
RIB_AT = (-118.0, -236.0)


def _tear(a):
    """How far back from its broken end its plating is torn away, `a` degrees round it (0 where it is whole)."""
    if a < 6.0 or a > 104.0:
        return 0.0
    t = (a - 6.0) / 98.0
    base = 70.0 + 70.0 * math.sin(math.pi * t) ** 0.7
    return base + 26.0 * (_h(round(a / 9.0), 4.1) - 0.5)


def _hp(m, o, s, a, r=ARK_R, zc=ARK_ZC, d=AD, n=AN):
    """A point of the hull (or of anything round its axis): s units along it from its broken end, `a` degrees round
    from the side toward us (0) over its top (90), r units out; `o` its broken end's axis on the ground, in cells."""
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return m.at(o[0] + (d[0] * s + n[0] * r * ca) / CU, o[1] + (d[1] * s + n[1] * r * ca) / CU, zc + r * sa)


def _ring(m, o, s, a0, a1, r=ARK_R, k=18, **kw):
    return [_hp(m, o, s, a0 + (a1 - a0) * i / k, r, **kw) for i in range(k + 1)]


def _patch(m, o, s0, s1, a0, a1, r=ARK_R, k=10):
    """The piece of the hull's skin between two stations and two angles."""
    return Poly(_ring(m, o, s0, a0, a1, r, k) + _ring(m, o, s1, a1, a0, r, k))


def _spot(m, o, s, a, rad, k=16, r=ARK_R):
    """A round thing `rad` units across its middle laid on the hull's skin at (s, a): a porthole, a sign."""
    return Poly([_hp(m, o, s + rad * math.cos(2 * math.pi * i / k), a + math.degrees(rad * math.sin(2 * math.pi * i / k) / r), r)
                 for i in range(k)])


def _bell_pt(m, c, b, a, r):
    """A point of the bell: b units out from its throat along its axis (from c, the stern's middle on the ground,
    in cells), `a` degrees round, r units out."""
    return _hp(m, c, b, a, r, d=BD, n=BN)


def _cells_where(o, inside):
    """The cells whose middles lie where `inside(s, p)` says (s units along the hull from `o`, p across it)."""
    out = []
    for y in range(-30, 31):
        for x in range(-30, 31):
            dx, dy = x - o[0], y - o[1]
            if inside((dx * AD[0] + dy * AD[1]) * CU, (dx * AN[0] + dy * AN[1]) * CU):
                out.append((x, y))
    return out


def _hull_in(s, p):
    return 2.0 <= s <= ARK_L - 4.0 and -SPREAD + 6.0 <= p <= SPREAD - 4.0


def _bell_in(s, p):
    # the bell's foot: its throat at the stern's middle, out along BD (s, p are along and across the HULL)
    b = s - ARK_L
    # into the bell's own frame
    ang = math.radians(GIMBAL)
    bb = b * math.cos(ang) + p * math.sin(ang)
    pp = -b * math.sin(ang) + p * math.cos(ang)
    if not (-10.0 <= bb <= BELL[-1][0] - 6.0):
        return False
    r = BELL[0][1] + (max(0.0, bb) / BELL[-1][0]) * (BELL[-1][1] - BELL[0][1])
    half = math.sqrt(max(0.0, r * r - ARK_ZC ** 2))
    return abs(pp) <= half - 2.0


class _At:
    """`Mark.at`'s projection, about an anchor at (ax, ay) of a picture."""

    def __init__(self, ax=0.0, ay=0.0):
        self.ax, self.ay = ax, ay

    def at(self, x, y, h=0.0):
        return (self.ax + (x - y) * HW, self.ay + (x + y) * HH - h)


def _footing(cells):
    """The anchor of a footing (its nearest cell) and its cells from it."""
    ax, ay = max(cells, key=lambda c: (c[0] + c[1], c[0]))
    return (ax, ay), [(x - ax, y - ay) for (x, y) in cells]


def _frame_size(pts, pad=12):
    """A picture's size (even each way) and its anchor's place in it, from the points it draws about an anchor at
    (0, 0)."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0, x1, y1 = min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad
    w, h = int(math.ceil(x1 - x0)), int(math.ceil(y1 - y0))
    w += w % 2
    h += h % 2
    return (w, h), (int(round(-x0)), int(round(-y0)))


def _fitted(kind, size, anchor, pad=6, **kw):
    """`landmark`, its picture cut down to what its function draws and `pad` units round it: the function is drawn
    once, small, about a provisional anchor in a picture of a provisional size, to find out where it draws."""
    def deco(fn):
        from PIL import Image, ImageDraw
        from generate_landmarks import MarkDraw
        s = 0.5
        layers = []

        def layer():
            im = Image.new("RGBA", (int(size[0] * s), int(size[1] * s)), (0, 0, 0, 0))
            layers.append(im)
            return MarkDraw(ImageDraw.Draw(im), s, im)
        d = layer()
        g = layer() if kw.get("glow") else None
        fn(d, g, _At(*anchor))
        boxes = [b for b in (im.getchannel("A").getbbox() for im in layers) if b]
        x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
        x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
        assert x0 > 0 and y0 > 0 and x1 < size[0] * s and y1 < size[1] * s, f"{kind}: draws past its provisional picture"
        x0, y0, x1, y1 = x0 / s - pad, y0 / s - pad, x1 / s + pad, y1 / s + pad
        w, h = int(math.ceil(x1 - x0)), int(math.ceil(y1 - y0))
        return landmark(kind, size=(w + w % 2, h + h % 2), anchor=(int(round(anchor[0] - x0)), int(round(anchor[1] - y0))),
                        **kw)(fn)
    return deco


# the hull: its broken end's axis is on the middle of cell (0, 0) of a layout of its own, its footing the cells
# under it, its anchor the nearest of them
_HULL_CELLS = _cells_where((0.0, 0.0), _hull_in)
HULL_ANCHOR, HULL_CELLS = _footing(_HULL_CELLS)
HULL_O = (-HULL_ANCHOR[0], -HULL_ANCHOR[1])          # its broken end's axis on the ground, from the anchor


def _hull_outline_pts(m, o):
    pts = _ring(m, o, -64.0, A_LOW, A_TOP, ARK_R + 8) + _ring(m, o, ARK_L, A_LOW, 180 - A_LOW, ARK_R + 4)
    pts += [m.at(o[0] + (AD[0] * s + AN[0] * p) / CU, o[1] + (AD[1] * s + AN[1] * p) / CU) for s in (-24.0, ARK_L + 34)
            for p in (SPREAD + 26, -SPREAD)]
    pts += [_hp(m, o, ARK_L - 92.0, 90.0, ARK_R + 112.0)]      # the fin's tip
    return pts


HULL_SIZE, HULL_AT = _frame_size(_hull_outline_pts(_At(), HULL_O), pad=40)

# the bell: its throat on the stern's middle; its footing the cells under it (none of the hull's), anchor the nearest
_STERN = (AD[0] * ARK_L / CU, AD[1] * ARK_L / CU)       # the stern's middle on the ground, in the hull's own layout
def _close_gaps(own, other):
    """`own` with the cells added that would leave a gap of one or two cells along a row or a column between it and
    itself or `other` (the map's rule: cover touches cover or stands three clear of it)."""
    own = set(own)
    xs, ys = [x for (x, _) in own], [y for (_, y) in own]
    box = (min(xs) - 3, max(xs) + 3, min(ys) - 3, max(ys) + 3)
    for _ in range(3):
        cover = own | set(other)
        for y in range(box[2], box[3] + 1):
            for x in range(box[0], box[1] + 1):
                if (x, y) in cover:
                    continue
                for (dx, dy) in ((1, 0), (0, 1)):
                    for (k0, k1) in ((1, 1), (1, 2), (2, 1)):
                        a, b = (x - dx * k0, y - dy * k0), (x + dx * k1, y + dy * k1)
                        if a in cover and b in cover and (a in own or b in own):
                            own.add((x, y))
    return sorted(own)


_BELL_CELLS = _close_gaps([c for c in _cells_where((0.0, 0.0), _bell_in) if c not in set(_HULL_CELLS)], _HULL_CELLS)
BELL_ANCHOR, BELL_CELLS = _footing(_BELL_CELLS)
BELL_O = (_STERN[0] - BELL_ANCHOR[0], _STERN[1] - BELL_ANCHOR[1])


def _bell_outline_pts(m, c):
    pts = []
    for (b, r) in BELL:
        pts += [_bell_pt(m, c, b, a, r + 6) for a in range(-40, 230, 15)]
    pts += [_hp(m, c, -10.0, a, 86.0) for a in range(-30, 220, 15)]
    fx, fy = _hp(m, c, BELL[-1][0] * 0.6, 0.0, 0.0, zc=0.0, d=BD, n=BN)      # its shadow's pool
    pts += [(fx + 8 - 92, fy + 14 - 32), (fx + 8 + 92, fy + 14 + 32)]
    return pts


ENGINE_SIZE, ENGINE_AT = _frame_size(_bell_outline_pts(_At(), BELL_O), pad=50)


def _rib_layout(s_at):
    """A frame standing past the broken end, `s_at` units along the hull from it: its two feet (the cells where its
    ring goes into the dust either side), the cells between them it stands over, its anchor the nearer foot."""
    c = (AD[0] * s_at / CU, AD[1] * s_at / CU)
    near = (int(round(c[0] + AN[0] * (SPREAD - 8) / CU)), int(round(c[1] + AN[1] * (SPREAD - 8) / CU)))
    far = (int(round(c[0] - AN[0] * (SPREAD - 8) / CU)), int(round(c[1] - AN[1] * (SPREAD - 8) / CU)))
    over_ = []
    for y in range(-30, 31):
        for x in range(-30, 31):
            dx, dy = x - c[0], y - c[1]
            s_ = (dx * AD[0] + dy * AD[1]) * CU
            p_ = (dx * AN[0] + dy * AN[1]) * CU
            if abs(s_) <= 0.62 * CU and abs(p_) < SPREAD - 8 and (x, y) not in (near, far):
                over_.append((x, y))
    o = (-near[0], -near[1])
    cells = [(0, 0), (far[0] - near[0], far[1] - near[1])]
    under = [(x - near[0], y - near[1]) for (x, y) in over_]
    centre = (c[0] - near[0], c[1] - near[1])
    return centre, cells, under, near


RIBS = [_rib_layout(s) for s in RIB_AT]


def _rib_size(centre):
    m = _At()
    pts = [_hp(m, centre, ds, a, ARK_R + 6) for a in range(int(A_LOW) - 2, int(182 - A_LOW), 6) for ds in (-42.0, 42.0)]
    pts += [m.at(centre[0] + AN[0] * p / CU, centre[1] + AN[1] * p / CU) for p in (SPREAD + 6, -SPREAD - 6)]
    return _frame_size(pts, pad=40)


def _ground(m, o, s, p):
    """The point on the ground s units along the hull from `o` and p across it (toward us)."""
    return m.at(o[0] + (AD[0] * s + AN[0] * p) / CU, o[1] + (AD[1] * s + AN[1] * p) / CU)


def _band_k(a):
    """How much the hull's skin `a` degrees round faces the light (generate_landmarks.TOWARD_LIGHT), -1 to 1."""
    lx, ly, lz = -0.549, 0.350, 0.759
    return math.cos(math.radians(a)) * (AN[0] * lx + AN[1] * ly) + math.sin(math.radians(a)) * lz


def _turn_at(k):
    """The angle round the hull's near side and top where its skin turns to face the light by `k`."""
    lo, hi = A_LOW, A_TOP
    for _ in range(40):
        mid = (lo + hi) / 2.0
        if _band_k(mid) < k:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


A_MID = _turn_at(0.12)       # below this its side is in shade
A_LIT = _turn_at(0.55)       # above this it is its lit top
PORT_A = 13.0                # its portholes' row
STRIPE = (22.0, 33.0)        # its livery's band


def _port_at(k):
    return 23.0 + ARK_STATION * k


PORTS = [k for k in range(2, 12) if _port_at(k) < ARK_L - 50.0]
PORTS_LIT = {4: WARM_PANE, 7: COOL_PANE, 9: WARM_PANE}
HATCH = (_port_at(6) - 18.0, _port_at(6) + 18.0)      # the hatch in its side, where a porthole would be
FIN = ((-252, 0), (-214, 22), (-160, 62), (-126, 90), (-102, 102), (-82, 104), (-72, 84), (-62, 40), (-52, 0))


def _fin_pt(m, o, s, h):
    """A point of the fin, which stands on the hull's top in the plane of its axis: s units along, h over the top."""
    return m.at(o[0] + AD[0] * s / CU, o[1] + AD[1] * s / CU, ARK_ZC + ARK_R - 3.0 + h)


_HM = _At()
_LAMP = _hp(_HM, HULL_O, 44.0, 70.0, ARK_R - 30.0)                 # the red lamp hung in the tear
_SPARK = _hp(_HM, HULL_O, 96.0, 24.0, ARK_R - 14.0)                # a cable's bare end, sparking
_FIN_TIP = _fin_pt(_HM, HULL_O, ARK_L - 92.0, 108.0)
_PORT_LIGHTS = [_hp(_HM, HULL_O, _port_at(k), PORT_A) for k in sorted(PORTS_LIT)]


@_fitted("ark_hull", size=HULL_SIZE, anchor=HULL_AT, cells=HULL_CELLS,
          lights=[dict(x=round(_LAMP[0]), y=round(_LAMP[1] + 70), w=150, rgb=(1.0, 0.3, 0.25), a=0.5, mode="flicker"),
                  dict(x=round(_FIN_TIP[0]), y=round(_FIN_TIP[1]), w=60, rgb=(1.0, 0.25, 0.2), a=0.6, mode="spark")]
          + [dict(x=round(x), y=round(y + 4), w=56, rgb=(1.0, 0.85, 0.55), a=0.35) for (x, y) in _PORT_LIGHTS],
          emit=[dict(x=round(_SPARK[0]), y=round(_SPARK[1]), sx=6, sy=6, kind="sparks", rate=3, rgb=(1.0, 0.85, 0.5)),
                dict(x=round(_LAMP[0] - 10), y=round(_LAMP[1] - 40), sx=30, sy=10, kind="mist", rate=1, rgb=(0.55, 0.52, 0.56))])
def ark_hull(d, g, m):
    """The Fallen Ark: a broken length of its hull, as long as a street, lying sunk a third of its depth in the dust
    it ploughed: white plates in their seams, a row of portholes (a few still lit), its faded orange livery, a hatch,
    scorched along its belly where it burned coming down, dust drifted against it and settled on its back; its
    fin standing from its back near the stern, swept, its sign faded on it and its lamp still blinking; its stern
    plate turned toward us where the engine hangs (`ark_engine`); and its broken end torn open, the plating ripped
    back so its frames show, its dark inside and the dust blown into it, stringers standing out of the break,
    cables hanging, sparking."""
    o = HULL_O
    L, R = ARK_L, ARK_R

    def P(s, a, r=R):
        return _hp(m, o, s, a, r)
    # its shadow on the dust before it, and past its stern
    over(d, Poly([_ground(m, o, -8, SPREAD - 30), _ground(m, o, L + 14, SPREAD - 30), _ground(m, o, L + 30, SPREAD + 10),
                  _ground(m, o, L - 30, SPREAD + 24), _ground(m, o, 40, SPREAD + 22), _ground(m, o, -20, SPREAD + 6)]),
         SHADOW + (70,))
    # the body: its outline, then its skin in three tones by how each part faces the light
    body = _hull2(_ring(m, o, 0.0, A_LOW, 180 - A_LOW, R, 30) + _ring(m, o, L, A_LOW, 180 - A_LOW, R, 30))
    body.draw(d, fill=PLATE)

    def skin(l):
        _patch(m, o, -1, L + 1, A_LOW - 1, A_MID, R, 8).draw(l, fill=PLATE_DARK)
        _patch(m, o, -1, L + 1, A_LIT, A_TOP + 0.5, R, 16).draw(l, fill=PLATE_LIT)
        # plates put on since, a shade apart, here and there
        for (k, a0, a1) in ((1, A_LIT, 92), (4, 64, A_TOP), (5, A_MID, 22), (8, A_LIT, 80), (9, 2, 12), (10, 90, A_TOP), (11, A_LIT, 64)):
            s0 = k * ARK_STATION
            tone = PLATE_OLD if a0 >= A_LIT else mix(PLATE, PLATE_DARK, 0.25)
            _patch(m, o, s0, s0 + ARK_STATION, a0, a1, R, 6).draw(l, fill=tone)
        # its livery: a band of orange along its side, a dark line under it
        _patch(m, o, -1, L + 1, STRIPE[0], STRIPE[1], R, 4).draw(l, fill=LIVERY)
        _patch(m, o, -1, L + 1, STRIPE[0] - 2.2, STRIPE[0] - 0.8, R, 2).draw(l, fill=(96, 92, 108))
        _patch(m, o, -1, L + 1, STRIPE[1] + 1.4, STRIPE[1] + 2.6, R, 2).draw(l, fill=LIVERY)
        # the seams of its plating: a ring at each frame, and along it
        k_ = mix(ink(PLATE), PLATE, 0.5)
        for i in range(1, int(L / ARK_STATION) + 1):
            s = i * ARK_STATION
            l.line(_ring(m, o, s, A_LOW, A_TOP, R, 16), fill=k_, width=0.8)
        for a in (4.0, 46.0, 66.0, 88.0, 104.0):
            l.line([P(0, a), P(L, a)], fill=k_, width=0.7)
        # scorched along its belly, where it burned coming down, and worst toward its broken end
        for i in range(16):
            s = 10 + (L - 30) * _h(i, 2.2)
            a = A_LOW + 2 + 18 * _h(i, 3.3)
            ln = 30 + 70 * _h(i, 5.1)
            q = Poly([P(s, a - 3), P(s + ln, a - 1), P(s + ln, a + 2), P(s, a + 6)])
            q.draw(l, fill=SOOT + (int(60 + 60 * (1 - s / L)),))
        # dust settled along its back, in the lee of its fin and its seams
        for (s, a, ln, w_) in ((150, 96, 110, 7), (300, 88, 70, 5), (390, 104, 60, 6), (215, 76, 50, 4)):
            pts = [P(s + ln * i / 8.0, a + w_ * math.sin(math.pi * i / 8.0)) for i in range(9)]
            pts += [P(s + ln * i / 8.0, a - 0.6 * w_ * math.sin(math.pi * i / 8.0)) for i in range(8, -1, -1)]
            Poly(pts).draw(l, fill=mix(PLATE_LIT, DUST_LIT, 0.55))
    clipped(d, body, skin)

    # (the sprite quality pass, 2026-12-11) the round of it in light and shade: its lowest side deep in its own
    # shadow over the dust, a rim of the sky's light along its top edge; dents knocked in it coming down, each dark on
    # its upper left and lit on its lower right; grime run down from under its portholes; one bold line round it
    def round_(l):
        _patch(m, o, -1, L + 1, A_LOW - 1, 0.5 * (A_LOW + A_MID) + 2, R, 8).draw(l, fill=mix(PLATE_DARK, FRAME, 0.35) + (200,))
        _patch(m, o, -1, L + 1, A_TOP - 7, A_TOP + 0.5, R, 4).draw(l, fill=(250, 251, 255))
        for (s, a, rad) in ((250, 52, 13), (330, 74, 10), (420, 40, 11), (170, 64, 9), (470, 86, 8)):
            x_, y_ = P(s, a)
            Ell(x_, y_, rad, rad * 0.62).draw(l, fill=mix(PLATE, PLATE_DARK, 0.5))
            Ell(x_ + rad * 0.25, y_ + rad * 0.2, rad * 0.8, rad * 0.5).draw(l, fill=mix(PLATE, PLATE_LIT, 0.4))
            Ell(x_ + rad * 0.1, y_ + rad * 0.05, rad * 0.72, rad * 0.44).draw(l, fill=mix(PLATE, PLATE_DARK, 0.15))
        for k in PORTS:
            s = _port_at(k)
            if s < _tear(PORT_A) + 26 or HATCH[0] <= s <= HATCH[1]:
                continue
            for (ds, ln) in ((-3, 16), (4, 10)):
                l.line([P(s + ds, PORT_A - 4), P(s + ds - 1, PORT_A - 4 - ln * 0.6)], fill=(150, 120, 110, 110), width=1.6)
    clipped(d, body, round_)
    body.draw(d, fill=None, outline=ink(PLATE), width=1.8)
    # the hatch in its side, shut, its handle and its stencilled arrows
    s0, s1 = HATCH
    hatch = _patch(m, o, s0, s1, -4, 27, R, 6)
    hatch.draw(d, fill=mix(PLATE, PLATE_DARK, 0.35), outline=ink(PLATE), width=1.0)
    clipped(d, hatch, lambda l: _patch(m, o, s0 - 2, s1 + 2, -10, 1, R, 4).draw(l, fill=PLATE_DARK))
    hx, hy = P((s0 + s1) / 2 + 8, 12)
    Poly([(hx - 3, hy - 6), (hx + 3, hy - 6), (hx + 3, hy + 6), (hx - 3, hy + 6)]).draw(d, fill=(64, 64, 80))
    for (s, a) in ((s0 + 4, 24), (s1 - 4, 24), (s0 + 4, -1), (s1 - 4, -1)):
        x_, y_ = P(s, a)
        Ell(x_, y_, 1.3, 1.3).draw(d, fill=ink(PLATE))
    # its portholes, a few still lit
    for k in PORTS:
        s = _port_at(k)
        if s < _tear(PORT_A) + 26 or HATCH[0] <= s <= HATCH[1]:
            continue
        rim = _spot(m, o, s, PORT_A, 12.5)
        cel(d, rim, (226, 228, 236), sh=None, lw=1.0, line_color=ink(PLATE))
        pane = _spot(m, o, s, PORT_A, 8.5)
        col = PORTS_LIT.get(k, DARK_PANE)
        pane.draw(d, fill=col, outline=ink(GUN), width=0.8)
        x_, y_ = P(s - 3, PORT_A + 2.5)
        Ell(x_, y_, 2.4, 3.0).draw(d, fill=(255, 255, 250) if k in PORTS_LIT else (150, 168, 206))
        if k in PORTS_LIT:
            clipped(d, pane, lambda l, s=s: _spot(m, o, s + 3, PORT_A - 2, 5.5).draw(l, fill=lit(col, 0.6)))
    # the stern plate, turned toward us, where the bell of its engine hangs (ark_engine), and the ring of its mount
    stern = Poly(_ring(m, o, L, A_LOW, 180 - A_LOW, R, 30))
    cel(d, stern, PLATE_DARK, sh=None, lw=1.3, line_color=ink(PLATE))
    clipped(d, stern, lambda l: Poly(_ring(m, o, L, A_LOW, 180 - A_LOW, R - 9, 30)).draw(l, fill=mix(PLATE_DARK, GUN, 0.35)))
    mount = Poly(_ring(m, o, L + 1, 0, 360, 74, 30))
    clipped(d, stern, lambda l: cel(l, mount, GUN, sh=None, lw=1.2))
    for a in range(0, 360, 30):
        if ARK_ZC + 66 * math.sin(math.radians(a)) > 4:
            x_, y_ = _hp(m, o, L + 2, a, 66)
            Ell(x_, y_, 1.8, 1.8).draw(d, fill=GUN_LIT)
    # its broken end: the plating ripped back from it, its inside dark, its frames showing
    edge = [(_tear(a), a) for a in [6 + 98 * i / 28.0 for i in range(29)]]
    hole = Poly([P(0, a) for a in range(6, 105, 7)] + [P(s, a) for (s, a) in edge[::-1]])
    hole.draw(d, fill=INSIDE)

    def inside(l):
        # the inside of its far side, lit through the tear
        Poly([_hp(m, o, s, a, R - 2) for (s, a) in ((-10, 118), (-10, 196), (170, 196), (170, 118))]).draw(l, fill=INSIDE_FAR)
        # the dust blown in over its floor
        Poly([_ground(m, o, -10, SPREAD), _ground(m, o, 170, SPREAD), _ground(m, o, 170, -SPREAD + 30),
              _ground(m, o, -10, -SPREAD + 30)]).draw(l, fill=shade(DUST, 1.4))
        # its frames, bare where the plating is gone: each round its inside, the far half and the near
        for s in (0.0, ARK_STATION, 2 * ARK_STATION, 3 * ARK_STATION):
            far = Poly(_ring(m, o, s, 110, 196, R - 2, 12) + _ring(m, o, s, 196, 110, R - 14, 12))
            far.draw(l, fill=FRAME_DARK)
            l.line(_ring(m, o, s, 110, 196, R - 14, 12), fill=FRAME, width=1.2)
            near = Poly(_ring(m, o, s, A_LOW + 6, 112, R + 1, 16) + _ring(m, o, s - 9, 112, A_LOW + 6, R + 1, 16))
            near.draw(l, fill=FRAME_LIT)
            web = Poly(_ring(m, o, s, A_LOW + 6, 112, R + 1, 16) + _ring(m, o, s, 112, A_LOW + 6, R - 12, 16))
            web.draw(l, fill=FRAME, outline=ink(FRAME), width=1.0)
            for a in range(14, 110, 16):
                x_, y_ = _hp(m, o, s, a, R - 5)
                Ell(x_, y_, 1.2, 1.2).draw(l, fill=FRAME_DARK)
        # a stringer still running between them along its top, and a cable hanging
        l.line([_hp(m, o, 0, 84, R - 4), _hp(m, o, 160, 84, R - 4)], fill=FRAME, width=4.0)
        l.line([_hp(m, o, 0, 84, R - 4), _hp(m, o, 160, 84, R - 4)], fill=FRAME_LIT, width=1.6)
    clipped(d, hole, inside)
    # the ripped edge of the plating, curled out here and there in petals
    rim_pts = [P(s, a) for (s, a) in edge]
    d.line(rim_pts, fill=PLATE_LIT, width=2.4)
    d.line(rim_pts, fill=ink(PLATE), width=1.0)
    for i in (3, 9, 15, 22, 26):
        s, a = edge[i]
        s2, a2 = edge[i + 2]
        tip = _hp(m, o, (s + s2) / 2 - 18, (a + a2) / 2 + 3, R + 20)
        petal = Poly([P(s, a), tip, P(s2, a2)])
        cel(d, petal, PLATE_LIT if a > A_LIT else PLATE, sh=None, lw=1.0, line_color=ink(PLATE))
    # its last frame, at the break: the rim of what is left
    end = Poly(_ring(m, o, 0, A_LOW, 112, R + 2, 18) + _ring(m, o, 0, 112, A_LOW, R - 12, 18))
    cel(d, end, FRAME, sh=None, lw=1.2)
    d.line(_ring(m, o, 0, A_LOW + 2, 110, R + 1, 18), fill=FRAME_LIT, width=1.4)
    # stringers standing out of the break, torn short
    for (a, ln) in ((-6, 34), (30, 52), (62, 40), (96, 60), (124, 30)):
        a_, b_ = _hp(m, o, 2, a, R - 4), _hp(m, o, -ln, a, R - 4)
        stroke(d, [a_, b_], 7.0, ink(FRAME))
        stroke(d, [a_, b_], 4.6, FRAME_LIT if a > 40 else FRAME)
        x_, y_ = b_
        cel(d, Poly([(x_ - 3.5, y_ + 2), (x_ + 3.0, y_ + 1), (x_ + 1, y_ - 5), (x_ - 2, y_ - 3)]), FRAME_DARK, sh=None, lw=0.9)
    # cables hanging out of the tear, one sparking at its bare end
    for (s, a, dx, dy) in ((60, 92, -6, 46), (96, 104, 10, 58), (20, 50, -14, 40)):
        x_, y_ = P(s, a)
        cab = bez((x_, y_), (x_ + dx, y_ + dy * 0.7), (x_ + dx * 0.4, y_ + dy), 8)
        d.line(cab, fill=(34, 32, 44), width=2.4)
    x_, y_ = _SPARK[0] + m.ax, _SPARK[1] + m.ay
    d.line([(x_ - 6, y_ - 30), (x_ - 2, y_ - 12), (x_, y_)], fill=(34, 32, 44), width=2.4)
    d.line([(x_ - 1, y_ + 1), (x_ + 2, y_ + 4)], fill=(230, 190, 110), width=1.3)
    Ell(x_ + 1, y_ + 3, 3.4, 3.4).draw(d, fill=(255, 240, 200, 200))
    # the red lamp hung in the tear, still lit
    lx, ly = _LAMP[0] + m.ax, _LAMP[1] + m.ay
    d.line([(lx, ly - 22), (lx, ly - 6)], fill=FRAME_DARK, width=1.6)
    Ell(lx, ly, 11, 9).draw(d, fill=(255, 110, 90, 90))
    cel(d, Ell(lx, ly, 6, 5.4), (255, 120, 100), sh=(1.4, 1.2), tone=RED_LAMP, lw=1.1)
    Ell(lx - 1.4, ly - 1, 2.4, 2.0).draw(d, fill=(255, 236, 226))
    # the fin on its back near the stern: swept, its leading edge lit, the livery across it, its sign, its lamp
    fin = Poly([_fin_pt(m, o, L + s, h) for (s, h) in FIN])
    lead = Poly([_fin_pt(m, o, L + s, h) for (s, h) in FIN[:5]] + [_fin_pt(m, o, L + s + 8, h - 3) for (s, h) in FIN[4::-1]])
    band = Poly([_fin_pt(m, o, L + s, h) for (s, h) in ((-300, 40), (0, 72), (0, 88), (-300, 56))])
    trail = Poly([_fin_pt(m, o, L + s, h) for (s, h) in ((-84, 0), (-84, 130), (-40, 130), (-40, 0))])
    root = Poly([_fin_pt(m, o, L + s, h) for (s, h) in ((-300, -4), (0, -4), (0, 9), (-300, 5))])
    cel(d, fin, PLATE, sh=None, lw=1.5, line_color=ink(PLATE),
        regions=[(band, LIVERY), (trail, PLATE_DARK), (lead, PLATE_LIT), (root, mix(PLATE_DARK, SOOT, 0.4))])
    k_ = mix(ink(PLATE), PLATE, 0.45)
    for h in (28, 58, 96):
        clipped(d, fin, lambda l, h=h: l.line([_fin_pt(m, o, L - 300, h - 20), _fin_pt(m, o, L, h + 12)], fill=k_, width=0.8))
    sx, sy = _fin_pt(m, o, L - 150, 46)
    Ell(sx, sy, 15, 14).draw(d, fill=(64, 88, 150), outline=(240, 240, 246), width=1.8)
    star = []
    for i in range(10):
        r_ = 10.5 if i % 2 == 0 else 4.4
        a = math.radians(-90 + i * 36)
        star.append((sx + r_ * math.cos(a), sy + r_ * math.sin(a)))
    Poly(star).draw(d, fill=(240, 240, 246))
    # a settler's flag planted on its back where they climbed it: a claim staked on the wreck
    fx_, fy_ = P(250, A_TOP - 3)
    stroke(d, [(fx_, fy_), (fx_ + 1, fy_ - 40)], 3.0, ink(FRAME))
    stroke(d, [(fx_, fy_), (fx_ + 1, fy_ - 40)], 1.6, FRAME_LIT)
    flag = Poly([(fx_ + 1, fy_ - 40), (fx_ + 19, fy_ - 37), (fx_ + 16, fy_ - 32), (fx_ + 20, fy_ - 27), (fx_ + 1, fy_ - 29)])
    cel(d, flag, (70, 150, 110), sh=(0, 1.4), tone=(46, 110, 84), lw=1.1, line_color=(24, 56, 44))
    d.line([(fx_ + 4, fy_ - 34.5), (fx_ + 14, fy_ - 33)], fill=(240, 236, 220), width=1.2)
    tx, ty = _FIN_TIP[0] + m.ax, _FIN_TIP[1] + m.ay
    d.line([(tx, ty + 6), (tx, ty)], fill=FRAME_DARK, width=1.8)
    cel(d, Ell(tx, ty - 3, 4.4, 4.0), RED_LAMP, sh=(1.2, 1.0), tone=shade(RED_LAMP), lw=1.0)
    # dust drifted against its side where it ploughed to a stop, burying its belly
    drift = []
    for i in range(49):
        f = i / 48.0
        s = -6 + (L + 14) * f
        lift = 6 + 5 * math.sin(f * 9.4 + 0.6) ** 2 + 6 * math.sin(f * 3.1 + 0.3) ** 2
        drift.append(_hp(m, o, s, A_LOW + lift, R))
    front = [_ground(m, o, -14 + (L + 30) * i / 24.0, SPREAD + 8 + 6 * math.sin(i * 0.9) ** 2) for i in range(24, -1, -1)]
    dr = Poly(drift + front)
    cel(d, dr, DUST, sh=None, lw=1.0, line_color=mix(ink(DUST), DUST, 0.4))
    d.line(drift, fill=DUST_LIT, width=1.6)


# -- The Fallen Ark: the bell of its engine -----------------------------------------------------------------

def _frustum(m, c, b0, r0, b1, r1):
    """The outline of a piece of the bell between two of its rings (above the dust)."""
    lo0, lo1 = -math.degrees(math.asin(min(0.99, ARK_ZC / r0))), -math.degrees(math.asin(min(0.99, ARK_ZC / r1)))
    return _hull2([_bell_pt(m, c, b0, lo0 + (180 - 2 * lo0) * i / 24.0, r0) for i in range(25)]
                  + [_bell_pt(m, c, b1, lo1 + (180 - 2 * lo1) * i / 24.0, r1) for i in range(25)])


def _bell_ring(m, c, b, r, a0=None, a1=None, k=30):
    lo = -math.degrees(math.asin(min(0.99, ARK_ZC / r)))
    a0 = lo if a0 is None else a0
    a1 = 180 - lo if a1 is None else a1
    return [_bell_pt(m, c, b, a0 + (a1 - a0) * i / k, r) for i in range(k + 1)]


_EM = _At()
_MOUTH = _bell_pt(_EM, BELL_O, BELL[-1][0], 0.0, 0.0)          # the middle of its mouth
_MOUTH_FOOT = _hp(_EM, BELL_O, BELL[-1][0] + 40.0, 0.0, 0.0, zc=0.0, d=BD, n=BN)     # the dust before it


@_fitted("ark_engine", size=ENGINE_SIZE, anchor=ENGINE_AT, cells=BELL_CELLS,
          glow=dict(period=2600, lo=0.55, hi=1.0),
          lights=[dict(x=round(_MOUTH_FOOT[0]), y=round(_MOUTH_FOOT[1]), w=300, rgb=(0.5, 0.95, 1.0), a=0.7, mode="pulse"),
                  dict(x=round(_MOUTH[0]), y=round(_MOUTH[1] + 30), w=150, rgb=(0.45, 0.9, 1.0), a=0.45, mode="pulse")],
          emit=[dict(x=round(_MOUTH[0] - 12), y=round(_MOUTH[1] - 10), sx=26, sy=30, kind="motes", rate=4, rgb=(0.6, 1.0, 1.0))])
def ark_engine(d, g, m):
    """The bell of the Ark's engine, hanging from its stern and swung over on its mount toward whoever comes down
    the furrow: gunmetal, flared, banded where the heat tempered it, its mouth sunk in the dust at its lip, and in
    its throat the core, still burning."""
    c = BELL_O
    b0, r0 = BELL[0]
    bt, rt = BELL[2]
    bm, rm = BELL[-1]
    # its shadow on the dust before it
    fx, fy = _hp(m, c, bm * 0.6, 0.0, 0.0, zc=0.0, d=BD, n=BN)
    pool(d, fx + 8, fy + 14, 90, 30, 64)
    # the struts of its mount, from the stern's plate to its throat
    for a in (64, 118, 20):
        p0, p1 = _hp(m, c, -4, a, 74), _bell_pt(m, c, 18, a, 50)
        stroke(d, [p0, p1], 7.0, ink(GUN))
        stroke(d, [p0, p1], 4.6, GUN_LIT)
    # its outside: flared, lit along its top, in shade low on its near side, banded where the heat tempered it
    outside = _hull2([p for (b, r) in BELL for p in _bell_ring(m, c, b, r)])
    outside.draw(d, fill=BELL_MID)

    def skin(l):
        Poly(_bell_ring(m, c, b0, r0, 48, 150, 12) + _bell_ring(m, c, bm, rm, 150, 48, 12)).draw(l, fill=BELL_LIT)
        Poly(_bell_ring(m, c, b0, r0, None, 4, 8) + _bell_ring(m, c, bm, rm, None, 4, 8)[::-1]).draw(l, fill=BELL_DARK)
        for (f, col) in ((0.34, (176, 132, 196)), (0.6, (212, 164, 104)), (0.82, (120, 132, 196))):
            b = b0 + (bm - b0) * f
            r = r0 + (rm - r0) * f ** 1.6
            l.line(_bell_ring(m, c, b, r + 1, None, 140, 18), fill=col, width=4.0)
    clipped(d, outside, skin)

    # (the sprite quality pass, 2026-12-11) rows of rivets round it, soot blown back from its lip, a band of the sky's
    # light along its top edge, and a bolder line round it
    def finish_(l):
        for f in (0.2, 0.47, 0.72):
            b = b0 + (bm - b0) * f
            r = r0 + (rm - r0) * f ** 1.6
            for i in range(14):
                a = 10 + i * 11
                x_, y_ = _bell_pt(m, c, b, a, r + 0.5)
                Ell(x_, y_, 1.3, 1.1).draw(l, fill=BELL_DARK if a < 60 else BELL_LIT)
        Poly(_bell_ring(m, c, bm - 22, rm - 12, None, None, 20) + _bell_ring(m, c, bm, rm, None, None, 20)[::-1]).draw(l, fill=SOOT + (110,))
        l.line(_bell_ring(m, c, b0 + 6, r0 + 1, 100, 160, 10) + _bell_ring(m, c, bm - 4, rm - 0.5, 160, 100, 10)[::-1][:1],
               fill=(196, 188, 214), width=1.6)
    clipped(d, outside, finish_)
    band(d, mask_of(d, [outside]), (-0.6, -0.8), 2.2, (196, 188, 214, 255))
    # its collar, where it hangs
    cel(d, _hull2(_bell_ring(m, c, -6, r0 + 6) + _bell_ring(m, c, 8, r0 + 6)), GUN, sh=None, lw=1.3)
    for a in range(-10, 200, 24):
        if ARK_ZC + (r0 + 4) * math.sin(math.radians(a)) > 3:
            x_, y_ = _bell_pt(m, c, 8, a, r0 + 4)
            Ell(x_, y_, 1.6, 1.6).draw(d, fill=GUN_LIT)
    outside.draw(d, fill=None, outline=ink(BELL_MID), width=1.9)
    # its mouth: a lip, its inside dark, rings of it going in to the throat, and in the throat the core
    mouth = Poly(_bell_ring(m, c, bm, rm, k=40))
    cel(d, mouth, (30, 36, 60), sh=None, lw=1.6, line_color=ink(BELL_MID))
    tx, ty = _bell_pt(m, c, bt, 0, 0)

    def throat(l):
        for (f, col) in ((0.8, (40, 52, 86)), (0.55, (50, 70, 110)), (0.3, (58, 92, 140))):
            b = bt + (bm - bt) * f
            r = rt + (rm - rt) * f ** 1.6
            Poly(_bell_ring(m, c, b, r * 0.97, 0, 360, 30)).draw(l, fill=col)
        for (r_, col) in ((rt * 0.92, CORE_DEEP), (rt * 0.72, (60, 170, 230)), (rt * 0.52, CORE), (rt * 0.3, CORE_PALE)):
            Poly(_bell_ring(m, c, bt, r_, 0, 360, 30)).draw(l, fill=col)
    clipped(d, mouth, throat)
    Poly(_bell_ring(m, c, bm, rm + 2, k=40) + _bell_ring(m, c, bm, rm - 5, k=40)[::-1]).draw(d, fill=BELL_LIT)
    d.line(_bell_ring(m, c, bm, rm + 2, k=40), fill=ink(BELL_MID), width=1.2)
    # lit: the core, its light in the mouth and on the dust before it, a tempered band warm
    if g is not None:
        glow_dot(g, tx, ty, rt * 1.15, CORE, CORE_PALE)
        over(g, Poly(_bell_ring(m, c, bt, rt * 0.72, 0, 360, 30)), CORE + (190,))
        over(g, Poly(_bell_ring(m, c, bt, rt * 0.4, 0, 360, 30)), CORE_PALE + (255,))
        over(g, mouth, CORE + (36,))
        gx2, gy2 = _MOUTH_FOOT[0] + m.ax, _MOUTH_FOOT[1] + m.ay
        over(g, Ell(gx2, gy2 - 2, 70, 26), CORE + (40,))


# -- The Fallen Ark: the frames standing past its broken end ----------------------------------------------

def _rib(d, g, m, c, plates, lamp):
    """A frame of the hull standing on its own past the broken end, the rest of the ship torn from round it: an
    I-beam bent to the hull's round, two thirds of it out of the dust, an arch to walk under along the wreck;
    stringers torn short standing out of it toward the hull, and `plates` of its plating still on its top."""
    R = ARK_R
    lo, hi = A_LOW, 180 - A_LOW
    for p in (SPREAD - 6, -SPREAD + 6):
        fx, fy = _ground(m, c, 0, p)
        pool(d, fx + 4, fy + 3, 20, 8, 70)
    # stringers that ran from it to the next frame on from the break, behind it, torn short
    for (a, ln) in ((150, 30), (118, 40), (86, 34)):
        a_, b_ = _hp(m, c, -2, a, R - 4), _hp(m, c, -ln, a, R - 4)
        stroke(d, [a_, b_], 7.0, ink(FRAME))
        stroke(d, [a_, b_], 4.6, FRAME)
    # the flange's face round its outside, then its web
    flange = Poly(_ring(m, c, 0, lo, hi, R + 2, 30) + _ring(m, c, -9, hi, lo, R + 2, 30))
    flange.draw(d, fill=FRAME_LIT, outline=ink(FRAME), width=1.4)
    web = Poly(_ring(m, c, 0, lo, hi, R + 2, 30) + _ring(m, c, 0, hi, lo, R - 12, 30))
    cel(d, web, FRAME, sh=None, lw=1.6, line_color=ink(FRAME))
    # (the sprite quality pass, 2026-12-11) the web lit along its outer edge where it curves up toward the light, in
    # shade down its far leg, rust run from its rivets
    clipped(d, web, lambda l: (l.line(_ring(m, c, 0, 40, 150, R - 1, 20), fill=(196, 206, 226), width=2.0),
                               Poly(_ring(m, c, 0, lo, 30, R + 2, 8) + _ring(m, c, 0, 30, lo, R - 12, 8)).draw(l, fill=FRAME_DARK + (150,))))
    for a in range(int(lo) + 12, int(hi) - 10, 24):
        x_, y_ = _hp(m, c, 0, a, R - 5)
        clipped(d, web, lambda l, x_=x_, y_=y_: l.line([(x_, y_ + 1), (x_ + 0.6, y_ + 7)], fill=(150, 104, 84, 150), width=1.2))
    d.line(_ring(m, c, 0, lo + 2, hi - 2, R - 12, 30), fill=FRAME_DARK, width=1.2)
    for a in range(int(lo) + 6, int(hi) - 4, 12):
        x_, y_ = _hp(m, c, 0, a, R - 5)
        Ell(x_, y_, 1.4, 1.4).draw(d, fill=FRAME_DARK)
    # scorched where the ship burned
    for (a, w_, h_) in ((150, 10, 18), (60, 14, 10), (20, 8, 14)):
        x_, y_ = _hp(m, c, 0, a, R - 5)
        clipped(d, web, lambda l, x_=x_, y_=y_, w_=w_, h_=h_: Ell(x_, y_, w_, h_).draw(l, fill=SOOT + (150,)))
    # plates still on its top, torn along their edges, and stringers toward us, torn short
    for (a0, a1, ln) in plates:
        q = Poly(_ring(m, c, 0, a0, a1, R + 3, 6) + [_hp(m, c, min(36.0, ln * (0.7 + 0.3 * _h(a0, k))), a1 - (a1 - a0) * k / 4.0, R + 3)
                                                     for k in range(5)])
        col = PLATE_LIT if a0 > A_LIT - 10 else PLATE
        cel(d, q, col, sh=None, lw=1.1, line_color=ink(PLATE))
        if a0 < STRIPE[1] < a1 or a0 < STRIPE[0] < a1:
            clipped(d, q, lambda l, a0=a0, a1=a1: _patch(m, c, -2, 60, max(a0, STRIPE[0]), min(a1, STRIPE[1]), R + 3, 4).draw(l, fill=LIVERY))
    for (a, ln) in ((40, 30), (100, 24)):
        a_, b_ = _hp(m, c, 2, a, R - 4), _hp(m, c, ln, a, R - 4)
        stroke(d, [a_, b_], 7.0, ink(FRAME))
        stroke(d, [a_, b_], 4.6, FRAME_LIT)
    if lamp:
        # a red lamp still hung from its top, and a cable torn loose from it
        lx, ly = _hp(m, c, 0, 90, R - 14)
        d.line([(lx, ly - 4), (lx, ly + 8)], fill=FRAME_DARK, width=2.0)
        Ell(lx, ly + 12, 9.0, 8.0).draw(d, fill=(255, 120, 100, 90))
        cel(d, Ell(lx, ly + 12, 5.5, 5.0), (255, 120, 100), sh=(1.4, 1.2), tone=RED_LAMP, lw=1.1)
        Ell(lx - 1.2, ly + 11, 2.4, 2.0).draw(d, fill=(255, 236, 226))
        cx_, cy_ = _hp(m, c, 0, 60, R - 12)
        cab = bez((cx_, cy_), (cx_ - 10, cy_ + 30), (cx_ - 2, cy_ + 44), 8)
        d.line(cab, fill=(36, 34, 46), width=2.6)
        ex, ey = cab[-1]
        d.line([(ex - 2, ey + 1), (ex + 1, ey + 4)], fill=(200, 160, 90), width=1.2)
        if g is not None:
            glow_dot(g, lx, ly + 12, 18, RED_LAMP, (255, 220, 210))
            glow_dot(g, ex, ey + 2, 8, SPARK, (255, 255, 230))


def _rib_mark(i):
    centre, cells, under, _ = RIBS[i]
    size, at = _rib_size(centre)
    return centre, size, at, cells, under


_R0 = _rib_mark(0)
_R1 = _rib_mark(1)
_RL = _hp(_At(), _R0[0], 0, 90, ARK_R - 2)


@_fitted("ark_rib", size=_R0[1], anchor=_R0[2], cells=_R0[3], under=_R0[4],
          lights=[dict(x=round(_RL[0]), y=round(_RL[1] + 110), w=130, rgb=(1.0, 0.3, 0.25), a=0.55, mode="flicker")],
          emit=[dict(x=round(_RL[0] - 14), y=round(_RL[1] + 54), sx=4, sy=4, kind="sparks", rate=2, rgb=(1.0, 0.85, 0.5))])
def ark_rib(d, g, m):
    """The first of the Ark's frames standing past its broken end: plates of its hull still on its top in their
    livery, a red lamp hung from it still lit, a cable torn loose, sparking."""
    _rib(d, g, m, _R0[0], plates=((52, 96, 40), (100, 128, 30), (14, 40, 26)), lamp=True)


@_fitted("ark_rib_bare", size=_R1[1], anchor=_R1[2], cells=_R1[3], under=_R1[4])
def ark_rib_bare(d, g, m):
    """...and the last, stripped bare, a shred of plating left on its shoulder."""
    _rib(d, g, m, _R1[0], plates=((62, 84, 20),), lamp=False)


# -- The Fallen Ark: pieces of its plating strewn down the furrow ------------------------------------------

def _plate(d, m, w, h, lean, port, seed):
    """A curved piece of the hull's plating torn off as it came down, standing half sunk in the furrow's bank where it
    stuck, its outside toward us: white, a band of the livery across it, a porthole perhaps, its top edge torn."""
    fx, fy = m.at(0, 0)
    pool(d, fx + 6, fy + 3, w * 0.62, 11, 70)
    # its back, a sliver of its inside showing past its torn edge
    top = []
    for i in range(9):
        f = i / 8.0
        x = fx - w / 2 + w * f + lean * (1 - abs(2 * f - 1))
        top.append((x, fy - h + 9 * math.sin(f * math.pi) - 10 * _h(i, seed) + (6 if i in (3, 6) else 0)))
    bottom = [(fx + w / 2, fy - 2), (fx + w * 0.2, fy + 4), (fx - w * 0.2, fy + 4), (fx - w / 2, fy - 2)]
    back = Poly([(x + 3, y - 3) for (x, y) in top] + [(fx + w / 2 + 3, fy - 5), (fx - w / 2 + 3, fy - 5)])
    back.draw(d, fill=PLATE_DARK, outline=ink(PLATE), width=1.0)
    plate = Poly(top + bottom)
    lit_ = Poly(top + [(x, y + h * 0.3) for (x, y) in top[::-1]])
    band = Poly([(fx - w, fy - h * 0.52), (fx + w, fy - h * 0.6), (fx + w, fy - h * 0.38), (fx - w, fy - h * 0.3)])
    cel(d, plate, PLATE, sh=None, lw=1.4, line_color=ink(PLATE), regions=[(lit_, PLATE_LIT), (band, LIVERY)])
    k_ = mix(ink(PLATE), PLATE, 0.5)
    clipped(d, plate, lambda l: [l.line([(fx + dx_, fy - h - 4), (fx + dx_ + 2, fy + 4)], fill=k_, width=0.8) for dx_ in (-w * 0.22, w * 0.24)])
    # (the sprite quality pass, 2026-12-11) rivets down its seams, a dent knocked in it, the curve of it in shade
    # toward its right edge, and a bolder line round it
    clipped(d, plate, lambda l: [Ell(fx + dx_ + 1 + 0.02 * j, fy - h * 0.1 - j * h * 0.11, 0.9, 0.8).draw(l, fill=PLATE_DARK)
                                 for dx_ in (-w * 0.22, w * 0.24) for j in range(7)])
    clipped(d, plate, lambda l: Poly([(fx + w * 0.3, fy - h - 4), (fx + w, fy - h - 4), (fx + w, fy + 6), (fx + w * 0.36, fy + 6)]).draw(
        l, fill=PLATE_DARK + (150,)))
    dx_, dy_ = fx - w * 0.06, fy - h * 0.25
    clipped(d, plate, lambda l: (Ell(dx_, dy_, 6, 4).draw(l, fill=mix(PLATE, PLATE_DARK, 0.6)),
                                 Ell(dx_ + 1.5, dy_ + 1.2, 4.6, 2.8).draw(l, fill=PLATE_LIT)))
    plate.draw(d, fill=None, outline=ink(PLATE), width=1.8)
    if port:
        px_, py_ = fx + port * w * 0.25, fy - h * 0.64
        cel(d, Ell(px_, py_, 7.5, 7.0), (226, 228, 236), sh=None, lw=0.9, line_color=ink(PLATE))
        Ell(px_, py_, 5.0, 4.6).draw(d, fill=DARK_PANE)
        Ell(px_ - 1.6, py_ - 1.4, 1.6, 1.6).draw(d, fill=(150, 168, 206))
    # scorched along its foot, and the dust it ploughed up heaped against it
    clipped(d, plate, lambda l: Poly([(fx - w, fy - h * 0.18), (fx + w, fy - h * 0.24), (fx + w, fy + 6), (fx - w, fy + 6)]).draw(l, fill=SOOT + (90,)))
    mound = Poly(arc_pts(fx, fy + 1, w * 0.62, 12, 180, 360, 14) + [(fx + w * 0.5, fy + 5), (fx - w * 0.5, fy + 5)])
    cel(d, mound, DUST, sh=None, lw=1.0, line_color=mix(ink(DUST), DUST, 0.4))
    d.line(arc_pts(fx, fy + 1, w * 0.62, 12, 200, 340, 10), fill=DUST_LIT, width=1.4)


@landmark("ark_plate", size=(110, 96), anchor=(55, 78), cells=[(0, 0)])
def ark_plate(d, g, m):
    """A piece of the Ark's plating torn off as it came down, stuck half sunk in the furrow's bank, a porthole in it."""
    _plate(d, m, 64, 58, 4, 1, 3.0)


@landmark("ark_plate_bent", size=(96, 84), anchor=(48, 70), cells=[(0, 0)])
def ark_plate_bent(d, g, m):
    """...and a smaller piece, bent."""
    _plate(d, m, 50, 44, -6, 0, 7.0)


# -- The Singing Shards ---------------------------------------------------------------------------------

VIOLET = tones((222, 186, 255), (168, 110, 240), (104, 60, 182), hi=0.5, lo=0.08)
CYAN = tones((200, 252, 255), (94, 212, 244), (40, 128, 196), hi=0.5, lo=0.08)
VIOLET_LIGHT = (196, 130, 255)
CYAN_LIGHT = (110, 236, 255)
CRATER = (120, 96, 108)        # the crater's rim: dust baked hard and glassed
CRATER_DARK = (76, 58, 80)


def _prism(x, y, r, h, lean=(0.0, 0.0), turn=0.0, top=0.8, sink=6.0):
    """A hexagonal prism of crystal standing at cell point (x, y), `r` cells round and `h` units to its point,
    its point `lean` cells from over its foot: its corners, for `hull` and `solid`."""
    pts = []
    for i in range(6):
        a = math.radians(turn + i * 60)
        pts.append((x + r * math.cos(a), y + r * math.sin(a), -sink))
    for i in range(6):
        a = math.radians(turn + i * 60)
        pts.append((x + lean[0] * top + r * 0.94 * math.cos(a), y + lean[1] * top + r * 0.94 * math.sin(a), h * top))
    pts.append((x + lean[0], y + lean[1], h))
    return pts


def _crystals(d, g, m, spec, tone, light, core):
    """Prisms of crystal (each of `spec` (x, y, r, h, lean, turn)), the back ones first, each a solid of flat
    faces; on the glow each lit from inside, a line of light up its middle and a bright point at its tip."""
    order = sorted(spec, key=lambda p: p[0] + p[1] + 0.02 * p[3])
    dark = tone(-1.0)
    line = mix(ink(dark), (16, 10, 40), 0.4)
    for (x, y, r, h, lean, turn) in order:
        pts = _prism(x, y, r, h, lean, turn)
        faces = hull(pts)

        # finished as glass that holds light (the sprite quality pass, 2026-12-11): a bevel of white down the upper
        # left of every lit face, the light inside welling up the middle of each face that looks at us, the crystal
        # clouded deep at its foot where it grows out of the dust, a glint near its point; one bold line round it
        def lay(L, pts=pts, faces=faces, x=x, y=y, r=r, h=h, lean=lean):
            shown = solid(L, m, pts, faces, tone, lw=1.5, line=line)
            lit_ = [p for (p, k, _) in shown if k >= 0.5]
            mid = [p for (p, k, _) in shown if 0.08 <= k < 0.5]
            if lit_:
                band(L, mask_of(L, lit_), (-0.6, -0.8), 1.6 + r * 2.4, (255, 255, 255, 170))
            if mid:
                a_, b_ = m.at(x, y, h * 0.15), m.at(x + lean[0] * 0.8, y + lean[1] * 0.8, h * 0.8)
                clip_to(L, mask_of(L, mid), lambda Q: stroke(Q, [a_, b_], 2.0 + r * 9, light + (90,)))
            band(L, mask_of(L, [p for (p, _, _) in shown]), (0.0, 1.0), 4 + h * 0.07, dark + (150,))
            tx, ty = m.at(x + lean[0] * 0.82, y + lean[1] * 0.82, h * 0.82)
            L.line([(tx - 2.6, ty), (tx + 2.6, ty)], fill=(255, 255, 255), width=0.8)
            L.line([(tx, ty - 3.4), (tx, ty + 3.4)], fill=(255, 255, 255), width=0.8)
        done(d, lay, rim=0, deep=0, lw=1.6, line=line)
        if g is not None:
            for (p, k, _) in solid_faces(m, pts, faces):
                over(g, p, light + (int(70 + 60 * max(0.0, k)),))
            a, b = m.at(x, y, 0), m.at(x + lean[0], y + lean[1], h)
            g.line([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], fill=core + (230,), width=2.4)
            glow_dot(g, b[0], b[1], 9 + r * 8, light, core)


HEART = [(x, y) for y in range(-6, 3) for x in range(-6, 3) if (x + 2) ** 2 + (y + 2) ** 2 <= 11.6]   # a round of cells, (0, 0) nearest


@landmark("shard_heart", size=(224, 150), anchor=(112, 120), cells=HEART,
          glow=dict(period=3100, lo=0.45, hi=1.0),
          lights=[dict(x=0, y=-34, w=320, rgb=(0.75, 0.55, 1.0), a=0.75, mode="pulse"),
                  dict(x=0, y=-40, w=160, rgb=(0.5, 0.95, 1.0), a=0.5, mode="pulse")],
          emit=[dict(x=0, y=-40, sx=34, sy=12, kind="motes", rate=6, rgb=(0.8, 0.7, 1.0)),
                dict(x=0, y=-46, sx=20, sy=8, kind="wisps", rate=2, rgb=(0.55, 0.95, 1.0))])
def shard_heart(d, g, m):
    """The crater that grew the Singing Shards: a pit in the plain, its rim of dust baked hard and glassed, and
    in its floor the light the crystals came from, violet and cyan, crystals breaking out of it."""
    c = (-2.0, -2.0)
    cx, cy = m.at(*c)
    pool(d, cx + 4, cy + 6, 100, 46, 60)
    rim = Ell(cx, cy, 96, 47)
    cel(d, rim, CRATER, sh=(0.0, -6.0), tone=lit(CRATER, 0.5), lw=1.6, line_color=ink(CRATER))
    pit = Ell(cx, cy + 2, 78, 36)
    pit.draw(d, fill=CRATER_DARK, outline=ink(CRATER), width=1.3)
    # its far wall lit by what is in it; its floor the light itself
    clipped(d, pit, lambda l: (Ell(cx, cy - 12, 76, 31).draw(l, fill=(150, 104, 200)),
                               Ell(cx, cy + 6, 60, 22).draw(l, fill=(120, 80, 190)),
                               Ell(cx - 8, cy + 8, 40, 14).draw(l, fill=(140, 220, 250)),
                               Ell(cx - 6, cy + 9, 20, 7).draw(l, fill=(240, 250, 255))))
    # glassed rubble round the rim
    for i in range(14):
        a = math.radians(i * 360 / 14 + 9 * _h(i, 2.0))
        x_, y_ = cx + 88 * math.cos(a), cy + 42 * math.sin(a)
        r_ = 6 + 5 * _h(i, 5.0)
        cel(d, Poly([(x_ - r_, y_ + 2), (x_ - r_ * 0.3, y_ - r_ * 0.9), (x_ + r_, y_ - r_ * 0.2), (x_ + r_ * 0.6, y_ + r_ * 0.4)]),
            CRATER if math.sin(a) < 0 else lit(CRATER, 0.3), sh=None, lw=1.0)
    # crystals breaking out of its floor
    _crystals(d, g, m, [(-2.9, -2.7, 0.26, 38, (-0.3, -0.4), 10), (-1.3, -2.8, 0.22, 30, (0.3, -0.5), 30),
                        (-2.4, -1.4, 0.24, 34, (-0.5, 0.2), 0), (-1.1, -1.5, 0.3, 46, (0.2, 0.3), 20)], VIOLET, VIOLET_LIGHT,
              (240, 220, 255))
    if g is not None:
        over(g, Ell(cx - 6, cy + 6, 70, 28), (170, 120, 255, 150))
        over(g, Ell(cx - 8, cy + 8, 42, 15), (130, 230, 255, 220))
        glow_dot(g, cx - 6, cy + 4, 52, (150, 110, 255), (230, 250, 255))


def _great(d, g, m, tone, light, core, seed):
    pool(d, *[v + o for (v, o) in zip(m.at(-1.0, -1.0), (8, 6))], 56, 24, 70)
    spec = [(-1.0, -1.0, 0.8, 206, (0.15, -0.35), 12),
            (-1.75, -0.45, 0.46, 140, (-1.7, 0.7), 30), (-0.35, -1.75, 0.5, 156, (1.1, -1.5), 5),
            (-1.7, -1.75, 0.4, 118, (-1.5, -1.3), 40), (-0.3, -0.45, 0.42, 96, (1.5, 0.8), 20),
            (-1.0, -0.1, 0.3, 62, (-0.4, 1.4), 0), (-0.05, -1.05, 0.3, 54, (1.6, -0.2), 50)]
    _crystals(d, g, m, spec, tone, light, core)


@landmark("shard_great", size=(200, 276), anchor=(104, 248), cells=rect(3, 3),
          glow=dict(period=3700, lo=0.25, hi=1.0),
          lights=[dict(x=0, y=-120, w=200, rgb=(0.78, 0.5, 1.0), a=0.55, mode="pulse")],
          emit=[dict(x=0, y=-150, sx=40, sy=60, kind="motes", rate=2, rgb=(0.85, 0.7, 1.0))])
def shard_great(d, g, m):
    """One of the Singing Shards: a burst of violet crystal as tall as a tower, prisms fanning out of one root,
    the tallest five people high, each lit from inside."""
    _great(d, g, m, VIOLET, VIOLET_LIGHT, (245, 230, 255), 1.0)


@landmark("shard_great_cyan", size=(200, 276), anchor=(104, 248), cells=rect(3, 3),
          glow=dict(period=4300, lo=0.25, hi=1.0),
          lights=[dict(x=0, y=-120, w=200, rgb=(0.45, 0.95, 1.0), a=0.55, mode="pulse")],
          emit=[dict(x=0, y=-150, sx=40, sy=60, kind="motes", rate=2, rgb=(0.6, 1.0, 1.0))])
def shard_great_cyan(d, g, m):
    """...and one of cyan."""
    _great(d, g, m, CYAN, CYAN_LIGHT, (230, 255, 255), 2.0)


@landmark("shard_lean", size=(160, 230), anchor=(56, 206), cells=rect(2, 2),
          glow=dict(period=2900, lo=0.2, hi=1.0),
          lights=[dict(x=30, y=-100, w=150, rgb=(0.45, 0.95, 1.0), a=0.45, mode="pulse")])
def shard_lean(d, g, m):
    """...one great prism leaning out from the crater, cyan, small ones of violet at its foot."""
    pool(d, *[v + o for (v, o) in zip(m.at(-0.5, -0.5), (10, 4))], 44, 18, 70)
    _crystals(d, g, m, [(-0.5, -0.5, 0.7, 176, (1.6, -1.4), 15)], CYAN, CYAN_LIGHT, (230, 255, 255))
    _crystals(d, g, m, [(-1.1, 0.0, 0.24, 52, (-0.4, 0.5), 0), (0.1, -1.0, 0.22, 44, (0.5, -0.3), 30)], VIOLET, VIOLET_LIGHT,
              (245, 230, 255))


@landmark("shard_small", size=(86, 104), anchor=(44, 88), cells=rect(1, 1),
          glow=dict(period=2300, lo=0.2, hi=1.0))
def shard_small(d, g, m):
    """...and a clump of small ones, a person high, between the great."""
    pool(d, *[v + o for (v, o) in zip(m.at(0, 0), (4, 3))], 20, 8, 70)
    _crystals(d, g, m, [(-0.15, -0.1, 0.22, 58, (-0.3, -0.2), 0), (0.2, 0.0, 0.18, 40, (0.4, 0.1), 30),
                        (-0.1, 0.25, 0.16, 30, (-0.1, 0.4), 15)], VIOLET, VIOLET_LIGHT, (245, 230, 255))
