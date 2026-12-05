#!/usr/bin/env python3
"""Generate sprites/wizard.png -- the Wizard.

A MapleStory magician. The hat is most of his silhouette: a huge violet cone
whose tip flops over, on a brim wider than his shoulders. Under it, a white
mane -- side hair, a cloud of beard, bushy brows -- round big bright eyes, a
little robe with bell sleeves and gold trim, and a staff taller than his hat
with a glowing orb in a gold crescent.

The staff is in his left hand and its orb stands clear over the brim in every
facing: out to his side head-on and from behind (leaning a little outward),
and in profile planted ahead of him in the far hand, which does not swing.
The hat's tip flops away from it. From behind he is the mane: long white hair
out from under the brim and down over his shoulders in three locks.

Gold here is drawn with a thin line: under the kit's one-unit ink a band two
units tall is all line, and his trim was brown.

He is never still (sprite_base, "Poses"). Standing, he breathes, the orb's
light swells and its sparkles turn about it, and the hat's tip nods. His
attack is a spell cast through the staff: he gathers it ("ready": the staff
drawn upright, the orb flaring, a spark of the same light in his raised free
hand, the brows down) and lets it go ("strike": the staff tipped at the
target, a burst of arcane light at the orb, the free hand thrust out after
it, the hat's tip thrown back, a shout out of the beard). From behind the
robe's back carries a gold moon and star under the mane.

generate_icon.py draws the app icon from draw_wizard, and main() runs it
after writing the sheet, so the icon is redrawn with him.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    CLEAR, DOWN, UP, LEFT, RIGHT, HAIR_STYLES, SKIN, Ell, Limb, Poly, RRect, arm_pts, blob, burst, cel,
    face_anchor, generate_character, glow, hand_at, head_face, head_skull, ink, lit, ms_mouth, pose, rig,
    rig_arms, rig_belt, rig_hair, rig_hand, rig_legs, rig_robe, shade, sparkle, star,
)

ROBE = (122, 80, 204)
HAT = (94, 60, 180)
GOLD = (248, 200, 78)
BEARD = (248, 248, 252)
BEARD_SHADE = (206, 210, 232)
STAFF = (160, 104, 62)
ORB = (186, 148, 255)
ORB_CORE = (246, 238, 255)
SHOE = (126, 82, 62)
IRIS = (78, 104, 184)
SASH = shade(ROBE, 1.9)
FLASH = (150, 108, 236)     # the cast's burst: the orb's violet, deep enough to hold on snow
SPARKS = ((255, 246, 168), (196, 232, 255), (255, 214, 250))
TRIM_LW = 0.55          # the line round anything gold

# Where the sparkles sit around the orb on each frame, so they twinkle.
SPARK_AT = (((-4.6, -3.0), (4.2, 1.8)), ((3.8, -4.2), (-4.0, 2.6)),
            ((-3.4, 3.8), (4.8, -2.2)), ((4.4, 3.4), (-4.8, -1.6)))


def _hat(r, draw):
    hx, hy, d = r.hx, r.head_cy, r.d
    k = r.head_rx / 12.4
    # The tip flops away from the staff: left head-on, backward in profile.
    flop = -d if d else (-1 if not r.back else 1)
    if d:
        brim = Ell(hx + d * 1.4, hy - 7.0 * k, 15.8 * k, 4.2 * k)
    else:
        brim = Ell(hx, hy - 7.0 * k, 17.2 * k, 4.4 * k)
    cel(draw, brim, HAT, sh=(0.0, 1.3))
    bx = hx - d * 0.6
    nod = r.wind * 0.6               # the tip nods with the stride and the breath, and is thrown back by a cast
    pts = [(bx, hy - 7.6 * k), (bx - 0.5 * flop, hy - 13.6 * k), (bx + 1.2 * flop, hy - 18.8 * k),
           (bx + 5.6 * flop, hy - 21.6 * k), (bx + 10.4 * flop, hy - 20.2 * k + nod * 0.5),
           (bx + 13.0 * flop, hy - 16.4 * k + nod)]
    cel(draw, Limb(pts, [9.2 * k, 6.5 * k, 4.3 * k, 3.0 * k, 1.8 * k, 0.6]), HAT, sh=(1.7, 0.7))
    # gold band round the base of the cone, with a star on the front
    y0, y1 = hy - 7.6 * k, hy - 10.5 * k
    w0, w1 = 9.2 * k, 7.9 * k
    cel(draw, Poly([(bx - w0, y0), (bx + w0, y0), (bx + w1 - 0.2 * flop, y1), (bx - w1 - 0.2 * flop, y1)]),
        GOLD, sh=(0.0, 0.8), lw=TRIM_LW)
    if not r.back:
        # a star pinned on it, bigger than the band so its points show against the hat
        sx, sy = bx + d * 4.0, (y0 + y1) / 2.0 - 0.2
        star(draw, sx, sy, 3.7, ink(GOLD), inner=0.5)
        star(draw, sx, sy, 2.9, lit(GOLD, 1.8))
    # stars embroidered on the cone
    for (u, v, rad) in ((0.4 * flop, -14.4, 1.5), (3.6 * flop, -18.8, 1.15)):
        star(draw, bx + u * k, hy + v * k, rad, GOLD)


def _mane(r, draw):
    """His white hair and beard, one mass round the face (drawn piece by piece the side hair
    was a pair of ear muffs, and in profile a white ear on a bald head)."""
    hx, hy, rx, d = r.hx, r.head_cy, r.head_rx, r.d
    if d:
        u = lambda x: hx + d * x
        trail = abs(r.ph) * 0.6
        parts = [Ell(u(4.6), hy + 10.2, 5.6, 6.4), Ell(u(1.0), hy + 7.6, 3.6, 3.8),
                 Ell(u(5.8), hy + 15.4, 3.3, 3.4), Ell(u(8.6), hy + 7.2, 2.9, 1.8),
                 # the hair: down the back of the head from under the brim to his collar, and a
                 # sideburn forward to the beard
                 Ell(u(-7.0), hy + 0.6, 4.8, 6.0), Ell(u(-8.1 - trail), hy + 6.4, 3.9, 5.2),
                 Ell(u(-4.4), hy + 4.6, 2.7, 3.8)]
        strands = [[(u(3.2), hy + 10.6), (u(3.8), hy + 14.2)], [(u(6.4), hy + 10.2), (u(6.6), hy + 13.4)],
                   [(u(-8.0), hy + 3.0), (u(-8.8 - trail), hy + 8.6)]]
    else:
        parts = [Ell(hx, hy + 10.6, 7.2, 7.0), Ell(hx - 7.4, hy + 8.0, 3.4, 3.5),
                 Ell(hx + 7.4, hy + 8.0, 3.4, 3.5), Ell(hx, hy + 16.2, 3.9, 3.6),
                 Ell(hx - 2.8, hy + 7.2, 3.1, 1.8), Ell(hx + 2.8, hy + 7.2, 3.1, 1.8)]
        for s in (-1, 1):
            x = hx + s * (rx - 0.6)
            parts += [Ell(x, hy - 0.4, 2.8, 3.6), Ell(x + s * 0.6, hy + 3.4, 2.5, 3.2)]
        strands = [[(hx - 3.4, hy + 11.0), (hx - 2.4, hy + 15.4)], [(hx + 3.4, hy + 11.0), (hx + 2.4, hy + 15.4)],
                   [(hx, hy + 12.2), (hx, hy + 17.2)]]
    blob(draw, parts, BEARD, sh=(1.2, 1.3), tone=BEARD_SHADE)
    for s in strands:
        cel(draw, Limb(s, [0.45, 0.3]), BEARD_SHADE, sh=None, line=False)


def _back_hair(r, draw):
    """From behind: long white hair out from under the brim, over his shoulders in three locks
    that sway with the stride."""
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    sway = r.ph * 0.7
    parts = [Ell(hx, hy + 0.6, rx + 0.9, ry + 0.4),
             Ell(hx - 6.6 + sway, hy + 9.4, 4.6, 4.6), Ell(hx + sway * 1.4, hy + 11.4, 5.0, 4.8),
             Ell(hx + 6.6 + sway, hy + 9.4, 4.6, 4.6)]
    blob(draw, parts, BEARD, sh=(1.3, 1.4), tone=BEARD_SHADE)
    for (x0, x1) in ((-3.9, -3.3), (3.9, 3.3)):
        cel(draw, Limb([(hx + x0, hy + 6.4), (hx + x1 + sway, hy + 12.6)], [0.5, 0.3]), BEARD_SHADE,
            sh=None, line=False)


def _brows(r, draw):
    """Bushy white brows; in an attack their inner ends come down over the eyes."""
    e1, e2, ey, _, _ = face_anchor(r)
    k = r.head_rx / 12.4
    scowl = 1.1 if r.act else 0.0
    pairs = ((-1, e1), (1, e2)) if not r.d else ((-r.d, e1), (r.d, e2))
    for side, ex in pairs:
        w = 1.0 if (not r.d or side == -r.d) else 0.7
        blob(draw, [Ell(ex - side * 0.5 * scowl, ey - 4.1 * k + scowl, 2.3 * w, 1.05),
                    Ell(ex + side * 1.9 * w, ey - 4.4 * k - scowl * 0.3, 1.3 * w, 0.9)],
             BEARD, sh=(0.0, 0.5), tone=BEARD_SHADE, lw=0.8)


def _sleeve_cuff(r, draw, side, reach, out=0.0, lift=0.0):
    _, e, w, h = arm_pts(r, side, reach, lift, out)
    dx, dy = w[0] - e[0], w[1] - e[1]
    ln = (dx * dx + dy * dy) ** 0.5 or 1.0
    ux, uy = dx / ln, dy / ln
    px, py = -uy, ux
    a = (w[0] - ux * 2.4, w[1] - uy * 2.4)
    b = (w[0] + ux * 0.6, w[1] + uy * 0.6)
    near = r.near(side)
    cel(draw, Poly([(a[0] + px * 2.1, a[1] + py * 2.1), (b[0] + px * 3.1, b[1] + py * 3.1),
                    (b[0] - px * 3.1, b[1] - py * 3.1), (a[0] - px * 2.1, a[1] - py * 2.1)]),
        ROBE if near else shade(ROBE, 0.6), sh=(0.6, 0.6))
    # the gold edge of the bell: round-ended, so what shows either side of the hand is a rim
    # and not a pair of points
    cel(draw, Limb([(b[0] + px * 2.5, b[1] + py * 2.5), (b[0] - px * 2.5, b[1] - py * 2.5)], [0.8, 0.8], cap0=True),
        GOLD if near else shade(GOLD, 0.6), sh=None, lw=TRIM_LW)


def _arm(r, draw, side, reach=0.0, out=0.0, lift=0.0):
    rig_arms(r, draw, ROBE, SKIN, sides=(side,), hands=False, reach=reach, out=out, lift=lift)
    _sleeve_cuff(r, draw, side, reach, out, lift)


def _staff(r, draw, grip, lean, drop=0.0, orb_k=1.0):
    """Planted on the ground through the hand at `grip`, its head `lean` units to that side of
    its foot; the orb rides above the brim (`drop` units lower when the staff is tipped at
    something). The orb glows, more as he breathes in and most as he casts (`orb_k` is its size
    then), and its sparkles turn about it. Says where the orb is."""
    p = r.pose
    tick = r.frame if p.kind == "walk" else p.t
    gx, gy = grip
    bot_y, top_y = r.base_y - 1.0, r.head_cy - 14.6 + drop
    t = (bot_y - gy) / (bot_y - top_y)
    bot = (gx - lean * t, bot_y)
    top = (bot[0] + lean, top_y)
    cel(draw, Limb([bot, top], [1.3, 1.15]), STAFF, sh=(0.7, 0.0), lw=0.7)
    ux, uy = top[0] - bot[0], top[1] - bot[1]
    ln = (ux * ux + uy * uy) ** 0.5
    ux, uy = ux / ln, uy / ln
    px, py = -uy, ux
    ox, oy = top[0] + ux * 3.5, top[1] + uy * 3.5
    glow(draw, ox, oy, (4.6 + 0.4 * p.t) * orb_k, ORB, 0.8 + 0.15 * p.t + (0.4 if p.acting else 0.0))
    # a gold crescent cradling the orb
    cres = [(-4.0, -0.4), (-1.6, 1.6), (1.6, 1.6), (4.0, -0.4), (2.6, -2.4), (-2.6, -2.4)]
    cel(draw, Poly([(top[0] + px * a + ux * b, top[1] + py * a + uy * b) for (a, b) in cres]),
        GOLD, sh=(0.0, 0.6), lw=TRIM_LW)
    cel(draw, Ell(ox, oy, 3.6 * orb_k, 3.6 * orb_k), lit(ORB, 0.8) if p.acting else ORB, sh=(1.1, 1.1), hi=(0.8, 0.8))
    Ell(ox - 1.0, oy - 1.0, (1.3 + 0.25 * p.t) * orb_k, (1.3 + 0.25 * p.t) * orb_k).draw(draw, fill=ORB_CORE)
    if p.ready:
        # gathering: all of its sparkles at once, drawn in toward it
        for i, (dx, dy) in enumerate(SPARK_AT[0] + SPARK_AT[2]):
            sparkle(draw, ox + dx * 0.9, oy + dy * 0.9, 2.1 if i % 2 == 0 else 1.6, SPARKS[i % 3])
    elif not p.strike:
        for i, (dx, dy) in enumerate(SPARK_AT[tick % 4]):
            sparkle(draw, ox + dx, oy + dy, 1.9 if i == 0 else 1.4, SPARKS[(tick + i) % 3])
    return (ox, oy)


def _hem(r, draw, flare, sway, tall=2.1):
    """The robe's gold hem: the band rig_robe(trim=) draws, taller and thinly lined."""
    cx, d = r.cx, r.d
    top, hem = r.sh_y - 2.4, r.base_y - 2.6
    if d:
        f = ((cx + d * 4.3, top + 1.8), (cx + d * (4.6 + flare * 0.5) + sway * d, hem))
        b = ((cx - d * 4.5, top + 1.5), (cx - d * (4.6 + flare * 0.8) - sway * d, hem))
    else:
        w = r.sh_w
        f = ((cx + w, r.sh_y + 0.6), (cx + w + flare + sway, hem))
        b = ((cx - w, r.sh_y + 0.6), (cx - w - flare + sway, hem))

    def at(edge, y):
        (x0, y0), (x1, y1) = edge
        return (x0 + (x1 - x0) * (y - y0) / (y1 - y0), y)

    cel(draw, Poly([at(b, hem - tall), at(f, hem - tall), f[1], b[1]]), GOLD, sh=(0.0, 0.6), lw=TRIM_LW)


def _sash(r, draw):
    """A dark sash at the waist with a gold clasp (a gold belt ran cuff to cuff through both
    hands as one bar)."""
    cx, d, y = r.cx, r.d, r.waist_y + 1.0
    w = 4.6 if d else r.hip_w + 0.7
    cel(draw, RRect(cx - w, y, cx + w, y + 2.3, 0.6), SASH, sh=None, lw=0.7)
    if r.front:
        cel(draw, RRect(cx - 1.7, y - 0.5, cx + 1.7, y + 2.8, 0.7), GOLD, sh=None, lw=TRIM_LW)


def _robe_stars(r, draw):
    if r.back:
        # a gold moon with a star in its arms, on the back of the robe under the mane
        x, y = r.cx + r.wind * 0.3, r.hip_y + 2.6
        layer = draw.sub()
        Ell(x, y, 3.5, 3.5).draw(layer, fill=GOLD, outline=ink(GOLD), width=TRIM_LW)
        Ell(x + 1.7, y - 1.1, 3.0, 3.0).draw(layer, fill=CLEAR)
        draw.merge(layer)
        star(draw, x + 2.0, y - 1.0, 1.7, lit(GOLD, 1.6))
        pts = ((-4.6, -0.4), (4.8, 5.0))
    elif r.d:
        pts = ((r.d * 1.6, 2.2), (-r.d * 2.4, 5.4))
    else:
        pts = ((-4.0, 2.6), (4.2, 4.4), (-1.4, 6.8))
    for (u, v) in pts:
        sparkle(draw, r.cx + u, r.hip_y - 3.0 + v, 1.3, GOLD, core=GOLD)


def draw_wizard(draw, ox, oy, direction, frame):
    p = pose()                                                 # every pose here is drawn on purpose
    r = rig(ox, oy, direction, frame, head=0.95, main=0)              # he poses his own arms
    rs = rig(ox, oy, direction, frame, head=0.95, step=0, main=0)   # the arm that carries does not swing
    d = r.d
    flare = 3.4
    # The staff is in his left hand: screen right head-on, screen left from
    # behind, and the far hand in profile. He casts with the other.
    ss = (1 if not r.back else -1) if not d else -d
    f = -ss
    free = (0.0, 0.0, 0.0)                                     # the free arm: its reach, out and lift
    reach, out = (0.3, 8.2) if d else (0.8, 4.1)
    lean = d * 5.0 if d else ss * 4.4
    lift, drop, orb_k = 0.0, 0.0, 1.0
    if p.ready:
        # the staff drawn upright and a little off the hip, the orb flaring
        lean, lift, orb_k = (d * 1.2 if d else ss * 1.0), 1.6, 1.12
        if d:
            out = 6.6
        # and the free hand drawn back with the spell gathering over it: out past his hair
        # head-on and from behind, behind him in profile
        free = (0.0, -9.0, 4.6) if d else (0.0, 6.0, 6.5)
    elif p.strike:
        # tipped at the target: ahead in profile, out and toward us head-on, out and away from behind
        # (the free hand goes after it: thrust out ahead, at us, or up beside his head)
        orb_k = 1.25
        if d:
            lean, drop, out, free = d * 10.0, 6.0, 6.4, (2.2, 0.0, -2.0)
        elif r.back:
            lean, drop, out, free = ss * 8.0, 4.0, 5.2, (0.0, 4.5, 11.0)
        else:
            lean, drop, out, free = ss * 8.4, 10.0, 5.2, (1.2, 0.0, 1.0)
    grip = hand_at(rs, ss, reach, lift, out)
    orb = None
    if d:
        # planted well ahead of him, on his far side: only the brim crosses it
        orb = _staff(r, draw, grip, lean, drop, orb_k)
        _arm(rs, draw, -d, reach, out, lift)
        rig_hand(rs, draw, -d, SKIN, reach, lift, out=out)
    rig_legs(r, draw, shade(ROBE, 1.4), SHOE)
    # in profile the hem flares on both strides (the kit's opens on one and closes on the other)
    rr = rig(ox, oy, direction, frame, head=0.95, step=abs(r.step) * 1.7) if d else r
    rig_robe(rr, draw, ROBE, flare=flare)
    _hem(r, draw, flare, rr.wind * 0.8)
    _robe_stars(r, draw)
    _sash(r, draw)
    if not d:
        _arm(r, draw, f, free[0], free[1], free[2])
        _arm(rs, draw, ss, reach, out, lift)
    if r.back:
        # beside him, under his hair and the brim
        orb = _staff(r, draw, grip, lean, drop, orb_k)
        if p.strike:
            burst(draw, orb[0], orb[1], 7.8, FLASH, points=6, rot=-90.0, core=ORB_CORE)
    head_skull(r, draw, SKIN, ears=False)
    if r.back:
        _back_hair(r, draw)
    else:
        head_face(r, draw, SKIN, iris=IRIS, mood="sharp" if p.acting else "bright", mouth=None, brows=False)
        _mane(r, draw)
        if p.strike:
            _, _, _, mx, my = face_anchor(r)
            ms_mouth(draw, mx, my + 0.6, "open", SKIN, 1.1 if not d else 0.9)
        _brows(r, draw)
    _hat(r, draw)
    if d:
        _arm(r, draw, f, free[0], free[1], free[2])
    elif not r.back:
        orb = _staff(r, draw, grip, lean, drop, orb_k)
    if not d:
        rig_hand(rs, draw, ss, SKIN, reach, lift, out=out)
    h = rig_hand(r, draw, f, SKIN, free[0], free[2], out=free[1])
    if p.ready:
        # the spell gathering over his free hand, the orb's own light
        glow(draw, h[0], h[1] - 3.2, 4.2, ORB, 1.2)
        cel(draw, Ell(h[0], h[1] - 3.2, 1.7, 1.7), lit(ORB, 0.8), sh=None, lw=0.6)
        sparkle(draw, h[0], h[1] - 3.2, 3.0, ORB_CORE)
    elif p.strike and not r.back:
        burst(draw, orb[0], orb[1], 7.8, FLASH, points=6, rot=-90.0, core=ORB_CORE)
        sparkle(draw, h[0] + (d * 2.6 if d else 0.0), h[1] + (0.0 if d else 2.6), 2.4, ORB_CORE)


def main():
    generate_character("wizard", draw_func=draw_wizard)
    # The app icon is the wizard (imported here: generate_icon imports this module)
    import generate_icon
    generate_icon.main()


if __name__ == "__main__":
    main()
