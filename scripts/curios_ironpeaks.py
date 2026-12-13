"""The Ironpeaks' curios (generate_landmarks.py's `curio`; design/mmo.md, *Curios*): the small things its wilds have
standing about in them to come upon, each a landmark the world's generator scatters where its land is. The Ironpeaks
are worked mountains: what stands about in them is the work, left where the miners, the smiths and the woodcutters
downed tools, and some of it still going.

- **The blasting charge**, in the quarry: a boulder drilled and packed with sticks of powder, its fuse sputtering (sparks
  now and then), the wire run off to a plunger box on a crate, a coil of wire and a pick left by it.
- **The trip hammer**, in the forge vale: a great hammer on a helve of oak, its cam wheel turning and lifting it and
  letting it fall on a bar glowing on its anvil (four frames, sparks at the blow).
- **The old boiler**, in the slag heaps: a boiler gone to rust lying on a bed of bricks, its safety valve still lifting
  and puffing steam, its firebox's door hanging open on a glow.
- **The log and saw**, on the pine steeps: a fir log on a sawbuck with a bow saw half through it, sawing to and fro by
  itself (four frames), sawdust falling, an axe in the chopping block and a stack of split wood by it.
- **The giant's pipe**, on the giants' causeway: a clay pipe as long as a cart, dropped among the columns, its bowl
  still smoking, a sparrow on its stem.
- **The waymarker**, anywhere: a cairn of stones with an iron crook on top and a bell hung from it, swinging in the
  wind (four frames)."""

import math

from generate_landmarks import (Ell, Limb, Poly, RRect, arc_pts, band, bez, blob, box, cel, clipped, curio, done,  # noqa: F401
                                glow_dot, ink, light_mass, lit, mask_of, mix, over, pool, rect, shade, stroke, HW, HH)
from landmarks_ironpeaks import (FORGE, FORGE_HOT, GRANITE, GRANITE_DARK, GRANITE_DEEP, GRANITE_INK, GRANITE_LIT, IRON,  # noqa: F401
                                 IRON_DEEP, IRON_INK, IRON_LIT, LICHEN, OXIDE, OXIDE_DEEP, OXIDE_INK, OXIDE_LIT, SPRUCE,
                                 SPRUCE_DEEP, SPRUCE_INK, SPRUCE_LIT, STONE, STONE_DEEP, STONE_INK, STONE_LIT, TIMBER,
                                 TIMBER_DEEP, TIMBER_INK, TIMBER_LIT, BRICK, BRICK_DEEP, LIGHT, _h, _lerp)

CLEAR = (0, 0, 0, 0)
RUST = (160, 80, 42)             # iron gone to rust (generate_tiles: PEAK_RUST)
RUST_LIT = (212, 122, 62)
RUST_DEEP = (106, 50, 30)
RUST_INK = (64, 30, 24)
POWDER = (196, 52, 44)           # the sticks of powder's paper
POWDER_DEEP = (134, 30, 34)
CLAY = (236, 226, 206)           # the giant's pipe, white clay gone ivory
CLAY_DEEP = (190, 176, 156)
CLAY_INK = (110, 96, 84)
BARK = (110, 76, 52)
BARK_DEEP = (74, 50, 38)
WOOD_END = (214, 176, 120)       # a log's sawn end
WOOD_RING = (176, 132, 86)
BRASS = (212, 170, 80)
BRASS_DEEP = (150, 110, 46)
BRASS_INK = (92, 62, 30)


def _rock(d, x, y, rx, h, seed=0.0, col=GRANITE, lw=1.4):
    """A boulder at picture point (x, y), `rx` across and `h` tall: a rounded lump, lit on its left, a crack in it."""
    k = 0.15 * _h(seed, 1.7)
    pts = [(x - rx, y), (x - rx * 0.95, y - h * 0.45), (x - rx * 0.62, y - h * (0.92 + k)), (x - rx * 0.1, y - h),
           (x + rx * 0.5, y - h * (0.9 - k)), (x + rx * 0.92, y - h * 0.5), (x + rx, y)]
    shape = Poly(pts)

    def lay(L):
        cel(L, shape, col, sh=(rx * 0.42, 0.0), tone=GRANITE_DEEP, hi=(rx * 0.16, h * 0.1), hi_tone=GRANITE_LIT, line=False)
        L.line([(x - rx * 0.2, y - h * 0.9), (x - rx * 0.05, y - h * 0.55), (x - rx * 0.24, y - h * 0.3)], fill=GRANITE_DARK, width=1.0)
    done(d, lay, rim=0, deep=0, lw=lw, line=GRANITE_INK)
    return shape


# -- The blasting charge -----------------------------------------------------------------------------------------------

@curio("ironpeaks_blasting", size=(132, 100), anchor=(76, 84), cells=rect(3, 2), lands=("quarry",), many=5,
       emit=[dict(x=-24, y=-58, sx=2, sy=2, kind="sparks", rate=3.0, rgb=(1.0, 0.8, 0.4))],
       lights=[dict(x=-24, y=-4, w=50, rgb=(1.0, 0.7, 0.35), a=0.18, mode="spark")])
def ironpeaks_blasting(d, g, m):
    """A blasting charge left set in the quarry: a boulder of the face's grey stone drilled and packed with red sticks of
    powder, its fuse burning down and sputtering; the wire run along the ground to a plunger box on a crate, its handle up;
    a coil of wire and a pick left by it."""
    x, y = m.at(-1.0, -0.5)
    pool(d, x + 4, y + 2, 54, 16, 80)
    # the boulder, drilled, on the left of the footing
    bx, by = m.at(-1.6, -0.6)
    _rock(d, bx, by + 6, 30, 50, seed=3.0)
    # the sticks of powder in their holes, bound, the fuse out of them
    for (k, (dx, dz)) in enumerate(((-8, 28), (2, 32), (10, 26))):
        px, py = bx + dx, by + 6 - dz
        cel(d, RRect(px - 2.6, py - 12, px + 2.6, py + 2, 1.2), POWDER, sh=(1.4, 0.0), tone=POWDER_DEEP, lw=0.9, line_color=ink(POWDER))
        d.line([(px - 2.6, py - 6), (px + 2.6, py - 6)], fill=(240, 220, 180), width=1.0)
        Ell(px, py + 2, 3.0, 1.2).draw(d, fill=GRANITE_INK)
    fx, fy = bx + 2, by + 6 - 44
    d.line(bez((fx, fy), (fx - 10, fy - 6), (fx - 22, fy - 4), 6), fill=(70, 60, 50), width=1.2)
    tip = (fx - 22, fy - 4)
    Ell(tip[0], tip[1], 2.2, 2.2).draw(d, fill=FORGE_HOT)
    for k in range(6):
        a = math.radians(k * 60 + 15)
        d.line([(tip[0] + 2.4 * math.cos(a), tip[1] + 2.4 * math.sin(a)), (tip[0] + 6 * math.cos(a), tip[1] + 6 * math.sin(a))],
               fill=(255, 214, 120), width=0.9)
    # the wire, from the charge along the ground to the plunger box
    wa, wb = (bx + 14, by + 4), m.at(0.0, -0.9, 0)
    d.line(bez(wa, ((wa[0] + wb[0]) / 2, (wa[1] + wb[1]) / 2 + 8), wb, 8), fill=(40, 40, 46), width=1.2)
    # the crate and the plunger box on it, its handle up
    def crate(L):
        box(L, m, -0.4, -0.8, 0.3, -0.1, 0, 16, TIMBER, top=TIMBER_LIT, right=TIMBER_DEEP, line=False)
        for t in (0.25, 0.5, 0.75):
            L.line([m.at(-0.4 + 0.7 * t, -0.1, 0), m.at(-0.4 + 0.7 * t, -0.1, 16)], fill=TIMBER_DEEP, width=0.6)
        box(L, m, -0.25, -0.65, 0.15, -0.25, 16, 26, OXIDE, top=OXIDE_LIT, right=OXIDE_DEEP, line=False)
    done(d, crate, rim=1.0, rim_k=0.8, deep=1.0, deep_k=0.6, lw=1.2, line=TIMBER_INK)
    hx, hy = m.at(-0.05, -0.45, 26)
    stroke(d, [(hx, hy), (hx, hy - 16)], 1.8, IRON_INK)
    stroke(d, [(hx - 7, hy - 16), (hx + 7, hy - 16)], 3.0, IRON_INK)
    stroke(d, [(hx - 6, hy - 16.5), (hx + 6, hy - 16.5)], 1.2, IRON_LIT)
    # a coil of wire and a pick by the crate
    cx, cy = m.at(0.3, 0.1, 0)
    for r in (6.0, 4.6, 3.2):
        d.line(arc_pts(cx, cy - 2, r, r * 0.5, 0, 360, 14), fill=(50, 50, 56), width=1.1)
    stroke(d, [m.at(-1.2, 0.3, 1), m.at(-0.4, 0.3, 2)], 2.0, TIMBER_DEEP)
    px, py = m.at(-1.2, 0.3, 1)
    cel(d, Poly([(px - 2, py - 8), (px + 2, py - 7), (px + 1, py + 7), (px - 1, py + 6)]), IRON, sh=(1.0, 0.0), tone=IRON_DEEP, lw=0.8,
        line_color=IRON_INK)


# -- The trip hammer ---------------------------------------------------------------------------------------------------

@curio("ironpeaks_triphammer", size=(150, 130), anchor=(96, 112), cells=rect(4, 2), lands=("forge",), many=5, frames=4, fps=4,
       emit=[dict(x=-40, y=-52, sx=4, sy=2, kind="sparks", rate=4.0, rgb=(1.0, 0.72, 0.3))],
       lights=[dict(x=-40, y=-4, w=70, rgb=(1.0, 0.6, 0.28), a=0.3, mode="flicker")])
def ironpeaks_triphammer(d, g, m):
    """A trip hammer in the forge vale, still going: a hammer's head of iron on a long helve of oak pivoting in a frame of
    timber, the cam wheel at its tail turning and pressing it down, so the head rises, and letting it go, so it falls on a
    bar glowing on its anvil block (four frames: up, falling, the blow with its sparks, rising); a quench tub by it."""
    f = m.frame % 4
    x, y = m.at(-1.0, -0.5)
    pool(d, x + 4, y + 2, 58, 18, 80)
    # the frame: two posts of timber with the helve's pin between them, on a sill
    pin = m.at(-0.6, -0.5, 56)

    def frame(L):
        box(L, m, -1.0, -0.9, 0.2, -0.1, 0, 6, TIMBER_DEEP, top=TIMBER, right=TIMBER_INK, line=False)
        for yy in (-0.85, -0.25):
            box(L, m, -0.75, yy - 0.08, -0.45, yy + 0.08, 6, 64, TIMBER, top=TIMBER_LIT, right=TIMBER_DEEP, line=False)
    done(d, frame, rim=0.8, rim_k=0.8, deep=1.0, deep_k=0.6, lw=1.2, line=TIMBER_INK)
    # the anvil block on the left, the bar on it glowing
    ax, ay = m.at(-2.5, -0.5, 0)

    def anvil(L):
        box(L, m, -2.9, -0.9, -2.1, -0.1, 0, 14, TIMBER_DEEP, top=TIMBER, right=TIMBER_INK, line=False)
        box(L, m, -2.75, -0.75, -2.25, -0.25, 14, 22, IRON, top=IRON_LIT, right=IRON_DEEP, line=False)
    done(d, anvil, rim=0.8, rim_k=0.8, deep=1.0, deep_k=0.6, lw=1.2, line=IRON_INK)
    bar_y = ay - 22
    hot = mix(FORGE, FORGE_HOT, 0.7 if f == 2 else 0.3)
    stroke(d, [(ax - 12, bar_y + 1), (ax + 10, bar_y - 1)], 3.4, (120, 40, 20))
    stroke(d, [(ax - 11, bar_y + 0.6), (ax + 9, bar_y - 1.4)], 2.0, hot)
    # the helve: from its tail at the cam over the pin to the head over the anvil, at its angle for the frame
    ang = (24.0, 12.0, 0.0, 16.0)[f]              # degrees the head is raised by
    a = math.radians(ang)
    head_len, tail_len = 38.0, 30.0
    hp = (pin[0] - head_len * math.cos(a), pin[1] - head_len * math.sin(a) + 6)
    tp = (pin[0] + tail_len * math.cos(a), pin[1] + tail_len * math.sin(a) - 2)
    stroke(d, [tp, hp], 7.4, TIMBER_INK)
    stroke(d, [tp, hp], 5.4, TIMBER)
    stroke(d, [(tp[0], tp[1] - 1.2), (hp[0], hp[1] - 1.2)], 1.4, TIMBER_LIT)
    # the iron bands round the helve, and the head
    for t in (0.3, 0.7):
        p = _lerp(tp, hp, t)
        d.line([(p[0], p[1] - 3.6), (p[0], p[1] + 3.6)], fill=IRON_INK, width=1.6)
    hx, hy = hp
    head = Poly([(hx - 7, hy - 9), (hx + 7, hy - 9), (hx + 8, hy + 12), (hx - 8, hy + 12)])
    cel(d, head, IRON, sh=(3.2, 0.0), tone=IRON_DEEP, lw=1.3, line_color=IRON_INK, hi=(1.2, 0.0), hi_tone=IRON_LIT)
    d.line([(hx - 8, hy + 10), (hx + 8, hy + 10)], fill=IRON_LIT, width=1.0)
    # the pin, the cam wheel at the tail, its cams round it (turning a quarter of the way between cams a frame)
    stroke(d, [(pin[0] - 3, pin[1]), (pin[0] + 3, pin[1])], 3.0, IRON_INK)
    cx, cy = m.at(0.15, -0.5, 26)
    cel(d, Ell(cx, cy, 14, 14), TIMBER, sh=(4.0, 2.0), tone=TIMBER_DEEP, lw=1.2, line_color=TIMBER_INK, hi=(1.4, 1.4), hi_tone=TIMBER_LIT)
    turn = f * 90.0 / 4.0
    for k in range(4):
        ang_ = math.radians(turn + k * 90.0 - 60.0)
        p = (cx + 13 * math.cos(ang_), cy + 13 * math.sin(ang_))
        q = (cx + 19 * math.cos(ang_), cy + 19 * math.sin(ang_))
        stroke(d, [p, q], 4.6, IRON_INK)
        stroke(d, [p, q], 2.6, IRON)
    for k in range(4):
        ang_ = math.radians(turn + k * 90.0)
        d.line([(cx, cy), (cx + 11 * math.cos(ang_), cy + 11 * math.sin(ang_))], fill=TIMBER_DEEP, width=1.6)
    cel(d, Ell(cx, cy, 3.4, 3.4), IRON, sh=(1.0, 0.8), tone=IRON_DEEP, lw=0.9, line_color=IRON_INK)
    # the blow: sparks off the bar
    if f == 2:
        for k in range(9):
            an = math.radians(200 + k * 17)
            r0, r1 = 6 + (k % 3), 14 + (k % 4) * 3
            d.line([(ax + r0 * math.cos(an), bar_y + r0 * math.sin(an) * 0.6),
                    (ax + r1 * math.cos(an), bar_y + r1 * math.sin(an) * 0.6)], fill=(255, 220, 120), width=1.1)
    # a quench tub by the anvil
    qx, qy = m.at(-1.6, 0.4, 0)
    cel(d, Poly(arc_pts(qx, qy, 10, 4, 0, 180, 10) + [(qx - 10, qy - 12), (qx + 10, qy - 12)]), TIMBER, sh=(3.0, 0.0), tone=TIMBER_DEEP,
        lw=1.1, line_color=TIMBER_INK)
    Ell(qx, qy - 12, 10, 4).draw(d, fill=(64, 84, 98), outline=TIMBER_INK, width=1)
    d.line([(qx - 10, qy - 5), (qx + 10, qy - 5)], fill=IRON_INK, width=1.0)


# -- The old boiler ----------------------------------------------------------------------------------------------------

@curio("ironpeaks_boiler", size=(148, 104), anchor=(88, 88), cells=rect(3, 2), lands=("slag",), many=5,
       emit=[dict(x=-14, y=-70, sx=2, sy=2, kind="mist", rate=1.2, rgb=(0.9, 0.9, 0.92))],
       lights=[dict(x=-46, y=-4, w=60, rgb=(1.0, 0.56, 0.26), a=0.24, mode="flicker")])
def ironpeaks_boiler(d, g, m):
    """An old boiler gone to rust in the slag heaps, lying on a bed of bricks: a long drum of riveted plates, rust running
    down it in streaks, its safety valve still lifting and puffing steam, its pressure gauge's glass cracked; its
    firebox's door at the near end hanging open on a red glow; a stovepipe snapped off at its top, a broken spoked wheel
    leant on it."""
    x, y = m.at(-1.0, -0.5)
    pool(d, x + 4, y + 2, 60, 18, 80)
    # its bed of bricks
    def bed(L):
        box(L, m, -2.4, -1.0, 0.4, 0.0, 0, 8, BRICK, top=lit(BRICK, 0.4), right=BRICK_DEEP, line=False)
        for t in (0.2, 0.4, 0.6, 0.8):
            L.line([m.at(-2.4 + 2.8 * t, 0.0, 0), m.at(-2.4 + 2.8 * t, 0.0, 8)], fill=BRICK_DEEP, width=0.6)
        L.line([m.at(-2.4, 0.0, 4), m.at(0.4, 0.0, 4)], fill=BRICK_DEEP, width=0.6)
    done(d, bed, rim=0.8, rim_k=0.8, deep=1.0, deep_k=0.6, lw=1.2, line=ink(BRICK))
    # the drum: a long round thing lying along x, seen as its near end's ring and its length
    near = m.at(0.3, -0.5, 26)
    far = m.at(-2.3, -0.5, 26)
    r = 20.0
    body = Poly(arc_pts(far[0], far[1], r * 0.55, r, 90, 270, 12) + arc_pts(near[0], near[1], r * 0.55, r, 270, 450, 12))

    def drum(L):
        body.draw(L, fill=RUST)
        # its plates' seams and rivets
        for t in (0.33, 0.66):
            p = _lerp(far, near, t)
            L.line(arc_pts(p[0], p[1], r * 0.55, r, 270, 450, 12), fill=RUST_DEEP, width=1.0)
            for k in range(7):
                q = arc_pts(p[0], p[1], r * 0.55 - 2, r - 2, 280 + k * 24, 280 + k * 24, 1)[0]
                Ell(q[0], q[1], 0.8, 0.8, 6).draw(L, fill=RUST_LIT)
        # rust running down it in streaks, a patch of the old black paint
        for (t, w) in ((0.15, 3), (0.45, 2), (0.8, 3)):
            p = _lerp(far, near, t)
            over(L, Poly([(p[0] - w, p[1] - r), (p[0] + w, p[1] - r), (p[0] + w * 0.6, p[1] + r), (p[0] - w * 0.6, p[1] + r)]),
                 RUST_DEEP + (110,))
        p = _lerp(far, near, 0.55)
        over(L, Ell(p[0] - 4, p[1] - 6, 8, 6), (52, 50, 56, 200))
        M = L.sub()
        body.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (0.0, 12.0), (0.0, 5.0), shade_rgb=(200, 176, 180), core_rgb=(176, 150, 160), reflect_rgb=(80, 50, 30),
                   lit_rgb=(70, 50, 30))
    done(d, drum, rim=0, deep=0, lw=1.4, line=RUST_INK)
    # its near end: the firebox door hanging open on the glow
    end = Ell(near[0], near[1], r * 0.55, r, 20)
    cel(d, end, RUST_LIT, sh=(3.0, 2.0), tone=RUST, lw=1.4, line_color=RUST_INK)
    fb = Ell(near[0], near[1] + 5, 6.4, 8.0, 14)
    fb.draw(d, fill=(60, 20, 16))
    over(d, Ell(near[0], near[1] + 8, 5.0, 4.4, 12), FORGE + (220,))
    Poly([(near[0] + 6, near[1] - 3), (near[0] + 16, near[1] + 1), (near[0] + 16, near[1] + 15), (near[0] + 6, near[1] + 13)]).draw(
        d, fill=RUST_DEEP, outline=RUST_INK, width=1)
    # the safety valve on its top, a weighted lever, and the stovepipe snapped off
    vx, vy = _lerp(far, near, 0.6)
    vy -= r
    stroke(d, [(vx, vy), (vx, vy - 10)], 3.2, BRASS_INK)
    stroke(d, [(vx, vy), (vx, vy - 10)], 1.8, BRASS)
    stroke(d, [(vx - 2, vy - 9), (vx - 18, vy - 6)], 1.6, IRON_INK)
    Ell(vx - 18, vy - 6, 3.0, 3.0).draw(d, fill=IRON, outline=IRON_INK, width=1)
    sx_, sy_ = _lerp(far, near, 0.2)
    sy_ -= r
    cel(d, Poly([(sx_ - 4, sy_ + 2), (sx_ + 4, sy_ + 2), (sx_ + 5, sy_ - 16), (sx_ + 1, sy_ - 13), (sx_ - 3, sy_ - 17)]), IRON, sh=(2.0, 0.0),
        tone=IRON_DEEP, lw=1.0, line_color=IRON_INK)
    # its pressure gauge, the glass cracked
    gx, gy = _lerp(far, near, 0.82)
    gy -= r * 0.4
    cel(d, Ell(gx, gy, 5.0, 5.0), BRASS, sh=(1.4, 1.0), tone=BRASS_DEEP, lw=1.0, line_color=BRASS_INK)
    Ell(gx, gy, 3.4, 3.4).draw(d, fill=(236, 232, 214))
    d.line([(gx, gy), (gx + 2.4, gy - 1.6)], fill=(180, 40, 30), width=0.8)
    d.line([(gx - 2.4, gy - 2), (gx + 0.6, gy + 2.6)], fill=(150, 150, 150), width=0.5)
    # a broken spoked wheel leant on its far end
    wx, wy = m.at(-2.4, 0.2, 12)
    d.line(arc_pts(wx, wy, 11, 13, -60, 200, 16), fill=RUST_INK, width=3.4)
    d.line(arc_pts(wx, wy, 11, 13, -60, 200, 16), fill=RUST, width=1.8)
    for k in range(4):
        a = math.radians(-40 + k * 55)
        d.line([(wx, wy), (wx + 10 * math.cos(a), wy + 12 * math.sin(a))], fill=RUST_DEEP, width=1.6)
    Ell(wx, wy, 2.4, 2.4).draw(d, fill=RUST_DEEP, outline=RUST_INK, width=1)


# -- The log and saw ---------------------------------------------------------------------------------------------------

@curio("ironpeaks_logsaw", size=(140, 110), anchor=(82, 94), cells=rect(3, 2), lands=("steeps",), many=5, frames=4, fps=4,
       emit=[dict(x=-22, y=-12, sx=4, sy=2, kind="motes", rate=3.0, rgb=(0.86, 0.72, 0.5))])
def ironpeaks_logsaw(d, g, m):
    """A woodcutters' sawbuck on the pine steeps with a fir log across it and a bow saw half through the log, sawing to
    and fro by itself (four frames), sawdust falling in a heap under the cut; an axe left in the chopping block, a stack of
    split wood beside it."""
    f = m.frame % 4
    x, y = m.at(-1.0, -0.5)
    pool(d, x + 4, y + 2, 58, 18, 80)
    # the sawbuck: two crossed pairs of legs
    for xx in (-1.7, -0.3):
        a, b = m.at(xx - 0.3, -0.5, 0), m.at(xx + 0.3, -0.5, 0)
        top = m.at(xx, -0.5, 26)
        for (p, q) in ((a, (top[0] + 8, top[1] - 6)), (b, (top[0] - 8, top[1] - 6))):
            stroke(d, [p, q], 4.0, TIMBER_INK)
            stroke(d, [p, q], 2.4, TIMBER)
    # the log across it, its near end sawn (rings), its bark
    near, far = m.at(0.6, -0.5, 30), m.at(-2.4, -0.5, 30)
    r = 9.0
    log = Poly(arc_pts(far[0], far[1], r * 0.55, r, 90, 270, 10) + arc_pts(near[0], near[1], r * 0.55, r, 270, 450, 10))

    def lay(L):
        log.draw(L, fill=BARK)
        for t in (0.12, 0.3, 0.5, 0.7, 0.88):
            p = _lerp(far, near, t)
            L.line([(p[0] - 2, p[1] - r * 0.7), (p[0] + 1, p[1] + r * 0.5)], fill=BARK_DEEP, width=0.9)
        M = L.sub()
        log.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (0.0, 5.0), (0.0, 2.4), shade_rgb=(190, 170, 180), core_rgb=None, reflect_rgb=None, lit_rgb=(60, 50, 30))
    done(d, lay, rim=0, deep=0, lw=1.3, line=ink(BARK))
    cel(d, Ell(near[0], near[1], r * 0.55, r, 16), WOOD_END, sh=(1.4, 1.0), tone=WOOD_RING, lw=1.1, line_color=ink(BARK))
    d.line(arc_pts(near[0], near[1], r * 0.3, r * 0.55, 0, 360, 12), fill=WOOD_RING, width=0.7)
    # the cut, and the saw in it: its blade slides along the log a step a frame and back
    cut = _lerp(far, near, 0.48)
    d.line([(cut[0], cut[1] - r * 0.9), (cut[0] + 1, cut[1] + r * 0.1)], fill=BARK_DEEP, width=1.6)
    slide = (-7.0, 0.0, 7.0, 0.0)[f]
    bx, by = cut[0] - slide, cut[1] - r * 0.4 + slide * 0.5
    # the blade (along the log) and the bow over it
    p0, p1 = (bx + 24, by - 12), (bx - 24, by + 12)
    stroke(d, [p0, p1], 2.6, IRON_INK)
    stroke(d, [p0, p1], 1.2, IRON_LIT)
    bow = bez(p0, (bx + 2, by - 36), p1, 10)
    stroke(d, bow, 4.0, IRON_INK)
    stroke(d, bow, 2.2, (60, 110, 160))
    stroke(d, [(p1[0], p1[1]), (p1[0] - 6, p1[1] + 4)], 3.6, TIMBER_INK)
    stroke(d, [(p1[0], p1[1]), (p1[0] - 6, p1[1] + 4)], 2.0, TIMBER_LIT)
    # the sawdust heap under the cut
    sx_, sy_ = m.at(-0.95, -0.2, 0)
    cel(d, Poly(arc_pts(sx_, sy_, 10, 4, 180, 360, 10)), WOOD_END, sh=(2.0, 0.0), tone=WOOD_RING, lw=0.8, line_color=ink(WOOD_RING))
    # the chopping block with the axe in it, and the split wood
    cx, cy = m.at(0.2, 0.4, 0)
    cel(d, Poly(arc_pts(cx, cy, 8, 3.4, 0, 180, 10) + [(cx - 8, cy - 12), (cx + 8, cy - 12)]), BARK, sh=(2.4, 0.0), tone=BARK_DEEP, lw=1.0,
        line_color=ink(BARK))
    Ell(cx, cy - 12, 8, 3.4).draw(d, fill=WOOD_END, outline=ink(BARK), width=1)
    stroke(d, [(cx + 1, cy - 13), (cx + 12, cy - 28)], 2.4, TIMBER_INK)
    stroke(d, [(cx + 1, cy - 13), (cx + 12, cy - 28)], 1.2, TIMBER_LIT)
    cel(d, Poly([(cx - 4, cy - 16), (cx + 4, cy - 11), (cx + 2, cy - 9), (cx - 6, cy - 13)]), IRON, sh=(1.0, 0.0), tone=IRON_DEEP, lw=0.8,
        line_color=IRON_INK)
    wx, wy = m.at(-2.3, 0.4, 0)
    for (k, (dx, dz)) in enumerate(((-6, 0), (2, 0), (10, 0), (-2, 7), (6, 7), (2, 14))):
        px, py = wx + dx, wy - dz
        cel(d, Poly([(px - 4, py), (px + 4, py), (px + 3, py - 7), (px - 3, py - 7)]), WOOD_END, sh=(1.2, 0.0), tone=WOOD_RING, lw=0.8,
            line_color=ink(BARK))


# -- The giant's pipe --------------------------------------------------------------------------------------------------

@curio("ironpeaks_pipe", size=(150, 90), anchor=(90, 74), cells=rect(3, 2), lands=("causeway",), many=4,
       emit=[dict(x=-50, y=-40, sx=3, sy=2, kind="mist", rate=0.9, rgb=(0.82, 0.82, 0.86))],
       lights=[dict(x=-50, y=-4, w=50, rgb=(1.0, 0.6, 0.3), a=0.16, mode="flicker")])
def ironpeaks_pipe(d, g, m):
    """The giant's pipe, dropped on the giants' causeway: a clay pipe as long as a cart, its bowl as big as a barrel
    standing up at its left end with a glow of embers in it and smoke still curling out, its stem lying along the ground
    to a chewed mouthpiece; a sparrow perched on the stem."""
    x, y = m.at(-1.0, -0.5)
    pool(d, x + 2, y + 2, 64, 16, 80)
    # the stem: a long tapering round thing lying along the ground from the bowl to the right
    a, b = m.at(-1.6, -0.5, 6), m.at(0.6, -0.5, 4)
    stem = Limb([a, _lerp(a, b, 0.5), b], [12.0, 9.0, 7.0], cap=True, cap0=True)

    def lay(L):
        stem.draw(L, fill=CLAY)
        M = L.sub()
        stem.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (0.0, 3.6), (0.0, 1.6), shade_rgb=(214, 200, 196), core_rgb=None, reflect_rgb=None, lit_rgb=(40, 36, 30))
        # a band of brown near the mouthpiece where it was held, its maker's mark of little dots
        p = _lerp(a, b, 0.86)
        L.line([(p[0], p[1] - 4), (p[0] + 2, p[1] + 4)], fill=(160, 120, 90), width=2.4)
        q = _lerp(a, b, 0.4)
        for k in range(3):
            Ell(q[0] + k * 3, q[1] - 1 + k * 1.5, 0.7, 0.7).draw(L, fill=CLAY_INK)
    done(d, lay, rim=0, deep=0, lw=1.3, line=CLAY_INK)
    # the bowl, standing up at the stem's left end, the embers in it
    bx, by = m.at(-1.9, -0.5, 0)
    bowl = Poly([(bx - 16, by - 34), (bx + 16, by - 34), (bx + 13, by - 6)] + arc_pts(bx, by - 6, 13, 6, 0, 180, 10)[1:] +
                [(bx - 13, by - 6)])

    def lay2(L):
        bowl.draw(L, fill=CLAY)
        # a carved giant's face on its front, as clay pipes have
        L.line(arc_pts(bx - 5, by - 22, 3, 2, 200, 340, 6), fill=CLAY_INK, width=0.8)
        L.line(arc_pts(bx + 5, by - 22, 3, 2, 200, 340, 6), fill=CLAY_INK, width=0.8)
        L.line(arc_pts(bx, by - 15, 5, 3, 20, 160, 6), fill=CLAY_INK, width=0.8)
        M = L.sub()
        bowl.draw(M, fill=(255, 255, 255))
        light_mass(L, M, (7.0, 0.0), (2.6, 0.0), shade_rgb=(214, 200, 196), core_rgb=None, reflect_rgb=(60, 50, 30), lit_rgb=(40, 36, 30))
    done(d, lay2, rim=0, deep=0, lw=1.4, line=CLAY_INK)
    Ell(bx, by - 34, 16, 5.6).draw(d, fill=CLAY_DEEP, outline=CLAY_INK, width=1)
    Ell(bx, by - 34, 12, 4.0).draw(d, fill=(60, 30, 24))
    over(d, Ell(bx, by - 33.4, 8, 2.6), FORGE + (230,))
    for k in range(4):
        Ell(bx - 6 + k * 4, by - 33.6 + (k % 2), 1.4, 0.9).draw(d, fill=FORGE_HOT)
    # a sparrow on the stem
    sx_, sy_ = _lerp(a, b, 0.62)
    sy_ -= 6
    cel(d, Ell(sx_, sy_ - 4, 5.0, 3.6), (150, 110, 80), sh=(1.2, 1.0), tone=(110, 80, 60), lw=0.8, line_color=(60, 40, 30))
    cel(d, Ell(sx_ + 4, sy_ - 7, 3.0, 2.8), (120, 90, 70), sh=(0.8, 0.6), tone=(90, 66, 52), lw=0.8, line_color=(60, 40, 30))
    Ell(sx_ + 3.6, sy_ - 5.6, 1.6, 1.0).draw(d, fill=(240, 232, 220))
    Poly([(sx_ + 6.6, sy_ - 7.6), (sx_ + 9.4, sy_ - 7), (sx_ + 6.6, sy_ - 6.4)]).draw(d, fill=(70, 60, 50))
    Ell(sx_ + 4.6, sy_ - 7.6, 0.6, 0.6).draw(d, fill=(20, 16, 16))
    Poly([(sx_ - 5, sy_ - 4), (sx_ - 11, sy_ - 1), (sx_ - 5, sy_ - 2)]).draw(d, fill=(110, 80, 60))


# -- The waymarker ------------------------------------------------------------------------------------------------------

@curio("ironpeaks_cairn", size=(76, 132), anchor=(38, 118), cells=rect(1, 1), lands=(), many=3, frames=4, fps=3)
def ironpeaks_cairn(d, g, m):
    """A waymarker of the high paths: a cairn of flat stones stacked as tall as a man, an iron crook standing out of its
    top, a bell of brass hung from the crook, swinging in the wind (four frames), a sprig of fir tucked in its stones."""
    f = m.frame % 4
    x, y = m.at(0, 0)
    pool(d, x + 2, y + 1, 24, 8, 80)
    # the stones, flat, stacked, each lit on its left
    stones = [(0, 0, 17, 9), (-1, 9, 15, 8), (1, 17, 13, 8), (-1, 25, 11, 7), (0, 32, 9, 6)]
    for (k, (dx, z, rx, h)) in enumerate(stones):
        sx_, sy_ = x + dx, y - z - 2
        shape = Poly(arc_pts(sx_, sy_ - h * 0.5, rx, h * 0.55, 0, 360, 14))
        cel(d, shape, mix(GRANITE, STONE, 0.3 * (k % 2)), sh=(rx * 0.3, h * 0.2), tone=GRANITE_DEEP, lw=1.2, line_color=GRANITE_INK,
            hi=(rx * 0.1, h * 0.12), hi_tone=GRANITE_LIT)
    over(d, Ell(x - 6, y - 12, 3, 2), LICHEN + (200,))
    # a sprig of fir in its stones
    d.line([(x + 8, y - 20), (x + 16, y - 28)], fill=SPRUCE_DEEP, width=1.6)
    for k in range(4):
        p = (x + 9 + k * 2, y - 21 - k * 2)
        d.line([p, (p[0] - 2, p[1] - 4)], fill=SPRUCE, width=1.2)
        d.line([p, (p[0] + 3, p[1] - 1)], fill=SPRUCE, width=1.2)
    # the crook: iron, up out of its top and over to the right
    top = (x, y - 40)
    crook = [top, (x, y - 92), (x + 4, y - 100), (x + 12, y - 102), (x + 18, y - 98)]
    stroke(d, crook, 3.4, IRON_INK)
    stroke(d, crook, 1.8, IRON)
    # the bell, swinging from the crook's end
    hx, hy = x + 18, y - 98
    ang = math.radians((-14.0, 0.0, 14.0, 0.0)[f])
    ln = 10.0
    bx, by = hx + ln * math.sin(ang), hy + ln * math.cos(ang)
    d.line([(hx, hy), (bx, by)], fill=IRON_INK, width=1.0)
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(px, py):
        return (bx + px * ca - py * sa, by + px * sa + py * ca)
    bell = Poly([rot(px, py) for (px, py) in [(-3, 0), (3, 0), (5, 8), (7, 12), (-7, 12), (-5, 8)]])
    cel(d, bell, BRASS, sh=(2.4, 0.0), tone=BRASS_DEEP, lw=1.0, line_color=BRASS_INK, hi=(0.8, 0.0), hi_tone=(250, 220, 140))
    Ell(*rot(0, 13), 1.6, 1.6).draw(d, fill=BRASS_INK)
