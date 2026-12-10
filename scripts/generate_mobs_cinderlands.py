#!/usr/bin/env python3
"""The mobs of the Cinderlands' sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by eight poses, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, the Magma Brute's neighbours (generate_mobs_south.py), each made to hold on the
volcano's scorched rock and grey ash: a dull mid-dark ground on which hot colours and pale things
stand, and on which a dark thing needs something glowing in it and a lit rim. Each lays its poses
out itself (`mob_kit`: SPRITES.md, *A mob's own poses*), its head a size up (2026-12-10):

- the Salamander, of the lava fields, quick and light: a fire salamander, low and long, glossy
  black with big orange-yellow blotches and an orange underside, a broad flat head with two
  burning yellow eyes bulging on top of it and a wide grin, splayed legs ending in round orange
  toes, its tail curled up over its rump, a crest of little flames along its spine. Seen from above
  when it comes at the camera or goes from it, as a lizard is. It flicks its tongue and puffs a lick
  of flame, rears its front up with its throat glowing, and lunges with its jaws wide on a gout;
- the Ash Hound, of the burnt forest, quick and light: a gaunt hound of charcoal with ash along its
  upper edges, a greyhound's deep chest and tucked waist on long thin legs, its ribs cracks of
  glowing ember, a long narrow head with its ears laid back and coals glowing in them, an ember of
  an eye under a scowl and a glowing maw with fangs, a mane of flames down its neck, a flame for a
  tail that trails smoke, and the iron collar of the forge it ran from, a broken chain swinging off
  it. One head, and nothing shaggy on it (the roster's Wolf, Fenrir and Cerberus are). It gallops,
  howls with smoke curling from its jaws, crouches snarling with its mane flaring, and lunges;
- the Cinder Imp, of the ash dunes, quick and light, which throws embers: a pot-bellied imp two
  thirds of a character high, crimson with a paler belly, a big head with two curling black horns
  and bat ears, yellow slit eyes burning under a scowl and a wide grin of teeth with a fang over its
  lip, little bat wings, stubby legs, a pointed tail with a flame at its tip, and an ember held up
  in its hand. It capers, tosses the ember and watches it, draws it back over its shoulder
  swelling, and flings it;
- the Glasshorn, of the glass flats, slow and heavy: a rhinoceros of volcanic glass as long as its
  tile, a big low head under one great faceted horn of violet glass and a little one behind it, a
  body of black obsidian (a purple facet and a streak of teal where the light takes it, pale along
  its edges) with magma glowing in the jagged seams across it and in its eye, a ridge of shards
  along its spine, short pillar legs. It snorts smoke, lowers its head pawing, and tosses the horn.

None has the roster's big eye (`ms_eye`): two yellow beads with a slit, an ember under a brow, two
slanted yellow slits, an ember in a socket of glass.

    python3 scripts/generate_mobs_cinderlands.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    FIRE, TOOTH, Ell, Limb, Poly, bez as _bez, blob, burst, creature_setup as _setup, flame, flame_pts, generate_character,
    glow, shade, stroke, xform,
)
from mob_kit import Gait, brow, dust, fang, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself


# What glows in all four: an ember's orange, the yellow at its heart, the red it cools to.
EMBER = (255, 150, 44)
EMBER_HOT = (255, 236, 130)
EMBER_DEEP = (214, 66, 34)


# ===================================================================
# SALAMANDER -- the lava fields' mob: a fire salamander, glossy black blotched orange-yellow, a
# broad flat head with yellow eyes on top, splayed legs with round toes, a curled tail, flames
# along its spine
# ===================================================================

# Its ground is dark rock beside lava, and it is black: so the blotches are big (two fifths of
# it), its underside and its toes are orange, its eyes the brightest thing on it, and a gloss of
# blue light runs along every upper edge. Low and long in profile, its tail curled up over its rump
# to stay inside the tile. Coming at the camera and going from it, it is seen from above, as a
# lizard has to be: dead-on it would be a head with no animal behind it. A chibi of a fire
# salamander (2026-12-10, `mob_kit`): a big broad head (`SAL_K`) with its eyes bulging on top of it
# and burning, a wide grin, and **a crest of little flames along its spine** where the old one
# had embers rising. It scuttles in diagonal pairs with its body bending, flicks its tongue and
# then puffs a lick of flame standing, rears its front up with its throat glowing, and lunges low
# with its jaws wide on a gout of fire.
SAL = (40, 36, 60)
SAL_DK = (24, 22, 38)
SAL_FAR = (30, 27, 46)
SAL_GLOSS = (132, 138, 196)
SAL_SPOT = (255, 180, 38)
SAL_UNDER = (244, 110, 38)
SAL_EYE = (255, 240, 104)
SAL_PUPIL = (46, 26, 44)
SAL_TOE = (255, 158, 48)
SAL_INK = (16, 14, 26)
SAL_MOUTH = (150, 32, 44)
SAL_TONGUE = (255, 112, 120)
SAL_K = 1.34        # the head a size up: a salamander is read by its broad head and its eyes


def _sal_mass(draw, shapes, spots=(), under=None, far=False, sh=(1.4, 1.4), lw=1.2):
    """Its glossy black skin as one mass: the blotches and the underside clipped to it and shaded in its band, the
    gloss along its upper left."""
    patches = [(s_, SAL_SPOT, shade(SAL_SPOT, 1.1)) for s_ in spots]
    if under is not None:
        patches.insert(0, (under, SAL_UNDER, shade(SAL_UNDER, 1.0)))
    mass(draw, shapes, SAL_FAR if far else SAL, sh=sh, tone=SAL_DK, hi=None if far else (1.0, 1.0), hi_tone=SAL_GLOSS, line_col=SAL_INK,
         patches=patches, lw=lw)


def _sal_leg(draw, pts, toes, far=False):
    """A splayed leg along `pts`, three round orange toes at the offsets `toes` from its foot."""
    fx, fy = pts[-1]
    for (tx, ty) in toes:
        mass(draw, Poly(oval(fx + tx, fy + ty, 1.5, 1.4)), shade(SAL_TOE, 1.4) if far else SAL_TOE, sh=None, hi=None, lw=0.7,
             line_col=SAL_INK)
    mass(draw, Limb(pts, [2.9, 2.6, 2.2]), SAL_FAR if far else SAL, sh=(0.6, 0.5), tone=SAL_DK, hi=None if far else (0.8, 0.8),
         hi_tone=SAL_GLOSS, line_col=SAL_INK, lw=1.0)


def _sal_eye(draw, x, y, k=1.0, look=0.0, shut=0.0, flare=1.0):
    """An eye bulging on top of its head: a bead of yellow, a slit in it, a halo (it is the brightest thing on it);
    `shut` closes it to a line."""
    glow(draw, x, y, 2.8 * k * flare, SAL_EYE, 0.55)
    if shut > 0.7:
        stroke(draw, [(x - 1.9 * k, y + 0.2 * k), (x, y + 0.8 * k), (x + 1.9 * k, y + 0.2 * k)], 1.0, SAL_EYE)
        return
    mass(draw, Poly(oval(x, y, 2.4 * k, 2.3 * k * (1.0 - shut * 0.5))), SAL_EYE, sh=None, hi=None, lw=0.8, line_col=SAL_INK)
    Ell(x + look * 0.7 * k, y + 0.1 * k, 0.5 * k, 1.3 * k * (1.0 - shut * 0.5)).draw(draw, fill=SAL_PUPIL)
    Ell(x - 0.9 * k, y - 0.9 * k, 0.55 * k, 0.55 * k).draw(draw, fill=(255, 255, 255))


def _sal_crest(draw, pts, sway, z=1.0):
    """The crest of little flames along its spine, a flame standing on each (x, y, size) of `pts`."""
    for i, (x, y, s) in enumerate(pts):
        flame(draw, x, y + 0.6, 3.0 * s * z, 5.2 * s * z, sway=sway * s, flip=1 if i % 2 else -1)


def _sal_gout(draw, x, y, ang, k=1.0):
    """A gout of fire from its jaws along `ang`: a tongue of flame lying along it, a flash at its root."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    pts = flame_pts(0.0, 0.0, 5.0 * k, 9.0 * k, sway=0.0, flip=1.0)
    rot = [(x + (-py) * ca - px * sa, y + (-py) * sa + px * ca) for (px, py) in pts]
    mass(draw, Poly(rot), FIRE[1], sh=None, hi=None, lw=0.9, line_col=EMBER_DEEP,
         patches=[(Poly([(x + (-py * 0.6) * ca - px * 0.6 * sa, y + (-py * 0.6) * sa + px * 0.6 * ca) for (px, py) in pts]), FIRE[2], FIRE[2])])


def _sal_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, shut=0.0, tongue=0.0, flare=1.0):
    """The head in profile about (hx, hy) (its neck), the nose toward `d`: broad and flat, an eye bulging on top of it,
    a wide grin, the jaw on a hinge (`gape` opens it on the fire in its throat), a tongue flicked out (`tongue`)."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (0.6, 1.0)
    a = math.radians(gape * 30.0)
    c, s = math.cos(a), math.sin(a)

    def turn(pts):
        return [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s, hinge[1] + (u - hinge[0]) * s + (v - hinge[1]) * c) for (u, v) in pts]

    if gape > 0.2:
        inside = Poly(at([(0.4, 0.6), (10.6, 1.2)] + turn([(10.0, 2.0), (1.0, 2.6)])))
        mass(draw, inside, SAL_MOUTH, sh=None, hi=None, lw=0.7, line_col=SAL_INK,
             patches=[(Poly(at([(1.6, 1.0), (7.6, 1.4)] + turn([(7.0, 2.0), (2.0, 2.2)]))), EMBER, EMBER)])
        (gx, gy), = at(turn([(3.6, 1.6)]))
        glow(draw, gx, gy, 3.0 * k, EMBER_HOT, 0.45)
    if tongue > 0.2:
        tip = at([(10.0 + tongue * 1.8, 2.2 + tongue * 1.4)])[0]
        root = at([(7.0, 1.8)])[0]
        stroke(draw, [root, tip], 1.5, SAL_INK)
        stroke(draw, [root, tip], 0.8, SAL_TONGUE)
    jaw = Poly(at(turn(spline([(-1.4, 1.0), (10.2, 1.6), (10.6, 2.8), (8.0, 3.8), (2.0, 4.2), (-1.8, 3.2)], n=3))))
    _sal_mass(draw, jaw, under=Poly(at(turn([(-2.0, 2.6), (11.0, 2.6), (11.0, 5.0), (-2.0, 5.0)]))), sh=(0.6, 0.8), lw=1.1)
    skull = [Poly(at(oval(3.6, -0.6, 6.8, 3.6))), Poly(at(oval(8.0, 0.0, 3.4, 2.4))), Poly(at(oval(2.6, -3.2, 2.9, 2.6)))]
    _sal_mass(draw, skull, spots=[Poly(at(oval(-0.8, -1.0, 2.0, 1.4))), Poly(at(oval(6.6, -1.8, 1.6, 1.0)))])
    if gape <= 0.2:
        # the grin: a line from the snout back along the jaw, turned up at its corner
        stroke(draw, at([(10.0, 1.2), (6.0, 1.4), (2.4, 1.2), (0.8, 0.2)]), 0.9, SAL_INK)
    (nx, ny), = at([(10.2, -0.4)])
    Ell(nx, ny, 0.55 * k, 0.45 * k).draw(draw, fill=SAL_INK)
    (ex, ey), = at([(2.8, -3.4)])
    _sal_eye(draw, ex, ey, k, look=d, shut=shut, flare=flare)
    return at


def _salamander_side(draw, g, cx, base, d):
    step = g.step
    lean = g.k(0.0, 0.0, -4.0, ready=-18.0, strike=1.0, walk=step * 3.0)
    bend = g.k(0.0, walk=step)
    bx = cx - d * (1.4 + g.k(0.0, ready=0.8, strike=-1.0))
    by = base - 7.2 - g.k(0.0, walk=0.6 if g.passing else 0.0) - g.k(0.0, ready=0.6, strike=-0.4)
    at = frame_at(bx, by, d * lean, d)
    flare = g.k(1.0, 1.1, 1.4, ready=1.5, strike=1.4)

    def leg(u, phase, near):
        k_ = 1.0 if near else -1.0
        off, up = (0.0, 0.0) if near else (2.6, 1.1)
        sw = step * phase * k_ * 3.6 if g.walking else 0.0
        if g.ready:
            sw = 1.6 if u > 0 else -1.0
        if g.strike:
            sw = 3.0 if u > 0 else -2.4
        lift = 1.6 if (g.walking and sw > 0) else (1.0 if g.passing and near == (u > 0) else 0.0)
        (x0, y0), = at([(u + off, -0.6 - up)])
        fx = x0 + d * (2.2 + sw)
        fy = base - 2.0 - up - lift
        if g.ready and u > 0:
            fy = base - 2.6 - up
        toes = [(d * 2.4, -1.0), (d * 2.8, 0.6), (d * 1.2, 1.4)]
        _sal_leg(draw, [(x0, y0), (x0 + d * (2.6 + sw * 0.4), (y0 + fy) * 0.5 - 0.6), (fx, fy)], toes, far=not near)

    leg(6.4, 1.0, False)
    leg(-7.6, -1.0, False)
    curl = g.k(0.0, 0.6, -0.8, ready=-2.0, strike=1.2, walk=step * 1.4 if not g.passing else 0.8)
    tail = spline([(-9.0, -0.6), (-14.6, 0.6 - bend * 0.4), (-19.0, -1.6), (-19.8, -6.4 - curl * 0.5), (-17.0, -10.2 - curl),
                   (-13.4, -9.8 - curl), (-12.8, -7.4 - curl)], closed=False, n=4)
    tw = [4.0 - 3.1 * i / float(len(tail) - 1) for i in range(len(tail))]
    body = [Limb(at(tail), tw), Limb(at([(-10.4, -0.6), (-4.0, -1.2 - bend * 0.3), (3.0, -1.4 + bend * 0.3), (9.4, -1.6)]), [4.2, 5.0, 5.0, 4.4], cap0=True)]
    spots = [Poly(at(oval(u, v, a, b))) for (u, v, a, b) in ((-8.0, -3.4, 2.6, 1.8), (-1.6, -3.8, 3.0, 2.0), (5.0, -3.6, 2.6, 1.8), (-4.8, 1.0, 2.3, 1.5),
                                                             (2.0, 1.2, 2.4, 1.5), (-15.0, -0.4, 2.2, 1.6), (-19.6, -5.6 - curl * 0.4, 1.7, 2.2),
                                                             (-15.4, -10.2 - curl, 2.1, 1.4))]
    under = Poly(at([(-10.0, 1.6), (9.6, 1.4), (9.6, 4.6), (-10.0, 4.6)]))
    _sal_mass(draw, body, spots=spots, under=under, sh=(1.6, 1.6))
    crest = g.k(1.0, 1.05, 1.3, ready=1.4, strike=1.2)
    _sal_crest(draw, [at([(u, -5.6)])[0] + (z,) for (u, z) in ((-6.8, 0.8), (-2.0, 1.0), (2.8, 0.9))], -d * g.k(1.0, walk=1.6, strike=2.0), crest)
    leg(6.4, 1.0, True)
    leg(-7.6, -1.0, True)
    tilt = g.k(0.0, 0.0, -12.0, ready=-6.0, strike=-4.0, walk=step * 2.0) + lean
    gape = g.k(0.0, 0.0, 0.9, ready=0.6, strike=1.0)
    (hx, hy), = at([(8.4, -1.6)])
    hat = _sal_head_side(draw, g, hx, hy, d, tilt, SAL_K, gape=gape, shut=g.k(0.0, 1.0, 0.0), tongue=g.k(0.0, 1.0, 0.0), flare=flare)
    if g.idle and g.t == 2:
        (mx, my), = hat([(10.0, 1.6)])
        flame(draw, mx + d * 1.2, my, 3.0, 5.6, sway=d * 1.6, flip=d)
    if g.strike:
        (mx, my), = hat([(9.6, 1.8)])
        _sal_gout(draw, mx, my, 0.0 if d > 0 else 180.0, 0.5)


def _sal_head_top(draw, hx, hy, k, gape=0.0, shut=0.0, tongue=0.0, flare=1.0, back=False):
    """The head seen from above as it comes at the camera (or from behind, `back`, as it goes): broad and flat, the
    eyes bulging on top of it, a wide grin along its snout (open on the fire in its throat, `gape`)."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    if back:
        _sal_mass(draw, [P(oval(0.0, 0.0, 7.6, 5.0)), P(oval(-4.6, -1.6, 2.7, 2.5)), P(oval(4.6, -1.6, 2.7, 2.5))],
                  spots=[P(oval(0.0, 1.0, 2.6, 1.6))])
        for s in (-1, 1):
            mass(draw, P(oval(s * 5.2, -2.6, 1.4, 1.5)), SAL_EYE, sh=None, hi=None, lw=0.7, line_col=SAL_INK)
        return
    if gape > 0.2:
        mass(draw, P(spline([(-6.0, 2.6), (6.0, 2.6), (4.6, 4.6 + gape * 3.4), (0.0, 5.6 + gape * 3.8), (-4.6, 4.6 + gape * 3.4)], n=3)), SAL_MOUTH,
             sh=None, hi=None, lw=0.8, line_col=SAL_INK, patches=[(P(oval(0.0, 3.8 + gape * 2.0, 3.0, 0.8 + gape * 1.2)), EMBER, EMBER)])
        glow(draw, *H(0.0, 4.0 + gape * 2.0), 3.4 * k, EMBER_HOT, 0.45)
        _sal_mass(draw, P(oval(0.0, 6.4 + gape * 3.8, 5.0, 1.8)), under=P(oval(0.0, 7.2 + gape * 3.8, 5.0, 1.4)), sh=(0.0, 0.8), lw=1.0)
    if tongue > 0.2:
        stroke(draw, [H(0.0, 3.6), H(0.4, 6.4 + tongue * 1.6)], 1.6, SAL_INK)
        stroke(draw, [H(0.0, 3.6), H(0.4, 6.4 + tongue * 1.6)], 0.9, SAL_TONGUE)
    head = [P(oval(0.0, 0.6, 8.6, 5.4)), P(oval(0.0, 2.6, 6.6, 3.6)), P(oval(-5.4, -3.2, 3.0, 2.8)), P(oval(5.4, -3.2, 3.0, 2.8))]
    under = P([(-9.0, 3.4), (9.0, 3.4), (9.0, 8.0), (-9.0, 8.0)]) if gape <= 0.2 else None
    _sal_mass(draw, head, spots=[P(oval(-1.6, -1.4, 2.4, 1.5)), P(oval(3.0, 0.4, 1.6, 1.1))], under=under)
    if gape <= 0.2:
        stroke(draw, [H(-6.6, 1.4), H(-3.6, 3.4), H(0.0, 3.8), H(3.6, 3.4), H(6.6, 1.4)], 0.9, SAL_INK)
    for s in (-1, 1):
        Ell(*H(s * 1.8, 1.4), 0.5 * k, 0.4 * k).draw(draw, fill=SAL_INK)
        _sal_eye(draw, *H(s * 5.4, -3.4), k * 0.95, shut=shut, flare=flare)


def _salamander_top(draw, g, cx, base, back):
    """Coming at the camera (or going from it), seen from above: the body a slow S that bends the other way on each
    stride, the legs out either side (the fore ones reaching ahead, the hind ones trailing), the tail swept round
    outside a hind foot, the crest of flames standing up along its spine."""
    step = g.step
    bend = g.k(0.0, walk=step * 1.5)
    rear = g.k(0.0, 0.0, 0.8, ready=3.6, strike=0.0)       # the head and shoulders raised (higher up the screen)
    flare = g.k(1.0, 1.1, 1.4, ready=1.5, strike=1.4)
    crest = g.k(1.0, 1.05, 1.3, ready=1.4, strike=1.2)
    fx_ = 1.0 if back else -1.0          # +1: the head is up the screen (going away)
    if back:
        hip, mid, sh = (cx + bend * 0.5, base - 10.0), (cx - bend * 0.8, base - 15.0), (cx + bend * 0.4, base - 19.8 - rear * 0.4)
        hx, hy = cx + bend * 0.6, base - 23.6 - rear
    else:
        sh, mid, hip = (cx + bend * 0.3, base - 13.6 - rear * 0.6), (cx - bend * 0.8, base - 18.0), (cx + bend * 0.5, base - 22.4)
        hx, hy = cx + bend * 0.2, base - 11.8 - rear * 1.4 + g.k(0.0, strike=-0.6)
    # the legs: fore beside the shoulders, hind beside the hips, each out to its side and forward or back with the stride
    for (p, fore) in ((sh, True), (hip, False)):
        for s in (-1, 1):
            fwd = (step * s if fore else -step * s) * (1.0 if back else -1.0) if g.walking else 0.0
            if g.ready and fore:
                fwd = 0.8
            reach = (-1.0 if back else 1.0) * (1.0 if fore else -1.0)        # +: down the screen
            fx, fy = p[0] + s * (10.6 if g.passing else 12.6), p[1] + reach * (2.6 + fwd * 1.6) - (1.2 if g.passing else 0.0)
            if g.strike and fore:
                fx, fy = p[0] + s * 11.6, p[1] + reach * 4.2
            toes = [(s * 2.3, reach * 0.4), (s * 1.8, -reach * 1.6), (s * 0.2, -reach * 2.3)] if not fore else \
                   [(s * 2.3, -reach * 0.5), (s * 2.0, reach * 1.5), (s * 0.3, reach * 2.3)]
            _sal_leg(draw, [(p[0] + s * 4.4, p[1]), (p[0] + s * 9.6, p[1] + reach * (0.8 + fwd * 0.8) - 0.6), (fx, fy)], toes)
    curl = g.k(0.0, 0.6, -0.8, ready=-1.6, strike=1.0, walk=step * 0.8 if not g.passing else 1.2)
    if back:
        tail = spline([hip, (hip[0] - 0.4, base - 6.0), (cx + 3.6, base - 3.4), (cx + 10.4, base - 2.8), (cx + 16.4 + bend * 0.5, base - 4.6 - curl),
                       (cx + 19.0 + bend * 0.6, base - 9.0 - curl), (cx + 18.2 + bend * 0.6, base - 13.0 - curl)], closed=False, n=4)
    else:
        tail = spline([hip, (hip[0] - 0.4, base - 26.2), (cx + 3.6, base - 29.4), (cx + 10.0, base - 30.2), (cx + 16.0 + bend * 0.5, base - 28.8 + curl),
                       (cx + 19.0 + bend * 0.6, base - 24.4 + curl), (cx + 18.4 + bend * 0.6, base - 20.2 + curl)], closed=False, n=4)
    tw = [4.4 - 3.5 * i / float(len(tail) - 1) for i in range(len(tail))]
    spine = [hip, mid, sh] if back else [sh, mid, hip]
    body = [Limb(tail, tw), Limb(spine, [6.4, 7.4, 6.2], cap0=True)]
    spots = [Poly(oval(mid[0] - 3.0, mid[1] - 1.2, 2.5, 1.9)), Poly(oval(mid[0] + 3.0, mid[1] + 1.6, 2.6, 2.0)), Poly(oval(sh[0] + 2.4, sh[1] + 0.6 * fx_, 2.1, 1.6)),
             Poly(oval(hip[0] - 2.4, hip[1] - 0.8 * fx_, 2.2, 1.7)), Poly(oval(tail[len(tail) // 2][0], tail[len(tail) // 2][1], 2.2, 1.4)),
             Poly(oval(tail[-3][0], tail[-3][1], 1.5, 1.8))]
    _sal_mass(draw, body, spots=spots, sh=(1.6, 1.4))
    if back:
        _sal_crest(draw, [(hip[0] - 0.6, hip[1] - 0.6, 1.05), (sh[0] + 0.4, sh[1] - 1.6, 1.3)], g.k(0.6, walk=step * 1.4), crest)
        _sal_head_top(draw, hx, hy, SAL_K * 0.92, flare=flare, back=True)
        if g.idle and g.t == 2:
            flame(draw, hx + 1.2, hy - 4.6, 3.0, 5.6, sway=1.0, flip=1)
        if g.strike:
            _sal_gout(draw, hx, hy - 6.0, -90.0, 0.55)
        return
    _sal_crest(draw, [(hip[0] + 0.4, hip[1] - 1.4, 1.05), (mid[0] - 0.4, mid[1] - 2.0, 1.3)], g.k(0.6, walk=step * 1.4), crest)
    k = SAL_K * g.k(0.9, ready=0.94, strike=0.98)
    _sal_head_top(draw, hx, hy, k, gape=g.k(0.0, 0.0, 0.6, ready=0.5, strike=0.7), shut=g.k(0.0, 1.0, 0.0), tongue=g.k(0.0, 1.0, 0.0), flare=flare)
    if g.idle and g.t == 2:
        flame(draw, hx + 2.6, hy + 4.4, 3.0, 5.6, sway=1.4, flip=1)
    if g.strike:
        burst(draw, hx, hy + 4.6 * k, 2.8, FIRE[1], points=6, rot=90.0, rim=EMBER_DEEP, fat=1.3)


def draw_mob_salamander(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _salamander_side(draw, g, cx, base, d)
    else:
        _salamander_top(draw, g, cx, base, back)


# ===================================================================
# ASH HOUND -- the burnt forest's mob: a gaunt hound of charcoal dusted with ash, its ribs cracks of
# ember, a mane of flames, a tail of flame and smoke, a glowing maw, a broken collar
# ===================================================================

# Charcoal on scorched rock is a dark thing on a dull one, so it is drawn darker than its ground with
# ash lying along every upper edge as a pale rim; what is seen first is what burns: ribs of ember
# down each flank, the eye, the open maw, the flames along its neck. A greyhound's build, to be none
# of the roster's dogs: a deep narrow chest, a waist tucked up to nothing, long thin legs, a long
# narrow head with its ears laid back, and not a tuft on it (the Wolf is ruffed, Fenrir a mass of
# black shag, Cerberus three heads on a mastiff's body). A chibi of a hellhound (2026-12-10,
# `mob_kit`): its head a size up (`HND_K`), an ember of an eye under a scowl, the insides of its ears
# glowing like coals, a mane of real flames, and **the iron collar of the forge it ran from, a
# broken chain swinging from it** (the Ashguard's hounds). It gallops (stretched out flat, gathered
# under itself), sniffs and then howls with smoke curling from its jaws, crouches snarling with its
# mane flaring, and lunges with its jaws wide on the fire in its throat.
HND = (60, 56, 76)
HND_DK = (36, 33, 48)
HND_FAR = (42, 39, 56)
HND_ASH = (196, 188, 194)       # the ash along its upper edges: its rim
HND_INK = (22, 18, 30)
HND_NOSE = (26, 22, 34)
HND_IRON = (92, 88, 106)
HND_IRON_LT = (178, 172, 190)
SMOKE = (214, 208, 222)
SMOKE_DK = (146, 138, 164)
SMOKE_LINE = (100, 92, 122)
HND_K = 1.3         # the head a size up: a hound is read by its head


def _crack(draw, pts, w=1.5):
    """A crack with ember in it: wide enough to be a mark at game size, hot down its middle."""
    stroke(draw, pts, w + 0.9, EMBER_DEEP)
    stroke(draw, pts, w, EMBER)
    stroke(draw, pts, w * 0.4, EMBER_HOT)


def _smoke(draw, puffs):
    """Smoke: the first of `puffs` a little cloud of three lobes, the rest round wisps that have let
    go of it. (A row of round puffs one size after another was a chain of beads on a tail.)"""
    shapes = []
    for i, (x, y, r) in enumerate(puffs):
        shapes.append(Ell(x, y, r, r * 0.9, 14))
        if i == 0:
            shapes += [Ell(x - r * 0.85, y + r * 0.4, r * 0.62, r * 0.56, 12), Ell(x + r * 0.8, y + r * 0.35, r * 0.6, r * 0.54, 12)]
    blob(draw, shapes, SMOKE, sh=(0.8, 0.9), tone=SMOKE_DK, line_color=SMOKE_LINE, lw=0.7)


def _hnd_mass(draw, shapes, far=False, sh=(1.4, 1.4), lw=1.2):
    """Charcoal as one mass: dark under, ash along its upper left."""
    mass(draw, shapes, HND_FAR if far else HND, sh=sh, tone=HND_DK, hi=(0.8, 0.8) if far else (1.1, 1.1), hi_tone=shade(HND_ASH, 1.2) if far else HND_ASH,
         line_col=HND_INK, lw=lw)


def _hnd_eye(draw, x, y, s, k=1.0, flare=1.0):
    """An ember of an eye, its inner corner (away from the outer side `s`) cut down by the brow: a glare. A small
    halo, so it burns."""
    glow(draw, x, y, 2.4 * k * flare, EMBER_HOT, 0.55)
    Poly([(x + s * 1.9 * k, y - 1.2 * k), (x - s * 1.7 * k, y - 0.1 * k), (x - s * 1.3 * k, y + 1.0 * k), (x + s * 1.6 * k, y + 0.8 * k)]).draw(
        draw, fill=EMBER)
    Ell(x + s * 0.2 * k, y + 0.1 * k, 0.75 * k, 0.55 * k).draw(draw, fill=EMBER_HOT)
    brow(draw, x + s * 2.4 * k, y - 1.9 * k, x - s * 2.2 * k, y - 0.3 * k, 1.0 * k, 0.4 * k, HND_INK)


def _hnd_flames(draw, roots, sway, flip, k=1.0):
    """The mane: a flame standing on each (x, y, size) of `roots`, swept back by `sway`."""
    for i, (x, y, z) in enumerate(roots):
        flame(draw, x, y, 4.0 * z * k, 7.0 * z * k, sway=sway * z, flip=flip if i % 2 == 0 else -flip)


def _hnd_chain(draw, x, y, swing, k=1.0):
    """The broken chain hanging from its collar: two links and a torn half link, swinging by `swing`."""
    pts = [(x, y), (x + swing * 0.6, y + 2.6 * k), (x + swing * 1.3, y + 5.0 * k)]
    for i, (px, py) in enumerate(pts[1:]):
        r = 1.35 * k if i == 0 else 1.1 * k
        Ell(px, py, r + 0.7, r * 1.25 + 0.7).draw(draw, fill=HND_INK)
        Ell(px, py, r, r * 1.25).draw(draw, fill=HND_IRON_LT)
        Ell(px, py, r * 0.45, r * 0.7).draw(draw, fill=HND_INK)


def _hnd_collar(draw, pts, w=1.5):
    """The forge's iron collar round its neck along `pts`, a row of studs on it."""
    stroke(draw, pts, w + 1.1, HND_INK)
    stroke(draw, pts, w, HND_IRON)
    stroke(draw, [(x - 0.3, y - w * 0.35) for (x, y) in pts], w * 0.35, HND_IRON_LT)


def _hnd_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, ears=0.0, flare=1.0):
    """The head in profile about (hx, hy), the nose toward `d`: a round skull and a long narrow muzzle, the jaw on a
    hinge (`gape` opens it on the fire in its throat), fangs, the ember eye under its scowl, the ear laid back with a
    coal's glow inside it (`ears` -1 flat)."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (0.4, 1.6)
    a = math.radians(gape * 32.0)
    c, s = math.cos(a), math.sin(a)

    def turn(pts):
        return [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s, hinge[1] + (u - hinge[0]) * s + (v - hinge[1]) * c) for (u, v) in pts]

    # the far ear, beyond the skull
    mass(draw, Poly(at(lock(-1.6, -3.0, -5.0 + ears * 0.6, -2.4 - ears * 1.4, 1.6, 0.2))), HND_FAR, sh=None, hi=None, lw=1.0, line_col=HND_INK)
    # the throat's fire, and the jaw
    inside = Poly(at([(0.0, 0.6), (9.4, 1.2)] + turn([(8.6, 2.2), (1.0, 3.0)])))
    mass(draw, inside, EMBER_DEEP, sh=None, hi=None, lw=0.6, line_col=HND_INK,
         patches=[(Poly(at([(1.0, 1.0), (7.6, 1.5)] + turn([(6.8, 2.2), (1.6, 2.6)]))), EMBER, EMBER)])
    if gape > 0.3:
        (gx, gy), = at(turn([(3.0, 2.0)]))
        glow(draw, gx, gy, 3.0 * k, EMBER_HOT, 0.5 * min(1.0, gape))
    jaw = Poly(at(turn(spline([(-2.0, 1.6), (8.4, 2.2), (9.0, 3.0), (7.4, 3.8), (0.4, 4.2), (-2.6, 3.0)], n=3))))
    _hnd_mass(draw, jaw, sh=(0.6, 0.8), lw=1.1)
    for (u, ln) in ((7.6, 1.4), (4.6, 1.0)):
        (rx, ry), (tx, ty) = at(turn([(u, 2.2), (u + 0.2, 2.2 - ln)]))
        fang(draw, rx, ry, tx - rx, ty - ry, 0.55 * k)
    skull = [Poly(at(oval(0.0, -0.2, 4.6, 4.0))), Poly(at(spline([(0.6, -3.4), (5.0, -2.4), (9.6, -1.2), (10.4, 0.4), (9.2, 1.6), (0.6, 1.8)], n=3)))]
    _hnd_mass(draw, skull)
    for (u, ln) in ((8.2, 2.0), (5.4, 1.4)):
        (rx, ry), (tx, ty) = at([(u, 1.4), (u - 0.2, 1.4 + ln)])
        fang(draw, rx, ry, tx - rx, ty - ry, 0.65 * k)
    (nx, ny), = at([(9.8, -0.4)])
    Ell(nx, ny, 1.2 * k, 0.95 * k).draw(draw, fill=HND_NOSE)
    (ex, ey), = at([(2.6, -0.9)])
    _hnd_eye(draw, ex, ey, -d, k, flare)
    ear = Poly(at(lock(-0.6, -3.0, -5.8 + ears * 0.6, -2.6 - ears * 1.8, 1.9, 0.25)))
    inner = Poly(at(lock(-1.0, -2.8, -4.2 + ears * 0.5, -1.9 - ears * 1.3, 0.9, 0.2)))
    _hnd_mass(draw, ear, sh=(0.6, 0.6), lw=1.0)
    inner.draw(draw, fill=EMBER_DEEP)
    return at


# the gallop in profile, each leg as its joints from the middle of the body (the last is the paw, from the ground):
# standing, stretched out, gathered; crouched to spring; thrown out in the lunge
_HND_FORE = {"0": ((6.6, -11.0), (7.2, -6.0), (7.0, -1.6)), "1": ((7.0, -11.0), (11.2, -7.2), (14.6, -3.6)),
             "pass": ((6.6, -11.4), (9.8, -8.0), (6.6, -4.6)),
             "-1": ((6.2, -11.0), (5.4, -6.0), (2.2, -2.8)), "ready": ((6.4, -8.6), (9.4, -4.8), (10.6, -1.6)),
             "strike": ((7.0, -11.6), (12.4, -10.4), (16.0, -9.2))}
_HND_HIND = {"0": ((-9.4, -12.6), (-6.8, -8.6), (-11.4, -5.4), (-10.0, -1.6)), "1": ((-9.8, -12.6), (-11.0, -9.0), (-15.4, -6.8), (-17.6, -3.6)),
             "pass": ((-9.4, -12.6), (-5.0, -10.2), (-9.6, -7.6), (-6.4, -4.4)),
             "-1": ((-9.0, -12.6), (-4.6, -9.0), (-6.6, -5.0), (-2.8, -1.6)), "ready": ((-9.0, -10.6), (-5.0, -7.8), (-9.6, -4.6), (-7.6, -1.6)),
             "strike": ((-9.8, -12.6), (-12.4, -9.0), (-16.0, -5.6), (-17.6, -2.4))}


def _hound_side(draw, g, cx, base, d):
    step = g.step
    key = "ready" if g.ready else ("strike" if g.strike else (("pass" if g.passing else "%d" % step) if g.walking else "0"))
    rise = g.k(0.0, ready=-2.4, strike=1.6, walk={0.0: 1.6, 1.0: 0.9, -1.0: -1.0}[step])
    lean = g.k(0.0, 0.0, -2.0, ready=5.0, strike=-3.0, walk=step * 1.5)
    bx = cx - d * 2.6
    by = base - rise
    at = frame_at(bx, by, d * lean, d)
    run = max(0.0, step) if g.walking else (0.3 if g.strike else 0.0)
    flare = g.k(1.0, 1.1, 1.4, ready=1.4, strike=1.3)

    def leg(table, near):
        off, up = (0.0, 0.0) if near else (2.0, 0.9)
        joints = table[key]
        pts = []
        for i, (u, v) in enumerate(joints):
            if i == len(joints) - 1 and not g.strike:
                pts.append((bx + d * (u + off), base + v - up))
            else:
                (px, py), = at([(u + off, v - up)])
                pts.append((px, py))
        w = [3.4, 2.3, 1.8, 1.7] if len(pts) == 4 else [2.8, 2.0, 1.7]
        px, py = pts[-1]
        _hnd_mass(draw, [Limb(pts, w), Poly(oval(px + d * 0.9, py + 0.2, 2.4, 1.5))], far=not near, sh=(0.8, 0.4), lw=1.0)

    # the tail: a stub, a flame on it and the smoke it leaves, streaming back as it runs; up and roaring as it crouches
    tflare = g.k(1.0, 1.1, 1.3, ready=1.5, strike=1.2)
    (tx, ty), = at([(-15.6 - run * 0.6, -19.2 + run * 1.4 - (2.0 if g.ready else 0.0))])
    _smoke(draw, [(tx - d * (2.6 + run * 1.4), ty - 10.4 * tflare + run * 2.8, 2.3), (tx - d * (4.6 + run * 1.4), ty - 14.6 * tflare + run * 4.0, 1.2)])
    (t0x, t0y), = at([(-12.6, -16.4)])
    mass(draw, Limb([(t0x, t0y), (tx + d * 0.4, ty + 0.4)], [1.8, 1.4]), HND, sh=None, hi=(0.6, 0.6), hi_tone=HND_ASH, lw=1.0, line_col=HND_INK)
    flame(draw, tx, ty + 0.6, 4.8 * tflare, 7.8 * tflare, sway=-d * (1.6 + run * 1.8) + step * 0.4, flip=d)
    leg(_HND_FORE, False)
    leg(_HND_HIND, False)
    # the mane: flames down the back of the neck, the tallest behind the skull
    hdx = g.k(13.8, 14.2, 13.0, ready=13.0, strike=15.0)
    hdy = g.k(-22.4, -19.6, -24.6, ready=-17.6, strike=-20.6) + (0.6 if g.walking and not g.passing else 0.0)
    mane_up = g.k(1.0, 1.0, 1.25, ready=1.45, strike=1.15)
    roots = [at([(u, v)])[0] + (z,) for (u, v, z) in ((9.2, -21.6, 1.2), (6.0, -20.6, 1.05), (2.8, -19.8, 0.85))]
    _hnd_flames(draw, [(x, y, z * mane_up) for (x, y, z) in roots], -d * (1.4 + run * 1.4), d)
    breath = g.breath * 0.4
    body = [Poly(at(oval(6.0, -15.4, 6.8, 6.8 + breath))), Limb(at([(-10.0, -15.6), (-3.0, -17.0 - breath * 0.5), (5.0, -16.2)]), [4.6, 3.2, 6.0]),
            Poly(at(oval(-9.2, -15.6, 5.2, 5.4))), Limb(at([(8.6, -18.4), (hdx - 1.6, hdy + 2.6)]), [4.6, 3.4])]
    _hnd_mass(draw, body, sh=(1.6, 1.6))
    # the ribs, each a crack of ember bowed toward the tail, and one down the haunch
    for (u, top, low) in ((5.6, -19.8, -11.2), (2.6, -19.0, -12.2), (-0.4, -18.4, -14.2)):
        _crack(draw, _bez(at([(u, top)])[0], at([(u - 2.4, (top + low) * 0.5)])[0], at([(u - 0.4, low)])[0], 5), 1.3)
    _crack(draw, _bez(at([(-10.8, -18.6)])[0], at([(-7.6, -16.0)])[0], at([(-8.8, -12.6)])[0], 4), 1.2)
    # the collar, and its broken chain swinging
    collar = at([(9.6, -22.0), (10.6, -18.6), (11.4, -15.6)])
    _hnd_collar(draw, collar, 2.0)
    swing = g.k(0.0, 0.6, -1.0, ready=0.6, strike=-2.0, walk=-step * 1.4) * d
    _hnd_chain(draw, collar[-1][0], collar[-1][1], swing - d * 0.4)
    leg(_HND_FORE, True)
    leg(_HND_HIND, True)
    tilt = g.k(0.0, 12.0, -36.0, ready=8.0, strike=-4.0, walk=2.0 * step) + lean
    gape = g.k(0.2, 0.3, 1.1, ready=0.7, strike=1.25, walk=0.4 if step > 0 else 0.2)
    ears = g.k(0.0, 0.2, 0.0, ready=-1.0, strike=-0.8)
    (hx, hy), = at([(hdx, hdy)])
    hat = _hnd_head_side(draw, g, hx, hy, d, tilt, HND_K, gape, ears, flare)
    if g.idle and g.t == 2:
        (mx, my), = hat([(8.4, 1.4)])
        _smoke(draw, [(mx + d * 1.0, my - 3.6, 1.9), (mx + d * 0.4, my - 7.2, 1.1)])
    if g.ready:
        (fx, fy), = at([(10.6, -1.6)])
        dust(draw, bx + d * 11.4, base - 0.6, k=0.4, col=(150, 142, 146), rim=(90, 84, 96))
    if g.strike:
        (sx, sy), = hat([(8.8, 2.2)])
        snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.6, col=EMBER_HOT, rim=EMBER_DEEP)


def _hnd_face(draw, g, hx, hy, k, gape=0.0, ears=0.0, flare=1.0):
    """The face coming at the camera: a round skull, the long muzzle foreshortened down the middle of it to a dark
    nose, the ember eyes either side under their scowls, the ears laid back out to the sides with the coals in them,
    the jaw under it opening on the fire in its throat (`gape`), the fangs."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    for s in (-1, 1):
        ear = P(lock(s * 3.8, -3.4, s * (5.6 - ears * 0.8), -3.6 - ears * 2.2, 1.8, 0.25))
        _hnd_mass(draw, ear, sh=(0.6, 0.6), lw=1.0)
        P(lock(s * 4.2, -3.2, s * (4.0 - ears * 0.6), -2.6 - ears * 1.6, 0.9, 0.2)).draw(draw, fill=EMBER_DEEP)
    jaw = 1.0 + gape * 3.2
    mass(draw, P(spline([(-3.2, 3.6), (3.2, 3.6), (2.6, 5.2 + jaw), (0.0, 6.2 + jaw), (-2.6, 5.2 + jaw)], n=3)), EMBER_DEEP, sh=None, hi=None, lw=0.6,
         line_col=HND_INK, patches=[(P(oval(0.0, 4.8 + jaw * 0.6, 1.8, 0.6 + jaw * 0.35)), EMBER, EMBER)])
    if gape > 0.3:
        glow(draw, *H(0.0, 5.0 + jaw * 0.5), 3.2 * k, EMBER_HOT, 0.45)
    _hnd_mass(draw, P(oval(0.0, 6.4 + jaw, 3.0, 1.5)), sh=(0.0, 0.8), lw=1.0)
    for s in (-1, 1):
        rx, ry = H(s * 1.5, 6.0 + jaw)
        fang(draw, rx, ry, 0.0, -1.6 * k, 0.55 * k)
    skull = [P(oval(0.0, -0.6, 5.8, 4.8)), P(spline([(-3.0, 0.0), (3.0, 0.0), (2.6, 4.6), (0.0, 5.6), (-2.6, 4.6)], n=3))]
    _hnd_mass(draw, skull)
    for s in (-1, 1):
        rx, ry = H(s * 1.9, 4.6)
        fang(draw, rx, ry, 0.0, 2.2 * k, 0.65 * k)
        _hnd_eye(draw, *H(s * 3.0, -1.0), s, k * 0.95, flare)
    Ell(*H(0.0, 4.0), 1.5 * k, 1.1 * k).draw(draw, fill=HND_NOSE)


def _hound_front(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.0, -0.4, ready=2.6, strike=-1.0, walk=(-1.0 if g.passing else 0.0))
    by = base + crouch
    lean = g.k(0.0, walk=step * 0.8)
    flare = g.k(1.0, 1.1, 1.4, ready=1.4, strike=1.3)
    tflare = g.k(1.0, 1.1, 1.3, ready=1.5, strike=1.2)
    _smoke(draw, [(cx + 10.2 + step * 0.6, by - 28.0 * tflare, 2.3), (cx + 12.4 + step * 1.0, by - 32.0 * tflare, 1.2)])
    flame(draw, cx + 8.8 + step * 0.4, by - 17.4, 4.4 * tflare, 7.2 * tflare, sway=1.4, flip=1)
    # the hind legs beyond, close under it
    for s in (-1, 1):
        lift = 1.2 if (g.walking and step * s < 0) else 0.0
        fx, fy = cx + s * 2.8, base - 3.8 - lift
        _hnd_mass(draw, [Limb([(cx + s * 3.0, by - 11.0), (fx, fy)], [1.9, 1.6]), Poly(oval(fx, fy + 0.3, 1.8, 1.2))], far=True, sh=None, lw=0.9)
    mane_up = g.k(1.0, 1.0, 1.25, ready=1.45, strike=1.15)
    _hnd_flames(draw, [(cx + lean + u, by + v, z * mane_up) for (u, v, z) in ((-5.2, -24.4, 0.85), (5.2, -24.4, 0.85), (-2.2, -25.4, 1.05),
                                                                            (2.4, -25.6, 1.05))], step * 0.9, 1)
    chest = [Poly(oval(cx + lean, by - 17.4, 8.4, 7.4 + g.breath * 0.4))]
    _hnd_mass(draw, chest, sh=(1.6, 1.4))
    for s in (-1, 1):
        _crack(draw, _bez((cx + lean + s * 5.4, by - 22.2), (cx + lean + s * 8.4, by - 18.4), (cx + lean + s * 6.6, by - 13.6), 5), 1.3)
    for s in (-1, 1):
        fwd = step * s
        lift = 1.6 if (g.walking and fwd > 0) else 0.0
        spread = g.k(0.0, ready=1.8, strike=-0.6)
        fx, fy = cx + s * (6.0 + spread), base - 1.8 - lift
        _hnd_mass(draw, [Limb([(cx + s * 5.8, by - 12.4), (cx + s * (6.4 + spread * 0.5), by - 6.6 - lift * 0.5), (fx, fy)], [2.8, 2.1, 1.8]),
                         Poly(oval(fx + s * 0.2, fy + 0.3, 2.5, 1.5))], sh=(0.6, 0.4), lw=1.0)
    k = HND_K * g.k(1.0, strike=1.12)
    hx = cx + lean * 1.6
    hy = by - 21.0 + g.k(0.0, 1.0, -2.4, ready=3.6, strike=2.4) + (0.6 if g.walking and not g.passing else 0.0)
    # the collar under the chin, the chain swinging from it
    collar = [(hx - 5.6, hy + 4.6), (hx - 2.6, hy + 6.6), (hx + 2.6, hy + 6.6), (hx + 5.6, hy + 4.6)]
    _hnd_collar(draw, collar, 2.0)
    swing = g.k(0.0, 0.4, -0.6, ready=0.6, strike=0.0, walk=step * 1.0)
    _hnd_chain(draw, hx + 2.6, hy + 6.8, swing)
    _hnd_face(draw, g, hx, hy, k, gape=g.k(0.2, 0.3, 1.0, ready=0.6, strike=1.2), ears=g.k(0.0, 0.2, 0.0, ready=-1.0, strike=-0.8), flare=flare)
    if g.idle and g.t == 2:
        _smoke(draw, [(hx + 3.0, hy - 1.0, 1.9), (hx + 4.2, hy - 4.6, 1.1)])
    if g.ready:
        dust(draw, cx + 9.0, base - 0.6, k=0.4, col=(150, 142, 146), rim=(90, 84, 96))
    if g.strike:
        snap(draw, hx, hy + 8.0 * k, 90.0, r=2.6, col=EMBER_HOT, rim=EMBER_DEEP)


def _hound_back(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.0, -0.4, ready=2.4, strike=-1.0, walk=(-1.0 if g.passing else 0.0))
    by = base + crouch
    lean = g.k(0.0, walk=step * 0.6)
    tflare = g.k(1.0, 1.1, 1.3, ready=1.5, strike=1.2)
    mane_up = g.k(1.0, 1.0, 1.25, ready=1.45, strike=1.15)
    hy = by - 26.6 + g.k(0.0, 1.0, -2.6, ready=3.4, strike=1.8)
    # beyond: the head, its ears laid back with the coals in them, the mane's flames up over the shoulders
    for s in (-1, 1):
        ear = Poly(lock(cx + s * 4.0, hy - 3.0, s * (5.8 + g.k(0.0, ready=1.2, strike=1.0)), -4.2 + g.k(0.0, ready=2.6, strike=2.0), 2.2, 0.25))
        _hnd_mass(draw, ear, far=True, sh=None, lw=1.0)
        Poly(lock(cx + s * 4.4, hy - 2.8, s * (4.2 + g.k(0.0, ready=0.9, strike=0.8)), -3.0 + g.k(0.0, ready=1.9, strike=1.5), 1.0, 0.2)).draw(
            draw, fill=EMBER_DEEP)
    _hnd_mass(draw, Poly(oval(cx + lean, hy, 6.6, 5.4)), far=True, sh=(1.0, 1.0), lw=1.1)
    if g.strike:
        snap(draw, cx + lean, hy - 6.0, -90.0, r=2.4, col=EMBER_HOT, rim=EMBER_DEEP)
    _hnd_flames(draw, [(cx + lean + u, by + v, z * mane_up) for (u, v, z) in ((-2.8, -23.4, 0.95), (2.8, -23.4, 0.95), (0.0, -24.6, 1.1))],
                step * 0.9, 1)
    # the collar's ring at the nape, the chain swinging off it
    _hnd_collar(draw, [(cx - 4.4, by - 21.4), (cx, by - 22.4), (cx + 4.4, by - 21.4)], 1.4)
    for s in (-1, 1):
        lift = 1.3 if (g.walking and step * s > 0) else 0.0
        fx, fy = cx + s * 2.8, base - 3.8 - lift
        _hnd_mass(draw, [Limb([(cx + s * 3.0, by - 11.0), (fx, fy)], [1.9, 1.6]), Poly(oval(fx, fy + 0.3, 1.8, 1.2))], far=True, sh=None, lw=0.9)
    ribs = [Poly(oval(cx + lean, by - 20.6, 6.6, 4.8))]
    _hnd_mass(draw, ribs, sh=(1.2, 1.2))
    for (v, reach) in ((-21.6, 5.2), (-19.0, 4.6)):
        for s in (-1, 1):
            mx = cx + lean
            _crack(draw, [(mx + s * 1.2, by + v), (mx + s * (reach - 0.8), by + v + 0.4), (mx + s * reach, by + v + 1.8)], 1.2)
    stroke(draw, [(cx + lean, by - 24.0), (cx + lean * 0.6, by - 17.0)], 0.8, HND_INK)
    hams = [Limb([(cx + lean * 0.6, by - 17.6), (cx, by - 14.6)], [3.4, 4.6]), Poly(oval(cx - 3.4, by - 12.6, 4.4, 5.2)), Poly(oval(cx + 3.4, by - 12.6, 4.4, 5.2))]
    _hnd_mass(draw, hams, sh=(1.4, 1.4))
    stroke(draw, [(cx, by - 13.6), (cx, by - 9.0)], 0.8, HND_INK)
    # the tail, off to one side: its flame and the smoke it leaves
    tx, ty = cx + 8.6 + step * 0.6, by - 16.0 - (1.6 if g.ready else 0.0)
    _smoke(draw, [(tx + 2.8, ty - 10.2 * tflare, 2.3), (tx + 5.0, ty - 14.2 * tflare, 1.2)])
    mass(draw, Limb([(cx + 3.0, by - 15.0), (tx - 0.4, ty + 0.6)], [1.8, 1.4]), HND, sh=None, hi=(0.6, 0.6), hi_tone=HND_ASH, lw=1.0, line_col=HND_INK)
    flame(draw, tx, ty + 0.8, 4.6 * tflare, 7.4 * tflare, sway=1.6 + step * 0.8, flip=1 if step >= 0 else -1)
    for s in (-1, 1):
        lift = 1.5 if (g.walking and step * s < 0) else 0.0
        spread = g.k(0.0, ready=1.4, strike=0.8)
        fx, fy = cx + s * (5.8 + spread), base - 1.8 - lift
        _hnd_mass(draw, [Limb([(cx + s * 5.0, by - 10.5), (cx + s * (6.6 + spread * 0.5), by - 5.6 - lift * 0.5), (fx, fy)], [3.3, 2.1, 1.8]),
                         Poly(oval(fx, fy + 0.3, 2.4, 1.5))], sh=(0.6, 0.4), lw=1.0)
    if g.ready:
        dust(draw, cx - 9.0, base - 0.6, k=0.4, col=(150, 142, 146), rim=(90, 84, 96))


def draw_mob_hound(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _hound_side(draw, g, cx, base, d)
    elif back:
        _hound_back(draw, g, cx, base)
    else:
        _hound_front(draw, g, cx, base)


# ===================================================================
# CINDER IMP -- the ash dunes' mob: a pot-bellied crimson imp, black horns, bat ears and bat wings,
# yellow slit eyes over a wide grin, a tail with a flame at its tip, an ember held up in its hand
# ===================================================================

# Its ground is grey ash, on which crimson is the loudest thing there can be: so it is one hot red
# from horn to heel, broken by a paler belly, the white of its grin, the black of its horns and the
# ridge down its back, and the two things that burn. Two thirds of a character high and most of that
# head, where the roster's fire is taller than a player and made of flame (Inferno, Ember) or a
# person holding it (the Pyromancer). A chibi of an imp (2026-12-10, `mob_kit`): its head a size up
# (`IMP_K`), its horns bigger and curling, its slit eyes burning under a scowl, a wide grin with
# **one fang over its lip**, and **little bat wings** on its back that flap as it capers. The ember
# is in its right hand head-on and from behind, and in the near hand in profile whichever way it
# faces (an arm across the chibi head was a hood). It capers from foot to foot, tosses the ember and
# watches it, draws it back over its shoulder swelling, and flings it.
IMP = (232, 60, 44)
IMP_DK = (170, 30, 46)
IMP_FAR = (188, 40, 52)
IMP_BELLY = (255, 156, 78)
IMP_LT = (255, 136, 104)
IMP_EAR_IN = (140, 24, 54)
IMP_HORN = (52, 40, 62)
IMP_HORN_LT = (150, 132, 170)
IMP_EYE = (255, 232, 76)
IMP_PUPIL = (44, 20, 38)
IMP_MOUTH = (96, 22, 46)
IMP_INK = (74, 12, 30)
IMP_WING = (126, 24, 52)
IMP_WING_LT = (186, 50, 70)
IMP_K = 1.16        # the head a size up: an imp is read by its grin and its horns


def _imp_mass(draw, shapes, far=False, patches=(), sh=(1.4, 1.4), lw=1.2):
    mass(draw, shapes, IMP_FAR if far else IMP, sh=sh, tone=IMP_DK, hi=None if far else (1.0, 1.0), hi_tone=IMP_LT, line_col=IMP_INK,
         patches=patches, lw=lw)


def _imp_horn(draw, root, bend, tip, w=2.2, far=False):
    """A horn curling from its root through `bend` to its point: black, a lit edge."""
    pts = spline([root, bend, tip], closed=False, n=3)
    ws = [w * (1.0 - 0.9 * i / float(len(pts) - 1)) + 0.15 for i in range(len(pts))]
    mass(draw, Limb(pts, ws, cap=False), shade(IMP_HORN, 0.8) if far else IMP_HORN, sh=None, hi=None if far else (0.7, 0.6), hi_tone=IMP_HORN_LT,
         line_col=(24, 16, 30), lw=0.9)


def _imp_ear(draw, x, y, side, k=1.0, tilt=16.0, inner=True, far=False):
    """A bat's ear rooted at (x, y), out to the side `side` and `tilt` degrees up: a point, a notch under it."""
    ang, flip = (-tilt, 1.0) if side > 0 else (180.0 + tilt, -1.0)
    ear = ((-0.6, -3.0), (8.4, -5.4), (6.0, -1.8), (6.6, 0.4), (0.8, 3.0))
    _imp_mass(draw, Poly(xform(ear, x, y, ang, k, flip)), far=far, sh=(0.6, 0.6), lw=1.0)
    if inner:
        Poly(xform(((0.8, -1.6), (6.6, -3.8), (4.8, -1.0), (1.4, 1.4)), x, y, ang, k, flip)).draw(draw, fill=IMP_EAR_IN)


def _imp_eye(draw, x, y, s, k=1.0, wide=0.0, look=(0.0, 0.0)):
    """A slanted yellow eye burning with a slit in it, its outer corner (on the side `s`) the higher, under a black brow
    drawn down toward the other eye; `wide` opens it rounder (delight)."""
    glow(draw, x, y, 3.0 * k, IMP_EYE, 0.45)
    shape = Poly([(x + s * u * k, y + v * k) for (u, v) in ((-2.5, 0.9 + wide * 0.4), (-0.8, -1.3 - wide * 0.6), (2.7, -2.4 - wide * 0.4),
                                                             (2.9, -0.4), (0.6, 1.5 + wide * 0.3))])
    mass(draw, shape, IMP_EYE, sh=None, hi=None, lw=0.8, line_col=IMP_INK)
    Ell(x + (s * 0.4 + look[0]) * k, y + (-0.4 + look[1]) * k, 0.6 * k, 1.5 * k).draw(draw, fill=IMP_PUPIL)
    brow(draw, x + s * 3.2 * k, y - 3.4 * k - wide * 0.6, x - s * 2.6 * k, y - 1.0 * k - wide * 0.4, 1.0 * k, 0.4 * k, IMP_HORN)


def _imp_grin(draw, x0, x1, y, drop, lift=0.4, fang_at=None):
    """A grin from (x0, y) to (x1, y), sagging `drop` in the middle: a crescent of teeth and the lines between them,
    a fang over the lip at `fang_at` (a fraction along)."""
    shape = Poly(_bez((x0, y), ((x0 + x1) * 0.5, y + lift), (x1, y), 8) + _bez((x1, y), ((x0 + x1) * 0.5, y + drop), (x0, y), 8)[1:-1])
    mass(draw, shape, TOOTH, sh=None, hi=None, lw=0.8, line_col=IMP_INK)
    for t in (0.26, 0.5, 0.74):
        x, kk = x0 + (x1 - x0) * t, 2.0 * (1.0 - t) * t
        stroke(draw, [(x, y + kk * lift + 0.2), (x, y + kk * drop - 0.2)], 0.5, IMP_MOUTH)
    if fang_at is not None:
        x = x0 + (x1 - x0) * fang_at
        kk = 2.0 * (1.0 - fang_at) * fang_at
        fang(draw, x, y + kk * drop - 0.4, 0.2, 1.8, 0.7)


def _imp_ember(draw, x, y, k=1.0, sway=0.0, flick=1.0):
    """The ember it throws: a coal white at its heart, a lick of flame standing on it, a halo."""
    glow(draw, x, y, 4.2 * k, EMBER, 0.5)
    flame(draw, x, y - 0.6 * k, 4.4 * k, 7.0 * k, sway=sway, flip=flick)
    mass(draw, Poly(oval(x, y, 2.6 * k, 2.4 * k)), EMBER, sh=None, hi=None, lw=0.8, line_col=EMBER_DEEP)
    Ell(x - 0.2 * k, y - 0.2 * k, 1.6 * k, 1.5 * k).draw(draw, fill=EMBER_HOT)
    Ell(x - 0.5 * k, y - 0.5 * k, 0.7 * k, 0.7 * k).draw(draw, fill=(255, 253, 228))


def _imp_tail(draw, pts, flick=1.0, sway=0.0, far=False):
    """The tail along `pts`, thinning to a point, and the flame burning on the end of it."""
    tp = spline(pts, closed=False, n=3)
    tip = tp[-1]
    flame(draw, tip[0], tip[1] + 0.8, 4.6, 7.0, sway=sway, flip=flick)
    _imp_mass(draw, Limb(tp, [2.0 - 1.0 * i / float(len(tp) - 1) for i in range(len(tp))]), far=far, sh=(0.5, 0.5), lw=1.0)


def _imp_wing(draw, root, side, k=1.0, spread=0.0, far=False):
    """A little bat wing from its root on the back, out to the side `side`: a bone to two fingers, the membrane
    between them scalloped; `spread` -1 folded down, 1 flung up."""
    a = -35.0 - spread * 30.0
    def W(u, v):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        return (root[0] + side * (u * ca - v * sa) * k, root[1] + (u * sa + v * ca) * k)

    pts = [W(0.0, 0.0), W(5.6, -1.4), W(9.4, -0.6), W(8.0, 2.0), W(9.0, 4.4), W(6.4, 4.4), W(6.2, 6.8), W(3.4, 5.6), W(0.0, 3.2)]
    col = shade(IMP_WING, 0.7) if far else IMP_WING
    mass(draw, Poly(pts), col, sh=(0.8, 0.8), tone=shade(col, 0.9), hi=None if far else (0.7, 0.7), hi_tone=IMP_WING_LT, line_col=IMP_INK, lw=1.0)
    stroke(draw, [W(0.4, 0.4), W(5.6, -1.0), W(9.0, -0.4)], 1.0, IMP_INK)
    stroke(draw, [W(5.6, -1.0), W(8.6, 4.0)], 0.6, IMP_INK)
    stroke(draw, [W(5.6, -1.0), W(6.0, 6.2)], 0.6, IMP_INK)


def _imp_head(draw, g, hx, hy, k, d=0, back=False, grin=0.0, wide=0.0, look=(0.0, 0.0), tilt=0.0):
    """The head, as big as the rest of it: horns curling up out of it, bat ears out to the sides, the slit eyes and the
    grin; in profile (`d`) a snub of a nose and the grin round the side; from behind (`back`) the black ridge down it."""
    if d:
        at = frame_at(hx, hy, d * tilt, d, k)
        _imp_horn(draw, *at([(3.6, -5.4), (4.8, -8.6), (7.8, -9.6)]), w=1.6 * k, far=True)
        head = [Poly(at(oval(0.4, 0.0, 8.2, 7.2))), Poly(at(oval(6.4, 2.2, 2.8, 2.4)))]
        _imp_mass(draw, head, sh=(1.6, 1.4))
        (gx0, gy0), (gx1, gy1) = at([(1.6, 2.8), (8.8, 1.8)])
        _imp_grin(draw, gx0, gx1, (gy0 + gy1) * 0.5, 4.2 + grin * 2.0, 0.2, fang_at=0.78 if d > 0 else 0.22)
        (nx, ny), = at([(8.4, -0.4)])
        Ell(nx, ny, 0.6, 0.5).draw(draw, fill=IMP_INK)
        (ex, ey), = at([(4.0, -1.8)])
        _imp_eye(draw, ex, ey, -d, k * 1.05, wide, look)
        _imp_ear(draw, *at([(-1.8, -0.6)])[0], -d, k, 24.0)
        _imp_horn(draw, *at([(0.4, -6.6), (-1.0, -10.6), (3.0, -12.8)]), w=2.1 * k)
        return at
    for s in (-1, 1):
        _imp_ear(draw, hx + s * 7.4 * k, hy - 0.6 * k, s, k, 16.0, inner=not back)
    for s in (-1, 1):
        _imp_horn(draw, (hx + s * 3.8 * k, hy - 5.6 * k), (hx + s * 6.6 * k, hy - 9.6 * k), (hx + s * 4.4 * k, hy - 13.2 * k), w=2.2 * k)
    head = Poly(oval(hx, hy, 8.6 * k, 7.2 * k))
    _imp_mass(draw, head, sh=(1.6, 1.4))
    if back:
        return None
    _imp_grin(draw, hx - 5.8 * k, hx + 5.8 * k, hy + 2.4 * k, 7.6 * k + grin * 2.4, 0.4, fang_at=0.3)
    for s in (-1, 1):
        _imp_eye(draw, hx + s * 3.7 * k, hy - 1.4 * k, s, k * 0.95, wide, look)
    return None


def _imp_side(draw, g, cx, base, d):
    step = g.step
    hop = g.k(0.0, walk=(1.4 if g.passing else 0.6 + abs(step) * 0.6))
    by = base - hop
    lean = g.k(0.0, 0.0, -6.0, ready=-12.0, strike=12.0, walk=4.0)
    bx = cx + d * g.k(0.6, ready=-0.8, strike=1.8)
    at = frame_at(bx, by - 9.6, d * lean, d)
    flap = g.k(0.0, 0.3, 0.8, ready=1.0, strike=-0.6, walk=(1.0 if step > 0 else (-0.6 if step < 0 else 0.2)))

    def leg(near):
        sw = step * (1.0 if near else -1.0) if g.walking else 0.0
        if g.ready:
            sw = -0.6 if near else 0.8
        if g.strike:
            sw = 1.0 if near else -1.2
        lift = 2.6 if (g.walking and sw > 0) else 0.0
        off = 0.0 if near else 1.8
        fx, fy = bx + d * (0.4 + off + sw * 2.6), base - 1.8 - lift - hop
        (hx0, hy0), = at([(-0.4 + off, 4.2)])
        _imp_mass(draw, [Limb([(hx0, hy0), (fx - d * 0.6, fy - 0.8)], [2.8, 2.3]), Poly(oval(fx + d * 1.0, fy, 3.1, 1.8))], far=not near,
                  sh=(0.6, 0.4), lw=1.0)

    def arm(near, ember):
        off = 0.0 if near else 1.4
        (sx, sy), = at([(1.6 + off * 0.4, -3.0)])
        if ember and g.ready:
            hand = (sx - d * 7.6, sy - 12.0)
            elbow = (sx - d * 5.6, sy - 4.0)
        elif ember and g.strike:
            hand = (sx + d * 11.6, sy - 1.6)
            elbow = (sx + d * 6.0, sy - 3.4)
        elif ember:
            up = g.k(0.0, 0.6, 1.2)
            hand = (sx + d * 10.6, sy - 1.6 - up)
            elbow = (sx + d * 5.6, sy + 0.4)
        else:
            sw = -step * 1.2 if g.walking else 0.0
            hand = (sx + d * (2.0 + sw * 2.0), sy + 6.2)
            elbow = (sx + d * (0.6 + sw), sy + 3.6)
        _imp_mass(draw, [Limb([(sx, sy), elbow, hand], [2.3, 2.0, 1.8]), Poly(oval(hand[0], hand[1], 2.5, 2.2))], far=not near, sh=(0.5, 0.5), lw=1.0)
        if not ember:
            return
        if g.strike:
            burst(draw, hand[0] + d * 2.0, hand[1], 3.0, EMBER, points=6, rot=0.0, rim=EMBER_DEEP, fat=1.3)
        else:
            toss = g.k(0.0, 3.0, 7.4)
            _imp_ember(draw, hand[0] + d * 0.4 - (d * 1.6 if g.ready else 0.0), hand[1] - 4.2 - toss, g.k(1.0, 1.0, 1.0, ready=1.35),
                       sway=-d * 0.8 if g.walking else d * 0.6,
                       flick=d if step >= 0 else -d)

    wag = g.k(0.0, 0.8, -1.0, ready=1.6, strike=-1.6, walk=step * 1.2)
    _imp_tail(draw, at([(-4.4, 3.4), (-10.0, 6.6), (-14.6, 3.6 - wag * 0.4), (-15.6 - wag * 0.6, -0.6 - wag)]), flick=-d if step >= 0 else d,
              sway=-d * (0.8 + abs(step) * 0.8))
    (wx, wy), = at([(-3.4, -4.2)])
    _imp_wing(draw, (wx + d * 1.4, wy - 0.8), -d, 0.9, spread=flap, far=True)
    leg(False)
    arm(False, False)
    belly = Poly(at(oval(3.0, 1.4, 3.8, 4.4)))
    _imp_mass(draw, [Poly(at(oval(0.6, 0.0, 6.4, 6.0)))], patches=[(belly, IMP_BELLY, shade(IMP_BELLY, 1.0))])
    for (r, t) in (((-4.8, -3.0), (-7.8, -3.8)), ((-5.6, 0.0), (-8.4, -0.2))):
        (rx, ry), (tx, ty) = at([r, t])
        fang(draw, rx, ry, tx - rx, ty - ry, 1.4, IMP_HORN)
    _imp_wing(draw, (wx, wy), -d, 1.0, spread=flap)
    leg(True)
    if g.ready:
        arm(True, True)
    tilt = g.k(0.0, -4.0, -14.0, ready=-10.0, strike=8.0, walk=step * 4.0)
    (hx, hy), = at([(1.8, -10.6)])
    _imp_head(draw, g, hx, hy, IMP_K, d=d, grin=g.k(0.0, 0.2, 0.8, ready=1.0, strike=1.0), wide=g.k(0.0, 0.3, 1.0, ready=0.0, strike=0.4),
              look=(0.0, g.k(0.0, -0.4, -0.8)), tilt=tilt)
    if not g.ready:
        arm(True, True)


def _imp_front(draw, g, cx, base, back):
    step = g.step
    hop = g.k(0.0, walk=(1.4 if g.passing else 0.6 + abs(step) * 0.6))
    by = base - hop
    sway = g.k(0.0, walk=step * 0.8)
    rs = 1 if back else -1          # the side of the picture its right hand is on
    flap = g.k(0.0, 0.3, 0.8, ready=1.0, strike=-0.6, walk=(1.0 if step > 0 else (-0.6 if step < 0 else 0.2)))
    lean = g.k(0.0, ready=-0.8, strike=1.0)
    hx, hy = cx + sway * 1.2, by - 20.6 + g.k(0.0, -0.4, -1.0, ready=-0.6, strike=0.8)
    k = IMP_K * g.k(1.0, strike=1.04)

    def legs():
        for s in (-1, 1):
            up = g.walking and step * s > 0
            lift = 2.8 if up else 0.0
            fx, fy = cx + s * (4.2 + (1.2 if up else 0.0)) + g.k(0.0, ready=s * 0.8, strike=s * 1.2), base - 1.8 - lift - hop
            _imp_mass(draw, [Limb([(cx + s * 3.2, by - 5.6), (fx - s * 0.5, fy - 0.6)], [2.8, 2.3]), Poly(oval(fx + s * 0.4, fy, 3.0, 1.8))],
                      sh=(0.6, 0.4), lw=1.0)

    def ember_arm():
        if g.ready:
            hand = (cx + rs * 11.0, by - 25.4)
            elbow = (cx + rs * 11.6, by - 16.4)
        elif g.strike:
            hand = (cx + rs * 6.4, by - 8.6)
            elbow = (cx + rs * 10.4, by - 9.6)
        else:
            up = g.k(0.0, 0.6, 1.2)
            hand = (cx + rs * 15.6, by - 12.6 - up)
            elbow = (cx + rs * 10.8, by - 10.6)
        _imp_mass(draw, [Limb([(cx + rs * 5.0, by - 12.2), elbow, hand], [2.3, 2.0, 1.8]), Poly(oval(hand[0], hand[1], 2.6 if g.strike else 2.5, 2.2))],
                  sh=(0.5, 0.5), lw=1.0)
        if g.strike:
            if back:
                burst(draw, hx + rs * 4.0, hy - 12.0, 3.0, EMBER, points=6, rot=-90.0, rim=EMBER_DEEP, fat=1.3)
            else:
                burst(draw, hand[0], hand[1] + 0.6, 3.6, EMBER, points=6, rot=90.0, rim=EMBER_DEEP, fat=1.3)
            return
        toss = g.k(0.0, 3.0, 7.4)
        _imp_ember(draw, hand[0] + rs * 0.4, hand[1] - 4.2 - toss, g.k(1.0, ready=1.3), sway=step * 0.6, flick=1.0 if step >= 0 else -1.0)

    def fist_arm():
        fist = (cx - rs * 8.2, by - 8.0 + g.k(0.0, walk=-step * rs * 0.8))
        _imp_mass(draw, [Limb([(cx - rs * 5.0, by - 12.2), (cx - rs * 9.6, by - 10.6), fist], [2.3, 2.0, 1.8]), Poly(oval(fist[0], fist[1] + 0.2, 2.4, 2.1))],
                  sh=(0.5, 0.5), lw=1.0)

    def tail():
        ts = -rs
        wag = g.k(0.0, 0.8, -1.0, ready=1.6, strike=-1.6, walk=step * 1.0)
        _imp_tail(draw, [(cx + ts * 2.6, by - 5.0), (cx + ts * 9.6, by - 3.2), (cx + ts * 14.4, by - 6.4 - wag * 0.4), (cx + ts * 15.2 + wag, by - 10.4)],
                  flick=1.0 if step >= 0 else -1.0, sway=ts * 0.8 + step * 0.6)

    torso = Poly(oval(cx + lean, by - 9.4, 7.2, 6.2 + g.breath * 0.3))
    if back:
        legs()
        fist_arm()
        if not g.ready:
            ember_arm()
        _imp_mass(draw, torso, sh=(1.4, 1.4))
        _imp_head(draw, g, hx, hy, k, back=True)
        for s in (-1, 1):
            _imp_wing(draw, (cx + s * 3.0, by - 14.2), s, 1.05, spread=flap)
        for (v, w, h) in ((-12.8, 2.4, 3.6), (-9.0, 2.0, 3.0)):
            mass(draw, Poly([(cx + lean - w, by + v + 1.4), (cx + lean, by + v - h + 1.4), (cx + lean + w, by + v + 1.4), (cx + lean, by + v + 2.6)]), IMP_HORN,
                 sh=None, hi=(0.6, 0.4), hi_tone=IMP_HORN_LT, lw=0.7, line_col=(24, 16, 30))
        tail()
        if g.ready:
            ember_arm()
        return
    for s in (-1, 1):
        _imp_wing(draw, (cx + s * 3.6, by - 14.6), s, 1.05, spread=flap, far=True)
    tail()
    legs()
    fist_arm()
    belly = Poly(oval(cx + lean, by - 8.4, 4.6, 4.4))
    _imp_mass(draw, torso, sh=(1.4, 1.4), patches=[(belly, IMP_BELLY, shade(IMP_BELLY, 1.0))])
    Ell(cx + lean, by - 7.2, 0.7, 0.6).draw(draw, fill=shade(IMP_BELLY, 2.4))
    if g.ready:
        ember_arm()
    _imp_head(draw, g, hx, hy, k, grin=g.k(0.0, 0.2, 0.8, ready=1.0, strike=1.0), wide=g.k(0.0, 0.3, 1.0, ready=0.0, strike=0.4),
              look=(g.k(0.0, -rs * 0.0, rs * 0.5), g.k(0.0, -0.4, -0.9)))
    if not g.ready:
        ember_arm()


def draw_mob_imp(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _imp_side(draw, g, cx, base, d)
    else:
        _imp_front(draw, g, cx, base, back)


# ===================================================================
# GLASSHORN -- the glass flats' mob: a rhinoceros of volcanic glass, plates of black obsidian over
# a body of magma that shows in the seams between them, one great horn of violet glass
# ===================================================================

# The Magma Brute is molten with a little crust on it; this is the other way round, crust all over
# and the fire only where two plates meet, so the two are one family and never one for the other.
# Black glass on dark rock is carried by three things: the seams (glowing cracks of magma between
# its plates, with a light in them), the facets that take the light (the sheen of obsidian, purple,
# with a streak of teal and a pale edge along every sharp upper edge), and the horn, the lightest
# thing on it. A chibi of a rhino (2026-12-10, `mob_kit`): a big wedge of a head (`GH_K`) under a
# great faceted horn and a little one behind it, an ember of an eye burning under a ridge of glass
# drawn down in a scowl, nostrils and a mouth of fire, and **a ridge of jagged shards along its spine**
# (the flats' spires are smooth columns: this is broken glass). It plods in diagonal pairs, snorts
# smoke with its head tossed up, lowers its head with a fore foot pawing and smoke at its nostrils,
# and tosses the horn up and forward, glass flying from its point.
OBS = (40, 34, 66)
OBS_DK = (22, 18, 38)
OBS_FAR = (30, 26, 50)
OBS_SHEEN = (124, 98, 202)      # a facet that takes the light
OBS_TEAL = (84, 212, 206)
OBS_EDGE = (236, 228, 255)
OBS_INK = (16, 12, 28)
GH_HORN = (218, 200, 255)
GH_HORN_MID = (170, 142, 242)
GH_HORN_DK = (112, 82, 198)
GH_K = 1.42         # the head a size up: a rhino is read by its head and its horn


def _seam(draw, pts, w=1.3, light=0.0):
    """A seam between two plates, the magma showing in it: dark lips, the fire, a hot thread down its
    middle; `light` > 0 a halo at its middle (it flares)."""
    stroke(draw, pts, w + 1.1, EMBER_DEEP)
    stroke(draw, pts, w, EMBER)
    stroke(draw, pts, w * 0.42, EMBER_HOT)
    if light > 0.0:
        mx, my = pts[len(pts) // 2]
        glow(draw, mx, my, 3.4 * light, EMBER, 0.55 * light)


def _gh_eye(draw, x, y, s, k=1.0, flare=1.0):
    """An ember of an eye in its socket of glass, its inner corner (away from `s`, the outer side) cut down by
    the ridge over it: a scowl. A halo, so it burns at the game's size."""
    glow(draw, x, y, 2.6 * k * flare, EMBER_HOT, 0.5)
    Poly([(x + s * 2.0 * k, y - 1.5 * k), (x - s * 1.8 * k, y - 0.2 * k), (x - s * 1.6 * k, y + 1.1 * k), (x + s * 1.9 * k, y + 0.9 * k)]).draw(
        draw, fill=EMBER)
    Ell(x + s * 0.2 * k, y + 0.1 * k, 0.9 * k, 0.6 * k).draw(draw, fill=EMBER_HOT)


def _gh_shard(draw, root, tip, w, far=False, col=OBS):
    """A shard of black glass standing out of its back (or an ear): its lit side the sheen, a pale edge."""
    dx, dy = tip[0] - root[0], tip[1] - root[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    pts = [(root[0] + nx, root[1] + ny), (root[0] + dx * 0.55 + nx * 0.7, root[1] + dy * 0.55 + ny * 0.7), tip, (root[0] - nx, root[1] - ny)]
    mass(draw, Poly(pts), OBS_FAR if far else col, sh=(0.9, 0.9), tone=OBS_DK, hi=None if far else (0.8, 0.8), hi_tone=OBS_EDGE, lw=0.9,
         line_col=OBS_INK)


def _gh_horn(draw, base0, base1, tip, bend=0.0, k=1.0, far=False):
    """The great horn of violet glass from its foot (`base0` to `base1`) to its point: two facets, the one on the
    light's side (the page's left) pale, the other a tone deeper, a darker line between them and a glint."""
    mx, my = (base0[0] + base1[0]) * 0.5, (base0[1] + base1[1]) * 0.5
    ox, oy = (base1[1] - base0[1]) * 0.18 * bend, (base0[0] - base1[0]) * 0.18 * bend
    e0 = spline([base0, ((base0[0] * 0.6 + tip[0] * 0.4) + ox, (base0[1] * 0.6 + tip[1] * 0.4) + oy), tip], closed=False, n=4)
    e1 = spline([tip, ((base1[0] * 0.6 + tip[0] * 0.4) + ox, (base1[1] * 0.6 + tip[1] * 0.4) + oy), base1], closed=False, n=4)
    ridge = spline([(mx, my), ((mx * 0.55 + tip[0] * 0.45) + ox * 0.6, (my * 0.55 + tip[1] * 0.45) + oy * 0.6), tip], closed=False, n=4)
    left, right = Poly(e0 + ridge[::-1][1:]), Poly(ridge + e1[1:])
    xs0 = sum(p[0] for p in e0) / len(e0)
    xs1 = sum(p[0] for p in e1) / len(e1)
    lit_face, dark_face = (left, right) if xs0 <= xs1 else (right, left)
    if far:
        mass(draw, Poly(e0 + e1[1:]), shade(GH_HORN_MID, 0.8), sh=None, hi=None, lw=0.9, line_col=OBS_INK)
        return
    mass(draw, Poly(e0 + e1[1:]), GH_HORN, sh=None, hi=None, lw=1.1, line_col=OBS_INK,
         patches=[(dark_face, GH_HORN_MID, GH_HORN_MID)])
    stroke(draw, ridge[:-1], 0.5 * k, GH_HORN_DK)
    gx, gy = ridge[len(ridge) // 3]
    lx, ly = ((gx + (base0 if lit_face is left else base1)[0]) * 0.5, (gy + (base0 if lit_face is left else base1)[1]) * 0.5)
    Ell(lx, ly - 1.0 * k, 0.6 * k, 1.6 * k).draw(draw, fill=(255, 255, 255))


def _gh_smoke(draw, x, y, side, k=1.0, up=False):
    """A snort of smoke from a nostril, curling away to `side` (or rising, `up`)."""
    puffs = ((0.6, -1.0, 1.3), (1.4, -3.4, 1.8), (0.6, -6.0, 1.4)) if up else ((1.2, 0.4, 1.3), (3.2, -0.6, 1.8), (5.2, -2.0, 1.4))
    for (u, v, r) in puffs:
        Ell(x + side * u * k, y + v * k, r * k + 0.6, r * k * 0.9 + 0.6).draw(draw, fill=SMOKE_LINE)
    for (u, v, r) in puffs:
        Ell(x + side * u * k, y + v * k, r * k, r * k * 0.9).draw(draw, fill=SMOKE)


def _gh_chips(draw, x, y, k=1.0):
    """Glass flying off the horn's point as it strikes."""
    for (u, v, a, ln) in ((-5.6, -1.8, -150.0, 2.8), (-2.6, -5.2, -110.0, 2.6), (3.0, -5.0, -70.0, 2.8), (5.8, -1.4, -30.0, 2.6)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        px, py = x + u * k, y + v * k
        pts = [(px - sa * 0.9 * k, py + ca * 0.9 * k), (px + ca * ln * k, py + sa * ln * k), (px + sa * 0.9 * k, py - ca * 0.9 * k)]
        mass(draw, Poly(pts), GH_HORN, sh=None, hi=None, lw=0.6, line_col=GH_HORN_DK)


def _gh_leg(draw, hip, fx, base, d=0, far=False, lift=0.0, flare=1.0):
    """A pillar of a leg from its hip down to a broad foot on the ground at `fx` (lifted `lift`): one mass of glass,
    a seam of magma across it at the knee, pale nails along the foot's front (toward `d`; head-on, all round)."""
    x0, y0 = hip
    fy = base - lift
    kx, ky = (x0 + fx) * 0.5, (y0 + fy) * 0.5
    col = OBS_FAR if far else OBS
    mass(draw, [Limb([(x0, y0), (kx, ky), (fx, fy - 2.4)], [5.0, 4.6, 4.8], cap=False), Poly(oval(fx + d * 0.6, fy - 2.0, 5.6, 2.6))], col,
         sh=(1.2, 0.6), tone=OBS_DK, hi=None if far else (0.8, 0.8), hi_tone=OBS_SHEEN, line_col=OBS_INK, lw=1.1)
    if not far:
        for t in ((0.6, 2.6, 4.4) if d else (-2.6, 0.0, 2.6)):
            nx = fx + (d * t if d else t)
            Ell(nx, fy - 0.9, 0.85, 0.75).draw(draw, fill=OBS_EDGE)


def _gh_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, flare=1.0):
    """The head in profile about (hx, hy), the nose toward `d`: a wedge of black glass, the lit facet along its top,
    the ember eye under its ridge, a mouth of fire (`gape` opens it), a nostril of fire, an ear of glass, the little
    horn and the great one on its nose."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (1.0, 3.2)
    _gh_shard(draw, *at([(-2.6, -4.6), (-6.0, -8.4)]), 1.6 * k, far=True)
    if gape > 0.2:
        a = math.radians(gape * 30.0)
        c, s = math.cos(a), math.sin(a)

        def turn(pts):
            return [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s, hinge[1] + (u - hinge[0]) * s + (v - hinge[1]) * c) for (u, v) in pts]

        inside = Poly(at([(1.0, 3.0), (10.6, 3.4)] + turn([(10.0, 3.8), (2.0, 4.4)])))
        inside.draw(draw, fill=EMBER_DEEP)
        Poly(at([(2.0, 3.3), (9.6, 3.6)] + turn([(9.0, 3.6), (2.6, 4.0)]))).draw(draw, fill=EMBER)
        mass(draw, Poly(at(turn(spline([(-0.6, 3.4), (10.2, 3.6), (10.0, 6.0), (4.0, 7.0), (-1.4, 5.6)], n=3)))), OBS, sh=(0.8, 0.8), tone=OBS_DK,
             hi=None, line_col=OBS_INK, lw=1.1)
    skull = Poly(at(spline([(-4.4, -5.6), (0.6, -7.6), (5.6, -6.2), (9.0, -2.8), (11.6, 0.6), (11.6, 3.6), (9.4, 5.2), (3.4, 5.8 if gape > 0.2 else 7.0),
                            (-2.0, 5.6), (-4.8, 1.2)], n=4)))
    top = Poly(at([(-4.0, -5.0), (0.6, -7.2), (5.6, -5.8), (9.0, -2.4), (10.4, -0.2), (5.0, -1.4), (0.4, -2.6), (-3.6, -1.6)]))
    streak = Poly(at([(-1.6, 0.6), (-0.4, 0.6), (-2.0, 4.6), (-3.2, 4.6)]))
    mass(draw, skull, OBS, sh=(1.4, 1.4), tone=OBS_DK, hi=(1.0, 1.0), hi_tone=OBS_EDGE, line_col=OBS_INK,
         patches=[(top, OBS_SHEEN, shade(OBS_SHEEN, 0.9)), (streak, OBS_TEAL, shade(OBS_TEAL, 0.9))])
    if gape <= 0.2:
        _seam(draw, at([(1.6, 4.2), (5.4, 4.8), (9.0, 4.2), (10.8, 3.6)]), 1.0)
    (nx, ny), = at([(10.2, 1.0)])
    glow(draw, nx, ny, 2.0 * k * flare, EMBER, 0.6)
    Ell(nx, ny, 0.95 * k, 0.7 * k).draw(draw, fill=EMBER)
    Ell(nx, ny, 0.45 * k, 0.35 * k).draw(draw, fill=EMBER_HOT)
    # the ridge over the eye, drawn down toward the snout, its edge catching the light
    ridge = Poly(at([(-0.4, -4.6), (3.6, -4.4), (7.4, -2.4), (7.0, -1.2), (3.4, -2.6), (-0.2, -2.8)]))
    mass(draw, ridge, OBS_DK, sh=None, hi=(0.6, 0.6), hi_tone=OBS_EDGE, lw=0.8, line_col=OBS_INK)
    (ex, ey), = at([(3.6, -1.0)])
    _gh_eye(draw, ex, ey, -d, k, flare)
    _gh_shard(draw, *at([(-1.4, -5.0), (-5.6, -8.8)]), 1.7 * k)
    _gh_horn(draw, *at([(0.4, -6.8), (3.4, -7.0), (0.6, -11.4)]), bend=0.0, k=k)
    _gh_horn(draw, *at([(5.4, -4.4), (11.2, 0.4), (6.6, -17.6)]), bend=0.4 * d, k=k)
    return at


def _gh_ridge(at, us, top, hs, lean=-0.6):
    """Root and tip of each shard along the spine: at `us` along it, `top(u)` its line, `hs` how tall."""
    out = []
    for u, h in zip(us, hs):
        v = top(u)
        out.append((at([(u, v + 0.6)])[0], at([(u + h * lean, v - h)])[0]))
    return out


def _glasshorn_side(draw, g, cx, base, d):
    step = g.step
    lean = g.k(0.0, 1.5, -3.0, ready=5.0, strike=-6.0, walk=step * 1.6)
    sink = g.k(0.0, 0.0, -0.4, ready=1.6, strike=-0.6, walk=(-1.0 if g.passing else 0.6))
    shove = g.k(0.0, ready=-0.6, strike=0.6)
    bx = cx - d * (4.0 - shove)
    by = base - 18.0 + sink
    at = frame_at(bx, by, d * lean, d)
    flare = g.k(1.0, 1.15, 1.5, ready=1.4, strike=1.6)

    def leg(u, phase, near):
        sw = step * phase * (1.0 if near else -1.0) * 3.2
        lift = 1.8 if (g.walking and sw > 0) else 0.0
        off, up = (0.0, 0.0) if near else (2.6, 1.0)
        (hx0, hy0), = at([(u + off, 3.6 - up)])
        fx = hx0 + d * sw
        if g.ready and near and phase > 0:
            fx, lift = hx0 - d * 2.6, 2.4            # the fore foot pawing back at the ground
        if g.strike:
            fx = hx0 + d * (2.4 if phase > 0 else -2.2) * (1.0 if near else 0.7)
        _gh_leg(draw, (hx0, hy0), fx, base - up, d, far=not near, lift=lift, flare=flare)
        return fx

    leg(7.6, 1.0, False)
    leg(-11.0, -1.0, False)
    # the tail: a short rope of glass down the rump, a shard at its end, swinging as it plods
    wag = g.k(0.0, 0.6, -0.8, ready=0.2, strike=-1.4, walk=step * 1.2)
    tail = at(spline([(-15.6, -3.4), (-18.0, -1.0 + wag * 0.3), (-18.4 - wag * 0.4, 3.0)], closed=False, n=3))
    mass(draw, Limb(tail, [1.5] * (len(tail) - 1) + [1.1]), OBS_FAR, sh=None, hi=(0.5, 0.5), hi_tone=OBS_SHEEN, lw=0.9, line_col=OBS_INK)
    tx, ty = tail[-1]
    _gh_shard(draw, (tx, ty - 0.6), (tx - d * 0.6, ty + 4.0), 1.4)
    breath = g.breath * 0.5

    def top(u):
        return -10.6 - (3.0 if u > 0 else 0.0) * (1.0 - abs(u - 4.0) / 8.0 if abs(u - 4.0) < 8.0 else 0.0) - breath

    shards = _gh_ridge(at, (-10.4, -3.2, 3.8), top, (6.0, 8.2, 7.0))
    for (root, tip) in shards[:2]:
        _gh_shard(draw, root, tip, 2.6)
    body = Poly(at(spline([(-17.4, 1.6), (-16.6, -6.4), (-11.0, -11.4 - breath), (-3.0, -12.4 - breath), (3.6, -15.0 - breath), (9.6, -13.0),
                           (13.2, -6.0), (12.8, 2.6), (7.6, 8.6), (-2.0, 9.4), (-12.6, 8.6)], n=4)))
    top_facet = Poly(at([(-15.4, -6.0), (-10.4, -10.4 - breath), (-2.0, -11.2 - breath), (4.0, -13.6 - breath), (9.2, -12.2), (6.4, -8.2),
                         (-1.6, -6.8), (-9.6, -6.0), (-14.4, -3.0)]))
    streaks = [Poly(at([(-13.2, -1.0), (-11.8, -1.0), (-14.2, 4.6), (-15.6, 4.6)])), Poly(at([(6.6, -3.4), (8.0, -3.4), (6.0, 3.0), (4.6, 3.0)]))]
    (gx, gy), = at([(-6.0, -8.6)])
    mass(draw, body, OBS, sh=(2.0, 2.0), tone=OBS_DK, hi=(1.1, 1.1), hi_tone=OBS_EDGE, line_col=OBS_INK,
         gloss=(gx, gy, 2.8, 0.9), patches=[(top_facet, OBS_SHEEN, shade(OBS_SHEEN, 0.9))] + [(s_, OBS_TEAL, shade(OBS_TEAL, 0.9)) for s_ in streaks])
    _seam(draw, at([(1.8, -12.0), (-0.4, -7.4), (2.0, -3.4), (-0.2, 1.4), (1.6, 7.6)]), 1.4, light=flare - 0.6)
    _seam(draw, at([(-0.4, -7.4), (-3.6, -5.6)]), 1.0)
    _seam(draw, at([(-8.2, -10.4), (-10.6, -5.0), (-8.0, -1.2), (-10.2, 3.6), (-8.8, 7.6)]), 1.4, light=flare - 0.6)
    _seam(draw, at([(-8.0, -1.2), (-4.8, 0.4)]), 1.0)
    for (root, tip) in shards[2:]:
        _gh_shard(draw, root, tip, 2.6)
    leg(7.6, 1.0, True)
    leg(-11.0, -1.0, True)
    tilt = g.k(14.0, 20.0, -6.0, ready=20.0, strike=-20.0, walk=13.0 + step * 3.0) + lean
    (hx, hy), = at([(11.4, -1.6 + g.k(0.0, 0.8, -1.4, ready=2.0, strike=-1.4))])
    gape = g.k(0.0, 0.0, 0.5, ready=0.0, strike=0.8)
    hat = _gh_head_side(draw, g, hx, hy, d, tilt, GH_K, gape, flare)
    if g.idle and g.t == 2:
        (nx, ny), = hat([(10.4, 0.8)])
        _gh_smoke(draw, nx - d * 1.2, ny - 0.6, d, 0.9, up=True)
    if g.ready:
        (nx, ny), = hat([(10.8, 1.4)])
        _gh_smoke(draw, nx, ny + 0.6, -d, 0.6)
        dust(draw, bx + d * 3.0, base - 0.8, k=0.42, col=(150, 140, 150), rim=(84, 76, 96))
    if g.strike:
        (px, py), = hat([(6.6, -17.6)])
        burst(draw, px, py, 3.0, GH_HORN, points=5, rot=-20.0, rim=GH_HORN_DK, fat=1.2)
        _gh_chips(draw, px - d * 0.8, py + 1.0, 0.6)


def _gh_face(draw, g, hx, hy, k, raise_=0.0, gape=0.0, flare=1.0):
    """The head coming at the camera: a broad wedge of glass narrowing to its muzzle, the lit facet on its upper
    left, two ember eyes under ridges drawn down to the middle, nostrils of fire, ears of glass, the great horn up the
    middle (`raise_` -1 lowered at us, foreshortened; 1 thrown up), the little one's tip behind it."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    for s in (-1, 1):
        _gh_shard(draw, H(s * 7.4, -6.0), H(s * 11.0, -9.6 - raise_ * 1.0), 1.7 * k)
    face = P(spline([(-8.2, -6.4), (-4.0, -8.4), (4.0, -8.4), (8.2, -6.4), (9.6, -1.4), (8.0, 3.6), (5.0, 7.6), (0.0, 8.8), (-5.0, 7.6), (-8.0, 3.6),
                     (-9.6, -1.4)], n=4))
    top = P([(-8.0, -6.0), (-4.0, -8.0), (1.0, -8.0), (-0.6, -4.0), (-4.4, -2.8), (-8.6, -2.0)])
    mass(draw, face, OBS, sh=(1.6, 1.6), tone=OBS_DK, hi=(1.1, 1.1), hi_tone=OBS_EDGE, line_col=OBS_INK,
         gloss=(hx - 5.2 * k, hy - 5.6 * k, 1.8 * k, 0.8 * k), patches=[(top, OBS_SHEEN, shade(OBS_SHEEN, 0.9))])
    if gape > 0.2:
        mass(draw, P(oval(0.0, 7.4, 3.0, 1.0 + gape * 1.2)), EMBER_DEEP, sh=None, hi=None, lw=0.8, line_col=OBS_INK,
             patches=[(P(oval(0.0, 7.8 + gape * 0.3, 1.8, 0.5 + gape * 0.7)), EMBER, EMBER)])
    else:
        _seam(draw, [H(-4.2, 7.4), H(-1.6, 6.6), H(1.6, 6.6), H(4.2, 7.4)], 0.8 * k)
    for s in (-1, 1):
        ridge = P([(s * 9.0, -5.8), (s * 5.6, -5.2), (s * 2.0, -3.0), (s * 2.2, -1.6), (s * 5.8, -3.2), (s * 9.2, -3.6)])
        mass(draw, ridge, OBS_DK, sh=None, hi=(0.6, 0.6), hi_tone=OBS_EDGE, lw=0.8, line_col=OBS_INK)
        _gh_eye(draw, *H(s * 5.6, -1.6), s, k, flare)
        (nx, ny) = H(s * 2.4, 5.2)
        glow(draw, nx, ny, 1.8 * k * flare, EMBER, 0.5)
        Ell(nx, ny, 0.8 * k, 1.0 * k).draw(draw, fill=EMBER)
    # the great horn: up the middle; lowered at us, its foot higher on the face and its point short and bright
    tipv = -19.0 - raise_ * 3.0 if raise_ >= 0 else -19.0 - raise_ * 10.0
    _gh_horn(draw, *[H(-3.4, 4.6 + min(0.0, raise_) * 2.0), H(3.4, 4.6 + min(0.0, raise_) * 2.0), H(0.8, tipv)], bend=0.4, k=k)


def _glasshorn_front(draw, g, cx, base):
    step = g.step
    sink = g.k(0.0, 0.0, -0.4, ready=1.6, strike=-0.8, walk=(-1.0 if g.passing else 0.6))
    sway = g.k(0.0, walk=step * 1.0)
    by = base - 21.0 + sink
    tx = cx + sway
    flare = g.k(1.0, 1.15, 1.5, ready=1.4, strike=1.6)
    hunch = g.k(0.0, 0.0, 0.0, ready=2.6, strike=-1.0)
    breath = g.breath * 0.6
    # the shards along its spine, standing up beyond the head
    for (u, h, w) in ((-3.0, 8.0, 2.2), (3.4, 9.6, 2.4)):
        _gh_shard(draw, (tx + u, by - 9.0 - hunch), (tx + u * 1.6, by - 9.0 - hunch - h), w)
    sho = [Poly(oval(tx, by - 2.0, 20.6, 11.6 + breath)), Poly(oval(tx - 10.4, by - 7.6 - hunch - breath, 9.4, 7.0)),
           Poly(oval(tx + 10.4, by - 7.6 - hunch - breath, 9.4, 7.0))]
    top = Poly([(tx - 19.0, by - 6.0), (tx - 14.0, by - 13.6 - hunch), (tx - 6.0, by - 14.6 - hunch), (tx - 3.0, by - 9.0), (tx - 12.0, by - 6.0),
                (tx - 18.0, by - 2.0)])
    streak = Poly([(tx + 12.6, by - 9.0), (tx + 13.8, by - 9.0), (tx + 12.0, by - 2.0), (tx + 10.8, by - 2.0)])
    mass(draw, sho, OBS, sh=(2.0, 2.0), tone=OBS_DK, hi=(1.1, 1.1), hi_tone=OBS_EDGE, line_col=OBS_INK,
         gloss=(tx - 13.0, by - 11.6, 2.6, 0.9), patches=[(top, OBS_SHEEN, shade(OBS_SHEEN, 0.9)), (streak, OBS_TEAL, OBS_TEAL)])
    for s in (-1, 1):
        _seam(draw, [(tx + s * 15.4, by - 12.0 - hunch), (tx + s * 17.0, by - 6.0), (tx + s * 15.6, by - 0.4), (tx + s * 17.4, by + 5.6)], 1.3,
              light=flare - 0.6)
    for s in (-1, 1):
        lift = 2.0 if (g.walking and step * s > 0) else 0.0
        if g.ready and s > 0:
            lift = 2.2
        fx = cx + s * 12.0 + (s * 1.4 if g.ready else 0.0)
        _gh_leg(draw, (tx + s * 11.6, by + 4.0), fx, base, 0, lift=lift, flare=flare)
    k = GH_K * g.k(1.04, strike=1.1, ready=1.04)
    hx = tx + g.k(0.0, walk=step * 0.6)
    hy = base - 21.4 + sink + g.k(0.0, 0.8, -1.4, ready=4.2, strike=-1.4)
    raise_ = g.k(0.0, -0.1, 0.4, ready=-1.0, strike=0.5)
    _gh_face(draw, g, hx, hy, k, raise_, gape=g.k(0.0, 0.0, 0.4, strike=0.8), flare=flare)
    if g.idle and g.t == 2:
        for s in (-1, 1):
            _gh_smoke(draw, hx + s * 3.6 * k, hy + 5.6 * k, s, 0.8)
    if g.ready:
        for s in (-1, 1):
            _gh_smoke(draw, hx + s * 3.0 * k, hy + 6.0 * k, s, 0.6)
        dust(draw, cx + 13.0, base - 0.6, k=0.4, col=(150, 140, 150), rim=(84, 76, 96))
    if g.strike:
        px, py = hx + 0.8 * k, hy - 20.5 * k
        burst(draw, px, py + 3.0, 3.0, GH_HORN, points=5, rot=-90.0, rim=GH_HORN_DK, fat=1.2)
        _gh_chips(draw, px, py + 6.0, 0.9)
        for s in (-1, 1):
            dust(draw, cx + s * 12.0, base - 0.6, k=0.36, col=(150, 140, 150), rim=(84, 76, 96))


def _glasshorn_back(draw, g, cx, base):
    step = g.step
    sink = g.k(0.0, 0.0, -0.4, ready=1.6, strike=-0.8, walk=(-1.0 if g.passing else 0.6))
    sway = g.k(0.0, walk=step * 1.0)
    by = base - 21.0 + sink
    tx = cx + sway
    flare = g.k(1.0, 1.15, 1.5, ready=1.4, strike=1.6)
    # beyond: the head over the shoulders, its ears and the great horn's point (gone as it lowers its head, thrown up
    # as it strikes)
    hy = by - 13.0 + g.k(0.0, 0.6, -1.2, ready=4.0, strike=-1.6)
    hx = tx + g.k(0.0, walk=step * 0.6)
    raise_ = g.k(0.0, 0.0, 0.4, ready=-1.0, strike=1.0)
    if raise_ > -0.5:
        _gh_horn(draw, (hx - 3.0, hy - 2.0), (hx + 3.0, hy - 2.0), (hx + 1.0, hy - 13.0 - raise_ * 3.6), bend=0.4)
    for s in (-1, 1):
        _gh_shard(draw, (hx + s * 6.0, hy - 1.0), (hx + s * 10.0, hy - 4.8), 1.8, far=True)
    mass(draw, Poly(oval(hx, hy + 1.0, 8.4, 6.0)), OBS_FAR, sh=(1.0, 1.0), tone=OBS_DK, hi=(0.8, 0.8), hi_tone=OBS_SHEEN, line_col=OBS_INK)
    if g.idle and g.t == 2:
        for s in (-1, 1):
            _gh_smoke(draw, hx + s * 4.0, hy - 3.0, s, 0.8, up=True)
    if g.strike:
        burst(draw, hx + 1.0, hy - 16.2, 3.0, GH_HORN, points=5, rot=-90.0, rim=GH_HORN_DK, fat=1.2)
        _gh_chips(draw, hx + 1.0, hy - 15.0, 0.8)
    # the back running away from us: the shoulders, the hips, the seam of its spine, the shards along it
    breath = g.breath * 0.6
    body = [Poly(oval(tx, by - 1.4, 20.4, 12.6 + breath)), Poly(oval(tx - 10.0, by + 2.4, 10.0, 9.4)), Poly(oval(tx + 10.0, by + 2.4, 10.0, 9.4))]
    plates = [(Poly([(tx - 19.6, by + 0.4), (tx - 16.0, by - 8.6), (tx - 8.0, by - 12.6), (tx - 2.0, by - 8.0), (tx - 4.0, by - 0.4), (tx - 12.0, by - 1.4)]),
               OBS_SHEEN, shade(OBS_SHEEN, 0.9)),
              (Poly([(tx + 12.6, by - 6.0), (tx + 13.8, by - 6.0), (tx + 12.0, by + 1.0), (tx + 10.8, by + 1.0)]), OBS_TEAL, OBS_TEAL)]
    mass(draw, body, OBS, sh=(2.0, 2.0), tone=OBS_DK, hi=(1.1, 1.1), hi_tone=OBS_EDGE, line_col=OBS_INK, gloss=(tx - 12.0, by - 7.0, 2.6, 0.9),
         patches=plates)
    _seam(draw, [(tx, by - 12.8), (tx - 1.0, by - 6.0), (tx + 0.8, by + 0.6), (tx - 0.6, by + 8.6)], 1.4, light=flare - 0.5)
    for s in (-1, 1):
        _seam(draw, [(tx + s * 3.6, by + 3.0), (tx + s * 9.0, by + 4.6), (tx + s * 15.6, by + 3.2)], 1.0)
    for (u, h, lean_, w) in ((-6.4, 7.0, -2.6, 2.4), (6.8, 6.4, 2.4, 2.3), (-12.6, 4.6, -2.8, 2.0)):
        _gh_shard(draw, (tx + u, by - 11.6 + abs(u) * 0.28), (tx + u + lean_, by - 11.6 + abs(u) * 0.28 - h), w)
    # the tail, off to one side, swinging
    wag = g.k(0.0, 0.8, -0.8, ready=1.4, strike=-1.4, walk=step * 1.6)
    tl = [(tx + 3.6, by + 4.0), (tx + 5.6 + wag * 0.6, by + 7.0), (tx + 6.0 + wag, by + 10.0)]
    mass(draw, Limb(tl, [1.5, 1.4, 1.1]), OBS, sh=None, hi=(0.5, 0.5), hi_tone=OBS_SHEEN, lw=0.9, line_col=OBS_INK)
    _gh_shard(draw, (tl[-1][0], tl[-1][1] - 0.6), (tl[-1][0] + 0.6, tl[-1][1] + 4.0), 1.4)
    for s in (-1, 1):
        lift = 2.0 if (g.walking and step * s < 0) else 0.0
        if g.ready and s < 0:
            lift = 2.2
        fx = cx + s * 11.6
        _gh_leg(draw, (tx + s * 10.8, by + 7.6), fx, base, 0, lift=lift, flare=flare)
    if g.ready:
        dust(draw, cx - 13.0, base - 0.6, k=0.4, col=(150, 140, 150), rim=(84, 76, 96))


def draw_mob_glasshorn(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _glasshorn_side(draw, g, cx, base, d)
    elif back:
        _glasshorn_back(draw, g, cx, base)
    else:
        _glasshorn_front(draw, g, cx, base)


MOB_CINDERLANDS_DRAW_FUNCTIONS = {
    'mob_salamander': draw_mob_salamander,
    'mob_hound': draw_mob_hound,
    'mob_imp': draw_mob_imp,
    'mob_glasshorn': draw_mob_glasshorn,
}


def main():
    for name, draw_func in MOB_CINDERLANDS_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
