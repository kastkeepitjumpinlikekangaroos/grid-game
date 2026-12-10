#!/usr/bin/env python3
"""The mobs of the Metropolis (plans/mmo-zones-6-metropolis.md; design/mmo.md, *Mobs*): one for each of its five
lands, five machines that slipped their jobs and are still doing them at people. It is a zone added since the nine, so
all five of its mobs are here, its first (the Bitmite) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character has, four
facings by eight poses, drawn with the same kit and held to the same rules (scripts/SPRITES.md), and is read at a
glance as a creature of its ground and not as a player. The Metropolis is a city at night under a dark grade, lit by
its own signs: the stacks' teal deck, the strip's wet asphalt, the green belt's lawn, the reactor park's asphalt, earth
and teal plate, the docks' asphalt and flagstones. Each of the five is drawn as a chibi of a machine (a face on it, a
glare, its lights at night), made to hold on its own land's ground there, and lays its poses out itself (`mob_kit`:
SPRITES.md, *A mob's own poses*):

- the Bitmite, of the stacks (the zone's first), quick and many: low and long, a bug of hot magenta, a round head a
  size up with a black faceplate and one big square red eye in it under a brow notched into it, black pincers, wire
  feelers with diodes at their tips, a domed wing case shaded in square pixels with a circuit trace lit cyan on it,
  six thin legs in angles; on the teal deck the magenta is the bright thing. Not the Dunes' Scarab (round, lapis and
  gold) nor the Army Ant. It scuttles on three legs at a time, cracks its wing cases to buzz a pair of pixel wings,
  rears with its pincers wide and lunges to nip, a zap at its pincers;
- the Adbot, of the neon strip, quick, and it throws from a few cells off: a screen that is its head, lit amber in a
  fat rim of cyan neon, a salesman's face on it (pixel eyes under brows drawn down, a grin of square teeth) over a
  ticker of bars of writing, a red sale burst on its corner, round speakers for ears, two rotors on top, a pod and a
  jet under it, hovering over its shadow: the brightest thing on dark asphalt. Not the Colony's Scrap Drone (round,
  one lens). It bobs and tips as it flies, winks as a band of its picture slips, charges its screen and is kicked
  back by the shard it throws, its speakers blaring;
- the Mowbot, of the green belt, quick: low, a safety-orange dome a size up as its head, its brim drawn down in a V
  over a sensor slit with one cyan lens, a bumper grille for a mouth with clippings in it and a daisy, chunky wheels,
  a mast with a safety pennant and a light that blinks; orange on the lawn's green. It rolls with its wheels and
  blades turning, clippings spraying, rears on its back wheels to bare its disc of blades and slams down onto it;
- the Coolant Ooze, of the reactor park, slow and heavy: it fills the frame, a heap of glowing acid-green jelly with a
  face (two blank lights under brows of goo, a maw of drippy goo teeth), the valve wheel worn on its crown, a length of
  pipe out of its side and a worker's hard hat sunk inside it; on asphalt and steel plate. Not the space maps' toxic
  jelly (a neat block of the same stuff). It slumps and surges, burps a bubble, rears with its maw wide and chomps;
- the Crusher, of the docks, slow and heavy: it fills the frame, a scrap press in hazard yellow whose box is its head,
  a visor of red light split into two slanted eyes under a steel brow, a grin of steel teeth on its press plate (an
  underbite, hazard-striped), two piston legs on round pads, two exhaust stacks for horns, a gull riding on its lid;
  on asphalt and flagstones. Not the Colony's Drill Bot nor the Mech Pilot's mech. It stomps, heaves itself up with
  its jaw dropped wide and slams down shut.

None has the roster's big eye (`ms_eye`): a square red light, a screen's pixel face, a lens in a slit, blank lights in
goo, a visor.

    python3 scripts/generate_mobs_metropolis.py     # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py                # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, RRect, ScaledDraw, arc_pts, blob, burst, cel, creature_setup as _setup, generate_character, glow, ink,
    lit, mix, shade, slash, stroke, xform,
)
from mob_kit import Gait, bead, brow, dust, frame_at, mass, oval, snap, spline, streaks

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself


def _turn(pts, cu, cv, deg):
    """Points of a part's own frame turned `deg` degrees about (cu, cv) in it (positive swings its front down): a
    jaw dropped open about its hinge, a plate tipped."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cu + (u - cu) * c - (v - cv) * s, cv + (u - cu) * s + (v - cv) * c) for (u, v) in pts]


class _Grown(ScaledDraw):
    """A draw whose shapes come out `k` times bigger about (ox, oy), their line weights as they are (the Tangle's, and
    the tiles' `PropDraw`): a mob drawn a size up as a whole, its layers too."""

    def __init__(self, base, k, ox, oy):
        ScaledDraw.__init__(self, base._d, base._s, base._img)
        self._k, self._ox, self._oy = k, ox, oy

    def _pts(self, xy):
        k, ox, oy = self._k, self._ox, self._oy
        if len(xy) and isinstance(xy[0], (tuple, list)):
            xy = [(ox + (x - ox) * k, oy + (y - oy) * k) for (x, y) in xy]
        else:
            xy = [(ox + (v - ox) * k) if i % 2 == 0 else (oy + (v - oy) * k) for i, v in enumerate(xy)]
        return ScaledDraw._pts(self, xy)

    def sub(self):
        return _Grown(ScaledDraw.sub(self), self._k, self._ox, self._oy)


# ===================================================================
# BITMITE -- the stacks' mob and the zone's first: low and long, a beetle built of blocks, hot magenta and black, one
# square red eye
# ===================================================================

# Quick, five to a camp: there are bugs in the stacks, the size of cats, and there is never one. Drawn bigger than a
# cat, as the Crow and the Tanuki are: a small thing's size is a speck from a screen away. Its magenta is the bright
# thing on the stacks' teal deck and on asphalt, its black its faceplate, pincers and legs. Drawn as a chibi of a bug
# (2026-12-10, `mob_kit`): its head a size up, a block with a black faceplate and in it one big square red eye with a
# pixel of glint, a brow plate notched down into it in a V (it glares); blocky pincers under it; two wire feelers with
# a lit diode at each tip; its wing case a block shaded in square pixels, the seam down it and a circuit trace lit
# cyan along it (a bug in the system); six thin legs in angles. It scuttles on three legs at a time; idles with its
# lights (the diodes blink, the eye looks) and cracks its wing cases to buzz a pair of pixel wings; rears with its
# pincers flung wide for "ready" and lunges low to nip, a snap and a spark of a zap at its pincers. Not the Dunes'
# Scarab (round, lapis and gold) nor the Tangle's Army Ant (a waist, sickle jaws).
BIT = (238, 54, 150)
BIT_DARK = (172, 26, 104)
BIT_PIX = (255, 196, 228)
BIT_BLACK = (36, 30, 48)
BIT_BLACK_LT = (86, 78, 108)
BIT_EYE = (240, 36, 46)
BIT_EYE_HOT = (255, 176, 136)
BIT_TRACE = (70, 240, 255)
BIT_LED = (120, 255, 170)
BIT_WING = (150, 236, 255)
BIT_INK = mix(ink(BIT), BIT_BLACK, 0.55)
BIT_K = 1.14


def _bit_leg(draw, hip, knee, foot, far=False):
    """A leg in two angles, thin and black: from the body's underside up to a knee, down to a square foot."""
    col = BIT_BLACK_LT if far else BIT_BLACK
    mass(draw, Limb([hip, knee, foot], [0.95, 0.85, 0.65], cap=True, cap0=True), col, sh=None, hi=None, lw=0.55, line_col=ink(BIT_BLACK))
    fx, fy = foot
    Poly([(fx - 1.1, fy - 1.0), (fx + 1.1, fy - 1.0), (fx + 1.1, fy + 0.2), (fx - 1.1, fy + 0.2)]).draw(draw, fill=col)
    if not far:
        kx, ky = knee
        Poly([(kx - 0.55, ky - 0.55), (kx + 0.55, ky - 0.55), (kx + 0.55, ky + 0.55), (kx - 0.55, ky + 0.55)]).draw(draw, fill=BIT)


def _bit_eye(draw, x, y, w, look=0.0, hot=False):
    """Its one eye: a square red light, its middle hot, a square pixel of glint; looking aside by `look`."""
    if hot:
        glow(draw, x, y, w * 2.4, BIT_EYE, 0.9)
    Poly([(x - w, y - w), (x + w, y - w), (x + w, y + w), (x - w, y + w)]).draw(draw, fill=BIT_EYE)
    Poly([(x - w, y + w * 0.45), (x + w, y + w * 0.45), (x + w, y + w), (x - w, y + w)]).draw(draw, fill=shade(BIT_EYE, 1.0))
    c = w * (0.42 if not hot else 0.56)
    ex = x + look * w * 0.42
    Poly([(ex - c, y - c), (ex + c, y - c), (ex + c, y + c), (ex - c, y + c)]).draw(draw, fill=BIT_EYE_HOT)
    g = w * 0.3
    Poly([(x - w * 0.82, y - w * 0.82), (x - w * 0.82 + g, y - w * 0.82), (x - w * 0.82 + g, y - w * 0.82 + g), (x - w * 0.82, y - w * 0.82 + g)]).draw(
        draw, fill=(255, 255, 255))


def _bit_feeler(draw, root, knee, tip, on, col=BIT_LED):
    """A wire feeler from its root through a bend to its tip, a diode on the tip lit (in a halo) or dim."""
    stroke(draw, [root, knee, tip], 1.4, ink(BIT_BLACK))
    stroke(draw, [root, knee, tip], 0.7, BIT_BLACK_LT)
    tx, ty = tip
    if on:
        glow(draw, tx, ty, 2.8, col, 0.8)
    Poly([(tx - 1.0, ty - 1.0), (tx + 1.0, ty - 1.0), (tx + 1.0, ty + 1.0), (tx - 1.0, ty + 1.0)]).draw(draw, fill=col if on else shade(col, 2.2))


def _bit_pincer(draw, pts, col=BIT_BLACK, w=1.7):
    """A pincer: a curved hook of black through its points (root, elbow, tip), a lit edge."""
    mass(draw, Limb(pts, [w, w * 0.85, w * 0.32], cap=False), col, sh=None, hi=(0.4, 0.4), lw=0.8, line_col=ink(BIT_BLACK), hi_tone=BIT_BLACK_LT)


def _bit_pixels(at, cells, col):
    """Patches: square pixels of shading at the local points (u, v, size)."""
    return [(Poly(at([(u, v), (u + s, v), (u + s, v + s), (u, v + s)])), col) for (u, v, s) in cells]


def _bit_trace(draw, pts):
    """A circuit trace lit cyan: a line on a dark rim, a pad at each end."""
    stroke(draw, pts, 1.7, shade(BIT_TRACE, 2.8))
    stroke(draw, pts, 0.85, BIT_TRACE)
    for p_ in (pts[0], pts[-1]):
        Ell(p_[0], p_[1], 0.95, 0.95).draw(draw, fill=BIT_TRACE)


def _bitmite_side(draw, g, cx, base, d, frame):
    step = g.step
    K = BIT_K
    lift_all = g.k(0.0, 0.0, -0.4, ready=0.0, strike=0.6, walk=(-1.2 if g.passing else 0.0))
    lean = g.k(0.0, 0.0, 0.0, ready=-15.0, strike=8.0, walk=step * 2.0)
    gape = g.k(0.4, 0.5, 0.2, ready=1.3, strike=-0.2, walk=0.4 + step * 0.3)
    look = g.k(0.0, -1.0, 1.0, ready=0.6, strike=0.6)
    hot = g.ready or g.strike
    wings = g.k(0.0, 0.0, 1.0, ready=0.0, strike=0.0)
    lunge = g.k(0.0, ready=-1.2, strike=0.8)
    bx = cx - d * 0.6 + d * lunge
    at = frame_at(bx, base - 8.6 * K + lift_all, d * lean, d, K)

    def legs(near):
        # hip under the body, the knee out past it and up, the foot down: a bug's angled leg
        for k, (hu, ku, kv, fu) in enumerate(((-8.6, -15.0, -6.6, -17.2), (-2.6, -5.2, -7.6, -6.8), (3.4, 10.0, -7.0, 13.2))):
            s = (step if k % 2 else -step) * (1.0 if near else -1.0)
            lift = max(0.0, s) * 2.2
            sw = s * 2.6
            if not near:
                hu, ku, fu = hu + 1.2, ku + 1.6, fu + 1.6
            if g.ready and k == 2:
                ku, kv, fu, lift = ku + 1.0, kv - 2.6, fu + 1.0, lift + 3.0
            (hx, hy), = at([(hu, 1.0)])
            (kx, ky), = at([(ku + sw * 0.6, kv - lift * 0.4)])
            foot = (bx + d * (fu + sw) * K, base - lift - (0.0 if near else 0.6))
            _bit_leg(draw, (hx, hy), (kx, ky), foot, far=not near)

    legs(False)
    if wings > 0.1:
        layer = draw.sub()
        for k, sgn in enumerate((1.0, 0.7)):
            Poly(at([(-4.0, -8.0), (-9.0 - wings * 2.0, -15.0 - wings * 3.0 * sgn), (-16.0 - wings * 2.0, -12.0 - wings * 1.6 * sgn),
                     (-12.0, -6.4)])).draw(layer, fill=BIT_WING + (150,))
        draw.merge(layer)
    # the wing case: a dome built of blocks, lit along its top, square pixels of light and shade, its seam, the trace
    lift_ = 1.0 if wings > 0.1 else 0.0
    dome = Poly(at(spline([(-15.0, 1.6), (-16.2, -2.6), (-12.8, -7.6 - lift_), (-6.0, -9.6 - lift_), (0.4, -8.0), (2.6, -3.0), (2.0, 1.6)], n=5)))
    belly = Poly(at([(-17.0, -0.4), (3.0, -0.4), (3.0, 2.6), (-17.0, 2.6)]))
    mass(draw, dome, BIT, tone=BIT_DARK, line_col=BIT_INK, sh=(1.6, 1.6), hi=(1.0, 1.0),
         patches=[(belly, BIT_BLACK, BIT_BLACK)] + _bit_pixels(at, ((-11.6, -7.0, 1.7), (-9.6, -7.8, 1.7), (-7.6, -8.2, 1.7), (-11.6, -5.0, 1.7)), BIT_PIX)
         + _bit_pixels(at, ((-3.0, -3.4, 1.7), (-1.0, -3.4, 1.7), (-1.0, -5.4, 1.7)), BIT_DARK))
    stroke(draw, at([(-14.8, -2.6), (-10.0, -2.2), (-4.0, -1.8)]), 0.8, BIT_INK)
    _bit_trace(draw, at([(-14.0, -4.4), (-10.6, -4.4), (-8.4, -6.2), (-4.6, -6.2)]))
    legs(True)
    # the head: round and a size up, lit along its top, the black faceplate at its front, the eye in it, the brow
    head = Poly(at(spline([(1.4, -5.0), (3.4, -9.4), (8.6, -11.4), (13.4, -9.6), (15.4, -4.4), (14.6, 1.2), (9.0, 3.2), (3.0, 2.4)], n=5)))
    plate = Poly(at(spline([(7.0, -7.4), (12.0, -8.2), (15.8, -6.0), (15.8, 0.4), (11.0, 2.0), (7.0, 0.8)], n=4)))
    mass(draw, head, BIT, tone=BIT_DARK, line_col=BIT_INK, sh=(1.6, 1.4), hi=(1.0, 1.0),
         patches=[(plate, BIT_BLACK, BIT_BLACK)] + _bit_pixels(at, ((4.0, -8.6, 1.7), (6.0, -9.6, 1.7), (3.4, -6.6, 1.7)), BIT_PIX))
    (ex, ey), = at([(11.6, -2.8)])
    _bit_eye(draw, ex, ey, 3.1 * K, look, hot)
    brow_ = 1.0 if hot else 0.0
    brw = [(5.6, -9.4), (14.6, -8.4 + brow_ * 0.6), (15.8, -6.0 + brow_), (11.0, -5.2 + brow_), (5.6, -7.0)]
    mass(draw, Poly(at(brw)), BIT_DARK, sh=None, hi=(0.0, 0.6), lw=0.9, line_col=BIT_INK, hi_tone=BIT)
    # the pincers: the far one, then the near one, curving in, opening by `gape`
    for k, sgn in enumerate((-1.0, 1.0)):
        a = gape * 24.0 * sgn
        root = (13.4, 1.6 + (-0.8 if k == 0 else 0.0))
        pts = _turn([(13.4, 1.6), (17.4, 1.2), (19.2, 3.8)], root[0], root[1], -a)
        _bit_pincer(draw, at(pts), col=BIT_BLACK_LT if k == 0 else BIT_BLACK)
    # the feelers, their diodes blinking
    on = (frame % 2 == 1) if g.walking or g.standing else True
    for k, (r_, kn, tp) in enumerate((((6.0, -10.6), (8.6, -15.4), (14.0 + look * 0.6, -17.0)),
                                      ((8.6, -11.0), (12.0, -14.6), (17.2 + look * 0.6, -14.6)))):
        if g.ready:
            tp = (tp[0] - 3.4, tp[1] - 2.0)
        lit_ = on if k == 0 else (not on if (g.walking or g.standing) else True)
        _bit_feeler(draw, *at([r_, kn, tp]), lit_)
    if g.strike:
        (sx, sy), = at([(18.6, 2.6)])
        snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.6, col=(255, 236, 246), rim=BIT_INK)
        for (u, v) in ((1.6, -2.8), (2.4, 1.2), (-0.4, 3.0)):
            stroke(draw, [(sx + d * u * 0.4, sy + v * 0.4), (sx + d * u, sy + v)], 0.8, BIT_TRACE)


def _bitmite_front(draw, g, cx, base, back, frame):
    step = g.step
    K = BIT_K
    lift_all = g.k(0.0, 0.0, -0.4, ready=-3.0, strike=0.8, walk=(-1.2 if g.passing else 0.0))
    sway = g.k(0.0, walk=step * 1.4)
    near = g.k(1.0, ready=1.0, strike=1.06)
    gape = g.k(0.4, 0.5, 0.2, ready=1.4, strike=-0.3, walk=0.4 + step * 0.3)
    look = g.k(0.0, -1.0, 1.0, ready=0.0, strike=0.0, walk=step * 0.5)
    hot = g.ready or g.strike
    wings = g.k(0.0, 0.0, 1.0, ready=0.0, strike=0.0)
    hx = cx + sway
    at = frame_at(hx, base + lift_all, 0.0, 1, K * near)
    # three legs a side: the fore pair forward beside the head, drawn over it, the middle splayed wide, the hind up
    # behind (all six out either side alike were a cage); the tripod lifting by turns
    def leg(s, k):
        hu, hv, ku, kv, fu = ((7.0, -3.6, 12.0, -7.6, 11.4), (6.4, -5.6, 15.4, -11.0, 20.4), (5.0, -9.6, 12.6, -17.0, 13.6))[k]
        lift = max(0.0, step * (1 if (k % 2 == 0) == (s > 0) else -1)) * 1.8
        if g.ready and k == 0:
            lift += 2.6
        behind = (k == 2) != back
        (hpx, hpy), = at([(s * hu, hv)])
        (kpx, kpy), = at([(s * ku, kv - lift * 0.6)])
        foot = (cx + s * fu * K + sway * 0.4, base - lift - (1.2 if behind else 0.0))
        _bit_leg(draw, (hpx, hpy), (kpx, kpy), foot, far=behind)

    for k in ((0, 1, 2) if back else (2, 1)):
        for s in (-1, 1):
            leg(s, k)
    lift_ = 1.0 if wings > 0.1 else 0.0
    if back:
        # from behind: one dome of a wing case (two lobes with a seam down them were a rump), lit along its top, its
        # pixels, a trace across it; the round head's crown and the feelers beyond
        on = (frame % 2 == 1) if g.walking or g.standing else True
        for s in (-1, 1):
            _bit_feeler(draw, *at([(s * 4.0, -16.0), (s * 7.4, -20.6), (s * 10.6, -22.0)]), on if s > 0 else not on)
        mass(draw, Poly(at(spline([(-7.0, -13.0), (0.0, -16.6), (7.0, -13.0), (6.0, -10.0), (-6.0, -10.0)], n=4))), BIT, tone=BIT_DARK, line_col=BIT_INK,
             sh=(1.0, 1.0), hi=(0.8, 0.8))
        if wings > 0.1:
            layer = draw.sub()
            for s in (-1, 1):
                Poly(at([(s * 3.0, -13.0), (s * (9.0 + wings * 4.0), -20.0 - wings * 2.0), (s * (14.0 + wings * 2.0), -14.6), (s * 7.0, -10.0)])).draw(
                    layer, fill=BIT_WING + (150,))
            draw.merge(layer)
        dome = Poly(at(spline([(-12.6, -4.0), (-12.0, -10.0 - lift_), (-6.0, -14.6 - lift_), (0.0, -15.4 - lift_), (6.0, -14.6 - lift_), (12.0, -10.0 - lift_),
                               (12.6, -4.0), (6.0, -2.4), (-6.0, -2.4)], n=4)))
        belly = Poly(at([(-14.0, -4.6), (14.0, -4.6), (14.0, -1.0), (-14.0, -1.0)]))
        mass(draw, dome, BIT, tone=BIT_DARK, line_col=BIT_INK, sh=(1.6, 1.4), hi=(1.0, 1.0),
             patches=[(belly, BIT_BLACK, BIT_BLACK)] + _bit_pixels(at, ((-8.4, -12.6, 1.7), (-6.4, -13.6, 1.7), (-4.4, -14.0, 1.7), (-8.4, -10.6, 1.7)), BIT_PIX)
             + _bit_pixels(at, ((7.0, -8.4, 1.7), (9.0, -8.4, 1.7), (9.0, -10.4, 1.7)), BIT_DARK))
        _bit_trace(draw, at([(-9.0, -7.2), (-3.6, -7.2), (-1.6, -9.2), (5.0, -9.2)]))
        return
    if wings > 0.1:
        layer = draw.sub()
        for s in (-1, 1):
            Poly(at([(s * 4.0, -15.0), (s * (10.0 + wings * 3.6), -22.0), (s * (15.0 + wings * 1.6), -17.4), (s * 8.0, -13.0)])).draw(layer, fill=BIT_WING + (150,))
        draw.merge(layer)
    # the wing case behind and above the head
    dome = Poly(at(spline([(-11.6, -12.0), (-8.0, -17.6 - lift_), (0.0, -19.2 - lift_), (8.0, -17.6 - lift_), (11.6, -12.0), (8.0, -9.0), (-8.0, -9.0)], n=4)))
    mass(draw, dome, BIT, tone=BIT_DARK, line_col=BIT_INK, sh=(1.4, 1.4), hi=(0.9, 0.9),
         patches=_bit_pixels(at, ((-7.6, -16.4, 1.7), (-5.6, -17.4, 1.7)), BIT_PIX))
    # the head: round, a size up, lit along its top, the black faceplate, the eye, the brow notched into it in a V
    head = Poly(at(spline([(-11.4, -7.6), (-9.4, -13.6), (0.0, -16.0), (9.4, -13.6), (11.4, -7.6), (9.4, -2.4), (0.0, -1.2), (-9.4, -2.4)], n=5)))
    plate = Poly(at(spline([(-7.6, -11.0), (0.0, -12.4), (7.6, -11.0), (8.0, -5.4), (0.0, -3.0), (-8.0, -5.4)], n=4)))
    mass(draw, head, BIT, tone=BIT_DARK, line_col=BIT_INK, sh=(1.8, 1.6), hi=(1.0, 1.0),
         patches=[(plate, BIT_BLACK, BIT_BLACK)] + _bit_pixels(at, ((-8.6, -12.4, 1.7), (-6.6, -13.6, 1.7), (-9.6, -10.4, 1.7)), BIT_PIX)
         + _bit_pixels(at, ((8.2, -6.8, 1.7), (6.6, -4.8, 1.7)), BIT_DARK))
    (ex, ey), = at([(0.0, -7.4)])
    _bit_eye(draw, ex, ey, 4.0 * K * near, look, hot)
    brow_ = 1.0 if hot else 0.0
    brw = [(-10.6, -13.0), (0.0, -9.8 + brow_), (10.6, -13.0), (10.4, -10.6), (0.0, -7.6 + brow_), (-10.4, -10.6)]
    mass(draw, Poly(at(brw)), BIT_DARK, sh=None, hi=(0.0, 0.7), lw=0.9, line_col=BIT_INK, hi_tone=BIT)
    for s in (-1, 1):
        leg(s, 0)
    # the pincers under the head, curving in to meet, opening by `gape`
    for s in (-1, 1):
        a = gape * 22.0 * s
        root = (s * 5.2, -2.8)
        pts = _turn([(s * 5.2, -2.8), (s * 6.0, -0.2), (s * 2.2, 1.0)], root[0], root[1], a)
        _bit_pincer(draw, at(pts))
    # the feelers, their diodes blinking
    on = (frame % 2 == 1) if g.walking or g.standing else True
    for s in (-1, 1):
        tip = (s * (11.6 + (2.0 if g.ready else 0.0)) + look * 0.6, -21.4 - (1.0 if g.ready else 0.0))
        _bit_feeler(draw, *at([(s * 5.0, -15.2), (s * 7.6, -19.6), tip]), on if s > 0 else not on)
    if g.strike:
        (sx, sy), = at([(0.0, -0.8)])
        snap(draw, sx, sy, 90.0, r=2.4, col=(255, 236, 246), rim=BIT_INK)
        for (u, v) in ((-3.0, -0.4), (3.2, -0.6), (0.4, 1.6)):
            stroke(draw, [(sx + u * 0.4, sy + v * 0.4), (sx + u, sy + v)], 0.8, BIT_TRACE)


def draw_mob_bitmite(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _bitmite_side(draw, g, cx, base, d, g.frame)
    else:
        _bitmite_front(draw, g, cx, base, back, g.frame)


# ===================================================================
# ADBOT -- the neon strip's mob: a screen with a salesman's face on it, in a rim of neon, round speakers for ears, two
# rotors on top, hovering over its shadow on a little jet
# ===================================================================

# Quick, four to a camp, and it keeps a few cells off and throws the crystal flats' shard (drawn in its screen's amber:
# GLProjectileRenderers.only). It has something to tell you about. Drawn as a chibi of a machine (2026-12-10,
# `mob_kit`): the screen is its head and nearly all of it, a size and more up from the old sign on a stalk, which was a
# speck on the asphalt; lit amber in a fat rim of cyan neon that glows, a face on it (two pixel eyes under brows drawn
# down, a salesman's grin of square teeth) and a ticker of bars of writing along its foot, a red sale burst stuck on
# its corner; round speakers either side for ears, two rotors on top, a dark pod under it with a cyan jet. The
# brightest thing on the strip's dark asphalt. A flier: nothing of it on the foot line, and it bobs. Its idle is its
# screen (the eyes look aside, then it winks as a band of the picture slips sideways, a glitch keyed on the pose); it
# tips forward with its screen charging white at the middle and its speakers swelling for "ready", and is kicked back
# by the shard it throws for the strike, the screen a white flash and its speakers blaring. Not the Colony's Scrap
# Drone (a round hull, one lens) nor the Tesla or the Glitcher (people).
AD_CASE = (92, 80, 140)
AD_CASE_DK = (58, 48, 96)
AD_CASE_LT = (146, 132, 196)
AD_SCREEN = (255, 198, 88)
AD_SCREEN_LT = (255, 236, 170)
AD_SCREEN_SH = (240, 150, 52)
AD_FACE = (120, 44, 18)
AD_RIM = (54, 234, 250)
AD_RIM_DK = (22, 150, 176)
AD_JET = (150, 246, 255)
AD_BURST = (238, 44, 74)
AD_HOT = (255, 252, 236)
AD_INK = (34, 28, 64)
AD_SLIP_A = (255, 64, 170)
AD_SLIP_B = (64, 240, 255)
_AD_HOVER = 16.0            # the screen's foot over the ground, standing
_AD_W, _AD_H = 16.4, 25.0   # the screen's half-width and height (head-on)


def _ad_rotor(draw, x, y, spin, far=False):
    """A rotor on its mast at (x, y): a stub, a hub and two blades drawn as a pale blur, long or short by `spin`."""
    col = shade(AD_CASE, 0.6) if far else AD_CASE
    mass(draw, RRect(x - 1.2, y - 3.6, x + 1.2, y + 0.6, 0.5), col, sh=None, hi=None, lw=0.8, line_col=AD_INK)
    w = 5.2 + 1.6 * spin
    layer = draw.sub()
    Ell(x, y - 4.0, w, 1.2).draw(layer, fill=(210, 224, 246, 150))
    draw.merge(layer)
    stroke(draw, [(x - w * 0.95, y - 4.4 + spin * 0.6), (x + w * 0.95, y - 3.6 - spin * 0.6)], 0.8, (236, 244, 255))
    mass(draw, Poly(oval(x, y - 4.0, 1.4, 1.1)), AD_RIM_DK if not far else shade(AD_RIM_DK, 0.6), sh=None, hi=None, lw=0.6, line_col=AD_INK)


def _ad_ear(draw, x, y, r, swell=0.0, far=False, side=1):
    """A round speaker for an ear at (x, y): a casing ring, a dark cone, a lit dust cap; it swells as it blares."""
    r = r * (1.0 + swell * 0.18)
    col = shade(AD_CASE, 0.7) if far else AD_CASE
    mass(draw, Poly(oval(x, y, r, r * 1.08)), col, sh=(0.9, 0.9), hi=(0.6, 0.6), lw=1.0, line_col=AD_INK, hi_tone=AD_CASE_LT)
    mass(draw, Poly(oval(x + side * 0.3, y + 0.2, r * 0.64, r * 0.7)), AD_CASE_DK, sh=None, hi=None, lw=0.6, line_col=AD_INK,
         patches=[(Poly(oval(x + side * 0.3, y + 0.2, r * 0.44, r * 0.48)), shade(AD_CASE_DK, 0.8))])
    Ell(x + side * 0.3, y + 0.2, r * 0.24, r * 0.26).draw(draw, fill=AD_RIM if not far else AD_RIM_DK)


def _ad_burst(draw, x, y, r, rot=0.0):
    """The sale burst stuck on its screen's corner: a jagged red star, a pale heart in it (no letters)."""
    pts = []
    for i in range(18):
        a = math.radians(rot + i * 20.0)
        rr = r if i % 2 == 0 else r * 0.72
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    mass(draw, Poly(pts), AD_BURST, sh=(0.6, 0.6), hi=None, lw=0.7, line_col=shade(AD_BURST, 2.4))
    Ell(x, y, r * 0.42, r * 0.36).draw(draw, fill=(255, 232, 214))


def _ad_face(draw, P, g, k=1.0, far=1.0):
    """The face on the screen in its own units (P maps (s, t), -1..1 across and down the screen's picture): two pixel
    eyes under brows drawn down, a grin of square teeth; looking aside, winking, narrowed to fire, a white flash."""
    look = g.k(0.0, -1.0, 0.6, ready=0.0, strike=0.0)
    wink = g.idle and g.t == 2
    narrow = g.k(0.0, 0.0, 0.0, ready=1.0, strike=0.0)
    grin = g.k(1.0, 1.0, 1.3, ready=0.6, strike=1.4)
    for s in (-1, 1):
        ex = s * 0.42 + look * 0.12
        ew, eh = 0.16 * far if s > 0 else 0.16, 0.30 * (1.0 - narrow * 0.45)
        if wink and s > 0:
            Poly([P(ex - ew, -0.16), P(ex + ew, -0.24), P(ex + ew, -0.14), P(ex - ew, -0.06)]).draw(draw, fill=AD_FACE)
        else:
            Poly([P(ex - ew, -0.28 + narrow * 0.12), P(ex + ew, -0.28 + narrow * 0.12), P(ex + ew, -0.28 + eh * 2 - 0.02),
                  P(ex - ew, -0.28 + eh * 2 - 0.02)]).draw(draw, fill=AD_FACE)
            Poly([P(ex - ew * 0.6, -0.22 + narrow * 0.12), P(ex - ew * 0.05, -0.22 + narrow * 0.12), P(ex - ew * 0.05, -0.08),
                  P(ex - ew * 0.6, -0.08)]).draw(draw, fill=AD_SCREEN_LT)
        # its brow, drawn down toward the middle
        bi, bo = s * 0.14, s * 0.70
        Poly([P(bo, -0.58), P(bi, -0.38 + narrow * 0.08), P(bi, -0.25 + narrow * 0.08), P(bo, -0.45)]).draw(draw, fill=AD_FACE)
    # the grin: a wide dark mouth, its corners up, a row of square teeth
    w = 0.40 + grin * 0.12
    top, bot = 0.20, 0.20 + 0.20 * grin
    mouth = [P(-w - 0.06, top - 0.08), P(w + 0.06, top - 0.08), P(w * 0.8, bot - 0.04), P(0.0, bot + 0.02), P(-w * 0.8, bot - 0.04)]
    Poly(mouth).draw(draw, fill=AD_FACE)
    n = 5
    for i in range(n):
        a = -w * 0.78 + (2 * w * 0.78) * (i + 0.12) / n
        b = -w * 0.78 + (2 * w * 0.78) * (i + 0.88) / n
        Poly([P(a, top - 0.03), P(b, top - 0.03), P(b, top + 0.07), P(a, top + 0.07)]).draw(draw, fill=AD_SCREEN_LT)


def _ad_screen(draw, g, pts, P, frame, back=False, far=1.0, rim_w=1.0):
    """The screen: its casing, the neon rim (`pts` its outline, a quad), the picture in it, its ticker, the face, a
    glitch at idle's peak; a white flash at the strike. `P` maps the picture's own (s, t) to the page."""
    hot = g.ready or g.strike
    # the casing and the neon rim round it
    mass(draw, Poly(pts), AD_RIM, sh=(0.0, 1.0), hi=None, lw=1.2, line_col=AD_INK, tone=AD_RIM_DK)
    if back:
        return
    inner = [P(-1.0, -1.0), P(1.0, -1.0), P(1.0, 1.0), P(-1.0, 1.0)]
    scr = AD_SCREEN if not g.strike else (255, 246, 210)
    mass(draw, Poly(inner), scr, sh=(0.8, 0.8), hi=None, lw=0.8, line_col=AD_RIM_DK, tone=AD_SCREEN_SH if not g.strike else (255, 226, 150),
         patches=[(Poly([P(-1.0, -1.0), P(1.0, -1.0), P(1.0, -0.82), P(-1.0, -0.82)]), AD_SCREEN_LT)])
    # the ticker along its foot: bars of writing scrolling past
    Poly([P(-1.0, 0.62), P(1.0, 0.62), P(1.0, 1.0), P(-1.0, 1.0)]).draw(draw, fill=AD_FACE)
    off = (0.0, 0.18, 0.36, 0.54)[frame] if g.walking or g.standing else (0.1 if g.idle and g.t == 1 else 0.3)
    s0 = -1.0 - off
    widths = (0.34, 0.18, 0.44, 0.22, 0.30, 0.16, 0.40)
    i = 0
    while s0 < 1.0:
        w = widths[i % len(widths)]
        a, b = max(-0.94, s0), min(0.94, s0 + w)
        if b > a + 0.02:
            Poly([P(a, 0.74), P(b, 0.74), P(b, 0.88), P(a, 0.88)]).draw(draw, fill=AD_SCREEN)
        s0 += w + 0.12
        i += 1
    if g.strike:
        burst(draw, *P(0.0, -0.1), 6.4, AD_HOT, points=8, rot=8.0, rim=AD_SCREEN_SH, fat=1.2)
    else:
        _ad_face(draw, P, g, far=far)
    if g.ready:
        glow(draw, *P(0.0, -0.1), 4.2, AD_HOT, 0.9)
    if g.idle and g.t == 2:
        # a band of the picture slipped sideways, its edges split magenta and cyan
        y0, y1 = 0.08, 0.30
        Poly([P(-1.0, y0), P(-0.56, y0), P(-0.56, y1), P(-1.0, y1)]).draw(draw, fill=AD_SLIP_A)
        Poly([P(0.62, y0), P(1.0, y0), P(1.0, y1), P(0.62, y1)]).draw(draw, fill=AD_SLIP_B)
        Poly([P(-0.56, y0), P(0.62, y0), P(0.62, y0 + 0.05), P(-0.56, y0 + 0.05)]).draw(draw, fill=AD_SCREEN_LT)
    # its glint
    stroke(draw, [P(0.52, -0.86), P(0.84, -0.86)], 0.8, AD_HOT)


def _ad_pod(draw, x, y, w, g, frame, tilt=0.0):
    """The pod under the screen: a dark dome on a neck, a cyan jet out of its foot, longer as it climbs."""
    stroke(draw, [(x, y - 4.0), (x, y - 1.0)], 2.6, AD_CASE_DK)
    jet = g.k(1.0, 1.0, 1.2, ready=0.8, strike=1.6, walk=(1.5 if frame % 2 else 1.0))
    layer = draw.sub()
    Poly([(x - w * 0.42, y + 2.6), (x + w * 0.42, y + 2.6), (x + tilt * 1.6, y + 2.6 + 4.4 * jet)]).draw(layer, fill=AD_JET + (210,))
    Poly([(x - w * 0.2, y + 2.6), (x + w * 0.2, y + 2.6), (x + tilt * 1.0, y + 2.6 + 2.6 * jet)]).draw(layer, fill=(240, 255, 255, 240))
    draw.merge(layer)
    mass(draw, Poly(spline([(x - w, y - 1.2), (x, y - 3.0), (x + w, y - 1.2), (x + w * 0.7, y + 2.6), (x - w * 0.7, y + 2.6)], n=4)), AD_CASE,
         sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.0, line_col=AD_INK, hi_tone=AD_CASE_LT, patches=[(Poly([(x - w, y + 1.0), (x + w, y + 1.0), (x + w, y + 2.8),
                                                                                                  (x - w, y + 2.8)]), AD_RIM_DK)])


def draw_mob_adbot(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    W, Hh = _AD_W, _AD_H
    bob = g.k(0.0, -0.8, -1.4, ready=0.6, strike=-1.6, walk=(-1.8 if g.passing else -0.4 + step * 0.3))
    foot = base - _AD_HOVER + bob                    # the screen's foot
    spin = (0.0, 1.0, 0.4, 1.0)[frame] if g.walking or g.standing else g.k(0.0, 0.5, 1.0, ready=0.6, strike=1.0)
    swell = g.k(0.0, 0.0, 0.3, ready=0.6, strike=1.0)
    if d:
        # turned three-quarters toward the way it goes: the screen a parallelogram, its near side's casing and speaker
        # behind it, tipped forward to aim and kicked back as it throws
        tilt = g.k(0.0, 0.0, 0.0, ready=7.0, strike=-12.0, walk=4.0 + step * 2.0)
        cxs = cx + d * 1.4
        cy = foot - Hh * 0.5
        ang = math.radians(d * tilt)

        def R(x, y):
            dx, dy = x - cxs, y - cy
            return (cxs + dx * math.cos(ang) - dy * math.sin(ang), cy + dx * math.sin(ang) + dy * math.cos(ang))

        fw = 11.4                       # the front face's half width, foreshortened
        sk = 2.6                        # how far its far edge is set up the screen
        dep = 5.4                       # the casing's depth, seen behind the face
        # the far speaker peeking past the face's far edge, the rotors, the casing's side
        _ad_ear(draw, *R(cxs + d * (fw + 1.0), cy - sk * 0.5 + 0.6), 3.6, swell, far=True, side=d)
        _ad_pod(draw, *R(cxs - d * 1.6, foot + 3.6), 4.4, g, frame, tilt=-d * tilt * 0.05)
        side_pts = [R(cxs - d * fw, cy - Hh * 0.5 + sk), R(cxs - d * (fw + dep), cy - Hh * 0.5 + sk - 1.6),
                    R(cxs - d * (fw + dep), cy + Hh * 0.5 + sk - 1.6), R(cxs - d * fw, cy + Hh * 0.5 + sk)]
        for kk, u in enumerate((-0.4, 0.6)):
            rx, ry = R(cxs + d * u * fw - d * 2.0, cy - Hh * 0.5 + 0.4 - u * 1.6)
            _ad_rotor(draw, rx, ry, spin, far=kk == 1)
        mass(draw, Poly(side_pts), AD_CASE, sh=(0.0, 1.0), hi=(0.0, 0.8), lw=1.1, line_col=AD_INK, hi_tone=AD_CASE_LT, tone=AD_CASE_DK)
        ex, ey = R(cxs - d * (fw + dep * 0.5), cy + sk - 0.8)
        _ad_ear(draw, ex - d * 1.6, ey, 4.8, swell, side=-d)
        rim = [R(cxs - d * (fw + 1.4), cy - Hh * 0.5 + sk - 1.4), R(cxs + d * (fw + 1.4), cy - Hh * 0.5 - 1.4),
               R(cxs + d * (fw + 1.4), cy + Hh * 0.5 + 1.4), R(cxs - d * (fw + 1.4), cy + Hh * 0.5 + sk + 1.4)]

        def P(s, t):
            u = s * d
            x = cxs + u * (fw - 0.6)
            y = cy + t * (Hh * 0.5 - 2.2) + sk * (0.5 - (u + 1.0) * 0.5) + (-0.4 if t < 0 else 0.0) * 0.0
            return R(x, y)

        if g.ready or g.strike:
            glow(draw, *P(0.0, 0.0), 13.0, AD_RIM, 0.5)
        _ad_screen(draw, g, rim, P, frame, far=0.82)
        _ad_burst(draw, *P(-0.92, -0.84), 3.4, rot=frame * 9.0)
        if g.strike:
            streaks(draw, *R(cxs + d * (fw + 3.0), cy), 0.0 if d > 0 else 180.0, length=4.0, n=3, gap=2.6, col=AD_HOT, rim=AD_SCREEN_SH, w=0.8)
        return
    sway = g.k(0.0, walk=step * 1.4)
    rock = g.k(0.0, -2.0, 3.0, walk=step * 3.0, ready=0.0, strike=0.0)
    hx = cx + sway
    cy = foot - Hh * 0.5
    ang = math.radians(rock)

    def R(x, y):
        dx, dy = x - hx, y - cy
        return (hx + dx * math.cos(ang) - dy * math.sin(ang), cy + dx * math.sin(ang) + dy * math.cos(ang))

    squash = g.k(1.0, ready=0.94, strike=1.0)
    nearer = g.k(1.0, ready=1.0, strike=1.06)
    w, h = W * nearer, Hh * squash * nearer
    m = -1.0 if back else 1.0
    _ad_pod(draw, *R(hx, foot + 3.6), 5.6, g, frame)
    for kk, s in enumerate((-1, 1)):
        _ad_rotor(draw, *R(hx + s * 8.6, cy - h * 0.5 - 0.6), spin if s > 0 else 1.0 - spin)
    for s in (-1, 1):
        _ad_ear(draw, *R(hx + s * (w + 1.9), cy + 0.6), 4.6, swell, side=s)
    if g.ready or g.strike:
        glow(draw, *R(hx, cy), 15.0, AD_RIM, 0.45)
    rim = [R(hx - w, cy - h * 0.5), R(hx + w, cy - h * 0.5), R(hx + w, cy + h * 0.5), R(hx - w, cy + h * 0.5)]
    if back:
        # its back: a cover screwed on in the rim, a vent low in it, a cable down to the pod
        _ad_screen(draw, g, rim, None, frame, back=True)
        mass(draw, Poly([R(hx - w + 1.6, cy - h * 0.5 + 1.6), R(hx + w - 1.6, cy - h * 0.5 + 1.6), R(hx + w - 1.6, cy + h * 0.5 - 1.6),
                         R(hx - w + 1.6, cy + h * 0.5 - 1.6)]), AD_CASE, sh=(1.4, 1.4), hi=(0.9, 0.9), lw=0.9, line_col=AD_INK, tone=AD_CASE_DK,
             hi_tone=AD_CASE_LT)
        for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            x, y = R(hx + sx * (w - 3.8), cy + sy * (h * 0.5 - 3.8))
            Ell(x, y, 0.9, 0.9).draw(draw, fill=AD_CASE_DK)
            Ell(x - 0.2, y - 0.2, 0.4, 0.4).draw(draw, fill=AD_CASE_LT)
        for kk in range(5):
            y = cy + 2.0 + kk * 1.9
            stroke(draw, [R(hx - 7.6 + abs(kk - 2) * 0.6, y), R(hx + 7.6 - abs(kk - 2) * 0.6, y)], 1.0, AD_CASE_DK)
        stroke(draw, [R(hx + m * 3.0, cy + h * 0.5 - 1.0), R(hx + m * 1.4, cy + h * 0.5 + 3.4)], 1.4, AD_CASE_DK)
        return

    def P(s, t):
        return R(hx + s * (w - 2.0), cy + t * (h * 0.5 - 2.0))

    _ad_screen(draw, g, rim, P, frame)
    _ad_burst(draw, *P(0.86, -0.84), 3.6, rot=frame * 9.0)
    if g.strike:
        for s in (-1, 1):
            ex, ey = R(hx + s * (w + 1.9), cy + 0.6)
            for kk in (1, 2):
                stroke(draw, arc_pts(ex - s * 2.4, ey, 4.4 + kk * 1.3, 5.2 + kk * 1.9, -50 if s > 0 else 130, 50 if s > 0 else 230, 6), 0.9, AD_RIM)


# ===================================================================
# MOWBOT -- the green belt's mob: low, a safety-orange dome over a skirt of blades, a wheel on each side, a mast with a
# pennant and a light that blinks, cut grass stuck to it
# ===================================================================

# Quick, four to a camp: it keeps the green belt's lawns to the millimetre, and you are standing on one. Drawn as a
# chibi of a machine (2026-12-10, `mob_kit`): the dome is its head, a size up, its brim drawn down in a V over a dark
# sensor slit with one cyan lens in it that looks along it (a machine glares with a brow cut in a V); under it a bumper
# of a grille for a mouth with clippings caught in its teeth and a daisy stuck in it; chunky wheels either side; the
# mast with a safety pennant and a light that blinks. Low and wide, a safety orange no lawn has. It rolls, its wheels
# and blades turning, bouncing over the turf, clippings spraying out behind it; idles with its lights (the lens looks
# along the slit, then the light flashes and it revs, spitting clippings); rears up on its back wheels to bare its disc
# of blades spinning under it, the lens red, for "ready", and slams down onto it for the strike (its blow is claws:
# the blades), grass flying.
MOW = (250, 122, 34)
MOW_DARK = (200, 80, 22)
MOW_LIT = (255, 182, 104)
MOW_SKIRT = (58, 62, 74)
MOW_SKIRT_LT = (104, 110, 128)
MOW_BLADE = (230, 236, 246)
MOW_WHEEL = (40, 42, 52)
MOW_HUB = (232, 232, 226)
MOW_GRASS = (110, 200, 72)
MOW_GRASS_DK = (54, 130, 44)
MOW_SLIT = (32, 30, 42)
MOW_LENS = (92, 236, 252)
MOW_LENS_HOT = (230, 255, 255)
MOW_RED = (255, 64, 52)
MOW_GO = (120, 255, 120)
MOW_FLAG = (255, 96, 40)
MOW_DAISY = (255, 255, 250)
MOW_DAISY_HEART = (255, 210, 50)
MOW_INK = mix(ink(MOW), MOW_SLIT, 0.5)
MOW_STEEL_INK = (40, 44, 62)


def _mow_wheel(draw, x, y, r, spin, side=None, far=False):
    """A chunky wheel at (x, y): a dark tyre with treads, a pale hub, a spoke turned by `spin`. `side` set: seen end
    on (head-on), a tall narrow oval."""
    col = shade(MOW_WHEEL, 0.4) if far else MOW_WHEEL
    if side is not None:
        mass(draw, RRect(x - r * 0.55, y - r, x + r * 0.55, y + r, r * 0.5), col, sh=(0.6, 0.0), hi=(0.4, 0.0), lw=1.0, line_col=MOW_STEEL_INK,
             hi_tone=shade(MOW_SKIRT_LT, 0.6),
             patches=[(Poly([(x - r, y - r + t), (x + r, y - r + t), (x + r, y - r + t + 0.9), (x - r, y - r + t + 0.9)]), lit(col, 1.6))
                      for t in ((spin % 1.0) * 2.4 + v for v in (0.6, 3.0, 5.4, 7.8))])
        return
    mass(draw, Poly(oval(x, y, r, r)), col, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.0, line_col=MOW_STEEL_INK, hi_tone=shade(MOW_SKIRT_LT, 0.6))
    for k in range(8):
        a = math.radians(k * 45.0 + spin * 22.5)
        Ell(x + math.cos(a) * (r - 0.4), y + math.sin(a) * (r - 0.4), 0.7, 0.7).draw(draw, fill=lit(col, 1.4))
    mass(draw, Poly(oval(x, y, r * 0.52, r * 0.52)), MOW_HUB if not far else shade(MOW_HUB, 0.6), sh=(0.4, 0.4), hi=None, lw=0.7,
         line_col=MOW_STEEL_INK)
    a = math.radians(spin * 60.0)
    stroke(draw, [(x - math.cos(a) * r * 0.44, y - math.sin(a) * r * 0.44), (x + math.cos(a) * r * 0.44, y + math.sin(a) * r * 0.44)], 0.8,
           MOW_SKIRT)
    Ell(x, y, 0.8, 0.8).draw(draw, fill=MOW_FLAG)


def _mow_disc(draw, x, y, rx, ry, spin, k=1.0):
    """Its disc of blades bared: a dark disc seen at a slant (rx, ry), a blur of turning, blade tips round its rim."""
    mass(draw, Poly(oval(x, y, rx, ry)), MOW_SKIRT, sh=None, hi=None, lw=1.0, line_col=MOW_STEEL_INK)
    layer = draw.sub()
    Poly(oval(x, y, rx * 0.86, ry * 0.86)).draw(layer, fill=(200, 210, 226, 120))
    draw.merge(layer)
    for i in range(8):
        a = math.radians(i * 45.0 + spin * 22.0)
        bx, by = x + math.cos(a) * rx * 0.96, y + math.sin(a) * ry * 0.96
        tx, ty = -math.sin(a) * rx, math.cos(a) * ry
        ln = math.hypot(tx, ty) or 1.0
        tx, ty = tx / ln * 2.4 * k, ty / ln * 2.4 * k
        Poly([(bx - tx * 0.5, by - ty * 0.5), (bx + tx * 1.2 + (bx - x) * 0.18, by + ty * 1.2 + (by - y) * 0.18), (bx + tx * 0.2, by + ty * 0.2 + 0.5)]).draw(
            draw, fill=MOW_BLADE)
    for i in range(2):
        a0 = spin * 40.0 + i * 180.0
        stroke(draw, arc_pts(x, y, rx * 0.62, ry * 0.62, a0, a0 + 100.0, 6), 0.8, (246, 250, 255))
    mass(draw, Poly(oval(x, y, rx * 0.26, ry * 0.3)), MOW_SKIRT_LT, sh=None, hi=None, lw=0.6, line_col=MOW_STEEL_INK)


def _mow_clips(draw, pts, k=1.0):
    """Clippings flying: short blades of grass, a light and a dark one by turns, at the points (x, y, angle)."""
    for i, (x, y, a) in enumerate(pts):
        r = math.radians(a)
        dx, dy = math.cos(r) * 1.5 * k, math.sin(r) * 1.5 * k
        stroke(draw, [(x - dx, y - dy), (x + dx, y + dy)], 0.9 * k, MOW_GRASS if i % 2 == 0 else MOW_GRASS_DK)


def _mow_daisy(draw, x, y, r=1.6):
    """A daisy caught in its bumper."""
    for k in range(6):
        a = math.radians(k * 60.0 + 15.0)
        Ell(x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75, r * 0.5, r * 0.5).draw(draw, fill=MOW_DAISY)
    Ell(x, y, r * 0.42, r * 0.42).draw(draw, fill=MOW_DAISY_HEART)


def _mow_mast(draw, x0, y0, x1, y1, flap, light, far=False):
    """The mast from (x0, y0) to its top (x1, y1): a thin whip, a safety pennant flapping off it, the light on top."""
    stroke(draw, [(x0, y0), (x1, y1)], 1.5, MOW_STEEL_INK)
    stroke(draw, [(x0, y0), (x1, y1)], 0.7, MOW_SKIRT_LT)
    side = -1.0 if x1 >= x0 else 1.0
    fx, fy = x0 + (x1 - x0) * 0.42, y0 + (y1 - y0) * 0.42
    tip = (fx + side * 7.4, fy + 1.8 + flap * 1.6)
    mass(draw, Poly([(fx, fy - 2.0), tip, (fx - side * 0.2 + side * 0.6, fy + 3.2)]), MOW_FLAG, sh=(0.0, 0.8), hi=None, lw=0.8, line_col=ink(MOW_FLAG))
    if light == MOW_RED:
        glow(draw, x1, y1 - 0.4, 3.6, MOW_RED, 0.8)
    cel(draw, Ell(x1, y1 - 0.4, 1.6, 1.6), light, sh=None, line_color=ink(light), lw=0.5)
    Ell(x1 - 0.5, y1 - 0.9, 0.5, 0.5).draw(draw, fill=(255, 255, 255))


def _mowbot_side(draw, g, cx, base, d, frame):
    step = g.step
    bob = g.k(0.0, 0.0, -0.8, ready=0.0, strike=0.8, walk=(-1.4 if g.passing else 0.0))
    pitch = g.k(0.0, 0.0, -3.0, ready=-21.0, strike=8.0, walk=step * 3.0)
    spin = (0.0, 0.33, 0.66, 1.0)[frame] if (g.walking or g.standing) else g.k(0.0, 0.25, 0.5, ready=0.5, strike=0.9)
    look = g.k(0.0, -1.0, 1.0, ready=0.6, strike=0.6)
    hot = g.ready or g.strike
    light = MOW_RED if (frame == 1 or (g.idle and g.t == 2) or hot) else MOW_GO
    bx = cx - d * 0.6
    at = frame_at(bx, base + bob, 0.0, d)
    hub = (-9.4, -4.8)
    piv = hub if pitch <= 0 else (9.0, -5.2)          # it tips about whichever wheel stays on the ground

    def B(pts):
        return at(_turn(pts, piv[0], piv[1], pitch))

    # the far wheels, then the skirt of blades and the near wheels; the disc bared under it as it rears
    for (u, v) in ((-9.4 + 1.6, -5.2), (9.0 + 1.6, -5.2)):
        (wx, wy), = B([(u, v)])
        _mow_wheel(draw, wx, wy - 0.4, 4.4, spin + 0.5, far=True)
    if g.ready or g.strike:
        (dx_, dy_), = B([(3.0, -4.6)])
        rx, ry = (11.6, 5.6) if g.ready else (11.2, 3.2)
        ang = -d * 28.0 if g.ready else 0.0
        ddx = d * (2.6 if g.ready else 3.6)
        _mow_disc(draw, dx_ + ddx, dy_ + (1.0 if g.ready else 0.6), rx, ry, spin)
    skirt = Poly(B(spline([(-14.6, -5.0), (0.0, -6.4), (15.0, -5.0), (15.4, -2.6), (0.0, -1.6), (-14.6, -2.6)], n=4)))
    mass(draw, skirt, MOW_SKIRT, sh=(0.0, 0.8), hi=None, lw=1.0, line_col=MOW_STEEL_INK)
    for i in range(5):
        u = -12.0 + ((i * 6.0 + spin * 6.0) % 27.0)
        (tx, ty), = B([(u, -2.0)])
        Poly([(tx - 1.4, ty - 0.4), (tx + 1.4, ty - 0.8), (tx + 0.6, ty + 0.8)]).draw(draw, fill=MOW_BLADE)
    # the dome: a size up, its brim drawn down in a V over the slit, a bumper grille at its front
    dome = Poly(B(spline([(-15.2, -5.2), (-14.8, -11.6), (-10.4, -19.0), (-2.0, -22.8), (7.0, -21.6), (13.4, -16.6), (16.2, -10.4), (16.0, -5.2)], n=5)))
    lid = Poly(B(spline([(-11.6, -16.6), (-7.0, -21.0), (0.0, -22.4), (6.0, -21.0), (2.0, -19.6), (-5.0, -18.8)], n=4)))
    slit = Poly(B([(4.4, -16.2), (16.0, -14.0), (16.8, -9.0), (4.4, -10.0)]))
    band = Poly(B([(-16.0, -7.6), (17.0, -7.6), (17.0, -5.0), (-16.0, -5.0)]))
    mass(draw, dome, MOW, tone=MOW_DARK, line_col=MOW_INK, sh=(2.0, 1.6), hi=(1.2, 1.0),
         patches=[(lid, MOW_LIT, MOW), (band, MOW_SKIRT, MOW_SKIRT), (slit, MOW_SLIT, MOW_SLIT)])
    # the lens in the slit, looking along it, red-hot when it rears
    lx = 11.6 + look * 2.0
    (ex, ey), = B([(lx, -12.4)])
    lens = MOW_RED if hot else MOW_LENS
    glow(draw, ex, ey, 5.4 if hot else 4.4, lens, 0.85 if hot else 0.55)
    cel(draw, Poly(oval(ex, ey, 3.2, 3.2)), shade(MOW_SKIRT, 0.4), sh=None, line=False)
    cel(draw, Poly(oval(ex, ey, 2.6, 2.6)), lens, sh=(0.5, 0.5), line=False)
    Ell(ex + d * 0.4, ey + 0.2, 1.1, 1.1).draw(draw, fill=MOW_LENS_HOT)
    Ell(ex - 0.8, ey - 0.8, 0.45, 0.45).draw(draw, fill=(255, 255, 255))
    brim = [(3.0, -18.0), (12.0, -16.6), (17.4, -13.6 + (1.2 if hot else 0.0)), (16.6, -12.4 + (1.2 if hot else 0.0)), (11.4, -14.6), (3.0, -16.0)]
    mass(draw, Poly(B(brim)), MOW_DARK, sh=(0.0, 0.8), hi=(0.0, 0.6), lw=1.0, line_col=MOW_INK, hi_tone=MOW_LIT)
    # the bumper's grille, clippings in its teeth, a daisy stuck in it
    grille = Poly(B([(13.4, -8.2), (17.8, -8.0), (18.2, -4.6), (13.6, -4.4)]))
    mass(draw, grille, MOW_SKIRT_LT, sh=(0.6, 0.6), hi=None, lw=0.9, line_col=MOW_STEEL_INK)
    for v in (-7.2, -6.0, -4.8):
        stroke(draw, B([(13.9, v), (17.9, v + 0.1)]), 0.6, MOW_SLIT)
    _mow_clips(draw, [(*B([(15.0, -4.0)])[0], 70.0), (*B([(17.0, -4.2)])[0], 110.0)])
    _mow_daisy(draw, *B([(17.0, -8.6)])[0], 1.7)
    # grass stuck to its dome, the near wheels, the mast at its back
    _mow_clips(draw, [(*B([(-8.0, -9.0)])[0], 20.0), (*B([(-3.0, -8.4)])[0], 150.0), (*B([(4.0, -8.6)])[0], 40.0)], 0.9)
    for (u, v) in (hub, (9.0, -5.2)):
        (wx, wy), = B([(u, v)])
        _mow_wheel(draw, wx, wy, 5.0, spin)
    flap = g.k(0.0, 0.5, 1.0, ready=1.0, strike=-0.6, walk=(1.0 if frame % 2 else 0.0))
    m0, = B([(-7.0, -19.8)])
    m1, = B([(-8.6 - step * 0.8 + (4.0 if g.ready else 0.0), -31.0)])
    _mow_mast(draw, m0[0], m0[1], m1[0], m1[1], flap, light)
    # clippings spraying out behind it as it rolls, and flung up at the slam
    if g.walking:
        (sx, sy), = B([(-15.6, -2.0)])
        _mow_clips(draw, [(sx - d * 1.2, sy - 1.6, -20.0), (sx - d * 2.6, sy - 3.8, 30.0), (sx - d * 1.6, sy - 6.0, -50.0)])
    if g.idle and g.t == 2:
        (sx, sy), = B([(-15.6, -2.0)])
        _mow_clips(draw, [(sx - d * 1.2, sy - 1.6, -20.0), (sx - d * 2.6, sy - 3.8, 30.0), (sx - d * 1.6, sy - 6.6, -50.0), (sx + d * 0.4, sy - 7.6, 80.0)])
    if g.strike:
        (sx, sy), = B([(15.6, -1.4)])
        slash(draw, sx - d * 1.6, sy - 5.0, 5.0, (-70 if d > 0 else 110), (60 if d > 0 else 240), color=(236, 255, 220), width=2.0, strength=0.9,
              rim=MOW_GRASS_DK)
        _mow_clips(draw, [(sx + d * 0.6, sy - 8.6, 30.0), (sx - d * 2.0, sy - 10.4, -40.0), (sx + d * 2.0, sy - 5.6, 80.0), (sx - d * 4.0, sy - 7.4, 10.0)])


def _mowbot_front(draw, g, cx, base, back, frame):
    step = g.step
    m = -1.0 if back else 1.0
    bob = g.k(0.0, 0.0, -0.8, ready=-4.0, strike=1.0, walk=(-1.4 if g.passing else 0.0))
    rock = g.k(0.0, 0.0, 0.0, walk=step * 3.0)
    sway = g.k(0.0, walk=step * 1.0)
    spin = (0.0, 0.33, 0.66, 1.0)[frame] if (g.walking or g.standing) else g.k(0.0, 0.25, 0.5, ready=0.5, strike=0.9)
    look = g.k(0.0, -1.0, 1.0, ready=0.0, strike=0.0, walk=step * 0.5)
    hot = g.ready or g.strike
    near = g.k(1.0, ready=0.96, strike=1.06)
    light = MOW_RED if (frame == 1 or (g.idle and g.t == 2) or hot) else MOW_GO
    hx = cx + sway
    at = frame_at(hx, base + bob, rock, 1, near)
    # the wheels either side (they stay on the ground as it rears), then the skirt
    for s in (-1, 1):
        lift = 0.0
        _mow_wheel(draw, cx + s * 15.6 + sway, base - 5.0 - lift, 5.0, spin + (0.5 if s > 0 else 0.0), side=s)
    skirt = Poly(at(spline([(-15.0, -4.6), (0.0, -6.0), (15.0, -4.6), (14.4, -1.6), (0.0, -0.8), (-14.4, -1.6)], n=4)))
    mass(draw, skirt, MOW_SKIRT, sh=(0.0, 0.8), hi=None, lw=1.0, line_col=MOW_STEEL_INK)
    for i in range(6):
        a = math.radians(i * 60.0 + spin * 30.0)
        if math.sin(a) > -0.2:
            (tx, ty), = at([(math.cos(a) * 13.6, -2.6 + math.sin(a) * 1.4)])
            Poly([(tx - 1.4, ty - 0.2), (tx + 1.4, ty - 0.6), (tx + 0.6, ty + 0.9)]).draw(draw, fill=MOW_BLADE)
    # the dome
    dome = Poly(at(spline([(-15.0, -5.0), (-14.6, -13.0), (-10.0, -21.0), (0.0, -24.4), (10.0, -21.0), (14.6, -13.0), (15.0, -5.0)], n=5)))
    lid = Poly(at(spline([(-11.4, -17.6), (-6.4, -22.4), (0.0, -24.0), (2.0, -21.0), (-4.0, -19.8), (-9.0, -16.4)], n=4)))
    band = Poly(at([(-16.0, -7.4), (16.0, -7.4), (16.0, -4.8), (-16.0, -4.8)]))
    pats = [(lid, MOW_LIT, MOW), (band, MOW_SKIRT, MOW_SKIRT)]
    if back:
        hatch = Poly(at(RRect(m * 3.0, -17.4, m * 11.0, -12.4, 1.2).pts) if m > 0 else at(RRect(-11.0, -17.4, -3.0, -12.4, 1.2).pts))
        pats += [(hatch, MOW_DARK, shade(MOW_DARK, 1.0))]
    else:
        slit = Poly(at(RRect(-12.0, -17.0, 12.0, -9.6, 3.0).pts))
        pats += [(slit, MOW_SLIT, MOW_SLIT)]
    mass(draw, dome, MOW, tone=MOW_DARK, line_col=MOW_INK, sh=(2.0, 1.6), hi=(1.2, 1.0), patches=pats)
    flap = g.k(0.0, 0.5, 1.0, ready=1.0, strike=-0.6, walk=(1.0 if frame % 2 else 0.0))
    m0, = at([(-m * 6.6, -22.0)])
    m1, = at([(-m * (9.0 + step * 0.6), -32.6)])
    if back:
        for v in (-16.0, -14.8, -13.6):
            stroke(draw, at([(m * 4.4, v), (m * 9.6, v)]), 0.6, shade(MOW_DARK, 1.6))
        # grass stuck to its back, the ends of its sensor slit glowing round its sides
        _mow_clips(draw, [(*at([(-8.0, -8.8)])[0], 30.0), (*at([(-1.0, -9.6)])[0], 150.0), (*at([(6.6, -8.6)])[0], 60.0)], 0.9)
        for s in (-1, 1):
            (sx_, sy_), = at([(s * 14.2, -12.8)])
            Poly([(sx_ - s * 1.4, sy_ - 2.4), (sx_ + s * 0.6, sy_ - 2.0), (sx_ + s * 0.6, sy_ + 2.0), (sx_ - s * 1.4, sy_ + 2.4)]).draw(draw, fill=MOW_SLIT)
            Ell(sx_ - s * 0.2, sy_, 0.6, 1.2).draw(draw, fill=MOW_RED if hot else MOW_LENS)
        _mow_mast(draw, m0[0], m0[1], m1[0], m1[1], flap, light)
        if g.walking or (g.idle and g.t == 2):
            _mow_clips(draw, [(cx - 17.0, base - 8.0, -30.0), (cx + 17.4, base - 9.0, 210.0), (cx - 18.6, base - 12.0, 20.0)])
        if g.strike:
            _mow_clips(draw, [(cx - 10.0, base - 26.0, 30.0), (cx + 9.0, base - 25.0, -40.0), (cx + 1.0, base - 29.0, 80.0)])
        return
    # its face: one lens in the slit looking along it, red-hot as it rears; the brim drawn down in a V over it
    lx = look * 5.6
    (ex, ey), = at([(lx, -12.8)])
    lens = MOW_RED if hot else MOW_LENS
    glow(draw, ex, ey, 6.4 if hot else 5.0, lens, 0.85 if hot else 0.55)
    cel(draw, Poly(oval(ex, ey, 3.8, 3.8)), shade(MOW_SKIRT, 0.4), sh=None, line=False)
    cel(draw, Poly(oval(ex, ey, 3.0, 3.0)), lens, sh=(0.6, 0.6), line=False)
    Ell(ex, ey + 0.2, 1.5, 1.5).draw(draw, fill=MOW_LENS_HOT)
    Ell(ex - 1.1, ey - 1.1, 0.6, 0.6).draw(draw, fill=(255, 255, 255))
    for s in (-1, 1):
        for kk in range(2):
            Ell(*at([(s * (7.4 + kk * 2.2) + lx * 0.2, -12.8)])[0], 0.6, 0.6).draw(draw, fill=shade(MOW_LENS, 1.6))
    v_ = 1.4 if hot else 0.0
    brim = [(-12.6, -19.2), (0.0, -16.0 + v_), (12.6, -19.2), (12.8, -17.2), (0.0, -13.8 + v_), (-12.8, -17.2)]
    mass(draw, Poly(at(brim)), MOW_DARK, sh=(0.0, 0.8), hi=(0.0, 0.6), lw=1.0, line_col=MOW_INK, hi_tone=MOW_LIT)
    # its mouth: the bumper's grille with clippings in its teeth, a daisy stuck in one corner
    grille = Poly(at(RRect(-8.4, -8.4, 8.4, -3.4, 1.6).pts))
    mass(draw, grille, MOW_SKIRT_LT, sh=(0.6, 0.6), hi=None, lw=0.9, line_col=MOW_STEEL_INK)
    for u in (-5.6, -2.8, 0.0, 2.8, 5.6):
        stroke(draw, at([(u, -7.6), (u, -4.0)]), 0.7, MOW_SLIT)
    _mow_clips(draw, [(*at([(-4.2, -3.2)])[0], 80.0), (*at([(1.4, -3.0)])[0], 100.0), (*at([(4.6, -3.4)])[0], 70.0)])
    _mow_daisy(draw, *at([(m * 8.6, -8.4)])[0], 1.8)
    _mow_clips(draw, [(*at([(-11.4, -6.8)])[0], 30.0), (*at([(11.6, -6.4)])[0], 150.0)], 0.9)
    _mow_mast(draw, m0[0], m0[1], m1[0], m1[1], flap, light)
    if g.walking or (g.idle and g.t == 2):
        _mow_clips(draw, [(cx - 18.6, base - 6.0, -30.0), (cx + 18.6, base - 7.0, 210.0), (cx - 20.0, base - 10.0, 20.0)])
    # rearing, the disc of blades under its chin comes into sight, spinning; slammed down, it bites the turf at us
    if g.ready:
        (dx_, dy_), = at([(0.0, -1.0)])
        _mow_disc(draw, dx_, dy_ + 1.6, 12.6, 3.6, spin)
    if g.strike:
        _mow_disc(draw, hx, base - 2.4, 13.4, 2.6, spin)
        slash(draw, hx, base - 6.0, 8.0, 200, 340, color=(236, 255, 220), width=2.0, strength=0.9, rim=MOW_GRASS_DK)
        _mow_clips(draw, [(hx - 12.0, base - 10.0, 30.0), (hx + 12.6, base - 11.0, -40.0), (hx - 7.0, base - 14.0, 80.0), (hx + 7.4, base - 13.6, 110.0)])


MOW_GROW = 1.1     # the whole of it a size up about its feet: a runner, low, but no speck


def draw_mob_mowbot(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    draw = _Grown(draw, MOW_GROW, cx, base)
    if d:
        _mowbot_side(draw, g, cx, base, d, g.frame)
    else:
        _mowbot_front(draw, g, cx, base, back, g.frame)


# ===================================================================
# COOLANT OOZE -- the reactor park's mob: a heap of glowing acid-green jelly with a face, a valve wheel and a length of
# pipe sunk in it, a hard hat it swallowed seen inside it, darker at its rim, dripping
# ===================================================================

# Slow and heavy, three to a camp: what leaked out of the reactor park, gathered. It fills the frame and has no shape of
# its own: a heap, darker toward its rim, lit at its top and from inside (a glow in its middle where it is thickest),
# bubbles rising in it, drips hanging from it and a puddle under it. Drawn as a chibi of a slime (2026-12-10,
# `mob_kit`, MapleStory's slimes the pattern): a face on its upper half, two blank lights for eyes under brows of
# darker goo drawn down (no roster eyes, nothing but light), a wide maw under them with drippy teeth of goo (its blow
# is a bite); the red valve wheel it took with it worn on its crown like a cap, a length of pipe out of its side, and
# sunk inside it, seen through the jelly, a worker's yellow hard hat (what happened to whoever came to mop it up).
# Bright on the reactor park's dark asphalt and teal plate. It walks as a slime does, slumping wide and low, gathering
# itself tall, surging forward; idles with its bubbles (one rises, then it burps it out of its maw); rears up tall
# with its maw wide for "ready" and lunges down to chomp, goo splashing, for the strike. Not the space maps' toxic
# jelly (a neat block of the same stuff), nor anyone's slime of the roster.
OOZE = (140, 232, 70)
OOZE_RIM = (62, 156, 40)
OOZE_LIT = (214, 255, 150)
OOZE_CORE = (196, 255, 128)
OOZE_DEEP = (40, 110, 36)
OOZE_MAW = (26, 74, 30)
OOZE_EYE = (255, 255, 214)
OOZE_GLOW = (200, 255, 120)
OOZE_PIPE = (150, 158, 176)
OOZE_PIPE_DK = (96, 102, 122)
OOZE_VALVE = (220, 50, 46)
OOZE_HAT = (255, 206, 40)
OOZE_INK = (30, 86, 32)
OOZE_STEEL_INK = (48, 52, 72)


def _ooze_outline(w, h, lean=0.0, surge=0.0):
    """The heap's outline in its own units (u across, v up negative from its foot's middle): wide at its foot,
    rounded to a crown, `w` and `h` its stretch, `lean` its top pushed along u, `surge` its foot's front reaching out."""
    pts = [(-22.0, 0.0), (-23.8, -5.0), (-22.8, -13.0), (-19.0, -21.6), (-12.4, -28.6), (-4.4, -32.4), (1.2, -34.8), (6.0, -32.4), (13.4, -28.6),
           (19.4, -21.6), (23.0, -13.0), (23.8, -5.0), (22.0, 0.0), (8.0, 1.2), (-8.0, 1.2)]
    out = []
    for (u, v) in pts:
        t = -v / 34.8
        u2 = u * 0.86 * w + lean * t * t * 8.0 + (surge * 3.6 if u > 0 and v > -14 else 0.0) * (1.0 - t)
        out.append((u2, v * h))
    return out


def _ooze_drop(draw, x, y, k=1.0, col=OOZE):
    """A drip of goo hanging at (x, y)."""
    drop = Poly([(x - 1.2 * k, y), (x + 1.2 * k, y), (x + 1.0 * k, y + 2.4 * k), (x, y + 3.6 * k), (x - 1.0 * k, y + 2.4 * k)])
    mass(draw, drop, col, sh=None, hi=None, lw=0.6, line_col=OOZE_INK)
    Ell(x - 0.3 * k, y + 1.8 * k, 0.35 * k, 0.5 * k).draw(draw, fill=OOZE_LIT)


def _ooze_valve(draw, x, y, tilt, k=1.0):
    """The valve wheel worn on its crown like a cap: a red rim seen at a slant, four spokes, a hub, its stem down
    into the jelly."""
    stroke(draw, [(x, y + 1.4 * k), (x + tilt * 0.08, y + 5.4 * k)], 1.6 * k, OOZE_PIPE)
    rim = Poly(oval(x, y, 6.0 * k, 2.6 * k, tilt))
    mass(draw, rim, OOZE_VALVE, sh=(0.0, 0.8), hi=(0.0, 0.5), lw=0.9, line_col=shade(OOZE_VALVE, 2.6))
    Poly(oval(x, y + 0.1, 4.2 * k, 1.5 * k, tilt)).draw(draw, fill=OOZE_LIT)
    a = math.radians(tilt)
    for (u, v) in ((4.0, 0.0), (0.0, 1.4)):
        dx, dy = u * math.cos(a) * k - v * math.sin(a) * k, u * math.sin(a) * k + v * math.cos(a) * k
        stroke(draw, [(x - dx, y - dy), (x + dx, y + dy)], 0.9 * k, OOZE_VALVE)
    Ell(x, y, 1.2 * k, 0.8 * k).draw(draw, fill=shade(OOZE_VALVE, 0.8))


def _ooze_pipe(draw, x, y, m, k=1.0):
    """A length of pipe sunk in its side at (x, y), sticking out along `m`: a steel tube, a flange, its dark mouth."""
    pts = [(x - m * 4.0 * k, y - 2.2 * k), (x + m * 6.4 * k, y - 3.4 * k), (x + m * 6.8 * k, y + 1.0 * k), (x - m * 4.0 * k, y + 2.2 * k)]
    mass(draw, Poly(pts), OOZE_PIPE, sh=(0.0, 1.0), hi=(0.0, 0.6), lw=0.9, line_col=OOZE_STEEL_INK, tone=OOZE_PIPE_DK)
    mass(draw, Poly(oval(x + m * 6.6 * k, y - 1.2 * k, 1.6 * k, 2.8 * k)), OOZE_PIPE_DK, sh=None, hi=None, lw=0.8, line_col=OOZE_STEEL_INK,
         patches=[(Poly(oval(x + m * 6.8 * k, y - 1.2 * k, 0.9 * k, 1.9 * k)), (36, 40, 54))])
    _ooze_drop(draw, x + m * 6.8 * k, y + 1.4 * k, 0.8 * k)


def _ooze_face(draw, P, g, k=1.0, turn=0.0):
    """Its face, in the heap's own units through P: two blank lights under brows of darker goo drawn down, a wide maw
    under them with drippy teeth of goo; `turn` slides it toward a side (in profile, its front)."""
    gape = g.k(0.22, 0.3, 0.7, ready=1.0, strike=0.55, walk=0.18)
    look = g.k(0.0, -1.0, 0.4, ready=0.0, strike=0.0)
    hot = g.ready or g.strike
    shut = g.idle and g.t == 2          # it burps with its eyes squeezed shut
    sep = 7.2 * (1.0 - abs(turn) * 0.32)
    for s in (-1, 1):
        far = 1.0 - max(0.0, -s * turn) * 0.45
        ex, ey = P(turn * 6.0 + s * sep, -24.6)
        r = (3.2 if s > 0 else 3.6) * far * k
        if shut:
            stroke(draw, [(ex - r, ey + 0.4), (ex, ey - 0.8), (ex + r, ey + 0.4)], 1.2 * k, OOZE_MAW)
            continue
        if hot:
            glow(draw, ex, ey, r * 2.0, OOZE_GLOW, 0.8)
        Poly(oval(ex, ey, r + 0.9 * k, (r + 0.9 * k) * 1.08)).draw(draw, fill=OOZE_DEEP)
        Poly(oval(ex, ey, r, r * 1.08)).draw(draw, fill=OOZE_EYE)
        Poly(oval(ex + look * r * 0.3, ey + r * 0.2, r * 0.5, r * 0.5)).draw(draw, fill=(255, 255, 255))
        # its brow, drawn down toward the middle
        bx0, by0 = P(turn * 6.0 + s * (sep + 4.6 * far), -29.6 - (0.0 if not hot else -0.6))
        bx1, by1 = P(turn * 6.0 + s * (sep - 3.4 * far), -27.0 + (1.2 if hot else 0.0))
        brow(draw, bx0, by0, bx1, by1, w0=1.5 * k, w1=0.6 * k, col=OOZE_MAW)
    # the maw
    mw = 9.6 * (1.0 - abs(turn) * 0.25) * k
    mx, my = P(turn * 7.0, -15.6)
    top = my - 1.6 - gape * 1.4
    bot = my + 0.8 + gape * 5.6
    mouth = [(mx - mw, top + 0.6), (mx - mw * 0.5, top - 0.2), (mx, top + 0.6), (mx + mw * 0.5, top - 0.2), (mx + mw, top + 0.6),
             (mx + mw * 0.7, bot - 1.0), (mx, bot), (mx - mw * 0.7, bot - 1.0)]
    mass(draw, Poly(spline(mouth, n=4)), OOZE_MAW, sh=None, hi=None, lw=0.9, line_col=OOZE_INK,
         patches=[(Poly(oval(mx, bot - 1.2 - gape * 0.6, mw * 0.5, 0.8 + gape * 1.2)), (70, 160, 50))] if gape > 0.4 else [])
    # teeth of goo hanging from its upper lip and standing from its lower
    for i, t in enumerate((-0.62, -0.2, 0.22, 0.62)):
        tx = mx + mw * t
        ln = (2.2 + gape * 1.4) * (1.0 if i % 2 == 0 else 0.8)
        Poly([(tx - 1.1 * k, top + 0.1), (tx + 1.1 * k, top + 0.1), (tx + 0.2, top + ln), (tx - 0.2, top + ln)]).draw(draw, fill=OOZE_LIT)
    # a drool of goo off one corner of its maw
    dx_ = mx + mw * (0.78 if turn >= 0 else -0.78)
    dl = 2.4 + gape * 2.6
    stroke(draw, [(dx_, top + 1.6), (dx_ + 0.2, top + 1.6 + dl)], 1.1 * k, OOZE_LIT)
    _ooze_drop(draw, dx_ + 0.2, top + 1.2 + dl, 0.8 * k, col=OOZE_LIT)
    if gape > 0.45:
        for t in (-0.42, 0.42):
            tx = mx + mw * t
            Poly([(tx - 1.0 * k, bot - 0.6), (tx + 1.0 * k, bot - 0.6), (tx, bot - 2.4 - gape)]).draw(draw, fill=OOZE_LIT)


def _ooze_body(draw, g, at, w, h, lean, surge, turn, frame, m, back=False):
    """The heap in its frame: the glowing puddle under it, the jelly lit at its top and from inside, the hard hat sunk in
    it seen through, bubbles; the pipe, the valve on its crown, the drips, the face."""
    outline = _ooze_outline(w, h, lean, surge)
    # the puddle it stands in, lit from the jelly
    (px_, py_), = at([(surge * 2.0, 0.4)])
    layer = draw.sub()
    Poly(oval(px_, py_ - 0.4, 21.4 * w, 2.4)).draw(layer, fill=OOZE_RIM + (230,))
    Poly(oval(px_ - 2.0, py_ - 0.8, 15.0 * w, 1.4)).draw(layer, fill=OOZE + (200,))
    draw.merge(layer)
    # the hat, the core and the bubbles are patches of the heap (seen through the jelly: mixed toward its green)
    hat_u = -m * 10.4 if not back else m * 7.0
    hc = at([(hat_u + lean * 1.4, -7.6 * h)])[0]
    hat = Poly(spline([(hc[0] - 5.6, hc[1] + 1.6), (hc[0] - 4.8, hc[1] - 2.4), (hc[0], hc[1] - 4.4), (hc[0] + 4.8, hc[1] - 2.4), (hc[0] + 5.6, hc[1] + 1.6)], n=4))
    hat = Poly(_turn(hat.pts, hc[0], hc[1], -m * 18.0))
    brim = Poly(oval(hc[0] + m * 0.4, hc[1] + 1.8, 7.8, 1.5, -m * 18.0))
    ridge = Poly(_turn([(hc[0] - 0.8, hc[1] - 4.2), (hc[0] + 0.8, hc[1] - 4.2), (hc[0] + 0.8, hc[1] + 1.4), (hc[0] - 0.8, hc[1] + 1.4)], hc[0], hc[1], -m * 18.0))
    core = Poly(at(oval(lean * 3.0 + turn * 2.0, -17.0 * h, 11.0 * w, 10.0 * h)))
    lit_top = Poly(at(oval(-5.0 * w + lean * 5.0, -29.0 * h, 6.4, 2.8, -18.0)))
    lit_side = Poly(at(oval(-15.0 * w + lean * 1.6, -14.0 * h, 2.4, 4.6, 20.0)))
    bub_t = (0.0, 0.3, 0.6, 0.9)[frame] if (g.walking or g.standing) else g.k(0.0, 0.5, 1.0, ready=0.2, strike=0.6)
    bubbles = []
    for (u, v, r) in ((m * 9.0, -10.0, 1.7), (-m * 2.0, -6.0, 1.2), (m * 4.0, -21.0, 1.0), (-m * 12.0, -18.0, 1.1)):
        vv = (v - bub_t * 4.0) * h
        bubbles.append((Poly(at(oval(u * w + lean * 2.0 * (-vv / 34.0), vv, r, r))), OOZE_LIT))
    mass(draw, Poly(at(spline(outline, n=5))), OOZE, tone=OOZE_RIM, line_col=OOZE_INK, sh=(2.6, 2.0), hi=(1.4, 1.2), hi_tone=OOZE_LIT, lw=1.3,
         patches=[(core, OOZE_CORE, OOZE), (brim, mix(OOZE_HAT, OOZE_RIM, 0.42), mix(OOZE_HAT, OOZE_RIM, 0.6)),
                  (hat, mix(OOZE_HAT, OOZE, 0.26), mix(OOZE_HAT, OOZE_RIM, 0.45)), (ridge, mix(OOZE_HAT, OOZE_LIT, 0.4), mix(OOZE_HAT, OOZE, 0.3)),
                  (lit_top, OOZE_LIT), (lit_side, OOZE_LIT)] + bubbles)


def _ooze_front(draw, g, cx, base, back, frame):
    step = g.step
    m = -1.0 if back else 1.0
    # it slumps wide and low, gathers itself tall, slumps again; rears tall to bite, chomps down
    w = g.k(1.0, 1.02, 0.96, ready=0.9, strike=1.08, walk=(0.94 if g.passing else 1.0 + 0.06 * (1 if frame == 3 else 0) + 0.0))
    h = g.k(1.0, 0.98, 1.06, ready=1.12, strike=0.9, walk=(1.08 if g.passing else (0.94 if frame == 3 else 1.0)))
    lean = g.k(0.0, 0.0, 0.0, walk=step * 0.6)
    near = g.k(1.0, ready=1.0, strike=1.04)
    at = frame_at(cx, base, 0.0, 1, near)
    pipe_at, = at([(m * 14.4 * w, -15.0 * h)])
    if back:
        _ooze_pipe(draw, pipe_at[0], pipe_at[1], m)
    _ooze_body(draw, g, at, w, h, lean, 0.0, 0.0, frame, m, back=back)
    if not back:
        _ooze_pipe(draw, pipe_at[0], pipe_at[1], m)

    def P(u, v):
        return at([(u * w + lean * 6.0 * (-v / 34.0) ** 2, v * h)])[0]

    tilt = g.k(-10.0 * m, -6.0 * m, -18.0 * m, ready=-4.0 * m, strike=-16.0 * m, walk=-10.0 * m + step * 6.0)
    vx, vy = P(-m * 2.4, -35.6)
    hop = g.k(0.0, 0.0, -1.6, ready=-0.6, strike=-1.8)
    if back:
        # from behind, the light of its eyes seen through the jelly (it is all jelly), and the valve on its crown
        for s in (-1, 1):
            ex, ey = P(s * 7.2, -24.6)
            glow(draw, ex, ey, 6.4, OOZE_GLOW, 0.7 if not (g.ready or g.strike) else 0.95)
            Poly(oval(ex, ey, 2.8, 3.0)).draw(draw, fill=mix(OOZE_EYE, OOZE_CORE, 0.25))
        _ooze_valve(draw, vx, vy + hop, tilt)
        return
    _ooze_valve(draw, vx, vy + hop, tilt)
    _ooze_face(draw, P, g)
    if g.idle and g.t == 2:
        # the bubble it burps out of its maw
        bx, by = P(m * 12.4, -17.0)
        mass(draw, Poly(oval(bx, by, 2.6, 2.6)), OOZE_LIT, sh=None, hi=None, lw=0.7, line_col=OOZE_RIM)
        Ell(bx - 1.0, by - 1.0, 0.8, 0.8).draw(draw, fill=(255, 255, 255))
    if g.strike:
        mx, my = P(0.0, -13.6)
        snap(draw, mx, my + 2.0, 90.0, r=2.8, col=(236, 255, 200), rim=OOZE_INK)
        for (u, v, k) in ((-13.6, -27.0, 1.0), (14.0, -25.0, 0.9), (-17.6, -17.0, 0.8), (17.0, -15.4, 0.8)):
            (x, y) = P(u, v)
            _ooze_drop(draw, x, y, k)


def _ooze_side(draw, g, cx, base, d, frame):
    step = g.step
    w = g.k(1.0, 1.02, 0.96, ready=0.88, strike=1.02, walk=(0.9 if g.passing else (1.0 if frame == 1 else 0.98)))
    h = g.k(1.0, 0.98, 1.06, ready=1.12, strike=0.88, walk=(1.08 if g.passing else (0.92 if frame == 1 else 1.0)))
    lean = g.k(0.5, 0.5, 0.2, ready=-1.4, strike=1.3, walk=(1.4 if frame == 1 else (0.3 if g.passing else 0.8)))
    surge = g.k(0.0, ready=-0.4, strike=0.6, walk=(1.0 if frame == 1 else (0.0 if g.passing else 0.3)))
    at = frame_at(cx - d * 1.0, base, 0.0, d)
    pipe_at, = at([(-14.6 * w, -14.0 * h)])
    _ooze_pipe(draw, pipe_at[0], pipe_at[1], -d)
    _ooze_body(draw, g, at, w, h, lean, surge, 0.6, frame, 1.0)

    def P(u, v):
        t = -v / 34.6
        return at([(u * w + lean * t * t * 8.0, v * h)])[0]

    tilt = g.k(-12.0, -8.0, -20.0, ready=-4.0, strike=-18.0, walk=-12.0 + step * 6.0) * d
    vx, vy = P(-3.0, -35.4)
    hop = g.k(0.0, 0.0, -1.6, ready=-0.6, strike=-1.8)
    _ooze_valve(draw, vx, vy + hop, tilt)
    _ooze_face(draw, lambda u, v: P(u * 0.9 + 4.6, v), g, turn=0.6)
    if g.idle and g.t == 2:
        bx, by = P(16.0, -20.0)
        mass(draw, Poly(oval(bx, by, 2.8, 2.8)), OOZE_LIT, sh=None, hi=None, lw=0.7, line_col=OOZE_RIM)
        Ell(bx - 1.0, by - 1.0, 0.8, 0.8).draw(draw, fill=(255, 255, 255))
    if g.strike:
        mx, my = P(15.6, -12.6)
        snap(draw, mx, my, 0.0 if d > 0 else 180.0, r=2.8, col=(236, 255, 200), rim=OOZE_INK)
        for (u, v, k) in ((15.4, -24.0, 0.9), (16.4, -10.0, 0.8), (8.0, -31.0, 0.8)):
            (x, y) = P(u, v)
            _ooze_drop(draw, x, y, k)


def draw_mob_ooze(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _ooze_side(draw, g, cx, base, d, g.frame)
    else:
        _ooze_front(draw, g, cx, base, back, g.frame)


# ===================================================================
# CRUSHER -- the docks' mob: a scrap press in hazard yellow on two piston legs, its press plate for a jaw, a grin of
# steel teeth, a visor of red light glaring under a steel brow, two exhaust stacks, a gull riding on its lid
# ===================================================================

# Slow and heavy, two to a camp: built to flatten scrap on the docks, and it has stopped asking what is scrap. Drawn as
# a chibi of a machine (2026-12-10, `mob_kit`): its box is its head and fills the frame, a size up from the old one on
# its stilts; its face is a visor slot cut in two by a steel brow drawn down in a V, the red light in it split into two
# slanted eyes, and under it the press: a row of steel teeth along the box's foot and the plate's own row coming up to
# meet them, hazard-striped, hung on two chrome rams, so shut it is a grin and open a maw. Two exhaust stacks stand up
# off its back like horns, puffing, and a herring gull rides on its lid (the docks' own bird, white and a size up, which
# reads from a screen away on the asphalt). Yellow is the bright thing on the docks' grey and black. Not the Colony's
# Drill Bot (a drill and a claw, on treads, a beacon) nor the Mech Pilot's mech (a cockpit, guns). It stomps a leg at a
# time; idles with its lights (the visor scanning along its slot, the stacks puffing) and gnashes; heaves itself up on
# its pistons with its jaw dropped wide and its visor white-hot for "ready", and slams down shut (dust, a flash at its
# teeth) for the strike, the gull flung off its lid.
CR = (248, 198, 42)
CR_LT = (255, 234, 132)
CR_SH = (212, 148, 28)
CR_BLACK = (42, 40, 52)
CR_STEEL = (132, 140, 160)
CR_STEEL_DK = (82, 88, 110)
CR_STEEL_LT = (202, 210, 228)
CR_CHROME = (220, 228, 242)
CR_EYE = (255, 54, 40)
CR_EYE_HOT = (255, 226, 176)
CR_MAW = (58, 24, 34)
CR_SMOKE = (204, 202, 214)
CR_RUST = (194, 102, 58)
CR_INK = mix(ink(CR), CR_BLACK, 0.62)
CR_STEEL_INK = mix(ink(CR_STEEL), CR_BLACK, 0.55)
CR_DUST = (176, 170, 160)
GULL = (250, 250, 246)
GULL_SH = (196, 206, 220)
GULL_WING = (150, 164, 184)
GULL_TIP = (44, 44, 54)
GULL_BEAK = (255, 206, 54)
GULL_SPOT = (226, 52, 44)
GULL_LEG = (236, 150, 120)
GULL_INK = (96, 108, 132)
_CR_BOT, _CR_H, _CR_J = 10.0, 31.0, 10.6    # the plate's underside over the ground, the box's height, the jaw's depth


def _cr_stripes(at, u0, u1, v0, v1, step=4.4, w=2.1, slant=1.0):
    """Patches: hazard stripes slanting across a band (local points through `at`), black on the yellow."""
    out, u = [], u0 - (v1 - v0) - step
    while u < u1 + step:
        out.append((Poly(at([(u, v1), (u + w, v1), (u + w + slant * (v1 - v0), v0), (u + slant * (v1 - v0), v0)])), CR_BLACK, CR_BLACK))
        u += step
    return out


def _cr_smoke(draw, x, y, n, drift=0.0, big=1.0):
    """Puffs off a stack's mouth at (x, y): `n` of them rising, blown `drift` aside."""
    puffs = ((0.4, -2.0, 2.3), (-1.8, -3.6, 1.9), (1.6, -5.0, 1.6))[:n]
    if not puffs:
        return
    blob(draw, [Ell(x + u * big + drift * -v * 0.45, y + v * big, r * big, r * big * 0.9) for (u, v, r) in puffs], CR_SMOKE, sh=(0.8, 0.9),
         line_color=shade(CR_SMOKE, 2.6), lw=0.8)


def _cr_stack(draw, x0, y0, x1, y1, n, drift=0.0, far=False):
    """An exhaust stack from its foot (x0, y0) up to its mouth (x1, y1): a dark pipe, a yellow band, a flared cap, smoke."""
    col = shade(CR_STEEL_DK, 0.6) if far else CR_STEEL_DK
    _cr_smoke(draw, x1, y1 - 1.6, n, drift)
    mass(draw, Limb([(x0, y0), (x1, y1)], [2.3, 2.1], cap=False), col, sh=(1.0, 0.0), hi=(0.6, 0.0), lw=1.0, line_col=CR_STEEL_INK,
         hi_tone=CR_STEEL)
    ang = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(ang), math.cos(ang)
    tx, ty = math.cos(ang), math.sin(ang)
    cap = [(x1 + nx * 3.2 - tx * 0.6, y1 + ny * 3.2 - ty * 0.6), (x1 - nx * 3.2 - tx * 0.6, y1 - ny * 3.2 - ty * 0.6),
           (x1 - nx * 2.4 - tx * 2.6, y1 - ny * 2.4 - ty * 2.6), (x1 + nx * 2.4 - tx * 2.6, y1 + ny * 2.4 - ty * 2.6)]
    mass(draw, Poly(cap), CR_STEEL if not far else shade(CR_STEEL, 0.6), sh=(0.6, 0.6), hi=None, lw=0.9, line_col=CR_STEEL_INK)
    bx, by = x0 + (x1 - x0) * 0.42, y0 + (y1 - y0) * 0.42
    band = [(bx + nx * 2.5, by + ny * 2.5), (bx - nx * 2.5, by - ny * 2.5), (bx - nx * 2.5 + tx * 1.6, by - ny * 2.5 + ty * 1.6),
            (bx + nx * 2.5 + tx * 1.6, by + ny * 2.5 + ty * 1.6)]
    Poly(band).draw(draw, fill=shade(CR, 0.6) if far else CR)


def _cr_leg(draw, hx, hy, fx, fy, d, far=False):
    """A piston leg from its hip (hx, hy) under the box to its foot's sole (fx, fy): a yellow housing banded black, a
    chrome ram, a heavy round steel pad of a foot (a toe cap toward the way it faces in profile, `d`)."""
    dim = 0.55 if far else 0.0
    yel, steel, chrome = shade(CR, dim), shade(CR_STEEL, dim), shade(CR_CHROME, dim * 1.4)
    kx, ky = hx + (fx - hx) * 0.45, hy + 6.6
    mass(draw, Limb([(kx, ky - 1.0), (fx, fy - 3.8)], [2.9, 2.7], cap=False), chrome, sh=(1.0, 0.0), hi=None, lw=0.9, line_col=CR_STEEL_INK,
         tone=shade(chrome, 1.6))
    if not far:
        stroke(draw, [(kx - 1.1, ky), (fx - 1.1, fy - 4.6)], 0.7, (255, 255, 255))
    mass(draw, Limb([(hx, hy - 1.0), (kx, ky)], [4.4, 4.0], cap=True, cap0=True), yel, sh=(1.3, 0.6), hi=(0.8, 0.0), lw=1.0, line_col=CR_INK,
         tone=shade(CR_SH, dim), patches=[(Poly([(kx - 4.6, ky - 3.0), (kx + 4.6, ky - 3.0), (kx + 4.6, ky - 1.6), (kx - 4.6, ky - 1.6)]), CR_BLACK)])
    w = 6.0 if not d else 5.6
    pad = Poly(spline([(fx - w + d * 0.6, fy), (fx - w - 0.4 + d * 0.6, fy - 3.0), (fx + d * 0.6, fy - 5.2), (fx + w + 0.4 + d * 2.0, fy - 3.0),
                       (fx + w + d * 2.0, fy)], n=4))
    toe = Poly([(fx + (d * 2.4 if d else -7.0), fy - 2.0), (fx + (d * 9.0 if d else 7.0), fy - 2.0), (fx + (d * 9.0 if d else 7.0), fy + 0.4),
                (fx + (d * 2.4 if d else -7.0), fy + 0.4)])
    mass(draw, pad, steel, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.0, line_col=CR_STEEL_INK, hi_tone=shade(CR_STEEL_LT, dim),
         patches=[(toe, CR_STEEL_DK if not far else shade(CR_STEEL_DK, dim))])


def _gull(draw, x, y, d, g, k=1.35):
    """The gull on its lid, standing at (x, y) facing `d` (0: three-quarters toward us). It looks about and squawks at
    idle's peak, throws its wings up in alarm when the press heaves itself up, and is flung up off the lid, wings wide,
    at the slam."""
    face = d or 1
    hop = g.k(0.0, 0.0, 0.0, ready=0.0, strike=-1.6, walk=(-0.8 if g.passing else 0.0))
    y += hop * k
    wing = g.k(0.0, 0.0, 0.0, ready=0.8, strike=1.2)
    look = g.k(0.0, -1.0, 0.6, ready=0.0, strike=0.0)
    gape = g.k(0.0, 0.0, 1.0, ready=0.8, strike=1.0)

    def P(u, v):
        return (x + face * u * k, y + v * k)

    # its legs (tucked when flung)
    if not g.strike:
        for s in (-0.8, 0.8):
            stroke(draw, [P(s, -2.6), P(s + 0.3, 0.0)], 0.7 * k, GULL_LEG)
    # the far wing, raised behind it
    if wing > 0.1:
        tip = P(-4.4 - wing * 2.8, -8.0 - wing * 1.6)
        mass(draw, Poly([P(-0.8, -6.0), P(-3.8, -6.6 - wing * 2.4), tip, P(-1.0, -8.0)]), shade(GULL_WING, 0.5), sh=None, hi=None, lw=0.8,
             line_col=GULL_INK)
    body = Poly(oval(*P(-0.4, -4.6), 4.0 * k, 2.7 * k, -8.0 * face))
    tail = Poly([P(-3.4, -5.6), P(-6.6, -6.4 - wing), P(-6.2, -4.6), P(-3.2, -3.6)])
    head_c = P(2.8 + look * 0.3, -7.6)
    head = Poly(oval(head_c[0], head_c[1], 2.3 * k, 2.1 * k))
    mass(draw, [body, tail, head], GULL, sh=(0.9, 0.9), hi=None, lw=0.8, line_col=GULL_INK, tone=GULL_SH,
         patches=[(Poly([P(-3.6, -6.4), P(-6.4, -6.4 - wing), P(-5.8, -5.6)]), GULL_TIP)])
    # the near wing: folded along its back, or flung up
    if wing > 0.1:
        tip = P(-3.4 - wing * 2.6, -8.8 - wing * 1.6)
        wpts = [P(0.6, -5.6), P(-2.6, -6.2 - wing * 2.0), tip, P(-0.2, -7.4)]
    else:
        wpts = [P(1.4, -6.0), P(-1.0, -6.4), P(-4.8, -5.2), P(-2.2, -3.8), P(0.8, -4.2)]
    mass(draw, Poly(wpts), GULL_WING, sh=(0.5, 0.5), hi=None, lw=0.8, line_col=GULL_INK,
         patches=[(Poly([wpts[2], P(-3.2 - wing, -5.4 - wing * 3.2), P(-3.6 - wing * 0.6, -4.6 - wing * 3.0)] if wing <= 0.1 else
                        [tip, P(-2.6 - wing * 1.8, -8.2 - wing * 1.2), P(-2.0 - wing * 1.8, -7.6 - wing * 1.0)]), GULL_TIP)])
    # its beak (opening to squawk) and its eye
    hx, hy = head_c
    up = gape * 0.9
    bx0 = hx + face * 1.6 * k
    Poly([(bx0, hy - 0.5 * k), (bx0 + face * 3.0 * k, hy - 0.1 * k - up * 0.4 * k), (bx0 + face * 2.4 * k, hy + 0.5 * k - up * 0.2 * k),
          (bx0, hy + 0.3 * k)]).draw(draw, fill=GULL_BEAK)
    Poly([(bx0, hy + 0.5 * k), (bx0 + face * 2.4 * k, hy + 0.9 * k + up * 0.6 * k), (bx0, hy + 1.1 * k + up * 0.4 * k)]).draw(draw, fill=shade(GULL_BEAK, 0.8))
    Ell(bx0 + face * 1.8 * k, hy + 0.7 * k + up * 0.3 * k, 0.45 * k, 0.45 * k).draw(draw, fill=GULL_SPOT)
    bead(draw, hx + face * 0.5 * k, hy - 0.5 * k, 0.62 * k, col=(36, 30, 36), ring=(255, 214, 80), glint=(255, 255, 255))


def _cr_tooth(draw, at, u, v, w, h, down, lean=0.0):
    """A steel tooth from its root at local (u, v), `w` wide, `h` long, pointing down (the box's) or up (the plate's),
    its tip leaning `lean` along u (a tusk's out)."""
    t = h if down else -h
    pts = at([(u - w / 2, v), (u + w / 2, v), (u + w * 0.3 + lean, v + t), (u - w * 0.3 + lean, v + t)])
    mass(draw, Poly(pts), CR_CHROME, sh=(0.7, 0.7) if down else (0.7, 0.0), hi=None, lw=0.8, line_col=CR_STEEL_INK, tone=CR_STEEL)


def _cr_eyes(draw, at, H, spans, look, hot):
    """The red light in the visor's slot, split by the brow's point into two slanted eyes: `spans` the two (inner u,
    outer u, its height) in the slot, their hot cores sliding along with `look`."""
    for (ui, uo, k) in spans:
        s = 1.0 if uo > ui else -1.0
        if hot:
            glow(draw, *at([((ui + uo) / 2, -H + 13.0)])[0], 6.6 * k, CR_EYE, 0.85)
        lens = Poly(at([(ui, -H + 13.8), (uo, -H + 9.0 + (1 - k) * 2.0), (uo + s * 0.2, -H + 15.9), (ui + s * 0.2, -H + 15.9)]))
        cel(draw, lens, CR_EYE, sh=(0.0, 0.9), line=False)
        ex = ui + (uo - ui) * 0.55 + look * 2.0 * k
        core = (1.0 + (0.6 if hot else 0.0)) * k
        Poly(at(oval(ex, -H + 13.5 - abs(ex - ui) * 0.12, 2.6 * core, 1.3 * core, -s * 18.0))).draw(draw, fill=CR_EYE_HOT)


def _crusher_front(draw, g, cx, base, back, frame):
    step = g.step
    m = -1.0 if back else 1.0
    rise = g.k(0.0, 0.0, -0.6, ready=-2.0, strike=2.6, walk=(-1.4 if g.passing else 0.6))
    sway = g.k(0.0, walk=step * 1.6)
    rock = g.k(0.0, walk=step * 2.4)
    gape = g.k(0.0, 0.0, 0.34, ready=1.0, strike=0.0, walk=0.0)
    look = g.k(0.0, -1.0, 1.0, ready=0.0, strike=0.0, walk=step * 0.6)
    hot = g.ready or g.strike
    H, J = _CR_H, _CR_J
    hx = cx + sway
    at = frame_at(hx, base - _CR_BOT + rise, rock, 1)
    drop = gape * 6.6
    # the legs: one lifted and swung out as it stomps, the other planted
    for s in (-1, 1):
        lift = 3.0 if step * s > 0 else 0.0
        (hpx, hpy), = at([(s * 9.4, -J + 3.0)])
        fx = cx + s * (10.4 + (0.8 if lift else 0.0))
        _cr_leg(draw, hpx, hpy, fx, base - lift, 0)
    nsmoke = int(g.k(1, 2, 3, ready=2, strike=3, walk=1 + frame % 2))
    # the stacks behind its lid, leaning out like horns (from behind they stand before it)
    stacks = [((-10.6, -H + 1.0), (-13.8, -H - 6.2)), ((10.6, -H + 1.0), (13.8, -H - 6.2))]
    if not back:
        for (a, b) in stacks:
            _cr_stack(draw, *at([a])[0], *at([b])[0], nsmoke if a[0] * m > 0 else max(0, nsmoke - 1), -0.4 if a[0] < 0 else 0.4)
    # the box: its lid lit, a dent, rust, rivets, the dark gum its teeth hang from; the visor slot (or its back: a grille,
    # a plate askew)
    hull = Poly(at(spline([(-15.6, -H), (0.0, -H - 1.2), (15.6, -H), (18.4, -H + 3.2), (18.6, -J + 1.0), (17.0, -J + 2.6), (-17.0, -J + 2.6),
                           (-18.6, -J + 1.0), (-18.4, -H + 3.2)], n=4)))
    lid = Poly(at([(-20.0, -H - 3.0), (20.0, -H - 3.0), (20.0, -H + 3.2), (-20.0, -H + 3.2)]))
    gum = Poly(at([(-20.0, -J - 3.4), (20.0, -J - 3.4), (20.0, -J + 3.0), (-20.0, -J + 3.0)]))
    rust = Poly(at([(-m * 18.6, -H + 14.6), (-m * 13.6, -H + 13.8), (-m * 12.0, -H + 17.4), (-m * 14.6, -J - 4.4), (-m * 18.6, -J - 4.4)]))
    dent = Poly(at([(m * 7.6, -H - 0.6), (m * 13.4, -H - 0.2), (m * 11.8, -H + 4.4), (m * 9.8, -H + 5.2), (m * 8.0, -H + 3.4)]))
    pats = [(lid, CR_LT, CR), (rust, CR_RUST), (dent, CR_SH), (gum, CR_MAW, CR_MAW) if not back else (gum, CR_STEEL_DK, CR_BLACK)]
    if back:
        gx = -m * 6.0
        grille = Poly(at(RRect(gx - 8.0, -H + 7.0, gx + 8.0, -H + 16.0, 1.4).pts))
        plate2 = Poly(at(xform(RRect(-4.4, -3.6, 4.4, 3.6, 0.8).pts, m * 10.4, -H + 15.0, -9.0)))
        pats += [(grille, CR_BLACK, CR_BLACK), (plate2, CR_STEEL, CR_STEEL_DK)]
    mass(draw, hull, CR, tone=CR_SH, line_col=CR_INK, patches=pats, sh=(2.2, 1.6), hi=(1.2, 1.0))
    for (u, v) in ((-16.4, -H + 5.2), (16.4, -H + 5.2), (-16.4, -J - 5.8), (16.4, -J - 5.8)):
        Ell(*at([(u, v)])[0], 0.85, 0.85).draw(draw, fill=CR_SH)
        Ell(*at([(u - 0.25, v - 0.25)])[0], 0.4, 0.4).draw(draw, fill=CR_LT)
    # the dark maw and the grinding rollers in it when the plate drops, the rams that drive it
    if drop > 0.4:
        mass(draw, Poly(at(RRect(-16.0, -J + 2.0, 16.0, -J + 3.4 + drop, 1.0).pts)), CR_MAW, sh=None, hi=None, lw=0.9, line_col=CR_INK)
        for u in (-8.4, 0.0, 8.4):
            (rx, ry), = at([(u, -J + 3.4 + drop * 0.4)])
            mass(draw, Poly(oval(rx, ry, 3.4, 1.2 + drop * 0.22)), shade(CR_STEEL_DK, 0.7), sh=None, hi=None, lw=0.7, line_col=CR_STEEL_INK)
            Ell(rx, ry, 1.4, 0.4 + drop * 0.1).draw(draw, fill=(255, 128, 64))
    for u in (-14.2, 14.2):
        mass(draw, Limb(at([(u, -J + 1.0), (u, -J + 4.0 + drop)]), [1.6, 1.6], cap=False), CR_CHROME, sh=(0.6, 0.0), hi=None, lw=0.8,
             line_col=CR_STEEL_INK, tone=CR_STEEL)
    # the plate: its jaw, wider than the box (an underbite), hazard-striped under a dark lip
    py0, py1 = -J + 2.6 + drop, 0.8 + drop
    plate = Poly(at(spline([(-20.4, py0), (0.0, py0 - 0.4), (20.4, py0), (21.0, py0 + 2.0), (19.8, py1), (0.0, py1 + 0.6), (-19.8, py1),
                            (-21.0, py0 + 2.0)], n=4)))
    lip = Poly(at([(-22.0, py0 - 2.0), (22.0, py0 - 2.0), (22.0, py0 + 2.8), (-22.0, py0 + 2.8)]))
    mass(draw, plate, CR, tone=CR_SH, line_col=CR_INK, sh=(1.4, 1.4), hi=(0.8, 0.8),
         patches=_cr_stripes(at, -20.0, 20.0, py0 + 2.8, py1 + 1.0, 5.0, 2.5, m) + [(lip, CR_STEEL_DK, CR_BLACK)])
    if back:
        gx = -m * 6.0
        for v in (8.8, 11.4, 14.0):
            stroke(draw, at([(gx - 6.4, -H + v), (gx + 6.4, -H + v)]), 1.1, CR_STEEL)
        for (a, b) in stacks:
            _cr_stack(draw, *at([a])[0], *at([b])[0], nsmoke if a[0] * m < 0 else max(0, nsmoke - 1), -0.4 if a[0] < 0 else 0.4)
        _gull(draw, *at([(-m * 3.4, -H - 0.6)])[0], 0, g)
        if g.strike:
            dust(draw, cx - 13.4, base - 0.4, k=0.8, col=CR_DUST)
            dust(draw, cx + 13.4, base - 0.4, k=0.8, col=CR_DUST)
        return
    # the teeth: the box's hanging over the plate's lip, the plate's up over the gum between them, a tusk at each corner
    for u in (-12.6, -4.2, 4.2, 12.6):
        _cr_tooth(draw, at, u, -J + 2.4, 4.8, 4.0, down=True)
    for u in (-8.4, 0.0, 8.4):
        _cr_tooth(draw, at, u, py0 + 0.4, 5.0, 4.4, down=False)
    for s in (-1, 1):
        _cr_tooth(draw, at, s * 18.0, py0 + 0.6, 4.0, 6.4, down=False, lean=s * 1.2)
    # its face: the visor's slot, the red light in it split by the brow's point into two slanted eyes, looking along it
    slot = Poly(at(RRect(-15.4, -H + 7.6, 15.4, -H + 17.2, 2.6).pts))
    mass(draw, slot, CR_BLACK, sh=None, hi=None, lw=1.0, line_col=CR_INK)
    _cr_eyes(draw, at, H, ((1.8, 13.4, 1.0), (-1.8, -13.4, 1.0)), look, hot)
    brow_ = g.k(0.0, 0.0, 0.5, ready=1.6, strike=1.2)
    bump = [(-18.6, -H + 4.6), (0.0, -H + 10.6 + brow_), (18.6, -H + 4.6), (18.6, -H + 8.2), (0.0, -H + 14.8 + brow_), (-18.6, -H + 8.2)]
    mass(draw, Poly(at(bump)), CR_STEEL, sh=(0.0, 1.0), hi=(0.0, 0.8), lw=1.0, line_col=CR_STEEL_INK, tone=CR_STEEL_DK, hi_tone=CR_STEEL_LT)
    _gull(draw, *at([(m * 5.0, -H - 0.6)])[0], 0, g)
    if g.strike:
        (tx, ty), = at([(0.0, -J + 2.4)])
        burst(draw, tx, ty, 4.4, (255, 244, 200), points=7, rot=-14.0, rim=CR_INK, fat=1.3)
        dust(draw, cx - 13.4, base - 0.4, k=0.8, col=CR_DUST)
        dust(draw, cx + 13.4, base - 0.4, k=0.8, col=CR_DUST)


def _crusher_side(draw, g, cx, base, d, frame):
    """In profile the box is turned three-quarters toward the way it goes: its face (the visor's two eyes, the grin) on
    the front face, a side face a tone darker behind it, the stacks off its back."""
    step = g.step
    rise = g.k(0.0, 0.0, -0.6, ready=-2.0, strike=2.4, walk=(-1.4 if g.passing else 0.6))
    lean = g.k(0.0, 0.0, -1.0, ready=-7.0, strike=8.0, walk=step * 2.2)
    gape = g.k(0.0, 0.0, 0.3, ready=1.0, strike=0.0, walk=0.0)
    look = g.k(0.0, -1.0, 1.0, ready=0.6, strike=0.6)
    hot = g.ready or g.strike
    H, J = _CR_H, _CR_J
    E = -2.4                      # the edge between its side face and its front face
    bx = cx - d * 1.6
    at = frame_at(bx, base - _CR_BOT + rise, d * lean, d)
    nsmoke = int(g.k(1, 2, 3, ready=2, strike=3, walk=1 + frame % 2))

    def leg(near):
        sw = step * (1.0 if near else -1.0)
        lift = 3.0 if sw > 0 else 0.0
        hu = 4.6 if near else -5.4
        (hpx, hpy), = at([(hu, -J + 3.0)])
        fx = bx + d * (hu + sw * 4.2 - 0.4)
        _cr_leg(draw, hpx, hpy, fx, base - lift - (0.0 if near else 0.8), d, far=not near)

    leg(False)
    _cr_stack(draw, *at([(-9.0, -H + 1.0)])[0], *at([(-12.2, -H - 6.0)])[0], max(0, nsmoke - 1), -d * 0.4, far=True)
    leg(True)
    # the plate on its hinge at the back of the box: it drops open at its front
    a = gape * 20.0
    hinge = (-12.0, -J + 3.6)

    def jaw(pts):
        return at(_turn(pts, hinge[0], hinge[1], a))

    if gape > 0.05:
        mass(draw, Poly(at([(-10.0, -J + 1.6), (15.4, -J + 1.6)]) + jaw([(15.4, -J + 3.4), (-10.0, -J + 3.4)])), CR_MAW, sh=None, hi=None, lw=0.9,
             line_col=CR_INK)
        for u in (3.0, 10.0):
            (rx, ry), = at([(u, -J + 3.4 + gape * 3.2)])
            Ell(rx, ry, 2.6, 1.2 + gape).draw(draw, fill=shade(CR_STEEL_DK, 0.7))
            Ell(rx, ry, 1.0, 0.5 + gape * 0.5).draw(draw, fill=(255, 128, 64))
    mass(draw, Limb(at([(13.4, -J + 1.0)]) + jaw([(13.4, -J + 4.2)]), [1.5, 1.5], cap=False), CR_CHROME, sh=(0.6, 0.0), hi=None, lw=0.8,
         line_col=CR_STEEL_INK, tone=CR_STEEL)
    # the box: a side face a tone darker, a rust patch and rivets on it; the lid lit, a dent, the dark gum along its foot
    hull = Poly(at(spline([(-13.6, -H + 1.0), (-9.6, -H - 0.8), (6.0, -H - 1.4), (13.0, -H + 0.0), (15.8, -H + 3.4), (16.0, -J + 1.0),
                           (14.4, -J + 2.6), (-12.4, -J + 2.6), (-14.2, -J + 1.0), (-14.2, -H + 5.0)], n=4)))
    lid = Poly(at([(-16.0, -H - 3.0), (18.0, -H - 3.0), (18.0, -H + 3.2), (-16.0, -H + 3.2)]))
    side = Poly(at([(-16.0, -H - 3.0), (E, -H - 3.0), (E, -J + 4.0), (-16.0, -J + 4.0)]))
    gum = Poly(at([(-16.0, -J - 3.4), (18.0, -J - 3.4), (18.0, -J + 3.4), (-16.0, -J + 3.4)]))
    rust = Poly(at([(-14.2, -H + 12.6), (-9.6, -H + 12.0), (-8.0, -H + 15.8), (-10.4, -J - 4.4), (-14.2, -J - 4.4)]))
    dent = Poly(at([(3.6, -H - 0.8), (9.4, -H - 0.8), (8.0, -H + 4.4), (6.0, -H + 5.2), (4.2, -H + 3.6)]))
    slot = Poly(at(RRect(-0.8, -H + 7.6, 15.2, -H + 17.2, 2.6).pts))
    mass(draw, hull, CR, tone=CR_SH, line_col=CR_INK, sh=(2.0, 1.4), hi=(1.2, 1.0),
         patches=[(lid, CR_LT, CR), (side, mix(CR, CR_SH, 0.6), CR_SH), (rust, CR_RUST), (dent, CR_SH), (gum, CR_MAW, CR_MAW),
                  (slot, CR_BLACK, CR_BLACK)])
    stroke(draw, at([(E, -H + 2.6), (E, -J - 3.4)]), 0.8, CR_INK)
    for (u, v) in ((-11.8, -H + 5.4), (-11.8, -J - 5.8), (-5.0, -J - 5.8), (-5.0, -H + 5.4)):
        Ell(*at([(u, v)])[0], 0.85, 0.85).draw(draw, fill=CR_SH)
        Ell(*at([(u - 0.25, v - 0.25)])[0], 0.4, 0.4).draw(draw, fill=CR_LT)
    # the plate: hazard-striped, jutting past the box's front (an underbite), its dark lip, a side face of its own
    plate = Poly(jaw([(-13.6, -J + 2.6), (17.0, -J + 2.6), (18.6, -J + 4.6), (18.0, 0.8), (-12.6, 0.8), (-14.2, -1.6)]))
    lip = Poly(jaw([(-15.0, -J + 0.6), (20.0, -J + 0.6), (20.0, -J + 5.4), (-15.0, -J + 5.4)]))
    pside = Poly(jaw([(-15.0, -J + 5.4), (E - 0.6, -J + 5.4), (E - 0.6, 2.0), (-15.0, 2.0)]))
    mass(draw, plate, CR, tone=CR_SH, line_col=CR_INK, sh=(1.2, 1.4), hi=(0.8, 0.8),
         patches=[(pside, mix(CR, CR_SH, 0.6), CR_SH)]
         + [(Poly(jaw([(u, 0.6), (u + 2.4, 0.6), (u + 2.4 + 3.8, -J + 5.4), (u + 3.8, -J + 5.4)])), CR_BLACK, CR_BLACK)
            for u in (-17.0, -12.4, -7.8, -3.2, 1.4, 6.0, 10.6, 15.2)] + [(lip, CR_STEEL_DK, CR_BLACK)])
    stroke(draw, jaw([(E - 0.6, -J + 5.4), (E - 0.6, 0.6)]), 0.8, CR_INK)
    # the teeth: the box's over the plate's lip, the plate's up over the gum, a tusk at each of its front corners
    for u in (0.6, 6.8, 13.0):
        _cr_tooth(draw, at, u, -J + 2.4, 4.2, 4.0, down=True)
    for u in (3.7, 9.9):
        (rx, ry), = jaw([(u, -J + 3.0)])
        _cr_tooth(draw, lambda pts: jaw(pts), u, -J + 3.0, 4.6, 4.4, down=False)
    _cr_tooth(draw, lambda pts: jaw(pts), -1.0, -J + 3.2, 3.6, 6.0, down=False, lean=-0.8)
    _cr_tooth(draw, lambda pts: jaw(pts), 16.8, -J + 3.2, 3.6, 6.0, down=False, lean=1.0)
    # its face on the front face: the visor's two eyes (the far one turned away a little), the brow over them in a V
    _cr_eyes(draw, at, H, ((6.0, 0.2, 1.0), (8.4, 14.2, 0.88)), look, hot)
    brow_ = g.k(0.0, 0.0, 0.5, ready=1.6, strike=1.2)
    bump = [(-2.6, -H + 4.6), (7.2, -H + 10.6 + brow_), (17.0, -H + 4.8), (17.0, -H + 8.2), (7.2, -H + 14.8 + brow_), (-2.6, -H + 8.2)]
    mass(draw, Poly(at(bump)), CR_STEEL, sh=(0.0, 1.0), hi=(0.0, 0.8), lw=1.0, line_col=CR_STEEL_INK, tone=CR_STEEL_DK, hi_tone=CR_STEEL_LT)
    # the near stack, and the gull on the lid's front
    _cr_stack(draw, *at([(-6.2, -H + 1.0)])[0], *at([(-9.4, -H - 6.4)])[0], nsmoke, -d * 0.4)
    _gull(draw, *at([(5.4, -H - 0.8)])[0], d, g)
    if g.strike:
        (tx, ty), = at([(8.0, -J + 2.6)])
        burst(draw, tx, ty, 4.2, (255, 244, 200), points=7, rot=-14.0, rim=CR_INK, fat=1.3)
        dust(draw, bx + d * 10.0, base - 0.4, k=0.8, col=CR_DUST)
        dust(draw, bx - d * 9.0, base - 0.4, k=0.7, col=CR_DUST)


def draw_mob_crusher(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _crusher_side(draw, g, cx, base, d, g.frame)
    else:
        _crusher_front(draw, g, cx, base, back, g.frame)


MOB_METROPOLIS_DRAW_FUNCTIONS = {
    "mob_bitmite": draw_mob_bitmite,
    "mob_adbot": draw_mob_adbot,
    "mob_mowbot": draw_mob_mowbot,
    "mob_ooze": draw_mob_ooze,
    "mob_crusher": draw_mob_crusher,
}


def main():
    for name, draw_func in MOB_METROPOLIS_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_METROPOLIS_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
