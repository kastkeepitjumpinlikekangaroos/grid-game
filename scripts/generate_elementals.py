#!/usr/bin/env python3
"""Elemental character sprite generators (IDs 12-26).

Fifteen elementalists, in MapleStory's style. The humans are on the shared rig
and are told apart by their silhouettes -- flame hair, an ice crown, a storm
cloud on the shoulder, a turban, a flower crown, cloud hair and a cloud to
stand on -- while the elementals themselves (Inferno, Ember, Glacier,
Avalanche, Frostbite, Mudslinger) are creatures with bodies of their own.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, FIRE, ICE, GOLD, LEATHER, STEEL, WOOD, SKIN, SKIN_TAN, HAIR_STYLES,
    Ell, Limb, Poly, RRect, arc_pts, blade, blob, bolt, cel, cloud, crystal, flame, flame_pts,
    generate_character, hand_at, head_face, head_skull, ink, leaf, lit, mix, ms_eye, ms_mouth,
    rig, rig_arms, rig_belt, rig_cape, rig_hair, rig_hand, rig_head, rig_hood, rig_legs, rig_robe,
    rig_torso, shade, sparkle, star, stroke, xform, arm_pts, face_anchor, bez, creature_setup, clipped, rot_pts,
)
from sprite_base import (  # the kit's poses, light and motion, for the elementalists redrawn in 2026-12
    arm_to, burst, gem, glow, gout, pauldron, rig_arm_to, rig_hand_at, rune, slash,
)


def _sides(r):
    return (-1, 1) if not r.d else (r.d,)


def _hold_side(r):
    """The hand that carries a staff or weapon: screen right head-on, screen
    left from behind, the leading hand in profile."""
    return (1 if not r.back else -1) if not r.d else r.d


def _staff(draw, r, side, out, top_y, color=WOOD, width=1.1):
    h = hand_at(r, side, 0.0, 0.0, out)
    x = h[0] + 0.2
    cel(draw, Limb([(x, r.base_y - 1.2), (x, top_y)], [width, width * 0.92]), color, sh=(0.5, 0.0))
    return x


# ===================================================================
# PYROMANCER (12) -- hair that is a flame, a fireball in hand
#
# A fire mage in a fantasy MMO's dress: the crimson robe under a short
# mantle whose ends flare up like tongues of flame, edged in gold with an
# ember at the throat, a gold-edged panel down the front, the hem alight.
# She carries no staff: her focus is the fire over her palm. Standing, her
# hair leans and gutters and the fireball swells and flickers; to attack
# she draws the fire back, swollen, the other hand out at her mark
# ("ready"), and thrusts her palm at it, a tongue of flame leaving it
# along her aim and her hair streaming back ("strike").
# ===================================================================

# The robe is a deep crimson and the hair a flame with its hot orange and
# yellow middle showing: they were two reds a step apart, one red column from
# crown to hem.
PYRO_ROBE = (176, 36, 54)
PYRO_HAIR = (238, 86, 36)
PYRO_TRIM = (255, 176, 56)
PYRO_MID = (255, 154, 48)
PYRO_CORE = (255, 230, 112)
PYRO_DEEP = (126, 26, 48)       # the mantle and the robe's front panel: a tone under the robe
PYRO_LIGHT = (255, 150, 50)     # the light her fire throws


def _pyro_glow(draw, x, yb, w, h, sway, drop=0.0, flip=1.0, hot=1.0):
    """The hot middle of the flame her hair rises into (the crest stands on
    (x, yb), `w` by `h`): an orange flame and a yellow heart inside it, drawn
    over the hair so that the head itself is alight. `drop` carries them down
    the back of her head when she is seen from behind; `hot` swells the heart
    (the breath's peak, a strike)."""
    Poly(flame_pts(x, yb - h * 0.1 + drop, w * 0.6, h * 0.7 + drop, sway * 0.64, -flip)).draw(draw, fill=PYRO_MID)
    Poly(flame_pts(x, yb - h * 0.16 + drop * 0.9, w * 0.32 * hot, (h * 0.4 + drop * 0.9) * hot, sway * 0.3, flip)).draw(
        draw, fill=PYRO_CORE)


def _pyro_fireball(draw, x, y, sway, flick, k=1.0):
    """The fireball over her palm: a ball of fire with its flame standing off
    it, one mass, big enough to be seen beside her at game size, in a light
    of its own. `k` swells it (gathered to throw)."""
    glow(draw, x, y - 0.6 * k, (6.6 + flick * 0.7) * k, PYRO_LIGHT, 0.85)
    blob(draw, [Ell(x, y, 3.5 * k, 3.3 * k), Poly(flame_pts(x, y + 1.8 * k, 8.6 * k, (9.4 + flick) * k, sway))], FIRE[0],
         sh=None)
    Poly(flame_pts(x, y + 1.9 * k, 5.4 * k, (6.4 + flick) * k, sway * 0.7, -1.0)).draw(draw, fill=FIRE[1])
    Ell(x, y + 0.3 * k, 2.5 * k, 2.3 * k).draw(draw, fill=FIRE[1])
    Poly(flame_pts(x, y + 1.6 * k, 2.8 * k, (4.0 + flick * 0.5) * k, sway * 0.4)).draw(draw, fill=FIRE[2])
    Ell(x, y + 0.7 * k, 1.5 * k, 1.4 * k).draw(draw, fill=FIRE[2])


def _pyro_mantle(r, draw):
    """A short mantle over the shoulders, a tone deeper than the robe, its ends flaring up and
    out like tongues of flame and its scalloped hem edged in gold; an ember at the throat."""
    cx, d = r.cx, r.d
    top = r.sh_y - 2.6
    if d:
        ln = r.lean * 0.8
        edge = [(4.8, 2.6), (4.2, 5.6), (1.5, 4.2), (-0.8, 6.6), (-3.2, 4.4), (-5.6, 5.4)]
        pts = [(-3.6, 0.0), (3.0, 0.0)] + edge + [(-8.4, -1.6), (-5.2, 1.0)]
        at = lambda u, v: (cx + ln + d * u, top + v)
    else:
        w = r.sh_w + 3.4
        edge = [(w + 0.6, 3.6), (5.6, 5.6), (2.7, 4.2), (0.0, 7.0), (-2.7, 4.2), (-5.6, 5.6), (-w - 0.6, 3.6)]
        pts = [(-4.0, 0.0), (4.0, 0.0), (w - 1.4, 0.5), (w + 2.4, -2.4)] + edge + [(-w - 2.4, -2.4), (-w + 1.4, 0.5)]
        at = lambda u, v: (cx + u, top + v)
    cel(draw, Poly([at(u, v) for (u, v) in pts]), PYRO_DEEP, sh=(1.0, 0.8))
    stroke(draw, [at(u * 0.96, v - 1.1) for (u, v) in edge], 1.3, PYRO_TRIM)
    if r.back:
        rune(draw, cx, top + 2.6, 1.7, PYRO_CORE, kind=0, width=0.8)
    else:
        # the ember that clasps it, where the hem comes to its point
        gx, gy = (cx + d * 4.0 + r.lean * 0.8, top + 4.3) if d else (cx, top + 5.7)
        gem(draw, gx, gy, 1.6, PYRO_LIGHT)


def draw_pyromancer(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, head=0.96, main=0)        # she places her own arms
    p, d, b = r.pose, r.d, r.breath
    cx, sy = r.cx, r.sh_y
    walk = p.kind == "walk"
    t = frame if walk else p.t
    # the fire's own motion: it sways with the stride, and standing it leans and gutters
    sway = (0.0, 1.0, 0.0, -1.0)[frame] if walk else (0.0, 0.8, 1.5)[p.t]
    flick = (0.0, 1.0, 0.0, 1.0)[frame] if walk else (0.0, 0.7, 1.4)[p.t]
    fs = _hold_side(r)                                          # the hand with the fire in it
    off = -fs
    # Where the fire hand is. Standing and walking it is held out from her, palm up: out to her
    # side head-on and from behind, ahead of her in profile. Drawn back for "ready" (past the
    # cheek head-on, behind the nape in profile, low toward the camera from behind), the fire
    # swollen; thrust at the mark for "strike". `other` is the empty hand, None while it hangs.
    ball_k, other = 1.0, None
    if d:
        if p.ready:
            hand, other, ball_k = (cx - d * 11.2, sy + 4.2), (cx + d * 8.8, sy + 3.2), 1.3
        elif p.strike:
            hand, other = (cx + d * 9.2, sy + 2.6), (cx - d * 6.6, sy + 7.2)
        else:
            hand = (cx + d * 8.8, sy + 8.2 - b * 0.8)
    elif r.back:
        if p.ready:
            hand, other, ball_k = (cx + fs * 11.8, r.hip_y + 0.8), (cx + off * 11.2, sy - 2.4), 1.3
        elif p.strike:
            hand, other = (cx + fs * 14.6, sy - 2.8), (cx + off * 10.4, sy + 8.8)
        else:
            hand = (cx + fs * 12.6, sy + 8.4 - b * 0.8)
    else:
        if p.ready:
            hand, other, ball_k = (cx + fs * 15.0, sy - 4.0), (cx + off * 10.4, sy + 6.6), 1.3
        elif p.strike:
            hand, other = (cx + fs * 2.6, sy + 4.6), (cx + off * 11.6, sy + 4.6)
        else:
            hand = (cx + fs * 12.6, sy + 8.4 - b * 0.8)

    def off_arm():
        if other is None:
            rig_arms(r, draw, PYRO_ROBE, SKIN, cuff=PYRO_TRIM, sides=(off,))
        else:
            rig_arm_to(r, draw, off, other[0], other[1], PYRO_ROBE, SKIN, cuff=PYRO_TRIM)

    def fire():
        """The tongue of flame her palm throws: ahead of her, at the camera, or away up the screen."""
        if d:
            gout(draw, hand[0] + d * 1.4, hand[1] - 0.4, 0 if d > 0 else 180, 12.6, 3.9)
        elif r.back:
            gout(draw, hand[0] + fs * 0.8, hand[1] - 1.6, -90 + fs * 24, 11.5, 3.9)
        else:
            # coming at the camera: the bolt end on, a ball of fire in a flash, its tail behind it
            bx, by = hand[0] - fs * 1.0, hand[1] + 6.0
            burst(draw, bx, by, 10.0, PYRO_MID, points=7, rot=-90, fat=1.6, core=PYRO_CORE)
            _pyro_fireball(draw, bx, by + 0.6, -fs * 1.0, 1.0, 1.3)

    if r.back and p.strike:
        fire()                                                  # the blow is beyond her
    if d:
        off_arm()
    rig_legs(r, draw, shade(PYRO_ROBE, 1.4), (120, 56, 40))
    robe = rig_robe(r, draw, PYRO_ROBE, trim=PYRO_TRIM, flare=3.2)
    if not r.back:
        # a deeper panel down the front of the skirt, edged in gold
        px = cx + d * 3.0
        hem = r.base_y - 2.6
        panel = [(px - 2.2, r.waist_y + 2.0), (px + 2.2, r.waist_y + 2.0), (px + 3.4 + r.wind * 0.6, hem - 1.6),
                 (px - 3.4 + r.wind * 0.6, hem - 1.6)]
        clipped(draw, robe, lambda l: Poly(panel).draw(l, fill=PYRO_DEEP))
        for a, c in ((panel[0], panel[3]), (panel[1], panel[2])):
            clipped(draw, robe, lambda l: stroke(l, [a, c], 0.9, PYRO_TRIM))
    # flames licking up from the hem, each taller and shorter by turns
    xs = (-6.4, -2.2, 2.2, 6.4) if not d else (-d * 4.6, -d * 0.6, d * 3.4)
    for i, x in enumerate(xs):
        flame(draw, r.cx + x + r.ph * 0.6, r.base_y - 2.6, 3.2, 4.0 + ((i + t) % 2) * 1.4, sway=sway * 0.6)
    rig_belt(r, draw, (120, 34, 40), buckle=PYRO_TRIM)
    if not d:
        off_arm()
    rig_arm_to(r, draw, fs, hand[0], hand[1], PYRO_ROBE, cuff=PYRO_TRIM, hand=False)
    _pyro_mantle(r, draw)
    # Her hair is a flame: the crest it rises into stands behind her head, and
    # its hot middle is laid over the hair after the head is drawn. It leans as
    # it gutters, and streams back from a throw.
    hx, hy = r.hx, r.head_cy
    fx, fyb, fw = hx - d * 2.0, hy - 5.5, 22.0
    fh = 18.6 - (0.9 * b if p.idle else 0.0) + (1.2 if p.strike else 0.0)
    fsw = sway * 1.6 - d * (3.0 + (2.4 if p.strike else 0.0))
    cel(draw, Poly(flame_pts(fx, fyb, fw, fh, fsw)), PYRO_HAIR, sh=None)
    rig_head(r, draw, SKIN, hair=PYRO_HAIR, style="spiky", eye_color=(236, 140, 30),
             expression="open" if p.strike else "smirk" if p.ready else "grin", mood="sharp", hat=True, brows=False)
    _pyro_glow(draw, fx, fyb, fw, fh, fsw, drop=13.0 if r.back else 0.0, hot=1.0 + 0.16 * b + (0.2 if p.strike else 0.0))
    rig_hand_at(r, draw, fs, hand, SKIN)
    if p.strike:
        if not r.back:
            fire()
    else:
        _pyro_fireball(draw, hand[0] + (d * 1.2 if d else fs * 0.8), hand[1] - 2.0 - 3.5 * ball_k,
                       sway * 0.8 + (d * 1.6 if d else fs * 0.8), flick, ball_k)


# ===================================================================
# CRYOMANCER (13) -- ice crown, fur-trimmed robe, crystal staff
#
# An ice mage in a fantasy MMO's dress: a mantle of white fur across the
# shoulders over a half cape of navy (fur along its hem, a great snowflake
# on its back), the blue robe with its fur hem, a crown of ice, and a staff
# taller than he is with a crystal the size of his forearm in a silver cup.
# Standing, the crystal's light swells, frost twinkles round it and a glint
# crosses his crown. To attack he swings the staff like a great wand: lifted
# off the ground and cocked back over his shoulder, frost gathering
# ("ready"), then brought down with its head at the mark, shards of ice
# flung off the crystal in a pale flash ("strike").
# ===================================================================

CRYO_ROBE = (88, 148, 230)
CRYO_FUR = (246, 250, 255)
CRYO_FUR_SH = (206, 222, 244)
CRYO_FUR_LINE = (112, 144, 206)
CRYO_HAIR = (176, 214, 248)
CRYO_GEM = (112, 208, 252)
CRYO_BAND = (58, 104, 198)
CRYO_SHAFT = (94, 110, 186)
CRYO_DEEP = (44, 72, 154)       # the cape: a navy under the robe's blue, so he is not one blue from crown to hem
CRYO_SILVER = (226, 236, 250)
CRYO_SHARD = (206, 240, 255)    # ice in the air: paler than the crystal it is flung from
CRYO_FLASH = (140, 214, 255)    # the cast's flash, deep enough to hold on snow


def _snowflake(draw, x, y, rad, color=(255, 255, 255), w=0.9):
    for a in (0, 60, 120):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        stroke(draw, [(x - ca * rad, y - sa * rad), (x + ca * rad, y + sa * rad)], w, color)


def _cryo_fur(draw, pts, rx=2.4, ry=2.0):
    """A band of fur trim: lumps along a line, one mass, lined in a pale blue (white lined in
    the kit's slate ink came out a grey chain)."""
    blob(draw, [Ell(x, y, rx, ry) for (x, y) in pts], CRYO_FUR, sh=(0.4, 0.6), tone=CRYO_FUR_SH,
         line_color=CRYO_FUR_LINE, lw=0.7)


def _cryo_crown(draw, r, glint=False):
    """A tiara of three ice crystals on a band: upright and apart, so it is a crown on the hair
    and not more hair (the crystals were the hair's own blue). `glint` twinkles on its tallest."""
    hx, hy, ry, d = r.hx, r.head_cy, r.head_ry, r.d
    y0 = hy - ry + 3.0
    if d:
        band = Limb([(hx + d * 6.4, y0 + 1.8), (hx + d * 1.0, y0 + 0.2), (hx - d * 4.8, y0 + 0.8)], [0.9, 1.0, 0.9],
                    cap0=True)
        spikes = ((d * 4.6, -90 + d * 4, 6.4), (d * 0.6, -90 - d * 4, 10.0), (-d * 3.4, -90 - d * 12, 6.4))
    else:
        band = Limb(bez((hx - 7.6, y0 + 2.0), (hx, y0 - 1.0), (hx + 7.6, y0 + 2.0), 8), 1.0, cap0=True)
        spikes = ((-4.8, -97, 6.6), (0.0, -90, 10.4), (4.8, -83, 6.6))
    for (u, a, ln) in spikes:
        crystal(draw, hx + u, y0 + 0.6, a, ln, 3.5, color=CRYO_GEM)
    cel(draw, band, CRYO_BAND, sh=None, lw=0.7)
    if glint:
        sparkle(draw, hx + spikes[1][0] - 1.6, y0 - 5.6, 2.2, (244, 252, 255))


def _cryo_staff(draw, bot, top, t, k=1.0, flare=0.0, sparks="idle"):
    """The staff from its foot to its head, a big crystal standing in a silver cup on top, in a
    light of its own that swells with `t` (the idle's step) and `flare` (a cast). Frost twinkles
    round it, by turns standing ("idle") or all at once and drawn in ("ready"). Says where the
    crystal's middle is."""
    cel(draw, Limb([bot, top], [1.3, 1.1]), CRYO_SHAFT, sh=(0.5, 0.0), lw=0.7)
    ang = math.degrees(math.atan2(top[1] - bot[1], top[0] - bot[0]))
    mid = xform([(5.6 * k, 0.0)], top[0], top[1], ang)[0]
    glow(draw, mid[0], mid[1], (5.8 + 0.5 * t) * k + flare * 1.6, CRYO_GEM, 0.75 + 0.12 * t + flare * 0.4)
    cel(draw, Poly(xform([(-1.9, -1.7), (1.3, -3.1 * k), (1.3, 3.1 * k), (-1.9, 1.7)], top[0], top[1], ang)), CRYO_SILVER,
        sh=None, lw=0.7)
    crystal(draw, top[0], top[1], ang, 11.0 * k, 5.9 * k, color=lit(CRYO_GEM, 0.8) if flare else CRYO_GEM)
    tip = xform([(6.4 * k, 0.0)], top[0], top[1], ang)[0]
    if sparks:
        pull = 0.8 if sparks == "ready" else 1.0
        for i, (sx, sy) in enumerate(((-4.6, -2.0), (4.4, 2.6), (-3.6, 5.6))):
            if sparks == "ready" or (t + i) % 2 == 0:
                sparkle(draw, tip[0] + sx * pull, tip[1] + sy * pull, 2.1 if sparks == "ready" else 1.7, (236, 250, 255))
    return mid


def _cryo_shards(draw, x, y, shards):
    """Shards of ice flung from (x, y): each an angle and a length, drawn a little out from it."""
    for (a, ln) in shards:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        crystal(draw, x + ca * 2.0, y + sa * 2.0, a, ln, 2.9, color=CRYO_SHARD)


def _cryo_cape(r, draw, layer):
    """A half cape of navy to the hips, white fur along its hem. Before the body ("under") its
    edges show either side of the robe head-on and it hangs behind him in profile; from behind
    ("over") it is his back, a great snowflake on it."""
    cx, d, w = r.cx, r.d, r.sh_w
    sway = r.wind * 1.1
    top, bot = r.sh_y - 2.6, r.hip_y + 4.6
    if layer == "under":
        if r.back:
            return
        if d:
            a = abs(sway)
            cel(draw, Poly([(cx - d * 0.8, top), (cx - d * 4.8, top + 1.6), (cx - d * (9.6 + a), bot - 0.8),
                            (cx - d * (5.2 + a * 0.5), bot + 0.8), (cx - d * 1.6, bot - 1.6), (cx + d * 0.8, r.hip_y - 2.0)]),
                CRYO_DEEP, sh=(0.9, 0.0))
            _cryo_fur(draw, [(cx - d * (8.8 + a), bot - 0.2), (cx - d * (5.8 + a * 0.6), bot + 0.8), (cx - d * 2.8, bot - 0.4)],
                      2.0, 1.6)
        else:
            cel(draw, Poly([(cx - w + 0.4, top), (cx + w - 0.4, top), (cx + w + 6.6 + sway, bot),
                            (cx - w - 6.6 + sway, bot)]), CRYO_DEEP, sh=(1.2, 0.0))
            for sd in (-1, 1):
                _cryo_fur(draw, [(cx + sd * (w + 5.6) + sway, bot), (cx + sd * (w + 2.8) + sway, bot + 0.5)], 2.0, 1.6)
        return
    if not r.back:
        return
    cel(draw, Poly([(cx - w - 0.4, top), (cx + w + 0.4, top), (cx + w + 4.8 + sway, bot), (cx - w - 4.8 + sway, bot)]),
        CRYO_DEEP, sh=(1.6, 0.0))
    _snowflake(draw, cx + sway * 0.4, r.sh_y + 6.4, 3.7, w=1.1)
    _cryo_fur(draw, [(cx + u * (w + 4.2) + sway, bot + 0.2) for u in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)], 2.2, 1.7)


def draw_cryomancer(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, head=0.95, main=0)        # he places his own arms
    p, d = r.pose, r.d
    cx, base, sy = r.cx, r.base_y, r.sh_y
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    s = _hold_side(r)                                           # the hand with the staff
    free = -s
    t = frame % 2 if p.kind == "walk" else p.t
    out = 4.0
    on = lambda a, c, u: (a[0] + (c[0] - a[0]) * u, a[1] + (c[1] - a[1]) * u)
    # The staff, from its foot to the cup its crystal stands in, and where each hand is. It is
    # planted beside him head-on and from behind, and ahead of him in profile, leaning forward so
    # it stands clear of his face. For "ready" it is lifted and cocked back (over his shoulder and
    # behind his head in profile, up and out head-on and from behind); for "strike" it is brought
    # down with its head at the mark (ahead of him, at the camera, or away up the screen).
    grip, other = None, None                                    # None: that arm is the rig's own
    flare, sparks, behind, k = 0.0, "idle", False, 1.0
    if d:
        if p.ready:
            bot, top = (cx + d * 11.0, base - 7.0), (cx - d * 13.5, base - 45.5)
            grip, other = on(bot, top, 0.33), on(bot, top, 0.14)
            flare, sparks, behind = 0.6, "ready", True
        elif p.strike:
            bot, top = (cx + d * 7.0, base - 0.8), (cx + d * 15.5, base - 39.5)
            grip, other = on(bot, top, 0.42), (cx - d * 7.0, sy + 6.4)
            flare, sparks = 1.0, None
        else:
            bot, top = (cx + d * 6.0, base - 0.8), (cx + d * 16.0, base - 44.0)
            grip = (cx + d * 9.5, base - 16.0)
    elif p.ready:
        bot, top = (cx + s * 11.6, base - 9.0), (cx + s * 17.2, hy - 10.0)
        grip, other = on(bot, top, 0.24), (cx + free * (10.5 if not r.back else 11.5), sy - 0.6)
        flare, sparks = 0.6, "ready"
    elif p.strike and r.back:
        bot, top = (cx + s * 6.5, r.hip_y + 3.5), (cx + s * 15.5, sy - 9.0)
        grip, other = on(bot, top, 0.36), (cx + free * 11.0, sy + 7.0)
        flare, sparks, behind = 1.0, None, True
    elif p.strike:
        bot, top = (cx + s * 9.5, base - 1.0), (cx + s * 14.4, sy - 2.5)
        grip, other = on(bot, top, 0.55), (cx + free * 11.5, sy + 4.5)
        flare, sparks, k = 1.0, None, 1.2                       # its head tipped out and toward us: bigger
    else:
        h = hand_at(r, s, 0.0, 0.0, out)
        bot, top = (h[0] + 0.2, base - 0.8), (h[0] + 0.2, base - 22.3 - ry - 9.0)

    def arm(side, to):
        """One arm, a fur cuff at its wrist, and where its hand is: the rig's own, hanging (the
        staff's held out a little), or reaching to a point."""
        if to is None:
            o = out if side == s and not d else 0.0
            rig_arms(r, draw, CRYO_ROBE, SKIN, hands=False, sides=(side,), out=o)
            pts = arm_pts(r, side, 0.0, 0.0, o)
        else:
            pts = arm_to(r, side, to[0], to[1])
            rig_arm_to(r, draw, side, to[0], to[1], CRYO_ROBE, hand=False)
        _cryo_fur(draw, [(pts[2][0], pts[2][1] - 0.2)], 2.4 if not d else 1.9, 1.8 if not d else 2.2)
        return pts[3]

    def staff():
        return _cryo_staff(draw, bot, top, t, k, flare, sparks)

    def cast(mid):
        """The strike's flash at the crystal, under it."""
        if p.strike:
            burst(draw, mid[0], mid[1], 7.4 if d or r.back else 7.8, CRYO_FLASH, points=6, rot=-90.0 if not d else 0.0,
                  fat=1.6, strength=1.0)

    ln = math.hypot(top[0] - bot[0], top[1] - bot[1])
    mid = on(bot, top, 1.0 + 5.6 * k / ln)                      # the crystal's middle
    hands = {}
    _cryo_cape(r, draw, "under")
    if d:
        hands[free] = arm(free, other)
        if not p.ready:
            rig_hand_at(r, draw, free, hands.pop(free), SKIN)
    rig_legs(r, draw, shade(CRYO_ROBE, 1.2), (150, 170, 206))
    rig_robe(r, draw, CRYO_ROBE, flare=3.2)
    if not d and not r.back:
        _snowflake(draw, cx, sy + 3.4, 2.4)                     # a snowflake on the chest; a bigger one on the cape
    rig_belt(r, draw, (52, 90, 176), buckle=(206, 236, 255))
    # fur at the hem
    hem = base - 3.6
    sway = r.ph * 0.8
    if d:
        _cryo_fur(draw, [(cx + d * u + sway * d, hem) for u in (-6.2, -2.2, 1.8, 5.6)])
    else:
        _cryo_fur(draw, [(cx + u + sway, hem) for u in (-8.2, -4.1, 0.0, 4.1, 8.2)])
    _cryo_cape(r, draw, "over")
    if behind:
        cast(mid)
        staff()
        if p.strike:
            _cryo_shards(draw, mid[0], mid[1], ((-90 + s * 8, 7.0), (-90 + s * 44, 7.0), (-90 - s * 26, 6.0)))
    hands[s] = arm(s, grip)
    if not d:
        hands[free] = arm(free, other)
    # the mantle of fur across his shoulders
    if d:
        _cryo_fur(draw, [(cx + r.lean * 0.8 + d * u, sy - 1.3) for u in (-3.6, 0.2, 3.6)], 2.9, 2.2)
    else:
        _cryo_fur(draw, [(cx + u, sy - 1.2) for u in (-7.4, -3.7, 0.0, 3.7, 7.4)], 3.1, 2.3)
    acting = p.acting
    if r.back:
        head_skull(r, draw, SKIN)
        # the hair's underside at the nape, so no skin shows through its hem
        clipped(draw, Ell(hx, hy, rx - 0.9, ry - 0.9),
                lambda l: Ell(hx, hy + ry - 2.4, rx * 0.8, 3.6).draw(l, fill=shade(CRYO_HAIR, 1.3)))
        rig_hair(r, draw, CRYO_HAIR, "swept", hat=True, skin=SKIN)
    else:
        rig_head(r, draw, SKIN, hair=CRYO_HAIR, style="swept", eye_color=(44, 112, 210),
                 expression="open" if p.strike else "set", mood="sharp" if acting else "calm", hat=True, brows=False)
    _cryo_crown(draw, r, glint=p.idle and p.t == 2)
    if not behind:
        cast(mid)
        staff()
    for side, at in hands.items():
        rig_hand_at(r, draw, side, at, SKIN)
    if p.ready and not d:
        # frost gathering over his open hand
        fx, fy = hands[free][0] + free * 0.6, hands[free][1] - 5.0
        glow(draw, fx, fy, 4.4, CRYO_GEM, 1.1)
        _snowflake(draw, fx, fy, 2.7, w=1.0)
    elif p.strike and not behind:
        if d:
            fwd = 0 if d > 0 else 180
            _cryo_shards(draw, mid[0], mid[1], ((fwd + d * 6, 6.2), (fwd + d * 40, 7.6)))
        else:
            _cryo_shards(draw, mid[0], mid[1] + 1.0, ((90 - s * 26, 7.6), (90 + s * 22, 7.0)))


# ===================================================================
# STORMCALLER (14) -- electric hair, a thundercloud at his shoulder
#
# A storm mage in a fantasy MMO's dress: the indigo coat with its yellow
# flash and hem, steel shoulder plates rimmed in gold, heavy leather
# gauntlets, a forked lightning rod carried in one hand (short enough to
# raise and to point: his focus is the storm, not a staff) and his own
# thundercloud riding over the other shoulder. Standing, the cloud bobs and
# drops a bolt by turns and a spark jumps between the rod's tines. To attack
# he raises the rod, the cloud flaring and lightning coming down to his open
# hand ("ready"), then levels it at his mark and the bolt leaps from the
# fork ("strike").
# ===================================================================

STORM_COAT = (62, 60, 128)
STORM_TRIM = (255, 226, 76)
STORM_TRIM_LINE = (222, 146, 20)
STORM_HAIR = (255, 234, 112)
STORM_CLOUD = (124, 128, 166)
STORM_CLOUD_SH = (88, 90, 136)
STORM_STEEL = (190, 198, 222)
STORM_GLOVE = (150, 100, 66)    # insulated gauntlets: a warm brown on the indigo
STORM_CORE = (255, 252, 214)    # the white heart of a bolt
# hair standing on end: taller spikes than the kit's "wild", and longer at the nape
STORM_STYLE = dict(HAIR_STYLES["wild"], spikes=(8, 5.6), side=7.5)


def _storm_bolt(draw, pts, width):
    """Lightning that is yellow: the kit's bolt is lined so heavily that a thin one is all line."""
    n = len(pts)
    cel(draw, Limb(pts, [width * (1.0 - 0.8 * i / (n - 1.0)) for i in range(n)], cap=False), STORM_TRIM, sh=None,
        line_color=STORM_TRIM_LINE, lw=0.5)


def _storm_zig(a, b, n, amp):
    """Lightning's path from a to b: n steps, each to the other side of the straight line."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    px, py = -dy / ln, dx / ln
    pts = []
    for i in range(n + 1):
        u = i / float(n)
        o = 0.0 if i in (0, n) else amp * (1.0 if i % 2 else -1.0)
        pts.append((a[0] + dx * u + px * o, a[1] + dy * u + py * o))
    return pts


def _storm_strike(draw, a, b, n=4, amp=2.0, width=2.3):
    """The bolt he throws: fat, yellow, a white heart down most of it."""
    pts = _storm_zig(a, b, n, amp)
    _storm_bolt(draw, pts, width)
    stroke(draw, pts[:-1], 0.8, STORM_CORE)


def _storm_flash(draw, x, y, k):
    """The lightning flash of a warning sign, sewn on his coat."""
    pts = ((0.9, -4.4), (-2.3, 0.8), (-0.3, 0.8), (-1.4, 4.4), (2.3, -1.2), (0.3, -1.2), (2.1, -4.4))
    cel(draw, Poly([(x + u * k, y + v * k) for (u, v) in pts]), STORM_TRIM, sh=None, line_color=STORM_TRIM_LINE,
        lw=0.5)


def _storm_rod(draw, at, ang, t, k=1.0, hot=False):
    """A lightning rod gripped at `at` and pointing along `ang`: a steel stem, a gold pommel and
    collar, and a fork like a tuning fork's with a spark arcing between its tines (two straight
    splayed tines were a pitchfork). `k` foreshortens it. Says where the fork's mouth is."""
    a = math.radians(ang)
    ux, uy = math.cos(a) * k, math.sin(a) * k
    px, py = -math.sin(a), math.cos(a)
    P = lambda f, o=0.0: (at[0] + ux * f + px * o, at[1] + uy * f + py * o)
    top, butt = P(8.0), P(-6.0)
    parts = [Limb([butt, top], [1.0, 0.9])]
    for sg in (-1, 1):
        parts.append(Limb([P(6.8), P(8.6, sg * 2.2), P(10.6, sg * 2.9), P(14.4, sg * 2.9)], [0.9, 0.85, 0.8, 0.6]))
    blob(draw, parts, STORM_STEEL, sh=(0.5, 0.0), lw=0.6)
    cel(draw, Ell(top[0], top[1], 1.4, 1.4), STORM_TRIM, sh=None, lw=0.6)
    cel(draw, Ell(butt[0], butt[1], 1.5, 1.5), STORM_TRIM, sh=None, lw=0.6)
    flip = 1.0 if t % 2 == 0 else -1.0
    y = 13.0 if t % 2 == 0 else 11.6
    cel(draw, Limb([P(y, -2.6), P(y + 1.1 * flip, -0.9), P(y - 1.1 * flip, 0.9), P(y, 2.6)], 0.7, cap0=True), STORM_TRIM,
        sh=None, line_color=STORM_TRIM_LINE, lw=0.4)
    if hot or t % 2 == 0:
        tip = P(15.6, 2.9)
        sparkle(draw, tip[0], tip[1], 2.6 if hot else 1.9, STORM_TRIM)
    return P(11.5)


def _storm_cloud(draw, x, y, k=1.0, flash=0.0):
    """His thundercloud. `flash` lights it from inside: a glow under it, its body a tone paler."""
    if flash:
        glow(draw, x, y + 0.6, 7.6 * k, STORM_TRIM, 0.5 + 0.4 * flash)
    cloud(draw, x, y, 13.0 * k, 8.0 * k, mix(STORM_CLOUD, (236, 232, 255), 0.3 * flash), tone=STORM_CLOUD_SH)


def draw_stormcaller(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, main=0)                   # he places his own arms
    p, d, b = r.pose, r.d, r.breath
    cx, sy = r.cx, r.sh_y
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    s = _hold_side(r)                                           # the hand with the rod
    free = -s
    walk = p.kind == "walk"
    t = frame if walk else p.t
    # The rod: where its hand is, how it points, how much of its length shows. Carried upright
    # and a little out from him; raised for "ready"; levelled at the mark for "strike" (ahead of
    # him, at the camera, or away up the screen). `other` is the empty hand, None while it hangs.
    other, k = None, 1.0
    if d:
        fwd = lambda a: a if d > 0 else 180.0 - a
        if p.ready:
            hand, ang, other = (cx + d * 11.2, sy + 0.5), fwd(-68), (cx - d * 8.5, sy + 1.0)
        elif p.strike:
            hand, ang, other, k = (cx + d * 3.5, sy + 3.6), fwd(-5), (cx - d * 8.0, sy + 5.5), 0.85
        else:
            hand, ang = (cx + d * 9.5, sy + 7.0 - b * 0.7), fwd(-52 - b * 3)
    else:
        up = lambda a: -90 + s * a                              # so far out from straight up, to the rod's side
        if p.ready:
            hand, ang, other = (cx + s * 14.5, sy - 4.0), up(3), (cx + free * 13.5, sy + 1.0)
        elif p.strike and r.back:
            hand, ang, other, k = (cx + s * 13.5, sy - 1.0), up(16), (cx + free * 10.5, sy + 8.0), 0.8
        elif p.strike:
            hand, ang, other, k = (cx + s * 3.0, sy + 3.5), 90 - s * 8, (cx + free * 11.5, sy + 5.0), 0.66
        else:
            hand, ang = (cx + s * 13.0, sy + 5.0 - b * 0.7), up(10 - b * 2)

    def free_arm():
        if other is None:
            rig_arms(r, draw, STORM_COAT, STORM_GLOVE, cuff=STORM_TRIM, sides=(free,), hand_r=2.4)
        else:
            rig_arm_to(r, draw, free, other[0], other[1], STORM_COAT, STORM_GLOVE, cuff=STORM_TRIM, hand_r=2.4)

    if d:
        free_arm()
    rig_legs(r, draw, shade(STORM_COAT, 1.0), (60, 52, 80))
    shape = rig_robe(r, draw, STORM_COAT, flare=2.6, split=True)
    # a yellow band round the hem, wide enough to be yellow
    hem = r.base_y - 2.6
    clipped(draw, shape, lambda l: Poly([(cx - 20, hem - 2.5), (cx + 20, hem - 2.5), (cx + 20, hem + 1.0),
                                         (cx - 20, hem + 1.0)]).draw(l, fill=STORM_TRIM))
    clipped(draw, shape, lambda l: stroke(l, [(cx - 20, hem - 2.5), (cx + 20, hem - 2.5)], 0.5, STORM_TRIM_LINE))
    shape.draw(draw, fill=None, outline=ink(STORM_COAT), width=1.0)
    # the flash on his chest, and on his back
    if not d:
        _storm_flash(draw, cx, r.sh_y + 2.5, 0.95 if r.back else 0.85)
    rig_belt(r, draw, shade(STORM_COAT, 1.6), buckle=STORM_TRIM)
    if not d:
        free_arm()
    rig_arm_to(r, draw, s, hand[0], hand[1], STORM_COAT, cuff=STORM_TRIM, hand=False)
    for side in _sides(r):
        pauldron(r, draw, side, STORM_STEEL, trim=STORM_TRIM, size=0.9, out=0.6)
    if r.back:
        head_skull(r, draw, SKIN)
        # the hair's underside at the nape, so no skin shows through its hem
        clipped(draw, Ell(hx, hy, rx - 0.9, ry - 0.9),
                lambda l: Ell(hx, hy + ry - 2.4, rx * 0.8, 3.6).draw(l, fill=shade(STORM_HAIR, 1.3)))
        rig_hair(r, draw, STORM_HAIR, STORM_STYLE, skin=SKIN)
    else:
        rig_head(r, draw, SKIN, hair=STORM_HAIR, style=STORM_STYLE, eye_color=(230, 170, 30),
                 expression="open" if p.strike else "grin", mood="sharp")
    # the thundercloud riding over his other shoulder (behind him in profile), clear of his face:
    # it bobs, drops a bolt by turns, and flares as he calls on it
    if d:
        ccx, ccy, cs = cx - d * 15.0, hy - 9.0, -d
    else:
        ccx, ccy, cs = cx + free * 15.0, hy - 8.5, free
    ccy += (0.0, -0.6, 0.0, -0.6)[frame] if walk else -0.7 * b
    ck, flash = (1.15, 1.0) if p.ready else (1.1, 0.6) if p.strike else (1.0, 0.0)
    bx = ccx + cs * 1.6                                         # under its outer half, clear of his hair
    if p.ready:
        # lightning coming down out of it: to his open hand head-on and from behind
        end = (other[0] + cs * 1.0, other[1] - 3.0) if not d else (bx + cs * 0.6, ccy + 15.5)
        _storm_bolt(draw, _storm_zig((bx, ccy + 3.0), end, 4, 1.7), 1.9)
    elif not p.strike and t % 2 == 0:
        m = 1.0 if t == 0 else -1.0
        _storm_bolt(draw, [(bx - 0.4 * m, ccy + 3.0), (bx + 1.7 * m, ccy + 7.0), (bx - 1.1 * m, ccy + 8.4),
                           (bx + 0.8 * m, ccy + 13.4)], 1.6)
    _storm_cloud(draw, ccx, ccy, ck, flash)
    # the rod, and what leaps from it
    mouth_k = 11.5 * k
    a = math.radians(ang)
    mouth = (hand[0] + math.cos(a) * mouth_k, hand[1] + math.sin(a) * mouth_k)
    if p.strike:
        burst(draw, mouth[0], mouth[1], 7.4 if r.front else 6.0, STORM_TRIM, points=6, rot=ang, fat=1.6, core=STORM_CORE,
              rim=STORM_TRIM_LINE)
    elif p.ready:
        glow(draw, mouth[0], mouth[1], 5.6, STORM_TRIM, 1.0)
    _storm_rod(draw, hand, ang, t, k, hot=p.acting)
    rig_hand_at(r, draw, s, hand, STORM_GLOVE, hand_r=2.4)
    if p.strike:
        if d:
            _storm_strike(draw, mouth, (cx + d * 24.4, mouth[1] + 0.6), 4, 2.0)
        elif r.back:
            _storm_strike(draw, mouth, (cx + s * 20.5, 4.5), 4, 1.9)
        else:
            _storm_strike(draw, mouth, (mouth[0] - s * 2.0, r.base_y - 0.4), 3, 1.8, 2.6)


# ===================================================================
# EARTHSHAKER (15) -- a stout dwarf with boulder pauldrons and rock fists
#
# A bruiser of the earth in a fantasy MMO's dress: the stone helm with its
# horns and moss, a boulder on each shoulder, and fists of stone as big as
# his head is wide, a rune cut in each that glows amber, as does the stone in
# his belt. Standing, pebbles hover at his sides, rising and sinking by
# turns, the runes swell and his braids stir. He hurls boulders: one torn
# from the ground hangs over his horns, his fists raised to it ("ready"),
# and he brings them down and it flies at his mark, dust in its wake, his
# mouth open in his beard ("strike").
# ===================================================================

EARTH_STONE = (152, 142, 130)
EARTH_MOSS = (112, 164, 80)
EARTH_TUNIC = (72, 122, 100)
EARTH_BEARD = (200, 112, 54)
EARTH_HORN = (236, 226, 204)
EARTH_RUNE = (255, 198, 88)     # the earth's own light: the runes cut in his fists, the stone in his belt
EARTH_RUNE_HOT = (255, 238, 170)
EARTH_DUST = (216, 192, 150)    # what a hurled boulder leaves in the air
EARTH_MOUTH = (120, 40, 44)


def _rock(draw, x, y, rx, ry, color=EARTH_STONE, moss=True):
    pts = []
    for i in range(9):
        a = math.radians(i * 40 + 12)
        k = 1.0 + (0.12 if i % 3 == 0 else (-0.08 if i % 3 == 1 else 0.02))
        pts.append((x + rx * k * math.cos(a), y + ry * k * math.sin(a)))
    cel(draw, Poly(pts), color, sh=(0.9, 0.9), hi=(0.6, 0.6))
    if moss:
        cel(draw, Poly([(x - rx * 0.9, y - ry * 0.3), (x - rx * 0.2, y - ry * 1.02), (x + rx * 0.6, y - ry * 0.86),
                        (x + rx * 0.2, y - ry * 0.4), (x - rx * 0.3, y - ry * 0.2)]), EARTH_MOSS, sh=None, line=False)


def _earth_braid(draw, x, y, lean):
    """A braid hanging from (x, y): three beads of hair, a gold ring, a tuft."""
    blob(draw, [Ell(x + lean * 0.3, y + 2.2, 2.6, 2.5), Ell(x + lean * 0.6, y + 5.8, 2.3, 2.4),
                Ell(x + lean, y + 9.0, 1.9, 2.1), Ell(x + lean * 1.3, y + 12.6, 1.5, 1.8)], EARTH_BEARD, sh=(0.8, 0.9))
    cel(draw, RRect(x + lean * 1.15 - 1.8, y + 10.2, x + lean * 1.15 + 1.8, y + 11.8, 0.6), GOLD, sh=(0.0, 0.5), lw=0.7)


def _earth_fist(draw, at, k=1.0, far=False, hot=0.0, kind=0):
    """A fist of stone, oversized, a rune cut in it that glows (`hot`: brighter, as he strikes)."""
    x, y = at
    _rock(draw, x, y, 5.0 * k, 4.4 * k, shade(EARTH_STONE, 0.5) if far else EARTH_STONE, moss=False)
    if not far:
        glow(draw, x, y, (3.1 + hot * 1.5) * k, EARTH_RUNE, 0.6 + hot * 0.4)
        rune(draw, x, y, 2.0 * k, EARTH_RUNE_HOT if hot >= 1.0 else EARTH_RUNE, kind=kind, width=0.9)


def _earth_boulder(draw, x, y, rx, ry, lift=0.0):
    """A boulder, moss on its top and a crack down it; `lift` is the light under one held in the air."""
    if lift:
        glow(draw, x, y + ry * 0.7, rx * 1.1, EARTH_RUNE, lift)
    _rock(draw, x, y, rx, ry)
    stroke(draw, [(x + rx * 0.1, y - ry * 0.75), (x + rx * 0.3, y - ry * 0.1), (x + rx * 0.05, y + ry * 0.35)], 0.8,
           shade(EARTH_STONE, 2.2))


def _earth_head(r, draw, roar=False):
    """His head: the face in its beard (mouth open in it for a `roar`), the mane and braids, and
    the stone helm over them."""
    d = r.d
    hx, hy = r.hx, r.head_cy
    rx, ry = r.head_rx, r.head_ry
    sw = r.wind * 0.8                                           # the braids stir as he breathes
    head_skull(r, draw, SKIN_TAN, ears=False)
    if r.back:
        # from behind: a mane of hair from under the helm, and a braid down his back
        blob(draw, [Ell(hx, hy + 4.0, rx + 0.7, 6.6), Ell(hx - 6.6, hy + 8.6, 4.3, 3.6), Ell(hx + 6.6, hy + 8.6, 4.3, 3.6),
                    Ell(hx, hy + 9.8, 4.8, 3.4)], EARTH_BEARD, sh=(1.1, 1.2))
        _earth_braid(draw, hx, hy + 9.6, sw)
    elif d:
        # in profile: hair over the back of the skull, a braid behind, and the beard growing
        # along the jaw from under the helm, not hung on the front of the face
        blob(draw, [Ell(hx - d * 7.0, hy + 3.4, 5.4, 5.8), Ell(hx - d * 8.8, hy + 7.8, 3.6, 3.6)], EARTH_BEARD, sh=(1.0, 1.1))
        _earth_braid(draw, hx - d * 10.0, hy + 8.6, -d * abs(sw) - d * 0.4)
        head_face(r, draw, SKIN_TAN, iris=(84, 150, 70), mood="sharp", mouth=None, brows=False)
        e1, e2, ey, _, _ = face_anchor(r)
        blob(draw, [Ell(e1, ey - 3.8, 2.8, 1.3), Ell(e1 - d * 2.0, ey - 3.4, 1.6, 1.1)], EARTH_BEARD, sh=(0.0, 0.5), lw=0.8)
        blob(draw, [Ell(hx - d * 3.0, hy + 4.2, 2.7, 4.4), Ell(hx + d * 1.8, hy + 9.0, 5.6, 3.5), Ell(hx + d * 6.0, hy + 11.0, 4.6, 5.0),
                    Ell(hx + d * 6.6, hy + 15.8, 2.8, 3.2)], EARTH_BEARD, sh=(1.1, 1.2))
        cel(draw, RRect(hx + d * 6.6 - 1.9, hy + 16.6, hx + d * 6.6 + 1.9, hy + 18.2, 0.6), GOLD, sh=(0.0, 0.5), lw=0.7)
        # the moustache, bristling out past his lip
        if roar:
            Ell(hx + d * 8.2, hy + 9.4, 1.9, 1.7).draw(draw, fill=EARTH_MOUTH)
        cel(draw, Ell(hx + d * 8.6, hy + 6.8, 3.2, 1.9), lit(EARTH_BEARD, 0.5), sh=(0.0, 0.6), lw=0.8)
    else:
        head_face(r, draw, SKIN_TAN, iris=(84, 150, 70), mood="sharp", mouth=None, brows=False)
        e1, e2, ey, _, _ = face_anchor(r)
        for side, ex in ((-1, e1), (1, e2)):
            blob(draw, [Ell(ex, ey - 3.8, 2.8, 1.3), Ell(ex + side * 2.0, ey - 3.4, 1.6, 1.1)], EARTH_BEARD,
                 sh=(0.0, 0.5), lw=0.8)
        # the beard: a big mass parted into two braids, each tied with a gold ring
        blob(draw, [Ell(hx, hy + 9.8, 7.8, 6.6), Ell(hx - 7.4, hy + 6.8, 3.6, 3.8), Ell(hx + 7.4, hy + 6.8, 3.6, 3.8),
                    Ell(hx - 2.7, hy + 15.4, 2.5, 3.2), Ell(hx + 2.7, hy + 15.4, 2.5, 3.2),
                    Ell(hx - 2.7, hy + 19.0, 1.6, 1.8), Ell(hx + 2.7, hy + 19.0, 1.6, 1.8)], EARTH_BEARD, sh=(1.1, 1.2))
        for s in (-1, 1):
            cel(draw, RRect(hx + s * 2.7 - 1.9, hy + 16.4, hx + s * 2.7 + 1.9, hy + 18.0, 0.6), GOLD, sh=(0.0, 0.5),
                lw=0.7)
        if roar:
            Ell(hx, hy + 9.6, 2.6, 2.0).draw(draw, fill=EARTH_MOUTH)
        # the moustache over it
        blob(draw, [Ell(hx - 3.1, hy + 6.7, 3.5, 1.9), Ell(hx + 3.1, hy + 6.7, 3.5, 1.9)], lit(EARTH_BEARD, 0.5),
             sh=(0.0, 0.6), lw=0.8)
    # stone helm: a pair of stubby horns, a crack, moss; a darker band round its brim
    if d:
        # the far horn, forward of the near one (the head is turned a little to the camera)
        hb = (hx + d * 5.2, hy - ry + 3.0)
        cel(draw, Limb([hb, (hb[0] + d * 1.8, hb[1] - 3.8), (hb[0] + d * 0.6, hb[1] - 7.2)], [1.9, 1.3, 0.4]),
            shade(EARTH_HORN, 0.9), sh=(0.5, 0.5))
    else:
        for s in (-1, 1):
            hb = (hx + s * (rx - 1.0), hy - ry + 3.6)
            cel(draw, Limb([hb, (hb[0] + s * 3.4, hb[1] - 3.0), (hb[0] + s * 4.0, hb[1] - 6.0)], [2.0, 1.4, 0.4]),
                EARTH_HORN, sh=(0.5, 0.5))
    dome = arc_pts(hx - d * 0.4, hy - 0.6, rx + 1.4, ry + 0.8, 182, 358, 26)
    cel(draw, Poly(dome + [(hx + rx + 1.6, hy - 1.4), (hx - rx - 1.6, hy - 1.4)]), EARTH_STONE, sh=(1.4, 1.0),
        hi=(0.7, 0.7),
        regions=[(Poly([(hx - rx - 3, hy - 3.8), (hx + rx + 3, hy - 3.8), (hx + rx + 3, hy), (hx - rx - 3, hy)]),
                  shade(EARTH_STONE, 1.3))])
    stroke(draw, [(hx - 1.2, hy - ry - 0.8), (hx + 0.8, hy - ry + 2.6), (hx - 0.8, hy - ry + 4.6), (hx + 0.4, hy - ry + 6.4)],
           0.8, shade(EARTH_STONE, 2.2))
    cel(draw, Poly([(hx - rx * 0.6, hy - ry + 0.2), (hx - rx * 0.1, hy - ry - 0.8), (hx + rx * 0.3, hy - ry + 0.6),
                    (hx - rx * 0.2, hy - ry + 1.8)]), EARTH_MOSS, sh=None, line=False)
    if d:
        # the near horn, on the side of the dome
        hb = (hx - d * 1.6, hy - ry + 5.0)
        cel(draw, Limb([hb, (hb[0] - d * 2.4, hb[1] - 4.6), (hb[0] - d * 1.2, hb[1] - 8.8)], [2.2, 1.5, 0.4]),
            EARTH_HORN, sh=(0.5, 0.5))


def draw_earthshaker(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.32, head=0.96, main=0)    # he places his own arms
    p, d, b = r.pose, r.d, r.breath
    cx, sy = r.cx, r.sh_y
    walk = p.kind == "walk"
    sides = (-1, 1) if not d else (-d, d)                       # far side first in profile
    # Where his fists are (None: hanging, the rig's own, swinging with the walk), and the boulder:
    # over his horns for "ready", his fists raised to it (low and toward the camera from behind),
    # and flying at the mark for "strike": ahead of him, at the camera, or away up the screen
    fists = {-1: None, 1: None}
    fk, rock = 1.0, None                                        # the fists' size; the boulder (x, y, rx, ry)
    crown = r.head_cy - r.head_ry
    if d:
        if p.ready:
            fists = {d: (cx - d * 11.0, sy - 2.5), -d: (cx + d * 11.5, sy - 3.0)}
            rock = (cx - d * 1.5, crown - 8.4, 6.4, 5.4)
        elif p.strike:
            fists = {d: (cx + d * 8.0, sy + 8.6), -d: (cx + d * 4.5, sy + 10.0)}
            rock = (cx + d * 18.2, sy - 2.0, 5.6, 5.0)
    elif p.ready:
        fy, fo = (sy - 3.0, 15.2) if not r.back else (r.hip_y + 0.5, 14.5)
        fists = {-1: (cx - fo, fy), 1: (cx + fo, fy)}
        fk = 1.0 if not r.back else 1.1
        rock = (cx, crown - 8.4, 6.4, 5.4)
    elif p.strike and r.back:
        fists = {-1: (cx - 15.0, sy - 3.5), 1: (cx + 15.0, sy - 3.5)}
        rock = (cx, crown - 9.4, 5.2, 4.4)
    elif p.strike:
        fists = {-1: (cx - 13.0, r.hip_y + 0.5), 1: (cx + 13.0, r.hip_y + 0.5)}
        fk = 1.1
        rock = (cx, r.hip_y - 2.5, 7.8, 6.8)
    hot = 1.0 if p.strike else 0.6 if p.ready else 0.3 * b

    def arm(side):
        """One bare arm, and where its fist goes."""
        to = fists[side]
        if to is None:
            rig_arms(r, draw, SKIN_TAN, SKIN_TAN, hands=False, sides=(side,))
            return hand_at(r, side)
        return rig_arm_to(r, draw, side, to[0], to[1], SKIN_TAN, hand=False)

    def pebbles():
        """Pebbles hovering at his sides, one rising as the other sinks."""
        bob = (0.0, -1.0, 0.0, 1.0)[frame] if walk else 1.6 * b
        if d:
            spots = ((cx + d * 15.5, sy + 2.5 - bob, 2.2, 1.9), (cx - d * 17.5, sy + 6.0 + bob, 1.9, 1.6))
        else:
            spots = ((cx - 20.0, sy + 0.5 - bob, 2.2, 1.9), (cx + 20.4, sy + 3.0 + bob, 1.9, 1.6),
                     (cx + 18.4, sy - 4.4 - bob * 0.6, 1.4, 1.2))
        for (x, y, prx, pry) in spots:
            _rock(draw, x, y, prx, pry, moss=False)

    def boulder():
        x, y, brx, bry = rock
        _earth_boulder(draw, x, y, brx, bry, lift=0.9 if p.ready else 0.0)
        if p.ready:
            # crumbs of earth falling from it
            for (u, v, k) in ((-4.4, 6.6, 1.2), (3.6, 7.4, 1.0), (-0.8, 8.0, 0.8)):
                _rock(draw, x + u, y + v, k, k * 0.85, moss=False)

    held = {}
    if r.back and p.strike:
        # beyond him, smaller with distance, chips of it flung out either side
        boulder()
        for (u, v, k) in ((-9.0, 1.0, 1.3), (9.4, 0.2, 1.1), (-6.6, 4.6, 0.9), (7.0, 4.0, 1.0)):
            _rock(draw, rock[0] + u, rock[1] + v, k, k * 0.85, moss=False)
    if d:
        held[-d] = arm(-d)
        _earth_fist(draw, held[-d], fk, far=True)
    rig_legs(r, draw, shade(EARTH_TUNIC, 1.0), (96, 70, 52), width=1.1)
    rig_torso(r, draw, EARTH_TUNIC)
    if not r.back:
        cel(draw, Poly([(r.cx - 3.0 + d * 2, r.sh_y - 1.8), (r.cx + 3.0 + d * 2, r.sh_y - 1.8),
                        (r.cx + 2.0 + d * 2, r.waist_y), (r.cx - 2.0 + d * 2, r.waist_y)]), shade(EARTH_TUNIC, 1.3),
            sh=None, line=False)
    rig_belt(r, draw, (96, 70, 52), buckle=EARTH_STONE)
    if not r.back:
        # the stone in his buckle, alight
        bx, by = cx + d * 3.2, r.waist_y + 2.1
        glow(draw, bx, by, 2.6 + hot, EARTH_RUNE, 0.7)
        Ell(bx, by, 1.0, 1.0).draw(draw, fill=EARTH_RUNE_HOT if p.strike else EARTH_RUNE)
    for side in sides:
        if r.near(side):
            held[side] = arm(side)
    for side in _sides(r):
        sx, sy0 = r.shoulder(side)
        _rock(draw, sx + (side * 1.4 if not d else 0.0), sy0 - 1.0, 5.2, 4.0)
    if rock is not None and p.ready:
        boulder()                                               # over his helm: the horns stand in front of it
    _earth_head(r, draw, roar=p.strike)
    if not p.acting:
        pebbles()
    if p.strike and not r.back:
        x, y, brx, bry = rock
        if d:
            # its path from over his head, in dust
            a0, a1 = (-84, 4) if d > 0 else (264, 176)
            slash(draw, cx + d * 1.0, y + 1.0, 21.0, a0, a1, EARTH_DUST, width=3.8)
        else:
            burst(draw, x, y, 12.5, EARTH_DUST, points=8, rot=-90.0, fat=1.6, core=(244, 232, 206))
        boulder()
        for (u, v, k) in ((0.1, -1.5, 1.2), (0.7, 1.35, 1.0), (-0.9, 1.3, 0.9)) if d else ((-1.5, 0.3, 1.3), (1.5, -0.1, 1.1)):
            _rock(draw, x + (d or 1) * u * brx, y + v * bry, k, k * 0.85, moss=False)
    for side in sides:
        if r.near(side):
            _earth_fist(draw, held[side], fk, hot=hot, kind=0 if side > 0 else 1)


# ===================================================================
# WINDWALKER (16) -- mint and white, a scarf the wind carries, a fan
#
# A dancer of the wind in a fantasy MMO's dress: the short white robe and
# wide sash, a long scarf of deep teal wound at her throat whose tails the
# wind keeps in the air, a side ponytail tied in gold, and a war fan of
# teal rimmed in pale gold (white on mint it was a leaf). A wind of her own
# circles her feet. Standing, the scarf ripples, the ponytail lifts, the
# fan stirs and the gusts at her feet come and go. To attack she draws the
# fan back, open, past her cheek ("ready"), and sweeps it across: the
# blade of wind it cuts hangs in the air as a pale crescent ("strike").
# ===================================================================

WIND_ROBE = (226, 246, 238)
WIND_MINT = (96, 206, 170)
WIND_HAIR = (160, 232, 206)
WIND_DEEP = (44, 150, 126)
WIND_GOLD = (255, 222, 132)     # her trim: the fan's rim, the hair tie, the sash's clasp
WIND_BLADE = (206, 252, 236)    # the wind her fan cuts: a pale mint, rimmed in the scarf's teal to hold on snow


def _wind_ring(draw, cx, cy, rx, ry, turn):
    """Two gusts chasing each other round her feet, an eighth of a turn for each step of `turn`,
    so the ring turns steadily through the walk (and comes and goes as she stands). It lies on
    the ground and is drawn before her: the feet stand in it."""
    for k in (0, 1):
        a0 = turn * 45.0 + k * 180.0 + 20.0
        pts, ws = [], []
        for i in range(13):
            t = i / 12.0
            a = math.radians(a0 + t * 125.0)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
            ws.append(0.2 + 0.75 * math.sin(math.pi * t ** 0.8))
        cel(draw, Limb(pts, ws, cap=True, cap0=True), (244, 255, 250), sh=None, line_color=shade(WIND_MINT, 0.8),
            lw=0.5)


def _wind_scarf(draw, x0, y0, sx, wave, length, drop, ph0=0.0, w=1.0):
    """One tail of her scarf streaming out along sx (-1 or 1): a band of cloth cut square at its
    end, a stripe of gold across it there, in a slow wave the wind lifts and drops (thin, pointed
    and wriggling, the sash's tails it replaces were a plant's tendrils)."""
    pts = []
    for i in range(9):
        t = i / 8.0
        pts.append((x0 + sx * length * t, y0 + drop * t + math.sin(t * 4.6 + wave * 1.4 + ph0) * 1.7 * t ** 0.7))
    cel(draw, Limb(pts, [u * w for u in (1.3, 1.7, 1.9, 2.0, 2.0, 2.0, 2.0, 1.9, 1.9)], cap=False), WIND_DEEP,
        sh=(0.0, 0.7), lw=0.6)
    (ax, ay), (bx, by) = pts[6], pts[8]
    ln = math.hypot(bx - ax, by - ay) or 1.0
    nx, ny = -(by - ay) / ln * 1.5 * w, (bx - ax) / ln * 1.5 * w
    stroke(draw, [(pts[7][0] - nx, pts[7][1] - ny), (pts[7][0] + nx, pts[7][1] + ny)], 1.0, WIND_GOLD)


def _wind_tail(draw, pts, tie, tie_r):
    """The ponytail: thin at its tie, full below it, curling to a point."""
    cel(draw, Limb(pts, [1.7, 3.5, 3.2, 1.8, 0.4]), WIND_HAIR, sh=(0.9, 0.9))
    if tie is not None:
        cel(draw, Ell(tie[0], tie[1], tie_r[0], tie_r[1]), WIND_GOLD, sh=None, lw=0.7)


def _wind_fan(draw, at, ang, k=1.0, spread=50):
    """An open war fan, its pivot at `at`, opening along `ang`: pale sticks, a leaf of deep teal
    and a rim of pale gold, big enough to be a fan from a screen away."""
    fx, fy = at

    def edge(rad, step=10):
        return [(fx + math.cos(math.radians(ang + t)) * rad, fy + math.sin(math.radians(ang + t)) * rad)
                for t in range(-spread, spread + 1, step)]
    big = 10.6 * k
    cel(draw, Poly([(fx, fy)] + edge(big)), WIND_GOLD, sh=None, line_color=ink(WIND_DEEP), lw=0.8)
    Poly(edge(big - 1.5) + edge(3.4 * k)[::-1]).draw(draw, fill=WIND_DEEP)
    Poly([(fx, fy)] + edge(3.4 * k)).draw(draw, fill=(240, 248, 236))
    for (a, c) in zip(edge(3.6 * k, 25), edge(big - 1.7, 25)):
        stroke(draw, [a, c], 0.5, mix(WIND_DEEP, WIND_GOLD, 0.55))
    Poly([(fx, fy)] + edge(big)).draw(draw, fill=None, outline=ink(WIND_DEEP), width=0.8)


def draw_windwalker(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.92, main=0)       # she places her own arms
    p, d, b = r.pose, r.d, r.breath
    cx, sy = r.cx, r.sh_y
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    s = _hold_side(r)                                           # the hand with the fan
    free = -s
    walk = p.kind == "walk"
    wave = (0.0, 1.0, 0.0, -1.0)[frame] if walk else (0.0, 0.7, 1.3)[p.t] if not p.acting else (-0.8 if p.ready else 1.6)
    turn = frame if walk else (0.0, 0.5, 1.0)[p.t] if not p.acting else (-0.6 if p.ready else 1.8)
    sw = r.ph * 0.9 if walk else r.wind * (1.6 if p.idle else 0.9)
    style = HAIR_STYLES["swept"]
    # The fan: where its hand is and which way it opens. Held open and out from her; drawn back
    # past her cheek for "ready" (behind her in profile); swept across for "strike", to the far
    # hip head-on, out to its own side from behind, ahead and down in profile. `other` is the
    # empty hand, None while it hangs.
    other = None
    if d:
        fwd = lambda a: a if d > 0 else 180.0 - a
        if p.ready:
            hand, ang, other = (cx - d * 10.5, sy - 1.5), fwd(-125), (cx + d * 9.0, sy + 3.0)
        elif p.strike:
            hand, ang, other = (cx + d * 10.0, sy + 6.5), fwd(20), (cx - d * 7.0, sy + 6.0)
        else:
            hand, ang = (cx + d * 8.5, sy + 8.0 - b * 0.6), fwd(-40 - b * 4)
    else:
        out = lambda a: a if s > 0 else 180.0 - a
        if p.ready:
            hand, ang, other = (cx + s * 14.0, sy - 4.0), out(-72), (cx + free * 5.0, r.waist_y - 0.5)
        elif p.strike and r.back:
            # across in front of her to the far hip, which from behind is beyond her
            hand, ang, other = (cx + free * 10.4, r.hip_y - 1.5), 180.0 - out(28), (cx + s * 11.5, sy + 2.0)
        elif p.strike:
            hand, ang, other = (cx - s * 4.5, r.waist_y + 1.5), out(125), (cx + free * 12.0, sy + 1.0)
        else:
            hand, ang = (cx + s * 12.5, r.hip_y - 2.0 - b * 0.6), out(-35 - b * 4)

    def free_arm():
        if other is None:
            rig_arms(r, draw, WIND_ROBE, SKIN, cuff=WIND_MINT, sides=(free,))
        else:
            rig_arm_to(r, draw, free, other[0], other[1], WIND_ROBE, SKIN, cuff=WIND_MINT)

    def blade():
        """The wind the fan cuts, as a crescent where it swept."""
        if d:
            a0, a1 = (-64, 46) if d > 0 else (244, 134)
            slash(draw, cx + d * 5.5, sy + 3.0, 17.5, a0, a1, WIND_BLADE, width=5.0, rim=WIND_DEEP)
        elif r.back:
            a0, a1 = (-150, 18) if s < 0 else (-30, -198)
            slash(draw, cx - s * 2.0, sy + 3.0, 18.0, a0, a1, WIND_BLADE, width=4.8, rim=WIND_DEEP)
        else:
            a0, a1 = (-52, 118) if s > 0 else (232, 62)
            slash(draw, cx + s * 3.0, sy + 2.5, 16.5, a0, a1, WIND_BLADE, width=4.8, rim=WIND_DEEP)

    _wind_ring(draw, cx, r.base_y - 3.2, 10.5, 3.0, turn)
    beyond = r.back and p.strike
    if beyond:
        blade()                                                 # the cut is beyond her, and the fan at its end
        rig_arm_to(r, draw, s, hand[0], hand[1], WIND_ROBE, cuff=WIND_MINT, hand=False, stretch=1.7)
        _wind_fan(draw, (hand[0], hand[1] - 0.6), ang)
        rig_hand_at(r, draw, s, hand, SKIN)
    if not d and not r.back:
        _wind_tail(draw, [(hx + rx * 0.45, hy - ry * 0.75), (hx + rx + 3.4, hy - 2.6), (hx + rx + 4.2 + sw, hy + 4.0),
                          (hx + rx + 2.8 + sw * 1.5, hy + 9.0), (hx + rx + 4.6 + sw * 1.8, hy + 11.6)], None, None)
    # the scarf's tails, streaming from her throat away from the fan (behind her in profile)
    sx = -s if not d else -d
    nx, ny = cx + sx * (4.4 if not d else 3.0) + r.lean * 0.8, sy - 0.6
    if not r.back:
        _wind_scarf(draw, nx, ny, sx, wave, 16.5, -1.6)
        _wind_scarf(draw, nx, ny + 2.0, sx, wave, 11.5, 3.0, 2.2, 0.9)
    if d:
        free_arm()
    rig_legs(r, draw, WIND_MINT, (80, 150, 126))
    rig_robe(r, draw, WIND_ROBE, trim=WIND_MINT, flare=2.2, hem=r.hip_y + 3.4)
    # the sash: a wide band, clasped in front
    oy0 = r.waist_y + 0.2
    if d:
        band = RRect(cx - 4.6, oy0, cx + 4.7, oy0 + 3.4, 0.8)
    else:
        band = RRect(cx - r.hip_w - 0.7, oy0, cx + r.hip_w + 0.7, oy0 + 3.4, 0.8)
    cel(draw, band, WIND_DEEP, sh=(0.0, 0.8))
    if not r.back:
        cel(draw, Ell(cx + d * 3.2, oy0 + 1.7, 1.5, 1.5), WIND_GOLD, sh=None, lw=0.6)
    else:
        # the sash's bow on her back
        blob(draw, [Ell(cx - 2.7, oy0 + 1.3, 2.7, 2.0), Ell(cx + 2.7, oy0 + 1.3, 2.7, 2.0)], WIND_MINT, sh=(0.5, 0.6),
             lw=0.6)
        cel(draw, Ell(cx, oy0 + 1.6, 1.3, 1.6), lit(WIND_MINT, 0.8), sh=None, lw=0.6)
    if not d:
        free_arm()
    if not beyond:
        rig_arm_to(r, draw, s, hand[0], hand[1], WIND_ROBE, cuff=WIND_MINT, hand=False)
    # the scarf wound at her throat (and from behind its tails, over her back)
    if r.back:
        _wind_scarf(draw, nx, ny, sx, wave, 16.5, -1.6)
        _wind_scarf(draw, nx, ny + 2.0, sx, wave, 11.5, 3.0, 2.2, 0.9)
    if d:
        cel(draw, Ell(cx + r.lean * 0.8 + d * 0.2, sy - 0.9, 4.6, 2.3), WIND_DEEP, sh=(0.0, 0.7), lw=0.7)
    else:
        cel(draw, Poly(arc_pts(cx, sy - 2.6, r.sh_w + 0.6, 4.6, 0, 180, 12)), WIND_DEEP, sh=(0.0, 0.8), lw=0.7)
    mouth, mood = ("open", "sharp") if p.strike else ("set", "sharp") if p.ready else ("smile", None)
    if r.back:
        head_skull(r, draw, SKIN)
        # the hair's underside at the nape, so no skin shows through its hem
        clipped(draw, Ell(hx, hy, rx - 0.9, ry - 0.9),
                lambda l: Ell(hx, hy + ry - 2.4, rx * 0.8, 3.6).draw(l, fill=shade(WIND_HAIR, 1.3)))
        rig_hair(r, draw, WIND_HAIR, style, skin=SKIN)
        # the side ponytail, on the side it is on from the front
        _wind_tail(draw, [(hx - rx * 0.5, hy - ry * 0.7), (hx - rx - 3.4, hy - 2.6), (hx - rx - 4.2 - sw, hy + 4.0),
                          (hx - rx - 2.8 - sw * 1.5, hy + 9.0), (hx - rx - 4.6 - sw * 1.8, hy + 11.6)],
                   (hx - rx * 0.62, hy - ry * 0.6), (1.7, 2.2))
    else:
        rig_head(r, draw, SKIN, hair=WIND_HAIR, style=style, eye_color=(46, 160, 120), expression=mouth, mood=mood)
    if d:
        tx, ty = hx - d * (rx + 1.2), hy - 4.6
        _wind_tail(draw, [(tx, ty), (hx - d * (rx + 6.2), hy - 1.6), (hx - d * (rx + 6.6 + sw * 0.6), hy + 5.4),
                          (hx - d * (rx + 4.2 + sw * 1.3), hy + 10.6), (hx - d * (rx + 6.4 + sw * 1.6), hy + 13.2)],
                   (tx - d * 0.5, ty + 0.3), (1.6, 2.3))
    elif not r.back:
        cel(draw, Ell(hx + rx * 0.62, hy - ry * 0.6, 1.7, 2.2), WIND_GOLD, sh=None, lw=0.7)
    if p.strike and not r.back:
        blade()
    if not beyond:
        _wind_fan(draw, (hand[0], hand[1] - 0.6), ang)
        rig_hand_at(r, draw, s, hand, SKIN)


# ===================================================================
# MAGMA KNIGHT (17) -- volcanic plate; the helm is a little volcano
#
# The file's plate wearer, in a fantasy MMO's heavy armour: the helm
# that is a volcano (its crater alight, lava down its flanks), a
# breastplate of dark basalt split round a molten heart, big shoulder
# plates of rock rimmed in pale ash with a horn each and lava welling
# from under them, tassets, greaves, and a greatsword of volcanic glass
# with a channel of lava down its blade. Three values, so he is not one
# brown: the helm's warm rock, the body's charcoal, the pale rims; the
# lava is wide or it is not there (a crack under a unit across is gone
# at the size he is seen).
#
# Standing, the cracks, the eyes and the sword's channel pulse hotter
# and cooler with his breath and the crater's flame leans and gutters.
# To attack he heaves the greatsword up (behind his helm in profile,
# both hands on the hilt) and brings it down with a step: the blade's
# arc is molten, and what it flings off its edge is the magma he throws.
# ===================================================================

from sprite_base import second_grip, shine  # noqa: E402

MAG_ROCK = (112, 70, 62)
MAG_LIT = (148, 98, 78)
MAG_DARK = (70, 46, 48)
MAG_PIT = (40, 24, 26)
MAG_LAVA = (255, 122, 40)
MAG_HOT = (255, 216, 96)
MAG_FIRE = ((240, 80, 36), (255, 160, 52), (255, 236, 130))
MAG_PLATE = (84, 62, 74)        # the body's plates: a charcoal under the helm's brown, so the lava has a dark to glow on
MAG_TRIM = (232, 216, 200)      # the pale ash that rims every plate
MAG_GLASS = (62, 46, 62)        # the greatsword: volcanic glass
MAG_GLASS_LIT = (122, 96, 110)
MAG_ARC = (255, 150, 50)        # the blade's arc through the air, and its rim
MAG_ARC_RIM = (176, 44, 30)
MAG_WHITE = (255, 244, 180)     # lava at its hottest


def _mag_crack(draw, pts, heat=0.0, w=1.4):
    """A crack with lava in it: a band tapering to both ends, hotter down its middle and hotter
    again as `heat` rises (0 to 1: his breath)."""
    n = len(pts)
    Limb(pts, [0.3] + [w] * (n - 2) + [0.3], cap=False).draw(draw, fill=mix(MAG_LAVA, (255, 168, 56), heat))
    mid = lambda a, b: ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
    stroke(draw, [mid(pts[0], pts[1])] + list(pts[1:-1]) + [mid(pts[-2], pts[-1])], 0.6 + 0.3 * heat,
           mix(MAG_HOT, MAG_WHITE, heat))


def _mag_helm(draw, r, heat, sway, fierce=False):
    """A great helm of volcanic rock: a bucket of a face plate under a cone with a crater in
    its top, erupting, a band of pale ash where the two meet. The helm is the whole head: no
    skull shows under it. `fierce` is the blow: the eyes white hot, the crater flaring."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    top = hy - ry - 1.4
    brim = hy - 0.6
    bot = hy + ry + 0.4
    ax = hx - d * 0.6
    glow(draw, ax, top - 1.6, 7.4 + heat * 1.2, MAG_LAVA, 0.5 + 0.3 * heat)
    flame(draw, ax, top + 2.4, 12.0 + (1.4 if fierce else 0.0), 11.5 + heat * 1.6 + (1.4 if fierce else 0.0), MAG_FIRE,
          sway=sway - d * 1.6)
    # the face plate, in the cone's shadow along its top
    fw = rx + 0.3
    plate = Poly([(hx - fw, brim - 2.0), (hx + fw, brim - 2.0), (hx + fw, bot - 3.6), (hx + fw - 3.2, bot),
                  (hx - fw + 3.2, bot), (hx - fw, bot - 3.6)])
    cel(draw, plate, MAG_LIT, sh=(1.6, 1.0),
        regions=[(Poly([(hx - fw, brim - 2.0), (hx + fw, brim - 2.0), (hx + fw, brim + 2.6), (hx - fw, brim + 2.6)]),
                  shade(MAG_LIT, 1.6))])
    # the cone: concave flanks up to a jagged rim, its left face lit
    cw = fw + 0.7
    cone = ([(ax - 5.2, top), (ax - 3.2, top + 1.0), (ax - 1.0, top - 0.2), (ax + 1.0, top + 1.0), (ax + 3.2, top - 0.2)] +
            bez((ax + 5.2, top), (ax + 8.4, hy - 5.8), (hx + cw, brim - 0.6), 6) +
            arc_pts(hx, brim + 0.2, cw - 0.2, 1.2, 0, 180, 10) +
            bez((hx - cw, brim - 0.6), (ax - 8.4, hy - 5.8), (ax - 5.2, top), 6)[:-1])
    facet = Poly([(ax - 5.4, top - 1.0), (ax - 2.6, top - 1.0), (ax - 6.4, brim - 1.6), (hx - cw - 1.0, brim - 1.6)])
    cel(draw, Poly(cone), MAG_ROCK, sh=(1.8, 1.2), regions=[(facet, MAG_LIT)])
    # the band of ash along the cone's foot
    stroke(draw, arc_pts(hx, brim - 0.5, cw - 1.0, 1.3, 8, 172, 12), 1.3, MAG_TRIM)
    # lava running down from the crater
    if r.back:
        runs = ((-3.6, 6.6), (0.2, 15.0), (3.4, 8.6))
    elif d:
        runs = ((-d * 3.0, 5.4), (d * 1.2, 7.4))
    else:
        runs = ((-3.2, 5.4), (0.9, 8.2), (3.8, 4.6))
    for (u, ln) in runs:
        Limb([(ax + u, top + 0.4), (ax + u * 1.3, top + ln + heat * 0.9)], [1.5, 0.9]).draw(draw, fill=MAG_LAVA)
        stroke(draw, [(ax + u, top + 0.8), (ax + u * 1.2, top + ln * 0.6)], 0.6, mix(MAG_HOT, MAG_WHITE, heat))
    if r.back:
        # the plate's back: two rivets of ash, and the long run of lava down between them
        for s2 in (-1, 1):
            Ell(hx + s2 * (fw - 2.6), brim + 4.6, 1.0, 1.0).draw(draw, fill=MAG_TRIM)
        return
    # the visor: a slit across and, head-on, one down, with the eyes burning in it
    vx = hx + d * 3.0
    w = rx - 2.2 if not d else rx * 0.62
    slit = [RRect(vx - w, hy + 1.0, vx + w, hy + 4.6, 1.5)]
    if not d:
        slit.append(RRect(hx - 0.9, hy + 3.6, hx + 0.9, bot - 2.2, 0.6))
    blob(draw, slit, MAG_PIT, sh=None)
    eye = MAG_WHITE if fierce else mix(MAG_LAVA, MAG_HOT, heat)
    for s2 in ((-1, 1) if not d else (d,)):
        ex = vx + s2 * 4.2 if not d else vx + d * 2.6
        if fierce or heat > 0.7:
            clipped(draw, slit[0], lambda l: glow(l, ex, hy + 2.8, 4.2, MAG_LAVA, 1.0))
        Ell(ex, hy + 2.8, 2.5 + (0.3 if fierce else 0.0), 1.35 + (0.25 if fierce else 0.0)).draw(draw, fill=eye)


def _mag_sword(draw, at, ang, length=18.6, heat=0.0, hot=False):
    """The greatsword gripped at `at`, pointing along `ang`: a slab of volcanic glass, chipped,
    with a channel of lava down it, a crossguard of ash and a molten pommel. `heat` (0 to 1)
    brightens the channel; `hot` washes the whole blade, in the blow."""
    X = lambda pts: xform(pts, at[0], at[1], ang)
    w = 2.9
    mx, my = X([(length * 0.52, 0.0)])[0]
    glow(draw, mx, my, 5.2 + heat * 1.2, MAG_LAVA, 0.5 + 0.35 * heat)
    cel(draw, Limb(X([(-4.2, 0.0), (0.2, 0.0)]), [1.0, 1.0]), MAG_PIT, sh=None)
    px, py = X([(-5.0, 0.0)])[0]
    cel(draw, Ell(px, py, 1.6, 1.6), MAG_LAVA, sh=None, line_color=MAG_ARC_RIM, lw=0.7)
    Ell(px, py, 0.7, 0.7).draw(draw, fill=MAG_HOT)
    top = [(1.0, -w * 0.72), (length * 0.24, -w), (length - 4.8, -w * 0.94), (length - 1.4, -w * 0.3), (length + 0.8, w * 0.4)]
    bot = [(length - 2.8, w), (length * 0.56, w * 0.92), (length * 0.5, w * 0.56), (length * 0.42, w), (1.0, w * 0.72)]
    body = Poly(X(top + bot))
    cel(draw, body, MAG_GLASS, sh=None,
        regions=[(Poly(X(top[:4] + [(length - 1.0, -0.2), (1.0, -0.2)])), MAG_GLASS_LIT)])
    lava = mix(MAG_LAVA, (255, 168, 56), heat)
    Limb(X([(2.4, 0.0), (length * 0.34, 0.0), (length * 0.7, 0.0), (length - 3.2, 0.0)]), [0.9, 1.3, 1.1, 0.35],
         cap=False).draw(draw, fill=lava)
    stroke(draw, X([(3.4, 0.0), (length - 5.0, 0.0)]), 0.65 + 0.3 * heat, mix(MAG_HOT, MAG_WHITE, heat))
    cel(draw, Poly(X([(-0.9, -4.0), (1.1, -4.5), (1.6, -1.6), (1.6, 1.6), (1.1, 4.5), (-0.9, 4.0)])), MAG_TRIM,
        sh=(0.4, 0.5), lw=0.8)
    if hot:
        shine(draw, body, (255, 214, 120), 0.42)


def _mag_glob(draw, x, y, rad):
    """A gout of magma in the air: a molten ball in a light of its own, a scab of crust on it."""
    glow(draw, x, y, rad * 2.0, MAG_LAVA, 0.9)
    cel(draw, Ell(x, y, rad, rad), MAG_FIRE[0], sh=None, line_color=MAG_ARC_RIM, lw=0.8)
    Ell(x - rad * 0.1, y - rad * 0.1, rad * 0.7, rad * 0.7).draw(draw, fill=MAG_FIRE[1])
    Ell(x - rad * 0.2, y - rad * 0.2, rad * 0.38, rad * 0.38).draw(draw, fill=MAG_FIRE[2])
    if rad > 2.0:
        Poly([(x + rad * 0.2, y + rad * 0.5), (x + rad * 0.8, y + rad * 0.1), (x + rad * 0.62, y + rad * 0.74)]).draw(
            draw, fill=MAG_DARK)


def draw_magmaknight(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.3, head=0.96, main=0)     # he places his own arms
    p, d, cx, b = r.pose, r.d, r.cx, r.breath
    sy, base = r.sh_y, r.base_y
    walk = p.kind == "walk"
    s = _hold_side(r)                                           # the sword's hand
    off = -s
    # how hot he burns: with the stride, with the breath, and all the way for a blow
    heat = (0.0, 1.0, 0.0, 1.0)[frame] if walk else 1.0 if p.acting else (0.0, 0.5, 1.0)[p.t]
    sway = (0.0, 1.0, 0.0, -1.0)[frame] if walk else -1.4 if p.ready else 2.4 if p.strike else (0.0, 0.7, 1.3)[p.t]
    # Where the sword hand is and how the blade lies. Standing it is carried upright and out from
    # him, taller than his shoulder. For "ready" it is heaved up: behind the helm in profile (both
    # hands on the hilt), up past the cheek head-on. For "strike" it is brought down: into the
    # ground ahead of him in profile, across in front of him head-on, away beyond him from behind.
    length = 19.4
    grip2, other, behind = None, None, False
    if d:
        fwd = lambda a: a if d > 0 else 180.0 - a
        if p.ready:
            hand, ang, behind = (cx - d * 8.5, sy - 2.0), fwd(-132), True
        elif p.strike:
            hand, ang = (cx + d * 8.4, sy + 5.4), fwd(49)
        else:
            hand, ang = (cx + d * 5.2, r.waist_y - 0.2 - b * 0.6), fwd(-42 - b * 4)
        if p.acting:
            grip2 = second_grip(hand, ang, 3.0)
    else:
        out = lambda a: a if s > 0 else 180.0 - a
        if p.ready:
            hand, ang = (cx + s * (r.sh_w + 5.6), sy - 4.4), out(-80)
            other = (cx + off * (r.sh_w + 3.6), sy + 4.6)
        elif p.strike and r.back:
            hand, ang, length, behind = (cx + s * (r.sh_w + 6.4), sy - 1.6), out(-62), 13.5, True
            other = (cx + off * (r.sh_w + 3.6), r.hip_y - 1.0)
        elif p.strike:
            hand, ang, length = (cx + s * 2.2, r.waist_y + 0.4), out(124), 15.0
            other = (cx + off * (r.sh_w + 4.6), sy + 3.2)
        else:
            hand, ang = (cx + s * (r.sh_w + 3.2), r.hip_y - 2.0 - b * 0.7), out(-62 - b * 4)

    def arm(side, to):
        """One arm in its dark mail, a vambrace of rock on the forearm; says where its hand is."""
        if to is None:
            rig_arms(r, draw, MAG_DARK, MAG_LIT, sides=(side,), hands=False)
            pts = arm_pts(r, side)
        else:
            pts = arm_to(r, side, to[0], to[1])
            rig_arm_to(r, draw, side, to[0], to[1], MAG_DARK, hand=False)
        _, e, w, h = pts
        cel(draw, Limb([((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0), w], [2.7, 2.6]),
            MAG_ROCK if r.near(side) else shade(MAG_ROCK, 0.6), sh=(0.5, 0.3), lw=0.8)
        return h

    def fist(side, at):
        rig_hand_at(r, draw, side, at, MAG_LIT, hand_r=2.6)

    def sword():
        _mag_sword(draw, hand, ang, length, heat, hot=p.strike)

    def shoulder(side):
        """A shoulder plate of rock rimmed in ash, a horn on it, lava welling from under it."""
        size = 1.15
        sx, sy0 = r.shoulder(side)
        if d:
            k, px, py, lap = 0.86 * size, sx - d * 0.8, sy0 + 2.4 * size - 1.5 * 0.86 * size, -d * 0.3
            dr, ou = 0.0, 0.0
        else:
            dr, ou = 1.1, 2.5                                   # down and out from under the helm
            k, px, py, lap = size, sx + side * (ou + 1.6 * size), sy0 + dr - 1.5 * size, side
        for (u, ln) in ((-1.9, 3.0 + heat), (2.1, 4.4 - heat)):
            x0, y0 = px + lap * 1.1 * k + u * k, py + 3.4 * k
            Poly([(x0 - 1.2, y0), (x0 + 1.2, y0), (x0, y0 + ln)]).draw(draw, fill=MAG_LAVA)
        pauldron(r, draw, side, MAG_ROCK, trim=MAG_TRIM, size=size, spike=MAG_LIT, drop=dr, out=ou)

    def arc():
        if d:
            a0, a1 = (296, 402) if d > 0 else (244, 138)
            slash(draw, cx + d * 4.5, sy + 3.0, 16.8, a0, a1, MAG_ARC, width=4.8, rim=MAG_ARC_RIM)
        elif r.back:
            a0, a1 = (255, 375) if s > 0 else (285, 165)
            slash(draw, cx + s * 2.0, sy + 2.0, 18.0, a0, a1, MAG_ARC, width=4.6, rim=MAG_ARC_RIM)
        else:
            a0, a1 = (232, 62) if s < 0 else (-52, 118)
            slash(draw, cx + s * 3.0, sy + 2.5, 16.8, a0, a1, MAG_ARC, width=4.8, rim=MAG_ARC_RIM)

    def magma():
        """What the blow flings: off the blade's edge and on along his aim."""
        if d:
            _mag_glob(draw, cx + d * 20.4, base - 13.0, 2.9)
            _mag_glob(draw, cx + d * 16.6, base - 22.0, 1.7)
        elif r.back:
            _mag_glob(draw, cx + s * 18.6, base - 37.0, 2.7)
            _mag_glob(draw, cx + s * 22.4, base - 31.6, 1.6)
        else:
            x, y = cx - s * 12.0, base - 8.4
            burst(draw, x, y, 6.6, MAG_ARC, points=6, rot=-90, fat=1.6, core=MAG_HOT, rim=MAG_ARC_RIM)
            _mag_glob(draw, x, y, 3.4)

    # --- behind the body ---
    if r.back and p.strike:
        arc()                                                   # the blow lands beyond him
        magma()
        sword()
    if d:
        far = arm(-d, grip2)
        if grip2 is None:
            fist(-d, far)

    # --- legs and body ---
    rig_legs(r, draw, MAG_DARK, MAG_LIT, width=1.15)
    for side in ((-1, 1) if not d else (-d, d)):                # greaves: a shin plate, a knee of ash
        hx0, hy0 = r.hip(side)
        fx, fy = r.foot(side)
        near = r.near(side)
        a = (hx0 + (fx - hx0) * 0.44, hy0 + (fy - hy0) * 0.44)
        c = (hx0 + (fx - hx0) * 0.96, hy0 + (fy - hy0) * 0.96 - 1.0)
        cel(draw, Limb([a, c], [3.2, 2.7]), MAG_ROCK if near else shade(MAG_ROCK, 0.6), sh=(0.7, 0.0), lw=0.8)
        Ell(a[0], a[1] - 0.1, 1.5, 1.2).draw(draw, fill=MAG_TRIM if near else shade(MAG_TRIM, 0.6))
    rig_torso(r, draw, MAG_DARK)
    # tassets under the belt, rimmed along their feet
    top, bot = r.waist_y + 1.0, r.hip_y + 3.4
    if d:
        plates = [[(cx - d * 4.9, top), (cx + d * 5.1, top), (cx + d * 5.8, bot), (cx - d * 5.4, bot - 0.4)]]
    else:
        hw = r.hip_w + 0.4
        plates = [[(cx - hw, top), (cx - 0.7, top), (cx - 1.1, bot), (cx - hw - 1.2, bot - 0.8)],
                  [(cx + hw, top), (cx + 0.7, top), (cx + 1.1, bot), (cx + hw + 1.2, bot - 0.8)]]
    for pts in plates:
        cel(draw, Poly(pts), MAG_PLATE, sh=(1.0, 0.6))
        stroke(draw, [(pts[2][0], pts[2][1] - 0.8), (pts[3][0], pts[3][1] - 0.8)], 1.0, MAG_TRIM)
    # the breastplate, split round its molten heart
    top, bot = sy - 2.0, r.waist_y + 0.8
    ln = r.lean * 0.8
    if d:
        plate = Poly([(cx - d * 3.4 + ln, top), (cx + d * 3.0 + ln, top), (cx + d * 5.0 + ln, top + 2.0),
                      (cx + d * 4.8, bot), (cx - d * 4.6, bot), (cx - d * 5.0 + ln, top + 1.6)])
    else:
        w = r.sh_w - 0.2
        plate = Poly([(cx - w + 1.6, top), (cx + w - 1.6, top), (cx + w, top + 1.4), (cx + w - 0.8, bot),
                      (cx - w + 0.8, bot), (cx - w, top + 1.4)])
    cel(draw, plate, MAG_PLATE, sh=(1.3, 0.8), hi=(0.8, 0.8))
    hy0 = sy + 2.6
    if d:
        clipped(draw, plate, lambda l: glow(l, cx + d * 3.4, hy0, 4.0 + heat, MAG_LAVA, 0.7 + 0.3 * heat))
        _mag_crack(draw, [(cx + d * 2.4 + ln, sy - 0.8), (cx + d * 4.2 + ln * 0.5, sy + 1.6), (cx + d * 2.6, sy + 3.6),
                          (cx + d * 4.2, r.waist_y + 0.4)], heat, 1.4)
    elif r.back:
        clipped(draw, plate, lambda l: glow(l, cx, hy0 + 0.6, 5.0 + heat, MAG_LAVA, 0.7 + 0.3 * heat))
        _mag_crack(draw, [(cx - 5.4, sy - 0.6), (cx - 2.0, sy + 1.6), (cx, hy0 + 0.8)], heat, 1.4)
        _mag_crack(draw, [(cx + 5.4, sy - 0.6), (cx + 2.2, sy + 1.4), (cx, hy0 + 0.8)], heat, 1.4)
        _mag_crack(draw, [(cx, hy0 + 0.2), (cx + 0.8, hy0 + 2.4), (cx - 0.4, bot)], heat, 1.5)
    else:
        clipped(draw, plate, lambda l: glow(l, cx, hy0, 5.0 + heat, MAG_LAVA, 0.7 + 0.3 * heat))
        _mag_crack(draw, [(cx - 5.6, hy0 - 1.6), (cx - 3.4, hy0 - 2.2), (cx - 0.8, hy0 - 0.6)], heat, 1.2)
        _mag_crack(draw, [(cx + 0.8, hy0 + 0.6), (cx + 3.6, hy0 + 0.2), (cx + 5.6, hy0 + 2.2)], heat, 1.2)
        _mag_crack(draw, [(cx, hy0 + 1.6), (cx - 0.8, hy0 + 3.2), (cx + 0.4, bot)], heat, 1.2)
        heart = [(cx, hy0 - 2.7), (cx + 2.1, hy0), (cx, hy0 + 2.9), (cx - 2.1, hy0)]
        cel(draw, Poly(heart), mix(MAG_LAVA, (255, 168, 56), heat), sh=None, line_color=MAG_ARC_RIM, lw=0.7)
        Poly([(cx + (x - cx) * 0.5, hy0 + (y - hy0) * 0.5) for (x, y) in heart]).draw(draw, fill=mix(MAG_HOT, MAG_WHITE, heat))
    rig_belt(r, draw, MAG_DARK, buckle=MAG_TRIM, y=r.waist_y - 0.2)
    if not r.back:
        gem(draw, cx + d * 3.2, r.waist_y + 0.9, 1.3, MAG_LAVA)

    # --- arms, shoulders, head ---
    if d:
        if behind:
            sword()                                             # heaved up behind the helm
        near = arm(d, hand)
        if behind:
            fist(d, near)
        shoulder(d)
    else:
        near = arm(s, hand)
        o = arm(off, other)
        fist(off, o)
        for side in (-1, 1):
            shoulder(side)
    _mag_helm(draw, r, heat, sway, fierce=p.strike)

    # --- in front of everything ---
    if p.strike and not r.back:
        arc()
    if not behind:
        sword()
        if grip2 is not None:
            fist(-d, grip2)
    if not (d and behind):
        fist(s, near)
    if p.strike and not r.back:
        magma()
    # an ember or two off the crater, by turns
    if p.idle or walk:
        k = p.t if p.idle else frame
        ex, ey = ((0.0, 0.0), (6.6, -2.4), (-6.4, 0.6), (7.0, 1.6))[k % 4]
        if k:
            sparkle(draw, r.hx + ex, r.head_cy - r.head_ry - 6.0 + ey, 1.5, MAG_HOT)


# ===================================================================
# FROSTBITE (18) -- an ice imp: a mohawk of icicles, long ears, a
# fanged grin, an ice dagger in each fist
#
# A frost assassin in what a rogue wears where a fantasy MMO has imps:
# a scarf of indigo wound round his throat (its ends knotted at the nape
# and hanging down his back), bracers and shin wraps of dark hide, the
# ragged kilt under its fur band. Three values, so he is not one pale
# blue from crown to toe and holds on snow: the deep blue of his skin,
# the near white of his ice, the dark of scarf and hide. The crest of
# icicles runs on down the back of his skull, between dark markings.
# (He had a tail with a barb of ice for one round: beside two daggers it
# was a third arm with a third blade.)
#
# Standing, his ears twitch, his breath smokes in the cold and a glint
# goes from dagger to dagger. To attack he cocks one dagger
# back by his ear, the other held across him ("ready"), and flings it:
# the shard in the air along his aim, a comet's tail of frost behind
# it, the other blade thrown back for balance ("strike").
# ===================================================================

FROST_SKIN = (106, 170, 230)
FROST_FUR = (246, 250, 255)
FROST_FUR_SH = (200, 216, 240)
FROST_HIDE = (62, 86, 160)
FROST_ICE = (214, 242, 255)
FROST_LASH = (34, 52, 104)
FROST_MOUTH = (32, 44, 96)
FROST_SCARF = (94, 70, 170)     # the scarf: an indigo toward violet, so it is not one more blue
FROST_WRAP = (50, 62, 124)      # bracers, shin wraps, the daggers' grips
FROST_SILVER = (226, 236, 250)
FROST_FLASH = (150, 220, 255)   # frost in the air, and its rim
FROST_RIM = (44, 100, 196)
FROST_MARK = (66, 118, 196)     # the markings on his skull


def _frost_dagger(draw, at, ang, far=False, k=1.0):
    """A dagger of ice gripped at `at`, its blade along `ang`: a broad shard on a wrapped grip
    with a silver guard."""
    X = lambda pts: xform(pts, at[0], at[1], ang, k)
    cel(draw, Limb(X([(-3.0, 0.0), (0.6, 0.0)]), [0.95 * k, 0.95 * k]), FROST_WRAP, sh=None, lw=0.7)
    bx, by = X([(0.9, 0.0)])[0]
    crystal(draw, bx, by, ang, 10.4 * k, 3.7 * k, color=shade(FROST_ICE, 0.9) if far else FROST_ICE)
    cel(draw, Poly(X([(0.2, -2.3), (1.3, -2.3), (1.3, 2.3), (0.2, 2.3)])), shade(FROST_SILVER, 0.8) if far else FROST_SILVER,
        sh=None, lw=0.7)


def _frost_shard(draw, x, y, ang, k=1.0):
    """The thrown shard in the air from (x, y) along `ang`, a comet's tail of frost behind it."""
    gout(draw, x, y, ang + 180.0, 8.6 * k, 2.3 * k, colors=(FROST_FLASH, (214, 242, 255), (255, 255, 255)), rim=FROST_RIM)
    glow(draw, x + math.cos(math.radians(ang)) * 4.0 * k, y + math.sin(math.radians(ang)) * 4.0 * k, 5.0 * k,
         FROST_FLASH, 0.9)
    crystal(draw, x - math.cos(math.radians(ang)) * 0.8, y - math.sin(math.radians(ang)) * 0.8, ang, 10.0 * k, 4.2 * k,
            color=FROST_ICE)


def _frost_grin(draw, r, k=1.0):
    """A wide mouth full of teeth: dark, so the fangs show against the face. `k` opens it."""
    _, _, _, mx, my = face_anchor(r)
    d = r.d
    if d:
        a, b = (mx - d * 2.8, my - 0.6), (mx + d * 3.3, my - 2.0)
        shape = Poly(bez(a, (mx + d * 0.6, my - 0.4), b, 6) + bez(b, (mx + d * 1.2, my + 2.8 * k), a, 6)[1:-1])
        teeth = Poly([(a[0], my - 1.0), (b[0], my - 2.4), (mx + d * 2.5, my - 0.2), (mx + d * 1.6, my - 1.2),
                      (mx + d * 0.6, my + 0.5), (mx - d * 0.3, my - 0.8), (mx - d * 1.2, my + 0.3)])
    else:
        a, b = (mx - 3.7, my - 1.5), (mx + 3.7, my - 1.5)
        shape = Poly(bez(a, (mx, my - 0.1), b, 8) + bez(b, (mx, my + 3.6 * k), a, 8)[1:-1])
        teeth = Poly([(mx - 3.4, my - 1.8), (mx + 3.4, my - 1.8), (mx + 2.5, my + 0.9), (mx + 1.6, my - 0.5),
                      (mx + 0.8, my + 0.5), (mx, my - 0.3), (mx - 0.8, my + 0.5), (mx - 1.6, my - 0.5),
                      (mx - 2.5, my + 0.9)])
    cel(draw, shape, FROST_MOUTH, sh=None, regions=[(teeth, (255, 255, 255))], lw=0.7)


def _frost_cloth(draw, pts, w0=1.5, w1=1.8, color=FROST_SCARF):
    """A scarf's end along `pts`: a band, cut square, so it is cloth and not a tendril."""
    n = len(pts)
    cel(draw, Limb(pts, [w0 + (w1 - w0) * i / float(n - 1) for i in range(n)], cap=False), color, sh=(0.5, 0.4), lw=0.8)


def _frost_breath(draw, x, y, k):
    """His breath in the cold: a small puff, lined in pale blue."""
    blob(draw, [Ell(x, y, 2.2 * k, 1.5 * k), Ell(x + 1.6 * k, y - 0.9 * k, 1.5 * k, 1.2 * k), Ell(x - 1.5 * k, y - 0.5 * k, 1.3 * k, 1.1 * k)],
         FROST_FUR, sh=(0.4, 0.5), tone=FROST_FUR_SH, line_color=(120, 160, 222), lw=0.6)


def draw_frostbite(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.9, head=1.0, main=0)      # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    sy = r.sh_y
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    walk = p.kind == "walk"
    s = _hold_side(r)                                           # the hand that throws
    off = -s
    sw = r.ph * 0.9 if walk else r.wind * (1.4 if p.idle else 0.8)      # what hangs: the scarf's ends
    twitch = (0.0, 0.7, 1.4)[p.t] if p.idle else 1.6 if p.strike else -0.9 if p.ready else 0.0
    out = lambda side, a: a if side > 0 else 180.0 - a
    # Where each hand is and how its dagger lies (None: the rig's own arm, the dagger point down
    # and out; an angle of None: an empty hand), and the shard in the air. "Ready": the throwing
    # dagger cocked back by the ear (behind the nape in profile), the other across him. "Strike":
    # the hand flung at the mark and empty, the shard beyond it, the other blade thrown back.
    throw, tang, other, oang, shard = None, None, None, None, None
    if d:
        fwd = lambda a: a if d > 0 else 180.0 - a
        if p.ready:
            throw, tang = (cx - d * 10.4, sy + 1.6), fwd(-142)
            other, oang = (cx + d * 8.4, sy + 4.6), fwd(-30)
        elif p.strike:
            throw = (cx + d * 10.2, sy + 3.2)
            other, oang = (cx - d * 7.6, sy + 6.6), fwd(152)
            shard = (cx + d * 13.6, sy + 2.4, fwd(3), 1.0)
    elif p.ready:
        throw, tang = (cx + s * (rx + 3.2), sy - 5.4), out(s, -72)
        other, oang = (cx + off * 3.2, r.waist_y - 0.6), out(off, 118)
    elif p.strike and r.back:
        throw = (cx + s * (r.sh_w + 7.2), sy - 2.0)
        other, oang = (cx + off * (r.sh_w + 3.6), r.hip_y - 1.0), out(off, 52)
        shard = (throw[0] + s * 2.2, throw[1] - 3.2, out(s, -56), 1.0)
    elif p.strike:
        throw = (cx + s * 3.0, r.waist_y + 2.2)
        other, oang = (cx + off * (r.sh_w + 5.4), sy + 1.4), out(off, -34)
        shard = (cx + s * 1.4, r.hip_y + 0.8, 90.0 - s * 6, 1.25)

    def arm(side, to):
        """One bare arm with its bracer of hide, and where its hand is."""
        if to is None:
            o = 1.5 if not d else 0.0
            rig_arms(r, draw, FROST_SKIN, FROST_SKIN, sides=(side,), hands=False, out=o)
            pts = arm_pts(r, side, 0.0, 0.0, o)
        else:
            pts = arm_to(r, side, to[0], to[1], 1.55)
            rig_arm_to(r, draw, side, to[0], to[1], FROST_SKIN, hand=False, stretch=1.55)
        _, e, w, h = pts
        cel(draw, Limb([((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0), w], [2.15, 2.05]),
            FROST_WRAP if r.near(side) else shade(FROST_WRAP, 0.6), sh=(0.4, 0.3), lw=0.8)
        return h

    def dagger(side, at, ang):
        """A hand and what is in it: the dagger first, the fingers closed over its grip."""
        acting = (throw if side == s else other) is not None
        if not acting:
            ang = 90 - (side * 44 if not d else d * 50)         # point down and out (forward, in profile)
        if ang is not None:
            _frost_dagger(draw, (at[0], at[1] + (0.0 if acting else 0.4)), ang, far=not r.near(side))
        rig_hand_at(r, draw, side, at, FROST_SKIN)

    # --- behind the body ---
    if shard is not None and r.back:
        _frost_shard(draw, *shard)                              # the throw is beyond him
    if d:
        far = arm(off, other)
        dagger(off, far, oang)

    # --- legs and body ---
    rig_legs(r, draw, FROST_SKIN, shade(FROST_SKIN, 1.4), bare=True)
    for side in ((-1, 1) if not d else (-d, d)):                # shin wraps
        hx0, hy0 = r.hip(side)
        fx, fy = r.foot(side)
        a = (hx0 + (fx - hx0) * 0.5, hy0 + (fy - hy0) * 0.5)
        c = (hx0 + (fx - hx0) * 0.9, hy0 + (fy - hy0) * 0.9 - 0.8)
        cel(draw, Limb([a, c], [2.5, 2.3]), FROST_WRAP if r.near(side) else shade(FROST_WRAP, 0.6), sh=(0.5, 0.0), lw=0.8)
    rig_torso(r, draw, FROST_SKIN)
    # a ragged kilt of dark hide under a fur waistband
    top, hem = r.waist_y - 0.2, r.hip_y + 2.0
    ks = sw * 0.6
    if d:
        kilt = [(cx - d * 4.9, top), (cx + d * 5.1, top), (cx + d * 5.9 + ks, hem), (cx + d * 3.6 + ks, hem + 2.8),
                (cx + d * 1.6 + ks, hem + 0.5), (cx - d * 0.8 + ks, hem + 3.0), (cx - d * 3.2 + ks, hem + 0.5),
                (cx - d * 5.9 + ks, hem + 2.6)]
        band = [Ell(cx + u, top + 0.7, 2.4, 1.6) for u in (-3.2, 0.0, 3.2)]
    else:
        w = r.hip_w + 1.0
        kilt = [(cx - w, top), (cx + w, top), (cx + w + 1.0 + ks, hem), (cx + 5.6 + ks, hem + 2.8), (cx + 3.4 + ks, hem + 0.5),
                (cx + 1.2 + ks, hem + 3.2), (cx - 1.2 + ks, hem + 0.7), (cx - 3.4 + ks, hem + 3.0),
                (cx - 5.4 + ks, hem + 0.5), (cx - w - 1.0 + ks, hem + 2.6)]
        band = [Ell(cx + u, top + 0.7, 2.3, 1.6) for u in (-5.6, -2.8, 0.0, 2.8, 5.6)]
    cel(draw, Poly(kilt), FROST_HIDE, sh=(1.0, 0.8))
    blob(draw, band, FROST_FUR, sh=(0.5, 0.7), tone=FROST_FUR_SH)
    # --- arms, and the scarf over the shoulders ---
    hands = {}
    if d:
        hands[s] = arm(s, throw)
    else:
        hands[s] = arm(s, throw)
        hands[off] = arm(off, other)
    ln = r.lean * 0.8
    if d:
        # its end on the wind behind him
        nx, ny = cx + ln - d * 3.2, sy - 1.0
        _frost_cloth(draw, [(nx, ny), (nx - d * 4.0, ny + 0.8 - sw * 0.5), (nx - d * 8.0, ny + 0.2 + sw * 0.9)])
        cel(draw, Ell(cx + ln + d * 0.2, sy - 0.9, 5.0, 2.7), FROST_SCARF, sh=(0.0, 0.8), lw=0.8)
    else:
        if not r.back:
            # one end hanging down his chest
            ex = cx + off * 3.4
            _frost_cloth(draw, [(ex, sy + 0.6), (ex + off * 0.4 + sw * 0.4, sy + 4.0), (ex + off * 0.2 + sw * 0.9, sy + 7.4)])
        cel(draw, Poly(arc_pts(cx, sy - 2.8, r.sh_w + 2.0, 5.2, 0, 180, 12)), FROST_SCARF, sh=(0.0, 0.9), lw=0.8)
        if r.back:
            # the knot at the nape and both ends down his back
            ky = sy + 0.8
            for s2, lng in ((-1, 9.4), (1, 7.8)):
                _frost_cloth(draw, [(cx + s2 * 0.6, ky), (cx + s2 * 2.2 + sw * 0.6, ky + lng * 0.5),
                                    (cx + s2 * 3.2 + sw * 1.1, ky + lng)], 1.4, 1.7)
            cel(draw, Ell(cx, ky, 2.4, 1.9), FROST_SCARF, sh=(0.5, 0.5), lw=0.8)

    # --- head ---
    # long ears: head-on they stand out from behind the skull, and twitch
    inner = shade(FROST_SKIN, 1.3)
    if not d:
        for s2 in (-1, 1):
            ex = hx + s2 * (rx - 1.8)
            tip = (ex + s2 * 7.4, hy - 4.6 - twitch * 0.9)
            cel(draw, Poly([(ex, hy - 1.8), tip, (ex + s2 * 0.8, hy + 4.0)]), FROST_SKIN, sh=(0.3, 0.4),
                regions=[(Poly([(ex + s2 * 1.2, hy - 0.4), (tip[0] - s2 * 1.6, tip[1] + 1.0), (ex + s2 * 1.4, hy + 2.8)]), inner)])
    head_skull(r, draw, FROST_SKIN, ears=False)
    if d:
        # in profile the near ear lies along the head and sweeps up and back past it
        tip = (hx - d * (rx + 5.0), hy - 6.0 - twitch * 0.9)
        ear = bez((hx - d * 3.0, hy - 2.6), (hx - d * 9.0, hy - 6.4), tip, 6) + \
            bez(tip, (hx - d * 9.4, hy - 0.6), (hx - d * 4.4, hy + 3.4), 6)[1:]
        cel(draw, Poly(ear), FROST_SKIN, sh=None,
            regions=[(Poly([(hx - d * 4.4, hy + 0.8), (hx - d * (rx - 2.4), hy - 2.6), (hx - d * 4.6, hy + 2.6)]), inner)])
    if r.back:
        # dark markings either side of the crest
        for s2 in (-1, 1):
            for (u, v) in ((6.6, -3.0), (7.4, 1.4), (6.4, 5.4)):
                stroke(draw, [(hx + s2 * u, hy + v), (hx + s2 * (u - 3.6), hy + v + 1.8)], 1.5, FROST_MARK)
    else:
        head_face(r, draw, FROST_SKIN, iris=(26, 104, 204), mood="sharp", mouth=None, blush=False, brows=False,
                  lash=FROST_LASH)
        _frost_grin(draw, r, 1.45 if p.strike else 0.55 if p.ready else 1.0)
    # the icicles: a fan across the crown head-on, a ridge over the skull from the side and behind
    if d:
        for (phi, lng) in ((-20, 8.0), (4, 10.4), (27, 9.0), (48, 6.0)):
            a = math.radians(phi)
            crystal(draw, hx - d * math.sin(a) * (rx - 2.2), hy - math.cos(a) * (ry - 2.2), -90 - d * (phi + 10), lng, 3.5,
                    color=FROST_ICE)
    else:
        for (u, a, lng) in ((-6.6, -122, 6.6), (-3.4, -105, 9.2), (0.0, -90, 11.2), (3.4, -75, 9.2), (6.6, -58, 6.6)):
            crystal(draw, hx + u, hy - ry + 3.6, a, lng, 3.6, color=FROST_ICE)
        if r.back:
            for (v, lng) in ((8.2, 7.4), (12.6, 6.6), (16.6, 5.6), (20.0, 4.6)):
                crystal(draw, hx, hy - ry + v, -90, lng, 4.2, color=FROST_ICE)

    # --- what the hands hold, and the throw ---
    if shard is not None and not r.back and not d:
        # at the camera: the shard low in front of him, in a flash
        burst(draw, shard[0], shard[1] + 4.0, 8.4, FROST_FLASH, points=6, rot=-90, fat=1.6, rim=FROST_RIM)
    dagger(s, hands[s], tang)
    if not d:
        dagger(off, hands[off], oang)
    if shard is not None and not r.back:
        if d:
            _frost_shard(draw, *shard)
        else:
            crystal(draw, shard[0], shard[1], shard[2], 10.0 * shard[3], 4.4 * shard[3], color=FROST_ICE)
    # standing: his breath in the cold, and a glint from blade to blade
    if p.idle and not r.back:
        _, _, _, mx, my = face_anchor(r)
        k = (0.0, 0.75, 1.0)[p.t]
        _frost_breath(draw, mx + (d * (4.6 + p.t * 0.8) if d else 5.2 + p.t * 0.6), my + 0.6 - p.t * 0.4, k)
    if p.idle or walk:
        k = p.t if p.idle else frame
        side = (s, off)[k % 2] if not d else s
        if k and (side in hands) and (throw is None):
            a = math.radians(90 - (side * 44 if not d else d * 50))
            hxy = hands[side]
            sparkle(draw, hxy[0] + math.cos(a) * (4.0 + k * 2.0), hxy[1] + math.sin(a) * (4.0 + k * 2.0), 2.3, (255, 255, 255))


# ===================================================================
# SANDSTORM (19) -- turban and veil, desert robes, a scimitar
#
# A desert nomad in a fantasy MMO's layers: the striped turban and the
# red veil that are his, the sand robe, and over it a half cloak of
# indigo edged in gold (a crescent moon on its back), gold at his wrists
# and a scimitar broad enough to be seen. Sand goes with him: a little
# dust devil turns at his heel (puffs of dust either side of his feet
# were a pair of slippers), and standing his veil's ends and his
# turban's tail stir and a glint runs up the blade. To attack he drops
# the scimitar low behind him, his free hand out at his mark ("ready"),
# and sweeps it up and across: the crescent the blade leaves is sand,
# flung on along his aim in a spray of grit ("strike").
# ===================================================================

SAND = (214, 172, 108)          # the robe: a step deeper than sand, so he is not the Lagoon's colour
SAND_RED = (196, 60, 52)
SAND_TURBAN = (244, 230, 196)   # the turban's cloth, paler than the robe
SAND_FOLD = (204, 174, 124)     # every other winding of it
SAND_INDIGO = (56, 84, 138)     # the half cloak: the one cool, dark thing on him
SAND_DUST = (240, 212, 150)     # sand in the air, and the line that holds it on sand
SAND_DUST_SH = (212, 172, 110)
SAND_DUST_RIM = (158, 106, 56)

from sprite_base import gem  # noqa: E402


def _sm_wedge(ax, ay, a0, a1, rad=40.0):
    return Poly([(ax, ay)] + [(ax + rad * math.cos(math.radians(a)), ay + rad * math.sin(math.radians(a)))
                              for a in (a0, a1)])


def _sm_turban(draw, r):
    """A wound turban, wider than the head and down over the ears and the nape: windings fan
    out from the jewel in two tones, which is what says "wound cloth" at 77px (two hairlines on
    a plain dome said mushroom). Its brim rises to a point over the brow so the eyes are clear."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    if r.back:
        shape = Poly(arc_pts(hx, hy - 4.6, rx + 3.2, ry + 0.6, 150, 390, 40) +
                     [(hx + 10.5, hy + 5.4), (hx, hy + 7.2), (hx - 10.5, hy + 5.4)])
        ax, ay = hx + 10.0, hy + 3.4        # where the end is tucked in, on his right
        bands = [_sm_wedge(ax, ay, a, a + 20) for a in (186, 226, 266)]
    elif d:
        local = arc_pts(-1.2, -4.6, rx + 2.9, ry + 0.6, 6.8, -208, 40) + \
            [(-12.6, 5.2), (-9.0, 6.8), (-4.6, 4.8), (-1.0, 0.2), (4.0, -3.0), (rx + 0.6, -3.4)]
        shape = Poly([(hx + d * u, hy + v) for (u, v) in local])
        ax, ay = hx + d * (rx - 0.5), hy - 3.6
        bands = [_sm_wedge(ax, ay, a if d > 0 else 180 - a, (a + 20) if d > 0 else 160 - a) for a in (190, 228, 262)]
    else:
        shape = Poly(arc_pts(hx, hy - 4.6, rx + 3.2, ry + 0.6, 150, 390, 40) +
                     [(hx + 11.0, hy - 0.4), (hx + 5.5, hy - 3.0), (hx, hy - 6.2), (hx - 5.5, hy - 3.0), (hx - 11.0, hy - 0.4)])
        ax, ay = hx, hy - 6.2
        bands = [_sm_wedge(ax, ay, a, a + 19) for a in (-31, -72, 192, 233)]
    cel(draw, shape, SAND_TURBAN, sh=(1.5, 1.2), tone=shade(SAND_FOLD, 0.5), regions=[(b, SAND_FOLD) for b in bands])


def _sm_scimitar(draw, x, y, ang, flip, k=1.0, glint=None, hot=False):
    """A scimitar gripped at (x, y): the blade sweeps up from the grip and broadens to a clipped
    point (the kit's curved sword at this size is a straight knife), a gold guard and pommel on
    a red grip. `glint` (0 to 1) puts a twinkle that far up it; `hot` washes it pale, in the blow."""
    X = lambda pts: xform(pts, x, y, ang, k, flip)
    spine = [(0.4, -1.1), (4.0, -1.8), (8.0, -3.4), (11.4, -5.9), (13.4, -8.6)]
    edge = [(14.1, -6.2), (13.5, -3.8), (11.8, -1.0), (8.2, 1.2), (4.0, 1.8), (0.4, 1.2)]
    mid = [(0.4, 0.1), (4.0, 0.1), (8.0, -1.0), (11.5, -3.2), (13.7, -7.2)]
    cel(draw, Poly(X(spine + edge)), STEEL, sh=None, regions=[(Poly(X(mid + edge)), shade(STEEL, 1.0))])
    stroke(draw, X([(1.6, -0.7), (7.6, -2.3), (11.0, -4.6)]), 0.6, lit(STEEL, 1.4))
    cel(draw, Limb(X([(-3.6, 0.0), (-0.2, 0.0)]), [0.95 * k, 0.95 * k]), SAND_RED, sh=None)
    px, py = X([(-4.2, 0.3)])[0]
    cel(draw, Ell(px, py, 1.3 * k, 1.3 * k), GOLD, sh=None)
    cel(draw, Poly(X([(-0.6, -2.9), (0.8, -2.9), (0.8, 2.9), (-0.6, 2.9)])), GOLD, sh=None)
    if hot:
        shine(draw, Poly(X(spine + edge)), (255, 244, 214), 0.5)
    if glint is not None:
        gx, gy = X([(2.0 + 10.0 * glint, -0.6 - 4.6 * glint * glint)])[0]
        sparkle(draw, gx, gy, 2.5, (255, 255, 255))


def _sm_tail(draw, pts, color, w=(1.5, 1.3, 0.8)):
    cel(draw, Limb(pts, list(w)), color, sh=(0.5, 0.3))


def _sm_grit(draw, pts):
    """Grains of sand in the air: (x, y, radius), big enough to be seen and each lined."""
    for (x, y, rad) in pts:
        cel(draw, Ell(x, y, rad, rad), SAND_DUST, sh=None, line_color=SAND_DUST_RIM, lw=0.5)


def _sm_devil(draw, x, y, turn, k=1.0):
    """A little dust devil turning on the ground at (x, y): a twist of lobes narrowing to its
    foot (a wind drawn as a cone is a traffic cone), each thrown a little to one side and the
    other as `turn` steps on, paler streaks wound round it and a grain or two off its top. Lined
    in a brown that holds on sand."""
    lean = lambda i: math.sin(turn * 2.1 + i * 1.7) * 0.9 * k
    blob(draw, [Ell(x + lean(i), y - h * k, w * k, 1.75 * k) for i, (h, w) in
                enumerate(((0.9, 1.1), (3.0, 1.9), (5.4, 2.8), (8.0, 3.7)))], SAND_DUST, sh=(0.6, 0.6), tone=SAND_DUST_SH,
         line_color=SAND_DUST_RIM, lw=0.6)
    for i, (h, w) in enumerate(((3.0, 1.5), (5.4, 2.4), (8.0, 3.2))):
        ox = x + lean(i + 1)
        stroke(draw, [(ox - w * k * 0.7, y - h * k + 0.3), (ox, y - h * k + 0.9), (ox + w * k * 0.6, y - h * k + 0.1)], 0.6,
               (255, 248, 220))
    odd = int(turn) % 2
    _sm_grit(draw, [(x + lean(4) + (2.8 if odd else -3.2) * k, y - 10.8 * k, 0.9),
                    (x + lean(4) + (-1.8 if odd else 2.4) * k, y - 12.0 * k, 0.7)])


def draw_sandstorm(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, main=0)                   # he places his own arms
    p, d, cx, b = r.pose, r.d, r.cx, r.breath
    sy, base = r.sh_y, r.base_y
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    walk = p.kind == "walk"
    s = _hold_side(r)                                           # the sword's hand
    off = -s
    t = frame if walk else p.t
    sway = (0.0, 1.0, 0.0, -1.0)[frame] if walk else -1.3 if p.ready else 2.2 if p.strike else (0.0, 0.6, 1.2)[p.t]
    out = lambda side, a: a if side > 0 else 180.0 - a
    fwd = lambda a: a if d > 0 else 180.0 - a
    # Where the sword hand is and how the blade lies; `other` is the free hand (None: it hangs).
    # Standing the scimitar is raised: up and out at his side, or ahead of him in profile. For
    # "ready" it is dropped low and back; for "strike" swept up and across (ahead and up in
    # profile, across in front of him head-on, across beyond him from behind).
    k, flip = 1.2, (d if d else -s)
    other, beyond = None, False
    if d:
        if p.ready:
            hand, ang, flip, k = (cx - d * 6.4, r.hip_y - 0.6), fwd(132), -d, 1.1
            other = (cx + d * 8.8, sy + 3.4)
        elif p.strike:
            hand, ang = (cx + d * 9.8, sy + 1.6), fwd(-22)
            other = (cx - d * 6.6, sy + 6.6)
        else:
            hand, ang = (cx + d * 7.4, r.waist_y + 0.6 - b * 0.5), fwd(-12 - b * 5)
    elif p.ready:
        hand, ang, flip, k = (cx + s * (r.sh_w + 3.2), r.hip_y + 0.4), out(s, 74), s, 1.05
        other = (cx + off * (3.8 if not r.back else r.sh_w + 3.4), sy + 3.8)
    elif p.strike:
        hand, ang, flip = (cx + off * 2.6, r.waist_y + 0.4), out(off, -14), off
        beyond = r.back
    else:
        hand, ang = (cx + s * (r.sh_w + 3.4), r.hip_y - 2.0 - b * 0.6), out(s, -75 - b * 4)

    def arm(side, to):
        if to is None:
            rig_arms(r, draw, SAND, SKIN_TAN, sides=(side,), cuff=GOLD, hands=False)
            return hand_at(r, side)
        return rig_arm_to(r, draw, side, to[0], to[1], SAND, cuff=GOLD, hand=False)

    def sword():
        _sm_scimitar(draw, hand[0], hand[1], ang, flip, k, glint=(None, 0.3, 0.8)[p.t] if p.idle else None, hot=p.strike)

    def arc():
        """The crescent of sand the blade leaves."""
        if d:
            a0, a1 = (86, -46) if d > 0 else (94, 226)
            slash(draw, cx + d * 2.5, sy + 3.5, 16.5, a0, a1, SAND_DUST, width=4.8, rim=SAND_DUST_RIM)
        elif r.back:
            a0, a1 = (350, 188) if s > 0 else (190, 352)
            slash(draw, cx, r.waist_y - 1.0, 17.0, a0, a1, SAND_DUST, width=4.4, squash=0.46, rim=SAND_DUST_RIM)
        else:
            a0, a1 = (-12, 194) if s > 0 else (192, -14)
            slash(draw, cx, r.waist_y + 1.0, 17.0, a0, a1, SAND_DUST, width=4.6, squash=0.46, rim=SAND_DUST_RIM)

    def spray():
        """The grit flung off the crescent, on along his aim."""
        if d:
            _sm_grit(draw, [(cx + d * 21.6, sy + 4.0, 1.5), (cx + d * 22.8, sy - 2.2, 1.1), (cx + d * 20.4, sy - 7.6, 1.3),
                            (cx + d * 23.2, sy + 9.0, 1.0), (cx + d * 18.2, sy - 12.4, 0.9)])
        elif r.back:
            _sm_grit(draw, [(cx - 17.0, sy - 3.6, 1.2), (cx - 20.4, sy + 0.6, 1.0), (cx + 17.4, sy - 3.0, 1.3),
                            (cx + 20.6, sy + 1.4, 1.0), (cx + off * 14.6, sy - 8.0, 0.9)])
        else:
            _sm_grit(draw, [(cx - 12.6, base - 2.4, 1.6), (cx - 5.0, base - 0.4, 1.3), (cx + 3.6, base + 0.2, 1.7),
                            (cx + 11.8, base - 2.0, 1.4), (cx + off * 19.4, base - 8.4, 1.1), (cx - off * 17.8, base - 6.6, 1.0)])

    # --- behind the body ---
    hands = {}
    if beyond:
        arc()                                                   # the cut is beyond him, and the arm that made it
        spray()
        sword()
        hands[s] = arm(s, hand)
        rig_hand_at(r, draw, s, hands[s], SKIN_TAN)
    rig_cape(r, draw, SAND_INDIGO, lining=shade(SAND_INDIGO, 1.0), layer="under", length=r.hip_y + 5.6)
    # the turban's loose end, hanging behind his right ear (the back of the head in profile)
    ts = (1 if r.back else -1) if not d else -d
    tx = hx + ts * (rx + 0.6)
    _sm_tail(draw, [(tx, hy + 1.0), (tx + ts * 1.2 + sway * 0.5, hy + 6.0), (tx + ts * 1.6 - sway * 0.8, hy + 11.0)],
             SAND_TURBAN, (1.7, 1.5, 0.9))
    if d:
        hands[off] = arm(off, other)
        rig_hand_at(r, draw, off, hands[off], SKIN_TAN)

    # --- legs and body ---
    rig_legs(r, draw, shade(SAND, 1.6), (132, 88, 56))
    rig_robe(r, draw, SAND, trim=SAND_RED, flare=3.0, split=True, hem=r.base_y - 4.6)
    rig_belt(r, draw, SAND_RED, buckle=GOLD)
    # the sash's two ends at his right hip (the front hip in profile), swinging against the stride
    sx0 = cx + (ts * 4.6 if not d else d * 2.2)
    sy0 = r.waist_y + 2.8
    _sm_tail(draw, [(sx0, sy0), (sx0 - sway * 0.5, sy0 + 3.6), (sx0 + sway * 0.9, sy0 + 7.2)], SAND_RED, (2.0, 1.9, 1.2))
    if not beyond:
        hands[s] = arm(s, hand)
    if not d:
        hands[off] = arm(off, other)
    # the half cloak: over his shoulders, down his back
    ln = r.lean * 0.8
    if r.back:
        rig_cape(r, draw, SAND_INDIGO, layer="over", length=r.hip_y + 5.6)
        hemy = r.hip_y + 4.4
        stroke(draw, [(cx - r.sh_w - 1.7 + r.wind * 1.1, hemy), (cx + r.sh_w + 1.7 + r.wind * 1.1, hemy)], 1.3, GOLD)
        mx, my = cx + r.wind * 0.5, sy + 5.6
        Ell(mx, my, 3.5, 3.5).draw(draw, fill=GOLD)
        Ell(mx + 1.5, my - 0.7, 3.0, 3.0).draw(draw, fill=SAND_INDIGO)
    elif d:
        drape = [(cx - d * 3.4 + ln, sy - 2.6), (cx + d * 2.8 + ln, sy - 2.6), (cx + d * 4.7 + ln, sy + 0.2),
                 (cx + d * 1.8 + ln * 0.5, sy + 4.0), (cx - d * 4.8 + ln, sy + 2.8)]
        cel(draw, Poly(drape), SAND_INDIGO, sh=(0.8, 0.6))
        stroke(draw, [(drape[2][0] - d * 0.5, drape[2][1] + 0.3), (drape[3][0], drape[3][1] - 0.8), (drape[4][0] + d * 0.6, drape[4][1] - 0.9)],
               1.2, GOLD)
    else:
        for sd in (-1, 1):
            drape = [(cx + sd * 2.4, sy - 2.6), (cx + sd * (r.sh_w + 1.4), sy - 1.2), (cx + sd * (r.sh_w + 2.4), sy + 3.8),
                     (cx + sd * 3.6, sy + 2.0)]
            cel(draw, Poly(drape), SAND_INDIGO, sh=(0.8, 0.6))
            stroke(draw, [(drape[2][0] - sd * 0.6, drape[2][1] - 0.9), (drape[3][0], drape[3][1] - 0.9)], 1.2, GOLD)

    # --- head ---
    head_skull(r, draw, SKIN_TAN, ears=False)
    if r.back:
        # the veil's band across the nape, under the turban's edge
        cel(draw, RRect(hx - 10.2, hy + 4.2, hx + 10.2, hy + 9.6, 2.4), SAND_RED, sh=(0.8, 0.8))
    else:
        head_face(r, draw, SKIN_TAN, iris=(150, 104, 40), mood="sharp", mouth=None, blush=False, brows=True,
                  brow_color=(90, 60, 40), tilt=0.7 if p.acting else 0.0)
        # the veil: from under the eyes round the jaw, hanging to a point at the throat
        if d:
            _sm_tail(draw, [(hx - d * 3.0, hy + 7.0), (hx - d * (rx - 0.6), hy + 6.0)], SAND_RED, (1.6, 1.6))
            veil = Poly([(hx - d * 4.4, hy + 5.8), (hx + d * 6.0, hy + 5.6), (hx + d * (rx + 0.1), hy + 5.6),
                         (hx + d * (rx + 0.5), hy + 8.2), (hx + d * (rx - 2.4), hy + 11.0), (hx + d * 4.4, hy + 14.0),
                         (hx - d * 1.6, hy + 11.2), (hx - d * 5.0, hy + 9.4)])
        else:
            veil = Poly([(hx - rx + 0.2, hy + 5.9), (hx - 4.0, hy + 5.6), (hx, hy + 5.2), (hx + 4.0, hy + 5.6),
                         (hx + rx - 0.2, hy + 5.9), (hx + rx - 1.8, hy + 9.8), (hx + 4.2, hy + 12.8), (hx, hy + 15.0),
                         (hx - 4.2, hy + 12.8), (hx - rx + 1.8, hy + 9.8)])
        cel(draw, veil, SAND_RED, sh=(1.0, 1.0))
    _sm_turban(draw, r)
    if not r.back:
        gx, gy = (hx, hy - 6.6) if not d else (hx + d * (rx - 1.8), hy - 5.6)
        cel(draw, Ell(gx, gy, 2.2, 2.4), GOLD, sh=None)
        gem(draw, gx, gy, 1.4, SAND_RED)
    if r.back or d:
        # where the veil is tied: a knot at the nape and two ends on the wind
        kx, ky = (hx, hy + 7.6) if not d else (hx - d * (rx - 0.2), hy + 6.2)
        kk = -d if d else 1
        for s2, lng in ((-1, 9.0), (1, 7.4)):
            if d:
                pts = [(kx, ky), (kx + kk * 3.4, ky + 2.0 + s2 * 1.4 + sway * 0.8), (kx + kk * 6.4, ky + 5.2 + s2 * 2.0 - sway * 0.9)]
            else:
                pts = [(kx + s2 * 0.6, ky), (kx + s2 * 2.2 + sway * 0.7, ky + lng * 0.5), (kx + s2 * 3.2 - sway * 0.9, ky + lng)]
            _sm_tail(draw, pts, SAND_RED)
        cel(draw, Ell(kx, ky, 2.3, 1.9), SAND_RED, sh=(0.5, 0.5))

    # --- in front of everything ---
    if p.strike and not beyond:
        arc()
    if not beyond:
        sword()
        rig_hand_at(r, draw, s, hands[s], SKIN_TAN)
    if not d:
        rig_hand_at(r, draw, off, hands[off], SKIN_TAN)
    if p.strike and not beyond:
        spray()
    # the sand that goes with him: a dust devil at his right heel (behind him in profile)
    dx = cx + (-d * 15.0 if d else (15.6 if r.back else -15.6))
    _sm_devil(draw, dx, base - 0.7, 3 if p.strike else 1.5 if p.ready else t, 1.22 if p.strike else 1.0)
    if p.ready and other is not None and not r.back:
        # sand gathering round his open hand
        fx, fy = hands[off]
        _sm_grit(draw, [(fx + (d or off) * 3.4, fy - 2.6, 1.1), (fx + (d or off) * 1.0, fy - 4.2, 0.9),
                        (fx + (d or off) * 4.2, fy + 1.4, 0.8)])


# ===================================================================
# THORNWEAVER (20) -- flower crown, leaf-hemmed dress, a blooming staff
#
# A nature mage in a fantasy MMO's dress: the flower crown and the dress
# with its hem of leaves, and over them a mantle of dark leaves on her
# shoulders (a cloak of three long ones down her back), a rose at her
# throat, a bramble coiled round one wrist, and a staff of thorn taller
# than she is, a vine wound up it, with a bloom on top that has a light
# of its own. In profile the staff is in her far hand, held out ahead of
# her, so the hand toward us is free.
#
# Standing, the bloom swells and dims, the staff's leaves stir and her
# cloak's leaves lift. To attack she uncoils the bramble from her wrist:
# raised beside her head, its end curling over like a crook (as a closed
# loop of thorns it was a cogwheel) ("ready"), then lashed out at her
# mark, taut and thorned, a rosebud on its end and petals knocked off it
# ("strike"), while the staff tips back out of its way.
# ===================================================================

THORN_DRESS = (86, 168, 86)
THORN_HAIR = (164, 96, 62)
THORN_PINK = (255, 136, 182)
THORN_WOOD = (132, 88, 56)
THORN_LEAF = (136, 204, 96)     # a young leaf: the light green of the hem and the wreath
THORN_GOLD = (255, 226, 120)
THORN_DEEP = (42, 112, 74)      # the mantle and cloak: an old leaf, dark beside the dress
THORN_BARB = (92, 58, 44)       # a thorn


def _tw_flower(draw, x, y, k=1.0, rot=0.0):
    """A five-petalled bloom, one outlined mass with a yellow heart (2.8 units across at k = 1:
    petals drawn one by one at a unit each were five pink dots)."""
    petals = [Ell(x + math.cos(math.radians(rot + a)) * 1.55 * k, y + math.sin(math.radians(rot + a)) * 1.55 * k,
                  1.3 * k, 1.3 * k) for a in range(-90, 270, 72)]
    blob(draw, petals + [Ell(x, y, 1.2 * k, 1.2 * k)], THORN_PINK, sh=(0.45 * k, 0.55 * k), lw=0.6)
    Ell(x, y, 0.95 * k, 0.95 * k).draw(draw, fill=THORN_GOLD)


def _tw_wreath(draw, pts, flowers, leaves, k=0.95):
    """The flower crown: a leafy vine along `pts` with blooms and leaves at fractions of it."""
    cel(draw, Limb(pts, 0.85, True, True), THORN_DRESS, sh=None, lw=0.6)
    n = len(pts) - 1
    for (t, ang) in leaves:
        x, y = pts[int(round(t * n))]
        leaf(draw, x, y, ang, 4.0, 2.4, THORN_LEAF, vein=False)
    for t in flowers:
        x, y = pts[int(round(t * n))]
        _tw_flower(draw, x, y, k)


def _tw_leaf(draw, x, y, ang, length, width, color, rib=THORN_LEAF):
    """A big leaf with a pale midrib, for her mantle and cloak."""
    leaf(draw, x, y, ang, length, width, color, vein=False)
    a = math.radians(ang)
    stroke(draw, [(x + math.cos(a) * length * 0.16, y + math.sin(a) * length * 0.16),
                  (x + math.cos(a) * length * 0.8, y + math.sin(a) * length * 0.8)], 0.6, rib)


def _tw_staff(draw, bot, top, sway, bloom=1.6, lit_k=0.0):
    """A thorny branch from its foot at `bot` to `top`, taller than she is: thorns down it, a vine
    wound up it whose leaves stir with `sway`, and on top a bloom (`bloom` its size) in a light of
    its own, brighter with `lit_k`. Its lean is what keeps it off her face."""
    (xb, yb), (xt, yt) = bot, top
    cel(draw, Limb([bot, top], [1.25, 1.05]), THORN_WOOD, sh=(0.5, 0.0))
    s = 1 if xt >= xb else -1
    at = lambda t: (xb + (xt - xb) * t, yb + (yt - yb) * t)
    for i, t in enumerate((0.16, 0.42, 0.62, 0.8)):
        x, y = at(t)
        o = s if i % 2 == 0 else -s
        cel(draw, Poly([(x + o * 0.5, y + 1.3), (x + o * 3.2, y - 1.7), (x + o * 0.5, y - 1.3)]),
            shade(THORN_WOOD, 0.8), sh=None, lw=0.6)
    for i, t in enumerate((0.3, 0.52, 0.72)):
        x, y = at(t)
        o = -s if i % 2 == 0 else s
        leaf(draw, x, y, -90 + o * (56 + sway * 7), 4.8, 3.0, THORN_DEEP if i % 2 else THORN_LEAF, vein=False)
    bx, by = xt + sway * 0.4, yt - 0.6
    glow(draw, bx, by, 6.0 * bloom / 1.6 + lit_k * 1.4, THORN_PINK, 0.6 + 0.3 * lit_k)
    leaf(draw, bx - 0.6, by + 2.2, 138, 4.6, 3.0, THORN_LEAF, vein=False)
    leaf(draw, bx + 0.6, by + 2.2, 42, 4.6, 3.0, THORN_DRESS, vein=False)
    _tw_flower(draw, bx, by, bloom, sway * 8.0)


def _tw_bud(draw, x, y, ang, k=1.0):
    """The rosebud on the bramble's end, pointing along `ang`, two sepals behind it."""
    for o in (-1, 1):
        leaf(draw, x, y, ang + o * 44, 3.8 * k, 2.3 * k, THORN_LEAF, vein=False)
    cel(draw, Poly(xform([(0.0, -1.0), (1.8, -1.8), (3.7, -1.3), (5.2, 0.0), (3.7, 1.3), (1.8, 1.8), (0.0, 1.0)], x, y, ang, k)),
        THORN_PINK, sh=(0.4 * k, 0.5 * k), lw=0.6)
    stroke(draw, xform([(1.3, -0.2), (3.6, -0.4)], x, y, ang, k), 0.5, lit(THORN_PINK, 1.4))


def _tw_bramble(draw, pts, w0=1.0, w1=1.0, bud=1.0, every=1):
    """The bramble she lashes with, along `pts`: a brown vine (brown holds on her dress and on
    grass, where a green one was gone), a thorn at every `every`th point of it on alternate sides,
    a rosebud on its end."""
    n = len(pts)
    cel(draw, Limb(pts, [w0 + (w1 - w0) * i / float(n - 1) for i in range(n)], cap=True, cap0=True), THORN_WOOD, sh=None,
        lw=0.7)
    if every:
        for j, i in enumerate(range(1, n - 1, every)):
            (ax, ay), (bx, by) = pts[i - 1], pts[i + 1]
            ln = math.hypot(bx - ax, by - ay) or 1.0
            tx, ty = (bx - ax) / ln, (by - ay) / ln
            o = 1 if j % 2 else -1
            nx, ny = -ty * o, tx * o
            x, y = pts[i]
            cel(draw, Poly([(x - tx * 0.9 + nx * 0.5, y - ty * 0.9 + ny * 0.5), (x + tx * 0.9 + nx * 0.5, y + ty * 0.9 + ny * 0.5),
                            (x + nx * 2.9 + tx * 0.8, y + ny * 2.9 + ty * 0.8)]), THORN_BARB, sh=None, lw=0.5)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    _tw_bud(draw, bx, by, math.degrees(math.atan2(by - ay, bx - ax)), bud)


def _tw_petals(draw, pts):
    """Petals knocked loose: (x, y, turn in degrees)."""
    for (x, y, a) in pts:
        cel(draw, Poly(xform([(-1.5, 0.0), (0.0, -1.0), (1.5, 0.0), (0.0, 1.0)], x, y, a)), THORN_PINK, sh=None, lw=0.5)


def draw_thornweaver(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.94, main=0)       # she places her own arms
    p, d, cx, b = r.pose, r.d, r.cx, r.breath
    sy, base = r.sh_y, r.base_y
    hx, hy, rx = r.hx, r.head_cy, r.head_rx
    walk = p.kind == "walk"
    sway = (0.0, 1.0, 0.0, -1.0)[frame] if walk else -1.0 if p.ready else 1.6 if p.strike else (0.0, 0.6, 1.2)[p.t]
    lit_k = 1.0 if p.acting else b                              # the bloom's light
    st = _hold_side(r) if not d else -d                         # the staff's hand: the far one in profile
    wh = -st                                                    # the hand with the bramble
    # The staff: through its hand, leaning out from her (ahead of her in profile), tipped back
    # for an attack so it is out of the bramble's way.
    if d:
        grip = (cx + d * 6.0, base - 13.6 - b * 0.4)
        k = d * (0.3 if p.ready else 0.36 if p.strike else 0.466)
        top_y = grip[1] - 29.0
    else:
        grip = (cx + st * (r.sh_w + 4.4), r.hip_y - 1.6 - b * 0.4)
        k = st * (0.2 if p.acting else 0.141)
        top_y = base - 46.6
    bot = (grip[0] - k * (base - 1.0 - grip[1]), base - 1.0)
    top = (grip[0] + k * (grip[1] - top_y), top_y)
    # The bramble's hand (None: it hangs, the bramble coiled at its wrist) and the bramble: a loop
    # drawn back beside her head, then a lash along her aim.
    whip, vine, petals, w0, w1, bud, every, flash = None, None, (), 1.0, 1.0, 1.0, 1, None

    def crook(o):
        """The bramble raised from the hand, its end curling over and out (`o`: which way is out)."""
        x, y = whip
        return bez(whip, (x - o * 1.0, y - 9.0), (x + o * 2.0, y - 11.2), 4) + \
            bez((x + o * 2.0, y - 11.2), (x + o * 7.6, y - 12.4), (x + o * 5.8, y - 5.6), 5)[1:]

    if d:
        if p.ready:
            whip = (cx - d * 9.4, sy - 2.4)
            vine, every, bud = crook(-d), 2, 1.15
        elif p.strike:
            whip = (cx + d * 9.6, sy + 2.8)
            vine = [(whip[0] + d * 9.2 * i / 6.0, whip[1] - 0.2 * i + math.sin(i * 2.2) * 1.1) for i in range(7)]
            w0, w1, bud = 1.2, 1.1, 1.1
            petals = ((cx + d * 21.6, sy - 3.4, 30), (cx + d * 23.0, sy + 6.6, -20), (cx + d * 17.6, sy - 5.0, 70))
    elif p.ready:
        whip = (cx + wh * (rx + 2.4), sy - 4.6)
        vine, every, bud = crook(wh), 2, 1.15
    elif p.strike and r.back:
        whip = (cx + wh * (r.sh_w + 6.6), sy - 2.4)
        vine = bez(whip, (whip[0] + wh * 5.0, sy - 8.0), (whip[0] + wh * 0.6, sy - 12.6), 5) + \
            bez((whip[0] + wh * 0.6, sy - 12.6), (whip[0] - wh * 2.2, sy - 15.6), (whip[0] + wh * 2.4, sy - 19.4), 4)[1:]
        petals = ((whip[0] + wh * 6.4, sy - 16.0, 30), (whip[0] - wh * 2.6, sy - 21.0, -40))
    elif p.strike:
        whip = (cx + wh * 5.0, r.waist_y + 1.0)
        vine = bez(whip, (cx + wh * 14.0, r.hip_y + 0.6), (cx + wh * 6.4, base - 9.4), 5) + \
            bez((cx + wh * 6.4, base - 9.4), (cx + wh * 1.6, base - 12.6), (cx - wh * 3.6, base - 8.6), 4)[1:]
        petals = ((cx - wh * 13.4, base - 12.0, 30), (cx + wh * 12.6, base - 2.0, -30), (cx + wh * 2.0, base - 0.6, 80))
        w1, bud, every = 1.9, 1.7, 2                            # coming at the camera: bigger
        flash = (cx - wh * 6.6, base - 6.2)

    def staff_arm():
        return rig_arm_to(r, draw, st, grip[0], grip[1], THORN_DRESS, hand=False)

    def whip_arm():
        """The bramble's arm: hanging, the bramble coiled round its wrist, or reaching."""
        if whip is None:
            rig_arms(r, draw, THORN_DRESS, SKIN, sides=(wh,), hands=False)
            _, e, w, h = arm_pts(r, wh)
            for u in (0.35, 0.7):
                px, py = e[0] + (w[0] - e[0]) * u, e[1] + (w[1] - e[1]) * u
                stroke(draw, [(px - 1.6, py - 0.4), (px + 1.6, py + 0.4)], 1.0, THORN_WOOD)
            leaf(draw, w[0] + (wh if not d else -d) * 1.0, w[1] - 0.6, 90 + (wh if not d else -d) * (50 - sway * 8), 3.6, 2.3,
                 THORN_LEAF, vein=False)
            return h
        return rig_arm_to(r, draw, wh, whip[0], whip[1], THORN_DRESS, hand=False, stretch=1.5)

    def lash():
        if flash is not None:
            burst(draw, flash[0], flash[1], 7.0, THORN_PINK, points=5, rot=-90, fat=1.6, core=(255, 244, 248))
        _tw_bramble(draw, vine, w0, w1, bud, every)
        _tw_petals(draw, petals)

    # --- behind the body ---
    hands = {}
    if r.back and p.strike:
        hands[wh] = whip_arm()                                  # the lash is beyond her
        lash()
        rig_hand_at(r, draw, wh, hands[wh], SKIN)
    if d:
        hands[st] = staff_arm()
        _tw_staff(draw, bot, top, sway, 1.6 + 0.12 * b, lit_k)
        rig_hand_at(r, draw, st, hands[st], SKIN)

    # --- legs and body ---
    rig_legs(r, draw, shade(THORN_DRESS, 1.0), THORN_WOOD)
    # the dress stops at the shin so her boots show the stride under the leaves
    hem = r.base_y - 6.4
    rig_robe(r, draw, THORN_DRESS, flare=3.6, hem=hem)
    # a hem of leaves, light and dark by turns
    us = (-9.0, -6.0, -3.0, 0.0, 3.0, 6.0, 9.0) if not d else (-d * 6.6, -d * 3.4, -d * 0.2, d * 3.0, d * 5.8)
    for i, u in enumerate(us):
        x, y = cx + u + r.wind * 0.8 * (1 if not d else -d), hem - 1.4
        tip = 4.4 + (i % 2) * 0.8
        cel(draw, Poly([(x - 1.9, y), (x - 1.7, y + tip * 0.45), (x, y + tip), (x + 1.7, y + tip * 0.45), (x + 1.9, y)]),
            THORN_LEAF if i % 2 == 0 else mix(THORN_LEAF, THORN_DRESS, 0.6), sh=(0.7, 0.0), lw=0.7)
    # a vine for a belt, a bloom for its buckle
    by = r.waist_y + 1.0
    cel(draw, RRect(cx - r.hip_w - 0.6, by, cx + r.hip_w + 0.6, by + 2.2, 0.6) if not d else
        RRect(cx - 4.5, by, cx + 4.6, by + 2.2, 0.6), THORN_WOOD, sh=(0.0, 0.6))
    if not r.back:
        _tw_flower(draw, cx + d * 3.4, by + 1.1, 0.72)
    if not d:
        hands[st] = staff_arm()
    if wh not in hands:
        hands[wh] = whip_arm()
    # the mantle of leaves on her shoulders; from behind, a cloak of three long ones
    ln = r.lean * 0.8
    my = sy - 2.2
    if r.back:
        for (u, a, lng, w) in ((-4.6, 106, 12.6, 6.8), (4.6, 74, 12.6, 6.8), (0.0, 90, 15.4, 7.8)):
            _tw_leaf(draw, cx + u, my, a + r.wind * 2.5 * (1 if u <= 0 else -1) * (1 if u else 0) + r.wind * 2.0, lng, w,
                     THORN_DEEP if u else mix(THORN_DEEP, THORN_DRESS, 0.3))
    elif d:
        for (u, a) in ((-2.8, 90 + d * 52), (2.2, 90 - d * 56), (-0.2, 90 - d * 4)):
            _tw_leaf(draw, cx + ln + d * u, my, a, 6.8, 4.4, THORN_DEEP if u != -0.2 else mix(THORN_DEEP, THORN_DRESS, 0.3))
    else:
        for (u, a) in ((-6.0, 154), (6.0, 26), (-3.2, 120), (3.2, 60), (0.0, 90)):
            _tw_leaf(draw, cx + u, my, a, 7.0 if u else 6.4, 4.4, THORN_DEEP if abs(u) != 3.2 else mix(THORN_DEEP, THORN_DRESS, 0.3))
        _tw_flower(draw, cx, sy - 0.4, 0.8)

    # --- head ---
    mouth, mood = ("open", "sharp") if p.strike else ("set", "sharp") if p.ready else ("smile", None)
    rig_head(r, draw, SKIN, hair=THORN_HAIR, style="bob", eye_color=(60, 150, 70), expression=mouth, mood=mood, hat=True,
             brows=False)
    # the flower crown: worn tipped back, so it arches over the brow and dips across the back
    if r.back:
        band = arc_pts(hx, hy - 9.0, rx + 1.7, 6.0, 158, 22, 18)
        # where it is tied: two vine ends down the back of her hair, a leaf on each
        kx, ky = band[9]
        for s2 in (-1, 1):
            end = (kx + s2 * 2.6 + sway * 0.7, ky + 6.4 + (0.8 if s2 > 0 else 0.0))
            cel(draw, Limb([(kx, ky), (kx + s2 * 1.6, ky + 3.0), end], 0.7), THORN_DRESS, sh=None, lw=0.6)
            leaf(draw, end[0], end[1] - 0.4, 90 - s2 * 28, 4.2, 2.6, THORN_LEAF, vein=False)
        _tw_wreath(draw, band, (0.2, 0.5, 0.8), ((0.34, 110), (0.66, 70)))
    elif d:
        band = [(hx + d * u, hy + v) for (u, v) in bez((12.9, -5.0), (0.0, -11.6), (-13.8, -2.2), 18)]
        end = (band[-1][0] - d * 1.6 + sway * 0.6, band[-1][1] + 5.6)
        cel(draw, Limb([band[-1], end], 0.7), THORN_DRESS, sh=None, lw=0.6)
        leaf(draw, end[0], end[1] - 0.4, 90 + d * 24, 4.2, 2.6, THORN_LEAF, vein=False)
        _tw_wreath(draw, band, (0.2, 0.62), ((0.42, -90 - d * 14), (0.84, -90 - d * 40)))
    else:
        band = arc_pts(hx, hy - 2.2, rx + 1.7, 6.2, 198, 342, 18)
        _tw_wreath(draw, band, (0.14, 0.5, 0.86), ((0.32, -108), (0.68, -72)))

    # --- in front of everything ---
    if not d:
        _tw_staff(draw, bot, top, sway, 1.6 + 0.12 * b, lit_k)
        rig_hand_at(r, draw, st, hands[st], SKIN)
    if not (r.back and p.strike):
        if vine is not None:
            lash()
        rig_hand_at(r, draw, wh, hands[wh], SKIN)


# ===================================================================
# CLOUDRUNNER (21) -- cloud-puff hair, riding a little cloud
#
# A sky rider, and already himself: the cloud for hair, the blue tunic,
# the yellow scarf, the cloud he stands on. What a fantasy MMO's dress
# adds is small: a flyer's goggles pushed up into his hair (gold rims,
# their strap across the back of the cloud), gold at his wrists. He is
# never still: standing he rides up and down on his cloud, which roils
# under him, and his scarf's tail flutters. To attack he gathers the
# wind at his hip in both hands, leaning back, the cloud's nose up
# ("ready"), and shoves it out with both palms: a blade of wind flying
# off them with a gust behind it, his scarf thrown straight back and the
# cloud kicked down at the nose ("strike").
# ===================================================================

CLOUD_TUNIC = (104, 176, 242)
CLOUD_WHITE = (250, 252, 255)
CLOUD_SCARF = (255, 206, 72)
CLOUD_SH = (164, 192, 236)      # a cloud's underside: what holds the white on snow and sand
CLOUD_LINE = (96, 128, 190)     # cloud is lined in sky blue: in the kit's slate, white reads as a wig
CLOUD_STRAP = (150, 104, 70)    # the goggles' strap
CLOUD_GLASS = (132, 206, 250)
CLOUD_GUST = ((176, 208, 250), (226, 240, 255), (255, 255, 255))    # wind in the air: outside, middle, heart

from sprite_base import limb_pts, pose  # noqa: E402  (the scarf's swallowtail; the pose, asked for before the rig is made)


def _cr_lens(x, y, rx, ry, dx, dy, n=40):
    """The part of a round lump its own copy shifted by (dx, dy) still covers: its lit face."""
    def inside(p, ex, ey):
        return ((p[0] - ex) / rx) ** 2 + ((p[1] - ey) / ry) ** 2 <= 1.0
    a = [p for p in arc_pts(x, y, rx, ry, 0, 360, n)[:-1] if inside(p, x + dx, y + dy)]
    b = [p for p in arc_pts(x + dx, y + dy, rx, ry, 0, 360, n)[:-1] if inside(p, x, y)]
    mx, my = x + dx / 2.0, y + dy / 2.0
    return Poly(sorted(a + b, key=lambda p: math.atan2(p[1] - my, p[0] - mx)))


def _cr_puffs(draw, parts, sh=(1.2, 1.5), lw=0.9):
    """Cumulus: round lumps as one mass with one line, each lump keeping the shadow under its
    own curve, so the mass reads as heaped cloud and not as a white ball. `parts` go back to
    front: (x, y, rx, ry) is a lump, a Poly a flat lit piece."""
    shapes, regions = [], []
    for p in parts:
        if isinstance(p, Poly):
            shapes.append(p)
            regions.append((p, CLOUD_WHITE))
            continue
        x, y, rx, ry = p
        k = min(1.0, min(rx, ry) / 3.0)
        shapes.append(Ell(x, y, rx, ry))
        regions.append((shapes[-1], CLOUD_SH))
        regions.append((_cr_lens(x, y, rx, ry, -sh[0] * k, -sh[1] * k), CLOUD_WHITE))
    blob(draw, shapes, CLOUD_WHITE, sh=None, line_color=CLOUD_LINE, lw=lw, regions=regions)


def _cr_hair(draw, r):
    """Hair that is a cloud: round puffs heaped on the crown, a scalloped fringe, and the whole
    back of the head covered (the kit's curly style left a wedge of bare skull in profile)."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    top = [(-6.4, -9.6, 5.4, 4.8), (6.8, -9.2, 5.0, 4.4), (0.4, -12.0, 6.4, 5.4)]
    sides = [(-12.6, -3.0, 4.0, 4.6), (12.6, -3.0, 4.0, 4.6), (-12.2, 2.8, 3.0, 3.4), (12.2, 2.8, 3.0, 3.4)]
    if r.back:
        local = top + sides + [Ell(0.0, -1.0, rx + 1.4, ry + 0.4),
                               (-8.2, 6.4, 4.0, 3.8), (8.4, 6.2, 4.0, 3.8), (-2.8, 8.2, 4.2, 3.6), (3.0, 8.0, 4.2, 3.6),
                               (-5.2, -4.2, 6.6, 5.6), (5.6, -1.6, 6.0, 5.2), (-0.6, 3.4, 6.4, 4.6)]
        k = 1
    elif d:
        cap = arc_pts(-0.9, -0.8, rx + 1.4, ry + 1.6, 342, 150, 30) + \
            [(-9.6, 8.4), (-5.4, 7.6), (-3.6, 3.0), (-1.8, -1.6), (2.0, -4.2), (rx + 0.3, -4.6)]
        local = [(-5.6, -10.2, 5.6, 4.8), (4.6, -10.6, 5.4, 4.6), (-0.6, -12.4, 6.2, 5.2),
                 (-12.4, -3.6, 4.4, 4.8), (-12.0, 2.6, 3.8, 4.2), Poly(cap), (-8.6, 6.6, 3.8, 3.4),
                 (-6.4, -2.2, 6.2, 5.4), (-3.6, 1.4, 3.0, 3.6), (4.8, -5.3, 3.3, 3.1), (9.4, -5.5, 3.0, 2.8)]
        k = d
    else:
        fringe = [(-9.0, -4.8, 3.0, 2.9), (-4.6, -5.2, 3.5, 3.3), (0.0, -5.5, 3.3, 3.1), (4.6, -5.1, 3.6, 3.4),
                  (9.0, -4.7, 3.0, 2.9)]
        # the fringe's shadow on the brow
        clipped(draw, Ell(hx, hy, rx, ry), lambda l: [Ell(hx + u + 0.3, hy + v + 1.1, a, b).draw(l, fill=shade(SKIN))
                                                      for (u, v, a, b) in fringe])
        local = top + sides + [Poly(arc_pts(0.0, -0.8, rx + 1.4, ry + 1.6, 198, 342, 30))] + fringe
        k = 1
    parts = []
    for p in local:
        if isinstance(p, Poly):
            parts.append(Poly([(hx + k * u, hy + v) for (u, v) in p.pts]))
        else:
            parts.append((hx + k * p[0], hy + p[1], p[2], p[3]))
    _cr_puffs(draw, parts)


def _cr_goggles(draw, r):
    """A flyer's goggles pushed up into his hair: gold rims on a brown strap, sky in the glass.
    From behind, the strap across the cloud and its buckle."""
    hx, hy, rx, d = r.hx, r.head_cy, r.head_rx, r.d
    y = hy - 7.4
    if r.back:
        stroke(draw, bez((hx - rx - 2.0, y + 2.2), (hx, y + 4.6), (hx + rx + 2.0, y + 2.2), 10), 1.7, CLOUD_STRAP)
        cel(draw, RRect(hx - 1.5, y + 2.1, hx + 1.5, y + 4.7, 0.5), CLOUD_SCARF, sh=(0.4, 0.4), lw=0.7)
        return
    if d:
        stroke(draw, [(hx + d * 6.0, y + 0.2), (hx - d * 3.0, y + 0.8), (hx - d * (rx + 1.0), y + 2.2)], 1.6, CLOUD_STRAP)
        lenses = ((hx + d * 8.2, 2.5),)
    else:
        stroke(draw, [(hx - rx - 1.6, y + 1.4), (hx, y + 0.2), (hx + rx + 1.6, y + 1.4)], 1.6, CLOUD_STRAP)
        lenses = ((hx - 4.5, 3.1), (hx + 4.5, 3.1))
    for (x, w) in lenses:
        cel(draw, Ell(x, y, w, 2.8), CLOUD_SCARF, sh=(0.4, 0.4), lw=0.8)
        Ell(x, y, w - 1.0, 1.8).draw(draw, fill=CLOUD_GLASS)
        Ell(x - w * 0.25, y - 0.6, 0.7, 0.6).draw(draw, fill=(255, 255, 255))


def _cr_tail(draw, pts, w0=1.5, w1=1.7):
    """A scarf's tail along `pts`, cut to a swallowtail so it is cloth and not a stick."""
    n = len(pts)
    edge = limb_pts(pts, [w0 + (w1 - w0) * i / float(n - 1) for i in range(n)], cap=False)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    ln = math.hypot(bx - ax, by - ay) or 1.0
    notch = (bx - (bx - ax) / ln * 2.0, by - (by - ay) / ln * 2.0)
    cel(draw, Poly(edge[:n] + [notch] + edge[n:]), CLOUD_SCARF, sh=(0.0, 0.7))


def _cr_stream(bx, y0, s, phase, length=13.6, flat=1.0):
    """The tail on the wind: a wave that travels down it (`phase` steps it on), so no frame is a
    straight line; `flat` under 1 pulls it straighter (thrown back by a blow)."""
    pts = [(bx, y0)]
    for i in range(1, 5):
        a = (0.45 + 0.3 * i) * math.sin(math.radians(100.0 * i - 90.0 * phase)) * flat
        pts.append((bx + s * length * i / 4.0, y0 - 0.3 * i + a))
    return pts


def _cr_cuff(draw, r, side, w):
    cel(draw, Ell(w[0], w[1] + 0.2, 2.1, 1.1), CLOUD_SCARF if r.near(side) else shade(CLOUD_SCARF, 0.6), sh=None, lw=0.7)


def _cr_arm(r, draw, side, lift, out):
    """An arm held out for balance: he is surfing, not standing in a queue."""
    s, e, w, h = arm_pts(r, side, 0.0, lift, out)
    near = r.near(side)
    cel(draw, Limb([s, e, w], [2.2, 2.0, 1.8]), CLOUD_TUNIC if near else shade(CLOUD_TUNIC, 0.6), sh=(0.8, 0.4))
    _cr_cuff(draw, r, side, w)
    cel(draw, Ell(h[0], h[1], 2.2, 2.2), SKIN if near else shade(SKIN, 0.5), sh=(0.6, 0.6))


def _cr_cloud(draw, cx, by, d, frame, swell=0.0, tilt=0.0):
    """The cloud he rides: wider than he is, heaped in front of his shins, its base no lower
    than his soles would be. Its lumps rise and sink against each other with the stride, and as
    he stands (`swell`); `tilt` dips its nose (in profile) and lifts its tail. In profile it
    sheds puffs behind that drift back and thin out."""
    k = d if d else 1
    wob = [0.0, 0.5, 0.0, -0.5][frame] + swell * 0.55
    parts = [(cx, by - 1.3, 12.4 + swell * 0.4, 2.4),
             (cx - k * 8.0, by - 3.0 + wob - tilt, 4.0, 3.0), (cx + k * 9.4, by - 2.5 - wob + tilt, 3.2, 2.5),
             (cx - k * 2.0, by - 3.6 - wob - tilt * 0.3, 4.8, 3.1), (cx + k * 4.4, by - 3.3 + wob + tilt * 0.5, 4.4, 3.0)]
    if d:
        # one wisp at a time: it buds off the back, drifts and thins, and is gone by the idle frame
        dist, rise, rad = ((11.4, 1.2, 2.8), (15.8, 1.8, 2.6), (19.0, 2.6, 2.2), (21.2, 3.4, 1.8))[frame]
        wx, wy = cx - d * dist, by - rise - tilt
        wisp = [(wx, wy, rad * 1.15, rad * 0.8), (wx - d * rad * 0.95, wy + 0.4, rad * 0.75, rad * 0.58)]
        if frame:
            _cr_puffs(draw, wisp, sh=(0.5, 0.7), lw=0.6)
        else:
            parts.insert(0, (wx, wy - swell * 0.4, rad * 1.15, rad * 0.8))
    _cr_puffs(draw, parts, sh=(0.9, 1.1))


def _cr_swirl(draw, x, y, rad, turn):
    """The wind gathered in his hands: two curls chasing each other round a pale light."""
    glow(draw, x, y, rad * 1.5, CLOUD_GUST[0], 1.0)
    for k in (0, 1):
        a0 = turn * 50.0 + k * 180.0
        pts, ws = [], []
        for i in range(11):
            t = i / 10.0
            a = math.radians(a0 + t * 200.0)
            rr = rad * (1.0 - 0.55 * t)
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
            ws.append(0.25 + 0.85 * math.sin(math.pi * t ** 0.7))
        cel(draw, Limb(pts, ws, cap=True, cap0=True), CLOUD_WHITE, sh=None, line_color=CLOUD_LINE, lw=0.5)


def draw_cloudrunner(draw, ox, oy, direction, frame):
    p = pose()                                                  # every pose here is drawn on purpose
    walk = p.kind == "walk"
    # he rides: up and down on the cloud as he stands, low and back to gather, up into the blow
    bob = [-1, -2, -2, -1][frame] if walk else -0.4 if p.ready else -1.6 if p.strike else (-1.0, -1.6, -2.1)[p.t]
    r = rig(ox, oy, direction, frame, bob=bob, step=0, main=0)  # he places his own arms
    d, cx, sy = r.d, r.cx, r.sh_y
    ground = oy + 54
    wob = [0.0, 1.0, 0.0, -1.0][frame] if walk else (0.0, 0.6, 1.1)[p.t]
    phase = frame if walk else 1.4 if p.ready else 3.0 if p.strike else p.t * 0.8
    s = _hold_side(r)                                           # the hip the wind is gathered at
    off = -s
    y0 = sy - 1.6
    # Where the hands are (None: out for balance, as he rides). "Ready": both drawn to one hip
    # (behind him in profile) with the wind turning between them. "Strike": both palms shoved at
    # the mark: ahead in profile, at the camera head-on, up and away either side from behind.
    hands, ball = None, None
    if d:
        if p.ready:
            hands = {d: (cx - d * 6.4, sy + 7.2), -d: (cx - d * 8.4, sy + 4.6)}
            ball = (cx - d * 11.4, sy + 6.0)
        elif p.strike:
            hands = {d: (cx + d * 9.8, sy + 3.4), -d: (cx + d * 9.2, sy + 0.8)}
    elif p.ready:
        hands = {s: (cx + s * (r.sh_w + 3.4), r.hip_y - 2.6), off: (cx + s * 4.2, r.hip_y - 4.4)}
        ball = (cx + s * (r.sh_w + 7.0), r.hip_y - 4.6)
    elif p.strike and r.back:
        hands = {-1: (cx - r.sh_w - 10.6, sy + 0.6), 1: (cx + r.sh_w + 10.6, sy + 0.6)}    # out past his hair
    elif p.strike:
        hands = {-1: (cx - 2.6, sy + 5.2), 1: (cx + 2.6, sy + 5.2)}

    def arm(side):
        if hands is None:
            if d:
                _cr_arm(r, draw, side, 2.6 + (wob if side == d else -wob) * 0.8, 3.6 if side == d else -7.0)
            else:
                _cr_arm(r, draw, side, 2.4 + side * wob * 1.2, 2.6)
            return
        x, y = hands[side]
        _, _, w, h = arm_to(r, side, x, y, 1.6)
        rig_arm_to(r, draw, side, x, y, CLOUD_TUNIC, hand=False, stretch=1.6)
        _cr_cuff(draw, r, side, w)
        rig_hand_at(r, draw, side, h, SKIN, hand_r=2.4 if p.strike else 2.2)

    def gust():
        """The blade of wind off his palms, and the gust behind it."""
        if d:
            fwd = 0 if d > 0 else 180
            gout(draw, cx + d * 11.6, sy + 2.2, fwd, 9.6, 3.8, colors=CLOUD_GUST, rim=CLOUD_LINE)
            a0, a1 = (-42, 42) if d > 0 else (222, 138)
            slash(draw, cx + d * 11.0, sy + 2.2, 12.6, a0, a1, CLOUD_WHITE, width=3.6, rim=CLOUD_LINE)
        elif r.back:
            # away up the screen: a jet off each palm, either side of his hair (splayed, they were wings)
            for sd in (-1, 1):
                gout(draw, cx + sd * (r.sh_w + 10.8), sy - 1.4, -90 + sd * 7, 11.0, 2.7, colors=CLOUD_GUST, rim=CLOUD_LINE)
        else:
            burst(draw, cx, sy + 6.4, 8.4, CLOUD_GUST[1], points=8, rot=-90, fat=1.6, rim=CLOUD_LINE)
            slash(draw, cx, sy + 5.0, 13.6, 14, 166, CLOUD_WHITE, width=4.2, squash=0.62, rim=CLOUD_LINE)

    # --- behind the body ---
    if p.strike and r.back:
        gust()                                                  # the blow is beyond him
    # the scarf's tail streaming behind
    if not r.back:
        ts = -1 if not d else -d
        _cr_tail(draw, _cr_stream(cx + (ts * 3.4 if not d else -d * 2.6) + r.lean * 0.8, y0, ts, phase,
                                  15.0 if p.strike else 13.6, 0.45 if p.strike else 1.0))
    if d:
        arm(-d)
    rig_legs(r, draw, shade(CLOUD_TUNIC, 1.2), CLOUD_WHITE, bare=True)
    rig_torso(r, draw, CLOUD_TUNIC, bottom=r.hip_y + 2.0)
    cel(draw, Poly([(cx - r.hip_w - 0.4, r.hip_y + 0.2), (cx + r.hip_w + 0.4, r.hip_y + 0.2),
                    (cx + r.hip_w + 0.6, r.hip_y + 2.2), (cx - r.hip_w - 0.6, r.hip_y + 2.2)]) if not d else
        Poly([(cx - 4.6, r.hip_y + 0.2), (cx + 4.8, r.hip_y + 0.2), (cx + 5.0, r.hip_y + 2.2), (cx - 4.8, r.hip_y + 2.2)]),
        CLOUD_WHITE, sh=None)
    rig_belt(r, draw, CLOUD_SCARF, buckle=CLOUD_WHITE)
    # arms out for balance, see-sawing as he rides; or at the wind
    for side in _sides(r):
        arm(side)
    # scarf round the neck
    lnx = r.lean * 0.8
    cel(draw, RRect(cx - 6.8, y0 - 1.4, cx + 6.8, y0 + 1.8, 1.6) if not d else
        RRect(cx - 5.0 + lnx, y0 - 1.4, cx + 5.4 + lnx, y0 + 1.8, 1.6), CLOUD_SCARF, sh=(0.6, 0.6))
    mouth, mood = ("open", "sharp") if p.strike else ("smirk", "sharp") if p.ready else ("smile", None)
    rig_head(r, draw, SKIN, eye_color=(70, 150, 230), expression=mouth, mood=mood, ears=False, brows=False)
    _cr_hair(draw, r)
    _cr_goggles(draw, r)
    if r.back:
        # from behind: the knot at the nape and both tails down his back
        ky = y0 + 1.4
        sw = wob if not p.acting else (-1.0 if p.ready else 1.6)
        for s2, ln in ((-1, 10.0), (1, 8.4)):
            _cr_tail(draw, [(cx + s2 * 0.6, ky), (cx + s2 * 2.4 + sw * 0.7, ky + ln * 0.5),
                            (cx + s2 * 3.6 - sw * 0.9, ky + ln)], 1.4, 1.6)
        cel(draw, Ell(cx, ky, 2.4, 1.9), CLOUD_SCARF, sh=(0.5, 0.5))
    # the cloud he rides on, hiding his feet
    tilt = 0.0 if not d else (-0.9 if p.ready else 1.0 if p.strike else 0.0)
    _cr_cloud(draw, cx, ground - 1.0, d, (2 if p.strike else frame) if d else frame,
              swell=0.0 if walk else (0.0, 0.6, 1.1)[p.t] if p.idle else 0.8 if p.strike else 0.0, tilt=tilt)
    if ball is not None:
        _cr_swirl(draw, ball[0], ball[1], 4.0, phase)
    if p.strike and not r.back:
        gust()


# ===================================================================
# INFERNO (22) -- a living blaze
#
# A fire elemental, tall, with nothing under it but a wisp: a head that
# is an ember with a face in it under a crown of three tongues of flame,
# burning shoulders, long arms bound at the wrists in dark iron rimmed
# in gold (the one dark thing on it, and what a bound elemental wears in
# such a game), a fire in each fist and a hot core in its chest. From
# behind it is the flame's cooler outside: redder, no face, no core.
#
# It is never still. Standing it rises and sinks on its wisp, the blaze
# leans over and gutters back, its fists flare by turns and it spits a
# spark. To attack it rears up, both fists drawn back and their fires
# swollen ("ready"), and throws both forward with a roar, a flame
# leaving them along its aim with its tongues streaming behind it, as
# the game draws its shot in flight ("strike": a crescent of fire there
# was a two-headed axe in its hands). (The Ember, its small kin, is one round candle flame on
# two feet that hops and flicks: they share a palette and nothing else.)
# ===================================================================

INF_COLORS = ((226, 62, 38), (255, 142, 44), (255, 226, 110))
INF_IRON = (70, 52, 72)         # the bindings on its wrists: the one dark thing on it
INF_GOLD = (255, 224, 146)      # their rims
INF_SOCKET = (90, 20, 22)
INF_WHITE = (255, 250, 220)
INF_WAVE = ((236, 72, 44), (255, 150, 52), (255, 238, 136))    # the wave it throws: outside, middle, heart
INF_WAVE_RIM = (146, 30, 34)

def _inf_tongue(x, y, w, h, lean):
    """One tongue of flame standing on (x, y), its tip `lean` to one side: bellied on the side it
    leans away from and hollow on the side it leans to, which is what makes it a lick of fire and
    not a spike."""
    k = 1.0 if lean >= 0 else -1.0
    tip = (x + lean, y - h)
    belly = (x - k * w * 0.7 + lean * 0.1, y - h * 0.52)
    hollow = (x + k * w * 0.16 + lean * 0.62, y - h * 0.4)
    a = bez((x - k * w * 0.5, y), belly, tip, 7)
    b = bez(tip, hollow, (x + k * w * 0.5, y), 7)
    return Poly(a + b[1:])


def _inf_head(x, y, d, sway, flick, tall=1.0, stream=0.0):
    """The head's outline, as shapes for one mass: a round ember and a crown of three tongues
    standing on it, the middle one tall. In profile they lean back off the face, and `stream`
    (a strike) blows them back hard."""
    back = -d * (4.6 + stream * 4.4) if d else 0.0
    return [Ell(x, y + 2.2, 10.6 if not d else 10.2, 9.6),
            _inf_tongue(x - d * 1.4, y + 2.0, 15.0, (26.0 + flick * 1.8) * tall, sway * 1.8 + back + 1.2),
            _inf_tongue(x - 6.2 - d * 1.2, y + 0.6, 9.6, (15.0 - flick * 1.2) * tall, sway * 1.0 + back * 0.7 - 3.2),
            _inf_tongue(x + 6.4 - d * 1.2, y + 0.6, 9.6, (17.5 + flick * 0.7) * tall, sway * 1.3 + back * 0.7 + 3.4)]


def _inf_fist(draw, x, y, k, turn, lean, flick, colors, far=False):
    """A fist of fire: a ball with its flame standing off it, one mass. `k` swells it; `turn`
    (degrees from straight up) is the way the flame streams, `lean` its tip's own bend."""
    outer, mid, core = colors
    if far:
        outer = shade(outer, 0.5)

    def fl(w, h, sw, flip=1.0):
        return Poly(rot_pts(flame_pts(x, y + 1.6 * k, w * k, h * k, sw, flip), x, y, turn))

    blob(draw, [Ell(x, y, 3.1 * k, 2.9 * k), fl(7.6, 9.8 + flick, lean)], outer, sh=None)
    fl(4.9, 6.7 + flick, lean * 0.7, -1.0).draw(draw, fill=mid)
    Ell(x, y + 0.2 * k, 2.1 * k, 2.0 * k).draw(draw, fill=mid)
    fl(2.7, 4.1 + flick * 0.5, lean * 0.4).draw(draw, fill=core)
    Ell(x, y + 0.5 * k, 1.2 * k, 1.1 * k).draw(draw, fill=core)


def _inf_bracer(draw, a, b, w, far=False):
    """A band of dark iron round a forearm from `a` to `b`, rimmed in gold at both ends, an ember set in it."""
    iron = INF_IRON if not far else shade(INF_IRON, 0.5)
    gold = INF_GOLD if not far else shade(INF_GOLD, 0.7)
    cel(draw, Limb([a, b], [w, w * 0.94], cap=False), iron, sh=(0.7, 0.5), lw=0.7)
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    for (q, ww) in ((a, w - 0.3), (b, w * 0.94 - 0.3)):      # inside the arm's own line: longer, a rim was a strap across the chest
        stroke(draw, [(q[0] - uy * ww, q[1] + ux * ww), (q[0] + uy * ww, q[1] - ux * ww)], 1.15, gold)
    if not far:
        Ell((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, 0.85, 0.85).draw(draw, fill=INF_COLORS[1])


def _inf_comet(draw, x, y, ang, rad, tail, strength=0.96):
    """What it throws, as the game draws it in flight: a head of fire, its tongues streaming back
    off it and a little up the screen. (x, y) is the head's middle, `ang` the way it flies (degrees,
    0 to the right, 90 down the screen), `tail` how far the tongues trail behind it."""
    def shapes(k, grow=0.0):
        out = [Ell(x, y, rad * k + grow, rad * k + grow)]
        for turn, ln, w in ((-30, 0.8, 0.6), (2, 1.0, 0.7), (30, 0.72, 0.56)):
            b = math.radians(ang + 180 + turn)
            bx, by = math.cos(b), math.sin(b) - 0.2
            n = math.hypot(bx, by)
            bx, by = bx / n, by / n
            px, py = -by, bx
            ln, w = (tail * ln + rad) * k + grow, rad * w * k + grow
            out.append(Poly([(x + px * w, y + py * w), (x + bx * ln * 0.5 + px * w * 0.8, y + by * ln * 0.5 + py * w * 0.8),
                             (x + bx * ln, y + by * ln), (x + bx * ln * 0.5 - px * w * 0.5, y + by * ln * 0.5 - py * w * 0.5),
                             (x - px * w, y - py * w)]))
        return out

    layer = draw.sub()
    for shp in shapes(1.0, 0.8):
        shp.draw(layer, fill=INF_WAVE_RIM + (int(210 * strength),))
    for k, col, al in ((1.0, INF_WAVE[0], 240), (0.68, INF_WAVE[1], 250), (0.38, INF_WAVE[2], 255)):
        for shp in shapes(k):
            shp.draw(layer, fill=col + (int(al * strength),))
    draw.merge(layer)


def _inf_spark(draw, x, y, rad):
    cel(draw, Poly([(x, y - rad * 1.3), (x + rad, y), (x, y + rad * 1.3), (x - rad, y)]), INF_COLORS[2], sh=None,
        line_color=INF_COLORS[0], lw=0.7)


def draw_inferno(draw, ox, oy, direction, frame):
    p = pose()                                   # it lays itself out: every column is its own to draw
    d = {DOWN: 0, UP: 0, LEFT: -1, RIGHT: 1}[direction]
    back = direction == UP
    walk = p.kind == "walk"
    cx, ground = ox + 32, oy + 54
    t = p.t if p.idle else 0
    # it floats: up and down on the stride, up with the breath, reared up to strike and down into the blow
    rise = ([0, 1, 2, 1][frame] if walk else 0.0) + 1.3 * p.breath + (2.0 if p.ready else 0.0) - (1.2 if p.strike else 0.0)
    base = ground - rise
    # the blaze leans over and gutters back
    sway = [0.0, 1.2, 0.0, -1.2][frame] if walk else (0.0, 1.0, 1.9)[t]
    flick = [0.0, 1.0, 0.0, 1.0][frame] if walk else (0.0, 1.0, 0.3)[t]
    tall, stream = 1.0, 0.0
    if p.ready:
        flick, tall = -0.6, 0.86                 # drawn down, gathered
    elif p.strike:
        flick, tall, stream = 1.5, 1.08, 1.0     # flaring, streaming back off the blow
    lean = d * (-1.8 if p.ready else (2.8 if p.strike else 0.0))
    red, orange, yellow = INF_COLORS
    colors = INF_COLORS if not back else (red, mix(red, orange, 0.45), mix(red, orange, 0.8))

    def arm_spec(side):
        """A shoulder and its fist (from cx, base), how swollen the fist's fire is, and which way it streams."""
        near = (not d) or side == d
        hot = 1.0 + (0.18 if p.idle and t == (1 if side < 0 else 2) else 0.0)
        if d:
            sh = (d * (1.0 if near else -1.6) + lean * 0.8, -20.6)
            if p.ready:
                return sh, ((-d * 13.8, -21.6) if near else (-d * 14.4, -13.2)), 1.3, -d * 14
            if p.strike:
                return sh, ((d * 11.4, -19.6) if near else (d * 9.8, -12.8)), 1.1, -d * 64
            return sh, ((d * 11.6, -12.4 + sway * 0.7) if near else (-d * 10.6, -12.2 - sway * 0.7)), hot, 0
        sh = (side * 8.8, -20.6)
        if p.ready:
            return sh, ((side * 15.0, -8.8) if back else (side * 17.2, -26.4)), 1.3, side * 6
        if p.strike:
            return sh, ((side * 16.0, -29.6) if back else (side * 9.6, -13.4)), (0.9 if back else 1.12), side * (4 if back else 30)
        return sh, (side * 15.4, -11.2 + side * sway * 0.7), hot, 0

    def arm(side):
        near = (not d) or side == d
        (sx, sy), (fx, fy), k, turn = arm_spec(side)
        S, F = (cx + sx, base + sy), (cx + fx, base + fy)
        # the elbow: down and away from the body
        dx, dy = F[0] - S[0], F[1] - S[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        away = side if not d else -d
        if ny * 2.0 + nx * away < 0:
            nx, ny = -nx, -ny
        bend = 2.6 if p.acting else 1.6
        E = (S[0] + dx * 0.36 + nx * bend, S[1] + dy * 0.36 + ny * bend)     # nearer the shoulder: the forearm is the long part
        col = red if near else shade(red, 0.5)
        cel(draw, Limb([S, E, F], [3.2, 3.0, 2.5]), col, sh=None)
        fore = math.hypot(F[0] - E[0], F[1] - E[1]) or 1.0
        t0, t1 = 0.6 / fore, max(0.3, (fore - 2.9 * k) / fore)               # from past the elbow to where the fist begins
        a = (E[0] + (F[0] - E[0]) * t0, E[1] + (F[1] - E[1]) * t0)
        b = (E[0] + (F[0] - E[0]) * t1, E[1] + (F[1] - E[1]) * t1)
        out = (side if not d else (1 if fx > 0 else -1))
        fl = flick if (side < 0) == (frame % 2 == 0 and t != 2) else 0.0
        if p.strike and back:
            # thrown away from the camera: what shows is the fire going up past the head, a jet from each fist
            gout(draw, F[0], F[1] - 1.0, -90 + side * 5, 13.5, 3.7, INF_WAVE, rim=INF_WAVE_RIM)
        _inf_bracer(draw, a, b, 3.1, far=not near)
        _inf_fist(draw, F[0], F[1], k, turn, out * 1.2 + sway * 0.4, max(0.0, fl), colors, far=not near)

    def lick(side):
        """A shoulder that burns: a lick of flame standing off it, behind the arm."""
        if d:
            x, ln = cx - d * 5.2 + lean * 0.8, -d * 3.0
        else:
            x, ln = cx + side * 10.6, side * 2.6
        cel(draw, _inf_tongue(x, base - 19.4, 6.6, 9.4 + (flick if side > 0 else -flick) * 0.9, ln + sway * 0.8),
            colors[0] if not d or back else shade(red, 0.3), sh=None)
        _inf_tongue(x, base - 19.2, 3.4, 5.2, (ln + sway * 0.8) * 0.5).draw(draw, fill=colors[1])

    def thrown():
        # the flame it throws, leaving its fists: along its aim in profile, and coming at us head-on
        if p.strike and d:
            _inf_comet(draw, cx + d * 19.6, base - 16.4, 0 if d > 0 else 180, 4.5, 9.5)
        elif p.strike and not back:
            _inf_comet(draw, cx, base - 9.6, 90, 5.8, 7.5)

    arms_over = (not d) and ((p.strike and not back) or (p.ready and back))    # fists nearer the camera than the body

    # --- behind the body ---
    # the wisp it tapers to instead of legs: its tip stays by the ground, so it stretches as the body rises
    tip_y = ground - 1.5 - (rise * 0.6 if walk else 0.0)
    if d:
        trail = 3.6 if p.strike else (-2.0 if p.ready else 0.0)
        tail = [(cx - d * 0.6, base - 12.0), (cx - d * (2.6 + trail * 0.5) - sway, base - 6.4),
                (cx - d * (6.6 + trail) + sway * 1.6, tip_y - (2.0 if p.strike else 0.0))]
    else:
        tail = [(cx, base - 12.0), (cx - 0.4 - sway, base - 6.4), (cx + 2.4 + sway * 1.6, tip_y)]
    cel(draw, Limb(tail, [5.4, 3.6, 0.5]), red, sh=None)
    Limb([(tail[0][0], tail[0][1] + 1.0), (tail[1][0], tail[1][1] + 0.6)], [3.0, 1.1]).draw(draw, fill=colors[1])
    if d:
        lick(-d)
        arm(-d)
    else:
        lick(-1)
        lick(1)
        if not arms_over:
            arm(-1)
            arm(1)
    # --- the torso: wide at the shoulders, narrow at the waist ---
    if d:
        pts = [(-d * 6.0, -21.4), (d * 5.0, -22.6), (d * 7.6, -18.6), (d * 5.4, -12.4),
               (d * 3.6, -9.8), (-d * 4.2, -9.8), (-d * 6.2, -13.0), (-d * 7.8, -18.0)]
    else:
        pts = [(-5.4, -23.2), (5.4, -23.2), (10.0, -21.6), (10.8, -18.2), (6.6, -12.6), (4.8, -9.8),
               (-4.8, -9.8), (-6.6, -12.6), (-10.8, -18.2), (-10.0, -21.6)]
    torso = Poly([(cx + u + lean * 0.8 * min(1.0, (-9.8 - v) / 11.0), base + v) for (u, v) in pts])
    cel(draw, torso, red, sh=None)
    tx = cx + d * 0.8 + lean * 0.5
    torso.scaled(0.6 if not back else 0.42, tx, base - 16.4).draw(draw, fill=colors[1])
    if not back:
        # the hot core, a small flame in the chest that swells with the breath: smaller and dimmer than the face
        kc = 1.0 + 0.22 * p.breath + (0.3 if p.ready else 0.0)
        Poly(flame_pts(tx + d * 1.0, base - 12.6, 4.6 * kc, 6.4 * kc, sway * 0.3)).draw(draw, fill=yellow)
    if d:
        arm(d)
    elif arms_over:
        arm(-1)
        arm(1)
    # --- the head: an ember with a face in it, under its crown of flame ---
    hy = base - 30.0
    hx = cx + d * 1.6 + lean * 1.15
    shapes = _inf_head(hx, hy, d, sway, flick, tall, stream)
    blob(draw, shapes, colors[0], sh=None)
    for shp in shapes[1:]:
        shp.scaled(0.58, hx - d * 1.2, hy + 3.4).draw(draw, fill=colors[1])
    # sparks it spits
    if walk and frame:
        spots = ((-12.6 - d * 3.0, -42.0 - frame * 1.6, 1.5 - frame * 0.25), (12.8 - d * 3.0, -47.0 + frame * 1.4, 0.8 + frame * 0.2))
    elif p.idle:
        spots = ((13.4 - d * 2.0, -43.0, 1.2),) if t == 1 else ((-13.0 - d * 2.0, -46.0, 1.1), (14.8 - d * 2.0, -48.5, 0.8))
    elif p.strike:
        spots = ((-d * 15.0 - 12.0 * (0 if d else 1), -38.0, 1.3), (-d * 17.5 + 13.0 * (0 if d else 1), -45.0, 1.0))
    else:
        spots = ()
    for (u, v, rad) in spots:
        _inf_spark(draw, cx + u, base + v, rad)
    if back:
        return
    # the face, hotter than the blaze round it
    Ell(hx + d * 0.4, hy + 2.4, 8.6 if not d else 8.2, 7.8).draw(draw, fill=orange)
    _inf_tongue(hx - d * 2.2, hy - 4.6, 4.6, 7.4 + flick, (sway - d * 2.4) * 0.6).draw(draw, fill=yellow)
    e1, e2 = (hx - 3.9, hx + 3.9) if not d else sorted((hx + d * 0.4, hx + d * 5.4))
    glare = 1.0 if p.acting else 0.0             # the brows come down
    for side, ex in ((-1, e1), (1, e2)):
        w = 0.72 if d and side == d else 1.0     # in profile the leading eye is the far one, and narrower
        Poly([(ex - side * 2.7 * w, hy + 2.0), (ex - side * 0.9 * w, hy - 1.2 + glare * 1.1), (ex + side * 2.7 * w, hy - 1.6 + glare * 0.3),
              (ex + side * 2.0 * w, hy + 2.4), (ex - side * 0.9 * w, hy + 3.1)]).draw(draw, fill=INF_SOCKET)
        Ell(ex + side * 0.3, hy + 1.0 + glare * 0.3, 1.15 * w, 1.15 if not p.ready else 0.9).draw(draw, fill=INF_WHITE)
    mx = hx + d * 2.8
    if p.strike:
        # a roar: the mouth wide, the furnace showing in it
        Poly([(mx - 3.5, hy + 4.5), (mx + 3.5, hy + 4.5), (mx + 2.7, hy + 8.9), (mx - 2.7, hy + 8.9)]).draw(draw, fill=INF_SOCKET)
        Ell(mx, hy + 7.9, 1.9, 0.9).draw(draw, fill=yellow)
    else:
        Poly([(mx - 3.2, hy + 4.9), (mx + 3.2, hy + 4.9), (mx + 1.9, hy + 7.3), (mx - 1.9, hy + 7.3)]).draw(draw, fill=INF_SOCKET)
    for k in (-1.7, 0.0, 1.7):
        top = hy + (4.5 if p.strike else 4.9)
        Poly([(mx + k - 0.65, top), (mx + k + 0.65, top), (mx + k, top + 1.3)]).draw(draw, fill=(255, 240, 200))
    thrown()


# ===================================================================
# GLACIER (23) -- a chunky ice golem: a rounded block of a head with snow
# lying on it, crystals growing out of one shoulder, big eyes, a glowing
# core, and faceted fists
#
# He lays himself out, so every pose is his own. Standing he creaks: the
# trunk swells and the head rides up on it, the core's light swells and
# sinks in its socket, a glint slides across his brow and one winks on
# his crystals. He attacks as a golem would throw a shard of himself: a
# fist wound back with a spike of ice grown on its knuckles ("ready"),
# then punched out along his aim, the shard leaving it in a flash of
# frost ("strike"; at the camera it is seen point on, and from behind it
# goes up past his head). The arm is the near one in profile and his
# left, the snow's shoulder, head-on and from behind (the crystals'
# shoulder has no room to raise a fist).
#
# In profile he was a box with three balls stacked on it (shoulder, fist
# and fist): there his trunk is as deep as a trunk is, not as wide, his
# arm hangs from the back of his shoulder, and the crystals fan out
# behind his head where they can be seen. From behind, where the core
# sits there is its socket's back, a snowflake cut in it and alight.
# ===================================================================

GL_ICE = (176, 226, 250)
GL_DEEP = (104, 166, 226)
GL_SNOW = (248, 251, 255)
GL_CORE = (110, 238, 255)
GL_IRIS = (44, 98, 182)
GL_SHARD = (100, 198, 250)      # the crystals: a deeper cyan than the ice they grow from (in the
#                                 body's own pale blue they were nicks in his outline)
GL_BODY = (147, 202, 240)       # the trunk, a step deeper than the head and the fists
GL_SOCKET = (62, 118, 196)      # what the core sits in, so its glow has something dark round it
GL_MOUTH = (40, 78, 150)
GL_SNOW_LINE = (128, 168, 220)
GL_FLASH = (150, 222, 255)      # frost in the air as a shard leaves his fist: deep enough to hold on snow


def _squircle(cx, cy, rx, ry, n=2.8, steps=36):
    """A rounded square: the soft-cornered block an ice cube is in a cartoon."""
    pts = []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        c, s = math.cos(a), math.sin(a)
        pts.append((cx + rx * math.copysign(abs(c) ** (2.0 / n), c), cy + ry * math.copysign(abs(s) ** (2.0 / n), s)))
    return Poly(pts)


def _ice(draw, shape, color=GL_ICE):
    """Ice in flat cel tones: a shadow side and a pale facet toward the light."""
    cel(draw, shape, color, sh=(1.2, 1.2), hi=(0.7, 0.7), tone=shade(color, 1.1))


def _gem_facet(cx, cy, rx, ry, n=8, rot=22.5):
    """A faceted lump, a chunk of ice or a cut gem: an n-sided polygon."""
    pts = []
    for i in range(n):
        a = math.radians(rot + i * 360.0 / n)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return Poly(pts)


def _shine(draw, x, y, k=1.0):
    """The two white streaks across the corner of an ice cube in a cartoon."""
    stroke(draw, [(x, y + 3.0 * k), (x + 3.0 * k, y)], 1.1 * k, GL_SNOW)
    stroke(draw, [(x + 0.6 * k, y + 5.6 * k), (x + 1.6 * k, y + 4.6 * k)], 0.9 * k, GL_SNOW)


def _snow(draw, lumps):
    """Snow lying on ice: one soft mass, lined in a pale blue rather than the
    ice's deep one, so it reads as a cap on the thing and not a band round it."""
    blob(draw, lumps, GL_SNOW, sh=(0.0, 0.9), tone=(214, 230, 250), line_color=GL_SNOW_LINE, lw=0.8)


def _gl_point(draw, x, y, rad):
    """A shard of ice coming straight at the camera: six faces round its point, the ones toward
    the light pale."""
    pts = [(x + rad * math.cos(math.radians(a)), y + rad * 1.2 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    tip = (x - rad * 0.14, y - rad * 0.2)
    tones = (lit(GL_SHARD, 1.0), GL_SHARD, shade(GL_SHARD, 0.9), shade(GL_SHARD, 0.6), lit(GL_SHARD, 0.7), lit(GL_SHARD, 2.0))
    cel(draw, Poly(pts), GL_SHARD, sh=None,
        regions=[(Poly([pts[i], pts[(i + 1) % 6], tip]), tones[i]) for i in range(6)])
    Ell(tip[0], tip[1], rad * 0.24, rad * 0.24).draw(draw, fill=(255, 255, 255))


def _gl_flake(draw, x, y, rad, color, w=0.9):
    """A snowflake in six strokes: the sign cut in his back."""
    for a in (0, 60, 120):
        c, s = math.cos(math.radians(a)) * rad, math.sin(math.radians(a)) * rad
        stroke(draw, [(x - c, y - s), (x + c, y + s)], w, color)


def draw_glacier(draw, ox, oy, direction, frame):
    p = pose()                                   # he lays himself out: every column is his own to draw
    d, back, base, cx, ph = creature_setup(ox, oy, direction, frame)
    t = p.t if p.idle else 0
    # the trunk swells with the breath and the head rides up on it; he rears a little to wind a fist
    # back and drops into the punch
    up = 0.6 * p.breath + (0.9 if p.ready else 0.0) - (1.0 if p.strike else 0.0)
    lean = d * (-1.5 if p.ready else (2.4 if p.strike else 0.0))
    step = 1 if (p.strike and d) else ph
    hx, hy = cx + d * 2.6 + lean * 1.1, base - 32.6 - up * 1.5 + (0.7 if p.strike and not d and not back else 0.0)
    hrx, hry = 11.4 if not d else 10.6, 9.8

    # crystals grow out of his right shoulder and snow lies on his left: the
    # crystals are on the camera's left head-on, its right from behind, and
    # nearest the camera walking right
    xs = 1 if back else -1
    T = d if d else -xs                          # the arm he throws with (see above)

    def cluster(near):
        col = GL_SHARD if near else shade(GL_SHARD, 0.5)
        g = 1.0 + 0.05 * p.breath + (0.08 if p.ready else 0.0)
        if d:
            # fanned out behind his head, where a profile shows them
            sx, sy = cx - d * 4.6 + lean * 0.9, base - 25.0 - up
            spec = ((0.0, 0.0, -90 - d * 50, 13.2, 5.6), (-d * 1.6, 2.4, -90 - d * 80, 9.6, 4.6), (d * 1.6, -0.4, -90 - d * 22, 9.6, 4.0))
        else:
            sx, sy = cx + xs * 10.2, base - 25.6 - up
            spec = ((0.0, 0.0, -90 + xs * 22, 13.0, 5.6), (xs * 3.0, 1.8, -90 + xs * 56, 9.0, 4.6), (-xs * 2.6, 0.4, -86, 7.4, 3.8))
        for (u, v, a, ln, w) in spec:
            crystal(draw, sx + u, sy + v, a, ln * g, w, color=col)
        if near and t == 2:
            # a glint on the tallest of them
            a, ln = math.radians(spec[0][2]), spec[0][3] * g * 0.8
            sparkle(draw, sx + math.cos(a) * ln, sy + math.sin(a) * ln, 2.6, (255, 255, 255))

    def arm_spec(s):
        """A shoulder, its fist and how big the fist is drawn (nearer the camera, bigger)."""
        near = not d or s == d
        if d:
            fwd = -ph if near else ph
            S = (cx + d * (-2.4 if near else 0.6) + lean * 0.8, base - 21.8 - up)
            if s == T and p.ready:
                # wound back at the hip, as a straight punch is: up by the shoulder, its spike was one
                # more crystal of the cluster behind his head
                return S, (cx - d * 10.6, base - 15.6), 1.0
            if s == T and p.strike:
                return S, (cx + d * 10.8, base - 18.4), 1.08
            if p.ready:
                return S, (cx + d * 8.0, base - 15.6), 1.0                  # the other fist forward, a guard
            if p.strike:
                return S, (cx - d * 6.0, base - 14.2), 0.94                 # ...and drawn back as the punch goes
            return S, (cx + d * ((0.8 if near else 1.2) + fwd * 4.0), base - 10.8 - abs(fwd) * 0.6 - up * 0.5), 1.0
        fwd = -ph * s
        S = (cx + s * 11.6, base - 22.4 - up)
        if s == T and p.ready:
            return S, ((cx + s * 14.8, base - 9.0) if back else (cx + s * 16.6, base - 27.6)), (1.2 if back else 1.0)
        if s == T and p.strike:
            return S, ((cx + s * 15.8, base - 30.4) if back else (cx + s * 9.8, base - 13.6)), (0.9 if back else 1.24)
        if p.ready:
            return S, (cx + s * 13.8, base - 14.4), 1.0
        if p.strike:
            return S, (cx + s * 15.8, base - 14.8), (1.1 if back else 0.92)
        return S, (S[0] + s * 2.8, base - 12.2 - fwd * 1.8 - up * 0.5), 1.0

    def spike(s):
        """The ice on his knuckles: grown while the fist is wound back, pointing away from his mark;
        gone from it in the blow, a shard in the air ahead of it."""
        if s != T or not p.acting:
            return
        _, (fx, fy), k = arm_spec(s)
        if p.ready:
            if d:
                crystal(draw, fx - d * 3.2, fy + 0.4, 168 if d > 0 else 12, 9.4, 5.2, color=GL_SHARD)
            elif back:
                crystal(draw, fx + s * 1.0, fy + 3.0, 90 - s * 22, 8.0, 5.2, color=GL_SHARD)
            else:
                crystal(draw, fx + s * 0.8, fy - 3.2, -90 + s * 12, 10.0, 5.2, color=GL_SHARD)
        elif d:
            burst(draw, fx + d * 4.0, fy - 0.2, 7.4, GL_FLASH, points=6, rot=30, fat=1.5)
            crystal(draw, fx + d * 3.4, fy - 0.2, 0 if d > 0 else 180, 10.8, 5.4, color=GL_SHARD)
        elif back:
            burst(draw, fx, fy - 4.0, 5.6, GL_FLASH, points=6, rot=30, fat=1.5)
            crystal(draw, fx - s * 0.2, fy - 3.0, -90 + s * 4, 10.4, 5.0, color=GL_SHARD)

    def arm(s):
        near = not d or s == d
        S, (fx, fy), k = arm_spec(s)
        col = GL_ICE if near else shade(GL_ICE, 0.6)
        punch_at_us = s == T and p.strike and not d and not back
        if punch_at_us:
            burst(draw, fx + s * 0.8, fy + 5.6, 10.6, GL_FLASH, points=8, rot=22.5, fat=1.4)
        spike(s)
        cel(draw, Limb([S, (fx, fy)], [3.2, 2.8]), shade(col, 0.4), sh=(0.6, 0.0))
        if d:
            # a plate over the shoulder, flatter than the fist: two balls and a third were a snowman
            _ice(draw, _gem_facet(S[0], S[1], 4.4, 3.5), col)
        else:
            _ice(draw, _gem_facet(S[0], S[1], 4.6, 4.0), col)
        if near and not d and s == -xs:
            _snow(draw, [Ell(S[0] + 0.2, S[1] - 2.8, 4.0, 1.8), Ell(S[0] - 1.4, S[1] - 3.8, 2.0, 1.6), Ell(S[0] + 1.6, S[1] - 3.4, 1.8, 1.4)])
        _ice(draw, _gem_facet(fx, fy, 5.4 * k, 5.0 * k, 8, 0.0), col)
        if near:
            _shine(draw, fx - 3.6 * k, fy - 3.4 * k, 0.6 * k)
            if t == 1 and s != T:
                sparkle(draw, fx + 2.2, fy - 2.6, 2.2, (255, 255, 255))
        if punch_at_us:
            # the shard, just off his knuckles and coming at us
            _gl_point(draw, fx + s * 1.2, fy + 8.0, 4.3)
        if near and not back:
            for q in ((-1.8, 0.2, 2.2) if not d else (d * 0.4, d * 2.4)):
                stroke(draw, [(fx + q * k, fy + 1.0 * k), (fx + q * 0.8 * k, fy + 3.6 * k)], 0.55, GL_DEEP)

    def early(s):
        """Is this arm behind the body? The far one in profile; the fist punched away from us, from behind."""
        return (d and s != d) or (back and s == T and p.strike)

    if not back and d <= 0:
        cluster(not d)
    # stubby legs; he steps into the punch
    for s in ((-1, 1) if not d else (-d, d)):
        near = not d or s == d
        fwd = step * s if not d else (step if near else -step)
        lx = cx + (s * 5.6 if not d else d * fwd * 3.0 + s * 0.8)
        ly = base - (1.8 if fwd < 0 and not d else 0.0)
        if p.strike and not d and s == T:
            ly += -1.0 if back else 0.8
        _ice(draw, RRect(lx - 3.8, ly - 8.0, lx + 3.8, ly + 0.4, 2.0), GL_DEEP if near else shade(GL_DEEP, 0.6))

    for s in ((-1, 1) if not d else (-d,)):
        if early(s):
            arm(s)
    # the body: a chunky block of ice with a glowing core, its hips a deeper ice like the legs
    bw = 10.0 if not d else 7.8
    bx = cx - d * 0.6
    by0, by1 = base - 26.0 - up, base - 6.6
    body = Poly([(bx - bw + 1.0 + lean, by0), (bx + bw - 1.0 + lean, by0), (bx + bw + 1.0 + lean * 0.8, by0 + 3.0),
                 (bx + bw - 0.4, by1 - 2.0), (bx + bw - 2.6, by1), (bx - bw + 2.6, by1), (bx - bw + 0.4, by1 - 2.0),
                 (bx - bw - 1.0 + lean * 0.8, by0 + 3.0)])
    cel(draw, body, GL_BODY, sh=(1.2, 1.2), hi=(0.7, 0.7), tone=shade(GL_BODY, 1.1),
        regions=[(Poly([(bx - bw - 2, by1 - 4.4), (bx + bw + 2, by1 - 4.4), (bx + bw + 2, by1 + 1), (bx - bw - 2, by1 + 1)]), GL_DEEP)])
    stroke(draw, [(bx - bw + 0.9, by1 - 4.4), (bx + bw - 0.9, by1 - 4.4)], 0.6, ink(GL_DEEP))
    # the core's light swells and sinks; it burns up as he winds back
    pulse = (t / 2.0) if p.idle else (1.5 if p.ready else (0.3 if p.strike else (0.6 if frame % 2 else 0.0)))
    core = lit(GL_CORE, 0.3 + 0.5 * min(1.0, pulse)) if pulse else GL_CORE
    ky = base - 16.6 - up * 0.6
    if not back:
        kx = cx + d * 4.6 + lean * 0.5
        if d:
            ky -= 2.0                            # clear of the fist that hangs in front of it
        clipped(draw, body, lambda l: glow(l, kx, ky, 6.4 + 1.5 * pulse, GL_CORE, 0.8))    # a light in the ice, not round it
        cel(draw, _gem_facet(kx, ky, 4.7 if not d else 3.2, 4.9, 6, 0.0), GL_SOCKET, sh=None, lw=0.7)
        cel(draw, _gem_facet(kx, ky, 3.2 if not d else 2.1, 3.4, 6, 0.0), core, sh=None, line_color=GL_DEEP, lw=0.6)
        sparkle(draw, kx - 0.6, ky - 0.8, 1.7 + 0.5 * min(1.0, pulse), (255, 255, 255))
    else:
        # his back: the back of the core's socket, a snowflake cut in it and alight, and a crack run
        # down from it, wide enough to survive 77px (a 0.6 hairline did not)
        kx = cx + 1.6
        stroke(draw, [(kx - 3.6, ky + 3.0), (kx - 1.6, ky + 5.6), (kx - 3.2, ky + 8.0)], 1.2, GL_DEEP)
        clipped(draw, body, lambda l: glow(l, kx, ky, 6.0 + 1.5 * pulse, GL_CORE, 0.7))
        cel(draw, _gem_facet(kx, ky, 4.6, 4.8, 6, 0.0), GL_SOCKET, sh=None, lw=0.7)
        _gl_flake(draw, kx, ky, 3.0, core, 1.0)
    if d > 0 or back:
        cluster(True)
    # the head: a rounded block of ice with snow lying on it
    _ice(draw, _squircle(hx, hy, hrx, hry), GL_ICE)
    k = -d * 1.2
    _snow(draw, [Ell(hx + k + 0.6, hy - hry + 0.8, 7.4 if not d else 6.4, 2.6), Ell(hx + k - 2.6, hy - hry - 0.6, 3.6, 2.6),
                 Ell(hx + k + 2.6, hy - hry - 1.2, 3.8, 2.8), Ell(hx + k - 5.6, hy - hry + 2.0, 1.4, 1.8),
                 Ell(hx + k + 6.4, hy - hry + 2.2, 1.3, 1.6), Ell(hx + k + 0.8, hy - hry + 2.6, 1.4, 1.6)])
    if p.strike:
        # snow shaken off his head by the blow
        for (u, v, rad) in ((-9.0, -11.6, 1.5), (-12.6, -8.4, 1.1)) if d else ((-9.6, -12.4, 1.4), (10.2, -12.0, 1.2)):
            _snow(draw, [Ell(hx + (-d * abs(u) if d else u), hy + v, rad, rad * 0.9)])
    glint = t * 1.7                               # a glint slides across his brow
    if back:
        _shine(draw, hx - hrx + 1.8 + glint, hy - 3.4, 0.8)
        stroke(draw, [(hx + 2.6, hy + 0.2), (hx + 5.2, hy + 3.6), (hx + 3.4, hy + 6.8)], 1.2, GL_DEEP)
    else:
        _shine(draw, hx - hrx + 1.8 + glint, hy - 3.4 - glint * 0.3, 0.8)
        ey = hy + 1.6
        if d:
            fx0 = hx + d * 2.6
            ms_eye(draw, fx0 + d * 5.6, ey, 3.0, 5.0, GL_IRIS, (float(d), 0.0), "sharp", skin=GL_ICE, side=d, lash=(30, 60, 120))
            ms_eye(draw, fx0, ey, 4.2, 5.6, GL_IRIS, (float(d), 0.0), "sharp", skin=GL_ICE, side=-d, lash=(30, 60, 120))
            Ell(fx0 - d * 2.4, hy + 5.4, 1.8, 0.9).draw(draw, fill=mix(GL_ICE, (255, 150, 180), 0.4))
        else:
            for s in (-1, 1):
                ms_eye(draw, hx + s * 4.6, ey, 4.4, 5.8, GL_IRIS, (0.0, 0.0), "sharp", skin=GL_ICE, side=s, lash=(30, 60, 120))
                Ell(hx + s * 8.0, hy + 5.4, 1.9, 0.9).draw(draw, fill=mix(GL_ICE, (255, 150, 180), 0.4))
        # his mouth is ice too: the kit's red "o" was a drop of blood on the rim of his face
        mx = hx + d * 5.8
        if p.strike:
            Ell(mx, hy + 6.9, 1.7, 1.8).draw(draw, fill=GL_MOUTH)                       # a shout
        elif p.ready:
            stroke(draw, [(mx - 1.7, hy + 7.0), (mx + 1.7, hy + 6.6)], 1.0, GL_MOUTH)   # set
        elif frame % 2:
            Ell(mx, hy + 7.0, 1.0, 1.1).draw(draw, fill=GL_MOUTH)
        else:
            stroke(draw, [(mx - 1.0, hy + 6.8), (mx + 1.0, hy + 6.8)], 0.85, GL_MOUTH)
    for s in ((-1, 1) if not d else (d,)):
        if not early(s):
            arm(s)


# ===================================================================
# MUDSLINGER (24) -- a swamp frog-kid: eyes bulging up in front of a
# lily-pad hat with a lotus on it, a wide grin, mud-spattered dungarees,
# webbed feet and a dripping mud ball
#
# What he slings he carries: a wooden pail of mud strapped to his back by
# the dungarees' crossed straps (seen from behind and in profile, where
# a back had nothing on it), tin buttons on the bib. Standing he does
# what a frog and a boy with a mud ball do: his throat swells out under
# his chin and sinks again, and he tosses the ball a little way up off
# his palm and catches it. To attack he winds up, the ball swollen in a
# hand cocked back past his cheek, the other arm out toward his mark, a
# tongue at the corner of his mouth ("ready"), and slings it with a
# shout, the hand thrown down across him and the glob in the air ahead
# of it shedding drops ("strike": at the camera a splat coming at us,
# from behind a glob going up past his hat).
# ===================================================================

MUD_SKIN = (124, 194, 88)
MUD_BACK = (104, 140, 58)       # a frog's back is darker than its front: an olive, so that seen from behind
#                                 he is not a disc of the lawn's own green with a line round it
MUD_BELLY = (214, 232, 150)
MUD = (138, 96, 60)
MUD_WET = (104, 70, 48)
MUD_DUNG = (86, 128, 178)
MUD_PAD = (70, 160, 76)
MUD_LOTUS = (255, 168, 204)
MUD_TIN = (204, 212, 222)       # his one metal: the pail's hoops, the bib's buttons
MUD_WOOD = (204, 156, 100)      # the pail's staves: paler and yellower than the mud in it
MUD_MOUTH = (150, 44, 62)

from sprite_base import beside_head as _beside_head  # noqa: E402  (where a throw away from the camera shows)


def _splat(draw, x, y, k, color=MUD_WET):
    """A splash of wet mud with a drip or two."""
    blob(draw, [Ell(x, y, 1.5 * k, 1.1 * k), Ell(x + 1.2 * k, y + 0.9 * k, 0.6 * k, 0.8 * k),
                Ell(x - 1.1 * k, y + 0.5 * k, 0.5 * k, 0.6 * k)], color, sh=None, line=False)


def _lily_pad(draw, x, y, rx, ry, notch, tilt):
    """A lily pad worn as a hat, seen from a little above and tipped at an
    angle: a flat round leaf with the V cut out of its near edge that makes
    it a lily pad and not a plate. `notch` is the cut's angle (90 = nearest
    the camera), `tilt` the hat's in degrees."""
    pts = arc_pts(x, y, rx, ry, notch + 16, notch + 344, 34) + [(x + math.cos(math.radians(notch)) * rx * 0.12, y)]
    pad = Poly(rot_pts(pts, x, y, tilt))
    cel(draw, pad, MUD_PAD, sh=(0.0, 1.2), hi=(0.0, -0.7), hi_tone=lit(MUD_PAD, 1.2))
    for a in (notch + 120, notch + 180, notch + 240):
        vein = [(x, y), (x + math.cos(math.radians(a)) * rx * 0.72, y + math.sin(math.radians(a)) * ry * 0.72)]
        stroke(draw, rot_pts(vein, x, y, tilt), 0.4, lit(MUD_PAD, 0.8))


def _lotus(draw, x, y, k=1.0):
    for a in (-160, -125, -90, -55, -20):
        r = math.radians(a)
        tip = (x + math.cos(r) * 3.6 * k, y + math.sin(r) * 3.4 * k)
        side = (math.cos(r + 1.57) * 1.2 * k, math.sin(r + 1.57) * 1.2 * k)
        cel(draw, Poly([(x + side[0] * 0.6, y + 0.8 + side[1] * 0.6), (x + side[0] + (tip[0] - x) * 0.5, y + side[1] + (tip[1] - y) * 0.5),
                        tip, (x - side[0] + (tip[0] - x) * 0.5, y - side[1] + (tip[1] - y) * 0.5),
                        (x - side[0] * 0.6, y + 0.8 - side[1] * 0.6)]),
            MUD_LOTUS if a in (-125, -55) else lit(MUD_LOTUS, 0.6), sh=None, lw=0.55)
    cel(draw, Ell(x, y + 0.2, 1.2 * k, 0.9 * k), (255, 224, 100), sh=None, lw=0.5)


def _mud_ball(draw, x, y, rad, running=True):
    """The ball of mud: in the hand it runs down between the fingers; off the palm it is round, one drop under it."""
    parts = [Ell(x, y, rad, rad * 0.94)]
    if running:
        parts += [Ell(x - rad * 0.5, y + rad * 0.82, 1.0, 1.8), Ell(x + rad * 0.44, y + rad * 0.76, 0.8, 1.5),
                  Ell(x - rad * 0.5, y + rad * 1.35, 0.8, 0.8)]
    else:
        parts += [Ell(x - rad * 0.2, y + rad + 1.5, 0.8, 0.9)]
    blob(draw, parts, MUD, sh=(0.9, 0.9), tone=MUD_WET)
    Ell(x - rad * 0.34, y - rad * 0.38, rad * 0.28, rad * 0.23).draw(draw, fill=lit(MUD, 1.4))


def _mud_glob(draw, x, y, rad, drops):
    """Mud in the air: a glob and the drops it sheds, each (dx, dy, radius) from its middle."""
    blob(draw, [Ell(x, y, rad, rad * 0.92)] + [Ell(x + u, y + v, q, q) for (u, v, q) in drops], MUD, sh=(0.9, 0.9),
         tone=MUD_WET)
    Ell(x - rad * 0.34, y - rad * 0.38, rad * 0.28, rad * 0.23).draw(draw, fill=lit(MUD, 1.4))


def _mud_pail(draw, x, y, w, far=False):
    """The pail of mud on his back, its top at y: a wooden bucket's taper and staves, two hoops of
    tin, mud heaped over its rim and run down its side. (All of tin, it was a sheet of paper stuck to
    his back.)"""
    wood = MUD_WOOD if not far else shade(MUD_WOOD, 0.5)
    tin = MUD_TIN if not far else shade(MUD_TIN, 0.5)
    h = 7.6
    cel(draw, Poly([(x - w, y), (x + w, y), (x + w * 0.8, y + h - 0.9), (x + w * 0.52, y + h), (x - w * 0.52, y + h),
                    (x - w * 0.8, y + h - 0.9)]), wood, sh=(1.0, 0.4), lw=0.8)
    for u in (-0.34, 0.32):
        stroke(draw, [(x + w * u, y + 1.4), (x + w * u * 0.84, y + h - 0.7)], 0.5, shade(wood, 1.3))
    for v in (2.3, h - 2.1):
        k = 1.0 - 0.2 * v / h
        stroke(draw, [(x - w * k + 0.5, y + v), (x + w * k - 0.5, y + v)], 1.15, tin)
    blob(draw, [Ell(x, y - 0.5, w * 0.9, 1.9), Ell(x - w * 0.3, y - 1.7, w * 0.42, 1.5), Ell(x + w * 0.66, y + 1.2, 0.9, 1.7)],
         MUD, sh=(0.7, 0.7), tone=MUD_WET, lw=0.8)


def draw_mudslinger(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.02, head=1.0, main=0)     # he places his own arms to throw
    p, d = r.pose, r.d
    ball_side = _hold_side(r)
    other = -ball_side
    cx = r.cx
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    b = r.breath

    # --- where the hands are when he throws: (x, y, how far an arm may stretch to get there) ---
    to = {}
    if p.ready:
        if d:
            to[ball_side] = (cx - d * 10.0, r.sh_y - 0.8, 1.3)                  # cocked back under the back of his head
            to[other] = (cx + d * 8.6, r.sh_y + 2.2, 1.3)                       # the other arm out at his mark
        elif r.back:
            to[ball_side] = (cx + ball_side * (r.sh_w + 5.8), r.hip_y - 1.6, 1.3)   # drawn back is toward us: low, at the hip
            to[other] = (cx + other * (r.sh_w + 4.6), r.sh_y + 1.4, 1.3)
        else:
            to[ball_side] = (cx + ball_side * 16.8, r.sh_y - 3.6, 1.7)          # out past his cheek: his head is wider than an arm is long
            to[other] = (cx + other * (r.sh_w + 5.0), r.sh_y + 3.4, 1.3)
    elif p.strike:
        if d:
            to[ball_side] = (cx + d * 10.4, r.sh_y + 4.4, 1.3)
            to[other] = (cx - d * 7.4, r.sh_y + 5.6, 1.3)
        elif r.back:
            bh = _beside_head(r, ball_side, up=0.4, out=3.4)
            to[ball_side] = (bh[0], bh[1], 1.7)                                  # thrown away from us: up past his head
            to[other] = (cx + other * (r.sh_w + 5.4), r.hip_y - 2.4, 1.3)
        else:
            to[ball_side] = (cx + ball_side * (r.sh_w + 3.2), r.hip_y - 0.4, 1.3)   # thrown down at us, on his own side
            to[other] = (cx + other * (r.sh_w + 5.6), r.sh_y + 2.0, 1.3)
    hands = {}

    def arm(side):
        if side in to:
            x, y, st = to[side]
            hands[side] = rig_arm_to(r, draw, side, x, y, MUD_SKIN, hand=False, stretch=st)
        else:
            rig_arms(r, draw, MUD_SKIN, MUD_SKIN, sides=(side,), hands=False)

    if d:
        arm(-d)
        if -d in hands:
            rig_hand_at(r, draw, -d, hands[-d], MUD_SKIN)
        _mud_pail(draw, cx - d * 7.0 + r.lean * 0.5, r.sh_y + 2.6, 3.5)
    # webbed feet on frog legs
    for side in ((-1, 1) if not d else (-d, d)):
        near = r.near(side)
        col = MUD_SKIN if near else shade(MUD_SKIN, 0.6)
        hx0, hy0 = r.hip(side)
        fx, fy = r.foot(side)
        cel(draw, Limb([(hx0, hy0), (fx, fy - 1.0)], [2.6, 2.2]), col, sh=(0.9, 0.0))
        if d:
            foot = Poly([(fx - d * 1.6, fy - 1.6), (fx + d * 3.6, fy - 0.4), (fx + d * 4.4, fy + 1.2), (fx + d * 2.2, fy + 0.6),
                         (fx + d * 1.4, fy + 1.4), (fx - d * 1.8, fy + 1.2)])
        else:
            foot = Poly([(fx - 3.4, fy + 1.2), (fx - 3.0, fy - 0.4), (fx - 1.2, fy - 1.6), (fx + 1.2, fy - 1.6), (fx + 3.0, fy - 0.4),
                         (fx + 3.4, fy + 1.2), (fx + 1.7, fy + 0.6), (fx, fy + 1.4), (fx - 1.7, fy + 0.6)])
        cel(draw, foot, col, sh=(0.0, 0.6))
    # dungarees: a bib and straps over a pale frog belly
    rig_torso(r, draw, MUD_BELLY if r.front else (MUD_BACK if r.back else MUD_SKIN))
    if not r.back:
        bx = cx + d * 2.4 + r.lean * 0.6
        bib = Poly([(bx - 4.6, r.sh_y + 1.6), (bx + 4.6, r.sh_y + 1.6), (bx + 5.2, r.waist_y + 1.0), (bx - 5.2, r.waist_y + 1.0)]) if not d else \
            Poly([(bx - d * 1.4, r.sh_y + 1.6), (bx + d * 2.2, r.sh_y + 1.0), (bx + d * 2.8, r.waist_y + 1.0), (bx - d * 2.4, r.waist_y + 1.0)])
        cel(draw, bib, MUD_DUNG, sh=(0.8, 0.0))
        if not d:
            cel(draw, RRect(bx - 2.0, r.sh_y + 4.0, bx + 2.0, r.sh_y + 6.6, 0.6), shade(MUD_DUNG, 0.6), sh=None, lw=0.6)
    pants = r.hip_y + 2.6
    if d:
        legs = Poly([(cx - 4.6, r.waist_y + 0.4), (cx + 4.8, r.waist_y + 0.4), (cx + 5.4, pants), (cx - 5.2, pants)])
    else:
        legs = Poly([(cx - r.hip_w - 0.2, r.waist_y + 0.4), (cx + r.hip_w + 0.2, r.waist_y + 0.4), (cx + r.hip_w + 0.8, pants),
                     (cx + 0.8, pants), (cx, pants - 1.6), (cx - 0.8, pants), (cx - r.hip_w - 0.8, pants)])
    cel(draw, legs, MUD_DUNG, sh=(1.0, 0.6))
    if not d:
        for s in (-1, 1):
            stroke(draw, [(cx + s * 4.4, r.sh_y + 1.8), (cx + s * 5.0, r.sh_y - 1.8)], 1.3, shade(MUD_DUNG, 0.8))
            if r.front:
                Ell(cx + s * 3.7, r.sh_y + 2.7, 0.95, 0.95).draw(draw, fill=MUD_TIN)       # the bib's buttons
    if r.back:
        for s in (-1, 1):
            stroke(draw, [(cx + s * 4.6, r.sh_y - 1.6), (cx - s * 3.6, r.waist_y + 0.6)], 1.3, shade(MUD_DUNG, 0.8))
    if d:
        stroke(draw, [(cx + d * 3.6 + r.lean * 0.6, r.sh_y + 1.8), (cx - d * 1.0 + r.lean * 0.6, r.sh_y - 2.0)], 1.3, shade(MUD_DUNG, 0.8))
    # mud: splashed up the legs and the bib
    for (u, v, k) in ((-3.4, r.hip_y + 1.0, 1.0), (3.0, r.waist_y + 2.4, 0.8), (-1.2, r.sh_y + 7.2, 0.7)):
        if not r.back or v > r.waist_y:
            _splat(draw, cx + u + d * 1.0, v, k)
    for side in _sides(r):
        arm(side)
    if r.back:
        # the pail, hung where the straps cross (after the arms: what is strapped to a back is over them)
        _mud_pail(draw, cx, r.sh_y + 1.4, 4.7)
    # the head: wide and flat, a frog's
    hat_y = hy - ry + 1.4
    # (from behind the hat is turned round with him: its cut on the far edge, its tilt and its lotus the other way)
    if r.back:
        _lily_pad(draw, hx, hat_y, rx + 2.4, 3.8, 292, 7)
    else:
        _lily_pad(draw, hx - d * 1.6, hat_y, rx + 2.4, 3.8, 112 if not d else 90 + d * 30, -7 if not d else d * 6)
        _lotus(draw, hx + (5.6 if not d else -d * 4.6), hat_y - 1.2)
    head = Ell(hx, hy + 0.8, rx + 0.6, ry - 0.4)
    my = face_anchor(r)[4]
    domes = ((-1, hx - 5.8), (1, hx + 5.8)) if not d else ((-d, hx + d * 1.0), (d, hx + d * 7.4))
    if b and not r.back:
        # a frog's throat: it swells out under his chin with the breath and sinks again
        cel(draw, Ell(hx + d * 4.2, hy + ry - 1.6, 4.4 + 2.2 * b, 1.8 + 2.4 * b), MUD_BELLY, sh=(0.0, 0.9), lw=0.8)

    def bulges():
        # eyes bulging up over the brow (from behind, two bumps on the crown)
        for side, ex in domes:
            far = d and side == d
            w = 0.74 if far else 1.0
            dy = hy - 7.4
            cel(draw, Ell(ex, dy, 4.6 * w, 4.2), MUD_BACK if r.back else (MUD_SKIN if not far else shade(MUD_SKIN, 0.3)),
                sh=(0.5, 0.6))
            if not r.back:
                ms_eye(draw, ex, dy + 0.4, 5.4 * w, 6.2, (64, 44, 30), (float(d), 0.0), "sharp" if p.ready else "bright",
                       skin=MUD_SKIN, side=side if not d else -side, lash=(40, 70, 30))

    if r.back:
        bulges()
        # the back of his head in the darker green of his back, down to a scalloped edge over the pale jaw
        dorsal = [(Poly([(hx - rx - 2, hy - ry - 2), (hx + rx + 2, hy - ry - 2), (hx + rx + 2, hy + 2.6), (hx + 7.4, hy + 5.6),
                         (hx + 3.8, hy + 4.2), (hx, hy + 6.2), (hx - 3.8, hy + 4.2), (hx - 7.4, hy + 5.6), (hx - rx - 2, hy + 2.6)]),
                   MUD_BACK)]
    elif d:
        # ...which in profile shows down the back of his skull
        dorsal = [(Ell(hx - d * (rx + 3.4), hy - 1.0, 11.0, 13.0), MUD_BACK)]
    else:
        dorsal = []
    cel(draw, head, MUD_SKIN, sh=(0.9, 0.8), regions=dorsal)
    if not r.back:
        cel(draw, Ell(hx + d * 2.6, hy + 6.0, rx * 0.7 if not d else rx * 0.56, 3.6), MUD_BELLY, sh=None, line=False)
        bulges()
    if r.back:
        _lotus(draw, hx - 5.0, hat_y - 1.2)
    else:
        mw = 7.0 if not d else 4.6
        mxc = hx + d * 5.4
        if p.strike:
            # a shout: the grin thrown open
            k = 0.82
            lip = bez((mxc - mw * k, my - 2.6), (mxc, my - 1.0), (mxc + mw * k, my - 2.6), 8)
            jaw = bez((mxc + mw * k, my - 2.6), (mxc, my + 5.2), (mxc - mw * k, my - 2.6), 8)
            cel(draw, Poly(lip + jaw[1:-1]), MUD_MOUTH, sh=None, line_color=shade(MUD_SKIN, 2.6), lw=0.8)
            Ell(mxc, my + 0.6, mw * 0.36, 1.0).draw(draw, fill=(240, 120, 138))
        else:
            # a frog's grin from cheek to cheek, the tip of his tongue out at its corner as he takes aim
            stroke(draw, [(mxc - mw, my - 2.6), (mxc - mw * 0.5, my - 0.6), (mxc, my - 0.2), (mxc + mw * 0.5, my - 0.6), (mxc + mw, my - 2.6)],
                   0.85, shade(MUD_SKIN, 2.6))
            tk = 1.35 if p.ready else 1.0
            Ell(mxc + mw * 0.36, my + 0.2 + (0.4 if p.ready else 0.0), 1.2 * tk, 1.0 * tk).draw(draw, fill=(232, 98, 118))
        for s in ((-1, 1) if not d else (-d,)):
            Ell(mxc + s * (mw + 0.6) - d * 0.6, my - 3.6, 1.8, 0.9).draw(draw, fill=(240, 150, 140))
    # --- the hands, and the mud ---
    for side in _sides(r):
        held = side == ball_side
        h = hands.get(side) or hand_at(r, side, 0.3 if held else 0.0)
        if held and not p.strike:
            # the mud ball sits in his hand, the fingers closed under it and the mud running between
            # them (it floated over the hand, and from behind the raised hand held nothing); standing,
            # he tosses it a little way off his palm
            toss = (0.0, 1.3, 2.6)[p.t] if p.idle else 0.0
            k = 1.14 if p.ready else 1.0
            bx, by = h[0] + (side * 1.0 if not d else d * 1.8) * (-0.5 if p.ready and d else 1.0), h[1] - 2.7 * k - toss
            _mud_ball(draw, bx, by, 3.6 * k, running=toss < 2.0)
        elif held:
            # slung: the glob in the air ahead of the hand, shedding drops back toward it
            if d:
                _mud_glob(draw, cx + d * 20.2, r.sh_y + 1.6, 3.5, ((-d * 5.0, 1.6, 1.5), (-d * 7.6, 3.2, 1.0), (-d * 3.4, -3.6, 0.9)))
            elif r.back:
                _mud_glob(draw, h[0] + side * 0.6, h[1] - 6.8, 2.9, ((side * 0.4, 4.4, 1.1), (-side * 2.6, 2.6, 0.8)))
            else:
                # coming at us: big, low and out to his side, clear of his legs (in front of them it was
                # a ball he had at his feet)
                _mud_glob(draw, h[0] + side * 2.6, h[1] + 6.4, 4.9,
                          ((-side * 6.6, -1.6, 1.2), (side * 5.6, -4.4, 1.1), (-side * 5.2, 3.6, 0.9), (side * 1.0, -6.6, 1.0)))
        rig_hand_at(r, draw, side, h, MUD_SKIN)


# ===================================================================
# EMBER (25) -- a tiny fire sprite
#
# One round candle flame on two coal feet, its tip a single curl, a big
# bright face in its yellow heart, and a matchstick as tall as itself
# for a wand: a pale stick, its head charred dark with an ember alive
# in it (the one dark thing and the one pale thing on an orange sprite,
# and what tells it from the Inferno, a tall blaze with arms and a crown
# of three tongues that throws with its fists).
#
# It lays itself out, so every pose is its own. Standing it cannot keep
# still: it bounces on its feet, taller and thinner and back, its curl
# wagging from one side to the other, the match's ember swelling, motes
# coming off it. To attack it squashes down with the match swung up over
# its head, brows set ("ready"), and hops off the ground flicking it
# down at its mark, the match's head flaring and embers flying off it
# ("strike").
# ===================================================================

EMB_COLORS = ((244, 96, 40), (255, 172, 60), (255, 238, 150))
EMB_STICK = (242, 224, 182)     # the matchstick
EMB_CHAR = (80, 52, 58)         # its charred head, and the sprite's coal feet
EMB_HOT = (255, 250, 222)

from sprite_base import flare as _emb_flare  # noqa: E402  (the match's head as it flares)


def _emb_shape(cx, by, rx, ry, tip_h, curl):
    """A round flame with one curled tip: a bulb about (cx, by) drawn up to a tip `tip_h` over
    its middle and hooked `curl` to one side, bellied on the side away from the hook and hollow
    under it."""
    k = 1.0 if curl >= 0 else -1.0
    tip = (cx + curl, by - tip_h)
    if k > 0:
        arc = arc_pts(cx, by, rx, ry, -34.0, 214.0, 30)          # from under the hook, round the bottom, to the belly's side
    else:
        arc = arc_pts(cx, by, rx, ry, 214.0, -34.0, 30)
    belly = bez(arc[-1], (cx - k * rx * 0.9 + curl * 0.2, by - tip_h * 0.74), tip, 9)
    hollow = bez(tip, (cx + k * rx * 0.02 + curl * 0.78, by - tip_h * 0.5), arc[0], 9)
    return Poly(arc + belly[1:] + hollow[1:-1])


def _emb_mote(draw, x, y, rad):
    cel(draw, Ell(x, y, rad, rad), EMB_COLORS[2], sh=None, line_color=EMB_COLORS[0], lw=0.7)


def _emb_match(draw, hand, ang, length, hot=0.0):
    """The matchstick, gripped a third of the way up at `hand` and pointing along `ang` (degrees,
    0 to the right, -90 up): a pale stick, its head charred, an ember alive at its tip (`hot`
    swells it). Returns where the tip is."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    bot = (hand[0] - ux * length * 0.3, hand[1] - uy * length * 0.3)
    top = (hand[0] + ux * length * 0.7, hand[1] + uy * length * 0.7)
    tip = (top[0] + ux * 2.3, top[1] + uy * 2.3)
    glow(draw, tip[0], tip[1], 4.2 + 1.6 * hot, EMB_COLORS[1], 0.8)
    cel(draw, Limb([bot, top], [1.3, 1.2]), EMB_STICK, sh=(0.5, 0.0), lw=0.7)
    cel(draw, Limb([(top[0] - ux * 1.2, top[1] - uy * 1.2), (top[0] + ux * 1.7, top[1] + uy * 1.7)], [2.0, 2.2], cap0=True),
        EMB_CHAR, sh=(0.6, 0.4), lw=0.7)
    Ell(tip[0], tip[1], 1.5 + 0.5 * hot, 1.5 + 0.5 * hot).draw(draw, fill=EMB_COLORS[1])
    Ell(tip[0] - 0.2, tip[1] - 0.2, 0.8 + 0.3 * hot, 0.8 + 0.3 * hot).draw(draw, fill=EMB_HOT)
    return tip


def draw_ember(draw, ox, oy, direction, frame):
    p = pose()                                   # it lays itself out: every column is its own to draw
    d = {DOWN: 0, UP: 0, LEFT: -1, RIGHT: 1}[direction]
    back = direction == UP
    walk = p.kind == "walk"
    t = p.t if p.idle else 0
    cx, ground = ox + 32, oy + 54
    # it hops along, and hops off the ground to flick its match
    hop = [0, 2, 3, 2][frame] if walk else (3.0 if p.strike else 0.0)
    base = ground - hop
    # squash and stretch: bouncing on its feet standing, squashed to wind up, long in the blow
    stretch = (0.0, 0.55, 1.1)[t] if p.idle else (-1.3 if p.ready else (1.4 if p.strike else (0.5 if frame % 2 else 0.0)))
    rx, ry = 11.2 - 0.7 * stretch, 10.2 + 0.9 * stretch
    by = base - 3.2 - ry
    tip_h = 24.4 + 2.4 * stretch
    # the curl wags from side to side; in profile it trails, and a blow streams it back
    wag = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    if d:
        curl = -d * (7.0 if p.strike else (-1.6 if p.ready else (4.4 - 2.7 * t))) + wag * 1.6
    else:
        curl = (6.4 if p.strike else (1.4 if p.ready else (4.6 - 3.4 * t))) + wag * 2.0
    s = d if d else (-1 if back else 1)          # the hand the match is in
    b = p.breath
    red, orange, yellow = EMB_COLORS

    # --- the match: where its hand is, how it points, how long it is drawn ---
    if d:
        if p.ready:
            hand, ang, ln = (cx + d * (rx - 2.0), by - 6.6), -90 - d * 38, 20.0          # swung up over its head
        elif p.strike:
            hand, ang, ln = (cx + d * (rx - 1.2), by + 1.4), (30 if d > 0 else 150), 12.4   # flicked down ahead
        else:
            hand, ang, ln = (cx + d * (rx + 1.8), by + 5.0 - b * 0.6), -90 + d * (10 - 4 * b), 20.0
    elif p.ready:
        hand, ang, ln = (cx + s * (rx + 2.2), by - 5.0), -90 - s * 20, 20.0
    elif p.strike and back:
        hand, ang, ln = (cx + s * (rx + 1.2), by - 3.0), -90 - s * 12, 14.0               # away from us: up past its curl
    elif p.strike:
        hand, ang, ln = (cx + s * (rx - 1.6), by + 3.0), 90 + s * 34, 13.0                # at us: down across its front
    else:
        hand, ang, ln = (cx + s * (rx + 1.6), by + 3.4 - b * 0.6), -90 + s * (8 - 4 * b), 20.0
    hot = (0.0, 0.5, 1.0)[t] if p.idle else (0.8 if p.ready else (0.4 if frame % 2 else 0.0))

    def match():
        tip = _emb_match(draw, hand, ang, ln, hot)
        if p.strike:
            # the head flares as it is flicked, and embers fly off it
            _emb_flare(draw, tip[0], tip[1], 3.3 if d else 3.9, EMB_COLORS)
            a = math.radians(ang)
            for turn, far, rad in ((-66, 4.8, 1.3), (58, 5.2, 1.2)) if d else ((-70, 6.6, 1.5), (62, 6.8, 1.3), (4, 7.4, 1.1)):
                q = a + math.radians(turn)
                _emb_mote(draw, tip[0] + math.cos(q) * far, tip[1] + math.sin(q) * far, rad)
        # the little flame hand closed on it
        flame(draw, hand[0], hand[1] + 2.6, 5.0, 6.2, EMB_COLORS, sway=(s if not d else d) * 1.0)

    # embers it sheds: two motes that come off the flame, lined so they show on sand and snow
    step_t = frame if walk else t
    if not p.acting:
        # (off its back and over its curl, clear of the match: beside the match's head a mote was a second ember on it)
        for i, (u, v) in enumerate(((-d * 13.0, -17.0), (d * 3.6, -25.6)) if d else ((-s * 12.6, -15.0), (-s * 6.6, -24.0))):
            tt = (step_t + 2 * i) % 4
            _emb_mote(draw, cx + u + (tt % 2) * 0.8, by + v - tt * 2.2, 1.7 - tt * 0.3)
    if d:
        # the far hand, behind the body
        fy = by + 6.4 + wag * 0.6 - (5.0 if p.ready else 0.0)
        flame(draw, cx - d * (rx - 1.0), fy, 4.4, 5.6, (shade(red, 0.5), orange, yellow), sway=-d * 1.2)
    if back and p.strike:
        match()                                   # beyond the body
    # the body: one round flame, its tip a curl
    body = _emb_shape(cx - d * 0.6, by, rx, ry, tip_h, curl)
    cel(draw, body, red, sh=None)
    mid_x, mid_y = cx - d * 0.6, by + ry * 0.45
    body.scaled(0.84, mid_x, mid_y).draw(draw, fill=orange)
    if back:
        # its back: the flame's own tongues, no face
        body.scaled(0.56, mid_x, mid_y).draw(draw, fill=mix(red, orange, 0.55))
        body.scaled(0.3, mid_x, mid_y + 1.0).draw(draw, fill=orange)
    else:
        body.scaled(0.6, mid_x + d * 2.2, mid_y).draw(draw, fill=yellow)
        cel(draw, Ell(cx + d * 2.4, by + 1.0, 6.9 if not d else 6.5, 6.1), yellow, sh=None, line=False)
    # the other little flame hand
    if not d:
        o = -s
        oy2 = by + 3.0 - (4.6 if p.ready else (-1.6 if p.strike else 0.0)) - wag * o * 0.6
        flame(draw, cx + o * (rx + 0.6), oy2 + 2.4, 4.6, 5.8, EMB_COLORS, sway=o * 1.2)
    # coal feet, pattering under the hop; tucked up off the ground in the blow
    step = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    for side in (-1, 1):
        fx = cx + side * (3.4 if not p.strike else 2.8) + d * side * step * 1.2 + (d * 1.2 if p.strike else 0.0)
        cel(draw, Ell(fx, base - 2.4 + side * step * 0.7, 2.4, 1.6), EMB_CHAR, sh=(0.4, 0.4), lw=0.8)
    if not (back and p.strike):
        match()
    if back:
        return
    # big bright eyes and a little mouth; in profile the far eye is the leading one, and narrower
    if d:
        eyes = ((cx + d * 6.6, 0.7, d), (cx + d * 1.0, 1.0, -d))
    else:
        eyes = ((cx - 4.0, 1.0, -1), (cx + 4.0, 1.0, 1))
    mood = "sharp" if p.ready else "bright"
    for ex, w, side in eyes:
        ms_eye(draw, ex, by - 0.6, 4.0 * w, 5.2, (150, 60, 30), (float(d), 0.0), mood, skin=yellow,
               side=side, lash=(120, 40, 30))
    mouth = "open" if (p.strike or frame % 2 or t == 2) else ("set" if p.ready else "smile")
    ms_mouth(draw, cx + d * 4.4, by + 4.2, mouth, yellow, 1.15 if p.strike else 0.9)
    for side in ((-1, 1) if not d else (-d,)):
        Ell(cx + side * 7.4 + d * 4.6, by + 2.6, 1.6, 0.8).draw(draw, fill=(255, 140, 110))


# ===================================================================
# AVALANCHE (26) -- a big fluffy yeti: a sky-blue face, a toothy grin,
# little horns, and blue hands and feet out of a snowdrift of fur
#
# He wears one thing, a wide belt of hide with a lump of ice set in its
# horn buckle: a band of brown across a white body, which is what he is
# seen by on snow. He lays himself out, so every pose is his own.
# Standing he heaves: the chest swells and the head rides up on it, the
# fur's scalloped edge ripples round him, his paws swing out and back,
# and from behind his tuft of a tail wags. He hurls boulders of ice, and
# by main strength, where the Earthshaker's hang in the air over his
# horns: one packed with snow sits on a paw cocked back beside his head,
# the other arm out for balance ("ready"), and he heaves it overarm with
# a roar, the paw thrown down ahead of him and the boulder in the air,
# snow flying off it ("strike").
#
# In profile his near arm was a plank down his front, lined in the
# silhouette's slate: it hangs bent from the back of his shoulder, lined
# as fur over fur is.
# ===================================================================

YETI_FUR = (244, 247, 253)
YETI_SH = (170, 192, 232)       # the fur's shadow side: deep enough to be darker than snow, so the
#                                 white has a form on white ground (at 198, 212, 238 the grade erased it)
YETI_SOFT = (150, 164, 204)     # the line where fur lies over fur or over the face: not the silhouette's slate
YETI_FACE = (112, 172, 232)
YETI_HORN = (238, 226, 196)
YETI_MOUTH = (96, 38, 78)
YETI_HIDE = (150, 98, 64)       # his belt
YETI_ICE = (150, 202, 242)      # the boulders he throws: the ice the game draws in flight
YETI_ICE_SH = (98, 146, 214)


def _fluff(cx, cy, rx, ry, tuft=2.4, a0=0.0, a1=360.0, step=30.0, k=0.92):
    """An ellipse with a ring of tufts round it: fur's scalloped edge, all one
    mass once it goes through `blob`."""
    parts = [Ell(cx, cy, rx, ry)]
    a = a0
    while a < a1 - 0.1:
        r = math.radians(a)
        parts.append(Ell(cx + math.cos(r) * rx * k, cy + math.sin(r) * ry * k, tuft, tuft))
        a += step
    return parts


def _yeti_puff(draw, x, y, rad):
    """Snow in the air: a soft lump, lined in pale blue."""
    blob(draw, [Ell(x, y, rad, rad * 0.86), Ell(x + rad * 0.7, y + rad * 0.3, rad * 0.6, rad * 0.55)], YETI_FUR, sh=(0.0, 0.7),
         tone=YETI_SH, line_color=YETI_SOFT, lw=0.7)


def _yeti_boulder(draw, x, y, rad, turn=0.0):
    """A boulder of ice, a lump with flat faces, snow packed on its top."""
    pts = []
    for i, k in enumerate((1.0, 0.9, 1.04, 0.86, 1.0, 0.92, 1.05, 0.88)):
        a = math.radians(turn + 12 + i * 45.0)
        pts.append((x + math.cos(a) * rad * k, y + math.sin(a) * rad * k * 0.94))
    rock = Poly(pts)
    cel(draw, rock, YETI_ICE, sh=(rad * 0.3, rad * 0.3), tone=YETI_ICE_SH, hi=(0.7, 0.7))
    stroke(draw, [(x - rad * 0.1, y - rad * 0.2), (x + rad * 0.34, y + rad * 0.24), (x + rad * 0.2, y + rad * 0.62)], 0.7, YETI_ICE_SH)
    blob(draw, [Ell(x - rad * 0.12, y - rad * 0.8, rad * 0.66, rad * 0.3), Ell(x - rad * 0.4, y - rad * 0.66, rad * 0.3, rad * 0.26),
                Ell(x + rad * 0.34, y - rad * 0.7, rad * 0.3, rad * 0.24)], YETI_FUR, sh=(0.0, 0.6), tone=(214, 228, 250),
         line_color=YETI_SOFT, lw=0.7)


def _yeti_belt(draw, cx, y, w, d, back):
    """A wide belt of hide sagging across his belly, a lump of ice in its horn buckle."""
    sag = 2.2
    top = bez((cx - w, y), (cx, y + sag), (cx + w, y), 8)
    bot = bez((cx + w - 0.4, y + 3.3), (cx, y + 3.3 + sag), (cx - w + 0.4, y + 3.3), 8)
    cel(draw, Poly(top + bot), YETI_HIDE, sh=(0.0, 0.9), lw=0.8)
    if not back:
        bx, by = cx + d * (w - 4.4), y + (sag * 0.5 if not d else sag * 0.36) + 1.7
        cel(draw, Ell(bx, by, 2.9, 2.7), YETI_HORN, sh=(0.5, 0.5), lw=0.7)
        gem(draw, bx, by, 1.6, YETI_ICE)


def draw_avalanche(draw, ox, oy, direction, frame):
    p = pose()                                   # he lays himself out: every column is his own to draw
    d, back, base, cx, ph = creature_setup(ox, oy, direction, frame)
    t = p.t if p.idle else 0
    b = p.breath
    # the chest heaves and the head rides up on it; he rears to wind up and comes down into the throw
    up = 0.9 * b + (1.0 if p.ready else 0.0) - (1.2 if p.strike else 0.0)
    lean = d * (-1.8 if p.ready else (2.6 if p.strike else 0.0))
    step = 1 if (p.strike and d) else ph
    ripple = t * 7.0                             # the fur's scallops slide round his edge
    hx, hy = cx + d * 3.2 + lean * 1.2, base - 31.0 - up
    bw = 13.0 if not d else 12.0
    T = d if d else (-1 if back else 1)          # the paw he throws with
    mood = "sharp" if p.acting else "bright"

    # feet: big and blue, under the fur
    for s in ((-1, 1) if not d else (-d, d)):
        near = not d or s == d
        fwd = step * s if not d else (step if near else -step)
        lx = cx + (s * 6.0 if not d else d * fwd * 3.4 + s * 1.0)
        ly = base - (1.0 if fwd < 0 and not d else 0.0)
        col = YETI_FUR if near else shade(YETI_FUR, 0.6)
        blob(draw, [Ell(lx, ly - 5.4, 4.2, 4.6)], col, sh=(0.8, 0.8), tone=YETI_SH)
        cel(draw, Ell(lx + d * 1.4, ly - 1.2, 4.4 if not d else 4.8, 2.0), YETI_FACE if near else shade(YETI_FACE, 0.6),
            sh=(0.0, 0.7))

    def arm_spec(s):
        """A shoulder and its paw, and the boulder if this paw has it: (x, y, radius)."""
        near = not d or s == d
        if d:
            fwd = -ph if near else ph
            S = (cx + d * (-1.6 if near else 1.4) + lean, base - 22.4 - up * 0.8)
            if s == T and p.ready:
                F = (cx - d * 11.4, base - 28.0)
                return S, F, (F[0] - d * 2.2, F[1] - 6.8, 6.2)
            if s == T and p.strike:
                # the boulder leaves low, clear of his chin (level with his mouth it was a mug he drank from)
                return S, (cx + d * 9.6, base - 19.0), (cx + d * 19.0, base - 14.4, 5.0)
            if p.ready:
                return S, (cx + d * 10.4, base - 17.0), None                 # the other arm out ahead, for balance
            if p.strike:
                return S, (cx - d * 8.6, base - 12.6), None
            return S, (cx + d * ((3.6 if near else 2.4) + fwd * 4.2), base - 9.0 - fwd * 0.8 - b * 0.5), None
        fwd = -ph * s
        S = (cx + s * (bw - 2.0), base - 22.0 - up * 0.8)
        if s == T and p.ready:
            F = (cx + s * 15.8, base - 9.8) if back else (cx + s * 14.8, base - 30.2)
            return S, F, ((F[0] + s * 1.2, F[1] - 6.4, 7.0) if back else (F[0] - s * 0.4, F[1] - 7.2, 6.4))
        if s == T and p.strike:
            if back:
                F = (cx + s * 15.0, base - 32.4)
                return S, F, (F[0] + s * 0.8, F[1] - 8.2, 4.7)
            return S, (cx + s * 10.4, base - 14.0), (cx + s * 8.6, base - 8.6, 7.4)
        if p.ready:
            return S, (cx + s * 17.4, base - 13.0), None
        if p.strike:
            return S, (cx + s * 16.8, base - (9.4 if back else 14.6)), None
        return S, (S[0] + s * (4.6 + 0.7 * b), base - 8.6 - fwd * 0.8 - b * 0.4), None

    def arm(s):
        near = not d or s == d
        S, F, rock = arm_spec(s)
        col = YETI_FUR if near else shade(YETI_FUR, 0.6)
        hangs = F[1] > S[1] + 6.0
        # the elbow: out from the body head-on, ahead of it in profile
        mid = ((S[0] + F[0]) / 2.0 + (s * 1.6 if not d else d * (0.7 if hangs else 0.0)), (S[1] + F[1]) / 2.0 + (0.0 if hangs else 1.6))
        end = (F[0], F[1] - (2.6 if hangs else 0.0))
        if d and near:
            # in profile it lies over his body, fur over fur: shaggy down its back edge and lined softly
            # (a smooth limb lined in the silhouette's slate was a plank, and then a folded sheet)
            tufts = [Ell(S[0] + (end[0] - S[0]) * q - d * 3.1, S[1] + (end[1] - S[1]) * q + 0.6, 1.9, 1.9) for q in (0.24, 0.5, 0.76)]
            blob(draw, [Limb([S, mid, end], [3.9, 3.7, 3.3])] + tufts, col, sh=(1.1, 1.0), tone=YETI_SH,
                 line_color=None if p.acting else YETI_SOFT)
        else:
            tuft = Ell(mid[0] + (s * 3.4 if not d else -d * 3.0), mid[1] + 1.0, 1.8, 1.8)
            blob(draw, [Limb([S, mid, end], [4.4, 4.0, 3.6]), tuft],
                 col, sh=(1.6, 1.2), tone=YETI_SH if near else shade(YETI_SH, 0.6))
        hand = YETI_FACE if near else shade(YETI_FACE, 0.6)
        if rock and p.ready:
            _yeti_boulder(draw, rock[0], rock[1], rock[2])                  # on his palm: the fingers close over its foot
        cel(draw, Ell(F[0], F[1], 3.6, 3.0), hand, sh=(0.6, 0.6))
        if near and hangs:
            for k in ((-1.5, 0.0, 1.5) if not d else (d * 0.2, d * 1.8)):
                Poly([(F[0] + k - 0.55, F[1] + 2.0), (F[0] + k + 0.55, F[1] + 2.0), (F[0] + k + (d * 0.4), F[1] + 3.6)]).draw(
                    draw, fill=(252, 252, 246))
        if rock and p.strike:
            # thrown: the boulder in the air beyond the paw, snow flying off it
            x, y, rad = rock
            if d:
                for (u, v, q) in ((-4.4, -6.6, 1.6), (-7.6, -2.8, 1.2), (-5.2, 5.4, 1.0)):
                    _yeti_puff(draw, x + d * u, y + v, q)
            elif back:
                for (u, v, q) in ((-4.2, 5.0, 1.2), (4.6, 3.6, 1.0)):
                    _yeti_puff(draw, x + u, y + v, q)
            else:
                for (u, v, q) in ((-8.8, -3.4, 1.7), (8.6, -4.6, 1.4), (-7.0, 5.0, 1.1), (1.0, -9.4, 1.3)):
                    _yeti_puff(draw, x + u, y + v, q)
            _yeti_boulder(draw, x, y, rad, turn=20.0)

    def early(s):
        """Behind the body: the far arm in profile; the arm thrown away from us, seen from behind."""
        return (d and s != d) or (back and s == T and p.strike)

    for s in ((-1, 1) if not d else (-d,)):
        if early(s):
            arm(s)
    # the body: a drift of white fur
    by = base - 16.4 - 0.4 * b
    bx = cx - d * 0.6 + lean * 0.5
    blob(draw, _fluff(bx, by, bw, 11.0 + 0.6 * b, 2.6, 15.0 + ripple, 165.0 + ripple, 25.0) + [Ell(bx, by - 2.0, bw, 10.0 + 0.6 * b)],
         YETI_FUR, sh=(2.6, 2.4), tone=YETI_SH)
    if not back:
        # the shadow of the head on the chest, fringed like the fur
        bx0 = cx + d * 2.4 + lean * 0.8
        blob(draw, [Ell(bx0, by - 7.6, bw * 0.62 if not d else 5.6, 3.6)] +
             [Ell(bx0 + u, by - 4.4 + (0.8 if i % 2 else 0.0), 1.8, 1.8) for i, u in enumerate((-5.6, -2.8, 0.0, 2.8, 5.6) if not d else (-3.6, -1.0, 1.6, 4.2))],
             mix(YETI_FUR, YETI_SH, 0.6), sh=None, line=False)
    else:
        # his back: the head's shadow fringed across the shoulders as on the chest, and a shaggy lock
        blob(draw, [Ell(cx, by - 7.6, bw * 0.66, 3.6)] +
             [Ell(cx + u, by - 4.2 + (0.8 if i % 2 else 0.0), 1.9, 1.9) for i, u in enumerate((-6.4, -3.2, 0.0, 3.2, 6.4))],
             mix(YETI_FUR, YETI_SH, 0.6), sh=None, line=False)
        blob(draw, [Ell(cx - 6.2 - 1.7, by + 0.2, 2.1, 1.6), Ell(cx - 6.2 + 1.7, by + 0.9, 2.1, 1.6)],
             mix(YETI_FUR, YETI_SH, 0.6), sh=None, line=False)
    _yeti_belt(draw, bx, by + 3.4, bw * 0.93, d, back)
    if back:
        # a tuft of a tail over the belt, wagging (a plain inked circle there read as a hole)
        blob(draw, _fluff(cx + (0.0, 1.3, 2.4)[t] + (ph * 1.4), base - 7.6, 2.6, 2.2, 1.3, 0.0, 360.0, 60.0), YETI_FUR, sh=(1.0, 1.0),
             tone=YETI_SH, line_color=YETI_SOFT, lw=0.8)
    # horns, curling out from under the fur on top of the head
    for s in ((-1, 1) if not d else (-d, d)):
        near = not d or s == -d
        hb = (hx + s * 7.6, hy - 6.4) if not d else (hx + s * 3.4 - d * 1.2, hy - 8.0)
        pts = [hb, (hb[0] + s * 3.4, hb[1] - 1.6), (hb[0] + s * 5.0, hb[1] - 4.6), (hb[0] + s * 4.0, hb[1] - 7.2)]
        cel(draw, Limb(pts, [2.2, 1.8, 1.2, 0.3]), YETI_HORN if near else shade(YETI_HORN, 0.6), sh=(0.4, 0.5))
    # the head: a round mass of fur, a tuft on top
    hrx = 11.0 if not d else 10.2
    blob(draw, _fluff(hx, hy, hrx, 9.6, 2.2, ripple * 1.2, 360.0 + ripple * 1.2, 30.0) +
         [Ell(hx - d * 1.0 - 1.6, hy - 10.4, 2.6, 2.6), Ell(hx - d * 1.0 + 1.4, hy - 11.2, 2.4, 2.8)],
         YETI_FUR, sh=(2.0, 1.8), tone=YETI_SH)
    if back:
        # the back of his head: two shaggy locks, so it is fur and not a ball
        for (u, v) in ((-4.2, -1.6), (3.6, 2.8)):
            blob(draw, [Ell(hx + u - 1.7, hy + v, 2.2, 1.7), Ell(hx + u + 1.7, hy + v + 0.7, 2.2, 1.7)],
                 mix(YETI_FUR, YETI_SH, 0.6), sh=None, line=False)
    if not back:
        # a sky-blue face
        fx0 = hx + d * 3.2
        fw = 7.8 if not d else 6.0
        cel(draw, Poly(arc_pts(fx0, hy + 1.4, fw, 6.8, 0, 360, 32)[:-1]), YETI_FACE, sh=(0.8, 0.8))
        # bangs of fur over the brow, lined softly: in the silhouette's slate they were a headband
        blob(draw, [Ell(fx0 - fw * 0.55, hy - 4.6, 3.0, 2.4), Ell(fx0, hy - 5.2, 3.2, 2.6), Ell(fx0 + fw * 0.55, hy - 4.6, 3.0, 2.4)],
             YETI_FUR, sh=(0.0, 0.9), tone=YETI_SH, line_color=YETI_SOFT, lw=0.8)
        ey = hy + 0.8
        if d:
            ms_eye(draw, fx0 + d * 3.0, ey, 2.8, 4.4, (40, 66, 120), (float(d), 0.0), mood, skin=YETI_FACE, side=d, lash=(30, 44, 90))
            ms_eye(draw, fx0 - d * 1.2, ey, 3.6, 4.8, (40, 66, 120), (float(d), 0.0), mood, skin=YETI_FACE, side=-d, lash=(30, 44, 90))
        else:
            for s in (-1, 1):
                ms_eye(draw, fx0 + s * 3.4, ey, 3.8, 5.0, (40, 66, 120), (0.0, 0.0), mood, skin=YETI_FACE, side=s, lash=(30, 44, 90))
        # a big grin with two fangs, kept on the face (in profile it hung off the chin onto the fur); a roar as he throws
        roar = 1.0 if p.strike else 0.0
        mx, my = fx0 + d * 0.9, hy + (4.4 if not d else 3.8) - roar * 0.6
        mw = (3.8 if not d else 2.6) + roar * 0.5
        md = (3.2 if not d else 2.6) + roar * 1.3
        Poly([(mx - mw, my), (mx + mw, my)] + arc_pts(mx, my, mw, md, 0, 180, 12)[1:-1]).draw(draw, fill=YETI_MOUTH)
        Ell(mx + d * 0.3, my + md * 0.66, mw * 0.55, 0.8 + roar * 0.3).draw(draw, fill=(238, 110, 140))
        for s in ((-1, 1) if not d else (d,)):
            tx = mx + s * mw * 0.5 if not d else mx + d * mw * 0.4
            Poly([(tx - 0.8, my - 0.1), (tx + 0.8, my - 0.1), (tx, my + 1.9)]).draw(draw, fill=(252, 252, 246))
        for s in ((-1, 1) if not d else (-d,)):
            Ell(fx0 + s * (fw - 1.4), hy + 3.6, 1.6, 0.8).draw(draw, fill=mix(YETI_FACE, (255, 140, 170), 0.45))
    for s in ((-1, 1) if not d else (d,)):
        if not early(s):
            arm(s)


ELEMENTAL_DRAW_FUNCTIONS = {
    'pyromancer': draw_pyromancer,
    'cryomancer': draw_cryomancer,
    'stormcaller': draw_stormcaller,
    'earthshaker': draw_earthshaker,
    'windwalker': draw_windwalker,
    'magmaknight': draw_magmaknight,
    'frostbite': draw_frostbite,
    'sandstorm': draw_sandstorm,
    'thornweaver': draw_thornweaver,
    'cloudrunner': draw_cloudrunner,
    'inferno': draw_inferno,
    'glacier': draw_glacier,
    'mudslinger': draw_mudslinger,
    'ember': draw_ember,
    'avalanche': draw_avalanche,
}


def main():
    for name, draw_func in ELEMENTAL_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(ELEMENTAL_DRAW_FUNCTIONS)} elemental character sprites.")


if __name__ == "__main__":
    main()
