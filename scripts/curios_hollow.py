"""The Hollow's curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Hollow is
an autumn country at dusk: what stands in it is the harvest's, or something stranger's.

- **The scarecrow king**, in the fields: a scarecrow on a throne of hay bales, a carved pumpkin for a head lit from
  inside, a crown of twigs, a crow on his throne's back.
- **The crooked hut**, in the briars: a hut on a bird's legs, crooked every way, its chimney puffing green smoke, a
  window lit.
- **The wolf stone**, on the moors: a tor with a howling wolf carved on it and claw marks down it, its eye lit now and
  then.
- **The cider camp**, in the russet wood: a press, barrels and a basket of apples under a canopy that sways, a lantern
  hung from it.
- **The haunted coach**, at the manor: a black carriage with no horses, one lamp lit, its door ajar and a pale light
  inside rising and falling, wisps drifting out.
- **The derelict carousel**, anywhere: a striped canopy over four horses on their poles, turning slowly (six frames of
  a quarter turn), lamps round its rim."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, done, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from landmarks_hollow import (BARK, BARK_LIT, CANDLE, CANDLE_HOT, CROW, LEAF, PUMPKIN, PUMPKIN_DEEP, _crow, _face,
                              _pumpkin, _stem)

HAY = (214, 178, 90)
HAY_DARK = (164, 128, 62)
SACK = (150, 120, 84)
COAT = (96, 66, 110)              # the king's coat, faded purple
CAPE = (156, 44, 46)
TWIG = (92, 70, 54)
WOOD = (120, 84, 60)
WOOD_DARK = (78, 56, 46)
THATCH = (150, 118, 66)
LEG = (198, 150, 70)              # the hut's bird legs, yellow and scaled
GREEN_SMOKE = (0.55, 0.85, 0.45)
WITCH_LIGHT = (190, 255, 120)
TOR = (130, 122, 140)             # the moor's granite at dusk
TOR_DARK = (92, 86, 106)
TOR_LIT = (168, 160, 176)
HEATHER = (150, 92, 150)
APPLE = (196, 52, 44)
APPLE_GOLD = (222, 170, 60)
CLOTH = (176, 96, 60)             # the cider camp's canopy, rust
LAMP = (255, 196, 104)
LAMP_CORE = (255, 246, 210)
IRON = (60, 58, 70)
LACQUER = (44, 40, 56)            # the coach's black
LACQUER_LIT = (84, 78, 104)
GILT = (196, 156, 70)
GHOST = (180, 240, 230)
STRIPE_RED = (170, 60, 64)        # the carousel's canopy, faded
STRIPE_CREAM = (226, 210, 178)
HORSE = (222, 212, 196)


def _lantern(d, g, x, y, s=1.0, col=LAMP):
    """A lantern hung by its ring at (x, y): an iron frame, its panes lit (and on the glow, with a halo)."""
    d.line([(x, y - 2 * s), (x, y + 1)], fill=IRON, width=0.8)
    body = Poly([(x - 3.6 * s, y + 2), (x + 3.6 * s, y + 2), (x + 4.4 * s, y + 7 * s), (x + 3.6 * s, y + 12 * s), (x - 3.6 * s, y + 12 * s),
                 (x - 4.4 * s, y + 7 * s)])
    cel(d, body, col, sh=(1.0, 0.0), tone=shade(col, 0.8), lw=0.9, line_color=(50, 40, 40))
    Poly(arc_pts(x, y + 2, 4 * s, 3 * s, 180, 360, 6)).draw(d, fill=IRON)
    d.line([(x - 4 * s, y + 12 * s), (x + 4 * s, y + 12 * s)], fill=IRON, width=1.4)
    Ell(x, y + 7 * s, 1.4 * s, 2.0 * s).draw(d, fill=LAMP_CORE)
    if g is not None:
        glow_dot(g, x, y + 7 * s, 13 * s, (255, 170, 80))
        glow_shape(g, body, col, 200)


def _bale(d, m, x0, y0, x1, y1, z0, z1):
    """A bale of hay: a box of it, its faces combed with straw, its two strings round it."""
    faces_ = []
    done(d, lambda L: faces_.extend(box(L, m, x0, y0, x1, y1, z0, z1, HAY, top=lit(HAY, 0.45), right=shade(HAY, 0.9), lw=1.2)),
         rim=0, deep=0, lw=1.4, line=ink(HAY_DARK))
    tp, lf, rf = faces_
    for (face, a, b) in ((lf, (x0, y1), (x1, y1)), (rf, (x1, y1), (x1, y0))):
        def comb(L, a=a, b=b):
            for i in range(1, 12):
                t = i / 12.0
                p = m.at(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z1 - 2)
                L.line([p, (p[0] + 0.5, p[1] + (z1 - z0) * 0.5)], fill=HAY_DARK, width=0.8)
            for t in (0.3, 0.7):
                L.line([m.at(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z0), m.at(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z1)],
                       fill=(130, 90, 50), width=1.0)
        clipped(d, face, comb)


# -- The scarecrow king -------------------------------------------------------------------------------------

@curio("hollow_scarecrow", size=(100, 140), anchor=(50, 124), cells=rect(2, 2), lands=("fields",), many=5,
       glow=dict(period=1400, lo=0.45, hi=1.0),
       lights=[dict(x=0, y=-6, w=80, rgb=(1.0, 0.62, 0.2), a=0.35, mode="flicker")])
def hollow_scarecrow(d, g, m):
    """A scarecrow sitting on a throne of hay bales like a king: a coat of faded purple, a ragged red cape, straw at
    his cuffs, a stick for a sceptre; his head a carved pumpkin lit from inside under a crown of twigs, a crow on the
    throne's back."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 4, 40, 15, 62)
    # the throne: its back of two bales stood up, its arms and seat
    _bale(d, m, -0.95, -0.95, -0.05, -0.62, 0, 44)
    _bale(d, m, -0.95, -0.62, -0.7, 0.0, 0, 22)
    _bale(d, m, -0.7, -0.62, -0.05, 0.0, 0, 14)
    # his cape down the seat behind him, his body sitting
    sx, sy = m.at(-0.4, -0.35, 14)
    cel(d, Poly([(sx - 8, sy - 34), (sx + 10, sy - 34), (sx + 16, sy + 2), (sx + 8, sy - 2), (sx + 2, sy + 3), (sx - 6, sy - 2)]), CAPE,
        sh=(2.0, 0.0), lw=1.2)
    # his legs out over the seat's front, straw at his ankles
    for (u, k) in ((-4, 0), (6, 1)):
        cel(d, Limb([(sx + u, sy - 4), (sx + u - 6, sy + 6), (sx + u - 7, sy + 16)], [4.2, 3.8, 3.4]), SACK if k else shade(SACK, 0.4),
            sh=(1.0, 0.0), lw=1.1)
        for a in (-0.4, 0.0, 0.4):
            d.line([(sx + u - 7, sy + 17), (sx + u - 7 + a * 8, sy + 22)], fill=HAY, width=1.2)
    body = Poly([(sx - 9, sy - 2), (sx - 10, sy - 26), (sx - 4, sy - 32), (sx + 6, sy - 32), (sx + 10, sy - 24), (sx + 9, sy - 2)])
    cel(d, body, COAT, sh=(5.0, 0.0), tone=shade(COAT, 1.2), hi=(1.6, 0), hi_tone=lit(COAT, 0.6), lw=1.5)
    cel(d, RRect(sx - 4, sy - 22, sx + 2, sy - 16, 1), SACK, sh=None, lw=0.8)       # a patch
    d.line([(sx - 9, sy - 9), (sx + 9, sy - 9)], fill=(70, 50, 40), width=1.6)
    # his arm out to the side on the throne's arm, and the one holding his stick
    cel(d, Limb([(sx + 7, sy - 28), (sx + 16, sy - 18), (sx + 18, sy - 8)], [3.4, 3.0, 2.8]), COAT, sh=(1.0, 0), lw=1.1)
    for a in (-0.5, 0.0, 0.5):
        d.line([(sx + 18, sy - 7), (sx + 18 + a * 6, sy - 2)], fill=HAY, width=1.1)
    stroke(d, [(sx - 20, sy + 6), (sx - 15, sy - 46)], 2.4, TWIG)
    stroke(d, [(sx - 15, sy - 46), (sx - 20, sy - 54)], 1.4, TWIG)
    stroke(d, [(sx - 15, sy - 46), (sx - 10, sy - 53)], 1.4, TWIG)
    cel(d, Limb([(sx - 6, sy - 28), (sx - 14, sy - 22), (sx - 16, sy - 28)], [3.4, 3.0, 2.8]), COAT, sh=(1.0, 0), lw=1.1)
    for a in (-0.5, 0.0, 0.5):
        d.line([(sx - 17, sy - 28), (sx - 22, sy - 26 + a * 5)], fill=HAY, width=1.1)
    # his head: a carved pumpkin, his crown of twigs
    hx, hy = sx, sy - 31
    _pumpkin(d, hx, hy, 26, 21, lobes=5, lw=1.3)
    _face(d, g, hx, hy - 10, 10.5, kind=0)
    for k in range(5):
        a = math.radians(-150 + k * 30)
        b = (hx + math.cos(a) * 10, hy - 19 + math.sin(a) * 3)
        stroke(d, [b, (b[0] + math.cos(a) * 3, b[1] - 9 - (k % 2) * 3)], 1.6, TWIG)
    d.line(arc_pts(hx, hy - 19, 11, 3.4, 0, 180, 10), fill=TWIG, width=2.0)
    # the crow on the throne's back
    bx, by = m.at(-0.75, -0.8, 44)
    _crow(d, bx, by, 0.7, face=1, g=g)
    if g is not None:
        glow_dot(g, hx, hy - 8, 15, (255, 150, 50))


# -- The crooked hut ----------------------------------------------------------------------------------------

def _bird_leg(d, foot, knee, hip, col):
    """A bird's leg from the hut's floor (hip) down to a three-toed foot: thick at the thigh, scaled below the knee."""
    cel(d, Limb([hip, knee], [6.0, 3.6]), shade(col, 0.6), sh=(1.4, 0.0), lw=1.2)
    cel(d, Limb([knee, foot], [3.2, 2.6]), col, sh=(0.8, 0.0), lw=1.1)
    for t in (0.3, 0.55, 0.8):
        p = (knee[0] + (foot[0] - knee[0]) * t, knee[1] + (foot[1] - knee[1]) * t)
        d.line([(p[0] - 2.4, p[1]), (p[0] + 2.4, p[1] + 1)], fill=shade(col, 1.0), width=0.7)
    for a in (-160, -90, -20):
        r = math.radians(a)
        stroke(d, [foot, (foot[0] + math.cos(r) * 7, foot[1] + 2 + math.sin(r) * -1.5)], 2.2, ink(col))
        stroke(d, [foot, (foot[0] + math.cos(r) * 7, foot[1] + 2 + math.sin(r) * -1.5)], 1.2, col)


@curio("hollow_hut", size=(104, 160), anchor=(52, 144), cells=rect(2, 2), lands=("briars",), many=4,
       glow=dict(period=2200, lo=0.4, hi=1.0),
       lights=[dict(x=0, y=-6, w=80, rgb=(0.75, 1.0, 0.45), a=0.3, mode="pulse")],
       emit=[dict(x=8, y=-122, sx=2, sy=2, kind="mist", rate=2.0, rgb=GREEN_SMOKE)])
def hollow_hut(d, g, m):
    """A witch's hut standing up on two great bird's legs, crooked every way: its walls of dark planks leaning, its
    thatch slumped, a crooked chimney puffing green smoke, a little round window lit."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 32, 12, 66)
    hip = cy - 46
    _bird_leg(d, (cx + 10, cy - 2), (cx + 18, cy - 22), (cx + 8, hip), LEG)
    # the hut: a box of planks, sheared so it leans, its floor up on the legs
    lean = 5.0

    def P(u, z):
        """A point of the hut's front: `u` across, `z` up from its floor, leaning to the left as it rises."""
        return (cx + u - lean * z / 40.0, hip - z)
    front = Poly([P(-22, 0), P(4, 4), P(4, 34), P(-22, 30)])
    side = Poly([P(4, 4), P(26, -4), P(26, 26), P(4, 34)])
    # a cauldron on the ground under it, green and bubbling, and a broom leant on the far leg
    kx, ky = cx - 4, cy - 6
    stroke(d, [(cx + 20, cy - 2), (cx + 27, cy - 46)], 2.0, (120, 90, 60))
    blob(d, [Ell(cx + 19, cy - 1, 4.5, 3.0), Ell(cx + 18.5, cy + 3, 5.5, 3.0)], (196, 160, 90), sh=(1.0, 0.6), lw=0.9)
    cel(d, Poly(arc_pts(kx, ky, 11, 9, 0, 180, 10) + [(kx - 11, ky)]), (52, 50, 62), sh=(3.0, 0), tone=(34, 32, 44), hi=(1.0, 0),
        hi_tone=(96, 92, 110), lw=1.3, line_color=(24, 22, 30))
    Ell(kx, ky, 11, 3.6).draw(d, fill=(130, 210, 80), outline=(24, 22, 30), width=1.2)
    for (u, r) in ((-4, 2.0), (3, 1.4), (6, 1.0)):
        Ell(kx + u, ky - 1.4, r, r * 0.8).draw(d, fill=(200, 255, 140), outline=(80, 150, 60), width=0.6)
    done(d, lambda L: cel(L, side, shade(WOOD, 0.9), sh=None, line=False), rim=0, deep=1.2, deep_k=0.6, lw=1.4, line=WOOD_DARK)
    done(d, lambda L: cel(L, front, WOOD, sh=(3.0, 0), tone=shade(WOOD, 0.5), hi=(1.2, 0), hi_tone=lit(WOOD, 0.5), line=False), rim=0,
         deep=0, lw=1.4, line=WOOD_DARK)
    clipped(d, front, lambda L: [L.line([P(u, -2), P(u, 40)], fill=WOOD_DARK, width=0.8) for u in (-16, -10, -4)])
    clipped(d, side, lambda L: [L.line([P(u, -6), P(u, 40)], fill=WOOD_DARK, width=0.8) for u in (11, 18)])
    # its door, and the round window lit
    cel(d, Poly([P(-18, 1), P(-9, 2.5), P(-9, 21), P(-18, 19)]), WOOD_DARK, sh=None, lw=1.0)
    win = Ell(*P(15, 19), 4.4, 4.8)
    cel(d, win, WITCH_LIGHT, sh=None, lw=1.0, line_color=WOOD_DARK)
    d.line([P(15, 14.5), P(15, 23.5)], fill=WOOD_DARK, width=0.8)
    # the thatch: slumped over its top, a crooked chimney through it
    roof = Poly([P(-28, 28), P(-6, 52), P(8, 56), P(32, 22), P(26, 18), P(4, 30), P(-24, 25)])
    done(d, lambda L: cel(L, roof, THATCH, sh=(0.0, -4.0), tone=shade(THATCH, 0.9), line=False), rim=1.2, rim_k=0.7, deep=2.0,
         deep_k=0.8, lw=1.5, line=ink(THATCH))
    clipped(d, roof, lambda L: [L.line([P(-26 + k * 7, 26 + k), P(-8 + k * 4, 50 + k * 0.4)], fill=shade(THATCH, 0.6), width=0.6)
                                for k in range(7)])
    ch = [P(14, 40), P(16, 52), P(13, 60), P(17, 68)]
    stroke(d, ch, 7.0, ink((110, 96, 100)))
    stroke(d, ch, 5.0, (110, 96, 100))
    # the near leg, in front
    _bird_leg(d, (cx - 12, cy + 3), (cx - 4, cy - 20), (cx - 10, hip + 2), LEG)
    if g is not None:
        glow_shape(g, win, WITCH_LIGHT)
        glow_dot(g, *P(15, 19), 13, (170, 255, 110))


# -- The wolf stone -----------------------------------------------------------------------------------------

@curio("hollow_wolfstone", size=(124, 130), anchor=(72, 114), cells=rect(3, 2), lands=("moors",), many=5,
       glow=dict(period=5200, lo=0.0, hi=1.0),
       lights=[dict(x=-14, y=-6, w=70, rgb=(1.0, 0.45, 0.2), a=0.25, mode="pulse")])
def hollow_wolfstone(d, g, m):
    """A tor of three great slabs of moor granite piled one on another, a wolf carved on its face in profile, its head
    thrown back howling; three claw marks raked down the stone beside it, heather round its foot; the wolf's eye lit
    now and then (its glow)."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 50, 18, 58)
    slabs = (((-46, 6), (-44, -28), (42, -30), (48, 4), (10, 12), (-30, 12)),
             ((-38, -26), (-34, -58), (28, -62), (36, -28)),
             ((-20, -56), (-12, -84), (16, -86), (22, -58)))
    for pts in slabs:
        P = Poly([(cx + u, cy + v) for (u, v) in pts])
        done(d, lambda L, P=P: cel(L, P, TOR, sh=(9.0, 2.0), tone=TOR_DARK, hi=(2.4, 2.4), hi_tone=TOR_LIT, line=False), rim=0, deep=2.0,
             deep_k=0.7, lw=1.6, line=(54, 48, 66))
    for (u, v) in ((-30, -10), (12, -14), (-20, -44), (20, -46), (0, -72)):
        d.line([(cx + u - 6, cy + v), (cx + u + 6, cy + v + 1)], fill=TOR_DARK, width=0.8)
    # the wolf, carved on the middle slab: a lighter relief cut round with a dark line, howling up to the left
    wx, wy = cx - 4, cy - 22
    pts = ((18, 4), (20, -2), (15, -6), (13, -14), (6, -22), (3, -30), (1, -36), (2, -43), (-3, -38), (-8, -40), (-15, -47),
           (-18, -46), (-14, -40), (-10, -34), (-9, -28), (-11, -18), (-9, -6), (-11, 4), (-5, 4), (-4, -6), (2, -6), (4, 4))
    wolf = Poly([(wx + u, wy + v) for (u, v) in pts])
    cel(d, wolf, TOR_LIT, sh=None, lw=1.3, line_color=(60, 54, 72))
    d.line([(wx + 3, wy - 14), (wx + 8, wy - 4)], fill=(60, 54, 72), width=0.9)
    ex, ey = wx - 6, wy - 37
    Ell(ex, ey, 1.6, 1.2).draw(d, fill=(120, 60, 50))
    # the moon he howls at, carved up on the top slab, a crescent
    mx_, my_ = cx - 2, cy - 70
    cel(d, Ell(mx_, my_, 7.5, 7.5), TOR_LIT, sh=None, lw=1.2, line_color=(60, 54, 72))
    Ell(mx_ + 3.6, my_ - 1.8, 6.4, 6.4).draw(d, fill=TOR)
    d.line(arc_pts(mx_ + 3.6, my_ - 1.8, 6.4, 6.4, 100, 250, 8), fill=(60, 54, 72), width=1.0)
    for (u, v) in ((-12, -76), (10, -66), (-9, -62)):
        d.line([(cx + u - 1.6, cy + v), (cx + u + 1.6, cy + v)], fill=TOR_LIT, width=0.8)
        d.line([(cx + u, cy + v - 1.6), (cx + u, cy + v + 1.6)], fill=TOR_LIT, width=0.8)
    # the claw marks, raked down the bottom slab
    for k in range(3):
        u = 18 + k * 6
        d.line([(cx + u, cy - 26 + k), (cx + u + 5, cy - 4 + k)], fill=(54, 48, 66), width=2.0)
        d.line([(cx + u + 1, cy - 26 + k), (cx + u + 6, cy - 4 + k)], fill=TOR_LIT, width=0.6)
    # heather round its foot
    for (u, v) in ((-46, 8), (-30, 12), (34, 8), (48, 4), (10, 14)):
        blob(d, [Ell(cx + u, cy + v, 6, 3.6), Ell(cx + u + 4, cy + v - 2, 4, 3)], HEATHER, sh=(1.0, 0.6), lw=0.9)
    # a sheep's skull at its foot, picked clean
    sx_, sy_ = cx + 30, cy + 10
    cel(d, Poly([(sx_ - 6, sy_), (sx_ - 5, sy_ - 6), (sx_ + 2, sy_ - 7), (sx_ + 7, sy_ - 3), (sx_ + 4, sy_ + 2)]), (240, 232, 212), sh=(1.4, 0.6),
        tone=(196, 186, 170), lw=1.0)
    Ell(sx_ - 1, sy_ - 3.5, 1.4, 1.2).draw(d, fill=(70, 60, 64))
    d.line(arc_pts(sx_ - 4, sy_ - 6, 3, 3, 180, 400, 6), fill=(214, 200, 170), width=1.4)
    if g is not None:
        glow_dot(g, ex, ey, 6, (255, 120, 50), core=(255, 230, 180))


# -- The cider camp -----------------------------------------------------------------------------------------

@curio("hollow_cider", size=(140, 132), anchor=(80, 116), cells=rect(3, 2), lands=("russet",), many=5, sway=3.0,
       glow=dict(period=1700, lo=0.45, hi=1.0),
       lights=[dict(x=12, y=-6, w=90, rgb=(1.0, 0.68, 0.32), a=0.4, mode="flicker")])
def hollow_cider(d, g, m):
    """A cider-maker's camp under a rust-coloured canopy on four poles: a wooden press with its screw and bar, barrels
    stacked beside it, a basket of red and gold apples, and a lantern hung from the canopy's front."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 54, 20, 56)
    xa, xb, ya, yb, z = -2.3, 0.2, -1.4, 0.2, 58
    for (x, y) in ((xa, ya), (xb, ya)):
        stroke(d, [m.at(x, y, 0), m.at(x, y, z)], 3.0, WOOD_DARK)
    # barrels at the back on the left: two on their sides and one up
    for (x, y) in ((-2.0, -1.1), (-1.55, -1.15)):
        lathe(d, m, x, y, [(0, 8), (6, 10), (14, 10.5), (22, 9), (24, 8.4)], WOOD, lw=1.1, rings=(4, 20))
    # the press: a square tub, two uprights, a crossbeam, its screw and bar
    faces_ = []
    done(d, lambda L: faces_.extend(box(L, m, -1.25, -0.95, -0.55, -0.25, 0, 14, WOOD, top=lit(WOOD, 0.4), right=shade(WOOD, 0.9), lw=1.2)),
         rim=0, deep=0, lw=1.4, line=WOOD_DARK)
    tp, lf, rf = faces_
    for u in (-1.3, -0.5):
        stroke(d, [m.at(u, -0.6, 0), m.at(u, -0.6, 42)], 4.0, WOOD_DARK)
    stroke(d, [m.at(-1.38, -0.6, 42), m.at(-0.42, -0.6, 42)], 5.0, WOOD_DARK)
    sx, sy = m.at(-0.9, -0.6, 42)
    stroke(d, [(sx, sy), (sx, sy + 20)], 3.0, IRON)
    for k in range(4):
        d.line([(sx - 2, sy + 3 + k * 4), (sx + 2, sy + 5 + k * 4)], fill=(120, 118, 130), width=0.8)
    stroke(d, [(sx - 14, sy + 10), (sx + 14, sy + 6)], 2.2, WOOD)
    cel(d, Ell(sx, sy + 22, 10, 4), WOOD, sh=None, lw=1.0)
    tx, ty = m.at(-0.9, -0.6, 14)
    Ell(tx, ty + 2, 10, 4).draw(d, fill=(196, 150, 70))
    # on the barrels, a stoneware jug of this year's cider and a cup
    jx, jy = m.at(-1.8, -1.1, 22)
    cel(d, Poly([(jx - 4, jy), (jx + 4, jy), (jx + 5, jy - 7), (jx + 2.5, jy - 11), (jx - 2.5, jy - 11), (jx - 5, jy - 7)]), (210, 196, 170),
        sh=(1.6, 0), tone=(160, 146, 130), lw=1.0)
    Poly([(jx - 2.5, jy - 11), (jx + 2.5, jy - 11), (jx + 3, jy - 7.5), (jx - 3, jy - 7.5)]).draw(d, fill=(120, 76, 56))
    d.line(arc_pts(jx + 5, jy - 6, 2.4, 3.0, 270, 450, 6), fill=(160, 146, 130), width=1.2)
    cel(d, RRect(jx + 8, jy - 4, jx + 12, jy, 0.8), (230, 200, 110), sh=None, lw=0.8)
    # the basket of apples before it and a few fallen ones
    lathe(d, m, -0.25, 0.0, [(0, 8), (9, 10.5), (10, 10.5)], (176, 132, 76), lw=1.0, rings=(5,))
    bx, by = m.at(-0.25, 0.0, 10)
    for (k, (u, v)) in enumerate(((-5, -1), (0, -3), (5, -1), (-2, 1), (3, 1), (0, -0.5))):
        cel(d, Ell(bx + u, by + v, 2.9, 2.6), APPLE if k % 3 else APPLE_GOLD, sh=(0.8, 0.6), lw=0.8)
    for (x, y) in ((-1.6, 0.0), (0.1, -0.4)):
        ax_, ay_ = m.at(x, y, 2)
        cel(d, Ell(ax_, ay_, 2.8, 2.5), APPLE, sh=(0.8, 0.6), lw=0.8)
    for (x, y) in ((xa, yb), (xb, yb)):
        stroke(d, [m.at(x, y, 0), m.at(x, y, z - 6)], 3.0, ink(WOOD))
        stroke(d, [m.at(x, y, 0), m.at(x, y, z - 6)], 1.6, WOOD)
    # the canopy, sloping to the front, its edge scalloped
    cp = Poly([m.at(xa - 0.1, ya - 0.1, z + 2), m.at(xb + 0.1, ya - 0.1, z + 2), m.at(xb + 0.1, yb + 0.1, z - 6), m.at(xa - 0.1, yb + 0.1, z - 6)])
    done(d, lambda L: cel(L, cp, CLOTH, sh=None, line=False), rim=1.4, rim_k=0.8, deep=2.4, deep_k=0.8, lw=1.5, line=ink(CLOTH))
    clipped(d, cp, lambda L: [L.line([m.at(xa - 0.1 + k * 0.5, ya - 0.1, z + 2), m.at(xa - 0.1 + k * 0.5, yb + 0.1, z - 6)],
                                     fill=shade(CLOTH, 0.5), width=0.8) for k in range(1, 6)])
    for i in range(8):
        t = (i + 0.5) / 8
        p = m.at(xa - 0.1 + (xb - xa + 0.2) * t, yb + 0.1, z - 6)
        Poly(arc_pts(p[0], p[1], 7.6, 3.6, 0, 180, 6)).draw(d, fill=shade(CLOTH, 0.3), outline=ink(CLOTH), width=0.7)
    # the lantern from the front right pole
    lx, ly = m.at(xb, yb + 0.1, z - 10)
    d.line([(lx, ly), (lx - 6, ly + 2)], fill=WOOD_DARK, width=1.2)
    _lantern(d, g, lx - 6, ly + 4, 1.0)


# -- The haunted coach --------------------------------------------------------------------------------------

def _wheel(d, x, y, r, col=LACQUER):
    """A carriage wheel seen at a slant: its rim, spokes and hub, at picture point (x, y), `r` high."""
    rx = r * 0.55
    for k in range(8):
        a = k * math.pi / 4
        d.line([(x, y), (x + math.cos(a) * rx, y + math.sin(a) * r)], fill=GILT, width=0.9)
    Ell(x, y, rx, r).draw(d, fill=None, outline=ink(col), width=3.4)
    Ell(x, y, rx, r).draw(d, fill=None, outline=col, width=2.0)
    cel(d, Ell(x, y, 2.0, 2.6), GILT, sh=None, lw=0.7)


@curio("hollow_coach", size=(140, 124), anchor=(80, 108), cells=rect(3, 2), lands=("manor",), many=5,
       glow=dict(period=2400, lo=0.25, hi=1.0),
       lights=[dict(x=-8, y=-4, w=80, rgb=(0.6, 1.0, 0.9), a=0.35, mode="pulse"),
               dict(x=30, y=-2, w=50, rgb=(1.0, 0.7, 0.35), a=0.3, mode="flicker")],
       emit=[dict(x=-10, y=-30, sx=6, sy=10, kind="wisps", rate=1.0, rgb=(0.72, 0.95, 0.9))])
def hollow_coach(d, g, m):
    """A black carriage standing in the dusk with no horses, its shafts down on the ground: lacquer and gilt, one lamp
    lit at its front, its door hanging open and a pale light inside rising and falling."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 52, 18, 64)
    # the far wheels
    for (x, r) in ((-1.9, 17), (-0.2, 12)):
        wx, wy = m.at(x, -1.15, r)
        _wheel(d, wx, wy, r)
    # the body: a box hung between the axles, bellied at its foot, a curved roof
    x0, x1, y0, y1 = -1.85, -0.45, -1.1, -0.3
    tp, lf, rf = box(d, m, x0, y0, x1, y1, 16, 50, LACQUER, top=LACQUER_LIT, left=LACQUER, right=shade(LACQUER, 0.5), lw=1.4)
    belly = Poly([m.at(x0, y1, 16), m.at(x1, y1, 16), m.at(x1 - 0.15, y1, 10), m.at(x0 + 0.2, y1, 10)])
    cel(d, belly, LACQUER, sh=None, lw=1.2)
    # the lacquer's gloss: the dusk caught in long streaks down its panels
    clipped(d, lf, lambda L: [L.line([m.at(u, y1, 48), m.at(u + 0.05, y1, 20)], fill=(130, 122, 156), width=w)
                              for (u, w) in ((-1.75, 2.2), (-1.68, 0.8), (-0.7, 1.6))])
    clipped(d, rf, lambda L: L.line([m.at(x1, -1.0, 48), m.at(x1, -1.0, 20)], fill=(96, 90, 120), width=1.4))
    # gilt along its edges, a window on its front end
    d.line([m.at(x0, y1, 47), m.at(x1, y1, 47), m.at(x1, y0, 47)], fill=GILT, width=1.2)
    d.line([m.at(x0, y1, 19), m.at(x1, y1, 19)], fill=GILT, width=1.0)
    win = Poly([m.at(x1, -0.95, 30), m.at(x1, -0.45, 30), m.at(x1, -0.45, 44), m.at(x1, -0.95, 44)])
    cel(d, win, (40, 60, 70), sh=None, lw=1.0, line_color=GILT)
    # the doorway on its near side, the pale light in it, the door swung open toward us
    door = Poly([m.at(-1.4, y1, 18), m.at(-0.95, y1, 18), m.at(-0.95, y1, 44), m.at(-1.4, y1, 44)])
    cel(d, door, (60, 90, 96), sh=None, lw=1.0, line_color=GILT)
    leaf = Poly([m.at(-1.4, y1, 18), m.at(-1.62, y1 + 0.35, 17), m.at(-1.62, y1 + 0.35, 43), m.at(-1.4, y1, 44)])
    cel(d, leaf, LACQUER_LIT, sh=None, lw=1.1)
    lx, ly = m.at(-1.51, y1 + 0.17, 32)
    Ell(lx, ly, 2.0, 3.0).draw(d, fill=None, outline=GILT, width=0.8)
    # the roof's rail and the coachman's empty box at its front
    d.line([m.at(x0 + 0.05, y0 + 0.05, 52), m.at(x1 - 0.05, y0 + 0.05, 52), m.at(x1 - 0.05, y1 - 0.05, 52)], fill=GILT, width=1.0)
    box(d, m, -0.45, -1.0, -0.1, -0.4, 26, 36, LACQUER, top=LACQUER_LIT, lw=1.1)
    # the coachman's tall hat, left on his box: whoever drove this is gone
    hx_, hy_ = m.at(-0.3, -0.75, 36)
    cel(d, Ell(hx_, hy_, 7, 2.4), (40, 36, 50), sh=None, lw=1.0, line_color=(20, 18, 26))
    cel(d, Poly([(hx_ - 4.5, hy_), (hx_ + 4.5, hy_), (hx_ + 4, hy_ - 11), (hx_ - 4, hy_ - 11)]), (44, 40, 56), sh=(1.6, 0),
        tone=(30, 28, 40), hi=(0.8, 0), hi_tone=(90, 84, 110), lw=1.0, line_color=(20, 18, 26))
    d.line([(hx_ - 4.4, hy_ - 2.5), (hx_ + 4.4, hy_ - 2.5)], fill=(150, 40, 50), width=1.4)
    # the lamp on its front corner, lit
    px, py = m.at(-0.42, -0.28, 44)
    stroke(d, [m.at(-0.45, -0.3, 30), (px, py)], 1.4, IRON)
    _lantern(d, g, px, py, 0.9)
    # the shafts lying on the ground before it, the near wheels
    for yy in (-1.0, -0.4):
        stroke(d, [m.at(-0.3, yy, 12), m.at(0.42, yy, 1)], 2.4, LACQUER)
    for (x, r) in ((-1.9, 17), (-0.2, 12)):
        wx, wy = m.at(x, -0.25, r)
        _wheel(d, wx, wy, r)
    if g is not None:
        glow_shape(g, door, GHOST, 220)
        dx, dy = m.at(-1.17, y1, 31)
        glow_dot(g, dx, dy, 18, (150, 255, 230), core=(230, 255, 250))


# -- The derelict carousel ----------------------------------------------------------------------------------

def _horse(d, x, y, face, col=HORSE):
    """A carousel horse in profile, its middle at (x, y), facing right (`face` 1) or left (-1), prancing: its body, neck
    and head, a red saddle, legs tucked and kicked."""
    f = face
    for (u, kx, ky) in ((-6, -4, 9), (6, 6, 6)):
        cel(d, Limb([(x + f * u, y + 2), (x + f * (u + kx * 0.5), y + 7), (x + f * (u + kx), y + ky)], [2.0, 1.6, 1.3]), shade(col, 0.4),
            sh=None, lw=0.8)
    cel(d, Ell(x, y, 9, 5), col, sh=(0.0, -1.5), lw=1.0)
    cel(d, Limb([(x + f * 6, y - 2), (x + f * 9, y - 9), (x + f * 13, y - 10)], [3.4, 3.0, 2.4]), col, sh=None, lw=1.0)
    cel(d, Ell(x + f * 14, y - 9, 3.4, 2.4), col, sh=None, lw=0.9)
    d.line([(x + f * 6, y - 6), (x + f * 9, y - 12)], fill=(120, 70, 60), width=1.6)
    cel(d, Poly([(x - 4, y - 5), (x + 3, y - 5), (x + 2, y + 1), (x - 3, y + 1)]), STRIPE_RED, sh=None, lw=0.8)
    stroke(d, [(x - f * 9, y - 1), (x - f * 13, y + 5)], 1.6, (120, 70, 60))


@curio("hollow_carousel", size=(108, 140), anchor=(54, 124), cells=rect(2, 2), lands=(), many=2,
       frames=6, fps=4,
       lights=[dict(x=0, y=-6, w=100, rgb=(1.0, 0.72, 0.4), a=0.35, mode="flicker")])
def hollow_carousel(d, g, m):
    """A derelict carousel: a round deck, a centre pole, a striped canopy with a valance of scallops and lamps round its
    rim, and four horses on their poles going round and up and down (a quarter turn over its six frames)."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 4, 42, 16, 56)
    drum(d, m, -0.5, -0.5, 0.9, 0, 6, (120, 96, 84), lw=1.3)
    turn = m.phase * math.pi / 2
    R = 0.62
    horses = []
    for k in range(4):
        a = turn + k * math.pi / 2 + 0.4
        hx, hy = -0.5 + R * math.cos(a), -0.5 + R * math.sin(a)
        bob = 6.0 * math.sin(4 * a)
        horses.append((hx + hy, hx, hy, bob, a))
    horses.sort()
    top = 60

    def one(hx, hy, bob, a):
        bx, by = m.at(hx, hy, 6)
        tx, ty = m.at(hx, hy, top)
        d.line([(bx, by), (tx, ty)], fill=GILT, width=1.6)
        # going round counter to the clock as the screen sees it: the near ones go right, the far ones left
        face = 1 if (math.cos(a) - math.sin(a)) < 0 else -1
        _horse(d, bx, by - 24 - bob, face)
    for (_, hx, hy, bob, a) in horses[:2]:
        one(hx, hy, bob, a)
    px, py = m.at(-0.5, -0.5, 6)
    cel(d, RRect(px - 4, py - top + 6, px + 4, py, 1.5), (160, 120, 90), sh=(1.5, 0), lw=1.1)
    for (_, hx, hy, bob, a) in horses[2:]:
        one(hx, hy, bob, a)
    # the canopy: a cone of stripes over a band, scallops and lamps round its rim
    tx, ty = m.at(-0.5, -0.5, top)
    rx, ry = 34, 17
    band = Poly(arc_pts(tx, ty, rx, ry, 0, 180, 18) + arc_pts(tx, ty - 7, rx, ry, 180, 0, 18))
    cel(d, band, STRIPE_CREAM, sh=(4.0, 0), tone=shade(STRIPE_CREAM, 0.6), lw=1.3, line_color=ink(STRIPE_RED))
    cone = Poly(arc_pts(tx, ty - 7, rx + 2, ry + 1, 0, 180, 18) + [(tx, ty - 40)])
    cone.draw(d, fill=STRIPE_CREAM)

    def stripes(L):
        for i in range(0, 12, 2):
            a0, a1 = math.radians(i * 15), math.radians((i + 1) * 15)
            L.polygon([(tx, ty - 40), (tx + (rx + 2) * math.cos(a0), ty - 7 + (ry + 1) * math.sin(a0)),
                       (tx + (rx + 2) * math.cos(a1), ty - 7 + (ry + 1) * math.sin(a1))], fill=STRIPE_RED)
        L.polygon([(tx, ty - 40), (tx + 40, ty - 6), (tx + 40, ty + 20)], fill=(40, 30, 60, 60))
    clipped(d, cone, stripes)
    cone.draw(d, fill=None, outline=ink(STRIPE_RED), width=1.3)
    for i in range(10):
        a = math.radians(9 + i * 18)
        sx, sy = tx + rx * math.cos(a), ty + ry * math.sin(a)
        Poly(arc_pts(sx, sy, 3.8, 3.0, 0, 180, 6)).draw(d, fill=STRIPE_RED if i % 2 else STRIPE_CREAM, outline=ink(STRIPE_RED), width=0.7)
        if i % 2 == 0:
            lit_ = (i // 2 + m.frame) % 3 != 0
            cel(d, Ell(sx, sy - 3.5, 1.8, 1.8), LAMP if lit_ else (110, 80, 60), sh=None, lw=0.6, line_color=(90, 60, 40))
    # a cobweb strung from the canopy's rim to the pole, the dust of years
    wx_, wy_ = tx - rx * 0.86, ty + ry * 0.45
    for k_ in range(4):
        d.line([(wx_, wy_), (wx_ + 6 + k_ * 3, wy_ + 4 + k_ * 5)], fill=(220, 220, 230), width=0.5)
    for r_ in (3, 6, 9):
        d.line([(wx_ + 0.6 * r_, wy_ + 0.5 * r_), (wx_ + 1.0 * r_, wy_ + 0.9 * r_), (wx_ + 1.0 * r_, wy_ + 1.5 * r_)], fill=(220, 220, 230),
               width=0.5)
    cel(d, Ell(tx, ty - 41, 2.6, 2.6), GILT, sh=None, lw=0.8)
    stroke(d, [(tx, ty - 42), (tx, ty - 46)], 1.2, GILT)
    cel(d, Poly([(tx, ty - 46), (tx + 9, ty - 44), (tx, ty - 41)]), STRIPE_RED, sh=None, lw=0.7)
