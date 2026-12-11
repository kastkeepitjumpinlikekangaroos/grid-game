"""The Necropolis's landmarks (generate_landmarks.py; design/mmo.md, *Wonders*): the Wyrm's Rest, a dragon's
skeleton lying along a way one walks under its ribs, and the Soul Well, a pit of ghost-fire in a ring of
monoliths. Painted as moonlight makes them, as the graveyard's tiles are: bone a pale cool cream, stone lilac,
and what is lit in them the teal of a soul."""

import math

from generate_landmarks import (Ell, Limb, Poly, arc_pts, bez, blob, box, cel, clipped, drum, glow_dot, glow_shape, ink,  # noqa: F401
                                landmark, lit, mix, over, pool, rect, shade, shadow, stroke, HW, HH)
from generate_landmarks import band, clip_to, done, mask_of  # noqa: E402,F401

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


def _limb_bone(L, pts, widths, col, groove=True):
    """A long bone on a layer (finished by the caller): its fill, the side away from the light in the bone's shade, a
    lit stripe down the side toward it, a groove along its underside."""
    cel(L, Limb(pts, widths, cap=True, cap0=True), col, sh=(widths[0] * 0.5, widths[0] * 0.3), tone=mix(col, BONE_SHADE, 0.75),
        line=False)
    lit_side = Limb([(x - w * 0.42, y - w * 0.28) for (x, y), w in zip(pts, widths)], [w * 0.22 for w in widths], cap=True, cap0=True)
    lit_side.draw(L, fill=mix(col, BONE_LIT, 0.7))
    if groove:
        L.line([(x + w * 0.3, y + w * 0.32) for (x, y), w in zip(pts[1:-1], widths[1:-1])], fill=mix(BONE_SHADE, BONE_DEEP, 0.6),
               width=1.0)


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
    the cell either side of a way seven wide, and whoever walks the way walks under it. Redrawn (the sprite quality
    pass, 2026-12-11) as bone with its moonlit side and its shade, the spine a row of knuckled vertebrae with their
    spines up, moss climbing the feet, and on the near rib rags knotted by whoever walks under it, a rusted shield
    left at its foot."""
    widths = (10.5, 10.0, 9.2, 8.2, 7.0, 6.0, 5.2)
    for side in (-1, 1):
        fx, fy = m.at(0, side * RIB_SPAN)
        pool(d, fx + 3, fy + 4, 20, 8.5, 84)
    # the far rib, in the shade of the near
    done(d, lambda L: _limb_bone(L, _rib_pts(m, -1), widths, mix(BONE_MID, BONE_SHADE, 0.55)), rim=0.8, rim_k=0.4, deep=1.6,
         deep_k=0.6, lw=1.6, line=BONE_INK)
    fx, fy = m.at(0, -RIB_SPAN)
    done(d, lambda L: cel(L, Ell(fx - 1.0, fy - 2.5, 14.0, 8.5), mix(BONE_MID, BONE_SHADE, 0.55), sh=(2.6, 1.8), tone=BONE_SHADE,
                          line=False), rim=0.8, rim_k=0.4, deep=1.2, deep_k=0.5, lw=1.5, line=BONE_INK)

    # the spine: vertebrae in a row along it, each a knuckled drum with its spine up and its wings out
    def spine(L):
        a, b = m.at(-2.55, 0, RIB_TOP - 2), m.at(2.55, 0, RIB_TOP - 2)
        _limb_bone(L, [a, b], (6.4, 6.4), mix(BONE_MID, BONE_SHADE, 0.3), groove=False)
        for t in (-2.1, -1.1, 1.1, 2.1):
            vx, vy = m.at(t, 0, RIB_TOP - 2)
            cel(L, Poly([(vx - 6, vy - 3), (vx - 1.5, vy - 14 + abs(t) * 1.5), (vx + 2.5, vy - 13 + abs(t) * 1.5), (vx + 5, vy - 2)]),
                mix(BONE_MID, BONE_SHADE, 0.35), sh=(1.4, 0.0), tone=BONE_SHADE, lw=1.0, line_color=mix(BONE_INK, BONE_SHADE, 0.3))
            cel(L, Ell(vx, vy, 7.6, 6.9), BONE_MID, sh=(2.0, 1.6), tone=BONE_SHADE, hi=(1.2, 1.0), hi_tone=BONE_LIT, lw=1.0,
                line_color=mix(BONE_INK, BONE_SHADE, 0.3))
    done(d, spine, rim=0.8, rim_k=0.5, deep=1.4, deep_k=0.6, lw=1.6, line=BONE_INK)
    # the great vertebra where the ribs meet, its spine tallest, a spur either side
    cx, cy = m.at(0, 0, RIB_TOP + 1)

    def crown(L):
        for (ox, oy, ht) in ((-17, -9, 15), (17, 9, 13)):
            cel(L, Poly([(cx + ox - 4, cy + oy - 3), (cx + ox + 1, cy + oy - ht - 5), (cx + ox + 5, cy + oy - 2)]),
                mix(BONE_MID, BONE_SHADE, 0.3), sh=(1.6, 0.0), tone=BONE_SHADE, lw=1.1, line_color=BONE_INK)
        cel(L, Poly([(cx - 6.5, cy - 4), (cx + 1.5, cy - 34), (cx + 8.0, cy - 3)]), BONE_MID, sh=(2.6, 0.0), tone=BONE_SHADE,
            hi=(1.0, 0.0), hi_tone=BONE_LIT, lw=1.3, line_color=BONE_INK)
        cel(L, Ell(cx, cy, 13.0, 10.0), BONE_MID, sh=(3.0, 2.6), tone=BONE_SHADE, hi=(1.6, 1.4), hi_tone=BONE_LIT, line=False)
        Ell(cx + 1.5, cy + 1.0, 4.4, 3.6).draw(L, fill=SOCKET)
        Ell(cx + 2.4, cy + 2.0, 2.6, 1.8).draw(L, fill=BONE_DEEP)
    done(d, crown, rim=0.8, rim_k=0.5, deep=1.2, deep_k=0.6, lw=1.6, line=BONE_INK)
    # the near rib
    near = _rib_pts(m, 1)
    done(d, lambda L: _limb_bone(L, near, (10.5, 10.0, 8.7, 8.0, 7.0, 6.0, 5.2), BONE_MID), rim=1.2, rim_k=0.6, deep=1.8, deep_k=0.7, lw=1.7, line=BONE_INK)
    # cracks in it
    for i, dy in ((2, -6), (4, 3)):
        (x1, y1) = near[i]
        _crack(d, [(x1 + 4.5, y1 + dy), (x1 - 0.5, y1 + dy - 8), (x1 + 3.0, y1 + dy - 15)], 1.0)
    # rags knotted round it where a hand reaches: red, a faded blue, white
    for (i, t, col) in ((1, 0.45, CLOTH), (1, 0.8, (96, 110, 170)), (2, 0.2, (224, 218, 200))):
        (xa, ya), (xb, yb) = near[i], near[i + 1]
        x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
        w = (10.5, 10.0, 8.7, 8.0)[i] + (0.3 if t < 0.6 else -0.6)

        def rag(L, x=x, y=y, w=w, col=col):
            cel(L, Poly([(x - w, y - 2.0), (x + w, y - 0.6), (x + w, y + 2.4), (x - w, y + 1.0)]), col, sh=(0.0, 1.2), tone=shade(col, 0.7),
                line=False)
            cel(L, Poly([(x + w - 1.5, y + 1.2), (x + w + 2.5, y + 4), (x + w + 1.0, y + 12), (x + w - 1.2, y + 9.5), (x + w - 2.6, y + 13),
                         (x + w - 3.0, y + 3)]), col, sh=(1.0, 0.0), tone=shade(col, 0.7), line=False)
        done(d, rag, rim=0, deep=0, lw=1.0, line=mix(ink(col), BONE_INK, 0.5))
    # the knuckle it stands on, sunk in a mound of earth, moss up it; the shield leant against it
    fx, fy = m.at(0, RIB_SPAN)

    def foot(L):
        cel(L, Ell(fx + 1.0, fy - 2.5, 14.0, 8.5), BONE_MID, sh=(2.6, 1.8), tone=BONE_SHADE, hi=(1.4, 1.2), hi_tone=BONE_LIT, line=False)
    done(d, foot, rim=0.8, rim_k=0.5, deep=1.2, deep_k=0.6, lw=1.6, line=BONE_INK)
    for side in (-1, 1):
        x0, y0 = m.at(0, side * RIB_SPAN)
        done(d, lambda L, x0=x0, y0=y0: _moss(L, [(x0 - 10, y0 + 3.5, 5), (x0 + 9, y0 + 3.0, 4.5), (x0 - 2, y0 + 5.5, 4.0)]), rim=0,
             deep=0, lw=0)
    sx, sy = fx + 10, fy + 1

    def shield(L):
        rim_ = Ell(sx, sy - 9, 8.6, 9.6)
        cel(L, rim_, RUST_IRON, sh=(1.4, 1.0), tone=shade(RUST_IRON, 0.8), line=False)
        cel(L, Ell(sx - 0.4, sy - 9.2, 6.8, 7.8), (84, 92, 128), sh=(1.4, 1.0), tone=(62, 66, 98), line=False)
        L.line([(sx - 5, sy - 13), (sx + 4, sy - 4)], fill=(196, 172, 96), width=1.4)
        L.line([(sx + 4, sy - 14), (sx - 5, sy - 5)], fill=(196, 172, 96), width=1.4)
        cel(L, Ell(sx - 0.4, sy - 9.2, 2.0, 2.0), (200, 172, 110), sh=None, line=False)
        Ell(sx + 3, sy - 4, 1.4, 1.0).draw(L, fill=(150, 100, 70))
    done(d, shield, rim=0.8, rim_k=0.6, deep=0.8, deep_k=0.5, lw=1.3, line=(48, 36, 46))


SKULL_K = 1.55    # how big the skull is, of the profile it is written in

# Bone as the moon lights it (the sprite quality pass, 2026-12-11): its top a warm ivory, what faces us a cream, what
# is turned away and under it a cold lilac, its pits violet, and one line round each mass in a dark of the bone's own
BONE_LIT = (252, 246, 226)
BONE_MID = (216, 202, 178)
BONE_SHADE = (170, 160, 186)
BONE_DEEP = (118, 104, 146)
BONE_INK = (66, 52, 82)
HORN = (236, 226, 204)
MOSS_DARK = (62, 92, 70)
MOSS_LIT = (118, 150, 92)
SAND = (190, 152, 112)
RUST_IRON = (128, 86, 66)
STEEL = (176, 182, 200)
CLOTH = (176, 46, 58)


def _crack(d, pts, lw=1.0):
    """A crack: a dark line, its lower lip lit a little below it."""
    d.line([(x + 0.5, y + 0.8) for (x, y) in pts], fill=BONE_LIT, width=lw * 0.6)
    d.line(pts, fill=BONE_INK, width=lw)


def _hole(d, shape, lip, cx, cy, rx, ry):
    """A hole in bone: its dark, its upper rim's shadow deeper, and the inside of its lower right wall catching the
    light (a hole lit from the upper left shows its far wall lit)."""
    shape.draw(d, fill=SOCKET)
    clipped(d, shape, lambda L: Ell(cx + rx * 0.45, cy + ry * 0.55, rx * 0.95, ry * 0.75).draw(L, fill=lip))
    clipped(d, shape, lambda L: Ell(cx + rx * 0.2, cy + ry * 0.2, rx * 0.95, ry * 0.85).draw(L, fill=SOCKET))
    shape.draw(d, fill=None, outline=BONE_INK, width=1.3)


def _moss(L, pts, seed=0.0):
    """A cushion of moss over bone or stone: a dark mass, its upper left lit, a few sprigs."""
    shapes = [Ell(x, y, r, r * 0.62) for (x, y, r) in pts]
    blob(L, shapes, MOSS_DARK, sh=(-0.9, -1.1), tone=MOSS_LIT, line=True, line_color=(34, 54, 44), lw=0.8)
    for i, (x, y, r) in enumerate(pts):
        if r > 3:
            L.line([(x - r * 0.4, y - r * 0.5), (x - r * 0.55, y - r * 0.5 - 2.4)], fill=MOSS_LIT, width=0.7)


@landmark("wyrm_skull", size=(300, 340), anchor=(166, 314), cells=rect(7, 3),
          glow=dict(period=2600, lo=0.4, hi=1.0),
          lights=[dict(x=-58, y=-128, w=140, rgb=(0.44, 1.0, 0.84), a=0.5, mode="pulse"),
                  dict(x=14, y=-66, w=120, rgb=(0.44, 1.0, 0.84), a=0.3, mode="pulse")],
          emit=[dict(x=-58, y=-132, sx=8, sy=6, kind="wisps", rate=3, rgb=(0.44, 1.0, 0.84))])
def wyrm_skull(d, g, m):
    """The wyrm's skull, lying where it fell with its snout toward us down the screen to the right, half sunk in the
    sand: a brow like a cliff over the pit of its eye, a window of bone before it, horns swept back and ringed, fangs
    as long as a sword, the jaw dropped a little open, and in its eye and at the back of its mouth the light of what
    has not left. Whoever came to kill it is gone: their sword is still in its brow, a rag of their colours knotted
    to the hilt (the sprite quality pass, 2026-12-11: a solid with its top lit, its side, its underside in shade)."""
    K = SKULL_K

    def p(s, z, y=-1.0):
        # a point `s` cells along the skull from its back and `z` up, in the plane down its middle
        return m.at(-6.3 + s * K, y, z * K)

    def wide(s):
        # how far the skull's top runs back from its near side, in cells: broad over the cranium, nothing at the snout
        return 0.95 * max(0.0, 1.0 - s / 4.56) ** 0.8

    for (s_, rx, ry) in ((0.9, 46, 20), (2.4, 50, 20), (3.7, 40, 16)):
        px, py = p(s_, 0)
        pool(d, px + 6, py + 4, rx, ry, 62)

    def horn(L, pts, ws, col):
        cel(L, Limb(pts, ws, cap=True, cap0=True), col, sh=(2.6, 1.8), tone=shade(col, 0.8), line=False)
        # ringed as a horn grows: each ring a dark groove with a lit ridge over it
        for t in (0.12, 0.24, 0.36, 0.48, 0.6, 0.72):
            i = min(len(pts) - 2, int(t * (len(pts) - 1)))
            f = t * (len(pts) - 1) - i
            hx = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f
            hy = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
            w = (ws[i] + (ws[i + 1] - ws[i]) * f) * 0.95
            L.line([(hx - w * 0.8, hy - w * 0.5), (hx + w * 0.8, hy + w * 0.52)], fill=shade(col, 1.1), width=1.1)
            L.line([(hx - w * 0.8, hy - w * 0.5 - 1.3), (hx + w * 0.6, hy + w * 0.4 - 1.3)], fill=lit(col, 0.7), width=0.7)

    # the far horn, behind everything
    far = [p(0.7, 60, -2.0), p(0.2, 80, -2.0), p(-0.45, 98, -2.0), p(-1.1, 116, -2.0)]
    done(d, lambda L: horn(L, far, (10.0 * K, 8.0 * K, 5.4 * K, 1.8 * K), mix(HORN, BONE_SHADE, 0.7)), rim=0.8, rim_k=0.5, deep=2.0,
         deep_k=0.6, lw=1.6, line=BONE_INK)

    # the lower jaw: dropped open, in the shade of the skull, its teeth up
    jaw = Poly([p(0.55, 22), p(1.35, 9), p(2.5, 0), p(3.7, -2), p(4.25, 3), p(4.3, 9), p(3.6, 9), p(2.6, 12),
                p(1.75, 19), p(1.05, 28)])

    def jaw_(L):
        cel(L, jaw, BONE_SHADE, sh=(2.4, 2.6), tone=BONE_DEEP, line=False)
        # its upper edge lit where the moon finds it, a groove along it
        L.line([p(1.1, 26), p(1.8, 18), p(2.6, 13.4), p(3.6, 10.4), p(4.25, 10)], fill=mix(BONE_SHADE, BONE_LIT, 0.6), width=2.2)
        L.line([p(1.3, 18), p(2.4, 8), p(3.5, 5)], fill=BONE_DEEP, width=1.0)
        for i in range(5):
            s = 2.2 + i * 0.44
            bx, by = p(s, 12.6 - i * 0.9)
            ht = (12.0, 10.0, 11.0, 9.0, 12.0)[i] * K
            cel(L, Poly([(bx - 4.2, by + 2.0), (bx + 0.4, by - ht), (bx + 4.4, by + 3.6)]), mix(BONE_MID, HORN, 0.4), sh=(1.6, 0.0),
                tone=BONE_SHADE, lw=1.1, line_color=BONE_INK)
    done(d, jaw_, rim=1.0, rim_k=0.5, deep=2.0, deep_k=0.7, lw=1.6, line=BONE_INK)
    # the dark of the mouth between the jaws
    Poly([p(1.3, 26), p(2.3, 20), p(3.4, 16), p(4.3, 15), p(4.3, 26), p(3.2, 28), p(2.0, 31), p(1.4, 31)]).draw(d, fill=SOCKET)

    # the skull: its top (lit), the side that faces us (a cream), under its cheek in shade
    top_edge = [(0.12, 40), (0.22, 55), (0.58, 65), (1.02, 68), (1.46, 64), (1.74, 55), (2.4, 50), (3.1, 45), (3.72, 43),
                (4.1, 46), (4.42, 40), (4.56, 31)]
    top = Poly([p(s, z) for (s, z) in top_edge] + [p(s, z, -1.0 - wide(s)) for (s, z) in reversed(top_edge)])
    skull = Poly([p(0.42, 25), p(0.12, 40), p(0.22, 55), p(0.58, 65), p(1.02, 68), p(1.46, 64), p(1.74, 55), p(2.4, 50),
                  p(3.1, 45), p(3.72, 43), p(4.1, 46), p(4.42, 40), p(4.56, 31), p(4.36, 25), p(3.6, 25), p(2.62, 27),
                  p(1.92, 31), p(1.42, 27), p(0.92, 24)])
    under = Poly([p(0.3, 24), p(0.9, 31), p(1.9, 37), p(2.7, 33), p(3.6, 31), p(4.6, 31), p(4.6, 22), p(0.4, 20)])
    cheek = Poly([p(0.1, 44), p(0.6, 46), p(0.95, 40), p(0.8, 30), p(0.3, 28)])
    brow = Poly([p(0.55, 66), p(1.05, 69), p(1.6, 63), p(1.85, 55), p(1.6, 54), p(1.2, 61), p(0.7, 62)])

    def head(L):
        top.draw(L, fill=BONE_LIT)
        cel(L, skull, BONE_MID, sh=None, line=False, regions=[(under, BONE_SHADE), (cheek, mix(BONE_MID, BONE_SHADE, 0.75))])
        # the brow's ridge catching the moon, the snout's ridge lit along its top
        clipped(L, skull, lambda Q: brow.draw(Q, fill=BONE_LIT))
        Q = L
        Q.line([p(1.9, 52.5), p(2.6, 47.5), p(3.3, 43.2), p(3.9, 42)], fill=mix(BONE_MID, BONE_LIT, 0.6), width=2.0)
        # where the top turns down into the side, a soft step
        Q.line([p(s, z - 1.2) for (s, z) in top_edge[1:-1]], fill=mix(BONE_MID, BONE_LIT, 0.35), width=1.2)
    done(d, head, rim=1.4, rim_k=0.6, deep=2.6, deep_k=0.8, lw=1.8, line=BONE_INK)
    # the top's far edge, inked where it shows over the cranium and the snout
    d.line([p(s, z, -1.0 - wide(s)) for (s, z) in top_edge[1:-2]], fill=mix(BONE_INK, BONE_LIT, 0.45), width=0.9)

    # the window of bone before the eye, the nostril, the pit behind the eye
    fen = Poly([p(1.95, 44), p(2.35, 42.5), p(3.05, 37.5), p(3.1, 35.5), p(2.5, 34.5), p(2.0, 37)])
    _hole(d, fen, BONE_DEEP, *p(2.45, 38.5), 10.0, 5.0)
    nx_, ny_ = p(4.2, 36)
    _hole(d, Ell(nx_, ny_, 3.8 * K, 2.8 * K), BONE_DEEP, nx_, ny_, 3.8 * K, 2.8 * K)
    tf = Poly([p(0.35, 52), p(0.6, 57), p(0.72, 50), p(0.55, 45), p(0.32, 46)])
    _hole(d, tf, BONE_DEEP, *p(0.52, 50), 4.0, 6.0)
    # the nose's horn, the cheek's spikes
    nx, ny = p(4.02, 45)
    cel(d, Poly([(nx - 5, ny + 2), (nx + 1, ny - 15 * K), (nx + 6, ny + 3)]), HORN, sh=(1.8, 0.0), tone=shade(HORN, 0.8),
        hi=(0.9, 0), hi_tone=lit(HORN, 0.6), lw=1.3, line_color=BONE_INK)
    for i, (s, z, ln) in enumerate(((0.3, 30, 20), (0.16, 42, 17), (0.3, 54, 13))):
        bx, by = p(s, z)
        cel(d, Poly([(bx + 4, by - 5), (bx - ln * K, by - 2 + i * 3), (bx + 3, by + 5)]), HORN, sh=(0.0, 1.6), tone=shade(HORN, 0.8),
            lw=1.3, line_color=BONE_INK)
    # the upper fangs: long at the front and under the eye, short between, ivory going yellow at the root
    for i, ht in enumerate((9.0, 15.0, 8.0, 9.0, 11.0, 18.0)):
        s = 2.05 + i * 0.44
        bx, by = p(s, 27.4 - i * 0.5)
        fang = Poly([(bx - 4.0, by - 1.4), (bx + 1.0, by + ht * K), (bx + 4.6, by + 0.6)])
        cel(d, fang, (246, 238, 214), sh=(1.8, 0.0), tone=BONE_SHADE, lw=1.2, line_color=BONE_INK,
            regions=[(Poly([(bx - 5, by - 2), (bx + 5, by - 2), (bx + 5, by + 2.6), (bx - 5, by + 2.6)]), HORN)])
    # the eye: a pit under the brow, the brow's shadow in its top, a light deep in it
    ex, ey = p(1.2, 49)
    eye = Ell(ex, ey, 9.6 * K, 10.6 * K)
    eye.draw(d, fill=SOCKET)
    clipped(d, eye, lambda L: Ell(ex + 4, ey + 5, 9.6 * K, 10.6 * K).draw(L, fill=(60, 50, 84)))
    clipped(d, eye, lambda L: Ell(ex + 1.5, ey + 2.5, 9.0 * K, 10.0 * K).draw(L, fill=SOCKET))
    Ell(ex + 0.8, ey + 1.6, 4.6 * K, 5.4 * K).draw(d, fill=SOUL_DEEP)
    Ell(ex + 0.2, ey + 0.6, 2.6 * K, 3.2 * K).draw(d, fill=SOUL)
    Ell(ex - 0.6, ey - 0.6, 1.0 * K, 1.3 * K).draw(d, fill=SOUL_PALE)
    eye.draw(d, fill=None, outline=BONE_INK, width=1.6)

    # the sword in its brow, snapped a third down, rust on it; a rag of red knotted at the hilt
    sx, sy = p(1.5, 61)
    tip = (sx + 9, sy + 6)
    grip = (sx - 15, sy - 30)

    def sword(L):
        stroke(L, [tip, grip], 5.4, STEEL)
        stroke(L, [(tip[0] - 1.2, tip[1] - 1.0), (grip[0] - 1.2, grip[1] - 1.0)], 1.6, lit(STEEL, 0.8))
        stroke(L, [(sx + 2, sy - 3), (sx - 5, sy - 12)], 3.0, RUST_IRON)
        cg = (grip[0] + 3.2, grip[1] + 6.4)
        stroke(L, [(cg[0] - 8, cg[1] - 4), (cg[0] + 8, cg[1] + 4)], 3.0, (150, 122, 70))
        stroke(L, [grip, (grip[0] - 4, grip[1] - 8)], 3.2, (90, 58, 46))
        Ell(grip[0] - 4.6, grip[1] - 9.2, 2.6, 2.6).draw(L, fill=(196, 160, 82))
    done(d, sword, rim=0, deep=0, lw=1.2, line=BONE_INK)
    # the bone cracked round the blade
    _crack(d, [(sx + 2, sy + 1), (sx + 8, sy + 8), (sx + 6, sy + 14), (sx + 12, sy + 20)], 1.0)
    _crack(d, [(sx - 2, sy + 2), (sx - 9, sy + 7), (sx - 8, sy + 13)], 0.9)
    cg = (grip[0] + 1, grip[1] + 3)

    def rag(L):
        cel(L, Poly([(cg[0] - 2, cg[1] - 2), (cg[0] + 3, cg[1] + 1), (cg[0] + 6, cg[1] + 14), (cg[0] + 2, cg[1] + 12),
                     (cg[0] + 1, cg[1] + 20), (cg[0] - 3, cg[1] + 9)]), CLOTH, sh=(1.4, 0.0), tone=shade(CLOTH, 0.8), line=False)
        L.line([(cg[0] - 2, cg[1] + 3), (cg[0] + 3, cg[1] + 4)], fill=(232, 196, 96), width=0.9)
    done(d, rag, rim=0, deep=0, lw=1.0, line=(70, 20, 34))

    # the near horn, over the cranium
    near = [p(0.5, 62, -0.3), p(-0.05, 82, -0.3), p(-0.75, 102, -0.3), p(-1.5, 124, -0.3)]
    done(d, lambda L: horn(L, near, (11.0 * K, 8.8 * K, 6.0 * K, 2.0 * K), HORN), rim=1.4, rim_k=0.8, deep=2.4, deep_k=0.7,
         lw=1.8, line=BONE_INK)
    # cracks across the cranium and down the snout
    cx, cy = p(1.6, 60)
    _crack(d, [(cx - 6, cy - 2), (cx - 1, cy + 3), (cx + 2, cy - 1), (cx + 7, cy + 6)])
    cx, cy = p(3.3, 41)
    _crack(d, [(cx - 8, cy - 3), (cx - 1, cy + 1), (cx + 3, cy - 2), (cx + 9, cy + 4)])
    # moss grown up the jaw from where it lies
    def moss(L):
        for (s, z0, r) in ((1.5, 12, 6), (1.95, 7, 7), (2.45, 3, 7.5), (2.95, 1.2, 7), (3.45, 0.5, 6.5), (3.9, 1.0, 5.5)):
            x, y = p(s, z0)
            Ell(x, y + 3, r * 1.5, r).draw(L, fill=MOSS_DARK)
            Ell(x - 1.5, y + 1.6, r * 1.1, r * 0.55).draw(L, fill=MOSS_LIT)
            Ell(x - 0.5, y + 3.4, r * 1.2, r * 0.6).draw(L, fill=MOSS_DARK)
    clipped(d, jaw, moss)

    # lit: its eye, and the back of its mouth
    glow_dot(g, ex + 0.8, ey + 1.6, 16 * K, SOUL, SOUL_PALE)
    mx, my = p(2.0, 24)
    glow_dot(g, mx, my, 20, SOUL_DEEP)
    glow_dot(g, mx + 6, my + 1, 9, SOUL)


WING_SKIN = (92, 72, 118)
WING_LIT = (132, 104, 156)
WING_DEEP = (60, 46, 84)


@landmark("wyrm_wing", size=(176, 200), anchor=(74, 182), cells=rect(2, 2))
def wyrm_wing(d, g, m):
    """The bones of one of the wyrm's wings, still raised: an arm out of the ground, and from its wrist three
    long fingers fanned across the sky, the wing's leather hanging between them in rags, veined, scalloped and torn
    through (redrawn in the sprite quality pass, 2026-12-11: the leather lit along its upper edges and dark in its
    folds, the bones finished as the ribs are, the arm sunk in a mound with moss on it)."""
    base = m.at(-0.5, -0.5)
    pool(d, base[0] + 4, base[1] + 3, 26, 11, 70)
    elbow = (base[0] - 12, base[1] - 58)
    wrist = (base[0] + 14, base[1] - 104)
    tips = ((wrist[0] + 82, wrist[1] + 22), (wrist[0] + 74, wrist[1] - 42), (wrist[0] + 30, wrist[1] - 76))

    def along(tip, t, bend=True):
        b = (wrist[0] + (tip[0] - wrist[0]) * 0.5 + 3, wrist[1] + (tip[1] - wrist[1]) * 0.5 - 7)
        u = 1 - t
        return (u * u * wrist[0] + 2 * u * t * b[0] + t * t * tip[0], u * u * wrist[1] + 2 * u * t * b[1] + t * t * tip[1])

    # the leather: between each two fingers a web out to near their tips, its trailing edge scalloped in toward the
    # wrist; a third torn web from the forearm to the lowest finger; holes through it
    def leather(L):
        webs = []
        for (a, b, reach, sag) in ((tips[0], tips[1], 0.9, 0.42), (tips[1], tips[2], 0.86, 0.46)):
            pa, pb = along(a, reach), along(b, reach)
            mid = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
            dip = (wrist[0] + (mid[0] - wrist[0]) * (1 - sag), wrist[1] + (mid[1] - wrist[1]) * (1 - sag))
            edge = bez(pa, (dip[0] * 0.6 + mid[0] * 0.4 + 4, dip[1] * 0.6 + mid[1] * 0.4 + 6), pb, 10)
            web = Poly([wrist] + [along(a, t) for t in (0.3, 0.6, reach)] + edge[1:-1] + [along(b, t) for t in (reach, 0.6, 0.3)])
            webs.append((web, pa, pb, dip))
        # the torn web under the lowest finger, hanging from the forearm
        fa = ((elbow[0] + wrist[0]) / 2 + 2, (elbow[1] + wrist[1]) / 2)
        p0 = along(tips[0], 0.55)
        torn = Poly([wrist, along(tips[0], 0.3), p0, (p0[0] - 6, p0[1] + 16), (p0[0] - 14, p0[1] + 10), (p0[0] - 20, p0[1] + 24),
                     (fa[0] + 10, fa[1] + 20), (fa[0] + 4, fa[1] + 6)])
        for (web, _, _, _) in webs:
            cel(L, web, WING_SKIN, sh=(3.0, 3.0), tone=WING_DEEP, hi=(2.0, 2.0), hi_tone=WING_LIT, line=False)
        cel(L, torn, WING_SKIN, sh=(3.0, 2.0), tone=WING_DEEP, hi=(1.6, 1.6), hi_tone=WING_LIT, line=False)
        # veins out from the wrist, and folds where it hangs slack
        for (web, pa, pb, dip) in webs:
            for f in (0.35, 0.65):
                q = (pa[0] + (pb[0] - pa[0]) * f, pa[1] + (pb[1] - pa[1]) * f)
                L.line([(wrist[0] + (q[0] - wrist[0]) * 0.15, wrist[1] + (q[1] - wrist[1]) * 0.15),
                        (wrist[0] + (q[0] - wrist[0]) * 0.55, wrist[1] + (q[1] - wrist[1]) * 0.55 + 3),
                        (wrist[0] + (q[0] - wrist[0]) * 0.78, wrist[1] + (q[1] - wrist[1]) * 0.78 + 2)], fill=WING_LIT, width=0.9)
        # holes torn in it, ragged
        for (hx, hy, r) in ((wrist[0] + 40, wrist[1] - 6, 5.5), (wrist[0] + 26, wrist[1] - 34, 4.5), (wrist[0] + 50, wrist[1] - 28, 3.0),
                            (p0[0] - 10, p0[1] + 12, 3.0)):
            Poly([(hx - r, hy), (hx - r * 0.3, hy - r * 0.8), (hx + r * 0.4, hy - r * 0.5), (hx + r, hy + r * 0.2), (hx + r * 0.2, hy + r * 0.9),
                  (hx - r * 0.6, hy + r * 0.6)]).draw(L, fill=(0, 0, 0, 0))
    done(d, leather, rim=1.2, rim_k=0.6, deep=1.6, deep_k=0.6, lw=1.5, line=(40, 28, 58))

    # the fingers, the far one first, each ending in a hooked claw
    for i, tip in enumerate(tips):
        pts = [along(tip, t) for t in (0, 0.17, 0.34, 0.5, 0.67, 0.84, 1.0)]
        col = BONE_MID if i else mix(BONE_MID, BONE_SHADE, 0.5)

        def finger(L, pts=pts, col=col, tip=tip, i=i):
            _limb_bone(L, pts, (4.6, 4.2, 3.8, 3.4, 2.8, 2.2, 1.6), col, groove=False)
            Ell(pts[3][0], pts[3][1], 4.2, 3.8).draw(L, fill=col)
            cel(L, Poly([(tip[0] - 2, tip[1] - 2), (tip[0] + 9, tip[1] + 3 - i * 4), (tip[0] - 1, tip[1] + 3)]), HORN, sh=(0, 1.0),
                tone=BONE_SHADE, line=False)
        done(d, finger, rim=0.7, rim_k=0.5, deep=1.0, deep_k=0.6, lw=1.4, line=BONE_INK)

    # the arm: two bones and their joints
    def arm(L):
        _limb_bone(L, [base, (base[0] - 4, base[1] - 28), elbow], (8.0, 6.2, 6.6), BONE_MID)
        _limb_bone(L, [elbow, ((elbow[0] + wrist[0]) / 2 - 3, (elbow[1] + wrist[1]) / 2), wrist], (6.2, 5.0, 5.6), BONE_MID)
        for (c, rx, ry) in ((elbow, 8.0, 7.0), (wrist, 7.0, 6.2)):
            cel(L, Ell(c[0], c[1], rx, ry), BONE_MID, sh=(2.0, 1.8), tone=BONE_SHADE, hi=(1.2, 1.0), hi_tone=BONE_LIT, line=False)
            L.line([(c[0] - rx * 0.5, c[1] + ry * 0.1), (c[0] + rx * 0.3, c[1] + ry * 0.6)], fill=BONE_SHADE, width=1.0)
    done(d, arm, rim=1.0, rim_k=0.6, deep=1.6, deep_k=0.7, lw=1.6, line=BONE_INK)
    _crack(d, [(base[0] - 6, base[1] - 36), (base[0] - 3, base[1] - 30), (base[0] - 6, base[1] - 24)], 0.9)

    # the earth heaped where it comes out of the ground, moss on it, a bone of the hand fallen by it
    def mound(L):
        blob(L, [Ell(base[0], base[1] + 1, 15, 7.5), Ell(base[0] - 7, base[1] + 2, 8, 5), Ell(base[0] + 8, base[1] + 2.5, 8, 4.5)],
             (110, 104, 96), sh=(2.4, 1.6), tone=(84, 78, 80), line=False)
        _bone(L, [(base[0], base[1] - 2), (base[0] - 2, base[1] - 16)], (8.0, 7.4), col=BONE_MID, lw=0, sh=(2.4, 1.2))
    done(d, mound, rim=0.8, rim_k=0.5, deep=1.0, deep_k=0.5, lw=1.4, line=(48, 40, 50))
    _moss(d, [(base[0] - 9, base[1] + 1.5, 5.5), (base[0] + 8, base[1] + 2, 4.5), (base[0] - 1, base[1] + 4, 4)])


# -- The Soul Well --------------------------------------------------------------------------------------

STONE_LIT = (184, 180, 206)
STONE_DEEP = (70, 66, 100)
LICHEN = (150, 176, 132)
CANDLE_WAX = (236, 226, 200)


def _candle_lit(d, g, x, y, h, w=1.6):
    """A candle stub standing at (x, y), `h` tall, its flame painted and lit on the glow."""
    cel(d, Poly([(x - w, y - h), (x + w, y - h), (x + w, y + 0.5), (x - w, y + 0.5)]), CANDLE_WAX, sh=(w * 0.6, 0.0), lw=0.7,
        line_color=(110, 90, 80))
    Poly([(x, y - h - 5.2), (x + 1.7, y - h - 1.6), (x, y - h + 0.3), (x - 1.7, y - h - 1.6)]).draw(d, fill=(255, 190, 90))
    Ell(x, y - h - 1.6, 0.7, 1.2).draw(d, fill=(255, 246, 214))
    if g is not None:
        glow_dot(g, x, y - h - 2.4, 7, (255, 170, 80))
        Ell(x, y - h - 1.8, 1.3, 2.0).draw(g, fill=(255, 220, 150, 255))


def _skull_small(d, x, y, k=1.0):
    """A man's skull on the ground at (x, y), looking at us: an offering left at a stone."""
    def lay(L):
        cel(L, Ell(x, y - 4.6 * k, 4.4 * k, 4.0 * k), BONE_MID, sh=(1.4 * k, 1.0 * k), tone=BONE_SHADE, line=False)
        cel(L, Poly([(x - 2.8 * k, y - 2.4 * k), (x + 2.8 * k, y - 2.4 * k), (x + 2.2 * k, y), (x - 2.2 * k, y)]), BONE_MID,
            sh=(1.0 * k, 0), tone=BONE_SHADE, line=False)
        for sx in (-1, 1):
            Ell(x + sx * 1.7 * k, y - 4.2 * k, 1.3 * k, 1.5 * k).draw(L, fill=SOCKET)
        Poly([(x, y - 3.0 * k), (x - 0.6 * k, y - 2.0 * k), (x + 0.6 * k, y - 2.0 * k)]).draw(L, fill=SOCKET)
    done(d, lay, rim=0.5, rim_k=0.5, deep=0, lw=0.9, line=BONE_INK)


def _monolith(d, g, m, lean, broken, seed):
    """A monolith of the graveyard's stone on a footing two cells square: four-sided, tapering, runes down its
    two faces that light, leaning `lean` units to the right at its top. Redrawn (the sprite quality pass, 2026-12-11):
    its lit face and its shaded one finished as one stone, a bevel of moonlight down its near edge, the runes cut deep
    (a groove, its lower lip lit, the soul's light in it), chips out of its edges, a crack, lichen on its lit face, moss
    round its foot, and an offering left at it by whoever comes to the well (a skull and a candle)."""
    cx, cy = -0.5, -0.5
    top_z = 104.0 if broken else 128.0

    def q(dx, dy, z):
        # the shaft leans from its plinth up; the plinth stands as it was set
        x, y = m.at(cx + dx, cy + dy, z)
        return (x + lean * max(0.0, z - 15.0) / 113.0, y)

    bx_, by_ = m.at(cx, cy)
    pool(d, bx_ + 5, by_ + 3, 36, 16, 74)
    b, t = 0.82, 0.5 if not broken else 0.57
    P = 15.0          # the plinth's height; the shaft stands on it, a step in from its edge
    b1 = 0.68

    def wid(z):
        return b1 - (b1 - t) * (z - P) / (top_z - P)
    left = Poly([q(-b1, b1, P), q(b1, b1, P), q(t, t, top_z), q(-t, t, top_z)])
    right = Poly([q(b1, b1, P), q(b1, -b1, P), q(t, -t, top_z), q(t, t, top_z)])
    if broken:
        # snapped off: each face's top torn into teeth, the break's face pale and fresh over them
        lt = [(-t, t, top_z + 2), (-t * 0.45, t, top_z + 10), (0.0, t, top_z + 4), (t * 0.55, t, top_z + 12), (t, t, top_z + 7)]
        rt = [(t, t, top_z + 7), (t, t * 0.35, top_z + 13), (t, -t * 0.2, top_z + 6), (t, -t, top_z + 10)]
        back = [(t * 0.1, -t, top_z + 16), (-t, -t, top_z + 6)]
        cap = [(Poly([q(-t, t, top_z)] + [q(*v) for v in lt] + [q(t, t, top_z)]), STONE),
               (Poly([q(t, t, top_z)] + [q(*v) for v in rt] + [q(t, -t, top_z)]), STONE_DARK)]
        crown = Poly([q(*v) for v in lt + rt[1:] + back])
    else:
        apex = q(0, 0, top_z + 22)
        cap = [(Poly([q(-t, t, top_z), q(t, t, top_z), apex]), lit(STONE, 0.5)), (Poly([q(t, t, top_z), q(t, -t, top_z), apex]), STONE_DARK)]

    def plinth(L):
        lf = Poly([q(-b, b, 0), q(b, b, 0), q(b, b, P - 3), q(-b, b, P - 3)])
        rf = Poly([q(b, b, 0), q(b, -b, 0), q(b, -b, P - 3), q(b, b, P - 3)])
        tp = Poly([q(-b, b, P - 3), q(b, b, P - 3), q(b, -b, P - 3), q(-b1, -b1, P), q(-b1, b1, P)])
        lf.draw(L, fill=shade(STONE, 0.35))
        rf.draw(L, fill=STONE_DEEP)
        tp.draw(L, fill=STONE_LIT)
        # its chamfer up to the shaft
        Poly([q(-b, b, P - 3), q(b, b, P - 3), q(b1, b1, P), q(-b1, b1, P)]).draw(L, fill=mix(STONE, STONE_LIT, 0.5))
        Poly([q(b, b, P - 3), q(b, -b, P - 3), q(b1, -b1, P), q(b1, b1, P)]).draw(L, fill=STONE_DARK)
        L.line([q(-b, b, P - 3), q(b, b, P - 3), q(b, -b, P - 3)], fill=STONE_LIT, width=1.0)
        L.line([q(b, b, 0), q(b, b, P - 3)], fill=mix(STONE, STONE_LIT, 0.5), width=1.2)
        # damp up its foot
        Poly([q(-b, b, 0), q(b, b, 0), q(b, b, 4), q(-b, b, 3)]).draw(L, fill=shade(STONE, 0.8))
    done(d, plinth, rim=0.8, rim_k=0.5, deep=1.0, deep_k=0.6, lw=1.5, line=mix(ink(STONE), STONE_DEEP, 0.4))

    def stone(L):
        left.draw(L, fill=STONE)
        right.draw(L, fill=STONE_DARK)
        for (pl, col) in cap:
            pl.draw(L, fill=col)
        if broken:
            cel(L, crown, mix(STONE_LIT, (236, 232, 244), 0.4), sh=(2.4, 1.2), tone=STONE_LIT, line=False)
            L.line([q(-t * 0.3, 0.1, top_z + 9), q(t * 0.2, -0.05, top_z + 10), q(t * 0.5, -t * 0.4, top_z + 12)], fill=STONE, width=0.9)
        # the near edge between the faces bevelled, catching the moon; the left face lit along its left edge
        L.line([q(b1, b1, P), q(t, t, top_z)], fill=STONE_LIT, width=2.2)
        L.line([(x + 1.6, y) for (x, y) in (q(-b1, b1, P), q(-t, t, top_z))], fill=mix(STONE, STONE_LIT, 0.6), width=2.0)
        # the right face's foot in its own shadow, a crack down the lit face
        clipped(L, right, lambda Q: Poly([q(b1, b1, P), q(b1, -b1, P), q(b1, -b1, P + 10), q(b1, b1, P + 14)]).draw(Q, fill=STONE_DEEP))
        z0 = 92 if not broken else 78
        c0 = q(-0.1, wid(z0), z0)
        L.line([c0, (c0[0] + 3, c0[1] + 7), (c0[0] + 0.5, c0[1] + 12), (c0[0] + 4, c0[1] + 19)], fill=STONE_DEEP, width=1.0)
        L.line([(c0[0] + 0.6, c0[1] + 1.2), (c0[0] + 3.6, c0[1] + 8.2)], fill=STONE_LIT, width=0.6)
        # lichen in rosettes on the lit face
        for (u, zz, r) in ((-0.35, 58 + seed * 7, 3.2), (0.25, 26 + seed * 3, 2.6), (-0.4, 100 - seed * 10, 2.2)):
            if zz < top_z - 6:
                lx, ly = q(u, wid(zz), zz)
                Ell(lx, ly, r, r * 0.8).draw(L, fill=LICHEN)
                Ell(lx - 0.6, ly - 0.5, r * 0.5, r * 0.4).draw(L, fill=lit(LICHEN, 0.6))
    done(d, stone, rim=1.0, rim_k=0.6, deep=1.4, deep_k=0.6, lw=1.6, line=mix(ink(STONE), STONE_DEEP, 0.4))

    # its runes: cut into the two faces (a dark groove with its lower lip lit, the soul's teal in it), lit on the glow
    k = ink(STONE)
    runes = []
    for face, (ux, uy) in (("l", (1, 0)), ("r", (0, -1))):
        for i in range(4 if not broken else 3):
            z = 32.0 + i * 22.0
            w = 0.3 - i * 0.03
            c = (0.0, wid(z)) if face == "l" else (wid(z), 0.0)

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
            runes += [(face, st) for st in strokes]
    for face, st in runes:
        d.line([(x + 0.5, y + 0.9) for (x, y) in st], fill=STONE_LIT if face == "l" else STONE, width=1.2)
        d.line(st, fill=mix(k, SOUL_DEEP, 0.2), width=2.2)
        d.line(st, fill=mix(SOUL_DEEP, SOUL, 0.35), width=0.9)
        g.line(st, fill=SOUL + (255,), width=2.0)
        for (x, y) in st[:1]:
            glow_dot(g, x, y, 3.2, SOUL)

    # moss round its foot; the offering: a skull with a candle stub on it, at its lit corner
    fx, fy = q(-0.05, b + 0.05, 0)
    _moss(d, [(fx - 9, fy - 1.5, 4.2), (fx - 2, fy + 0.5, 4.2), (fx + 9, fy + 0.5, 4), (fx + 18, fy - 3.5, 4.5)])
    sx, sy = q(-0.45, b - 0.06, 0)
    _skull_small(d, sx, sy + 1, 0.9)
    _candle_lit(d, g, sx + 5.5, sy + 2.5, 4.5, 1.3)
    if broken:
        # the top that broke off, lying at its foot
        px, py = q(0.55, b - 0.1, 0)

        def piece(L):
            cel(L, Poly([(px - 7, py), (px - 5, py - 7), (px + 4, py - 8), (px + 8, py - 2), (px + 5, py + 2)]), STONE, sh=(2.4, 0.0),
                tone=STONE_DARK, hi=(1.0, 1.0), hi_tone=STONE_LIT, line=False)
        done(d, piece, rim=0.6, rim_k=0.5, deep=0, lw=1.3, line=mix(ink(STONE), STONE_DEEP, 0.4))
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
    # the wall: a ring of old stones, its far side seen over its near (redrawn in the sprite quality pass, 2026-12-11:
    # each stone lit by which way it faces, its top a lit rim, skulls set in it, candles left on it, moss at its foot)
    R, H = 1.36, 17.0
    tx, ty = m.at(-1, -1, H)
    rx, ry = R * HW * 1.414, R * HH * 1.414
    rx_w, ry_w = (R - 0.012) * HW * 1.414, (R - 0.012) * HH * 1.414

    def wall(L):
        rx, ry = rx_w, ry_w
        drum(L, m, -1, -1, R - 0.012, 0, H, STONE, top=lit(STONE, 0.45), lw=0)
        # each stone of the near half: a face toned by which way it looks (the light from the upper left), a joint each
        # side, its top edge a little rough
        n = 9
        for i in range(n):
            a0, a1 = 180.0 * i / n, 180.0 * (i + 1) / n
            am = math.radians((a0 + a1) / 2)
            k = math.cos(am)          # 1 at the right (in shade), -1 at the left (lit)
            col = STONE_LIT if k < -0.55 else (STONE if k < 0.25 else (STONE_DARK if k < 0.75 else STONE_DEEP))
            h = H - (1.5 if i % 2 else 0.0)
            face = Poly(arc_pts(cx, cy, rx, ry, a0, a1, 4) + arc_pts(cx, cy - h, rx, ry, a1, a0, 4))
            face.draw(L, fill=col)
            L.line(arc_pts(cx, cy - h + 0.8, rx, ry, a0 + 2, a1 - 2, 4), fill=mix(col, STONE_LIT, 0.6), width=1.0)
            x = cx + rx * math.cos(math.radians(a1))
            y = cy + ry * math.sin(math.radians(a1))
            if i < n - 1:
                L.line([(x, y - 0.5), (x, y - H + 1.5)], fill=STONE_DEEP, width=1.0)
        L.line(arc_pts(cx, cy - 2.5, rx - 1.6, ry - 0.4, 6, 174, 16), fill=shade(STONE, 0.8), width=3.0)
    done(d, wall, rim=1.0, rim_k=0.5, deep=1.4, deep_k=0.6, lw=1.6, line=mix(ink(STONE), STONE_DEEP, 0.4))
    # the rim's top: a lit ring of capstones
    rim_top = Poly(arc_pts(tx, ty, rx - 0.6, ry - 0.3, 0, 360, 28)[:-1])

    def top(L):
        rim_top.draw(L, fill=lit(STONE, 0.6))
        Ell(tx, ty, rx * 0.74, ry * 0.74).draw(L, fill=STONE_DARK)
        for i in range(12):
            a = math.radians(i * 30 + 8)
            L.line([(tx + rx * 0.76 * math.cos(a), ty + ry * 0.76 * math.sin(a)), (tx + rx * math.cos(a), ty + ry * math.sin(a))],
                   fill=STONE, width=0.8)
    done(d, top, rim=0, deep=0, lw=1.2, line=mix(ink(STONE), STONE_DEEP, 0.4))
    # the pit inside it: the far wall of its throat lit by the fire, its near wall in the dark
    Ell(tx, ty, rx * 0.7, ry * 0.7).draw(d, fill=SOCKET)
    Poly(arc_pts(tx, ty, rx * 0.7, ry * 0.7, 180, 360, 12) + arc_pts(tx, ty + 3, rx * 0.62, ry * 0.5, 360, 180, 12)).draw(d, fill=(40, 96, 104))
    Ell(tx, ty + 1.5, rx * 0.56, ry * 0.5).draw(d, fill=SOUL_DEEP)
    Ell(tx, ty + 2.0, rx * 0.4, ry * 0.36).draw(d, fill=mix(SOUL_DEEP, SOUL, 0.55))
    Ell(tx, ty + 2.2, rx * 0.2, ry * 0.18).draw(d, fill=SOUL_PALE)
    # skulls set in the wall's face, looking out
    for a in (62.0, 118.0, 92.0):
        ar = math.radians(a)
        sx, sy = cx + rx * math.cos(ar) * 0.98, cy + ry * math.sin(ar) * 0.98 - H * 0.42
        k = 1.05 if a == 92.0 else 0.85

        def skull(L, sx=sx, sy=sy, k=k):
            cel(L, Ell(sx, sy - 1.2 * k, 4.4 * k, 4.0 * k), BONE_MID, sh=(1.4 * k, 1.0 * k), tone=BONE_SHADE, line=False)
            cel(L, Poly([(sx - 2.6 * k, sy + 1.4 * k), (sx + 2.6 * k, sy + 1.4 * k), (sx + 2.0 * k, sy + 4.0 * k), (sx - 2.0 * k, sy + 4.0 * k)]),
                BONE_MID, sh=(0.8 * k, 0), tone=BONE_SHADE, line=False)
            for e in (-1, 1):
                Ell(sx + e * 1.7 * k, sy - 0.8 * k, 1.3 * k, 1.5 * k).draw(L, fill=SOCKET)
            Poly([(sx, sy + 0.4 * k), (sx - 0.6 * k, sy + 1.6 * k), (sx + 0.6 * k, sy + 1.6 * k)]).draw(L, fill=SOCKET)
        done(d, skull, rim=0.5, rim_k=0.5, deep=0, lw=0.9, line=BONE_INK)
        if g is not None:
            for e in (-1, 1):
                Ell(sx + e * 1.7 * k, sy - 0.8 * k, 0.9 * k, 1.0 * k).draw(g, fill=SOUL + (200,))
    # four claws of stone on its rim, turned in over the pit
    for a in (205, 250, 300, 345, 30, 150):
        ar = math.radians(a)
        bx, by = tx + rx * 0.93 * math.cos(ar), ty + ry * 0.93 * math.sin(ar)
        tipx, tipy = tx + rx * 0.5 * math.cos(ar), ty + ry * 0.5 * math.sin(ar) - 20
        col = STONE if 180 < a < 360 else lit(STONE, 0.3)

        def claw(L, bx=bx, by=by, tipx=tipx, tipy=tipy, col=col):
            pts = [(bx - 4.5, by), (bx - 1.5, by - 13), (tipx, tipy), (bx + 3.0, by - 11), (bx + 4.5, by + 1)]
            cel(L, Poly(pts), col, sh=(1.8, 0.0), tone=STONE_DARK, hi=(0.9, 0.0), hi_tone=STONE_LIT, line=False)
            L.line([(bx - 3.5, by - 5), (bx + 3.5, by - 4)], fill=STONE_DARK, width=0.8)
        done(d, claw, rim=0, deep=0, lw=1.3, line=mix(ink(STONE), STONE_DEEP, 0.4))
    # candles left burning on the rim's near capstones, moss at the wall's foot
    for (a, h) in ((128, 5.5), (136, 4.0), (52, 4.5)):
        ar = math.radians(a)
        _candle_lit(d, g, tx + rx * 0.86 * math.cos(ar), ty + ry * 0.86 * math.sin(ar) + 0.5, h, 1.2)
    _moss(d, [(cx + rx * 0.95 * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) + 0.5, r)
              for (a, r) in ((150, 4.0), (128, 5.0), (104, 4.0), (70, 5.0), (40, 4.5), (18, 3.6))])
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
