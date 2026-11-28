#!/usr/bin/env python3
"""The mobs of the Hollow (plans/mmo-zones-2-hollow.md; design/mmo.md, *Mobs*): one for each of its five
lands. It is the first zone added since the nine, so all five of its mobs are here, its first (the
Werewolf) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character
has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player. The
Hollow is an autumn at dusk: ochre turf, purple heather, dark soil under pumpkins, wet black mud,
drifts of red and gold leaves, all under a dark grade that lanterns and cauldrons light. Each of the
five is made to hold on its own land's ground there:

- the Werewolf, of the moors (the zone's first), quick: hunched on two legs, long-armed, a slate-grey
  coat with a pale ruff at the chest, white claws, a yellow glint for eyes; on heather and ochre. Not
  the roster's Wolf or Fenrir (four legs both), nor the Yeti (white, upright, broad);
- Lantern Jack, of the pumpkin fields, slow and heavy: a carved pumpkin for a head, lit from inside
  and the brightest thing on the sheet, a body of twisted vine in a tattered indigo coat, arms that end
  in flails of corn; its head twice a field pumpkin's size. Not the Citadel's Scarecrow (straw, a pole,
  a sack for a head);
- the Carrion Crow, of the russet wood, quick: low and long, blue-black, a grey beak, one red glint,
  and it hops; black holds on red and gold leaves. Not the bird on the dead tree's tile;
- the Haunted Armour, of the manor's grounds, slow and heavy: plate with nobody in it, tarnished
  steel-blue, violet light in the helm's slit and at every joint where a body would show, a greatsword
  dragged behind it; it fills the frame. No cape, no face: not the Death Knight, the Crusader or the
  Paladin;
- the Mandrake, of the briars, quick, and it spits from a few cells off: a forked pale root on two
  stubby legs, leaves in a tuft on top, a wide mouth; pale tan against the briars' dark mud. Not the
  Sporeling (a toadstool) nor the Treant.

None has the roster's big eye (`ms_eye`): a yellow glint under a brow, a candle's light through a
carved hole, a beady red point, a violet slit, two dark pits.

    python3 scripts/generate_mobs_hollow.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py             # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    TOOTH, Ell, Limb, Poly, RRect, arc_pts, blob, cel, clipped, creature_setup as _setup,
    generate_character, ink, lit, mix, rot_pts as _rot, shade, stroke, xform,
)

STILL = (0, 0, 0, 0)


class _Band(object):
    """A region for `blob` and `cel`: the band of a mass that a copy of it moved by `by` no longer
    covers. By (1.6, 1.6) it is the lit rim along the upper left; by (0, -1.6) the strip along its
    lower edge."""

    def __init__(self, shapes, by):
        self.shapes, self.by = shapes, by

    def draw(self, d, fill=None, outline=None, width=1):
        band = d.sub()
        for s in self.shapes:
            s.draw(band, fill=fill)
        for s in self.shapes:
            s.shift(self.by[0], self.by[1]).draw(band, fill=(0, 0, 0, 0))
        d.merge(band)


class _MarkShade(object):
    """A region: the shadow band of a mass (what a copy moved up and left by `sh` leaves uncovered)
    where it crosses `mark`."""

    def __init__(self, shapes, sh, mark):
        self.shapes, self.sh, self.mark = shapes, sh, mark

    def draw(self, d, fill=None, outline=None, width=1):
        band, clip = d.sub(), d.sub()
        for s in self.shapes:
            s.draw(band, fill=fill)
        for s in self.shapes:
            s.shift(-self.sh[0], -self.sh[1]).draw(band, fill=(0, 0, 0, 0))
        self.mark.draw(clip, fill=fill)
        d.merge(band, clip=clip)


def _marks(shapes, marks, sh=(1.2, 1.2), tone=None):
    """Regions for a mass: each (shape, colour) mark, and over it the mass's shadow band in the mark's
    own shade, so a patch on a coat is shaded as the coat is."""
    out = []
    for (shape, col) in marks:
        out.append((shape, col))
        out.append((_MarkShade(shapes, sh, shape), tone or shade(col)))
    return out


def _pose(px, py, ang, d=1.0):
    """Local points to the page, for a body that leans as one piece: u to the right (forward, in
    profile: it is multiplied by `d`), v down, both from the pivot (px, py), turned `ang` degrees
    about it."""

    def at(pts):
        return xform([(u * d, v) for (u, v) in pts], px, py, ang)

    return at


def _claws(draw, x, y, d, n=3, ln=2.2, col=TOOTH, down=True):
    """Claws off a paw at (x, y): `n` short hooks, pale, lined lighter than the kit would line them
    (claws authored long read as a row of shark's teeth: SPRITES.md)."""
    for k in range(n):
        off = (k - (n - 1) / 2.0) * 1.5
        if d:
            root = (x + d * 1.2, y - 0.6 + off * 0.6)
            tip = (root[0] + d * ln, root[1] + ln * 0.55)
        else:
            root = (x + off, y + 0.6)
            tip = (root[0] + off * 0.25, root[1] + ln)
        cel(draw, Limb([root, tip], [0.75, 0.2], cap=False), col, sh=None, line_color=mix(ink(col), col, 0.35), lw=0.45)


# ===================================================================
# WEREWOLF -- the moors' mob and the zone's first: a werewolf hunched on two legs, long-armed, a
# slate-grey coat with a pale ruff, white claws, a yellow glint for eyes
# ===================================================================

# Quick, and four to a camp. Upright, so it is built to be nobody's character: no taller than a
# player for all it is broader, because it goes bent double, its back the highest thing on it and its
# head thrust out ahead of its shoulders, its arms hanging to its knuckles. Slate grey with a blue
# cast, which neither the ochre turf nor the purple heather is; the pale ruff, the muzzle's underside
# and the claws are what catch the eye. Its legs are a wolf's, bent backward at the hock.
WW = (100, 108, 134)
WW_DARK = (72, 74, 100)
WW_RUFF = (224, 218, 206)
WW_EYE = (255, 214, 64)
WW_NOSE = (38, 34, 46)
WW_MOUTH = (132, 34, 56)
WW_EAR = (196, 128, 144)


def _ww_head_side(draw, hx, hy, d, gape=0.0, far_ear=True):
    """The head in profile, its middle at (hx, hy): a wolf's long muzzle, the pale underside of it, a
    nose at its end, the jaw a little open, a yellow glint under a heavy brow, ears laid back."""
    def at(u, v):
        return (hx + d * u, hy + v)

    if far_ear:
        cel(draw, Poly([at(-3.6, -3.2), at(-7.6, -8.4), at(-1.0, -4.6)]), WW_DARK, sh=None, lw=0.8)
    jaw = Poly([at(-1.0, 2.2), at(9.6, 2.8 + gape * 0.4), at(10.0, 4.0 + gape), at(1.0, 5.2)])
    cel(draw, jaw, WW_RUFF, sh=(0.5, 0.5))
    Poly([at(2.4, 2.6), at(9.4, 2.9 + gape * 0.4), at(8.6, 3.6 + gape * 0.8), at(3.0, 3.8)]).draw(draw, fill=WW_MOUTH)
    skull = [Ell(hx - d * 0.6, hy, 5.4, 4.8),
             Poly([at(1.4, -2.8), at(9.6, -0.6), at(11.2, 1.0), at(10.4, 2.8), at(1.6, 3.4)])]
    blob(draw, skull, WW, sh=(1.0, 1.0), tone=WW_DARK,
         regions=[(Poly([at(3.0, 1.6), at(10.6, 1.4), at(10.2, 2.9), at(3.2, 3.6)]), WW_RUFF)])
    cel(draw, Ell(hx + d * 10.6, hy + 0.6, 1.5, 1.2), WW_NOSE, sh=None, lw=0.6)
    stroke(draw, [at(1.8, -2.2), at(5.6, -1.4)], 1.4, WW_DARK)
    Ell(hx + d * 3.6, hy - 0.5, 1.05, 0.75).draw(draw, fill=WW_EYE)
    ear = Poly([at(-1.8, -3.6), at(-5.6, -9.6), at(1.0, -4.4)])
    cel(draw, ear, WW, sh=(0.6, 0.6), tone=WW_DARK, regions=[(Poly([at(-1.8, -4.2), at(-4.6, -8.2), at(-0.2, -4.6)]), WW_EAR)])


def _ww_paw(draw, x, y, d, col=WW, far=False):
    """A hand of the long arms: a big furred paw, its claws white."""
    cel(draw, Ell(x, y, 2.7, 2.2), col if not far else WW_DARK, sh=(0.6, 0.6))
    _claws(draw, x, y + 0.8, d, n=3, ln=2.0)


def _werewolf_side(draw, cx, base, d, step):
    # loping in profile: bent forward from the hips, its back a hump, the head thrust out ahead of the
    # chest, the arms hanging to its knuckles and swinging, the wolf's legs bent back at the hock
    def at(u, v):
        return (cx + d * u, base - v)

    def leg(near):
        sw = (step if near else -step) * 3.6
        off = 0.0 if near else 1.6
        lift = 1.6 if sw > 0 else 0.0
        col, tone = (WW, WW_DARK) if near else (WW_DARK, shade(WW_DARK, 0.6))
        hip, knee, hock = at(-4.0 + off, 15.0), at(0.6 + off + sw * 0.4, 9.6 + lift * 0.4), at(-3.0 + off + sw, 4.6 + lift)
        foot = at(1.6 + off + sw, 1.2 + lift)
        cel(draw, Limb([hip, knee], [3.8, 2.6]), col, sh=(0.8, 0.0), tone=tone)
        cel(draw, Limb([knee, hock], [2.2, 1.7]), col, sh=(0.6, 0.0), tone=tone)
        cel(draw, Limb([hock, foot], [1.8, 1.9]), col, sh=(0.0, 0.6), tone=tone)
        _claws(draw, foot[0], foot[1] - 0.4, d, n=2, ln=1.6)

    def arm(near):
        r = (-step if near else step) * 2.6
        col, tone = (WW, WW_DARK) if near else (WW_DARK, shade(WW_DARK, 0.6))
        sh_, el, wr = at(6.0 + (0.0 if near else 2.0), 25.0), at(9.0 + r * 0.3, 16.6), at(11.4 + r, 8.4)
        cel(draw, Limb([sh_, el], [3.4, 2.6]), col, sh=(0.8, 0.0), tone=tone)
        cel(draw, Limb([el, wr], [2.4, 2.1]), col, sh=(0.6, 0.0), tone=tone)
        _ww_paw(draw, wr[0] + d * 0.6, wr[1] + 1.4, d, far=not near)

    leg(False)
    arm(False)
    # the tail: bushy, hung low behind it, swinging a little
    tw = step * 1.4
    tail = [Limb([at(-6.0, 14.0), at(-10.6, 11.6 + tw * 0.5), at(-14.6, 7.8 + tw)], [2.6, 3.4, 1.0])]
    blob(draw, tail, WW_DARK, sh=(0.8, 0.8), tone=shade(WW_DARK, 0.6))
    leg(True)
    # the body: the haunches and a hump of a back, bent forward, the pale ruff down the front of the chest
    body = [Ell(cx - d * 3.0, base - 15.6, 6.6, 6.0),
            Poly([at(-7.4, 17.6), at(-3.4, 25.6), at(3.4, 30.0), at(9.8, 28.6), at(12.0, 23.4), at(9.4, 15.4), at(1.0, 10.6)]),
            Ell(cx + d * 4.2, base - 25.4, 6.4, 5.4)]
    ruff = Poly([at(8.2, 28.4), at(13.0, 25.6), at(12.2, 19.4), at(10.0, 15.8), at(7.6, 20.4)])
    blob(draw, body, WW, sh=(1.4, 1.2), tone=WW_DARK,
         regions=[(ruff, WW_RUFF), (Poly([at(-6.0, 22.0), at(-2.0, 28.4), at(3.2, 30.8), at(-1.0, 26.0)]), WW_DARK)])
    # the ruff at its throat, under the jaw: pale and shaggy, what catches the eye in profile (the
    # chest's own pale is behind the near arm)
    cel(draw, Poly([at(8.0, 29.0), at(12.8, 27.8), at(14.6, 24.2), at(12.6, 23.4), at(13.2, 20.8), at(10.8, 21.2), at(10.4, 18.2),
                    at(8.2, 20.8), at(7.4, 24.6)]), WW_RUFF, sh=(0.8, 0.8))
    # the head, out ahead of the shoulders, nodding with the stride
    nod = abs(step) * 0.8
    _ww_head_side(draw, cx + d * 12.6, base - 28.6 + nod, d, gape=0.6 + abs(step) * 0.8)
    arm(True)


def draw_mob_werewolf(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    if d:
        _werewolf_side(draw, cx, base, d, step)
        return
    # head-on and from behind: the shoulders the widest and highest thing on it, the head hung low
    # between them (from behind only its ears show over the hump), the long arms hanging out to the
    # sides to its knuckles, the knees bowed apart and bent back. Each stride a foot lifts and the
    # other arm swings.
    m = -1.0 if back else 1.0
    tx = cx + step * 0.8

    def legs():
        for s in (-1, 1):
            lift = 1.6 if step * s > 0 else 0.0
            col, tone = (WW, WW_DARK) if not back else (WW_DARK, shade(WW_DARK, 0.6))
            hip, knee, foot = (cx + s * 4.0, base - 13.0), (cx + s * 7.6, base - 7.4 - lift * 0.6), (cx + s * 6.0, base - 1.6 - lift)
            cel(draw, Limb([hip, knee], [3.6, 2.6]), col, sh=(0.8, 0.6), tone=tone)
            cel(draw, Limb([knee, foot], [2.4, 2.0]), col, sh=(0.6, 0.0), tone=tone)
            cel(draw, Ell(foot[0] + s * 0.4, foot[1] + 0.4, 2.8, 1.6), col, sh=(0.0, 0.6), tone=tone)
            if not back:
                _claws(draw, foot[0] + s * 0.4, foot[1] + 0.6, 0, n=3, ln=1.4)

    def arm(s):
        swing = step * s * m * 1.8
        col, tone = (WW, WW_DARK)
        sh_, el, wr = (tx + s * 11.0, base - 25.4), (tx + s * 15.0, base - 17.4 + swing * 0.3), (tx + s * 14.6, base - 9.6 + swing)
        cel(draw, Limb([sh_, el], [3.6, 2.8]), col, sh=(0.8, 0.6), tone=tone)
        cel(draw, Limb([el, wr], [2.6, 2.2]), col, sh=(0.6, 0.0), tone=tone)
        _ww_paw(draw, wr[0], wr[1] + 1.6, 0)

    if back:
        # walking away: its tail hanging between its legs, the hump of its back with the dark stripe
        # down its spine, the ears over it
        legs()
        tail = [Limb([(cx, base - 14.0), (cx + step * 1.2, base - 9.6), (cx + step * 2.4, base - 5.2)], [2.6, 3.2, 1.0])]
        blob(draw, tail, WW_DARK, sh=(0.8, 0.8), tone=shade(WW_DARK, 0.6))
        for s in (-1, 1):
            cel(draw, Poly([(tx + s * 2.4, base - 30.4), (tx + s * 5.0, base - 36.6), (tx + s * 6.2, base - 29.6)]), WW, sh=(0.6, 0.6), tone=WW_DARK)
        body = [Ell(tx, base - 18.0, 9.0, 7.6), Ell(tx, base - 25.4, 12.4, 6.8)]
        blob(draw, body, WW, sh=(1.4, 1.2), tone=WW_DARK,
             regions=[(Poly([(tx - 2.6, base - 31.0), (tx + 2.6, base - 31.0), (tx + 1.6, base - 13.0), (tx - 1.6, base - 13.0)]), WW_DARK)])
        for s in (-1, 1):
            arm(s)
        return
    legs()
    # the body: haunches, and over them the broad hunched shoulders
    body = [Ell(tx, base - 17.4, 8.8, 7.4), Ell(tx, base - 24.6, 12.6, 6.6)]
    ruff = Poly([(tx - 6.4, base - 26.4), (tx + 6.4, base - 26.4), (tx + 3.6, base - 15.4), (tx, base - 13.0), (tx - 3.6, base - 15.4)])
    blob(draw, body, WW, sh=(1.4, 1.2), tone=WW_DARK, regions=[(ruff, WW_RUFF)])
    for k in range(3):
        y = base - 22.0 + k * 3.0
        stroke(draw, [(tx - 2.4 + k * 0.4, y), (tx, y + 1.2), (tx + 2.4 - k * 0.4, y)], 0.8, shade(WW_RUFF, 0.9))
    for s in (-1, 1):
        arm(s)
    # the head, low between the shoulders: the muzzle toward us, its pale underside, a glint each side
    hx, hy = tx + step * 0.4, base - 27.6 + abs(step) * 0.6
    for s in (-1, 1):
        cel(draw, Poly([(hx + s * 2.8, hy - 3.6), (hx + s * 6.6, hy - 10.2), (hx + s * 6.8, hy - 2.4)]), WW, sh=(0.6, 0.6), tone=WW_DARK,
            regions=[(Poly([(hx + s * 3.6, hy - 3.8), (hx + s * 6.0, hy - 8.4), (hx + s * 6.0, hy - 3.2)]), WW_EAR)])
    blob(draw, [Ell(hx, hy - 1.4, 5.8, 5.0)], WW, sh=(1.0, 1.0), tone=WW_DARK)
    cel(draw, Ell(hx, hy + 2.2, 3.8, 3.2), WW_RUFF, sh=(0.6, 0.6))
    Poly([(hx - 2.2, hy + 3.2), (hx + 2.2, hy + 3.2), (hx + 1.4, hy + 4.8), (hx - 1.4, hy + 4.8)]).draw(draw, fill=WW_MOUTH)
    cel(draw, Ell(hx, hy + 1.0, 1.5, 1.1), WW_NOSE, sh=None, lw=0.6)
    for s in (-1, 1):
        stroke(draw, [(hx + s * 1.2, hy - 3.6), (hx + s * 4.2, hy - 2.6)], 1.3, WW_DARK)
        Ell(hx + s * 2.6, hy - 2.1, 1.0, 0.72).draw(draw, fill=WW_EYE)


# ===================================================================
# LANTERN JACK -- the pumpkin fields' mob: a pumpkin grown too big to carry in that got up, carved,
# a candle alight in it; a body of twisted vine in a tattered indigo coat, arms ending in flails of corn
# ===================================================================

# Slow and heavy, and three to a camp, so it fills the frame: over three heads tall under its stem,
# and as wide as the tile with its flails out. The head is the brightest thing on the sheet: orange
# with its ribs, and through its carved eyes and its grin the candle's yellow. Its fields are dark
# soil and ochre turf, both warm, so the coat is a cold indigo, the vine a dark green, and the corn the
# only straw on it, at the ends of its arms.
JACK = (238, 124, 38)
JACK_FLESH = (255, 176, 74)
JACK_LIGHT = (255, 214, 106)
JACK_HOT = (255, 248, 204)
JACK_STEM = (104, 98, 50)
JACK_COAT = (70, 62, 138)
JACK_TATTER = (50, 44, 104)
JACK_VINE = (66, 104, 54)
JACK_CORN = (224, 194, 108)
JACK_COB = (250, 212, 80)


def _jack_vine(draw, pts, w0, w1, far=False):
    """A limb of twisted vine through `pts`: dark green, a lighter strand winding round it."""
    col = JACK_VINE if not far else shade(JACK_VINE, 0.8)
    cel(draw, Limb(pts, [w0, w1]), col, sh=(0.7, 0.0))
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    n = 5
    twist = []
    for i in range(n + 1):
        t = i / float(n)
        side = w0 * (1 - t) + w1 * t
        off = side * 0.7 * math.sin(t * math.pi * 3.0)
        ln = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
        twist.append((x0 + (x1 - x0) * t + nx * off, y0 + (y1 - y0) * t + ny * off))
    stroke(draw, twist, 0.8, lit(col, 0.5))


def _jack_flail(draw, x, y, ang, far=False):
    """The end of an arm: a flail of dry corn stalks bound at the wrist, fanning out along `ang`
    (degrees, 0 along +x, 90 down), a cob on the longest. Straw-coloured, and lined lighter."""
    col = JACK_CORN if not far else shade(JACK_CORN, 0.8)
    stalks = []
    for k, (da, ln) in enumerate(((-16, 8.4), (0, 10.4), (15, 8.0))):
        a = math.radians(ang + da)
        tip = (x + math.cos(a) * ln, y + math.sin(a) * ln)
        stalks.append(Limb([(x, y), tip], [1.3, 0.9]))
    blob(draw, stalks, col, sh=(0.6, 0.6), lw=0.7, line_color=mix(ink(col), col, 0.25))
    a = math.radians(ang)
    cx_, cy_ = x + math.cos(a) * 9.4, y + math.sin(a) * 9.4
    cob = Poly(_rot(Ell(cx_, cy_, 2.2, 1.5).pts, cx_, cy_, ang))
    cel(draw, cob, JACK_COB if not far else shade(JACK_COB, 0.8), sh=(0.4, 0.4), lw=0.6)
    cel(draw, Ell(x, y, 1.9, 1.9), shade(JACK_CORN, 1.2), sh=None, lw=0.6)


def _jack_carving(draw, pts, glow):
    """A hole carved in the pumpkin: its cut rim of pale flesh, and the candle's light in it."""
    cx_ = sum(p[0] for p in pts) / len(pts)
    cy_ = sum(p[1] for p in pts) / len(pts)
    Poly(pts).draw(draw, fill=JACK_FLESH)
    inner = [(cx_ + (x - cx_) * 0.78, cy_ + (y - cy_) * 0.78 + 0.25) for (x, y) in pts]
    Poly(inner).draw(draw, fill=JACK_LIGHT)
    if glow:
        hot = [(cx_ + (x - cx_) * 0.4, cy_ + (y - cy_) * 0.4 + 0.3) for (x, y) in pts]
        Poly(hot).draw(draw, fill=JACK_HOT)


def _jack_head(draw, hx, hy, d, back, k=1.0):
    """The head: a big pumpkin with its ribs, its stem curled on top; head-on two carved eyes, a
    little nose and a crooked grin with the candle's light in them, in profile the near eye and half
    the grin, from behind its ribs and stem and nothing carved."""
    if d:
        lobes = [Ell(hx, hy, 8.6 * k, 8.2 * k), Ell(hx + d * 3.4 * k, hy + 0.5 * k, 5.4 * k, 7.6 * k),
                 Ell(hx - d * 3.4 * k, hy + 0.5 * k, 5.4 * k, 7.6 * k)]
    else:
        lobes = [Ell(hx, hy, 9.4 * k, 8.2 * k), Ell(hx - 5.4 * k, hy + 0.5 * k, 5.6 * k, 7.6 * k), Ell(hx + 5.4 * k, hy + 0.5 * k, 5.6 * k, 7.6 * k)]
    blob(draw, lobes, JACK, sh=(2.0, 1.6))
    ribs = (-3.0, 3.0) if not d else (d * 2.2, -d * 4.2)
    for rx_ in ribs:
        stroke(draw, [(hx + rx_ * k, hy - 7.2 * k), (hx + rx_ * 1.12 * k, hy), (hx + rx_ * k, hy + 7.4 * k)], 0.9, shade(JACK, 1.1))
    # the stem, curled
    cel(draw, Limb([(hx, hy - 7.4 * k), (hx + 0.6 * k, hy - 10.6 * k), (hx + 2.8 * k, hy - 11.8 * k)], [1.6 * k, 1.1 * k, 0.5 * k]),
        JACK_STEM, sh=(0.5, 0.0), lw=0.7)
    cel(draw, Poly([(hx - 0.6 * k, hy - 8.6 * k), (hx - 4.6 * k, hy - 10.6 * k), (hx - 2.0 * k, hy - 7.6 * k)]), JACK_VINE, sh=None, lw=0.6)
    if back:
        return
    if d:
        e = d * 3.8 * k
        _jack_carving(draw, [(hx + e - d * 1.6 * k, hy - 0.4 * k), (hx + e + d * 2.0 * k, hy - 0.6 * k), (hx + e + d * 0.6 * k, hy - 4.0 * k)], True)
        _jack_carving(draw, [(hx + d * 0.4 * k, hy + 2.6 * k), (hx + d * 2.6 * k, hy + 3.2 * k), (hx + d * 4.4 * k, hy + 2.2 * k),
                             (hx + d * 6.6 * k, hy + 2.6 * k), (hx + d * 5.6 * k, hy + 5.4 * k), (hx + d * 2.0 * k, hy + 5.8 * k)], True)
        return
    for s in (-1, 1):
        ex = hx + s * 3.8 * k
        _jack_carving(draw, [(ex - 2.0 * k, hy - 0.2 * k), (ex + 2.0 * k, hy - 0.2 * k), (ex + s * 0.6 * k, hy - 4.2 * k)], True)
    _jack_carving(draw, [(hx - 0.9 * k, hy + 1.8 * k), (hx + 0.9 * k, hy + 1.8 * k), (hx, hy + 0.4 * k)], False)
    _jack_carving(draw, [(hx - 6.6 * k, hy + 2.8 * k), (hx - 4.2 * k, hy + 3.6 * k), (hx - 3.2 * k, hy + 2.8 * k), (hx - 1.6 * k, hy + 3.8 * k),
                         (hx + 0.6 * k, hy + 3.0 * k), (hx + 2.2 * k, hy + 3.8 * k), (hx + 4.0 * k, hy + 2.8 * k), (hx + 6.6 * k, hy + 2.8 * k),
                         (hx + 4.6 * k, hy + 6.0 * k), (hx + 1.6 * k, hy + 5.4 * k), (hx - 0.6 * k, hy + 6.4 * k), (hx - 3.0 * k, hy + 5.6 * k),
                         (hx - 4.8 * k, hy + 6.2 * k)], True)


def _jack_coat(draw, at, w, back, flap=0.0, side=False):
    """The coat, hung from its shoulders: open down the front over the vine of its body (in profile,
    along its front edge), its hem in tatters. `w` is half its width at the shoulder."""
    hem = [(w + 1.6, 0.0), (w - 1.0, 3.6 + flap), (w - 3.4, 0.6), (w - 5.2, 4.6), (w - 7.8, 1.0), (1.6, 3.8 - flap),
           (-1.0, 0.6), (-3.4, 4.2 + flap), (-w + 5.6, 0.4), (-w + 3.0, 4.4), (-w + 0.6, 0.8), (-w - 1.8, 3.2 - flap)]
    coat = Poly(at([(-w, -18.0), (w, -18.0), (w + 1.2, -9.0)] + hem + [(-w - 1.4, -9.0)]))
    marks = [(Poly(at([(-w + 1.0, -8.0), (-w + 5.0, -8.4), (-w + 5.4, -4.0), (-w + 1.4, -3.6)])), JACK_TATTER)]
    if side:
        marks.append((Poly(at([(w - 1.6, -18.2), (w + 2.0, -18.2), (w + 3.0, 1.0), (w - 1.4, 1.0)])), shade(JACK_VINE, 0.6)))
    elif not back:
        # open down the front: the dark vine of its body showing
        marks.append((Poly(at([(-1.8, -18.2), (1.8, -18.2), (2.8, 1.0), (-2.8, 1.0)])), shade(JACK_VINE, 0.6)))
    else:
        marks.append((Poly(at([(1.0, -14.0), (5.8, -14.6), (6.2, -9.6), (1.6, -9.2)])), JACK_TATTER))
    cel(draw, coat, JACK_COAT, sh=(1.4, 1.2), regions=_marks([coat], marks, (1.4, 1.2)))
    if not back:
        for v in (-14.0, -9.0, -4.0):
            cel(draw, Poly(at(Ell(w - 4.0 if side else -2.6, v, 0.9, 0.9).pts)), (196, 172, 120), sh=None, lw=0.5)
    # the ragged collar of leaves at its neck
    for s in (-1, 1):
        cel(draw, Poly(at([(s * 0.4, -18.6), (s * 5.6, -20.6), (s * 7.8, -17.4), (s * 3.2, -16.4)])), JACK_VINE, sh=(0.6, 0.6), lw=0.7)


def _jack_side(draw, cx, base, d, step):
    # lumbering in profile, leaning ahead of its legs; the near flail swung forward and back with
    # each stride, the far one behind it
    lean = 5.0 + abs(step) * 1.6
    hipx = cx - d * 1.6
    at = _pose(hipx, base - 15.0, d * lean, d)
    swing = step * 18.0

    def leg(near):
        sw = (step if near else -step) * 4.0
        lift = 1.8 if sw > 0 else 0.0
        hx = hipx + d * (-0.6 if near else 1.4)
        fx = hx + d * sw
        _jack_vine(draw, [(hx, base - 15.6), (fx, base - 2.6 - lift)], 2.4, 1.8, far=not near)
        for (du, dv) in ((2.6, 0.8), (-1.6, 0.9), (0.6, 1.4)):
            cel(draw, Limb([(fx, base - 2.4 - lift), (fx + d * du, base - 1.0 - lift + dv * 0.5)], [1.2, 0.5]),
                JACK_VINE if near else shade(JACK_VINE, 0.8), sh=None, lw=0.6)

    # the far arm and its flail, behind the body
    (sx, sy), = at([(-1.0, -16.8)])
    (ex, ey), = at([(-4.0 - step * 2.0, -9.4)])
    _jack_vine(draw, [(sx, sy), (ex, ey)], 1.8, 1.4, far=True)
    _jack_flail(draw, ex, ey, 90 + d * (-30 - swing), far=True)
    leg(False)
    leg(True)
    _jack_coat(draw, at, 7.6, False, flap=abs(step) * 0.8, side=True)
    _jack_head(draw, cx + d * 4.6, base - 44.4 + abs(step) * 0.6, d, False, k=1.08)
    # the near arm swung forward, its flail hanging off it
    (sx, sy), = at([(1.4, -16.2)])
    (ex, ey), = at([(7.6 + step * 2.4, -8.0)])
    _jack_vine(draw, [(sx, sy), (ex, ey)], 2.0, 1.6)
    _jack_flail(draw, ex, ey, 90 - d * (20 - swing))
    cel(draw, Poly(at([(-1.6, -18.4), (4.4, -18.6), (5.0, -12.4), (0.4, -11.6)])), JACK_COAT, sh=(1.0, 1.0))


def draw_mob_lanternjack(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    step = float(ph)
    if d:
        _jack_side(draw, cx, base, d, step)
        return
    # head-on and from behind: it rocks over the planted foot each stride, the other swinging out
    # stiff, the flails swinging the other way; head-on its grin, from behind the pumpkin's ribs
    tilt = step * 3.2
    hipx = cx - step * 0.8
    at = _pose(hipx, base - 15.0, tilt)
    m = -1.0 if back else 1.0
    for s in (-1, 1):
        up = step * s < 0
        lift = 1.8 if up else 0.0
        fx = cx + s * (5.0 + (1.2 if up else 0.0))
        _jack_vine(draw, [(hipx + s * 3.4, base - 15.6), (fx, base - 2.6 - lift)], 2.4, 1.8)
        for du in (-2.4, 0.0, 2.4):
            cel(draw, Limb([(fx, base - 2.6 - lift), (fx + du, base - 0.6 - lift)], [1.2, 0.5]), JACK_VINE, sh=None, lw=0.6)
    for s in (-1, 1):
        swing = step * s * m
        (sx, sy), = at([(s * 8.4, -16.8)])
        ex, ey = cx + s * 14.4, base - 12.6 + swing * 1.4
        _jack_vine(draw, [(sx, sy), (ex, ey)], 2.0, 1.6)
        _jack_flail(draw, ex, ey, 90 + s * (40 + swing * 10.0))
    _jack_coat(draw, at, 9.0, back, flap=step * 0.8)
    for s in (-1, 1):
        cel(draw, Poly(at([(s * 7.4, -18.6), (s * 11.4, -17.2), (s * 11.6, -12.4), (s * 8.0, -12.2)])), JACK_COAT, sh=(1.0, 1.0))
    _jack_head(draw, hipx + step * 1.2, base - 44.4, 0, back, k=1.08)


# ===================================================================
# CARRION CROW -- the russet wood's mob: a big crow, low and long, blue-black with a sheen of blue on
# its back, a heavy grey beak and one red glint of an eye. It hops.
# ===================================================================

# Quick and light, and five to a camp: a murder of them. Black holds on the wood's red and gold
# leaves and on the turf, and a blue sheen along its back and wing gives the black planes. It never
# walks: in each stride frame it is in the air over its shadow, its wings a little open and its feet
# tucked, and down again in the next. The bird on the dead tree's tile is part of a tile, small, and
# still; this one is as long as a goose.
CROW = (46, 48, 74)
CROW_DARK = (30, 30, 50)
CROW_SHEEN = (92, 104, 156)
CROW_BEAK = (156, 158, 170)
CROW_EYE = (236, 48, 46)
CROW_LEG = (70, 66, 82)


CROW_K = 1.36       # it is drawn this much bigger than it is authored, about its feet: as long as a goose


def _crow_foot(draw, x, y, d, col=CROW_LEG):
    """A foot: three toes forward and one back, thin, on the ground at (x, y)."""
    K = CROW_K
    for (du, dv) in ((2.2, 0.2), (1.4, 0.9), (-1.6, 0.3)) if d else ((-1.5, 0.6), (0.0, 0.9), (1.5, 0.6)):
        stroke(draw, [(x, y - 0.4), (x + (d if d else 1) * du * K, y + (dv - 0.4) * K)], 0.8, col)


def _crow_side(draw, cx, base, d, step, hop):
    # in profile: the body level, tail down behind, the head up on its short neck and the beak out
    # ahead; in the air (a stride frame) the legs tucked and the wing a little open
    K = CROW_K
    up = base - hop

    def at(u, v):
        return (cx + d * u * K, up - v * K)

    def E(u, v, rx, ry):
        x, y = at(u, v)
        return Ell(x, y, rx * K, ry * K)

    air = hop > 0.5
    flap = 1.0 if step > 0 else 0.55     # the second hop of a stride is lower, its wings less open
    cock = 0.0 if step >= 0 else 1.6     # ...and its tail cocked up
    # the far wing, a little open in the air
    if air:
        cel(draw, Poly([at(-2.0, 10.4), at(4.0, 10.4 + 3.2 * flap), at(-6.0, 10.4 + 6.2 * flap), at(-9.0, 10.4 + 2.0 * flap)]),
            CROW_DARK, sh=None, lw=0.8)
    # the legs: down to the ground standing, tucked under it in the air
    for (off, col) in ((1.2, shade(CROW_LEG, 0.8)), (-0.4, CROW_LEG)):
        if air:
            stroke(draw, [at(off, 3.6), at(off + 1.4, 1.2), at(off + 3.0, 1.0)], 1.0, col)
        else:
            stroke(draw, [at(off, 3.6), at(off + 0.6, 0.4)], 1.0, col)
            _crow_foot(draw, cx + d * (off + 0.6) * K, base, d, col)
    # the tail, fanned a little, down behind
    tail = Poly([at(-6.0, 7.4), at(-14.4, 5.0 + cock), at(-15.4, 6.6 + cock), at(-14.2, 8.4 + cock), at(-15.0, 10.0 + cock), at(-6.4, 10.6)])
    cel(draw, tail, CROW, sh=(0.8, 0.8), tone=CROW_DARK, line_color=ink(CROW_DARK))
    body = [E(-0.4, 7.6, 8.0, 4.8), E(4.6, 9.4, 4.0, 3.6)]
    blob(draw, body, CROW, sh=(1.4, 1.4), tone=CROW_DARK, line_color=ink(CROW_DARK),
         regions=[(Poly([at(-6.6, 11.0), at(3.0, 12.4), at(6.4, 10.6), at(-2.0, 9.4)]), CROW_SHEEN)])
    # the near wing folded along its side, its long feathers crossing over the tail
    wing = Poly([at(4.4, 10.6), at(-3.0, 11.2), at(-10.6, 8.6), at(-12.6, 6.2), at(-7.4, 5.8), at(0.6, 5.6)])
    cel(draw, wing, CROW_DARK, sh=None, line_color=ink(CROW_DARK), lw=0.8,
        regions=[(Poly([at(4.4, 10.6), at(-3.0, 11.2), at(-6.0, 10.2), at(2.0, 9.0)]), CROW_SHEEN)])
    for k in range(3):
        stroke(draw, [at(-4.0 - k * 2.4, 8.6 - k * 0.6), at(-7.2 - k * 2.0, 6.8 - k * 0.3)], 0.7, CROW)
    # the head, the beak, the red glint
    hu, hv = 7.4, 13.0 + (0.6 if air else 0.0)
    hx, hy = at(hu, hv)
    cel(draw, Ell(hx, hy, 3.8 * K, 3.4 * K), CROW, sh=(0.9, 0.9), tone=CROW_DARK, line_color=ink(CROW_DARK))
    beak = Poly([at(hu + 2.4, hv + 1.6), at(hu + 8.0, hv - 0.2), at(hu + 2.6, hv - 1.6)])
    cel(draw, beak, CROW_BEAK, sh=(0.0, 0.7), lw=0.7)
    stroke(draw, [at(hu + 2.8, hv - 0.1), at(hu + 7.0, hv - 0.3)], 0.6, shade(CROW_BEAK, 1.2))
    ex, ey = at(hu + 1.2, hv + 0.8)
    Ell(ex, ey, 0.95, 0.95).draw(draw, fill=CROW_EYE)


def draw_mob_carrioncrow(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    hop = (0.0, 3.4, 0.0, 2.6)[frame]
    if d:
        _crow_side(draw, cx, base, d, float(ph), hop)
        return
    # head-on: the round of its breast, its head on it and the beak toward us, a red glint either side
    # of it, the wings folded at its sides (a little open in the air) and its feet under it; from
    # behind, its back with the sheen down it, the tail fanned under it
    K = CROW_K
    up = base - hop
    air = hop > 0.5

    def at(u, v):
        return (cx + u * K, up - v * K)

    for s in (-1, 1):
        if air:
            stroke(draw, [at(s * 2.0, 3.6), at(s * 2.4, 1.4)], 1.0, CROW_LEG)
        else:
            stroke(draw, [at(s * 2.0, 3.6), (cx + s * 2.2 * K, base - 0.4)], 1.0, CROW_LEG)
            _crow_foot(draw, cx + s * 2.2 * K, base, 0)
    if back:
        tail = Poly([at(-3.4, 6.0), at(3.4, 6.0), at(5.6, 1.4), at(2.0, 0.4), at(0.0, 1.4), at(-2.0, 0.4), at(-5.6, 1.4)])
        cel(draw, tail, CROW, sh=(0.8, 0.8), tone=CROW_DARK, line_color=ink(CROW_DARK))
    for s in (-1, 1):
        lift = (2.2 if frame == 1 else 1.2) if air else 0.0
        wing = Poly([at(s * 4.0, 11.8), at(s * (8.0 + lift), 10.2 + lift), at(s * (8.6 + lift * 0.8), 6.6 + lift * 0.4),
                     at(s * (7.2 + lift * 0.4), 3.4), at(s * 4.6, 3.6)])
        cel(draw, wing, CROW_DARK, sh=None, line_color=ink(CROW_DARK), lw=0.8)
    bx, by = at(0.0, 8.0)
    sheen = [(Poly([at(-1.6, 12.4), at(1.6, 12.4), at(1.0, 5.6), at(-1.0, 5.6)]), CROW_SHEEN)] if back else []
    blob(draw, [Ell(bx, by, 6.2 * K, 5.4 * K)], CROW, sh=(1.4, 1.4), tone=CROW_DARK, line_color=ink(CROW_DARK), regions=sheen)
    hx, hy = at(0.0, 14.0 + (0.6 if air else 0.0))
    cel(draw, Ell(hx, hy, 3.9 * K, 3.5 * K), CROW, sh=(0.9, 0.9), tone=CROW_DARK, line_color=ink(CROW_DARK))
    if back:
        return
    beak = Poly([(hx - 1.6 * K, hy - 0.2 * K), (hx + 1.6 * K, hy - 0.2 * K), (hx, hy + 4.8 * K)])
    cel(draw, beak, CROW_BEAK, sh=(0.6, 0.0), lw=0.7)
    for s in (-1, 1):
        Ell(hx + s * 2.0 * K, hy - 0.8 * K, 0.95, 0.95).draw(draw, fill=CROW_EYE)


# ===================================================================
# HAUNTED ARMOUR -- the manor grounds' mob: a suit of plate walking with nobody in it, tarnished
# steel-blue, a violet light in the helm's slit and at every joint where a body would show, its
# greatsword dragged behind it
# ===================================================================

# Slow and heavy, and two to a camp, so it fills the frame: a small flat-topped helm on a broad slab
# of a breastplate between great round pauldrons, as nobody's body is built, and a sword longer than it
# is tall. Steel-blue, a cold mid tone that neither the manor's gravel nor its dull lawn is, with
# patches of green tarnish; and where the plates part (the neck, the waist, the elbows, the knees)
# nothing but the violet light. No cape, no face, no crown, no trim of gold: those are the Death
# Knight's, the Crusader's and the Paladin's, who are somebody.
ARM = (126, 142, 176)
ARM_DARK = (86, 96, 130)
ARM_TARNISH = (116, 140, 120)
ARM_GLOW = (196, 118, 255)
ARM_GLOW_HOT = (242, 216, 255)
ARM_BLADE = (178, 188, 208)
ARM_GRIP = (82, 66, 92)
ARM_GUARD = (146, 128, 92)


def _arm_plate(draw, shape, far=False, regions=(), sh=(1.2, 1.2)):
    """A plate of the armour: steel-blue, one hard shadow, a lit rim up its left (the far side's a tone
    darker)."""
    col = ARM if not far else ARM_DARK
    cel(draw, shape, col, sh=sh, tone=ARM_DARK if not far else shade(ARM_DARK, 0.6), hi=(0.8, 0.8) if not far else None,
        hi_tone=lit(ARM, 0.5), regions=regions)


def _arm_gap(draw, x, y, rx, ry):
    """Where plates part and a body would show: the violet light and nothing else."""
    Ell(x, y, rx, ry).draw(draw, fill=ARM_GLOW)
    Ell(x, y, rx * 0.55, ry * 0.5).draw(draw, fill=ARM_GLOW_HOT)


def _arm_sword(draw, hilt, tip, far=False):
    """The greatsword from its grip at `hilt` to its point at `tip`: a broad dull blade with its fuller,
    a crossguard of dull bronze, the grip and its pommel past the hand."""
    (hx, hy), (tx, ty) = hilt, tip
    ln = math.hypot(tx - hx, ty - hy) or 1.0
    ux, uy = (tx - hx) / ln, (ty - hy) / ln
    nx, ny = -uy, ux
    g = (hx + ux * 2.6, hy + uy * 2.6)
    blade = Poly([(g[0] + nx * 1.9, g[1] + ny * 1.9), (tx - ux * 3.0 + nx * 1.6, ty - uy * 3.0 + ny * 1.6), (tx, ty),
                  (tx - ux * 3.0 - nx * 1.6, ty - uy * 3.0 - ny * 1.6), (g[0] - nx * 1.9, g[1] - ny * 1.9)])
    col = ARM_BLADE if not far else shade(ARM_BLADE, 0.7)
    cel(draw, blade, col, sh=None, lw=0.8)
    stroke(draw, [(g[0] + ux * 1.6, g[1] + uy * 1.6), (tx - ux * 5.0, ty - uy * 5.0)], 0.8, shade(col, 0.7))
    cel(draw, Limb([(g[0] + nx * 4.4, g[1] + ny * 4.4), (g[0] - nx * 4.4, g[1] - ny * 4.4)], [1.1, 1.1], cap0=True), ARM_GUARD, sh=None, lw=0.7)
    cel(draw, Limb([(hx - ux * 3.6, hy - uy * 3.6), g], [0.9, 0.9]), ARM_GRIP, sh=None, lw=0.6)
    cel(draw, Ell(hx - ux * 4.4, hy - uy * 4.4, 1.4, 1.4), ARM_GUARD, sh=None, lw=0.6)


def _arm_helm(draw, hx, hy, d, back):
    """The helm: flat-topped, a little narrower than the gorget it sits in, a band of rivets, and on
    the face (or the face's side, in profile) the slit with the violet light in it; from behind, a
    plain back with a ridge down it."""
    helm = Poly(RRect(hx - 5.2, hy - 6.6, hx + 5.2, hy + 5.8, 1.6).pts)
    _arm_plate(draw, helm, regions=[(Poly([(hx - 5.4, hy - 7.0), (hx + 5.4, hy - 7.0), (hx + 5.4, hy - 4.4), (hx - 5.4, hy - 4.4)]), ARM_DARK)])
    for k in (-3.2, 0.0, 3.2):
        Ell(hx + k, hy - 3.4, 0.55, 0.55).draw(draw, fill=lit(ARM, 0.6))
    if back:
        stroke(draw, [(hx, hy - 3.8), (hx, hy + 5.4)], 1.0, ARM_DARK)
        return
    if d:
        Poly([(hx + d * 0.6, hy - 1.0), (hx + d * 5.4, hy - 1.4), (hx + d * 5.4, hy + 0.6), (hx + d * 0.6, hy + 0.8)]).draw(draw, fill=ARM_GLOW)
        stroke(draw, [(hx + d * 1.6, hy - 0.2), (hx + d * 5.0, hy - 0.4)], 0.6, ARM_GLOW_HOT)
        for k in range(3):
            Ell(hx + d * (2.0 + k * 1.3), hy + 3.2, 0.42, 0.42).draw(draw, fill=ARM_GLOW)
        return
    Poly([(hx - 4.0, hy - 1.4), (hx + 4.0, hy - 1.4), (hx + 4.0, hy + 0.6), (hx - 4.0, hy + 0.6)]).draw(draw, fill=ARM_GLOW)
    stroke(draw, [(hx - 2.8, hy - 0.4), (hx + 2.8, hy - 0.4)], 0.7, ARM_GLOW_HOT)
    Poly([(hx - 0.7, hy + 0.6), (hx + 0.7, hy + 0.6), (hx + 0.7, hy + 4.6), (hx - 0.7, hy + 4.6)]).draw(draw, fill=ARM_GLOW)
    for s in (-1, 1):
        for k in range(2):
            Ell(hx + s * (2.2 + k * 1.2), hy + 3.2, 0.4, 0.4).draw(draw, fill=ARM_GLOW)


def _armour_side(draw, cx, base, d, step):
    # clanking in profile, leaning a little into each stride, the sword dragged behind it, its point
    # scoring the ground, the near gauntlet at its hip on the grip
    def at(u, v):
        return (cx + d * u, base - v)

    def leg(near):
        sw = (step if near else -step) * 3.6
        lift = 1.6 if sw > 0 else 0.0
        off = 0.0 if near else 2.0
        far = not near
        hip, knee, foot = at(-1.0 + off, 20.0), at(0.4 + off + sw * 0.5, 11.0 + lift * 0.5), at(-0.4 + off + sw, 3.2 + lift)
        _arm_plate(draw, Limb([hip, knee], [3.8, 3.2]), far)
        _arm_gap(draw, knee[0] - d * 1.6, knee[1], 1.2, 1.6)
        _arm_plate(draw, Limb([knee, foot], [3.0, 2.8]), far)
        cel(draw, Ell(knee[0] + d * 1.2, knee[1], 2.6, 2.4), ARM if near else ARM_DARK, sh=(0.6, 0.6), tone=ARM_DARK)
        _arm_plate(draw, Poly([(foot[0] - d * 2.8, foot[1] - 1.6), (foot[0] + d * 4.8, foot[1] + 0.8), (foot[0] + d * 4.2, base - lift + 0.2),
                               (foot[0] - d * 3.0, base - lift + 0.2)]), far, sh=(0.0, 0.8))

    # the sword dragged behind: from the near hand at its hip, back and down to its point on the ground
    drag = step * 0.8
    _arm_sword(draw, at(3.6, 18.6), at(-24.0 + drag, 0.8))
    leg(False)
    # the far arm hanging behind the body
    _arm_plate(draw, Limb([at(-2.6, 33.0), at(-4.4, 24.0)], [2.8, 2.4]), True)
    _arm_gap(draw, cx - d * 4.4, base - 24.0, 1.4, 1.4)
    _arm_plate(draw, Limb([at(-4.4, 24.0), at(-3.0 - step, 16.4)], [2.4, 2.4]), True)
    leg(True)
    # the tassets over its hips, the violet waist, the breastplate's swell forward, the backplate
    _arm_gap(draw, cx - d * 0.6, base - 25.4, 5.2, 1.6)
    tassets = Poly([at(-5.4, 25.0), at(5.4, 25.0), at(6.6, 17.4), at(3.4, 16.0), at(0.0, 17.6), at(-3.4, 16.2), at(-6.2, 18.0)])
    _arm_plate(draw, tassets)
    chest = Poly([at(-6.4, 38.6), at(3.8, 39.0), at(8.6, 34.4), at(8.0, 27.6), at(4.6, 25.0), at(-5.6, 25.4), at(-7.2, 31.6)])
    _arm_plate(draw, chest, sh=(1.6, 1.4), regions=[(Poly([at(-1.0, 36.0), at(4.0, 34.0), at(3.6, 29.0), at(-1.6, 30.0)]), ARM_TARNISH)])
    stroke(draw, [at(5.4, 37.6), at(8.0, 31.6), at(5.6, 26.2)], 0.9, lit(ARM, 0.5))
    # the neck: no neck, only the light where it would be, and the helm on it
    _arm_gap(draw, cx + d * 0.6, base - 40.0, 3.4, 1.6)
    _arm_helm(draw, cx + d * 1.0, base - 46.4 + abs(step) * 0.4, d, False)
    # the near pauldron, its arm down to the gauntlet on the grip
    _arm_plate(draw, Ell(cx - d * 0.6, base - 35.4, 6.2, 5.2), sh=(1.4, 1.2))
    stroke(draw, arc_pts(cx - d * 0.6, base - 35.4, 4.8, 3.6, 200, 340, 8), 0.8, ARM_DARK)
    _arm_plate(draw, Limb([at(0.6, 31.4), at(2.4, 24.4)], [2.8, 2.6]))
    _arm_gap(draw, cx + d * 2.4, base - 24.0, 1.4, 1.3)
    _arm_plate(draw, Limb([at(2.4, 24.0), at(3.6, 19.4)], [2.6, 2.6]))
    cel(draw, RRect(cx + d * 3.6 - 2.6, base - 20.6, cx + d * 3.6 + 2.6, base - 16.4, 1.2), ARM, sh=(0.6, 0.6), tone=ARM_DARK)


def draw_mob_hauntedarmour(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    step = float(ph)
    if d:
        _armour_side(draw, cx, base, d, step)
        return
    # head-on and from behind: the pauldrons the widest thing on it, the small helm between them, the
    # violet at its neck, waist, elbows and knees; the greatsword in its right gauntlet, its point on
    # the ground out to that side, dragged; from behind, the blade trailing behind it
    tilt = step * 2.0
    m = -1.0 if back else 1.0
    sx_ = -m       # its right side: the camera's left head-on, the camera's right from behind
    for s in (-1, 1):
        lift = 1.6 if step * s > 0 else 0.0
        hip, knee, foot = (cx + s * 4.2, base - 20.0), (cx + s * 5.0, base - 11.2 - lift * 0.5), (cx + s * 5.2, base - 3.2 - lift)
        _arm_plate(draw, Limb([hip, knee], [3.6, 3.0]))
        _arm_gap(draw, knee[0], knee[1] + (1.6 if back else -1.6), 1.8, 1.0)
        _arm_plate(draw, Limb([knee, foot], [3.0, 2.8]))
        if not back:
            cel(draw, Ell(knee[0], knee[1], 2.8, 2.4), ARM, sh=(0.6, 0.6), tone=ARM_DARK)
        _arm_plate(draw, RRect(foot[0] - 3.2, foot[1] - 0.6, foot[0] + 3.2, base - lift + 0.2, 1.2), sh=(0.0, 0.8))
    # the greatsword: in its right gauntlet, the blade out and down to its point on the ground
    hilt = (cx + sx_ * 15.0, base - 18.4 + step * sx_ * 0.6)
    tip = (cx + sx_ * 21.6, base - 0.8)
    if back:
        _arm_sword(draw, hilt, tip)
    _arm_gap(draw, cx, base - 25.4, 6.0, 1.6)
    tassets = Poly([(cx - 7.6, base - 25.0), (cx + 7.6, base - 25.0), (cx + 8.4, base - 17.8), (cx + 4.4, base - 16.4), (cx + 1.4, base - 18.0),
                    (cx - 1.4, base - 18.0), (cx - 4.4, base - 16.4), (cx - 8.4, base - 17.8)])
    _arm_plate(draw, tassets)
    chest = Poly(_rot([(cx - 9.4, base - 38.2), (cx + 9.4, base - 38.2), (cx + 10.0, base - 31.0), (cx + 7.6, base - 25.0),
                       (cx - 7.6, base - 25.0), (cx - 10.0, base - 31.0)], cx, base - 30.0, tilt))
    tarnish = [(Poly([(cx + m * 2.0, base - 34.6), (cx + m * 6.6, base - 35.0), (cx + m * 6.0, base - 30.6), (cx + m * 2.6, base - 30.2)]), ARM_TARNISH)]
    _arm_plate(draw, chest, sh=(1.6, 1.4), regions=tarnish)
    if not back:
        stroke(draw, [(cx, base - 37.6), (cx, base - 26.4)], 1.0, lit(ARM, 0.4))
    else:
        stroke(draw, [(cx, base - 37.6), (cx, base - 26.4)], 1.0, ARM_DARK)
    for s in (-1, 1):
        # the arms: from under the pauldrons down to the gauntlets, the violet at each elbow
        sh_, el, wr = (cx + s * 11.4, base - 33.0), (cx + s * 13.6, base - 25.4), (cx + s * 14.6, base - 19.4)
        _arm_plate(draw, Limb([sh_, el], [2.8, 2.6]))
        _arm_gap(draw, el[0], el[1], 1.5, 1.4)
        _arm_plate(draw, Limb([el, wr], [2.6, 2.8]))
        cel(draw, RRect(wr[0] - 2.6, wr[1] - 1.6, wr[0] + 2.6, wr[1] + 2.8, 1.2), ARM, sh=(0.6, 0.6), tone=ARM_DARK)
    for s in (-1, 1):
        p = Ell(cx + s * 11.2, base - 35.4, 6.0, 5.0)
        _arm_plate(draw, p, sh=(1.4, 1.2))
        stroke(draw, arc_pts(cx + s * 11.2, base - 35.4, 4.4, 3.2, 200, 340, 8), 0.8, ARM_DARK)
    if not back:
        _arm_sword(draw, hilt, tip)
        cel(draw, RRect(hilt[0] - 2.6, hilt[1] - 1.8, hilt[0] + 2.6, hilt[1] + 2.4, 1.2), ARM, sh=(0.6, 0.6), tone=ARM_DARK)
    _arm_gap(draw, cx, base - 39.6, 4.2, 1.6)
    _arm_helm(draw, cx + step * 0.4, base - 46.4, 0, back)


# ===================================================================
# MANDRAKE -- the briars' mob: a mandrake root that pulled itself up: a forked pale root on two stubby
# legs, a tuft of leaves on its crown, root hairs all over it, a wide screaming mouth. It spits.
# ===================================================================

# Quick, four to a camp, and it keeps a few cells off and spits. Small, and pale tan: the briars are
# wet black mud and dark thorns, and pale is what holds there. Its mouth is the face, wide and dark,
# its eyes only two pits over it; the leaves on its crown sway with each step. Not the Sporeling (a
# toadstool, a cap over a stem) nor the Treant (a tree that walks).
ROOT = (228, 204, 164)
ROOT_DARK = (186, 156, 118)
ROOT_HAIR = (164, 132, 98)
ROOT_MOUTH = (78, 28, 40)
ROOT_TONGUE = (206, 92, 104)
ROOT_PIT = (58, 38, 44)
ROOT_LEAF = (106, 158, 66)


def _mandrake_leaves(draw, x, y, sway, k=1.0):
    """The tuft on its crown: five leaves fanning up from (x, y), swaying with its step."""
    for (a, ln, w) in ((-62, 9.0, 3.4), (-30, 11.6, 3.8), (2, 12.6, 4.0), (32, 11.0, 3.6), (64, 8.4, 3.2)):
        ang = math.radians(-90 + a + sway)
        tip = (x + math.cos(ang) * ln * k, y + math.sin(ang) * ln * k)
        mid = (x + math.cos(ang) * ln * 0.5 * k + math.cos(ang + 1.57) * w * 0.4, y + math.sin(ang) * ln * 0.5 * k + math.sin(ang + 1.57) * w * 0.4)
        leaf_shape = Poly([(x, y), mid, tip, (x + math.cos(ang) * ln * 0.5 * k - math.cos(ang + 1.57) * w * 0.4,
                                              y + math.sin(ang) * ln * 0.5 * k - math.sin(ang + 1.57) * w * 0.4)])
        cel(draw, leaf_shape, ROOT_LEAF if abs(a) < 40 else shade(ROOT_LEAF, 0.7), sh=(0.6, 0.0), lw=0.7)
        stroke(draw, [(x, y), (x + math.cos(ang) * ln * 0.8 * k, y + math.sin(ang) * ln * 0.8 * k)], 0.5, shade(ROOT_LEAF, 1.0))


def _mandrake_hairs(draw, x, y, rx, ry, side=0):
    """Root hairs off the bulb: a few thin wisps standing out from its sides."""
    for (a, ln) in ((200, 2.6), (232, 2.0), (318, 2.2), (345, 2.8), (160, 2.4)):
        if side and ((side > 0) != (math.cos(math.radians(a)) > 0)):
            continue
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        root = (x + ca * rx * 0.96, y + sa * ry * 0.96)
        stroke(draw, [root, (root[0] + ca * ln, root[1] + sa * ln * 0.6 + 0.6)], 0.5, ROOT_HAIR)


def draw_mob_mandrake(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    sway = step * 9.0
    bx, by = cx + step * 0.6, base - 11.6
    # the legs: the root's fork, stubby, stepping
    for s in (-1, 1):
        lift = 1.4 if step * s > 0 else 0.0
        if d:
            near = s > 0
            fx = bx + d * ((step if near else -step) * 2.6 + (0.0 if near else -1.4))
            cel(draw, Limb([(bx + d * (0.4 if near else -1.2), by + 5.0), (fx, base - 0.6 - lift)], [2.4, 1.2]),
                ROOT if near else ROOT_DARK, sh=(0.5, 0.0), tone=ROOT_DARK)
        else:
            cel(draw, Limb([(bx + s * 2.6, by + 5.4), (bx + s * 3.8, base - 0.6 - lift)], [2.4, 1.2]), ROOT, sh=(0.5, 0.0), tone=ROOT_DARK)
    # the little root arms, flung out as it screams
    for s in (-1, 1):
        if d and s != d:
            continue
        ax = s if not d else d
        cel(draw, Limb([(bx + ax * 5.8, by - 0.4), (bx + ax * 9.4, by - 2.6 - step * s * 0.8), (bx + ax * 11.2, by - 1.4)], [1.2, 0.8, 0.3]),
            ROOT, sh=None, lw=0.6)
    # the bulb: fat at the shoulders, tapering into the fork, ringed with a few wrinkles
    bulb = [Ell(bx, by, 7.2, 7.6), Poly([(bx - 4.6, by + 4.0), (bx + 4.6, by + 4.0), (bx + 2.6, by + 7.4), (bx - 2.6, by + 7.4)])]
    blob(draw, bulb, ROOT, sh=(1.4, 1.2), tone=ROOT_DARK)
    for k in (-1.4, 2.6):
        stroke(draw, arc_pts(bx, by + k, 6.4, 1.6, 20, 160, 8) if not d else arc_pts(bx - d * 1.0, by + k, 5.6, 1.4, 20, 160, 8), 0.6, ROOT_DARK)
    _mandrake_hairs(draw, bx, by, 7.2, 7.6, side=-d if d else 0)
    _mandrake_leaves(draw, bx, by - 6.8, sway, k=1.0)
    if back:
        stroke(draw, [(bx - 0.6, by - 5.4), (bx + 0.4, by + 4.0)], 0.6, ROOT_DARK)
        return
    gape = 0.8 + abs(step) * 0.8
    if d:
        mx = bx + d * 3.6
        Poly([(mx - d * 1.0, by + 0.4), (mx + d * 4.0, by - 0.8 - gape * 0.4), (mx + d * 4.2, by + 2.6 + gape), (mx - d * 0.6, by + 2.4)]).draw(draw, fill=ROOT_MOUTH)
        Ell(mx + d * 2.4, by + 2.0 + gape * 0.6, 1.4, 0.8).draw(draw, fill=ROOT_TONGUE)
        Ell(bx + d * 3.4, by - 3.2, 0.9, 1.1).draw(draw, fill=ROOT_PIT)
        return
    mouth = Poly([(bx - 4.4, by + 0.2), (bx - 1.4, by - 0.6), (bx + 1.4, by - 0.6), (bx + 4.4, by + 0.2), (bx + 3.0, by + 3.4 + gape),
                  (bx, by + 4.4 + gape), (bx - 3.0, by + 3.4 + gape)])
    cel(draw, mouth, ROOT_MOUTH, sh=None, lw=0.7)
    Ell(bx, by + 2.8 + gape, 2.2, 1.1).draw(draw, fill=ROOT_TONGUE)
    for s in (-1, 1):
        Ell(bx + s * 2.8, by - 3.6, 0.95, 1.2).draw(draw, fill=ROOT_PIT)
        stroke(draw, [(bx + s * 1.6, by - 5.6), (bx + s * 4.0, by - 5.0)], 0.6, ROOT_DARK)


MOB_HOLLOW_DRAW_FUNCTIONS = {
    "mob_werewolf": draw_mob_werewolf,
    "mob_lanternjack": draw_mob_lanternjack,
    "mob_crow": draw_mob_carrioncrow,
    "mob_armour": draw_mob_hauntedarmour,
    "mob_mandrake": draw_mob_mandrake,
}


def main():
    for name, draw_func in MOB_HOLLOW_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_HOLLOW_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
