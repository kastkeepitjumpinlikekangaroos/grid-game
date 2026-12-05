#!/usr/bin/env python3
"""Undead/Dark character sprite generators (IDs 27-41).

Fifteen creatures of the night, in MapleStory's style -- spooky-cute rather
than grim. Each has one silhouette nobody else in the category shares: the
necromancer's skull staff, the skeleton king's crown and ermine, the banshee's
streaming hair, the lich's gem cowl, the ghoul's hunch, the reaper's scythe,
the shade's smoke, the revenant's rust and ghost-fire, the gravedigger's
shovel, the dullahan's missing head, the phantom's mask, the mummy's
bandages, the death knight's skull visor, the shadowfiend's horns and wings,
and the poltergeist's sheet and flying crockery.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, GOLD, LEATHER, STEEL, WOOD, SKIN, SKIN_PALE, HAIR_STYLES,
    Ell, Limb, Poly, RRect, arc_pts, blade, blob, cel, cloud, flame, flame_pts, gem,
    generate_character, hand_at, head_face, head_skull, hood_opening, ink, lit, mix, ms_eye,
    ms_mouth, rig, rig_arms, rig_belt, rig_cape, rig_hair, rig_hand, rig_head, rig_hood, rig_legs,
    rig_robe, rig_torso, shade, sparkle, star, stroke, xform, arm_pts, face_anchor, bez,
)

BONE = (240, 234, 214)
VOID = (30, 22, 40)


def _sides(r):
    return (-1, 1) if not r.d else (r.d,)


def _hold_side(r):
    return (1 if not r.back else -1) if not r.d else r.d


def _dir(direction):
    return {DOWN: 0, UP: 0, LEFT: -1, RIGHT: 1}[direction], direction == UP


def skull(draw, x, y, rx, ry, d=0, glow=(255, 70, 70), back=False, bone=BONE, teeth=True):
    """A chibi skull: a big round cranium over a short jaw, huge dark sockets
    with a glowing pupil in each."""
    jaw = RRect(x - rx * 0.62 + d * 1.4, y + ry * 0.35, x + rx * 0.62 + d * 1.4, y + ry * 1.02, rx * 0.3)
    blob(draw, [Ell(x, y - ry * 0.1, rx, ry * 0.92), jaw], bone, sh=(1.2, 1.0))
    if back:
        return
    if d:
        sx = [(x + d * rx * 0.34, 1.0), (x + d * rx * 0.86, 0.6)]
    else:
        sx = [(x - rx * 0.4, 1.0), (x + rx * 0.4, 1.0)]
    for (ex, w) in sx:
        Ell(ex, y + ry * 0.1, rx * 0.3 * w, ry * 0.34).draw(draw, fill=VOID)
        if glow is not None:
            Ell(ex + d * 0.3, y + ry * 0.14, rx * 0.12 * w + 0.3, ry * 0.12 + 0.2).draw(draw, fill=glow)
            Ell(ex + d * 0.3 - 0.3, y + ry * 0.06, 0.45, 0.45).draw(draw, fill=(255, 255, 255))
    nx = x + d * rx * 0.62
    Poly([(nx - 0.9, y + ry * 0.56), (nx + 0.9, y + ry * 0.56), (nx, y + ry * 0.4)]).draw(draw, fill=VOID)
    if teeth:
        jx = x + d * 1.8
        n = 4 if not d else 3
        for i in range(n):
            tx = jx - (n - 1) * 1.1 + i * 2.2
            stroke(draw, [(tx, y + ry * 0.72), (tx, y + ry * 0.98)], 0.5, shade(bone, 1.8))
        stroke(draw, [(jx - n * 1.1, y + ry * 0.74), (jx + n * 1.1, y + ry * 0.74)], 0.5, shade(bone, 1.8))


def ribcage(draw, x, y, w, h, bone=BONE, back=False):
    cel(draw, RRect(x - w, y, x + w, y + h, w * 0.5), VOID, sh=None, line=False)
    stroke(draw, [(x, y + 0.4), (x, y + h)], 0.9, bone)
    for i in range(3):
        yy = y + 1.2 + i * (h - 1.6) / 3.0
        ww = w * (1.0 - i * 0.12)
        stroke(draw, [(x - ww, yy + 1.0), (x - ww * 0.4, yy), (x, yy + 0.3), (x + ww * 0.4, yy), (x + ww, yy + 1.0)],
               0.8, bone)


def bone_arm(draw, a, b, color=BONE, width=1.0):
    cel(draw, Limb([a, b], [width, width]), color, sh=None, lw=0.8)
    for p in (a, b):
        cel(draw, Ell(p[0], p[1], width * 1.4, width * 1.4), color, sh=None, lw=0.8)


# ===================================================================
# NECROMANCER (27) -- pale, hooded, a skull staff with soul fire
#
# A master of the dead in a fantasy MMO's dress: a pointed hood and a mantle
# cut in points under it, a step darker than the robe and edged in his green,
# a dark stole down the robe, a grimoire at his belt, his mark alight on the
# back of the hood, and a staff of old bone with charms under its skull.
# Standing, the skull's fire gutters and the soul that keeps him company
# drifts about his free hand. To attack he lifts the staff and calls the soul
# into his hand as a flame ("ready"), then levels the staff and the skull
# flies off its head alight: his death bolt, as the game then draws it
# ("strike").
# ===================================================================

from sprite_base import CLEAR, clipped, crystal, hood_shape  # kit pieces the import above leaves out

NEC_SOUL = (132, 255, 150)
NEC_SKIN = (232, 226, 236)
SOUL_FIRE = ((70, 200, 110), (132, 255, 150), (226, 255, 226))
NEC_TRIM = (86, 196, 120)
NEC_STAFF = (214, 204, 178)


# -- shared by the three hooded ones (Necromancer, Lich, Reaper) --------------

def _hood_pts(r, peak=0.0):
    """sprite_base.hood_shape, with the drape the right way round facing left.
    (The kit lists the drape's points front to back after an arc that, facing
    left, ends at the back: the outline crosses itself and the cowl under the
    chin comes out a bow tie.)"""
    pts = list(hood_shape(r, peak, drape=False).pts)
    hx, y, d = r.hx, r.sh_y, r.d
    if d > 0:
        pts += [(hx + 5.4, y + 0.6), (hx - 2.0, y + 2.4), (hx - 7.6, y + 1.0)]
    elif d < 0:
        pts += [(hx + 7.6, y + 1.0), (hx + 2.0, y + 2.4), (hx - 5.4, y + 0.6)]
    else:
        sw = r.sh_w + 1.9
        pts += [(hx + sw, y + 1.4), (hx + 3.0, y + 2.6), (hx - 3.0, y + 2.6), (hx - sw, y + 1.4)]
    return Poly(pts)


def _hood(r, draw, cloth, peak=0.0, opening=1.0, lining=None):
    """rig_hood over _hood_pts; returns the hood's shape."""
    if lining is None:
        lining = shade(cloth, 1.4)
    shape = _hood_pts(r, peak)
    layer = draw.sub()
    cel(layer, shape, cloth, sh=(1.5, 1.2), line=False)
    if not r.back:
        hole = hood_opening(r, opening)
        hole.scaled(1.12, r.hx + r.d * 2.8, r.head_cy + 2.0).draw(layer, fill=lining)
        hole.draw(layer, fill=CLEAR)
        shape.draw(layer, fill=None, outline=ink(cloth), width=1.0)
        hole.draw(layer, fill=None, outline=ink(lining), width=0.8)
    else:
        shape.draw(layer, fill=None, outline=ink(cloth), width=1.0)
    draw.merge(layer)
    return shape


def _cowl_band(r, draw, color, w=1.9):
    """A trim band along the bottom of a hood's drape: what parts hood from
    robe when the two are one cloth, from behind most of all."""
    hx, y, d = r.hx, r.sh_y, r.d
    if d:
        edge = [(hx + d * 5.4, y + 0.6), (hx - d * 2.0, y + 2.4), (hx - d * 7.6, y + 1.0)]
    else:
        sw = r.sh_w + 1.9
        edge = [(hx - sw, y + 1.4), (hx - 3.0, y + 2.6), (hx + 3.0, y + 2.6), (hx + sw, y + 1.4)]
    cel(draw, Poly(edge + [(px, py - w) for (px, py) in edge[::-1]]), color, sh=None, lw=0.8)


def _hem_band(draw, robe, y0, color, cloth):
    """A trim band round the hem of the robe rig_robe returned, in its own
    colour. (rig_robe's own trim is 1.6 units, most of it shadow tone and ink
    line: gold comes out brown and bone mauve.)"""
    xs = [p[0] for p in robe.pts]
    x0, x1, y1 = min(xs) - 1.0, max(xs) + 1.0, max(p[1] for p in robe.pts) + 1.0
    clipped(draw, robe, lambda l: Poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]).draw(l, fill=color))
    clipped(draw, robe, lambda l: Poly([((x0 + x1) / 2.0 + 2.0, y0), (x1, y0), (x1, y1), ((x0 + x1) / 2.0 + 3.0, y1)]).draw(
        l, fill=shade(color, 0.8)))
    clipped(draw, robe, lambda l: stroke(l, [(x0, y0), (x1, y0)], 0.7, ink(color)))
    robe.draw(draw, fill=None, outline=ink(cloth), width=1.0)


def _hood_seam(r, draw, cloth, peak=0.0):
    """From behind: the seam down the back of a hood."""
    hx, hy, ry = r.hx, r.head_cy, r.head_ry
    stroke(draw, [(hx, hy - ry - 0.4 - peak * 0.5), (hx + 0.4, hy), (hx, r.sh_y - 0.2)], 0.9, shade(cloth, 1.7))


def _carry(r, top, reach=0.0):
    """In profile a staff is carried on the near shoulder: its butt in front
    of the hip, the shaft up across the body and on behind the hood to `top`,
    so the whole of it shows and none of it crosses the face. Returns the
    butt, where the near hand grips it, and the `out` that takes the arm
    there."""
    d = r.d
    gy = r.hip_y - 1.4 - reach * 3.2
    butt = (r.cx + d * 7.4, r.hip_y + 4.4)
    k = (gy - butt[1]) / (top[1] - butt[1])
    gx = butt[0] + (top[0] - butt[0]) * k
    return butt, (gx, gy), (gx - r.cx) * d - 0.6 - reach * 4.0


def _held_arm(r, draw, sleeve, side, out, reach=0.0):
    """The arm that carries the staff in profile: it does not swing with the
    walk (the staff slid across the body when it did)."""
    ph, r.ph = r.ph, 0.0
    rig_arms(r, draw, sleeve, sleeve, sides=(side,), hands=False, reach=reach, out=out)
    r.ph = ph


from sprite_base import (  # noqa: E402  (the kit of the poses' pass: an arm to a point, light and motion)
    arm_to, burst, comet, glow, pauldron, pose, rig_arm_to, rig_hand_at, rune, second_grip, slash,
)

# The Necromancer's own (2026-12): a fantasy MMO's master of the dead. The hood and the mantle under
# it are a step darker than the robe, a darker stole runs down the robe's front and back with his
# runes alight on it, a grimoire hangs at his belt, and the staff is old bone with charms tied under
# its skull. The glow is soul fire, small and cold on the dark cloth.
NC_HOOD = (64, 40, 102)
NC_ROBE = (100, 62, 142)
NC_STOLE = (46, 30, 72)
NC_BOOK = (158, 64, 70)
NC_HAIR = (62, 50, 74)
NC_BOOT = (60, 44, 70)


def _nc_soul(draw, x, y, lean, k=1.0):
    """A soul at his call: a ball of soul fire with a tail curling under it, and a little light of its own."""
    glow(draw, x, y + 0.4, 5.0 * k, NEC_SOUL, 0.55)
    blob(draw, [Ell(x, y, 2.6 * k, 2.5 * k),
                Limb([(x - lean * 0.4, y + 0.6), (x + lean * 1.8 * k, y + 3.4 * k), (x + lean * 0.8 * k, y + 6.0 * k)],
                     [2.1 * k, 1.3 * k, 0.6 * k])], SOUL_FIRE[1], sh=None, line_color=ink(SOUL_FIRE[0]), lw=0.8)
    Ell(x - 0.5, y - 0.5, 1.3 * k, 1.2 * k).draw(draw, fill=SOUL_FIRE[2])


def _nc_staff(draw, bot, top, flick, sway, k=1.0, skull_on=True, fire=1.0, hang=0.0):
    """His staff from its foot to its head: old bone, bound in dark cord where a hand goes, two
    finger bones on cords under its head (they swing: `hang`), and the skull in its soul fire.
    With `skull_on` off the skull has gone (it is his death bolt, thrown) and the fire burns in the
    empty cup. Says where the skull is."""
    ln = math.hypot(top[0] - bot[0], top[1] - bot[1]) or 1.0
    ux, uy = (top[0] - bot[0]) / ln, (top[1] - bot[1]) / ln
    cel(draw, Limb([bot, top], [1.25, 1.05]), NEC_STAFF, sh=(0.5, 0.0))
    for u in (0.3, 0.36):
        a = (bot[0] + ux * ln * u, bot[1] + uy * ln * u)
        stroke(draw, [(a[0] + uy * 1.3, a[1] - ux * 1.3), (a[0] - uy * 1.3, a[1] + ux * 1.3)], 0.8, NC_STOLE)
    sx, sy = top[0] + ux * 2.2 * k, top[1] + uy * 2.2 * k
    # the charms, hung from under the head
    cx0, cy0 = top[0] - ux * 1.2, top[1] - uy * 1.2
    for (o, drop) in ((-1.6, 4.4), (1.5, 5.8)):
        ex, ey = cx0 + o + hang * 1.1, cy0 + drop
        stroke(draw, [(cx0 + o * 0.4, cy0), (ex, ey)], 0.45, NC_STOLE)
        cel(draw, Ell(ex, ey + 0.9, 0.85, 1.35), BONE, sh=None, lw=0.5)
    glow(draw, sx, sy - 4.5 * k, 8.0 * k * fire, NEC_SOUL, 0.5)
    if skull_on:
        flame(draw, sx, sy - 2.6 * k, 8.4 * k * fire, (9.4 + flick) * k, SOUL_FIRE, sway=sway)
        skull(draw, sx, sy, 4.5 * k, 4.3 * k, glow=NEC_SOUL, teeth=False)
    else:
        flame(draw, sx, sy + 1.6, 6.4 * k, 7.4 * k, SOUL_FIRE, sway=sway)
        cel(draw, Poly([(sx - 2.8 * k, sy + 0.2), (sx + 2.8 * k, sy + 0.2), (sx + 1.7 * k, sy + 2.9 * k),
                        (sx - 1.7 * k, sy + 2.9 * k)]), NEC_STAFF, sh=(0.5, 0.0), lw=0.7)
    return sx, sy


def _nc_shot(draw, x, y, ang, d=0, k=1.0, back=False):
    """The death bolt at the instant it leaves: the skull off his staff, alight, its fire streaming back."""
    comet(draw, x, y, ang, 10.0 * k, 4.6 * k, SOUL_FIRE)
    skull(draw, x, y, 3.3 * k, 3.1 * k, d=d, glow=NEC_SOUL, back=back, teeth=False)


def _nc_book(draw, x, y, edge_on=False):
    """His grimoire, hung from the belt by a strap: oxblood leather, bone at its corners, a soul-green
    stone in its clasp."""
    w, h = (1.4, 2.9) if edge_on else (2.5, 3.0)
    stroke(draw, [(x, y - h - 2.6), (x, y - h)], 0.7, NC_STOLE)
    cel(draw, RRect(x - w, y - h, x + w, y + h, 0.6), NC_BOOK, sh=(0.6, 0.6), lw=0.8)
    if not edge_on:
        # (bone at its four corners and a stone in the middle were a red die)
        stroke(draw, [(x - w + 0.5, y), (x + w - 0.5, y)], 1.0, BONE)


def _nc_sigil(draw, x, y, k=1.0):
    """His mark, in lines of soul fire: a point down through a bar, a dot over it."""
    glow(draw, x, y, 4.6 * k, NEC_SOUL, 0.6)
    for line in ([(-2.2, -1.6), (0.0, 2.6), (2.2, -1.6)], [(-2.6, 0.3), (2.6, 0.3)], [(0.0, -1.2), (0.0, 2.6)]):
        stroke(draw, [(x + u * k, y + v * k) for (u, v) in line], 0.8, NEC_SOUL)
    Ell(x, y - 3.0 * k, 0.75, 0.75).draw(draw, fill=NEC_SOUL)


def _nc_mantle(r, draw):
    """The mantle under the hood, over the shoulders: the hood's cloth, edged in his green, its
    hem cut in points. It is what gives a robed caster shoulders."""
    cx, sy, d = r.cx + r.lean * 0.8, r.sh_y, r.d
    w = r.sh_w
    if d:
        pts = [(cx - d * 5.6, sy - 0.6), (cx + d * 4.8, sy - 0.6), (cx + d * 5.6, sy + 3.4), (cx + d * 2.6, sy + 4.8),
               (cx + d * 0.4, sy + 6.8), (cx - d * 2.2, sy + 4.6), (cx - d * 4.6, sy + 6.2), (cx - d * 6.6, sy + 3.4)]
    elif r.back:
        pts = [(cx - w, sy - 1.5), (cx + w, sy - 1.5), (cx + w + 3.4, sy + 3.6), (cx + w + 0.8, sy + 6.4),
               (cx + 4.2, sy + 5.6), (cx, sy + 10.4), (cx - 4.2, sy + 5.6), (cx - w - 0.8, sy + 6.4),
               (cx - w - 3.4, sy + 3.6)]
    else:
        pts = [(cx - w, sy - 1.5), (cx + w, sy - 1.5), (cx + w + 3.4, sy + 3.4), (cx + w + 0.8, sy + 6.2),
               (cx + 3.6, sy + 4.4), (cx, sy + 6.6), (cx - 3.6, sy + 4.4), (cx - w - 0.8, sy + 6.2),
               (cx - w - 3.4, sy + 3.4)]
    shape = Poly(pts)
    cel(draw, shape, NC_HOOD, sh=(1.2, 0.9))
    edge = pts[2:]
    clipped(draw, shape, lambda l: stroke(l, [(x, y - 0.9) for (x, y) in edge], 1.5, NEC_TRIM))
    shape.draw(draw, fill=None, outline=ink(NC_HOOD), width=1.0)


def draw_necromancer(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, main=0)                   # he places his own arms
    p, d, cx, base, sy = r.pose, r.d, r.cx, r.base_y, r.sh_y
    # The staff is in his left hand, upright at his side: screen right head-on, screen left from
    # behind. In profile it is carried on the near shoulder, so the skull and its fire stand
    # behind the hood and nothing crosses his face. The other hand is the one a soul comes to.
    s = (1 if not r.back else -1) if not d else d
    f = -s
    walk = p.kind == "walk"
    t = p.t
    flick = [0, 1, 0, 1][frame] if walk else (0.0, 1.0, 0.4)[t]
    sway = [0.0, 1.2, 0.0, -1.2][frame] if walk else (0.0, 1.0, -0.7)[t]
    hang = r.ph if walk else ((0.0, 0.5, 0.9)[t] if not p.acting else r.wind * 0.5)
    on = lambda a, c, u: (a[0] + (c[0] - a[0]) * u, a[1] + (c[1] - a[1]) * u)
    crown = base - 22.3 - r.head_ry                             # his head's middle with no breath in it
    # --- the staff (foot, head), where each hand is, and what is thrown, by pose ---
    k, skull_on, fire = 1.0, True, 1.0
    grip, free_to, shot = None, None, None                      # None: that arm is the rig's own
    if d:
        if p.ready:
            # cocked back over the shoulder, its foot off the ground; the far hand out, a soul called into it
            bot, top = (cx + d * 9.0, r.hip_y + 0.5), (cx - d * 12.0, r.head_cy - 8.4)
            grip, free_to, fire = on(bot, top, 0.24), (cx + d * 12.5, sy + 3.2), 1.2
        elif p.strike:
            # levelled like a lance, and the skull gone from its head
            grip, top = (cx + d * 5.5, sy + 6.6), (cx + d * 14.0, sy + 2.2)
            bot, free_to, skull_on = on(grip, top, -1.7), (cx - d * 8.5, sy + 5.5), False
            shot = (cx + d * 20.8, sy + 0.9, 0.0 if d > 0 else 180.0)
        else:
            top = (cx - d * 15.0, r.head_cy - 6.4 + ([0.0, 0.6, 0.0, -0.6][frame] if walk else 0.0))
            bot, carried, carry_out = _carry(r, top)
    elif p.ready:
        # lifted and held out, the fire flaring; the free hand raised, a soul called into it
        bot, top = (cx + s * 11.0, base - 5.0), (cx + s * 16.0, base - 43.4)
        grip, free_to, fire = on(bot, top, 0.42), (cx + f * 12.5, sy - 1.5), 1.2
    elif p.strike and r.back:
        # tipped away up the screen: what shows of the blow is the skull flying off past his hood
        bot, top = (cx + s * 7.0, r.hip_y + 3.0), (cx + s * 15.0, sy - 8.5)
        grip, free_to, skull_on = on(bot, top, 0.36), (cx + f * 11.0, sy + 7.0), False
        shot = (cx + s * 17.6, sy - 18.0, -90.0)
    elif p.strike:
        # tipped out and toward us, its head dropped, and the skull coming at the camera
        bot, top = (cx + s * 8.5, base - 1.5), (cx + s * 15.0, sy - 3.5)
        grip, free_to, skull_on, k = on(bot, top, 0.52), (cx + f * 11.5, sy + 5.5), False, 1.15
        shot = (cx + s * 16.6, sy + 8.0, 90.0)
    else:
        grip0 = hand_at(r, s, 0.0, 0.0, 3.4)
        bot, top = (grip0[0] - s * 0.5, base - 1.0), (grip0[0] + s * 1.5, crown - 7.4)

    def staff():
        _nc_staff(draw, bot, top, flick, sway, k, skull_on, fire, hang)

    def arm(side, to, out=0.0):
        """One arm in its wide sleeve, a green cuff at the wrist; says where its hand is."""
        if to is not None:
            return rig_arm_to(r, draw, side, to[0], to[1], NC_ROBE, cuff=NEC_TRIM, hand=False, stretch=1.5)
        ph = r.ph
        if d and side == s:
            r.ph = 0.0                                          # the arm that carries does not swing with the walk
        rig_arms(r, draw, NC_ROBE, NEC_SKIN, sides=(side,), hands=False, out=out, cuff=NEC_TRIM)
        at = arm_pts(r, side, 0.0, 0.0, out)[3]
        r.ph = ph
        return at

    hands = {}
    if r.back:
        staff()
        if shot:
            _nc_shot(draw, shot[0], shot[1], shot[2], k=0.85, back=True)
    if d:
        hands[f] = arm(f, free_to)
        rig_hand_at(r, draw, f, hands[f], NEC_SKIN)
    rig_legs(r, draw, shade(NC_ROBE, 1.4), NC_BOOT)
    robe = rig_robe(r, draw, NC_ROBE, flare=3.4)
    # the stole: down the middle head-on and from behind, down the front edge in profile
    hem = base - 2.6
    if d:
        stole = Poly([(cx + d * 1.6 + r.lean * 0.8, sy - 2.0), (cx + d * 6.0, sy - 2.0), (cx + d * 9.0, hem + 1.0),
                      (cx + d * 3.4, hem + 1.0)])
    else:
        stole = Poly([(cx - 2.3, sy - 2.0), (cx + 2.3, sy - 2.0), (cx + 3.3 + r.wind * 0.6, hem + 1.0),
                      (cx - 3.3 + r.wind * 0.6, hem + 1.0)])
    clipped(draw, robe, lambda l: stole.draw(l, fill=NC_STOLE))
    _hem_band(draw, robe, base - 5.0, NEC_TRIM, NC_ROBE)
    rig_belt(r, draw, shade(NC_ROBE, 1.8), buckle=NEC_SOUL)
    if not d:
        _nc_book(draw, cx + f * 5.8, r.waist_y + 6.0)
    if d:
        if grip is None:
            arm(s, None, carry_out)
            hands[s] = carried
        else:
            hands[s] = arm(s, grip)
        _nc_mantle(r, draw)
        staff()
    else:
        hands[s] = arm(s, grip, 3.4)
        hands[f] = arm(f, free_to)
        _nc_mantle(r, draw)
    rig_head(r, draw, NEC_SKIN, hair=NC_HAIR, style="swept", eye_color=(60, 200, 110),
             expression="open" if p.strike else ("set" if p.ready else "smirk"), mood="sharp", blush=False)
    if not r.back:
        e1, e2, ey, _, _ = face_anchor(r)
        for ex in ((e1, e2) if not d else (e1,)):
            stroke(draw, [(ex - 1.8, ey + 3.4), (ex + 1.8, ey + 3.4)], 0.5, shade(NEC_SKIN, 1.4))
    _hood(r, draw, NC_HOOD, peak=2.4)
    if r.back:
        _hood_seam(r, draw, NC_HOOD, 2.4)
        _nc_sigil(draw, r.hx, r.head_cy + 1.6, 1.25)
    elif not d:
        # a skull for a clasp, where the mantle closes
        cel(draw, Ell(cx, sy + 2.0, 2.7, 2.5), BONE, sh=(0.5, 0.5), lw=0.8)
        for u in (-1, 1):
            Ell(cx + u * 1.05, sy + 2.2, 0.75, 0.9).draw(draw, fill=VOID)
        staff()
    for side, at in hands.items():
        if not (d and side == f):
            rig_hand_at(r, draw, side, at, NEC_SKIN)
    # --- the soul that keeps him company, on the side away from the staff (ahead of him in
    # profile): it drifts about his hand standing, comes into it for "ready", and is spent in the blow
    if p.ready:
        hx0, hy0 = hands[f]
        glow(draw, hx0, hy0 - 3.4, 6.0, NEC_SOUL, 0.8)
        flame(draw, hx0 + (d or f) * 0.4, hy0 - 1.2, 6.2, 8.2, SOUL_FIRE, sway=(d or f) * 0.8)
    elif p.strike:
        if shot and not r.back:
            _nc_shot(draw, shot[0], shot[1], shot[2], d=d, k=1.0 if d else 1.4)
    else:
        bobw = [0.0, -1.2, 0.4, 1.2][frame] if walk else (0.0, -1.1, -2.0)[t]
        drift = 0.0 if walk else (0.0, 0.9, 0.3)[t]
        if d:
            _nc_soul(draw, cx + d * (15.0 + drift), sy + 2.6 + bobw, -d)
        else:
            _nc_soul(draw, cx + f * (16.0 + drift), sy + 2.0 + bobw, f)


# ===================================================================
# SKELETON KING (28) -- crown, ermine-trimmed cape, bone axe
#
# Standing, his jaw works, the lights in his sockets rise and fall and a glint
# crosses his crown and his axe. To attack he takes the axe in both hands
# across his chest, its blade up beside his skull (upright behind his back in
# profile: "ready"), and brings it down with his jaw dropped in a war cry, the
# cut hanging in the air in the game's sick green ("strike").
# ===================================================================

SK_CAPE = (178, 34, 48)
SK_ERMINE = (250, 248, 244)
SK_GLOW = (255, 64, 60)
SK_FUR_SH = (206, 208, 226)    # the ermine's shadow side
SK_FAR = (200, 198, 204)       # the far arm and leg: a cool grey, lined slate like the near ones
SK_STEEL = (140, 152, 188)     # the axe's blade: the one cold thing on him, a step darker than his bones
SK_EDGE = (228, 234, 248)      # its ground edge

from sprite_base import CLEAR, clipped  # noqa: E402  (the file's import list belongs to both halves of it)


def _sk_bone(draw, a, b, far=False, width=1.15):
    """One long bone with a knob at each end, as one shape with one line round it. (The far
    limbs were shade(BONE), which is just saturated enough for the kit to line it in brown:
    a wooden leg. SK_FAR is a grey, lined slate like the near bones.)"""
    k = width * 1.4
    blob(draw, [Limb([a, b], [width, width]), Ell(a[0], a[1], k, k), Ell(b[0], b[1], k, k)],
         SK_FAR if far else BONE, sh=None, lw=0.7)


def _sk_skull(draw, x, y, d, back, jaw=0.0, blaze=0.0):
    """The file's chibi skull, as his own: in profile the far socket is cut off by the cheek
    instead of standing out past it (goggles), and from behind there is a crack down it.
    `jaw` is how far his jaw hangs open (it works as he stands, and drops for his war cry);
    `blaze` (0 to 1) how hot the lights in his sockets burn."""
    rx, ry = 10.8, 10.4
    cran = Ell(x, y - ry * 0.1, rx, ry * 0.92)
    jaw_box = RRect(x - rx * 0.62 + d * 1.4, y + ry * 0.35 + jaw, x + rx * 0.62 + d * 1.4, y + ry * 1.02 + jaw, rx * 0.3)
    blob(draw, [cran, jaw_box], BONE, sh=(1.2, 1.0))
    dark = shade(BONE, 1.8)
    if back:
        stroke(draw, [(x + 3.0, y - 4.6), (x + 1.2, y - 1.6), (x + 3.4, y + 0.8), (x + 2.0, y + 4.0)], 0.8, dark)
        stroke(draw, [(x + 1.2, y - 1.6), (x - 1.4, y - 0.4)], 0.7, dark)
        return
    if d:
        sockets = ((x + d * 3.0, 3.0, x + d * 3.4), (x + d * 8.7, 1.9, x + d * 8.1))
    else:
        sockets = tuple((x + s * rx * 0.4, rx * 0.3, x + s * rx * 0.4) for s in (-1, 1))
    sy = y + ry * 0.1

    def holes(l):
        for (ex, w, _) in sockets:
            Ell(ex, sy, w, ry * 0.34).draw(l, fill=VOID)

    clipped(draw, Ell(x, y - ry * 0.1, rx - 1.15, ry * 0.92 - 1.15), holes)
    if blaze:
        # the light fills the socket (kept inside it: spilt on the bone it would be a fever)
        def fire(l):
            for (ex, w, gx) in sockets:
                clipped(l, Ell(ex, sy, w, ry * 0.34), lambda m, gx=gx: glow(m, gx, sy + 0.4, 4.4, SK_GLOW, 0.5 + 0.7 * blaze))

        clipped(draw, Ell(x, y - ry * 0.1, rx - 1.15, ry * 0.92 - 1.15), fire)
    for (ex, w, gx) in sockets:
        k = min(1.0, w / 3.0 + 0.1)
        g = 1.0 + 0.3 * blaze
        Ell(gx, sy + 0.4, 1.6 * k * g, 1.45 * g).draw(draw, fill=SK_GLOW)
        Ell(gx - 0.4 * k, sy - 0.2, 0.5 + 0.25 * blaze, 0.5 + 0.25 * blaze).draw(draw, fill=(255, 255, 255))
    nx = x + d * rx * 0.6
    Poly([(nx - 0.9, y + ry * 0.56), (nx + 0.9, y + ry * 0.56), (nx, y + ry * 0.4)]).draw(draw, fill=VOID)
    jx = x + d * 3.6
    n = 4 if not d else 3
    if jaw > 0.2:
        RRect(jx - n * 1.1 + 0.3, y + ry * 0.74 - 0.2, jx + n * 1.1 - 0.3, y + ry * 0.74 + jaw, 0.5).draw(draw, fill=VOID)
    for i in range(n):
        tx = jx - (n - 1) * 1.1 + i * 2.2
        stroke(draw, [(tx, y + ry * 0.72 + jaw), (tx, y + ry * 0.98 + jaw)], 0.5, dark)
    stroke(draw, [(jx - n * 1.1, y + ry * 0.74 + jaw), (jx + n * 1.1, y + ry * 0.74 + jaw)], 0.5, dark)


def _sk_crown(draw, x, y, d, back, glint=False):
    """The crown, on a skull centred on (x, y): wider than the skull it sits on, five fat
    points with a ball on each, a ruby in the band. (It was 16 units across on a 21.6-unit
    skull, and its points were so thin they came out all shadow tone and line: brown.)"""
    y0 = y - 6.4
    tips = ((-11.4, -14.0), (-5.7, -15.6), (0.0, -17.8), (5.7, -15.6), (11.4, -14.0))
    pts = [(x - 10.6, y - 9.8)]
    for i, (u, v) in enumerate(tips):
        pts.append((x + u, y + v))
        if i < 4:
            pts.append((x + (u + tips[i + 1][0]) / 2.0, y - 10.6))
    pts.append((x + 10.6, y - 9.8))
    shape = Poly(pts + bez((x + 9.7, y0), (x, y0 + 2.6), (x - 9.7, y0), 8))
    cel(draw, shape, GOLD, sh=(1.1, 0.5), hi=(0.6, 0.5))
    clipped(draw, shape, lambda l: stroke(l, bez((x - 10.6, y - 10.3), (x, y - 7.7), (x + 10.6, y - 10.3), 8), 0.6,
                                          shade(GOLD, 1.8)))
    for (u, v) in tips:
        cel(draw, Ell(x + u, y + v - 0.2, 1.5, 1.5), GOLD, sh=None, lw=0.6)
    if not back:
        gem(draw, x + d * 5.0, y - 7.8 + (0.0 if d else 0.5), 2.0, SK_GLOW)
        if glint:
            sparkle(draw, x + d * 5.0 - 0.7, y - 8.5 + (0.0 if d else 0.5), 2.6, (255, 255, 255))


def _sk_axe(draw, grip, ang, flip, up, down, wide=1.0, glint=None):
    """His bone axe: a thigh bone for a haft, knuckles at its foot, and a great crescent of a
    blade bound on with gold, as tall as his skull. `up` and `down` are how far the haft runs
    past the grip each way, `flip` (+1/-1) the side the blade is on.

    (It was a small rounded pale blob on a stick, the same in every facing: a spatula.)
    `wide` narrows the blade, for one turned toward us or away in a blow; `glint` (0 to 1) puts
    a twinkle that far along its edge."""
    def at(pts):
        return xform([(u, v * wide) for (u, v) in pts], grip[0], grip[1], ang, 1.0, flip)

    foot = xform([(-down, -1.0), (-down, 1.0), (up + 0.2, 0.0)], grip[0], grip[1], ang, 1.0, flip)
    blob(draw, [Limb(at([(-down, 0.0), (up, 0.0)]), [1.3, 1.15]), Ell(foot[0][0], foot[0][1], 1.45, 1.45),
                Ell(foot[1][0], foot[1][1], 1.45, 1.45), Ell(foot[2][0], foot[2][1], 1.45, 1.45)], BONE, sh=(0.5, 0.3), lw=0.7)
    a, b = up - 9.4, up - 3.2
    m = (a + b) / 2.0
    edge = bez((a - 3.5, 7.6), (m, 11.2), (b + 3.5, 7.6), 10)
    body = [(a, 0.4)] + bez((a, 0.4), (a - 0.2, 4.4), (a - 3.5, 7.6), 5)[1:] + edge[1:] + \
        bez((b + 3.5, 7.6), (b + 0.2, 4.4), (b, 0.4), 5)[1:]
    bevel = edge + bez((b + 2.5, 6.8), (m, 9.4), (a - 2.5, 6.8), 10)
    low = [(a - 6.0, 0.0), (m, 0.0), (m, 14.0), (a - 6.0, 14.0)]
    cel(draw, Poly(at([(a + 0.6, -0.6), (m - 1.0, -3.2), (m + 1.0, -3.2), (b - 0.6, -0.6)])), SK_STEEL, sh=None, lw=0.8)
    cel(draw, Poly(at(body)), SK_STEEL, sh=None,
        regions=[(Poly(at(low)), shade(SK_STEEL, 0.9)), (Poly(at(bevel)), SK_EDGE)])
    cel(draw, Poly(xform([(a - 0.9, -1.8), (b + 0.9, -1.8), (b + 0.9, 1.8), (a - 0.9, 1.8)], grip[0], grip[1], ang, 1.0, flip)),
        GOLD, sh=None, lw=0.8)
    if glint is not None:
        gx, gy = at([(m + (glint - 0.5) * 6.0, 6.6)])[0]
        sparkle(draw, gx, gy, 2.3, (255, 255, 255))


def _sk_spots(draw, pts, k=1.25):
    """The black tails in ermine."""
    for (x, y) in pts:
        Poly([(x, y - 0.9 * k), (x + 0.8 * k, y + 1.0 * k), (x - 0.8 * k, y + 1.0 * k)]).draw(draw, fill=VOID)


def _sk_cape(r, draw, layer):
    """The king's cape: the kit's, cut fuller, with a band of ermine round the hem of its
    outside, so from behind he is a king and not a light bulb on a red trapezoid."""
    if (layer == "under" and r.back) or (layer == "over" and not r.back):
        return
    cx, d = r.cx, r.d
    sway = r.wind * 1.2
    bottom = r.base_y - 1.8
    lining = shade(SK_CAPE, 1.3)
    w = r.sh_w * 1.15
    if d:
        back = 8.6 + abs(sway) * 1.4
        cel(draw, Poly([(cx - d * 1.0, r.sh_y - 2.6), (cx - d * 4.6, r.sh_y - 1.0), (cx - d * back, bottom),
                        (cx - d * 1.2, bottom - 1.0), (cx + d * 1.0, r.hip_y - 2)]), lining, sh=(0.0, 0.0))
        outer = [(cx - d * 1.2, r.sh_y - 2.4), (cx - d * 4.6, r.sh_y - 0.8), (cx - d * back, bottom),
                 (cx - d * (back - 5.4), bottom - 0.7)]
        cel(draw, Poly(outer), SK_CAPE, sh=(0.8, 0.0))
        # the ermine at its hem, a shape of its own so it is lined in the fur's slate, not the cape's red
        k = 3.3 / (bottom - (r.sh_y - 0.8))
        cel(draw, Poly([(outer[2][0] + (outer[1][0] - outer[2][0]) * k - d * 0.3, bottom - 3.3), outer[2], outer[3],
                        (outer[3][0] + (outer[0][0] - outer[3][0]) * k, bottom - 3.6)]), SK_ERMINE, sh=None, lw=0.8)
        _sk_spots(draw, [(cx - d * (back - 2.6), bottom - 1.9)])
        return
    if not r.back:
        cel(draw, Poly([(cx - w + 0.4, r.sh_y - 2.8), (cx + w - 0.4, r.sh_y - 2.8), (cx + w + 3.0 + sway, bottom),
                        (cx - w - 3.0 + sway, bottom)]), lining, sh=(1.2, 0.0))
        return
    x0, x1 = cx - w - 2.4 + sway, cx + w + 2.4 + sway
    top = r.sh_y - 2.8
    cel(draw, Poly([(cx - w + 0.6, top), (cx + w - 0.6, top), (x1, bottom), (x0, bottom)]), SK_CAPE, sh=(1.8, 0.0),
        regions=[(Poly([(cx - 0.9, r.sh_y), (cx + 0.9, r.sh_y), (cx + 1.6 + sway, bottom), (cx - 1.6 + sway, bottom)]),
                  shade(SK_CAPE, 0.8))])
    # the ermine round its hem: a shape of its own, so it is lined in the fur's slate and not the
    # cape's red (which made a heavy dark corner of it)
    band = bottom - 3.4
    k = (band - top) / (bottom - top)
    b0, b1 = cx - w + 0.6 + (x0 - (cx - w + 0.6)) * k, cx + w - 0.6 + (x1 - (cx + w - 0.6)) * k
    cel(draw, Poly([(b0 - 0.5, band), (b1 + 0.5, band), (x1 + 0.6, bottom - 0.6), (x1 - 0.2, bottom + 0.3),
                    (x0 + 0.2, bottom + 0.3), (x0 - 0.6, bottom - 0.6)]), SK_ERMINE, sh=(1.6, 0.0), tone=SK_FUR_SH, lw=0.8)
    _sk_spots(draw, [(x0 + (x1 - x0) * t, band + 1.9) for t in (0.14, 0.38, 0.62, 0.86)])


SK_TRIM = (255, 238, 170)      # the pale rim of his gold: the pauldrons' foot
SK_ARC = (226, 250, 176)       # his axe's cut through the air: the sick green the game draws it in, pale enough
SK_ARC_RIM = (72, 150, 60)     # to show on grass, in a rim deep enough to show on snow


def _sk_arm(r, draw, side, to, far=False):
    """An arm of two bones bent at the elbow, its hand at `to`, a gold bracer at the wrist."""
    s0, e, w, h = arm_to(r, side, to[0], to[1])
    _sk_bone(draw, s0, e, far)
    _sk_bone(draw, e, h, far)
    _sk_bracer(draw, e, h, far)
    return h


def _sk_bracer(draw, a, b, far=False):
    """A band of gold round a forearm, by the wrist."""
    m = (a[0] + (b[0] - a[0]) * 0.62, a[1] + (b[1] - a[1]) * 0.62)
    cel(draw, Ell(m[0], m[1], 1.9, 1.7), shade(GOLD, 0.6) if far else GOLD, sh=None, lw=0.6)


def draw_skeletonking(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.92, main=0)       # he places his own arms
    p, d, cx, sy = r.pose, r.d, r.cx, r.sh_y
    ax_side = _hold_side(r)
    f = -ax_side
    hx, hy = r.hx, r.head_cy + 0.6
    walk = p.kind == "walk"
    t = p.t
    crown = r.base_y - 22.3 - r.head_ry + 0.6                   # his skull's middle with no breath in it
    # The axe. Head-on and from behind it stands at his side in his left hand, as tall as he
    # is, its blade turned out; in profile it is carried on the shoulder, the blade up behind
    # his skull, so nothing crosses his face or his ribs but the arm that holds it. To strike
    # he lifts it (up at his side head-on, upright behind his back in profile) and brings it
    # down: across his front at the camera, out beside him from behind, ahead of him in profile.
    wide, free_to, arc, held, two = 1.0, None, None, False, False
    jaw = (0.0, 0.7, 1.3)[t] if p.idle else 0.0                 # his jaw works as he stands
    blaze = (0.0, 0.25, 0.5)[t] if p.idle else 0.0
    glint = (None, 0.2, 0.7)[t] if p.idle else None
    ph = r.ph
    r.ph = ph * 0.25
    if d:
        if p.ready:
            grip, free_to, held = (cx - d * 9.5, sy - 3.5), (cx + d * 8.5, sy + 4.5), True
            axe = (grip, -90 - d * 8, -d, 21.0, 10.0)
        elif p.strike:
            grip, free_to, held, wide = (cx + d * 8.5, sy + 4.5), (cx - d * 8.0, sy + 5.5), True, 0.85
            axe = (grip, 24 if d > 0 else 156, d, 15.5, 5.0)
            arc = (cx + d * 4.5, sy + 3.0, 17.0) + ((298, 386) if d > 0 else (242, 154))
        else:
            grip = (cx + d * 6.4, r.hip_y - 2.2)
            top = (cx - d * 17.0, hy - 5.4 + [0.0, 0.5, 0.0, -0.5][frame])
            axe = (grip, math.degrees(math.atan2(top[1] - grip[1], top[0] - grip[0])), -d,
                   math.hypot(top[0] - grip[0], top[1] - grip[1]), 2.8)
    elif p.ready:
        # both hands on the haft, across his chest, the blade up beside his skull
        grip, held, wide, two = (cx + ax_side * 8.5, sy - 1.0), True, 0.85, True
        axe = (grip, -90 + ax_side * 28, ax_side, 17.0, 16.0)
        free_to = second_grip(grip, axe[1], 9.0)
    elif p.strike and r.back:
        # brought down beyond him: what shows is the blade out past his shoulder, and its cut beside his skull
        grip, free_to, held = (cx + ax_side * 9.5, sy + 4.0), (cx + f * 10.5, sy + 6.0), True
        axe = (grip, -90 + ax_side * 50, -ax_side, 16.0, 5.0)
        arc = (cx + ax_side * 2.0, sy - 2.0, 18.0) + ((260, 345) if ax_side > 0 else (280, 195))
    elif p.strike:
        grip, free_to, held, wide = (cx + ax_side * 0.5, r.waist_y - 0.5), (cx + f * 11.0, sy - 0.5), True, 0.8
        axe = (grip, 90 + ax_side * 52, -ax_side, 16.0, 4.0)
        arc = (cx + ax_side * 2.0, sy + 3.0, 17.0) + ((-52, 118) if ax_side > 0 else (232, 62))
    else:
        grip = arm_pts(r, ax_side, 0.0, 0.0, 2.6)[3]
        axe = (grip, -90 + ax_side * 9, ax_side, grip[1] - (crown - 11.4), r.base_y - 1.8 - grip[1])
    r.ph = ph
    if p.ready:
        blaze = 0.6
    elif p.strike:
        jaw, blaze = 2.6, 1.0

    def the_axe():
        _sk_axe(draw, *axe, wide=wide, glint=glint)

    def the_arc():
        if arc:
            slash(draw, arc[0], arc[1], arc[2], arc[3], arc[4], SK_ARC, width=4.4, rim=SK_ARC_RIM)

    _sk_cape(r, draw, "under")
    if r.back and p.acting:                                     # held before him, and the blow lands beyond him
        the_arc()
        the_axe()
    if d and p.ready:                                           # upright behind his back and his skull
        the_axe()
    # bone legs and arms
    for side in ((-1, 1) if not d else (-d, d)):
        hx0, hy0 = r.hip(side)
        fx, fy = r.foot(side)
        far = not r.near(side)
        _sk_bone(draw, (hx0, hy0 + 1.0), (fx, fy - 1.4), far)
        cel(draw, Ell(fx + d * 0.8, fy, 2.4, 1.4), SK_FAR if far else BONE, sh=None, lw=0.8)
    if d:
        if free_to:
            _sk_arm(r, draw, -d, free_to, True)
        else:
            s, e, w, h = arm_pts(r, -d)
            _sk_bone(draw, s, h, True)
    # ribcage and pelvis
    cel(draw, RRect(cx - 4.4, r.hip_y - 3.0, cx + 4.4, r.hip_y + 0.6, 1.6), BONE, sh=(0.6, 0.6))
    top_y, bot_y = r.sh_y - 2.4, r.waist_y + 1.0
    ln = r.lean * 0.6
    if d:
        cel(draw, RRect(cx - 3.9 + d * 0.3 + ln, top_y, cx + 3.9 + d * 0.3 + ln, bot_y, 2.2), BONE, sh=(0.8, 0.6))
        RRect(cx - 2.8 + d * 0.4 + ln, top_y + 1.2, cx + 2.8 + d * 0.4 + ln, bot_y - 0.9, 1.6).draw(draw, fill=VOID)
        for i in range(3):
            yy = top_y + 2.3 + i * 2.5
            stroke(draw, [(cx - d * 2.6 + ln, yy), (cx + d * 0.6 + ln, yy + 0.4), (cx + d * 3.4 + ln, yy + 1.5)], 0.9, BONE)
    else:
        cel(draw, RRect(cx - 5.4, top_y, cx + 5.4, bot_y, 2.6), BONE, sh=(0.8, 0.6))
        if not r.back:
            ribcage(draw, cx, r.sh_y - 1.4, 4.0, 6.4)
    # a gold belt with a ruby
    if not r.back:
        cel(draw, RRect(cx - 5.4, r.waist_y + 0.5, cx + 5.4, r.waist_y + 3.1, 0.8) if not d else
            RRect(cx - 4.0, r.waist_y + 0.5, cx + 4.4, r.waist_y + 3.1, 0.8), GOLD, sh=None, lw=0.8)
        gem(draw, cx + d * 3.6, r.waist_y + 1.8, 1.5, SK_GLOW)
    if d:
        if held:
            _sk_arm(r, draw, d, grip)
        else:
            # the arm that carries the axe, bent at the elbow; then the haft, up over the shoulder
            s = r.shoulder(d)
            el = (cx + d * 1.6, r.waist_y + 0.4)
            _sk_bone(draw, s, el)
            _sk_bone(draw, el, grip)
            _sk_bracer(draw, el, grip)
        if not p.ready:
            the_arc()
            the_axe()
        pauldron(r, draw, d, GOLD, trim=SK_TRIM, size=0.9, tiers=1)
    else:
        for side in (-1, 1):
            to = grip if side == ax_side else free_to
            if held:
                _sk_arm(r, draw, side, to)
            elif side == ax_side:
                _sk_bone(draw, r.shoulder(side), grip)
                _sk_bracer(draw, r.shoulder(side), grip)
            else:
                s, e, w, h = arm_pts(r, side)
                _sk_bone(draw, s, h)
                _sk_bracer(draw, s, h)
    _sk_cape(r, draw, "over")
    # the skull and the crown, and the ermine mantle on his shoulders: under the jaw from the
    # front, over the cape and the nape from behind
    def mantle():
        if d:
            blob(draw, [Ell(cx - d * 0.4 + ln, r.sh_y - 1.5, 6.4, 3.0)], SK_ERMINE, sh=(0.6, 0.8), tone=SK_FUR_SH)
            _sk_spots(draw, [(cx + d * 2.2 + ln, r.sh_y - 1.2), (cx - d * 2.6 + ln, r.sh_y - 1.0)])
        else:
            lift = 0.6 if r.back else 0.0
            blob(draw, [Ell(cx - 5.2, r.sh_y - 1.6 - lift, 4.6, 2.9), Ell(cx, r.sh_y - 1.0 - lift, 4.9, 2.8 + lift),
                        Ell(cx + 5.2, r.sh_y - 1.6 - lift, 4.6, 2.9)], SK_ERMINE, sh=(0.6, 0.8), tone=SK_FUR_SH)
            _sk_spots(draw, [(cx - 5.4, r.sh_y - 1.6 - lift), (cx, r.sh_y - 0.8 - lift), (cx + 5.4, r.sh_y - 1.6 - lift)])

    def shoulders():
        # a cap of gold on each shoulder, under the fur, its end showing past it (over the fur they
        # hid the ermine, and further out and down they were a gold shelf under it)
        for side in (() if d else (-1, 1)):
            pauldron(r, draw, side, GOLD, trim=SK_TRIM, size=0.9, tiers=1)

    if not r.back:
        shoulders()
        mantle()
    _sk_skull(draw, hx, hy, d, r.back, jaw, blaze)
    _sk_crown(draw, hx, hy, d, r.back, glint=p.idle and t == 2)
    if r.back:
        shoulders()
        mantle()
    if not d and not (r.back and p.acting):
        if not r.back:
            the_arc()
        the_axe()
    if not (r.back and p.acting):
        cel(draw, Ell(grip[0], grip[1], 2.0, 2.0), BONE, sh=None, lw=0.8)
        if two:
            cel(draw, Ell(free_to[0], free_to[1], 2.0, 2.0), BONE, sh=None, lw=0.8)


# ===================================================================
# BANSHEE (29) -- a wailing ghost woman with streaming hair
#
# A tear of blue glass at her brow and another at her throat, a deeper collar
# to her gown, and from behind the silver comb in her hair. She lays her poses
# out herself: standing she rides up and down on nothing, her hair and the
# wisp of her gown stir and her tears run; on the breath before her cry she
# is drawn up, eyes shut, hands to her cheeks ("ready"); and in the cry she is
# thrown forward, arms flung wide, jaw past her chin, and the keening ghost
# the game then flies leaves her mouth ("strike").
# ===================================================================

BAN_BODY = (140, 144, 204)
BAN_HAIR = (244, 244, 255)
BAN_HAIR_SH = (190, 198, 238)
BAN_GLOW = (170, 220, 255)
BAN_FACE = (190, 198, 238)
BAN_EYE = (50, 52, 110)
BAN_TEAR = (104, 176, 255)
BAN_HAND = (202, 210, 244)


BAN_DEEP = (96, 98, 172)        # her gown's collar, and the dark inside of a sleeve's bell
BAN_SILVER = (132, 146, 214)    # her circlet and her comb: silver gone blue, dark enough to show on white hair
BAN_KEEN = ((170, 180, 236), (226, 230, 255), (255, 255, 255))   # the keening ghost her cry becomes


def _ban_curtain(hx, hy, rx, ph, back, blow=0.0):
    """Her long hair head-on, as one mass: it falls from the head and floats
    out a little toward the tips, three locks a side, every one of them
    hanging down. (Six separate locks spreading from the head were a spider's
    legs.) From behind it parts below the waist, over the gown. `blow` throws
    the outer locks' tips wider and a little up, for her cry: never above
    where they leave the head (hair that rises is horns)."""
    def half(s):
        w = [math.sin(ph + s * 0.8 + i * 1.4) for i in range(3)]
        t1 = (hx + s * (rx + 6.0 + blow * 2.6) + w[0] * 0.9, hy + 25.6 - blow * 2.4)
        n1 = (hx + s * (rx + 1.4 + blow * 1.0), hy + 21.4 - blow * 1.0)
        t2 = (hx + s * (rx - 1.0 + blow * 1.4) + w[1] * 1.0, hy + 28.2 - blow * 1.2)
        n2 = (hx + s * (rx - 5.6), hy + 23.4)
        t3 = (hx + s * (rx - (6.6 if back else 7.8)) + w[2] * 0.8, hy + 26.8)
        mid = (hx + s * (0.3 if back else 1.0), hy + (13.6 if back else 21.0))
        p = bez((hx + s * (rx + 0.6), hy - 3.0), (hx + s * (rx + 3.4), hy + 4.0), (hx + s * (rx + 2.0), hy + 10.5), 6)
        p += bez(p[-1], (hx + s * (rx + 2.2), hy + 16.0), (hx + s * (rx + 6.4 + blow * 1.6), hy + 19.6 - blow * 1.0), 5)[1:]
        p += bez(p[-1], (hx + s * (rx + 8.0 + blow * 2.4), hy + 23.0 - blow * 2.0), t1, 4)[1:]
        p += bez(t1, (hx + s * (rx + 3.0 + blow), hy + 25.6 - blow), n1, 4)[1:]
        p += bez(n1, (hx + s * (rx + 1.6), hy + 27.4), t2, 4)[1:]
        p += bez(t2, (hx + s * (rx - 4.0), hy + 27.6), n2, 4)[1:]
        p += bez(n2, (hx + s * (rx - 5.6), hy + 26.6), t3, 3)[1:]
        p += bez(t3, (hx + s * (rx - (7.6 if back else 9.6)), hy + (21.0 if back else 25.6)), mid, 4)[1:]
        return p, (n1, n2)

    right, rn = half(1)
    left, ln = half(-1)
    return Poly(right + left[::-1]), rn + ln


def _ban_stream(hx, hy, rx, ry, ph, d, blow=0.0):
    """The same hair in profile: one mass streaming out behind her; `blow` streams it further."""
    w = [math.sin(ph + i * 1.4) for i in range(3)]

    def b(u, y):
        return (hx - d * u, y)

    t1 = b(rx + 9.4 + w[0] * 0.8 + blow * 2.4, hy + 18.4 + w[0] * 0.6 - blow * 3.2)
    n1 = b(rx + 3.6 + blow * 1.0, hy + 16.6 - blow * 1.4)
    t2 = b(rx + 4.6 + w[1] * 0.8 + blow * 3.0, hy + 23.6 + w[1] * 0.5 - blow * 2.6)
    n2 = b(rx - 1.6 + blow * 1.0, hy + 19.6 - blow * 0.6)
    t3 = b(rx - 4.4 + w[2] * 0.8 + blow * 2.4, hy + 25.4 - blow * 1.2)
    p = bez(b(-1.0, hy - ry - 0.6), b(rx + 3.4, hy - ry * 0.7), b(rx + 3.0, hy + 2.0), 6)
    p += bez(p[-1], b(rx + 3.0, hy + 9.0), b(rx + 6.6 + blow * 1.2, hy + 12.4 - blow * 1.2), 4)[1:]
    p += bez(p[-1], b(rx + 9.6 + blow * 2.0, hy + 14.6 - blow * 2.4), t1, 4)[1:]
    p += bez(t1, b(rx + 5.6 + blow * 1.6, hy + 19.0 - blow * 2.0), n1, 4)[1:]
    p += bez(n1, b(rx + 5.2 + blow * 2.0, hy + 21.6 - blow * 2.0), t2, 4)[1:]
    p += bez(t2, b(rx + 0.6 + blow * 1.6, hy + 23.4 - blow * 1.4), n2, 4)[1:]
    p += bez(n2, b(rx - 1.4 + blow, hy + 24.0 - blow), t3, 3)[1:]
    p += [b(3.6, hy + 17.0), b(1.0, hy + 6.0)]
    return Poly(p), (n1, n2)


def _ban_hand(draw, x, y, lean, far=False):
    """A limp hand hanging from the wrist, the way a ghost carries them."""
    col = shade(BAN_HAND, 0.8) if far else BAN_HAND
    cel(draw, Limb([(x, y), (x + lean * 0.5, y + 1.8), (x + lean * 0.9, y + 3.4)], [1.5, 1.5, 0.9]), col, sh=(0.5, 0.4), lw=0.8)


def _ban_sleeve(draw, s, w, col, far=False, bell=1.0, hand=None):
    """A bell sleeve from a shoulder to a wrist wherever the arm is thrown (the ones she carries
    standing are drawn where they hang, in draw_banshee): narrow at the shoulder, and from the wrist
    a ragged bell that hangs as cloth hangs, its dark inside showing. `hand` is "open" for a hand
    spread at the end of it, "limp" for one hanging, None for none (hidden, or drawn elsewhere)."""
    dx, dy = w[0] - s[0], w[1] - s[1]
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    px, py = -uy, ux
    if py < 0:
        px, py = -px, -py
    hx_, hy_ = px * 0.45, py * 0.45 + 0.75                       # which way the bell hangs: mostly down
    hl = math.hypot(hx_, hy_)
    hx_, hy_ = hx_ / hl, hy_ / hl
    at = lambda u, p_, h: (w[0] + ux * u + px * p_ + hx_ * h * bell, w[1] + uy * u + py * p_ + hy_ * h * bell)
    shape = Poly([(s[0] - px * 1.3, s[1] - py * 1.3), at(0.0, -1.5, 0.0), at(1.8, -0.4, 1.0), at(0.8, 0.0, 5.4),
                  at(-1.0, 0.0, 3.4), at(-2.2, 0.0, 6.8), at(-4.2, 0.0, 3.2),
                  (s[0] + ux * ln * 0.3 + px * 2.6, s[1] + uy * ln * 0.3 + py * 2.6), (s[0] + px * 1.7, s[1] + py * 1.7)])
    cel(draw, shape, col, sh=(0.8, 1.0), tone=shade(col, 1.2),
        regions=[(Poly([at(1.8, -0.4, 1.0), at(0.8, 0.0, 5.4), at(-1.0, 0.0, 3.4), at(-0.4, 0.0, 1.4)]),
                  shade(BAN_DEEP, 0.4 if far else 0.0))])
    hc = shade(BAN_HAND, 0.8) if far else BAN_HAND
    if hand == "open":
        tip = at(3.4, 0.2, 0.6)
        for a in (-0.6, 0.0, 0.6):
            fx, fy = ux * math.cos(a) - uy * math.sin(a), ux * math.sin(a) + uy * math.cos(a)
            stroke(draw, [tip, (tip[0] + fx * 2.6, tip[1] + fy * 2.6)], 1.3, ink(hc))
            stroke(draw, [tip, (tip[0] + fx * 2.3, tip[1] + fy * 2.3)], 0.8, hc)
        cel(draw, Ell(tip[0], tip[1], 1.7, 1.6), hc, sh=(0.4, 0.4), lw=0.7)
    elif hand == "limp":
        h0 = at(2.4, 0.2, 0.4)
        _ban_hand(draw, h0[0], h0[1], ux * 1.6, far)


def _ban_face(r, draw, drip, wail=1.0, shut=False):
    """Hollow eyes drooping at the outer corners, tears, and the wail: three
    dark shapes on a pale face read as a ghost at any size. `wail` is how wide
    her mouth is (1 as she always carries it; in her cry the jaw drops past
    her chin); `shut` squeezes her eyes closed, on the breath before it."""
    d = r.d
    e1, e2, ey, mx, my = face_anchor(r)
    k = r.head_rx / 12.4
    ey -= 0.4
    eyes = ((e1, 1.0, -1), (e2, 1.0, 1)) if not d else ((e2, 0.62, d), (e1, 1.0, -d))
    big = max(0.0, wail - 1.0)
    for ex, w, side in eyes:
        erx, ery = 2.2 * w * (1.0 + big * 0.12), 2.9 * (1.0 + big * 0.2)
        if not d or side == -d:
            # the tear first, so the eye sits on its top
            cel(draw, Limb([(ex, ey + ery - 0.8), (ex + side * 0.3, ey + ery + 1.6 + drip)], [0.8, 1.05]), BAN_TEAR,
                sh=None, lw=0.6)
            Ell(ex - 0.2, ey + ery + 1.2 + drip, 0.4, 0.5).draw(draw, fill=(232, 246, 255))
        bx_in, bx_out = ex - side * 1.7 * w, ex + side * 1.9 * w
        if shut:
            stroke(draw, [(ex - side * erx, ey + 0.4), (ex, ey + 1.5), (ex + side * (erx + 0.5), ey + 2.6)], 1.2, BAN_EYE)
            stroke(draw, [(bx_in, ey - 3.3 * k), (ex, ey - 3.5 * k), (bx_out, ey - 2.0 * k)], 0.8, (124, 132, 192))
            continue
        Ell(ex, ey, erx, ery).draw(draw, fill=BAN_EYE)
        top = ey - ery - 0.5
        x_in, x_out = ex - side * (erx + 0.4), ex + side * (erx + 0.5)
        Poly([(x_in, top), (x_out, top), (x_out, ey - ery * 0.1)]).draw(draw, fill=BAN_FACE)
        stroke(draw, [(x_in + side * 0.3, top + 0.5), (x_out - side * 0.2, ey - ery * 0.1)], 0.9, BAN_EYE)
        Ell(ex - 0.5 * w, ey - 0.3, 0.9 * max(w, 0.8), 0.9).draw(draw, fill=(255, 255, 255))
        Ell(ex + 0.8 * w, ey + 1.3, 0.45, 0.45).draw(draw, fill=(214, 226, 255))
        stroke(draw, [(bx_in, ey - 4.7 * k - big), (ex, ey - 4.3 * k - big), (bx_out, ey - 3.2 * k - big * 0.6)], 0.8, (124, 132, 192))
    if shut:
        stroke(draw, [(mx - 1.4, my + 0.6), (mx - 0.4, my), (mx + 0.5, my + 0.7), (mx + 1.4, my + 0.1)], 0.9, (60, 40, 96))
        return
    mrx, mry = (2.0 if not d else 1.5) * (1.0 + big * 0.55), 2.5 * wail
    Ell(mx, my + 0.1 + big * 1.8, mrx, mry).draw(draw, fill=(60, 40, 96))
    Ell(mx, my + 1.2 + big * 3.4, mrx * 0.6, 1.0 + big * 0.6).draw(draw, fill=(150, 104, 176))


def _ban_keen(draw, x, y, ang, d=0, k=1.0, back=False):
    """The keening ghost her cry becomes, as it leaves her: her own face, small, mouth open, its
    white hair streaming back the way it came."""
    comet(draw, x, y, ang, 10.5 * k, 3.4 * k, BAN_KEEN)
    cel(draw, Ell(x, y, 2.9 * k, 2.8 * k), BAN_HAIR, sh=(0.5, 0.5), tone=BAN_HAIR_SH, lw=0.7)
    if back:
        return
    for (u, w) in (((0.4, 1.0), (2.0, 0.6)) if d else ((-1.2, 1.0), (1.2, 1.0))):
        Ell(x + (d or 1) * u * k, y - 0.7 * k, 0.75 * k * w, 0.95 * k).draw(draw, fill=BAN_EYE)
    Ell(x + d * 1.3 * k, y + 1.3 * k, 0.8 * k, 0.95 * k).draw(draw, fill=(60, 40, 96))


def _ban_circlet(r, draw):
    """A tear of blue glass at her brow, alight; and from behind, the silver comb she is never
    without, pushed into her hair. (A band of silver round her head lay on the points of her fringe,
    and made a diadem of fangs of them.)"""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    if r.back:
        cx0, cy0 = hx + 3.0, hy - 5.6
        spine = bez((cx0 - 4.6, cy0 + 0.8), (cx0, cy0 - 3.6), (cx0 + 4.6, cy0 + 0.8), 8)
        for i in range(4):
            tx = cx0 - 3.3 + i * 2.2
            stroke(draw, [(tx, cy0 + 2.0), (tx, cy0 + 5.2)], 1.0, shade(BAN_SILVER, 0.8))
        cel(draw, Poly(spine + [(cx0 + 4.4, cy0 + 2.6), (cx0 - 4.4, cy0 + 2.6)]), BAN_SILVER, sh=(0.5, 0.4), lw=0.8)
        glow(draw, cx0, cy0 + 0.4, 2.6, BAN_GLOW, 0.8)
        Ell(cx0, cy0 + 0.5, 1.1, 1.1).draw(draw, fill=BAN_TEAR)
        return
    gx, gy = (hx + d * (rx - 1.6), hy - 3.6) if d else (hx, hy - 3.8)
    glow(draw, gx, gy + 0.4, 3.2, BAN_GLOW, 0.9)
    cel(draw, Poly([(gx, gy - 1.7), (gx + 1.5, gy + 0.8), (gx, gy + 2.3), (gx - 1.5, gy + 0.8)]), BAN_TEAR, sh=None, lw=0.6)
    Ell(gx - 0.4, gy + 0.3, 0.5, 0.5).draw(draw, fill=(232, 246, 255))


def draw_banshee(draw, ox, oy, direction, frame):
    p = pose()                                                  # she lays her poses out herself
    d0 = _dir(direction)[0]
    walk, t = p.kind == "walk", p.t
    # She floats: up and down with the walk, a unit with each breath standing, drawn up for the
    # breath before her cry ("ready") and thrown down and forward into it ("strike").
    bob = [0, -1, -2, -1][frame] if walk else (-2.4 if p.ready else (0.8 if p.strike else -(0.0, 0.5, 1.0)[t]))
    r = rig(ox + d0 * (1.2 if p.strike else (-0.8 if p.ready else 0.0)), oy, direction, frame, bob=bob, step=0, head=0.9)
    d = r.d
    wave = [0.0, 1.0, 0.0, -1.0][frame] if walk else (-1.0 if p.ready else (1.6 if p.strike else (0.0, 0.5, 1.0)[t]))
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    ph = frame * math.pi / 2.0 if walk else (0.0 if p.acting else (0.0, 0.5, 1.0)[t])
    blow = 1.0 if p.strike else (-0.25 if p.ready else 0.0)
    drip = [0.0, 0.8, 1.6, 0.8][frame] if walk else (2.2 if p.strike else (0.0, 0.8, 1.6)[t])
    cx = r.cx
    top = r.sh_y - 2.4
    sway = wave * 1.4
    tail_y = r.base_y - 1.2
    _, _, _, mx, my = face_anchor(r)

    def strands(notches, sides):
        # a line down to each notch, so the mass reads as locks of hair
        for i, n in enumerate(notches):
            s = sides[i]
            a = (hx + s * (rx - 1.0 - (i % 2) * 4.0), hy + 4.0 + (i % 2) * 5.0)
            stroke(draw, bez(a, ((a[0] + n[0]) / 2.0 + s * 2.2, (a[1] + n[1]) / 2.0), n, 6), 0.9, BAN_HAIR_SH)

    def flung(side, far=False):
        """An arm thrown out, for the poses: to her cheek on the breath in, wide in the cry."""
        col = shade(BAN_BODY, 0.7) if far else BAN_BODY
        if d:
            s0 = (cx + (d * 2.0 if far else 0.0), r.sh_y + (-1.6 if far else 0.6))
            if p.ready:
                _ban_sleeve(draw, s0, (hx + d * (7.6 if far else 5.0), hy + ry + (0.6 if far else 2.6)), col, far, 0.8, "limp")
            else:
                _ban_sleeve(draw, s0, (cx - d * (6.0 if far else 8.4), r.sh_y + (4.4 if far else 8.0)), col, far, 1.0, "limp")
        elif p.ready:
            _ban_sleeve(draw, (cx + side * 3.8, r.sh_y - 0.2), (hx + side * 9.6, hy + ry - 0.4), col, False, 0.85)
        else:
            _ban_sleeve(draw, (cx + side * 3.8, r.sh_y - 0.2), (cx + side * 13.0, r.sh_y + (2.6 if r.back else 4.2)), col,
                        False, 1.0, "open")

    if r.back and p.strike:
        # her cry goes away up the screen: what shows is the ghost it becomes, out past her hair
        # (rings of it either side of her head were a pair of horns)
        _ban_keen(draw, hx + rx + 9.0, hy - 9.0, -52.0, k=0.9, back=True)
        for s in (-1, 1):
            flung(s)
    if d:
        mass, notches = _ban_stream(hx, hy, rx, ry, ph, d, blow)
        blob(draw, [mass], BAN_HAIR, sh=(1.0, 1.3), tone=BAN_HAIR_SH)
        for i, n in enumerate(notches):
            a = (hx - d * (rx - 1.0 - i * 4.0), hy + 3.0 + i * 5.0)
            stroke(draw, bez(a, ((a[0] + n[0]) / 2.0 - d * 1.6, (a[1] + n[1]) / 2.0 - 1.0), n, 6), 0.9, BAN_HAIR_SH)
    elif not r.back:
        mass, notches = _ban_curtain(hx, hy, rx, ph, False, blow)
        blob(draw, [mass], BAN_HAIR, sh=(1.2, 1.3), tone=BAN_HAIR_SH)
        strands(notches, (1, 1, -1, -1))

    # a gown that frays into a wisp instead of legs, the wisp trailing
    fade = lit(BAN_BODY, 0.9)
    if d:
        tip = (cx - d * 10.4 - d * abs(sway) * 0.6, tail_y - 2.2 + sway * 0.5)
        pts = [(cx - d * 3.4, top), (cx + d * 3.2, top), (cx + d * 4.8, r.sh_y + 2.6), (cx + d * 4.2, r.waist_y + 0.6),
               (cx + d * 5.2, r.hip_y + 1.0)]
        pts += bez(pts[-1], (cx + d * 4.4, tail_y - 1.0), (cx - d * 2.6, tail_y), 5)[1:]
        pts += bez(pts[-1], (cx - d * 7.6, tail_y + 0.6), tip, 4)[1:]
        pts += bez(tip, (cx - d * 7.6, tail_y - 3.4), (cx - d * 5.2, tail_y - 5.4), 3)[1:]
        pts += [(cx - d * 8.2, r.hip_y + 2.8 + sway * 0.4), (cx - d * 5.6, r.hip_y - 1.0), (cx - d * 4.4, r.waist_y),
                (cx - d * 4.8, r.sh_y + 1.0)]
        gown = Poly(pts)
        fade_reg = Poly([(cx - d * 14.0, tail_y - 4.6), (cx - d * 5.0, tail_y - 4.6), (cx - d * 3.0, tail_y + 3.0),
                         (cx - d * 14.0, tail_y + 3.0)])
        collar = Poly([(cx - d * 4.0, top - 0.5), (cx + d * 5.4, top - 0.5), (cx + d * 5.2, top + 3.2), (cx + d * 1.6, top + 4.4),
                       (cx - d * 4.0, top + 2.6)])
    else:
        tip = (cx - 3.0 + sway * 1.8, tail_y)
        pts = [(cx - 4.4, top), (cx + 4.4, top), (cx + 5.6, r.sh_y + 0.6), (cx + 4.4, r.waist_y),
               (cx + 6.8, r.hip_y + 0.6), (cx + 8.0 + sway * 0.5, r.hip_y + 3.8), (cx + 5.0 + sway * 0.6, r.hip_y + 2.4)]
        pts += bez(pts[-1], (cx + 4.4 + sway, tail_y - 0.6), tip, 5)[1:]
        pts += bez(tip, (cx - 0.6 + sway, tail_y - 3.4), (cx - 4.8 + sway * 0.6, r.hip_y + 2.6), 4)[1:]
        pts += [(cx - 8.0 + sway * 0.5, r.hip_y + 3.8), (cx - 6.8, r.hip_y + 0.6), (cx - 4.4, r.waist_y),
                (cx - 5.6, r.sh_y + 0.6)]
        gown = Poly(pts)
        fade_reg = Poly([(cx - 12.0, tail_y - 2.6), (cx + 12.0, tail_y - 2.6), (cx + 12.0, tail_y + 3.0),
                         (cx - 12.0, tail_y + 3.0)])
        collar = Poly([(cx - 6.0, top - 0.5), (cx + 6.0, top - 0.5), (cx + 5.6, top + 2.6), (cx, top + 6.4), (cx - 5.6, top + 2.6)])

    def sleeve(side, far=False):
        """A bell sleeve off a raised forearm, ragged at the cuff, and the hand
        hanging limp out of it."""
        if p.acting:
            return flung(side, far)
        col = shade(BAN_BODY, 0.7) if far else BAN_BODY
        lift = wave * (0.5 if side > 0 else -0.5)
        if d:
            fx, fy = (2.0, -2.4) if far else (0.0, 0.0)
            x0, y0 = cx + d * fx, r.sh_y + fy + lift
            shape = Poly([(x0 - d * 1.8, y0 - 0.2), (x0 + d * 6.0, y0 + 1.4), (x0 + d * 8.8, y0 + 0.2), (x0 + d * 9.6, y0 + 4.2),
                          (x0 + d * 7.6, y0 + 9.4), (x0 + d * 5.8, y0 + 6.2), (x0 + d * 3.6, y0 + 5.0), (x0 - d * 0.4, y0 + 4.4),
                          (x0 - d * 2.4, y0 + 2.4)])
            cel(draw, shape, col, sh=(0.8, 1.0), tone=shade(col, 1.2))
            _ban_hand(draw, x0 + d * 10.2, y0 + 2.6, d, far)
        else:
            x0, y0 = cx + side * 3.8, r.sh_y - 0.6
            shape = Poly([(x0, y0), (x0 + side * 2.6, y0 + 0.6), (x0 + side * 7.4, y0 + 5.6 + lift), (x0 + side * 8.6, y0 + 9.4 + lift),
                          (x0 + side * 6.4, y0 + 8.6 + lift), (x0 + side * 5.6, y0 + 11.6 + lift), (x0 + side * 3.8, y0 + 8.2 + lift),
                          (x0 + side * 1.6, y0 + 4.4)])
            cel(draw, shape, col, sh=(0.9, 1.0), tone=shade(col, 1.2))
            _ban_hand(draw, x0 + side * 7.4, y0 + 9.6 + lift, side * 0.5)

    if d:
        sleeve(-d, far=True)
    cel(draw, gown, BAN_BODY, sh=(1.6, 1.0), tone=shade(BAN_BODY, 1.2), regions=[(fade_reg, fade)])
    if not r.back:
        # a deeper collar, and a tear of blue glass hung at her throat
        clipped(draw, gown, lambda l: collar.draw(l, fill=BAN_DEEP))
        px0, py0 = (cx + d * 2.6, top + 5.4) if d else (cx, top + 7.2)
        glow(draw, px0, py0, 2.8, BAN_GLOW, 0.8)
        cel(draw, Poly([(px0, py0 - 1.5), (px0 + 1.3, py0 + 0.5), (px0, py0 + 1.7), (px0 - 1.3, py0 + 0.5)]), BAN_TEAR,
            sh=None, lw=0.6)
        for side in ((-1, 1) if not d else (d,)):
            sleeve(side)
    head_skull(r, draw, BAN_FACE, ears=False)
    if not r.back:
        _ban_face(r, draw, drip, wail=1.75 if p.strike else (1.0, 0.92, 1.1)[t], shut=p.ready)
        rig_hair(r, draw, BAN_HAIR, dict(HAIR_STYLES["long"], side=9.0), skin=BAN_FACE)
        if d:
            # the cap of hair and the stream behind it are one head of hair:
            # paint out the cap's hem where it lies on the stream
            Poly([(hx - d * (rx + 2.0), hy + 6.6), (hx - d * 3.4, hy + 7.4), (hx - d * 4.2, hy + 12.4),
                  (hx - d * (rx + 2.2), hy + 12.2)]).draw(draw, fill=BAN_HAIR)
    else:
        # from behind the hair is everything: the back of her head and the
        # curtain as one mass, a parting, and the gown showing where it parts
        mass, notches = _ban_curtain(hx, hy, rx, ph, True, blow)
        blob(draw, [Ell(hx, hy - 0.6, rx + 1.9, ry + 1.9), mass], BAN_HAIR, sh=(1.3, 1.4), tone=BAN_HAIR_SH)
        strands(notches, (1, 1, -1, -1))
        stroke(draw, bez((hx + 0.4, hy - ry - 0.4), (hx - 0.8, hy - 2.0), (hx + 0.6, hy + 8.0), 6), 0.9, BAN_HAIR_SH)
        for s in (-1, 1):
            stroke(draw, bez((hx + s * 2.6, hy + 9.0), (hx + s * 3.6, hy + 13.0), (hx + s * 1.6, hy + 16.6), 5), 0.9, BAN_HAIR_SH)
    _ban_circlet(r, draw)
    if p.ready and not d and not r.back:
        # her hands to her cheeks, on the breath before the cry
        for s in (-1, 1):
            cel(draw, Ell(hx + s * 8.6, hy + ry - 2.6, 2.0, 2.3), BAN_HAND, sh=(0.4, 0.4), lw=0.7)
    # the wail, rippling off her mouth as she flies
    if d and walk and frame % 2 == 1:
        for rad in (3.0, 5.4):
            pts = arc_pts(mx + d * 3.4, my, rad, rad * 0.8, -42 if d > 0 else 138, 42 if d > 0 else 222, 8)
            stroke(draw, pts, 1.0, BAN_GLOW)
    if p.strike and not r.back:
        if d:
            fwd = 0.0 if d > 0 else 180.0
            for rad in (4.6, 7.6):
                stroke(draw, arc_pts(mx + d * 1.0, my + 1.6, rad, rad * 0.9, fwd - 52, fwd + 52, 8), 1.0, BAN_GLOW)
            _ban_keen(draw, cx + d * (20.2 - 1.2), my + 1.8, fwd, d=d, k=1.1)
        else:
            # out of her mouth and down the screen at us, to one side of her
            _ban_keen(draw, mx + 7.0, my + 13.0, 62.0, k=1.25)


# ===================================================================
# LICH (30) -- a skull under a crowned cowl, navy robes, a phylactery
#
# The other robed caster of the dead, and not the Necromancer twice: no staff
# (it carried one, with a soul gem at its head, until 2026-12), but its
# phylactery, a soul gem caged and crowned in gold, floating over one bony
# hand; a crown of three gold blades standing off the cowl where he has a
# pointed hood; shoulder plates rimmed in gold where he has a mantle; runes
# of cold light down the robe. Standing, the phylactery rides up and down and
# the soul in it turns, and the lights in its sockets gutter. To attack it
# lifts the phylactery and draws the other hand back, cold gathering in the
# palm ("ready"), then throws that hand out open, life coming in to it as red
# motes: the leech bolt is that hand, which the game sends on ("strike").
# ===================================================================

LICH_ROBE = (44, 58, 104)
LICH_GLOW = (110, 214, 255)


LI_PLATE = (88, 112, 176)       # the shoulder plates: steel gone blue, well over the robe's navy, rimmed in the gold
LI_PANEL = (70, 90, 150)        # the lighter panel down the robe, where the runes are
LI_FAR = (198, 200, 212)        # a far hand's bone
LEECH = ((44, 150, 214), (110, 214, 255), (228, 250, 255))   # its magic: grave-cold cyan
LI_MOTE = (255, 92, 104)        # the life it leeches, drawn in to its hand


def _lich_crown(draw, cx0, top, k=1.0):
    """The crown that stands up off the cowl: a band of gold along its brow and three blades
    of it, the middle one tall. (It was a chevron, six units high: nothing over a head that size.)"""
    pts = [(-8.8, 2.6), (-9.4, -0.6), (-8.4, -5.2), (-5.6, -1.0), (-3.2, -1.8), (0.0, -9.0), (3.2, -1.8), (5.6, -1.0),
           (8.4, -5.2), (9.4, -0.6), (8.8, 2.6)]
    low = bez((8.8, 2.6), (0.0, -0.6), (-8.8, 2.6), 8)
    cel(draw, Poly([(cx0 + u * k, top + v) for (u, v) in pts + low[1:-1]]), GOLD, sh=(0.6, 0.5), hi=(0.5, 0.5))


def _lich_phylactery(draw, x, y, t, k=1.0, hot=0.0):
    """Its phylactery, which floats by it: a soul gem of cyan glass caged in gold, a crown of
    gold on it, the soul turning inside (`t`), all in a cold light of its own (`hot` flares it)."""
    glow(draw, x, y, (7.4 + 2.4 * hot) * k, LICH_GLOW, 0.75 + 0.45 * hot)
    body = Poly(arc_pts(x, y - 0.4 * k, 3.3 * k, 4.3 * k, 180, 360, 10) +
                [(x + 3.3 * k, y + 0.6 * k), (x + 1.5 * k, y + 4.6 * k), (x, y + 5.8 * k), (x - 1.5 * k, y + 4.6 * k),
                 (x - 3.3 * k, y + 0.6 * k)])
    cel(draw, body, mix(LICH_GLOW, (255, 255, 255), 0.5 * hot), sh=(0.9, 0.7), tone=LEECH[0], lw=0.8)
    # the soul in it: a pale wisp, on one side and then the other
    sx, sy = ((-0.9, 0.6), (0.3, -0.5), (1.0, 0.7))[t]
    blob(draw, [Ell(x + sx * k, y + sy * k, 1.25 * k, 1.35 * k),
                Limb([(x + sx * k, y + (sy + 0.6) * k), (x + (sx - 0.9 * (1 if sx < 0.5 else -1)) * k, y + (sy + 2.6) * k)],
                     [0.9 * k, 0.3 * k])], LEECH[2], sh=None, line=False)
    # the cage: a rib either side and a band, then its crown and its foot
    for s in (-1, 1):
        stroke(draw, [(x + s * 2.0 * k, y - 3.6 * k), (x + s * 2.7 * k, y + 0.2 * k), (x + s * 1.2 * k, y + 4.6 * k)], 0.9, GOLD)
    cel(draw, Poly([(x - 3.5 * k, y - 3.2 * k), (x - 3.9 * k, y - 7.0 * k), (x - 1.7 * k, y - 5.0 * k), (x, y - 8.2 * k),
                    (x + 1.7 * k, y - 5.0 * k), (x + 3.9 * k, y - 7.0 * k), (x + 3.5 * k, y - 3.2 * k)]), GOLD, sh=(0.5, 0.4), lw=0.7)
    cel(draw, Poly([(x - 1.7 * k, y + 4.2 * k), (x + 1.7 * k, y + 4.2 * k), (x, y + 7.0 * k)]), GOLD, sh=None, lw=0.7)


def _lich_hand(draw, x, y, ang, k=1.0, spread=0.55, far=False):
    """A bony hand, its palm at (x, y) and its fingers along `ang`, splayed: knuckles and four
    finger bones, a thumb, and the soul gem's ring on one finger."""
    col = LI_FAR if far else BONE
    a0 = math.radians(ang)
    ca, sa = math.cos(a0), math.sin(a0)
    for off in (-1.5, -0.5, 0.5, 1.5):
        a = a0 + off * spread * 0.5
        bx, by = x + ca * 1.2 * k - sa * off * 0.95 * k, y + sa * 1.2 * k + ca * off * 0.95 * k
        ln = 3.4 * k * (1.0 - 0.1 * abs(off))
        tip = (bx + math.cos(a) * ln, by + math.sin(a) * ln)
        stroke(draw, [(bx, by), tip], 0.9 * k + 0.75, ink(col))
        stroke(draw, [(bx, by), tip], 0.9 * k, col)
    ta = a0 - 1.25
    stroke(draw, [(x, y), (x + math.cos(ta) * 2.6 * k, y + math.sin(ta) * 2.6 * k)], 0.9 * k + 0.75, ink(col))
    stroke(draw, [(x, y), (x + math.cos(ta) * 2.6 * k, y + math.sin(ta) * 2.6 * k)], 0.9 * k, col)
    cel(draw, Ell(x, y, 1.9 * k, 1.8 * k), col, sh=(0.4, 0.4), lw=0.7)
    if not far and k > 0.9:
        rx_, ry_ = x + ca * 2.4 * k - sa * 0.5 * k, y + sa * 2.4 * k + ca * 0.5 * k
        Ell(rx_, ry_, 0.8, 0.8).draw(draw, fill=LICH_GLOW)


def _lich_motes(draw, x, y, k, where, turn=1):
    """The life it leeches: red motes drawn in round its hand (`where`: each one's angle and how
    far out), each with a short tail on the way it came."""
    for (a, rad) in where:
        a0 = math.radians(a)
        mx, my = x + math.cos(a0) * rad * k, y + math.sin(a0) * rad * k
        a1 = a0 - turn * 0.45
        tx, ty = x + math.cos(a1) * (rad + 1.4) * k, y + math.sin(a1) * (rad + 1.4) * k
        stroke(draw, [(tx, ty), (mx, my)], 0.9, mix(LI_MOTE, (255, 255, 255), 0.3))
        cel(draw, Ell(mx, my, 1.2, 1.2), LI_MOTE, sh=None, lw=0.5)


def draw_lich(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.95, main=0)       # it places its own arms
    p, d, cx, base, sy = r.pose, r.d, r.cx, r.base_y, r.sh_y
    # It carries no staff: its phylactery floats over its left hand (screen right head-on,
    # screen left from behind; the far hand, held out ahead, in profile), and it works its
    # magic with the bare bones of the other.
    s = (1 if not r.back else -1) if not d else -d              # the side the phylactery is on
    f = -s
    hx, hy, ry = r.hx, r.head_cy, r.head_ry
    walk, t = p.kind == "walk", p.t
    drift = [0.0, -0.9, 0.0, 0.9][frame] if walk else (0.0, 0.9, 1.7)[t]     # it rides up and down on nothing
    turn = frame % 3 if walk else t
    hot, kph = 0.0, 1.0
    cast_to, claw, front = None, None, True                     # the casting hand: None is hanging; what it ends in
    if d:
        hold = (cx + d * 9.5, sy + 7.4)
        gem_at = (cx + d * 15.4, sy + 2.4 - drift)
        if p.ready:
            hold, gem_at, hot, kph = (cx + d * 10.5, sy + 4.4), (cx + d * 16.2, sy - 1.2), 0.7, 1.1
            cast_to, claw = (cx - d * 8.5, sy + 3.6), (-90 - d * 30, 1.05)
        elif p.strike:
            hold, gem_at, hot, front = (cx + d * 4.0, sy + 13.2), (cx + d * 7.4, sy + 8.4), 0.4, False
            cast_to, claw = (cx + d * 15.0, sy + 3.2), (0 if d > 0 else 180, 1.35)
    else:
        hold = (cx + s * 12.4, sy + 6.8)
        gem_at = (cx + s * 16.6, sy - 1.0 - drift)
        if p.ready:
            hold, gem_at, hot, kph = (cx + s * 13.0, sy + 2.6), (cx + s * 16.6, sy - 6.6), 0.7, 1.1
            cast_to, claw = (cx + f * 11.5, sy + 4.4), (-90 + f * 22, 1.05)
        elif p.strike and r.back:
            cast_to, claw, hot = (cx + f * 18.0, sy - 6.0), (-90 + f * 28, 1.25), 0.4
        elif p.strike:
            cast_to, claw, hot = (cx + f * 4.6, sy + 9.4), (90 + f * 12, 1.7), 0.4

    def sleeve(side, to):
        """An arm in its wide sleeve, a cuff of gold at the wrist; says where the hand is."""
        if to is None:
            rig_arms(r, draw, LICH_ROBE, BONE, sides=(side,), hands=False, cuff=GOLD)
            return arm_pts(r, side)[3]
        return rig_arm_to(r, draw, side, to[0], to[1], LICH_ROBE, cuff=GOLD, hand=False, stretch=1.7)

    def phylactery():
        _lich_phylactery(draw, gem_at[0], gem_at[1], turn, kph, hot)

    hands = {}
    if d:
        hands[s] = sleeve(s, hold)
        _lich_hand(draw, hands[s][0], hands[s][1], -90 + d * 20, 0.85, 0.5, far=True)
    rig_legs(r, draw, shade(LICH_ROBE, 1.0), (40, 40, 60))
    robe = rig_robe(r, draw, LICH_ROBE, flare=3.8)
    px0 = cx + d * 1.8
    panel = Poly([(px0 - 2.4, sy - 1.8), (px0 + 2.4, sy - 1.8), (px0 + 3.4 + r.wind * 0.5, base - 3.0),
                  (px0 - 3.4 + r.wind * 0.5, base - 3.0)])
    clipped(draw, robe, lambda l: cel(l, panel, LI_PANEL, sh=(0.6, 0.0)))
    # its runes, down the panel: cold light on the cloth, burning up as it casts
    for i, yy in enumerate((r.waist_y + 1.6, r.waist_y + 6.0) if not r.back else (sy + 5.6, r.waist_y + 3.6, r.waist_y + 7.6)):
        if not d:
            rune(draw, px0 + r.wind * 0.2, yy, 1.6, mix(LICH_GLOW, (255, 255, 255), 0.5 * hot), kind=(i + (1 if r.back else 0)) % 4, width=0.75)
    _hem_band(draw, robe, base - 5.2, GOLD, LICH_ROBE)
    if d and not front:
        phylactery()                                            # clutched to it, under the arm it throws out
    if d:
        hands[f] = sleeve(f, cast_to)
        pauldron(r, draw, d, LI_PLATE, trim=GOLD, size=1.0, tiers=1, spike=BONE)
    else:
        hands[s] = sleeve(s, hold)
        hands[f] = sleeve(f, cast_to)
        for side in (-1, 1):
            # out past the cowl, and no lower than the shoulder: dropped down the arm, only their flat
            # feet showed under it, a shelf
            pauldron(r, draw, side, LI_PLATE, trim=GOLD, size=1.12, tiers=1, spike=BONE, drop=-0.4, out=3.4)
    if r.back:
        # the crown's blades show over the top of the cowl
        _lich_crown(draw, hx, hy - ry)
    else:
        # the dark inside of the cowl, then the skull set back in it, the lights in its sockets
        # guttering as it stands and blazing as it casts
        hood_opening(r, 1.06).draw(draw, fill=VOID)
        skull(draw, hx + d * 1.4, hy + 1.0, 10.0, 9.6, d, glow=LICH_GLOW)
        burn = hot if p.acting else (0.0, 0.3, 0.6)[t]
        if burn:
            kx, ky = hx + d * 1.4, hy + 1.0 + 9.6 * 0.1
            for ex in ((kx + d * 3.4, kx + d * 8.3) if d else (kx - 4.0, kx + 4.0)):
                glow(draw, ex, ky + 0.3, 2.2 + 1.6 * burn, LICH_GLOW, 0.6 + 0.6 * burn)
                Ell(ex, ky + 0.3, 0.9 + 0.5 * burn, 0.9 + 0.5 * burn).draw(draw, fill=LEECH[2])
    hood = _hood(r, draw, LICH_ROBE, opening=1.06)
    _cowl_band(r, draw, GOLD)
    if r.back:
        # the crown's band runs round the back of the cowl
        band = arc_pts(hx, hy - 12.0, 15.0, 7.4, 20, 160, 12)
        clipped(draw, hood, lambda l: Poly(band + [(x, y + 2.3) for (x, y) in band[::-1]]).draw(l, fill=GOLD))
        clipped(draw, hood, lambda l: stroke(l, [(x, y + 2.4) for (x, y) in band], 0.6, ink(GOLD)))
        clipped(draw, hood, lambda l: stroke(l, band, 0.6, ink(GOLD)))
        hood.draw(draw, fill=None, outline=ink(LICH_ROBE), width=1.0)
    else:
        cx0 = hx + d * 2.0
        _lich_crown(draw, cx0, hy - ry, 1.0 if not d else 0.86)
        glow(draw, cx0, hy - ry + 0.4, 3.4, LICH_GLOW, 0.8)
        gem(draw, cx0, hy - ry + 0.2, 2.2, LICH_GLOW)
        # a soul gem for a clasp, where the cowl closes
        gem(draw, hx + d * 4.6, sy + (1.5 if not d else 0.2), 1.9, LICH_GLOW)
    # --- its hands, what floats over one and what the other does ---
    if not d:
        _lich_hand(draw, hands[s][0], hands[s][1], -90 + s * 14, 0.9, 0.5)
    if front:
        phylactery()
    at = hands[f]
    if claw is None:
        _lich_hand(draw, at[0], at[1], 90 - (d * 16 if d else f * 8), 0.85, 0.35)
    elif p.ready:
        # drawn back, the cold gathering in its palm
        glow(draw, at[0], at[1] - 1.0, 5.6, LICH_GLOW, 1.0)
        _lich_hand(draw, at[0], at[1], claw[0], claw[1], 0.8)
        sparkle(draw, at[0] + (d or f) * 0.4, at[1] - 3.6, 2.6, LEECH[2])
    else:
        # thrown out at its mark: the hand the game then sends on, life coming in to it
        k = claw[1]
        glow(draw, at[0], at[1], 6.4 * k / 1.5 + 1.6, LICH_GLOW, 1.1)
        burst(draw, at[0], at[1], 6.0 * k / 1.5 + 1.0, LICH_GLOW, points=6, rot=claw[0], fat=1.6, core=LEECH[2])
        _lich_hand(draw, at[0], at[1], claw[0], k, 0.95)
        if d:
            where = [(a if d > 0 else 180 - a, rad) for (a, rad) in ((-50, 6.5), (50, 6.8), (-105, 6.4))]
        elif r.back:
            where = [(a if f > 0 else 180 - a, rad) for (a, rad) in ((-100, 6.5), (-165, 6.8), (55, 5.6))]
        else:
            where = ((178, 7.0), (-12, 7.2), (236, 6.4))
        _lich_motes(draw, at[0] + math.cos(math.radians(claw[0])) * 2.0 * k, at[1] + math.sin(math.radians(claw[0])) * 2.0 * k,
                    k / 1.5, where, 1 if (d or f) > 0 else -1)


# ===================================================================
# GHOUL (31) -- hunched and lanky, grey-green, two mismatched bulging
# eyes, a grin full of jagged teeth with the tongue lolling out, ragged
# ears, a stitched scalp and patched rags
#
# (The cartoon the owner accepted, given trim and life: a broken shackle on
# his left wrist, a bone on a cord at his belt, his spine showing where the
# shirt has split behind.) Standing, his head lolls, his eyes wander each its
# own way, his tongue swings and an ear twitches. To attack he ducks and
# throws his claws up ("ready"), then rakes with his right hand, jaw dropped
# and tongue flying, three claws' marks in the air in ichor green ("strike").
# ===================================================================

from sprite_base import clipped as _gh_clipped  # noqa: E402  (this block's own: the file's import list is shared)

GH_SKIN = (158, 190, 164)
GH_RAGS = (112, 88, 128)
GH_PATCH = (196, 156, 96)
GH_HAIR = (78, 70, 96)
GH_SCLERA = (252, 246, 186)
GH_PUPIL = (222, 40, 46)
GH_MOUTH = (82, 24, 44)
GH_TONGUE = (196, 96, 150)


GH_IRON = (170, 178, 200)       # the broken shackle he still wears, and its last link
GH_ICHOR = (214, 250, 140)      # his claws' rake through the air: the game's ichor green, pale enough for grass
GH_ICHOR_RIM = (56, 124, 44)    # in a rim deep enough for snow


def _ghoul_eye(draw, x, y, rx, ry, look, wild=0.0):
    """A bulging, staring eye: no iris, a pale yellow ball with a pinprick of
    red, and a bruise of a bag under it. `wild` (0 to 1) swells the pinprick and lights it."""
    Ell(x, y + ry * 0.62, rx * 1.02, ry * 0.5).draw(draw, fill=shade(GH_SKIN, 2.0))
    cel(draw, Ell(x, y, rx, ry), GH_SCLERA, sh=(0.0, 0.6), line_color=(64, 50, 70), lw=0.7)
    px = x + look * rx * 0.3
    if wild:
        _gh_clipped(draw, Ell(x, y, rx - 0.4, ry - 0.4), lambda l: glow(l, px, y + 0.3, rx * 0.95, GH_PUPIL, 0.9 * wild))
    k = 0.3 * (1.0 + 0.5 * wild)
    Ell(px, y + 0.3, rx * k, ry * k).draw(draw, fill=GH_PUPIL)
    Ell(max(x - rx * 0.5, min(x + rx * 0.5, px - rx * 0.4)), y - ry * 0.42, 0.75, 0.75).draw(draw, fill=(255, 255, 255))


def _claws(draw, h, d, col, near):
    """A big hand with three long claws."""
    cel(draw, Ell(h[0], h[1], 2.6, 2.4), col, sh=(0.5, 0.5))
    for k in ((-1, 0, 1) if not d else (0, 1)):
        x = h[0] + (k * 1.4 if not d else d * (0.6 + k * 1.2))
        Poly([(x - 0.55, h[1] + 1.4), (x + 0.55, h[1] + 1.4), (x + (k * 0.4 if not d else d * 0.8), h[1] + 3.6)]).draw(
            draw, fill=(244, 240, 222) if near else (200, 196, 182))


def _gh_claw(draw, h, ang, col, near, k=1.0):
    """The same hand thrown open, its three claws fanned along `ang`: raised to strike, and raking."""
    a0 = math.radians(ang)
    tone = (244, 240, 222) if near else (200, 196, 182)
    for o in (-1, 0, 1):
        a = a0 + o * 0.5
        ca, sa = math.cos(a), math.sin(a)
        bx, by = h[0] + ca * 1.6 * k, h[1] + sa * 1.6 * k
        tip = (bx + ca * 3.4 * k, by + sa * 3.4 * k)
        # (not lined: a claw this thin, lined, is all line, and the line of ivory is a dark violet)
        Poly([(bx - sa * 1.0 * k, by + ca * 1.0 * k), tip, (bx + sa * 1.0 * k, by - ca * 1.0 * k)]).draw(draw, fill=tone)
    cel(draw, Ell(h[0], h[1], 2.6 * k, 2.4 * k), col, sh=(0.5, 0.5))


def _gh_shackle(draw, w, sway, far=False):
    """The iron he broke out of: a band round the wrist and two links still hanging from it."""
    col = shade(GH_IRON, 0.6) if far else GH_IRON
    lx, ly = w[0] + sway * 0.9, w[1] + 2.9
    cel(draw, Ell(lx, ly, 1.6, 1.9), col, sh=None, lw=0.6)          # one link, hanging open
    Ell(lx, ly, 0.6, 0.9).draw(draw, fill=shade(GH_RAGS, 1.8))
    cel(draw, Ell(w[0], w[1], 2.6, 1.6), col, sh=(0.0, 0.6), hi=(0.0, 0.5), lw=0.7)


def _gh_rake(draw, x, y, a0, a1):
    """Three claws' marks through the air, round (x, y)."""
    for i, rad in enumerate((12.8, 15.4, 18.0)):
        slash(draw, x, y, rad, a0 + (i - 1) * 4, a1 + (i - 1) * 5, GH_ICHOR, width=2.2, rim=GH_ICHOR_RIM)


def draw_ghoul(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.0, head=1.0, main=0)     # he places his own arms
    p, d, cx, sy = r.pose, r.d, r.cx, r.sh_y
    walk, t = p.kind == "walk", p.t
    # hunched: the head hangs low and pushed forward, over a hump of a back. It lolls as he
    # stands, ducks back between his shoulders before he strikes, and goes out after his claws.
    duck, fwd, loll = 3.0, 2.8, (0.0, 0.5, 0.9)[t] if p.idle else 0.0
    if p.ready:
        duck, fwd = 4.2, 1.2
    elif p.strike:
        duck, fwd = 3.6, 4.6
    r.head_cy += duck + loll * 0.6
    r.hx += d * (fwd + loll * 0.6) + (0.0 if d else loll)
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    wild = 1.0 if p.strike else (0.6 if p.ready else 0.0)
    gape = 1.0 if p.strike else (0.45 if p.ready else (0.0, 0.2, 0.0)[t])
    lick = (0.0, 0.8, 1.5)[t] if p.idle else (1.8 if p.strike else 0.0)
    hang = r.ph if walk else (r.wind if p.acting else (0.0, 0.5, 0.9)[t])
    # He rakes with his right hand (screen left head-on, screen right from behind, the near one in
    # profile); the broken shackle is on his left wrist.
    rake = d if d else (1 if r.back else -1)
    chained = (-1 if r.back else 1) if not d else 1
    to, arc = {}, None                                          # side -> (the hand, its claws' angle, how big)
    if p.ready:
        if d:
            to[d] = ((cx - d * 11.0, sy - 2.5), -90 - d * 28, 1.1)
            to[-d] = ((cx + d * 9.0, sy + 5.0), 20 if d > 0 else 160, 1.0)
        else:
            for s in (-1, 1):
                to[s] = ((cx + s * 12.6, sy - 2.6), -90 + s * 24, 1.1)
    elif p.strike:
        if d:
            to[d] = ((cx + d * 13.0, sy + 6.6), 38 if d > 0 else 142, 1.25)
            to[-d] = ((cx - d * 7.0, sy + 5.0), 150 if d > 0 else 30, 1.0)
            arc = (cx + d * 5.5, sy + 2.5) + ((332, 412) if d > 0 else (208, 128))    # ahead of his chin, not across his eyes
        elif r.back:
            to[rake] = ((cx + rake * 13.4, sy - 1.0), -90 + rake * 30, 1.2)
            to[-rake] = ((cx - rake * 10.6, sy + 8.0), 90 + rake * 10, 1.0)
            arc = (cx + rake * 2.0, sy) + ((300, 372) if rake > 0 else (240, 168))
        else:
            to[rake] = ((cx - rake * 3.0, r.hip_y + 0.6), 90 + rake * 25, 1.35)
            to[-rake] = ((cx - rake * 12.4, sy + 0.6), -90 - rake * 30, 1.0)
            arc = (cx + rake * 3.0, sy + 2.5) + ((232, 62) if rake < 0 else (-52, 118))

    def arm(side):
        """One long arm and its clawed hand: reaching forward as he always carries them, or thrown
        where the pose has it."""
        near = r.near(side)
        col = GH_SKIN if near else shade(GH_SKIN, 0.6)
        if side in to:
            (x, y), ang, k = to[side]
            pts = arm_to(r, side, x, y, 1.5)
            rig_arm_to(r, draw, side, x, y, GH_SKIN, hand=False, stretch=1.5)
            if side == chained or (d and (side == d) == (d < 0)):
                _gh_shackle(draw, pts[2], hang, not near)
            _gh_claw(draw, pts[3], ang, col, near, k)
            return
        rig_arms(r, draw, GH_SKIN, GH_SKIN, sides=(side,), reach=0.5, hands=False)
        pts = arm_pts(r, side, 0.5)
        if (side == chained and not d) or (d and (side == d) == (d < 0)):
            _gh_shackle(draw, pts[2], hang, not near)
        _claws(draw, pts[3], d, col, near)

    late = p.acting and not r.back                              # arms thrown up or out are in front of his head
    if d:
        arm(-d)
    elif r.back and arc:
        _gh_rake(draw, *arc)                                    # the blow lands beyond him
    # skinny legs in ragged shorts, big bare feet
    rig_legs(r, draw, GH_SKIN, GH_SKIN, bare=True, width=0.82)
    shorts_y = r.hip_y + 2.6
    if d:
        shorts = Poly([(cx - 4.6, r.waist_y), (cx + 4.8, r.waist_y), (cx + 5.2, shorts_y), (cx + 3.0, shorts_y - 1.4), (cx + 1.0, shorts_y + 0.4),
                       (cx - 1.4, shorts_y - 1.2), (cx - 5.0, shorts_y)])
    else:
        shorts = Poly([(cx - r.hip_w, r.waist_y), (cx + r.hip_w, r.waist_y), (cx + r.hip_w + 0.6, shorts_y), (cx + 4.6, shorts_y - 1.4),
                       (cx + 2.6, shorts_y + 0.2), (cx + 0.6, shorts_y - 2.0), (cx - 1.6, shorts_y), (cx - 3.6, shorts_y - 1.2),
                       (cx - 5.4, shorts_y + 0.4), (cx - r.hip_w - 0.6, shorts_y - 0.4)])
    cel(draw, shorts, shade(GH_RAGS, 0.9), sh=(1.0, 0.0))
    # the shirt: torn rags with a patch, a hump of a back in profile
    top = r.sh_y - 2.4
    bot = r.hip_y - 0.4
    if d:
        # (the hump was drawn, but smaller than the head that hangs in front of it: his back was straight)
        shirt = Poly([(cx + d * 3.4, top + 0.6), (cx + d * 5.0, top + 2.6), (cx + d * 5.2, bot), (cx + d * 3.0, bot - 1.6), (cx + d * 1.0, bot + 0.6),
                      (cx - d * 1.4, bot - 1.0), (cx - d * 4.8, bot)] +
                     bez((cx - d * 5.4, r.sh_y + 5.4), (cx - d * 11.4, r.sh_y - 0.4), (cx - d * 4.0, top - 3.0), 7))
    else:
        w = r.sh_w
        shirt = Poly([(cx - w + 1.6, top), (cx + w - 1.6, top), (cx + w + 0.2, top + 1.4), (cx + r.hip_w + 0.4, bot - 0.6),
                      (cx + 4.8, bot + 1.6), (cx + 2.8, bot - 0.8), (cx + 0.4, bot + 1.8), (cx - 2.0, bot - 0.6), (cx - 4.4, bot + 1.4),
                      (cx - r.hip_w - 0.4, bot - 0.6), (cx - w - 0.2, top + 1.4)])
    cel(draw, shirt, GH_RAGS, sh=(1.4, 0.8), regions=[(Ell(hx, top + 0.6, rx * 0.6, 2.4), shade(GH_RAGS))])
    if not r.back:
        px, py = cx + d * 2.0 - (2.6 if not d else 0.0), r.waist_y - 2.4
        cel(draw, Poly([(px - 1.9, py - 1.7), (px + 1.8, py - 2.0), (px + 2.1, py + 1.6), (px - 1.6, py + 1.9)]), GH_PATCH, sh=None, lw=0.6)
        for k in (-1.0, 0.4):
            stroke(draw, [(px + k - 0.4, py - 2.6), (px + k + 0.4, py - 1.2)], 0.4, shade(GH_PATCH, 2.0))
        stroke(draw, [(cx + d * 2.0 + 3.0, r.sh_y + 1.0), (cx + d * 2.0 + 4.2, r.sh_y + 3.6)], 0.6, shade(GH_RAGS, 1.6))
    else:
        cel(draw, Poly([(cx + 1.0, r.sh_y + 1.0), (cx + 4.4, r.sh_y + 0.6), (cx + 4.6, r.sh_y + 4.0), (cx + 1.2, r.sh_y + 4.2)]), GH_PATCH,
            sh=None, lw=0.6)
        # and where the shirt has split down his back, the knobs of his spine
        tear = Poly([(cx - 3.4, r.sh_y + 0.4), (cx - 1.6, r.sh_y + 0.8), (cx - 1.2, r.waist_y - 0.6), (cx - 2.6, r.waist_y - 0.2),
                     (cx - 4.0, r.waist_y - 1.0)])
        tear.draw(draw, fill=shade(GH_RAGS, 2.2))
        for i in range(3):
            cel(draw, Ell(cx - 2.6, r.sh_y + 1.8 + i * 1.7, 1.0, 0.75), GH_SKIN, sh=None, lw=0.5)
    # a rope belt
    # (kept inside the shirt: in profile its end stood out past his back)
    _gh_clipped(draw, shirt, lambda l: stroke(l, [(cx - 9.0, r.waist_y + 0.2), (cx + 9.0, r.waist_y + 0.2)], 1.2, (190, 160, 110)))
    # a bone on a cord from it, at his hip: yesterday's dinner
    bx0 = cx + (1.8 if not d else -d * 2.2) * (-1 if r.back else 1)
    stroke(draw, [(bx0, r.waist_y + 0.6), (bx0 + hang * 0.4, r.waist_y + 2.2)], 0.5, (150, 124, 86))
    bone_arm(draw, (bx0 + hang * 0.5, r.waist_y + 2.8), (bx0 + hang * 1.3, r.waist_y + 6.0), BONE, 0.75)
    # long arms reaching forward, big clawed hands
    if not late:
        for side in ((-1, 1) if not d else (d,)):
            arm(side)
    # ragged ears, behind the head head-on (one of them twitches)
    for s in ((-1, 1) if not d else ()):
        ex = hx + s * (rx - 1.4)
        tw = (0.0, 1.3, 0.4)[t] if (p.idle and s > 0) else (-1.0 if p.acting else 0.0)
        ear = Poly([(ex, hy - 2.4), (ex + s * 6.6, hy - 6.0 + tw), (ex + s * 5.0, hy - 3.0 + tw * 0.5), (ex + s * 6.8, hy - 1.6 + tw * 0.6),
                    (ex + s * 3.4, hy + 1.6), (ex, hy + 3.0)])
        cel(draw, ear, GH_SKIN, sh=(0.4, 0.4))
        if not r.back:
            stroke(draw, [(ex + s * 1.2, hy + 0.2), (ex + s * 3.8, hy - 3.0 + tw * 0.5)], 0.5, shade(GH_SKIN, 1.4))
    head_skull(r, draw, GH_SKIN, ears=False)
    # a stitched scar across the scalp
    if d:
        scar = [(hx - d * 6.0, hy - 6.4), (hx - d * 0.6, hy - 8.6), (hx + d * 4.0, hy - 8.0)]
    elif r.back:
        scar = [(hx - 6.0, hy - 5.0), (hx - 1.0, hy - 7.0), (hx + 4.0, hy - 6.2)]
    else:
        scar = [(hx + 1.4, hy - 9.8), (hx + 4.6, hy - 7.2), (hx + 6.6, hy - 6.0)]
    stroke(draw, scar, 0.55, shade(GH_SKIN, 2.4))
    for i in range(len(scar) - 1):
        (x0, y0), (x1, y1) = scar[i], scar[i + 1]
        mx_, my_ = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        ln = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
        stroke(draw, [(mx_ - nx * 1.1, my_ - ny * 1.1), (mx_ + nx * 1.1, my_ + ny * 1.1)], 0.45, shade(GH_SKIN, 2.4))
    # The lank hair is more than the tuft on his crown: strands of it hang
    # down the back of his head, over the scar (from behind it was a bare ball).
    if r.back:
        lank = ((-5.0, -8.8, -7.2, -1.0), (-1.8, -10.0, -2.8, 3.4), (1.8, -10.0, 3.4, 0.8), (5.0, -8.8, 7.4, -2.8))
    elif d:
        lank = ((-d * 3.4, -10.4, -d * 8.8, -6.6), (-d * 5.6, -9.4, -d * 11.0, -4.4))
    else:
        lank = ()
    for i, (u0, v0, u1, v1) in enumerate(lank):
        bend = 0.9 if i % 2 else -0.9
        cel(draw, Limb([(hx + u0, hy + v0), (hx + (u0 + u1) / 2.0 + bend, hy + (v0 + v1) / 2.0), (hx + u1 + hang * 0.5, hy + v1)], [1.7, 1.4, 0.5]),
            GH_HAIR, sh=None, lw=0.6)
    if d:
        # in profile the ear is on the side of his head, ragged, its tip past the back of the skull
        # (it was drawn before the skull and wholly behind it: a plain ball of a head)
        ex = hx - d * 5.2
        tw = (0.0, 1.3, 0.4)[t] if p.idle else (-1.0 if p.acting else 0.0)
        ear = Poly([(ex + d * 1.4, hy - 1.6), (ex - d * 7.8, hy - 6.2 + tw), (ex - d * 5.6, hy - 3.0 + tw * 0.5), (ex - d * 8.2, hy - 1.4 + tw * 0.6),
                    (ex - d * 4.0, hy + 2.2), (ex + d * 0.8, hy + 3.2)])
        cel(draw, ear, GH_SKIN, sh=(0.4, 0.4))
        stroke(draw, [(ex - d * 1.0, hy + 0.4), (ex - d * 5.0, hy - 3.2 + tw * 0.5)], 0.5, shade(GH_SKIN, 1.4))
    if not r.back:
        e1, e2, ey, mx, my = face_anchor(r)
        if d:
            look = d * ((1.0, 0.2, 1.0)[t] if p.idle else 1.0)
            _ghoul_eye(draw, e2, ey - 0.4, 2.2, 3.4, look, wild)
            _ghoul_eye(draw, e1, ey, 3.4, 4.0, look, wild)
        else:
            # his eyes wander, each its own way
            _ghoul_eye(draw, e1 - 0.2, ey - 0.6, 3.6, 4.2, (0.2, 0.7, -0.5)[t] if p.idle else (0.0 if p.acting else 0.2), wild)
            _ghoul_eye(draw, e2 + 0.2, ey + 0.2, 2.8, 3.2, (-0.3, -0.7, 0.5)[t] if p.idle else (0.0 if p.acting else -0.3), wild)
        # a grin full of jagged teeth, the tongue lolling out of one corner; in the blow the
        # jaw drops and the tongue flies
        mcx = hx + d * 4.6
        my += 0.4
        mw = 5.2 if not d else 3.6
        g = gape * 1.5
        grin = [(mcx - mw, my - 1.6)] + bez((mcx - mw * 0.4, my - 0.6), (mcx, my - 0.4), (mcx + mw, my - 1.6), 3)[1:] + \
            bez((mcx + mw * 0.8, my + 1.6 + g), (mcx, my + 3.6 + g * 2.2), (mcx - mw * 0.8, my + 1.6 + g), 4)
        Poly(grin).draw(draw, fill=GH_MOUTH)
        tx = mcx + (mw * 0.55 if not d else d * mw * 0.3)
        tk = (d if d else 1.0) * lick
        cel(draw, Limb([(tx, my + 0.6 + g * 0.6), (tx + 0.6 + tk * 0.5, my + 2.6 + g), (tx + 0.2 + tk * 1.1, my + 4.4 + g * 1.3)], [1.3, 1.2, 1.0]),
            GH_TONGUE, sh=None, lw=0.5)
        n = 4 if not d else 3
        for i in range(n):
            u = (i + 0.5) / n
            x = mcx - mw * 0.9 + mw * 1.8 * u
            y = my - 1.4 + 0.6 * abs(u - 0.5) * 2.0
            Poly([(x - 0.9, y - 0.2), (x + 0.9, y - 0.2), (x + 0.2 * (1 if i % 2 else -1), y + 1.9)]).draw(draw, fill=(250, 246, 226))
        for x in ((mcx - mw * 0.4, mcx + mw * 0.2) if not d else (mcx - d * mw * 0.2,)):
            Poly([(x - 0.8, my + 2.6 + g * 1.5), (x + 0.8, my + 2.6 + g * 1.5), (x, my + 1.0 + g * 1.5)]).draw(draw, fill=(250, 246, 226))
    # a few lank strands of hair
    tuft = [(-2.6, -10.0, -5.6, -14.0), (-0.4, -10.8, -1.4, -15.4), (2.0, -10.4, 3.4, -14.6)]
    for (u0, v0, u1, v1) in tuft:
        x0 = hx + (u0 if not d else -d * 1.0 + u0 * 0.6)
        x1 = hx + (u1 if not d else -d * 2.4 + u1 * 0.6) + hang * 0.6
        cel(draw, Limb([(x0, hy + v0), ((x0 + x1) / 2.0 + 0.8, hy + (v0 + v1) / 2.0), (x1, hy + v1)], [1.2, 0.9, 0.4]), GH_HAIR, sh=None, lw=0.6)
    if late:
        if arc:
            _gh_rake(draw, *arc)
        for side in ((-1, 1) if not d else (d,)):
            arm(side)


# ===================================================================
# REAPER (32) -- a black hood, a skull in shadow, an enormous scythe
#
# Death in a fantasy MMO's dress: the hood and a mantle in rags over his
# shoulders are black, the robe under them a step lighter and bluer (hood,
# mantle, robe and sleeves in one black were one blob), a cord at his waist
# with an hourglass hung from it, its sand the red of his eyes, and from behind
# the same glass worked on the mantle in that red. The scythe is his outline:
# as tall as the frame, a broad blade over his head, a beak at its back, silver
# at its collar and its foot.
# He does not breathe. Standing, the rags of his hem drift, the lights in his
# sockets swell and sink, a glint runs along the blade and the hourglass
# swings. To attack he takes the snath in both hands and winds the scythe back
# (the blade hung beside him head-on, stood up behind his back in profile:
# "ready"), then reaps: the blade swept across in front of him to the other
# side, his jaw dropped, its cut hanging in the air in the game's violet
# ("strike").
# ===================================================================

REAP_CLOAK = (46, 42, 58)
REAP_GLOW = (255, 60, 70)
REAP_STEEL = (214, 220, 234)

from sprite_base import shine  # noqa: E402  (a wash of light over a blade: the Reaper's, and the Dullahan's below)

RP_ROBE = (70, 64, 100)         # the robe and its sleeves: lighter and bluer than the hood and mantle over them
RP_CORD = (212, 196, 160)       # the rope at his waist
RP_SNATH = (124, 90, 70)
RP_SILVER = (164, 170, 196)     # the scythe's collar and foot, the hourglass's caps
RP_FAR = (198, 196, 208)        # a far hand's bone: a cool grey (the kit's shade of bone is lined in brown)
RP_ARC = (190, 152, 255)        # the scythe's cut through the air: the violet the game draws his swing in
RP_ARC_RIM = (88, 48, 186)


def _rp_scythe(draw, butt, head, bang, flip, wide=1.0, glint=None, lit_up=False):
    """The scythe: a snath from `butt` to `head`, and its blade off the head, one long crescent
    that rises a little and falls to its point. The blade is laid out in a frame of its own at
    the head: `bang` the way "up the snath" points for it (-90 upright: standing, the snath
    leans and the blade stays level over his head), `flip` (+1/-1) the side it is on, `wide`
    under 1 for a blade turned toward us or away. `glint` (0 to 1) puts a twinkle that far along
    its edge; `lit_up` washes it in the swing's violet."""
    def at(pts):
        return xform([(u, v * wide) for (u, v) in pts], head[0], head[1], bang, 1.0, flip)

    cel(draw, Limb([butt, head], [1.25, 1.1]), RP_SNATH, sh=(0.5, 0.0))
    ln = math.hypot(head[0] - butt[0], head[1] - butt[1]) or 1.0
    ux, uy = (head[0] - butt[0]) / ln, (head[1] - butt[1]) / ln
    cel(draw, Limb([(butt[0] - ux * 1.0, butt[1] - uy * 1.0), (butt[0] + ux * 1.6, butt[1] + uy * 1.6)], [0.5, 1.3], cap=False),
        shade(RP_SILVER, 1.4), sh=None, lw=0.7)
    tip = (-6.6, 23.4)
    spine = bez((1.8, -0.8), (7.0, 11.0), (-1.0, 21.0), 9)
    edge = bez(tip, (-1.6, 12.2), (-5.0, -0.8), 9)
    mid = bez(tip, (3.6, 11.6), (-0.6, -0.8), 9)
    body = Poly(at(spine + edge))
    # the beak at the blade's back, then the blade: its spine a tone darker, its cutting edge lit
    cel(draw, Poly(at([(1.6, 0.6), (2.4, -5.0), (-2.6, -0.4)])), shade(REAP_STEEL, 0.9), sh=None, lw=0.8)
    cel(draw, body, REAP_STEEL, sh=None, regions=[(Poly(at(spine + mid)), shade(REAP_STEEL, 0.9))])
    stroke(draw, at(bez((-5.2, 21.2), (-0.9, 12.0), (-3.9, 1.6), 7)), 0.7, (255, 255, 255))
    if lit_up:
        shine(draw, body, RP_ARC, 0.4)
    cel(draw, Ell(head[0], head[1], 2.0, 2.0), RP_SILVER, sh=(0.5, 0.5), lw=0.8)
    if glint is not None:
        pts = at(bez((-4.6, 20.0), (-0.4, 12.0), (-3.2, 2.4), 12))
        gx, gy = pts[int(round((1.0 - glint) * 12))]
        sparkle(draw, gx, gy, 2.4, (255, 255, 255))


def _rp_skull(draw, x, y, d, jaw=0.0, blaze=0.0):
    """The file's chibi skull, as his own: his jaw drops `jaw` units for the reaping, the lights
    in his sockets burn up with `blaze` (0 to 1), and in profile the far socket is cut off by
    the cheek instead of standing out past it."""
    rx, ry = 8.6, 8.4
    blob(draw, [Ell(x, y - ry * 0.1, rx, ry * 0.92),
                RRect(x - rx * 0.62 + d * 1.4, y + ry * 0.35 + jaw, x + rx * 0.62 + d * 1.4, y + ry * 1.02 + jaw, rx * 0.3)],
         BONE, sh=(1.2, 1.0))
    dark = shade(BONE, 1.8)
    if d:
        sockets = ((x + d * rx * 0.34, rx * 0.3, x + d * rx * 0.38), (x + d * rx * 0.84, rx * 0.2, x + d * rx * 0.78))
    else:
        sockets = tuple((x + s * rx * 0.4, rx * 0.3, x + s * rx * 0.4) for s in (-1, 1))
    sy = y + ry * 0.1
    inside = Ell(x, y - ry * 0.1, rx - 1.1, ry * 0.92 - 1.1)

    def holes(l):
        for (ex, w, gx) in sockets:
            Ell(ex, sy, w, ry * 0.34).draw(l, fill=VOID)
            if blaze:
                clipped(l, Ell(ex, sy, w, ry * 0.34), lambda m, gx=gx: glow(m, gx, sy + 0.3, 3.6, REAP_GLOW, 0.5 + 0.7 * blaze))

    clipped(draw, inside, holes)
    for (ex, w, gx) in sockets:
        k = min(1.0, w / (rx * 0.3) + 0.1)
        g = 1.0 + 0.32 * blaze
        Ell(gx, sy + 0.3, 1.35 * k * g, 1.3 * g).draw(draw, fill=REAP_GLOW)
        Ell(gx - 0.35 * k, sy - 0.2, 0.45 + 0.2 * blaze, 0.45 + 0.2 * blaze).draw(draw, fill=(255, 255, 255))
    nx = x + d * rx * 0.62
    Poly([(nx - 0.9, y + ry * 0.56), (nx + 0.9, y + ry * 0.56), (nx, y + ry * 0.4)]).draw(draw, fill=VOID)
    jx = x + d * 1.8
    n = 4 if not d else 3
    if jaw > 0.2:
        RRect(jx - n * 1.1 + 0.3, y + ry * 0.74 - 0.2, jx + n * 1.1 - 0.3, y + ry * 0.74 + jaw, 0.5).draw(draw, fill=VOID)
    for i in range(n):
        tx = jx - (n - 1) * 1.1 + i * 2.2
        stroke(draw, [(tx, y + ry * 0.72 + jaw), (tx, y + ry * 0.98 + jaw)], 0.5, dark)
    stroke(draw, [(jx - n * 1.1, y + ry * 0.74 + jaw), (jx + n * 1.1, y + ry * 0.74 + jaw)], 0.5, dark)


def _rp_arm(r, draw, side, to, far=False):
    """A sleeve from the shoulder to a hand at `to`, widening to a bell at the wrist with the
    dark of its mouth showing. Says where the hand is."""
    s0, e, w, h = arm_to(r, side, to[0], to[1])
    cel(draw, Limb([s0, e, w], [2.3, 2.6, 3.0]), shade(RP_ROBE, 0.6) if far else RP_ROBE, sh=(0.8, 0.4))
    Ell((w[0] + h[0]) / 2.0, (w[1] + h[1]) / 2.0, 1.9, 1.9).draw(draw, fill=VOID)
    return h


def _rp_hand(draw, h, far=False, open_to=None):
    """A hand of bone: closed on the snath, or hanging open with its fingers toward `open_to`."""
    col = RP_FAR if far else BONE
    if open_to is not None:
        ux, uy = open_to
        for k in (-1, 0, 1):
            stroke(draw, [(h[0] - uy * k * 0.9 + ux * 0.6, h[1] + ux * k * 0.9 + uy * 0.6),
                          (h[0] - uy * k * 1.5 + ux * (3.4 - abs(k) * 0.5), h[1] + ux * k * 1.5 + uy * (3.4 - abs(k) * 0.5))], 0.8, col)
        cel(draw, Ell(h[0], h[1], 1.6, 1.5), col, sh=None, lw=0.7)
        return
    cel(draw, Ell(h[0], h[1], 1.75, 1.75), col, sh=None, lw=0.8)


def _rp_glass(draw, x, y, swing):
    """The hourglass at his belt, hung from (x, y): silver caps, and his red in its lower bulb."""
    bx, top = x + swing, y + 1.8
    stroke(draw, [(x, y), (bx, top)], 0.6, RP_CORD)
    cel(draw, Poly([(bx - 1.9, top + 0.6), (bx + 1.9, top + 0.6), (bx + 0.3, top + 3.0), (bx + 1.9, top + 5.4),
                    (bx - 1.9, top + 5.4), (bx - 0.3, top + 3.0)]), (226, 232, 246), sh=None, line_color=ink(RP_SILVER), lw=0.6)
    Poly([(bx, top + 3.4), (bx + 1.5, top + 5.3), (bx - 1.5, top + 5.3)]).draw(draw, fill=REAP_GLOW)
    for yy in (top, top + 5.2):
        cel(draw, RRect(bx - 2.3, yy - 0.2, bx + 2.3, yy + 1.0, 0.4), RP_SILVER, sh=None, lw=0.6)


def _rp_mantle(r, draw, flutter=0.0):
    """The mantle on his shoulders, under the hood's drape: black, its edge in rags. Over the
    tops of his arms. From behind it is longer, and has the hourglass on it in his red."""
    cx, d, y = r.cx + r.lean * 0.8, r.d, r.sh_y
    f = flutter
    if d:
        pts = [(cx - d * 6.0, y - 1.4), (cx + d * 5.2, y - 1.8), (cx + d * 6.4, y + 3.6 + f * 0.3), (cx + d * 3.6, y + 7.4 + f),
               (cx + d * 1.6, y + 5.0), (cx - d * 1.4, y + 8.6 - f), (cx - d * 3.8, y + 5.4), (cx - d * 7.2 - d * f * 0.4, y + 7.6 + f)]
    elif r.back:
        w = r.sh_w + 3.4
        pts = [(cx - w + 1.4, y - 1.6), (cx + w - 1.4, y - 1.6), (cx + w + 0.6, y + 5.0 + f * 0.4), (cx + 7.0, y + 9.6 - f),
               (cx + 4.6, y + 7.0), (cx + 1.6, y + 11.4 + f), (cx - 1.4, y + 8.2), (cx - 4.4, y + 10.6 - f),
               (cx - 6.6, y + 7.2), (cx - w - 0.6, y + 5.6 + f * 0.4)]
    else:
        w = r.sh_w + 3.4
        pts = [(cx - w + 1.4, y - 1.6), (cx + w - 1.4, y - 1.6), (cx + w + 0.6, y + 4.6 + f * 0.4), (cx + 6.4, y + 7.8 - f),
               (cx + 4.2, y + 5.4), (cx + 1.4, y + 9.4 + f), (cx - 1.2, y + 6.4), (cx - 4.0, y + 8.6 - f),
               (cx - 6.2, y + 5.6), (cx - w - 0.6, y + 5.0 + f * 0.4)]
    cel(draw, Poly(pts), REAP_CLOAK, sh=(1.4, 0.8))
    if r.back:
        gx, gy = cx + 0.2, y + 4.6
        glow(draw, gx, gy, 4.4, REAP_GLOW, 0.5)
        Poly([(gx - 2.2, gy - 2.6), (gx + 2.2, gy - 2.6), (gx + 0.4, gy), (gx + 2.2, gy + 2.6), (gx - 2.2, gy + 2.6),
              (gx - 0.4, gy)]).draw(draw, fill=REAP_GLOW)
    elif not d:
        # a silver clasp at his throat, a red stone in it
        cel(draw, Ell(cx, y + 3.4, 2.0, 2.0), RP_SILVER, sh=(0.4, 0.4), lw=0.7)
        gem(draw, cx, y + 3.4, 1.3, REAP_GLOW)


def draw_reaper(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, bob=[0, -1, -1, 0][frame], step=0, main=0)    # he glides, and places his own arms
    p, d, cx, sy = r.pose, r.d, r.cx, r.sh_y
    t = p.t
    # The scythe is in his left hand, upright at his side: screen right head-on, screen left
    # from behind. In profile it is carried on the near shoulder. Standing, its blade arcs over
    # his head in every facing, clear of the hood and the skull.
    s = (1 if not r.back else -1) if not d else d
    f = -s
    sway = [0.0, 0.8, 0.0, -0.8][frame]
    if p.idle:
        sway = (0.0, 0.5, 0.9)[t] * (d if d else 1)
    elif p.ready:
        sway = d * 0.9 if d else s * 0.8
    elif p.strike:
        sway = -d * 1.8 if d else -s * 1.6
    drift = (0.0, 0.45, 0.9)[t] if p.idle else 0.0             # the rags of his hem lengthen and shorten
    blaze = (0.0, 0.5, 1.0)[t] if p.idle else (0.7 if p.ready else (1.0 if p.strike else 0.0))
    jaw = 2.4 if p.strike else 0.0
    glint = (None, 0.25, 0.7)[t] if p.idle else None
    top_y = r.base_y - 54.0 - 0.5 * r.breath

    def on(butt, head, k):
        return (butt[0] + (head[0] - butt[0]) * k, butt[1] + (head[1] - butt[1]) * k)

    # The scythe (butt, head, the blade's own angle, its side, how wide), when it is drawn ("first":
    # behind him; "body": over the robe and under the hood; "last": over everything), where the two
    # hands hold it (None: out of sight, or hanging free), and the cut it leaves. The blow is one
    # level sweep: wound back over his shoulder with the blade hung behind him, and reaped round to
    # his front, the blade ending between him and whoever he faces.
    wide, arc, lead, grip, other, when = 1.0, None, s, None, None, "last"
    if d:
        if p.ready:
            # drawn back at the hip, the blade stood up behind his back, its point behind the hood
            butt, head = (cx + d * 9.5, r.hip_y - 5.0), (cx - d * 17.0, r.hip_y - 4.0)
            scy, when = (butt, head, 180 if d > 0 else 0, d, 1.0), "body"
            grip, other = on(butt, head, 0.5), on(butt, head, 0.24)
        elif p.strike:
            # swept round ahead of him, the blade hooked down in front
            butt, head = (cx - d * 6.5, sy + 4.2), (cx + d * 19.0, sy + 4.6)
            scy = (butt, head, 0 if d > 0 else 180, d, 0.72)
            grip, other = on(butt, head, 0.6), on(butt, head, 0.3)
            arc = (cx + d * 5.0, sy + 3.0, 17.0, 1.0) + ((302, 400) if d > 0 else (238, 140))
        else:
            head = (cx - d * 12.6, top_y)
            butt, grip, _ = _carry(r, head, 0.2)
            scy, when = (butt, head, -90, d, 1.0), "body"
    elif p.ready:
        if r.back:
            # over his shoulder toward us: the blade hung down his back, on the scythe's side
            butt, head = (cx + s * 5.5, sy + 0.5), (cx + s * 17.0, sy - 12.5)
            scy, when = (butt, head, 0 if s > 0 else 180, s, 1.0), "body"
        else:
            # over his shoulder and behind his hood, the blade hung beside it, both hands low on the snath
            butt, head = (cx + f * 9.5, sy + 12.0), (cx + s * 17.5, top_y + 3.5)
            scy, when = (butt, head, 0 if s > 0 else 180, s, 1.0), "body"
            grip, other = on(butt, head, 0.2), on(butt, head, 0.07)
    elif p.strike:
        lead = f
        if r.back:
            # reaped beyond him: the blade hooked back toward us past his other side, the snath's foot at this one
            butt, head = (cx + s * 13.0, sy + 9.5), (cx + f * 17.0, sy - 4.5)
            scy, when = (butt, head, 0 if f > 0 else 180, f, 1.0), "first"
            grip = on(butt, head, 0.8)
            arc = (cx, sy + 6.0, 19.0, 0.62) + ((192, 356) if f > 0 else (348, 184))
        else:
            # swept across his front to the other side, the blade lying before his feet
            butt, head = (cx + s * 14.0, sy - 2.5), (cx + f * 15.0, r.base_y - 5.0)
            scy = (butt, head, 90, f, 1.0)
            grip, other = on(butt, head, 0.62), on(butt, head, 0.36)
            arc = (cx + s * 1.0, sy + 3.0, 18.5, 1.0) + ((-52, 118) if s > 0 else (232, 62))
    else:
        grip = arm_pts(r, s, 0.2, 0.0, 3.0)[3]
        head = (cx + s * 13.0, top_y)
        k = (r.base_y - 1.0 - grip[1]) / (grip[1] - head[1])
        butt = (grip[0] + (grip[0] - head[0]) * k, r.base_y - 1.0)
        scy, when = (butt, head, -90, f, 1.0), ("first" if r.back else "last")

    def scythe(now):
        if now != when:
            return
        if arc:
            slash(draw, arc[0], arc[1], arc[2], arc[4], arc[5], RP_ARC, width=4.8, strength=0.95, squash=arc[3], rim=RP_ARC_RIM)
        _rp_scythe(draw, scy[0], scy[1], scy[2], scy[3], scy[4], glint=glint, lit_up=p.strike)

    # which arm goes where: the leading hand nearest the blade, the other further down the snath
    to = {lead: grip, -lead: other}
    front_of_him = {lead: (cx + lead * 1.5, sy + 4.0), -lead: (cx - lead * 2.5, sy + 6.0)}   # from behind: out of sight
    hands = {}

    def arm(side, far=False):
        if to[side] is None and p.acting:
            _rp_arm(r, draw, side, front_of_him[side], far)
        else:
            hands[side] = _rp_arm(r, draw, side, to[side] or arm_pts(r, side, 0.2)[3], far)

    scythe("first")
    top = sy - 2.4
    hem = r.base_y - 0.8
    ln = r.lean * 0.8
    if d:
        pts = [(cx - d * 3.4 + ln, top), (cx + d * 3.0 + ln, top), (cx + d * 5.4, r.hip_y), (cx + d * 6.0 + sway, hem)]
        for i in range(4):
            u = (i + 0.5) / 4.0
            pts += [(cx + d * (6.0 - 14.0 * u) + sway, hem + (1.2 + drift if i % 2 == 0 else -1.6 - drift * 0.6))]
        pts += [(cx - d * 8.4 + sway, hem - 2.0), (cx - d * 5.0, r.hip_y)]
        arm(-d, far=True)
        if not p.acting:
            _rp_hand(draw, hands.pop(-d), far=True, open_to=(0.0, 1.0))
    else:
        w = r.sh_w
        pts = [(cx - w + 1.8, top), (cx + w - 1.8, top), (cx + w, sy + 0.6), (cx + w + 5.0 + sway, hem)]
        for i in range(1, 6):
            u = i / 6.0
            pts.append((cx + w + 5.0 + sway - (2 * w + 10.0) * u, hem + (1.2 + drift if i % 2 else -1.8 - drift * 0.6)))
        pts += [(cx - w - 5.0 + sway, hem), (cx - w, sy + 0.6)]
        if r.back and p.acting:
            for side in (-1, 1):
                if to[side] is None:
                    arm(side)
    robe = Poly(pts)
    cel(draw, robe, RP_ROBE, sh=(1.8, 1.0))
    # the cord at his waist, and the hourglass hung from its knot
    wy = r.waist_y + 0.8
    gx = cx - d * 2.6 if d else cx + f * 5.2
    clipped(draw, robe, lambda l: cel(l, Poly([(cx - 12, wy), (cx + 12, wy), (cx + 12, wy + 2.2), (cx - 12, wy + 2.2)]),
                                      RP_CORD, sh=(0.0, 0.7), lw=0.6))
    robe.draw(draw, fill=None, outline=ink(RP_ROBE), width=1.0)
    _rp_glass(draw, gx, wy + 1.6, (0.0, 0.5, 0.9)[t] * (d if d else f) if p.idle else sway * 0.7)
    cel(draw, Ell(gx, wy + 1.2, 1.3, 1.2), RP_CORD, sh=None, lw=0.6)

    def arms():
        for side in ((d,) if d else (-1, 1)):
            if not (r.back and p.acting and to[side] is None):
                arm(side)

    # standing, his arms hang from under the mantle; holding the scythe in both hands they are over it
    if not p.acting:
        arms()
    _rp_mantle(r, draw, drift)
    if p.acting:
        arms()
    scythe("body")
    if not r.back:
        # the dark inside of the hood, then the skull set back in it
        hood_opening(r, 0.96).draw(draw, fill=VOID)
        _rp_skull(draw, r.hx + d * 1.0, r.head_cy + 1.4, d, jaw, blaze)
    hood = _hood(r, draw, REAP_CLOAK, peak=4.0, opening=0.96)
    if r.back:
        # a fold down the back of the hood, from its point
        hx, hy, ry = r.hx, r.head_cy, r.head_ry
        clipped(draw, hood, lambda l: Poly([(hx - 1.0, hy - ry - 4.0), (hx + 4.4, hy - 1.0), (hx + 1.6, hy + 9.0)]).draw(
            l, fill=shade(REAP_CLOAK, 1.8)))
    scythe("last")
    for side in ((-1, 1) if not d else (-d, d)):
        if side in hands:
            _rp_hand(draw, hands[side], far=bool(d) and side == -d, open_to=None if to[side] else (0.0, 1.0))


# ===================================================================
# SHADE (33) -- a living shadow: smoke, two lilac eyes, a grin
#
# One mass of smoke with a face of light in it. What it has of a fantasy
# MMO's dress is what a shadow can wear: the smoke thinning to a paler mist at
# its tail and at the tips of its tongues (one dark from top to bottom was a
# blot), a band of its own lilac light round each wrist, the bindings it
# throws, claws big enough to be seen, and a grin with teeth in it, which is
# what the game flies as its shadow bolt.
# It lays its poses out itself. Standing it rides up and down on its tail, the
# tongues of smoke lean and gutter, the wisps that come away drift out and
# back, and its eyes burn up. To attack it draws itself up with its claws
# spread by its head, eyes narrowed over a grin gone huge ("ready"), then
# spits the grin at whoever it faces: its eyes wide, its mouth a small round
# hole where the grin was, and the grin itself in flight, trailing the dark
# ("strike").
# ===================================================================

SHADE_BODY = (48, 34, 72)
SHADE_EDGE = (86, 62, 124)
SHADE_GLOW = (214, 164, 255)

from sprite_base import carry as _sh_carry  # noqa: E402  (how a body that lays itself out is carried in each pose)

SH_MIST = (116, 90, 164)        # where the smoke thins: its tail, the tips of its tongues, the wisps
SH_DEEP = (28, 18, 46)          # the dark its thrown grin trails, and the gaps between its teeth
SH_TOOTH = (250, 238, 255)
SH_GAP = (150, 104, 206)        # the marks between the teeth of its grin as it stands: a tone under its light
SH_DARK_TAIL = (SH_DEEP, SHADE_BODY, SHADE_EDGE)


def _shade_tongue(x, y, h, lean, curl):
    """A tongue of smoke rising from (x, y): it leans, and curls over at the tip."""
    return Limb([(x, y + 2.4), (x + lean * 0.3, y - h * 0.42), (x + lean * 0.8 + curl * 0.5, y - h * 0.8),
                 (x + lean * 0.7 + curl * 2.2, y - h)], [3.5, 2.9, 1.8, 0.6])


def _sh_claw(parts, hand, ang, k=1.0, spread=1.0):
    """A hand of smoke into the mass: a palm and three long claws fanned about `ang`."""
    parts.append(Ell(hand[0], hand[1], 2.3 * k, 2.1 * k))
    for j in (-1, 0, 1):
        a = math.radians(ang + j * 36.0 * spread)
        ln = (4.9 - abs(j) * 0.7) * k
        parts.append(Limb([hand, (hand[0] + math.cos(a) * ln, hand[1] + math.sin(a) * ln)], [1.3 * k, 0.45 * k]))


def _sh_grin(draw, x, y, w, h, tilt=0.0, bare=False):
    """Its grin: a crescent of lilac light, `w` to each side and `h` deep, a few teeth marked in
    it. `bare`, it is a clenched mouthful of teeth, pale between lilac lips: the grin gone huge
    before it is thrown, and the grin in flight."""
    def at(pts):
        return xform(pts, x, y, tilt)

    low = arc_pts(0.0, 0.0, w, h, 6, 174, 14)
    up = arc_pts(0.0, -0.3, w - (0.5 if bare else 0.9), h * (0.28 if bare else 0.4), 174, 6, 14)
    lips = Poly(at(low + up))
    lips.draw(draw, fill=SHADE_GLOW)

    def teeth(l):
        if not bare:
            # (a gap all the way across at every tooth was a skeleton's bared teeth, not a grin)
            for u in (-w * 0.3, 0.0, w * 0.3):
                stroke(l, at([(u, h * 0.5), (u * 1.05, h + 0.5)]), 0.5, SH_GAP)
            return
        n = 5 if w > 4.6 else 3
        Poly(at(arc_pts(0.0, 0.0, w - 0.9, h - 0.9, 8, 172, 12) + arc_pts(0.0, 0.1, w - 1.3, h * 0.28 + 0.5, 172, 8, 12))).draw(
            l, fill=SH_TOOTH)
        stroke(l, at(arc_pts(0.0, 0.0, w - 0.4, h * 0.66, 10, 170, 10)), 0.5, SH_DEEP)
        for i in range(n):
            u = (i - (n - 1) / 2.0) * (w * 1.7 / n)
            stroke(l, at([(u, -1.0), (u * 1.06, h + 0.5)]), 0.5, SH_DEEP)

    clipped(draw, lips, teeth)


def _sh_bolt(draw, x, y, ang, w=4.4, tail=7.0, tilt=0.0):
    """The grin in flight, as the game draws its shadow bolt: the grin and two eyes over it and
    nothing else of it, in a wisp of the dark that streams back the way it came (`ang` is the way
    it flies). Ringed in its own light, so it is a thing apart from the Shade that threw it."""
    if tail:
        comet(draw, x, y, ang, tail + w, w * 0.6, SH_DARK_TAIL, rim=SH_DEEP)
    layer = draw.sub()
    Ell(x, y - 0.6, w + 1.8, w * 0.62 + 2.9).draw(layer, fill=SHADE_GLOW + (150,))
    Ell(x, y - 0.6, w + 1.0, w * 0.62 + 2.1).draw(layer, fill=SH_DEEP + (240,))
    draw.merge(layer)
    for s in (-1, 1):
        ex, ey = xform([(s * w * 0.44, -w * 0.5 - 0.3)], x, y, tilt)[0]
        Ell(ex, ey, w * 0.25, w * 0.3).draw(draw, fill=SHADE_GLOW)
        Ell(ex - 0.2, ey - 0.3, w * 0.09, w * 0.1).draw(draw, fill=(255, 255, 255))
    _sh_grin(draw, x, y + 0.2, w, w * 0.6, tilt, bare=True)


def draw_shade(draw, ox, oy, direction, frame):
    m = _sh_carry(direction)                                  # it draws every pose itself
    p, d, back = m.p, m.d, direction == UP
    walk = p.kind == "walk"
    t = p.t
    base = oy + 54 + [0, -1, -2, -1][frame]
    cx = ox + 32
    wave = [0.0, 1.0, 0.0, -1.0][frame] if walk else (0.0, 0.5, 0.9)[t]
    c = d if d else (-1 if back else 1)                       # the side the grin is thrown from, where it is not the face
    # it rides up on its tail as it stands, gathers itself up for the spit, and is thrown back by it
    lift = 1.3 * p.breath + (1.6 if p.ready else 0.0)
    bx = cx - d * (1.2 if p.ready else (2.0 if p.strike else 0.0))
    hx = bx + d * (2.2 if p.strike else 0.0)
    hy = base - 24.0 - lift + (0.0 if d or not p.strike else (-1.2 if back else 1.4))
    by = base - lift * 0.6
    tall = 2.2 if p.ready else (-1.0 if p.strike else (0.0, 0.5, 1.0)[t])       # the tongues flare, and are blown flat
    lean = -d * 3.4 + (0.0 if walk else (0.0, 0.7, 1.3)[t]) + (-d * 2.6 if p.strike else 0.0)

    # One mass of smoke with one outline: the head, a body narrowing to a tail, three tongues
    # of smoke curling off the top (of different heights, leaning back as it moves) and long
    # thin arms ending in claws. (Four outlined flames in a row on the head were a paw print.)
    parts = [Ell(hx, hy, 12.4, 11.0), Ell(bx - d * 1.0, by - 13.0, 8.6, 7.6),
             Ell(cx + wave - d * 2.0, base - 6.0 - lift * 0.2, 5.0, 4.4), Ell(cx + wave * 1.6 - d * 3.0, base - 2.0, 2.6, 2.4)]
    for i, (u, h) in enumerate(((-7.4, 8.0), (-0.6, 13.6), (6.6, 10.0))):
        s = 1 if i % 2 else -1
        y0 = hy - 11.0 * math.sqrt(1.0 - (u / 12.4) ** 2)
        sw = wave * s if walk else (0.0, 0.6, 1.0)[t] * s
        parts.append(_shade_tongue(hx + u - d * 1.4, y0, h + tall + sw * 0.8, lean + sw * 1.6, s * 1.1 - d * 0.6))
    bands = []
    for side in ((-1, 1) if not d else (d,)):
        sw = wave * side if walk else (0.0, 0.4, 0.8)[t] * side
        k, spread = 1.0, (1.0 if walk else (1.0, 0.88, 0.76)[t])
        if d:
            a0 = (bx + d * 6.0, by - 21.0)
            if p.ready:                                       # a claw up before its face, spread
                a1, hand, ang, spread = (bx + d * 13.2, hy + 3.6), (bx + d * 15.0, hy - 4.0), -90 + d * 24, 1.3
            elif p.strike:                                    # thrown out low after the grin
                a1, hand, ang, spread = (bx + d * 11.6, by - 17.0), (bx + d * 13.8, by - 9.6), 90 - d * 34, 1.3
            else:
                a1, hand, ang = (bx + d * 11.6, by - 20.4 - sw), (bx + d * 15.0, by - 15.6 + sw), 90 - d * 8
        else:
            a0 = (bx + side * 8.6, by - 21.0)
            if p.ready and not back or (p.strike and not back and side != c):
                # claws up beside its head: both to gather itself, and the one that does not throw
                a1, hand, ang, spread = (bx + side * 15.0, hy + 4.4), (bx + side * 17.2, hy - 3.2), -90 + side * 22, 1.3
            elif p.strike and back:                           # flung out wide, beyond it
                a1, hand, ang, spread = (bx + side * 14.6, hy + 6.4), (bx + side * 17.8, hy + 2.2), -90 + side * 50, 1.3
            elif p.acting:                                    # low and wide: drawn back toward us, or flung out at us
                a1, hand, ang = (bx + side * 14.6, by - 17.6), (bx + side * 16.2, by - 10.4), 90 - side * 20
                k, spread = (1.15, 1.4) if p.strike else (1.0, 1.2)
            else:
                a1, hand, ang = (bx + side * 14.2, by - 19.8 - sw), (bx + side * 16.4, by - 14.2 + sw), 90 - side * 6
        parts.append(Limb([a0, a1, hand], [2.8, 2.0, 1.7]))
        _sh_claw(parts, hand, ang, k, spread)
        bands.append((a1, hand))
    # light catching the smoke's upper left edge, in place of a shine; and the mist it thins to
    rim = Poly(arc_pts(hx, hy, 12.4, 11.0, 150, 292, 14) + arc_pts(hx + 2.0, hy + 2.0, 12.4, 11.0, 286, 156, 14))
    mist_y = base - 8.6 - lift * 0.2
    mist = Poly([(cx - 9.5, mist_y + 1.0), (cx - 4.0, mist_y + 1.6), (cx - 1.0, mist_y - 0.6), (cx + 2.4, mist_y + 1.4),
                 (cx + 9.5, mist_y + 0.4), (cx + 9.5, base + 6), (cx - 9.5, base + 6)])
    tips = Poly([(cx - 30, hy - 40), (cx + 30, hy - 40), (cx + 30, hy - 17.4), (cx + 3.0, hy - 18.4), (cx - 2.0, hy - 19.6),
                 (cx - 30, hy - 16.6)])
    blob(draw, parts, SHADE_BODY, sh=(1.8, 1.4), tone=shade(SHADE_BODY, 0.8),
         regions=[(rim, SHADE_EDGE), (mist, SH_MIST), (tips, SH_MIST)])
    # the bindings on its wrists: a band of its light across each
    for (a1, hand) in bands:
        ux, uy = hand[0] - a1[0], hand[1] - a1[1]
        ln = math.hypot(ux, uy) or 1.0
        ux, uy = ux / ln, uy / ln
        mx, my = hand[0] - ux * 3.4, hand[1] - uy * 3.4
        stroke(draw, [(mx + uy * 1.7, my - ux * 1.7), (mx - uy * 1.7, my + ux * 1.7)], 1.6, SHADE_GLOW)
        stroke(draw, [(mx + uy * 0.9, my - ux * 0.9), (mx - uy * 0.2, my + ux * 0.2)], 0.7, (255, 255, 255))
    # wisps of it coming away: they rise and thin out over the walk's four frames, drift out and
    # back as it stands, are drawn in for the spit and blown off by it
    for i, (u, v) in enumerate(((-10.4, -19.0), (9.4, -22.0))):
        s = 1 if i else -1
        if walk:
            f = (frame + i * 2) % 4
        else:
            f = (0.0, 0.7, 1.4)[t] + (-0.8 if p.ready else (2.2 if p.strike else 0.0))
        k = 1.0 - f * 0.14
        cel(draw, Ell(hx + u - d * 4.0 + (f - 1.5) * 0.5 * s, hy + v - f * 1.3, 2.1 * k, 1.9 * k), SH_MIST, sh=None, lw=0.7)
    if back:
        # smoke curling on its back
        curl = [(hx + 0.6 + (6.6 - q * 5.0) * math.cos(math.radians(200 + q * 330)),
                 hy + 0.4 + (5.6 - q * 4.2) * math.sin(math.radians(200 + q * 330))) for q in (i / 12.0 for i in range(13))]
        stroke(draw, curl, 1.5, SHADE_EDGE)
        stroke(draw, bez((bx - 3.6, by - 15.6), (bx + 3.4, by - 17.6), (bx + 3.0, by - 11.4), 6), 1.3, SHADE_EDGE)
        if p.strike:
            # the grin has gone on ahead of it: up past its head, on the side of the claw that threw it
            _sh_bolt(draw, hx + c * 16.4, hy - 12.6, -90 + c * 10, w=3.2, tail=3.4)
        return
    fx = hx + d * 4.0
    ey = hy - 2.0
    big = 1.16 if p.strike else 1.0
    glare = 0.5 + (0.0, 0.2, 0.4)[t] + (0.3 if p.acting else 0.0)
    for side, ex in (((-1, fx - 4.6), (1, fx + 4.6)) if not d else ((d, fx + d * 3.0), (-d, fx - d * 2.6))):
        w = 1.0 if not d or side == d else 0.66
        eye = Ell(ex, ey, 2.8 * w * big, 3.6 * big)
        clipped(draw, Ell(hx, hy, 11.6, 10.2), lambda l, ex=ex, w=w: glow(l, ex, ey, 5.0 * w + 0.6, SHADE_GLOW, glare))
        eye.draw(draw, fill=SHADE_GLOW)
        Ell(ex - 0.6 * w, ey - 0.8, 1.0 * w, 1.1).draw(draw, fill=(255, 255, 255))
        if p.ready:
            # narrowed: a lid of the dark down across each, lowest toward the middle of its face
            inn = (1 if ex < fx else -1) if not d else d
            lid = Poly([(ex - 4 * inn, ey - 5.0), (ex + 4 * inn, ey - 5.0), (ex + 4 * inn, ey + 0.4), (ex - 4 * inn, ey - 2.4)])
            clipped(draw, Ell(ex, ey, 2.8 * w + 0.5, 4.1), lambda l, lid=lid: lid.draw(l, fill=SHADE_BODY))
    mx = fx + d * 1.0
    if p.strike:
        # where the grin was: a small round hole, and the grin itself, flying
        Ell(mx + d * 1.0, hy + 4.4, 2.0, 2.2).draw(draw, fill=SHADE_GLOW)
        Ell(mx + d * 1.0, hy + 4.5, 1.1, 1.3).draw(draw, fill=SH_DEEP)
        if d:
            _sh_bolt(draw, cx + d * 19.2, hy + 4.0, 0 if d > 0 else 180, w=3.9, tail=3.6)
        else:
            _sh_bolt(draw, cx + c * 7.6, base - 7.4, 90, w=5.2, tail=0, tilt=-c * 10)
    elif p.ready:
        _sh_grin(draw, mx, hy + 1.4, 6.8 if not d else 4.8, 5.4, bare=True)
    else:
        # a crescent grin, wide enough to be seen
        _sh_grin(draw, mx, hy + 2.2, (5.6 if not d else 4.0) + (0.0, 0.2, 0.4)[t], 3.4)


# ===================================================================
# REVENANT (34) -- rusted armour, a tattered cape, teal ghost-fire
#
# A knight who would not stay dead, in what is left of a fantasy MMO's plate:
# the great helm cleft by the blow that killed him and the ghost-fire that
# keeps him up standing out of the cleft, big shoulder plates rusted along
# their rims, the wound through his cuirass with the fire's light in it, a
# cloak in rags the colour of old blood, and a sword snapped off a hand's
# breadth past the guard whose lost blade is made up in the fire.
# He does not breathe, he burns: standing, the fire in the helm gutters and
# leans, the lights in the slit swell, the sword's fire licks and the cloak's
# rags stir. To attack he draws the sword back over his shoulder, the fire
# standing tall and the lights narrowed ("ready"), and cuts down across with
# a step, the lights wide, the blade's fire long and its cut hanging in the
# air in the cyan the game draws his drain blade in ("strike").
# ===================================================================

REV_RUST = (160, 92, 58)        # rust, in areas: along a rim, up from a hem, never a spot (seven round spots were measles)
REV_RUST_DK = (116, 68, 54)     # its shadow side, and the iron of the hilt
REV_ARMOR = (126, 138, 132)
REV_PLATE = (150, 162, 154)     # the lit plates: the helm, the pauldrons, the gauntlets
REV_GHOST = (96, 240, 214)
REV_CAPE = (98, 72, 72)         # a cloak the colour of old blood: dark and warm, behind steel and against the deck's teal
REV_ARC = (168, 250, 236)       # his sword's cut through the air: the soul-fire's cyan, pale enough for the deck's teal
REV_ARC_RIM = (24, 124, 128)    # in a rim deep enough for snow
GHOST_FIRE = ((50, 170, 160), (96, 240, 214), (220, 255, 246))

# The file's import list belongs to both halves of it; what only this half uses comes in here.
from sprite_base import CLEAR, Fixed, clipped, torso_shape  # noqa: E402


def _torn_cape(r, draw, cloth, layer=None, lining=None, length=None, width=1.0, rag=1.0):
    """The kit's rig_cape with its hem in rags, for the three undead knights (the Revenant,
    the Dullahan, the Death Knight): their cloaks have been in the ground.

    The same three views as the kit's -- behind the body head-on and in profile
    (layer="under"), over it from behind (layer="over") -- and the same sway with the
    stride; the hem is cut into uneven tongues instead of being ruled straight, and in
    profile it streams out behind a stride."""
    if lining is None:
        lining = shade(cloth, 1.3)
    if (layer == "under" and r.back) or (layer == "over" and not r.back):
        return
    sway = r.ph * 1.2
    bottom = r.base_y - 1.8 if length is None else length
    cx, d = r.cx, r.d
    w = r.sh_w * width

    def hem(x0, x1, cuts):
        n = len(cuts) - 1
        return [(x0 + (x1 - x0) * i / float(n), bottom - cuts[i] * rag) for i in range(n + 1)]

    if d:
        back = 8.2 + abs(sway) * 1.5
        lin = [(cx - d * 1.0, r.sh_y - 2.6), (cx - d * 4.6, r.sh_y - 1.0)] + \
            hem(cx - d * back, cx - d * 1.2, (0.0, 2.6, 0.2, 3.0, 0.8)) + [(cx + d * 1.0, r.hip_y - 2)]
        cel(draw, Poly(lin), lining, sh=(0.0, 0.0))
        cel(draw, Poly([(cx - d * 1.2, r.sh_y - 2.4), (cx - d * 4.6, r.sh_y - 0.8)] +
                       hem(cx - d * back, cx - d * (back - 3.4), (0.0, 2.6, 0.2)) +
                       [(cx - d * 3.4, r.hip_y)]), cloth, sh=(0.8, 0.0))
        return
    cuts = (0.0, 2.4, 0.3, 3.2, 0.0, 2.0, 0.5, 3.0, 0.0)
    if r.back:
        shape = Poly([(cx - w + 0.6, r.sh_y - 2.8), (cx + w - 0.6, r.sh_y - 2.8)] +
                     hem(cx + w + 2.2 + sway, cx - w - 2.2 + sway, cuts))
        cel(draw, shape, cloth, sh=(1.8, 0.0),
            regions=[(Poly([(cx - 0.8, r.sh_y), (cx + 0.8, r.sh_y), (cx + 1.4 + sway, bottom),
                            (cx - 1.4 + sway, bottom)]), shade(cloth, 0.8))])
        return
    shape = Poly([(cx - w + 0.4, r.sh_y - 2.8), (cx + w - 0.4, r.sh_y - 2.8)] +
                 hem(cx + w + 3.0 + sway, cx - w - 3.0 + sway, cuts))
    cel(draw, shape, lining, sh=(1.2, 0.0))


from sprite_base import shoe  # noqa: E402


def _rev_helm(r, draw, m, glare=0.0, squint=0.0):
    """The bucket helm, battered: cleft by the blow that killed him (a V in its top, off to one
    side, with the fire showing in it and a crack running on down to the eye slit), that corner
    crushed and rusted, rust creeping up from the rim and weeping from the slit. `m` is the side
    the cleft is on: +1 screen right (head-on), -1 screen left (from behind), -d in profile, where
    it is toward the back. `glare` (0 to 1) swells the lights in the slit and spills their
    light along it; `squint` (0 to 1) narrows them.

    (It was a clean hexagon with two round spots on it: the Crusader's helm in grey.)"""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    top, rim = hy - ry + 0.6, hy + ry - 1.8

    def X(u):
        return hx + m * u

    helm = Poly([(X(-rx + 0.6), top + 3.2), (X(-rx * 0.42), top), (X(rx * 0.14), top), (X(rx * 0.34), top + 4.8),
                 (X(rx * 0.52), top + 1.3), (X(rx - 0.6), top + 4.6), (X(rx + 0.2), rim - 1.6), (X(rx - 0.4), rim),
                 (X(-rx + 0.4), rim), (X(-rx - 0.2), rim - 1.6)])
    rust = [
        # the crushed corner beyond the cleft
        Poly([(X(rx * 0.3), top - 1), (X(rx + 2), top - 1), (X(rx + 2), top + 8.4), (X(rx * 0.7), top + 6.2),
              (X(rx * 0.44), top + 7.8)]),
        # creeping up from the rim
        Poly([(X(-rx - 2), rim - 2.8), (X(-rx * 0.62), rim - 4.4), (X(-rx * 0.22), rim - 2.6), (X(rx * 0.24), rim - 3.8),
              (X(rx * 0.6), rim - 2.4), (X(rx + 2), rim - 4.6), (X(rx + 2), rim + 1), (X(-rx - 2), rim + 1)]),
    ]
    if not r.back:
        # weeping from the end of the slit
        rust.append(Poly([(X(-rx * 0.78), hy + 2.4), (X(-rx * 0.5), hy + 2.4), (X(-rx * 0.56), rim), (X(-rx * 0.74), rim)]))
    cel(draw, helm, REV_PLATE, sh=(1.6, 1.2), hi=(0.8, 0.8), regions=[(shp, REV_RUST_DK) for shp in rust], line=False)
    # the rust's lit side: the same areas again, kept to where the plate itself is lit
    lit_rust = draw.sub()
    clipped(lit_rust, helm, lambda l: [shp.draw(l, fill=REV_RUST) for shp in rust])
    lit_face = draw.sub()
    helm.shift(-1.6, -1.2).draw(lit_face, fill=(255, 255, 255))
    draw.merge(lit_rust, clip=lit_face)
    # the crack, from the cleft down to the slit (or half way down the back), the fire's light in it
    crack = [(X(rx * 0.34), top + 4.4), (X(rx * 0.26), top + 6.4), (X(rx * 0.36), top + 7.8), (X(rx * 0.29), top + 10.0)]
    stroke(draw, crack, 1.5, VOID)
    stroke(draw, crack, 0.7, REV_GHOST)
    if not r.back:
        if d:
            x0, x1 = hx + d * 0.6, hx + d * (rx + 1.0)
            eyes = ((hx + d * 7.4, 1.0),)
            slots = (5.6, 7.6)
        else:
            x0, x1 = hx - 9.8, hx + 9.8
            eyes = ((hx - 4.2, 1.0), (hx + 4.2, 1.0))
            slots = (-7.2, -5.4)
        clipped(draw, helm, lambda l: RRect(min(x0, x1), hy - 0.8, max(x0, x1), hy + 3.0, 1.2).draw(l, fill=VOID))
        slit = RRect(min(x0, x1), hy - 0.8, max(x0, x1), hy + 3.0, 1.2)
        for (ex, w) in eyes:
            if glare:
                clipped(draw, slit, lambda l, ex=ex: glow(l, ex, hy + 1.1, 5.4, REV_GHOST, 0.5 + 0.6 * glare))
            g = 1.0 + 0.22 * glare
            Ell(ex, hy + 1.1, 2.3 * w * g, 1.55 * (1.0 + 0.16 * glare) * (1.0 - 0.42 * squint)).draw(draw, fill=REV_GHOST)
            Ell(ex - 0.3, hy + 0.9, 1.2 * w * g, 0.8 * (1.0 - 0.42 * squint)).draw(draw, fill=GHOST_FIRE[2])
        for u in slots:
            sx = hx + (d if d else 1) * u
            RRect(sx - 0.5, hy + 4.4, sx + 0.5, hy + 6.8, 0.4).draw(draw, fill=VOID)
    else:
        # a seam across the back plate
        clipped(draw, helm, lambda l: stroke(l, [(hx - rx, hy + 1.0), (hx + rx, hy + 1.0)], 0.7, shade(REV_PLATE, 1.7)))
    helm.draw(draw, fill=None, outline=ink(REV_PLATE), width=1.0)


def _rev_sword(draw, hand, ang, flip, sway, k=1.0, blaze=0.0):
    """His sword, in the hand at `hand`: snapped off a hand's breadth past the guard, and the
    blade it lost made up in ghost-fire. (It was the kit's sword, short, with a candle flame
    standing on its tip on the ground, and its guard and pommel two loose balls by the hand.)
    `k` is its size (under 1 for a blade pointed toward us or away), `blaze` (0 to 1) how tall the
    fire stands off it."""
    x, y = xform([(2.2, 0.0)], hand[0], hand[1], ang)[0]

    def at(pts):
        return xform(pts, x, y, ang, k, flip)

    for (u, w, h, lean) in ((8.6, 3.6, 5.6, 1.0), (11.8, 3.2, 4.6, -1.0)):
        px, py = at([(u, 0.0)])[0]
        flame(draw, px, py + 1.0, w * (1.0 + 0.3 * blaze), h * (1.0 + 0.5 * blaze), GHOST_FIRE, sway=sway * lean + lean * 0.6)
    cel(draw, Poly(at([(5.0, -2.3), (9.8, -2.5), (12.6, -1.7), (15.4, 0.0), (12.6, 1.7), (9.8, 2.5), (5.0, 2.3)])),
        GHOST_FIRE[1], sh=None, line_color=ink(GHOST_FIRE[0]), lw=0.8)
    Poly(at([(5.0, -0.9), (10.4, -1.0), (13.0, 0.0), (10.4, 1.0), (5.0, 0.9)])).draw(draw, fill=GHOST_FIRE[2])
    steel = (190, 202, 198)
    stub = [(0.4, -2.1), (3.0, -2.1), (3.6, -1.2), (4.3, -2.1), (5.6, -2.0), (6.8, -0.9), (5.7, -0.1), (7.6, 0.9), (6.2, 2.1),
            (0.4, 2.1)]
    cel(draw, Poly(at(stub)), steel, sh=None,
        regions=[(Poly(at([(0.0, 0.0), (9.0, 0.0), (9.0, 3.0), (0.0, 3.0)])), shade(steel, 0.9)),
                 (Poly(at([(0.0, -3.0), (2.2, -3.0), (1.4, 0.4), (2.4, 3.0), (0.0, 3.0)])), REV_RUST)])
    cel(draw, Limb(at([(-4.0, 0.0), (0.0, 0.0)]), [0.95, 0.95]), (70, 60, 60), sh=None, lw=0.7)
    px, py = at([(-4.6, 0.0)])[0]
    cel(draw, Ell(px, py, 1.45, 1.45), REV_RUST_DK, sh=None, lw=0.7)
    cel(draw, Poly(at([(-0.5, -3.7), (0.9, -3.7), (0.9, 3.7), (-0.5, 3.7)])), REV_RUST_DK, sh=None, lw=0.8)


def _rev_legs(r, draw):
    """Steel thighs over greaves gone to rust: legs that are not the torso's grey, and a stride
    that can be seen."""
    for side in ((-r.d, r.d) if r.d else (-1, 1)):
        (hx0, hy0), (fx, fy) = r.hip(side), r.foot(side)
        near = r.near(side)
        w0 = 2.6 * 1.08 * min(r.build, 1.25)
        cel(draw, Limb([(hx0, hy0), (fx, fy - 1.2)], [w0, w0 * 0.86]), REV_ARMOR if near else shade(REV_ARMOR, 0.7),
            sh=(0.9, 0.0))
        kx, ky = hx0 + (fx - hx0) * 0.4, hy0 + (fy - hy0) * 0.4
        cel(draw, Limb([(kx, ky), (fx, fy - 1.2)], [w0, w0 * 0.88]), REV_RUST if near else REV_RUST_DK, sh=(0.9, 0.0),
            tone=REV_RUST_DK if near else shade(REV_RUST_DK, 0.6))
        shoe(r, draw, fx, fy, REV_RUST_DK, near)


def draw_revenant(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.18, main=0)       # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    t = p.t
    walk = p.kind == "walk"
    s = _hold_side(r)                                           # the sword's side
    f = -s
    sway = [0.0, 1.0, 0.0, -1.0][frame] if walk else (0.0, 0.6, 1.0)[t]
    stride = frame % 2 if walk else (1 if t == 1 else 0)        # the fire turns over as it gutters
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    m = (-1 if r.back else 1) if not d else -d

    def with_ph(k, fn, *args, **kw):
        ph = r.ph
        r.ph = k
        try:
            return fn(*args, **kw)
        finally:
            r.ph = ph

    def steady(fn, *args, **kw):
        return with_ph(r.ph * 0.25, fn, *args, **kw)

    # The sword arm. Standing: low and out to the side head-on, low and ahead in profile, and
    # held still. To strike: back over the shoulder (out past the helm head-on, behind it in
    # profile, low at the hip toward us from behind), then down and across; from behind the blow
    # lands beyond him, and the blade ends out past his other side.
    grip = dict(out=0.6) if not d else dict(reach=0.35)
    k, arc, beyond, free = 1.0, None, False, None
    if p.ready:
        k = 1.1
        if d:
            hand, ang, free = (cx - d * 8.6, r.sh_y - 2.2), -90 - d * 30, (cx + d * 7.4, r.sh_y + 5.2)
        elif r.back:
            hand, ang, free = (cx + s * (r.sh_w + 4.8), r.hip_y - 2.2), -90 + s * 26, (cx + f * (r.sh_w + 3.4), r.hip_y - 4.6)
        else:
            hand, ang, free = (cx + s * (r.sh_w + 8.2), r.sh_y - 3.2), -90 + s * 9, (cx + f * (r.sh_w + 3.4), r.hip_y - 5.2)
    elif p.strike:
        if d:
            hand, ang, free = (cx + d * 7.4, r.sh_y + 4.8), (15 if d > 0 else 165), (cx - d * 6.4, r.sh_y + 6.4)
            arc = (cx + d * 6.0, r.sh_y + 4.0, 15.0) + ((310, 396) if d > 0 else (230, 144))
        elif r.back:
            hand, ang, beyond = (cx + f * 1.5, r.sh_y + 6.0), (198 if s > 0 else -18), True
            free = (cx + f * (r.sh_w + 4.6), r.hip_y - 3.0)
            arc = (cx, r.sh_y + 2.0, 18.0) + ((350, 198) if s > 0 else (190, 342))
        else:
            hand, ang, k = (cx + s * 1.8, r.waist_y + 1.2), 90 + s * 40, 0.84
            free = (cx + f * (r.sh_w + 5.2), r.sh_y + 6.6)
            arc = (cx + s * 3.0, r.sh_y + 2.5, 16.5) + ((-52, 118) if s > 0 else (232, 62))
    else:
        hand = steady(hand_at, r, s, **grip)
        ang = 90 - s * 52 if not d else 90 - d * 58
    blaze = 0.5 if p.ready else (1.0 if p.strike else (0.0, 0.25, 0.5)[t])

    def sword():
        if arc:
            slash(draw, arc[0], arc[1], arc[2], arc[3], arc[4], REV_ARC, width=4.4, rim=REV_ARC_RIM)
        _rev_sword(draw, hand, ang, s if not d else d, sway, k, blaze)

    def arm(side):
        """One arm, without its hand: to the sword's grip, to where the free hand is, or hanging."""
        to = hand if side == s else free
        if p.acting and to:
            return rig_arm_to(r, draw, side, to[0], to[1], REV_ARMOR, hand=False)
        if side == s:
            steady(rig_arms, r, draw, REV_ARMOR, REV_PLATE, hands=False, sides=(side,), **grip)
            return hand
        rig_arms(r, draw, REV_ARMOR, REV_PLATE, hands=False, sides=(side,))
        return hand_at(r, side)

    hands = {}
    with_ph(r.ph if not p.idle else 0.3 * t, _torn_cape, r, draw, REV_CAPE, layer="under", width=1.06, rag=1.5)
    if beyond:
        sword()
        hands[s] = arm(s)                                       # across his front: behind him, from here
    if d:
        hands[-d] = arm(-d)
        cel(draw, Ell(hands[-d][0], hands[-d][1], 2.2, 2.2), shade(REV_PLATE, 0.5), sh=(0.6, 0.6))
    _rev_legs(r, draw)
    rig_torso(r, draw, REV_ARMOR)
    torso = torso_shape(r)
    if not r.back:
        # rust eating up from the belt, and the wound that killed him, the fire's light in it
        wx, wy = cx + d * 2.6 + r.lean * 0.5, r.sh_y + 3.4

        def plate(l):
            Poly([(cx - 9, r.waist_y - 1.6), (cx - 3.4, r.waist_y - 3.4), (cx - 0.6, r.waist_y - 1.2), (cx + 2.4, r.waist_y - 2.4),
                  (cx + 9, r.waist_y - 0.6), (cx + 9, r.hip_y + 2), (cx - 9, r.hip_y + 2)]).draw(l, fill=REV_RUST)
            Poly([(wx - 2.8, wy - 2.8), (wx + 0.7, wy - 0.9), (wx + 2.8, wy + 2.8), (wx - 0.7, wy + 0.9)]).draw(l, fill=VOID)
            Poly([(wx - 1.8, wy - 1.9), (wx + 0.4, wy - 0.5), (wx + 1.9, wy + 2.0), (wx - 0.4, wy + 0.5)]).draw(l, fill=REV_GHOST)

        clipped(draw, torso, plate)
        torso.draw(draw, fill=None, outline=ink(REV_ARMOR), width=1.0)
    rig_belt(r, draw, shade(REV_RUST_DK, 1.0), buckle=REV_PLATE)
    for side in _sides(r):
        if side not in hands:
            hands[side] = arm(side)
    with_ph(r.ph if not p.idle else 0.3 * t, _torn_cape, r, draw, REV_CAPE, layer="over", width=1.06, rag=1.5)
    if r.back:
        # the same wound, out through his back and the cape, and a rip up from the hem
        wx, wy = cx - 1.6, r.sh_y + 5.0
        Poly([(wx - 3.2, wy + 3.0), (wx - 0.9, wy - 0.3), (wx + 3.2, wy - 3.0), (wx + 0.9, wy + 0.3)]).draw(draw, fill=VOID)
        Poly([(wx - 2.2, wy + 2.1), (wx - 0.5, wy - 0.2), (wx + 2.3, wy - 2.1), (wx + 0.5, wy + 0.2)]).draw(draw, fill=REV_GHOST)
    # the shoulder plates: steel, big, rusted along their rims
    for side in _sides(r):
        pauldron(r, draw, side, REV_PLATE, trim=REV_RUST, size=1.08, out=0.6 if not d else None)
    # ghost-fire in the helm, out through its top: it gutters as he stands, stands tall as he
    # draws back and is blown flat behind the blow
    top = hy - ry + 0.6
    fh = 16.4 + stride * 1.5 + (0.0 if walk else (0.0, 0.8, 1.8)[t]) + (2.4 if p.ready else (-1.5 if p.strike else 0.0))
    fs = sway * 1.5 - d * 3.0 + (-d * 3.2 - (0 if d else s * 2.6) if p.strike else 0.0)
    flame(draw, hx + m * 1.6 - d * 1.0, top + 6.0, 19.0 + (2.0 if p.strike else 0.0), fh, GHOST_FIRE, sway=fs,
          flip=-1.0 if stride else 1.0)
    _rev_helm(r, draw, m, glare=(0.0, 0.4, 0.8)[t] if p.idle else (1.0 if p.strike else 0.0), squint=1.0 if p.ready else 0.0)
    if not beyond:
        sword()
    for side in _sides(r):
        if not (beyond and side == s):
            cel(draw, Ell(hands[side][0], hands[side][1], 2.2, 2.2), REV_PLATE, sh=(0.6, 0.6))


# ===================================================================
# GRAVEDIGGER (35) -- battered hat, patched coat, a big shovel
#
# The keeper of a graveyard, and the one living man among the dead: an old
# digger with a grey moustache under a battered wide hat, a long patched coat
# split to walk in, a mustard muffler that is the one bright thing he wears, a
# lantern that lights his way (its glow on him), a spade with a blade as broad
# as his chest, and on his back the next grave's marker, lashed on with rope.
# Standing, he breathes, the lantern swings and its light swells, and the
# muffler's end stirs. His blow is a digger's: he drives the spade into the
# ground beside him, bent to it ("ready"), and heaves it up and across with a
# shout, earth flying off the blade ("strike"): the shovel the game then lobs,
# and the ground the dead claw up out of.
# ===================================================================

GD_COAT = (104, 82, 72)
GD_HAT = (84, 76, 80)
GD_PATCH = (170, 140, 96)
GD_SKIN = (238, 214, 190)
GD_HAIR = (146, 138, 132)
GD_GLOVE = (150, 120, 90)
GD_STEEL = (176, 182, 196)
GD_IRON = (74, 64, 66)
GD_LAMP = (255, 214, 96)
GD_SCARF = (210, 164, 78)       # his muffler: the lantern's colour gone dusty
GD_STACHE = (204, 198, 190)     # his moustache, paler than the hair under his hat
GD_WOOD = (190, 172, 144)       # the grave marker on his back: weathered wood, pale against the coat
GD_EARTH = (124, 92, 70)        # what flies off the spade
GD_ARC = (232, 236, 244)        # the spade's sweep: the pale of its steel, in a slate rim that holds on snow and sand
GD_ARC_RIM = (92, 98, 124)


def _gd_shovel(draw, grip, ang, ahead, behind=3.6, k=1.12):
    """A grave-digger's spade in the fist at `grip`, lying along `ang`: `ahead` units of shaft to
    the blade's socket and the blade on past it, `behind` units back to the T of its handle. A
    blade as broad as his chest, because the shovel is who he is."""
    def at(pts, o=0.0, kk=1.0):
        return xform([(u * kk + o, v * kk) for (u, v) in pts], grip[0], grip[1], ang)

    cel(draw, Limb(at([(-behind, 0.0), (ahead + 0.6, 0.0)]), [1.05, 1.05]), WOOD, sh=(0.4, 0.0))
    cel(draw, Poly(at([(-1.2, -2.5), (0.2, -2.5), (0.2, 2.5), (-1.2, 2.5)], -behind)), WOOD, sh=None)
    spade = [(0.0, -1.3), (0.6, -4.7), (5.6, -4.7), (9.0, -2.9), (10.8, 0.0), (9.0, 2.9), (5.6, 4.7), (0.6, 4.7), (0.0, 1.3)]
    cel(draw, Poly(at(spade, ahead, k)), GD_STEEL, sh=(0.9, 0.7), hi=(0.6, 0.6))
    stroke(draw, at([(0.4, 0.0), (5.4, 0.0)], ahead, k), 0.7, shade(GD_STEEL, 1.6))
    cel(draw, Poly(at([(7.4, -2.2), (9.6, -1.0), (10.3, 0.0), (9.4, 1.6), (7.8, 1.0)], ahead, k)), (128, 98, 70), sh=None, line=False)


def _gd_lantern(draw, x, y, swing, lit_up=0.0):
    """A lantern hanging from the fist at (x, y), swinging; its light on whatever is behind it."""
    bx, top = x + swing, y + 3.0
    glow(draw, bx, top + 4.0, 6.2 + lit_up * 1.2, GD_LAMP, 0.55 + lit_up * 0.2)
    stroke(draw, [(x, y + 1.2), (bx, top + 0.4)], 0.7, GD_IRON)
    cel(draw, RRect(bx - 2.8, top + 1.0, bx + 2.8, top + 7.0, 0.8), GD_LAMP, sh=None, line_color=GD_IRON, lw=0.8)
    Ell(bx, top + 4.2, 1.3 + lit_up * 0.3, 1.9 + lit_up * 0.3).draw(draw, fill=(255, 250, 216))
    cel(draw, Poly([(bx - 2.6, top + 1.3), (bx - 1.2, top - 0.2), (bx + 1.2, top - 0.2), (bx + 2.6, top + 1.3)]), GD_IRON,
        sh=None, lw=0.6)
    cel(draw, RRect(bx - 3.1, top + 6.6, bx + 3.1, top + 7.8, 0.4), GD_IRON, sh=None, lw=0.6)


def _gd_bend(r, down, fwd=0.0):
    """Bend the rig at the waist: its shoulders and head `down` units lower and `fwd` further
    along its facing, into a dig (a negative `down` heaves him up out of one)."""
    r.sh_y += down * 0.8
    r.neck_y += down * 0.8
    r.chin_y += down
    r.head_cy += down
    r.lean += fwd * r.d
    r.hx += fwd * r.d


def _gd_marker(r, draw):
    """The next grave's marker on his back: two boards of weathered wood lashed in a cross, slung
    on a rope. From behind it is the thing on his back; in profile its edge stands off his coat."""
    cx, d, y = r.cx + r.lean * 0.5, r.d, r.sh_y
    if d:
        cel(draw, Poly([(cx - d * 5.8, y - 1.4), (cx - d * 8.4, y - 0.8), (cx - d * 9.2, r.hip_y + 3.6), (cx - d * 6.6, r.hip_y + 4.0)]),
            GD_WOOD, sh=(0.0, 0.0), lw=0.8)
        cel(draw, Poly([(cx - d * 6.2, y + 2.0), (cx - d * 10.2, y + 2.4), (cx - d * 10.4, y + 5.2), (cx - d * 6.4, y + 5.0)]),
            shade(GD_WOOD, 0.7), sh=None, lw=0.8)
        return
    ox, oy, tilt = cx + 0.6, y + 4.6, 9.0

    def at(pts):
        return xform(pts, ox, oy, tilt)

    stroke(draw, [(cx - 6.6, y - 0.6), (cx + 6.4, r.hip_y - 2.0)], 1.3, GD_PATCH)
    blob(draw, [Poly(at([(-1.9, -5.6), (1.9, -5.6), (1.9, 9.6), (-1.9, 9.6)])),
                Poly(at([(-6.2, -3.0), (6.2, -3.0), (6.2, 0.4), (-6.2, 0.4)]))], GD_WOOD, sh=(1.0, 0.8), lw=0.8)
    stroke(draw, at([(-0.4, 2.0), (0.2, 8.4)]), 0.5, shade(GD_WOOD, 1.2))
    stroke(draw, at([(-4.6, -1.2), (-2.6, -1.4)]), 0.5, shade(GD_WOOD, 1.2))
    for (a, b) in (((-2.4, -3.4), (2.4, 0.8)), ((2.4, -3.4), (-2.4, 0.8))):
        stroke(draw, at([a, b]), 0.9, GD_PATCH)


def _gd_scarf(r, draw, side, wind):
    """The muffler round his neck, its knot and its hanging end on `side` (trailing behind him
    in profile)."""
    cx, d, y = r.cx + r.lean * 0.8, r.d, r.sh_y
    if d:
        cel(draw, Limb([(cx - d * 4.6, y - 0.4), (cx - d * 8.2 - d * wind * 0.6, y + 3.0),
                        (cx - d * (10.2 + wind * 1.4), y + 6.8 - wind * 0.8)], [1.7, 1.6, 1.3]), shade(GD_SCARF, 0.5), sh=None, lw=0.8)
        cel(draw, Poly([(cx - d * 5.8, y - 2.8), (cx + d * 5.0, y - 2.4), (cx + d * 5.6, y + 0.8), (cx - d * 0.6, y + 2.4),
                        (cx - d * 6.4, y + 0.8)]), GD_SCARF, sh=(0.8, 0.8), lw=0.8)
        return
    band = Poly([(cx - 7.4, y - 3.0), (cx + 7.4, y - 3.0), (cx + 8.2, y + 0.6), (cx + 3.8, y + 2.4), (cx - 3.8, y + 2.4),
                 (cx - 8.2, y + 0.6)])
    if r.back:
        cel(draw, band, GD_SCARF, sh=(1.0, 0.8), lw=0.8)
        return
    kx = cx + side * 4.6
    cel(draw, Limb([(kx, y + 1.6), (kx + side * 0.6 + wind * 0.5, y + 5.0), (kx + side * 1.0 + wind * 1.1, r.waist_y + 2.6)],
                   [1.5, 1.5, 1.3]), shade(GD_SCARF, 0.5), sh=None, lw=0.8)
    cel(draw, band, GD_SCARF, sh=(1.0, 0.8), lw=0.8)
    cel(draw, Ell(kx, y + 1.5, 1.8, 1.6), GD_SCARF, sh=(0.4, 0.4), lw=0.7)


def draw_gravedigger(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.12, main=0)       # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    t = p.t
    walk = p.kind == "walk"
    s = _hold_side(r)                                           # the shovel's side
    f = -s                                                      # the lantern's
    if p.ready:
        _gd_bend(r, 1.4, 1.2)                                   # bent to the dig
    elif p.strike:
        _gd_bend(r, -1.0)                                       # and heaved up out of it
    wave = [0.0, 1.0, 0.0, -1.0][frame] if walk else (0.0, 0.55, 1.0)[t]
    hx, hy, rx, ry, sy = r.hx, r.head_cy, r.head_rx, r.head_ry, r.sh_y

    def steady(fn, *args, **kw):
        ph = r.ph
        r.ph = ph * 0.25
        try:
            return fn(*args, **kw)
        finally:
            r.ph = ph

    # The shovel. It rides on his shoulder, blade up behind the hat (it stood in front of him,
    # and in profile its shaft ran up the middle of his face). To strike he chokes up on it,
    # drives the blade into the ground beside him, and heaves it up and across: ahead of him in
    # profile, to his other side head-on, and beyond him from behind, the blade out past that side.
    arc, beyond, clods = None, False, ()
    if p.ready:
        if d:
            grip, ang, ahead, behind = (cx + d * 6.5, r.hip_y - 3.5), 90 - d * 28, 5.0, 9.0
        else:
            grip, ang, ahead, behind = (cx + s * (r.sh_w + 3.6), r.hip_y - 3.0), 90 - s * 22, 4.0, 9.0
    elif p.strike:
        if d:
            grip, ang, ahead, behind = (cx + d * 8.0, sy + 6.6), (-3 if d > 0 else 183), 4.4, 9.0
            arc = (cx + d * 6.0, sy + 7.0, 15.5, 1.0) + ((80, -2) if d > 0 else (100, 182))
            clods = ((cx + d * 20.0, sy - 2.6, 1.5), (cx + d * 23.2, sy + 0.6, 1.2), (cx + d * 17.4, sy - 5.6, 1.1))
        else:
            grip, ang, ahead, behind = (cx + f * 2.5, sy + 6.5), (194 if s > 0 else -14), 4.6, 9.0
            beyond = r.back
            if beyond:
                arc = (cx, sy + 3.0, 17.5, 0.9) + ((130, 372) if s < 0 else (50, -192))
            else:
                arc = (cx, sy + 3.0, 17.5, 0.9) + ((50, 172) if s > 0 else (130, 8))
            clods = ((cx + f * 20.5, sy - 4.0, 1.5), (cx + f * 17.0, sy - 8.0, 1.2), (cx + f * 23.0, sy + 0.5, 1.1))
    else:
        grip = steady(hand_at, r, s, reach=0.6 if not d else 0.5)
        socket = (cx - d * 15.0, hy - 6.0) if d else (cx + s * 13.4, hy - 7.0)
        ang = math.degrees(math.atan2(socket[1] - grip[1], socket[0] - grip[0]))
        ahead, behind = math.hypot(socket[0] - grip[0], socket[1] - grip[1]), 3.6

    def shovel():
        if arc:
            slash(draw, arc[0], arc[1], arc[2], arc[4], arc[5], GD_ARC, width=4.2, squash=arc[3], rim=GD_ARC_RIM)
        _gd_shovel(draw, grip, ang, ahead, behind)

    # the lantern, in his other hand: held up to see by as he digs, swung back as he heaves
    if p.ready:
        lamp_hand = (cx + d * 9.5, sy + 5.0) if d else (cx + f * (r.sh_w + 4.6), r.hip_y - 5.0)
    elif p.strike:
        lamp_hand = (cx + d * 5.0, r.hip_y - 1.0) if d else (cx + f * (r.sh_w + 3.2), r.hip_y - 0.5)
    else:
        lamp_hand = steady(hand_at, r, f, **(dict(reach=0.5, out=4.0) if d else {}))
    if p.strike:
        swing = -d * 2.2 if d else f * 1.8
    elif p.ready:
        swing = 0.0
    else:
        swing = (-d if d else 1) * wave * (0.8 if walk else 1.1)
    lit_up = (0.0, 0.5, 1.0)[t] if p.idle else (1.0 if p.ready else 0.0)

    def arm(side, far=False):
        to = grip if side == s else lamp_hand
        rig_arm_to(r, draw, side, to[0], to[1], shade(GD_COAT, 0.6) if far else GD_COAT, hand=False)

    def hand(side, far=False):
        to = grip if side == s else lamp_hand
        cel(draw, Ell(to[0], to[1], 2.2, 2.2), shade(GD_GLOVE, 0.5) if far else GD_GLOVE, sh=(0.6, 0.6))

    if beyond:
        shovel()
        arm(s)                                                  # across his front: behind him, from here
    if d:
        _gd_marker(r, draw)
        rig_arm_to(r, draw, -d, lamp_hand[0], lamp_hand[1], shade(GD_COAT, 0.6), hand=False)
    rig_legs(r, draw, (86, 80, 90), (70, 54, 44))
    coat = rig_robe(r, draw, GD_COAT, flare=2.6, hem=r.base_y - 7.0, split=True)
    if not r.back:
        px, py = cx - 5.4 + d * 1.6, r.hip_y + 0.8
        cel(draw, RRect(px, py, px + 3.4, py + 3.4, 0.6), GD_PATCH, sh=None, lw=0.7)
        stroke(draw, [(px + 0.5, py + 0.5), (px + 2.9, py + 2.9)], 0.4, shade(GD_PATCH, 1.6))
    rig_belt(r, draw, (80, 60, 44), buckle=(226, 190, 110))
    if r.back:
        _gd_marker(r, draw)
    if d:
        _gd_lantern(draw, lamp_hand[0], lamp_hand[1], swing, lit_up)
        hand(-d, far=True)
        arm(d)
    else:
        arm(f)
        if not beyond:
            arm(s)
        _gd_lantern(draw, lamp_hand[0], lamp_hand[1], swing, lit_up)
        hand(f)
    _gd_scarf(r, draw, f, r.wind)
    if not r.back:
        shovel()
        hand(s)
    # the head: a stubbled jaw, a grey moustache, hair only where the hat leaves it
    head_skull(r, draw, GD_SKIN, ears=not d)
    skull_clip = Ell(hx, hy, rx - 0.5, ry - 0.5)
    hair_line = ink(GD_HAIR)
    if not r.back:
        clipped(draw, skull_clip, lambda l: Ell(hx + d * 3.0, hy + 10.4, rx * 0.9, 5.6).draw(l, fill=mix(GD_SKIN, (146, 132, 128), 0.34)))
        head_face(r, draw, GD_SKIN, iris=(80, 90, 70), mood="sharp" if p.acting else "calm", mouth=None, blush=False,
                  brows=True, brow_color=(104, 96, 94), tilt=0.5 if p.acting else 0.0)
        _, _, _, mx, my = face_anchor(r)
        if p.strike:
            ms_mouth(draw, mx + d * 0.4, my + 1.5, "open", GD_SKIN, 1.1)
        if d:
            blob(draw, [Ell(mx - d * 0.2, my - 0.5, 2.6, 1.5), Limb([(mx - d * 0.8, my - 0.2), (mx - d * 2.6, my + 2.2)], [1.2, 0.7])],
                 GD_STACHE, sh=(0.5, 0.5), lw=0.7)
        else:
            blob(draw, [Ell(mx - 2.2, my - 0.5, 2.5, 1.5), Ell(mx + 2.2, my - 0.5, 2.5, 1.5),
                        Limb([(mx - 3.4, my - 0.2), (mx - 5.0, my + 2.2)], [1.2, 0.7]),
                        Limb([(mx + 3.4, my - 0.2), (mx + 5.0, my + 2.2)], [1.2, 0.7])], GD_STACHE, sh=(0.5, 0.5), lw=0.7)

    def hair(l):
        if r.back:
            Poly([(hx - rx - 1.0, hy - 8.0), (hx + rx + 1.0, hy - 8.0), (hx + rx + 1.0, hy + 5.0)] +
                 bez((hx + rx - 2.0, hy + 8.2), (hx, hy + 11.4), (hx - rx + 2.0, hy + 8.2), 6) +
                 [(hx - rx - 1.0, hy + 5.0)]).draw(l, fill=GD_HAIR)
            Poly([(hx + 2.0, hy - 8.0), (hx + rx + 1.0, hy - 8.0), (hx + rx + 1.0, hy + 9.0), (hx + 6.0, hy + 10.0)]).draw(
                l, fill=shade(GD_HAIR))
        elif d:
            # the back of his head, and a sideburn down in front of where his ear would be (the
            # line of it ran straight from his crown to his nape: a grey sail over half his face)
            edge = [(hx - d * 3.4, hy - 8.0), (hx - d * 3.0, hy + 1.6), (hx - d * 1.8, hy + 5.6), (hx - d * 3.6, hy + 6.4),
                    (hx - d * 4.8, hy + 3.6), (hx - d * 6.0, hy + 9.0)]
            Poly(edge + [(hx - d * (rx + 1.0), hy + 8.0), (hx - d * (rx + 1.0), hy - 8.0)]).draw(l, fill=GD_HAIR)
            stroke(l, edge, 0.7, hair_line)
        else:
            for s2 in (-1, 1):
                Poly([(hx + s2 * (rx - 3.6), hy - 8.0), (hx + s2 * (rx + 1.0), hy - 8.0), (hx + s2 * (rx + 1.0), hy + 2.6),
                      (hx + s2 * (rx - 2.0), hy + 1.6), (hx + s2 * (rx - 2.8), hy - 2.0)]).draw(l, fill=GD_HAIR)
                stroke(l, [(hx + s2 * (rx - 3.6), hy - 8.0), (hx + s2 * (rx - 2.8), hy - 2.0), (hx + s2 * (rx - 2.0), hy + 1.6),
                           (hx + s2 * (rx + 1.0), hy + 2.6)], 0.7, hair_line)

    clipped(draw, skull_clip, hair)
    if r.back:
        _gd_scarf(r, draw, f, r.wind)                           # over his nape
    # a battered wide hat with a bent brim, a patch stitched on its crown
    cx0 = hx - d * 0.8
    brim = Poly(arc_pts(cx0 + d * 1.0, hy - 6.2, 15.2 if not d else 13.8, 3.9, 0, 360)[:-1])
    cel(draw, brim, GD_HAT, sh=(0.0, 1.2))
    crown = Poly([(cx0 - 7.4, hy - 6.2), (cx0 - 6.8, hy - 13.4), (cx0 - 2.0, hy - 15.0), (cx0 + 1.0, hy - 13.4),
                  (cx0 + 5.4, hy - 14.6), (cx0 + 7.2, hy - 13.0), (cx0 + 7.4, hy - 6.2)])
    cel(draw, crown, GD_HAT, sh=(1.4, 0.6))
    cel(draw, Poly([(cx0 - 7.4, hy - 6.2), (cx0 + 7.4, hy - 6.2), (cx0 + 7.3, hy - 8.4), (cx0 - 7.3, hy - 8.4)]),
        (124, 84, 62), sh=None, lw=0.7)
    if not r.back:
        qx, qy = cx0 + (2.6 if not d else d * 1.6), hy - 12.4
        cel(draw, Poly([(qx - 1.7, qy - 1.2), (qx + 1.6, qy - 1.6), (qx + 1.9, qy + 1.5), (qx - 1.5, qy + 1.8)]), GD_PATCH,
            sh=None, lw=0.6)
    if r.back and not beyond:
        shovel()
        hand(s)
    for (x, y, k) in clods:
        cel(draw, Poly([(x - k, y - k * 0.5), (x - k * 0.2, y - k), (x + k, y - k * 0.3), (x + k * 0.7, y + k * 0.8), (x - k * 0.6, y + k)]),
            GD_EARTH, sh=(0.3, 0.3), lw=0.7)


# ===================================================================
# DULLAHAN (36) -- a headless knight carrying its head
#
# The headless rider, on foot, in a fantasy MMO's plate: big shoulder plates
# rimmed in tarnished silver, a gorget standing empty with a column of green
# ghost-fire jetting out of it where his neck was (a flame the size and shape
# of a head made him a knight with a head of fire, and not headless), a torn
# cloak with a horseshoe on its back, a rider's sabre with the curse's crimson
# along its edge, and the thing nobody else has: his own head, carried. It is
# a head and not a helmet: a dead man's pale face in an open helm, two green
# eyes that look about and a grin full of teeth.
# The head lives. Standing, its eyes wander and its jaw works, the plume
# stirs, and the fire in his collar wavers. To attack he lifts it high to see
# (a Dullahan holds his head up to see far), its eyes narrowed, and draws the
# sabre back ("ready"); then cuts down across with a step, the head thrust
# out screaming, the sabre's cut hanging in the air in the game's crimson
# ("strike").
# ===================================================================

DUL_ARMOR = (72, 70, 94)
DUL_PLATE = (98, 94, 130)      # the lit planes: pauldrons, gauntlets, greaves, the collar's rim
DUL_HELM = (114, 112, 152)     # the head it carries: lighter than anything it is carried against
DUL_CAPE = (104, 40, 120)
DUL_PLUME = (164, 70, 184)
DUL_GLOW = (150, 255, 120)
DUL_FIRE = ((38, 132, 60), (150, 255, 120), (236, 255, 220))
DUL_SABRE = (196, 192, 220)    # the sabre's steel: pale, the curse's colour along its edge
DUL_TRIM = (196, 200, 230)     # tarnished silver: the rims of his plates, the helm's edge, the horseshoe on his cloak
DUL_FACE = (206, 218, 198)     # the head's dead skin: the palest thing he has, in the dark of its helm
DUL_CURSE = (238, 62, 92)      # the cursed edge: the crimson the game draws his blades in
DUL_ARC = (255, 142, 160)      # its cut through the air, in a rim deep enough for snow
DUL_ARC_RIM = (150, 22, 60)

from sprite_base import shoe  # noqa: E402  (see the note under the Revenant's constants)


def _dul_legs(r, draw):
    """Dark thighs over tall plate greaves: a rider's legs, and a stride that can be seen
    (dark legs on a dark body were one lump in the engine's grade)."""
    for side in ((-r.d, r.d) if r.d else (-1, 1)):
        (hx0, hy0), (fx, fy) = r.hip(side), r.foot(side)
        near = r.near(side)
        w0 = 2.6 * 1.08 * min(r.build, 1.25)
        cel(draw, Limb([(hx0, hy0), (fx, fy - 1.2)], [w0, w0 * 0.86]), DUL_ARMOR if near else shade(DUL_ARMOR, 0.6),
            sh=(0.9, 0.0))
        kx, ky = hx0 + (fx - hx0) * 0.44, hy0 + (fy - hy0) * 0.44
        cel(draw, Limb([(kx, ky), (fx, fy - 1.2)], [w0, w0 * 0.88]), DUL_PLATE if near else shade(DUL_PLATE, 0.6),
            sh=(0.9, 0.0))
        if near:
            Ell(kx, ky + 0.2, 1.5, 1.2).draw(draw, fill=DUL_TRIM)
        shoe(r, draw, fx, fy, shade(DUL_PLATE, 1.2), near)


def _dul_fire(draw, x, y, h, lean, flick):
    """The ghost-fire out of his empty collar: three tongues of it, a tall one and two that lick
    up beside it, each bending its own way: slimmer than a head and nothing like one. `lean`
    blows the tops over, `flick` bends them the other way half way up. (One straight column of
    it was a green spike standing on his shoulders.)"""
    def tongue(x0, w, hh, turn):
        f = flick * turn
        return Limb([(x0, y + 1.0), (x0 + lean * 0.2 + f * 1.5 + turn * 0.5, y - hh * 0.34),
                     (x0 + lean * 0.55 - f * 1.3 + turn * 1.3, y - hh * 0.7), (x0 + lean + f * 2.2 + turn * 0.4, y - hh)],
                    [w, w * 1.08, w * 0.6, 0.35])

    def fire(k, hk):
        return [tongue(x - 0.4, 5.3 * k, h * hk, 1.0), tongue(x - 3.4, 3.4 * k, h * 0.62 * hk, -1.5),
                tongue(x + 3.4, 3.2 * k, h * 0.48 * hk, 1.7)]

    glow(draw, x, y - 4.0, 8.0, DUL_GLOW, 0.5)
    blob(draw, fire(1.0, 1.0), DUL_FIRE[0], sh=None, lw=0.9)
    blob(draw, fire(0.7, 0.82), DUL_FIRE[1], sh=None, line=False)
    blob(draw, [tongue(x - 0.4, 2.3, h * 0.56, 1.0), tongue(x - 3.2, 1.1, h * 0.3, -1.5)], DUL_FIRE[2], sh=None, line=False)


def _dul_helm(draw, x, y, face, back, fall, wave, jaw=0.0, look=0.0, glare=0.0, squint=0.0):
    """The head: his own, alive in its way. An open-faced helm rimmed in silver, a plume that
    falls to `fall` (-1/+1), and in it a dead man's pale face: two green eyes that look where
    `look` says (-1 to 1 across the screen), narrowed by `squint` and blazing with `glare`, and
    a grin of teeth whose jaw drops `jaw` units. `face` is where it looks: 0 at the camera,
    -1/+1 along the walk.

    It was a ball in the armour's own colour with a tuft standing straight up off it: a
    cartoon bomb and its fuse. Then a shut helm with two lights in a slit: a helmet he was
    carrying, and no head at all."""
    shape = Poly(arc_pts(x, y - 0.4, 8.2, 7.8, 180, 360, 22) +
                 [(x + 8.6, y + 4.6), (x + 7.4, y + 7.0), (x - 7.4, y + 7.0), (x - 8.6, y + 4.6)])
    regions = []
    if back:
        regions = [(RRect(x - 0.9, y - 9.0, x + 0.9, y + 3.2, 0.6), lit(DUL_HELM, 0.8)),
                   (Poly([(x - 9.0, y + 3.4), (x + 9.0, y + 3.4), (x + 9.0, y + 8.0), (x - 9.0, y + 8.0)]),
                    shade(DUL_HELM, 0.7))]
    cel(draw, shape, DUL_HELM, sh=(1.4, 1.2), hi=(0.7, 0.7), regions=regions)
    if not back:
        if face:
            hole = Poly([(x + face * 0.8, y - 1.6), (x + face * 2.4, y - 3.0), (x + face * 9.4, y - 3.0), (x + face * 9.4, y + 8.0),
                         (x + face * 1.6, y + 8.0), (x + face * 0.6, y + 4.0)])
            skin = Ell(x + face * 5.4, y + 2.4 + jaw * 0.25, 4.6, 5.0 + jaw * 0.25)
            eyes = ((x + face * 4.4, 1.0), (x + face * 7.7, 0.5))
            mx, mw = x + face * 6.0, 2.3
        else:
            hole = RRect(x - 5.8, y - 2.8, x + 5.8, y + 8.0, 2.4)
            skin = Ell(x, y + 2.4 + jaw * 0.25, 5.2, 4.9 + jaw * 0.25)
            eyes = ((x - 2.6, 1.0), (x + 2.6, 1.0))
            mx, mw = x, 3.2
        ey = y + 0.9

        def inside(l):
            hole.draw(l, fill=VOID)
            cel(l, skin, DUL_FACE, sh=(0.8, 0.6), lw=0.7)
            for (ex, w) in eyes:
                Ell(ex, ey, 2.0 * w, 2.1).draw(l, fill=VOID)
                if glare:
                    glow(l, ex, ey, 3.6, DUL_GLOW, 0.5 + 0.6 * glare)
            # the grin: teeth, bared; and the dark behind them when the jaw drops
            my = y + 4.4
            if jaw > 0.3:
                RRect(mx - mw, my - 0.2, mx + mw, my + 1.0 + jaw, 1.0).draw(l, fill=VOID)
            RRect(mx - mw, my - 0.7, mx + mw, my + 0.7, 0.5).draw(l, fill=(250, 250, 240))
            for i in range(-1, 2):
                stroke(l, [(mx + i * mw * 0.5, my - 0.7), (mx + i * mw * 0.5, my + 0.7)], 0.4, shade(DUL_FACE, 1.6))
            if jaw > 0.3:
                RRect(mx - mw * 0.8, my + 0.4 + jaw, mx + mw * 0.8, my + 1.3 + jaw, 0.4).draw(l, fill=(250, 250, 240))

        clipped(draw, shape, inside)
        for (ex, w) in eyes:
            g = 1.0 + 0.2 * glare
            px = ex + look * 0.55 * w
            Ell(px, ey + 0.1, 1.45 * w * g, 1.6 * g * (1.0 - 0.45 * squint)).draw(draw, fill=DUL_GLOW)
            Ell(px - 0.35 * w, ey - 0.3, 0.55 * w, 0.5).draw(draw, fill=(240, 255, 226))
        # the helm's rim round its face, in the silver
        clipped(draw, shape, lambda l: hole.draw(l, fill=None, outline=DUL_TRIM, width=1.0))
        shape.draw(draw, fill=None, outline=ink(DUL_HELM), width=1.0)
    cel(draw, Limb([(x - fall * 0.6, y - 7.4), (x + fall * 2.6, y - 10.4 - abs(wave) * 0.4),
                    (x + fall * 6.6, y - 8.0 + wave * 0.5), (x + fall * 8.4, y - 2.8 + wave)], [1.5, 2.3, 2.0, 0.5]),
        DUL_PLUME, sh=(0.6, 0.6))


def _dul_sabre(draw, hand, ang, flip, k=1.0, hot=0.0):
    """A rider's sabre, the curse's crimson down its edge (`hot`, 0 to 1, lights the whole blade
    with it, in the cut)."""
    ln = 13.0 * k
    blade(draw, hand[0], hand[1], ang, length=ln, width=1.9, color=DUL_SABRE, hilt=DUL_TRIM, grip=(54, 46, 66), guard=2.8,
          curve=1.2, flip=flip)
    edge = [(1.4 + (ln - 1.6) * i / 6.0, 1.2 * (i / 6.0) ** 2 * ln * 0.12 + 0.9 * (1.0 - 0.3 * i / 6.0)) for i in range(7)]
    stroke(draw, xform(edge[1:], hand[0], hand[1], ang, 1.0, flip), 0.65, DUL_CURSE)
    if hot:
        tip = xform([(ln + 2.0, 1.2 * ln * 0.12)], hand[0], hand[1], ang, 1.0, flip)[0]
        root = xform([(1.5, 0.0)], hand[0], hand[1], ang, 1.0, flip)[0]
        shine(draw, Limb([root, tip], [2.0, 0.4]), DUL_CURSE, 0.4 * hot)


def draw_dullahan(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.2, main=0)        # he places his own arms
    p, d, cx, sy = r.pose, r.d, r.cx, r.sh_y
    t = p.t
    walk = p.kind == "walk"
    # head-on its head rides in the crook of one arm and the sabre hangs from the other hand;
    # in profile the sabre is in the near hand and the head is held out ahead on the far arm
    hs = (-1 if not r.back else 1) if not d else -d             # the arm that carries the head
    ss = -hs                                                    # the sabre's
    wave = [0.0, 1.0, 0.0, -1.0][frame] if walk else (0.0, 0.5, 0.9)[t]

    def with_ph(k, fn, *args, **kw):
        ph = r.ph
        r.ph = k
        try:
            return fn(*args, **kw)
        finally:
            r.ph = ph

    def steady(fn, *args, **kw):
        return with_ph(r.ph * 0.25, fn, *args, **kw)

    # where the head is, and the hand under it: at his hip as he stands and walks, and held up
    # high to see as he fights, thrust out at whoever he cuts at
    b = r.breath
    if p.acting:
        out = 1.6 if p.strike else 0.0
        if d:
            hc = (cx + d * (12.4 + out), sy - 9.4 + out * 0.9)
            hd = (hc[0] - d * 3.0, hc[1] + 7.6)
        else:
            hc = (cx + hs * (13.6 + out * 0.4), sy - 8.6 - out * 0.6)
            hd = (hc[0] - hs * 2.2, hc[1] + 7.6)
    elif d:
        hc = (cx + d * 14.6, r.hip_y - 4.8 - b * 0.6)
        hd = (hc[0] - d * 5.0, hc[1] + 6.4)
    else:
        hc = (cx + hs * 13.0, r.hip_y - 5.4 - b * 0.6)
        hd = (hc[0] - hs * 4.2, hc[1] + 6.4)

    # the sabre: point down and out head-on, and trailing behind in profile, clear of the head;
    # drawn back over the shoulder (low at the hip, from behind), and cut down across
    k, arc, beyond = 1.0, None, False
    if p.ready:
        if d:
            hand, ang = (cx - d * 8.4, sy - 2.2), -90 - d * 32
        elif r.back:
            hand, ang = (cx + ss * (r.sh_w + 4.8), r.hip_y - 2.2), -90 + ss * 26
        else:
            hand, ang = (cx + ss * (r.sh_w + 5.8), sy - 4.4), -90 + ss * 18
    elif p.strike:
        if d:
            hand, ang = (cx + d * 8.6, sy + 5.4), (14 if d > 0 else 166)
            arc = (cx + d * 5.0, sy + 4.0, 16.5) + ((300, 392) if d > 0 else (240, 148))
        elif r.back:
            hand, ang, beyond = (cx + hs * 1.5, sy + 6.0), (198 if ss > 0 else -18), True
            arc = (cx, sy + 2.0, 18.0) + ((350, 198) if ss > 0 else (190, 342))
        else:
            hand, ang, k = (cx + ss * 1.8, r.waist_y + 1.2), 90 + ss * 40, 0.86
            arc = (cx + ss * 3.0, sy + 2.5, 16.5) + ((-52, 118) if ss > 0 else (232, 62))
    else:
        hand = steady(hand_at, r, ss)
        ang = 90 - ss * 30 if not d else 90 + d * 40

    def sabre():
        if arc:
            slash(draw, arc[0], arc[1], arc[2], arc[3], arc[4], DUL_ARC, width=4.4, rim=DUL_ARC_RIM)
        _dul_sabre(draw, hand, ang, -ss if not d else d, k, hot=1.0 if p.strike else 0.0)

    def arm(side):
        to = hand if side == ss else hd
        rig_arm_to(r, draw, side, to[0], to[1], DUL_ARMOR if r.near(side) else shade(DUL_ARMOR, 0.6), hand=False,
                   stretch=1.3 if side == ss else 1.8)

    cape_ph = r.ph if not p.idle else 0.3 * t
    if beyond:
        sabre()
        arm(ss)                                                 # across his front: behind him, from here
    with_ph(cape_ph, _torn_cape, r, draw, DUL_CAPE, layer="under")
    if d:
        arm(-d)                                                 # the far arm, out ahead and under the head it carries
    _dul_legs(r, draw)
    rig_torso(r, draw, DUL_ARMOR)
    if not r.back:
        tx = cx + d * 2 + r.lean * 0.6
        cel(draw, Poly([(tx - 2.8, sy + 0.6), (tx + 2.8, sy + 0.6), (tx, r.waist_y + 0.4)]), DUL_PLUME, sh=None)
    rig_belt(r, draw, shade(DUL_ARMOR, 1.4), buckle=DUL_GLOW)
    for side in _sides(r):
        if not (beyond and side == ss):
            arm(side)
    with_ph(cape_ph, _torn_cape, r, draw, DUL_CAPE, layer="over")
    if r.back:
        # a horseshoe on his cloak, in the silver: he was a rider
        ux, uy = cx + cape_ph * 0.5, sy + 6.6
        stroke(draw, arc_pts(ux, uy, 3.3, 3.9, 148, 392, 14), 1.7, DUL_TRIM)
        for a in (200, 250, 290, 340):
            Ell(ux + 3.3 * math.cos(math.radians(a)), uy + 3.9 * math.sin(math.radians(a)), 0.45, 0.45).draw(
                draw, fill=shade(DUL_CAPE, 1.2))
    for side in _sides(r):
        pauldron(r, draw, side, DUL_PLATE, trim=DUL_TRIM, size=1.06, out=1.6 if not d else None, drop=0.5 if not d else None)
    # the gorget, standing empty, and the fire out of it: it wavers as he stands, streams back as
    # he walks, stands tall as he lifts the head and is blown flat behind the cut
    gx, gy = cx + d * 0.6 + r.lean * 0.8, sy - 2.6
    gw = 6.4 if not d else 5.0
    cel(draw, Poly(arc_pts(gx, gy - 1.6, gw, 2.3, 180, 360, 12) + arc_pts(gx, gy + 0.4, gw, 2.3, 0, 180, 12)), shade(DUL_ARMOR, 0.6),
        sh=None)
    Ell(gx, gy - 1.6, gw - 1.0, 1.5).draw(draw, fill=VOID)
    fh = 24.0 + (0.0, 1.0, 2.0)[t] + (2.0 if p.ready else (-4.0 if p.strike else 0.0)) + (frame % 2) * 1.2
    fl = -d * (3.0 if walk else 1.0) + (-d * 5.0 - (0 if d else ss * 4.0) if p.strike else 0.0)
    _dul_fire(draw, gx, gy - 1.0, fh, fl, (0.7, 1.0, 0.7, -1.0)[frame] if walk else (0.7, -0.5, 1.0)[t])
    front = Poly(arc_pts(gx, gy + 0.4, gw, 2.3, 0, 180, 12) + arc_pts(gx, gy - 1.6, gw, 2.3, 180, 0, 12))
    cel(draw, front, DUL_PLATE, sh=None)
    clipped(draw, front, lambda l: stroke(l, arc_pts(gx, gy - 1.5, gw, 2.3, 0, 180, 12), 1.1, DUL_TRIM))
    front.draw(draw, fill=None, outline=ink(DUL_PLATE), width=1.0)
    if not beyond:
        sabre()
        cel(draw, Ell(hand[0], hand[1], 2.2, 2.2), DUL_PLATE, sh=(0.6, 0.6))
    # the head: its eyes wander and its jaw works as he stands; it glares as he lifts it, and screams
    if p.strike:
        jaw, look, glare, squint = 2.4, (d if d else 0.0), 1.0, 0.0
    elif p.ready:
        jaw, look, glare, squint = 0.0, (d if d else -hs * 0.6), 0.5, 1.0
    elif p.idle:
        jaw, look, glare, squint = (0.0, 0.7, 1.4)[t], (0.0, -hs * 0.7, -hs * 1.0)[t] if not d else (0.0, -d * 0.5, d * 0.8)[t], 0.0, 0.0
    else:
        jaw, look, glare, squint = (0.8 if frame % 2 else 0.0), 0.0, 0.0, 0.0
    _dul_helm(draw, hc[0], hc[1], d, r.back, hs if not d else -d, wave, jaw, look, glare, squint)
    # the hand under it
    cel(draw, Ell(hd[0], hd[1], 2.4, 2.1), DUL_PLATE if (not d) else shade(DUL_PLATE, 0.5), sh=(0.6, 0.6))


# ===================================================================
# PHANTOM (37) -- a white half mask and its plumes, a half cape, a rapier
#
# The ghost of a duellist, masked for a ball that ended long ago, in a
# fantasy MMO's dress for a rogue who fences: the white half mask over the
# left of his face (a point of cold light for its eye) with a spray of pale
# plumes at its temple and its ribbon tied behind his head, a midnight half
# cape off his left shoulder whose pale lining shows behind him, a slate
# doublet with a white jabot, tall boots with turned-down tops, and a rapier
# with a cup guard. He is the one ghost of this file that stands on two feet:
# the Wraith, the Shade and the Banshee drift on a tail, and he lunges.
# Standing, he is on guard: the point of the rapier lifts with his breath and
# a glint runs up it, the plumes and the cape's torn hem stir, the mask's eye
# swells. To attack he salutes, the blade upright and the cape thrown wide
# (in profile he coils, the hilt drawn back to his hip and his rear hand up
# behind him: "ready"), then lunges, and the ghost of the blade leaves its
# point: his ghost-blade, as the game then flies it ("strike").
# ===================================================================

from sprite_base import flare, gout  # noqa: E402  (this block's own, and the three after it: the file's import list is shared)

PH_CLOAK = (40, 48, 100)       # the cape's outside, and the mantle on his shoulder: midnight
PH_LINING = (128, 160, 244)    # its inside, which is what shows of it from in front
PH_DOUBLET = (102, 122, 190)    # the doublet: a slate blue between the two
PH_SHIRT = (212, 224, 250)      # his sleeves: a fencer's shirt, pale so that the sword arm is seen against the cape
PH_BREECH = (64, 78, 142)
PH_BOOT = (34, 38, 78)
PH_CUFF = (172, 188, 230)      # the boots' turned-down tops, and the gauntlets' cuffs
PH_GHOST = (178, 204, 242)     # a ghost's blue, deep enough for the white mask to stand off it
PH_MASK = (250, 250, 252)
PH_GLOVE = (238, 243, 252)
PH_GLOW = (120, 200, 255)
PH_HAIR = (36, 42, 80)
PH_SILVER = (214, 222, 240)    # his trim: the cape's edge, the brooch, the rapier's pommel and quillons
PH_GUARD = (128, 146, 204)     # the rapier's cup: darker than the glove that is in it
PH_BLADE = (234, 240, 252)
PH_LINE = (84, 100, 168)       # what is white on him is lined in this, not in the kit's slate
PH_PLUME_SH = (176, 198, 240)
PH_LANCE = ((92, 146, 255), (170, 214, 255), (246, 251, 255))   # the ghost-blade's light
# the kit's "swept" fringe, turned to fall over the bare side of the face: the long locks lay on
# the mask and hid it
PH_STYLE = dict(HAIR_STYLES["swept"], fringe=((0.8, 2.2), (0.4, 3.0), (-0.02, 4.4), (-0.42, 5.2), (-0.84, 4.4)),
                sweep=-2.0)


def _ph_rapier(draw, x, y, ang, length=17.5, glint=None):
    """The rapier gripped at (x, y): a cup guard over the fist and its quillons, a needle of a
    blade. `glint` (0 to 1) puts a twinkle that far up it."""
    def at(pts):
        return xform(pts, x, y, ang)

    cel(draw, Limb(at([(-2.8, 0.0), (0.4, 0.0)]), [0.8, 0.8]), (58, 64, 110), sh=None, lw=0.6)
    px, py = at([(-3.3, 0.0)])[0]
    cel(draw, Ell(px, py, 1.15, 1.15), PH_SILVER, sh=None, lw=0.6, line_color=PH_LINE)
    cel(draw, Poly(at([(2.4, -1.05), (length, -0.42), (length + 1.5, 0.0), (length, 0.42), (2.4, 1.05)])), PH_BLADE, sh=None,
        lw=0.5, line_color=PH_LINE)
    cel(draw, Limb(at([(1.6, -3.4), (1.6, 3.4)]), [0.55, 0.55]), PH_SILVER, sh=None, lw=0.5, line_color=PH_LINE)
    cel(draw, Poly(at(arc_pts(1.0, 0.0, 2.5, 2.9, -90, 90, 8))), PH_GUARD, sh=(0.5, 0.5), lw=0.7)
    if glint is not None:
        g = at([(3.6 + (length - 4.6) * glint, 0.0)])[0]
        sparkle(draw, g[0], g[1], 2.4, (255, 255, 255))


def _ph_ghost(draw, x, y, ang, k=1.0):
    """The ghost-blade his lunge throws, its point at (x, y) and flying along `ang`: a slender
    dagger of light, the afterimages of itself strung out behind it and fading."""
    def dagger(back, grow=0.0):
        g = grow
        return Poly(xform([(-6.6 - back - g, -0.5 - g), (-5.2 - back, -1.5 - g), (-1.8 - back, -1.15 - g), (g * 1.6 - back, 0.0),
                           (-1.8 - back, 1.15 + g), (-5.2 - back, 1.5 + g), (-6.6 - back - g, 0.5 + g)], x, y, ang, k))

    layer = draw.sub()
    for back, a in ((5.2, 84), (2.7, 138)):
        dagger(back).draw(layer, fill=PH_LANCE[0] + (a,))
    dagger(0.0, 0.7).draw(layer, fill=(52, 92, 214, 225))
    dagger(0.0).draw(layer, fill=PH_LANCE[2] + (255,))
    draw.merge(layer)
    stroke(draw, xform([(-5.0, 0.6), (-1.8, 0.5)], x, y, ang, k), 0.5, PH_LANCE[1])


def _ph_plume(draw, x, y, k, sway, far=False, size=1.0):
    """The plume at the mask's temple, rooted at (x, y): up, over toward `k` and drooping at its
    tip, fat along its arch and notched along its outer edge. (Two straight ones standing up were
    a rabbit's ears.)"""
    z = size
    top = (x + k * 6.6 * z + sway * 0.7, y - 10.2 * z)
    tip = (x + k * 11.6 * z + sway * 1.6, y - 2.6 * z)
    path = bez((x, y), (x + k * 0.6 * z, y - 10.6 * z), top, 5) + bez(top, (x + k * 12.6 * z + sway * 1.2, y - 9.8 * z), tip, 5)[1:]
    n = len(path) - 1
    widths = [(0.5 + 2.5 * math.sin(math.pi * min(1.0, (i / float(n)) * 1.08) ** 0.75)) * z for i in range(n + 1)]
    col, tone = (PH_MASK, PH_PLUME_SH) if not far else (PH_PLUME_SH, PH_LINING)
    cel(draw, Limb(path, widths), col, sh=(0.8, 0.5), tone=tone, line_color=PH_LINE, lw=0.7)
    stroke(draw, path[1:-1], 0.45, tone if not far else PH_LINE)
    for i in (5, 7):                     # the barbs part along its outer edge
        (px, py), w = path[i], widths[i]
        stroke(draw, [(px + k * w * 0.2, py - w * 0.2), (px + k * w * 0.95, py - w * 0.75)], 0.5, PH_LINE)


def _ph_bow(draw, x, y, k, sway):
    """The mask's ribbon, tied behind his head: a knot, its two loops, and its two ends hanging.
    In profile (`k`: which way is behind him) only the knot and the ends, down the back of his
    neck: a loop standing out from the head there was an ear."""
    for (dx, ln) in ((-0.9, 7.4), (1.1, 5.6)):
        cel(draw, Limb([(x + dx * 0.4, y + 0.6), (x + dx * (1.6 if not k else 0.5) + k * 1.3 + sway * 0.5, y + ln * 0.55),
                        (x + dx * (2.2 if not k else 0.8) + k * 3.2 + sway * 1.1, y + ln)], [1.0, 1.05, 0.85]), PH_MASK,
            sh=(0.4, 0.3), tone=PH_PLUME_SH, line_color=PH_LINE, lw=0.6)
    if not k:
        for side in (-1, 1):
            cel(draw, Poly([(x, y), (x + side * 3.4, y - 2.0), (x + side * 3.9, y + 1.3)]), PH_MASK, sh=(0.4, 0.4),
                tone=PH_PLUME_SH, line_color=PH_LINE, lw=0.6)
    cel(draw, Ell(x, y, 1.1, 1.1), PH_MASK, sh=None, line_color=PH_LINE, lw=0.6)


def _ph_sigil(draw, x, y, k=1.0):
    """His device, in silver on the back of the cape: the half mask, its eye alight."""
    pts = [(-2.6, -3.9), (2.2, -4.3), (3.4, -1.4), (3.0, 1.6), (1.2, 4.2), (-0.8, 3.0), (-2.2, 0.4)]
    Poly([(x + u * k, y + v * k) for (u, v) in pts]).draw(draw, fill=PH_SILVER)
    Poly([(x + u * k, y + v * k) for (u, v) in ((-1.5, -1.9), (2.3, -2.5), (2.1, -0.4), (-0.6, 0.0))]).draw(draw, fill=PH_CLOAK)
    Ell(x + 0.7 * k, y - 1.3 * k, 0.75, 0.7).draw(draw, fill=PH_GLOW)


def _ph_cape(r, draw, layer, c, spread=0.0):
    """The half cape off his left shoulder (`c`: the side of the picture that is, head-on and
    from behind). Head-on it falls over that shoulder and arm to his shins, its outside toward
    us, its pale lining turned over along its inner edge ("over") and showing behind it under
    the hem and wherever it is thrown wide ("under"); from behind it is its outside, long on
    that side and cut away to the hip on the other, his device on it ("over"); in profile it
    streams behind him ("under") with a cap of it on the near shoulder ("over"). The hem is
    torn; `spread` throws it wide."""
    cx, d, w = r.cx, r.d, r.sh_w
    wind = r.wind
    hem = r.base_y - 5.0
    if d:
        if layer == "under":
            back = 11.4 + spread * 2.4 + max(0.0, wind) * 1.5 + abs(wind) * 0.7
            lift = max(0.0, wind - 0.8) * 3.6            # it flies up behind a lunge
            hb = hem - lift
            cel(draw, Poly([(cx - d * 1.0, r.sh_y - 2.6), (cx - d * 4.6, r.sh_y - 1.0), (cx - d * (back - 0.4), hb + 2.0),
                            (cx - d * (back - 2.6), hb + 0.2), (cx - d * (back - 5.0), hb + 2.4), (cx - d * (back - 7.4), hb + 0.4),
                            (cx - d * 2.2, hb + 2.0 + lift * 0.5), (cx + d * 1.0, r.hip_y - 2.0)]), PH_LINING, sh=(0.0, 0.0))
            cel(draw, Poly([(cx - d * 1.2, r.sh_y - 2.4), (cx - d * 4.8, r.sh_y - 0.8), (cx - d * (back + 0.5), hb + 0.9),
                            (cx - d * (back - 2.4), hb - 2.0), (cx - d * (back - 4.6), hb + 0.6), (cx - d * (back - 6.8), hb - 1.6),
                            (cx - d * (2.6 + lift * 0.4), hb - 0.4 + lift * 0.3),
                            (cx - d * (1.6 + lift * 0.4), r.hip_y + 1.0 - lift * 0.4)]), PH_CLOAK, sh=(0.9, 0.0))
        else:
            sx, sy = r.shoulder(d)
            cap = Poly([(sx - d * 4.0, sy - 2.6), (sx + d * 2.2, sy - 2.8), (sx + d * 3.6, sy + 0.4), (sx + d * 2.8, sy + 4.2),
                        (sx - d * 0.2, sy + 3.0), (sx - d * 4.6, sy + 3.4)])
            cel(draw, cap, PH_CLOAK, sh=(0.9, 0.7))
            stroke(draw, [(sx + d * 2.8, sy + 4.0), (sx - d * 0.2, sy + 2.8), (sx - d * 4.4, sy + 3.2)], 0.8, PH_SILVER)
        return
    out = w + 6.2 + spread * 4.2 + wind * 0.9                # how far out its hem's corner hangs
    if r.back:
        if layer != "over":
            return
        shape = Poly([(cx + c * (w - 0.4), r.sh_y - 2.9), (cx - c * (w - 1.4), r.sh_y - 2.6), (cx - c * (w + 0.5), r.sh_y + 3.0),
                      (cx - c * (w - 0.4), r.hip_y - 1.4), (cx - c * 2.6, r.hip_y + 2.0), (cx - c * 0.2, r.hip_y + 1.0),
                      (cx + c * 1.8, hem - 0.4), (cx + c * 4.0, hem - 2.8), (cx + c * 6.6, hem + 0.8),
                      (cx + c * (out - 2.6), hem - 1.6), (cx + c * out, hem + 1.2), (cx + c * (w + 4.4 + spread * 2.4), r.waist_y),
                      (cx + c * (w + 2.4 + spread * 1.2), r.sh_y - 0.4)])
        cel(draw, shape, PH_CLOAK, sh=(1.6, 0.6),
            regions=[(Poly([(cx - c * 3.6, r.sh_y - 3), (cx - c * 1.8, r.sh_y - 3), (cx + c * 1.2, hem + 2), (cx - c * 1.0, hem + 2)]),
                      shade(PH_CLOAK, 0.8)),
                     (Poly([(cx + c * (w + 1.4), r.sh_y - 3), (cx + c * (w + 3.6), r.sh_y), (cx + c * (out + 1), hem + 2),
                            (cx + c * (out - 2.4), hem + 2)]), lit(PH_CLOAK, 0.7))])
        _ph_sigil(draw, cx + c * (2.6 + wind * 0.3), r.sh_y + 5.0)
        return
    if layer == "under":
        cel(draw, Poly([(cx + c * (w - 1.0), r.sh_y - 2.0), (cx + c * (w + 3.4 + spread * 3.6), r.sh_y + 0.4 - spread * 2.2),
                        (cx + c * (out + 1.4 + spread * 1.2), hem + 2.4), (cx + c * (out - 1.8), hem + 0.6),
                        (cx + c * (out - 4.4), hem + 2.6), (cx + c * (out - 7.2), hem + 0.8), (cx + c * 1.4, hem + 2.2),
                        (cx + c * 0.4, r.hip_y)]), PH_LINING, sh=(1.2, 0.0))
        return
    inner = [(cx - c * 2.4, r.sh_y + 0.4), (cx + c * 0.4, r.waist_y - 1.0), (cx + c * 1.4, r.hip_y - 1.0), (cx + c * 2.2, hem + 0.2)]
    drape = Poly([(cx - c * 1.6, r.sh_y - 3.0), (cx + c * (w - 0.4), r.sh_y - 3.2), (cx + c * (w + 2.6 + spread * 1.6), r.sh_y - 0.4),
                  (cx + c * (w + 5.0 + spread * 3.2 + wind * 0.5), r.waist_y + 2.0), (cx + c * out, hem + 0.6),
                  (cx + c * (out - 2.6), hem - 2.0), (cx + c * (out - 4.8), hem + 0.8), (cx + c * (out - 7.4), hem - 1.6)] + inner[::-1])
    cel(draw, drape, PH_CLOAK, sh=(1.3, 0.8),
        regions=[(Poly(inner + [(px + c * 2.3, py) for (px, py) in inner[::-1]]), PH_LINING)])


def _ph_legs(r, draw):
    """Breeches, and tall boots with their tops turned down."""
    for side in ((-r.d, r.d) if r.d else (-1, 1)):
        (hx0, hy0), (fx, fy) = r.hip(side), r.foot(side)
        near = r.near(side)
        w0 = 2.5 * min(r.build, 1.25)
        cel(draw, Limb([(hx0, hy0), (fx, fy - 1.2)], [w0, w0 * 0.86]), PH_BREECH if near else shade(PH_BREECH, 0.6), sh=(0.9, 0.0))
        kx, ky = hx0 + (fx - hx0) * 0.36, hy0 + (fy - hy0) * 0.36
        cel(draw, Limb([(kx, ky), (fx, fy - 1.2)], [w0 * 1.08, w0 * 0.9]), PH_BOOT if near else shade(PH_BOOT, 0.6), sh=(0.8, 0.0))
        cel(draw, Poly([(kx - w0 * 1.3, ky - 1.0), (kx + w0 * 1.3, ky - 1.0), (kx + w0 * 1.08, ky + 1.3), (kx - w0 * 1.08, ky + 1.3)]),
            PH_CUFF if near else shade(PH_CUFF, 0.6), sh=(0.0, 0.5), lw=0.7)
        shoe(r, draw, fx, fy, PH_BOOT, near)


def draw_phantom(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.0, main=0)         # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    t, b = p.t, r.breath
    s = (-1 if not r.back else 1) if not d else d                # the rapier's side: his right hand, the near one in profile
    c = -s                                                       # the cape's, and the mask's
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    wind = r.wind
    glint = (None, 0.3, 0.72)[t] if p.idle else None
    length, free, spread = 18.5, None, 0.0

    def ahead(a):
        return a if d > 0 else 180.0 - a

    # --- where the rapier's hand is and how the blade lies, and where the other hand is, by pose ---
    if d:
        if p.ready:                      # coiled: the hilt back at his hip, the point at his man, the rear hand up
            hand, ang, free = (cx - d * 3.2, r.waist_y - 0.6), ahead(-9), (cx - d * 10.6, r.sh_y - 3.4)
        elif p.strike:                   # the lunge
            hand, ang, free, length = (cx + d * 7.2, r.sh_y + 2.4), ahead(-2), (cx - d * 7.6, r.sh_y + 6.8), 12.0
        else:                            # on guard
            hand, ang = (cx + d * 5.4, r.waist_y + 0.4 - b * 0.5), ahead(-24 - b * 5)
    elif p.ready:                        # the salute: the blade upright beside his head, the cape thrown wide
        hand, ang, spread = (cx + s * (rx + 2.8), r.sh_y - 0.4), -90 + s * 3, 1.0
        free = (cx + c * (r.sh_w + 7.4), r.waist_y + 0.4)
    elif p.strike:
        if r.back:                       # a thrust up the screen: what shows of it is beside his head
            hand, ang, length = (cx + s * (rx + 1.8), r.sh_y - 2.6), -90 + s * 6, 9.0
        else:                            # a thrust at the camera: the blade seen nearly end on
            hand, ang, length = (cx + s * 1.4, r.sh_y + 3.4), 90 - s * 24, 5.6
        free, spread = (cx + c * (r.sh_w + 6.4), r.waist_y - 0.4), 0.7
    else:
        hand, ang = (cx + s * (r.sh_w + 3.2), r.hip_y - 3.0 - b * 0.6), -90 + s * (25 + b * 4)
        if not r.back:
            free = (cx + c * (r.sh_w + 0.4), r.hip_y - 2.8 - b * 0.3)   # on his hip, holding the cape to him

    def arm(side):
        """One sleeve, without its hand: to the rapier's grip, to where the other hand is, or hanging."""
        if side == s:
            return rig_arm_to(r, draw, side, hand[0], hand[1], PH_SHIRT, cuff=PH_GUARD, hand=False)
        if free is not None:
            return rig_arm_to(r, draw, side, free[0], free[1], PH_SHIRT, cuff=PH_GUARD, hand=False)
        rig_arms(r, draw, PH_SHIRT, PH_GLOVE, sides=(side,), hands=False, cuff=PH_GUARD)
        return hand_at(r, side)

    def glove(side, at):
        rig_hand_at(r, draw, side, at, PH_GLOVE, 2.25)

    def plume(far=False):
        """The plume at the mask's temple: head-on and from behind on the mask's side, in profile
        swept back over his crown."""
        if d:
            _ph_plume(draw, hx - d * 1.6, hy - 8.8, -d, -d * wind * 0.9, far=far, size=0.96)
        else:
            _ph_plume(draw, hx + c * (rx - 3.4), hy - 5.6, c, wind * 0.7)

    # --- behind the body ---
    _ph_cape(r, draw, "under", c, spread)
    hands = {}
    if d:
        hands[-d] = arm(-d)
        glove(-d, hands[-d])
    _ph_legs(r, draw)
    rig_torso(r, draw, PH_DOUBLET)
    rig_belt(r, draw, PH_BOOT, buckle=PH_SILVER)
    if not r.back:
        # a white jabot under the chin, a stone of his light at the throat
        jx = cx + d * 3.2 + r.lean * 0.6
        jw = 3.2 if not d else 2.0
        cel(draw, Poly([(jx - jw, r.sh_y - 2.0), (jx + jw, r.sh_y - 2.0), (jx + jw * 0.62, r.sh_y + 1.6), (jx + d * 0.4, r.waist_y - 0.2),
                        (jx - jw * 0.62, r.sh_y + 1.6)]), PH_MASK, sh=(0.5, 0.0), tone=PH_PLUME_SH, line_color=PH_LINE, lw=0.7)
        gem(draw, jx, r.sh_y - 0.8, 1.3, PH_GLOW)
    for side in ((c, s) if not d else (d,)):
        hands[side] = arm(side)
        if side == c:
            if r.back:
                glove(c, hands[c])
            _ph_cape(r, draw, "over", c, spread)
            if not r.back:
                glove(c, hands[c])
    if d:
        _ph_cape(r, draw, "over", c, spread)

    # --- head ---
    if d > 0:
        plume(far=True)                  # the mask's side is the far one: its plume shows over his crown
    head_skull(r, draw, PH_GHOST, ears=False)
    if not r.back:
        e1, e2, ey, mx, my = face_anchor(r)
        # the half mask is on his left: the camera's right head-on, the whole near side walking
        # left, a sliver along the far side walking right. Drawn past the skull and clipped to it.
        if not d:
            m = [(-0.3, -9.5), (rx + 1.0, -9.5), (rx + 1.0, 6.0), (6.4, 9.6), (2.4, 8.2), (0.4, 4.8)]
            hole, bare = (4.7, 2.3, 1.0), (e1, 1.0, -1)
        elif direction == LEFT:
            m = [(-3.0, -9.5), (rx + 1.0, -9.5), (rx + 1.0, 3.6), (8.4, 5.2), (3.0, 6.4), (-1.4, 4.6), (-3.0, -1.0)]
            hole, bare = (5.2, 2.5, 1.0), None
        else:
            m = [(5.6, -9.5), (rx + 1.0, -9.5), (rx + 1.0, 3.6), (8.6, 5.4), (6.2, 3.4), (5.2, -1.0)]
            hole, bare = (8.4, 1.3, 0.8), (e1, 1.0, -d)
        k = d or 1
        mask = Poly([(hx + k * u, hy + v) for (u, v) in m])
        clipped(draw, Ell(hx, hy, rx - 0.5, ry - 0.5),
                lambda l: cel(l, mask, PH_MASK, sh=(0.9, 0.9), tone=(204, 212, 234), line_color=(64, 78, 126), lw=0.9))
        # the mask's eye: a dark almond with a point of light in it, where the other is alive
        fire = 1.0 if p.strike else (0.5 if p.ready else (0.0, 0.25, 0.5)[t])
        ex0 = hx + k * hole[0]
        Ell(ex0, ey + 0.3, hole[1], 1.9).draw(draw, fill=VOID)
        glow(draw, ex0 + k * 0.2, ey + 0.4, 2.2 + fire * 1.5, PH_GLOW, 0.75, rings=2)
        Ell(ex0 + k * 0.2, ey + 0.4, (1.0 + fire * 0.3) * hole[2], 1.0 + fire * 0.25).draw(draw, fill=PH_GLOW)
        Ell(ex0 + k * 0.2 - 0.3, ey + 0.1, 0.4, 0.4).draw(draw, fill=(255, 255, 255))
        if bare is not None:
            ms_eye(draw, bare[0], ey, 3.9 * bare[1], 5.2, (70, 110, 170), (float(d), 0.0), "sharp", skin=PH_GHOST,
                   side=bare[2])
        ms_mouth(draw, mx - (1.8 if not d else 0), my, "open" if p.strike else ("set" if p.ready else "smirk"), PH_GHOST, 0.9)
    rig_hair(r, draw, PH_HAIR, PH_STYLE, skin=PH_GHOST)
    if r.back:
        _ph_bow(draw, hx + 0.6, hy + 4.6, 0, wind)
    elif d:
        _ph_bow(draw, hx - d * (rx - 1.4), hy + 6.2, -d, -d * wind * 0.5)
    if d <= 0:
        plume()

    # --- in front of everything: the rapier, the hand on it, and what the lunge throws ---
    a = math.radians(ang)
    tip = (hand[0] + math.cos(a) * (length + 1.5), hand[1] + math.sin(a) * (length + 1.5))
    if p.strike and d:
        # the blade's ghost leaving it, its point out ahead of the steel
        _ph_ghost(draw, tip[0] + d * 2.6, tip[1] - 0.1, ang, 1.45)
    _ph_rapier(draw, hand[0], hand[1], ang, length, glint=glint)
    glove(s, hand)
    if p.strike and not d:
        if r.back:
            _ph_ghost(draw, tip[0] + s * 0.6, tip[1] - 6.0, ang, 0.9)
        else:
            # coming at us it is seen end on: its point, a star of its light
            burst(draw, tip[0], tip[1], 7.4, PH_LANCE[1], points=4, rot=45, core=(255, 255, 255), rim=PH_LANCE[0], fat=1.4)
            flare(draw, tip[0], tip[1], 2.6, PH_LANCE)


# ===================================================================
# MUMMY (38) -- all bandages, one eye peeking out, a tomb king's gold
#
# A king out of his tomb, in a fantasy MMO's dress for one: linen from crown
# to sole (few turns and wide, and dark where they gap), one eye alight in the
# slit across his face, and over the linen what he was buried in: a circlet
# with a cobra reared over his brow, a broad collar of gold and lapis with a
# scarab at its foot, gold bracers, a lapis apron hung from a gold belt. No
# striped headcloth: the Sphinx and Anubis wear that. His arms are held out
# ahead of him, the way a mummy walks, and the loose ends of his wrappings
# trail from his wrists and from the knot behind his head. Standing, the ends
# stir, his eye swells and gutters and the scarab at his throat catches the
# light. To attack he lifts a scarab out of his wrappings, alight over his
# hand ("ready"), and flings it: the sacred scarab the game then flies, head
# first with its wings a blur and the tomb's sand streaming off it ("strike").
# ===================================================================

MUM_WRAP = (236, 224, 194)
MUM_SH = (172, 146, 108)       # the linen's shadow, and the edge of each turn
MUM_END = (224, 208, 172)      # a loose end: a little greyer than what is wound tight, so it is seen against it
MUM_DARK = (66, 48, 62)        # what the wraps cover, where they gap
MUM_GLOW = (110, 210, 255)
MUM_TEAL = (56, 168, 178)
MUM_GOLD = (246, 196, 70)      # what he was buried in
MUM_GOLD_DK = (196, 140, 48)
MUM_LAPIS = (50, 76, 168)
MUM_SAND = ((204, 150, 56), (244, 204, 98), (255, 246, 196))   # the scarab's light, and the sand it trails


def _mum_part(draw, shape, color=MUM_WRAP, sh=(1.2, 1.2), step=2.9, slant=0.8, phase=0.0, regions=(), extra=None):
    """One wrapped part: the flat fill and its shadow, the bandage's turns across it, then its
    line. The turns are clipped to the part (they were loose strokes, and stuck out past the
    skull, the shins and the ribs as stray ticks) and wide enough to be seen at game size."""
    cel(draw, shape, color, sh=sh, regions=regions, line=False)
    xs, ys = [p[0] for p in shape.pts], [p[1] for p in shape.pts]
    x0, x1, y0, y1 = min(xs) - 1.0, max(xs) + 1.0, min(ys), max(ys)
    band = shade(color, 1.0) if color != MUM_WRAP else MUM_SH

    def turns(l):
        y, i = y0 + step * (0.55 + phase), 0
        while y < y1 + slant:
            k = slant * (1 if i % 2 else -1)
            stroke(l, [(x0, y + k), (x1, y - k)], 1.0, band)
            y += step
            i += 1
        if extra is not None:
            extra(l)

    clipped(draw, shape, turns)
    shape.draw(draw, fill=None, outline=ink(color), width=1.0)


def _mum_end(draw, pts, color=MUM_END):
    """A loose end of bandage: a band with a square end (drawn to a point it was a tendril)."""
    cel(draw, Limb(pts, [1.4, 1.5, 1.45, 1.35][:len(pts)], cap=False), color, sh=(0.6, 0.4), tone=MUM_SH, lw=0.8)


def _mum_scarab(draw, x, y, ang, k=1.0, flying=True):
    """The sacred scarab, seen from above with its head toward `ang`: wing cases of lapis and
    teal rimmed in gold, six legs. Flying, its wings are a blur either side of it, its legs are
    tucked and the tomb's sand streams back off it; in his hand it only glows. (Without its legs
    and held up over the hand it was a hand mirror.)"""
    def at(pts):
        return xform(pts, x, y, ang, k)

    if flying:
        tail = at([(-2.6, 0.0)])[0]
        gout(draw, tail[0], tail[1], ang + 180.0, 8.0 * k, 1.5 * k, MUM_SAND, strength=0.8)
        for (u, v, z) in ((-11.6, 1.1, 0.75), (-13.2, -0.9, 0.6)):
            g = at([(u, v)])[0]
            Ell(g[0], g[1], z * k, z * k).draw(draw, fill=MUM_SAND[0])
        layer = draw.sub()
        for side in (-1, 1):
            Poly(at(arc_pts(-0.8, side * 4.0, 3.5, 2.0, 0, 360, 14)[:-1])).draw(layer, fill=(250, 246, 226, 190))
            Poly(at(arc_pts(-0.8, side * 4.0, 2.3, 1.0, 0, 360, 12)[:-1])).draw(layer, fill=(255, 255, 255, 220))
        draw.merge(layer)
    else:
        glow(draw, x, y, 6.0 * k, MUM_SAND[1], 0.9)
    for i, lx in enumerate((1.7, 0.1, -1.6)):
        for side in (-1, 1):
            stroke(draw, at([(lx, side * 2.0), (lx + (1 - i) * 1.0 - 0.3, side * (3.3 if flying else 4.4))]), 0.7 * k, MUM_GOLD_DK)
    cel(draw, Poly(at(arc_pts(2.5, 0.0, 2.0, 1.9, -100, 100, 8))), MUM_GOLD_DK, sh=None, lw=0.6)           # its head
    cel(draw, Poly(at(arc_pts(0.0, 0.0, 3.5, 2.7, 0, 360, 18)[:-1])), MUM_GOLD, sh=None, lw=0.7)
    Poly(at(arc_pts(-0.5, 0.0, 2.7, 2.0, 0, 360, 16)[:-1])).draw(draw, fill=MUM_LAPIS)
    Poly(at([(-3.0, -0.35), (1.4, -0.35), (1.4, 0.35), (-3.0, 0.35)])).draw(draw, fill=MUM_GOLD)             # where the cases part
    for side in (-1, 1):
        Poly(at(arc_pts(-0.7, side * 1.05, 1.5, 0.5, 0, 360, 10)[:-1])).draw(draw, fill=MUM_TEAL)
    g = at([(0.6, -1.0)])[0]
    Ell(g[0], g[1], 0.5 * k, 0.5 * k).draw(draw, fill=(255, 255, 255))


def _mum_cobra(draw, x, y, d, back=False):
    """The cobra reared over his brow, off the circlet at (x, y): its hood spread, in gold with a
    throat of lapis. From behind only the top of its hood shows over his crown."""
    if back:
        cel(draw, Ell(x, y - 6.4, 2.9, 3.4), MUM_GOLD, sh=(0.6, 0.6), lw=0.8)
        return
    if d:
        top = (x + d * 0.6, y - 7.6)
        path = bez((x - d * 0.6, y + 0.4), (x + d * 3.6, y - 2.4), top, 5) + bez(top, (x - d * 0.2, y - 10.6), (x + d * 3.4, y - 10.4), 3)[1:]
        widths = [1.3, 1.5, 2.0, 2.5, 2.4, 1.9, 1.4, 1.2, 1.1]
        cel(draw, Limb(path, widths), MUM_GOLD, sh=(0.5, 0.5), lw=0.8)
        stroke(draw, [(path[2][0] + d * 1.1, path[2][1] - 0.2), (path[4][0] + d * 1.3, path[4][1] + 0.6)], 1.2, MUM_LAPIS)
        Ell(x + d * 3.3, y - 10.7, 0.5, 0.5).draw(draw, fill=(214, 48, 60))
        return
    cel(draw, Poly([(x - 1.3, y + 0.6), (x - 1.5, y - 2.6), (x - 3.5, y - 6.2), (x - 2.6, y - 9.4), (x - 1.3, y - 10.2), (x - 1.5, y - 11.6),
                    (x, y - 12.8), (x + 1.5, y - 11.6), (x + 1.3, y - 10.2), (x + 2.6, y - 9.4), (x + 3.5, y - 6.2), (x + 1.5, y - 2.6),
                    (x + 1.3, y + 0.6)]), MUM_GOLD, sh=(0.7, 0.5), lw=0.8)
    for side in (-1, 1):
        Poly([(x + side * 0.9, y - 3.4), (x + side * 2.5, y - 6.2), (x + side * 1.9, y - 8.6), (x + side * 0.9, y - 9.2)]).draw(draw, fill=MUM_LAPIS)
        Ell(x + side * 0.7, y - 11.3, 0.45, 0.45).draw(draw, fill=(214, 48, 60))


def draw_mummy(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.08, main=0)        # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    t, b = p.t, r.breath
    walk = p.kind == "walk"
    wave = r.wind
    s = (-1 if not r.back else 1) if not d else d                # the hand that throws: his right, the near one in profile
    far = shade(MUM_WRAP, 0.6)
    aw = 2.3 * min(r.build, 1.3)
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    jog = (0.0, 0.5, 0.0, -0.5)[frame] if walk else 0.0

    # --- the arms are held out ahead, the way a mummy walks: level in profile, and stiff. To
    # strike, one hand lifts a scarab, alight (low at the hip, toward us, from behind), and
    # flings it ---
    if d:
        to = {d: (cx + d * 10.4, r.sh_y + 5.4 + jog), -d: (cx + d * 11.4, r.sh_y + 1.5 - jog)}
    elif r.back:
        to = {1: (cx + r.sh_w + 2.2, r.sh_y + 3.4), -1: (cx - r.sh_w - 2.2, r.sh_y + 3.4)}
    else:
        to = {1: (cx + r.sh_w + 2.8, r.sh_y + 4.8 - b * 0.4), -1: (cx - r.sh_w - 2.8, r.sh_y + 4.8 - b * 0.4)}
    bug, lash = None, None
    if p.ready:
        if d:
            to[d] = (cx - d * 7.6, r.sh_y - 3.0)
        elif r.back:
            to[s] = (cx + s * (r.sh_w + 4.8), r.hip_y - 1.6)
        else:
            to[s] = (cx + s * (rx + 3.4), r.sh_y - 2.0)
        bug = (to[s][0] + (s if not d else -d) * 0.3, to[s][1] - 3.0, -90.0, 1.0, False)
    elif p.strike:
        if d:
            to[d], to[-d] = (cx + d * 8.4, r.sh_y + 4.4), (cx - d * 5.4, r.sh_y + 6.6)
            bug = (cx + d * 18.8, r.sh_y + 2.6, 0.0 if d > 0 else 180.0, 1.2, True)
        elif r.back:
            to[s] = (cx + s * (rx + 2.4), r.sh_y - 1.4)
            bug = (to[s][0] + s * 1.2, to[s][1] - 9.4, -90.0 + s * 8, 0.95, True)
        else:
            to[s] = (cx + s * 3.8, r.waist_y + 0.4)
            bug = (cx + s * (r.sh_w + 8.6), r.hip_y + 2.6, 90.0 - s * 26, 1.35, True)
        lash = s

    def arm(side):
        """One arm: its wrappings, a gold bracer, the hand, and the loose end off its wrist."""
        near = r.near(side)
        s0, e, w, h = arm_to(r, side, to[side][0], to[side][1])
        col = MUM_WRAP if near else far
        end = MUM_END if near else shade(MUM_END, 0.6)
        _mum_part(draw, Limb([s0, e, w], [aw, aw * 0.92, aw * 0.84]), col, sh=(0.8, 0.4), step=2.6, slant=0.7)
        m = (e[0] + (w[0] - e[0]) * 0.4, e[1] + (w[1] - e[1]) * 0.4)
        cel(draw, Limb([m, w], [aw * 1.12, aw * 1.02], cap=False), MUM_GOLD if near else shade(MUM_GOLD, 0.6), sh=(0.5, 0.5), lw=0.8)
        bx, by = (m[0] + w[0]) / 2.0, (m[1] + w[1]) / 2.0
        Ell(bx, by, 1.0, 1.0).draw(draw, fill=MUM_LAPIS if near else shade(MUM_LAPIS, 0.6))
        # the end trailing off that wrist: hanging, swung by the stride, thrown out behind a throw
        if side == lash:
            back = -d if d else -s
            _mum_end(draw, [(w[0], w[1] - 0.6), (w[0] + back * 3.6, w[1] - 4.2), (w[0] + back * 7.4, w[1] - 3.6),
                            (w[0] + back * 9.6, w[1] - 0.8)], end)
        elif to[side][1] < r.sh_y:           # a raised hand: the end falls down the arm
            k = -d if d else side
            _mum_end(draw, [(w[0] + k * 0.6, w[1] + 1.0), (w[0] + k * 2.4, w[1] + 5.2 + wave * 0.5), (w[0] + k * 1.8 - wave, w[1] + 9.0)], end)
        elif d:
            _mum_end(draw, [(w[0] - d * 0.6, w[1] + 1.2), (w[0] - d * (1.6 + wave * 0.6), w[1] + 5.6),
                            (w[0] - d * (3.0 + wave * 1.4), w[1] + (10.6 if near else 8.0))], end)
        else:
            pass                             # head-on a hanging end is only more arm: the ones off his head say it
        cel(draw, Ell(h[0], h[1], 2.4, 2.3), col, sh=(0.6, 0.6))

    def gap(a, bb, w=1.5):
        return lambda l: stroke(l, [a, bb], w, MUM_DARK)

    # --- arms that are beyond the body ---
    if d:
        arm(-d)
    elif r.back:
        for side in (-1, 1):
            if not (p.ready and side == s):
                arm(side)
    # --- legs and body ---
    for side in ((-d, d) if d else (-1, 1)):
        (hx0, hy0), (fx, fy) = r.hip(side), r.foot(side)
        col = MUM_WRAP if r.near(side) else far
        w0 = 2.7 * min(r.build, 1.25)
        kx, ky = (hx0 + fx) / 2.0, (hy0 + fy) / 2.0
        _mum_part(draw, Limb([(hx0, hy0), (fx, fy - 1.2)], [w0, w0 * 0.86]), col, sh=(0.9, 0.0), step=2.6, slant=0.6,
                  phase=0.3 if side > 0 else 0.0,
                  extra=gap((kx - 4.0, ky + 1.4 * side), (kx + 4.0, ky - 1.0 * side)) if r.near(side) and side == (d or 1) else None)
        cel(draw, Ell(fx + d * 0.8, fy, 2.6, 1.7), col, sh=(0.0, 0.6), tone=MUM_SH if r.near(side) else None)
    torso = torso_shape(r)
    _mum_part(draw, torso, sh=(1.5, 0.9), step=2.8, slant=0.9,
              regions=[(Ell(r.hx, torso.pts[0][1] + 0.4, rx * 0.62, 2.3), MUM_SH)])
    # a gold belt, and the apron hung from it: lapis, barred in gold
    by = r.waist_y + 1.0
    if d:
        tab = Poly([(cx + d * 1.6, by + 1.6), (cx + d * 5.0, by + 1.6), (cx + d * (5.6 + wave * 0.4), r.hip_y + 5.6),
                    (cx + d * (3.6 + wave * 0.4), r.hip_y + 7.0), (cx + d * 2.0, r.hip_y + 5.2)])
    elif r.back:
        tab = Poly([(cx - 2.4, by + 1.6), (cx + 2.4, by + 1.6), (cx + 2.8 + wave * 0.4, r.hip_y + 3.6), (cx - 2.8 + wave * 0.4, r.hip_y + 3.6)])
    else:
        tab = Poly([(cx - 2.8, by + 1.6), (cx + 2.8, by + 1.6), (cx + 3.5 + wave * 0.4, r.hip_y + 5.4), (cx + wave * 0.5, r.hip_y + 7.4),
                    (cx - 3.5 + wave * 0.4, r.hip_y + 5.4)])
    cel(draw, tab, MUM_LAPIS, sh=(0.8, 0.0))
    if not r.back:
        tx = cx + d * 3.6
        clipped(draw, tab, lambda l: [stroke(l, [(tx - 4.0, yy), (tx + 4.0, yy)], 1.1, MUM_GOLD) for yy in (r.hip_y + 0.6, r.hip_y + 3.8)])
        tab.draw(draw, fill=None, outline=ink(MUM_LAPIS), width=1.0)
    rig_belt(r, draw, MUM_GOLD, buckle=MUM_TEAL)
    # the broad collar: gold, a band of lapis in it, and a scarab at its foot
    cy0 = r.sh_y - 3.8 + (0.0 if not d else 0.0)
    if d:
        ln = r.lean * 0.8
        col_shape = Poly([(cx - d * 4.9 + ln, r.sh_y - 2.2), (cx + d * 4.7 + ln, r.sh_y - 1.0), (cx + d * 5.3 + ln, r.sh_y + 3.4),
                          (cx + d * 1.0 + ln, r.sh_y + 4.4), (cx - d * 5.1 + ln, r.sh_y + 1.4)])
        cel(draw, col_shape, MUM_GOLD, sh=(0.6, 0.6),
            regions=[(Poly([(cx - d * 6 + ln, r.sh_y - 0.4), (cx + d * 6 + ln, r.sh_y + 0.8), (cx + d * 6 + ln, r.sh_y + 2.2),
                            (cx - d * 6 + ln, r.sh_y + 0.6)]), MUM_LAPIS)])
        cel(draw, Ell(cx + d * 3.6 + ln, r.sh_y + 2.9, 1.7, 1.4), MUM_TEAL, sh=None, lw=0.6)
    else:
        deep = 9.0 if not r.back else 7.0
        wide = r.sh_w + 3.4
        collar = Poly(arc_pts(cx, cy0, wide, deep, 10, 170, 16) + arc_pts(cx, cy0, 6.0, 4.0, 170, 10, 12))
        cel(draw, collar, MUM_GOLD, sh=(0.6, 0.6),
            regions=[(Poly(arc_pts(cx, cy0, wide - 1.9, deep - 2.0, 8, 172, 16) + arc_pts(cx, cy0, wide - 3.7, deep - 4.2, 172, 8, 14)),
                      MUM_LAPIS)])
        if r.back:
            # its counterweight, down between his shoulders
            cel(draw, Poly([(cx - 1.6, cy0 + deep - 1.2), (cx + 1.6, cy0 + deep - 1.2), (cx + 2.2, cy0 + deep + 3.4), (cx, cy0 + deep + 4.8),
                            (cx - 2.2, cy0 + deep + 3.4)]), MUM_GOLD, sh=(0.5, 0.4), lw=0.8)
            Ell(cx, cy0 + deep + 2.4, 1.0, 1.1).draw(draw, fill=MUM_LAPIS)
        else:
            gx, gy = cx, cy0 + deep - 1.2
            cel(draw, Ell(gx, gy, 2.7, 2.0), MUM_TEAL, sh=(0.5, 0.4), lw=0.7)
            stroke(draw, [(gx, gy - 1.7), (gx, gy + 1.7)], 0.5, ink(MUM_TEAL))
            Ell(gx - 1.0 + t * 0.5, gy - 0.8, 0.6, 0.5).draw(draw, fill=(226, 252, 250))
    # --- arms on this side of the body ---
    if d:
        arm(d)
    elif r.back:
        if p.ready:
            arm(s)
    else:
        arm(-s)
        arm(s)

    # --- the head: turns of bandage, and across the eyes a gap one eye looks out of ---
    e1, e2, ey, _, _ = face_anchor(r)
    if r.back:
        _mum_cobra(draw, hx, hy - ry + 4.2, 0, back=True)

    def face(l):
        if r.back:
            return
        if d:
            Poly([(hx - d * 3.0, ey - 2.4), (hx + d * (rx + 1.0), ey - 2.9), (hx + d * (rx + 1.0), ey + 2.5),
                  (hx - d * 2.0, ey + 2.1)]).draw(l, fill=MUM_DARK)
        else:
            Poly([(hx - rx - 1.0, ey - 2.9), (hx + rx + 1.0, ey - 2.1), (hx + rx + 1.0, ey + 2.6),
                  (hx - rx - 1.0, ey + 2.0)]).draw(l, fill=MUM_DARK)
            # one turn has slipped across the other eye
            strip = Poly([(hx + rx + 1.0, ey - 8.4), (hx + rx + 1.0, ey - 2.6), (hx + 2.2, ey + 5.6), (hx - 1.8, ey + 3.4)])
            strip.draw(l, fill=MUM_WRAP)
            stroke(l, [(hx + rx + 1.0, ey - 2.6), (hx + 2.2, ey + 5.6)], 0.9, MUM_SH)
            stroke(l, [(hx + rx + 1.0, ey - 8.4), (hx - 1.8, ey + 3.4)], 0.9, MUM_SH)

    head = Ell(hx, hy, rx, ry)
    cel(draw, head, MUM_WRAP, sh=(0.9, 0.8), line=False)
    cxh = hx - d * 0.4
    band = Poly(arc_pts(cxh, hy - 13.4, 17.0, 6.6, 12, 168, 16) + arc_pts(cxh, hy - 9.8, 17.0, 6.6, 168, 12, 16))

    def turns(l):
        for (v, k) in ((-8.6, -1.1), (6.2, 1.0), (8.8, -0.8)) + (((-0.4, -1.0), (2.8, 1.1)) if r.back else ()):
            stroke(l, [(hx - rx - 1.0, hy + v + k), (hx + rx + 1.0, hy + v - k)], 1.0, MUM_SH)
        face(l)
        # the circlet
        band.draw(l, fill=MUM_GOLD)
        Poly(arc_pts(cxh, hy - 10.7, 17.0, 6.6, 12, 168, 16) + arc_pts(cxh, hy - 9.8, 17.0, 6.6, 168, 12, 16)).draw(l, fill=MUM_GOLD_DK)
        Poly(arc_pts(cxh, hy - 13.4, 17.0, 6.6, 12, 168, 16) + arc_pts(cxh, hy - 12.6, 17.0, 6.6, 168, 12, 16)).draw(l, fill=(255, 236, 156))

    clipped(draw, head, turns)
    head.draw(draw, fill=None, outline=ink(MUM_WRAP), width=1.0)
    if not r.back:
        ex = e1 if not d else hx + d * 5.0
        fire = 1.0 if p.strike else (0.6 if p.ready else (0.0, 0.3, 0.6)[t])
        glow(draw, ex, ey - 0.1, 3.2 + fire * 1.6, MUM_GLOW, 0.7, rings=2)
        Ell(ex, ey - 0.1, 2.1 + fire * 0.3, 2.2 + fire * 0.2).draw(draw, fill=MUM_GLOW)
        Ell(ex, ey - 0.3, 1.2, 1.3).draw(draw, fill=lit(MUM_GLOW, 1.4))
        Ell(ex - 0.7, ey - 0.9, 0.7, 0.7).draw(draw, fill=(255, 255, 255))
        _mum_cobra(draw, hx + d * (rx - 1.8), hy - (3.9 if not d else 5.0), d)
    # the knot at the back of the head, and its two ends
    if r.back:
        # (two ends side by side were a hoop on the back of his head: one, broad, and a stub of the other)
        kx, ky = hx + 1.2, hy + 5.8
        cel(draw, Poly([(kx - 1.0, ky - 0.6), (kx - 4.6, ky - 1.6), (kx - 5.0, ky + 1.4), (kx - 1.0, ky + 1.0)]), shade(MUM_END, 0.4),
            sh=None, lw=0.8)
        cel(draw, Limb([(kx + 0.6, ky + 0.6), (kx + 1.4 + wave * 0.7, ky + 6.4), (kx + 0.6 + wave * 1.6, ky + 13.0)], [1.9, 2.1, 2.0], cap=False),
            MUM_END, sh=(0.7, 0.4), tone=MUM_SH, lw=0.8)
        stroke(draw, [(kx - 0.6 + wave * 0.9, ky + 9.0), (kx + 2.8 + wave * 0.9, ky + 8.4)], 0.8, MUM_SH)
        cel(draw, Ell(kx, ky, 2.4, 1.9), MUM_END, sh=(0.5, 0.5), tone=MUM_SH)
    elif d:
        # in profile the knot's ends hang down the back of the neck (standing out from the head
        # they read as an ear)
        tx = hx - d * 11.2
        _mum_end(draw, [(tx, hy + 2.6), (tx - d * (1.8 + wave * 0.5), hy + 7.6), (tx - d * (1.0 + wave), hy + 12.6)])
        _mum_end(draw, [(tx, hy + 2.6), (tx - d * 0.2, hy + 6.8), (tx + d * (0.8 - wave * 0.5), hy + 9.8)])
        cel(draw, Ell(tx, hy + 2.6, 1.7, 1.6), MUM_WRAP, sh=(0.5, 0.5), tone=MUM_SH)
    # --- the scarab: over his hand, or flung ---
    if bug is not None:
        _mum_scarab(draw, bug[0], bug[1], bug[2], bug[3], flying=bug[4])


# ===================================================================
# DEATH KNIGHT (39) -- a skull visor, spiked black plate, a rune blade
#
# This file's heavy plate wearer, in a fantasy MMO's dress for a dark knight:
# black plate with its lit planes a step lighter (the pauldrons, the
# gauntlets, the tassets, the greaves), the pauldrons big, rimmed in
# tarnished silver and each with a spike off it; a black helm under a crown
# of iron spikes, banded in red, its visor a skull of pale steel with a cold
# light in each socket (they were red coals: the Skeleton King's and the
# Reaper's eyes); a skull on his breast and another, bigger, on the back of a
# blood-red cape that has been in the ground; and a greatsword as tall as he
# is, runes alight down its fuller in the violet the game flies it in.
# Standing, the runes swell and fade, the lights in the visor gutter and the
# cape's rags stir. To attack he heaves the sword up over his shoulder in
# both hands ("ready") and brings it down across with a step, the cut hanging
# in the air behind it ("strike").
# ===================================================================

DK_ARMOR = (60, 56, 78)
DK_PLATE = (104, 98, 142)      # the plate's lit planes: pauldrons, gauntlets, tassets, greaves
DK_IRON = (106, 100, 142)      # the crown's spikes, the sword's guard
DK_TRIM = (150, 36, 50)        # the cape
DK_RED = (206, 48, 62)         # the crown band, the belt, the stone in the hilt
DK_COLD = (128, 168, 255)      # the light in the visor: cold, where every other skull here burns red
DK_RUNE = (206, 100, 255)
DK_MASK = (218, 220, 236)      # the skull visor: pale cold steel, not the skeletons' bone
DK_STEEL = (186, 184, 214)     # tarnished silver: the pauldrons' rims, the knees, the pommel
DK_SPIKE = (204, 200, 220)
DK_BLADE = (134, 144, 196)
DK_ARC = (190, 166, 255)       # the sword's cut through the air: the game's violet, pale enough for the deck
DK_ARC_RIM = (98, 62, 204)     # in a rim deep enough for snow


def _dk_helm(r, draw, glare=0.0):
    """A black dome under a crown of iron spikes, banded in red, and for a visor a skull of
    pale steel: slanted sockets with a cold light in each, a grille of teeth. `glare` (0 to 1)
    swells the lights and spills them up out of the sockets.

    Everything dark on the old helm (sockets, nose and teeth drawn dark on a dark ball) came
    out of the engine's grade as one lump with two red dots; the visor is the one pale plane
    on the character, so the face carries the contrast."""
    d = r.d
    k = d or 1
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    cxh = hx - d * 0.4
    top = hy - ry
    spikes = ((-6.6, 6.4), (-2.8, 9.2), (1.4, 10.4), (5.6, 7.6)) if d else \
        ((-7.6, 6.6), (-3.9, 9.6), (0.0, 12.0), (3.9, 9.6), (7.6, 6.6))
    for (u, ln) in spikes:
        bx = cxh + k * u
        cel(draw, Poly([(bx - 2.2, top + 3.8), (bx + k * u * 0.26, top + 2.6 - ln), (bx + 2.2, top + 3.8)]),
            DK_IRON, sh=(1.0, 0.0), lw=0.7)
    dome = Ell(cxh, hy + 0.2, rx + 1.0, ry + 1.2)
    band = Poly(arc_pts(cxh, hy - 12.2, 17.0, 6.4, 18, 162, 16) + arc_pts(cxh, hy - 9.6, 17.0, 6.4, 162, 18, 16))
    regions = [(band, DK_RED),
               (Poly(arc_pts(cxh, hy - 12.2, 17.0, 6.4, 18, 62, 8) + arc_pts(cxh, hy - 9.6, 17.0, 6.4, 62, 18, 8)),
                shade(DK_RED, 1.2))]
    if r.back:
        # from behind: a ridge over the crown and a neck guard, in the lighter plate
        regions = [(RRect(cxh - 1.0, top - 2.0, cxh + 1.0, hy + 6.0, 0.8), DK_PLATE),
                   (Poly([(cxh - 14.0, hy + 6.6), (cxh + 14.0, hy + 6.6), (cxh + 14.0, hy + 14.0), (cxh - 14.0, hy + 14.0)]),
                    DK_PLATE)] + regions
    cel(draw, dome, DK_ARMOR, sh=(1.6, 1.2), hi=(0.8, 0.8), regions=regions)
    if r.back:
        clipped(draw, dome, lambda l: stroke(l, [(cxh - 14.0, hy + 6.6), (cxh + 14.0, hy + 6.6)], 0.7, ink(DK_ARMOR)))
        return
    if d:
        m = [(1.4, -4.4), (11.4, -4.9), (12.7, 0.4), (11.8, 4.6), (9.9, 5.6), (9.4, 9.2), (7.6, 10.4), (3.2, 9.8),
             (2.6, 5.4), (0.8, 1.2)]
        mask = Poly([(hx + d * u, hy + v) for (u, v) in m])
        sockets = (([(2.4, -1.5), (8.2, 0.6), (8.0, 3.0), (5.2, 4.0), (2.6, 2.6)], (5.4, 1.7), 1.0),
                   ([(10.0, 0.9), (12.0, 0.3), (11.9, 3.0), (10.2, 3.4)], (11.0, 1.9), 0.5))
        nose = [(10.2, 5.0), (11.8, 4.8), (11.2, 3.5)]
        teeth = (4.4, 6.3, 8.2)
    else:
        half = [(0.0, -3.3), (4.4, -3.6)] + bez((8.4, -4.4), (10.8, 0.4), (8.4, 4.4), 5) + \
            [(6.2, 5.4), (5.8, 9.0), (4.4, 10.4), (0.0, 10.7)]
        mask = Poly([(hx + u, hy + v) for (u, v) in half] + [(hx - u, hy + v) for (u, v) in half[-2:0:-1]])
        sock = [(1.5, 0.9), (7.4, -1.7), (7.6, 2.0), (5.2, 3.8), (2.2, 3.2)]
        sockets = tuple(([(s * u, v) for (u, v) in sock], (s * 4.5, 1.5), 1.0) for s in (-1, 1))
        nose = [(-1.0, 5.6), (1.0, 5.6), (0.0, 3.9)]
        teeth = (-3.3, -1.1, 1.1, 3.3)
    cel(draw, mask, DK_MASK, sh=(1.0, 0.9))
    for (pts, (gu, gv), w) in sockets:
        Poly([(hx + k * u, hy + v) for (u, v) in pts]).draw(draw, fill=VOID)
        gx, gy = hx + k * gu, hy + gv
        if glare and w == 1.0:
            # the light spills up out of the socket's outer corner
            out = k * (1 if gu > 0 else -1) if not d else -d
            flame(draw, gx + out * 1.6, gy + 0.4, 2.6, 3.4 + glare * 3.2, (DK_COLD, lit(DK_COLD, 1.0), (236, 244, 255)),
                  sway=out * (1.0 + glare), line=False)
        Ell(gx, gy, (1.7 + glare * 0.4) * w, 1.25 + glare * 0.3).draw(draw, fill=DK_COLD)
        Ell(gx - 0.3 * w, gy - 0.2, (0.9 + glare * 0.3) * w, 0.65 + glare * 0.2).draw(draw, fill=(236, 244, 255))
    Poly([(hx + k * u, hy + v) for (u, v) in nose]).draw(draw, fill=VOID)
    for u in teeth:
        stroke(draw, [(hx + k * u, hy + 7.3), (hx + k * u, hy + 9.7)], 0.75, VOID)


def _dk_runeblade(draw, x, y, ang, flip, length, k=1.0, pulse=0.0, lit_up=False):
    """The rune blade, gripped at (x, y): a greatsword as tall as its bearer, a long grip for two
    hands, a guard of iron swept toward the point with a red stone in it, and a lit fuller knotted
    with runes. `pulse` (0 to 1) swells the runes' light; `lit_up` washes the whole blade in it, in
    the blow."""
    def at(pts):
        return xform(pts, x, y, ang, k, flip)

    n = length
    cel(draw, Limb(at([(-5.6, 0.0), (-0.2, 0.0)]), [1.0 * k, 1.0 * k]), (44, 38, 56), sh=None, lw=0.7)
    px, py = at([(-6.2, 0.0)])[0]
    cel(draw, Ell(px, py, 1.5 * k, 1.5 * k), DK_STEEL, sh=(0.4, 0.4), lw=0.7)
    edge = [(1.0, -2.7), (n * 0.2, -3.0), (n * 0.82, -2.5), (n + 3.4, 0.0)]
    body = Poly(at(edge + [(u, -v) for (u, v) in edge[-2::-1]]))
    cel(draw, body, DK_BLADE, sh=None, regions=[(Poly(at([(0.0, 0.0), (n + 4.0, 0.0), (n + 4.0, 4.0), (0.0, 4.0)])), shade(DK_BLADE, 0.9))])
    stroke(draw, at([(2.2, -2.0), (n * 0.8, -1.8)]), 0.6 * k, lit(DK_BLADE, 1.6))
    stroke(draw, at([(3.4, 0.0), (n - 1.6, 0.0)]), 1.0 * k, DK_RUNE)
    for t in (0.24, 0.5, 0.76):
        u = n * t
        c = at([(u, 0.0)])[0]
        glow(draw, c[0], c[1], (2.6 + pulse * 1.6) * k, DK_RUNE, 0.55 + pulse * 0.35, rings=2)
        Poly(at([(u - 2.0, 0.0), (u, -1.45), (u + 2.0, 0.0), (u, 1.45)])).draw(draw, fill=DK_RUNE)
        Ell(c[0], c[1], 0.6, 0.6).draw(draw, fill=(250, 226, 255))
    cel(draw, Poly(at([(-0.9, -5.0), (0.2, -5.6), (2.2, -4.6), (1.0, -1.8), (1.0, 1.8), (2.2, 4.6), (0.2, 5.6), (-0.9, 5.0)])), DK_IRON,
        sh=(0.5, 0.4), lw=0.8)
    c = at([(0.1, 0.0)])[0]
    gem(draw, c[0], c[1], 1.3 * k, DK_RED)
    if lit_up:
        shine(draw, Poly(at([(3.0, -2.2), (n * 0.82, -1.9), (n + 2.4, 0.0), (n * 0.82, 1.9), (3.0, 2.2)])), (236, 224, 255), 0.4)


def _dk_cape(r, draw, layer):
    """His cape, in rags along its hem: behind him head-on and in profile ("under"), over his
    back and the skull on it from behind ("over"). It sways by the rig's wind, so it stirs as he
    stands and streams behind a blow (the file's _torn_cape, which the Revenant wears, sways
    only with a stride)."""
    if (layer == "under" and r.back) or (layer == "over" and not r.back):
        return
    cx, d = r.cx, r.d
    wind = r.wind
    sway = wind * 1.3
    bottom = r.base_y - 2.6
    w = r.sh_w * 1.1

    def hem(x0, x1, cuts):
        n = len(cuts) - 1
        return [(x0 + (x1 - x0) * i / float(n), bottom - cuts[i]) for i in range(n + 1)]

    if d:
        back = 9.4 + abs(wind) * 1.6 + max(0.0, wind - 1.0) * 2.0
        lift = max(0.0, wind - 1.0) * 3.0
        lin = [(cx - d * 1.0, r.sh_y - 2.6), (cx - d * 5.0, r.sh_y - 1.0)] + \
            [(px, py - lift) for (px, py) in hem(cx - d * back, cx - d * 1.2, (0.0, 3.6, 0.3, 4.2, 1.0))] + [(cx + d * 1.0, r.hip_y - 2)]
        cel(draw, Poly(lin), shade(DK_TRIM, 1.3), sh=(0.0, 0.0))
        cel(draw, Poly([(cx - d * 1.2, r.sh_y - 2.4), (cx - d * 5.0, r.sh_y - 0.8)] +
                       [(px, py - lift) for (px, py) in hem(cx - d * (back + 0.4), cx - d * (back - 4.4), (0.0, 3.6, 0.3))] +
                       [(cx - d * 3.6, r.hip_y)]), DK_TRIM, sh=(0.9, 0.0))
        return
    cuts = (0.0, 3.4, 0.4, 4.4, 0.0, 2.8, 0.6, 4.0, 0.0)
    if r.back:
        shape = Poly([(cx - w + 0.6, r.sh_y - 2.8), (cx + w - 0.6, r.sh_y - 2.8)] +
                     hem(cx + w + 3.4 + sway, cx - w - 3.4 + sway, cuts))
        cel(draw, shape, DK_TRIM, sh=(1.8, 0.0),
            regions=[(Poly([(cx - 0.9, r.sh_y), (cx + 0.9, r.sh_y), (cx + 1.5 + sway, bottom), (cx - 1.5 + sway, bottom)]),
                      shade(DK_TRIM, 0.8))])
        return
    shape = Poly([(cx - w + 0.4, r.sh_y - 2.8), (cx + w - 0.4, r.sh_y - 2.8)] +
                 hem(cx + w + 6.0 + sway, cx - w - 6.0 + sway, cuts))
    cel(draw, shape, DK_TRIM, sh=(1.2, 0.0), tone=shade(DK_TRIM, 1.3))


def _dk_legs(r, draw):
    """Black thighs over greaves of the lighter plate, a knee of silver on each: legs that are
    not the body's black, and a stride that can be seen."""
    for side in ((-r.d, r.d) if r.d else (-1, 1)):
        (hx0, hy0), (fx, fy) = r.hip(side), r.foot(side)
        near = r.near(side)
        w0 = 2.6 * 1.1 * min(r.build, 1.25)
        cel(draw, Limb([(hx0, hy0), (fx, fy - 1.2)], [w0, w0 * 0.86]), DK_ARMOR if near else shade(DK_ARMOR, 0.6), sh=(0.9, 0.0))
        kx, ky = hx0 + (fx - hx0) * 0.42, hy0 + (fy - hy0) * 0.42
        cel(draw, Limb([(kx, ky), (fx, fy - 1.2)], [w0 * 1.04, w0 * 0.9]), DK_PLATE if near else shade(DK_PLATE, 0.6), sh=(0.9, 0.0))
        cel(draw, Ell(kx + r.d * 0.5, ky, 2.3, 1.7), DK_STEEL if near else shade(DK_STEEL, 0.6), sh=(0.4, 0.5), lw=0.7)
        shoe(r, draw, fx, fy, shade(DK_PLATE, 0.9), near, big=1.08)


def _dk_gauntlet(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.6, 2.5), DK_PLATE if r.near(side) else shade(DK_PLATE, 0.6), sh=(0.6, 0.6))


def draw_deathknight(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.25, main=0)        # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    t, b = p.t, r.breath
    s = _hold_side(r)                                            # the sword's side
    f = -s
    pulse = (0.0, 0.5, 1.0)[t] if p.idle else (1.0 if p.acting else 0.0)

    # The sword. Standing it is carried upright in one hand, clear of the body (head-on) or
    # levelled ahead of him under the visor (profile). To strike: heaved up over the shoulder in
    # both hands (out past the helm head-on, behind it in profile, low at the hip toward us from
    # behind), then down and across; from behind the blow lands beyond him, and the blade ends
    # out past his other side.
    length, k, arc, beyond, two = (24.0 if not d else 20.0), 1.0, None, False, p.acting
    if p.ready:
        if d:
            hand, ang = (cx - d * 8.0, r.sh_y - 2.6), -90 - d * 32
        elif r.back:
            hand, ang = (cx + s * (r.sh_w + 4.2), r.hip_y - 2.6), -90 + s * 24
        else:
            hand, ang = (cx + s * (r.sh_w + 6.6), r.sh_y - 6.4), -90 + s * 7
    elif p.strike:
        if d:
            hand, ang = (cx + d * 6.6, r.sh_y + 2.6), (52 if d > 0 else 128)
            arc = (cx + d * 3.0, r.sh_y + 3.0, 19.0) + ((306, 402) if d > 0 else (234, 138))
        elif r.back:
            hand, ang, beyond, k = (cx + f * 4.0, r.waist_y + 0.8), (166 if s > 0 else 14), True, 0.76
            arc = (cx, r.sh_y + 2.0, 19.0) + ((350, 198) if s > 0 else (190, 342))
        else:
            hand, ang, k = (cx + s * 1.8, r.waist_y + 1.0), 90 + s * 38, 0.7
            arc = (cx + s * 3.0, r.sh_y + 2.5, 18.0) + ((-52, 118) if s > 0 else (232, 62))
    elif d:
        hand, ang = (cx + d * 3.6, r.hip_y - 3.4 - b * 0.5), -90 + d * (52 - b * 4)
    else:
        hand, ang = (cx + s * (r.sh_w + 3.6), r.hip_y - 2.4 - b * 0.6), -90 + s * (14 + b * 3)
    grip2 = second_grip(hand, ang, 3.4)

    def sword():
        if arc:
            slash(draw, arc[0], arc[1], arc[2], arc[3], arc[4], DK_ARC, width=5.0, rim=DK_ARC_RIM)
        _dk_runeblade(draw, hand[0], hand[1], ang, (s if not d else d), length, k, pulse, lit_up=p.strike)

    def vambrace(side, pts):
        _, e, w, _ = pts
        cel(draw, Limb([((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0), (w[0], w[1])], [2.9, 2.7]),
            DK_PLATE if r.near(side) else shade(DK_PLATE, 0.6), sh=(0.5, 0.3), lw=0.8)

    def arm(side):
        """One arm, without its hand: to the sword's grip, to the hilt behind it, or hanging."""
        if side == s or two:
            to = hand if side == s else grip2
            pts = arm_to(r, side, to[0], to[1])
            rig_arm_to(r, draw, side, to[0], to[1], DK_ARMOR, hand=False)
            vambrace(side, pts)
            return pts[3]
        pts = arm_pts(r, side)
        rig_arms(r, draw, DK_ARMOR, DK_PLATE, hands=False, sides=(side,))
        vambrace(side, pts)
        return pts[3]

    hands = {}
    _dk_cape(r, draw, "under")
    if beyond:
        sword()
        hands[s] = arm(s)                                        # across his front: behind him, from here
        hands[f] = arm(f)
    if d:
        hands[-d] = arm(-d)
        _dk_gauntlet(r, draw, -d, hands[-d])
    _dk_legs(r, draw)
    rig_torso(r, draw, DK_ARMOR)
    # tassets over the hips, in the lighter plate, and the belt over them
    for side in ((-1, 1) if not d else (d,)):
        tx = cx + side * (r.hip_w - 2.6) if not d else cx + d * 0.6
        cel(draw, Poly([(tx - 3.6, r.waist_y + 1.8), (tx + 3.6, r.waist_y + 1.8), (tx + 3.2 + side * 0.8, r.hip_y + 3.2),
                        (tx + side * 0.6, r.hip_y + 4.6), (tx - 3.2 + side * 0.8, r.hip_y + 3.2)]), DK_PLATE, sh=(0.8, 0.6), lw=0.8)
    if not r.back:
        skull(draw, cx + d * 2.4, r.sh_y + 3.0, 3.3, 3.0, d, glow=None, bone=DK_MASK, teeth=False)
    rig_belt(r, draw, DK_RED, buckle=DK_MASK)
    for side in _sides(r):
        if side not in hands:
            hands[side] = arm(side)
    _dk_cape(r, draw, "over")
    if r.back:
        # the skull again, bigger, on the cape
        skull(draw, cx + r.wind * 0.5, r.sh_y + 7.4, 4.4, 4.0, 0, glow=None, bone=DK_MASK, teeth=False)
    # pauldrons: big, rimmed in silver, a spike standing off each
    for side in _sides(r):
        sx, sy = r.shoulder(side)
        if d:
            hornx, horny, out = sx - d * 1.6, sy - 0.4, -d
        else:
            hornx, horny, out = sx + side * 4.4, sy - 1.6, side
        cel(draw, Poly([(hornx - out * 1.2, horny - 0.6), (hornx + out * 2.4, horny + 0.8), (hornx + out * 5.0, horny - 6.6)]), DK_SPIKE,
            sh=(0.6, 0.0), lw=0.8)
        pauldron(r, draw, side, DK_PLATE, trim=DK_STEEL, size=1.22, out=1.6 if not d else None, drop=0.6 if not d else None)
    _dk_helm(r, draw, glare=1.0 if p.strike else (0.5 if p.ready else (0.0, 0.0, 0.35)[t]))
    if not beyond:
        sword()
    for side in _sides(r):
        if not beyond:
            _dk_gauntlet(r, draw, side, hands[side])


# ===================================================================
# SHADOWFIEND (40) -- a horned, winged little demon with a third eye
#
# A fiend out of the dark, in a fantasy MMO's dress for a demon: horns of
# bone curving up off its head, bat wings with magenta webs, dark bracers
# with a spur of bone off each, dark hands and feet with pale claws, a
# wine-dark loincloth hung from a belt with an eye of bone for its buckle, a
# ridge of spikes down its skull and spine, a spaded tail, and in its brow the
# third eye, alight. It walks on two legs: nothing here drifts.
# Standing, its wings stir, the tail's spade flicks and the third eye swells
# and dims. To attack it hunches, wings mantled up round it, and gathers its
# light between its claws, the third eye blazing ("ready"); then it throws its
# arms and wings wide and the eye is gone from its brow, flown: the death bolt
# the game then flies, an eye on little bat wings ("strike").
# ===================================================================

from sprite_base import clipped, torso_shape  # noqa: E402  (this block's own: the file's import list is shared)

SF_SKIN = (88, 54, 114)
SF_DARK = (50, 30, 70)          # its hands, its shins and hooves, the bracers: the body's violet gone to shadow
SF_BELLY = (132, 88, 156)
SF_WING = (56, 34, 74)          # the wings' bones
SF_WEB = (168, 52, 136)         # the membrane between them: a magenta off the body's violet, so that the
#                                 wings are wings and not more of the body with a line round it
SF_CLOTH = (118, 28, 74)        # the loincloth
SF_GLOW = (255, 96, 214)
SF_HORN = (232, 222, 206)
SF_HORN_LINE = (150, 128, 130)  # horn and spine are lined in a mid tone: in the kit's ink a pale horn was mostly line
SF_FIRE = ((150, 36, 128), (240, 92, 204), (255, 206, 242))   # the death bolt's light


def _sf_wing(draw, bx, by, s, flap, k=1.0, fold=0.0):
    """One bat wing from its root at (bx, by), spread to `s`: the arm up to
    the wrist, three fingers down from it, the membrane scalloped between
    their tips. `flap` lifts the whole hand of it (on the strides, and high in a
    blow); `fold` (0 to 1) draws its fingers in toward the body, mantled."""
    z = 1.0 - fold * 0.44

    def at(u, v):
        return (bx + s * u * k * z, by + v * k)
    root, foot = at(-0.6, -1.4), at(0.6, 6.2)
    wrist = at(11.0, -8.6 - flap * 3.0)
    f1 = at(17.2 + flap * 0.8, -2.6 - flap * 3.4)
    f2 = at(13.6 + flap * 0.4, 4.8 - flap * 2.4)
    f3 = at(7.8, 7.8 - flap * 1.2)
    arm = bez(root, at(5.0, -7.8 - flap * 2.0), wrist, 4)
    edge = arm + bez(wrist, at(16.4 + flap * 0.6, -7.4 - flap * 3.0), f1, 4)[1:]
    edge += bez(f1, at(12.6, -0.4 - flap * 2.6), f2, 4)[1:]
    edge += bez(f2, at(9.4, 3.2 - flap * 1.6), f3, 4)[1:]
    edge += bez(f3, at(3.8, 4.4 - flap * 0.6), foot, 4)[1:]
    cel(draw, Poly(edge), SF_WEB, sh=(0.8, 0.8))
    for tip in (f1, f2, f3):
        stroke(draw, [wrist, (wrist[0] + (tip[0] - wrist[0]) * 0.9, wrist[1] + (tip[1] - wrist[1]) * 0.9)], 0.9, SF_WING)
    cel(draw, Poly([(wrist[0] - 0.9 * k, wrist[1] + 0.4), (wrist[0] + 0.9 * k, wrist[1] + 0.4), (wrist[0] + s * 0.8 * k, wrist[1] - 2.8 * k)]),
        SF_HORN, sh=None, lw=0.5, line_color=SF_HORN_LINE)
    cel(draw, Limb(arm, [1.6 * k, 1.5 * k, 1.4 * k, 1.3 * k, 1.2 * k], cap0=True), SF_WING, sh=None)


def _sf_tail(draw, root, ctrl, end):
    """The tail from the base of his spine to its spade: thick enough, and the
    spade big enough, to still be there at game size."""
    path = bez(root, ctrl, end, 6)
    ang = math.degrees(math.atan2(path[-1][1] - path[-2][1], path[-1][0] - path[-2][0]))
    spade = Poly(xform([(-0.8, 0.0), (0.2, -3.0), (5.8, 0.0), (0.2, 3.0)], end[0], end[1], ang))
    blob(draw, [Limb(path, [2.0, 1.9, 1.7, 1.5, 1.3, 1.1, 1.0]), spade], SF_SKIN, sh=(0.5, 0.6))


def _sf_horn(draw, x, y, s, far=False, lean=0.0):
    """One horn rooted at (x, y): a thick crescent, out toward `s`, up, and in
    again at its point; `lean` tips it over toward `s` (swept back, in
    profile). (It was a stroke with a kink in it that dipped at the tip: an
    antenna.)"""
    col = SF_HORN if not far else shade(SF_HORN, 1.3)
    path = bez((x - s * 0.6, y + 1.2), (x + s * 6.8, y - 0.2), (x + s * 6.4, y - 6.0), 5) + \
        bez((x + s * 6.4, y - 6.0), (x + s * 6.0, y - 9.8), (x + s * 2.8, y - 11.4), 4)[1:]
    if lean:
        c, sn = math.cos(math.radians(lean * s)), math.sin(math.radians(lean * s))
        path = [(x + (px - x) * c - (py - y) * sn, y + (px - x) * sn + (py - y) * c) for (px, py) in path]
    n = len(path) - 1
    cel(draw, Limb(path, [2.8 - 2.5 * (i / float(n)) ** 1.2 for i in range(n + 1)], cap=False), col, sh=(0.5, 0.6),
        line_color=SF_HORN_LINE, lw=0.8)


def _sf_spine(draw, x, y, ang=-90.0, k=1.0):
    """One spike of the ridge down the back of his head and his back, and off a shoulder or a bracer."""
    cel(draw, Poly(xform([(-0.9, -1.5), (2.8, 0.0), (-0.9, 1.5)], x, y, ang, k)), SF_HORN, sh=None, lw=0.6,
        line_color=SF_HORN_LINE)


def _sf_bolt(draw, x, y, ang, k=1.0, view="side"):
    """The death bolt: its third eye, flown on little bat wings of its own, its light streaming
    behind it. `view` is how it is seen: "side" flying along `ang`, "at" coming at the camera (it
    looks at us), "away" going from it (the back of it, and no eye to see)."""
    def at(pts):
        return xform(pts, x, y, ang, k)

    if view != "at":
        tail = at([(-2.0, 0.0)])[0]
        gout(draw, tail[0], tail[1], ang + 180.0, 8.5 * k, 2.4 * k, SF_FIRE, strength=0.9)
    else:
        glow(draw, x, y, 6.4 * k, SF_GLOW, 0.9)
    wing = [(0.4, 2.0), (-1.6, 5.4), (1.4, 7.8), (1.2, 5.8), (3.4, 6.2), (2.6, 4.4), (4.4, 3.4), (1.8, 1.6)]
    for side in (-1, 1):
        cel(draw, Poly(xform(wing, x, y, ang if view != "at" else -90.0, k, side)), SF_WING, sh=None, lw=0.7, line_color=(28, 14, 40))
    ball = Poly(at(arc_pts(0.0, 0.0, 3.1, 3.0, 0, 360, 18)[:-1]))
    if view == "away":
        cel(draw, ball, SF_FIRE[1], sh=(0.8, 0.8), tone=SF_FIRE[0], lw=0.8)
        return
    cel(draw, ball, (255, 226, 244), sh=(0.6, 0.6), tone=(240, 168, 216), line_color=SF_FIRE[0], lw=0.8)
    look = 0.9 if view == "side" else 0.0
    Poly(at(arc_pts(look, 0.0, 2.0, 2.1, 0, 360, 14)[:-1])).draw(draw, fill=SF_GLOW)
    if view == "side":
        Poly(at(arc_pts(look + 0.3, 0.0, 0.6, 1.7, 0, 360, 10)[:-1])).draw(draw, fill=VOID)
    else:
        Ell(x, y, 0.65 * k, 1.8 * k).draw(draw, fill=VOID)
    g = at([(look - 0.8, -1.0)])[0] if view == "side" else (x - 0.9 * k, y - 1.0 * k)
    Ell(g[0], g[1], 0.55 * k, 0.55 * k).draw(draw, fill=(255, 255, 255))


def draw_shadowfiend(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.12, main=0)        # it places its own arms
    p, d, cx = r.pose, r.d, r.cx
    t, b = p.t, r.breath
    walk = p.kind == "walk"
    flap = [0.0, 1.0, 0.0, 1.0][frame] if walk else (1.2 if p.ready else (2.0 if p.strike else b * 0.7))
    fold = 0.6 if p.ready else (-0.1 if p.strike else 0.0)
    wag = [0.0, 1.0, 0.0, -1.0][frame] if walk else ((0.0, 0.9, 1.6)[t] if p.idle else (-1.2 if p.ready else (2.6 if p.strike else 0.0)))
    fire = 1.0 if p.ready else (0.0, 0.3, 0.7)[t]                # how bright the third eye burns
    m = -1 if r.back else 1            # his left is the right of the picture head-on, its left from behind
    s = -m if not d else d             # the side the bolt flies off to, head-on and from behind: not the tail's
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    top = hy - ry

    # --- where its claws are: hanging; cupped round its light; thrown wide (ahead, in profile) ---
    to, orb, bolt = {}, None, None
    if p.ready:
        if d:
            to = {d: (cx + d * 7.6, r.sh_y + 4.6), -d: (cx + d * 6.6, r.sh_y + 0.8)}
            orb = (cx + d * 10.6, r.sh_y + 2.6)
        elif r.back:
            to = {1: (cx + 2.6, r.sh_y + 4.6), -1: (cx - 2.6, r.sh_y + 4.6)}
        else:
            to = {1: (cx + 4.2, r.sh_y + 5.4), -1: (cx - 4.2, r.sh_y + 5.4)}
            orb = (cx, r.sh_y + 4.4)
    elif p.strike:
        if d:
            to = {d: (cx + d * 9.6, r.sh_y + 5.0), -d: (cx + d * 8.8, r.sh_y + 1.0)}
            bolt = (cx + d * 19.0, r.sh_y + 2.8, 0.0 if d > 0 else 180.0, 1.05, "side")
        elif r.back:
            to = {1: (cx + r.sh_w + 6.0, r.sh_y + 1.4), -1: (cx - r.sh_w - 6.0, r.sh_y + 1.4)}
            # up past its head, clear of the wing thrown up under it and of the horn
            bolt = (hx + s * (rx + 5.4), hy - 7.6, -90.0 + s * 12, 0.86, "away")
        else:
            to = {1: (cx + r.sh_w + 6.0, r.sh_y + 2.6), -1: (cx - r.sh_w - 6.0, r.sh_y + 2.6)}
            bolt = (cx + s * 11.6, r.hip_y + 2.6, 90.0, 1.3, "at")

    def wings():
        if d:
            _sf_wing(draw, cx - d * 3.0, r.sh_y - 1.0, -d, flap, 1.0, fold)
        else:
            for side in (-1, 1):
                _sf_wing(draw, cx + side * 2.6, r.sh_y - 1.0, side, flap, 1.12, fold)

    def tail():
        if d:
            _sf_tail(draw, (cx - d * 3.4, r.hip_y + 0.4), (cx - d * 12.0, r.hip_y + 8.0 + wag),
                     (cx - d * (13.4 + wag * 0.3), r.hip_y + 2.6 - wag * 1.6))
        else:
            x0, cy0 = (0.0, 6.4) if r.back else (4.0, 9.0)
            _sf_tail(draw, (cx + m * x0, r.hip_y + 0.2), (cx + m * (x0 + 8.0), r.hip_y + cy0 + wag),
                     (cx + m * (14.4 + wag * 0.3), r.hip_y + 3.0 - wag * 1.6))

    def arm(side):
        """One arm: a dark bracer with a spur of bone off it, and its clawed hand."""
        near = r.near(side)
        if side in to:
            pts = arm_to(r, side, to[side][0], to[side][1])
            rig_arm_to(r, draw, side, to[side][0], to[side][1], SF_SKIN, hand=False)
        else:
            pts = arm_pts(r, side)
            rig_arms(r, draw, SF_SKIN, SF_SKIN, sides=(side,), hands=False)
        _, e, w, h = pts
        dark = SF_DARK if near else shade(SF_DARK, 0.6)
        mx, my = (e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0
        ux, uy = h[0] - e[0], h[1] - e[1]
        ln = math.hypot(ux, uy) or 1.0
        ux, uy = ux / ln, uy / ln
        out = (side if not d else -d)
        nx, ny = (-uy, ux) if (-uy * out + ux * 0.0) > 0 else (uy, -ux)
        if near:
            _sf_spine(draw, mx + nx * 2.0, my + ny * 2.0, math.degrees(math.atan2(ny, nx)), 0.9)
        cel(draw, Limb([(mx, my), (w[0], w[1])], [2.7, 2.5]), dark, sh=(0.5, 0.3), lw=0.8)
        cel(draw, Ell(h[0], h[1], 2.4, 2.2), dark, sh=(0.5, 0.5))
        a0 = math.degrees(math.atan2(uy, ux))
        for k in (-1, 0, 1):
            Poly(xform([(1.4, -0.55), (1.4, 0.55), (3.6, 0.0)], h[0], h[1], a0 + k * 34)).draw(draw, fill=SF_HORN if near else shade(SF_HORN, 1.3))

    def legs():
        """Violet thighs, dark shins and feet, pale claws."""
        for side in ((-d, d) if d else (-1, 1)):
            (hx0, hy0), (fx, fy) = r.hip(side), r.foot(side)
            near = r.near(side)
            w0 = 2.6 * min(r.build, 1.25)
            cel(draw, Limb([(hx0, hy0), (fx, fy - 1.2)], [w0, w0 * 0.86]), SF_SKIN if near else shade(SF_SKIN, 0.6), sh=(0.9, 0.0))
            kx, ky = hx0 + (fx - hx0) * 0.46, hy0 + (fy - hy0) * 0.46
            cel(draw, Limb([(kx, ky), (fx, fy - 1.4)], [w0 * 0.98, w0 * 0.86]), SF_DARK if near else shade(SF_DARK, 0.6), sh=(0.8, 0.0))
            cel(draw, Ell(fx + d * 0.9, fy + 0.1, 2.7, 1.6), SF_DARK if near else shade(SF_DARK, 0.6), sh=(0.0, 0.6))
            for k in ((-1, 0, 1) if not d else (0, 1)):          # its claws (a hoof of bone was a white shoe)
                tx = fx + (k * 1.5 if not d else d * (1.6 + k * 1.5))
                Poly([(tx - 0.6, fy + 0.2), (tx + 0.6, fy + 0.2), (tx + d * 0.5, fy + 1.9)]).draw(
                    draw, fill=SF_HORN if near else shade(SF_HORN, 1.3))

    # head-on and in profile the wings and the tail are behind him
    if not r.back:
        wings()
        tail()
    else:
        if p.ready:                      # from behind, what it gathers shows as a light round it
            glow(draw, cx, r.sh_y + 4.0, 11.0, SF_GLOW, 0.9)
            for side in (-1, 1):
                arm(side)
    if d:
        arm(-d)
    legs()
    rig_torso(r, draw, SF_SKIN)
    if not r.back:
        # the paler belly, kept inside the body (in profile it stood out of his chest as a bump)
        clipped(draw, torso_shape(r), lambda l: Ell(cx + d * 3.0, r.waist_y - 1.4, 4.2, 4.4).draw(l, fill=SF_BELLY))
    # a loincloth hung from a dark belt, an eye of bone for its buckle
    by = r.waist_y + 1.0
    if d:
        cloth = Poly([(cx + d * 0.6, by + 1.4), (cx + d * 5.0, by + 1.4), (cx + d * (5.4 + r.wind * 0.4), r.hip_y + 5.0),
                      (cx + d * (3.4 + r.wind * 0.4), r.hip_y + 6.6), (cx + d * 1.2, r.hip_y + 4.4)])
    else:
        cloth = Poly([(cx - 3.4, by + 1.4), (cx + 3.4, by + 1.4), (cx + 4.0 + r.wind * 0.4, r.hip_y + 4.6), (cx + 1.4 + r.wind * 0.4, r.hip_y + 3.6),
                      (cx + r.wind * 0.5, r.hip_y + 6.8), (cx - 1.4 + r.wind * 0.4, r.hip_y + 3.6), (cx - 4.0 + r.wind * 0.4, r.hip_y + 4.6)])
    cel(draw, cloth, SF_CLOTH, sh=(0.9, 0.0))
    rig_belt(r, draw, SF_DARK, buckle=SF_HORN)
    if not r.back:
        Ell(cx + d * 3.2, by + 1.1, 0.7, 0.9).draw(draw, fill=SF_GLOW)
    if d:
        arm(d)
    elif not (r.back and p.ready):
        for side in (-1, 1):
            arm(side)
    if r.back:
        # ...and from behind they lie over his back, a ridge of spikes down his spine between them
        wings()
        tail()
        for i, y in enumerate((r.sh_y + 2.6, r.sh_y + 6.6)):
            _sf_spine(draw, cx, y, -90.0, 0.9 - i * 0.1)
    if d:
        _sf_horn(draw, hx - d * 1.8, top + 1.0, -d, far=True, lean=10.0)
        for a in (-34.0, 0.0, 34.0):
            nx, ny = -d * math.cos(math.radians(a)), math.sin(math.radians(a))
            _sf_spine(draw, hx + nx * (rx - 0.7), hy - 0.6 + ny * (ry - 0.7), math.degrees(math.atan2(ny - 0.25, nx)))
    head_skull(r, draw, SF_SKIN, ears=False)
    if d:
        _sf_horn(draw, hx - d * 6.6, top + 2.6, -d, lean=10.0)
    else:
        for side in (-1, 1):
            _sf_horn(draw, hx + side * (rx - 3.4), top + 2.6, side)
    if r.back:
        for i, y in enumerate((top + 5.6, top + 10.6, top + 15.6)):
            _sf_spine(draw, hx, y, -90.0, 1.1 - i * 0.1)
    else:
        e1, e2, ey, mx, my = face_anchor(r)
        for side, ex in (((-1, e1), (1, e2)) if not d else ((-d, e1), (d, e2))):
            w = 1.0 if not d or side == -d else 0.7
            ms_eye(draw, ex, ey, 4.0 * w, 5.0, SF_GLOW, (float(d), 0.0), "sharp", glow=None, skin=SF_SKIN, side=side,
                   lash=(30, 16, 40))
        # the third eye on the brow: alight, blazing as it gathers, and shut once it has flown
        tx3 = hx + d * 3.8
        if p.strike:
            stroke(draw, [(tx3 - 1.9, hy - 4.6), (tx3, hy - 3.8), (tx3 + 1.9, hy - 4.6)], 0.9, (30, 16, 40))
        else:
            glow(draw, tx3, hy - 4.4, 3.4 + fire * 2.6, SF_GLOW, 0.7 + fire * 0.25, rings=2)
            Ell(tx3, hy - 4.5, 2.0 + fire * 0.3, 2.7 + fire * 0.3).draw(draw, fill=VOID)
            Ell(tx3, hy - 4.4, 1.3 + fire * 0.4, 1.8 + fire * 0.4).draw(draw, fill=SF_GLOW)
            Ell(tx3, hy - 4.4, 0.4, 1.3).draw(draw, fill=(60, 16, 60) if fire < 0.9 else (255, 236, 250))
        if p.strike:
            # a roar: the mouth wide, its fangs in it
            Ell(mx, my + 0.4, 2.2, 1.8).draw(draw, fill=(70, 18, 50))
            for k in (-1, 1):
                Poly([(mx + k * 1.3 - 0.5, my - 0.9), (mx + k * 1.3 + 0.5, my - 0.9), (mx + k * 1.3, my + 0.9)]).draw(draw, fill=(255, 255, 255))
        else:
            ms_mouth(draw, mx, my, "fangs", SF_SKIN, 1.2)
    # --- what it gathers, and what it throws ---
    if orb is not None:
        glow(draw, orb[0], orb[1], 6.0, SF_GLOW, 0.9)
        flare(draw, orb[0], orb[1], 2.6, SF_FIRE)
    if bolt is not None:
        _sf_bolt(draw, bolt[0], bolt[1], bolt[2], bolt[3], bolt[4])


# ===================================================================
# POLTERGEIST (41) -- a sheet ghost sticking its tongue out, crockery flying
#
# The one ghost here that is funny: an old bed sheet with two eyes, a patch
# sewn on its back, its tongue out, and the house's blue-and-white china
# hanging in the air beside it, a teacup at one stub of an arm and a plate at
# the other, each in the pale light of whatever has hold of it. It hangs
# over the ground and never touches it. Standing, it rides up and down on its
# breath, the hem ripples, and the cup and the plate bob against each other.
# To attack it swells and hoists the cup high (low and toward us, from
# behind), its eyes narrowed and its tongue in for once ("ready"), then
# flings it with its tongue right out: the crockery the game then flies,
# tumbling, tea and ectoplasm trailing it ("strike").
# ===================================================================

from sprite_base import carry as _pg_carry  # noqa: E402  (this block's own: the file's import list is shared)

PG_SHEET = (246, 246, 252)
PG_SH = (188, 198, 234)        # the sheet's shadow side: blue enough to be darker than snow and sand
PG_CHINA = (92, 140, 236)      # blue-and-white china, as the cup and the plate it throws in a match are
PG_CHINA_LINE = (52, 78, 160)
PG_PATCH = (150, 198, 242)
PG_AURA = (176, 168, 255)      # the light of what has hold of the china: the game's haunted violet
PG_ECTO = ((132, 120, 236), (190, 184, 255), (244, 242, 255))   # what a flung cup trails
PG_TEA = (156, 96, 56)


def _pg_at(pts, x, y, tilt, mx=1.0, k=1.0):
    """Local points (u right, v down) scaled by `k`, turned by `tilt` degrees and moved to (x, y);
    mx = -1 mirrors."""
    a = math.radians(tilt)
    c, s = math.cos(a), math.sin(a)
    return [(x + (u * mx * c - v * s) * k, y + (u * mx * s + v * c) * k) for (u, v) in pts]


def _pg_cup(draw, x, y, tilt, mx=1.0, k=1.0):
    """A teacup, 9 units across with its handle: big enough to be a teacup at game size. (The
    three things that flew round it were 5 units and less: a battery, a flag and a stick.)"""
    def at(pts):
        return _pg_at(pts, x, y, tilt, mx, k)

    cel(draw, Limb(at(arc_pts(3.9, 0.1, 1.9, 1.8, -80, 80, 8)), 0.6 * k), PG_CHINA, sh=None, line_color=PG_CHINA_LINE, lw=0.6)
    cel(draw, Poly(at([(-1.7, 2.4), (1.7, 2.4), (2.0, 3.5), (-2.0, 3.5)])), PG_CHINA, sh=None, line_color=PG_CHINA_LINE, lw=0.7)
    bowl = Poly(at([(-3.8, -2.2), (3.8, -2.2), (3.4, 0.6), (2.3, 2.7), (-2.3, 2.7), (-3.4, 0.6)]))
    cel(draw, bowl, PG_CHINA, sh=None, line_color=PG_CHINA_LINE, lw=0.8,
        regions=[(Poly(at([(-5, -0.5), (5, -0.5), (5, 0.9), (-5, 0.9)])), PG_SHEET)])
    cel(draw, Poly(at(arc_pts(0.0, -2.2, 3.8, 1.25, 0, 360, 18))), PG_SHEET, sh=None, line_color=PG_CHINA_LINE, lw=0.7)
    Poly(at(arc_pts(0.0, -2.1, 2.7, 0.7, 0, 360, 14))).draw(draw, fill=PG_TEA)


def _pg_plate(draw, x, y, tilt):
    """A plate, tipped toward the camera: white with a blue ring, lined in blue (in the kit's
    slate a white disc beside a white ghost was a second, smaller ghost)."""
    def ring(rx, ry):
        return Poly(_pg_at(arc_pts(0.0, 0.0, rx, ry, 0, 360, 22), x, y, tilt))

    cel(draw, ring(4.9, 3.3), PG_SHEET, sh=(0.0, 0.7), tone=PG_SH, line_color=PG_CHINA_LINE, lw=0.8)
    ring(3.5, 2.2).draw(draw, fill=PG_CHINA)
    ring(2.5, 1.45).draw(draw, fill=PG_SHEET)


def _pg_flung(draw, x, y, ang, tilt, mx=1.0, k=1.0, trail=9.0):
    """The cup, flung: tumbling at (x, y) along `ang`, ectoplasm streaming back off it and its tea
    slopping out behind."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    if trail:
        comet(draw, x - ux * 1.0 * k, y - uy * 1.0 * k, ang, trail * k, 3.0 * k, PG_ECTO, strength=0.9)
    glow(draw, x, y, 7.0 * k, PG_AURA, 0.9)
    for (back, off, z) in ((6.4, -2.6, 1.0), (9.0, 1.8, 0.75)):
        dx, dy = x - ux * back * k - uy * off * k, y - uy * back * k + ux * off * k
        cel(draw, Ell(dx, dy, 0.95 * z * k, 1.2 * z * k), PG_TEA, sh=None, lw=0.5)
    _pg_cup(draw, x, y, tilt, mx, k)


def draw_poltergeist(draw, ox, oy, direction, frame):
    m = _pg_carry(direction)                                    # it draws every pose itself
    p, d = m.p, m.d
    back = direction == UP
    t = p.t
    walk = p.kind == "walk"
    # it hangs in the air: up with the breath, swelling up as it winds back, down into the throw
    bob = [0, -2, -3, -1][frame] - 1.4 * p.breath - (1.2 if p.ready else 0.0) + (0.8 if p.strike else 0.0)
    base = oy + 54 + bob
    cx = ox + 32 + m.lunge * 0.5
    wave = [0.0, 1.0, 0.0, -1.0][frame] if walk else ((0.0, 0.6, 1.1)[t] if p.idle else (-0.8 if p.ready else (1.6 if p.strike else 0.0)))
    sq = 0.8 if p.ready else (-0.7 if p.strike else 0.0)        # squashed to wind up, stretched in the throw
    rx, ry = 12.4 + sq, 13.0 - sq * 1.3
    lean = m.lean * 1.2
    hem_y = base - 3.0
    k = d or 1
    s = -1 if back else 1                                       # the cup's side head-on: its left hand
    swell = (0.0, 0.5, 1.0)[t] if p.idle else (1.0 if p.acting else 0.0)

    # --- where its two stubs of arms reach, and where the cup and the plate hang, by pose ---
    cup_bob, plate_bob = ([0.0, -1.4, -0.4, 1.0][frame], [0.4, 1.4, 0.0, -1.2][frame]) if walk else \
        ((0.0, -0.9, -1.6)[t], (0.4, 1.1, 1.7)[t])
    cup_tilt, plate_tilt = ([-10, 6, 14, -2][frame], [12, -4, -14, 2][frame]) if walk else ((-10, -3, 5)[t], (12, 6, -1)[t])
    flung = None
    if d:
        plate = (cx - d * 17.4, base - 30.6 + plate_bob, -d * (16 + plate_tilt))
        cup = (cx + d * 18.2, base - 21.6 + cup_bob, d * (8 + cup_tilt), d, 1.0)
        arm_pts_ = [(cx + d * 8.0, base - 10.6), (cx + d * 13.2, base - 11.4), (cx + d * 16.0, base - 13.6 - wave)]
        if p.ready:                                             # hoisted high ahead of its brow
            cup = (cx + d * 13.6, base - 39.4, -d * 24, d, 1.05)
            arm_pts_ = [(cx + d * 8.4, base - 17.0), (cx + d * 12.6, base - 25.0), (cx + d * 13.2, base - 32.6)]
            plate = (cx - d * 17.0, base - 27.0, -d * 34)
        elif p.strike:
            # (level with its mouth, the cup was being drunk from: low, under its tongue, and clear of the hand)
            cup, flung = None, (cx + d * 19.6, base - 7.6, 10.0 if d > 0 else 170.0, d * 62, d, 0.92, 7.0)
            arm_pts_ = [(cx + d * 8.6, base - 11.6), (cx + d * 11.6, base - 10.2), (cx + d * 13.4, base - 8.0)]
            plate = (cx - d * 17.6, base - 32.4, -d * 4)
        arms = [arm_pts_]
    else:
        plate = (cx - s * 18.2, base - 23.6 + plate_bob, -s * plate_tilt)
        cup = (cx + s * 18.0, base - 24.4 + cup_bob, s * cup_tilt, s, 1.0)
        arms = {sd: [(cx + sd * 10.0, base - 15.0), (cx + sd * 14.2, base - 15.6 - wave * sd * 0.5),
                     (cx + sd * 16.6, base - 17.8 - wave * sd)] for sd in (-1, 1)}
        if p.ready and back:                                    # drawn back toward us: low, and big
            cup = (cx + s * 17.0, base - 11.6, s * 30, s, 1.15)
            arms[s] = [(cx + s * 10.0, base - 13.0), (cx + s * 13.6, base - 9.6), (cx + s * 15.0, base - 6.4)]
        elif p.ready:                                           # hoisted high beside its head
            cup = (cx + s * 17.2, base - 36.6, s * 26, s, 1.05)
            arms[s] = [(cx + s * 10.4, base - 18.0), (cx + s * 14.8, base - 24.0), (cx + s * 16.2, base - 30.2)]
        elif p.strike and back:                                 # away up the screen: small, beside its head
            cup, flung = None, (cx + s * 17.6, base - 36.6, -90.0 + s * 10, s * 150, s, 0.8, 8.0)
            arms[s] = [(cx + s * 10.4, base - 18.0), (cx + s * 14.6, base - 23.6), (cx + s * 16.0, base - 28.6)]
        elif p.strike:                                          # at the camera: big, low and off to its side
            cup, flung = None, (cx + s * 13.4, base - 7.4, 90.0 - s * 30, s * 118, s, 1.3, 0.0)
            arms[s] = [(cx + s * 9.6, base - 13.6), (cx + s * 13.0, base - 12.4), (cx + s * 15.4, base - 13.4)]
        if p.acting:
            plate = (cx - s * 18.6, base - 26.0 - (2.0 if p.strike else 0.0), -s * (20 if p.ready else -16))
        arms = [arms[-1], arms[1]]

    # The sheet, and the two stubs of arms under it, as one mass with one line round it (the arms
    # were outlined triangles laid on the sheet). Head-on the arms are held up and out, under the
    # things it is floating; in profile it leans into its flight, the hem trailing behind it,
    # with one arm out ahead and well under the mouth (level with the mouth it was a beak).
    if d:
        prof = arc_pts(-0.6 + lean * d, base - 24.0, rx, ry, 180, 360, 30)
        prof += [(12.0 + lean * d * 0.6, base - 12.0), (11.2 + wave * 0.4, hem_y), (7.2, hem_y + 2.2 + wave * 0.5), (3.0, hem_y - 0.6),
                 (-1.4, hem_y + 2.2 - wave * 0.5), (-6.0, hem_y - 0.4), (-10.4, hem_y + 2.0 + wave * 0.5),
                 (-16.2 - wave * 0.6, hem_y - 1.4 + wave * 0.8), (-13.8 + lean * d * 0.6, base - 11.0)]
        sheet = Poly([(cx + d * u, y) for (u, y) in prof])
        folds = [Poly([(cx - d * 7.4, hem_y + 3.0), (cx - d * 5.6, base - 14.0), (cx - d * 4.4, hem_y + 3.0)]),
                 Poly([(cx + d * 1.4, hem_y + 3.0), (cx + d * 2.6, base - 11.0), (cx + d * 4.4, hem_y + 3.0)])]
    else:
        pts = arc_pts(cx, base - 24.0, rx, ry, 180, 360, 30)
        pts += [(cx + rx + 0.4, base - 12.0), (cx + 12.0 + wave, hem_y)]
        for i in range(1, 6):
            u = i / 6.0
            pts.append((cx + 12.0 + wave - 24.0 * u, hem_y + (2.2 if i % 2 else -0.6) + (wave * 0.6 if i % 2 else 0)))
        pts += [(cx - 12.0 + wave, hem_y), (cx - rx - 0.4, base - 12.0)]
        sheet = Poly(pts)
        folds = [Poly([(cx - 5.6 + wave, hem_y + 3.0), (cx - 3.6, base - 13.0), (cx - 2.4 + wave, hem_y + 3.0)]),
                 Poly([(cx + 2.4 + wave, hem_y + 3.0), (cx + 4.4, base - 15.0), (cx + 5.8 + wave, hem_y + 3.0)])]
    # what has hold of the china lights it: behind everything, so the light is round the thing
    if cup is not None:
        glow(draw, cup[0], cup[1], 6.6 + swell * 1.6, PG_AURA, 0.8)
    glow(draw, plate[0], plate[1], 6.4 + (1.0 - swell) * 1.2, PG_AURA, 0.8)
    blob(draw, [sheet] + [Limb(a, [2.6, 2.1, 1.5]) for a in arms], PG_SHEET, sh=(2.1, 1.5), tone=PG_SH,
         regions=[(f, PG_SH) for f in folds])
    if back:
        # a patch sewn on the back of it: an old bed sheet, and something to see from behind
        px, py = cx + 3.6, base - 15.6
        patch = Poly([(px - 3.3, py - 2.9), (px + 3.1, py - 3.3), (px + 3.5, py + 2.7), (px - 3.0, py + 3.1)])
        cel(draw, patch, PG_PATCH, sh=(0.0, 0.0), line_color=PG_CHINA_LINE, lw=0.6)
        for (u0, v0, u1, v1) in ((-4.3, -1.6, -2.6, -1.6), (-4.2, 1.2, -2.5, 1.2), (2.6, -1.8, 4.3, -1.8), (2.8, 1.0, 4.5, 1.0),
                                 (-1.4, -4.2, -1.4, -2.4), (1.4, -4.4, 1.4, -2.6), (-1.2, 2.2, -1.2, 4.0), (1.6, 2.0, 1.6, 3.8)):
            stroke(draw, [(px + u0, py + v0), (px + u1, py + v1)], 0.55, PG_CHINA_LINE)
        # and a darn, further up
        qx, qy = cx - 5.0, base - 26.0
        for i in range(3):
            stroke(draw, [(qx - 1.6 + i * 1.6, qy - 1.4), (qx - 1.0 + i * 1.6, qy + 1.4)], 0.55, PG_CHINA_LINE)
        stroke(draw, [(qx - 2.4, qy), (qx + 2.6, qy - 0.2)], 0.55, PG_CHINA_LINE)
    else:
        fx = cx + d * 4.0 + lean * (1.0 if d else 0.0)
        ey = base - 24.0 - sq * 0.4
        iris = (70, 70, 110)
        mood = "sharp" if p.ready else ("wide" if p.strike else "bright")
        if d:
            # the near eye whole, the far one narrow at the leading edge (they were the other way round)
            ms_eye(draw, fx + d * 3.8, ey, 2.8, 5.0, iris, (float(d), 0.0), mood, skin=PG_SHEET, side=d)
            ms_eye(draw, fx - d * 2.4, ey, 4.0, 5.4, iris, (float(d), 0.0), mood, skin=PG_SHEET, side=-d)
            Ell(fx - d * 6.2, ey + 3.6, 1.7, 0.85).draw(draw, fill=(255, 190, 202))
        else:
            for side in (-1, 1):
                ms_eye(draw, fx + side * 4.6, ey, 4.0, 5.4, iris, (0.0, 0.0), mood, skin=PG_SHEET, side=side)
                Ell(fx + side * 7.2, ey + 3.4, 1.7, 0.85).draw(draw, fill=(255, 190, 202))
        mx, my = fx + d * 1.6, ey + 5.4
        line = shade(PG_SH, 1.8)
        if p.ready:
            # its tongue in for once: a crooked grin
            stroke(draw, [(mx - 2.6, my - 0.2), (mx - 0.6, my + 0.7), (mx + 2.8, my - 1.0)], 0.8, line)
        else:
            out = 5.6 if p.strike else 3.6                      # how far its tongue is out
            wide = 1.9 if p.strike else 1.4
            if p.strike:
                Ell(mx, my + 0.2, 2.9, 1.5).draw(draw, fill=(120, 60, 96))
            else:
                stroke(draw, [(mx - 2.4, my - 0.4), (mx, my + 0.4), (mx + 2.4, my - 0.4)], 0.7, line)
            cel(draw, RRect(mx - wide, my - 0.2, mx + wide, my - 0.2 + out, wide * 0.92), (255, 122, 146), sh=None, lw=0.6)
            if p.strike:
                stroke(draw, [(mx, my + 1.2), (mx, my + out - 1.6)], 0.5, (214, 84, 116))
    # What it has floating: a teacup at its left hand and a plate at its right, bobbing against
    # each other and never across its face (they circled it a quarter turn a frame, at face
    # height: every stride one of them was on its mouth). In profile the cup is out ahead of the
    # reaching arm and the plate trails behind and above.
    _pg_plate(draw, plate[0], plate[1], plate[2])
    if cup is not None:
        _pg_cup(draw, cup[0], cup[1], cup[2], cup[3], cup[4])
    if flung is not None:
        _pg_flung(draw, flung[0], flung[1], flung[2], flung[3], flung[4], flung[5], flung[6])


UNDEAD_DRAW_FUNCTIONS = {
    'necromancer': draw_necromancer,
    'skeletonking': draw_skeletonking,
    'banshee': draw_banshee,
    'lich': draw_lich,
    'ghoul': draw_ghoul,
    'reaper': draw_reaper,
    'shade': draw_shade,
    'revenant': draw_revenant,
    'gravedigger': draw_gravedigger,
    'dullahan': draw_dullahan,
    'phantom': draw_phantom,
    'mummy': draw_mummy,
    'deathknight': draw_deathknight,
    'shadowfiend': draw_shadowfiend,
    'poltergeist': draw_poltergeist,
}


def main():
    for name, draw_func in UNDEAD_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(UNDEAD_DRAW_FUNCTIONS)} undead character sprites.")


if __name__ == "__main__":
    main()
