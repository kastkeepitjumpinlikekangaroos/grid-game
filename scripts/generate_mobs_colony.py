#!/usr/bin/env python3
"""The mobs of the Colony's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, the Scrap Drone's neighbours (generate_mobs_middle.py), each made to hold on the
badlands' brown earth and the scrub's grass: a mid tone on which brown, tan and orange are gone and
cool colours, dark things and saturated things stand. Each lays its poses out itself (`mob_kit`:
SPRITES.md, *A mob's own poses*), its head or its face a size up (2026-12-10):

- the Scrub Stalker, of the scrub, quick and light: low and long on six lean legs that run in two sets
  of three, a teal hide under a violet back barred with dark stripes, a big wedge of a head with four
  yellow lights for eyes under a scowling ridge, an underbite with two fangs, a crest of big pink quills
  from its brow to its rump, a dark whip of a tail with a pink barb cocked over its back; it hisses,
  crouches with its quills up and pounces, raking;
- the Shardling, of the crystal flats, quick and light: a living crystal, a big cut gem under a crown
  of three great shards, two stubby shard arms, hopping on three shard legs, one hot hexagonal facet
  for an eye with a slit in it under a dark facet drawn down in a V, its core's fire grinning through a
  jagged crack. Cyan and white with deep blue shadow facets, since the flats' own crystals are magenta;
  it draws a shard arm back over its crown and flings it;
- the Drill Bot, of the canyons, slow and heavy: a mining machine nobody switched off, a squat hull of
  chipped hazard yellow, domed like a head, with black chevrons and rust on two short tracked feet, its
  right arm a great cone of grooved steel and its left a claw, one red lens glaring in a dark slot
  under a steel bumper drawn down in a V, an amber beacon on its roof, a stack puffing smoke, a cable
  hanging from under it; it heaves the drill up and drives it into the ground. The Drone's kin (its red
  eye, its hazard marks, its claw, its rust) with its feet on the ground;
- the Dustworm, of the dust plain, slow and heavy: a fat ringed worm reared up out of a mound of broken
  earth as tall as the frame, grey-violet with dark plates down its back and a pale underside, a head
  that is all mouth, four pointed pink lips round a round maw ringed with teeth (one gone, one gold),
  no eyes, a few bristles. The mound is under it in every frame; it undulates, rears with its mouth
  shut and lunges with it gaping.

None has the roster's big eye (`ms_eye`): four yellow lights, a glowing facet, a lens, and no eye
at all.

    python3 scripts/generate_mobs_colony.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    TOOTH, Ell, Limb, Poly, RRect, arc_pts, bez as _bez, blob, burst, cel, creature_setup as _setup,
    generate_character, glow, ink, lit, mix, shade, sparkle, stroke, xform,
)
from mob_kit import Gait, brow, dust, fang, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself


def _pick(g, stand, idle=None, ready=None, strike=None, walk=None):
    """`Gait.k` for a value that is not a number (a point, a pair): standing's unless the pose names its own
    (idle's for both its steps)."""
    if g.ready and ready is not None:
        return ready
    if g.strike and strike is not None:
        return strike
    if g.idle and idle is not None:
        return idle
    if g.walking and walk is not None:
        return walk
    return stand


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


class _Clip(object):
    """A region: `region` where it crosses `mark` (a crease across a body, on its belly alone)."""

    def __init__(self, region, mark):
        self.region, self.mark = region, mark

    def draw(self, d, fill=None, outline=None, width=1):
        layer, clip = d.sub(), d.sub()
        self.region.draw(layer, fill=fill)
        self.mark.draw(clip, fill=fill)
        d.merge(layer, clip=clip)


def _tuft(x, y, dx, dy, w):
    """A quill or a bristle: a spike rooted at (x, y), `w` either side of it, its point at
    (x + dx, y + dy)."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)])


def _oval(x, y, along, across, ang, n=22):
    """An ellipse centred on (x, y), `along` its half-length in the direction `ang` and `across`
    its half-width."""
    return Poly(xform(arc_pts(0.0, 0.0, along, across, 0.0, 360.0, n)[:-1], x, y, ang))


def _smooth(pts, n=8):
    """Points along a smooth curve through every one of `pts` (a Catmull-Rom spline), `n` to a span."""
    out, m = [], len(pts)
    for i in range(m - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t2
                                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t3) for a in (0, 1)))
    out.append(pts[-1])
    return out


def _resample(pts, step):
    """Points every `step` along a polyline, its first among them."""
    out, need = [pts[0]], step
    for a, b in zip(pts, pts[1:]):
        seg, pos = math.hypot(b[0] - a[0], b[1] - a[1]), 0.0
        while seg - pos >= need:
            pos += need
            t = pos / seg
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            need = step
        need -= seg - pos
    return out


def _frames(pts):
    """For each point of a polyline, the unit direction it runs in there and the unit normal on
    its right hand (screen right, for a line running up the screen)."""
    out, n = [], len(pts)
    for i in range(n):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        out.append(((dx / ln, dy / ln), (-dy / ln, dx / ln)))
    return out


def _ribbon(pts, widths, lo, hi):
    """The strip of a limb along `pts` (half-widths `widths`) between `lo` and `hi` of the way
    across it: -1 is its left-hand edge, 1 its right-hand one."""
    a, b = [], []
    for (x, y), w, (_, (nx, ny)) in zip(pts, widths, _frames(pts)):
        a.append((x + nx * w * lo, y + ny * w * lo))
        b.append((x + nx * w * hi, y + ny * w * hi))
    return Poly(a + b[::-1])


# ===================================================================
# SCRUB STALKER (144) -- the Colony's scrub: a lean six-legged predator, low and long, teal under a
# violet back barred dark, a big wedge of a head with four yellow lights for eyes under a scowl, a
# crest of pink quills, a dark whip of a tail with a pink barb cocked over its back
# ===================================================================

# Fast and light, four to a camp. Its ground is the scrub's grass and brown earth, on which teal is
# neither: the hide is teal, the back violet, the bars and the feet a dark indigo, the belly and jaw a
# pale aqua, and the two things seen first are the quills (pink, which nothing else in the zone is) and
# the eyes. It is no Wolf (grey, eared, bushy-tailed), no Panther (black, sleek) and no Monitor (splayed,
# spotted): six legs, a head with no ears, quills where a mane would be, a barbed whip of a tail carried
# up over its back like a scorpion's. Drawn as a chibi of a hunter (2026-12-10, `mob_kit`): the head a size
# and more up, a wedge with an underbite and two fangs up out of it, two big eyes and two small, burning,
# under a dark ridge drawn down to the snout; the quills fewer and bigger, a crest from the brow to the
# rump. It runs on its legs in two sets of three (the near fore and hind with the far middle, then the
# others), as an insect does; standing, its quills rise and fall and the barb twitches, then it hisses,
# jaws open; it crouches to spring, head low, quills up, the barb cocked high, and pounces off its hind
# legs, the fore claws raking out ahead (a pale rake: the game draws the blow).
ST_HIDE = (46, 152, 160)
ST_HIDE_FAR = (30, 108, 128)
ST_BACK = (96, 86, 184)
ST_STRIPE = (46, 36, 98)
ST_BELLY = (176, 232, 214)
ST_QUILL = (255, 118, 186)
ST_QUILL_SH = (214, 70, 150)
ST_EYE = (255, 232, 84)
ST_EYE_HOT = (255, 252, 214)
ST_CLAW = (236, 246, 238)
ST_MOUTH = (90, 24, 64)
ST_INK = (22, 52, 78)
ST_QUILL_INK = (120, 26, 84)
ST_RAKE = (236, 250, 244)
ST_K = 1.06          # the body a little up
ST_HEAD_K = 1.34     # the head a size and more up


def _st_eye(draw, x, y, r, glare=1.0):
    """One of its four eyes: a yellow light in a dark socket, a little halo, a hot middle."""
    glow(draw, x, y, r * 2.4, ST_EYE, 0.55 * glare)
    Ell(x, y, r + 0.75, r + 0.6).draw(draw, fill=ST_STRIPE)
    Ell(x, y, r, r * 0.9).draw(draw, fill=ST_EYE)
    Ell(x - r * 0.2, y - r * 0.22, r * 0.45, r * 0.42).draw(draw, fill=ST_EYE_HOT)


def _st_foot(draw, x, y, d=0, r=2.3, far=False, claws=True, spread=0.0):
    """A dark two-toed foot, its claws pale."""
    if claws and not far:
        for kk in ((0, 1) if d else (-1, 1)):
            if d:
                rx = x + d * (r + 0.3 - kk * 1.5)
                Poly([(rx - d * 0.8, y - 0.4), (rx + d * (1.8 + spread), y + r * 0.62 - spread * 0.5), (rx - d * 0.8, y + r * 0.66)]).draw(draw, fill=ST_CLAW)
            else:
                rx = x + kk * r * 0.55
                Poly([(rx - 0.8, y + 0.2), (rx + 0.8, y + 0.2), (rx + kk * (0.4 + spread * 0.4), y + r * 0.62 + 1.1)]).draw(draw, fill=ST_CLAW)
    cel(draw, Ell(x + d * 0.6, y, r, r * 0.62), shade(ST_STRIPE, 0.7) if far else ST_STRIPE, sh=None, lw=0.8, line_color=ST_INK)


def _st_tail(draw, pts, w0=1.9, w1=0.9, barb=1.0):
    """The whip: a thin dark tail through `pts`, a pink barb at its tip."""
    n = len(pts)
    (ax, ay), (ex, ey) = pts[-2], pts[-1]
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    mass(draw, Poly(lock(ex - tx * 1.2, ey - ty * 1.2, tx * 5.6 * barb, ty * 5.6 * barb, 2.2 * barb, 0.25)), ST_QUILL, sh=(0.8, 0.8), hi=None, lw=0.9,
         tone=ST_QUILL_SH, line_col=ST_INK)
    mass(draw, Limb(pts, [w0 + (w1 - w0) * i / (n - 1.0) for i in range(n)], cap=True), ST_STRIPE, sh=(0.6, 0.6), hi=(0.5, 0.5), lw=0.9,
         hi_tone=lit(ST_STRIPE, 1.6), line_col=ST_INK)


def _st_rake(draw, x, y, ang, length=7.0, gap=2.4):
    """Claw marks where its fore claws rake: three pale strokes side by side along `ang` (degrees, 0 to the
    right, 90 down), each on a dark rim, bowed a little, the middle one longest."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    nx, ny = -sa, ca
    for i in (-1, 0, 1):
        ln = length * (1.0 if i == 0 else 0.8)
        ox, oy = x + nx * i * gap, y + ny * i * gap
        pts = [(ox - ca * ln * 0.5, oy - sa * ln * 0.5), (ox + nx * 0.7, oy + ny * 0.7), (ox + ca * ln * 0.5, oy + sa * ln * 0.5)]
        stroke(draw, pts, 2.2, ST_INK)
        stroke(draw, pts, 1.1, ST_RAKE)


def _st_quills(draw, roots, raise_, d=1, lw=0.9):
    """The crest: a pink quill from each (x, y, length, lean) root, one mass, raised by `raise_`."""
    shapes = []
    for (x, y, h, lean) in roots:
        hh = h * (1.0 + 0.32 * raise_)
        a = math.radians(lean * (1.0 - 0.55 * raise_))
        shapes.append(Poly(lock(x, y + 1.6, -math.sin(a) * hh * d, -math.cos(a) * hh, 2.7, 0.25)))
    mass(draw, shapes, ST_QUILL, sh=(1.0, 1.0), hi=(0.8, 0.8), tone=ST_QUILL_SH, hi_tone=(255, 196, 226), lw=lw, line_col=ST_QUILL_INK)


def _st_head_side(draw, hx, hy, d, tilt, gape, k, glare=1.0):
    """The head in profile from its neck at (hx, hy): a long wedge to the snout, the lower jaw dropped
    about its hinge by `gape`, two fangs up out of the underbite, its near two eyes under the ridge."""
    at = frame_at(hx, hy, d * tilt, d, k)
    ga = gape * 30.0
    jaw = [(0.8, 1.0), (5.1, 2.8), (9.9, 2.6), (11.4, 1.6), (10.7, 0.4), (5.1, 0.6), (0.8, -0.6)]
    jaw_t = [xform([(u - 1.0, v - 0.6)], 1.0, 0.6, ga)[0] for (u, v) in jaw]
    if gape > 0.15:
        mouth = [(1.0, 0.4), (10.7, -0.2)] + [xform([(10.2, 1.4)], 1.0, 0.6, ga)[0], xform([(4.2, 1.8)], 1.0, 0.6, ga)[0]]
        cel(draw, Poly(at(mouth)), ST_MOUTH, sh=None, lw=0.8, line_color=ST_INK)
    under = [xform([(u - 1.0, v - 0.6)], 1.0, 0.6, ga)[0] for (u, v) in ((0.0, 1.6), (11.9, 1.0), (11.9, 4.0), (0.0, 4.0))]
    mass(draw, Poly(at(jaw_t)), ST_HIDE, sh=(0.5, 1.0), hi=None, lw=1.0, tone=shade(ST_HIDE, 1.3), line_col=ST_INK,
         patches=[(Poly(at(under)), ST_BELLY)])
    for u in (9.3, 8.2):
        (fx, fy), = at([xform([(u, 0.8)], 1.0, 0.6, ga)[0]])
        (tx, ty), = at([xform([(u + 0.4, -1.8)], 1.0, 0.6, ga)[0]])
        fang(draw, fx, fy, tx - fx, ty - fy, 0.75, TOOTH)
    skull = spline([(-2.4, -4.2), (2.0, -6.8), (7.1, -5.8), (10.9, -3.2), (12.6, -0.8), (11.6, 1.0), (6.0, 1.4), (0.8, 2.0), (-2.4, 1.8)], n=5)
    stripe = [(-2.9, -8.4), (7.6, -8.0), (12.1, -3.6), (10.7, -2.6), (6.8, -4.6), (1.7, -4.6), (-2.9, -3.6)]
    mass(draw, Poly(at(skull)), ST_HIDE, tone=shade(ST_HIDE, 1.3), line_col=ST_INK, gloss=None,
         patches=[(Poly(at(stripe)), ST_BACK), (Poly(at([(-2.5, 0.6), (11.9, -0.2), (11.9, 2.4), (-2.5, 2.4)])), ST_BELLY)])
    (nx, ny), = at([(11.7, -1.2)])
    Ell(nx, ny, 0.6, 0.5).draw(draw, fill=ST_STRIPE)
    for (u, v, r) in ((6.0, -2.8, 1.85), (10.0, -1.6, 1.25)):
        (ex, ey), = at([(u, v)])
        _st_eye(draw, ex, ey, r * k * 0.82, glare)
    # the ridge over them, drawn down toward the snout: a scowl
    (b0x, b0y), (b1x, b1y) = at([(2.9, -5.4), (9.9, -2.6)])
    brow(draw, b0x, b0y, b1x, b1y, 1.2, 0.45, ST_STRIPE)


def _stalker_side(draw, g, cx, base, d):
    step = g.step
    crouch = g.k(0.0, 0.0, 0.3, ready=3.0, strike=-1.6, walk=(-1.0 if g.passing else 0.0))
    lean = g.k(0.0, 0.0, 0.0, ready=5.0, strike=-9.0, walk=-1.5 * abs(step))
    bx = cx - d * 2.0 + d * g.k(0.0, ready=-1.2, strike=-0.4)
    by = base - 14.6 + crouch
    k = ST_K
    at = frame_at(bx, by, d * lean, d, k)
    rais = g.k(0.0, 0.5, 1.0, ready=1.4, strike=0.6, walk=0.2)
    gape = g.k(0.1, 0.1, 0.95, ready=0.55, strike=1.0)
    tilt = g.k(0.0, 2.0, -14.0, ready=12.0, strike=-6.0, walk=step * 2.0)
    glare = g.k(1.0, 1.0, 1.2, ready=1.5, strike=1.4)

    def leg(u, phase, kind, near):
        """A leg from its hip at `u` along the body: fore, middle or hind, in step by `phase`."""
        off = (0.0, 0.0) if near else (2.2, -0.9)
        col = ST_HIDE if near else ST_HIDE_FAR
        sw = step * phase * (1.0 if near else -1.0) * 3.6
        lift = 1.8 if sw > 0 else 0.0
        hip = at([(u + off[0], -1.0)])[0]
        fx = bx + d * k * (u + off[0] + sw) + (0.0 if g.acting else 0.0)
        fy = base + off[1] - lift
        if g.ready:
            fx += d * {"fore": 1.6, "mid": 0.6, "hind": -1.8}[kind]
        if g.strike:
            if kind == "fore":
                fx, fy = bx + d * k * (u + 9.0 + (0.0 if near else 1.4)), base - 9.0 + (0.0 if near else -1.2)
            elif kind == "mid":
                fx, fy = bx + d * k * (u + 4.0), base - 3.6 + off[1]
            else:
                fx, fy = bx + d * k * (u - 5.0), base + off[1]
        if kind == "hind":
            knee = (hip[0] + d * 3.4, hip[1] + 4.4)
            pts, w = [hip, knee, (fx - d * 1.6, fy - 4.4), (fx, fy - 1.9)], [3.4, 2.6, 1.8, 1.6]
        else:
            knee = (hip[0] + d * (-1.6 if kind == "fore" else -0.8) + (fx - hip[0]) * 0.3, hip[1] + 4.6)
            pts, w = [hip, knee, (fx, fy - 1.9)], [2.8, 2.1, 1.7]
        mass(draw, Limb(pts, w), col, sh=(0.8, 0.6), hi=None, lw=1.0, tone=shade(col, 1.2), line_col=ST_INK)
        _st_foot(draw, fx, fy - 1.6, d, 2.3, far=not near, spread=1.2 if (g.strike and kind == "fore") else 0.0)

    # the far three, behind everything but the tail
    for (u, phase, kind) in ((-10.6, 1.0, "hind"), (2.4, -1.0, "mid"), (8.2, 1.0, "fore")):
        leg(u, phase, kind, False)
    # the whip: up over the back from the rump, the barb cocked forward over it
    tail = _pick(g, [(-12.0, -4.0), (-17.4, -6.0), (-20.0, -15.0), (-16.6, -23.0), (-9.4, -23.6)],
                 idle=([(-12.0, -4.0), (-17.4, -6.0), (-20.0, -15.6), (-16.0, -23.6), (-8.4, -25.0)] if g.t == 2 else None),
                 ready=[(-12.0, -4.0), (-17.0, -8.0), (-18.6, -18.0), (-13.0, -26.0), (-4.0, -26.6)],
                 strike=[(-12.0, -4.0), (-15.6, -5.6), (-16.8, -11.6), (-15.6, -18.6), (-12.0, -22.6)],
                 walk=[(-12.0, -4.0), (-17.4, -6.0 + step), (-20.0, -15.0 + step), (-16.6 + step, -23.0), (-9.4 + step * 1.6, -23.6)])
    _st_tail(draw, at(spline(tail, closed=False, n=4)))
    # the crest of quills, from the neck to the rump, under the body's line
    roots = [(7.4, -6.0, 9.0, 30.0), (3.0, -6.4, 10.6, 38.0), (-1.4, -6.2, 9.6, 46.0), (-5.8, -5.8, 8.0, 54.0), (-10.0, -5.0, 6.2, 60.0)]
    _st_quills(draw, [(*at([(u, v)])[0], h, a + d * 0.0) for (u, v, h, a) in roots], rais, d)
    # the near three, before the body so it covers their tops (lined over it, they were slabs)
    for (u, phase, kind) in ((-10.6, 1.0, "hind"), (2.4, -1.0, "mid"), (8.2, 1.0, "fore")):
        leg(u, phase, kind, True)
    body = [Poly(at(oval(5.4, -1.8, 7.4, 5.6))), Poly(at(oval(-3.0, -1.4, 9.6, 4.6))), Poly(at(oval(-10.4, -1.4, 5.6, 5.4)))]
    saddle = Poly(at([(-17.0, -12.0), (14.0, -12.0), (14.0, -2.6), (8.0, -2.0), (0.0, -3.0), (-8.0, -2.4), (-17.0, -2.0)]))
    bars = [Poly(at([(u - 1.6, -9.0), (u + 1.6, -9.0), (u - 1.0, 0.4)])) for u in (8.6, 4.4, 0.2, -4.0, -8.2, -12.2)]
    belly = Poly(at([(-17.0, 1.6), (-8.0, 2.4), (0.0, 1.8), (8.0, 2.4), (14.0, 2.0), (14.0, 8.0), (-17.0, 8.0)]))
    mass(draw, body, ST_HIDE, tone=shade(ST_HIDE, 1.3), line_col=ST_INK,
         patches=[(saddle, ST_BACK)] + [(b, ST_STRIPE) for b in bars] + [(belly, ST_BELLY)])
    hx, hy = at([(9.4, -3.2)])[0]
    _st_head_side(draw, hx, hy, d, lean + tilt, gape, ST_HEAD_K, glare)
    if g.strike:
        rx, ry = at([(20.6, 3.0)])[0]
        _st_rake(draw, rx, ry, 90.0 + d * 30.0, 7.4, 2.3)


def _stalker_front(draw, g, cx, base, back):
    step = g.step
    crouch = g.k(0.0, 0.0, 0.3, ready=2.6, strike=-0.6, walk=(-1.0 if g.passing else 0.0))
    by = base - 14.0 + crouch
    rais = g.k(0.0, 0.5, 1.0, ready=1.4, strike=0.6, walk=0.2)
    gape = g.k(0.1, 0.1, 0.95, ready=0.6, strike=1.0)
    glare = g.k(1.0, 1.0, 1.2, ready=1.5, strike=1.4)
    sway = g.k(0.0, walk=step * 0.8)
    x = cx + sway
    if back:
        # going away: the haunches and the hind legs nearest, the violet back barred from the spine, the
        # crest of quills up it to a head beyond, the middle legs out past the rump, the whip cocked up to
        # one side
        hx, hy = x - sway * 0.6, by - 13.0
        mass(draw, Poly(oval(hx, hy, 6.6, 4.6)), ST_HIDE_FAR, tone=shade(ST_HIDE_FAR, 1.2), line_col=ST_INK,
             patches=[(Poly(oval(hx, hy - 2.6, 6.0, 3.0)), shade(ST_BACK, 0.6))])
        for s in (-1, 1):
            lift = 1.6 if step * s > 0 else 0.0
            mass(draw, Limb([(x + s * 6.6, by - 6.0), (x + s * 12.6, by - 3.0), (x + s * 12.4, base - 6.6 - lift)], [2.4, 1.9, 1.6]), ST_HIDE_FAR,
                 sh=(0.6, 0.4), hi=None, lw=1.0, line_col=ST_INK)
            _st_foot(draw, x + s * 12.6, base - 6.1 - lift, 0, 1.9, far=True)
        roots = [(x + (i - 2) * 0.0, by - 9.4 - i * 2.2, 6.6 - i * 0.4, (8.0 if i % 2 else -8.0)) for i in range(5)]
        _st_quills(draw, [(rx + (1.6 if i % 2 else -1.6), ry, h, a) for i, (rx, ry, h, a) in enumerate(roots)], rais)
        rump = [Poly(oval(x, by - 3.6, 9.8, 6.8)), Poly(oval(x - 6.0, by - 0.6, 4.8, 5.2)), Poly(oval(x + 6.0, by - 0.6, 4.8, 5.2))]
        saddle = Poly([(x - 6.6, by - 13.0), (x + 6.6, by - 13.0), (x + 5.4, by - 4.4), (x + 2.4, by + 1.6), (x - 2.4, by + 1.6), (x - 5.4, by - 4.4)])
        bars = [Poly([(x, y - 1.4), (x, y + 1.6), (x + s * 10.0, y + 3.6)]) for y in (by - 9.0, by - 5.0, by - 1.2) for s in (-1, 1)]
        for s in (-1, 1):
            lift = 1.8 if step * s < 0 else 0.0
            mass(draw, Limb([(x + s * 7.2, by + 0.4), (x + s * 10.6, by + 4.6), (x + s * 9.0, base - 2.2 - lift)], [3.3, 2.6, 2.0]), ST_HIDE,
                 sh=(0.8, 0.4), hi=None, lw=1.0, line_col=ST_INK)
            _st_foot(draw, x + s * 9.2, base - 1.7 - lift, 0, 2.5, claws=False)
        mass(draw, rump, ST_HIDE, tone=shade(ST_HIDE, 1.3), line_col=ST_INK, patches=[(saddle, ST_BACK)] + [(b, ST_STRIPE) for b in bars])
        tip = _pick(g, (x + 17.0, by - 20.0), idle=(x + 18.0, by - 21.6), ready=(x + 11.0, by - 25.0), strike=(x + 20.0, by - 14.0),
                    walk=(x + 17.0 + step * 1.6, by - 20.0))
        _st_tail(draw, spline([(x + 3.0, by - 5.0), (x + 11.0, by - 6.0), (x + 18.0, by - 11.0), tip], closed=False, n=4), w0=2.0, w1=1.0)
        if g.strike:
            _st_rake(draw, x - 13.0, by - 17.0, 70.0, 6.6, 2.1)
        return
    # coming at the camera: the wedge of the head lowest and nearest, four lights in it; the shoulders over it
    # and the quills over them; the fore legs either side of the head, the middle pair out beside them, the
    # hind pair and the haunches beyond, the whip up over the back
    tip = _pick(g, (x + 12.0, by - 30.0), idle=(x + 13.0, by - 31.6), ready=(x + 5.0, by - 33.6), strike=(x + 15.0, by - 24.0),
                walk=(x + 12.0 + step * 1.6, by - 30.0))
    _st_tail(draw, spline([(x + 1.0, by - 10.0), (x + 4.0, by - 20.0), (x + 13.0, by - 24.0), tip], closed=False, n=4))
    for s in (-1, 1):
        lift = 1.4 if step * s > 0 else 0.0
        mass(draw, Limb([(x + s * 7.2, by - 6.0), (x + s * 11.6, by - 2.6), (x + s * 11.0, base - 6.4 - lift)], [2.4, 1.9, 1.6]), ST_HIDE_FAR,
             sh=(0.6, 0.4), hi=None, lw=1.0, line_col=ST_INK)
        _st_foot(draw, x + s * 11.2, base - 5.9 - lift, 0, 1.9, far=True)
    mass(draw, Poly(oval(x, by - 8.0, 8.8, 5.6)), shade(ST_BACK, 0.8), tone=shade(ST_BACK, 1.6), line_col=ST_INK)
    roots = [(x + kk * 3.0, by - 10.4 + abs(kk) * 0.9, 8.4 - abs(kk) * 1.6, kk * 14.0) for kk in (-2, -1, 0, 1, 2)]
    _st_quills(draw, roots, rais)
    for s in (-1, 1):
        lift = 1.6 if step * s < 0 else 0.0
        mass(draw, Limb([(x + s * 7.4, by - 5.4), (x + s * 13.0, by - 1.0), (x + s * 13.0, base - 3.8 - lift)], [2.6, 2.1, 1.7]), ST_HIDE,
             sh=(0.6, 0.4), hi=None, lw=1.0, line_col=ST_INK)
        _st_foot(draw, x + s * 13.2, base - 3.3 - lift, 0, 2.2)
    chest = Poly(oval(x, by - 5.2, 10.0, 6.4))
    mass(draw, chest, ST_HIDE, tone=shade(ST_HIDE, 1.3), line_col=ST_INK,
         patches=[(Poly([(x - 12.0, by - 14.0), (x + 12.0, by - 14.0), (x + 12.0, by - 6.6), (x - 12.0, by - 6.6)]), ST_BACK)]
         + [(Poly([(x + s * 6.4, by - 13.0), (x + s * 9.2, by - 13.0), (x + s * 7.6, by - 3.0)]), ST_STRIPE) for s in (-1, 1)])
    # the fore legs: straight down either side of the head, or thrown up beside it in the strike
    for s in (-1, 1):
        if g.strike:
            pts = [(x + s * 6.0, by - 2.0), (x + s * 13.0, by - 6.0), (x + s * 15.6, by - 12.0)]
            mass(draw, Limb(pts, [2.8, 2.3, 1.9]), ST_HIDE, sh=(0.6, 0.4), hi=None, lw=1.0, line_col=ST_INK)
            _st_foot(draw, x + s * 15.8, by - 13.4, 0, 2.4, spread=1.0)
            continue
        wide = g.k(0.0, ready=2.0)
        fy = base - (1.6 if step * s < 0 else 0.0)
        mass(draw, Limb([(x + s * 5.6, by - 0.6), (x + s * (7.4 + wide), by + 4.0), (x + s * (6.6 + wide), fy - 2.4)], [2.8, 2.3, 1.9]), ST_HIDE,
             sh=(0.6, 0.4), hi=None, lw=1.0, line_col=ST_INK)
        _st_foot(draw, x + s * (6.7 + wide), fy - 1.9, 0, 2.6)
    # the head: a broad wedge from a brow as wide as the chest down to the point of the snout
    hk = ST_HEAD_K * g.k(1.0, ready=0.96, strike=1.1)
    hx, hy = x + step * 0.4, by + g.k(0.6, ready=0.6, strike=-0.4)

    def H(pts):
        return [(hx + u * hk, hy + v * hk) for (u, v) in pts]

    if gape > 0.15:
        mouth = H([(-3.4, 3.4), (3.4, 3.4), (2.6, 6.0 + gape * 3.0), (0.0, 7.2 + gape * 3.4), (-2.6, 6.0 + gape * 3.0)])
        cel(draw, Poly(mouth), ST_MOUTH, sh=None, lw=0.8, line_color=ST_INK)
    jw = gape * 2.8
    jaw = H([(-3.4, 4.0 + jw), (3.4, 4.0 + jw), (2.2, 7.4 + jw), (0.0, 8.4 + jw), (-2.2, 7.4 + jw)])
    mass(draw, Poly(jaw), ST_HIDE, sh=(0.6, 1.0), hi=None, lw=1.0, tone=shade(ST_HIDE, 1.3), line_col=ST_INK,
         patches=[(Poly(H([(-4.0, 6.6 + jw), (4.0, 6.6 + jw), (4.0, 9.0 + jw), (-4.0, 9.0 + jw)])), ST_BELLY)])
    for s in (-1, 1):
        (fx, fy), = H([(s * 1.9, 4.6 + jw)])
        fang(draw, fx, fy, s * 0.2, -2.4 * hk, 0.8, TOOTH)
    # the head: a wedge from a brow as wide as the chest down the screen to the point of its snout
    skull = spline(H([(-6.8, -5.0), (-3.0, -7.4), (3.0, -7.4), (6.8, -5.0), (6.0, -0.6), (3.4, 3.8), (1.4, 6.0), (0.0, 6.4), (-1.4, 6.0), (-3.4, 3.8),
                      (-6.0, -0.6)]), n=5)
    stripe = H([(-2.4, -8.4), (2.4, -8.4), (1.5, 1.8), (0.0, 4.6), (-1.5, 1.8)])
    bars = [H([(s * 3.0, -7.8), (s * 3.4, -5.6), (s * 7.2, -6.4)]) for s in (-1, 1)]
    mass(draw, Poly(skull), ST_HIDE, tone=shade(ST_HIDE, 1.3), line_col=ST_INK,
         patches=[(Poly(stripe), ST_BACK)] + [(Poly(b), ST_STRIPE) for b in bars])
    for s in (-1, 1):
        (nx, ny), = H([(s * 0.9, 4.8)])
        Ell(nx, ny, 0.5, 0.6).draw(draw, fill=ST_STRIPE)
        ex, ey = H([(s * 3.8, -3.2)])[0]
        _st_eye(draw, ex, ey, 1.6 * hk * 0.86, glare)
        ex, ey = H([(s * 3.4, 0.4)])[0]
        _st_eye(draw, ex, ey, 1.1 * hk * 0.86, glare)
        (b0x, b0y), (b1x, b1y) = H([(s * 6.4, -6.2), (s * 1.4, -4.0)])
        brow(draw, b0x, b0y, b1x, b1y, 1.0, 0.4, ST_STRIPE)
    if g.strike:
        for s in (-1, 1):
            _st_rake(draw, x + s * 14.6, by - 6.0, 90.0 - s * 30.0, 7.0, 2.2)


def draw_mob_stalker(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _stalker_side(draw, g, cx, base, d)
    else:
        _stalker_front(draw, g, cx, base, back)


# ===================================================================
# SHARDLING (145) -- the Colony's crystal flats: a living crystal, a big cut gem with a crown of
# shards and two stubby shard arms, hopping on three shard legs, one hot facet for an eye under
# a scowling facet, a crack of its core's fire for a mouth
# ===================================================================

# Fast and light: it hops (the stride frames off the ground, leaning one way and then the other, the
# passing frame highest) and flings slivers from a few cells off. The flats' own crystals are magenta
# and violet and they are scenery, so this is cyan and white with deep blue shadow facets, which is also
# what holds on brown earth. Drawn as a chibi of a crystal (2026-12-10, `mob_kit`): the gem a size up and
# cut as a gem is, a table facet lit on its top-left and a ring of facets round it each one flat tone by
# how it faces the light (so it reads as cut stone and not as ice: the Glacier is a rounded man of pale
# ice); a crown of three great shards, the middle one tallest, which is its outline from a screen away
# and what tells it from the flats' clusters (theirs stand in clumps from the ground; its crown stands on
# a gem that has legs, arms and a face). The eye is the one warm thing on it, a hot facet in a halo under
# a dark facet drawn down to the middle, and under it its core's fire shows through a jagged crack, which
# grins. Standing, its lights move: a glint runs over its facets and its core flares, its crown shivering
# open. It squats to throw, a shard arm drawn back over its crown and the crack set in a grit, and flings
# it with the arm thrown out at its aim, the crown flung forward and the crack open (the game draws the
# sliver).
SL_WHITE = (238, 252, 255)
SL_CYAN = (116, 218, 246)
SL_BLUE = (52, 112, 210)
SL_DEEP = (30, 54, 142)
SL_INK = (24, 36, 102)
SL_HOT = ((246, 120, 52), (255, 204, 84), (255, 250, 206))
SL_GLOW = (255, 170, 80)
_SL_A, _SL_B, _SL_C = (SL_WHITE, SL_CYAN), (SL_CYAN, SL_BLUE), (SL_BLUE, SL_DEEP)
SL_K = 1.16         # the gem a size up


def _sl_shard(draw, x, y, ang, length, width, light, dark, waist=0.3, lw=1.0):
    """One shard from its root at (x, y) along `ang`: a long pointed crystal, widest `waist` of the
    way along, split down its spine into the facet toward the light and the one away from it."""
    w = width * 0.5
    a = math.radians(ang)
    lit_first = math.cos(a) - math.sin(a) > 0       # is the half on the local -y side the one toward the upper left?
    whole = [(0.0, -w * 0.55), (length * waist, -w), (length, 0.0), (length * waist, w), (0.0, w * 0.55)]
    half = [(0.0, 0.0), (length, 0.0), (length * waist, w), (0.0, w * 0.55)]
    cel(draw, Poly(xform(whole, x, y, ang)), light if lit_first else dark, sh=None,
        regions=[(Poly(xform(half, x, y, ang)), dark if lit_first else light)], line_color=SL_INK, lw=lw)


def _sl_toward(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _sl_gem(draw, pts, table, dim=0):
    """The body: a cut stone, its `table` (the flat facet on top, lit) and a facet from each edge of the
    table to the matching edge of the outline, each one flat tone by how it faces the light."""
    tones = (SL_WHITE, SL_CYAN, SL_BLUE, SL_DEEP)
    n = len(pts)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    facets = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        ta, tb = table[i], table[(i + 1) % n]
        mx, my = (a[0] + b[0]) * 0.5 - cx, (a[1] + b[1]) * 0.5 - cy
        light = (-mx - my) / (math.hypot(mx, my) or 1.0) / 1.4142
        t = (0 if light > 0.86 else 1 if light > -0.15 else 2 if light > -0.7 else 3) + dim
        facets.append((Poly([ta, a, b, tb]), tones[min(3, t)]))
    facets.append((Poly(table), tones[min(3, 1 + dim)]))
    if not dim:
        # a lit facet in the table's upper left, where the light catches it
        facets.append((Poly([table[-1], table[0], _sl_toward(table[0], table[4], 0.42), _sl_toward(table[-1], table[3], 0.3)]), SL_WHITE))
    cel(draw, Poly(pts), SL_CYAN, sh=None, regions=facets, line_color=SL_INK, lw=1.3)
    for i in range(n):
        stroke(draw, [table[i], pts[i]], 0.45, mix(SL_INK, SL_BLUE, 0.45))
    Poly(table).draw(draw, fill=None, outline=mix(SL_INK, SL_BLUE, 0.45), width=0.45)


def _sl_eye(draw, x, y, w, h, tilt, squint=0.0, flare=0.0, look=0.0):
    """The eye: one hexagonal facet lit from inside, `w` and `h` either side of its middle, in a halo, a dark
    slit of a pupil down it (a beast's, not the roster's eye), its top cut by a dark facet drawn down to the
    middle in a V (`squint` lower)."""
    glow(draw, x, y, w * (1.6 + flare * 0.5), SL_GLOW, 0.6 + flare * 0.3, squash=0.8)

    def hexa(k):
        return xform([(w * k, 0.0), (w * 0.5 * k, -h * k), (-w * 0.5 * k, -h * k), (-w * k, 0.0), (-w * 0.5 * k, h * k), (w * 0.5 * k, h * k)],
                      x, y, tilt)

    cel(draw, Poly(hexa(1.0)), SL_HOT[0], sh=None, line_color=SL_INK, lw=0.8)
    Poly(hexa(0.7)).draw(draw, fill=SL_HOT[1])
    Poly(xform([(-w * 0.35, -h * 0.4), (w * 0.15, -h * 0.55), (w * 0.35, h * 0.1), (-w * 0.2, h * 0.2)], x, y, tilt)).draw(draw, fill=SL_HOT[2])
    px = look * w * 0.3
    Poly(xform([(px, -h * 0.9), (px + w * 0.16, 0.0), (px, h * 0.9), (px - w * 0.16, 0.0)], x, y, tilt)).draw(draw, fill=SL_INK)
    # the brow: a deep facet over its top, cut down toward the middle
    lo = h * (0.82 - squint * 0.3)
    mid = h * (0.38 - squint * 0.35)
    brow = xform([(-w * 1.3, -h * 1.5), (0.0, -mid - h * 0.75), (w * 1.3, -h * 1.5), (w * 1.25, -lo), (0.0, -mid), (-w * 1.25, -lo)], x, y, tilt)
    cel(draw, Poly(brow), SL_DEEP, sh=None, line_color=SL_INK, lw=0.7)


def _sl_mouth(draw, pts, gape=0.0):
    """The crack its core's fire shows through: a jagged line through `pts` (a grin), opened `gape`
    units (a gap of fire) as it flings."""
    if gape > 0.2:
        lower = [(px, py + gape * (0.6 + 0.4 * (0 < i < len(pts) - 1))) for i, (px, py) in enumerate(pts)]
        Poly(pts + lower[::-1]).draw(draw, fill=SL_INK)
        Poly([(px, py + 0.4) for (px, py) in pts[1:-1]] + [(px, py - 0.4) for (px, py) in lower[1:-1][::-1]]).draw(draw, fill=SL_HOT[1])
        return
    stroke(draw, pts, 2.4, SL_INK)
    stroke(draw, pts, 1.1, SL_HOT[1])


def draw_mob_shardling(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hop = g.k(0.0, walk=(5.6 if g.passing else 3.2))
    up = g.k(16.0, 16.0, 16.6, ready=13.4, strike=17.0)        # the core over the ground
    k = SL_K
    m = -1.0 if d < 0 else 1.0
    stretch = g.k(1.0, 1.0, 1.03, ready=0.88, strike=1.08, walk=(1.08 if g.passing else 0.96))
    if d:
        tilt = m * g.k(0.0, 0.0, -3.0, ready=-14.0, strike=12.0, walk=(0.0 if g.passing else 10.0 * step))
        x0 = cx - d * 1.0 + d * g.k(0.0, ready=-1.4, strike=2.0)
    else:
        tilt = g.k(0.0, -1.5, 2.0, ready=0.0, strike=0.0, walk=step * 7.0)
        x0 = cx + g.k(0.0, walk=step * 1.0)
    y0 = base - up - hop
    crown = g.k(0.0, 4.0, 10.0, ready=-14.0, strike=16.0)        # the crown's shards: shivered open, raked back, flung forward
    flare = g.k(0.0, 0.4, 1.0, ready=0.8, strike=1.0)
    squint = g.k(0.0, 0.0, 0.2, ready=1.0, strike=0.6)
    gape = g.k(0.0, 0.0, 0.0, ready=0.0, strike=2.2)

    def at(u, v):
        """A point of the crystal's own frame (its core at 0, 0; +u the way it faces, in profile) on the page."""
        return xform([(m * u, v * stretch)], x0, y0, tilt, k)[0]

    def shard(u, v, a, length, width, pair, waist=0.3, lw=1.0):
        x, y = at(u, v)
        _sl_shard(draw, x, y, (a if m > 0 else 180.0 - a) + tilt, length * k, width * k, pair[0], pair[1], waist, lw)

    def leg(u, v, fu, over, width, pair):
        """A leg from its root in the crystal to its point on the ground `fu` out from the middle (`over`
        up the screen from the foot line, for one that stands behind), or tucked under it in the air."""
        rx, ry = at(u, v)
        fx, fy = x0 + m * fu, base - over
        if hop:
            fx, fy = x0 + m * fu * 0.75 - tilt * 0.12, base - over - hop - 1.6
        elif g.ready:
            fx = x0 + m * fu * 1.2
        _sl_shard(draw, rx, ry, math.degrees(math.atan2(fy - ry, fx - rx)), math.hypot(fx - rx, fy - ry), width * k, pair[0], pair[1], 0.26)

    def gem(outer, table, dim=0):
        _sl_gem(draw, [at(u, v) for (u, v) in outer], [at(u, v) for (u, v) in table], dim)

    def core(u, v, rx, ry):
        x, y = at(u, v)
        glow(draw, x, y, rx * k * 2.0, SL_GLOW, 0.5 + 0.4 * flare)
        cel(draw, Ell(x, y, rx * k, ry * k), SL_HOT[0], sh=None, line_color=SL_INK, lw=0.8)
        Ell(x, y - 0.3, rx * k * 0.62, ry * k * 0.6).draw(draw, fill=SL_HOT[1])

    def glint(u, v, r):
        gx, gy = at(u, v)
        sparkle(draw, gx, gy, r, (255, 255, 255))

    outer = [(0.0, -9.8), (6.8, -7.4), (10.2, -1.4), (8.6, 5.4), (3.2, 8.8), (-3.2, 8.8), (-8.6, 5.4), (-10.2, -1.4), (-6.8, -7.4)]
    table = [(-0.6, -5.0), (3.2, -3.9), (4.9, -0.7), (4.0, 2.5), (1.0, 4.0), (-2.4, 4.0), (-4.6, 2.3), (-5.3, -1.0), (-3.9, -4.1)]
    glint_at = _pick(g, (-6.0, -6.0), idle=((-2.0, -11.6) if g.t == 1 else (5.6, -9.0)), walk=((-6.0, -6.0) if step >= 0 else (6.4, -2.6)))
    if d:
        # in profile: the eye on the side it is going, the crown raked back over it, the near arm before
        # the gem and the far one behind; two legs before and one behind
        sleg = 1.0 if not g.walking or g.passing else 1.0 + step * 0.25
        leg(3.4, 4.6, 8.0 * sleg, 1.4, 4.6, _SL_C)
        shard(-1.0, -6.0, -102.0 - crown * 0.7, 17.0, 8.4, _SL_B)
        shard(-4.6, -4.4, -140.0 - crown * 0.5, 13.0, 6.8, _SL_C)
        shard(3.6, -6.6, -66.0 - crown * 0.8, 11.0, 6.0, _SL_B)
        shard(-7.6, 0.0, -170.0 - crown * 0.3, 9.6, 5.2, _SL_C)
        far_arm = _pick(g, (112.0, 8.6), idle=(124.0, 8.6), ready=(-150.0, 9.0), strike=(-6.0, 11.0), walk=(112.0 - step * 26.0, 8.6))
        shard(1.0, 1.4, far_arm[0], far_arm[1], 4.6, _SL_C)
        core(0.6, 8.6, 4.6, 2.6)
        leg(-3.0, 5.2, -6.6, 0.0, 5.0, _SL_B)
        gem(outer, [(u + 1.6, v) for (u, v) in table])
        leg(1.8, 6.0, 4.0, 0.0, 5.2, _SL_A)
        near_arm = _pick(g, (100.0, 9.0), idle=(116.0, 9.4), ready=(-128.0, 10.4), strike=(-2.0, 13.4), walk=(100.0 + step * 28.0, 9.0))
        shard(-1.0, 3.0, near_arm[0], near_arm[1], 5.0, _SL_A)
        ex, ey = at(5.6, -1.6)
        _sl_eye(draw, ex, ey, 2.6 * k, 3.4 * k, tilt, squint, flare, look=0.6)
        mpts = [at(u, v) for (u, v) in ((3.0, 3.4), (4.4, 4.6), (5.8, 3.6), (7.2, 4.4), (8.6, 2.8))]
        _sl_mouth(draw, mpts, gape)
        if g.strike:
            bx, by = at(16.6, 2.6)
            burst(draw, bx, by, 4.4, SL_CYAN, points=6, rot=d * -tilt, rim=SL_INK, fat=1.4)
    elif back:
        # from behind: no eye; the gem's back a tone darker, a hot seam either side of the tallest shard,
        # the third leg nearest and the pair beyond, the arms out to its sides
        leg(-3.4, 4.6, -7.4, 2.8, 4.4, _SL_B)
        leg(3.4, 4.6, 7.4, 2.8, 4.4, _SL_C)
        for s in (-1, 1):
            # its right arm (the camera's right) throws: drawn back over its shoulder, then flung up the screen
            rest = 30.0 if s > 0 else 150.0
            arm = _pick(g, (rest, 9.0), idle=(rest - s * 12.0, 9.6), ready=((-58.0, 10.6) if s > 0 else (rest, 9.0)),
                        strike=((-96.0, 12.0) if s > 0 else (rest + 10.0, 9.0)), walk=(rest - s * step * 22.0, 9.0))
            shard(s * 8.6, 1.6, arm[0], arm[1], 4.8, _SL_B)
        shard(-5.4, -4.4, -120.0 - crown * 0.4, 13.0, 6.8, _SL_B)
        shard(5.4, -4.4, -60.0 + crown * 0.4, 13.0, 6.8, _SL_C)
        core(0.0, 8.8, 4.8, 2.8)
        gem(outer, [(u, v - 0.6) for (u, v) in table], dim=1)
        for s in (-1, 1):
            seam = [at(s * 2.6, -6.6), at(s * 4.6, -2.4), at(s * 3.2, 1.2), at(s * 4.8, 5.4)]
            stroke(draw, seam, 2.0, SL_HOT[0])
            stroke(draw, seam, 0.9, SL_HOT[2])
        shard(0.4, -6.0, -90.0 - crown * 0.2, 19.0, 9.0, _SL_B)
        leg(0.3, 5.6, 0.6, 0.0, 5.2, _SL_A)
        if g.strike:
            bx, by = at(-15.0, -12.0)
            burst(draw, bx, by, 4.2, SL_CYAN, points=6, rot=-30.0, rim=SL_INK, fat=1.4)
    else:
        # head-on: the gem and its face, the crown standing over it, the core's glow under it between the
        # two legs in front, the third leg behind; an arm out either side
        shard(-1.0, -6.6, -96.0, 19.0 + crown * 0.15, 9.0, _SL_B)
        shard(-5.4, -4.6, -128.0 - crown * 0.5, 14.0, 7.0, _SL_B)
        shard(5.0, -4.6, -52.0 + crown * 0.5, 14.0, 7.0, _SL_C)
        shard(-8.6, 0.6, -170.0, 7.6, 4.6, _SL_B)
        leg(0.6, 5.0, 1.6, 2.0, 4.6, _SL_C)
        core(0.0, 8.8, 4.6, 2.4)
        for s in (-1, 1):
            # the throwing arm is its right (the camera's left): drawn back up beside the crown, then thrown at us
            throw = s < 0
            arm = _pick(g, (150.0 if s < 0 else 30.0, 9.0), idle=((162.0 if s < 0 else 18.0), 9.6),
                        ready=((-118.0 if throw else 40.0), 10.6 if throw else 8.0), strike=((108.0 if throw else 24.0), 12.0 if throw else 8.0),
                        walk=((150.0 if s < 0 else 30.0) + step * 22.0 * -s, 9.0))
            shard(s * 8.4, 1.8, arm[0], arm[1], 5.0, _SL_A if s < 0 else _SL_B)
        leg(-3.4, 5.4, -7.4, 0.0, 5.2, _SL_A)
        leg(3.4, 5.4, 7.4, 0.0, 5.2, _SL_B)
        gem(outer, table)
        shard(-4.0, -8.2, -116.0 - crown * 0.3, 7.0, 4.4, _SL_A)
        ex, ey = at(0.0, -1.6)
        _sl_eye(draw, ex, ey, 4.4 * k, 3.4 * k, tilt, squint, flare, look=g.k(0.0, -1.0, 1.0))
        mpts = [at(u, v) for (u, v) in ((-4.6, 2.8), (-3.0, 4.4), (-1.5, 3.6), (0.0, 4.9), (1.5, 3.6), (3.0, 4.4), (4.6, 2.8))]
        _sl_mouth(draw, mpts, gape)
        if g.strike:
            bx, by = at(-7.4, 10.6)
            burst(draw, bx, by, 5.6, SL_CYAN, points=6, rot=-90.0, rim=SL_INK, fat=1.4)
    gx, gy = glint_at
    glint(gx, gy, 2.4 if g.idle and g.t == 2 else 2.0)


# ===================================================================
# DRILL BOT (146) -- the Colony's canyons: an old mining machine nobody switched off, a squat
# hull of chipped hazard yellow on two tracked feet, one arm a great drill and the other a claw,
# a red lens glaring in a slot under a steel brow, a beacon on its roof, a stack puffing smoke
# ===================================================================

# Slow and heavy: as wide as its tile from the drill's collar to the claw. The Scrap Drone's kin (its
# red eye in a dark bezel, its hazard marks, its claw, its plate of rust), but a box on the ground where
# that is a ball in the air. Not the Mech Pilot (a yellow suit with shoulders, legs and a pilot's face in
# a dome) nor the Sentinel (a blue-steel knight): a hull with no head, no legs but two treads, a slot for
# a face. Drawn as a chibi of a machine (2026-12-10, `mob_kit`): the hull is its head, a size up and
# rounded at its corners, the slot across its upper half with one big red lens in it and a steel bumper
# over it drawn down to the middle in a V, so a machine glares; an amber beacon on its roof; the drill a
# size up, its grooves winding round it. The yellow is close to the canyons' brown in value, so what
# carries it is what is on it: the dark slot and line, chevrons, skirt and treads, the pale steel of the
# drill, the red of the lens. The drill is its own right arm in every facing: the camera's left head-on,
# its right from behind, the near arm going right and the far one (seen past the hull's front) going left.
# A machine's idle is its lights: the beacon goes round (lit one side, then the other, in a halo) and the
# lens looks along the slot, the stack puffing. It rocks onto one tread and the other as it rolls, the
# cleats moving. It heaves the drill up to strike, its point turning and the lens burning, and drives it
# down into the ground before it, sparks and dust flying (the game draws the blow).
DB_YEL = (248, 198, 44)
DB_YEL_LT = (255, 232, 124)
DB_YEL_SH = (214, 142, 36)
DB_DARK = (58, 62, 92)
DB_DARK_LT = (98, 104, 140)
DB_STEEL = (214, 222, 238)
DB_CLAW = (150, 158, 182)
DB_RUST = (196, 104, 62)
DB_EYE = (255, 72, 44)
DB_EYE_HOT = (255, 226, 124)
DB_BEACON = (255, 156, 40)
DB_SMOKE = (214, 208, 222)
DB_CABLE = (44, 44, 72)
DB_COPPER = (236, 150, 80)
DB_SPARK = (255, 220, 120)
DB_INK = mix(ink(DB_YEL), DB_DARK, 0.72)
DB_DIRT = (176, 132, 96)


def _db_chevrons(at, u0, u1, v0, v1, point=1.0, step=5.2):
    """Patches: dark chevrons side by side along a band, pointing along `point`."""
    out, vm, u = [], (v0 + v1) * 0.5, u0 - step
    while u < u1 + step:
        out.append((Poly(at([(u, v0), (u + 2.3, v0), (u + 2.3 + 2.4 * point, vm), (u + 2.3, v1), (u, v1), (u + 2.4 * point, vm)])), DB_DARK))
        u += step
    return out


def _db_cone(draw, x, y, ang, length, w, spin, far=False, flip=1.0):
    """The drill: a cone of steel from the middle of its wide end at (x, y) along `ang`, dark grooves winding
    round it (a step along with `spin`: it turns), a glint down its lit side, a dark collar behind."""
    steel = shade(DB_STEEL, 1.2) if far else DB_STEEL
    dark = shade(DB_DARK, 0.8) if far else DB_DARK
    cone = Poly(xform([(0.0, -w), (length * 0.55, -w * 0.52), (length, -0.5), (length + 1.0, 0.0), (length, 0.5), (length * 0.55, w * 0.52), (0.0, w)],
                      x, y, ang, 1.0, flip))
    grooves, xs = [], -2.6 + 3.6 * (spin % 1.0)
    while xs < length:
        grooves.append((Poly(xform([(xs, -w - 1.0), (xs + 1.6, -w - 1.0), (xs + 4.6, w + 1.0), (xs + 3.0, w + 1.0)], x, y, ang, 1.0, flip)), shade(steel, 2.6)))
        xs += 3.6
    glint = Poly(xform([(1.0, -w * 0.62), (length * 0.7, -w * 0.25), (length * 0.7, -w * 0.12), (1.0, -w * 0.34)], x, y, ang, 1.0, flip))
    mass(draw, cone, steel, patches=grooves + ([] if far else [(glint, (255, 255, 255))]), sh=(1.4, 1.4), hi=None, lw=1.1, line_col=ink(DB_DARK))
    collar = Poly(xform(RRect(-4.0, -w - 0.7, 0.6, w + 0.7, 1.0).pts, x, y, ang, 1.0, flip))
    band = Poly(xform([(-2.6, -w - 2.0), (-1.3, -w - 2.0), (-1.3, w + 2.0), (-2.6, w + 2.0)], x, y, ang, 1.0, flip))
    mass(draw, collar, dark, patches=[(band, shade(DB_YEL, 1.6) if far else DB_YEL)], sh=(0.8, 0.8), hi=None, lw=1.0, line_col=DB_INK)


def _db_claw(draw, x, y, ang, gape, far=False, flip=1.0, k=1.0):
    """The claw: a wrist at (x, y) and two hooked fingers along `ang`, `gape` wider at their points."""
    col = shade(DB_CLAW, 1.2) if far else lit(DB_CLAW, 0.8)
    for s in (-1, 1):
        pts = _bez((0.4, s * 0.8), (5.2, s * (4.6 + gape)), (9.2, s * (0.6 + gape * 0.5)), 5)
        mass(draw, Limb(xform(pts, x, y, ang, k, flip), [w * k for w in (2.0, 2.0, 1.9, 1.7, 1.25, 0.65)], cap=False), col, sh=(0.6, 0.6), hi=None, lw=0.9,
             line_col=DB_INK)
    mass(draw, Poly(oval(x, y, 2.9 * k, 2.9 * k)), shade(DB_DARK, 0.8) if far else DB_DARK, sh=None, hi=(0.6, 0.6), lw=0.9, line_col=DB_INK,
         hi_tone=DB_DARK_LT)


def _db_smoke(draw, x, y, n, drift=0.0, big=1.0):
    """Puffs off the stack's mouth at (x, y): `n` of them, rising and blown `drift` aside."""
    puffs = ((0.6, -2.4, 2.6), (-1.6, -5.0, 2.1), (1.0, -7.0, 1.7))[:n]
    blob(draw, [Ell(x + u * big + drift * -v * 0.4, y + v * big, r * big, r * big * 0.9) for (u, v, r) in puffs], DB_SMOKE, sh=(0.8, 0.9),
         line_color=shade(DB_SMOKE, 2.4), lw=0.8)


def _db_stack(draw, x, top, foot, n, drift=0.0, big=1.0):
    """The exhaust stack: a dark pipe from `foot` up to `top`, a flared cap, smoke off it."""
    _db_smoke(draw, x, top - 1.4, n, drift, big)
    mass(draw, RRect(x - 2.6, top, x + 2.6, foot, 0.5), DB_DARK, sh=(1.2, 0.0), hi=None, lw=1.0, line_col=DB_INK,
         patches=[(Poly([(x - 4.0, top + 2.6), (x + 4.0, top + 2.6), (x + 4.0, top + 4.4), (x - 4.0, top + 4.4)]), DB_YEL)])
    mass(draw, Poly([(x - 4.0, top - 1.8), (x + 4.0, top - 1.8), (x + 3.0, top + 0.9), (x - 3.0, top + 0.9)]), DB_CLAW, sh=(1.0, 0.0), hi=None, lw=0.9,
         line_col=DB_INK)


def _db_beacon(draw, x, y, side, on):
    """The beacon on its roof: a dark foot, an amber dome, lit on the `side` it is turned to (-1 or 1) and in a
    halo when `on`."""
    mass(draw, RRect(x - 3.6, y - 1.0, x + 3.6, y + 1.6, 0.6), DB_DARK, sh=None, hi=None, lw=0.9, line_col=DB_INK)
    if on:
        glow(draw, x + side * 1.2, y - 2.6, 7.0, DB_BEACON, 0.9)
    dome = Poly(oval(x, y - 2.2, 3.0, 3.2))
    lamp = shade(DB_BEACON, 0.6) if not on else DB_BEACON
    mass(draw, dome, lamp, sh=(0.8, 0.0), hi=None, lw=0.9, line_col=DB_INK,
         patches=[(Poly(oval(x + side * 1.2, y - 2.6, 1.3, 2.2)), (255, 246, 210) if on else lit(lamp, 0.8))])


def _db_cable(draw, pts):
    """The cable hanging from under it: dark, a frayed copper end."""
    stroke(draw, pts, 2.6, ink(DB_CABLE))
    stroke(draw, pts, 1.4, lit(DB_CABLE, 1.6))
    ex, ey = pts[-1]
    cel(draw, Ell(ex, ey + 0.4, 1.4, 1.4), DB_COPPER, sh=None, lw=0.6)


def _db_tread_front(draw, x, base, lift, phase):
    """A tracked foot seen end on: a pod of tread, its cleats across it (a step along with `phase`)."""
    top = base - 11.4 - lift
    cleats, y = [], top + 1.4 + 1.4 * (phase % 2)
    while y < base - lift - 1.0:
        cleats.append((Poly([(x - 8.0, y), (x + 8.0, y), (x + 8.0, y + 1.3), (x - 8.0, y + 1.3)]), lit(DB_DARK, 2.0)))
        y += 2.8
    mass(draw, RRect(x - 6.4, top, x + 6.4, base - lift, 2.6), DB_DARK, patches=cleats, sh=(1.2, 0.0), hi=None, lw=1.1, line_col=DB_INK)


def _db_tread_side(draw, x, base, lift, phase, far=False, half=11.4):
    """A tracked foot from the side: a loop of tread round three wheels, its cleats moving with `phase`."""
    col = shade(DB_DARK, 0.9) if far else DB_DARK
    y0, y1 = base - 10.6 - lift, base - lift
    cleats, cx0 = [], x - half - 1.0 + 1.5 * (phase % 2)
    while cx0 < x + half + 1.0:
        cleats += [(Poly([(cx0, y0 - 1.0), (cx0 + 1.4, y0 - 1.0), (cx0 + 1.4, y0 + 1.5), (cx0, y0 + 1.5)]), lit(col, 2.0)),
                   (Poly([(cx0, y1 - 1.5), (cx0 + 1.4, y1 - 1.5), (cx0 + 1.4, y1 + 1.0), (cx0, y1 + 1.0)]), lit(col, 2.0))]
        cx0 += 3.0
    mass(draw, RRect(x - half, y0, x + half, y1, 5.0), col, patches=cleats, sh=(0.0, 1.0), hi=None, lw=1.1, line_col=DB_INK)
    for kk in (-1, 0, 1):
        wx, wy = x + kk * (half - 4.6), base - 5.3 - lift
        mass(draw, Poly(oval(wx, wy, 2.6, 2.6)), lit(col, 2.6), sh=(0.5, 0.5), hi=None, lw=0.7, line_col=DB_INK)
        Ell(wx, wy, 0.9, 0.9).draw(draw, fill=col)


def _db_sparks(draw, x, y, k=1.0):
    """Sparks where the drill bites: a hot flash and a few chips flung."""
    burst(draw, x, y, 4.6 * k, DB_SPARK, points=7, rot=-20.0, rim=DB_INK, fat=1.3)
    for (u, v) in ((-5.6, -3.4), (5.0, -4.6), (-2.0, -6.4)):
        stroke(draw, [(x + u * 0.45 * k, y + v * 0.45 * k), (x + u * k, y + v * k)], 0.9, DB_SPARK)


_DB_TOP, _DB_BOT = 40.6, 11.0        # the hull's top and its foot over the ground


def _drillbot_side(draw, g, cx, base, d, frame):
    step = g.step
    bx = cx - d * 2.0
    hb = g.k(0.0, -0.3, -0.6, ready=0.6, strike=0.8, walk=(-1.4 if g.passing else -0.6))
    lean = g.k(0.0, 0.0, -1.0, ready=-7.0, strike=5.0, walk=step * 2.0)
    at = frame_at(bx, base - _DB_BOT + hb, d * lean, d)
    H = _DB_TOP - _DB_BOT
    spin = g.k(0.0, 0.33, 0.66, ready=0.5, strike=0.25, walk=0.5 * (frame % 2))
    look = g.k(0.0, -1.0, 1.0, ready=0.0, strike=0.0)
    beacon_on = g.idle or g.acting or frame % 2 == 1
    beacon_side = g.k(1.0, -1.0, 1.0, ready=1.0, strike=-1.0, walk=step)
    brow_ = g.k(0.0, 0.0, 0.0, ready=1.4, strike=1.0)
    flip = float(d)

    def A(a):
        return a if d > 0 else 180.0 - a

    def tread(near):
        sw = step * (1.0 if near else -1.0) * 2.4
        lift = 1.6 if sw > 0 else 0.0
        fx = bx + d * (sw + (-0.8 if near else 1.4))
        fb = base - (0.0 if near else 1.0)
        mass(draw, RRect(fx - 3.0, base - _DB_BOT - 2.0 + hb, fx + 3.0, fb - 7.0 - lift, 1.0), shade(DB_DARK, 0.8), sh=None, hi=None, lw=0.9,
             line_col=DB_INK)
        _db_tread_side(draw, fx, fb, lift, frame + (0 if near else 1), far=not near)

    def drill(near):
        root, ang = _pick(g, ((7.6, -6.4), 16.0), idle=((7.6, -6.4), 16.0), ready=((4.0, -16.4), -50.0), strike=((6.6, -4.6), 30.0),
                          walk=((7.6, -6.4 + step * 0.8), 16.0 + step * 3.0))
        if not near:
            root = (root[0] - 0.6, root[1] - 2.0)
        shoulder = (-0.6, -12.6)
        if near:
            mass(draw, Poly(at(oval(shoulder[0], shoulder[1], 4.6, 4.6))), DB_DARK, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.0, line_col=DB_INK, hi_tone=DB_DARK_LT)
            elbow = (root[0] - 3.0, root[1] - 1.0)
            mass(draw, Limb(at([shoulder, elbow]), [3.1, 3.0], cap=True, cap0=True), DB_CLAW, sh=(0.8, 0.8), hi=None, lw=1.0, line_col=DB_INK)
        (rx, ry), = at([root])
        _db_cone(draw, rx, ry, A(ang) + d * lean, 17.6, 7.0, spin, far=not near, flip=flip)
        if g.strike:
            (tx, ty), = at([(root[0] + 17.8 * math.cos(math.radians(ang)), root[1] + 17.8 * math.sin(math.radians(ang)))])
            _db_sparks(draw, tx - d * 2.4, ty, 0.75)
            dust(draw, tx - d * 1.0, base - 0.6, k=0.75, col=DB_DIRT)

    def claw(near):
        gape = g.k(0.9, 0.9, 1.6, ready=2.2, strike=0.3, walk=0.9 + step * 0.9)
        wrist = _pick(g, (12.4, -31.4), idle=(12.0, -32.4), ready=(10.0, -35.0), strike=(14.0, -27.0), walk=(12.4, -31.4 - step * 1.2))
        cang = g.k(-30.0, -30.0, -44.0, ready=-60.0, strike=-6.0)
        if near:
            elbow = (5.4, -26.4)
            mass(draw, Limb(at([elbow, wrist]), [2.0, 1.8]), DB_DARK, sh=None, hi=None, lw=0.9, line_col=DB_INK)
            mass(draw, Poly(at(oval(0.6, -19.4, 4.6, 4.6))), DB_DARK, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.0, line_col=DB_INK, hi_tone=DB_DARK_LT)
            mass(draw, Limb(at([(0.6, -19.4), elbow]), [3.1, 3.0], cap=True, cap0=True), DB_CLAW, sh=(0.8, 0.8), hi=None, lw=1.0, line_col=DB_INK)
            (wx, wy), = at([wrist])
            _db_claw(draw, wx, wy, A(cang) + d * lean, gape, flip=flip, k=1.15)
        else:
            w2 = (wrist[0] + 1.0, wrist[1] - 2.6)
            mass(draw, Limb(at([(6.2, -28.0), w2]), [2.0, 1.8]), shade(DB_DARK, 0.8), sh=None, hi=None, lw=0.9, line_col=DB_INK)
            (wx, wy), = at([w2])
            _db_claw(draw, wx, wy, A(cang) + d * lean, gape, far=True, flip=flip)

    tread(False)
    if d > 0:
        claw(False)
        _db_stack(draw, *at([(-8.4, -H - 6.4)])[0], at([(-8.4, -H + 1.0)])[0][1], 1 + int(g.k(0, 1, 2, ready=1, strike=2, walk=frame % 2)), -d * 0.3)
    else:
        drill(False)
    _db_cable(draw, [at([(-12.6, -1.4)])[0]] + _bez(at([(-12.6, -1.4)])[0], (bx - d * 17.6, base - 9.0), (bx - d * (16.0 + step * 1.2), base - 3.4), 6)[1:])
    tread(True)
    hull = Poly(at(spline([(-12.8, -H + 2.0), (-8.6, -H - 1.6), (2.0, -H - 2.4), (9.6, -H - 0.6), (12.4, -H + 4.0), (12.6, -H + 9.0), (12.6, -2.6),
                           (10.8, 0.0), (-11.6, 0.0), (-13.2, -2.4), (-13.2, -H + 7.0)], n=4)))
    lid = Poly(at([(-18.0, -H - 4.0), (18.0, -H - 4.0), (18.0, -H + 3.0), (-18.0, -H + 3.0)]))
    skirt = Poly(at([(-18.0, -3.0), (18.0, -3.0), (18.0, 1.0), (-18.0, 1.0)]))
    rust = Poly(at([(-16.0, -19.6), (-9.0, -18.4), (-6.6, -14.4), (-9.6, -10.8), (-16.0, -10.8)]))
    dent = Poly(at([(-4.0, -H - 1.0), (1.8, -H - 1.0), (0.4, -H + 4.6), (-1.4, -H + 5.6), (-3.4, -H + 4.2)]))
    slats = [Poly(at([(-11.4, -H + v), (-4.8, -H + v), (-4.8, -H + v + 1.7), (-11.4, -H + v + 1.7)])) for v in (8.0, 10.8, 13.6)]
    slot = Poly(at(RRect(2.6, -H + 8.4, 14.0, -H + 17.6, 2.2).pts))
    mass(draw, hull, DB_YEL, tone=DB_YEL_SH, line_col=DB_INK,
         patches=[(lid, DB_YEL_LT, DB_YEL)] + _db_chevrons(at, -17.0, 17.0, -10.4, -4.2, 1.0, 5.4)
         + [(skirt, DB_DARK), (rust, DB_RUST), (dent, DB_YEL_SH), (slot, DB_DARK, DB_DARK)] + [(s, DB_DARK, DB_DARK) for s in slats])
    for (u, v) in ((-13.0, -16.8), (-10.0, -12.6)):
        Ell(*at([(u, v)])[0], 0.75, 0.75).draw(draw, fill=shade(DB_RUST, 2.6))
    # the lens bulging off the front of the slot, and the bumper over it drawn down to its front: a glare
    (lx, ly), = at([(12.4, -H + 13.0)])
    if g.ready:
        glow(draw, lx, ly, 8.0, DB_EYE, 0.9)
    cel(draw, Poly(at(oval(12.4, -H + 13.0, 2.9, 3.9))), DB_EYE, sh=(0.5, 0.5), lw=0.8, line_color=DB_INK)
    Ell(*at([(13.2 + look * 0.3, -H + 12.6)])[0], 1.3, 2.2).draw(draw, fill=DB_EYE_HOT)
    Ell(*at([(11.8, -H + 11.4)])[0], 0.6, 0.7).draw(draw, fill=(255, 250, 240))
    bump = [(1.0, -H + 5.2), (13.0, -H + 6.0 + brow_ * 0.4), (16.4, -H + 8.6 + brow_ * 1.2), (14.6, -H + 10.4 + brow_ * 1.2), (12.0, -H + 9.0 + brow_ * 0.6),
            (1.0, -H + 8.8)]
    mass(draw, Poly(at(bump)), DB_CLAW, sh=(0.0, 1.2), hi=(0.0, 0.8), lw=1.0, line_col=DB_INK, tone=DB_DARK_LT, hi_tone=DB_STEEL)
    (bcx, bcy), = at([(-1.6, -H - 2.2)])
    _db_beacon(draw, bcx, bcy, beacon_side * d, beacon_on)
    if d > 0:
        drill(True)
    else:
        _db_stack(draw, *at([(-8.4, -H - 6.4)])[0], at([(-8.4, -H + 2.6)])[0][1], 1 + int(g.k(0, 1, 2, ready=1, strike=2, walk=frame % 2)), -d * 0.3)
        claw(True)


def _drillbot_front(draw, g, cx, base, back, frame):
    step = g.step
    m = -1.0 if back else 1.0           # its left side: the camera's right head-on, the camera's left from behind
    hx = cx + step * 0.6
    hb = g.k(0.0, -0.3, -0.6, ready=0.6, strike=1.0, walk=(-1.4 if g.passing else -0.6))
    rock = g.k(0.0, walk=step * 3.0, strike=-m * 1.5)
    at = frame_at(hx, base - _DB_BOT + hb, rock, 1)
    H = _DB_TOP - _DB_BOT
    spin = g.k(0.0, 0.33, 0.66, ready=0.5, strike=0.25, walk=0.5 * (frame % 2))
    look = g.k(0.0, -1.0, 1.0, ready=0.0, strike=-m * 0.6, walk=step * 0.8)
    beacon_on = g.idle or g.acting or frame % 2 == 1
    beacon_side = g.k(1.0, -1.0, 1.0, ready=1.0, strike=-1.0, walk=step)
    brow_ = g.k(0.0, 0.0, 0.0, ready=1.4, strike=1.0)
    nsmoke = 1 + int(g.k(0, 1, 2, ready=1, strike=2, walk=frame % 2))
    sd, sc = -m, m                       # the drill's side and the claw's, on the page
    _db_cable(draw, _bez((hx - m * 2.0, base - _DB_BOT - 1.0 + hb), (hx - m * 3.6, base - 6.0), (hx - m * 3.0 + step * 1.2, base - 3.2), 6))
    for s in (-1, 1):
        lift = 1.6 if step * s > 0 else 0.0
        fx = cx + s * 10.6
        mass(draw, RRect(fx - 3.0, base - _DB_BOT - 2.0 + hb, fx + 3.0, base - 8.0 - lift, 1.0), shade(DB_DARK, 0.8), sh=None, hi=None, lw=0.9,
             line_col=DB_INK)
        _db_tread_front(draw, fx, base, lift, frame + (1 if s > 0 else 0))
    if back:
        # from behind the arms hang beyond the hull: drawn first
        _db_arms(draw, g, at, H, sd, sc, spin, step, back=True)
    if not back:
        sx, sy = at([(m * 9.4, -H - 6.4)])[0]
        _db_stack(draw, sx, sy, at([(m * 9.4, -H + 1.0)])[0][1], nsmoke)
    hull = Poly(at(spline([(-12.6, -H - 1.2), (0.0, -H - 2.6), (12.6, -H - 1.2), (16.8, -H + 3.8), (17.2, -2.6), (15.0, 0.0), (-15.0, 0.0), (-17.2, -2.6),
                           (-16.8, -H + 3.8)], n=4)))
    lid = Poly(at([(-18.0, -H - 4.0), (18.0, -H - 4.0), (18.0, -H + 3.0), (-18.0, -H + 3.0)]))
    skirt = Poly(at([(-18.0, -3.0), (18.0, -3.0), (18.0, 1.0), (-18.0, 1.0)]))
    rust = Poly(at([(m * 8.0, -18.4), (m * 13.0, -20.2), (m * 18.0, -16.2), (m * 18.0, -11.0), (m * 10.6, -11.0), (m * 7.2, -14.0)]))
    dent = Poly(at([(-m * 10.6, -H - 1.0), (-m * 4.6, -H - 1.0), (-m * 6.0, -H + 4.6), (-m * 7.8, -H + 5.6), (-m * 9.8, -H + 4.2)]))
    chips = [Poly(at([(m * 11.0, -H - 1.0), (m * 17.0, -H - 1.0), (m * 17.0, -H + 6.4), (m * 13.8, -H + 3.4)])),
             Poly(at([(-m * 18.0, -H + 12.0), (-m * 14.8, -H + 13.6), (-m * 15.4, -H + 16.4), (-m * 18.0, -H + 17.2)]))]
    pats = [(lid, DB_YEL_LT, DB_YEL)] + _db_chevrons(at, -17.0, 17.0, -10.6, -4.4, 1.0, 5.4) + [(skirt, DB_DARK), (rust, DB_RUST), (dent, DB_YEL_SH)]
    pats += [(c, DB_CLAW) for c in chips]
    if back:
        grille = Poly(at(RRect(m * -12.0 if m > 0 else 2.6, -H + 8.0, m * -2.6 if m > 0 else 12.0, -H + 17.0, 1.2).pts))
        plate = Poly(at(xform(RRect(-5.0, -3.8, 5.0, 3.8, 1.0).pts, -m * -5.0 if m < 0 else 5.0, -H + 15.4, -7.0)))
        pats += [(grille, DB_DARK, DB_DARK), (plate, DB_RUST)]
    else:
        slot = Poly(at(RRect(-12.4, -H + 8.0, 12.4, -H + 17.4, 2.6).pts))
        pats += [(slot, DB_DARK, DB_DARK)]
    mass(draw, hull, DB_YEL, tone=DB_YEL_SH, line_col=DB_INK, patches=pats)
    for (u, v) in ((9.4, -16.6), (14.4, -13.4)):
        Ell(*at([(m * u, v)])[0], 0.75, 0.75).draw(draw, fill=shade(DB_RUST, 2.6))
    if back:
        # the back: a grille, a plate of rust riveted on askew, the stack before the hull
        gx0 = -12.0 if m > 0 else 2.6
        for v in (10.2, 12.6, 15.0):
            stroke(draw, at([(gx0 + 1.8, -H + v), (gx0 + 7.6, -H + v)]), 1.2, lit(DB_DARK, 2.6))
        sx, sy = at([(m * 9.4, -H - 6.4)])[0]
        _db_stack(draw, sx, sy, at([(m * 9.4, -H + 3.0)])[0][1], nsmoke)
        (bcx, bcy), = at([(-m * 6.4, -H - 1.8)])
        _db_beacon(draw, bcx, bcy, beacon_side, beacon_on)
        return
    # the face: one big red lens in the slot, looking along it, under a steel bumper drawn down in a V
    (lx, ly), = at([(look * 5.6, -H + 12.8)])
    if g.ready:
        glow(draw, lx, ly, 9.0, DB_EYE, 0.9)
    mass(draw, Poly(oval(lx, ly, 4.4, 4.4)), DB_DARK_LT, sh=None, hi=None, lw=0.9, line_col=DB_INK)
    cel(draw, Poly(oval(lx, ly, 3.4, 3.4)), DB_EYE, sh=(0.7, 0.7), lw=0.6, line_color=DB_INK)
    Ell(lx, ly, 1.8 + (0.6 if g.ready else 0.0), 1.8 + (0.6 if g.ready else 0.0)).draw(draw, fill=DB_EYE_HOT)
    Ell(lx - 1.4, ly - 1.5, 0.85, 0.75).draw(draw, fill=(255, 250, 240))
    bump = [(-14.0, -H + 4.6), (14.0, -H + 4.6), (13.4, -H + 8.0 + brow_ * 0.3), (0.0, -H + 11.0 + brow_), (-13.4, -H + 8.0 + brow_ * 0.3)]
    mass(draw, Poly(at(bump)), DB_CLAW, sh=(0.0, 1.2), hi=(0.0, 0.8), lw=1.0, line_col=DB_INK, tone=DB_DARK_LT, hi_tone=DB_STEEL)
    stroke(draw, at([(-m * 4.0, -H + 18.6), (-m * 4.0, -12.0)]), 0.7, DB_YEL_SH)
    (bcx, bcy), = at([(-m * 6.4, -H - 1.8)])
    _db_beacon(draw, bcx, bcy, beacon_side, beacon_on)
    _db_arms(draw, g, at, H, sd, sc, spin, step, back=False)


def _db_arms(draw, g, at, H, sd, sc, spin, step, back):
    """Head-on and from behind: the arms hung off the hull's shoulders before its lower corners, the drill on
    its right and the claw on its left. The drill hangs; it is heaved up beside the hull, then driven down
    into the ground before it (from behind: up the screen beyond it)."""
    sh = (sd * 17.8, -H + 10.4)
    mass(draw, Poly(at(oval(sh[0], sh[1], 4.0, 4.6))), DB_DARK, sh=(0.7, 0.7), hi=(0.6, 0.6), lw=1.0, line_col=DB_INK, hi_tone=DB_DARK_LT)
    if back:
        root, ang = _pick(g, ((sd * 16.8, -H + 18.6 + step * sd * 0.8), 90.0 + sd * 2.0), ready=((sd * 16.6, -H + 5.0), -90.0 + sd * 6.0),
                          strike=((sd * 16.6, -H + 7.0), -90.0 + sd * 2.0))
    else:
        root, ang = _pick(g, ((sd * 16.8, -H + 18.6 + step * sd * 0.8), 90.0 + sd * 2.0), ready=((sd * 16.6, -H + 5.0), -90.0 + sd * 6.0),
                          strike=((sd * 15.0, -H + 17.4), 90.0 + sd * 8.0))
    elbow = (sh[0] + (root[0] - sh[0]) * 0.5, sh[1] + (root[1] - sh[1]) * 0.5)
    mass(draw, Limb(at([sh, elbow]), [3.1, 2.9], cap=True, cap0=True), DB_CLAW, sh=(0.8, 0.6), hi=None, lw=1.0, line_col=DB_INK)
    (rx, ry), = at([root])
    _db_cone(draw, rx, ry, ang, 18.4, 6.3, spin, far=back)
    if g.strike:
        a = math.radians(ang)
        tx, ty = rx + math.cos(a) * 18.8, ry + math.sin(a) * 18.8
        _db_sparks(draw, tx, ty, 0.8)
        if not back:
            dust(draw, tx, ty + 1.2, k=0.66, col=DB_DIRT)
    elbow = (sc * 19.0, -H + 16.0)
    wrist = _pick(g, (sc * 18.6, -H + 22.4 - step * sc * 1.0), idle=(sc * 18.6, -H + 21.8), ready=(sc * 17.6, -H + 8.0), strike=(sc * 18.0, -H + 18.0))
    cang = g.k(90.0, 90.0, 86.0, ready=-90.0, strike=90.0 + sc * 20.0)
    mass(draw, Limb(at([elbow, wrist]), [2.0, 1.8]), DB_DARK, sh=None, hi=None, lw=0.9, line_col=DB_INK)
    mass(draw, Poly(at(oval(sc * 17.8, -H + 10.4, 4.0, 4.6))), DB_DARK, sh=(0.7, 0.7), hi=(0.6, 0.6), lw=1.0, line_col=DB_INK, hi_tone=DB_DARK_LT)
    mass(draw, Limb(at([(sc * 17.8, -H + 10.4), elbow]), [3.1, 2.9], cap=True, cap0=True), DB_CLAW, sh=(0.8, 0.6), hi=None, lw=1.0, line_col=DB_INK)
    (wx, wy), = at([wrist])
    _db_claw(draw, wx, wy, cang, g.k(0.4, 0.6, 1.0, ready=1.2, strike=0.2, walk=0.4 + step * sc * 0.8), far=back, k=1.1)


def draw_mob_drillbot(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _drillbot_side(draw, g, cx, base, d, g.frame)
    else:
        _drillbot_front(draw, g, cx, base, back, g.frame)


# ===================================================================
# DUSTWORM (147) -- the Colony's dust plain: a fat ringed worm reared up out of a mound of broken
# earth, grey-violet, dark plates down its back, a pale underside, a great round mouth ringed with
# teeth (one of them gold) and no eyes
# ===================================================================

# Slow and heavy, as tall as the frame. It never leaves the ground: the mound is on the foot line in
# every frame and facing, a heap of clods a tone darker than the plain it broke, and the body rises out
# of it. Nothing like the Serpent (a green cobra, hooded and eyed): fat, ringed, blind. Drawn as a chibi
# of a sandworm (2026-12-10, `mob_kit`): the head a size up and all mouth, a great round maw rimmed in pink
# lips with a ring of big teeth pointing in, one gone and one of them gold (it has eaten a prospector,
# and the plain knows it), the back's last plate drawn over it like a brow, bristles off its head for
# whiskers. Head-on it leans at the camera, so the mouth is a ring of teeth looking at you over the pale
# belly; from behind it is the plates and no mouth; in profile a question mark, the mouth turned a little
# to the camera so its teeth still show. It undulates as it goes, a bulge running up its rings and its
# body swaying one way and then the other, a clod thrown up on the side it goes; standing, it tastes the
# air, its mouth opening on the dark of its throat; it rears back to strike, taller, the mouth puckered
# shut, and lunges down and forward with it gaping, dust bursting from the mound.
DW_BODY = (132, 116, 184)
DW_BODY_SH = (92, 78, 150)
DW_PLATE = (66, 56, 112)
DW_BELLY = (236, 224, 238)
DW_LIP = (236, 122, 156)
DW_MAW = (84, 26, 62)
DW_THROAT = (36, 12, 34)
DW_BRISTLE = (50, 40, 88)
DW_EARTH = (128, 86, 68)
DW_EARTH_LT = (176, 126, 92)
DW_GOLD = (255, 206, 72)
DW_INK = (40, 30, 74)
DW_DUST = (198, 158, 120)
DW_HEAD_K = 1.22     # the head a size up: it is all mouth


def _dw_mouth(draw, x, y, ang, along, across, gape, n=9):
    """The mouth: four pointed lips round it like a flower's petals, flared as it opens, and inside them the
    round maw (`along` by `across`, its long way square to `ang`), dark on its throat and opened by `gape`
    (0 the lips drawn in over it, 1 wide), its teeth all round pointing at its middle, one gone and one gold."""

    def pt(p, q):
        return xform([(p * along, q * across)], x, y, ang)[0]

    flare = 0.25 + 0.75 * gape
    lips = []
    for i in range(4):
        a = math.radians(45.0 + 90.0 * i)
        ca, sa = math.cos(a), math.sin(a)
        na, nb = -sa, ca
        ln = 1.4 + 0.6 * flare
        w = 0.6 + 0.08 * flare
        pts = [(ca * 0.2 + na * w * 0.9, sa * 0.2 + nb * w * 0.9), (ca * ln * 0.5 + na * w, sa * ln * 0.5 + nb * w), (ca * ln * 0.86 + na * w * 0.4, sa * ln * 0.86 + nb * w * 0.4),
               (ca * ln, sa * ln), (ca * ln * 0.86 - na * w * 0.4, sa * ln * 0.86 - nb * w * 0.4), (ca * ln * 0.5 - na * w, sa * ln * 0.5 - nb * w),
               (ca * 0.2 - na * w * 0.9, sa * 0.2 - nb * w * 0.9)]
        lips.append(Poly([pt(p, q) for (p, q) in pts]))
    mass(draw, lips + [_oval(x, y, along * 0.92, across * 0.92, ang)], DW_LIP, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1, line_col=DW_INK, tone=shade(DW_LIP, 1.2))
    k = 0.26 + 0.5 * gape
    ix, iy = along * k + 0.5, across * k + 0.5
    cel(draw, _oval(x, y, ix, iy, ang), DW_MAW, sh=None, lw=0.8, line_color=DW_INK)
    _oval(x + 0.3, y + 0.3, ix * 0.5, iy * 0.5, ang).draw(draw, fill=DW_THROAT)
    if gape < 0.15:
        return
    for t in range(n):
        if t == 5:
            continue            # a tooth gone
        a = math.radians(360.0 * t / n + 14.0)
        ca, sa = math.cos(a), math.sin(a)
        root, tip = (ix * 1.04 * ca, iy * 1.04 * sa), (ix * 0.58 * ca, iy * 0.58 * sa)
        tx, ty = -sa * ix, ca * iy
        ln = math.hypot(tx, ty) or 1.0
        w = (0.95 + 0.3 * gape) * ln / max(ix, iy)
        tx, ty = tx / ln * w, ty / ln * w
        col = DW_GOLD if t == 2 else TOOTH
        cel(draw, Poly(xform([(root[0] + tx, root[1] + ty), tip, (root[0] - tx, root[1] - ty)], x, y, ang)), col, sh=None, lw=0.5,
            line_color=shade(col, 2.6))


def _dw_clod(x, y, w, h, lean=0.0):
    """One clod of broken earth: an angular lump `w` across and `h` high, standing on (x, y)."""
    return Poly([(x - w * 0.5, y), (x - w * 0.42 + lean, y - h * 0.62), (x - w * 0.08 + lean, y - h), (x + w * 0.34 + lean, y - h * 0.78), (x + w * 0.5, y - h * 0.2),
                 (x + w * 0.44, y)])


def _dw_mound(draw, cx, base, f, step, layer, burst_=0.0):
    """The mound it stands in: clods of the plain's earth, a tone darker than the plain, heaved up round it.
    "back" is the far rim, drawn before the worm; "front" the near one, drawn over its foot, and the clods
    lying loose either side (one thrown up on the side the body sways to; several, and dust, as it
    strikes: `burst_`). `f` is the side its biggest clods are on."""
    if layer == "back":
        for (u, w, h, lean) in ((-15.0, 8.0, 6.4, 0.8), (14.6, 8.6, 7.0, -0.8), (-7.4, 9.0, 7.6, 0.4), (7.0, 9.0, 7.2, -0.4), (0.0, 9.0, 6.6, 0.0)):
            cel(draw, _dw_clod(cx + f * u, base - 3.4, w, h, f * lean), shade(DW_EARTH, 1.2), sh=(0.9, 0.7), line_color=ink(DW_EARTH), lw=1.0)
        return
    cel(draw, Ell(cx, base - 2.4, 18.0, 3.0), shade(DW_EARTH, 0.7), sh=None, line_color=ink(DW_EARTH), lw=1.0)
    lumps = ((-16.6, 8.2, 5.6, 0.9, 1), (15.2, 9.2, 6.2, -0.6, 0), (-9.6, 9.6, 7.4, 0.5, 0), (-1.8, 8.6, 5.6, -0.3, 1), (6.4, 10.0, 7.8, 0.4, 1),
             (20.4, 5.0, 3.6, -0.3, 1))
    for (u, w, h, lean, kk) in lumps:
        clod = _dw_clod(cx + f * u, base + 0.3, w, h, f * lean)
        col = DW_EARTH if kk else mix(DW_EARTH, DW_EARTH_LT, 0.35)
        cel(draw, clod, col, sh=(1.0, 0.8), regions=[(_Band([clod], (0.6, 1.4)), lit(col, 1.5))], line_color=ink(DW_EARTH), lw=1.1)
    for s in (-1, 1):
        fly = 4.2 if step * s > 0 else 0.0
        x, y = cx + s * (22.0 + (0.4 if fly else 0.0)), base - 1.7 - fly
        cel(draw, Poly([(x - 1.8, y + 0.9), (x - 1.3, y - 1.3), (x + 0.7, y - 1.8), (x + 1.9, y - 0.2), (x + 1.3, y + 1.4)]), DW_EARTH, sh=(0.6, 0.6), lw=0.9,
            line_color=ink(DW_EARTH))
    if burst_:
        dust(draw, cx, base - 1.0, k=1.15, col=DW_DUST, spread=1.2)
        for (u, v) in ((-14.0, -9.0), (13.0, -11.0), (-6.0, -13.0)):
            cel(draw, Poly([(cx + u - 1.6, base + v + 0.8), (cx + u - 1.1, base + v - 1.2), (cx + u + 0.7, base + v - 1.6), (cx + u + 1.7, base + v),
                            (cx + u + 1.1, base + v + 1.3)]), DW_EARTH, sh=(0.6, 0.6), lw=0.9, line_color=ink(DW_EARTH))


_DW_STAND = ((-1.4, -7.0), (-4.5, -13.5), (-5.6, -22.5), (-3.6, -31.5), (1.6, -38.4), (7.6, -41.6), (11.6, -40.4))
_DW_IDLE = ((-1.4, -7.0), (-4.6, -13.6), (-6.0, -22.6), (-4.4, -31.6), (0.6, -38.6), (6.6, -42.0), (10.8, -41.4))
_DW_READY = ((-1.4, -7.0), (-3.6, -14.0), (-6.6, -22.6), (-7.6, -31.6), (-5.0, -39.0), (0.0, -42.8), (4.0, -43.0))
_DW_STRIKE = ((-1.4, -7.0), (-3.0, -14.4), (-2.4, -22.6), (1.0, -29.0), (5.8, -31.6), (9.4, -29.6), (11.2, -25.4))


def _dustworm_side(draw, g, cx, base, d):
    step = g.step
    bx = cx - d * 2.6
    key = _pick(g, _DW_STAND, idle=(_DW_IDLE if g.t == 2 else None), ready=_DW_READY, strike=_DW_STRIKE)
    if g.idle and g.t == 1:
        key = tuple(((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5) for a, b in zip(_DW_STAND, _DW_IDLE))
    path = []
    for i, (u, v) in enumerate(key):
        t = i / 6.0
        sway = step * 2.6 * t ** 1.5 + (0.0 if not g.passing else 0.0)
        path.append((bx + d * (u + sway), base + v + step * 1.2 * t * t - (1.2 * t if g.passing else 0.0)))
    spine = _resample(_smooth(path), 5.2)
    fr = _frames(spine)
    n = len(spine)
    # a bulge running up the rings as it goes
    wave = 0.0 if not g.walking else (1.0 if step > 0 else (-1.0 if step < 0 else 0.5))
    widths = [(11.2 - 2.0 * j / (n - 1.0)) * (1.0 + 0.07 * wave * math.sin(j * 1.3)) for j in range(n)]
    _dw_mound(draw, cx, base, d, step, "back")
    rings = [_oval(x, y, 5.0, w, math.degrees(math.atan2(ty, tx))) for (x, y), w, ((tx, ty), _) in zip(spine, widths, fr)]
    # the plates: one to a ring down the side away from the way it faces, standing a little proud
    plates = []
    for j in range(1, n):
        (x, y), w, ((tx, ty), (nx, ny)) = spine[j], widths[j], fr[j]
        bxn, byn = -d * nx, -d * ny
        plates.append(Poly([(x + tx * t + bxn * b, y + ty * t + byn * b) for (t, b) in
                            ((-2.9, w * 0.34), (-3.3, w + 0.2), (-1.0, w + 1.8), (2.3, w + 1.5), (3.5, w - 0.8), (2.9, w * 0.34))]))
    bristle = g.k(0.0, 0.6, 1.2, ready=1.6, strike=0.4)
    for j in (2, 4, 6):
        if j < n:
            (x, y), w, ((tx, ty), (nx, ny)) = spine[j], widths[j], fr[j]
            cel(draw, _tuft(x - d * nx * (w - 0.6) - tx * 2.6, y - d * ny * (w - 0.6) - ty * 2.6, -d * nx * (4.8 + bristle) - tx * 1.6,
                            -d * ny * (4.8 + bristle) - ty * 1.6, 1.3), DW_BRISTLE, sh=None, lw=0.6, line_color=DW_INK)
    belly = _ribbon(spine, widths, 0.2 * d, 1.4 * d)
    creases = [(_Band([rings[j]], (fr[j][0][0] * 1.5, fr[j][0][1] * 1.5)), shade(DW_BODY, 1.7), shade(DW_BODY, 2.4)) for j in range(1, n)]
    bcreases = [(_Clip(_Band([rings[j]], (fr[j][0][0] * 1.5, fr[j][0][1] * 1.5)), belly), shade(DW_BELLY, 2.0)) for j in range(1, n)]
    # the head: a ring a size up at the end of the spine, its last plate drawn over it like a brow
    (ex, ey), ((tx, ty), (nx, ny)) = spine[-1], fr[-1]
    hw = widths[-1] * DW_HEAD_K * 1.08
    ang = math.degrees(math.atan2(ty, tx))
    hx, hy = ex + tx * 2.4, ey + ty * 2.4
    head = _oval(hx, hy, 6.6, hw, ang)
    hood = Poly([(hx + tx * t - d * nx * b, hy + ty * t - d * ny * b) for (t, b) in
                 ((-5.0, hw * 0.2), (-4.6, hw + 1.2), (0.0, hw + 2.6), (4.6, hw + 1.6), (7.2, hw * 0.4), (3.0, hw * 0.3))])
    mass(draw, rings + plates + [head, hood], DW_BODY, tone=DW_BODY_SH, line_col=DW_INK,
         patches=creases + [(belly, DW_BELLY, shade(DW_BELLY, 1.2))] + bcreases + [(p, DW_PLATE, shade(DW_PLATE, 0.8)) for p in plates]
         + [(hood, DW_PLATE, shade(DW_PLATE, 0.8))])
    for b in (0.42, 0.8):
        cel(draw, _tuft(hx + d * nx * hw * b - tx * 1.6, hy + d * ny * hw * b - ty * 1.6, d * nx * (3.6 + bristle) + tx * 1.2, d * ny * (3.6 + bristle) + ty * 1.2, 1.2),
            DW_BRISTLE, sh=None, lw=0.6, line_color=DW_INK)
    gape = g.k(0.35, 0.55, 0.95, ready=0.0, strike=1.0)
    _dw_mouth(draw, hx + tx * 4.8, hy + ty * 4.8, ang, 4.4 + gape * 0.8, hw * 0.62, gape)
    if g.idle and g.t == 2:
        # tasting the air: a drip of drool off its lower lip
        (px, py) = (hx + tx * 5.6 + d * nx * hw * 0.7, hy + ty * 5.6 + d * ny * hw * 0.7)
        stroke(draw, [(px, py), (px + 0.2, py + 3.4)], 0.6, (230, 236, 244))
        Ell(px + 0.2, py + 3.8, 0.8, 0.9).draw(draw, fill=(230, 236, 244))
    _dw_mound(draw, cx, base, d, step, "front", burst_=1.0 if g.strike else 0.0)
    if g.strike:
        snap(draw, hx + tx * 9.0, hy + ty * 9.0, ang, r=2.8)


def _dustworm_front(draw, g, cx, base, back):
    step = g.step
    sway = step
    n = 7
    rise = g.k(0.0, 0.6, 1.4, ready=4.0, strike=-6.0)
    lean = g.k(0.0, 0.0, 0.0, ready=0.0, strike=1.0)
    segs = []
    for i in range(n):
        t = i / (n - 1.0)
        wv = 0.0 if not g.walking else 0.08 * math.sin(i * 1.3) * (1 if step >= 0 else -1)
        segs.append((cx + sway * 4.6 * t ** 1.6, base - 5.0 - (34.0 + rise) * t + lean * 4.0 * t * t, (12.8 - 1.4 * t) * (1.0 + wv) + (0.5 if i % 2 == 0 else 0.0)))
    rings = [_oval(x, y, rx, 5.0, 0.0) for (x, y, rx) in segs]
    hk = DW_HEAD_K * g.k(1.0, 1.0, 1.0, ready=0.94, strike=1.16)
    hx, hy = segs[-1][0] + sway * 0.6, segs[-1][1] - 2.4 + lean * 3.0
    head = _oval(hx, hy, 11.6 * hk, 9.2 * hk, 0.0)
    shapes = rings + [head]
    _dw_mound(draw, cx, base, 1, step, "back")
    bristle = g.k(0.0, 0.6, 1.2, ready=1.6, strike=0.4)
    for (i, s) in ((1, -1), (2, 1), (3, -1), (5, 1)):
        x, y, rx = segs[i]
        cel(draw, _tuft(x + s * (rx - 0.8), y + 0.6, s * (4.8 + bristle), -1.8, 1.3), DW_BRISTLE, sh=None, lw=0.6, line_color=DW_INK)
    for s in (-1, 1):
        cel(draw, _tuft(hx + s * 9.6 * hk, hy + 1.0, s * (4.2 + bristle), -2.6 + bristle * 0.4, 1.3), DW_BRISTLE, sh=None, lw=0.6, line_color=DW_INK)
    if back:
        # from behind: a plate to a ring down the back, each lapping the one under it, and a bigger one over
        # the head; the rings show either side of them
        creases = [(_Band([rings[i]], (0.0, 1.5)), shade(DW_BODY, 1.7), shade(DW_BODY, 2.4)) for i in range(n)]
        plates = []
        for (x, y, rx) in segs:
            p = Poly([(x - 8.6, y - 2.6), (x - 4.2, y - 4.6), (x, y - 5.1), (x + 4.2, y - 4.6), (x + 8.6, y - 2.6), (x + 7.2, y + 1.8), (x, y + 3.8), (x - 7.2, y + 1.8)])
            plates += [(p, DW_PLATE, shade(DW_PLATE, 0.8)), (_Band([p], (0.0, -1.2)), lit(DW_PLATE, 2.2), lit(DW_PLATE, 1.4))]
        cap = Poly([(hx - 10.0 * hk, hy + 1.6), (hx - 8.4 * hk, hy - 6.0 * hk), (hx, hy - 10.6 * hk), (hx + 8.4 * hk, hy - 6.0 * hk), (hx + 10.0 * hk, hy + 1.6),
                    (hx, hy + 5.0)])
        plates += [(cap, DW_PLATE, shade(DW_PLATE, 0.8)), (_Band([cap], (0.0, -1.2)), lit(DW_PLATE, 2.2), lit(DW_PLATE, 1.4))]
        mass(draw, shapes, DW_BODY, tone=DW_BODY_SH, line_col=DW_INK, patches=creases + plates)
        _dw_mound(draw, cx, base, 1, step, "front", burst_=1.0 if g.strike else 0.0)
        return
    # head-on: leaning at the camera, the mouth over the pale belly, the back's last plate a dark hood drawn
    # down over the top of the mouth like a brow
    belly = Limb([(x, y) for (x, y, rx) in segs] + [(hx, hy + 2.0)], [7.2] * n + [6.4], cap=False)
    creases = [(_Band([rings[i]], (0.0, -1.5)), shade(DW_BODY, 1.7), shade(DW_BODY, 2.4)) for i in range(1, n)]
    bcreases = [(_Clip(_Band([rings[i]], (0.0, -1.5)), belly), shade(DW_BELLY, 2.0)) for i in range(1, n)]
    brow_ = g.k(0.0, 0.0, -0.6, ready=1.4, strike=0.6)
    hood = Poly([(hx - 14.0 * hk, hy - 13.0 * hk), (hx + 14.0 * hk, hy - 13.0 * hk), (hx + 14.0 * hk, hy - 2.6 * hk), (hx + 8.6 * hk, hy - 4.0 * hk),
                 (hx, hy - 2.4 * hk + brow_), (hx - 8.6 * hk, hy - 4.0 * hk), (hx - 14.0 * hk, hy - 2.6 * hk)])
    mass(draw, shapes, DW_BODY, tone=DW_BODY_SH, line_col=DW_INK,
         patches=creases + [(belly, DW_BELLY, shade(DW_BELLY, 1.2))] + bcreases + [(hood, DW_PLATE, shade(DW_PLATE, 0.8))])
    gape = g.k(0.35, 0.55, 0.95, ready=0.0, strike=1.0)
    _dw_mouth(draw, hx, hy + 2.6 * hk, 0.0, 6.2 * hk * (0.92 + 0.08 * gape), 5.6 * hk * (0.9 + 0.1 * gape), gape)
    if g.idle and g.t == 2:
        stroke(draw, [(hx + 3.0, hy + 8.4 * hk), (hx + 3.2, hy + 11.6 * hk)], 0.6, (230, 236, 244))
        Ell(hx + 3.2, hy + 12.0 * hk, 0.8, 0.9).draw(draw, fill=(230, 236, 244))
    _dw_mound(draw, cx, base, 1, step, "front", burst_=1.0 if g.strike else 0.0)


def draw_mob_dustworm(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _dustworm_side(draw, g, cx, base, d)
    else:
        _dustworm_front(draw, g, cx, base, back)


MOB_COLONY_DRAW_FUNCTIONS = {
    'mob_stalker': draw_mob_stalker,
    'mob_shardling': draw_mob_shardling,
    'mob_drillbot': draw_mob_drillbot,
    'mob_dustworm': draw_mob_dustworm,
}


def main():
    for name, draw_func in MOB_COLONY_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
