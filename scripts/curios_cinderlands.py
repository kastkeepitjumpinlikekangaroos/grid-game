"""The Cinderlands' curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The
Cinderlands lie under a volcano's smoke: what stands in them was thrown up by the fire, or is what it left.

- **The obsidian shard**, on the glass: a blade of black glass as tall as a house leaning out of the ground, a glint
  running down its edge, heat shimmering off it.
- **The fumarole**, on the basalt: a cone of yellow-crusted rock, a dull fire in its throat, puffing smoke and embers.
- **The ashen sentinel**, in the ash dunes: a figure of ash and stone sunk to its waist, its face and one arm raised
  to the sky, ash blowing off it.
- **The spatter cone**, out in the lava: a small black cone, a fountain of lava rising out of it and falling back
  (five frames), embers off it.
- **The burnt-out hut**, in the burnt land: charred posts, a fallen roof beam, a kettle on a hearth still
  smouldering, smoke and embers rising.
- **The ember clutch**, anywhere: a nest of black glass with three great eggs in it, each glowing from inside in
  turn (six frames)."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, blob, box, cel, clipped, curio, drum, flame,  # noqa: F401
                                glow_dot, glow_shape, ink, lathe, lit, mix, over, pool, rect, shade, stroke)
from generate_landmarks import band, bez, clip_to, done, mask_of  # noqa: F401
from landmarks_cinderlands import (BASALT, BASALT_DARK, BASALT_LIT, FIRE_ORANGE, FIRE_RED, FIRE_WHITE, FIRE_YELLOW,
                                   IRON, IRON_DARK, IRON_LIT, MOLTEN, MOLTEN_HOT)

GLASS = (44, 36, 58)            # obsidian
GLASS_LIT = (96, 84, 124)
GLASS_DARK = (24, 20, 34)
GLASS_SHEEN = (176, 164, 214)
SULPHUR = (226, 204, 84)
SULPHUR_DARK = (170, 140, 52)
ASH = (150, 140, 142)
ASH_LIT = (186, 178, 178)
ASH_DARK = (110, 100, 108)
STONE = (112, 102, 110)
CHAR = (46, 36, 36)
CHAR_LIT = (84, 64, 56)
LAVA_PALE = (255, 170, 80)
CRUST = (60, 40, 40)
HEAT = (1.0, 0.56, 0.24)


def _shard(d, x, y, half, h, lean, col=GLASS):
    """A blade of obsidian standing on (x, y), `half` wide at its foot, `h` tall, its tip `lean` to the side: its lit
    face to the left of its ridge, its dark one to the right, a sheen down its ridge. Returns its ridge (foot, tip)."""
    tip = (x + lean, y - h)
    foot = (x - half * 0.15, y + half * 0.25)
    left = Poly([(x - half, y), foot, tip])
    right = Poly([foot, (x + half, y - half * 0.2), tip])
    cel(d, left, mix(col, GLASS_LIT, 0.6), sh=None, lw=1.2, line_color=GLASS_DARK)
    cel(d, right, GLASS_DARK, sh=None, lw=1.2, line_color=GLASS_DARK)
    d.line([foot, tip], fill=GLASS_SHEEN, width=1.0)
    return foot, tip


# -- The obsidian shard -------------------------------------------------------------------------------------

GLASS_MID = (70, 58, 92)
GLASS_INK = (16, 12, 24)
EMBER = (255, 120, 40)


def _blade(L, x, y, half, h, lean, ripples=2):
    """A blade of obsidian drawn on a layer (the caller finishes it): a lit face left of its ridge with a mirror's
    streak down it and ripples of the glass's fracture across it, a narrow bright facet along the ridge, its far face
    dark with the lava's light caught low in it. Returns its ridge (foot, tip)."""
    tip = (x + lean, y - h)
    foot = (x - half * 0.15, y + half * 0.25)
    rfoot = (x + half, y - half * 0.2)
    left = Poly([(x - half, y), foot, tip])
    right = Poly([foot, rfoot, tip])
    left.draw(L, fill=GLASS_MID)
    right.draw(L, fill=GLASS_DARK)
    # the lava's light caught low on the far face
    clipped(L, right, lambda Q: Poly([foot, rfoot, (rfoot[0] - half * 0.1, rfoot[1] - h * 0.1), (foot[0] + half * 0.1, foot[1] - h * 0.16)]).draw(
        Q, fill=(84, 34, 46)))
    clipped(L, right, lambda Q: Q.line([(foot[0] + half * 0.3, foot[1] - 2), (rfoot[0] - 1, rfoot[1] - 2)], fill=(210, 90, 50), width=1.2))
    # the bright facet along the ridge, and a mirror's streak down the lit face
    Poly([foot, tip, (foot[0] + (tip[0] - foot[0]) * 0.1 - half * 0.22, foot[1] + (tip[1] - foot[1]) * 0.1)]).draw(L, fill=GLASS_LIT)
    L.line([(foot[0] - half * 0.55 + (tip[0] - foot[0]) * 0.18, foot[1] + (tip[1] - foot[1]) * 0.18),
            (foot[0] - half * 0.12 + (tip[0] - foot[0]) * 0.7, foot[1] + (tip[1] - foot[1]) * 0.7)], fill=GLASS_SHEEN, width=max(0.8, half * 0.12))
    # fracture ripples: arcs across the lit face
    for k in range(ripples):
        t = 0.3 + 0.25 * k
        cx_, cy_ = foot[0] + (tip[0] - foot[0]) * t, foot[1] + (tip[1] - foot[1]) * t
        clipped(L, left, lambda Q, cx_=cx_, cy_=cy_: Q.line(arc_pts(cx_, cy_, half * 0.9, half * 0.5, 110, 200, 6), fill=GLASS, width=0.8))
    return foot, tip


@curio("cinderlands_shard", size=(80, 144), anchor=(40, 128), cells=rect(1, 1), lands=("glass",), many=5,
       glow=dict(period=2600, lo=0.0, hi=1.0),
       lights=[dict(x=0, y=-2, w=60, rgb=(0.8, 0.6, 1.0), a=0.25, mode="pulse")],
       emit=[dict(x=4, y=-60, sx=8, sy=30, kind="motes", rate=1.5, rgb=HEAT)])
def cinderlands_shard(d, g, m):
    """A blade of obsidian as tall as a house standing out of the ground, leaning, two lesser shards at its foot and
    chips of glass round it; a glint running down its edge (its glow). Redrawn (the sprite quality pass, 2026-12-11) as
    glass: a lit face with a mirror's streak and the ripples of its fracture, a bright facet down its ridge, its far face
    black with the lava's red caught low in it, embers in the cracks at its foot; and a pick left stuck in the glass by
    whoever tried to quarry it."""
    x, y = m.at(0, 0)
    pool(d, x + 3, y + 2, 20, 8, 66)
    done(d, lambda L: _blade(L, x - 11, y - 2, 8, 38, -12, 1), rim=0, deep=0, lw=1.3, line=GLASS_INK)
    foot, tip = _blade(d.sub(), x + 1, y, 18, 104, 12)
    done(d, lambda L: _blade(L, x + 1, y, 18, 104, 12, 3), rim=0.8, rim_k=0.6, deep=0, lw=1.5, line=GLASS_INK)
    done(d, lambda L: _blade(L, x + 13, y + 3, 7, 26, 8.8, 1), rim=0, deep=0, lw=1.2, line=GLASS_INK)
    # chips of glass round it, embers glowing in the cracks at its foot
    for (u, v) in ((-14, 4), (15, 6), (-3, 8), (8, 9)):
        cel(d, Poly([(x + u - 2.5, y + v), (x + u, y + v - 4), (x + u + 2.5, y + v)]), GLASS_LIT, sh=(1.2, 0), tone=GLASS_DARK, lw=0.7,
            line_color=GLASS_INK)
    for (u, v, ln) in ((-6, 3, 5), (5, 4, 4)):
        d.line([(x + u, y + v), (x + u + ln * 0.6, y + v - 1), (x + u + ln, y + v + 0.6)], fill=EMBER, width=1.0)
    # the quarrier's pick, stuck in the glass low on the lit face
    px, py = x - 7, y - 22
    stroke(d, [(px - 14, py + 13), (px + 1, py - 1)], 3.2, (60, 40, 32))
    stroke(d, [(px - 14, py + 13), (px + 1, py - 1)], 1.8, (150, 104, 66))
    cel(d, Poly([(px - 2, py - 4), (px + 5, py - 1), (px + 3, py + 2), (px - 1, py + 1)]), (130, 132, 150), sh=(1.0, 0), lw=0.8,
        line_color=GLASS_INK)
    if g is not None:
        # the glint: a line of light down its ridge and a star of it two thirds of the way up
        d_ = [(foot[0] + (tip[0] - foot[0]) * t, foot[1] + (tip[1] - foot[1]) * t) for t in (0.1, 0.9)]
        g.line(d_, fill=(220, 200, 255), width=1.4)
        gx, gy = foot[0] + (tip[0] - foot[0]) * 0.62, foot[1] + (tip[1] - foot[1]) * 0.62
        glow_dot(g, gx, gy, 9, (210, 180, 255), core=(255, 255, 255))
        g.line([(gx - 6, gy), (gx + 6, gy)], fill=(255, 255, 255), width=0.8)
        g.line([(gx, gy - 8), (gx, gy + 8)], fill=(255, 255, 255), width=0.8)


# -- The fumarole -------------------------------------------------------------------------------------------

@curio("cinderlands_fumarole", size=(96, 92), anchor=(48, 76), cells=rect(2, 2), lands=("basalt",), many=5,
       glow=dict(period=1700, lo=0.3, hi=1.0),
       lights=[dict(x=0, y=-12, w=80, rgb=(1.0, 0.55, 0.25), a=0.35, mode="flicker")],
       emit=[dict(x=0, y=-46, sx=4, sy=3, kind="mist", rate=3.0, rgb=(0.80, 0.78, 0.62)),
             dict(x=0, y=-42, sx=4, sy=3, kind="embers", rate=1.2, rgb=(1.0, 0.6, 0.22))])
def cinderlands_fumarole(d, g, m):
    """A squat cone of piled basalt crusted yellow round its mouth, sulphur grown in crystals on its lip, a dull fire
    in its throat and in the cracks down its flank, smoke and embers puffing out of it; a sack of sulphur gathered from
    it at its foot with the scoop stuck in it (redrawn in the sprite quality pass, 2026-12-11)."""
    cx, cy = m.at(-0.5, -0.5)
    pool(d, cx + 4, cy + 3, 36, 14, 60)
    prof = [(0, 34), (8, 28), (18, 19), (30, 12), (36, 10), (36, 7)]
    top = cy - 36

    def cone(L):
        mass = lathe(L, m, -0.5, -0.5, prof, BASALT, dark=BASALT_DARK, top=BASALT_LIT, lw=0.1, rings=())
        # the stones it is piled of: each lit along its top, dark under, in courses up the cone
        def stones(Q):
            for (z, r, n) in ((4, 31, 6), (13, 24, 5), (23, 16, 4)):
                for i in range(n):
                    a = math.radians(14 + i * 152.0 / (n - 1))
                    sx, sy = cx + r * math.cos(a), cy - z + r * 0.5 * math.sin(a)
                    w = r * 0.32
                    col = BASALT_LIT if math.cos(a) < -0.3 else (BASALT if math.cos(a) < 0.4 else BASALT_DARK)
                    cel(Q, Ell(sx, sy, w, 4.6), col, sh=(0, 1.6), tone=BASALT_DARK, line=True, line_color=(28, 22, 34), lw=0.7)
                    Q.line(arc_pts(sx, sy, w - 1, 3.6, 200, 300, 5), fill=lit(col, 0.6), width=0.7)
        clip_to(L, mass, stones)
        # cracks down its flank, fire in them
        for (u, z0, z1) in ((-10, 30, 6), (12, 26, 10)):
            pts = [(cx + u * 0.5, top + 36 - z0), (cx + u * 0.8 + 2, top + 36 - (z0 + z1) / 2), (cx + u, top + 36 - z1)]
            L.line(pts, fill=(40, 16, 18), width=2.2)
            L.line(pts, fill=EMBER, width=1.0)
    done(d, cone, rim=0.8, rim_k=0.6, deep=1.2, deep_k=0.6, lw=1.5, line=(26, 20, 32))
    # sulphur crust lapping down from the mouth, crystals on its lip, streaks of it lower
    def crust(L):
        blob(L, [Ell(cx - 8, top + 3, 9, 4), Ell(cx + 6, top + 4, 10, 4.5), Ell(cx - 1, top + 6, 8, 4)], SULPHUR, sh=(2.0, 1.0),
             tone=SULPHUR_DARK, line=False)
        for (u, v, h) in ((-12, 2, 5), (-7, 5, 4), (10, 2, 6), (14, 5, 4), (3, 7, 3.5)):
            cel(L, Poly([(cx + u - 1.6, top + v), (cx + u - 0.4, top + v - h), (cx + u + 1.6, top + v)]), (250, 236, 120), sh=(0.8, 0),
                tone=SULPHUR_DARK, line=False)
    done(d, crust, rim=0.6, rim_k=0.6, deep=0, lw=1.0, line=(110, 84, 30))
    for (u, v, r) in ((-20, 14, 3.5), (16, 12, 3.0), (-6, 18, 2.4), (24, 20, 2.2)):
        cel(d, Ell(cx + u, top + v, r, r * 0.6), SULPHUR, sh=(0.6, 0.4), tone=SULPHUR_DARK, lw=0.7, line_color=(110, 84, 30))
    # the throat: dark, a fire low in it
    mouth = Ell(cx, top, 9, 4.2)
    cel(d, mouth, (40, 24, 30), sh=None, lw=1.0)
    Ell(cx + 1, top + 1, 5.5, 2.4).draw(d, fill=(170, 60, 30))
    Ell(cx + 1, top + 1.2, 3.0, 1.2).draw(d, fill=FIRE_ORANGE)
    # the sack of sulphur at its foot, the scoop stuck in it
    kx, ky = m.at(0.25, 0.1)

    def sack(L):
        cel(L, Poly([(kx - 7, ky), (kx - 8, ky - 8), (kx - 5, ky - 12), (kx + 5, ky - 12), (kx + 8, ky - 7), (kx + 7, ky)]), (176, 150, 110),
            sh=(2.4, 0.6), tone=(132, 108, 82), line=False)
        Ell(kx, ky - 12, 5.2, 2.0).draw(L, fill=SULPHUR)
        L.line([(kx - 6, ky - 9), (kx + 6, ky - 9)], fill=(132, 108, 82), width=0.8)
        stroke(L, [(kx + 1, ky - 12), (kx + 6, ky - 22)], 1.6, (120, 84, 56))
        Ell(kx + 0.5, ky - 12.5, 2.0, 1.2).draw(L, fill=(150, 150, 166))
    done(d, sack, rim=0.5, rim_k=0.5, deep=0, lw=1.1, line=(60, 44, 36))
    if g is not None:
        glow_shape(g, Ell(cx + 1, top + 1, 6.5, 2.8), FIRE_ORANGE, 220)
        glow_dot(g, cx, top - 3, 13, (255, 110, 40))
        for (u, z0, z1) in ((-10, 30, 6), (12, 26, 10)):
            g.line([(cx + u * 0.5, top + 36 - z0), (cx + u * 0.8 + 2, top + 36 - (z0 + z1) / 2), (cx + u, top + 36 - z1)],
                   fill=(255, 120, 40, 220), width=1.6)


# -- The ashen sentinel -------------------------------------------------------------------------------------

@curio("cinderlands_sentinel", size=(110, 126), anchor=(66, 110), cells=rect(2, 1), lands=("ashdunes",), many=5,
       emit=[dict(x=-30, y=-80, sx=10, sy=24, kind="motes", rate=2.0, rgb=(0.66, 0.62, 0.62))])
def cinderlands_sentinel(d, g, m):
    """A king of stone sunk to his waist in a dune of ash, turned three-quarters to the light, his crowned head thrown
    back and one arm raised high, his hand open to the sky; his other hand on the ash, ash blowing off him. Redrawn (the
    sprite quality pass, 2026-12-11) as cut stone in planes (his chest lit, his flank in shade), the fire still alive in
    the cracks through him, a broken crown on his brow, the dune lit along its crests."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 4, cy + 3, 40, 14, 56)
    STONE_LIT = (168, 156, 160)
    STONE_SHADE = (78, 70, 84)
    INK = (34, 26, 36)
    cracks = []

    def crack(L, pts):
        L.line(pts, fill=(44, 18, 20), width=2.0)
        L.line(pts, fill=EMBER, width=0.9)
        cracks.append(pts)
    # the arm on the ash, behind the body
    def back_arm(L):
        cel(L, Limb([(cx + 6, cy - 40), (cx + 18, cy - 24), (cx + 26, cy - 9)], [4.6, 3.8, 3.4]), STONE_SHADE, sh=(1.2, 0), tone=shade(STONE_SHADE, 0.6),
            line=False)
        cel(L, Poly([(cx + 21, cy - 9), (cx + 32, cy - 10), (cx + 33, cy - 6), (cx + 22, cy - 5)]), STONE_SHADE, sh=None, line=False)
    done(d, back_arm, rim=0, deep=0, lw=1.2, line=INK)

    # the body leaning back: its chest a lit plane on the left, its flank a plane in shade, cracks of fire through it
    def body(L):
        body = Poly([(cx - 18, cy - 2), (cx - 20, cy - 20), (cx - 17, cy - 38), (cx - 8, cy - 48), (cx + 4, cy - 47),
                     (cx + 10, cy - 36), (cx + 11, cy - 16), (cx + 12, cy - 2)])
        body.draw(L, fill=STONE)
        Poly([(cx - 18, cy - 2), (cx - 20, cy - 20), (cx - 17, cy - 38), (cx - 8, cy - 48), (cx - 4, cy - 47), (cx - 6, cy - 30),
              (cx - 2, cy - 16), (cx - 3, cy - 2)]).draw(L, fill=STONE_LIT)
        Poly([(cx + 4, cy - 47), (cx + 10, cy - 36), (cx + 11, cy - 16), (cx + 12, cy - 2), (cx + 5, cy - 2), (cx + 4, cy - 24)]).draw(
            L, fill=STONE_SHADE)
        # the line of a girdle and a fold of his robe
        L.line([(cx - 19, cy - 14), (cx - 4, cy - 12), (cx + 11, cy - 15)], fill=STONE_SHADE, width=1.2)
        L.line([(cx - 19, cy - 15.2), (cx - 4, cy - 13.2)], fill=lit(STONE_LIT, 0.5), width=0.7)
        crack(L, [(cx - 12, cy - 40), (cx - 6, cy - 32), (cx - 9, cy - 22), (cx - 4, cy - 14)])
        crack(L, [(cx + 6, cy - 30), (cx + 3, cy - 22), (cx + 7, cy - 12)])
    done(d, body, rim=1.0, rim_k=0.6, deep=1.2, deep_k=0.6, lw=1.5, line=INK)

    # the head thrown back, its face up to the left, a broken crown on its brow
    def head(L):
        head = Poly([(cx - 14, cy - 50), (cx - 18, cy - 58), (cx - 17, cy - 66), (cx - 10, cy - 71), (cx - 2, cy - 68),
                     (cx + 1, cy - 59), (cx - 3, cy - 50)])
        cel(L, head, STONE, sh=(3.0, 0.0), tone=STONE_SHADE, hi=(1.4, 0.4), hi_tone=STONE_LIT, line=False)
        cel(L, Poly([(cx - 17, cy - 64), (cx - 22, cy - 63), (cx - 18, cy - 60)]), STONE_LIT, sh=None, line=False)
        L.line([(cx - 16, cy - 61), (cx - 12, cy - 62)], fill=INK, width=1.0)
        L.line([(cx - 13, cy - 56), (cx - 10, cy - 54)], fill=STONE_SHADE, width=0.9)
        # the crown: a band round the back of his head, its points broken
        band_ = Poly([(cx - 12, cy - 70), (cx - 2, cy - 67), (cx + 1, cy - 62), (cx - 1, cy - 60), (cx - 4, cy - 64), (cx - 12, cy - 66)])
        cel(L, band_, (176, 136, 72), sh=(1.2, 0), tone=(120, 86, 52), line=False)
        for (u, v, h) in ((-10, -69, 5), (-5, -68, 4), (0, -64, 3)):
            Poly([(cx + u - 1.6, cy + v + 0.6), (cx + u - 0.4, cy + v - h), (cx + u + 1.4, cy + v + 0.4)]).draw(L, fill=(176, 136, 72))
        crack(L, [(cx - 6, cy - 68), (cx - 8, cy - 62), (cx - 5, cy - 56)])
    done(d, head, rim=0.8, rim_k=0.6, deep=1.0, deep_k=0.6, lw=1.4, line=INK)

    # the arm raised high, its hand open
    def arm(L):
        cel(L, Limb([(cx - 10, cy - 44), (cx - 22, cy - 66), (cx - 28, cy - 92)], [5.4, 4.2, 3.4]), STONE, sh=(1.8, 0.0),
            tone=STONE_SHADE, hi=(1.2, 0), hi_tone=STONE_LIT, line=False)
        crack(L, [(cx - 17, cy - 58), (cx - 21, cy - 70), (cx - 20, cy - 76)])
        hx, hy = cx - 29, cy - 96
        for (a, ln) in ((-150, 9), (-115, 11), (-90, 11.5), (-65, 10), (-20, 7)):
            t = math.radians(a)
            stroke(L, [(hx, hy), (hx + math.cos(t) * ln, hy + math.sin(t) * ln)], 2.0, STONE_LIT if a < -100 else STONE)
        cel(L, Ell(hx, hy, 4.2, 4.2), STONE_LIT, sh=(1.0, 0), tone=STONE, line=False)
    done(d, arm, rim=0.6, rim_k=0.5, deep=0.8, deep_k=0.6, lw=1.1, line=INK)

    # the dune he is sunk in, over his waist: its crests lit, ripples down its lee
    dune = [Ell(cx - 4, cy - 2, 34, 11), Ell(cx - 22, cy + 1, 18, 8), Ell(cx + 20, cy + 1, 18, 8), Ell(cx + 2, cy - 8, 18, 7)]

    def ash(L):
        blob(L, dune, ASH, sh=(4.0, 3.0), tone=ASH_DARK, line=False)
        mk = L.sub()
        for s_ in dune:
            s_.draw(mk, fill=(255, 255, 255))
        hl = L.sub()
        for (u, v, rx, ry) in ((-14, -9, 18, 3.2), (4, -13, 12, 2.6), (-30, -3, 8, 2.4)):
            Ell(cx + u, cy + v, rx, ry).draw(hl, fill=ASH_LIT)
        L.merge(hl, clip=mk)
        for (u, v) in ((-18, -2), (6, 2), (20, -3), (-4, 5)):
            L.line([(cx + u - 6, cy + v), (cx + u, cy + v - 1.2), (cx + u + 6, cy + v)], fill=ASH_DARK, width=0.8)
    done(d, ash, rim=0, deep=0, lw=1.2, line=ink(ASH))


# -- The spatter cone ---------------------------------------------------------------------------------------

@curio("cinderlands_spatter", size=(80, 124), anchor=(40, 106), cells=rect(1, 1), lands=("lavafield",), many=4,
       on="water", frames=5, fps=6,
       lights=[dict(x=0, y=-4, w=90, rgb=(1.0, 0.5, 0.2), a=0.45, mode="flicker")],
       emit=[dict(x=0, y=-60, sx=10, sy=14, kind="embers", rate=2.5, rgb=(1.0, 0.62, 0.24))])
def cinderlands_spatter(d, g, m):
    """A small black cone standing in the lava, a crust round its foot cracked with fire, a fountain of lava rising out
    of its mouth and falling back in gobbets (the fountain painted in the fire's colours: lit in its own picture).
    Redrawn (the sprite quality pass, 2026-12-11) as a beat in five: the mouth swelling, a jet bursting up and throwing
    gobbets out, the jet at its height, falling back while the gobbets arc down, the last of them landing on the cone
    and hissing in the lava round it; the cone of spatter lit on its left, fresh lava glowing down it."""
    x, y = m.at(0, 0)
    f = m.frame
    # the crust ring on the lava round its foot: black plates of cooled lava, fire in the cracks between them
    def crust(L):
        Ell(x, y + 1, 26, 10).draw(L, fill=LAVA_PALE)
        cel(L, Ell(x, y, 22, 8.6), CRUST, sh=(-2.0, -1.0), tone=mix(CRUST, BASALT_LIT, 0.5), line=False)
        for k in range(7):
            a = math.radians(k * 51 + 12)
            L.line([(x + 9 * math.cos(a), y + 3.4 * math.sin(a)), (x + 21 * math.cos(a), y + 8.2 * math.sin(a))], fill=MOLTEN, width=1.0)
    done(d, crust, rim=0, deep=0, lw=1.0, line=(90, 30, 20))
    # the cone of spatter
    def cone(L):
        lathe(L, m, 0, 0, [(0, 19), (6, 15), (13, 9), (17, 6.5), (17, 4.5)], BASALT, dark=BASALT_DARK, top=BASALT_LIT, lw=0.1)
        for (u, v, r) in ((-11, -4, 2.6), (8, -9, 2.2), (-4, -12, 2.0), (12, -3, 2.4), (-14, -1, 2.0)):
            cel(L, Ell(x + u, y + v, r, r * 0.7), BASALT_LIT, sh=(0, 0.8), tone=BASALT_DARK, line=False)
    done(d, cone, rim=0.8, rim_k=0.6, deep=1.0, deep_k=0.6, lw=1.3, line=(26, 20, 32))
    top = y - 17
    Ell(x, top, 4.5, 2.0).draw(d, fill=MOLTEN)
    # streaks of fresh lava down the cone, longer as the fountain falls back over it
    run = (0.6, 0.5, 0.6, 0.85, 1.0)[f]
    for (u, ln) in ((-5, 9), (4, 12), (-1, 15)):
        pts = [(x + u * 0.6, top + 1), (x + u * 0.9, top + ln * run * 0.6), (x + u * 1.1, top + ln * run)]
        stroke(d, pts, 2.4, (150, 40, 20))
        stroke(d, pts, 1.3, MOLTEN)

    def gob(gx, gy, r, tail=None):
        if tail:
            stroke(d, [tail, (gx, gy)], r * 0.9, FIRE_ORANGE)
        cel(d, Ell(gx, gy, r, r * 1.1), FIRE_ORANGE, sh=(r * 0.4, r * 0.3), tone=FIRE_RED, lw=0.7, line_color=(130, 34, 18))
        Ell(gx - r * 0.3, gy - r * 0.35, r * 0.4, r * 0.4).draw(d, fill=FIRE_WHITE)
    # the fountain: swelling, bursting up, at its height, falling back, low
    h = (6, 40, 60, 34, 16)[f]
    w0 = (4.0, 3.4, 3.2, 3.6, 4.0)[f]
    w1 = (5.0, 4.2, 6.2, 5.6, 4.6)[f]
    if f == 0:
        # the mouth swelling: a low dome of lava welling up out of it
        Limb([(x, top), (x - 0.5, top - 14)], [3.6, 3.0]).draw(d, fill=FIRE_RED)
        cel(d, Ell(x - 1, top - 14, 4.0, 3.5), FIRE_ORANGE, sh=(1.2, 0.6), tone=FIRE_RED, lw=1.0, line_color=(130, 34, 18))
        Limb([(x, top), (x - 0.5, top - 12)], [2.0, 1.6]).draw(d, fill=FIRE_ORANGE)
        Ell(x - 2.0, top - 15, 1.4, 1.1).draw(d, fill=FIRE_YELLOW)
        Ell(x - 2.4, top - 15.4, 0.6, 0.5).draw(d, fill=FIRE_WHITE)
    else:
        col = Limb([(x, top), (x + 1, top - h * 0.5), (x - 1, top - h)], [w0, w0 + 1.0, w1 * 0.7])
        cel(d, col, FIRE_RED, sh=None, lw=1.0, line_color=(130, 34, 18))
        Limb([(x, top), (x + 1, top - h * 0.5), (x - 1, top - h)], [w0 * 0.6, w0 * 0.75, w1 * 0.45]).draw(d, fill=FIRE_ORANGE)
        Limb([(x, top - 2), (x + 0.5, top - h * 0.5)], [w0 * 0.3, w0 * 0.35]).draw(d, fill=FIRE_YELLOW)
        # its head, splashing out wider as it tops out
        spread = (0, 0.4, 1.0, 1.3, 0.8)[f]
        blob(d, [Ell(x - 1, top - h, w1, w1 * 0.8), Ell(x - 3 - 6 * spread, top - h + 2 + 2 * spread, 2.8 + 1.4 * spread, 2.6),
                 Ell(x + 2 + 6 * spread, top - h + 2 + 2 * spread, 2.8 + 1.4 * spread, 2.6)], FIRE_ORANGE, sh=(0, -1.2), tone=FIRE_YELLOW,
             lw=1.0, line_color=(130, 34, 18))
    if f == 0:
        # last beat's gobbets landed: hissing rings on the lava just off the crust
        for (u, v) in ((-21, 4), (20, 3.5), (-12, 8.5)):
            d.line(arc_pts(x + u, y + v, 3.0, 1.2, 0, 360, 10), fill=FIRE_YELLOW, width=0.8)
    # the gobbets thrown out of it: launched as it bursts, arcing out and down, landing on the cone and in the lava
    for (vx, vy, r) in ((-8.5, 27, 2.3), (-4.5, 33, 2.0), (-1.5, 36, 1.7), (3.0, 34, 2.1), (6.5, 29, 2.4), (10.0, 24, 1.8)):
        if f == 0:
            continue
        tau = f - 0.6
        up = vy * tau - 9.5 * tau * tau
        gx, gy = x + vx * tau, top - up
        if up < -12:
            continue
        pt = tau - 0.35
        tail = (x + vx * pt, top - (vy * pt - 9.5 * pt * pt))
        gob(gx, gy, r, tail)


# -- The burnt-out hut --------------------------------------------------------------------------------------

@curio("cinderlands_hut", size=(136, 112), anchor=(78, 96), cells=rect(3, 2), lands=("burnt",), many=5,
       glow=dict(period=1500, lo=0.35, hi=1.0),
       lights=[dict(x=16, y=-8, w=80, rgb=(1.0, 0.5, 0.22), a=0.35, mode="flicker")],
       emit=[dict(x=16, y=-36, sx=4, sy=3, kind="mist", rate=2.0, rgb=(0.55, 0.52, 0.52)),
             dict(x=-40, y=-30, sx=16, sy=8, kind="embers", rate=1.5, rgb=(1.0, 0.56, 0.22))])
def cinderlands_hut(d, g, m):
    """What the fire left of a hut: its stone chimney still standing over its hearth, its corner posts charred to stumps
    of all heights with embers alive in their broken tops, a stub of plank wall, its rafters fallen across it, ash
    heaped on its floor; on the hearth a kettle, the embers under it still alive and steam off it (redrawn in the sprite
    quality pass, 2026-12-11: the char cracked in squares and glowing where it broke, the chimney's stones lit on their
    tops)."""
    cx, cy = m.at(-1.0, -0.5)
    pool(d, cx + 4, cy + 4, 52, 20, 50)
    CHAR_INK = (20, 14, 16)
    # the floor of ash and cinders, its boards' charred ends showing through
    floor = Poly([m.at(-2.4, -1.4), m.at(0.4, -1.4), m.at(0.4, 0.4), m.at(-2.4, 0.4)])

    def ground(L):
        floor.draw(L, fill=mix(ASH_DARK, CHAR, 0.4))
        clipped(L, floor, lambda Q: [Q.line([m.at(-2.4, -1.2 + k * 0.32), m.at(0.4, -1.2 + k * 0.32)], fill=CHAR, width=1.2) for k in range(6)])
        clipped(L, floor, lambda Q: [Ell(*m.at(u, v), 2.0, 1.0).draw(Q, fill=EMBER) for (u, v) in ((-1.9, 0.0), (-0.6, 0.2), (0.1, -0.2))])
    done(d, ground, rim=0, deep=0, lw=1.0, line=ink(ASH_DARK))

    def post(L, px, py, h, w=3.2):
        stroke(L, [m.at(px, py, 0), m.at(px, py, h)], w * 2, CHAR)
        stroke(L, [m.at(px - 0.03, py, 0), m.at(px - 0.03, py, h * 0.9)], w * 0.7, CHAR_LIT)
        tx, ty = m.at(px, py, h)
        Poly([(tx - w, ty + 1), (tx - w * 0.3, ty - 3), (tx + w * 0.6, ty), (tx + w, ty + 1)]).draw(L, fill=CHAR)
        # the char cracked across, and fire alive in its broken top
        for k in (0.3, 0.55, 0.8):
            x_, y_ = m.at(px, py, h * k)
            L.line([(x_ - w * 0.8, y_), (x_ + w * 0.8, y_ + 0.6)], fill=CHAR_INK, width=0.7)
        L.line([(tx - w * 0.8, ty + 0.6), (tx - w * 0.3, ty - 2.2), (tx + w * 0.6, ty + 0.2)], fill=EMBER, width=1.0)
    # the far posts and the stub of the back wall between them
    done(d, lambda L: post(L, -2.3, -1.3, 44), rim=0, deep=0, lw=1.2, line=CHAR_INK)
    wall = Poly([m.at(-2.3, -1.3, 0), m.at(-0.9, -1.3, 0), m.at(-0.9, -1.3, 10), m.at(-1.3, -1.3, 16), m.at(-1.8, -1.3, 24),
                 m.at(-2.3, -1.3, 30)])

    def planks(L):
        wall.draw(L, fill=CHAR_LIT)
        clipped(L, wall, lambda Q: [Q.line([m.at(-2.3, -1.3, z), m.at(-0.9, -1.3, z)], fill=CHAR, width=0.9) for z in (7, 14, 21)])
        L.line([m.at(-1.3, -1.3, 15.5), m.at(-1.8, -1.3, 23.5)], fill=EMBER, width=1.0)
    done(d, planks, rim=0, deep=0, lw=1.2, line=CHAR_INK)
    # the chimney, standing whole behind the hearth: stones in courses, each lit along its top, soot up its face
    def chimney(L):
        _, lf, rf = box(L, m, -0.48, -1.42, 0.2, -1.12, 0, 52, BASALT, top=BASALT_LIT, left=mix(BASALT, BASALT_LIT, 0.4),
                        right=BASALT_DARK, lw=0, line=False)
        for j in range(1, 9):
            z = j * 6.2
            L.line([m.at(-0.48, -1.12, z), m.at(0.2, -1.12, z), m.at(0.2, -1.42, z)], fill=BASALT_DARK, width=0.8)
            L.line([m.at(-0.48, -1.12, z + 0.9), m.at(0.2, -1.12, z + 0.9)], fill=BASALT_LIT, width=0.6)
            for k in ((0.25, 0.58) if j % 2 else (0.42,)):
                L.line([m.at(-0.48 + k * 0.68, -1.12, z - 6.2), m.at(-0.48 + k * 0.68, -1.12, z)], fill=BASALT_DARK, width=0.7)
        clipped(L, lf, lambda Q: Poly([m.at(-0.3, -1.12, 14), m.at(0.0, -1.12, 14), m.at(-0.05, -1.12, 40), m.at(-0.2, -1.12, 44)]).draw(
            Q, fill=(40, 34, 44, 160)))
        _, _, _ = box(L, m, -0.52, -1.46, 0.24, -1.08, 52, 55, BASALT_LIT, lw=0, line=False)
    done(d, chimney, rim=0.8, rim_k=0.6, deep=1.0, deep_k=0.6, lw=1.3, line=(26, 20, 32))
    # the roof fallen in: charred rafters from the back wall's top down across the floor, broken off short
    roof = Poly([m.at(-2.35, -1.2, 40), m.at(-1.1, -1.2, 22), m.at(-0.6, -0.2, 2), m.at(-1.2, 0.0, 2), m.at(-2.35, -0.1, 8)])

    def rafters(L):
        clipped(L, roof, lambda Q: [stroke(Q, [m.at(-2.35 + k * 0.28, -1.2, 40 - k * 5), m.at(-2.35 + k * 0.28 + 0.4, 0.1, 2)], 3.4, CHAR)
                                    for k in range(5)])
        clipped(L, roof, lambda Q: [stroke(Q, [m.at(-2.37 + k * 0.28, -1.2, 40.6 - k * 5), m.at(-2.37 + k * 0.28 + 0.4, 0.1, 2.6)], 1.0, CHAR_LIT)
                                    for k in range(5)])
    done(d, rafters, rim=0, deep=0, lw=1.1, line=CHAR_INK)
    for (bx, by_, z) in ((-1.9, -0.7, 20), (-1.5, -0.35, 9), (-0.9, -0.4, 8)):
        p = m.at(bx, by_, z)
        Ell(p[0], p[1], 1.6, 1.0).draw(d, fill=MOLTEN)
    # the hearth: a box of stones at the chimney's foot, embers in it, the kettle on it
    hx0, hx1, hy0, hy1 = -0.4, 0.15, -1.2, -0.7
    done(d, lambda L: box(L, m, hx0, hy0, hx1, hy1, 0, 8, BASALT_LIT, top=lit(BASALT_LIT, 0.4), lw=0, line=False), rim=0.6, rim_k=0.5,
         deep=0.8, deep_k=0.5, lw=1.1, line=(26, 20, 32))
    ex, ey = m.at((hx0 + hx1) / 2, (hy0 + hy1) / 2, 8)
    cel(d, Ell(ex, ey, 9, 4), (60, 30, 28), sh=None, lw=0.8)
    for (u, v) in ((-4, 0), (3, 1), (0, -1.5), (5, -1)):
        Ell(ex + u, ey + v, 2.0, 1.1).draw(d, fill=MOLTEN)
    kx, ky = ex, ey - 4

    def kettle(L):
        stroke(L, [(kx + 6, ky - 4), (kx + 12, ky - 10)], 2.0, IRON_DARK)
        cel(L, Poly(arc_pts(kx, ky - 4, 8, 7, 180, 360, 10) + [(kx + 7, ky + 1), (kx - 7, ky + 1)]), IRON, sh=(2.6, 0.0), tone=IRON_DARK,
            hi=(1.2, 0), hi_tone=IRON_LIT, line=False)
        L.line(arc_pts(kx, ky - 11, 5, 6, 200, 340, 8), fill=IRON_DARK, width=1.0)
        cel(L, Ell(kx, ky - 11, 2.0, 1.2), IRON_LIT, sh=None, line=False)
        L.line([(kx - 6, ky - 1), (kx + 6, ky - 1)], fill=(150, 70, 40), width=1.0)
    done(d, kettle, rim=0, deep=0, lw=1.0, line=(24, 22, 30))
    # the near posts, short and broken, and a heap of ash
    done(d, lambda L: post(L, -2.3, 0.3, 18), rim=0, deep=0, lw=1.2, line=CHAR_INK)
    done(d, lambda L: post(L, 0.3, -1.3, 30), rim=0, deep=0, lw=1.2, line=CHAR_INK)
    done(d, lambda L: post(L, 0.3, 0.3, 12), rim=0, deep=0, lw=1.2, line=CHAR_INK)
    blob(d, [Ell(*m.at(-0.3, -0.6), 14, 5), Ell(*m.at(-0.6, -0.3), 10, 4)], ASH, sh=(0.0, -1.5), tone=ASH_LIT, lw=1.0)
    if g is not None:
        glow_dot(g, ex, ey, 9, (255, 110, 40))
        for (u, v) in ((-4, 0), (3, 1), (0, -1.5), (5, -1)):
            Ell(ex + u, ey + v, 2.0, 1.1).draw(g, fill=MOLTEN_HOT)
        for (bx, by_, z) in ((-1.9, -0.7, 20), (-1.5, -0.35, 9), (-0.9, -0.4, 8)):
            p = m.at(bx, by_, z)
            glow_dot(g, p[0], p[1], 5, (255, 120, 40))
        for (px, py, h) in ((-2.3, -1.3, 44), (-2.3, 0.3, 18), (0.3, -1.3, 30), (0.3, 0.3, 12)):
            tx, ty = m.at(px, py, h)
            glow_dot(g, tx, ty - 0.5, 4, (255, 120, 40))


# -- The ember clutch ---------------------------------------------------------------------------------------

EGGS = ((-14, -3, 1.0), (10, -6, 1.1), (-1, 4, 0.92))       # from the nest's middle: across, down, size


@curio("cinderlands_clutch", size=(104, 84), anchor=(62, 70), cells=rect(2, 1), lands=(), many=2,
       frames=6, fps=4, glow=dict(period=2000, lo=0.6, hi=1.0),
       lights=[dict(x=-20, y=-4, w=90, rgb=(1.0, 0.5, 0.2), a=0.4, mode="pulse")],
       emit=[dict(x=-20, y=-22, sx=14, sy=5, kind="embers", rate=1.5, rgb=(1.0, 0.6, 0.22))])
def cinderlands_clutch(d, g, m):
    """A nest of broken black glass, and in it three great eggs, dark shells glossy and cracked with fire, each in turn
    glowing from inside and rocking as what is in it stirs (two frames each, rocked one way and the other; the cracks and
    its light on the glow). Redrawn in the sprite quality pass, 2026-12-11."""
    cx, cy = m.at(-0.5, 0)
    pool(d, cx + 3, cy + 3, 38, 13, 60)
    # the nest's far rim of shards
    for (u, h, lean) in ((-30, 14, -4), (-20, 18, -2), (-8, 20, 1), (6, 19, 2), (18, 16, 4), (28, 12, 5)):
        done(d, lambda L, u=u, h=h, lean=lean: _blade(L, cx + u, cy - 6, 4.5, h, lean, 0), rim=0, deep=0, lw=1.0, line=GLASS_INK)
    cel(d, Ell(cx, cy - 2, 32, 10), GLASS_DARK, sh=(-3.0, -1.0), tone=(70, 40, 50), lw=1.0, line_color=GLASS_INK)
    lit_egg = m.frame // 2
    rock = (-7.0, 7.0)[m.frame % 2]
    for (k, (u, v, s_)) in sorted(enumerate(EGGS), key=lambda e: e[1][1]):
        ex, ey = cx + u, cy + v - 2
        hot = k == lit_egg
        a = math.radians(rock if hot else 0.0)

        def rot(px, py, ex=ex, ey=ey, a=a):
            # turned about the egg's foot: it rocks on the nest
            dx, dy = px - ex, py - ey
            return (ex + dx * math.cos(a) - dy * math.sin(a), ey + dx * math.sin(a) + dy * math.cos(a))
        egg = Poly([rot(*q) for q in arc_pts(ex, ey - 13 * s_, 10 * s_, 14 * s_, 180, 360, 14) + arc_pts(ex, ey - 13 * s_, 10 * s_, 13 * s_, 0, 180, 14)])
        shell = (84, 50, 54) if hot else (60, 42, 52)
        crack = [rot(*q) for q in ((ex - 6 * s_, ey - 18 * s_), (ex - 2 * s_, ey - 14 * s_), (ex - 4 * s_, ey - 9 * s_), (ex + 2 * s_, ey - 6 * s_),
                                   (ex + 1 * s_, ey - 2 * s_))]
        crack2 = [rot(*q) for q in ((ex + 7 * s_, ey - 20 * s_), (ex + 4 * s_, ey - 15 * s_), (ex + 6 * s_, ey - 11 * s_))]

        def shell_(L, egg=egg, shell=shell, hot=hot, crack=crack, crack2=crack2, ex=ex, ey=ey, s_=s_, rot=rot):
            cel(L, egg, shell, sh=(3.4 * s_, 0.6), tone=shade(shell, 0.8), hi=(1.6 * s_, 0.8), hi_tone=lit(shell, 0.9), line=False)
            # a gloss on its upper left, speckles on it
            Ell(*rot(ex - 4 * s_, ey - 20 * s_), 2.4 * s_, 3.6 * s_).draw(L, fill=lit(shell, 1.6))
            Ell(*rot(ex - 4.6 * s_, ey - 21 * s_), 0.9 * s_, 1.4 * s_).draw(L, fill=(236, 214, 220))
            for (du, dv) in ((3, -22), (6, -8), (-6, -5), (1, -16)):
                Ell(*rot(ex + du * s_, ey + dv * s_), 0.9 * s_, 0.7 * s_).draw(L, fill=shade(shell, 0.6))
            for c in (crack, crack2):
                L.line(c, fill=(30, 14, 18), width=2.4 if hot else 1.8)
                L.line(c, fill=MOLTEN_HOT if hot else (190, 70, 34), width=1.2 if hot else 0.8)
        done(d, shell_, rim=0, deep=0, lw=1.3, line=(30, 18, 26))
        if g is not None and hot:
            glow_dot(g, *rot(ex, ey - 12 * s_), 18 * s_, (255, 120, 40))
            for c in (crack, crack2):
                g.line(c, fill=MOLTEN_HOT + (255,), width=2.0)
        elif g is not None:
            for c in (crack, crack2):
                g.line(c, fill=(200, 70, 30, 255), width=1.0)
    # the near rim of shards, low
    for (u, h, lean) in ((-34, 9, -5), (-22, 7, -3), (-6, 8, -1), (12, 9, 2), (26, 8, 4), (36, 7, 6)):
        done(d, lambda L, u=u, h=h, lean=lean: _blade(L, cx + u, cy + 6 - abs(u) * 0.12, 4.0, h, lean, 0), rim=0, deep=0, lw=1.0, line=GLASS_INK)
