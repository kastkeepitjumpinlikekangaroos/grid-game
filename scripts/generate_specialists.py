#!/usr/bin/env python3
"""Specialist character sprite generators (IDs 102-111).

Ten tradespeople and oddballs, in MapleStory's style, each carrying the tool
of their trade oversized: the alchemist's bubbling flask, the puppeteer's
marionette, the gambler's cards, the blacksmith's glowing hammer, the
pirate's parrot, the chef's cleaver and frying pan, the musician's war drum,
the astronomer's telescope, the runesmith's floating runestone -- and the
shapeshifter, caught halfway through turning into a wolf.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, GOLD, LEATHER, STEEL, WOOD, SKIN, SKIN_TAN, SKIN_BROWN, SKIN_PALE, TOOTH,
    HAIR_STYLES, Ell, Limb, Poly, RRect, arc_pts, blade, blob, bolt, cel, cloud, crystal, flame, gem,
    generate_character, hand_at, head_face, head_skull, ink, leaf, lit, mix, ms_eye, ms_mouth, rig,
    rig_arms, rig_belt, rig_cape, rig_hair, rig_hand, rig_head, rig_hood, rig_legs, rig_robe, rig_torso,
    shade, sparkle, star, stroke, xform, arm_pts, face_anchor,
    CLEAR, Fixed, bez, clipped, ms_brow, rot_pts, torso_shape,
)

VOID = (34, 26, 40)


def _sides(r):
    return (-1, 1) if not r.d else (r.d,)


def _hold_side(r):
    return (1 if not r.back else -1) if not r.d else r.d


def _goggles(draw, r, lens=(150, 220, 240), frame_col=(200, 170, 110), y_off=-4.4):
    hx, hy, rx, d = r.hx, r.head_cy, r.head_rx, r.d
    if r.back:
        stroke(draw, [(hx - rx - 0.6, hy + y_off + 0.2), (hx + rx + 0.6, hy + y_off + 0.2)], 1.1, (70, 60, 56))
        return
    stroke(draw, [(hx - rx - 0.6, hy + y_off), (hx + rx + 0.6, hy + y_off)] if not d else
           [(hx - d * 2.0, hy + y_off - 0.2), (hx + d * (rx + 0.6), hy + y_off - 0.4)], 1.1, (70, 60, 56))
    for k in ((-3.2, 3.2) if not d else (d * 4.4,)):
        gx = hx + k + d * 1.4
        cel(draw, Ell(gx, hy + y_off - 0.4, 2.7, 2.3), frame_col, sh=None)
        cel(draw, Ell(gx, hy + y_off - 0.4, 1.7, 1.4), lens, sh=None, line=False)
        Ell(gx - 0.6, hy + y_off - 0.9, 0.5, 0.5).draw(draw, fill=(255, 255, 255))


# ===================================================================
# ALCHEMIST (102) -- brass goggles, a bandolier of vials, a flask hurled
#
# A brewer of potions in a fantasy MMO's dress for one: a teal alchemist's
# coat to the shins, open over a white shirt, a brass sigil of the art (a
# circle in a triangle) on its back; long leather gloves; a bandolier of
# corked vials across her chest (pink, blue, amber, each capped in brass);
# brass goggles pushed up into wild orange hair, tied back in a tuft. In her
# hand the round-bottomed flask of green brew the game throws (its plague
# bolt and acid flask are both this green).
# Standing, the flask glows and its brew bubbles, a bubble swelling at its
# mouth, and her coat's tails stir. To attack she winds the flask back over
# her shoulder ("ready") and hurls it low in front, the flask flying on a
# green tail with a gap from her hand ("strike": in profile ahead of her, at
# us big and low to her side, from behind away past her head).
# ===================================================================

from sprite_base import (  # noqa: E402  (the five specialists redrawn in 2026-12 share these; the file's list is shared)
    arm_to, burst, flare, glow, pauldron, puff, rig_arm_to, rig_hand_at, shoe, slash,
)
from sprite_base import beside_head, comet, gout, second_grip, zigzag  # noqa: E402  (and the last five these)

ALC_APRON = (92, 154, 86)
ALC_SHIRT = (240, 236, 226)
ALC_HAIR = (206, 110, 60)
POTIONS = ((120, 230, 100), (250, 110, 150), (110, 180, 255))
ALC_GLASS = (224, 240, 246)
ALC_GLASS_LINE = (92, 128, 148)
ALC_COAT = (40, 112, 112)           # teal: apart from the grass, the green brew and her orange hair
ALC_LINING = (26, 74, 82)
ALC_BRASS = (238, 192, 98)          # the one trim metal: buttons, goggles, vial caps, the sigil
ALC_STRAP = (104, 64, 44)
ALC_GLOVE = (150, 96, 62)
ALC_TROUSERS = (78, 66, 82)
ALC_BOOT = (96, 62, 44)
ALC_VIALS = ((250, 104, 150), (96, 170, 255), (255, 170, 60))
ALC_BREW = ((86, 186, 40), (140, 236, 70), (230, 255, 190))     # the game's plague green: outside, middle, heart
ALC_BREW_RIM = (34, 104, 30)
ALC_LENS = (120, 214, 226)


def _alc_flask(draw, x, y, lean, t, away, rad=4.5, walk=None, cork=False, k=1.0):
    """A round-bottomed flask sitting in her palm on (x, y), its neck leaning `lean` degrees off
    upright, half full of green brew. Standing (`t` 0 to 2), a bubble swells at its mouth; walking
    (`walk` the stride's frame), two bubbles rise from it toward `away`, half a cycle apart. `cork`
    stops it (the one she throws)."""
    rad *= k
    cy = y - rad
    a = math.radians(lean)
    ux, uy = math.sin(a), -math.cos(a)

    def at(u, v):
        return (x + ux * u - uy * v, cy + uy * u + ux * v)

    nw = 1.35 * k
    cel(draw, Poly([at(rad - 1.4 * k, -nw), at(rad + 3.2 * k, -nw), at(rad + 3.2 * k, nw), at(rad - 1.4 * k, nw)]), ALC_GLASS,
        sh=None, line_color=ALC_GLASS_LINE)
    brew = POTIONS[0]
    level = cy - 0.9 * k
    cel(draw, Ell(x, cy, rad, rad), ALC_GLASS, sh=None, line_color=ALC_GLASS_LINE, regions=[
        (Poly([(x - rad - 1, level), (x + rad + 1, level), (x + rad + 1, cy + rad + 1),
               (x - rad - 1, cy + rad + 1)]), brew),
        (Poly([(x - rad - 1, level), (x + rad + 1, level), (x + rad + 1, level + 1.1 * k), (x - rad - 1, level + 1.1 * k)]),
         lit(brew, 1.2)),
        (Ell(x + 1.2 * k, cy + rad * 0.9, rad * 0.9, rad * 0.5), shade(brew, 0.9))])
    cel(draw, Poly([at(rad + 2.7 * k, -2.0 * k), at(rad + 4.0 * k, -2.0 * k), at(rad + 4.0 * k, 2.0 * k), at(rad + 2.7 * k, 2.0 * k)]),
        ALC_GLASS, sh=None, line_color=ALC_GLASS_LINE, lw=0.8)
    Ell(x - rad * 0.42, cy - rad * 0.46, 1.15 * k, 1.15 * k).draw(draw, fill=(255, 255, 255))
    top = at(rad + 4.0 * k, 0.0)
    if cork:
        c0, c1 = at(rad + 3.6 * k, 0.0), at(rad + 6.0 * k, 0.0)
        cel(draw, Limb([c0, c1], [1.5 * k, 1.3 * k]), (176, 124, 78), sh=None, lw=0.6)
        return
    if walk is not None:
        for j in range(2):
            u = ((walk + j * 2) % 4) / 4.0
            bx, by = top[0] + away * (0.8 + 3.4 * u), top[1] - 1.8 - 6.6 * u
            br = 1.7 - 0.7 * u
            cel(draw, Ell(bx, by, br, br), lit(brew, 0.9), sh=None, line_color=shade(brew, 3.0), lw=0.7)
            if br > 1.2:
                Ell(bx - br * 0.3, by - br * 0.3, 0.5, 0.5).draw(draw, fill=(255, 255, 255))
        return
    # standing: one bubble swelling at the mouth, and a small one beside it
    br = (1.3, 1.8, 2.3)[t]
    bx, by = top[0] + away * 0.4, top[1] - br * 0.7
    cel(draw, Ell(bx, by, br, br * 0.92), lit(brew, 0.9), sh=None, line_color=shade(brew, 3.0), lw=0.7)
    Ell(bx - br * 0.35, by - br * 0.35, 0.55, 0.55).draw(draw, fill=(255, 255, 255))
    sx, sy = top[0] + away * 2.9, top[1] - 4.4 - t * 0.5
    cel(draw, Ell(sx, sy, 0.9, 0.9), lit(brew, 0.9), sh=None, line_color=shade(brew, 3.0), lw=0.6)


def _alc_vial(draw, x, y, col, k=1.0, cap=True):
    """A corked vial standing in a loop of the bandolier, its foot on (x, y)."""
    cel(draw, RRect(x - 1.25 * k, y - 4.4 * k, x + 1.25 * k, y, 1.0 * k), col, sh=(0.5, 0.0), lw=0.65,
        regions=[(RRect(x - 2, y - 4.4 * k, x + 2, y - 3.0 * k, 0.1), lit(col, 1.0))])
    Ell(x - 0.45 * k, y - 2.2 * k, 0.4 * k, 0.75 * k).draw(draw, fill=(255, 255, 255))
    if cap:
        cel(draw, RRect(x - 1.0 * k, y - 5.8 * k, x + 1.0 * k, y - 4.2 * k, 0.4), ALC_BRASS, sh=None, lw=0.55)


def _alc_coat(r, draw, under=False):
    """The coat to the shins. Head-on two fronts open over the shirt, a brass edge down each; from
    behind its back, a vent up its skirt and the sigil between the shoulders; in profile its front
    and its skirt swinging behind. `under`: head-on, the lining seen between the fronts' skirts."""
    cx, d, sw = r.cx, r.d, r.wind * 0.8
    top, hem = r.sh_y - 2.4, r.base_y - 6.4
    if d:
        ln = r.lean * 0.8
        shape = Poly([(cx - d * 3.6 + ln, top), (cx + d * 2.4 + ln, top), (cx + d * 4.4 + ln, top + 1.8), (cx + d * 4.6, r.waist_y + 1.0),
                      (cx + d * 5.4, hem - 0.4), (cx + d * 3.2, hem + 0.6), (cx - d * 2.0, hem - 0.2), (cx - d * (6.8 + sw), hem + 0.8 - abs(sw) * 0.4),
                      (cx - d * (5.6 + sw * 0.6), r.hip_y), (cx - d * 4.8 + ln, top + 1.6)])
        cel(draw, shape, ALC_COAT, sh=(1.0, 0.8), regions=[
            (Poly([(cx + d * 3.4, r.waist_y + 1.6), (cx + d * 9, r.waist_y + 1.6), (cx + d * 9, hem + 2), (cx + d * 4.0, hem + 2)]),
             ALC_LINING)])
        stroke(draw, [(cx + d * 3.0 + ln, top + 0.4), (cx + d * 4.2, r.waist_y + 0.8), (cx + d * 4.9, hem - 0.6)], 1.1, ALC_BRASS)
        return shape
    w = r.sh_w
    if r.back:
        shape = Poly([(cx - w + 1.6, top), (cx + w - 1.6, top), (cx + w + 0.2, r.sh_y + 0.8), (cx + r.hip_w + 0.6, r.hip_y),
                      (cx + r.hip_w + 2.6 + sw, hem), (cx + sw * 0.6, hem - 1.2), (cx - r.hip_w - 2.6 + sw, hem),
                      (cx - r.hip_w - 0.6, r.hip_y), (cx - w - 0.2, r.sh_y + 0.8)])
        cel(draw, shape, ALC_COAT, sh=(1.4, 0.6))
        stroke(draw, [(cx, r.hip_y - 1.0), (cx + sw * 0.6, hem - 1.6)], 0.8, ALC_LINING)
        # the sigil of the art: a circle in a triangle, point up, in brass
        sx, sy = cx, r.waist_y - 1.6
        stroke(draw, [(sx, sy - 3.6), (sx + 3.6, sy + 2.4), (sx - 3.6, sy + 2.4), (sx, sy - 3.6)], 1.1, ALC_BRASS)
        Ell(sx, sy + 0.6, 1.5, 1.5).draw(draw, fill=None, outline=ALC_BRASS, width=0.9)
        return shape
    if under:
        cel(draw, Poly([(cx - 4.0, r.hip_y - 1.0), (cx + 4.0, r.hip_y - 1.0), (cx + 4.4 + sw, hem - 0.6), (cx - 4.4 + sw, hem - 0.6)]),
            ALC_LINING, sh=None)
        return None
    for s in (-1, 1):
        pts = [(cx + s * 2.2, top + 0.2), (cx + s * (w - 1.6), top), (cx + s * (w + 0.2), r.sh_y + 0.8), (cx + s * (r.hip_w + 0.4), r.hip_y),
               (cx + s * (r.hip_w + 2.8) + sw, hem), (cx + s * 3.0 + sw, hem - 0.8), (cx + s * 2.6, r.hip_y - 1.0), (cx + s * 2.9, r.waist_y)]
        cel(draw, Poly(pts), ALC_COAT, sh=(1.0, 0.6) if s < 0 else (1.6, 0.6))
        stroke(draw, [(cx + s * 2.3, top + 0.6), (cx + s * 2.9, r.waist_y), (cx + s * 2.6, r.hip_y - 1.0), (cx + s * 3.1 + sw, hem - 1.0)],
               1.1, ALC_BRASS)
    return None


def _alc_bandolier(r, draw):
    """A leather strap from one shoulder to the other hip, three corked vials in loops along it in
    front; from behind, the strap alone, crossing the coat's back the other way."""
    cx, d = r.cx, r.d
    if d:
        a, b = (cx - d * 3.2 + r.lean * 0.8, r.sh_y - 2.0), (cx + d * 4.2, r.waist_y + 0.6)
        cel(draw, Limb([a, b], [0.95, 0.95]), ALC_STRAP, sh=None, lw=0.7)
        for j, tt in enumerate((0.45, 0.8)):
            x, y = a[0] + (b[0] - a[0]) * tt, a[1] + (b[1] - a[1]) * tt
            _alc_vial(draw, x, y + 1.6, ALC_VIALS[j + 1], k=0.92)
        return
    if r.back:
        return                              # it passes under the coat's back, which carries the sigil
    a, b = (cx - 5.0, r.sh_y - 0.4), (cx + 5.6, r.waist_y + 1.0)
    cel(draw, Limb([a, b], [1.0, 1.0]), ALC_STRAP, sh=None, lw=0.7)
    for j, tt in enumerate((0.3, 0.56, 0.82)):
        x, y = a[0] + (b[0] - a[0]) * tt, a[1] + (b[1] - a[1]) * tt
        _alc_vial(draw, x, y + 1.8, ALC_VIALS[j])


def _alc_goggles(r, draw):
    """Brass goggles pushed up on her brow, the strap round the back of her head with a buckle."""
    hx, hy, rx, d = r.hx, r.head_cy, r.head_rx, r.d
    y = hy - 4.6
    strap = (70, 52, 44)
    if r.back:
        stroke(draw, [(hx - rx - 0.4, y + 0.6), (hx, y + 1.4), (hx + rx + 0.4, y + 0.6)], 1.4, strap)
        cel(draw, RRect(hx - 1.6, y - 0.2, hx + 1.6, y + 2.8, 0.4), ALC_BRASS, sh=None, lw=0.6)
        return
    if d:
        stroke(draw, [(hx - d * (rx + 0.4), y + 1.6), (hx + d * 1.6, y - 0.2)], 1.4, strap)
        lenses = ((hx + d * 4.6, 2.6),)
    else:
        stroke(draw, [(hx - rx - 0.5, y + 0.8), (hx + rx + 0.5, y + 0.8)], 1.4, strap)
        lenses = ((hx - 3.5, 3.0), (hx + 3.5, 3.0))
    for gx, gr in lenses:
        cel(draw, Ell(gx, y - 0.4, gr, gr * 0.86), ALC_BRASS, sh=(0.4, 0.4))
        cel(draw, Ell(gx, y - 0.4, gr * 0.62, gr * 0.54), ALC_LENS, sh=None, line=False,
            regions=[(Ell(gx + 0.8, y + 0.3, gr * 0.6, gr * 0.5), shade(ALC_LENS, 0.8))])
        Ell(gx - gr * 0.26, y - gr * 0.38, 0.6, 0.6).draw(draw, fill=(255, 255, 255))
    if not d:
        stroke(draw, [(hx - 0.9, y - 0.2), (hx + 0.9, y - 0.2)], 1.0, shade(ALC_BRASS, 1.2))


def _alc_tuft(r, draw):
    """The rest of her hair tied back in a short tuft, a teal band round it: behind the nape in
    profile, down from it from behind. It sways with what hangs."""
    hx, hy, rx, d = r.hx, r.head_cy, r.head_rx, r.d
    sw = r.wind * 0.9
    if d:
        pts = [(hx - d * (rx - 2.0), hy + 1.0), (hx - d * (rx + 2.6), hy + 4.4), (hx - d * (rx + 2.4 + sw * 0.6), hy + 10.6)]
        band = (hx - d * (rx + 0.6), hy + 2.6)
    elif r.back:
        pts = [(hx, hy + 5.0), (hx + 0.6 + sw * 0.4, hy + 9.0), (hx + sw * 0.9, hy + 12.6)]
        band = (hx + 0.1, hy + 7.8)
    else:
        return
    blob(draw, [Limb(pts, [2.4, 3.2, 0.7]), Ell(pts[2][0] - (d or 1) * 0.8, pts[2][1] - 1.4, 1.6, 2.0)], ALC_HAIR, sh=(0.8, 0.8))
    cel(draw, Ell(band[0], band[1], 2.4 if not d else 1.6, 1.4 if not d else 2.2), ALC_COAT, sh=None, lw=0.6)


def _alc_arm(r, draw, side, at, stretch=1.4):
    """An arm with its hand at `at`: the coat's sleeve to the elbow, then the long leather glove,
    its cuff flared. Returns where the hand is (drawn after what it holds, by _alc_hand)."""
    s, e, w, h = arm_to(r, side, at[0], at[1], stretch)
    near = r.near(side)
    sleeve = ALC_COAT if near else shade(ALC_COAT, 0.6)
    glove = ALC_GLOVE if near else shade(ALC_GLOVE, 0.6)
    aw = 2.2
    mid = (e[0] + (w[0] - e[0]) * 0.25, e[1] + (w[1] - e[1]) * 0.25)
    cel(draw, Limb([s, e, mid], [aw, aw * 0.92, aw * 0.9]), sleeve, sh=(0.8, 0.4))
    cuff = (e[0] + (w[0] - e[0]) * 0.32, e[1] + (w[1] - e[1]) * 0.32)
    cel(draw, Limb([cuff, w], [aw * 0.98, aw * 0.8]), glove, sh=(0.6, 0.3))
    cel(draw, Ell(cuff[0], cuff[1], aw * 1.12, aw * 0.9), lit(glove, 0.6), sh=None, lw=0.6)
    return h


def _alc_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.3, 2.2), ALC_GLOVE if r.near(side) else shade(ALC_GLOVE, 0.6), sh=(0.6, 0.6))


def draw_alchemist(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, main=0)            # she places her own arms
    p, d, cx, sy, b = r.pose, r.d, r.cx, r.sh_y, r.breath
    hs = _hold_side(r)                                   # the flask's hand: the near one in profile
    os_ = -hs
    t = p.t
    walk = frame if p.walking else None

    # --- where the flask hand and the other are, and the flask, by pose ---
    flask, lean, flown = None, 0.0, None
    if d:
        if p.ready:
            palm, other = (cx - d * 8.4, sy - 2.8), (cx + d * 8.6, sy + 1.8)
            flask, lean = (cx - d * 9.6, sy - 3.6), -d * 34
        elif p.strike:
            palm, other = (cx + d * 8.4, sy + 6.8), (cx - d * 6.4, sy + 6.2)
            flown = (cx + d * 20.2, sy + 1.4, -d * 35, 0.8)
        else:
            palm, other = (cx + d * 9.4, sy + 8.0 - b * 0.6), None
            flask, lean = (palm[0] + d * 0.6, palm[1] - 0.6), d * 30
    elif p.ready:
        if r.back:
            palm, other = (cx + hs * (r.sh_w + 5.2), r.hip_y - 3.0), (cx + os_ * (r.sh_w + 4.4), sy + 2.6)
            flask, lean = (palm[0] + hs * 0.6, palm[1] - 0.6), hs * 30
        else:
            palm, other = (cx + hs * (r.sh_w + 6.6), sy - 6.0), (cx + os_ * (r.sh_w + 4.4), sy + 3.4)
            flask, lean = (palm[0] + hs * 0.6, palm[1] - 0.6), hs * 24
    elif p.strike and r.back:
        palm, other = (cx + hs * (r.sh_w + 4.0), sy - 3.6), (cx + os_ * (r.sh_w + 3.6), sy + 5.4)
        flown = (r.hx + hs * (r.head_rx + 3.6), sy - 14.0, hs * 30, 0.62)
    elif p.strike:
        palm, other = (cx + hs * 6.0, sy + 8.6), (cx + os_ * (r.sh_w + 4.8), sy + 1.2)
        flown = (cx + hs * 16.8, sy - 0.2, hs * 40, 1.0)
    else:
        palm, other = (cx + hs * (r.sh_w + 3.8), sy + 3.6 - b * 0.6), None
        flask, lean = (palm[0] + hs * 0.6, palm[1] - 0.6), hs * 9
    if other is None:
        if p.walking:
            other = hand_at(r, os_)
        elif d:
            other = (cx - d * 2.6, r.waist_y + 0.6)
        else:
            other = (cx + os_ * (r.sh_w + 2.2), r.waist_y + 0.4 - b * 0.3)      # a hand on her hip

    def held():
        if flask is None:
            return
        fx, fy = flask
        glow(draw, fx, fy - 4.4, 6.4 + (t * 0.9 if p.idle else 0.0), ALC_BREW[1], strength=0.55 + (0.12 * t if p.idle else 0.0))
        _alc_flask(draw, fx, fy, lean, t if p.idle else 0, hs if not d else d, rad=4.2 if d else 4.5, walk=walk)

    def thrown():
        if flown is None:
            return
        fx, fy, spin, k = flown
        # tumbling, in its own green light, three strokes of its speed behind it toward her hand
        # and a gap between (a tail of brew joined to it was a green gourd), a drop flung off it
        ang = math.atan2(palm[1] - fy, palm[0] - fx)
        ux, uy = math.cos(ang), math.sin(ang)
        glow(draw, fx, fy, 6.6 * k, ALC_BREW[1], strength=0.6)
        for (off, ln) in ((-1.7, 2.6), (1.7, 3.2)):
            x0, y0 = fx + ux * 5.0 * k - uy * off * k, fy + uy * 5.0 * k + ux * off * k
            pts = [(x0, y0), (x0 + ux * ln * k, y0 + uy * ln * k)]
            stroke(draw, pts, 1.8, ALC_BREW_RIM)
            stroke(draw, pts, 0.95, ALC_BREW[2])
        _alc_flask(draw, fx, fy + 4.0 * k, spin, 0, 1, rad=4.0, cork=True, k=k)
        for (u, v, rr) in ((-1.6, -5.6, 1.1), (2.8, -4.2, 0.8)):
            cel(draw, Ell(fx + u * k - ux * 1.0, fy + v * k, rr, rr * 1.2), ALC_BREW[1], sh=None, line_color=ALC_BREW_RIM, lw=0.6)

    def face():
        head_skull(r, draw, SKIN, ears=not d)
        if not r.back:
            head_face(r, draw, SKIN, iris=(70, 150, 80), mood="sharp" if p.acting else "bright",
                      mouth="open" if p.strike else ("smirk" if p.ready else "grin"), brows=True, brow_color=shade(ALC_HAIR, 0.9))
        rig_hair(r, draw, ALC_HAIR, "wild", hat=True, skin=SKIN)
        _alc_goggles(r, draw)

    # --- behind the body ---
    if not r.back:
        _alc_tuft(r, draw)
    if d:
        _alc_arm(r, draw, os_, other)
        _alc_hand(r, draw, os_, other)
    elif r.back:
        if flown is not None:
            thrown()                        # flown on up the screen, beyond her
    else:
        _alc_coat(r, draw, under=True)
    rig_legs(r, draw, ALC_TROUSERS, ALC_BOOT)
    rig_torso(r, draw, ALC_SHIRT)
    if r.front:
        # the shirt's collar and a brass button or two between the coat's fronts
        for k in range(2):
            Ell(cx, sy + 2.2 + k * 3.0, 0.7, 0.7).draw(draw, fill=ALC_BRASS)
    _alc_coat(r, draw)
    rig_belt(r, draw, ALC_STRAP, buckle=ALC_BRASS)
    _alc_bandolier(r, draw)
    if not d:
        h = _alc_arm(r, draw, os_, other)
        _alc_hand(r, draw, os_, h)
    _alc_arm(r, draw, hs, palm)
    if r.back:
        _alc_tuft(r, draw)
    face()
    # --- in her hand, and in the air ---
    if not r.back:
        thrown()
    held()
    _alc_hand(r, draw, hs, palm)


# ===================================================================
# PUPPETEER (103) -- a doll-like face, a control bar raised, a marionette that fights
#
# A string master in a fantasy MMO's dress for one: a violet coat hemmed in
# gold, a stage-curtain capelet of deep red with a gold fringe over her
# shoulders (a tassel at its back), a red bow at her collar, twin tails tied
# in red ribbons, and a doll's face of her own. She fights through her puppet,
# which is her silhouette: a wooden soldier as tall as her body (a black shako
# with a red pompom, a blue tunic, jointed limbs, a little sabre), hanging on
# violet strings of light (the game's strings, 0xB880FF) from the control bar
# she holds up beside her head.
# Standing, the puppet dangles and kicks, a leg at a time, its head lolling,
# and a violet light plays at her free hand's fingers. To attack she jerks
# the bar up, hoisting the puppet into a crouch under it ("ready"), then
# throws it down and out: the puppet lunges on taut strings, its sabre thrust
# out with a violet flash ("strike": ahead of her in profile, at us big and
# low beside her, from behind flung away up past her head).
# ===================================================================

PUP_COAT = (106, 60, 150)
PUP_SKIN = (250, 238, 238)
PUP_HAIR = (70, 50, 96)
PUP_RIBBON = (230, 60, 90)
PUP_DOLL = (214, 170, 116)
PUP_STRING = (246, 242, 232)
PUP_GLOVE = (250, 250, 252)
PUP_CURTAIN = (176, 34, 62)         # the capelet: a theatre's curtain
PUP_GOLD = (246, 204, 98)
PUP_LIGHT = (184, 128, 255)         # the game's strings
PUP_LIGHT_CORE = (238, 222, 255)
PUP_WOOD = (204, 152, 96)           # the puppet's limbs: a step deeper than the old doll, so it holds on sand
PUP_TUNIC = (64, 100, 206)
PUP_SHAKO = (38, 34, 46)
PUP_BAR = (150, 96, 56)


def _pup_bow(draw, x, y, k=1.0):
    """A red ribbon bow on (x, y): two loops and a knot."""
    for s in (-1, 1):
        cel(draw, Poly([(x, y), (x + s * 3.3 * k, y - 2.0 * k), (x + s * 3.3 * k, y + 2.0 * k)]), PUP_RIBBON, sh=None, lw=0.6)
    cel(draw, Ell(x, y, 1.05 * k, 1.05 * k), lit(PUP_RIBBON, 0.8), sh=None, lw=0.5)


def _pup_string(draw, a, b):
    """One string of the puppet's: a thread of violet light, its pale core, from a to b."""
    layer = draw.sub()
    stroke(layer, [a, b], 1.25, PUP_LIGHT + (170,))
    draw.merge(layer)
    stroke(draw, [a, b], 0.45, PUP_LIGHT_CORE)


def _pup_bar(draw, a, b, cross=None):
    """The control bar from a to b, gold caps on its ends, and its short cross piece at `cross`."""
    cel(draw, Limb([a, b], [0.95, 0.95], cap0=True), PUP_BAR, sh=None, lw=0.7)
    if cross is not None:
        (c0, c1) = cross
        cel(draw, Limb([c0, c1], [0.85, 0.85], cap0=True), PUP_BAR, sh=None, lw=0.7)
    for (x, y) in (a, b):
        cel(draw, Ell(x, y, 1.2, 1.2), PUP_GOLD, sh=None, lw=0.6)


def _pup_doll(draw, x, y, k=1.0, f=0, back=False, kick=(0.0, 0.0), hands=None, tilt=0.0, sabre=90.0, lean=0.0):
    """The marionette, its neck at (x, y), `k` its size: a wooden soldier in a blue tunic and a
    black shako. `f` is its facing (0 at us or away, +-1 in profile), `back` seen from behind.
    `kick` lifts each knee (0 to 1; in profile the near leg first); `hands` are where its two hands
    are (where the strings lift them), the sabre in the second, pointing along `sabre`; `tilt`
    lolls its head (units across); `lean` leans its body (units, its hips back). Returns the
    points its strings are tied to: the top of its hat and its two hands."""
    def P(u, v):
        return (x + u * k, y + v * k)

    hip = P(-lean * 0.5, 7.2)
    sides = (-1, 1) if not f else (-f, f)
    wood = PUP_WOOD
    # legs: thigh, a ball of a knee, shin, a black boot
    for i, s in enumerate(sides):
        kk = kick[i]
        near = not f or s == f
        col = wood if near else shade(wood, 0.6)
        hx0, hy0 = hip[0] + (s * 1.4 * k if not f else 0.4 * s * k), hip[1]
        if f:
            knee = (hx0 + f * (1.2 + kk * 3.6) * k, hy0 + (3.6 - kk * 2.2) * k)
            foot = (knee[0] + f * (-0.4 - kk * 0.8) * k, knee[1] + (3.6 - kk * 0.6) * k)
        else:
            knee = (hx0 + s * (0.4 + kk * 1.6) * k, hy0 + (3.6 - kk * 2.6) * k)
            foot = (knee[0] + s * (0.2 - kk * 0.6) * k, knee[1] + (3.8 - kk * 1.4) * k)
        cel(draw, Limb([(hx0, hy0), knee], [1.05 * k, 0.95 * k]), col, sh=None, lw=0.6)
        cel(draw, Limb([knee, foot], [0.95 * k, 0.9 * k]), col, sh=None, lw=0.6)
        cel(draw, Ell(knee[0], knee[1], 1.15 * k, 1.15 * k), lit(col, 0.5), sh=None, lw=0.5)
        bx = foot[0] + (f * 0.7 * k if f else 0)
        cel(draw, Ell(bx, foot[1] + 0.4 * k, (1.7 if f else 1.4) * k, 1.1 * k), PUP_SHAKO if near else shade(PUP_SHAKO, 0.5),
            sh=None, lw=0.6)
    # the tunic, a white crossbelt, gold buttons
    ln = lean * k
    if f:
        tunic = Poly([P(-2.0, -0.4), P(2.0, -0.4), (hip[0] + f * 2.4 * k + ln * 0.2, hip[1] + 0.6 * k), (hip[0] - f * 2.6 * k, hip[1] + 0.6 * k)])
    else:
        tunic = Poly([P(-3.0, -0.4), P(3.0, -0.4), P(3.5 - lean * 0.5, 7.6), P(-3.5 - lean * 0.5, 7.6)])
    cel(draw, tunic, PUP_TUNIC, sh=(0.6, 0.4), lw=0.7)
    if not back:
        if f:
            Ell(x + f * 1.4 * k, y + 2.6 * k, 0.55 * k, 0.55 * k).draw(draw, fill=PUP_GOLD)
        else:
            stroke(draw, [P(-2.6, 0.2), P(2.4, 6.8)], 0.9 * k, (246, 244, 236))
            for v in (1.8, 4.4):
                Ell(x - 0.9 * k, y + v * k, 0.55 * k, 0.55 * k).draw(draw, fill=PUP_GOLD)
    cel(draw, RRect(hip[0] - 3.4 * k, hip[1] - 0.6 * k, hip[0] + 3.4 * k, hip[1] + 0.8 * k, 0.4), PUP_SHAKO, sh=None, lw=0.5)
    # arms, each from its shoulder to where its string holds its hand, an elbow between
    sh_pts = (P(-3.0, 0.6), P(3.0, 0.6)) if not f else (P(-f * 0.6, 0.8), P(f * 0.6, 0.8))
    if hands is None:
        hands = (P(-4.6, 6.0), P(4.6, 6.0))
    for i, (s0, h) in enumerate(zip(sh_pts, hands)):
        near = not f or i == 1
        col = wood if near else shade(wood, 0.6)
        mx, my = (s0[0] + h[0]) / 2.0, (s0[1] + h[1]) / 2.0 + 0.8 * k
        cel(draw, Limb([s0, (mx, my), h], [1.0 * k, 0.9 * k, 0.85 * k]), col, sh=None, lw=0.6)
        cel(draw, Ell(mx, my, 0.95 * k, 0.95 * k), lit(col, 0.5), sh=None, lw=0.5)
        cel(draw, Ell(s0[0], s0[1], 1.4 * k, 1.3 * k), PUP_TUNIC if near else shade(PUP_TUNIC, 0.6), sh=None, lw=0.5)
    # the sabre in its second hand
    hx_, hy_ = hands[1]
    blade(draw, hx_, hy_, sabre, length=6.4 * k, width=0.95 * k, color=(226, 230, 242), hilt=PUP_GOLD, grip=PUP_SHAKO, guard=1.3 * k,
          k=1.0, pommel=False)
    for h in hands:
        cel(draw, Ell(h[0], h[1], 1.15 * k, 1.15 * k), wood, sh=None, lw=0.5)
    # the head: a wooden ball, painted eyes and cheeks; the shako over it
    hcx, hcy = x + tilt * k, y - 3.4 * k
    cel(draw, Ell(hcx, hcy, 3.0 * k, 3.0 * k), wood, sh=(0.6, 0.5), lw=0.7)
    if not back:
        ex = (-1.15, 1.15) if not f else (f * 1.4,)
        for u in ex:
            Ell(hcx + u * k, hcy + 0.3 * k, 0.5 * k, 0.62 * k).draw(draw, fill=VOID)
        for u in ((-1.9, 1.9) if not f else (f * 0.6,)):
            Ell(hcx + u * k, hcy + 1.5 * k, 0.75 * k, 0.5 * k).draw(draw, fill=(240, 120, 120))
    top = hcy - 2.2 * k
    hat = Poly([(hcx - 2.7 * k, hcy - 1.6 * k), (hcx + 2.7 * k, hcy - 1.6 * k), (hcx + 2.3 * k, top - 3.6 * k), (hcx - 2.3 * k, top - 3.6 * k)])
    cel(draw, hat, PUP_SHAKO, sh=(0.6, 0.0), lw=0.7)
    stroke(draw, [(hcx - 2.7 * k, hcy - 1.7 * k), (hcx + 2.7 * k, hcy - 1.7 * k)], 0.9 * k, PUP_GOLD)
    if not back:
        gx = hcx + (f * 1.4 * k if f else 0.0)
        cel(draw, Ell(gx, top - 1.8 * k, 1.0 * k, 1.2 * k), PUP_GOLD, sh=None, lw=0.5)
    pom = (hcx, top - 4.2 * k)
    cel(draw, Ell(pom[0], pom[1], 1.2 * k, 1.0 * k), PUP_RIBBON, sh=None, lw=0.6)
    return pom, hands[0], hands[1]


def _pup_capelet(r, draw):
    """The stage-curtain capelet over her shoulders: deep red, a gold fringe along its scalloped
    hem, a gold tassel hanging at its back."""
    cx, d, sy = r.cx, r.d, r.sh_y
    sw = r.wind * 0.6
    if d:
        top = (cx - d * 3.2 + r.lean * 0.8, sy - 2.6)
        pts = [top, (cx + d * 2.4 + r.lean * 0.8, sy - 2.4), (cx + d * 3.6, sy + 2.6), (cx + d * 1.2, sy + 3.6), (cx - d * 1.6, sy + 4.4),
               (cx - d * (4.8 + sw), sy + 5.4), (cx - d * (5.4 + sw * 0.5), sy + 1.0)]
        cel(draw, Poly(pts), PUP_CURTAIN, sh=(0.6, 0.5))
        stroke(draw, [(cx + d * 3.4, sy + 2.6), (cx + d * 1.2, sy + 3.6), (cx - d * 1.6, sy + 4.4), (cx - d * (4.8 + sw), sy + 5.4)], 1.2, PUP_GOLD)
        return
    w = r.sh_w + 1.8
    hem = sy + 5.2
    pts = [(cx - 3.0, sy - 2.6), (cx + 3.0, sy - 2.6), (cx + w, sy + 0.6), (cx + w + 0.6 + sw, hem - 1.0)]
    scal = []
    n = 5
    for i in range(n + 1):
        u = 1.0 - 2.0 * i / n
        scal.append((cx + u * (w + 0.6) + sw * (abs(u)), hem + (1.0 if i % 2 else -0.2)))
    pts += scal[1:-1] + [(cx - w - 0.6 + sw, hem - 1.0), (cx - w, sy + 0.6)]
    cel(draw, Poly(pts), PUP_CURTAIN, sh=(0.8, 0.5))
    stroke(draw, [(cx + w + 0.6 + sw, hem - 1.0)] + scal[1:-1] + [(cx - w - 0.6 + sw, hem - 1.0)], 1.2, PUP_GOLD)
    if r.back:
        tx, ty = cx + sw, hem + 0.6
        cel(draw, Ell(tx, ty, 1.3, 1.3), PUP_GOLD, sh=None, lw=0.6)
        cel(draw, Poly([(tx - 1.0, ty + 0.8), (tx + 1.0, ty + 0.8), (tx + 1.5 + sw * 0.4, ty + 4.4), (tx - 1.5 + sw * 0.4, ty + 4.4)]),
            PUP_GOLD, sh=(0.4, 0.0), lw=0.6)


def _pup_tail(r, draw):
    """Her twin tail in profile: the kit's hangs inside the bob's own outline, so this one stands
    out behind the head and falls, swaying with what hangs."""
    hx, hy, rx, d = r.hx, r.head_cy, r.head_rx, r.d
    sw = r.wind * 1.1
    cel(draw, Limb([(hx - d * (rx + 0.4), hy - 4.4), (hx - d * (rx + 6.6), hy + 2.2), (hx - d * (rx + 5.0 - sw), hy + 13.0)], [2.4, 3.1, 0.6]),
        PUP_HAIR, sh=(0.9, 0.9))


def draw_puppeteer(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.94, main=0)        # she places her own arms
    p, d, cx, sy, b = r.pose, r.d, r.cx, r.sh_y, r.breath
    hs = _hold_side(r)                                           # the bar's hand: the near one in profile
    os_ = -hs
    t = p.t
    walk = p.kind == "walk"
    ph = r.ph if walk else 0.0
    s = d if d else hs                                           # the side the puppet is on

    # --- the bar hand, the free hand, and the puppet, by pose ---
    # (`doll`: its neck, its size, its knees, where its hands are from its neck, its sabre's angle,
    # its head's loll, its lean; `burst`: the flash at its sabre's point)
    flash = None
    if d:
        if p.ready:
            # the bar jerked back, its far end tipped up: the puppet crouched in the air under it, sabre back
            bar_h, free = (cx + d * 13.0, sy - 4.8), (cx + d * 2.6, sy + 4.6)
            tip = (6.2, -2.2)
            doll = ((cx + d * 16.2, sy + 3.6), 0.84, (1.0, 0.85), ((d * 2.2, -1.2), (-d * 1.6, -3.4)), -90 - d * 50, 0.0, -0.8)
        elif p.strike:
            bar_h, free = (cx + d * 12.6, sy - 2.6), (cx - d * 5.4, sy + 5.0)
            tip = (6.6, 1.6)
            doll = ((cx + d * 16.2, sy + 4.6), 0.82, (0.1, 0.9), ((-d * 2.8, -2.6), (d * 3.8, 1.0)), -4 if d > 0 else 184, 0.0, 2.2)
            flash = (cx + d * 21.0, sy + 6.2)
        else:
            bar_h, free = (cx + d * 14.4, sy - 3.8 - b * 0.4), None
            tip = (6.2, 0.0)
            kick = (0.0, (0.0, 0.5, 1.0)[t]) if p.idle else ((max(0.0, ph) * 0.8, max(0.0, -ph) * 0.8))
            doll = ((cx + d * 17.0 + ph * 0.5, sy + 6.0 - b * 0.4), 0.84, kick, ((-d * 3.0, -1.6), (d * 3.4, -1.0)), 90 - d * 40,
                    (0.0, 0.3, 0.6)[t] * d if p.idle else 0.0, 0.0)
    elif p.ready:
        bar_h, free = (cx + hs * 13.6, sy - 12.4), (cx + os_ * (r.sh_w + 3.4), sy + 0.4)
        tip = (8.6, -1.4)
        doll = ((cx + hs * 16.0, sy - 2.6), 0.9, (0.9, 0.9), ((-hs * 4.0, -1.6), (hs * 4.2, -3.0)), -90 + hs * 40, 0.0, 0.0)
    elif p.strike and r.back:
        bar_h, free = (cx + hs * 12.4, sy - 3.6), (cx + os_ * (r.sh_w + 4.6), sy + 4.6)
        tip = (7.4, -4.6)
        doll = ((cx + hs * 16.4, sy - 7.6), 0.7, (0.2, 0.9), ((-hs * 4.0, -2.0), (hs * 3.6, -4.4)), -90 + hs * 30, 0.0, 0.0)
        flash = (cx + hs * 19.4, sy - 15.0)
    elif p.strike:
        bar_h, free = (cx + hs * 11.0, sy - 4.6), (cx + os_ * (r.sh_w + 5.4), sy + 4.4)
        tip = (8.0, 3.0)
        doll = ((cx + hs * 13.4, sy + 3.0), 1.16, (1.0, 0.6), ((hs * 5.4, -3.4), (-hs * 0.6, 4.6)), 90 + hs * 55, 0.0, 0.0)
        flash = (cx + hs * 11.4, sy + 12.6)
    else:
        bar_h, free = (cx + hs * 13.0, sy - 8.4 - b * 0.5), None
        tip = (9.0, 0.0)
        kick = ((0.0, 0.5, 1.0)[t], 0.0) if p.idle else ((max(0.0, ph) * 0.8, max(0.0, -ph) * 0.8))
        doll = ((cx + hs * 15.8 + ph * 0.8, sy + 2.6 - b * 0.4), 0.94, kick, ((-hs * 4.6, -1.4), (hs * 4.6, -0.6)), 90 - hs * 30,
                (0.0, -0.3, -0.6)[t] * hs if p.idle else ph * 0.3, 0.0)
    if free is None:
        if p.walking:
            free = hand_at(r, os_)
        elif d:
            free = (cx + d * 2.0, r.waist_y + 1.0)
        else:
            free = (cx + os_ * (r.sh_w + 2.6), r.waist_y - 0.6 - b * 0.4)
    # the bar: from just behind her fist out over the puppet, its far end tipping with the idle
    tilt = (0.0, 0.5, 1.0)[t] if p.idle else (ph * 0.8 if walk else 0.0)
    ba = (bar_h[0] - s * 2.2, bar_h[1] - 0.4)
    bb = (bar_h[0] + s * tip[0], bar_h[1] - 0.4 + tip[1] + tilt)
    neck, dk, kick, hand_off, sabre, loll, lean = doll

    def puppet():
        hands = [(neck[0] + u * dk, neck[1] + v * dk) for (u, v) in hand_off]
        pom, h0, h1 = _pup_doll(draw, neck[0], neck[1], dk, f=d, back=r.back, kick=kick, hands=hands, tilt=loll, sabre=sabre,
                                lean=lean)
        mid = ((ba[0] + bb[0]) / 2.0, (ba[1] + bb[1]) / 2.0)
        for (a, z) in ((ba, h0), (bb, h1), (mid, pom)):
            _pup_string(draw, a, z)
        if flash is not None:
            burst(draw, flash[0], flash[1], 3.4 if not r.back else 2.8, PUP_LIGHT, points=6, rot=15, rim=(96, 44, 170), fat=1.3)

    def bar():
        _pup_bar(draw, ba, bb, cross=((bar_h[0] + s * 2.6, bar_h[1] - 2.0), (bar_h[0] + s * 3.4, bar_h[1] + 1.4)))
        rig_hand_at(r, draw, hs, bar_h, PUP_GLOVE)

    def free_hand():
        h = rig_arm_to(r, draw, os_, free[0], free[1], PUP_COAT, PUP_GLOVE, stretch=1.5)
        if p.idle or (p.ready and not d):
            glow(draw, h[0], h[1] - 1.2, 3.2 + (t * 0.7 if p.idle else 1.4), PUP_LIGHT, strength=0.8)
            if not d:
                sparkle(draw, h[0] + os_ * 0.6, h[1] - 2.6 - (t * 0.4 if p.idle else 0.8), 1.4 + (0.3 * t if p.idle else 0.6),
                        PUP_LIGHT_CORE)

    def head():
        rig_head(r, draw, PUP_SKIN, hair=PUP_HAIR, style=style, eye_color=(170, 70, 170),
                 expression="open" if p.strike else ("smirk" if p.ready else "smile"), blush=False,
                 mood="sharp" if p.acting else "bright")
        hx, hy, rx = r.hx, r.head_cy, r.head_rx
        if not r.back:
            e1, e2, ey, mx, my = face_anchor(r)
            for ex in ((e1, e2) if not d else (e1,)):
                cel(draw, Ell(ex + (1 if ex > r.hx else -1) * 2.4, ey + 3.6, 1.5, 1.5), (255, 170, 190), sh=None, line=False)
        if d:
            _pup_bow(draw, hx - d * (rx + 3.0), hy - 2.6, 0.9)
        else:
            for k in (-1, 1):
                _pup_bow(draw, hx + k * (rx + 1.3), hy - 3.6, 0.9)

    style = HAIR_STYLES["bob"] if d else dict(HAIR_STYLES["bob"], extra="twin")
    rig_hair(r, draw, PUP_HAIR, style, layer="back")
    flung_beyond = r.back and p.strike
    if flung_beyond:
        puppet()
    if d:
        _pup_tail(r, draw)
        free_hand()
    rig_legs(r, draw, (60, 50, 76), (40, 34, 50))
    hem = r.hip_y + 4.6
    robe = rig_robe(r, draw, PUP_COAT, flare=3.0, hem=hem, split=True)
    # the hem's gold band, wide enough to be gold (the kit's 1.6 is all ink)
    clipped(draw, robe, lambda l: RRect(cx - 20.0, hem - 2.5, cx + 20.0, hem + 1.0, 0.1).draw(l, fill=PUP_GOLD))
    clipped(draw, robe, lambda l: stroke(l, [(cx - 20.0, hem - 2.5), (cx + 20.0, hem - 2.5)], 0.5, ink(PUP_GOLD)))
    robe.draw(draw, fill=None, outline=ink(PUP_COAT), width=1.0)
    if not r.back:
        for k in range(2):
            cel(draw, Ell(cx + d * 1.8, sy + 5.4 + k * 2.6, 0.95, 0.95), PUP_GOLD, sh=None, lw=0.5)
    rig_belt(r, draw, shade(PUP_COAT, 1.6), buckle=PUP_GOLD)
    if not d:
        free_hand()
    rig_arm_to(r, draw, hs, bar_h[0], bar_h[1], PUP_COAT, PUP_GLOVE, hand=False, stretch=1.7)
    _pup_capelet(r, draw)
    if not r.back:
        _pup_bow(draw, cx + d * 1.6, sy - 1.4, 1.1)
    head()
    if not flung_beyond:
        puppet()
    bar()


# ===================================================================
# GAMBLER (104) -- a top hat with a card in the band, a fine tailcoat, a card and a die
#
# A card sharp in a fantasy MMO's dress for one: a black tailcoat edged in
# pale gold, its tails lined in red silk, a red waistcoat with gold buttons
# and a watch chain, a white collar and a black tie, a top hat with a red band
# and a card tucked in it, and between the shoulders of his coat a red
# diamond in gold. In one gloved hand the card he will throw (the game's red
# card, and its gold wild card), in the other a die.
# Standing, he tosses the die and catches it (it turns as it rises) and the
# card catches the light. Not the Jester's overhand flick from the ear: he
# throws backhand, like a man skimming a card across a table. He draws the
# card across his chest to the far shoulder, a gold light on it ("ready"),
# and sweeps his arm out flat to his own side, the card spinning away in a
# flat ring of gold ("strike": ahead of him in profile, at us big and low to
# his side, from behind away past his hat).
# ===================================================================

GAM_SUIT = (46, 42, 56)
GAM_RED = (200, 36, 52)
GAM_HAIR = (240, 214, 150)
GAM_TROUSERS = (96, 90, 116)        # a step lighter than the tailcoat, so the coat and its tails read against them
GAM_CARD = (252, 252, 252)
GAM_GLOVE = (250, 250, 252)
GAM_GOLD = (246, 206, 104)          # the pale gold that edges the coat
GAM_WHOOSH = (255, 214, 104)        # the card's flat arc, the wild card's gold
GAM_WHOOSH_RIM = (170, 96, 18)


def _gam_card(draw, x, y, ang, face=True, red=True, w=4.8, h=6.8, corner=0):
    """One playing card standing on (x, y) along ang: its face with one pip, or its red back. With
    `corner` (-1 or +1) the pip is small and up in that corner, the one that still shows when the
    next card of a fan lies over this one."""
    card = Poly(xform([(0.6, -w / 2.0), (0.6 + h, -w / 2.0), (0.6 + h, w / 2.0), (0.6, w / 2.0)], x, y, ang))
    cel(draw, card, GAM_CARD, sh=None, lw=0.6)
    if not face:
        Poly(xform([(1.5, -w / 2.0 + 0.9), (h - 0.3, -w / 2.0 + 0.9), (h - 0.3, w / 2.0 - 0.9), (1.5, w / 2.0 - 0.9)], x, y, ang)).draw(
            draw, fill=GAM_RED)
        return
    px, py = xform([(0.6 + h * 0.7, corner * w * 0.2) if corner else (0.6 + h * 0.52, 0.0)], x, y, ang)[0]
    k = 1.0 if corner else 1.45
    if red:
        Poly([(px, py - k * 1.15), (px + k * 0.85, py), (px, py + k * 1.15), (px - k * 0.85, py)]).draw(draw, fill=GAM_RED)
    else:
        Ell(px, py, k * 0.85, k * 0.9).draw(draw, fill=VOID)


def _gam_card_at(draw, cx, cy, ang, k=1.0, face=False):
    """A card by its middle, the long way along `ang`: the one in flight."""
    h = 6.8 * k
    a = math.radians(ang)
    _gam_card(draw, cx - math.cos(a) * (0.6 + h / 2.0), cy - math.sin(a) * (0.6 + h / 2.0), ang, face=face, w=4.8 * k, h=h)


def _gam_die(draw, x, y, rot, s=3.4):
    """A die seen corner-on, tumbling: three faces in three pale tones (the tones are what make it
    a cube at game size), a red pip on top, two dark ones on one side and three on the other (one
    on each side made it a little skull)."""
    def p(u, v):
        return rot_pts([(x + u * s, y + v * s)], x, y, rot)[0]

    t, ur, lr, b, ll, ul, c = p(0, -1), p(0.87, -0.5), p(0.87, 0.5), p(0, 1), p(-0.87, 0.5), p(-0.87, -0.5), (x, y)
    cel(draw, Poly([t, ur, lr, b, ll, ul]), (255, 255, 255), sh=None, lw=0.7, line_color=(96, 98, 128), regions=[
        (Poly([ul, c, b, ll]), (226, 228, 242)), (Poly([c, ur, lr, b]), (190, 194, 218))])
    tx, ty = p(0, -0.5)
    Ell(tx, ty, 1.05, 0.8).draw(draw, fill=GAM_RED)
    for (u, v, k) in ((-0.6, 0.02, 0.58), (-0.27, 0.52, 0.58), (0.22, 0.6, 0.48), (0.44, 0.26, 0.48), (0.66, -0.08, 0.48)):
        qx, qy = p(u, v)
        Ell(qx, qy, k, k * 1.08).draw(draw, fill=(70, 66, 90))


def _gam_arm(r, draw, side, at, stretch=1.45):
    """A sleeve of the tailcoat to a hand at `at`, a gold-edged cuff at its wrist."""
    s, e, w, h = arm_to(r, side, at[0], at[1], stretch)
    near = r.near(side)
    col = GAM_SUIT if near else shade(GAM_SUIT, 0.6)
    cel(draw, Limb([s, e, w], [2.15, 1.95, 1.75]), col, sh=(0.8, 0.4))
    cel(draw, Ell(w[0], w[1], 2.0, 1.4), GAM_GOLD if near else shade(GAM_GOLD, 0.6), sh=None, lw=0.55)
    return h


def _gam_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.2, 2.2), GAM_GLOVE if r.near(side) else shade(GAM_GLOVE, 0.5), sh=(0.6, 0.6))


def _gam_tails(r, draw):
    """The tailcoat's two tails, swinging with what hangs, lined in red silk. Head-on they hang
    behind his legs (call it before rig_legs); from behind and in profile they lie over them
    (after rig_torso)."""
    cx, d, base = r.cx, r.d, r.base_y
    sway = r.wind * 0.9
    top = r.hip_y - 1.0
    if d:
        fl = abs(r.wind) * 1.4
        pts = [(cx - d * 4.6, top - 1.6), (cx - d * 0.4, top + 1.3), (cx - d * 3.0, base - 7.6), (cx - d * (7.4 + fl), base - 4.4 - fl * 0.8),
               (cx - d * (6.5 + fl * 0.5), base - 9.2)]
        cel(draw, Poly(pts), GAM_SUIT, sh=(0.8, 0.5), regions=[
            (Poly([(cx - d * 2.6, base - 8.6), (cx - d * 3.2, base - 7.2), (cx - d * (7.4 + fl), base - 4.4 - fl * 0.8),
                   (cx - d * (7.6 + fl), base - 6.0)]), GAM_RED)])
        return
    for s in (-1, 1):
        if r.back:
            pts = [(cx + s * 0.4, top), (cx + s * (r.hip_w + 0.4), top), (cx + s * (r.hip_w + 1.2) + sway, base - 8.0),
                   (cx + s * 4.4 + sway * 1.4, base - 4.0), (cx + s * 1.6 + sway, base - 7.4)]
            cel(draw, Poly(pts), GAM_SUIT, sh=(0.8, 0.4), regions=[
                (Poly([(cx + s * 1.2 + sway, base - 7.6), (cx + s * 1.9 + sway, base - 6.4), (cx + s * 4.4 + sway * 1.4, base - 4.0),
                       (cx + s * 2.6 + sway, base - 7.6)]), GAM_RED)])
            stroke(draw, [pts[1], pts[2]], 0.8, GAM_GOLD)
        else:
            pts = [(cx + s * 2.0, top), (cx + s * (r.hip_w + 0.4), top), (cx + s * (r.hip_w + 1.5) + sway, base - 8.0),
                   (cx + s * 4.8 + sway * 1.4, base - 4.2), (cx + s * 2.4 + sway, base - 7.0)]
            cel(draw, Poly(pts), shade(GAM_SUIT, 0.8), sh=(0.8, 0.4))


def _gam_hat(r, draw):
    """The top hat: as wide as his head and taller than his face, a red band, a card tucked in it."""
    hy, d = r.head_cy, r.d
    hcx = r.hx - d * 0.9
    by = hy - 7.6
    top = by - 13.2
    cel(draw, Ell(hcx, by, 15.4 if d else 16.0, 3.7), GAM_SUIT, sh=(0.0, 1.1))
    crown = Poly([(hcx - 9.2, by), (hcx - 10.3, top)] + arc_pts(hcx, top, 10.3, 2.4, 180, 360, 14)[1:-1] + [(hcx + 10.3, top), (hcx + 9.2, by)])
    cel(draw, crown, GAM_SUIT, sh=(1.8, 0.0), regions=[
        (RRect(hcx - 12.0, by - 3.9, hcx + 12.0, by - 0.5, 0.1), GAM_RED),
        (RRect(hcx - 12.0, by - 1.4, hcx + 12.0, by - 0.5, 0.1), shade(GAM_RED, 1.2))])
    cel(draw, Ell(hcx, top, 10.3, 2.4), lit(GAM_SUIT, 1.2), sh=None, lw=0.8)
    if not r.back:
        _gam_card(draw, hcx + (5.0 if not d else d * 4.2), by - 1.6, -90 + (d if d else 1) * 13, w=4.0, h=5.6)
    else:
        cel(draw, RRect(hcx - 1.6, by - 3.9, hcx + 1.6, by - 0.5, 0.3), GAM_GOLD, sh=None, lw=0.5)


def draw_gambler(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.98, head=0.96, main=0)     # he places his own arms
    p, d, cx, sy, b = r.pose, r.d, r.cx, r.sh_y, r.breath
    hs = _hold_side(r)                       # the card's hand: the near one in profile
    os_ = -hs
    t = p.t
    walk = p.kind == "walk"
    toss = (0.0, 1.8, 3.4)[t] if p.idle else ([2.0, 3.6, 2.0, 0.4][frame] if walk else 0.0)
    spin = (0.0, 26.0, 52.0)[t] if p.idle else ([0.0, 28.0, 0.0, -28.0][frame] if walk else 0.0)

    # --- the card hand (and the card's angle), the die hand, and what is in the air, by pose ---
    flown, behind, tossed = None, False, True
    if d:
        if p.ready:
            card_h, card_ang = (cx - d * 2.2, sy + 0.6), -90 - d * 58
            die_h, tossed = (cx - d * 6.4, sy + 6.6), False
        elif p.strike:
            card_h, card_ang = (cx + d * 9.4, sy + 1.4), None
            die_h, tossed = (cx - d * 7.0, sy + 5.0), False
            flown = (cx + d * 19.6, sy - 0.2, d * 24, 0.9)
        else:
            card_h, card_ang = (cx + d * 7.6, sy + 5.2 - b * 0.5), -90 + d * 32
            die_h = (cx - d * 7.4, sy + 4.0 - b * 0.4)
    elif p.ready:
        if r.back:
            card_h, card_ang, behind = (cx + os_ * (r.sh_w + 1.8), sy + 3.4), -90 + os_ * 70, True
        else:
            card_h, card_ang = (cx + os_ * 3.0, sy + 1.6), -90 + os_ * 58
        die_h, tossed = (cx + os_ * (r.sh_w + 4.6), sy + 7.2), False
    elif p.strike:
        card_h, card_ang = (cx + hs * (r.sh_w + 7.2), sy + 1.2), None
        die_h, tossed = (cx + os_ * (r.sh_w + 4.0), sy + 3.6), False
        if r.back:
            flown = (r.hx + hs * (r.head_rx + 3.4), sy - 11.4, -90 + hs * 40, 0.8)
        else:
            flown = (cx + hs * 16.6, sy + 9.6, hs * 30, 1.3)
    else:
        card_h, card_ang = (cx + hs * (r.sh_w + 3.4), sy + 4.6 - b * 0.5), -90 + hs * 22
        die_h = (cx + os_ * (r.sh_w + 3.2), sy + 5.4 - b * 0.4)
    if p.walking and not d:
        die_h = (die_h[0], die_h[1] - r.ph * 0.6)

    def held_card():
        if card_ang is None:
            return
        _gam_card(draw, card_h[0], card_h[1] - 0.4, card_ang, face=not r.back, red=True)
        tip = xform([(5.6, 0.0)], card_h[0], card_h[1] - 0.4, card_ang)[0]
        if p.ready:
            glow(draw, tip[0], tip[1], 4.6, GAM_WHOOSH, strength=0.8)
            sparkle(draw, tip[0], tip[1], 2.4, (255, 246, 200))
        elif p.idle and t == 2 and not r.back:
            sparkle(draw, tip[0] - 0.6, tip[1] - 0.4, 2.0, (255, 246, 200))

    def die():
        if tossed:
            k = (d if d else os_)
            _gam_die(draw, die_h[0] + k * 0.4, die_h[1] - 5.0 - toss, spin * (k or 1))
        else:
            _gam_die(draw, die_h[0], die_h[1] - 1.4, 18.0, s=2.4)

    def thrown():
        if flown is None:
            return
        fx, fy, ang, k = flown
        glow(draw, fx, fy, 6.0 * k, GAM_WHOOSH, strength=0.75)
        # its spin: a flat ring of gold round it, broken in two (an arc swept across his body from
        # the hand was a gold wand in it, and from behind a halo), the card over the far half
        slash(draw, fx, fy, 6.0 * k, 196, 334, GAM_WHOOSH, width=1.7 * k, squash=0.5, rim=GAM_WHOOSH_RIM)
        _gam_card_at(draw, fx, fy, ang, k, face=False)
        slash(draw, fx, fy, 6.0 * k, 16, 154, GAM_WHOOSH, width=1.7 * k, squash=0.5, rim=GAM_WHOOSH_RIM)

    def card_arm():
        h = _gam_arm(r, draw, hs, card_h)
        held_card()
        _gam_hand(r, draw, hs, h)

    # --- behind him ---
    if r.back and p.strike:
        thrown()                                # flown on up the screen, beyond him
    if d:
        h = _gam_arm(r, draw, -d, die_h)
        die()
        _gam_hand(r, draw, -d, h)
    elif not r.back:
        _gam_tails(r, draw)
    if behind:
        card_arm()                              # drawn across the front of him: from here, behind him
    # --- legs and body ---
    rig_legs(r, draw, GAM_TROUSERS, (30, 26, 34))
    rig_torso(r, draw, GAM_SUIT)
    if not r.back:
        vx = cx + d * 1.6
        cel(draw, Poly([(vx - 3.6, sy - 1.8), (vx + 3.6, sy - 1.8), (vx + 3.2, r.waist_y + 1.8), (vx, r.waist_y + 3.2),
                        (vx - 3.2, r.waist_y + 1.8)]), GAM_RED, sh=(0.6, 0.0))
        cel(draw, Poly([(vx - 1.9, sy - 2.2), (vx + 1.9, sy - 2.2), (vx, sy + 1.2)]), GAM_GLOVE, sh=None, lw=0.5)
        for s in (-1, 1):
            cel(draw, Poly([(vx, sy - 1.3), (vx + s * 2.9, sy - 2.8), (vx + s * 2.9, sy + 0.2)]), VOID, sh=None, lw=0.4)
        for k in range(2):
            Ell(vx, sy + 2.6 + k * 2.4, 0.8, 0.8).draw(draw, fill=GAM_GOLD)
        stroke(draw, [(vx - 2.6, r.waist_y - 0.2), (vx - 0.6, r.waist_y + 1.1), (vx + 2.6, r.waist_y)], 0.9, GAM_GOLD)
        # the coat's lapels edged in gold, down either side of the waistcoat
        for s in ((-1, 1) if not d else (d,)):
            stroke(draw, [(vx + s * 2.6, sy - 2.2), (vx + s * 3.9, r.waist_y + 1.4)], 0.8, GAM_GOLD)
    if d or r.back:
        _gam_tails(r, draw)
    if r.back:
        # the two buttons at the small of a tailcoat's back, and a red diamond in gold between his shoulders
        for s in (-1, 1):
            cel(draw, Ell(cx + s * 2.1, r.waist_y + 1.8, 1.0, 1.0), GAM_GOLD, sh=None, lw=0.5)
        dx, dy = cx, sy + 3.0
        cel(draw, Poly([(dx, dy - 3.4), (dx + 2.5, dy), (dx, dy + 3.4), (dx - 2.5, dy)]), GAM_GOLD, sh=None, lw=0.6)
        cel(draw, Poly([(dx, dy - 2.2), (dx + 1.5, dy), (dx, dy + 2.2), (dx - 1.5, dy)]), GAM_RED, sh=None, line=False)
    if not d:
        h = _gam_arm(r, draw, os_, die_h)
        die()
        _gam_hand(r, draw, os_, h)
    if not behind and (r.back or d or not p.ready):
        hcard = _gam_arm(r, draw, hs, card_h)
    rig_head(r, draw, SKIN, hair=GAM_HAIR, style="swept", eye_color=(200, 60, 70),
             expression="open" if p.strike else "smirk", mood="sharp", hat=True)
    _gam_hat(r, draw)
    # --- in front of everything ---
    if r.front and p.ready:
        card_arm()                              # drawn across his chest, over the waistcoat
    elif not behind:
        held_card()
        _gam_hand(r, draw, hs, hcard)
    if not r.back:
        thrown()


# ===================================================================
# BLACKSMITH (105) -- a forge hammer shouldered, tongs and hot iron, a leather apron
#
# A forge master in a fantasy MMO's dress for one: big through the chest, his
# arms bare to heavy leather gauntlets, a long leather apron from his chest to
# his knees with brass rivets, its straps crossed over his back on a brass
# ring, one riveted iron pauldron rimmed in brass on his hammer arm, a red
# headband over his brow, a dark beard. On his shoulder the forge hammer, its
# head as big as his face, one face of it still glowing from the fire; in his
# other fist a pair of tongs holding a bar of iron hot from the forge.
# Standing, the iron in the tongs glows brighter and dimmer and the
# hammer's hot face with it. To attack he swings the hammer up high, the
# tongs thrown back ("ready"), and brings it down as on the anvil, a hot arc
# behind it and sparks bursting off its face ("strike": ahead of him in
# profile, before him head-on, out to his side from behind).
# ===================================================================

BS_SHIRT = (84, 84, 96)
BS_APRON = (150, 96, 58)
BS_BAND = (200, 60, 50)
BS_HOT = (255, 150, 60)
BS_IRON = (112, 114, 130)
BS_PLATE = (132, 136, 152)          # the pauldron: a step lighter than the hammer's iron
BS_BRASS = (232, 186, 92)           # the one trim metal: rivets, the pauldron's rim, the hammer's band
BS_GLOVE = (98, 68, 50)
BS_BEARD = (70, 50, 44)
BS_HAFT = (150, 104, 64)
BS_SPARK = ((236, 96, 30), (255, 186, 70), (255, 248, 214))     # outside, middle, heart
BS_SPARK_RIM = (150, 54, 16)
BS_ARC = (255, 146, 52)             # the hammer's arc: deep enough to hold on sand
BS_ARC_RIM = (156, 48, 14)


def _bs_hammer(draw, at, ang, length=13.4, head_w=10.6, head_h=6.4, face=1, heat=1.0):
    """The forge hammer gripped at `at`, its haft along `ang`: an iron head across the haft's end,
    a brass band round it, the face on `face`'s side (+1 or -1 across the haft) glowing from the
    fire by `heat` (0 to 1)."""
    cel(draw, Limb(xform([(-2.6, 0.0), (length - head_h * 0.3, 0.0)], at[0], at[1], ang), [1.15, 1.15], cap0=True), BS_HAFT,
        sh=None, lw=0.8)
    x0, x1 = length - head_h / 2.0, length + head_h / 2.0
    hw = head_w / 2.0
    hot = mix(mix(BS_HOT, (210, 80, 40), 0.55), BS_HOT, heat)
    body = Poly(xform([(x0, -hw), (x1, -hw), (x1, hw), (x0, hw)], at[0], at[1], ang))
    cel(draw, body, BS_IRON, sh=None, regions=[
        (Poly(xform([(x0 - 1, -hw - 1), (x0 + 1.6, -hw - 1), (x0 + 1.6, hw + 1), (x0 - 1, hw + 1)], at[0], at[1], ang)), shade(BS_IRON, 0.9)),
        (Poly(xform([(x1 - 1.3, -hw - 1), (x1 + 1, -hw - 1), (x1 + 1, hw + 1), (x1 - 1.3, hw + 1)], at[0], at[1], ang)), lit(BS_IRON, 0.8)),
        (Poly(xform([(x0 - 1, face * (hw - 1.7)), (x1 + 1, face * (hw - 1.7)), (x1 + 1, face * (hw + 1)), (x0 - 1, face * (hw + 1))],
                    at[0], at[1], ang)), hot),
        (Poly(xform([(x0 + 0.9, face * (hw - 1.1)), (x1 - 0.9, face * (hw - 1.1)), (x1 - 0.9, face * (hw - 0.5)), (x0 + 0.9, face * (hw - 0.5))],
                    at[0], at[1], ang)), mix(hot, (255, 240, 180), heat * 0.8))])
    # a brass collar where the haft goes in, and a glint on the iron
    cel(draw, Poly(xform([(x0 - 1.6, -1.6), (x0 + 0.2, -1.6), (x0 + 0.2, 1.6), (x0 - 1.6, 1.6)], at[0], at[1], ang)), BS_BRASS, sh=None, lw=0.6)
    g = xform([(x1 - 0.9, -face * (hw - 1.8))], at[0], at[1], ang)[0]
    Ell(g[0], g[1], 0.8, 0.8).draw(draw, fill=lit(BS_IRON, 1.8))
    return xform([(length, face * (hw + 0.6))], at[0], at[1], ang)[0]        # the face's middle


def _bs_tongs(draw, at, ang, heat):
    """Tongs gripped at `at`, their jaws along `ang`, holding a short bar of iron that glows by
    `heat` (0 to 1)."""
    iron = (88, 86, 102)
    for s in (-1, 1):
        cel(draw, Limb(xform([(-1.6, s * 0.6), (3.6, s * 1.3), (7.0, s * 0.9)], at[0], at[1], ang), [0.85, 0.8, 0.75]), iron, sh=None, lw=0.6)
    p0 = xform([(8.6, 0.0)], at[0], at[1], ang)[0]
    glow(draw, p0[0], p0[1], 4.6 + heat * 1.8, BS_SPARK[1], strength=0.55 + heat * 0.3)
    bar = Poly(xform([(6.2, -1.5), (11.4, -1.5), (11.4, 1.5), (6.2, 1.5)], at[0], at[1], ang))
    cel(draw, bar, mix(BS_SPARK[0], BS_SPARK[1], heat), sh=None, lw=0.7, line_color=BS_SPARK_RIM,
        regions=[(Poly(xform([(6.8, -0.5), (11.6, -0.5), (11.6, 0.6), (6.8, 0.6)], at[0], at[1], ang)), mix(BS_SPARK[1], BS_SPARK[2], heat))])


def _bs_arm(r, draw, side, at, stretch=1.4):
    """A bare arm to a hand at `at`, the forearm in a heavy leather gauntlet with a flared cuff."""
    s, e, w, h = arm_to(r, side, at[0], at[1], stretch)
    near = r.near(side)
    skin = SKIN_TAN if near else shade(SKIN_TAN, 0.6)
    glove = BS_GLOVE if near else shade(BS_GLOVE, 0.6)
    aw = 2.2 * 1.22
    cel(draw, Limb([s, e, w], [aw, aw * 0.9, aw * 0.82]), skin, sh=(0.8, 0.4))
    cuff = (e[0] + (w[0] - e[0]) * 0.3, e[1] + (w[1] - e[1]) * 0.3)
    cel(draw, Limb([cuff, w], [aw * 1.0, aw * 0.86]), glove, sh=(0.6, 0.3))
    cel(draw, Ell(cuff[0], cuff[1], aw * 1.2, aw * 0.95), lit(glove, 0.5), sh=None, lw=0.6)
    return h


def _bs_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.6, 2.4), BS_GLOVE if r.near(side) else shade(BS_GLOVE, 0.6), sh=(0.6, 0.6))


def _bs_apron(r, draw):
    """The long leather apron: a bib from his chest and a skirt to his knees, brass rivets at the
    bib's corners and a pocket; from behind, its straps crossed on a brass ring and its strings
    tied at the small of his back."""
    cx, d, sy = r.cx, r.d, r.sh_y
    hem = r.base_y - 6.0
    sw = r.wind * 0.5
    if r.back:
        for s in (-1, 1):
            stroke(draw, [(cx + s * 4.8, sy - 1.6), (cx - s * 4.0, r.waist_y + 0.8)], 1.6, BS_APRON)
        cel(draw, Ell(cx, sy + 2.6, 1.5, 1.5), BS_BRASS, sh=None, lw=0.6)
        Ell(cx, sy + 2.6, 0.6, 0.6).draw(draw, fill=shade(BS_SHIRT))
        # the skirt's edges either side of his legs, and the strings' bow
        for s in (-1, 1):
            cel(draw, Poly([(cx + s * (r.hip_w - 0.4), r.waist_y + 2.4), (cx + s * (r.hip_w + 1.0), r.waist_y + 2.4),
                            (cx + s * (r.hip_w + 2.0) + sw, hem), (cx + s * (r.hip_w - 0.4) + sw, hem)]), shade(BS_APRON, 0.7), sh=None, lw=0.7)
            cel(draw, Poly([(cx, r.waist_y + 2.2), (cx + s * 3.2, r.waist_y + 0.6), (cx + s * 3.0, r.waist_y + 4.0)]), BS_APRON, sh=None, lw=0.6)
            cel(draw, Limb([(cx + s * 0.5, r.waist_y + 2.6), (cx + s * 1.6 + sw, r.waist_y + 6.8)], [0.8, 0.6]), BS_APRON, sh=None, lw=0.6)
        cel(draw, Ell(cx, r.waist_y + 2.2, 1.1, 1.1), shade(BS_APRON, 0.8), sh=None, lw=0.5)
        return
    if d:
        ap = Poly([(cx + d * 0.8, sy - 1.6), (cx + d * 4.9, sy - 1.0), (cx + d * 5.2, r.waist_y), (cx + d * (6.2 + sw * 0.6), hem),
                   (cx - d * 2.0, hem), (cx - d * 1.0, r.waist_y + 1.4)])
        cel(draw, ap, BS_APRON, sh=(0.8, 0.6))
        Ell(cx + d * 4.0, sy - 0.2, 0.6, 0.6).draw(draw, fill=BS_BRASS)
        cel(draw, RRect(cx + d * 1.6 - 1.6, r.hip_y - 0.6, cx + d * 1.6 + 1.8, r.hip_y + 2.8, 0.5), shade(BS_APRON, 0.5), sh=None, lw=0.6)
        return
    ap = Poly([(cx - 4.2, sy - 1.6), (cx + 4.2, sy - 1.6), (cx + 4.6, r.waist_y), (cx + 6.6 + sw, hem), (cx + 1.0 + sw, hem + 0.8),
               (cx - 1.0 + sw, hem + 0.8), (cx - 6.6 + sw, hem), (cx - 4.6, r.waist_y)])
    cel(draw, ap, BS_APRON, sh=(0.8, 0.6))
    for s in (-1, 1):
        Ell(cx + s * 3.2, sy - 0.4, 0.7, 0.7).draw(draw, fill=BS_BRASS)
    cel(draw, RRect(cx - 2.4, r.hip_y - 0.4, cx + 2.4, r.hip_y + 3.0, 0.6), shade(BS_APRON, 0.5), sh=None, lw=0.6)
    stroke(draw, [(cx - 2.0, r.hip_y + 0.6), (cx + 2.0, r.hip_y + 0.6)], 0.5, shade(BS_APRON, 1.4))


def draw_blacksmith(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.22, main=0)        # he places his own arms
    p, d, cx, sy, b = r.pose, r.d, r.cx, r.sh_y, r.breath
    hs = _hold_side(r)                                           # the hammer's hand: the near one in profile
    os_ = -hs
    t = p.t
    walk = p.kind == "walk"
    heat = (0.35, 0.7, 1.0)[t] if p.idle else (1.0 if p.acting else ([0.4, 0.8, 0.4, 0.8][frame] if walk else 0.35))

    # --- the hammer hand and its haft's angle, the tongs' hand and theirs, by pose ---
    arc, sparks, beyond = None, None, False
    if d:
        if p.ready:
            hand, ang, face = (cx - d * 6.8, sy - 4.0), -90 - d * 26, -d
            tongs, t_ang = (cx + d * 7.0, sy + 6.0), 90 - d * 50
        elif p.strike:
            hand, ang, face = (cx + d * 7.4, sy + 4.2), 90 - d * 56, d
            tongs, t_ang = (cx - d * 6.2, sy + 5.4), 90 + d * 40
            arc = (cx + d * 3.6, sy + 2.0, 15.0, 0.95) + ((290, 378) if d > 0 else (250, 162))
        else:
            # held up before him, clear of his beard (on his shoulder its head was a box on his back)
            hand, ang, face = (cx + d * 9.4, sy + 8.0 - b * 0.5), -90 + d * (22 - b * 3), d
            tongs, t_ang = (cx - d * 4.6, r.hip_y - 1.8), 90 + d * 48
    elif p.ready:
        if r.back:
            hand, ang, face = (cx + hs * (r.sh_w + 4.6), sy - 5.6), -90 + hs * 16, os_
        else:
            hand, ang, face = (cx + hs * (r.sh_w + 5.4), sy - 6.8), -90 - hs * 10, hs
        tongs, t_ang = (cx + os_ * (r.sh_w + 4.0), sy + 5.0), 90 + os_ * 50
    elif p.strike:
        if r.back:
            hand, ang, face = (cx + hs * (r.sh_w + 2.6), sy + 3.6), (90 + 22 if hs < 0 else 90 - 22), hs
            arc = (cx, sy + 2.0, 17.5, 0.9) + ((350, 202) if hs < 0 else (190, 338))
            beyond = True
        else:
            hand, ang, face = (cx + hs * 3.8, sy + 4.4), 90 - hs * 48, hs
            arc = (cx + hs * 3.0, sy + 2.4, 15.5, 1.0) + ((-60, 96) if hs > 0 else (240, 84))
        tongs, t_ang = (cx + os_ * (r.sh_w + 4.0), sy + 5.4), 90 + os_ * 55
    else:
        hand, ang, face = (cx + hs * (r.sh_w + 2.4), sy + 4.4 - b * 0.5), -90 + hs * (27 - b * 3), hs
        tongs, t_ang = (cx + os_ * (r.sh_w + 2.4), r.hip_y - 1.6 - b * 0.4), 90 + os_ * 42
    if walk and p.walking:
        tongs = (tongs[0], tongs[1] - r.ph * (d or os_) * 0.8)
        t_ang += r.ph * 6

    def hammer():
        f = _bs_hammer(draw, hand, ang, face=face, heat=heat)
        if p.strike:
            # sparks off its face as it lands: a burst, and a few thrown up and out of it
            k = (d if d else hs)
            bx, by = f[0], f[1]
            by -= 1.8
            burst(draw, bx, by, 5.2 if not r.back else 4.2, BS_SPARK[1], points=7, rot=-12, rim=BS_SPARK_RIM, fat=1.5)
            for (u, v, ln) in ((1.0, -1.0, 3.0), (0.2, -1.4, 2.6), (1.4, -0.3, 2.4)):
                x0, y0 = bx + k * u * 4.2, by + v * 4.0
                pts = [(x0, y0), (x0 + k * u * ln * 0.6, y0 + v * ln * 0.6)]
                stroke(draw, pts, 1.3, BS_SPARK_RIM)
                stroke(draw, pts, 0.6, BS_SPARK[2])

    def hot_arc():
        if arc is None:
            return
        slash(draw, arc[0], arc[1], arc[2], arc[4], arc[5], BS_ARC, width=4.4, squash=arc[3], rim=BS_ARC_RIM)

    def tongs_now():
        _bs_tongs(draw, tongs, t_ang, heat)

    # --- behind him ---
    if beyond:
        hot_arc()
        hammer()
    if d:
        h = _bs_arm(r, draw, -d, tongs)
        tongs_now()
        _bs_hand(r, draw, -d, h)
    rig_legs(r, draw, (90, 84, 96), (70, 56, 46), width=1.08)
    rig_torso(r, draw, BS_SHIRT)
    _bs_apron(r, draw)
    rig_belt(r, draw, (80, 60, 44), buckle=BS_BRASS)
    if not d:
        h = _bs_arm(r, draw, os_, tongs)
    hh = _bs_arm(r, draw, hs, hand, stretch=1.5)
    for side in _sides(r):
        if side == hs or d:
            pauldron(r, draw, side, BS_PLATE, trim=BS_BRASS, size=1.05, tiers=2)
        else:
            sx, sy0 = r.shoulder(side)
            cel(draw, Ell(sx + side * 0.6, sy0 + 0.4, 2.8, 2.1), BS_SHIRT, sh=(0.4, 0.4))
    # --- the head: a dark beard, short hair, the red headband knotted behind ---
    head_skull(r, draw, SKIN_TAN)
    hx, hy, rx = r.hx, r.head_cy, r.head_rx
    if not r.back:
        head_face(r, draw, SKIN_TAN, iris=(90, 70, 50), mood="sharp" if p.acting else "bright", mouth=None, brows=True,
                  brow_color=(60, 44, 40), tilt=0.6 if p.acting else 0.0)
        if d:
            blob(draw, [Ell(hx + d * 4.4, hy + 8.4, 4.4, 3.4), Ell(hx + d * 1.0, hy + 7.4, 3.0, 3.0)], BS_BEARD, sh=(0.6, 0.6))
        else:
            blob(draw, [Ell(hx, hy + 9.0, 6.0, 3.0), Ell(hx - 6.0, hy + 6.6, 2.6, 3.0), Ell(hx + 6.0, hy + 6.6, 2.6, 3.0)],
                 BS_BEARD, sh=(0.6, 0.6))
        ms_mouth(draw, hx + d * 6.0 if d else hx, hy + 7.6, "open" if p.strike else ("set" if p.ready else "grin"), SKIN_TAN, 0.9)
    rig_hair(r, draw, BS_BEARD, "short", hat=True, skin=SKIN_TAN)
    cel(draw, RRect(hx - rx - 0.6, hy - 5.4, hx + rx + 0.6, hy - 2.6, 1.2), BS_BAND, sh=(0.0, 0.6))
    kx = hx + (rx if not d else -d * rx)
    sw = r.wind
    cel(draw, Limb([(kx, hy - 4.0), (kx + (3.0 if not d else -d * 3.0), hy - 2.0 + sw), (kx + (4.0 + sw * 0.5 if not d else -d * (4.4 + sw * 0.5)), hy + 1.6)],
                   [1.0, 0.9, 0.4]), BS_BAND, sh=None)
    # --- in his hands ---
    if not d:
        tongs_now()
        _bs_hand(r, draw, os_, h)
    if not beyond:
        hot_arc()
        hammer()
    _bs_hand(r, draw, hs, hh)


# ===================================================================
# PIRATE (106) -- tricorn and skull, eyepatch, red coat, a parrot, a flintlock
#
# A pirate captain in a fantasy MMO's dress for one: a black tricorn braided
# in gold with a white skull on its front, a long red coat braided in gold
# with gold epaulettes, a striped shirt, a black eyepatch, tall black sea
# boots turned down at the knee in tan leather, his hair tied back in a queue,
# and his green parrot on his shoulder. In one hand a flintlock pistol (dark
# wood, brass, a steel barrel: the game's musket ball in black powder smoke
# is his shot), in the other a cutlass.
# Standing, the parrot bobs its head and ruffles its wing, the coat's tails
# stir, and a glint runs along the cutlass. To attack he levels the pistol,
# the cutlass drawn back ("ready"), and fires: a flash at the muzzle, a puff
# of black powder smoke, the pistol kicked up and the parrot's wings thrown
# up in fright ("strike": ahead of him in profile, at us low before him,
# from behind beside his hat).
# ===================================================================

PIR_COAT = (196, 48, 50)
PIR_HAT = (40, 36, 48)
PIR_SHIRT = (246, 244, 236)
PIR_STRIPE = (60, 90, 170)
PIR_HAIR = (86, 56, 40)
PARROT = (60, 190, 90)
PARROT_BLUE = (70, 130, 236)
PIR_BOOT = (42, 38, 48)
PIR_CUFF = (164, 116, 70)
PIR_STOCK = (112, 68, 42)
PIR_BARREL = (150, 156, 172)
PIR_FLASH = (255, 196, 80)
PIR_FLASH_RIM = (196, 84, 20)
PIR_SMOKE = (96, 92, 100)           # black powder: a dark smoke, so it holds on snow and sand
# dark brown hair to the jaw, the rest of it tied back in a queue (_pir_queue): a step lighter than
# the black hat, so the hat reads as a hat, and short enough to leave the coat showing from behind
PIR_HAIR_STYLE = dict(vol=1.9, fringe=((-0.72, 4.0), (-0.28, 5.2), (0.18, 5.0), (0.62, 4.2)), sweep=0.7, side=7.6, back=9.5, lock=3.4)


def _pir_parrot(draw, x, y, f, flap=0.0, bob=0.0, fright=False, out=None):
    """A green parrot perched upright with its feet on (x, y), looking toward f (+1 right, -1 left):
    its wing lifted by `flap` (0 to 1), its head bobbed forward by `bob` (0 to 1); `fright` throws
    its wings up and its beak open, the near wing out toward `out` (away from his head: a wing
    thrown up across his face hid it)."""
    out = f if out is None else out
    # tail feathers hanging down behind the perch: blue and gold, so they show on the red coat
    cel(draw, Limb([(x - f * 1.4, y - 2.6), (x - f * 2.6, y + 1.6), (x - f * 3.4, y + 4.6)], [1.1, 1.0, 0.4]), (252, 200, 60), sh=None, lw=0.6)
    cel(draw, Limb([(x - f * 0.6, y - 2.6), (x - f * 1.2, y + 2.4), (x - f * 1.6, y + 6.4)], [1.3, 1.2, 0.5]), PARROT_BLUE, sh=None, lw=0.6)
    if fright:
        # the far wing straight up behind its head
        cel(draw, Poly([(x - out * 0.6, y - 5.0), (x - out * 1.0, y - 11.8), (x + out * 1.4, y - 11.0), (x + out * 1.2, y - 4.2)]),
            shade(PARROT_BLUE, 0.6), sh=None, lw=0.6)
    cel(draw, Ell(x, y - 3.4, 2.9, 3.6), PARROT, sh=(0.5, 0.5), lw=0.7)
    if fright:
        cel(draw, Poly([(x + out * 0.2, y - 5.2), (x + out * 4.6, y - 11.0), (x + out * 5.6, y - 8.4), (x + out * 1.4, y - 2.6)]), PARROT_BLUE,
            sh=None, lw=0.6)
    else:
        # the folded wing, lifting as it ruffles
        cel(draw, Poly([(x + f * 0.8, y - 5.8), (x - f * 3.2, y - 4.6 - flap * 1.8), (x - f * 3.7, y - 0.4 - flap * 1.2), (x - f * 0.2, y - 0.9)]),
            PARROT_BLUE, sh=None, lw=0.6)
    px, py = x + f * (0.9 + bob * 0.8), y - 7.6 + bob * 0.9
    cel(draw, Ell(px, py, 2.4, 2.2), PARROT, sh=(0.4, 0.4), lw=0.7)
    if fright:
        cel(draw, Poly([(px + f * 1.5, py - 1.5), (px + f * 3.9, py - 1.2), (px + f * 2.6, py + 0.1), (px + f * 1.6, py + 0.1)]), (252, 200, 60),
            sh=None, lw=0.5)
        cel(draw, Poly([(px + f * 1.6, py + 0.6), (px + f * 3.0, py + 1.6), (px + f * 1.6, py + 1.9)]), (252, 200, 60), sh=None, lw=0.5)
    else:
        cel(draw, Poly([(px + f * 1.5, py - 1.3), (px + f * 3.8, py - 0.2), (px + f * 2.7, py + 2.0), (px + f * 1.6, py + 1.0)]), (252, 200, 60),
            sh=None, lw=0.5)
    Ell(px + f * 0.6, py - 0.5, 1.0, 1.0).draw(draw, fill=(255, 255, 255))
    Ell(px + f * 0.85, py - 0.5, 0.6, 0.6).draw(draw, fill=VOID)


def _pir_queue(r, draw):
    """The rest of his hair, tied back with a black bow: behind the nape in profile, down the coat from behind."""
    hx, hy, rx, d = r.hx, r.head_cy, r.head_rx, r.d
    sw = r.wind * 1.3
    if d:
        x0 = hx - d * (rx - 0.2)
        cel(draw, Limb([(x0, hy + 6.0), (x0 - d * 2.2, hy + 10.6), (x0 - d * (2.0 + abs(sw)), hy + 17.0)], [2.0, 2.4, 0.7]), PIR_HAIR, sh=(0.6, 0.6))
        bx, by = x0 - d * 1.8, hy + 10.4
    elif r.back:
        cel(draw, Limb([(hx, hy + 7.0), (hx + sw * 0.4, hy + 14.0), (hx + sw, hy + 20.5)], [2.2, 2.7, 0.8]), PIR_HAIR, sh=(0.7, 0.7))
        bx, by = hx, hy + 12.8
    else:
        return
    for s in (-1, 1):
        cel(draw, Poly([(bx, by), (bx + s * 3.0, by - 1.7), (bx + s * 3.0, by + 1.7)]), PIR_HAT, sh=None, lw=0.5)
    cel(draw, Ell(bx, by, 1.0, 1.0), lit(PIR_HAT, 1.6), sh=None, lw=0.4)


def _pir_epaulette(draw, x, y):
    cel(draw, Poly([(x - 2.3, y), (x + 2.3, y), (x + 2.6, y + 1.8), (x - 2.6, y + 1.8)]), shade(GOLD, 1.3), sh=None, lw=0.6)
    cel(draw, Ell(x, y - 0.2, 2.8, 1.3), GOLD, sh=(0.0, 0.4), lw=0.6)


def _pir_pistol(draw, at, ang, k=1.0):
    """A flintlock gripped at `at`, its barrel along `ang` (its butt kept down whichever way it
    points): a dark wooden stock curving to a brass-capped butt, a brass lock, a steel barrel with
    a brass ring at its mouth. Returns where the muzzle is."""
    flip = 1.0 if math.cos(math.radians(ang)) >= -0.05 else -1.0

    def X(pts):
        return xform(pts, at[0], at[1], ang, k, flip)

    cel(draw, Poly(X([(1.4, -0.6), (-0.6, -1.0), (-3.0, 0.8), (-4.6, 3.4), (-3.8, 4.6), (-2.0, 3.8), (-0.2, 1.8), (2.4, 1.2), (6.4, 1.0), (6.4, 0.0)])),
        PIR_STOCK, sh=None, lw=0.7)
    cel(draw, Poly(X([(-4.7, 3.2), (-3.6, 4.8), (-2.9, 4.3), (-3.9, 2.8)])), GOLD, sh=None, lw=0.5)
    cel(draw, Poly(X([(0.0, -1.0), (9.6, -0.8), (9.6, 0.5), (0.0, 0.6)])), PIR_BARREL, sh=None, lw=0.7,
        regions=[(Poly(X([(0.0, 0.0), (10, 0.0), (10, 0.8), (0, 0.8)])), shade(PIR_BARREL, 0.8))])
    cel(draw, Poly(X([(8.8, -1.2), (10.0, -1.2), (10.0, 0.9), (8.8, 0.9)])), GOLD, sh=None, lw=0.5)
    cel(draw, Poly(X([(0.2, -1.9), (2.6, -1.6), (2.4, 0.4), (0.2, 0.4)])), GOLD, sh=None, lw=0.5)
    return X([(10.4, -0.15)])[0]


def _pir_boots(r, draw):
    """Tall black sea boots to the knee, their tops turned down in tan leather."""
    sides = (-1, 1) if not r.d else (-r.d, r.d)
    for side in sides:
        hx0, hy0 = r.hip(side)
        fx, fy = r.foot(side)
        near = r.near(side)
        knee = (hx0 + (fx - hx0) * 0.45, hy0 + (fy - hy0) * 0.45)
        col = PIR_BOOT if near else shade(PIR_BOOT, 0.6)
        cel(draw, Limb([knee, (fx, fy - 1.2)], [2.9, 2.6]), col, sh=(0.7, 0.0), lw=0.8)
        cel(draw, RRect(knee[0] - 3.3, knee[1] - 1.0, knee[0] + 3.3, knee[1] + 1.4, 0.7) if not r.d else
            RRect(knee[0] - 3.0, knee[1] - 1.0, knee[0] + 3.0, knee[1] + 1.4, 0.7),
            PIR_CUFF if near else shade(PIR_CUFF, 0.6), sh=(0.0, 0.5), lw=0.7)
        shoe(r, draw, fx, fy, PIR_BOOT, near, big=1.12)


def draw_pirate(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.04, main=0)       # he places his own arms
    p, d, cx, sy, b = r.pose, r.d, r.cx, r.sh_y, r.breath
    hs = _hold_side(r)                                          # the pistol's hand: the near one in profile
    os_ = -hs                                                   # the cutlass's
    t = p.t
    walk = p.kind == "walk"
    sway = r.wind * 0.9

    # --- the pistol hand and the pistol's angle (and its size), the cutlass's, by pose ---
    pk, flash, beside = 1.0, False, False
    if d:
        if p.ready:
            gun, g_ang = (cx + d * 8.8, sy + 2.0), (0 if d > 0 else 180)
            cut, c_ang = (cx - d * 5.0, sy + 6.0), 90 + d * 62
        elif p.strike:
            gun, g_ang = (cx + d * 8.0, sy + 1.6), (-16 if d > 0 else 196)
            cut, c_ang = (cx - d * 5.6, sy + 5.0), 90 + d * 70
            flash = True
        else:
            gun, g_ang = (cx + d * 3.6, r.hip_y - 1.8 - b * 0.4), 90 - d * 52
            cut, c_ang = (cx - d * 1.8, r.hip_y - 1.4), 90 + d * 40
    elif p.ready:
        if r.back:
            gun, g_ang, pk, beside = (cx + hs * (r.sh_w + 4.4), sy - 1.0), -90 + hs * 36, 0.85, True
        else:
            gun, g_ang, pk = (cx + hs * 5.4, sy + 1.6), 90 - hs * 36, 0.85
        cut, c_ang = (cx + os_ * (r.sh_w + 4.6), sy + 5.0), 90 + hs * 100
    elif p.strike:
        if r.back:
            gun, g_ang, pk, beside = (cx + hs * (r.sh_w + 4.4), sy - 2.0), -90 + hs * 50, 0.85, True
        else:
            gun, g_ang, pk = (cx + hs * 6.4, sy + 2.4), 90 - hs * 58, 0.9
        cut, c_ang = (cx + os_ * (r.sh_w + 4.6), sy + 3.6), (200 if os_ < 0 else -20)
        flash = True
    else:
        gun, g_ang = (cx + hs * (r.sh_w + 2.2), r.hip_y - 2.0 - b * 0.4), 90 - hs * 24
        cut, c_ang = (cx + os_ * (r.sh_w + 2.2), r.hip_y - 2.2 - b * 0.4), 90 + hs * 38
    if p.walking and not d:
        gun = (gun[0], gun[1] - r.ph * hs * 0.7)
        cut = (cut[0], cut[1] + r.ph * hs * 0.7)
    glint = (None, 0.3, 0.7)[t] if p.idle else None

    def cutlass(at, ang):
        k = 1 if math.cos(math.radians(ang)) >= 0 else -1
        blade(draw, at[0], at[1], ang, length=12.0, width=1.9, curve=-0.7, hilt=GOLD, grip=(60, 44, 40), guard=2.6, flip=k)
        if glint is not None:
            a = math.radians(ang)
            u = 2.0 + 9.0 * glint
            sparkle(draw, at[0] + math.cos(a) * u, at[1] + math.sin(a) * u, 2.2, (255, 255, 255))

    def arm(side, at, stretch=1.4):
        s, e, w, h = arm_to(r, side, at[0], at[1], stretch)
        near = r.near(side)
        cel(draw, Limb([s, e, w], [2.2, 2.0, 1.85]), PIR_COAT if near else shade(PIR_COAT, 0.6), sh=(0.8, 0.4))
        cel(draw, Ell(w[0], w[1] + 0.2, 2.3, 1.2), GOLD if near else shade(GOLD, 0.6), sh=None, lw=0.6)
        return h

    def hand(side, at):
        cel(draw, Ell(at[0], at[1], 2.2, 2.2), SKIN_TAN if r.near(side) else shade(SKIN_TAN, 0.5), sh=(0.6, 0.6))

    def shot():
        if not flash:
            return
        if beside:
            mx, my = muzzle
            burst(draw, mx, my - 1.4, 3.6, PIR_FLASH, points=6, rot=-90, rim=PIR_FLASH_RIM, fat=1.4)
            puff(draw, mx - hs * 2.4, my - 4.4, 2.6, PIR_SMOKE, drift=-hs * 1.0)
            return
        if d:
            mx, my = muzzle
            a = math.radians(g_ang)
            burst(draw, mx + math.cos(a) * 2.4, my + math.sin(a) * 2.4, 4.4, PIR_FLASH, points=6, rot=g_ang, rim=PIR_FLASH_RIM, fat=1.4)
            puff(draw, mx - d * 1.6, my - 4.0, 2.8, PIR_SMOKE, drift=-d * 1.2)
            return
        # at us: the flash seen end on, low before him, and the smoke billowing off it
        mx, my = muzzle
        flare(draw, mx + hs * 0.6, my + 1.6, 3.6, (PIR_FLASH_RIM, PIR_FLASH, (255, 250, 220)), rim=(150, 60, 16))
        burst(draw, mx + hs * 0.6, my + 1.6, 5.6, PIR_FLASH, points=6, rot=10, rim=PIR_FLASH_RIM, strength=0.7)
        puff(draw, mx + hs * 4.4, my - 2.6, 2.8, PIR_SMOKE, drift=hs * 1.2)

    # --- behind the body ---
    if d:
        h = arm(-d, cut)
        cutlass(cut, c_ang)
        hand(-d, h)
    rig_legs(r, draw, (60, 56, 70), PIR_BOOT)
    _pir_boots(r, draw)
    rig_torso(r, draw, PIR_SHIRT)
    if not r.back:
        for k in range(3):
            y = sy + 1.0 + k * 2.4
            stroke(draw, [(cx - 3.0 + d * 1.6, y), (cx + 3.0 + d * 1.6, y)], 0.8, PIR_STRIPE)
    # the long red coat, open at the front, gold braid down its edges and round its tails
    hem = r.hip_y + 5.0
    if d:
        coat = Poly([(cx - d * 3.8, sy - 2.4), (cx + d * 1.0, sy - 2.4), (cx + d * 0.4, hem), (cx - d * (6.4 + abs(sway)), hem)])
        cel(draw, coat, PIR_COAT, sh=(0.8, 0.6), regions=[
            (Poly([(cx + d * 0.0, sy - 2.4), (cx + d * 1.0, sy - 2.4), (cx + d * 0.4, hem), (cx - d * 0.6, hem)]), GOLD),
            (Poly([(cx - d * 9.0, hem - 1.3), (cx + d * 2.0, hem - 1.3), (cx + d * 2.0, hem), (cx - d * 9.0, hem)]), GOLD)])
    elif r.back:
        coat = Poly([(cx - r.sh_w + 0.6, sy - 2.4), (cx + r.sh_w - 0.6, sy - 2.4), (cx + r.sh_w + 2.4 + sway, hem),
                     (cx - r.sh_w - 2.4 + sway, hem)])
        cel(draw, coat, PIR_COAT, sh=(1.2, 0.6), regions=[
            (Poly([(cx - 0.5, r.waist_y + 3.0), (cx + 0.5, r.waist_y + 3.0), (cx + 1.5 + sway, hem), (cx - 1.5 + sway, hem)]), shade(PIR_COAT, 2.4)),
            (Poly([(cx - 12.0, hem - 1.3), (cx + 12.0, hem - 1.3), (cx + 12.0, hem), (cx - 12.0, hem)]), GOLD)])
    else:
        for s in (-1, 1):
            cel(draw, Poly([(cx + s * 2.8, sy - 2.4), (cx + s * r.sh_w, sy - 1.8), (cx + s * (r.sh_w + 2.6) + sway, hem),
                            (cx + s * 3.4, hem)]), PIR_COAT, sh=(0.8, 0.6), regions=[
                (Poly([(cx + s * 2.8, sy - 2.4), (cx + s * 3.8, sy - 2.4), (cx + s * 4.4, hem), (cx + s * 3.4, hem)]), GOLD),
                (Poly([(cx - 12.0, hem - 1.3), (cx + 12.0, hem - 1.3), (cx + 12.0, hem), (cx - 12.0, hem)]), GOLD)])
    rig_belt(r, draw, (60, 44, 40), buckle=GOLD)
    if not d:
        hc = arm(os_, cut)
    hg = arm(hs, gun, stretch=1.5)
    # a captain's epaulettes: they carry the shoulders out past the head, and give the parrot its perch
    for side in _sides(r):
        sx, sy0 = r.shoulder(side)
        _pir_epaulette(draw, sx + (side * 2.6 if not d else -d * 0.6), sy0 - 1.0)
    _pir_queue(r, draw)
    head_skull(r, draw, SKIN_TAN)
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    brow = (50, 36, 30)
    e1, e2, ey, mx, my = face_anchor(r)
    mouth = "open" if p.strike else ("smirk" if p.ready else "grin")
    # the patch is over his left eye: the camera's right head-on, the near eye walking left, the far one walking right
    if d > 0:
        # walking right his good eye is the near one, which the kit half hides under the sideburn: drawn
        # by hand a little forward of it, with the patch a dark sliver on the far side of the face
        Ell(e1 - 1.6, ey + 3.4, 1.8, 0.8).draw(draw, fill=mix(SKIN_TAN, (255, 128, 128), 0.32))
        ex = e1 + 1.5
        ms_eye(draw, ex, ey, 4.2, 5.6, (80, 60, 40), (1.0, 0.0), "sharp", None, SKIN_TAN, -1)
        ms_brow(draw, ex, ey - 4.3, 3.4, brow, 0.0, -1)
        cel(draw, Ell(e2 + 0.5, ey + 0.3, 1.8, 2.7), VOID, sh=None)
        stroke(draw, [(e2 + 0.3, ey - 1.6), (hx + 4.2, hy - 4.8)], 0.8, VOID)
        ms_mouth(draw, mx, my, mouth, SKIN_TAN, 0.8)
    elif not r.back:
        head_face(r, draw, SKIN_TAN, iris=(80, 60, 40), mood="sharp", mouth=mouth, brows=True, brow_color=brow)
        ex = e2 if not d else e1
        cel(draw, Ell(ex, ey + 0.4, 2.8, 2.6), VOID, sh=None)
        stroke(draw, [(hx - rx + 0.6, hy - 3.6), (ex, ey), (hx + rx - 0.4, hy - 1.6)] if not d else
               [(ex - d * 3.0, ey - 2.4), (ex, ey), (hx - d * 3.0, hy - 3.0)], 0.8, VOID)
    rig_hair(r, draw, PIR_HAIR, PIR_HAIR_STYLE, hat=True, skin=SKIN_TAN)
    # tricorn: the brim turned up against the crown, gold braid along its edge, a white skull on the front
    cx0 = hx - d * 0.6
    by = hy - 6.0
    if d:
        crown = Poly(arc_pts(cx0 - d * 0.6, by - 4.4, 7.4, 8.0, 180, 360, 20))
        panel = Poly([(cx0 + d * 14.5, by + 0.8), (cx0 + d * 7.0, by + 1.8), (cx0 - d * 6.0, by + 1.8), (cx0 - d * 13.5, by - 1.6),
                      (cx0 - d * 9.4, by - 6.0), (cx0 - d * 3.2, by - 8.8), (cx0 + d * 3.0, by - 8.6), (cx0 + d * 8.6, by - 5.2)])
    elif r.back:
        crown = Poly(arc_pts(cx0, by - 4.4, 7.6, 8.0, 180, 360, 20))
        panel = Poly([(cx0 - 15.4, by - 3.8), (cx0 - 8.0, by - 0.4), (cx0, by + 0.4), (cx0 + 8.0, by - 0.4), (cx0 + 15.4, by - 3.8), (cx0 + 11.0, by - 7.6),
                      (cx0 + 4.0, by - 9.6), (cx0 - 4.0, by - 9.6), (cx0 - 11.0, by - 7.6)])
    else:
        crown = Poly(arc_pts(cx0, by - 4.4, 7.6, 8.0, 180, 360, 20))
        panel = Poly([(cx0 - 15.4, by - 3.0), (cx0 - 7.0, by - 1.8), (cx0, by + 1.4), (cx0 + 7.0, by - 1.8), (cx0 + 15.4, by - 3.0), (cx0 + 11.0, by - 7.4),
                      (cx0 + 4.0, by - 9.4), (cx0 - 4.0, by - 9.4), (cx0 - 11.0, by - 7.4)])
    cel(draw, crown, PIR_HAT, sh=(1.2, 0.6))
    cel(draw, panel, PIR_HAT, sh=(0.0, 1.0), line=False)

    def braid(layer):
        panel.draw(layer, fill=GOLD)
        panel.shift(0.0, 1.6).draw(layer, fill=CLEAR)
    clipped(draw, panel, braid)
    panel.draw(draw, fill=None, outline=ink(PIR_HAT), width=1.0)
    if not r.back:
        sx, sy1 = cx0 + d * 2.4, by - 3.9
        cel(draw, RRect(sx - 1.5, sy1 + 0.6, sx + 1.5, sy1 + 3.0, 0.6), (246, 244, 236), sh=None, lw=0.5)
        cel(draw, Ell(sx, sy1, 2.6, 2.2), (246, 244, 236), sh=None, lw=0.5)
        for s in (-1, 1):
            Ell(sx + s * 1.0, sy1 + 0.2, 0.7, 0.75).draw(draw, fill=VOID)
    # the parrot, on the cutlass's shoulder head-on and from behind (the pistol's side is where it is
    # aimed), on his back shoulder in profile
    flap = (0.0, 0.5, 1.0)[t] if p.idle else ([0, 1, 0, 1][frame] if walk else 0.0)
    bob = (0.0, 1.0, 0.4)[t] if p.idle else 0.0
    if d:
        _pir_parrot(draw, cx - d * 7.2, sy - 0.8, d, flap, bob, fright=p.strike, out=-d)
    else:
        sx, sy0 = r.shoulder(os_)
        _pir_parrot(draw, sx + os_ * 5.6, sy0 - 2.2, os_, flap, bob, fright=p.strike)
    # --- in his hands ---
    if not d:
        cutlass(cut, c_ang)
        hand(os_, hc)
    muzzle = _pir_pistol(draw, gun, g_ang, pk)
    hand(hs, hg)
    shot()


# ===================================================================
# CHEF (107) -- a towering toque, a double-breasted jacket, a cleaver and a pan
#
# A cook who fights in a fantasy MMO's dress for one: the toque grown into the
# frame's headroom, which is his silhouette; a double-breasted jacket with
# brass buttons, a red neckerchief and a red waist apron under a leather belt
# with a brass buckle. In
# one hand a butcher's cleaver (the knives the game flies are his), its flat
# a mid steel so it shows on his whites; in the other the frying pan with its
# egg. (A copper pot lid worn as a pauldron was tried: head-on it was a bun by
# his chin, and in profile a dome on his chest.) Standing, a wisp of steam curls up off the egg and back, a glint runs
# along the cleaver's edge, and the apron's hem stirs. To attack he lifts the
# cleaver high beside his head, the pan brought across him ("ready"), and
# chops it down across with a step, the pan swung clear and the chop's arc
# hanging in the air in flambe fire ("strike": ahead of him in profile,
# before him head-on, out to his side from behind).
# ===================================================================

CHEF_WHITE = (250, 250, 252)
CHEF_RED = (220, 56, 60)
CHEF_SHADE = (210, 216, 234)        # the whites' shadow side: a cool grey-blue
CHEF_APRON = (206, 50, 58)          # the waist apron, red like his neckerchief: white on white had no planes
CHEF_BUTTON = (96, 106, 146)
CHEF_PAN = (76, 74, 90)
CHEF_HAIR = (120, 80, 56)
CHEF_SKIN = SKIN
CHEF_BRASS = (238, 194, 100)        # the one trim metal: buttons, rivets, the buckle
CHEF_STEEL = (168, 176, 198)        # the cleaver's flat: a mid steel, so it shows on his whites
CHEF_EDGE = (236, 240, 250)
CHEF_HANDLE = (118, 70, 46)
CHEF_BELT = (92, 62, 46)
CHEF_FLAME = (255, 148, 50)         # the flambe: the chop's arc is fire, deep enough to hold on sand
CHEF_FLAME_RIM = (172, 56, 20)
CHEF_STEAM = (222, 228, 240)
# The kit's "short" hair drops its fringe over the near eye in profile, under the toque: his own
# keeps the fringe high on that side
CHEF_HAIR_SIDE = dict(HAIR_STYLES["short"], fringe=((-0.74, 3.8), (-0.3, 5.0), (0.14, 3.0), (0.56, 2.4), (0.88, 1.8)))


def _chef_toque(r, draw):
    """The toque: a band that covers the hair, and a pleated crown that billows out wider than his head."""
    hy, d = r.head_cy, r.d
    x = r.hx - d * 1.1          # over the middle of the hair, which in profile lies behind the skull's
    bw = 12.9 if d else 12.2
    puff = [Ell(x - 6.4, hy - 16.6, 7.0, 6.2), Ell(x + 6.4, hy - 16.6, 7.0, 6.2), Ell(x, hy - 18.3, 7.8, 5.7),
            Poly([(x - 10.6, hy - 7.6), (x - 11.8, hy - 14.6), (x + 11.8, hy - 14.6), (x + 10.6, hy - 7.6)])]
    pleats = [(Poly([(x + k - 0.7, hy - 8.0), (x + k + 0.7, hy - 8.0), (x + k * 1.3, hy - 16.2)]), CHEF_SHADE) for k in (-5.4, 0.0, 5.4)]
    blob(draw, puff, CHEF_WHITE, sh=(1.6, 1.3), tone=CHEF_SHADE, regions=pleats)
    cel(draw, RRect(x - bw, hy - 8.7, x + bw, hy - 4.2, 1.4), CHEF_WHITE, sh=(0.0, 0.9), tone=CHEF_SHADE)


def _chef_pan(draw, x, y, ang, steam=None):
    """A frying pan gripped at (x, y), its handle along ang, seen from above as the camera sees
    it from every side, a fried egg in it. (The egg stays put: flipped on the strides, it sat on the
    far rim and the empty pan read as a pot.) `steam` (0 to 2) is how far a wisp off the egg has
    curled up and over."""
    cel(draw, Limb(xform([(-1.4, 0.0), (5.6, 0.0)], x, y, ang), [1.0, 1.0], cap0=True), (56, 52, 62), sh=None)
    px, py = xform([(10.2, 0.0)], x, y, ang)[0]
    cel(draw, Ell(px, py + 1.2, 6.2, 4.0), shade(CHEF_PAN, 1.4), sh=None)
    cel(draw, Ell(px, py, 6.2, 4.0), lit(CHEF_PAN, 1.0), sh=None)
    cel(draw, Ell(px, py + 0.5, 5.0, 2.9), CHEF_PAN, sh=None, line=False)
    ey = py + 0.3
    blob(draw, [Ell(px - 0.7, ey, 2.9, 1.9), Ell(px + 1.6, ey + 0.3, 2.0, 1.5)], (253, 253, 250), sh=None, lw=0.5, line_color=(150, 152, 176))
    cel(draw, Ell(px + 0.1, ey - 0.2, 1.5, 1.15), (255, 190, 50), sh=None, lw=0.5, line_color=(214, 130, 30))
    Ell(px - 0.3, ey - 0.6, 0.45, 0.4).draw(draw, fill=(255, 250, 220))
    if steam is not None:
        s = steam
        puff(draw, px + 0.6 + s * 0.5, py - 4.6 - s * 0.6, 2.0 + s * 0.2, CHEF_STEAM, strength=0.7, drift=0.4 + s * 0.4)
    return px, py


def _chef_bow(draw, x, y, sides, ph, k=1.0):
    """The apron's strings tied behind him: a loop and a tail on each of `sides`."""
    soft = shade(CHEF_APRON, 2.0)
    for s in sides:
        cel(draw, Limb([(x + s * 0.6, y + 0.6), (x + s * 2.0, y + 4.8 + ph * s * 0.6)], [1.1, 0.8]), CHEF_APRON, sh=None, lw=0.6, line_color=soft)
        cel(draw, Poly([(x, y - 0.4), (x + s * 4.0 * k, y - 2.3 * k), (x + s * 4.4 * k, y + 0.2), (x + s * 3.6 * k, y + 1.8 * k), (x, y + 0.6)]),
            lit(CHEF_APRON, 0.4),
            sh=None, lw=0.6, line_color=soft)
    cel(draw, Ell(x, y, 1.2, 1.2), CHEF_APRON, sh=None, lw=0.6, line_color=soft)


def _chef_cleaver(draw, at, ang, edge=1, glint=None, hot=False):
    """A butcher's cleaver gripped at `at`, along `ang`: a wooden handle with two brass rivets, and a
    slab of a blade hung off its spine on the `edge` side (+1 or -1 across the handle), its edge a
    bright bevel, a hole at its far corner. `glint` (0 to 1) puts a twinkle that far along the edge;
    `hot` lights the edge with the flambe, in the chop."""
    x, y = at
    e = float(edge)

    def at_(pts):
        return xform([(u, v * e) for (u, v) in pts], x, y, ang)

    cel(draw, Limb(at_([(-4.0, 0.0), (1.4, 0.0)]), [1.3, 1.2], cap0=True), CHEF_HANDLE, sh=None, lw=0.8)
    for u in (-2.6, -0.4):
        q = at_([(u, 0.0)])[0]
        Ell(q[0], q[1], 0.55, 0.55).draw(draw, fill=CHEF_BRASS)
    slab = [(0.9, -1.6), (11.2, -1.8), (11.8, 4.8), (10.8, 6.2), (4.4, 6.3), (1.6, 5.6), (0.9, 2.4)]
    body = Poly(at_(slab))
    edge_band = Poly(at_([(-1.0, 4.7), (13.0, 4.5), (13.0, 7.0), (-1.0, 7.0)]))
    spine = Poly(at_([(-1.0, -2.2), (13.0, -2.4), (13.0, -0.7), (-1.0, -0.6)]))
    cel(draw, body, CHEF_STEEL, sh=None, lw=0.9,
        regions=[(spine, shade(CHEF_STEEL, 0.9)), (edge_band, (255, 214, 150) if hot else CHEF_EDGE)])
    hole = at_([(9.2, 0.6)])[0]
    cel(draw, Ell(hole[0], hole[1], 1.0, 1.0), shade(CHEF_STEEL, 1.8), sh=None, lw=0.5)
    g = at_([(3.4, 1.8)])[0]
    Ell(g[0], g[1], 1.0, 0.7).draw(draw, fill=lit(CHEF_STEEL, 1.2))
    if glint is not None:
        q = at_([(2.4 + 8.0 * glint, 5.4)])[0]
        sparkle(draw, q[0], q[1], 2.6, (255, 255, 255))


def _chef_arm(r, draw, side, at, stretch=1.4):
    """A white sleeve to a hand at `at`, a turned-back cuff at the wrist."""
    s, e, w, h = arm_to(r, side, at[0], at[1], stretch)
    near = r.near(side)
    aw = 2.2 * 1.08
    cel(draw, Limb([s, e, w], [aw, aw * 0.92, aw * 0.86]), CHEF_WHITE if near else shade(CHEF_WHITE, 0.6), sh=(0.8, 0.4),
        tone=CHEF_SHADE if near else None)
    cuff = (e[0] + (w[0] - e[0]) * 0.72, e[1] + (w[1] - e[1]) * 0.72)
    cel(draw, Ell(cuff[0], cuff[1], aw * 1.05, aw * 0.8), CHEF_SHADE if near else shade(CHEF_SHADE, 0.6), sh=None, lw=0.7)
    return h


def _chef_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.2, 2.2), CHEF_SKIN if r.near(side) else shade(CHEF_SKIN, 0.5), sh=(0.6, 0.6))


def draw_chef(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.08, head=0.94, main=0)     # he places his own arms
    p, d, cx, sy, b = r.pose, r.d, r.cx, r.sh_y, r.breath
    hs = _hold_side(r)                  # the cleaver's hand: the near one in profile
    os_ = -hs                           # the pan's
    base = r.base_y
    sway = r.wind * 0.8
    hem = base - 5.6
    band = shade(CHEF_APRON, 1.1)
    glint = (None, 0.3, 0.75)[p.t] if p.idle else None
    steam = p.t if not p.acting else None
    walk = p.kind == "walk"

    # --- the cleaver's hand, its angle and which way its edge faces; the pan's hand and its angle ---
    arc, beyond = None, False
    if d:
        e = d
        if p.ready:
            hand, ang = (cx - d * 6.6, sy - 4.4), -90 - d * 24
            pan, p_ang = (cx + d * 6.6, sy + 5.4), (-20 if d > 0 else -160)
        elif p.strike:
            hand, ang = (cx + d * 8.8, sy + 4.6), (22 if d > 0 else 158)
            pan, p_ang = (cx - d * 3.4, r.waist_y + 3.0), (150 if d > 0 else 30)
            arc = (cx + d * 6.4, sy + 1.4, 14.0, 1.0) + ((296, 386) if d > 0 else (244, 154))
        else:
            # the cleaver down at his side, its blade back along his leg; the pan out before him
            hand, ang = (cx + d * 2.2, r.hip_y - 2.6 - b * 0.5), (90 + d * (34 - b * 4))
            pan, p_ang = (cx + d * 6.4, r.waist_y + 0.8 - b * 0.4), (-8 if d > 0 else -172)
    else:
        e = hs
        if p.ready:
            if r.back:
                hand, ang = (cx + hs * (r.sh_w + 4.4), sy - 5.4), -90 + hs * 14
            else:
                hand, ang = (cx + hs * (r.sh_w + 5.0), sy - 6.0), -90 + hs * 10
            pan, p_ang = (cx + os_ * (r.sh_w + 3.0), sy + 1.4), (-90 + os_ * 34)
        elif p.strike:
            if r.back:
                hand, ang = (cx + hs * (r.sh_w + 2.8), sy + 3.6), (90 + 24 if hs < 0 else 90 - 24)
                # from behind the chop lands beyond him: its arc out to the cleaver's side, not over his head
                arc = (cx + hs * 3.0, sy + 1.0, 16.0, 1.0) + ((262, 128) if hs < 0 else (278, 52))
                beyond = True
            else:
                hand, ang = (cx + hs * 2.6, r.waist_y + 1.6), 90 + hs * 38
                arc = (cx + hs * 3.0, sy + 2.0, 15.6, 1.0) + ((-62, 96) if hs > 0 else (242, 84))
            pan, p_ang = (cx + os_ * (r.sh_w + 2.4), r.hip_y - 4.6), (-90 + os_ * 56)
        else:
            hand, ang = (cx + hs * (r.sh_w + 2.4), r.hip_y - 3.4 - b * 0.6), -90 + hs * (52 - b * 4)
            pan, p_ang = (cx + os_ * (r.sh_w + 2.0), r.hip_y - 2.0 - b * 0.4), (-90 + os_ * 66)
    if walk and p.walking:
        pan = (pan[0], pan[1] - r.ph * (d or os_) * 0.6)

    def cleaver():
        _chef_cleaver(draw, hand, ang, edge=e, glint=glint, hot=p.strike)

    def fire_arc():
        if arc is None:
            return
        slash(draw, arc[0], arc[1], arc[2], arc[4], arc[5], CHEF_FLAME, width=4.6, squash=arc[3], rim=CHEF_FLAME_RIM)

    def pan_now():
        _chef_pan(draw, pan[0], pan[1], p_ang, steam=steam)

    # --- behind him ---
    if beyond:
        fire_arc()
        cleaver()
    if d:
        ph_ = _chef_arm(r, draw, -d, pan)
        pan_now()
        _chef_hand(r, draw, -d, ph_)
    if r.back:
        # from behind the apron's edges show either side of his legs
        for s in (-1, 1):
            cel(draw, Poly([(cx + s * 4.0, r.waist_y + 1.0), (cx + s * (r.hip_w + 0.5), r.waist_y + 1.0), (cx + s * (r.hip_w + 1.3) + sway, hem),
                            (cx + s * 4.0 + sway, hem)]), shade(CHEF_APRON, 0.8), sh=None)
    rig_legs(r, draw, (70, 70, 84), (40, 36, 44))
    rig_torso(r, draw, CHEF_WHITE)
    if not r.back:
        # the double-breasted jacket's two rows of brass buttons, and a red neckerchief
        for k in range(2):
            for s in ((-1, 1) if not d else (1,)):
                cel(draw, Ell(cx + s * 2.3 + d * 2.0, sy + 2.8 + k * 2.5, 0.95, 0.95), CHEF_BRASS, sh=None, lw=0.5)
        cel(draw, Poly([(cx - 3.8 + d * 1.4, sy - 2.4), (cx + 3.8 + d * 1.4, sy - 2.4), (cx + d * 1.4, sy + 1.9)]), CHEF_RED, sh=None, lw=0.6)
    # the waist apron, a leather belt over its band, and its strings
    wy = r.waist_y + 0.4
    if d:
        cel(draw, Poly([(cx - d * 1.6, wy), (cx + d * 5.0, wy), (cx + d * (6.0 + sway), hem), (cx - d * (2.6 - sway), hem)]), CHEF_APRON, sh=(0.8, 0.5))
        cel(draw, RRect(cx - 4.7, wy - 0.2, cx + 4.9, wy + 1.9, 0.5), CHEF_BELT, sh=None, lw=0.7)
        cel(draw, RRect(cx + d * 3.2 - 1.1, wy - 0.4, cx + d * 3.2 + 1.1, wy + 2.1, 0.4), CHEF_BRASS, sh=None, lw=0.5)
        _chef_bow(draw, cx - d * 5.0, wy + 0.9, (-d,), r.ph, 0.8)
    elif r.back:
        cel(draw, RRect(cx - r.hip_w - 0.5, wy - 0.2, cx + r.hip_w + 0.5, wy + 1.9, 0.5), CHEF_BELT, sh=None, lw=0.7)
        _chef_bow(draw, cx, wy + 1.0, (-1, 1), r.wind)
    else:
        cel(draw, Poly([(cx - r.hip_w - 0.5, wy), (cx + r.hip_w + 0.5, wy), (cx + r.hip_w + 1.5 + sway, hem), (cx - r.hip_w - 1.5 + sway, hem)]),
            CHEF_APRON, sh=(1.0, 0.6), regions=[(RRect(cx - 14.0, wy + 2.0, cx + 14.0, wy + 2.8, 0.1), band)])
        cel(draw, RRect(cx - r.hip_w - 0.5, wy - 0.2, cx + r.hip_w + 0.5, wy + 1.9, 0.5), CHEF_BELT, sh=None, lw=0.7)
        cel(draw, RRect(cx - 1.4, wy - 0.5, cx + 1.4, wy + 2.2, 0.5), CHEF_BRASS, sh=None, lw=0.6)
        Ell(cx, wy + 0.85, 0.6, 0.6).draw(draw, fill=CHEF_RED)
    if not d:
        ph_ = _chef_arm(r, draw, os_, pan)
    hh = _chef_arm(r, draw, hs, hand, stretch=1.5)
    # the neckerchief's knot, at the back of his neck
    if d or r.back:
        kx, ky = (cx, sy - 1.2) if r.back else (cx - d * 4.6, sy - 1.6)
        for s in ((-1, 1) if r.back else (-d,)):
            cel(draw, Poly([(kx, ky - 0.6), (kx + s * 3.2, ky + 2.6 + r.wind * s * 0.4), (kx + s * 0.6, ky + 2.2)]), CHEF_RED, sh=None, lw=0.6)
        cel(draw, Ell(kx, ky, 1.3, 1.2), CHEF_RED, sh=None, lw=0.6)
    head_skull(r, draw, CHEF_SKIN)
    hx, hy = r.hx, r.head_cy
    if not r.back:
        mood = "sharp" if p.acting else "bright"
        mouth = "open" if p.strike else ("set" if p.ready else "smile")
        head_face(r, draw, CHEF_SKIN, iris=(90, 70, 60), mood=mood, mouth=mouth, brows=True, brow_color=(90, 60, 50),
                  tilt=0.6 if p.acting else 0.0)
        # a curled moustache, its ends up in a blow
        mx = hx + d * 6.0 if d else hx
        up = 0.8 if p.acting else 0.0
        for s in ((-1, 1) if not d else (d, -d)):
            cel(draw, Limb([(mx, hy + 6.4), (mx + s * 2.4, hy + 6.8 - up * 0.3), (mx + s * 3.8, hy + 5.6 - up)], [0.9, 0.9, 0.4]), (90, 60, 50), sh=None)
    rig_hair(r, draw, CHEF_HAIR, CHEF_HAIR_SIDE if d else "short", hat=True, skin=CHEF_SKIN)
    _chef_toque(r, draw)
    # --- in his hands ---
    if not d:
        pan_now()
        _chef_hand(r, draw, os_, ph_)
    if not beyond:
        fire_arc()
        cleaver()
    _chef_hand(r, draw, hs, hh)


# ===================================================================
# MUSICIAN (108) -- a punk war drummer: spiky pink hair, a long black coat, a drum
#
# A performer in a fantasy MMO's dress for one, and not the Bard again (his lute
# played across his chest, his beret and plume, his gold notes): a drummer who
# plays rock as war drums are played. Spiky pink hair under a black bandana
# knotted behind; a long black leather coat to the shins, split behind, lined
# in hot pink and turned back at the cuffs; a spiked leather pauldron studded
# in steel; tall black boots. Strapped at his waist a cherry-red drum, steel
# rimmed and corded, its head toward the sky, and a stick in each hand. (A
# violin under his chin was tried first: at the game's size it was a red stick
# with a hand on its end.)
# Standing, he keeps the beat: one stick and then the other lifts off the
# drumhead and back, a note swells beside his head (never over his face), and
# the bandana's tails stir. To attack he raises both sticks high beside his
# head ("ready") and brings them down on the drum together, a flash of pink off
# its head, and the game's power chord goes: a hot-pink pair of quavers inked
# black with a cyan ghost behind them, the waveform they played hanging in the
# air behind ("strike": ahead of him in profile, big and low beside him at us,
# away past his head from behind).
# ===================================================================

MUS_COAT = (44, 38, 56)
MUS_PAD = (92, 84, 112)             # the pauldron's leather: well up from the coat, so it shows on it
MUS_LINING = (255, 84, 176)         # the game's hot pink: the coat's lining, the power chord
MUS_HAIR = (255, 120, 184)
MUS_TEE = (226, 226, 236)
MUS_JEANS = (64, 68, 106)
MUS_BOOT = (36, 32, 44)
MUS_STEEL = (220, 222, 232)
MUS_SHELL = (214, 40, 62)           # the drum's shell: the old guitar's cherry red, apart from his pink
MUS_HEAD = (244, 238, 226)          # the drumhead
MUS_CORD = (226, 200, 152)          # a step under the head's white, or the shell is a candy stick
MUS_STICK = (236, 206, 150)
MUS_STRING = (96, 236, 255)         # the game's cyan ghost
MUS_INK = Fixed(36, 12, 34)         # the power chord's black ink, as the game inks it
MUS_IRIS = (60, 190, 226)
MUS_BANDANA = (40, 34, 48)
# The kit's spiky hair drops its fringe over the near eye in profile: his own keeps it high there
MUS_HAIR_SIDE = dict(HAIR_STYLES["spiky"], fringe=((-0.74, 4.2), (-0.3, 5.3), (0.12, 3.0), (0.54, 2.4), (0.88, 1.8)))


def _mus_drum(draw, x, y, rx, ry, deep, hit=0.0):
    """The drum, the middle of its head at (x, y): a pale head seen from above, a cherry-red shell
    `deep` units under it, a steel rim round the head's near edge and round the shell's foot, and
    cords zigzagging between them. `hit` (0 to 1) lights the head where the sticks land."""
    cel(draw, Poly([(x - rx, y)] + arc_pts(x, y + deep, rx, ry, 180, 0, 16) + [(x + rx, y)]), MUS_SHELL, sh=(1.0, 0.0), hi=(0.7, 0.0))
    # the cords between the rims
    n = 4
    pts = []
    for i in range(n + 1):
        a = math.radians(180 - 180.0 * (i + 0.5) / (n + 1))
        top = (x + rx * 0.97 * math.cos(a), y + ry * math.sin(a) + 1.4)
        bot = (x + rx * 0.97 * math.cos(a + 0.24), y + deep + ry * math.sin(a + 0.24) - 1.4)
        pts += [top, bot]
    stroke(draw, pts[:-1], 0.6, MUS_CORD)
    # the foot's rim and the head's
    cel(draw, Poly(arc_pts(x, y + deep - 0.4, rx + 0.3, ry + 0.3, 0, 180, 16) + arc_pts(x, y + deep - 1.7, rx + 0.1, ry, 180, 0, 16)),
        MUS_STEEL, sh=None, lw=0.6)
    cel(draw, Ell(x, y, rx + 0.4, ry + 0.4), MUS_STEEL, sh=None, lw=0.7)
    cel(draw, Ell(x, y - 0.2, rx - 0.6, ry - 0.5), MUS_HEAD, sh=(0.0, -0.6), tone=shade(MUS_HEAD, 0.6), lw=0.5)
    if hit:
        glow(draw, x, y - 0.3, rx * 0.8, MUS_LINING, strength=0.5 * hit, squash=ry / rx)


def _mus_stick(draw, at, ang, length=11.5, tip=MUS_LINING):
    """A drumstick gripped at `at`, along `ang`: pale wood, its butt behind the hand, a pink bead."""
    cel(draw, Limb(xform([(-2.4, 0.0), (length, 0.0)], at[0], at[1], ang), [0.85, 0.6], cap0=True), MUS_STICK, sh=None, lw=0.6)
    b = xform([(length, 0.0)], at[0], at[1], ang)[0]
    cel(draw, Ell(b[0], b[1], 1.1, 1.0), tip, sh=None, lw=0.5)
    return b


def _mus_bandana(r, draw):
    """A black bandana across his brow under the spikes, knotted at the back of his head, its two
    tails stirring: one broad and one a stub (two ends alike from one knot were a hoop)."""
    hx, hy, rx, d = r.hx, r.head_cy, r.head_rx, r.d
    sw = r.wind
    y0 = hy - 5.6
    if r.back:
        band = arc_pts(hx, y0 - 1.0, rx + 0.5, 4.6, 0, 180, 14)
        cel(draw, Poly(band + arc_pts(hx, y0 - 3.4, rx + 0.5, 4.6, 180, 0, 14)), MUS_BANDANA, sh=(0.0, 0.5), lw=0.7)
        kx, ky = hx + 2.4, y0 + 2.4
        # one broad tail, cut square, falling in a slow wave toward his shoulder, and a stub
        tail = [(kx - 0.6, ky), (kx + 2.2 + sw * 0.4, ky + 4.2), (kx + 2.6 + sw, ky + 8.8), (kx + 5.2 + sw, ky + 8.0),
                (kx + 4.4 + sw * 0.6, ky + 3.6), (kx + 1.6, ky - 0.6)]
        cel(draw, Poly(tail), MUS_BANDANA, sh=(0.5, 0.0), lw=0.7)
        cel(draw, Poly([(kx - 0.4, ky - 0.4), (kx - 3.2, ky + 2.4), (kx - 1.6, ky + 3.2), (kx + 0.4, ky + 0.6)]), MUS_BANDANA, sh=None, lw=0.6)
        cel(draw, Ell(kx, ky, 1.6, 1.4), shade(MUS_BANDANA, 0.4), sh=None, lw=0.6)
        return
    if d:
        cel(draw, Poly([(hx - d * (rx * 0.62), y0 + 1.0), (hx + d * (rx + 0.6), y0 - 0.6), (hx + d * (rx + 0.6), y0 + 1.8),
                        (hx - d * (rx * 0.62), y0 + 3.6)]), MUS_BANDANA, sh=(0.0, 0.5), lw=0.7)
        kx, ky = hx - d * (rx * 0.66), y0 + 2.4
        cel(draw, Poly([(kx, ky - 0.6), (kx - d * (3.2 + sw * 0.6), ky + 2.2), (kx - d * (5.6 + sw), ky + 3.6 + sw * 0.3),
                        (kx - d * (4.6 + sw), ky + 5.8), (kx - d * (2.0 + sw * 0.5), ky + 4.4), (kx + d * 0.6, ky + 1.6)]),
            MUS_BANDANA, sh=None, lw=0.7)
        cel(draw, Ell(kx, ky, 1.4, 1.3), shade(MUS_BANDANA, 0.4), sh=None, lw=0.6)
        return
    cel(draw, Poly([(hx - rx - 0.4, y0 + 0.6), (hx, y0 - 0.6), (hx + rx + 0.4, y0 + 0.6), (hx + rx + 0.4, y0 + 2.8), (hx, y0 + 1.8),
                    (hx - rx - 0.4, y0 + 2.8)]), MUS_BANDANA, sh=(0.0, 0.5), lw=0.7)
    # a pink stud on its front
    cel(draw, Ell(hx + 3.2, y0 + 0.9, 0.8, 0.7), MUS_LINING, sh=None, lw=0.4)


def _mus_quaver(draw, x, y, k=1.0, flip=1.0, col=MUS_LINING):
    """A single eighth note, its head on (x, y): a tilted head, a stem and a flag flying back
    (`flip` -1 mirrors it, so in profile the flag flies behind), inked as the game inks its notes."""
    s = flip
    head = Poly(rot_pts(arc_pts(x, y, 1.9 * k, 1.4 * k, 0, 360, 14)[:-1], x, y, -22))
    stem = Poly([(x + s * 1.15 * k, y - 0.3 * k), (x + s * 1.15 * k, y - 6.4 * k), (x + s * 2.05 * k, y - 6.4 * k), (x + s * 2.05 * k, y - 0.6 * k)])
    flag = Poly([(x + s * 1.6 * k, y - 6.4 * k), (x + s * 4.4 * k, y - 3.8 * k), (x + s * 4.0 * k, y - 2.4 * k),
                 (x + s * 2.4 * k, y - 4.0 * k), (x + s * 1.6 * k, y - 4.2 * k)])
    blob(draw, [head, stem, flag], col, sh=None, line_color=MUS_INK, lw=0.7)


def _mus_chord(draw, x, y, k=1.0, flip=1.0, ghost=True):
    """The game's power chord: a beamed pair of quavers in hot pink, inked black, a cyan ghost of
    them a step behind (`flip` the side the ghost trails to)."""
    def shapes(ox, oy):
        h1 = Poly(rot_pts(arc_pts(ox - 2.7 * k, oy + 1.0 * k, 1.9 * k, 1.4 * k, 0, 360, 14)[:-1], ox - 2.7 * k, oy + 1.0 * k, -22))
        h2 = Poly(rot_pts(arc_pts(ox + 2.5 * k, oy, 1.9 * k, 1.4 * k, 0, 360, 14)[:-1], ox + 2.5 * k, oy, -22))
        s1 = Poly([(ox - 1.6 * k, oy + 0.7 * k), (ox - 1.6 * k, oy - 5.2 * k), (ox - 0.7 * k, oy - 5.3 * k), (ox - 0.7 * k, oy + 0.4 * k)])
        s2 = Poly([(ox + 3.6 * k, oy - 0.3 * k), (ox + 3.6 * k, oy - 6.4 * k), (ox + 4.5 * k, oy - 6.5 * k), (ox + 4.5 * k, oy - 0.6 * k)])
        beam = Poly([(ox - 1.6 * k, oy - 5.2 * k), (ox + 4.5 * k, oy - 6.6 * k), (ox + 4.5 * k, oy - 4.6 * k), (ox - 1.6 * k, oy - 3.2 * k)])
        return [h1, h2, s1, s2, beam]
    if ghost:
        layer = draw.sub()
        for sh_ in shapes(x - flip * 1.8 * k, y + 1.1 * k):
            sh_.draw(layer, fill=MUS_STRING + (200,))
        draw.merge(layer)
    blob(draw, shapes(x, y), MUS_LINING, sh=None, line_color=MUS_INK, lw=0.8)


def _mus_wave(draw, p0, p1, amp=2.4, kinks=4):
    """The waveform the chord leaves hanging behind it: a zigzag of uneven peaks from p0 to p1,
    hot pink on a dark line, its cyan ghost beside it."""
    pts = zigzag(p0, p1, kinks=kinks, amp=amp)
    stroke(draw, [(px_ + 0.7, py_ + 0.6) for (px_, py_) in pts], 1.0, MUS_STRING)
    stroke(draw, pts, 2.2, (70, 18, 60))
    stroke(draw, pts, 1.1, MUS_LINING)


def _mus_arm(r, draw, side, at, stretch=1.4):
    """A black leather sleeve to a hand at `at`, its cuff turned back in pink."""
    s, e, w, h = arm_to(r, side, at[0], at[1], stretch)
    near = r.near(side)
    aw = 2.15
    cel(draw, Limb([s, e, w], [aw, aw * 0.92, aw * 0.88]), MUS_COAT if near else shade(MUS_COAT, 0.6), sh=(0.8, 0.4))
    cuff = (e[0] + (w[0] - e[0]) * 0.78, e[1] + (w[1] - e[1]) * 0.78)
    cel(draw, Ell(cuff[0], cuff[1], aw * 1.05, aw * 0.78), MUS_LINING if near else shade(MUS_LINING, 0.6), sh=None, lw=0.6)
    return h


def _mus_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.2, 2.2), SKIN if r.near(side) else shade(SKIN, 0.5), sh=(0.6, 0.6))


def _mus_coat(r, draw):
    """The long coat: open down the front over the tee head-on (its lapels and inner edges pink),
    a panel to the shins in profile with its lining showing at the front edge, and from behind a
    back to the shins split up to the waist, the lining showing in the split."""
    cx, d, sy = r.cx, r.d, r.sh_y
    hem = r.base_y - 6.6
    sw = r.wind * 0.9
    if d:
        ln = r.lean * 0.8
        back = [(cx - d * 3.4 + ln, sy - 2.6), (cx - d * 4.9 + ln, sy + 0.4), (cx - d * 5.4, r.waist_y + 1.0),
                (cx - d * (7.0 + abs(sw)), hem + 0.4)]
        front = [(cx + d * (5.2 + sw * 0.2), hem), (cx + d * 4.8, r.hip_y - 1.0), (cx + d * 4.6, r.waist_y),
                 (cx + d * 4.4 + ln, sy + 1.4), (cx + d * 2.6 + ln, sy - 2.6)]
        shape = Poly(back + front)
        cel(draw, shape, MUS_COAT, sh=(0.9, 0.5), hi=(0.5, 0.0), regions=[
            (Poly([(cx + d * 3.4, r.waist_y + 1.4), (cx + d * 6.0, r.waist_y + 1.4), (cx + d * (6.2 + sw * 0.2), hem + 1),
                   (cx + d * 3.8, hem + 1)]), MUS_LINING)])
        # a slit up the tail, the lining in it
        cel(draw, Poly([(cx - d * 4.4, r.hip_y + 1.0), (cx - d * (5.0 + abs(sw) * 0.6), hem), (cx - d * (3.6 + abs(sw) * 0.4), hem)]),
            MUS_LINING, sh=None, lw=0.6)
        return
    if r.back:
        w = r.sh_w
        shape = Poly([(cx - w + 0.8, sy - 2.6), (cx + w - 0.8, sy - 2.6), (cx + w + 0.2, sy + 0.6), (cx + w + 0.8, r.waist_y),
                      (cx + w + 2.8 + sw, hem), (cx - w - 2.8 + sw, hem), (cx - w - 0.8, r.waist_y), (cx - w - 0.2, sy + 0.6)])
        cel(draw, shape, MUS_COAT, sh=(1.4, 0.6), hi=(0.6, 0.0))
        # the split up to the waist, the lining in it, and his sigil between the shoulders
        cel(draw, Poly([(cx, r.waist_y + 2.0), (cx + 2.4 + sw, hem), (cx - 2.4 + sw, hem)]), MUS_LINING, sh=None, lw=0.6)
        cel(draw, RRect(cx - r.hip_w - 0.2, r.waist_y + 0.6, cx + r.hip_w + 0.2, r.waist_y + 2.4, 0.5), shade(MUS_COAT, 0.5), sh=None, lw=0.6)
        _mus_quaver(draw, cx - 0.9, sy + 6.8, 0.82, 1.0)
        return
    for s in (-1, 1):
        panel = Poly([(cx + s * 1.6, sy - 2.6), (cx + s * (r.sh_w - 0.8), sy - 2.6), (cx + s * (r.sh_w + 0.2), sy + 0.6),
                      (cx + s * (r.hip_w + 0.6), r.waist_y), (cx + s * (r.hip_w + 2.6) + sw, hem), (cx + s * 3.0 + sw, hem),
                      (cx + s * 2.8, r.hip_y), (cx + s * 2.6, r.waist_y), (cx + s * 3.0, sy + 3.6)])
        cel(draw, panel, MUS_COAT, sh=(1.0, 0.5), hi=(0.5, 0.0), regions=[
            (Poly([(cx + s * 1.2, sy - 3.0), (cx + s * 3.0, sy - 3.0), (cx + s * 4.4, sy + 3.4), (cx + s * 3.6, r.waist_y),
                   (cx + s * 3.9, hem + 1), (cx + s * 2.0, hem + 1), (cx + s * 2.2, r.waist_y), (cx + s * 2.4, sy + 3.6)]), MUS_LINING)])


def _mus_spikes(r, draw, side):
    """The spiked leather pauldron: the kit's plate in a grey-violet leather, rimmed in steel, three
    steel spikes standing off its crown."""
    pauldron(r, draw, side, MUS_PAD, trim=MUS_STEEL, size=1.05, tiers=1)
    sx, sy = r.shoulder(side)
    near = r.near(side)
    if r.d:
        k = 0.86 * 1.05
        px, py = sx - r.d * 0.8, sy + 2.4 * 1.05 - 1.5 * k
        out = -r.d * 0.4
    else:
        k = 1.05
        px, py = sx + side * 1.6 * k, sy - 1.5 * k
        out = side
    for u in (-0.5, 0.05, 0.6):
        bx, by = px + u * 5.2 * k, py - 3.7 * k * math.sqrt(max(0.0, 1.0 - u * u)) + 0.6
        tip = (bx + (u * 1.8 + out * 0.8) * k, by - 3.6 * k)
        cel(draw, Poly([(bx - 1.1 * k, by + 0.4), (bx + 1.1 * k, by + 0.4), tip]), MUS_STEEL if near else shade(MUS_STEEL, 0.6),
            sh=(0.5, 0.0), lw=0.6)


def _mus_strap(r, draw):
    """The drum's strap, studded, over his shoulder and across him (across his back from behind)."""
    cx, d, sy = r.cx, r.d, r.sh_y
    if d:
        pts = [(cx - d * 1.6, sy - 2.2), (cx + d * 3.6, r.waist_y + 0.6)]
    elif r.back:
        pts = [(cx + 4.6, sy - 2.2), (cx - 4.4, r.waist_y + 1.6)]
    else:
        pts = [(cx - 4.6, sy - 2.2), (cx + 4.2, r.waist_y + 0.4)]
    stroke(draw, pts, 2.4, ink(MUS_BANDANA))
    stroke(draw, pts, 1.7, (70, 60, 80))
    for t in (0.2, 0.45, 0.7):
        Ell(pts[0][0] + (pts[1][0] - pts[0][0]) * t, pts[0][1] + (pts[1][1] - pts[0][1]) * t, 0.45, 0.45).draw(draw, fill=MUS_STEEL)


def draw_musician(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.98, main=0)      # he places his own arms
    p, d, cx, sy, b = r.pose, r.d, r.cx, r.sh_y, r.breath
    t = p.t
    walk = p.kind == "walk"
    wy = r.waist_y
    # the drum: before him at the waist head-on, ahead of his belly in profile, behind him from behind
    if d:
        dx, dy, drx, dry, deep = cx + d * 6.6, wy + 0.6, 6.6, 2.6, 6.4
    else:
        dx, dy, drx, dry, deep = cx, wy + 0.8, 8.4, 3.4, 6.8
    if walk and p.walking:
        dy -= abs(r.ph) * 0.3
    pad = 1 if r.back else -1                          # the pauldron: on his right shoulder
    if d:
        pad = d

    # --- the sticks: where each hand is and where each stick points, by pose ---
    # (side, hand, angle) for each stick; head-on both over the drum, in profile the near hand's
    # stick and the far hand's beyond it
    chord, wave, hit = None, None, 0.0
    if d:
        if p.ready:
            sticks = ((-d, (cx - d * 8.6, sy - 3.6), -90 - d * 40), (d, (cx - d * 6.4, sy - 1.2), -90 - d * 22))
        elif p.strike:
            sticks = ((-d, (cx + d * 5.4, dy - 3.6), (54 if d > 0 else 126)), (d, (cx + d * 3.8, dy - 3.2), (40 if d > 0 else 140)))
            chord = (cx + d * 20.4, sy + 3.0)
            wave = ((cx + d * 13.6, dy - 1.8), (cx + d * 16.6, sy + 3.6))
            hit = 1.0
        else:
            up = ((0.0, 0.0), (2.2, 0.0), (1.2, 2.6))[t] if p.idle else ((0.0, 0.0), (1.6, 0.0), (0.0, 0.0), (0.0, 1.6))[frame]
            sticks = ((-d, (cx + d * 4.6, dy - 3.0 - up[1]), (36 if d > 0 else 144) - d * up[1] * 14),
                      (d, (cx + d * 2.6, dy - 2.6 - up[0]), (30 if d > 0 else 150) - d * up[0] * 14))
    else:
        if p.ready:
            sticks = tuple((s, (cx + s * (r.head_rx + 1.4), sy - 2.6), -90 + s * 24) for s in (-1, 1))
        elif p.strike:
            sticks = tuple((s, (cx + s * 5.0, dy - 3.8), 90 + s * 52) for s in (-1, 1))
            hit = 1.0
            if r.back:
                chord = beside_head(r, -pad, up=5.4, out=2.4)
                wave = ((cx - pad * (r.sh_w + 4.6), sy + 1.6), (chord[0] - pad * 0.4, chord[1] + 4.0))
            else:
                chord = (cx - pad * 0.0 + 11.6, r.base_y - 11.6)
        else:
            lift = ((0.0, 0.0), (2.0, 0.0), (0.6, 2.2))[t] if p.idle else ((0.0, 0.0), (1.6, 0.0), (0.0, 0.0), (0.0, 1.6))[frame]
            sticks = tuple((s, (cx + s * 6.0, dy - 3.4 - lift[0 if s > 0 else 1]), 90 + s * (58 + lift[0 if s > 0 else 1] * 9)) for s in (-1, 1))

    def stick_arm(side, at, ang):
        h = _mus_arm(r, draw, side, at, stretch=1.5)
        _mus_stick(draw, h, ang)
        _mus_hand(r, draw, side, h)

    def blow():
        if chord is None:
            return
        if wave is not None:
            _mus_wave(draw, wave[0], wave[1], amp=2.0 if d else 1.6, kinks=3)
        if r.back:
            _mus_chord(draw, chord[0], chord[1], 0.85, pad)
        elif d:
            _mus_chord(draw, chord[0], chord[1], 1.0, d)
        else:
            # at us: the chord big and low beside him, a flash of pink behind it
            burst(draw, chord[0] + 0.8, chord[1] - 2.4, 7.4, MUS_LINING, points=6, rot=8, fat=1.6, rim=(120, 20, 80))
            _mus_chord(draw, chord[0], chord[1], 1.2, -1.0)

    def drum():
        _mus_drum(draw, dx, dy, drx, dry, deep, hit)
        if hit and not r.back:
            # where the sticks land: a pink flash off the head
            burst(draw, dx + (d * 1.4 if d else 0.0), dy - 1.0, 4.6, MUS_LINING, points=5, rot=-18, fat=1.4, rim=(120, 20, 80))

    def idle_note():
        if not p.idle or t == 0:
            return
        k = (0.0, 0.92, 1.15)[t]
        if d:
            _mus_quaver(draw, r.hx - d * (r.head_rx + 4.2), r.head_cy + 1.4 - t * 0.8, k, -d)
        else:
            s = -pad
            _mus_quaver(draw, r.hx + s * (r.head_rx + 3.6), r.head_cy + 2.0 - t * 0.8, k, float(s))

    # --- behind him ---
    if r.back:
        drum()
        for (s, at, ang) in sticks:
            if not p.ready:
                stick_arm(s, at, ang)
        if p.strike:
            blow()
    elif d:
        s, at, ang = sticks[1] if sticks[1][0] == -d else sticks[0]
        stick_arm(s, at, ang)
    rig_legs(r, draw, MUS_JEANS, MUS_BOOT)
    for side in ((-1, 1) if not d else (-d, d)):
        fx, fy = r.foot(side)
        if r.near(side) and not r.back:
            cel(draw, RRect(fx - 1.2 + d * 0.6, fy - 4.6, fx + 1.2 + d * 0.6, fy - 3.4, 0.3), MUS_STEEL, sh=None, lw=0.5)
    rig_torso(r, draw, MUS_TEE)
    _mus_coat(r, draw)
    _mus_strap(r, draw)
    if r.back:
        _mus_spikes(r, draw, pad)
    elif d:
        _mus_spikes(r, draw, pad)
        drum()
        if not p.ready:
            s, at, ang = sticks[0] if sticks[0][0] == d else sticks[1]
            stick_arm(s, at, ang)
    else:
        drum()
        if not p.ready:
            for (s, at, ang) in sticks:
                stick_arm(s, at, ang)
        _mus_spikes(r, draw, pad)
    # --- the head ---
    expr = "open" if p.strike else ("set" if p.ready else ("grin" if t == 2 else "smirk"))
    rig_head(r, draw, SKIN, hair=MUS_HAIR, style=MUS_HAIR_SIDE if d else "spiky", eye_color=MUS_IRIS, expression=expr, mood="sharp",
             tilt=0.6 if p.acting else 0.0)
    _mus_bandana(r, draw)
    idle_note()
    if p.ready:
        # both sticks raised beside his head, out past his cheeks (behind his nape in profile)
        for (s, at, ang) in sticks:
            stick_arm(s, at, ang)
    if p.strike and not r.back:
        blow()


# ===================================================================
# ASTRONOMER (109) -- a crescent circlet, a starry mantle, a great brass telescope
#
# A stargazer in a fantasy MMO's dress for one: long lilac hair to her
# shoulders under a gold circlet with a crescent moon on her brow, round gold
# spectacles, a royal-blue robe sewn with gold stars, and over it a mantle
# of midnight to her elbows, trimmed in gold, clasped at the throat with a
# gold crescent, gold stars strewn over its back. In her hand a
# great brass telescope, as long as she is from chin to sole, leather-wrapped,
# its lens glinting; over her other palm a ringed planet floats. (Apart from
# the Chronomancer's clock in its ring of gold, the Photon's light and the
# Voidwalker's body of night: she reads the sky through a glass, and what she
# throws is a star.)
# Standing, the planet bobs over her palm, its ring tipping, and a glint runs
# over the telescope's lens. To attack she swings the telescope up and sights
# the sky along it ("ready"), then levels it at her target and a gold star
# shoots out of its mouth on a short tail, little stars about it as the game
# flies them ("strike": ahead of her in profile, low before her at us, away
# past her head from behind).
# ===================================================================

AST_ROBE = (58, 78, 170)            # a royal blue robe...
AST_MANTLE = (36, 32, 78)           # ...under a mantle of midnight: two values, so the mantle reads on it
AST_GOLD = (246, 206, 96)
AST_HAIR = (170, 150, 220)
AST_BRASS = (214, 170, 84)
AST_WRAP = (122, 74, 50)            # the telescope's leather: its middle a dark band, so the brass reads as three tubes
AST_GLASS = (150, 214, 255)
AST_PLANET = (240, 150, 110)
AST_STAR = (255, 208, 70)           # the game's star bolt: a gold star, rimmed deep amber
AST_STAR_RIM = (170, 92, 18)
AST_STAR_FIRE = ((236, 146, 40), (255, 208, 80), (255, 248, 214))
AST_IRIS = (110, 110, 210)
# Long hair to her shoulders only, so the mantle and its constellation show from behind; and in
# profile a fringe that stays off her near eye
AST_HAIR_STYLE = dict(HAIR_STYLES["long"], side=10.0, back=12.6)
AST_HAIR_SIDE = dict(AST_HAIR_STYLE, fringe=((-0.72, 4.0), (-0.28, 5.2), (0.18, 3.0), (0.62, 2.4)))


def _ast_planet(draw, x, y, tilt=-18.0, k=1.0):
    """A ringed planet: the far half of the ring behind the ball, the near half across it."""
    ring = (252, 228, 176)
    stroke(draw, rot_pts(arc_pts(x, y, 4.8 * k, 1.6 * k, 180, 360, 10), x, y, tilt), 1.4, shade(ring, 2.2))
    stroke(draw, rot_pts(arc_pts(x, y, 4.8 * k, 1.6 * k, 180, 360, 10), x, y, tilt), 0.8, shade(ring, 1.2))
    cel(draw, Ell(x, y, 2.7 * k, 2.7 * k), AST_PLANET, sh=(0.6, 0.6), lw=0.7,
        regions=[(Poly(rot_pts([(x - 3.0, y - 0.9), (x + 3.0, y - 0.9), (x + 3.0, y - 0.1), (x - 3.0, y - 0.1)], x, y, tilt)), lit(AST_PLANET, 1.2))])
    stroke(draw, rot_pts(arc_pts(x, y, 4.8 * k, 1.6 * k, 0, 180, 10), x, y, tilt), 1.4, shade(ring, 2.2))
    stroke(draw, rot_pts(arc_pts(x, y, 4.8 * k, 1.6 * k, 0, 180, 10), x, y, tilt), 0.8, ring)


def _ast_scope(draw, at, ang, k=1.0, lens=True, glint=None, flip=1.0):
    """The great telescope gripped at `at` (on its middle tube), its mouth along `ang`: a narrow
    eyepiece behind the hand, a draw-tube, a wide main tube wrapped in leather at its middle, gold
    rings at every joint, and the lens in its mouth. `glint` (0 to 1) runs a twinkle over the lens."""
    x, y = at
    a = math.radians(ang)
    sgn = 1.0 if math.sin(a) - math.cos(a) < 0 else -1.0      # which long side is away from the light

    def seg(u0, u1, hw, col, lw=0.8):
        body = Poly(xform([(u0, -hw), (u1, -hw), (u1, hw), (u0, hw)], x, y, ang, k))
        low = Poly(xform([(u0, sgn * 0.3 * hw), (u1, sgn * 0.3 * hw), (u1, sgn * hw), (u0, sgn * hw)], x, y, ang, k))
        cel(draw, body, col, sh=None, regions=[(low, shade(col, 1.0))], lw=lw)

    seg(-9.6, -4.6, 1.05, AST_BRASS)
    seg(-4.8, 0.8, 1.6, AST_BRASS)
    main = Poly(xform([(0.6, -2.1), (10.0, -2.9), (10.0, 2.9), (0.6, 2.1)], x, y, ang, k))
    cel(draw, main, AST_BRASS, sh=None, lw=0.8,
        regions=[(Poly(xform([(0.0, sgn * 0.6), (10.4, sgn * 0.9), (10.4, sgn * 3.2), (0.0, sgn * 3.2)], x, y, ang, k)), shade(AST_BRASS, 1.0)),
                 (Poly(xform([(3.4, -3.4), (6.0, -3.4), (6.0, 3.4), (3.4, 3.4)], x, y, ang, k)), AST_WRAP)])
    for u, hw in ((-9.6, 1.4), (-4.7, 1.95), (0.7, 2.5)):
        seg(u - 0.55, u + 0.55, hw, AST_GOLD, 0.6)
    # the mouth: a flared gold cell round the glass
    cel(draw, Poly(xform([(9.6, -3.0), (11.6, -3.7), (11.6, 3.7), (9.6, 3.0)], x, y, ang, k)), AST_GOLD, sh=None, lw=0.7)
    stroke(draw, xform([(6.8, -sgn * 1.7), (9.4, -sgn * 2.0)], x, y, ang, k), 0.6, lit(AST_BRASS, 1.6))
    if lens:
        cel(draw, Poly(xform(arc_pts(11.6, 0.0, 1.3, 3.3, 0, 360, 18)[:-1], x, y, ang, k)), AST_GLASS, sh=None, lw=0.7,
            line_color=shade(AST_BRASS, 2.6))
        g = xform([(11.8, -sgn * 1.2)], x, y, ang, k)[0]
        Ell(g[0], g[1], 0.7, 0.7).draw(draw, fill=(255, 255, 255))
        if glint is not None:
            q = xform([(12.2, -sgn * (3.0 - 5.0 * glint))], x, y, ang, k)[0]
            sparkle(draw, q[0], q[1], 2.5, (255, 250, 210))
    return xform([(12.0, 0.0)], x, y, ang, k)[0]


def _ast_star(draw, x, y, rad, fly=None, tail=0.0):
    """The star she throws, as the game flies it: a gold star rimmed in amber with a white heart, a
    soft gold light about it, two little stars beside it; flying along `fly` (degrees) it streams a
    short tail of fire `tail` long behind it."""
    glow(draw, x, y, rad * 2.2, AST_STAR, strength=0.6)
    if fly is not None and tail:
        comet(draw, x, y, fly, tail, rad * 0.62, colors=AST_STAR_FIRE, rim=AST_STAR_RIM)
    star(draw, x, y, rad + 0.9, AST_STAR_RIM, points=5, inner=0.5)
    star(draw, x, y, rad, AST_STAR, points=5, inner=0.5)
    Ell(x - rad * 0.1, y - rad * 0.05, rad * 0.32, rad * 0.32).draw(draw, fill=(255, 252, 230))
    for (u, v, s) in ((1.2, -0.95, 1.4), (-1.15, 0.95, 1.2)):
        sparkle(draw, x + u * rad, y + v * rad, s, AST_STAR)


def _ast_mantle(r, draw):
    """The mantle: royal blue to her elbows, its hem trimmed in gold, open at the front over the robe
    and clasped at the throat with a gold crescent; across its back a constellation in gold."""
    cx, d, sy, wy = r.cx, r.d, r.sh_y, r.waist_y
    sw = r.wind * 0.6
    if d:
        ln = r.lean * 0.8
        shape = Poly([(cx + d * 3.0 + ln, sy - 2.8), (cx + d * 5.0 + ln, sy - 0.6), (cx + d * 5.4, wy - 1.6),
                      (cx + d * 1.0, wy - 0.4), (cx - d * (5.6 + abs(sw) * 0.5), wy - 0.6), (cx - d * 5.4 + ln, sy - 0.2),
                      (cx - d * 3.0 + ln, sy - 2.8)])
        hem = [(cx + d * 5.6, wy - 2.2), (cx + d * 5.4, wy - 1.0), (cx + d * 1.0, wy + 0.4), (cx - d * (5.8 + abs(sw) * 0.5), wy + 0.2),
               (cx - d * (5.8 + abs(sw) * 0.5), wy - 1.4), (cx + d * 1.0, wy - 1.0)]
        cel(draw, shape, AST_MANTLE, sh=(0.9, 0.6), hi=(0.5, 0.0), regions=[(Poly(hem), AST_GOLD)])
        return
    w = r.sh_w
    if r.back:
        shape = Poly([(cx - w + 0.4, sy - 2.8), (cx + w - 0.4, sy - 2.8), (cx + w + 1.8, sy - 0.2), (cx + w + 2.8 + sw, wy - 0.6),
                      (cx + sw, wy + 1.4), (cx - w - 2.8 + sw, wy - 0.6), (cx - w - 1.8, sy - 0.2)])
        hem = Poly([(cx + w + 3.4 + sw, wy - 1.9), (cx + sw, wy + 0.0), (cx - w - 3.4 + sw, wy - 1.9), (cx - w - 3.4 + sw, wy + 2.0),
                    (cx + w + 3.4 + sw, wy + 2.0)])
        cel(draw, shape, AST_MANTLE, sh=(1.2, 0.6), hi=(0.5, 0.0), regions=[(hem, AST_GOLD)])
        # gold stars strewn over it, one big
        for (u, v, kk) in ((-3.6, 3.0, 1.2), (2.8, 2.4, 2.0), (-1.0, 6.4, 1.5), (4.4, 6.0, 1.0)):
            star(draw, cx + u + sw * 0.4, sy + v, kk, AST_GOLD)
        return
    for s in (-1, 1):
        half = Poly([(cx + s * 0.4, sy - 2.8), (cx + s * (w - 0.4), sy - 2.8), (cx + s * (w + 1.8), sy - 0.2),
                     (cx + s * (w + 2.8) + sw, wy - 0.6), (cx + s * (w - 0.4) + sw, wy + 0.4), (cx + s * 2.6, sy + 3.0)])
        hem = Poly([(cx + s * (w + 3.4) + sw, wy - 1.8), (cx + s * (w - 0.4) + sw, wy - 0.8), (cx + s * 2.0, sy + 2.0),
                    (cx + s * 1.4, sy + 4.0), (cx + s * (w - 0.4) + sw, wy + 2.0), (cx + s * (w + 3.4) + sw, wy + 2.0)])
        cel(draw, half, AST_MANTLE, sh=(1.0, 0.6), hi=(0.5, 0.0), regions=[(hem, AST_GOLD)])
    # the crescent clasp at her throat
    layer = draw.sub()
    cel(layer, Ell(cx, sy - 1.2, 2.2, 2.2), AST_GOLD, sh=None, lw=0.6)
    Ell(cx + 1.1, sy - 1.9, 1.8, 1.8).draw(layer, fill=CLEAR)
    draw.merge(layer)


def _ast_arm(r, draw, side, at, stretch=1.45):
    """A navy sleeve with a gold cuff to a hand at `at`."""
    s, e, w, h = arm_to(r, side, at[0], at[1], stretch)
    near = r.near(side)
    aw = 2.1
    cel(draw, Limb([s, e, w], [aw, aw * 0.94, aw * 1.05]), AST_ROBE if near else shade(AST_ROBE, 0.6), sh=(0.8, 0.4))
    cel(draw, Ell(w[0], w[1] + 0.1, aw * 1.15, 1.0), AST_GOLD if near else shade(AST_GOLD, 0.6), sh=None, lw=0.6)
    return h


def _ast_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.2, 2.2), SKIN if r.near(side) else shade(SKIN, 0.5), sh=(0.6, 0.6))


def draw_astronomer(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.96, main=0)       # she places her own arms
    p, d, cx, sy, b = r.pose, r.d, r.cx, r.sh_y, r.breath
    t = p.t
    hs = _hold_side(r)                  # the telescope's hand: the near one in profile
    os_ = -hs if not d else -d          # the planet's palm
    walk = p.kind == "walk"
    glint = (None, 0.2, 0.8)[t] if p.idle else None
    bob = (0.0, -0.7, -1.3)[t] if p.idle else ([0.0, -0.6, 0.0, 0.6][frame] if walk else 0.0)
    tilt = (-18.0, -25.0, -32.0)[t] if p.idle else -18.0

    # --- the telescope: its hand, its angle and how foreshortened; the other hand; the star ---
    k, star_at, fly, two = 1.0, None, None, None
    if d:
        if p.ready:
            hand, ang = (cx + d * 7.2, sy + 1.8), (-50 if d > 0 else -130)
            two = second_grip(hand, ang, 6.0)
        elif p.strike:
            hand, ang, k = (cx + d * 5.6, sy + 3.0), (-6 if d > 0 else -174), 0.84
            two = second_grip(hand, ang, 5.0)
            star_at, fly = (cx + d * 19.6, sy + 1.6), (0 if d > 0 else 180)
        else:
            hand, ang = (cx + d * 5.0, r.hip_y - 2.2 - b * 0.5), (-40 if d > 0 else -140) - d * b * 3
    else:
        if p.ready:
            hand, ang = (cx + hs * (r.sh_w + 3.4), sy - 2.4), -90 + hs * 22
            two = second_grip(hand, ang, 7.0)
        elif p.strike:
            if r.back:
                hand, ang, k = (cx + hs * (r.sh_w + 2.8), sy + 0.4), -90 + hs * 30, 0.8
                two = second_grip(hand, ang, 5.0)
                star_at = beside_head(r, hs, up=7.4, out=3.4)
                fly = -90 + hs * 30
            else:
                # levelled at us: short, pointed down and out, the star off its mouth, low before her
                hand, ang, k = (cx + hs * 4.6, sy + 1.6), 90 - hs * 36, 0.62
                two = second_grip(hand, ang, 3.6)
                star_at = (cx + hs * 12.6, r.base_y - 7.4)
        else:
            hand, ang = (cx + hs * (r.sh_w + 2.2), r.hip_y - 4.0 - b * 0.6), -90 + hs * (42 - b * 3)
    # the planet over her free palm, out at her side (behind her in profile), bobbing
    if d:
        palm = (cx - d * 5.8, r.waist_y + 1.4 - b * 0.4)
        planet = (cx - d * 14.6, sy + 0.8 + bob)
    else:
        palm = (cx + os_ * (r.sh_w + 3.0), r.waist_y - 0.6 - b * 0.4)
        planet = (cx + os_ * 15.0, sy + 1.0 + bob)
    if two is not None:
        planet = (planet[0], planet[1] + 0.6)

    def scope():
        _ast_scope(draw, hand, ang, k, lens=not r.back, glint=glint)

    def blow():
        if star_at is None:
            return
        if r.back:
            _ast_star(draw, star_at[0], star_at[1], 2.8, fly, 5.0)
        elif d:
            _ast_star(draw, star_at[0], star_at[1], 3.2, fly, 6.4)
        else:
            # at us: the star seen end on, big and low before her, its flare about it
            burst(draw, star_at[0], star_at[1], 8.2, AST_STAR, points=4, rot=45, rim=AST_STAR_RIM, fat=1.3)
            _ast_star(draw, star_at[0], star_at[1], 4.6)

    def planet_now():
        _ast_planet(draw, planet[0], planet[1], tilt)

    # --- behind her ---
    rig_hair(r, draw, AST_HAIR, AST_HAIR_SIDE if d else AST_HAIR_STYLE, layer="back")
    h_off = None
    if d:
        # the far arm: to the telescope's eyepiece in a blow, else her palm and the planet behind her
        h_off = _ast_arm(r, draw, -d, two if two is not None else palm)
        if two is None:
            _ast_hand(r, draw, -d, h_off)
        planet_now()
    if r.back:
        if p.strike:
            blow()
        scope()
    rig_legs(r, draw, shade(AST_ROBE, 1.2), (60, 50, 70))
    # the hem is short enough to show her shoes, so the walk shows
    rig_robe(r, draw, AST_ROBE, trim=AST_GOLD, flare=3.4, hem=r.base_y - 4.2)
    if not r.back:
        for (u, v, kk) in ((-3.4, 9.6, 1.5), (3.6, 12.4, 1.8), (-1.6, 15.2, 1.3)):
            if d and abs(u) > 3.5:
                continue
            star(draw, cx + u + d * 1.0, sy + v, kk, AST_GOLD)
    rig_belt(r, draw, AST_GOLD, buckle=(200, 220, 255))
    _ast_mantle(r, draw)
    if not d:
        h_off = _ast_arm(r, draw, os_, two if two is not None else palm)
    h_tel = _ast_arm(r, draw, hs, hand)
    # --- the head: spectacles, the circlet and its crescent ---
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    e1, e2, ey, _, _ = face_anchor(r)
    head_skull(r, draw, SKIN)
    if not r.back:
        mouth_kind = "open" if p.strike else ("set" if p.ready else "smile")
        head_face(r, draw, SKIN, iris=AST_IRIS, mood="sharp" if p.acting else "bright", mouth=mouth_kind, brows=False)
        if d:
            layer = draw.sub()
            Ell(e1 + d * 0.3, ey, 2.9, 3.1).draw(layer, fill=None, outline=AST_GOLD, width=0.8)
            Ell(e2, ey, 2.1, 3.0).draw(layer, fill=None, outline=AST_GOLD, width=0.8)
            draw.merge(layer)
    rig_hair(r, draw, AST_HAIR, AST_HAIR_SIDE if d else AST_HAIR_STYLE, skin=SKIN)
    if r.back:
        # a gold star clasping her hair at the nape
        star(draw, hx, hy + 10.4, 2.4, AST_GOLD, line=ink(AST_GOLD))
    elif not d:
        layer = draw.sub()
        for ex in (e1, e2):
            Ell(ex, ey, 3.0, 2.9).draw(layer, fill=None, outline=AST_GOLD, width=0.8)
        draw.merge(layer)
        stroke(draw, [(e1 + 2.6, ey - 0.6), (e2 - 2.6, ey - 0.6)], 0.7, AST_GOLD)
    if not r.back:
        # the circlet's crescent on her brow, faintly alight
        mx, my = hx + d * 3.4, hy - ry + 0.4
        glow(draw, mx - 0.8, my + 0.4, 4.0, AST_GOLD, strength=0.3 + 0.15 * t)
        layer = draw.sub()
        cel(layer, Ell(mx, my, 3.8, 3.8), AST_GOLD, sh=None)
        Ell(mx + 1.8, my - 1.2, 3.1, 3.1).draw(layer, fill=CLEAR)
        draw.merge(layer)
    # --- in her hands ---
    if not r.back:
        if p.strike and d:
            blow()
        scope()
    _ast_hand(r, draw, hs, h_tel)
    if two is not None:
        _ast_hand(r, draw, os_, h_off)
        if not d:
            planet_now()
    elif not d:
        _ast_hand(r, draw, os_, h_off)
        planet_now()
    if p.strike and not d and not r.back:
        blow()


# ===================================================================
# RUNESMITH (110) -- a carving chisel, a slate pauldron, a floating runestone
#
# A carver of runes in a fantasy MMO's dress for one, and neither the
# Blacksmith (a forge hammer, a beard, an apron) nor the Earthshaker (fists
# raised to a boulder): orange hair swept back under a bronze circlet set with
# a rune-stone, rune tattoos glowing down his bare forearms, a jerkin of brown
# leather studded in bronze over a cream shirt, one pauldron of slate rimmed in
# bronze with a rune cut in it, a slate-blue cloak with his rune worked large
# on its back. In his hand a carving chisel, its edge alight; at his side,
# afloat, the standing stone he carves, its rune glowing: the stone the game
# throws (a grey slab with a rune of cyan light in it, chips and sparks behind).
# Standing, the stone bobs, and the light runs through his runes in turn, the
# stone's, then the pauldron's and the chisel's edge, and back. To attack he draws the
# stone in before him and sets the chisel to it, the rune blazing ("ready"),
# then flings his arm out and the stone flies at his target on a trail of chips
# and sparks, gone from his side ("strike": ahead of him in profile, big and
# low at us, away past his head from behind).
# ===================================================================

RUNE_CLOAK = (70, 92, 134)
RUNE_GLOW = (100, 232, 255)
RUNE_HOT = (220, 255, 255)          # a rune at its brightest, as the light runs through it
RUNE_GROOVE = (40, 48, 70)          # what a rune is cut into stone with
RUNE_STONE = (146, 150, 166)        # the game's stone: a mid grey, its far bevel shaded and its near one lit
RUNE_SLATE = (104, 112, 136)        # the pauldron: slate, a step under the stone
RUNE_HAIR = (210, 118, 66)
RUNE_LEATHER = (128, 86, 58)
RUNE_SHIRT = (232, 222, 196)
RUNE_BRONZE = (230, 178, 96)        # the one trim metal: the circlet, the pauldron's rim, the studs, the ferrule
RUNE_STEEL = (196, 204, 222)
RUNE_HAIR_STYLE = dict(HAIR_STYLES["swept"], vol=1.4, side=2.6, back=6.0)
# in profile the kit's swept fringe falls over the near eye: his is swept up off it
RUNE_HAIR_SIDE = dict(RUNE_HAIR_STYLE, fringe=((-0.8, 2.4), (-0.4, 3.6), (0.02, 2.6), (0.42, 2.0), (0.84, 1.6)))
RUNE_STONE_PTS = ((-3.4, -7.2), (1.4, -7.8), (4.0, -4.6), (3.8, 4.6), (0.8, 7.0), (-3.4, 5.8), (-4.2, -0.8))


def _rune(draw, x, y, k, col, w=1.2, groove=False):
    """His rune, k units tall: a stave, a bow on its right, a tick on its left. `groove` cuts it
    into stone first: a dark groove with the light lying in it."""
    h = k / 2.0
    lines = ([(x, y - h), (x, y + h)], [(x, y - h), (x + k * 0.34, y - h * 0.36), (x, y + h * 0.2)],
             [(x - k * 0.32, y + h * 0.26), (x, y + h * 0.74)])
    if groove:
        for pts in lines:
            stroke(draw, pts, w + 1.1, RUNE_GROOVE)
    for pts in lines:
        stroke(draw, pts, w, col)


def _rune_stone(draw, x, y, k=1.0, light=RUNE_GLOW, rot=0.0, chip=None):
    """The standing stone, afloat at (x, y): taller than it is wide, a mid grey with its far bevel
    shaded and its near one lit, his rune cut into it and glowing. `chip` (an offset) hangs a chip of
    it underneath."""
    pts = rot_pts([(x + u * k, y + v * k) for (u, v) in RUNE_STONE_PTS], x, y, rot)
    if chip is not None:
        cx2, cy2 = x + chip[0], y + chip[1]
        cel(draw, Poly(rot_pts([(cx2 - 1.5, cy2 - 0.9), (cx2 + 1.2, cy2 - 1.2), (cx2 + 1.6, cy2 + 0.7), (cx2 - 0.6, cy2 + 1.3)], cx2, cy2, rot * 2 + 20)),
            RUNE_STONE, sh=(0.4, 0.4), lw=0.6)
    if light == RUNE_HOT:
        glow(draw, x, y, 9.0 * k, RUNE_GLOW, strength=0.55)
    cel(draw, Poly(pts), RUNE_STONE, sh=(1.1 * k, 1.0 * k), hi=(0.5, 0.5), tone=shade(RUNE_STONE, 1.2))
    _rune(draw, x - 0.2 * k, y - 0.3 * k, 8.0 * k, light, 1.25 * k, groove=True)


def _rune_chisel(draw, at, ang, light=RUNE_GLOW, k=1.0):
    """The carving chisel gripped at `at`, its edge along `ang`: a wooden handle, a bronze ferrule, a
    steel shank flaring to an edge that glows by `light`."""
    x, y = at
    cel(draw, Limb(xform([(-4.4, 0.0), (0.4, 0.0)], x, y, ang, k), [1.25, 1.1], cap0=True), RUNE_LEATHER, sh=None, lw=0.7)
    cel(draw, Poly(xform([(0.2, -1.2), (1.8, -1.2), (1.8, 1.2), (0.2, 1.2)], x, y, ang, k)), RUNE_BRONZE, sh=None, lw=0.6)
    blade_ = Poly(xform([(1.6, -0.75), (7.4, -0.85), (9.6, -1.7), (10.2, 0.0), (9.6, 1.7), (7.4, 0.85), (1.6, 0.75)], x, y, ang, k))
    cel(draw, blade_, RUNE_STEEL, sh=None, lw=0.7,
        regions=[(Poly(xform([(8.4, -2.0), (10.6, -2.0), (10.6, 2.0), (8.4, 2.0)], x, y, ang, k)), light)])
    tip = xform([(10.2, 0.0)], x, y, ang, k)[0]
    if light == RUNE_HOT:
        glow(draw, tip[0], tip[1], 4.6, RUNE_GLOW, strength=0.75)
    return tip


def _rune_arm(r, draw, side, at, light=RUNE_GLOW, stretch=1.45):
    """A bare arm to a hand at `at`, a glowing rune tattoo down it, a leather bracer at the wrist."""
    s, e, w, h = arm_to(r, side, at[0], at[1], stretch)
    near = r.near(side)
    aw = 2.2 * 1.04
    cel(draw, Limb([s, e, w], [aw, aw * 0.92, aw * 0.86]), SKIN_TAN if near else shade(SKIN_TAN, 0.6), sh=(0.8, 0.4))
    if near:
        for (p0, p1, t) in ((s, e, 0.55), (e, w, 0.3)):
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
            stroke(draw, [(p[0] - 1.1, p[1] - 0.9), (p[0], p[1] + 0.5), (p[0] + 1.1, p[1] - 0.9)], 0.85, light)
    cuff = (e[0] + (w[0] - e[0]) * 0.7, e[1] + (w[1] - e[1]) * 0.7)
    cel(draw, Limb([cuff, w], [aw * 1.05, aw * 0.95]), RUNE_LEATHER if near else shade(RUNE_LEATHER, 0.6), sh=(0.5, 0.3), lw=0.7)
    return h


def _rune_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.3, 2.3), SKIN_TAN if r.near(side) else shade(SKIN_TAN, 0.5), sh=(0.6, 0.6))


def _rune_jerkin(r, draw):
    """The leather jerkin over his shirt: open at the throat in a V, bronze studs down its edge."""
    cx, d, sy = r.cx, r.d, r.sh_y
    shape = torso_shape(r, top=sy - 2.0, bottom=r.hip_y + 1.4)
    cel(draw, shape, RUNE_LEATHER, sh=(1.4, 0.8), hi=(0.6, 0.0))
    if r.back:
        return
    if d:
        cel(draw, Poly([(cx + d * 1.6, sy - 2.0), (cx + d * 4.4, sy - 1.4), (cx + d * 3.6, sy + 2.4)]), RUNE_SHIRT, sh=None, lw=0.6)
        for v in (3.6, 6.6, 9.6):
            Ell(cx + d * 3.4, sy + v, 0.55, 0.55).draw(draw, fill=RUNE_BRONZE)
        return
    cel(draw, Poly([(cx - 3.0, sy - 2.0), (cx + 3.0, sy - 2.0), (cx, sy + 3.6)]), RUNE_SHIRT, sh=None, lw=0.6)
    for s in (-1, 1):
        for v in (1.4, 4.4, 7.4):
            Ell(cx + s * (1.0 + (3.6 - v) * -0.35 if v < 3.6 else 1.0), sy + v + 0.6, 0.55, 0.55).draw(draw, fill=RUNE_BRONZE)


def draw_runesmith(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.04, main=0)       # he places his own arms
    p, d, cx, sy, b = r.pose, r.d, r.cx, r.sh_y, r.breath
    t = p.t
    walk = p.kind == "walk"
    hs = _hold_side(r)                  # the chisel's hand: the near one in profile
    os_ = -hs if not d else -d          # the stone's side
    # the light runs through his runes standing: the stone's, the pauldron's, the chisel's, and back
    if p.acting:
        lights = {"stone": RUNE_HOT, "pad": RUNE_HOT, "chisel": RUNE_HOT}
    elif p.idle:
        # (idle plays 0, 4, 5, 4: the stone lit, then the light gone into him, then the stone again)
        hot = ((), ("stone",), ("pad", "chisel"))[t]
        lights = dict((k_, RUNE_HOT if k_ in hot else RUNE_GLOW) for k_ in ("stone", "pad", "chisel"))
    else:
        lights = {"stone": RUNE_GLOW, "pad": RUNE_GLOW, "chisel": RUNE_GLOW}
    bob = -1.0 * b if p.idle else ([0.0, -0.8, -1.2, -0.8][frame] if walk else 0.0)
    turn = (0.0, 4.0, 8.0)[t] if p.idle else 0.0

    # --- the chisel's hand and angle; the stone, by pose ---
    stone, s_k, s_rot, flying, fly = None, 1.0, 0.0, False, None
    off_hand = None
    if d:
        if p.ready:
            # the chisel levelled at his target, and the stone raised behind him, its rune ablaze (drawn in
            # ahead of him and carved, the chisel and the stone at its end were a war hammer)
            stone, s_k, s_rot = (cx - d * 13.6, sy - 7.4), 0.92, -d * 16.0
            hand, ang = (cx + d * 7.4, sy + 0.8), (-6 if d > 0 else -174)
        elif p.strike:
            # the stone flown ahead at head height, the chisel flung down and out under it, apart
            stone, s_k, s_rot, flying, fly = (cx + d * 20.0, sy + 1.0), 0.88, d * 18.0, True, (0 if d > 0 else 180)
            hand, ang = (cx + d * 8.4, sy + 3.2), (42 if d > 0 else 138)
        else:
            stone = (cx - d * 15.6, sy - 5.6 + bob)
            hand, ang = (cx + d * 3.6, r.hip_y - 2.6 - b * 0.4), (100 - d * 30 if d > 0 else 80 - d * 30)
    else:
        if p.ready:
            if r.back:
                stone = (cx + hs * 15.0, sy - 3.4)
                hand, ang = (cx + hs * (r.sh_w + 3.2), sy - 2.2), -90 + hs * 64
            else:
                stone = (cx + os_ * 2.6, sy + 3.0)
                hand, ang = (cx + hs * (r.sh_w + 3.4), sy - 3.0), 90 + hs * 62
        elif p.strike:
            if r.back:
                stone, s_k, flying = beside_head(r, hs, up=6.0, out=3.8), 0.62, True
                fly = -90 + hs * 24
                hand, ang = (cx + hs * (r.sh_w + 3.0), sy + 0.8), -90 + hs * 40
            else:
                # at us: the stone low beside him, tumbling, his other hand flung up from it
                stone, s_k, s_rot, flying = (cx + os_ * 13.6, r.base_y - 9.6), 0.92, os_ * 28.0, True
                hand, ang = (cx + hs * (r.sh_w + 3.2), r.waist_y - 0.6), 90 - hs * 64
                off_hand = (cx + os_ * (r.sh_w + 4.4), sy - 2.6)
        else:
            stone = (cx + os_ * 17.0, sy - 4.6 + bob)
            hand, ang = (cx + hs * (r.sh_w + 2.4), r.hip_y - 2.8 - b * 0.5), 90 - hs * 22
    if stone is not None and not flying and not p.acting:
        s_rot = turn * (os_ if not d else -d)

    def stone_now():
        if stone is None:
            return
        if flying:
            sx_, sy_ = stone
            if r.back:
                # away past his head: a short trail of sparks and chips outward under it
                for (u, v, s_) in ((1.6, 3.4, 1.4), (3.0, 5.6, 1.0)):
                    sparkle(draw, sx_ + hs * u, sy_ + v, s_ * 1.4, RUNE_GLOW)
            elif d:
                # flown ahead: chips of stone and sparks of the rune trailing back, a gap from his hand
                for (u, v, kind) in ((-6.4, -1.6, 0), (-8.8, 1.8, 1), (-11.0, -0.4, 0), (-12.6, 2.4, 1)):
                    q = (sx_ + d * u, sy_ + v)
                    if kind:
                        sparkle(draw, q[0], q[1], 1.8, RUNE_GLOW)
                    else:
                        cel(draw, Poly(rot_pts([(q[0] - 1.0, q[1] - 0.8), (q[0] + 1.0, q[1] - 0.9), (q[0] + 0.8, q[1] + 0.9),
                                                (q[0] - 0.9, q[1] + 0.7)], q[0], q[1], u * 13)), RUNE_STONE, sh=None, lw=0.5)
                for v in (-3.2, 3.0):
                    stroke(draw, [(sx_ - d * 6.0, sy_ + v), (sx_ - d * 9.6, sy_ + v * 1.1)], 0.9, lit(RUNE_GLOW, 0.4))
            else:
                # at us: chips puffed off its back, no flash behind it (a flash behind a rock is a mace)
                for (u, v) in ((-6.4, -5.6), (6.0, -4.8), (-5.0, 5.4)):
                    cel(draw, Poly(rot_pts([(sx_ + u - 1.0, sy_ + v - 0.8), (sx_ + u + 1.0, sy_ + v - 0.9), (sx_ + u + 0.8, sy_ + v + 0.9),
                                            (sx_ + u - 0.9, sy_ + v + 0.7)], sx_ + u, sy_ + v, u * 17)), RUNE_STONE, sh=None, lw=0.5)
                sparkle(draw, sx_ + 7.0, sy_ + 3.6, 2.0, RUNE_GLOW)
                sparkle(draw, sx_ - 7.4, sy_ - 0.8, 1.6, RUNE_GLOW)
            _rune_stone(draw, sx_, sy_, s_k, RUNE_HOT, s_rot)
            return
        chip = None if p.ready else ((-os_ * 1.2 if not d else d * 1.2), 9.6 + [0.0, 0.5, 0.0, -0.5][frame] + b * 0.6)
        _rune_stone(draw, stone[0], stone[1], s_k, lights["stone"], s_rot, chip=chip)
        if p.ready and not r.back:
            # carving: sparks where the chisel bites
            for (u, v) in ((2.6, -3.6), (-2.2, -4.4)):
                sparkle(draw, stone[0] + u, stone[1] + v, 1.6, RUNE_HOT)

    def chisel():
        _rune_chisel(draw, hand, ang, lights["chisel"], k=1.1 if p.acting else 1.2)

    # --- behind him ---
    rig_cape(r, draw, RUNE_CLOAK, layer="under", length=r.base_y - 4.0)
    stone_behind = (d and not p.strike) or r.back
    if stone_behind:
        stone_now()
    h_off = None
    if d:
        h_off = _rune_arm(r, draw, -d, off_hand if off_hand is not None else
                          (cx - d * 2.4, r.hip_y - 2.0 - b * 0.4), lights["pad"])
        if p.ready:
            pass
        else:
            _rune_hand(r, draw, -d, h_off)
    if r.back and p.strike:
        pass
    rig_legs(r, draw, (80, 76, 90), (70, 56, 46))
    rig_torso(r, draw, RUNE_SHIRT)
    _rune_jerkin(r, draw)
    rig_belt(r, draw, (80, 60, 46), buckle=RUNE_BRONZE)
    if not r.back:
        bx, by = cx + d * 3.4, r.waist_y + 2.1
        cel(draw, Poly([(bx, by - 1.0), (bx + 0.9, by), (bx, by + 1.0), (bx - 0.9, by)]), RUNE_GLOW, sh=None, lw=0.4)
    if not d:
        h_off = _rune_arm(r, draw, os_, off_hand if off_hand is not None else
                          (cx + os_ * (r.sh_w + 2.0), r.hip_y - 2.4 - b * 0.4), RUNE_GLOW)
    h_main = _rune_arm(r, draw, hs, hand, lights["chisel"], stretch=1.5)
    # the slate pauldron on his chisel arm, its rune lit in turn
    pauldron(r, draw, hs, RUNE_SLATE, trim=RUNE_BRONZE, size=1.05, tiers=2)
    sxp, syp = r.shoulder(hs)
    if d:
        rx_, ry_ = sxp - d * 0.8, syp + 2.4 * 1.05 - 1.5 * 0.9 - 1.4
    else:
        rx_, ry_ = sxp + hs * 1.7, syp - 1.5 - 1.4
    if r.near(hs):
        if lights["pad"] == RUNE_HOT:
            glow(draw, rx_, ry_, 4.4, RUNE_GLOW, strength=0.6)
        stroke(draw, [(rx_ - 1.4, ry_ - 1.0), (rx_, ry_ + 0.8), (rx_ + 1.4, ry_ - 1.0)], 1.7, RUNE_GROOVE)
        stroke(draw, [(rx_ - 1.4, ry_ - 1.0), (rx_, ry_ + 0.8), (rx_ + 1.4, ry_ - 1.0)], 0.9, lights["pad"])
    # --- the head: swept hair, a bronze circlet with a rune-stone on his brow ---
    expr = "open" if p.strike else ("set" if p.ready else "smirk")
    rig_head(r, draw, SKIN_TAN, hair=RUNE_HAIR, style=RUNE_HAIR_SIDE if d else RUNE_HAIR_STYLE, eye_color=(60, 200, 230),
             expression=expr, mood="sharp", tilt=0.6 if p.acting else 0.0)
    hx, hy, rx = r.hx, r.head_cy, r.head_rx
    if r.back:
        stroke(draw, arc_pts(hx, hy - 4.0, rx + 1.0, 2.0, 0, 180, 12), 1.2, RUNE_BRONZE)
    elif d:
        stroke(draw, [(hx - d * (rx * 0.7), hy - 3.2), (hx + d * (rx + 0.4), hy - 5.2)], 1.2, RUNE_BRONZE)
        gx = hx + d * (rx - 1.0)
        cel(draw, Poly([(gx, hy - 7.2), (gx + 1.5, hy - 5.2), (gx, hy - 3.2), (gx - 1.5, hy - 5.2)]), RUNE_GLOW, sh=None, lw=0.5)
    else:
        stroke(draw, bez((hx - rx - 0.4, hy - 3.6), (hx, hy - 6.8), (hx + rx + 0.4, hy - 3.6), 10), 1.2, RUNE_BRONZE)
        cel(draw, Poly([(hx, hy - 7.8), (hx + 1.6, hy - 5.6), (hx, hy - 3.4), (hx - 1.6, hy - 5.6)]), RUNE_GLOW, sh=None, lw=0.5)
    rig_cape(r, draw, RUNE_CLOAK, layer="over", length=r.base_y - 4.0)
    if r.back:
        # his rune worked large into the back of the cloak, lit with the rest
        if lights["stone"] == RUNE_HOT:
            glow(draw, cx + 0.2 + r.wind * 0.6, sy + 8.0, 7.0, RUNE_GLOW, strength=0.4)
        _rune(draw, cx + 0.2 + r.wind * 0.6, sy + 8.0, 10.0, RUNE_GLOW, 1.4)
        h_main = _rune_arm(r, draw, hs, hand, lights["chisel"], stretch=1.5)
    # --- in his hands, and what flies ---
    if not stone_behind:
        stone_now()
    chisel()
    _rune_hand(r, draw, hs, h_main)
    if not d and h_off is not None:
        _rune_hand(r, draw, os_, h_off)
    elif d and p.ready:
        _rune_hand(r, draw, -d, h_off)


# ===================================================================
# SHAPESHIFTER (111) -- caught halfway: a wolf's arm, leg, ear and tail
#
# A druid of the wild shapes in a fantasy MMO's dress for one, caught halfway
# through the change and one figure first: wild hair near black, a violet
# tunic belted in leather with a fang on a thong, a short violet cloak, and on
# one side the wolf come through, a great shaggy arm of grey fur ending in a
# clawed paw, a wolf's leg and paw, a wolf's ear standing out of the hair, a
# gold slit eye, fur on that cheek, the brush of a tail; where the change has
# reached, a seam of violet light at the shoulder. The other hand is a fist
# bound in tan wraps (the fists the game flies are his). The beast is his left
# half: the camera's right head-on and its left from behind; in profile it is
# the near half both ways, so its claws are always the blow.
# Standing, the change ripples: violet light runs down the wolf's arm from the
# seam and back, the fur of its shoulder bristles with each breath, the ear
# turns and the tail sways. To attack he rears the clawed arm up beside his
# head, snarling ("ready"), and rakes it down across his front, three claw
# marks of violet light hanging in the air ("strike": ahead of him in profile,
# across his front head-on, out to his side from behind).
# ===================================================================

SS_CLOAK = (96, 58, 142)
SS_TUNIC = (126, 82, 170)           # a step lighter than the cloak, so the tunic reads on it
SS_FUR = (122, 126, 146)            # a grey wolf's coat: cool, so it is never his skin or a pair of trousers
SS_FUR_DK = (82, 86, 108)
SS_FUR_PALE = (216, 218, 230)
SS_HAIR = (66, 64, 86)              # his hair is the wolf's pelt, a step darker
SS_MAGIC = (226, 150, 255)
SS_MAGIC_RIM = (104, 36, 150)
SS_LEATHER = (98, 66, 48)
SS_WRAP = (214, 186, 146)           # the fist's wraps, the game's tan
SS_TROUSERS = (70, 58, 84)
SS_CLAW = (246, 240, 226)
SS_GOLD_EYE = (250, 196, 50)
SS_HUMAN_EYE = (120, 86, 176)
SS_RAKE = (222, 156, 255)           # the claw marks: violet light, white at the heart, on a deep violet rim
SS_RAKE_RIM = (96, 30, 140)
# "wild" without its spikes over the near eye in profile
SS_HAIR_SIDE = dict(HAIR_STYLES["wild"], fringe=((-0.76, 4.4), (-0.34, 5.4), (0.08, 3.0), (0.5, 2.6), (0.86, 2.0)))


def _ss_tail(r, draw, sway, side):
    """A wolf's brush with a pale tip: curling out on `side` head-on and from behind, behind him in
    profile, swaying by `sway`."""
    cx, d, y = r.cx, r.d, r.hip_y
    if d:
        pts = bez((cx - d * 3.0, y - 0.4), (cx - d * 15.0, y + 5.0 + sway * 1.6), (cx - d * 13.0, y - 7.2 + sway * 0.8), 8)
    else:
        pts = bez((cx + side * 2.0, y + 1.0), (cx + side * 15.0, y + 7.4 + sway * 1.4), (cx + side * 13.4 + sway * 0.6, y - 5.0 + sway * 0.6), 8)
    tip = pts[-1]
    cel(draw, Limb(pts, [1.8, 2.3, 2.8, 3.2, 3.5, 3.5, 3.2, 2.5, 1.2]), SS_FUR, sh=(0.8, 0.8), tone=SS_FUR_DK,
        regions=[(Ell(tip[0], tip[1] + 0.4, 4.4, 3.8), SS_FUR_PALE)])


def _ss_ear(draw, x, y, lean, inner=True, turn=0.0):
    """A wolf's ear standing in the hair on (x, y), leaning `lean` (-1 to the left, +1 to the
    right) and turned `turn` degrees more: broad at the base, leaf-shaped, dark at the tip and with a
    tuft of hair over its root, so it is an ear growing out of the head and not a horn stuck on it."""
    ang = lean * 22.0 + turn
    outer = [(x - 4.4, y + 1.0), (x - 4.2, y - 3.8), (x - 0.8, y - 10.4), (x + 2.4, y - 6.4), (x + 4.4, y - 1.6), (x + 4.4, y + 1.0)]
    dark = [(x - 4.4, y - 11.5), (x + 4.4, y - 11.5), (x + 4.4, y - 7.8), (x - 4.4, y - 7.8)]
    cel(draw, Poly(rot_pts(outer, x, y, ang)), SS_FUR, sh=(0.7, 0.5), tone=SS_FUR_DK, regions=[(Poly(rot_pts(dark, x, y, ang)), shade(SS_FUR, 2.4))])
    if inner:
        pink = [(x - 2.3, y - 0.6), (x - 2.2, y - 3.6), (x - 0.5, y - 7.0), (x + 1.3, y - 4.6), (x + 2.4, y - 0.6)]
        Poly(rot_pts(pink, x, y, ang)).draw(draw, fill=(240, 176, 186))
    tuft = rot_pts([(x - 5.4, y + 1.6), (x - 4.6, y - 1.2), (x - 2.6, y - 2.6), (x - 1.4, y - 0.4), (x + 0.6, y - 2.2), (x + 2.0, y - 0.2),
                    (x + 3.8, y - 1.6), (x + 5.4, y + 1.6)], x, y, ang * 0.5)
    Poly(tuft).draw(draw, fill=SS_HAIR)
    stroke(draw, tuft[1:-1], 0.9, ink(SS_HAIR))


def _ss_rake(draw, x, y, ang, length, gap, n=3):
    """The claws' blow: three marks raked through the air side by side across `ang` (the way each runs,
    top to bottom), each pointed at both ends, a little bowed, each a beat further along than the
    last; violet light round a white heart on a deep violet rim (the Wolf's `_wolf_rake`, in the
    change's own colour)."""
    a = math.radians(ang)
    tx, ty = math.cos(a), math.sin(a)
    nx, ny = -ty, tx

    def mark(i, hw, ext):
        off = (i - (n - 1) / 2.0) * gap
        lead = (i - (n - 1) / 2.0) * length * 0.16
        span = length + 2.0 * ext
        left, right = [], []
        for j in range(13):
            t = j / 12.0
            along = lead + (t - 0.5) * span
            bend = 0.12 * length * math.sin(math.pi * t)
            w = hw * math.sin(math.pi * t) ** 0.7
            px, py = x + tx * along + nx * (off + bend), y + ty * along + ny * (off + bend)
            left.append((px + nx * w, py + ny * w))
            right.append((px - nx * w, py - ny * w))
        return Poly(left + right[::-1])

    layer = draw.sub()
    for i in range(n):
        mark(i, 2.15, 0.7).draw(layer, fill=tuple(SS_RAKE_RIM) + (215,))
    for i in range(n):
        mark(i, 1.45, 0.0).draw(layer, fill=tuple(SS_RAKE) + (238,))
    for i in range(n):
        mark(i, 0.55, -length * 0.16).draw(layer, fill=(255, 255, 255, 250))
    draw.merge(layer)


def _ss_claws(draw, at, ang, near=True, k=1.0):
    """Three great hooked claws off a paw at `at`, pointing along `ang`: ivory, unlined (lined, a
    thin ivory shape comes out dark), the middle one longest."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    col = SS_CLAW if near else shade(SS_CLAW, 0.5)
    for kk, ln in ((-1.0, 4.0), (0.0, 4.8), (1.0, 4.0)):
        bx, by = at[0] + ux * 2.6 * k + nx * kk * 1.9 * k, at[1] + uy * 2.6 * k + ny * kk * 1.9 * k
        ln *= k
        hook = 0.9 * k * (1 if kk >= 0 else -1) if kk else 0.6 * k
        tip = (bx + ux * ln + nx * (kk * 0.7 * k + hook), by + uy * ln + ny * (kk * 0.7 * k + hook))
        mid = (bx + ux * ln * 0.55 + nx * (kk * 0.3 * k + hook * 0.2), by + uy * ln * 0.55 + ny * (kk * 0.3 * k + hook * 0.2))
        Poly([(bx - nx * 0.95 * k, by - ny * 0.95 * k), (mid[0] - nx * 0.6 * k, mid[1] - ny * 0.6 * k), tip,
              (mid[0] + nx * 0.5 * k, mid[1] + ny * 0.5 * k), (bx + nx * 0.95 * k, by + ny * 0.95 * k)]).draw(draw, fill=col)


def _ss_beast_arm(r, draw, side, at, claw_ang, ripple=None, near=True, k=1.0):
    """The arm that has turned: a shaggy wolf's arm twice as thick as the other, tufts of fur off its
    elbow and wrist, to a great paw at `at` with three hooked claws pointing along `claw_ang`.
    `ripple` (0 to 1) runs a band of the change's light down it."""
    s, e, w, h = arm_to(r, side, at[0], at[1], 1.55)
    fur = SS_FUR if near else shade(SS_FUR, 0.6)
    dk = SS_FUR_DK if near else shade(SS_FUR_DK, 0.6)
    _ss_claws(draw, h, claw_ang, near, k)
    # the arm: one shaggy mass, tufts sticking out at the elbow and the wrist
    shapes = [Limb([s, e, w], [3.2 * k, 3.8 * k, 3.9 * k]), Ell(s[0], s[1] - 0.2, 3.6 * k, 3.1 * k)]
    for (p0, p1, at_t, lnk) in ((s, w, 0.5, 4.6), (s, w, 0.84, 4.2)):
        vx, vy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(vx, vy) or 1.0
        ux, uy = vx / ln, vy / ln
        q = (p0[0] + vx * at_t, p0[1] + vy * at_t)
        for sgn in (-1, 1):
            nx, ny = -uy * sgn, ux * sgn
            shapes.append(Poly([(q[0] + nx * 2.8 * k - ux * 1.6 * k, q[1] + ny * 2.8 * k - uy * 1.6 * k),
                                (q[0] + nx * lnk * k + ux * 1.6 * k, q[1] + ny * lnk * k + uy * 1.6 * k),
                                (q[0] + nx * 2.8 * k + ux * 1.4 * k, q[1] + ny * 2.8 * k + uy * 1.4 * k)]))
    blob(draw, shapes, fur, sh=(0.8, 0.5), tone=dk)
    if ripple is not None and near:
        t = 0.15 + 0.6 * ripple
        q = (s[0] + (w[0] - s[0]) * t, s[1] + (w[1] - s[1]) * t)
        glow(draw, q[0], q[1], 5.0 * k, SS_MAGIC, strength=0.85)
    # the paw: a palm and three toes toward the claws
    a = math.radians(claw_ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    toes = [Ell(h[0] + ux * 2.0 * k + nx * kk * 1.9 * k, h[1] + uy * 2.0 * k + ny * kk * 1.9 * k, 1.7 * k, 1.7 * k) for kk in (-1, 0, 1)]
    blob(draw, [Ell(h[0], h[1], 3.6 * k, 3.4 * k)] + toes, fur, sh=(0.6, 0.6), tone=dk)
    return s


def _ss_seam(r, draw, side, light):
    """Where the change has reached: a ragged ring of violet light round the shoulder, sparks off it."""
    sx, sy = r.shoulder(side)
    if r.d:
        sx -= r.d * 0.6
    glow(draw, sx, sy - 0.6, 5.6, SS_MAGIC, strength=0.55 + 0.3 * light)
    pts = [(sx - 3.6, sy + 1.4), (sx - 2.4, sy - 0.2), (sx - 1.2, sy + 1.0), (sx, sy - 0.6), (sx + 1.2, sy + 0.8), (sx + 2.4, sy - 0.4), (sx + 3.6, sy + 1.2)]
    stroke(draw, pts, 1.0, lit(SS_MAGIC, 0.5))


def _ss_fist(r, draw, side, at, near):
    """The human hand: a fist bound in tan wraps, the fists the game flies."""
    cel(draw, Ell(at[0], at[1], 2.5, 2.4), SKIN if near else shade(SKIN, 0.5), sh=(0.6, 0.6))
    wrap = SS_WRAP if near else shade(SS_WRAP, 0.6)
    for dy in (-0.7, 0.9):
        cel(draw, RRect(at[0] - 2.4, at[1] + dy - 0.45, at[0] + 2.4, at[1] + dy + 0.45, 0.3), wrap, sh=None, lw=0.5)


def _ss_human_arm(r, draw, side, at, near):
    s, e, w, h = arm_to(r, side, at[0], at[1], 1.45)
    aw = 2.2 * 1.08
    cel(draw, Limb([s, e, w], [aw, aw * 0.92, aw * 0.86]), SS_TUNIC if near else shade(SS_TUNIC, 0.6), sh=(0.8, 0.4))
    cuff = (e[0] + (w[0] - e[0]) * 0.6, e[1] + (w[1] - e[1]) * 0.6)
    cel(draw, Limb([cuff, w], [aw * 1.02, aw * 0.95]), SS_WRAP if near else shade(SS_WRAP, 0.6), sh=(0.4, 0.2), lw=0.7)
    return h


def _ss_beast_leg(r, draw, side):
    """A wolf's hind leg: furred, a little thicker, its foot a paw with claws on the ground."""
    hx0, hy0 = r.hip(side)
    fx, fy = r.foot(side)
    near = r.near(side)
    fur = SS_FUR if near else shade(SS_FUR, 0.6)
    w0 = 2.6 * 1.18
    knee = ((hx0 + fx) / 2.0 + (r.d * 1.4 if r.d else 0.0), (hy0 + fy) / 2.0)
    cel(draw, Limb([(hx0, hy0), knee, (fx, fy - 1.4)], [w0 * 1.1, w0 * 0.95, w0 * 0.8]), fur, sh=(0.9, 0.0), tone=SS_FUR_DK)
    cel(draw, Ell(fx + r.d * 0.9, fy - 0.1, 2.8, 1.7), fur, sh=(0.0, 0.6), tone=SS_FUR_DK)
    if near and not r.back:
        for kk in ((-1, 0, 1) if not r.d else (0, 1)):
            tx = fx + (kk * 1.5 if not r.d else r.d * (3.1 - kk * 1.3))
            Poly([(tx - 0.6, fy + 0.4), (tx + 0.6, fy + 0.4), (tx + r.d * 0.7, fy + 1.6)]).draw(draw, fill=SS_CLAW)


def draw_shapeshifter(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.08, main=0)       # he places his own arms
    p, d, cx, sy, b = r.pose, r.d, r.cx, r.sh_y, r.breath
    t = p.t
    walk = p.kind == "walk"
    # the beast is his left half: the camera's right head-on, its left from behind; in profile the
    # near half, so the claws are always the blow
    beast = (1 if not r.back else -1) if not d else d
    human = -beast
    ripple = (None, 0.0, 1.0)[t] if p.idle else (0.5 if p.acting else None)
    sway = r.wind
    ear_turn = (0.0, -6.0, 10.0)[t] if p.idle else (-14.0 if p.acting else 0.0)

    # --- the claws' hand and which way they point; the fist; the rake, by pose ---
    rake = None
    if d:
        if p.ready:
            paw, claw = (cx - d * 6.6, sy - 4.6), -90 - d * 30
            fist = (cx + d * 4.6, sy + 5.0)
        elif p.strike:
            paw, claw = (cx + d * 10.4, sy + 5.0), (40 if d > 0 else 140)
            fist = (cx - d * 3.4, sy + 4.0)
            rake = (cx + d * 16.4, sy + 0.6, 90 - d * 32, 12.0, 4.0)
        else:
            paw, claw = (cx + d * 4.2, r.hip_y + 0.6 - b * 0.5), 90 + d * 10
            fist = (cx - d * 2.6, r.hip_y - 2.2 - b * 0.4)
    else:
        if p.ready:
            paw, claw = (cx + beast * (r.head_rx + 2.0), sy - 3.0), -90 + beast * 22
            fist = (cx + human * 3.6, r.waist_y - 1.4)
        elif p.strike:
            if r.back:
                paw, claw = (cx + beast * (r.sh_w + 4.4), sy + 4.0), 90 + beast * 40
                fist = (cx + human * (r.sh_w + 2.6), r.waist_y - 1.0)
                rake = (cx + beast * (r.sh_w + 7.0), sy - 1.6, 90 + beast * 24, 11.0, 3.8)
            else:
                paw, claw = (cx + human * 2.4, r.hip_y - 0.6), 90 + human * 30
                fist = (cx + human * (r.sh_w + 3.6), sy + 1.8)
                rake = (cx + beast * 1.6, sy + 4.0, 90 + beast * 36, 13.0, 4.4)
        else:
            paw, claw = (cx + beast * (r.sh_w + 3.0), r.hip_y - 0.8 - b * 0.5), 90 + beast * 14
            fist = (cx + human * (r.sh_w + 2.0), r.hip_y - 2.2 - b * 0.4)
    if walk and p.walking:
        paw = (paw[0], paw[1] - r.ph * beast * 0.6)

    def claw_arm():
        _ss_beast_arm(r, draw, beast, paw, claw, ripple=ripple, near=r.near(beast))
        # the fur burst out over that shoulder, bristling with each breath, the change's seam under it
        sx_, sy_ = r.shoulder(beast)
        out = beast if not d else -d * 0.4
        if d:
            sx_ -= d * 0.6
        bristle = 0.8 * b + (0.8 if p.acting else 0.0)
        spikes = []
        for i_, a_ in enumerate((200, 232, 262, 292, 322, 352)):
            aa = math.radians(a_ if out >= 0 or d else 540 - a_)
            ln_ = (5.8 if i_ % 2 else 4.6) + bristle
            spikes.append((sx_ + out * 1.2 + math.cos(aa) * ln_ * 1.05, sy_ + 0.4 + math.sin(aa) * ln_ * 0.82))
            aa2 = math.radians((a_ + 16) if out >= 0 or d else 540 - a_ - 16)
            spikes.append((sx_ + out * 1.2 + math.cos(aa2) * 3.4, sy_ + 0.4 + math.sin(aa2) * 2.8))
        ruff = Poly([(sx_ + out * 1.2 - 4.6, sy_ + 2.6)] + spikes + [(sx_ + out * 1.2 + 4.8, sy_ + 2.8)])
        _ss_seam(r, draw, beast, 1.0 if (p.acting or t == 1) else 0.0)
        cel(draw, ruff, SS_FUR if r.near(beast) else shade(SS_FUR, 0.6), sh=(0.8, 0.6), tone=SS_FUR_DK)

    def rake_now():
        if rake is not None:
            _ss_rake(draw, rake[0], rake[1], rake[2], rake[3], rake[4])

    # --- behind him ---
    if not r.back:
        _ss_tail(r, draw, sway, beast)
    rig_cape(r, draw, SS_CLOAK, layer="under", length=r.hip_y + 4.0)
    if r.back and p.strike:
        rake_now()
    h_fist = None
    if d:
        h_fist = _ss_human_arm(r, draw, human, fist, False)
        _ss_fist(r, draw, human, h_fist, False)
    # one leg in breeches and a boot, the other a wolf's
    for side in ((-d, d) if d else (-1, 1)):
        if side == beast:
            _ss_beast_leg(r, draw, side)
        else:
            rig_legs(r, draw, SS_TROUSERS, (52, 40, 40), sides=(side,))
    rig_torso(r, draw, SS_TUNIC)
    rig_belt(r, draw, SS_LEATHER, buckle=SS_WRAP)
    if not r.back:
        # a fang on a thong at his belt
        fx_, fy_ = cx + human * 2.6 + d * 1.0, r.waist_y + 3.0
        stroke(draw, [(fx_, r.waist_y + 1.6), (fx_, fy_)], 0.5, SS_LEATHER)
        Poly([(fx_ - 0.8, fy_), (fx_ + 0.8, fy_), (fx_ + 0.2, fy_ + 2.6)]).draw(draw, fill=SS_CLAW)
    if not d:
        h_fist = _ss_human_arm(r, draw, human, fist, True)
    claw_arm()
    # --- the head: one eye a wolf's, fur on that cheek, a wolf's ear in the hair ---
    head_skull(r, draw, SKIN, ears=False)
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    if not r.back:
        e1, e2, ey, mx, my = face_anchor(r)
        pairs = ((-1, e1), (1, e2)) if not d else ((-d, e1), (d, e2))
        for side, ex in pairs:
            near_eye = not d or side == -d
            wolf = (side == beast) if not d else True       # in profile the side lock hides the near eye: both are the wolf's
            ms_eye(draw, ex, ey, 4.2 if near_eye else 3.0, 5.6, SS_GOLD_EYE if wolf else SS_HUMAN_EYE, (float(d), 0.0),
                   "sharp" if (wolf or p.acting) else "bright", skin=SKIN, side=side)
        if p.acting:
            # a snarl: the mouth open on its fangs
            Ell(mx, my + 0.4, 1.9 if not d else 1.4, 1.4 if p.strike else 1.0).draw(draw, fill=(130, 36, 50))
            for kk in ((-1, 1) if not d else (1,)):
                fxx = mx + (kk * 1.1 if not d else d * 0.4)
                Poly([(fxx - 0.5, my - 0.5), (fxx + 0.5, my - 0.5), (fxx, my + 1.0)]).draw(draw, fill=(255, 255, 255))
            ms_brow(draw, e1, ey - 4.4, 3.4, ink(SS_HAIR), 0.8, -1 if not d else -d)
            ms_brow(draw, e2, ey - 4.4, 3.4 if not d else 2.4, ink(SS_HAIR), 0.8, 1 if not d else d)
        else:
            ms_mouth(draw, mx, my, "fangs", SKIN)
    rig_hair(r, draw, SS_HAIR, SS_HAIR_SIDE if d else "wild", skin=SKIN)
    # a tuft of fur off the jaw on the wolf's side, head-on, over the hair's side lock
    if r.front:
        jx, jy = hx + beast * (rx - 1.4), hy + 5.4
        blob(draw, [Poly([(jx - beast * 1.4, jy - 3.0), (jx + beast * 3.2, jy - 1.2), (jx + beast * 0.8, jy + 0.2), (jx + beast * 2.6, jy + 2.4),
                          (jx - beast * 0.6, jy + 2.2), (jx - beast * 1.8, jy + 0.4)])], SS_FUR, sh=None, tone=SS_FUR_DK, lw=0.7)
    # the wolf's ear, standing out of the hair on its side
    if d:
        _ss_ear(draw, hx - d * 3.4, hy - ry - 1.6, -d * 0.5, turn=ear_turn * -d)
    else:
        _ss_ear(draw, hx + beast * 8.4, hy - ry + 0.8, beast, inner=not r.back, turn=ear_turn * beast)
    rig_cape(r, draw, SS_CLOAK, layer="over", length=r.hip_y + 4.0)
    if r.back:
        _ss_tail(r, draw, sway, beast)
        # from behind the arms are over the cloak
        h_fist = _ss_human_arm(r, draw, human, fist, True)
        claw_arm()
    # --- the blow, and the fist ---
    if not r.back:
        rake_now()
        if p.strike:
            claw_arm()
    if not d:
        _ss_fist(r, draw, human, h_fist, True)


SPECIALIST_DRAW_FUNCTIONS = {
    'alchemist': draw_alchemist,
    'puppeteer': draw_puppeteer,
    'gambler': draw_gambler,
    'blacksmith': draw_blacksmith,
    'pirate': draw_pirate,
    'chef': draw_chef,
    'musician': draw_musician,
    'astronomer': draw_astronomer,
    'runesmith': draw_runesmith,
    'shapeshifter': draw_shapeshifter,
}


def main():
    for name, draw_func in SPECIALIST_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(SPECIALIST_DRAW_FUNCTIONS)} specialist character sprites.")


if __name__ == "__main__":
    main()
