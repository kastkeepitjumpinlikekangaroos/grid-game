"""The Necropolis's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Wyrm's Rest, a dragon's
skeleton lying along a way one walks under its ribs, and the Soul Well, a pit of ghost-fire in a ring of
monoliths. Painted as moonlight makes them, as the graveyard's tiles are: bone a pale cool cream, stone lilac,
and what is lit in them the teal of a soul."""

import math

from generate_landmarks import (Ell, Limb, Poly, arc_pts, bez, blob, box, cel, clipped, drum, glow_dot, glow_shape, ink,  # noqa: F401
                                landmark, lit, mix, over, pool, rect, shade, shadow, stroke, HW, HH)

BONE = (226, 222, 210)
BONE_DARK = (176, 170, 172)
STONE = (146, 142, 170)       # the graveyard's lilac stone
STONE_DARK = (98, 94, 128)
SOUL = (112, 255, 214)        # a soul's teal
SOUL_PALE = (214, 255, 240)
SOUL_DEEP = (40, 150, 150)
SOCKET = (34, 28, 52)


def _bone(d, pts, widths, col=BONE, lw=1.3, sh=(1.6, 1.2)):
    cel(d, Limb(pts, widths, cap=True, cap0=True), col, sh=sh, lw=lw)


# -- The Wyrm's Rest ------------------------------------------------------------------------------------

RIB_SPAN = 4      # a rib's foot is this many cells either side of the way under it
RIB_TOP = 118.0   # ...and the spine this far over it


def _rib_pts(m, side):
    """A rib in the plane across the way (x = 0), from its foot at y = side * RIB_SPAN up and over to the
    spine: bowed outward, as a rib is."""
    prof = ((4.0, 0.0), (4.75, 22.0), (4.95, 48.0), (4.55, 74.0), (3.5, 96.0), (2.0, 110.0), (0.2, RIB_TOP))
    return [m.at(0, side * y, z) for (y, z) in prof]


@landmark("wyrm_rib", size=(236, 204), anchor=(118, 142),
          cells=[(0, RIB_SPAN), (0, -RIB_SPAN)], under=[(0, y) for y in range(-RIB_SPAN + 1, RIB_SPAN)])
def wyrm_rib(d, g, m):
    """A pair of the wyrm's ribs arching over the way, and the length of spine they hang from: one stands on
    the cell either side of a way seven wide, and whoever walks the way walks under it."""
    widths = (10.5, 10.0, 9.2, 8.2, 7.0, 6.0, 5.2)
    for side in (-1, 1):
        fx, fy = m.at(0, side * RIB_SPAN)
        pool(d, fx + 3, fy + 4, 20, 8.5, 84)
    # the far rib, a tone down
    _bone(d, _rib_pts(m, -1), widths, col=shade(BONE, 0.75), lw=1.5, sh=(2.4, 1.6))
    # the spine: a length of it running on toward the next pair either way, a vertebra where the ribs meet,
    # its spur standing up
    a, b = m.at(-2.55, 0, RIB_TOP - 2), m.at(2.55, 0, RIB_TOP - 2)
    _bone(d, [a, b], (6.4, 6.4), col=shade(BONE, 0.4), lw=1.4)
    cx, cy = m.at(0, 0, RIB_TOP + 1)
    for (ox, oy, ht) in ((-17, -9, 15), (17, 9, 13)):
        cel(d, Poly([(cx + ox - 4, cy + oy - 3), (cx + ox + 1, cy + oy - ht - 5), (cx + ox + 5, cy + oy - 2)]), shade(BONE, 0.3),
            sh=(1.2, 0.0), lw=1.1)
    cel(d, Poly([(cx - 6.5, cy - 4), (cx + 1.5, cy - 34), (cx + 8.0, cy - 3)]), BONE, sh=(2.0, 0.0), lw=1.3)
    cel(d, Ell(cx, cy, 13.0, 10.0), BONE, sh=(2.4, 2.0), lw=1.5)
    # the near rib
    near = _rib_pts(m, 1)
    _bone(d, near, widths, lw=1.5, sh=(2.4, 1.6))
    # cracks in it, and the knuckle each stands on
    k = mix(ink(BONE), BONE, 0.3)
    for i, dy in ((2, -6), (4, 3)):
        (x1, y1) = near[i]
        d.line([(x1 + 4.5, y1 + dy), (x1 - 0.5, y1 + dy - 8), (x1 + 3.0, y1 + dy - 15)], fill=k, width=0.9)
    for side, col in ((-1, shade(BONE, 0.75)), (1, BONE)):
        fx, fy = m.at(0, side * RIB_SPAN)
        cel(d, Ell(fx + 1.0 * side, fy - 2.5, 14.0, 8.5), col, sh=(2.2, 1.6), lw=1.5)


SKULL_K = 1.55    # how big the skull is, of the profile it is written in


@landmark("wyrm_skull", size=(300, 340), anchor=(166, 314), cells=rect(7, 3),
          glow=dict(period=2600, lo=0.4, hi=1.0),
          lights=[dict(x=-58, y=-128, w=140, rgb=(0.44, 1.0, 0.84), a=0.5, mode="pulse"),
                  dict(x=14, y=-66, w=120, rgb=(0.44, 1.0, 0.84), a=0.3, mode="pulse")],
          emit=[dict(x=-58, y=-132, sx=8, sy=6, kind="wisps", rate=3, rgb=(0.44, 1.0, 0.84))])
def wyrm_skull(d, g, m):
    """The wyrm's skull, lying where it fell with its snout toward us down the screen to the right: a brow
    like a cliff over the pit of its eye, horns swept back, fangs as long as a sword, the jaw dropped a little
    open, and in its eye and at the back of its mouth the light of what has not left."""
    K = SKULL_K

    def p(s, z, y=-1.0):
        # a point `s` cells along the skull from its back and `z` up, in the plane down its middle
        return m.at(-6.3 + s * K, y, z * K)

    for (s_, rx, ry) in ((0.9, 46, 20), (2.4, 50, 20), (3.7, 40, 16)):
        px, py = p(s_, 0)
        pool(d, px + 6, py + 4, rx, ry, 62)
    # the far horn, behind everything
    far = [p(0.7, 60, -2.0), p(0.2, 80, -2.0), p(-0.45, 98, -2.0), p(-1.1, 116, -2.0)]
    _bone(d, far, (10.0 * K, 8.0 * K, 5.4 * K, 1.8 * K), col=shade(BONE, 1.0), lw=1.5, sh=(2.4, 1.6))
    # the lower jaw: dropped open, its teeth up
    jaw = Poly([p(0.55, 22), p(1.35, 9), p(2.5, 0), p(3.7, -2), p(4.25, 3), p(4.3, 9), p(3.6, 9), p(2.6, 12),
                p(1.75, 19), p(1.05, 28)])
    cel(d, jaw, shade(BONE, 0.5), sh=(2.2, 2.4), lw=1.5)
    for i in range(5):
        s = 2.2 + i * 0.44
        bx, by = p(s, 12.6 - i * 0.9)
        ht = (12.0, 10.0, 11.0, 9.0, 12.0)[i] * K
        cel(d, Poly([(bx - 4.2, by + 2.0), (bx + 0.4, by - ht), (bx + 4.4, by + 3.6)]), BONE, sh=(1.4, 0.0), lw=1.1)
    # the dark of the mouth between the jaws
    Poly([p(1.3, 26), p(2.3, 20), p(3.4, 16), p(4.3, 15), p(4.3, 26), p(3.2, 28), p(2.0, 31), p(1.4, 31)]).draw(d, fill=SOCKET)
    # the skull: cranium, brow, snout, one outline
    skull = Poly([p(0.42, 25), p(0.12, 40), p(0.22, 55), p(0.58, 65), p(1.02, 68), p(1.46, 64), p(1.74, 55), p(2.4, 50),
                  p(3.1, 45), p(3.72, 43), p(4.1, 46), p(4.42, 40), p(4.56, 31), p(4.36, 25), p(3.6, 25), p(2.62, 27),
                  p(1.92, 31), p(1.42, 27), p(0.92, 24)])
    under = Poly([p(0.3, 24), p(0.9, 30), p(1.9, 36), p(2.7, 32), p(3.6, 30), p(4.6, 30), p(4.5, 22), p(0.4, 20)])
    lid = Poly([p(0.75, 62), p(1.4, 58), p(1.72, 50), p(1.3, 46), p(0.8, 50)])
    cel(d, skull, BONE, sh=(3.2, 2.6), lw=1.6, regions=[(under, shade(BONE, 0.9)), (lid, shade(BONE, 0.55))])
    # the nose's horn and its hole, the cheek's spikes
    nx, ny = p(4.02, 45)
    cel(d, Poly([(nx - 5, ny + 2), (nx + 1, ny - 15 * K), (nx + 6, ny + 3)]), BONE, sh=(1.4, 0.0), lw=1.2)
    Ell(*p(4.2, 36), 3.6 * K, 2.6 * K).draw(d, fill=SOCKET)
    for i, (s, z, ln) in enumerate(((0.3, 30, 20), (0.16, 42, 17), (0.3, 54, 13))):
        bx, by = p(s, z)
        cel(d, Poly([(bx + 4, by - 5), (bx - ln * K, by - 2 + i * 3), (bx + 3, by + 5)]), BONE, sh=(1.0, 1.2), lw=1.1)
    # the upper fangs: long at the front and under the eye, short between
    for i, ht in enumerate((9.0, 15.0, 8.0, 9.0, 11.0, 18.0)):
        s = 2.05 + i * 0.44
        bx, by = p(s, 27.4 - i * 0.5)
        cel(d, Poly([(bx - 4.0, by - 1.4), (bx + 1.0, by + ht * K), (bx + 4.6, by + 0.6)]), BONE, sh=(1.4, 0.0), lw=1.1)
    # the eye: a pit under the brow, a light in it
    ex, ey = p(1.2, 49)
    Ell(ex, ey, 9.6 * K, 10.6 * K).draw(d, fill=SOCKET, outline=ink(BONE), width=1.4)
    Ell(ex + 0.8, ey + 1.6, 4.6 * K, 5.4 * K).draw(d, fill=SOUL_DEEP)
    # the near horn, over the cranium, ringed as a horn grows
    near = [p(0.5, 62, -0.3), p(-0.05, 82, -0.3), p(-0.75, 102, -0.3), p(-1.5, 124, -0.3)]
    _bone(d, near, (11.0 * K, 8.8 * K, 6.0 * K, 2.0 * K), lw=1.5, sh=(2.6, 1.8))
    k = mix(ink(BONE), BONE, 0.4)
    for t in (0.14, 0.3, 0.46, 0.62):
        hx = near[0][0] + (near[3][0] - near[0][0]) * t
        hy = near[0][1] + (near[3][1] - near[0][1]) * t
        w = 11.0 * K * (1 - t * 0.9)
        d.line([(hx - w * 0.8, hy - w * 0.45), (hx + w * 0.75, hy + w * 0.5)], fill=k, width=0.9)
    # cracks across the cranium and down the snout
    cx, cy = p(0.62, 52)
    d.line([(cx - 9, cy + 5), (cx - 2, cy - 3), (cx + 2, cy + 4), (cx + 9, cy - 2)], fill=k, width=0.9)
    cx, cy = p(2.9, 41)
    d.line([(cx - 8, cy - 4), (cx - 1, cy + 1), (cx + 3, cy - 3), (cx + 10, cy + 4)], fill=k, width=0.9)
    # lit: its eye, and the back of its mouth
    glow_dot(g, ex + 0.8, ey + 1.6, 16 * K, SOUL, SOUL_PALE)
    mx, my = p(2.0, 24)
    glow_dot(g, mx, my, 20, SOUL_DEEP)
    glow_dot(g, mx + 6, my + 1, 9, SOUL)


@landmark("wyrm_wing", size=(176, 200), anchor=(74, 182), cells=rect(2, 2))
def wyrm_wing(d, g, m):
    """The bones of one of the wyrm's wings, still raised: an arm out of the ground, and from its wrist three
    long fingers fanned across the sky, shreds of the wing's skin hanging between them."""
    base = m.at(-0.5, -0.5)
    pool(d, base[0] + 4, base[1] + 3, 26, 11, 70)
    elbow = (base[0] - 12, base[1] - 58)
    wrist = (base[0] + 14, base[1] - 104)
    tips = ((wrist[0] + 82, wrist[1] + 22), (wrist[0] + 74, wrist[1] - 42), (wrist[0] + 30, wrist[1] - 76))
    # what is left of the skin, behind the fingers: hanging from the two it joined, torn off short
    skin = (86, 70, 110)
    for (a, b) in ((tips[0], tips[1]), (tips[1], tips[2])):
        pa = (wrist[0] + (a[0] - wrist[0]) * 0.62, wrist[1] + (a[1] - wrist[1]) * 0.62)
        pb = (wrist[0] + (b[0] - wrist[0]) * 0.62, wrist[1] + (b[1] - wrist[1]) * 0.62)
        mid = ((pa[0] + pb[0]) / 2 - 6, (pa[1] + pb[1]) / 2 + 10)
        web = Poly([wrist] + bez(pa, mid, pb, 8))
        cel(d, web, skin, sh=(2.0, 2.0), lw=1.1)
        # holes torn in it
        hx, hy = (wrist[0] + mid[0]) / 2 + 6, (wrist[1] + mid[1]) / 2
        Ell(hx, hy, 4.5, 3.0).draw(d, fill=(0, 0, 0, 0))
    # the fingers, the far one first
    for i, tip in enumerate(tips):
        bend = (wrist[0] + (tip[0] - wrist[0]) * 0.5 + 3, wrist[1] + (tip[1] - wrist[1]) * 0.5 - 7)
        _bone(d, bez(wrist, bend, tip, 7), (4.6, 4.2, 3.8, 3.4, 3.0, 2.4, 1.8, 1.1), col=BONE if i else shade(BONE, 0.5))
        cel(d, Poly([(tip[0] - 2, tip[1] - 2), (tip[0] + 9, tip[1] + 3 - i * 4), (tip[0] - 1, tip[1] + 3)]), BONE_DARK, sh=None, lw=1.0)
    # the arm: two bones and their joints
    _bone(d, [base, (base[0] - 4, base[1] - 28), elbow], (8.0, 6.2, 6.6))
    _bone(d, [elbow, ((elbow[0] + wrist[0]) / 2 - 3, (elbow[1] + wrist[1]) / 2), wrist], (6.2, 5.0, 5.6))
    cel(d, Ell(elbow[0], elbow[1], 8.0, 7.0), BONE, sh=(1.6, 1.4), lw=1.3)
    cel(d, Ell(wrist[0], wrist[1], 7.0, 6.2), BONE, sh=(1.4, 1.2), lw=1.3)
    # the earth heaped where it comes out of the ground
    cel(d, Ell(base[0], base[1] + 1, 15, 7.5), (104, 110, 110), sh=(2.0, 1.4), lw=1.2)
    _bone(d, [(base[0], base[1] - 2), (base[0] - 2, base[1] - 16)], (8.0, 7.4))


# -- The Soul Well --------------------------------------------------------------------------------------

def _monolith(d, g, m, lean, broken, seed):
    """A monolith of the graveyard's stone on a footing two cells square: four-sided, tapering, runes down its
    two faces that light, leaning `lean` units to the right at its top."""
    cx, cy = -0.5, -0.5
    top_z = 104.0 if broken else 128.0

    def q(dx, dy, z):
        x, y = m.at(cx + dx, cy + dy, z)
        return (x + lean * z / 128.0, y)

    bx_, by_ = m.at(cx, cy)
    pool(d, bx_ + 5, by_ + 3, 36, 16, 74)
    b, t = 0.82, 0.5 if not broken else 0.57
    left = Poly([q(-b, b, 0), q(b, b, 0), q(t, t, top_z), q(-t, t, top_z)])
    right = Poly([q(b, b, 0), q(b, -b, 0), q(t, -t, top_z), q(t, t, top_z)])
    left.draw(d, fill=STONE)
    right.draw(d, fill=STONE_DARK)
    if broken:
        # snapped off: a ragged top, lighter where the break is fresh
        crown = Poly([q(-t, t, top_z), q(-t * 0.3, t, top_z + 9), q(t, t, top_z - 2), q(t, t * 0.2, top_z + 12),
                      q(t, -t, top_z + 3), q(t * 0.1, -t, top_z + 16), q(-t, -t, top_z + 6)])
        cel(d, crown, lit(STONE, 0.5), sh=(1.5, 0.0), lw=1.1)
    else:
        apex = q(0, 0, top_z + 22)
        Poly([q(-t, t, top_z), q(t, t, top_z), apex]).draw(d, fill=lit(STONE, 0.4))
        Poly([q(t, t, top_z), q(t, -t, top_z), apex]).draw(d, fill=shade(STONE_DARK, 0.3))
    # weathering: a band of darker stone at its foot, a chip out of an edge
    clipped(d, left, lambda l: Poly([q(-b, b, 0), q(b, b, 0), q(b, b, 13), q(-b, b, 9)]).draw(l, fill=shade(STONE, 0.6)))
    clipped(d, right, lambda l: Poly([q(b, b, 0), q(b, -b, 0), q(b, -b, 10), q(b, b, 13)]).draw(l, fill=shade(STONE_DARK, 0.5)))
    # its runes: cut into the two faces (dark), and lit on the glow
    k = ink(STONE)
    runes = []
    for face, (ux, uy) in (("l", (1, 0)), ("r", (0, -1))):
        for i in range(4 if not broken else 3):
            z = 24.0 + i * 24.0
            w = 0.34 - i * 0.03
            c = (0.0, b - (b - t) * z / top_z) if face == "l" else (b - (b - t) * z / top_z, 0.0)

            def r(a, dz):
                return q(c[0] + ux * a, c[1] + uy * a, z + dz)
            kind = (i + seed + (0 if face == "l" else 2)) % 4
            if kind == 0:
                strokes = [[r(-w, 7), r(w, 7), r(0, -7), r(-w, 7)]]
            elif kind == 1:
                strokes = [[r(-w, -7), r(-w, 7), r(w, 0), r(-w, 0)]]
            elif kind == 2:
                strokes = [[r(0, 8), r(0, -8)], [r(-w, 3), r(0, -3), r(w, 3)]]
            else:
                strokes = [[r(-w, 7), r(w, -7)], [r(w, 7), r(-w, -7)], [r(-w, 0), r(w, 0)]]
            runes += strokes
    for s in runes:
        d.line(s, fill=mix(k, SOUL_DEEP, 0.45), width=1.5)
        g.line(s, fill=SOUL + (255,), width=2.0)
        for (x, y) in s[:1]:
            glow_dot(g, x, y, 3.2, SOUL)
    # inked: its outline, and the edge between its two faces
    hull = [q(-b, b, 0), q(b, b, 0), q(b, -b, 0), q(t, -t, top_z)]
    hull += ([q(0, 0, top_z + 22)] if not broken else [q(t, -t, top_z + 3), q(t * 0.1, -t, top_z + 16), q(-t, -t, top_z + 6)])
    hull += [q(-t, t, top_z)]
    Poly(hull).draw(d, fill=None, outline=k, width=1.4)
    d.line([q(b, b, 0), q(t, t, top_z)], fill=mix(k, STONE, 0.3), width=1.0)
    # a soft light at its foot on the glow, where the runes' light falls
    fx, fy = q(0.2, 0.9, 2)
    glow_dot(g, fx, fy, 16, SOUL_DEEP)


@landmark("soul_obelisk", size=(96, 182), anchor=(48, 162), cells=rect(2, 2),
          glow=dict(period=3400, lo=0.25, hi=1.0),
          lights=[dict(x=0, y=-58, w=110, rgb=(0.44, 1.0, 0.84), a=0.34, mode="pulse")])
def soul_obelisk(d, g, m):
    """One of the monoliths that stand in a ring round the Soul Well: three characters tall, its runes lit."""
    _monolith(d, g, m, lean=0.0, broken=False, seed=0)


@landmark("soul_obelisk_leaning", size=(110, 182), anchor=(48, 162), cells=rect(2, 2),
          glow=dict(period=4100, lo=0.2, hi=0.9),
          lights=[dict(x=6, y=-52, w=104, rgb=(0.44, 1.0, 0.84), a=0.3, mode="pulse")])
def soul_obelisk_leaning(d, g, m):
    """...one of them leaning, as a stone does that has stood too long in a fen."""
    _monolith(d, g, m, lean=13.0, broken=False, seed=1)


@landmark("soul_obelisk_broken", size=(100, 160), anchor=(48, 140), cells=rect(2, 2),
          glow=dict(period=2900, lo=0.15, hi=0.8),
          lights=[dict(x=0, y=-46, w=96, rgb=(0.44, 1.0, 0.84), a=0.26, mode="pulse")])
def soul_obelisk_broken(d, g, m):
    """...and one snapped off above its third rune."""
    _monolith(d, g, m, lean=-4.0, broken=True, seed=2)


@landmark("soul_well", size=(160, 290), anchor=(80, 268), cells=rect(3, 3),
          glow=dict(period=1700, lo=0.62, hi=1.0),
          lights=[dict(x=0, y=-34, w=250, rgb=(0.44, 1.0, 0.84), a=0.62, mode="flicker"),
                  dict(x=0, y=-130, w=200, rgb=(0.5, 1.0, 0.9), a=0.3, mode="pulse")],
          emit=[dict(x=0, y=-44, sx=14, sy=5, kind="wisps", rate=9, rgb=(0.5, 1.0, 0.86)),
                dict(x=0, y=-120, sx=22, sy=50, kind="motes", rate=7, rgb=(0.7, 1.0, 0.92))])
def soul_well(d, g, m):
    """The Soul Well: a round wall of old stone about a pit, and out of the pit a column of ghost-fire six
    characters high, which is light and nothing else (it is all on the glow, and hides nobody)."""
    cx, cy = m.at(-1, -1)
    pool(d, cx + 6, cy + 4, 56, 26, 70)
    # the wall: a ring of stone, its far side seen over its near
    R, H = 1.36, 17.0
    drum(d, m, -1, -1, R, 0, H, STONE, top=lit(STONE, 0.45), lw=1.4)
    tx, ty = m.at(-1, -1, H)
    rx, ry = R * HW * 1.414, R * HH * 1.414
    # the pit inside it
    Ell(tx, ty, rx * 0.74, ry * 0.74).draw(d, fill=SOCKET, outline=ink(STONE), width=1.2)
    Ell(tx, ty + 1.5, rx * 0.6, ry * 0.58).draw(d, fill=SOUL_DEEP)
    Ell(tx, ty + 2.0, rx * 0.42, ry * 0.4).draw(d, fill=mix(SOUL_DEEP, SOUL, 0.55))
    # its stones: joints down the wall, a course round it
    k = mix(ink(STONE), STONE, 0.4)
    for i in range(9):
        a = math.radians(8 + i * 20.5)
        x = cx + rx * math.cos(a)
        y = cy + ry * math.sin(a)
        d.line([(x, y - 1), (x, y - H + 1.5)], fill=k, width=0.8)
    d.line(arc_pts(cx, cy - H * 0.52, rx, ry, 6, 174, 16), fill=k, width=0.8)
    # four claws of stone on its rim, turned in over the pit
    for a in (205, 250, 300, 345, 30, 150):
        ar = math.radians(a)
        bx, by = tx + rx * 0.93 * math.cos(ar), ty + ry * 0.93 * math.sin(ar)
        tipx, tipy = tx + rx * 0.5 * math.cos(ar), ty + ry * 0.5 * math.sin(ar) - 20
        col = STONE if 180 < a < 360 else lit(STONE, 0.3)
        cel(d, Poly([(bx - 4.5, by), (bx - 1.5, by - 13), (tipx, tipy), (bx + 3.0, by - 11), (bx + 4.5, by + 1)]), col, sh=(1.2, 0.0), lw=1.1)
    # the fire: three flames one inside the other, swaying, and wisps torn off it
    def flame(wid, top, sway, steps=18):
        l, r = [], []
        for i in range(steps + 1):
            t = i / float(steps)
            z = top * t
            w = wid * (1 - t) ** 0.72 * (1.0 + 0.18 * math.sin(t * 9.0 + sway))
            off = math.sin(t * 5.2 + sway) * 9.0 * t
            l.append((tx + off - w, ty - z))
            r.append((tx + off + w, ty - z))
        return Poly(l + r[::-1])
    glow_shape(g, flame(rx * 0.86, 232, 0.4), SOUL_DEEP, 150)
    glow_shape(g, flame(rx * 0.62, 214, 1.1), SOUL, 190)
    glow_shape(g, flame(rx * 0.36, 176, 2.0), SOUL_PALE, 235)
    glow_shape(g, flame(rx * 0.16, 120, 2.6), (255, 255, 255), 255)
    for (ox, z, r) in ((-34, 120, 7), (30, 150, 6), (-22, 186, 5), (26, 96, 5), (8, 222, 5), (-40, 70, 5)):
        glow_dot(g, tx + ox, ty - z, r * 1.6, SOUL, SOUL_PALE)
    glow_dot(g, tx, ty, rx * 1.15, SOUL)
