"""The Arcanum's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Arcanum is a
mages' country broken into shards over the aether: what stands in it is what its mages left out, and what their magic
keeps going without them.

- **The waystone**, in the rune fields: a standing stone afloat over its socket, bobbing, its runes lit, three pebbles
  going round it (four frames).
- **The scribe's desk**, in the library's ruins: a writing desk left out among the ruins, a quill writing in the open book
  on it by itself (four frames), the candle burning, the scholar's spectacles left on a pile of books.
- **The geode**, in the crystal gardens: a boulder split open as tall as a man, its inside grown with violet and cyan
  crystal and lit, a gardener's trowel left in the bed by it (its glow and the motes off it).
- **The still**, in the alembic marsh: a copper pot over a fire, a glass globe over it bubbling (four frames), its coil
  dripping green into a flask, steam off it.
- **The stargazer's dome**, on the observatory heights: a little round observatory of stone under a copper dome, its
  shutter open and its telescope nodding at the sky (four frames), a star for a vane.
- **The flying carpet**, anywhere: a carpet hovering over the ground with a ripple running along it (four frames), a
  cushion and a teapot on it, its tassels hanging."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, bez, blob, box, cel, clipped, curio, done, drum,  # noqa: F401
                                glow_dot, ink, lathe, light_mass, lit, mask_of, mix, over, pool, rect, shade, stroke, HW, HH)
from landmarks_arcanum import (CANDLE, CYAN, CYAN_DEEP, CYAN_PALE, FLAME, GILT, GILT_DEEP, GILT_LIT, INK_BLACK, PAGE,  # noqa: F401
                               PAGE_SHADE, SPINES, STONE, STONE_DEEP, STONE_INK, STONE_LIT, STONE_SHADE, VIOLET, VIOLET_DEEP,
                               WHITE_HOT, WOOD, WOOD_DEEP, WOOD_LIT, WOOD_SHADE, _h, _page, _rot)

CLEAR = (0, 0, 0, 0)
RUNE_ROCK = (122, 114, 152)        # the rune stones' grey violet (generate_tiles: RUNE_ROCK)
RUNE_ROCK_LIT = (164, 156, 194)
RUNE_ROCK_SHADE = (84, 76, 116)
RUNE_INK = (48, 40, 76)
MOSS = (112, 150, 110)
COPPER = (206, 118, 66)
COPPER_LIT = (244, 176, 116)
COPPER_SHADE = (140, 72, 50)
COPPER_DEEP = (86, 42, 36)
VERDIGRIS = (96, 184, 160)
BRICK = (150, 96, 84)
GLASS = (206, 236, 240)
BREW = (150, 236, 120)
BREW_DEEP = (70, 160, 80)
FIRE = (255, 150, 50)
FIRE_HOT = (255, 226, 120)
CRYSTAL_V = (176, 120, 250)
CRYSTAL_V_LIT = (226, 196, 255)
CRYSTAL_V_DEEP = (100, 60, 180)
CRYSTAL_C = (120, 224, 250)
CRYSTAL_C_LIT = (214, 250, 255)
ROCK = (132, 124, 150)
ROCK_LIT = (172, 166, 190)
ROCK_SHADE = (90, 82, 112)
CARPET = (150, 46, 86)
CARPET_LIT = (196, 78, 116)
CARPET_DEEP = (90, 26, 60)
CARPET_FIELD = (64, 52, 140)
TEAPOT = (236, 236, 246)


def _rune(d, x, y, s, k, col, w=1.2):
    """One of the runes cut in the Arcanum's stones, the `k`th of five, `s` tall, at (x, y): shapes, never letters (a
    triangle with a stroke through it, a crescent, a ring round a dot, a bolt, three dots under a bar)."""
    k = k % 5
    if k == 0:
        d.line([(x, y - s * 0.5), (x + s * 0.42, y + s * 0.35), (x - s * 0.42, y + s * 0.35), (x, y - s * 0.5)], fill=col, width=w)
        d.line([(x, y - s * 0.1), (x, y + s * 0.6)], fill=col, width=w)
    elif k == 1:
        d.line(arc_pts(x, y, s * 0.45, s * 0.5, 60, 300, 10), fill=col, width=w)
        d.line(arc_pts(x + s * 0.18, y, s * 0.3, s * 0.36, 80, 280, 8), fill=col, width=w)
    elif k == 2:
        Poly(arc_pts(x, y, s * 0.42, s * 0.42, 0, 360, 12)[:-1]).draw(d, fill=None, outline=col, width=max(1, int(round(w))))
        Ell(x, y, s * 0.12, s * 0.12).draw(d, fill=col)
    elif k == 3:
        d.line([(x - s * 0.3, y - s * 0.5), (x + s * 0.2, y - s * 0.1), (x - s * 0.2, y + s * 0.1), (x + s * 0.3, y + s * 0.5)], fill=col, width=w)
    else:
        d.line([(x - s * 0.4, y - s * 0.35), (x + s * 0.4, y - s * 0.35)], fill=col, width=w)
        for u in (-0.3, 0.0, 0.3):
            Ell(x + s * u, y + s * (0.1 if u else 0.35), s * 0.1, s * 0.1).draw(d, fill=col)


# -- The waystone ------------------------------------------------------------------------------------------------

@curio("arcanum_waystone", size=(84, 150), anchor=(42, 136), cells=rect(1, 1), lands=("runes",), many=5, frames=4, fps=3,
       lights=[dict(x=0, y=-4, w=80, rgb=(0.45, 0.9, 1.0), a=0.32, mode="pulse")],
       emit=[dict(x=0, y=-70, sx=10, sy=20, kind="motes", rate=1.5, rgb=(0.7, 0.95, 1.0))])
def arcanum_waystone(d, g, m):
    """A standing stone of the rune fields that has come up out of its socket and hangs over it, bobbing: grey violet
    rock, moss on its shoulder, its runes lit cyan down its face; a ring of small stones round the socket, three pebbles
    going round it; the light under it on the socket."""
    x, y = m.at(0, 0)
    bob = 3.0 * math.sin(2 * math.pi * m.phase)
    lift = 16 + bob
    pool(d, x + 2, y + 1, 16 - bob * 0.8, 7 - bob * 0.3, 80)
    # the socket: a round stone set in the ground, its hole lit, small stones round it
    for k in range(6):
        a = math.radians(30 + k * 60)
        px, py = x + 14 * math.cos(a), y + 6 * math.sin(a)
        cel(d, Ell(px, py - 2, 3.4, 2.6), RUNE_ROCK, sh=(1.2, 0.8), tone=RUNE_ROCK_SHADE, lw=0.9, line_color=RUNE_INK)
    cel(d, Poly(arc_pts(x, y, 10, 5, 0, 180, 10) + arc_pts(x, y - 4, 10, 5, 180, 360, 10)), RUNE_ROCK, sh=(3.0, 0.0),
        tone=RUNE_ROCK_SHADE, lw=1.0, line_color=RUNE_INK)
    Ell(x, y - 4, 10, 5).draw(d, fill=RUNE_ROCK_LIT, outline=RUNE_INK, width=1)
    Ell(x, y - 4, 6, 3).draw(d, fill=(40, 120, 170))
    Ell(x, y - 4, 4, 2).draw(d, fill=CYAN_PALE)
    # the light holding it up: a soft column from the socket to its foot
    over(d, Poly([(x - 5, y - 4), (x + 5, y - 4), (x + 7, y - lift - 2), (x - 7, y - lift - 2)]), CYAN + (70,))
    # the stone: a tall slab, rounded at its top, broader at its shoulders
    bx, by = x, y - lift
    slab = Poly([(bx - 9, by), (bx + 9, by), (bx + 11, by - 30), (bx + 9, by - 54), (bx + 3, by - 64), (bx - 5, by - 62), (bx - 11, by - 46),
                 (bx - 12, by - 22)])

    def stone(L):
        slab.draw(L, fill=RUNE_ROCK)
        # its side, the thickness of it, toward the right
        Poly([(bx + 9, by), (bx + 14, by - 3), (bx + 16, by - 32), (bx + 13, by - 55), (bx + 9, by - 54), (bx + 11, by - 30)]).draw(
            L, fill=RUNE_ROCK_SHADE)
        # moss on its shoulder, its runes cut down its face
        blob(L, [Ell(bx - 6, by - 56, 6, 3.4), Ell(bx - 9, by - 50, 3.6, 3.0)], MOSS, sh=(0.0, 1.2), lw=0.8)
        for k in range(4):
            _rune(L, bx - 1, by - 12 - k * 12, 8, k + 1, (40, 120, 170), w=2.4)
            _rune(L, bx - 1, by - 12 - k * 12, 8, k + 1, CYAN_PALE, w=1.2)
        M = L.sub()
        slab.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (6.0, 0.0), (2.0, 0.0), shade_rgb=(200, 194, 226), core_rgb=None, reflect_rgb=(30, 70, 100), lit_rgb=(50, 46, 36))
    done(d, stone, rim=0, deep=0, lw=1.4, line=RUNE_INK)
    # three pebbles going round it, a third of a turn over the frames
    for k in range(3):
        a = 2 * math.pi * (m.phase / 3.0 + k / 3.0)
        px, py = bx + 22 * math.cos(a), by - 34 + 8 * math.sin(a)
        cel(d, Ell(px, py, 3.2, 2.6), RUNE_ROCK_LIT, sh=(1.0, 0.8), tone=RUNE_ROCK, lw=0.9, line_color=RUNE_INK)
        Ell(px - 0.6, py - 0.6, 0.9, 0.7).draw(d, fill=CYAN_PALE)


# -- The scribe's desk -------------------------------------------------------------------------------------------

@curio("arcanum_scribe", size=(110, 116), anchor=(66, 100), cells=rect(2, 1), lands=("library",), many=5, frames=4, fps=4,
       lights=[dict(x=-14, y=-4, w=80, rgb=(1.0, 0.78, 0.45), a=0.32, mode="flicker")],
       emit=[dict(x=-26, y=-74, sx=6, sy=4, kind="petals", rate=0.5, rgb=(0.96, 0.93, 0.85))])
def arcanum_scribe(d, g, m):
    """A scribe's writing desk left out among the library's ruins: an open book on it and a quill writing in it by itself,
    to and fro along its line (four frames), the ink pot beside it, a candle burning low in a dish; a pile of books on the
    desk's end with the scholar's spectacles left on top, a page blowing off."""
    x, y = m.at(-0.5, 0)
    pool(d, x + 3, y + 2, 30, 9, 80)
    zt = 34.0

    def desk(L):
        tp, lf, rf = box(L, m, -1.42, -0.36, 0.42, 0.36, zt - 4, zt, WOOD, top=WOOD_LIT, right=WOOD_SHADE, line=False)
        for (u, v) in ((-1.3, 0.26), (0.3, 0.26), (0.3, -0.26)):
            px, py = m.at(u, v, 0)
            stroke(L, [(px, py), (px, py - zt + 4)], 3.6, WOOD_SHADE)
            stroke(L, [(px - 0.6, py), (px - 0.6, py - zt + 4)], 1.4, WOOD)
        # a drawer under its top
        Poly([m.at(-1.0, 0.36, zt - 4), m.at(-0.2, 0.36, zt - 4), m.at(-0.2, 0.36, zt - 11), m.at(-1.0, 0.36, zt - 11)]).draw(L, fill=WOOD)
        Ell(*m.at(-0.6, 0.36, zt - 7.5), 1.2, 1.2).draw(L, fill=GILT)
        band(L, mask_of(L, [rf]), (0.9, 0.5), 3.0, WOOD_DEEP + (255,))
    done(d, desk, rim=1.0, rim_k=1.0, deep=1.4, deep_k=0.8, lw=1.3, line=WOOD_DEEP)
    # the book open on it, lines of writing on its pages
    bx, by = m.at(-0.4, 0.05, zt)
    for sd in (-1, 1):
        leaf = Poly([(bx, by + 2), (bx + sd * 15, by - 2 + sd * 3), (bx + sd * 15, by - 11 + sd * 3), (bx, by - 7)])
        cel(d, leaf, PAGE, sh=(sd * 2.0, 0.0), tone=PAGE_SHADE, lw=0.9, line_color=mix(INK_BLACK, PAGE, 0.45))
        for k in range(3):
            yy = by - 5 + k * 2.4
            d.line([(bx + sd * 3, yy + sd * 0.6), (bx + sd * 12, yy + sd * 2.6)], fill=mix(INK_BLACK, PAGE, 0.35), width=0.6)
    d.line([(bx, by + 2), (bx, by - 7)], fill=PAGE_SHADE, width=0.9)
    # the quill, writing along the right page's last line and back (a triangle over the frames)
    t = 1.0 - abs(2.0 * m.phase - 1.0)
    qx, qy = bx + 3 + 9 * t, by + 1.4 + 2.0 * t
    d.line([(qx, qy), (qx + 6, qy - 16), (qx + 9, qy - 24)], fill=(236, 232, 222), width=1.4)
    Poly([(qx + 3, qy - 8), (qx + 9, qy - 24), (qx + 11, qy - 12)]).draw(d, fill=(222, 216, 238), outline=(120, 110, 150), width=0.6)
    d.line([(bx + 3, by + 1.8), (qx, qy)], fill=INK_BLACK, width=0.7)
    # the ink pot, the candle in its dish (its flame a little different each frame)
    px, py = m.at(0.15, -0.15, zt)
    cel(d, Ell(px, py - 3, 3.6, 4.0), (40, 40, 70), sh=(1.2, 0.8), lw=0.9)
    Ell(px, py - 6.6, 2.0, 0.9).draw(d, fill=(20, 20, 40))
    cx_, cy_ = m.at(-1.15, -0.1, zt)
    Ell(cx_, cy_, 5.0, 2.2).draw(d, fill=GILT, outline=GILT_DEEP, width=0.8)
    cel(d, RRect(cx_ - 2.2, cy_ - 11, cx_ + 2.2, cy_ - 1, 1.0), CANDLE, sh=(1.0, 0.0), tone=shade(CANDLE, 0.6), lw=0.8)
    fh = 7.0 + (1.4, -0.6, 0.8, -1.0)[m.frame % 4]
    lean = (0.6, -0.4, 0.2, -0.8)[m.frame % 4]
    over(d, Ell(cx_, cy_ - 13, 7, 7), (255, 210, 120, 50))
    Poly([(cx_ + lean, cy_ - 11 - fh), (cx_ + 2.2, cy_ - 13), (cx_, cy_ - 11), (cx_ - 2.2, cy_ - 13)]).draw(d, fill=FLAME, outline=(200, 120, 40), width=0.5)
    Ell(cx_, cy_ - 13, 0.9, 1.6).draw(d, fill=(255, 250, 220))
    # a pile of books on the desk's far end, the spectacles on top
    for k in range(4):
        sx_, sy_ = m.at(-1.1, -0.2, zt + 2 + k * 4.2)
        col = SPINES[(k * 3 + 1) % len(SPINES)]
        body = Poly([(sx_ - 9 + k, sy_ - 2), (sx_ + 7 + k, sy_ - 2), (sx_ + 7 + k, sy_ + 2), (sx_ - 9 + k, sy_ + 2)])
        cel(d, body, col, sh=(0.0, 1.0), tone=shade(col, 0.9), lw=0.8)
        d.line([(sx_ - 8 + k, sy_ - 2.6), (sx_ + 6 + k, sy_ - 2.6)], fill=PAGE, width=0.9)
    gx, gy = m.at(-1.1, -0.2, zt + 20)
    for sd in (-1, 1):
        Ell(gx + sd * 3.6, gy, 2.8, 2.2).draw(d, fill=(200, 230, 240), outline=GILT_DEEP, width=1)
    d.line([(gx - 0.8, gy), (gx + 0.8, gy)], fill=GILT_DEEP, width=0.8)
    _page(d, *m.at(0.2, -0.6, zt + 26), 3.4, 30)


# -- The geode ---------------------------------------------------------------------------------------------------

@curio("arcanum_geode", size=(116, 120), anchor=(58, 104), cells=rect(2, 2), lands=("crystals",), many=5,
       glow=dict(period=3200, lo=0.4, hi=1.0),
       lights=[dict(x=-6, y=-6, w=100, rgb=(0.7, 0.55, 1.0), a=0.35, mode="pulse")],
       emit=[dict(x=-4, y=-44, sx=14, sy=10, kind="motes", rate=1.5, rgb=(0.82, 0.7, 1.0))])
def arcanum_geode(d, g, m):
    """A boulder of the gardens split open as tall as a man, its two halves fallen apart and their insides grown with
    violet and cyan crystal, lit from within; crystals come up round its foot, and the gardener's trowel left in the bed
    beside it."""
    x, y = m.at(-0.5, -0.5)
    pool(d, x + 4, y + 3, 44, 18, 80)
    # the back half: its rough rock outside, the hollow of crystal facing us
    back = Poly([(x - 30, y + 2), (x - 34, y - 26), (x - 22, y - 54), (x + 2, y - 66), (x + 22, y - 56), (x + 30, y - 30), (x + 26, y + 2)])
    hollow = Poly([(x - 22, y - 4), (x - 24, y - 26), (x - 14, y - 46), (x + 2, y - 54), (x + 16, y - 46), (x + 20, y - 26), (x + 16, y - 4)])

    def rock(L):
        back.draw(L, fill=ROCK)
        hollow.draw(L, fill=CRYSTAL_V_DEEP)

        def inside(C):
            for k in range(16):
                a = math.radians(200 + 140 * _h(k, 1))
                r0 = 8 + 18 * _h(k, 2)
                px, py = x - 2 + r0 * math.cos(a) * 0.9, y - 26 + r0 * math.sin(a) * 1.1
                ln = 8 + 8 * _h(k, 3)
                col, col_lit = (CRYSTAL_C, CRYSTAL_C_LIT) if k % 3 == 0 else (CRYSTAL_V, CRYSTAL_V_LIT)
                tip = (px + ln * math.cos(a + math.pi), py + ln * math.sin(a + math.pi))
                w = 3.4
                ang = a + math.pi / 2
                pts = [(px + w * math.cos(ang), py + w * math.sin(ang)), tip, (px - w * math.cos(ang), py - w * math.sin(ang))]
                Poly(pts).draw(C, fill=col, outline=shade(col, 1.0), width=1)
                C.line([pts[0], tip], fill=col_lit, width=1.0)
        clipped(L, hollow, inside)
        M = L.sub()
        back.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (8.0, 0.0), (2.0, 0.0), shade_rgb=(200, 194, 226), core_rgb=None, reflect_rgb=(40, 30, 80), lit_rgb=(40, 36, 30))
    done(d, rock, rim=1.2, rim_k=1.0, deep=1.6, deep_k=0.8, lw=1.5, line=STONE_INK)
    # the front half, fallen forward and to the right, its own crystal face turned up a little
    front = Poly([(x + 6, y + 14), (x + 4, y - 4), (x + 16, y - 20), (x + 36, y - 22), (x + 48, y - 8), (x + 44, y + 12)])
    face = Poly([(x + 10, y + 6), (x + 10, y - 4), (x + 18, y - 15), (x + 34, y - 16), (x + 42, y - 6), (x + 38, y + 6)])

    def half(L):
        front.draw(L, fill=ROCK_SHADE)
        face.draw(L, fill=CRYSTAL_V_DEEP)

        def inside(C):
            for k in range(9):
                px, py = x + 14 + 24 * _h(k, 7), y - 10 + 14 * _h(k, 8)
                ln = 6 + 6 * _h(k, 9)
                col = CRYSTAL_C if k % 3 == 1 else CRYSTAL_V
                Poly([(px - 2.6, py), (px - 1, py - ln), (px + 2.6, py)]).draw(C, fill=col, outline=shade(col, 1.0), width=1)
                C.line([(px - 2.6, py), (px - 1, py - ln)], fill=lit(col, 0.7), width=0.8)
        clipped(L, face, inside)
    done(d, half, rim=1.0, rim_k=1.0, deep=1.6, deep_k=0.8, lw=1.4, line=STONE_INK)
    # crystals come up round its foot, and the trowel in the bed
    for (u, v, s_, col) in ((-36, 2, 1.0, CRYSTAL_V), (-26, 10, 0.7, CRYSTAL_C), (30, 18, 0.8, CRYSTAL_V)):
        px, py = x + u, y + v
        for (a, ln) in ((-100, 16), (-70, 11), (-125, 10)):
            r = math.radians(a)
            tip = (px + ln * s_ * math.cos(r), py + ln * s_ * math.sin(r))
            pts = [(px - 2.8 * s_, py), tip, (px + 2.8 * s_, py)]
            Poly(pts).draw(d, fill=col, outline=ink(col), width=1)
            d.line([pts[0], tip], fill=lit(col, 0.7), width=0.8)
    tx, ty = x - 16, y + 18
    d.line([(tx, ty), (tx + 4, ty - 14)], fill=WOOD_SHADE, width=2.6)
    d.line([(tx, ty), (tx + 4, ty - 14)], fill=WOOD_LIT, width=1.2)
    Poly([(tx - 3, ty + 1), (tx + 3, ty - 1), (tx + 1, ty + 8)]).draw(d, fill=(190, 196, 210), outline=(80, 84, 100), width=0.8)
    if g is not None:
        over(g, hollow, CRYSTAL_V + (170,))
        glow_dot(g, x - 2, y - 28, 26, CRYSTAL_V, (240, 220, 255))
        over(g, face, CRYSTAL_C + (120,))


# -- The still ---------------------------------------------------------------------------------------------------

@curio("arcanum_still", size=(116, 156), anchor=(62, 140), cells=rect(2, 2), lands=("marsh",), many=5, frames=4, fps=5,
       lights=[dict(x=-10, y=-4, w=90, rgb=(1.0, 0.6, 0.25), a=0.38, mode="flicker")],
       emit=[dict(x=-10, y=-118, sx=4, sy=3, kind="mist", rate=2.0, rgb=(0.72, 0.9, 0.72))])
def arcanum_still(d, g, m):
    """The marsh's alchemists' still: a copper pot on a firebox of brick with the fire in its mouth, over it a globe of
    glass with the brew bubbling in it (four frames), its neck bent over into a coil of glass that drips green into a
    flask on a stool; steam off the globe."""
    x, y = m.at(-0.5, -0.5)
    pool(d, x + 3, y + 2, 36, 14, 80)
    f = m.frame
    # the firebox: a squat box of brick, its mouth toward us with the fire in it
    box(d, m, -1.1, -1.1, 0.1, 0.1, 0, 22, BRICK, top=lit(BRICK, 0.4), right=shade(BRICK, 0.9), lw=1.3)
    mx, my = m.at(-0.5, 0.1, 0)
    mouth = Poly([(mx - 10, my - 4), (mx - 10, my - 12)] + arc_pts(mx, my - 12, 10, 6, 180, 360, 8) + [(mx + 10, my - 4)])
    mouth.draw(d, fill=(40, 20, 24))
    for k in range(3):
        fx = mx - 6 + 6 * k
        fh = 9 + 4 * _h(k, f)
        Poly([(fx - 3, my - 4), (fx + (1 if (k + f) % 2 else -1), my - 4 - fh), (fx + 3, my - 4)]).draw(d, fill=FIRE)
        Poly([(fx - 1.5, my - 4), (fx, my - 4 - fh * 0.6), (fx + 1.5, my - 4)]).draw(d, fill=FIRE_HOT)
    mouth.draw(d, fill=None, outline=(60, 30, 30), width=1)
    # the copper pot on it
    cx_, cy_ = m.at(-0.5, -0.5, 22)
    pot = lathe(d, m, -0.5, -0.5, [(22, 0), (22, 16), (25, 20), (34, 21), (42, 17), (47, 10), (48, 6), (56, 5), (57, 7), (59, 7),
                                     (59, 0)], COPPER, dark=COPPER_SHADE, top=COPPER_LIT, lw=1.3, rings=(25, 48), shine=COPPER_LIT)
    # verdigris streaks on it
    for u in (-12, -5, 9):
        d.line([(cx_ + u, cy_ - 18), (cx_ + u + 1, cy_ - 8)], fill=VERDIGRIS, width=1.2)
    # the globe of glass set in the pot's neck, the brew in it bubbling
    gx, gy = cx_, cy_ - 50
    R = 15.0
    Ell(gx, gy, R, R).draw(d, fill=(170, 220, 210, 255))
    brew = Poly(arc_pts(gx, gy, R - 1.5, R - 1.5, 10, 170, 14) + [(gx - R + 2, gy + 2), (gx + R - 2, gy + 2)])
    brew.draw(d, fill=BREW)
    Ell(gx, gy + 2, R - 2.2, 2.6).draw(d, fill=lit(BREW, 0.6))
    for k in range(5):
        by_ = gy + 10 - ((k * 5 + f * 4) % 20)
        bx_ = gx - 8 + k * 4
        Ell(bx_, by_, 1.6, 1.6).draw(d, fill=(230, 255, 220), outline=BREW_DEEP, width=1)
    Ell(gx, gy, R, R).draw(d, fill=None, outline=(70, 110, 110), width=1.4)
    Ell(gx - 6, gy - 6, 3.2, 2.0).draw(d, fill=(255, 255, 255))
    # its neck up and over into a coil of glass going down to the flask
    neck = [(gx + 2, gy - R + 1), (gx + 4, gy - R - 10), (gx + 14, gy - R - 14), (gx + 26, gy - R - 8)]
    stroke(d, neck, 5.4, (70, 110, 110))
    stroke(d, neck, 3.6, GLASS)
    coil = []
    for k in range(25):
        t = k / 24.0
        coil.append((gx + 30 + 6 * math.cos(t * 6 * math.pi), gy - R - 6 + 44 * t + 2.4 * math.sin(t * 6 * math.pi)))
    stroke(d, coil, 4.4, (70, 110, 110))
    stroke(d, coil, 2.6, GLASS)
    stroke(d, [(p[0] - 0.6, p[1] - 0.6) for p in coil[::3]], 0.8, (255, 255, 255))
    # the flask on a little stool under the coil's end, catching the drip (a drop further down each frame)
    sx_, sy_ = gx + 30, gy + 46
    for u in (-6, 6):
        d.line([(sx_ + u, sy_), (sx_ + u * 1.2, sy_ + 26)], fill=WOOD_SHADE, width=2.4)
    Poly([(sx_ - 9, sy_ - 2), (sx_ + 9, sy_ - 2), (sx_ + 9, sy_ + 2), (sx_ - 9, sy_ + 2)]).draw(d, fill=WOOD, outline=WOOD_DEEP, width=1)
    fl = Poly([(sx_ - 2.4, sy_ - 2), (sx_ - 7, sy_ - 8), (sx_ - 6, sy_ - 14), (sx_ - 2, sy_ - 16), (sx_ - 2, sy_ - 22), (sx_ + 2, sy_ - 22),
               (sx_ + 2, sy_ - 16), (sx_ + 6, sy_ - 14), (sx_ + 7, sy_ - 8), (sx_ + 2.4, sy_ - 2)])
    fl.draw(d, fill=(196, 230, 226))
    Poly([(sx_ - 6.4, sy_ - 9), (sx_ + 6.4, sy_ - 9), (sx_ + 6, sy_ - 3), (sx_ - 6, sy_ - 3)]).draw(d, fill=BREW)
    fl.draw(d, fill=None, outline=(70, 110, 110), width=1.1)
    dy = (f % 4) * 5.0
    Ell(sx_ + 0.5, gy - R + 40 + dy, 1.4, 2.0).draw(d, fill=BREW, outline=BREW_DEEP, width=1)


# -- The stargazer's dome ----------------------------------------------------------------------------------------

@curio("arcanum_dome", size=(116, 150), anchor=(58, 132), cells=rect(2, 2), lands=("heights",), many=4, frames=4, fps=2,
       lights=[dict(x=-6, y=-6, w=90, rgb=(1.0, 0.82, 0.5), a=0.3, mode="pulse")])
def arcanum_dome(d, g, m):
    """A stargazer's little observatory on the heights: a round house of the pale stone, a copper dome on it gone green in
    streaks with its shutter open, the barrel of its telescope out of the slot nodding up and down the sky (four frames),
    warm light from the slot and the door; a gilt star for its vane, a stool and a star chart left by the door."""
    x, y = m.at(-0.5, -0.5)
    pool(d, x + 4, y + 3, 40, 16, 80)
    rx, ry = 0.95 * HW * 1.414, 0.95 * HH * 1.414
    zt = 40.0
    body = Poly(arc_pts(x, y, rx, ry, 0, 180, 18) + arc_pts(x, y - zt, rx, ry, 180, 360, 18))

    def house(L):
        body.draw(L, fill=STONE)

        def courses(C):
            for z in range(8, int(zt), 9):
                C.line(arc_pts(x, y - z, rx, ry, 0, 180, 18), fill=mix(STONE_INK, STONE, 0.6), width=0.7)
            # its door, warm light in it
            door = Poly([(x + 6, y + ry * 0.92), (x + 6, y + ry * 0.92 - 16)] + arc_pts(x + 12, y + ry * 0.92 - 16, 6, 5, 180, 360, 6) +
                        [(x + 18, y + ry * 0.86)])
            door.draw(C, fill=(255, 196, 110))
            door.draw(C, fill=None, outline=STONE_INK, width=1)
        clipped(L, body, courses)
        M = L.sub()
        body.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (rx * 0.6, 0.0), (rx * 0.2, 0.0), shade_rgb=(196, 186, 226), core_rgb=None, reflect_rgb=(40, 60, 90), lit_rgb=(40, 36, 28))
    done(d, house, rim=0, deep=0, lw=1.4, line=STONE_INK)
    # the dome, its shutter's slot from its crown down toward us and to the left
    dome = Poly(arc_pts(x, y - zt, rx + 1, ry + 0.5, 0, 180, 18) + arc_pts(x, y - zt, rx + 1, rx * 0.95, 180, 360, 18))

    def copper(L):
        dome.draw(L, fill=COPPER)
        for (u, a0) in ((-14, 0), (2, 1), (16, 2)):
            L.line([(x + u, y - zt - rx * 0.6 + 4 * a0), (x + u + 1, y - zt + 2)], fill=VERDIGRIS, width=2.0)
        M = L.sub()
        dome.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (rx * 0.55, rx * 0.2), (rx * 0.2, rx * 0.2), shade_rgb=(190, 150, 150), core_rgb=None, reflect_rgb=(40, 60, 80),
                   lit_rgb=(60, 50, 30))
    done(d, copper, rim=0, deep=0, lw=1.4, line=COPPER_DEEP)
    slot = Poly([(x - 8, y - zt + 4), (x - 2, y - zt - rx * 0.92), (x + 6, y - zt - rx * 0.9), (x + 2, y - zt + 6)])
    slot.draw(d, fill=(60, 40, 40), outline=COPPER_DEEP, width=1)
    over(d, slot, (255, 196, 110, 90))
    # the telescope out of the slot, nodding
    a = math.radians(-56 + 8 * math.sin(2 * math.pi * m.phase))
    px, py = x + 1, y - zt - 8
    ln = 40.0
    tip = (px + ln * math.cos(a), py + ln * math.sin(a))
    stroke(d, [(px, py), tip], 8.6, (110, 70, 30))
    stroke(d, [(px, py), tip], 6.4, GILT)
    stroke(d, [(px - 1.2, py - 0.8), (tip[0] - 1.2, tip[1] - 0.8)], 1.6, GILT_LIT)
    for t in (0.35, 0.7):
        q = (px + ln * t * math.cos(a), py + ln * t * math.sin(a))
        nx, ny = -math.sin(a), math.cos(a)
        d.line([(q[0] - nx * 4.2, q[1] - ny * 4.2), (q[0] + nx * 4.2, q[1] + ny * 4.2)], fill=GILT_DEEP, width=1.6)
    Ell(tip[0], tip[1], 4.6, 4.6).draw(d, fill=(40, 50, 90), outline=(110, 70, 30), width=1)
    # the vane: a gilt star on a rod from the crown
    vx, vy = x - 10, y - zt - rx * 0.86
    d.line([(vx, vy + 4), (vx, vy - 16)], fill=(110, 70, 30), width=1.6)
    st = [(vx + (7 if k % 2 == 0 else 3) * math.cos(math.radians(-90 + k * 45)),
           vy - 20 + (7 if k % 2 == 0 else 3) * math.sin(math.radians(-90 + k * 45))) for k in range(8)]
    Poly(st).draw(d, fill=GILT_LIT, outline=(110, 70, 30), width=1)
    # a stool and a star chart by the door
    sx_, sy_ = x + 30, y + 14
    for u in (-4, 4):
        d.line([(sx_ + u, sy_), (sx_ + u, sy_ - 10)], fill=WOOD_SHADE, width=2.2)
    Ell(sx_, sy_ - 11, 7, 3).draw(d, fill=WOOD_LIT, outline=WOOD_DEEP, width=1)
    chart = Poly([(sx_ - 6, sy_ - 13), (sx_ + 6, sy_ - 15), (sx_ + 7, sy_ - 12), (sx_ - 5, sy_ - 10)])
    chart.draw(d, fill=(40, 50, 110), outline=(30, 30, 70), width=0.8)
    for (u, v) in ((-2, -12.5), (2, -13.2), (4, -12.8)):
        Ell(sx_ + u, sy_ + v, 0.6, 0.6).draw(d, fill=(255, 240, 180))


# -- The flying carpet -------------------------------------------------------------------------------------------

@curio("arcanum_carpet", size=(124, 104), anchor=(80, 90), cells=rect(3, 2), lands=(), many=3, frames=4, fps=4,
       emit=[dict(x=-14, y=-48, sx=2, sy=2, kind="mist", rate=1.0, rgb=(0.92, 0.92, 0.95))])
def arcanum_carpet(d, g, m):
    """A flying carpet hovering a knee's height over the ground with nobody on it, a ripple running along it from end to
    end (four frames), its field indigo and its border crimson and gilt, a medallion in its middle, tassels hanging off its
    corners; a cushion on it and a teapot with its steam going up."""
    L_, W_ = 2.9, 1.7                # its length along x and width along y, in cells
    x0, y0 = -2.5 - 0.0, -1.35       # its far corner, from the anchor
    z0 = 18.0
    cx, cy = m.at(x0 + L_ / 2, y0 + W_ / 2)
    pool(d, cx + 2, cy + 2, 46, 18, 70)

    def z_at(u):
        return z0 + 4.0 * math.sin(2 * math.pi * (m.phase - u / L_))

    def pt(u, v, dz=0.0):
        return m.at(x0 + u, y0 + v, z_at(u) + dz)
    n = 12
    # its underside's edge, then its top in strips along it
    for i in range(n):
        u0, u1 = L_ * i / n, L_ * (i + 1) / n
        Poly([pt(u0, W_), pt(u1, W_), pt(u1, W_, -2.4), pt(u0, W_, -2.4)]).draw(d, fill=CARPET_DEEP)
    for i in range(n):
        u0, u1 = L_ * i / n, L_ * (i + 1) / n
        tilt = z_at(u1) - z_at(u0)
        col = mix(CARPET, CARPET_LIT if tilt > 0 else CARPET_DEEP, min(1.0, abs(tilt) / 3.0) * 0.5)
        Poly([pt(u0, 0), pt(u1, 0), pt(u1, W_), pt(u0, W_)]).draw(d, fill=col)
        fu = mix(CARPET_FIELD, lit(CARPET_FIELD, 0.6) if tilt > 0 else shade(CARPET_FIELD, 0.6), min(1.0, abs(tilt) / 3.0) * 0.5)
        if 0 < i < n - 1:
            Poly([pt(u0, 0.28), pt(u1, 0.28), pt(u1, W_ - 0.28), pt(u0, W_ - 0.28)]).draw(d, fill=fu)
    # its gilt lines along the border, the medallion
    for v in (0.18, W_ - 0.18):
        d.line([pt(L_ * i / n, v) for i in range(n + 1)], fill=GILT, width=1.0)
    for u in (L_ / n * 1.0, L_ - L_ / n):
        d.line([pt(u, 0.18), pt(u, W_ - 0.18)], fill=GILT, width=1.0)
    mu = L_ / 2
    med = [pt(mu + 0.36 * math.cos(math.radians(a)), W_ / 2 + 0.36 * math.sin(math.radians(a))) for a in range(0, 360, 45)]
    Poly(med).draw(d, fill=GILT, outline=GILT_DEEP, width=1)
    Ell(*pt(mu, W_ / 2), 3.0, 1.6).draw(d, fill=CARPET)
    # its outline
    edge = [pt(L_ * i / n, 0) for i in range(n + 1)] + [pt(L_, W_ * i / 4) for i in range(5)] + \
           [pt(L_ * (n - i) / n, W_, -2.4) for i in range(n + 1)] + [pt(0, W_ * (4 - i) / 4) for i in range(5)]
    d.line(edge, fill=(60, 16, 40), width=1.3)
    # tassels at its four corners, and fringe along its ends
    for (u, v) in ((0, 0), (L_, 0), (L_, W_), (0, W_)):
        p = pt(u, v)
        d.line([p, (p[0], p[1] + 7)], fill=GILT_DEEP, width=1.4)
        Ell(p[0], p[1] + 8, 1.8, 2.4).draw(d, fill=GILT, outline=GILT_DEEP, width=1)
    for u in (0.0, L_):
        for k in range(1, 8):
            p = pt(u, W_ * k / 8)
            d.line([p, (p[0] + (2 if u else -2), p[1] + 3)], fill=GILT_LIT, width=0.8)
    # a cushion and a teapot on it
    ku = L_ * 0.72
    kx, ky = pt(ku, W_ * 0.45, 3)
    cel(d, RRect(kx - 9, ky - 6, kx + 9, ky + 3, 3.5), (232, 170, 60), sh=(0.0, 2.0), tone=(180, 116, 40), lw=1.0, line_color=(110, 70, 30))
    for (u, v) in ((-9, -6), (9, -6), (9, 3), (-9, 3)):
        Ell(kx + u, ky + v, 1.2, 1.2).draw(d, fill=GILT_LIT)
    tu = L_ * 0.3
    tx, ty = pt(tu, W_ * 0.5, 2)
    cel(d, Ell(tx, ty - 5, 6.0, 5.0), TEAPOT, sh=(2.0, 1.0), tone=(186, 186, 214), lw=1.0, line_color=(90, 90, 130))
    d.line([(tx + 5, ty - 5), (tx + 10, ty - 10)], fill=(90, 90, 130), width=2.2)
    d.line([(tx + 5, ty - 5), (tx + 10, ty - 10)], fill=TEAPOT, width=1.0)
    d.line(arc_pts(tx - 6, ty - 5, 3, 3, 90, 270, 6), fill=(90, 90, 130), width=1.2)
    Ell(tx, ty - 10, 2.2, 1.2).draw(d, fill=CARPET_FIELD, outline=(90, 90, 130), width=1)
    Ell(tx, ty - 11.6, 0.9, 0.9).draw(d, fill=GILT)
