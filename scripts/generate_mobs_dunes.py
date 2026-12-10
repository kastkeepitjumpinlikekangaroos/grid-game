#!/usr/bin/env python3
"""The mobs of the Dunes' sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, the Jackal, which is in generate_mobs_south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by eight poses, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, a family with the jackal (creatures of a desert, inked and shaded as it is) and none of
them it. Their ground is golden sand, on which anything tan, yellow or pale is nothing at all, so
where the jackal is black-backed these are a blue jewel, a black bird, a green column and a
purple barrel. Each lays its poses out itself (`mob_kit`, SPRITES.md, *A mob's own poses*), its head
a size up:

- the Scarab, of the lost city, quick and small: a beetle the size of a dog, low and round. Domed
  wing cases of lapis with a teal sheen and a gloss, a line of gold down the join and gold round the
  rim, a teal shield, a deep lapis head crowned with a fan of gold teeth like the sun's rays, amber
  eyes in a glare, two toothed forelegs held up like fists, four dark legs scuttling under it. Its
  wing cases lift and its gauzy wings buzz at idle; it rears with its rakes high and pitches forward
  scissoring them down;
- the Vulture, of the boneyard, quick and small: hunched on the ground under a cloak of black wings,
  a bald red head hung on a long bent neck out of a ruff of white down, a pickaxe of a pale hooked
  beak, a mean yellow eye, three hairs combed over its crown. It hops, its wings going up; for idle it
  spreads them wide to sun; it mantles hissing and stabs with its neck shot out;
- the Saguaro, of the mesas, slow and heavy: a great cactus that has pulled up its roots. A ribbed
  deep-green trunk as tall as the frame swollen at its top into a round head, two thick arms held up
  (one higher than the other, a bud on its tip), pale spines like stars, a face of glowing hollows
  in a scowl and a jagged grin, a pink flower on its crown, a tangle of roots for feet. It shuffles
  and hops on them, bristles with its flower bursting open, heaves both arms up and brings them down;
- the Hippo, of the oases, slow and heavy: a wet barrel of grey-purple as wide as its tile, pink
  underneath and round its eyes, ears and mouth, an enormous square muzzle, small round ears, small
  heavy-lidded eyes set high, a strand of pondweed draped over its head. It plods with its mouth
  shut, yawns at idle, and chomps: a pink cave and four ivory tusks.

None has the roster's big eye (`ms_eye`): two amber eyes in a glare, a yellow bead under a brow, a
light in a hollow, a dark bead in a pink ring under a heavy lid.

    python3 scripts/generate_mobs_dunes.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, bez as _bez, clipped, creature_setup as _setup, generate_character, glow, lit, mix, rot_pts as _rot,
    shade, stroke, xform,
)
from mob_kit import Gait, brow, dust, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself


def _turn(pts, cu, cv, deg):
    """Points of a part's own frame turned `deg` degrees about (cu, cv) in it (positive swings its front down): a
    jaw dropped open about its hinge, a wing case lifted."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cu + (u - cu) * c - (v - cv) * s, cv + (u - cu) * s + (v - cv) * c) for (u, v) in pts]


# ===================================================================
# SCARAB -- the lost city's mob: a beetle the size of a dog, low and round, lapis wing cases with
# a line of gold down the join, a big dark head crowned with a fan of gold-tipped teeth like the sun's
# rays, amber eyes that glare, two toothed forelegs held up like a boxer's fists
# ===================================================================

# Its ground is golden sand and pale flagstones, so it is the sand's opposite: lapis, with teal for
# its sheen and its shield, and the gold only inside the blue or on the dark (down the join, round the
# rim, the tips of its teeth), where the sand can't take it. The roster's Beetle is a green rhinoceros
# beetle that stands high on black legs under a great forked horn; this has no horn at all, sits on
# the ground like an upturned bowl, and is the jewel off a pharaoh's chest. A chibi of the sacred
# beetle (2026-12-10, `mob_kit`): its head a size up (`SC_K`) and crowned with the scarab's toothed
# shovel fanned out like a sun's rays, each tooth tipped in gold, two amber eyes cut down in a glare,
# mandibles that open and shut, the glossy dome of its wing cases. It scuttles on four legs, its
# forelegs up; for idle it clicks its rakes, then **its wing cases lift and its gauzy wings buzz out**;
# it rears up on its hind legs with both rakes high and its jaws open, then pitches forward, the rakes
# scissoring down across its front.
SCARAB = (44, 82, 204)
SCARAB_DK = (30, 50, 150)
SCARAB_TEAL = (36, 184, 184)
SCARAB_GOLD = (252, 206, 72)
SCARAB_GOLD_DK = (186, 122, 34)
SCARAB_SHELL = (42, 36, 76)        # the head and the legs
SCARAB_SHELL_LT = (112, 104, 176)  # their rim of light
SCARAB_HEAD = (38, 50, 124)        # the head: a deep lapis, darker than the wing cases
SCARAB_INK = (18, 14, 40)
SCARAB_EYE = (255, 168, 36)
SCARAB_EYE_HOT = (255, 236, 150)
SCARAB_WING = (232, 222, 196)      # the hind wings: gauze
SCARAB_WING_VEIN = (150, 120, 90)
SCARAB_BELLY = (60, 50, 104)       # the abdomen under the wing cases
SC_K = 1.55         # the head a size up: a scarab is read by its crown of teeth and its glare


def _sc_shell(draw, shapes, far=False, sh=(1.0, 1.0), lw=1.1, col=SCARAB_SHELL):
    """The dark shell of its head and legs as one mass, a lit rim of violet along its upper left."""
    mass(draw, shapes, shade(col, 0.6) if far else col, sh=sh, tone=SCARAB_INK, hi=None if far else (0.7, 0.7),
         hi_tone=SCARAB_SHELL_LT, line_col=SCARAB_INK, lw=lw)


def _sc_leg(draw, hip, knee, foot, far=False):
    """A walking leg: up from the hip to a knee, down to a hooked foot."""
    hook = (foot[0] + (foot[0] - knee[0]) * 0.18, foot[1] + 0.6)
    _sc_shell(draw, [Limb([hip, knee, foot], [2.6, 2.2, 1.4]), Limb([foot, hook], [1.3, 0.7])], far=far, sh=(0.5, 0.5), lw=0.9)


def _sc_rake(draw, root, elbow, tip, out, far=False, k=1.0):
    """A foreleg held up: a flat shin from the elbow to the tip, toothed along the edge `out` points away from it
    (a unit vector): what it digs with, and what it nips with."""
    parts = [Limb([root, elbow, tip], [2.0 * k, 2.6 * k, 1.6 * k])]
    for t in (0.18, 0.5, 0.82):
        x, y = elbow[0] + (tip[0] - elbow[0]) * t, elbow[1] + (tip[1] - elbow[1]) * t
        parts.append(Poly(lock(x, y, out[0] * 3.6 * k, out[1] * 3.6 * k, 1.25 * k, 0.1)))
    _sc_shell(draw, parts, far=far, sh=(0.6, 0.6), lw=1.0)


def _sc_crown(draw, at, r, angs, ln=3.4, w=1.4, far=False):
    """The crown: the scarab's toothed shovel fanned out round the rim of a head of radius `r` (an oval r x 0.88r
    about (0, 0) of `at`) like a sun's rays, at the angles `angs` (degrees, 0 forward, -90 up), in gold lined dark: one
    mass, drawn before the head, which covers their roots."""
    teeth = []
    for a in angs:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        x, y = r * c * 0.7, r * 0.88 * s * 0.7
        ll = ln + r * 0.3
        teeth.append(Poly(at([(x - s * w, y + c * w), (x + ll * c * 0.55 - s * w * 0.7, y + ll * s * 0.55 + c * w * 0.7), (x + ll * c, y + ll * s),
                              (x + ll * c * 0.55 + s * w * 0.7, y + ll * s * 0.55 - c * w * 0.7), (x + s * w, y - c * w)])))
    mass(draw, teeth, shade(SCARAB_GOLD, 0.5) if far else SCARAB_GOLD, sh=(0.7, 0.7), tone=SCARAB_GOLD_DK, hi=None, line_col=SCARAB_INK, lw=0.75)


def _sc_eye(draw, x, y, s, k=1.0, flare=1.0):
    """An amber eye cut down toward the middle of the face (`s` the outer side): a glare, a dark slit, a glint."""
    Poly([(x + s * 2.0 * k, y - 1.7 * k), (x - s * 1.8 * k, y - 0.3 * k), (x - s * 1.5 * k, y + 1.3 * k), (x + s * 0.2 * k, y + 1.8 * k),
          (x + s * 1.9 * k, y + 0.8 * k)]).draw(draw, fill=SCARAB_INK)
    Poly([(x + s * 1.5 * k, y - 1.1 * k), (x - s * 1.2 * k, y - 0.1 * k), (x - s * 1.0 * k, y + 0.9 * k), (x + s * 0.2 * k, y + 1.2 * k),
          (x + s * 1.4 * k, y + 0.5 * k)]).draw(draw, fill=SCARAB_EYE if flare <= 1.0 else mix(SCARAB_EYE, SCARAB_EYE_HOT, min(1.0, flare - 1.0)))
    Ell(x + s * 0.1 * k, y + 0.3 * k, 0.45 * k, 0.75 * k).draw(draw, fill=SCARAB_INK)
    Ell(x + s * 0.8 * k, y - 0.3 * k, 0.4 * k, 0.4 * k).draw(draw, fill=SCARAB_EYE_HOT)
    # the ridge over it, lit: drawn down toward the middle it is the glare
    stroke(draw, [(x + s * 2.4 * k, y - 2.6 * k), (x - s * 2.0 * k, y - 0.9 * k)], 0.7 * k, SCARAB_SHELL_LT)


def _sc_mandible(draw, at, root, gape, s=1.0, far=False):
    """A mandible from `root` in the head's frame, curving forward and hooking in; `gape` swings it open."""
    pts = _turn([root, (root[0] + 1.8, root[1] + 0.9), (root[0] + 3.2, root[1] + 0.4), (root[0] + 3.4, root[1] - 0.8)], root[0], root[1],
                gape * 26.0 * s)
    _sc_shell(draw, Limb(at(pts), [1.2, 1.0, 0.7, 0.3]), far=far, sh=None, lw=0.7)


def _sc_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, flare=1.0):
    """The head in profile about (hx, hy), facing `d`: a round dark head, its crown of teeth fanned up and forward
    and tipped in gold, the amber eye in its glare, the mandibles under its front (`gape` opens them)."""
    at = frame_at(hx, hy, d * tilt, d, k)
    _sc_mandible(draw, at, (3.0, 1.8), gape, s=-1.0, far=True)
    _sc_crown(draw, at, 4.8, (-118.0, -88.0, -58.0, -28.0, 2.0), ln=3.0, w=1.75)
    (gx, gy), = at([(-1.6, -2.4)])
    _sc_shell(draw, [Poly(at(oval(0.0, 0.0, 4.8, 4.2)))], sh=(1.1, 1.0), lw=1.1, col=SCARAB_HEAD)
    gl = draw.sub()
    Ell(gx, gy, 1.6 * k, 0.8 * k).draw(gl, fill=SCARAB_SHELL_LT + (170,))
    draw.merge(gl)
    (ex, ey), = at([(1.4, -0.6)])
    _sc_eye(draw, ex, ey, -d, k * 0.95, flare)
    _sc_mandible(draw, at, (2.6, 2.6), gape, s=1.0)
    return at


def _sc_dome_side(at, lift=0.0):
    """The near wing case in profile, lifted `lift` degrees about its hinge at the shield: its outline, its far edge
    (the join, seen as a sliver of gold over the top), its sheen and its rim, as shapes of the body's frame."""
    hinge = (4.4, -13.6)
    dome = spline([(-16.6, -5.4), (-15.6, -12.0), (-10.6, -18.6), (-3.0, -20.6), (4.0, -18.4), (7.4, -12.6), (6.6, -5.8), (0.0, -4.2),
                   (-9.0, -4.0)], n=4)
    join = spline([(-15.0, -13.4), (-10.0, -19.6), (-3.0, -21.6), (4.4, -19.2), (4.6, -17.0), (-3.0, -19.2), (-10.0, -17.6), (-14.6, -11.6)], n=3)
    sheen = spline([(-12.0, -14.0), (-7.0, -17.6), (-1.0, -18.0), (-5.0, -15.6), (-10.6, -11.6)], n=3)
    rim = [(-16.6, -5.4), (-9.0, -4.0), (0.0, -4.2), (6.6, -5.8), (6.4, -7.6), (0.0, -6.2), (-9.0, -6.0), (-15.8, -7.4)]

    def up(pts):
        return Poly(at(_turn([(u * 0.86 - 1.0, v * 0.86) for (u, v) in pts], hinge[0], hinge[1], lift)))

    return up(dome), up(join), up(sheen), up(rim)


def _sc_wing(draw, at, hinge, spread, far=False):
    """A hind wing of gauze unfolded from under the lifted case: a long leaf up and back from `hinge`, veined, a
    little see-through. `spread` 0 to 1."""
    if spread <= 0.05:
        return
    a = math.radians(-150.0 + 40.0 * (1.0 - spread) + (10.0 if far else 0.0))
    ln = 16.0 * spread
    c, s = math.cos(a), math.sin(a)
    tip = (hinge[0] + c * ln, hinge[1] + s * ln)
    nx, ny = -s, c
    pts = spline([hinge, (hinge[0] + c * ln * 0.4 + nx * 4.2, hinge[1] + s * ln * 0.4 + ny * 4.2), tip,
                  (hinge[0] + c * ln * 0.55 - nx * 2.6, hinge[1] + s * ln * 0.55 - ny * 2.6)], n=4)
    layer = draw.sub()
    mass(layer, Poly(at(pts)), shade(SCARAB_WING, 0.4) if far else SCARAB_WING, sh=(0.6, 0.6), hi=None, lw=0.8, line_col=SCARAB_WING_VEIN)
    for t in (0.35, 0.7):
        stroke(layer, at([hinge, (hinge[0] + c * ln * 0.9 + nx * (2.4 - t * 3.2), hinge[1] + s * ln * 0.9 + ny * (2.4 - t * 3.2))]), 0.45,
               SCARAB_WING_VEIN)
    layer._img.putalpha(layer._img.getchannel("A").point(lambda v: int(v * 0.86)))
    draw.merge(layer)


def _scarab_side(draw, g, cx, base, d):
    step = g.step
    lean = g.k(0.0, -1.0, -3.0, ready=-13.0, strike=6.0, walk=step * 1.4)
    rise = g.k(0.0, walk=(1.0 if g.passing else 0.0), strike=0.6)
    bx = cx - d * 2.6
    fwd = g.k(0.0, ready=-1.4, strike=1.0)
    pu = -11.0          # the body pivots about its hind feet
    body = frame_at(bx + d * (pu + fwd), base - rise, d * lean, d)

    def at(pts):
        return body([(u - pu, v) for (u, v) in pts])

    lift = g.k(0.0, 8.0, 36.0, ready=6.0, strike=0.0)
    spread = g.k(0.0, 0.15, 1.0)
    flare = g.k(1.0, 1.0, 1.1, ready=1.6, strike=1.4)

    def leg(i, near):
        hip_u = (1.0, -7.0)[i]
        ph = (1.0 if i == 0 else -1.0) * (1.0 if near else -1.0)
        sw = step * ph if g.walking else 0.0
        lft = 1.5 if sw > 0 else 0.0
        off, up = (0.0, 0.0) if near else (2.6, 1.0)
        brace = g.k(0.0, ready=(-1.6 if i == 1 else 1.4), strike=(-2.2 if i == 1 else 1.6))
        (hx, hy), = at([(hip_u + off, -5.4)])
        ku = hip_u + off + (3.2, -3.4)[i] + sw * 1.2 + brace * 0.5
        fu = hip_u + off + (5.8, -6.6)[i] + sw * 2.4 + brace
        knee = (bx + d * ku, min(hy - 2.0, base - 8.4 - up - lft * 0.5))
        foot = (bx + d * fu, base - 1.0 - up - lft)
        _sc_leg(draw, (hx, hy), knee, foot, far=not near)

    # the rakes: raised before the face like a boxer's fists, nipping in turn as it scuttles; flung up high and wide
    # as it rears; scissored down across its front as it strikes
    nip = step if g.walking else 0.0
    click = g.k(0.0, 1.0, 0.0)

    def rake(near):
        s = 1.0 if near else -1.0
        n = nip * s + click * s * 0.8
        if g.ready:
            root, elbow, tip = (10.4, -6.0), (14.6, -12.0), ((14.6, -22.0) if near else (18.0, -20.4))
        elif g.strike:
            root, elbow, tip = (11.0, -5.6), (17.0, -5.4), ((22.4, -4.2) if near else (21.6, -10.4))
        else:
            root, elbow, tip = ((10.6, -4.4), (16.0, -2.8), (20.6 - n * 0.6, -8.8 - n * 2.0)) if near else \
                ((11.4, -6.6), (15.6, -8.4), (19.4 + n * 0.6, -14.6 - n * 1.8))
        if not near:
            root, elbow, tip = (root[0] + 1.0, root[1] - 0.6), (elbow[0] + 1.0, elbow[1] - 0.6), (tip[0] + 0.8, tip[1] - 0.4)
        pts = at([root, elbow, tip])
        ex, ey = pts[2][0] - pts[1][0], pts[2][1] - pts[1][1]
        ln = math.hypot(ex, ey) or 1.0
        ox, oy = -ey / ln, ex / ln          # the teeth along the shin's upper edge
        if oy > 0:
            ox, oy = -ox, -oy
        _sc_rake(draw, pts[0], pts[1], pts[2], (ox, oy), far=not near)

    leg(0, False)
    leg(1, False)
    rake(False)
    # the abdomen under the case, seen as the case lifts; the far wing beyond it
    if lift > 12.0:
        mass(draw, Poly(at(oval(-4.6, -8.6, 10.0, 5.6))), SCARAB_BELLY, sh=(1.0, 1.0), hi=None, lw=1.0, line_col=SCARAB_INK)
        for u in (-9.4, -5.6, -1.8):
            stroke(draw, at([(u, -13.4), (u - 0.6, -4.4)]), 0.6, SCARAB_INK)
        _sc_wing(draw, at, (4.4, -13.6), spread, far=True)
    leg(0, True)
    leg(1, True)
    # the shield: teal, a gold collar where it meets the case
    pron = Poly(at(spline([(3.6, -5.2), (2.8, -11.4), (6.2, -15.0), (10.4, -13.6), (12.0, -9.0), (10.4, -4.6)], n=4)))
    collar = Poly(at([(1.6, -4.0), (1.4, -12.0), (4.6, -16.4), (6.4, -15.8), (4.4, -11.0), (5.0, -4.0)]))
    (px_, py_), = at([(7.0, -12.4)])
    mass(draw, pron, SCARAB_TEAL, sh=(1.0, 1.0), hi=(0.8, 0.8), patches=[(collar, SCARAB_GOLD, SCARAB_GOLD_DK)], gloss=(px_, py_, 1.6, 0.9), lw=1.2,
         line_col=SCARAB_INK)
    dome, join, sheen, rim = _sc_dome_side(at, lift)
    (gx, gy), = at(_turn([(-6.4, -14.8)], 4.4, -13.6, lift))
    mass(draw, dome, SCARAB, sh=(1.6, 1.6), hi=(1.1, 1.1), tone=SCARAB_DK, line_col=SCARAB_INK, gloss=(gx, gy, 3.0, 1.5),
         patches=[(sheen, SCARAB_TEAL, shade(SCARAB_TEAL, 1.4)), (join, SCARAB_GOLD, SCARAB_GOLD_DK), (rim, SCARAB_GOLD, SCARAB_GOLD_DK)])
    if lift > 12.0:
        _sc_wing(draw, at, (4.4, -13.6), spread * 0.92)
        if g.t == 2:
            for (u, v) in ((-13.0, -27.0), (-16.0, -22.6)):
                stroke(draw, at([(u, v), (u - 2.4, v + 1.2)]), 0.8, SCARAB_WING_VEIN)
    # the head, big and low before the shield: its crown of teeth, its glare, its mandibles
    tilt = g.k(0.0, 4.0, -6.0, ready=-8.0, strike=8.0, walk=step * 2.0)
    gape = g.k(0.2, 0.2, 0.6, ready=1.0, strike=0.1, walk=0.3 if step > 0 else 0.1)
    (hx, hy), = at([(13.2, -8.6)])
    _sc_head_side(draw, g, hx, hy, d, tilt + lean, SC_K, gape, flare)
    rake(True)
    if g.strike:
        (sx, sy), = at([(23.0, -6.6)])
        snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.6, col=(255, 244, 200), rim=SCARAB_GOLD_DK)
    if g.ready:
        dust(draw, bx - d * 12.0, base - 0.6, k=0.42, col=(232, 210, 150), rim=(170, 136, 80))


def _sc_dome_top(cx, cy, rx, ry, bottom, s_open=0.0, side=0):
    """A wing case seen from in front or behind: the half of the dome on `side` (-1 left, 1 right), its foot `bottom`
    under its middle, swung out about its root on the join by `s_open` degrees."""
    pts = arc_pts(cx, cy, rx, ry, 270, 270 + side * 90, 12) + arc_pts(cx, cy, rx, bottom, 270 + side * 90, 270 + side * 180, 10)[1:]
    pts = [(cx, cy - ry)] + pts + [(cx, cy + bottom)]
    return _rot(pts, cx, cy - ry * 0.6, s_open * side)


def _scarab_front(draw, g, cx, base):
    step = g.step
    cx = cx + (step * 1.3 if g.walking else 0.0)      # the scuttle sways it from side to side
    up = g.k(0.0, 0.0, 0.4, ready=3.2, strike=-1.0, walk=(0.9 if g.passing else 0.0))
    by = base - up
    tilt = g.k(0.0, walk=step * 4.5, strike=0.0)
    flare = g.k(1.0, 1.0, 1.1, ready=1.6, strike=1.4)
    lift = g.k(0.0, 6.0, 34.0)
    spread = g.k(0.0, 0.15, 1.0)

    def P(pts):
        return Poly(_rot(pts, cx, by - 9.0, tilt))

    def at1(x, y):
        return _rot([(x, y)], cx, by - 9.0, tilt)[0]

    # the legs beyond, out to the sides
    for s in (-1, 1):
        sw = step * s if g.walking else 0.0
        lft = 1.4 if sw > 0 else 0.0
        _sc_leg(draw, at1(cx + s * 10.6, by - 13.4), (cx + s * (16.4 + sw * 1.0), base - 15.4 - lft * 0.6), (cx + s * (18.6 + sw * 1.8), base - 7.4 - lft * 1.6),
                far=True)
    # the wing cases, a dome behind; lifted and parted at idle's peak with the gauze fanned out either side
    cy = by - 17.8
    if lift > 8.0:
        mass(draw, P(oval(cx, cy + 1.0, 11.4, 7.6)), SCARAB_BELLY, sh=(1.0, 1.0), hi=None, lw=1.0, line_col=SCARAB_INK)
        for s in (-1, 1):
            wing = spline([(cx + s * 3.0, cy - 7.0), (cx + s * 12.0, cy - 14.0 - spread * 3.0), (cx + s * (13.0 + spread * 9.0), cy - 9.0 - spread * 6.0),
                           (cx + s * 9.0, cy - 4.0)], n=4)
            mass(draw, P(wing), SCARAB_WING, sh=(0.6, 0.6), hi=None, lw=0.8, line_col=SCARAB_WING_VEIN)
            stroke(draw, _rot([(cx + s * 3.6, cy - 6.6), (cx + s * (12.0 + spread * 7.0), cy - 10.4 - spread * 5.0)], cx, by - 9.0, tilt), 0.45,
                   SCARAB_WING_VEIN)
    for s in (-1, 1):
        half = _sc_dome_top(cx, cy, 15.0, 10.8, 5.0, lift, s)
        sheen = spline([(cx + s * 3.0, cy - 7.0), (cx + s * 9.6, cy - 5.6), (cx + s * 11.4, cy - 1.4), (cx + s * 7.6, cy - 3.6)], n=3)
        sheen = _rot(sheen, cx, cy - 9.2 * 0.6, lift * s)
        rim = _rot([(cx + s * 14.4, cy + 0.0), (cx + s * 12.0, cy + 3.6), (cx, cy + 4.8), (cx, cy + 2.8), (cx + s * 11.0, cy + 1.6),
                    (cx + s * 12.6, cy - 1.0)], cx, cy - 9.2 * 0.6, lift * s)
        gx, gy = _rot([(cx + s * 6.0, cy - 6.2)], cx, cy - 5.5, lift * s)[0]
        mass(draw, P(half), SCARAB, sh=(1.6, 1.6), hi=(1.1, 1.1), tone=SCARAB_DK, line_col=SCARAB_INK, gloss=(gx, gy, 2.6, 1.3) if s < 0 else None,
             patches=[(P(sheen), SCARAB_TEAL, shade(SCARAB_TEAL, 1.4)), (P(rim), SCARAB_GOLD, SCARAB_GOLD_DK)])
    if lift <= 8.0:
        stroke(draw, _rot([(cx, cy - 9.0), (cx, cy + 3.6)], cx, by - 9.0, tilt), 1.5, SCARAB_GOLD)
    elif g.t == 2:
        for s in (-1, 1):
            stroke(draw, [(cx + s * 23.0, cy - 13.0), (cx + s * 25.0, cy - 15.0)], 0.8, SCARAB_WING_VEIN)
    # the legs near, out to the sides under the shield
    for s in (-1, 1):
        sw = -step * s if g.walking else 0.0
        lft = 1.4 if sw > 0 else 0.0
        brace = g.k(0.0, ready=1.2, strike=1.6)
        _sc_leg(draw, at1(cx + s * 8.6, by - 9.4), (cx + s * (14.6 + brace + sw * 0.8), base - 11.0 - lft * 0.6), (cx + s * (17.0 + sw * 1.8 + brace), base - 1.4 - lft * 1.6))
    # the shield: teal, a collar of gold along its top
    py = by - 12.2
    collar = P([(cx - 12.0, py - 8.0), (cx + 12.0, py - 8.0), (cx + 10.0, py - 2.4), (cx, py - 4.2), (cx - 10.0, py - 2.4)])
    mass(draw, P(oval(cx, py, 9.6, 5.6)), SCARAB_TEAL, sh=(1.0, 1.0), hi=(0.8, 0.8), patches=[(collar, SCARAB_GOLD, SCARAB_GOLD_DK)],
         gloss=(cx - 3.6, py - 2.0, 1.8, 0.9), lw=1.2, line_col=SCARAB_INK)
    # the head, nearest, a size up and coming nearer as it strikes; its crown of teeth fanned up round its brow
    k = SC_K * g.k(0.84, strike=0.94)
    hx, hy = cx + tilt * 0.2, by - 7.0 + g.k(0.0, 0.4, -0.6, ready=-2.2, strike=1.2)
    gape = g.k(0.2, 0.2, 0.6, ready=1.0, strike=0.1, walk=0.4 if step > 0 else 0.15)

    def H(u, v):
        return (hx + u * k, hy + v * k)

    for s in (-1, 1):
        a = s * gape * 22.0
        pts = _rot([H(s * 1.8, 2.4), H(s * 2.6, 3.6), H(s * 1.6, 4.6), H(s * 0.3, 4.4)], H(s * 1.8, 2.4)[0], H(s * 1.8, 2.4)[1], a)
        _sc_shell(draw, Limb(pts, [1.3 * k, 1.1 * k, 0.8 * k, 0.4 * k]), sh=None, lw=0.8)
    _sc_crown(draw, lambda pts: [H(u, v) for (u, v) in pts], 5.6, (-162.0, -126.0, -90.0, -54.0, -18.0), ln=3.0, w=1.75)
    _sc_shell(draw, [Poly([H(u, v) for (u, v) in oval(0.0, 0.0, 5.6, 4.4)])], sh=(1.1, 1.0), lw=1.1, col=SCARAB_HEAD)
    for s in (-1, 1):
        _sc_eye(draw, *H(s * 2.7, -0.2), s, k * 0.92, flare)
    # the rakes, held up either side of the face like fists; high and wide as it rears; crossed before its face as it
    # strikes
    for s in (-1, 1):
        n = (step * s if g.walking else 0.0) + g.k(0.0, 1.0, 0.0) * s
        if g.ready:
            root, elbow, tip = (cx + s * 7.4, by - 8.0), (cx + s * 13.0, by - 13.4), (cx + s * 13.4, by - 24.0)
        elif g.strike:
            root, elbow, tip = (cx + s * 7.0, by - 7.0), (cx + s * 11.0, by - 4.0), (cx - s * 3.0, by - 3.6)
        else:
            root, elbow, tip = (cx + s * 7.0, by - 7.0), (cx + s * 11.6, by - 6.0), (cx + s * 10.6, by - 15.0 - n * 1.8)
        out = (s * 0.95, -0.3) if not g.strike else (0.0, -1.0)
        _sc_rake(draw, root, elbow, tip, out)
    if g.strike:
        snap(draw, hx, hy + 2.2 * k, 90.0, r=2.4, col=(255, 244, 200), rim=SCARAB_GOLD_DK)
    if g.ready:
        dust(draw, cx + 9.0, base - 0.4, k=0.42, col=(232, 210, 150), rim=(170, 136, 80))


def _scarab_back(draw, g, cx, base):
    step = g.step
    cx = cx + (step * 1.3 if g.walking else 0.0)      # the scuttle sways it from side to side
    up = g.k(0.0, 0.0, 0.4, ready=2.6, strike=-0.8, walk=(0.9 if g.passing else 0.0))
    by = base - up
    tilt = g.k(0.0, walk=step * 4.5)
    lift = g.k(0.0, 6.0, 38.0)
    spread = g.k(0.0, 0.15, 1.0)

    def R(pts):
        return _rot(pts, cx, by - 9.0, tilt)

    # beyond: the head's crown of teeth over the shield, the rakes up either side
    hx, hy = cx, by - 22.6 + g.k(0.0, 0.4, -0.4, ready=-3.6, strike=-1.6)
    _sc_crown(draw, lambda pts: [(hx + u * SC_K, hy + v * SC_K) for (u, v) in pts], 5.0, (-162.0, -126.0, -90.0, -54.0, -18.0), ln=3.0, w=1.75)
    _sc_shell(draw, [Poly([(hx + u * SC_K, hy + v * SC_K) for (u, v) in oval(0.0, 0.0, 5.0, 3.6)])], far=True, sh=None, lw=1.0, col=SCARAB_HEAD)
    if g.strike:
        snap(draw, hx, hy - 7.0, -90.0, r=2.4, col=(255, 244, 200), rim=SCARAB_GOLD_DK)
    for s in (-1, 1):
        n = (step * s if g.walking else 0.0) + g.k(0.0, 1.0, 0.0) * s
        if g.ready:
            root, elbow, tip = (cx + s * 7.4, by - 18.0), (cx + s * 13.2, by - 23.0), (cx + s * 13.4, by - 33.0)
        elif g.strike:
            root, elbow, tip = (cx + s * 7.0, by - 18.4), (cx + s * 11.0, by - 24.4), (cx + s * 3.0, by - 30.0)
        else:
            root, elbow, tip = (cx + s * 7.4, by - 17.6), (cx + s * 13.0, by - 19.6), (cx + s * 13.4, by - 27.0 - n * 1.6)
        _sc_rake(draw, root, elbow, tip, (s * 0.95, -0.3), far=True)
    pron = R(arc_pts(cx, by - 17.0, 10.4, 6.0, 180, 360, 16) + arc_pts(cx, by - 17.0, 10.4, 3.0, 0, 180, 10)[1:-1])
    mass(draw, Poly(pron), SCARAB_TEAL, sh=(1.0, 1.0), hi=(0.8, 0.8), lw=1.2, line_col=SCARAB_INK)
    for s in (-1, 1):
        sw = step * s if g.walking else 0.0
        lft = 1.4 if sw > 0 else 0.0
        _sc_leg(draw, R([(cx + s * 11.0, by - 13.0)])[0], (cx + s * (17.0 + sw * 1.0), base - 15.6 - lft * 0.6),
                (cx + s * (20.4 + sw * 1.8), base - 7.6 - lft * 1.6), far=True)
        _sc_leg(draw, R([(cx + s * 9.0, by - 6.4)])[0], (cx + s * (15.6 - sw * 1.0), base - 9.6), (cx + s * (18.6 - sw * 1.8), base - 1.0 - (2.2 if sw < 0 else 0.0)))
    # the wing cases, nearest: the join down the middle in gold, a rim of gold, the sheen; parted and lifted at idle's
    # peak over the dark abdomen, the gauze fanned out
    cy = by - 10.4
    if lift > 8.0:
        mass(draw, Poly(R(oval(cx, cy + 1.6, 11.6, 8.4))), SCARAB_BELLY, sh=(1.0, 1.0), hi=None, lw=1.0, line_col=SCARAB_INK)
        for v in (-2.0, 2.0, 6.0):
            stroke(draw, R([(cx - 9.0, cy + v), (cx + 9.0, cy + v)]), 0.6, SCARAB_INK)
        for s in (-1, 1):
            wing = spline([(cx + s * 2.0, cy - 8.0), (cx + s * 11.0, cy - 15.0 - spread * 4.0), (cx + s * (13.0 + spread * 9.0), cy - 10.0 - spread * 6.0),
                           (cx + s * 8.0, cy - 4.0)], n=4)
            mass(draw, Poly(R(wing)), SCARAB_WING, sh=(0.6, 0.6), hi=None, lw=0.8, line_col=SCARAB_WING_VEIN)
    for s in (-1, 1):
        half = _sc_dome_top(cx, cy, 14.6, 10.6, 8.4, lift, s)
        sheen = _rot(spline([(cx + s * 3.4, cy - 8.4), (cx + s * 9.6, cy - 7.0), (cx + s * 12.0, cy - 1.0), (cx + s * 8.0, cy - 3.6)], n=3), cx,
                     cy - 6.4, lift * s)
        rim = _rot([(cx + s * 15.0, cy - 2.0), (cx + s * 12.6, cy + 6.4), (cx, cy + 9.4), (cx, cy + 7.2), (cx + s * 11.2, cy + 4.6), (cx + s * 13.0, cy - 2.4)],
                   cx, cy - 6.4, lift * s)
        gx, gy = _rot([(cx + s * 6.4, cy - 6.4)], cx, cy - 6.4, lift * s)[0]
        mass(draw, Poly(R(half)), SCARAB, sh=(1.6, 1.6), hi=(1.1, 1.1), tone=SCARAB_DK, line_col=SCARAB_INK, gloss=(gx, gy, 2.8, 1.5) if s < 0 else None,
             patches=[(Poly(R(sheen)), SCARAB_TEAL, shade(SCARAB_TEAL, 1.4)), (Poly(R(rim)), SCARAB_GOLD, SCARAB_GOLD_DK)])
    if lift <= 8.0:
        stroke(draw, R([(cx, cy - 10.4), (cx, cy + 8.6)]), 1.6, SCARAB_GOLD)
    elif g.t == 2:
        for s in (-1, 1):
            stroke(draw, [(cx + s * 23.0, cy - 14.0), (cx + s * 25.0, cy - 16.0)], 0.8, SCARAB_WING_VEIN)
    if g.ready:
        dust(draw, cx - 9.0, base - 0.4, k=0.42, col=(232, 210, 150), rim=(170, 136, 80))


def draw_mob_scarab(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _scarab_side(draw, g, cx, base, d)
    elif back:
        _scarab_back(draw, g, cx, base)
    else:
        _scarab_front(draw, g, cx, base)


# ===================================================================
# VULTURE -- the boneyard's mob: hunched on the ground under a cloak of black wings, a bald red head
# on a long bent neck out of a ruff of white down, a great pale hooked beak, three hairs combed over
# ===================================================================

# Its ground is golden sand strewn with white bones, so nothing of it is tan and the only white
# on it is ringed in black: the body and the flight feathers are the darkest things in the
# boneyard, the wings' shoulders a dark brown over them, and the head is the one hot point. It is
# kept apart from the roster's birds by its build as much as its colours: the Raptor is a bald
# eagle standing upright, white-headed and brown, the Hawk a slate falcon; this is a black cloak
# with its shoulders up round its ears, the head hung out of a white collar on a bare red neck.
# It hops: both feet leave the ground and the wings go up. A chibi of a vulture (2026-12-10,
# `mob_kit`): its bald head a size up (`VULT_K`) and creased, a mean yellow eye under a heavy brow, a
# beak like a pickaxe, the ruff a scruff of down, the wings' long primaries splayed like fingers and
# ragged, and **three hairs combed over its bald crown**. It hops (crouched to spring with its wings
# half up, aloft with them up over its back and its feet tucked, landing with them spread); for idle it
# looks round, then **spreads its wings wide to sun them**, a black cross on the sand; it mantles,
# hunched with its wings up and its neck drawn back hissing, and stabs, the neck shot out and the beak
# open.
VULT = (62, 48, 60)
VULT_DK = (38, 28, 40)
VULT_WING = (98, 70, 66)
VULT_FLIGHT = (46, 36, 54)
VULT_HEAD = (232, 88, 98)
VULT_HEAD_DK = (184, 52, 74)
VULT_RUFF = (250, 246, 238)
VULT_RUFF_DK = (196, 188, 200)
VULT_BEAK = (246, 226, 168)
VULT_HOOK = (96, 80, 88)
VULT_EYE = (255, 220, 60)
VULT_FOOT = (160, 158, 174)
VULT_INK = (24, 16, 26)
VULT_MOUTH = (150, 36, 56)
VULT_K = 1.4        # the head a size up: a vulture is read by its bald head and its beak


def _vt_feather(cx, cy, ang, ln, w):
    """A flight feather from (cx, cy) along `ang` (degrees, y down), `ln` long, `w` either side: a long blunt blade
    with a ragged tip."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    nx, ny = -s, c
    tip = (cx + c * ln, cy + s * ln)
    return Poly([(cx + nx * w, cy + ny * w), (cx + c * ln * 0.7 + nx * w * 1.05, cy + s * ln * 0.7 + ny * w * 1.05),
                 (tip[0] + nx * w * 0.5 - c * 0.6, tip[1] + ny * w * 0.5 - s * 0.6), (tip[0] + nx * w * 0.1, tip[1] + ny * w * 0.1),
                 (tip[0] - nx * w * 0.5, tip[1] - ny * w * 0.5), (cx + c * ln * 0.7 - nx * w * 0.9, cy + s * ln * 0.7 - ny * w * 0.9),
                 (cx - nx * w, cy - ny * w)])


def _vt_wing(draw, at, shoulder, wa, hand, fan, sec, z=1.0, far=False, mirror=1.0, flen=1.0):
    """A wing from `shoulder` (points of `at`'s frame): its arm out along `wa` (degrees, y down) to the wrist, five
    primaries fanned about `hand` by `fan` from the wrist (the fingers), four secondaries along the arm hanging along
    `sec`; the flight feathers black, the arm's coverts a dark brown over them, scalloped. `mirror` flips the angles
    across the upright for the left of a front or back view."""
    def ang(a):
        return a if mirror > 0 else 180.0 - a

    sx, sy = shoulder
    wa_, hand_, sec_ = ang(wa), ang(hand), ang(sec)
    L = 9.0 * z
    wx, wy = sx + math.cos(math.radians(wa_)) * L, sy + math.sin(math.radians(wa_)) * L
    feathers = []
    for i in range(5):
        a = hand_ + (i - 2) * fan / 2.0 * (1 if mirror > 0 else -1)
        feathers.append(_vt_feather(wx, wy, a, (10.4 - abs(i - 1.4) * 0.9) * z * flen, 1.45 * z))
    for i in range(4):
        t = 0.25 + i * 0.25
        px, py = sx + (wx - sx) * t, sy + (wy - sy) * t
        feathers.append(_vt_feather(px, py, sec_ + (i - 1.5) * 4.0 * mirror, (7.4 - i * 0.2) * z * flen, 1.7 * z))
    arm = Limb([(sx, sy), (wx, wy)], [3.2 * z, 2.6 * z])
    shapes = [Poly(at(f.pts)) for f in feathers] + [Poly(at(arm.pts))]
    mass(draw, shapes, shade(VULT_FLIGHT, 0.5) if far else VULT_FLIGHT, sh=(1.0, 1.0), tone=VULT_DK, hi=None if far else (0.7, 0.7),
         hi_tone=(110, 100, 128), line_col=VULT_INK, lw=1.0)
    # the coverts: a cape of brown over the arm, its edge scalloped toward the secondaries
    cov = [Limb([(sx, sy), (wx, wy)], [4.8 * z, 3.4 * z])]
    cl = 4.6 * z * (1.0 + (flen - 1.0) * 0.8)
    for i in range(4):
        t = 0.12 + i * 0.26
        px, py = sx + (wx - sx) * t, sy + (wy - sy) * t
        cov.append(Poly(lock(px, py, math.cos(math.radians(sec_)) * cl, math.sin(math.radians(sec_)) * cl, 2.2 * z, 0.3)))
    mass(draw, [Poly(at(c.pts)) for c in cov], shade(VULT_WING, 0.5) if far else VULT_WING, sh=(0.9, 0.9), hi=None if far else (0.7, 0.7),
         line_col=VULT_INK, lw=0.9)


def _vt_eye(draw, x, y, s, k=1.0, wide=0.0):
    """A small yellow eye with a dark pupil under a heavy dark brow drawn down toward the beak (`s` the beak's side)."""
    Ell(x, y, 1.5 * k, (1.35 + wide * 0.3) * k).draw(draw, fill=VULT_INK)
    Ell(x, y, 1.15 * k, (1.0 + wide * 0.3) * k).draw(draw, fill=VULT_EYE)
    Ell(x + s * 0.2 * k, y + 0.1 * k, 0.5 * k, 0.6 * k).draw(draw, fill=VULT_INK)
    Ell(x - s * 0.4 * k, y - 0.4 * k, 0.3 * k, 0.3 * k).draw(draw, fill=(255, 255, 240))
    brow(draw, x - s * 2.2 * k, y - 2.4 * k + wide * 0.5, x + s * 2.4 * k, y - 0.8 * k + wide * 0.5, 1.2 * k, 0.45 * k, VULT_INK)


def _vt_hairs(draw, pts, k=1.0):
    """The three hairs combed over its crown, each a thin dark curl."""
    for p in pts:
        stroke(draw, p, 0.55 * k, VULT_INK)


def _vt_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, wide=0.0):
    """The head in profile about (hx, hy), facing `d`: bald and red, creased behind the eye, the pickaxe of a beak
    (pale, a dark hook, the lower mandible on a hinge opened by `gape`), the eye under its brow, three hairs."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (1.6, 1.4)
    a = math.radians(gape * 28.0)
    c, s = math.cos(a), math.sin(a)

    def turn(pts):
        return [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s, hinge[1] + (u - hinge[0]) * s + (v - hinge[1]) * c) for (u, v) in pts]

    if gape > 0.15:
        mass(draw, Poly(at([(1.6, 0.6), (8.6, 0.8)] + turn([(8.0, 2.0), (2.0, 2.4)]))), VULT_MOUTH, sh=None, hi=None, lw=0.6, line_col=VULT_INK)
    lower = Poly(at(turn(spline([(1.6, 1.2), (6.6, 1.6), (8.4, 1.8), (6.4, 2.8), (1.8, 2.6)], n=3))))
    mass(draw, lower, VULT_BEAK, sh=(0.0, 0.6), hi=None, lw=0.8, line_col=VULT_INK)
    head = Poly(at(oval(0.0, -0.4, 4.2, 3.9)))
    creases = [at([(-2.6, -1.4), (-1.4, 0.2), (-2.2, 1.8)]), at([(-0.6, 1.6), (0.6, 2.6)])]
    (gx, gy), = at([(-1.2, -2.6)])
    mass(draw, head, VULT_HEAD, sh=(1.1, 1.0), tone=VULT_HEAD_DK, hi=(0.8, 0.8), line_col=VULT_INK, lw=1.1, gloss=(gx, gy, 1.5 * k, 0.8 * k))
    for cr in creases:
        stroke(draw, cr, 0.45 * k, VULT_HEAD_DK)
    upper = Poly(at(spline([(1.4, -2.4), (5.2, -2.2), (8.6, -0.8), (10.2, 1.6), (9.8, 3.8), (8.8, 2.2), (6.0, 1.4), (1.6, 1.4)], n=3)))
    hook = Poly(at([(8.0, -4.0), (12.0, -4.0), (12.0, 6.0), (7.6, 6.0)]))
    mass(draw, upper, VULT_BEAK, sh=(0.6, 0.6), hi=None, lw=0.9, line_col=VULT_INK, patches=[(hook, VULT_HOOK, shade(VULT_HOOK, 0.8))])
    (nx_, ny_), = at([(4.6, -1.0)])
    Ell(nx_, ny_, 0.6 * k, 0.35 * k).draw(draw, fill=VULT_INK)
    (ex, ey), = at([(0.6, -1.2)])
    _vt_eye(draw, ex, ey, d, k * 0.9, wide)
    _vt_hairs(draw, [at([(-1.0, -4.2), (0.6, -5.8), (2.6, -5.2)]), at([(-2.2, -3.8), (-1.4, -6.2), (0.4, -6.6)]), at([(-3.2, -3.0), (-3.0, -5.6), (-1.6, -6.4)])],
              k)
    return at


def _vt_ruff(draw, cx, cy, rx, ry, n=7, far=False):
    """The ruff of white down round the root of the neck: a scruff of locks round an oval."""
    shapes = [Ell(cx, cy, rx, ry)]
    for i in range(n):
        a = math.radians(200.0 + i * (140.0 / (n - 1)) - 180.0 + 90.0)
        x, y = cx + math.cos(a) * rx * 0.8, cy + math.sin(a) * ry * 0.8
        shapes.append(Poly(lock(x, y, math.cos(a) * 2.4, math.sin(a) * 2.4 + 0.6, 1.5, 0.3)))
    mass(draw, shapes, VULT_RUFF, sh=(0.9, 0.9), tone=VULT_RUFF_DK, hi=None, line_col=VULT_INK, lw=1.0)


def _vt_foot(draw, x, y, d=0, far=False, tuck=0.0):
    """A grey foot from its ankle at (x, y): three toes spread forward, one back; `tuck` curls them in."""
    col = shade(VULT_FOOT, 1.0) if far else VULT_FOOT
    if d:
        toes = [Limb([(x, y), (x + d * (4.2 - tuck * 2.0), y + 1.2 - tuck * 0.4)], [1.2, 0.9]),
                Limb([(x, y), (x + d * (3.0 - tuck * 1.4), y + 2.0 - tuck * 0.6)], [1.2, 0.9]),
                Limb([(x, y), (x - d * (2.2 - tuck * 1.0), y + 1.6)], [1.1, 0.8])]
    else:
        toes = [Limb([(x, y), (x + kk * (2.6 - tuck), y + 1.9 - abs(kk) * 0.5 - tuck * 0.6)], [1.2, 0.9]) for kk in (-1, 0, 1)]
    mass(draw, toes, col, sh=None, hi=None, line_col=VULT_INK, lw=0.8)


# the wing's angles in profile (degrees, y down, the bird facing right): arm, hand, fan, secondaries; by pose
_VT_SIDE_WING = {"fold": (176.0, 158.0, 10.0, 150.0), "up": (238.0, 222.0, 24.0, 196.0), "land": (200.0, 188.0, 30.0, 160.0),
                 "sun": (214.0, 198.0, 44.0, 150.0), "mantle": (222.0, 206.0, 30.0, 176.0), "strike": (192.0, 176.0, 22.0, 160.0),
                 "look": (180.0, 162.0, 12.0, 152.0)}


# and head-on or from behind, the right wing's (the left's mirrored): a cloak hung from a wrist held up by the head,
# up over the back aloft, out wide to sun
_VT_FRONT_WING = {"fold": (300.0, 84.0, 18.0, 98.0), "look": (306.0, 78.0, 22.0, 94.0), "sun": (340.0, 2.0, 50.0, 72.0),
                  "mantle": (316.0, 36.0, 30.0, 82.0), "strike": (330.0, 18.0, 26.0, 76.0), "up": (298.0, 278.0, 26.0, 326.0),
                  "land": (334.0, 10.0, 30.0, 72.0)}


def _vulture_side(draw, g, cx, base, d):
    step = g.step
    hop = g.walking and step != 0 or g.passing
    air = 2.6 if g.passing else (0.4 if step > 0 else 0.0)
    crouch = g.k(0.0, 0.0, 0.0, ready=1.6, strike=-0.6, walk=(1.4 if step > 0 else (-0.6 if step < 0 else 0.0)))
    bx = cx - d * 3.0
    by = base - air
    lean = g.k(-6.0, -6.0, -10.0, ready=-2.0, strike=8.0, walk={1.0: 4.0, 0.0: -10.0, -1.0: -8.0}[step])
    at = frame_at(bx, by + crouch, d * lean, d)
    if g.walking:
        wkey = "up" if g.passing else ("fold" if step > 0 else "land")
        if step > 0:
            wkey = "mantle"
    else:
        wkey = "mantle" if g.ready else ("strike" if g.strike else ("sun" if (g.idle and g.t == 2) else ("look" if g.idle else "fold")))
    wa, hand, fan, sec = _VT_SIDE_WING[wkey]

    def legs(near):
        off, up = (0.0, 0.0) if near else (2.2, 0.8)
        (hx, hy), = at([(0.6 + off, -7.0)])
        if g.passing:
            fx, fy, tuck = hx + d * 1.4, hy + 3.4, 1.0
        elif g.walking and step < 0:
            fx, fy, tuck = bx + d * (3.6 + off), base - 3.4 - up, 0.0
        else:
            fx, fy, tuck = bx + d * (1.2 + off + (0.8 if g.strike else 0.0)), base - 3.4 - up, 0.0
        mass(draw, [Limb([(hx, hy), (fx, fy)], [1.7, 1.4])], VULT_FOOT if near else shade(VULT_FOOT, 1.0), sh=None, hi=None, line_col=VULT_INK, lw=0.8)
        _vt_foot(draw, fx, fy + 0.4, d, far=not near, tuck=tuck)

    # the far wing, beyond the body, a little higher
    _vt_wing(draw, at, (5.0, -19.6), wa - 6.0, hand - 6.0, fan, sec - 4.0, z=0.92, far=True)
    legs(False)
    # the tail: blunt feathers back and down
    tail = [Poly(at(_vt_feather(-7.0, -10.4, 160.0 - i * 9.0, 9.4 - i * 0.6, 1.8).pts)) for i in range(3)]
    mass(draw, tail, VULT_FLIGHT, sh=(0.6, 0.6), tone=VULT_DK, hi=None, line_col=VULT_INK, lw=1.0)
    body = [Poly(at(oval(-1.0, -12.4, 9.6, 7.2, -22.0))), Poly(at(oval(1.6, -8.6, 4.4, 4.0)))]
    mass(draw, body, VULT, sh=(1.4, 1.4), tone=VULT_DK, hi=(0.8, 0.8), hi_tone=(112, 98, 118), line_col=VULT_INK)
    legs(True)
    _vt_wing(draw, at, (3.6, -18.0), wa, hand, fan, sec, z=1.0)
    # the neck out of the ruff, up and over, the head hung before the chest; drawn back as it mantles, shot out as it
    # stabs, raised as it suns
    hdx = g.k(13.4, 13.8, 12.0, ready=8.6, strike=12.2, walk={1.0: 12.6, 0.0: 13.4, -1.0: 14.2}[step])
    hdy = g.k(-22.0, -23.4, -26.0, ready=-27.4, strike=-17.0, walk={1.0: -19.6, 0.0: -24.0, -1.0: -22.6}[step])
    ctl = g.k(0.0, 0.0, 0.0, ready=-3.0, strike=1.0)
    (n0x, n0y), (n1x, n1y), (hx, hy) = at([(6.0, -19.6), (9.6 + ctl, -33.0 + abs(ctl)), (hdx - 2.0, hdy - 0.8)])
    neck = _bez((n0x, n0y), (n1x, n1y), (hx, hy), 7)
    mass(draw, Limb(neck, [2.7, 2.6, 2.5, 2.4, 2.3, 2.3, 2.3, 2.3], cap=False), VULT_HEAD, sh=(0.8, 0.8), tone=VULT_HEAD_DK, hi=None,
         line_col=VULT_INK, lw=1.0)
    _vt_ruff(draw, *at([(5.0, -18.0)])[0], 5.4, 3.6)
    tilt = g.k(-8.0, 8.0, -18.0, ready=-24.0, strike=10.0, walk=step * 4.0) + lean
    gape = g.k(0.0, 0.0, 0.2, ready=1.0, strike=1.1)
    (hx2, hy2), = at([(hdx, hdy)])
    hat = _vt_head_side(draw, g, hx2, hy2, d, tilt, VULT_K, gape, wide=g.k(0.0, ready=1.0, strike=0.6))
    if g.strike:
        (sx, sy), = hat([(7.6, 3.0)])
        snap(draw, sx, sy, (0.0 if d > 0 else 180.0) + 30.0 * d, r=2.4, col=(255, 250, 236), rim=VULT_HOOK)
    if g.walking and step < 0:
        dust(draw, bx + d * 1.6, base - 0.4, k=0.4, col=(240, 222, 168), rim=(186, 150, 90))


def _vulture_front(draw, g, cx, base, back):
    step = g.step
    air = 2.6 if g.passing else (0.4 if step > 0 else 0.0)
    crouch = g.k(0.0, 0.0, 0.0, ready=1.8, strike=-0.6, walk=(1.4 if step > 0 else (-0.6 if step < 0 else 0.0)))
    by = base - air + crouch
    sway = g.k(0.0, walk=step * 0.8)
    if g.walking:
        wkey = "up" if g.passing else ("mantle" if step > 0 else "land")
    else:
        wkey = "mantle" if g.ready else ("strike" if g.strike else ("sun" if (g.idle and g.t == 2) else ("look" if g.idle else "fold")))
    wa, hand, fan, sec = _VT_FRONT_WING[wkey]
    spread = 1.0 if wkey == "sun" else 0.0

    def at(pts):
        return pts

    def wings(far):
        for s in (-1, 1):
            m = (lambda a_: a_) if s > 0 else (lambda a_: 180.0 - a_)
            folded = wkey in ("fold", "look")
            _vt_wing(draw, at, (cx + s * 4.6 + sway, by - 20.6), m(wa), m(hand), fan * s, m(sec), z=1.06 if folded else 1.0 + spread * 0.06, far=far,
                     flen=1.55 if folded else 1.0)

    def legs():
        for s in (-1, 1):
            lift = 1.4 if (g.walking and step * s > 0 and not g.passing) else 0.0
            tuck = 1.0 if g.passing else 0.0
            fx, fy = cx + s * 3.8, base - 3.4 - lift - air * 0.6
            mass(draw, [Limb([(cx + s * 3.4, by - 6.4), (fx, fy)], [1.7, 1.4])], VULT_FOOT, sh=None, hi=None, line_col=VULT_INK, lw=0.8)
            _vt_foot(draw, fx, fy + 0.3, tuck=tuck)

    k = VULT_K * g.k(1.0, strike=1.1)
    hx = cx + sway * 1.4 + g.k(0.0, 1.6, 0.0)
    hy = by - 25.4 + g.k(0.0, 0.0, -2.0, ready=-3.0, strike=5.0, walk=(1.6 if step > 0 else 0.0))
    if back:
        legs()
        mass(draw, [Poly(oval(cx + sway, by - 12.8, 8.4, 9.6))], VULT, sh=(1.4, 1.4), tone=VULT_DK, hi=(0.8, 0.8), hi_tone=(112, 98, 118),
             line_col=VULT_INK)
        tail = [Poly(_vt_feather(cx + sway + kk * 1.0, by - 9.0, 90.0 + kk * 16.0, 7.6, 1.9).pts) for kk in (-1, 0, 1)]
        mass(draw, tail, VULT_FLIGHT, sh=(0.6, 0.6), tone=VULT_DK, hi=None, line_col=VULT_INK, lw=1.0)
        # beyond: the head over the ruff, its hairs, its beak's hook past its edge as it looks round
        look = g.k(0.0, 1.0, 0.0, strike=0.0)
        mass(draw, Poly(oval(hx - step * 0.6, hy - 1.0, 4.4 * k * 0.9, 4.0 * k * 0.9)), VULT_HEAD, sh=(1.0, 1.0), tone=VULT_HEAD_DK, hi=None,
             line_col=VULT_INK, lw=1.1)
        if look > 0.5:
            mass(draw, Poly([(hx + 4.4 * k * 0.8, hy - 1.6), (hx + 8.6 * k * 0.8, hy + 0.4), (hx + 7.8 * k * 0.8, hy + 3.4), (hx + 4.0 * k * 0.8, hy + 1.6)]),
                 VULT_BEAK, sh=None, hi=None, lw=0.9, line_col=VULT_INK)
        _vt_hairs(draw, [[(hx - 2.6, hy - 4.8), (hx - 1.0, hy - 7.0), (hx + 1.4, hy - 6.6)], [(hx - 0.6, hy - 5.2), (hx + 0.4, hy - 7.6), (hx + 2.6, hy - 7.2)],
                         [(hx + 1.4, hy - 4.8), (hx + 2.6, hy - 6.6), (hx + 4.4, hy - 6.0)]], 1.2)
        if g.strike:
            snap(draw, hx, hy - 8.0, -90.0, r=2.4, col=(255, 250, 236), rim=VULT_HOOK)
        _vt_ruff(draw, cx + sway, by - 21.4, 7.2, 3.4, n=8)
        wings(False)
        return
    wings(True)
    legs()
    mass(draw, [Poly(oval(cx + sway, by - 12.6, 8.4, 9.6))], VULT, sh=(1.4, 1.4), tone=VULT_DK, hi=(0.8, 0.8), hi_tone=(112, 98, 118),
         line_col=VULT_INK)
    _vt_ruff(draw, cx + sway, by - 18.6, 8.0, 4.2, n=8)
    # the neck's red under the head, the head big and low before the ruff, the beak down the middle of it
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    gape = g.k(0.0, 0.0, 0.2, ready=1.0, strike=1.1)
    head = P(oval(0.0, -0.6, 4.6, 4.2))
    mass(draw, head, VULT_HEAD, sh=(1.1, 1.0), tone=VULT_HEAD_DK, hi=(0.8, 0.8), line_col=VULT_INK, lw=1.1, gloss=H(-1.6, -2.8) + (1.6 * k, 0.8 * k))
    for s in (-1, 1):
        stroke(draw, [H(s * 3.4, 0.6), H(s * 2.4, 2.2), H(s * 3.2, 3.2)], 0.45 * k, VULT_HEAD_DK)
    if gape > 0.15:
        mass(draw, P([(-1.8, 2.0), (1.8, 2.0), (1.2, 5.2 + gape * 2.0), (0.0, 6.0 + gape * 2.4), (-1.2, 5.2 + gape * 2.0)]), VULT_MOUTH, sh=None, hi=None,
             lw=0.6, line_col=VULT_INK)
        mass(draw, P([(-1.6, 4.6 + gape * 2.0), (1.6, 4.6 + gape * 2.0), (0.0, 7.4 + gape * 2.6)]), VULT_BEAK, sh=None, hi=None, lw=0.8, line_col=VULT_INK)
    beak = P(spline([(-1.9, -1.4), (1.9, -1.4), (1.8, 2.4), (0.9, 5.6), (0.0, 7.2), (-0.9, 5.6), (-1.8, 2.4)], n=3))
    mass(draw, beak, VULT_BEAK, sh=(0.6, 0.0), hi=None, lw=0.9, line_col=VULT_INK, patches=[(P([(-3.0, 4.4), (3.0, 4.4), (3.0, 8.0), (-3.0, 8.0)]), VULT_HOOK)])
    for s in (-1, 1):
        Ell(*H(s * 0.8, 0.2), 0.35 * k, 0.5 * k).draw(draw, fill=VULT_INK)
        _vt_eye(draw, *H(s * 2.8, -1.2), -s, k * 0.82, g.k(0.0, ready=1.0, strike=0.6))
    _vt_hairs(draw, [[H(-2.0, -4.4), H(-1.0, -6.6), H(1.0, -6.6)], [H(-0.4, -4.8), H(0.4, -7.0), H(2.4, -6.6)], [H(1.2, -4.4), H(2.4, -6.0), H(4.0, -5.4)]], k)
    if g.strike:
        snap(draw, hx, hy + 9.0 * k * 0.8, 90.0, r=2.4, col=(255, 250, 236), rim=VULT_HOOK)
    if g.walking and step < 0:
        dust(draw, cx + 8.0, base - 0.4, k=0.4, col=(240, 222, 168), rim=(186, 150, 90))


def draw_mob_vulture(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _vulture_side(draw, g, cx, base, d)
    else:
        _vulture_front(draw, g, cx, base, back)


# ===================================================================
# SAGUARO -- the mesas' mob: a great cactus that has pulled up its roots, a ribbed green trunk as
# tall as the frame under a big round crown of a head, two thick arms held up, a face of glowing
# hollows, a pink flower on its crown, a tangle of roots for feet
# ===================================================================

# Its ground is golden sand and cracked earth under red rock, where the scenery's cacti are small
# and round-armed and friendly. This one is the tallest thing a frame allows and a deeper green
# than they are, prickled along every edge, and it has a face: two hollows with an orange light far
# back in each and a jagged slot under them, nothing like an eye. One arm is higher than the other,
# and stays its own left arm as it turns. The roster's Treant is a brown trunk under a round green
# crown on two legs; this is a green column with no crown at all, on a tangle of roots. A chibi of a
# walking cactus (2026-12-10, `mob_kit`): its top swollen into a big round head (`SAG_HEAD`) over a
# waist, its ribs lit on the light's side and furrowed dark, its spines big pale stars that read from
# a screen away, the hollows of its eyes cut down in a scowl with the light burning in them, a jagged
# grin, a pink flower on its crown and **a bud on the tip of its high arm**. It shuffles on its roots
# (rocked onto one, hopping, onto the other); for idle it sways, then shivers with its spines
# bristling and its flower bursting open; it heaves both arms up behind its head roaring, and brings
# them down, spines flying off them.
SAG = (36, 118, 72)
SAG_DK = (22, 82, 68)
SAG_LT = (98, 178, 104)
SAG_INK = (14, 44, 40)
SAG_SPINE = (252, 246, 206)
SAG_HOLLOW = (24, 38, 44)
SAG_GLOW = (255, 150, 44)
SAG_HOT = (255, 230, 140)
SAG_FLOWER = (255, 120, 170)
SAG_FLOWER_DK = (214, 70, 128)
SAG_FLOWER_EYE = (255, 224, 96)
SAG_ROOT = (136, 86, 66)
SAG_HEAD = 1.2      # the crown of its trunk swollen into a head: how much wider than the trunk

# The trunk from its foot at (0, 0), up the page: a waist under a big round head
_SAG_TRUNK = ([(-7.4, 1.6), (-8.2, -6.0), (-7.4, -14.0), (-6.8, -19.0), (-9.2, -23.4)] + arc_pts(0.0, -32.4, 11.2, 10.4, 196, 344, 16) +
              [(9.2, -23.4), (6.8, -19.0), (7.4, -14.0), (8.2, -6.0), (7.4, 1.6)])
_SAG_ARM_W = (4.6, 4.6, 4.9, 4.8, 4.4)


def _sag_arm(s, y0, reach, tip, bend=0.0):
    """An arm's middle line: out of the trunk at `y0` on the side `s`, round an elbow `reach` out, and up to `tip`
    (down to it, if it is lower than the elbow), its end `bend` further out than its elbow."""
    return [(s * 5.0, y0 + 1.0), (s * (reach - 5.4), y0 + 1.9), (s * (reach - 1.4), y0 + 0.5), (s * (reach + bend * 0.2), y0 - 4.2 if tip < y0 else y0 + 3.0),
            (s * (reach + bend), tip)]


def _sag_spine(draw, x, y, r=1.25):
    """A spine cluster: a pale four-pointed star, lined, big enough to read from a screen away."""
    pts = [(x, y - r * 1.3), (x + r * 0.35, y - r * 0.35), (x + r * 1.3, y), (x + r * 0.35, y + r * 0.35), (x, y + r * 1.3), (x - r * 0.35, y + r * 0.35),
           (x - r * 1.3, y), (x - r * 0.35, y - r * 0.35)]
    Poly(pts).draw(draw, fill=SAG_SPINE)


def _sag_plant(draw, place, arms, prickle=1.0, face=None, back=False, arms_before=False):
    """The trunk and its arms, one mass: `place` puts the trunk's own points on the page, each of `arms` is (side,
    middle line). Prickles stand along its outline (`prickle` their length: they bristle), its ribs are lit on the
    light's side and furrowed dark, and pale spines stand down them, left off wherever `face` (a list of (x, y, r))
    says the face is."""
    def put(pts):
        return Poly(place(pts))

    shapes = [put(_SAG_TRUNK)]
    for i, (sd, y) in enumerate(((-1, -4.0), (-1, -11.0), (-1, -18.0), (1, -7.0), (1, -14.0), (1, -20.6))):
        x = sd * (8.0 if y > -16 else 7.4)
        shapes.append(Poly(place(lock(x, y, sd * 2.6 * prickle, -0.8, 1.2, 0.1))))
    for a in (200, 232, 264, 296, 328):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        shapes.append(Poly(place(lock(c * 10.0, -32.6 + s * 9.8, c * 2.6 * prickle, s * 2.6 * prickle, 1.25, 0.1))))
    ribs = [(-3.6, 0.0), (0.2, 0.0), (3.8, 0.0)]
    furrows, lights, spines = [], [], []
    for (x, _) in ribs:
        top = -32.6 - math.sqrt(max(0.0, 10.4 ** 2 - x * x)) * 0.92
        wx = x * 0.78
        line = [(x * 0.9, top + 1.6), (x, -32.0), (x * 0.95, -24.0), (wx, -19.0), (x * 0.85, -8.0), (x * 0.8, 0.0)]
        furrows.append(Limb(place(line), 0.55, cap=False))
    for (x0, x1) in ((-8.0, -6.4), (-4.4, -2.8)):
        lights.append(put([(x0, -2.0), (x0 * 1.05, -14.0), (x0 * 0.92, -20.0), (x0 * 1.2, -30.0), (x1 * 1.2, -38.0), (x1 * 1.2, -30.0), (x1 * 0.92, -20.0),
                           (x1, -14.0), (x1, -2.0)]))
    for x in (-5.6, -1.8, 2.0, 5.6):
        for y in (-7.0, -15.0, -23.0, -31.0, -39.0):
            if (x in (-5.6, 2.0)) == (y in (-7.0, -23.0, -39.0)):
                spines.append((x * (0.82 if -24 < y < -16 else 1.0) * (1.15 if y < -26 else 1.0), y))
    arm_shapes = []
    for (sd, line) in arms:
        shapes.append(put(Limb(line, _SAG_ARM_W).pts))
        if arms_before:
            arm_shapes.append(shapes.pop())
        (ex, ey), (tx, ty) = line[3], line[4]
        n = max(2, int(round(abs(ey - ty) / 6.0)))
        dirn = 1.0 if ty < ey else -1.0
        for i in range(n + 1):
            t = i / float(n)
            x, y = ex + (tx - ex) * t, ey + (ty - ey) * t
            shapes.append(Poly(place(lock(x + sd * 3.8, y, sd * 2.6 * prickle, -0.8 * dirn, 1.2, 0.1))))
            if i < n:
                spines.append((x - sd * 0.6, y - 2.8 * dirn))
        shapes.append(Poly(place(lock(tx, ty - 3.8 * dirn, sd * 0.6, -2.8 * prickle * dirn, 1.2, 0.1))))
        shapes.append(Poly(place(lock(line[2][0] - sd * 1.6, line[2][1] + 3.8, sd * 0.4, 2.6 * prickle, 1.2, 0.1))))
        furrows.append(Limb(place([(ex - sd * 0.4, ey + 1.0 * dirn), (tx - sd * 0.4, ty + 1.4 * dirn)]), 0.55, cap=False))
        lights.append(put(Limb([(ex - sd * 2.0, ey), (tx - sd * 2.0, ty + 1.6 * dirn)], 1.1, cap=False).pts))
    mass(draw, shapes, SAG, sh=(2.0, 1.6), tone=SAG_DK, hi=(1.2, 1.0), hi_tone=SAG_LT, line_col=SAG_INK, lw=1.3,
         patches=[(f, shade(SAG_DK, 0.4), shade(SAG_DK, 0.8)) for f in furrows] + [(l, mix(SAG, SAG_LT, 0.6), SAG) for l in lights])
    if arm_shapes:
        # brought down before the trunk: their own mass, so their line runs across it
        mass(draw, arm_shapes, SAG, sh=(1.4, 1.2), tone=SAG_DK, hi=(1.0, 0.8), hi_tone=SAG_LT, line_col=SAG_INK, lw=1.3)
    for (x, y) in spines:
        if face and any(abs(x - fx) < fr and abs(y - fy) < fr * 0.8 for (fx, fy, fr) in face):
            continue
        (px, py), = place([(x, y)])
        _sag_spine(draw, px, py)


def _sag_flower(draw, x, y, k=1.0, opened=0.0, tilt=0.0):
    """A pink bloom: five round petals (more open, and a second ring behind, by `opened`) round a gold eye."""
    if opened > 0.2:
        back = [Ell(x + 3.2 * k * math.cos(math.radians(a + 36 + tilt)), y + 3.0 * k * math.sin(math.radians(a + 36 + tilt)), 1.9 * k, 1.9 * k)
                for a in (-90, -18, 54, 126, 198)]
        mass(draw, back, SAG_FLOWER_DK, sh=None, hi=None, line_col=shade(SAG_FLOWER_DK, 2.2), lw=0.8)
    r = 2.2 + opened * 0.7
    petals = [Ell(x + r * k * math.cos(math.radians(a + tilt)), y + r * 0.9 * k * math.sin(math.radians(a + tilt)), 2.2 * k, 2.1 * k) for a in (-90, -18, 54, 126, 198)]
    mass(draw, petals, SAG_FLOWER, sh=(0.8, 0.8), tone=SAG_FLOWER_DK, hi=(0.5, 0.5), line_col=shade(SAG_FLOWER_DK, 2.2), lw=0.9)
    Ell(x, y, 1.5 * k, 1.4 * k).draw(draw, fill=SAG_FLOWER_EYE)
    Ell(x - 0.4 * k, y - 0.4 * k, 0.5 * k, 0.5 * k).draw(draw, fill=(255, 250, 220))


def _sag_bud(draw, x, y, k=1.0):
    mass(draw, [Ell(x, y, 1.6 * k, 2.0 * k)], SAG_FLOWER, sh=(0.5, 0.5), tone=SAG_FLOWER_DK, hi=None, line_col=shade(SAG_FLOWER_DK, 2.2), lw=0.8)


def _sag_eye(draw, place, x, y, s, flare=1.0, w=1.0):
    """An eye: a hollow cut down toward the middle of the face (`s` its outer side), the light burning far back in it,
    a tight halo round the light."""
    pts = place([(x + s * 3.4 * w, y - 3.4 * w), (x - s * 3.0 * w, y - 0.6 * w), (x - s * 2.8 * w, y + 1.8 * w), (x, y + 3.0 * w),
                 (x + s * 3.0 * w, y + 1.6 * w)])
    Poly(pts).draw(draw, fill=SAG_HOLLOW)
    (gx, gy), = place([(x + s * 0.2 * w, y + 0.6 * w)])
    glow(draw, gx, gy, 3.0 * flare * w, SAG_GLOW, 0.55)
    Ell(gx, gy, 1.45 * flare * w, 1.35 * flare * w).draw(draw, fill=SAG_GLOW)
    Ell(gx, gy, 0.65 * flare * w, 0.6 * flare * w).draw(draw, fill=SAG_HOT)


def _sag_mouth(draw, place, x0, x1, y, gape, teeth=4):
    """The jagged slot of a mouth from x0 to x1, its top edge a row of points, opened by `gape`, its ends turned down
    (a mob that scowls)."""
    top, bot = [], []
    n = teeth * 2
    for i in range(n + 1):
        t = i / float(n)
        x = x0 + (x1 - x0) * t
        end = (1.0 - abs(2.0 * t - 1.0) ** 2)
        top.append((x, y - end * 0.8 + (1.2 if i % 2 else 0.0) + (1.0 - end) * 1.6))
        bot.append((x, y + 2.6 + gape * 2.6 * end + (1.0 - end) * 1.0 - (1.2 if i % 2 == 0 and 0 < i < n else 0.0)))
    Poly(place(top + bot[::-1])).draw(draw, fill=SAG_HOLLOW)
    if gape > 0.4:
        (gx, gy), = place([((x0 + x1) / 2.0, y + 1.6 + gape * 1.2)])
        Ell(gx, gy, abs(x1 - x0) * 0.22, 0.6 + gape * 0.5).draw(draw, fill=(150, 60, 34))


def _sag_roots(draw, x, y, toes, lift, far=False):
    """A foot of roots from under the trunk at (x, y): each of `toes` is where one ends."""
    roots = [Limb(_bez((x, y), (tx * 0.7 + x * 0.3, y - 0.6 - lift), (tx, ty - lift), 4), [3.0, 2.8, 2.4, 1.9, 1.3]) for (tx, ty) in toes]
    mass(draw, roots, shade(SAG_ROOT, 0.9) if far else SAG_ROOT, sh=(0.8, 0.8), hi=None, line_col=shade(SAG_ROOT, 2.6), lw=1.0)


def _sag_needles(draw, x, y, ang, n=5, spread=70.0, ln=4.0):
    """Spines flung off an arm as it lands: short pale needles flying out about `ang`, lined dark."""
    for i in range(n):
        a = math.radians(ang + (i - (n - 1) / 2.0) * spread / max(1, n - 1))
        c, s = math.cos(a), math.sin(a)
        r0 = 2.4 + (i % 2) * 1.0
        p0, p1 = (x + c * r0, y + s * r0), (x + c * (r0 + ln), y + s * (r0 + ln))
        stroke(draw, [p0, p1], 1.3, SAG_INK)
        stroke(draw, [p0, p1], 0.6, SAG_SPINE)


def _saguaro_side(draw, g, cx, base, d):
    # lumbering in profile: the column leant into its stride, an arm before it and an arm behind (the high one leads),
    # the face on the leading side
    step = g.step
    lean = g.k(4.0, 2.0, -2.0, ready=-6.0, strike=14.0, walk=4.0 + 5.0 * step - (1.0 if g.passing else 0.0))
    hop = 1.4 if g.passing else 0.0
    bx = cx - d * g.k(3.0, ready=2.6, strike=2.0, walk=3.4)
    fy = base - 5.6 - hop + abs(step) * 0.6

    def place(pts):
        return xform([(u * d, v) for (u, v) in pts], bx, fy, d * lean)

    for (kk, sw) in ((1, step), (-1, -step)):
        lift = 1.8 if sw > 0 else (1.0 if g.passing else 0.0)
        ox = bx + d * kk * 3.0
        _sag_roots(draw, ox, base - 7.0 - hop, [(ox + d * (kk * 7.6 + sw * 2.0), base - 1.5), (ox + d * (kk * 2.4 + sw * 2.0), base - 0.9),
                                                (ox + d * (-kk * 1.6 + sw * 1.4), base - 1.6)], lift + hop, far=kk > 0)
    if g.ready:
        fore = _sag_arm(1, -21.0, 11.0, -44.0, -5.0)
        aft = _sag_arm(-1, -15.0, 10.6, -38.0, -1.6)
    elif g.strike:
        fore = _sag_arm(1, -21.0, 13.8, -10.6, 2.0)
        aft = _sag_arm(-1, -15.0, 13.0, -26.0)
    else:
        up = g.k(0.0, 0.0, 2.6)
        swing = step if g.walking else 0.0
        fore = _sag_arm(1, -21.0, 14.0 + swing * 1.2, -34.0 - up + swing * 3.0, 0.6 + swing * 1.4)
        aft = _sag_arm(-1, -15.0, 13.0 - swing * 0.8, -26.4 - up * 0.6 - swing * 3.0)
    prickle = g.k(1.0, 1.0, 1.6, ready=1.3, strike=1.2)
    _sag_plant(draw, place, [(1, fore), (-1, aft)], prickle, face=[(5.0, -33.0, 4.6), (6.0, -24.6, 4.6)])
    flare = g.k(1.0, 1.0, 1.15, ready=1.35, strike=1.3)
    # the face, on the leading side: one hollow with its light, the jagged slot under it running out to the edge
    _sag_eye(draw, place, 5.4, -32.0, -1, flare, w=1.05)
    gape = g.k(0.0, 0.0, 0.8, ready=1.4, strike=1.0, walk=0.3 * abs(step))
    _sag_mouth(draw, place, 2.0, 10.4, -26.0, gape, teeth=3)
    fx, top = place([(2.0, -43.0)])[0]
    _sag_flower(draw, fx, top, 1.15, opened=g.k(0.0, 0.3, 1.0), tilt=d * 10.0)
    if fore[-1][1] < -28.0:
        (bx_, by_), = place([(fore[-1][0], fore[-1][1] - 3.0)])
        _sag_bud(draw, bx_, by_)
    if g.strike:
        (tx, ty), = place([fore[-1]])
        _sag_needles(draw, tx + d * 1.0, ty + 3.0, 0.0 if d > 0 else 180.0, n=4, spread=120.0, ln=3.2)
        dust(draw, tx + d * 1.6, base - 0.8, k=0.55, col=(240, 222, 168), rim=(186, 150, 90))
    if g.idle and g.t == 2:
        for (u, v, a) in ((-12.0, -36.0, 210.0), (12.6, -40.0, -30.0)):
            (px, py), = place([(u, v)])
            _sag_needles(draw, px, py, a if d > 0 else 180.0 - a, n=2, spread=40.0, ln=2.4)


def draw_mob_saguaro(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _saguaro_side(draw, g, cx, base, d)
        return
    # head-on and from behind: the column, an arm either side of it, the higher its own left (the camera's right
    # head-on, its left from behind). It rocks onto the planted roots and hops between them
    m = -1 if back else 1
    step = g.step
    hop = 1.6 if g.passing else 0.0
    rock = g.k(0.0, -1.6, 0.0, ready=0.0, strike=0.0, walk=step * 4.0)
    shiver = (1.6 if (g.idle and g.t == 2) else 0.0)
    px = cx + step * 0.8
    py = base - 5.6 - hop + abs(step) * 0.6 + g.k(0.0, ready=-0.6, strike=0.8)

    def place(pts):
        return xform(pts, px, py, rock)

    for s in (-1, 1):
        lift = (1.8 if step * s < 0 else 0.0) + (1.2 if g.passing else 0.0)
        rx = cx + s * 4.0
        _sag_roots(draw, rx, base - 7.0 - hop, [(rx + s * 10.4, base - 1.7), (rx + s * 4.4, base - 0.7), (rx - s * 2.2, base - 1.6)], lift + hop * 0.5)
    arms = []
    for s in (-1, 1):
        high = s == m
        y0 = -20.6 if high else -15.0
        if g.ready:
            line = _sag_arm(s, y0, 13.0, -45.4 if high else -41.0, -2.6)
        elif g.strike:
            line = _sag_arm(s, y0, 13.4, -9.0 if high else -8.0, -6.0)
        else:
            up = g.k(0.0, 0.0, 3.0, walk=(-2.4 if step * s > 0 else 0.0))
            line = _sag_arm(s, y0, 15.6 + shiver * 0.2, (-34.8 if high else -26.6) - up, 0.8 if step * s > 0 else 0.0)
        arms.append((s, line))
    prickle = g.k(1.0, 1.0, 1.6, ready=1.3, strike=1.2)
    flare = g.k(1.0, 1.0, 1.15, ready=1.35, strike=1.3)
    if back:
        _sag_plant(draw, place, arms, prickle, back=True)
        # it looks over its shoulder: one hollow and its light at the edge of its head, the rest of its face beyond
        clipped(draw, Poly(place(_SAG_TRUNK)), lambda layer: _sag_eye(layer, place, 9.6, -32.6, 1, flare, w=1.0))
        fx, fy = place([(-2.6, -43.0)])[0]
        _sag_flower(draw, fx, fy, 1.15, opened=g.k(0.0, 0.3, 1.0))
        for (s, line) in arms:
            if s == m and line[-1][1] < -28.0:
                bx_, by_ = place([(line[-1][0], line[-1][1] - 3.0)])[0]
                _sag_bud(draw, bx_, by_)
        if g.strike:
            for (s, line) in arms:
                tx, ty = place([line[-1]])[0]
                _sag_needles(draw, tx + s * 1.0, ty + 2.0, 90.0 - s * 30.0, n=3, spread=80.0, ln=3.0)
        return
    _sag_plant(draw, place, arms, prickle, face=[(-4.4, -32.0, 5.4), (4.4, -32.0, 5.4), (0.0, -25.0, 7.6)], arms_before=g.strike)
    for s in (-1, 1):
        _sag_eye(draw, place, s * 4.4, -32.0, s, flare, w=1.15)
    gape = g.k(0.0, 0.0, 0.9, ready=1.5, strike=1.1, walk=0.3 * abs(step))
    _sag_mouth(draw, place, -6.4, 6.4, -26.2, gape, teeth=4)
    fx, fy = place([(2.6, -43.0)])[0]
    _sag_flower(draw, fx, fy, 1.15, opened=g.k(0.0, 0.3, 1.0))
    for (s, line) in arms:
        if s == m and line[-1][1] < -28.0:
            bx_, by_ = place([(line[-1][0], line[-1][1] - 3.0)])[0]
            _sag_bud(draw, bx_, by_)
    if g.strike:
        for (s, line) in arms:
            tx, ty = place([line[-1]])[0]
            _sag_needles(draw, tx + s * 1.0, ty + 2.0, 90.0 - s * 50.0, n=4, spread=90.0, ln=3.0)
        dust(draw, cx, base - 0.8, k=0.6, col=(240, 222, 168), rim=(186, 150, 90))
    if g.idle and g.t == 2:
        for s in (-1, 1):
            tx, ty = place([(s * 11.6, -40.0)])[0]
            _sag_needles(draw, tx, ty, -90.0 + s * 50.0, n=2, spread=40.0, ln=2.4)


# ===================================================================
# HIPPO -- the oases' mob: a barrel of grey-purple as wide as its tile, pink underneath, an
# enormous square muzzle, small ears and eyes set high, jaws that open on a pink cave and four tusks
# ===================================================================

# Its ground is green grass and pale sand round a pool, so it is neither: a grey-purple darker
# than both, with pink where a hippo is pink (the belly, the lips and chin, inside the ears, a
# ring round each eye). Nothing in the roster is this shape: the Bear is a brown barrel upright on
# its haunches, the Gorilla a dark knuckle-walker. A chibi of a hippo (2026-12-10, `mob_kit`): its
# head a size up (`HIPPO_K`) and most of it muzzle, wet (a gloss on its back and its brow), small
# heavy-lidded eyes under a grumpy brow on their bumps, nostrils on theirs, pink flushed cheeks, and
# **a strand of the oasis's pondweed draped over its head**, dripping. It plods in diagonal pairs with
# its mouth shut; for idle its ears flick, then it **yawns**, its jaws thrown open on its tusks with its
# eyes shut; it lowers its head and stamps with its jaws parting, and lunges with them wide, a chomp.
HIPPO = (126, 110, 162)
HIPPO_DK = (92, 80, 134)
HIPPO_FAR = (104, 90, 142)
HIPPO_LT = (176, 164, 210)
HIPPO_PINK = (244, 162, 178)
HIPPO_MOUTH = (224, 80, 110)
HIPPO_THROAT = (136, 42, 80)
HIPPO_TONGUE = (252, 140, 152)
HIPPO_TUSK = (255, 246, 214)
HIPPO_EYE = (36, 28, 46)
HIPPO_NOSE = (66, 50, 96)
HIPPO_INK = (44, 32, 70)
HIPPO_NAIL = (252, 220, 212)
HIPPO_WEED = (92, 176, 84)
HIPPO_WEED_DK = (52, 120, 64)
HIPPO_DRIP = (150, 210, 255)
HIPPO_K = 1.3       # the head a size up: a hippo is read by its muzzle and its jaws


def _hp_mass(draw, shapes, far=False, patches=(), sh=(1.6, 1.6), lw=1.3, gloss=None):
    mass(draw, shapes, HIPPO_FAR if far else HIPPO, patches=patches, sh=sh, tone=HIPPO_DK, hi=None if far else (1.1, 1.1), hi_tone=HIPPO_LT,
         line_col=HIPPO_INK, lw=lw, gloss=gloss)


def _hp_tusk(draw, root, tip, w=1.0):
    """A tusk from its root to its tip, ivory, lined thin."""
    rx, ry = root
    tx, ty = tip
    ln = math.hypot(tx - rx, ty - ry) or 1.0
    nx, ny = -(ty - ry) / ln * w, (tx - rx) / ln * w
    mass(draw, Poly([(rx + nx, ry + ny), (tx, ty), (rx - nx, ry - ny)]), HIPPO_TUSK, sh=None, hi=None, line_col=HIPPO_INK, lw=0.6)


def _hp_eye(draw, x, y, s, k=1.0, lid=0.0, glare=0.0):
    """A small dark bead on its bump in a pink ring, a heavy lid over its top (`lid` 1 shut), the brow over it drawn down
    toward the muzzle's middle (`s` the outer side) by `glare`."""
    Ell(x, y, 2.5 * k, 2.3 * k).draw(draw, fill=HIPPO_PINK)
    if lid < 0.9:
        Ell(x, y + 0.4 * k, 1.35 * k, 1.45 * k * (1.0 - lid * 0.5)).draw(draw, fill=HIPPO_EYE)
        Ell(x - s * 0.45 * k, y - 0.1 * k, 0.45 * k, 0.45 * k).draw(draw, fill=(255, 255, 255))
    top = -0.2 + lid * 1.6 - glare * 0.4
    Poly([(x - 2.8 * k, y - 3.2 * k), (x + 2.8 * k, y - 3.2 * k), (x + 2.6 * k, y + (top - s * glare * 0.8) * k),
          (x - 2.6 * k, y + (top + s * glare * 0.8) * k)]).draw(draw, fill=HIPPO)
    stroke(draw, [(x - 2.4 * k, y + (top + s * glare * 0.8) * k), (x + 2.4 * k, y + (top - s * glare * 0.8) * k)], 0.75 * k, HIPPO_INK)
    if lid > 0.85:
        stroke(draw, [(x - 1.6 * k, y + 1.0 * k), (x, y + 1.6 * k), (x + 1.6 * k, y + 1.0 * k)], 0.6 * k, HIPPO_INK)


def _hp_weed(draw, pts, sway=0.0, drip=True):
    """The pondweed draped over its head: a ribbon along `pts`, hanging and swaying by `sway`, a drop at its end."""
    p = [(x + sway * i / float(len(pts)), y) for i, (x, y) in enumerate(pts)]
    mass(draw, Limb(spline(p, closed=False, n=3), [1.4] + [1.6] * (3 * (len(p) - 1) - 1) + [0.7]), HIPPO_WEED, sh=(0.5, 0.5), tone=HIPPO_WEED_DK,
         hi=None, line_col=shade(HIPPO_WEED_DK, 1.2), lw=0.8)
    if drip:
        x, y = p[-1]
        Ell(x, y + 2.2, 0.75, 1.0).draw(draw, fill=HIPPO_INK)
        Ell(x, y + 2.2, 0.5, 0.75).draw(draw, fill=HIPPO_DRIP)


def _hp_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, lid=0.0, glare=0.0, ears=0.0):
    """The head in profile, its jaw's hinge at (hx, hy), facing `d`: the skull over the hinge, the great square muzzle
    with its nostril bump and the eye's bump on top, the ear, the lower jaw on the hinge (`gape` opens it on the pink
    cave and four tusks), the pondweed over its crown."""
    up_deg = -gape * 16.0
    low_deg = gape * 24.0
    up = frame_at(hx, hy, d * (tilt + up_deg), d, k)
    low = frame_at(hx, hy, d * (tilt + low_deg), d, k)
    if gape > 0.1:
        Poly(up([(-1.0, 0.4), (3.0, 1.0), (11.4, 1.2), (14.6, 0.6)]) + low([(14.0, 1.0), (11.0, 1.6), (3.0, 1.4)])).draw(draw, fill=HIPPO_MOUTH)
        Poly(up([(-1.0, 0.4), (5.0, 1.0)]) + low([(5.0, 1.5), (0.0, 1.2)])).draw(draw, fill=HIPPO_THROAT)
        Ell(*low([(7.0, 0.6)])[0], 3.4 * k, 1.2 * k).draw(draw, fill=HIPPO_TONGUE)
        (a0,), (a1,) = up([(8.0, 0.6)]), up([(9.2, 3.8)])
        _hp_tusk(draw, a0, a1, 0.9 * k)
        (b0,), (b1,) = low([(10.0, 2.4)]), low([(11.2, -3.4)])
        _hp_tusk(draw, b0, b1, 1.1 * k)
        (c0,), (c1,) = low([(13.0, 2.0)]), low([(13.8, -2.6)])
        _hp_tusk(draw, c0, c1, 0.9 * k)
    jaw = Poly(low(spline([(-3.4, 0.4), (4.0, 1.4), (12.0, 1.4), (15.0, 1.2), (15.6, 3.6), (13.0, 6.4), (5.0, 7.0), (-1.0, 6.0), (-3.6, 3.4)], n=3)))
    mass(draw, jaw, HIPPO_PINK, sh=(0.0, 1.2), hi=None, line_col=HIPPO_INK, lw=1.1)
    far_ear = Poly(up(oval(-1.0, -11.8, 2.2, 2.8, 20.0 + ears * 30.0)))
    _hp_mass(draw, far_ear, far=True, sh=None, lw=1.0)
    skull = [Poly(up(oval(1.0, -4.8, 6.8, 7.0))), Poly(up(oval(0.2, 0.4, 5.6, 6.0))),
             Poly(up(spline([(1.0, -8.6), (10.6, -8.4), (14.6, -6.0), (15.8, -1.6), (15.0, 1.4), (8.0, 1.6), (1.0, 1.4)], n=3))),
             Poly(up(oval(4.6, -10.0, 3.4, 3.0))), Poly(up(oval(13.0, -7.6, 3.0, 2.4)))]
    cheek = Poly(up(oval(7.6, -1.6, 4.6, 2.6, -6.0)))
    (gx, gy), = up([(2.0, -10.4)])
    _hp_mass(draw, skull, sh=(1.3, 1.2), patches=[(cheek, mix(HIPPO, HIPPO_PINK, 0.45), mix(HIPPO_DK, HIPPO_PINK, 0.35))], gloss=(gx, gy, 2.4 * k, 1.0 * k),
             lw=1.2)
    if gape <= 0.1:
        stroke(draw, up([(-1.0, -1.0), (1.4, 1.0), (8.0, 1.6), (15.4, 1.2)]), 0.9 * k, HIPPO_INK)
        # a stub of tusk over the lip, its grumpy corner
        (a0,), (a1,) = up([(9.4, 1.4)]), up([(9.8, -0.6)])
        _hp_tusk(draw, a0, a1, 0.8 * k)
    (nx, ny), = up([(13.6, -8.2)])
    Ell(nx, ny, 1.4 * k, 0.9 * k).draw(draw, fill=HIPPO_NOSE)
    ear = Poly(up(oval(-2.6, -11.0, 2.4, 3.2, -20.0 - ears * 34.0)))
    _hp_mass(draw, ear, sh=(0.6, 0.6), lw=1.0)
    Poly(up(oval(-2.4, -10.8, 1.2, 1.9, -20.0 - ears * 34.0))).draw(draw, fill=HIPPO_PINK)
    (ex, ey), = up([(5.0, -9.8)])
    _hp_eye(draw, ex, ey, -d, k * 0.85, lid, glare)
    sway = g.k(0.0, 0.6, -1.0, ready=0.8, strike=-1.4, walk=g.step * 0.8) * d
    _hp_weed(draw, up([(-4.2, -9.0), (-1.2, -13.0), (2.0, -12.4)]) + up([(3.6, -11.0)]), 0.0, drip=False)
    _hp_weed(draw, up([(-1.2, -12.6), (-3.6, -9.4), (-4.4, -5.6), (-4.0, -2.6)]), sway)
    return up, low


def _hippo_side(draw, g, cx, base, d):
    step = g.step
    bx = cx - d * 0.4
    rock = g.k(0.0, walk=step * 1.6, ready=-2.0, strike=2.4)
    by = base - g.k(0.0, walk=(0.8 if g.passing else 0.0)) + g.k(0.0, ready=0.6)
    lean = g.k(0.0, ready=-2.0, strike=2.0, walk=step * 0.6)
    at = frame_at(bx - d * 4.0, by, d * lean, d)
    at0 = at
    at = lambda pts: at0([(u + 4.0, v) for (u, v) in pts])

    def leg(u, phase, near):
        sw = (step * phase * (1.0 if near else -1.0) * 2.4) if g.walking else 0.0
        lift = 1.6 if sw < 0 else 0.0
        stamp = 2.8 if (g.ready and near and u > 0) else 0.0
        off, rise = (0.0, 0.0) if near else (3.2, 1.0)
        (x0, y0), = at([(u + off, -13.0)])
        x1 = bx + d * (u + off + sw + (1.6 if g.strike and u > 0 else 0.0))
        fy = base - 4.4 - rise - lift - stamp
        col = HIPPO if near else HIPPO_FAR
        mass(draw, [Limb([(x0, y0), ((x0 + x1) / 2.0, base - 8.6 - rise - lift * 0.5 - stamp * 0.6), (x1, fy)], [5.6, 5.2, 4.8])], col, sh=(1.2, 0.4),
             tone=HIPPO_DK, hi=None, line_col=HIPPO_INK, lw=1.2)
        if near:
            for (du, dv) in ((3.2, 2.4), (0.6, 3.2)):
                Ell(x1 + d * du, fy + dv, 1.35, 1.1).draw(draw, fill=HIPPO_NAIL)
        if stamp and near:
            dust(draw, x1 + d * 2.0, base - 0.6, k=0.5, col=(240, 230, 190), rim=(170, 150, 110))

    tail = _bez(at([(-19.4, -26.0)])[0], at([(-23.0, -24.0)])[0], at([(-21.8 + g.k(0.0, 0.8, -0.8, walk=step), -18.6)])[0], 5)
    mass(draw, [Limb(tail, [1.9, 1.8, 1.6, 1.4, 1.2, 1.0]), Poly(lock(tail[-1][0], tail[-1][1] - 0.6, -d * 0.4, 3.6, 1.6, 0.2))], HIPPO_DK, sh=None, hi=None,
         line_col=HIPPO_INK, lw=1.0)
    leg(1.6, 1.0, False)
    leg(-15.0, -1.0, False)
    breath = g.breath * 0.5 + g.k(0.0, 0.4, 1.0)
    body = [Poly(at(oval(-5.6, -19.6, 15.8, 12.6 + breath))), Poly(at(oval(-13.6, -18.6, 7.8, 11.4))), Poly(at(oval(2.6, -20.0, 8.4, 11.2)))]
    saddle = Poly(at([(-26.0, -40.0), (12.0, -40.0), (12.0, -28.6), (2.0, -27.4), (-8.0, -28.2), (-17.0, -25.4), (-26.0, -20.6)]))
    belly = Poly(at([(-26.0, -13.4), (-13.0, -11.0), (-1.0, -10.6), (8.0, -12.8), (14.0, -14.6), (14.0, 0.0), (-26.0, 0.0)]))
    (gx, gy), = at([(-8.0, -29.0)])
    _hp_mass(draw, body, sh=(1.9, 1.7), patches=[(saddle, HIPPO_DK, shade(HIPPO_DK, 0.8)), (belly, HIPPO_PINK, shade(HIPPO_PINK, 1.2))],
             gloss=(gx, gy, 5.0, 1.6))
    leg(1.6, 1.0, True)
    leg(-15.0, -1.0, True)
    # the head: its hinge low before the shoulder, thrown up to yawn, lowered to stamp, thrust out in the chomp
    hux = g.k(3.2, 3.2, 3.0, ready=3.0, strike=3.4)
    hvy = g.k(-17.4, -17.6, -18.6, ready=-15.0, strike=-15.8) + rock * 0.2
    tilt = g.k(0.0, -2.0, -18.0, ready=8.0, strike=6.0, walk=step * 2.0) + lean
    gape = g.k(0.0, 0.0, 1.35, ready=0.55, strike=1.2)
    (hx, hy), = at([(hux, hvy)])
    up, low = _hp_head_side(draw, g, hx, hy, d, tilt, HIPPO_K, gape, lid=g.k(0.2, 0.6, 1.0, ready=0.0, strike=0.0, walk=0.2),
                            glare=g.k(0.3, 0.3, 0.0, ready=1.0, strike=1.0), ears=g.k(0.0, 1.0, -0.4, ready=-0.6, strike=-0.6))
    if g.strike:
        (sx, sy), = up([(14.0, 3.0)])
        snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.6, col=(255, 250, 240), rim=HIPPO_MOUTH)


def _hippo_front(draw, g, cx, base):
    step = g.step
    sway = g.k(0.0, walk=step * 1.2, strike=0.0)
    by = base - g.k(0.0, walk=(0.8 if g.passing else 0.0))
    bx = cx + sway * 0.6

    # the barrel behind, darker: its haunches out either side, the forelegs under it
    for s in (-1, 1):
        mass(draw, Poly(oval(cx + s * 18.6, base - 5.8, 4.4, 5.2)), HIPPO_FAR, sh=(0.6, 0.6), tone=HIPPO_DK, hi=None, line_col=HIPPO_INK, lw=1.1)
    (gx, gy) = (bx - 9.0, by - 30.6)
    _hp_mass(draw, Poly(oval(bx, by - 19.6, 23.4, 14.4)), sh=(1.9, 1.7), patches=[(Poly(oval(bx, by - 30.0, 26.0, 6.0)), HIPPO_DK, shade(HIPPO_DK, 0.8))],
             gloss=(gx, gy, 5.0, 1.4))
    for s in (-1, 1):
        lift = 1.6 if (g.walking and step * s > 0) else 0.0
        stamp = 3.0 if (g.ready and s > 0) else 0.0
        lx = cx + s * 13.0
        mass(draw, [Limb([(lx - s * 0.6, by - 14.0), (lx, base - 4.8 - lift - stamp)], [6.0, 5.4])], HIPPO, sh=(1.2, 0.5), tone=HIPPO_DK, hi=None,
             line_col=HIPPO_INK, lw=1.2)
        for kk in (-1, 0, 1):
            Ell(lx + kk * 3.0, base - 1.2 - lift - stamp - abs(kk) * 0.7, 1.4, 1.15).draw(draw, fill=HIPPO_NAIL)
        if stamp:
            dust(draw, lx + 2.0, base - 0.6, k=0.5, col=(240, 230, 190), rim=(170, 150, 110))
    # the head before it all, a size up: ears and eyes on their bumps on top, the muzzle as wide as the forelegs stand
    # apart, its jaws opening up and down (`gape`), thrown up to yawn, nearer and lower in the chomp
    k = g.k(1.0, strike=1.08)
    lift = g.k(0.0, 0.0, -2.4, ready=1.2, strike=0.8, walk=(0.6 if step else 0.0))
    hy = by - 26.4 + lift
    my = by - 15.2 + lift * 0.8
    gape = g.k(0.0, 0.0, 1.3, ready=0.45, strike=0.95)
    lid = g.k(0.2, 0.6, 1.0, ready=0.0, strike=0.0, walk=0.2)
    glare = g.k(0.3, 0.3, 0.0, ready=1.0, strike=1.0)
    ears = g.k(0.0, 1.0, -0.4, ready=-0.6, strike=-0.6)

    def H(u, v):
        return (bx + u * k, hy + v * k)

    for s in (-1, 1):
        flick = ears * (12.0 if s > 0 else -6.0)
        _hp_mass(draw, Poly([H(u, v) for (u, v) in oval(s * 10.8, -7.6, 3.2, 3.6, s * (20.0 + flick))]), sh=(0.6, 0.6), lw=1.0)
        Poly([H(u, v) for (u, v) in oval(s * 10.8, -7.2, 1.6, 2.1, s * (20.0 + flick))]).draw(draw, fill=HIPPO_PINK)
    skull = [Poly([H(u, v) for (u, v) in oval(0.0, 0.0, 12.0, 8.6)]), Poly([H(u, v) for (u, v) in oval(-7.4, -5.4, 4.0, 3.8)]),
             Poly([H(u, v) for (u, v) in oval(7.4, -5.4, 4.0, 3.8)])]
    _hp_mass(draw, skull, sh=(1.5, 1.3), gloss=H(-4.0, -4.0) + (2.6 * k, 1.0 * k))
    for s in (-1, 1):
        _hp_eye(draw, *H(s * 7.4, -5.4), s, k * 0.92, lid, glare)
    # the weed over its crown, hanging down past its right ear
    sw = g.k(0.0, 0.8, -1.0, ready=0.6, strike=-1.2, walk=step * 0.8)
    _hp_weed(draw, [H(-6.0, -8.6), H(0.0, -9.6), H(6.6, -9.0), H(9.4, -6.6)], 0.0, drip=False)
    _hp_weed(draw, [H(8.6, -7.6), H(11.6, -4.6), H(12.8, -0.6), H(12.6, 2.6)], sw)
    if gape <= 0.1:
        muzzle = Poly(arc_pts(bx, my - 3.0, 12.8 * k, 7.0, 200, 340, 10) + _bez((bx + 12.2 * k, my - 5.2), (bx + 17.4 * k, my + 1.0), (bx + 14.8 * k, my + 6.0), 5) +
                      arc_pts(bx, my + 4.8, 15.0 * k, 4.8, 15, 165, 12) + _bez((bx - 14.8 * k, my + 6.0), (bx - 17.4 * k, my + 1.0), (bx - 12.2 * k, my - 5.2), 5))
        line = _bez((bx - 15.0 * k, my + 1.6), (bx, my + 5.6), (bx + 15.0 * k, my + 1.6), 10)
        chin = Poly(line + [(bx + 19.0 * k, my + 12.0), (bx - 19.0 * k, my + 12.0)])
        cheeks = [(Poly(oval(bx + s * 10.0 * k, my - 0.6, 3.6, 2.2)), mix(HIPPO, HIPPO_PINK, 0.45), mix(HIPPO_DK, HIPPO_PINK, 0.35)) for s in (-1, 1)]
        _hp_mass(draw, muzzle, sh=(1.6, 1.4), patches=cheeks + [(chin, HIPPO_PINK, shade(HIPPO_PINK, 1.2))], gloss=(bx - 5.0 * k, my - 6.0, 2.6, 1.0))
        stroke(draw, [(bx - 14.6 * k, my + 0.4)] + line + [(bx + 14.6 * k, my + 0.4)], 1.0, HIPPO_INK)
        for s in (-1, 1):
            Poly(xform(oval(0.0, 0.0, 2.2, 1.4, 0.0, 12), bx + s * 5.6, my - 5.4, s * 24.0)).draw(draw, fill=HIPPO_NOSE)
            _hp_tusk(draw, (bx + s * 9.4 * k, my + 3.6), (bx + s * 9.8 * k, my + 1.2), 0.8)
        return
    # the mouth open: its pink cave, the throat, the tongue, the four tusks, then the two jaws over their roots
    jl = gape * 4.6      # how far the jaws part
    Poly([(bx - 14.2 * k, my - 4.0 - jl * 0.5), (bx + 14.2 * k, my - 4.0 - jl * 0.5), (bx + 14.8 * k, my + 6.4 + jl), (bx - 14.8 * k, my + 6.4 + jl)]).draw(
        draw, fill=HIPPO_MOUTH)
    Ell(bx, my + 0.4, 7.6 * k, 3.2 + jl * 0.5).draw(draw, fill=HIPPO_THROAT)
    Ell(bx, my + 5.8 + jl, 8.6 * k, 3.0).draw(draw, fill=HIPPO_TONGUE)
    for s in (-1, 1):
        _hp_tusk(draw, (bx + s * 9.6 * k, my - 3.4 - jl * 0.5), (bx + s * 9.9 * k, my + 1.4 - jl * 0.3), 1.6)
        _hp_tusk(draw, (bx + s * 11.0 * k, my + 6.4 + jl), (bx + s * 12.0 * k, my - 2.6 + jl * 0.4), 2.0)
    uy = my - 8.6 - jl * 0.5
    upper = Poly(arc_pts(bx, uy, 12.8 * k, 7.0, 200, 340, 10) + _bez((bx + 12.2 * k, uy - 2.2), (bx + 17.0 * k, uy + 2.6), (bx + 14.6 * k, uy + 5.8), 5) +
                 _bez((bx + 14.6 * k, uy + 5.8), (bx, uy + 4.0), (bx - 14.6 * k, uy + 5.8), 8)[1:-1] +
                 _bez((bx - 14.6 * k, uy + 5.8), (bx - 17.0 * k, uy + 2.6), (bx - 12.2 * k, uy - 2.2), 5))
    lip = Poly([(bx - 20.0, uy + 3.6), (bx + 20.0, uy + 3.6), (bx + 20.0, uy + 9.0), (bx - 20.0, uy + 9.0)])
    _hp_mass(draw, upper, sh=(1.6, 1.4), patches=[(lip, HIPPO_PINK, shade(HIPPO_PINK, 1.2))], gloss=(bx - 5.0 * k, uy - 3.0, 2.6, 1.0))
    for s in (-1, 1):
        Poly(xform(oval(0.0, 0.0, 2.2, 1.4, 0.0, 12), bx + s * 5.6, uy - 2.4, s * 24.0)).draw(draw, fill=HIPPO_NOSE)
    ly = my + 4.4 + jl
    lower = Poly(_bez((bx - 14.8 * k, ly), (bx, ly + 4.2), (bx + 14.8 * k, ly), 8) + _bez((bx + 14.8 * k, ly), (bx + 16.6 * k, ly + 5.6), (bx + 9.5 * k, ly + 7.6), 4)[1:] +
                 _bez((bx - 9.5 * k, ly + 7.6), (bx - 16.6 * k, ly + 5.6), (bx - 14.8 * k, ly), 4)[:-1])
    mass(draw, lower, HIPPO_PINK, sh=(0.0, 1.4), hi=None, line_col=HIPPO_INK, lw=1.2)
    if g.strike:
        snap(draw, bx, my + 2.0, 90.0, r=2.8, col=(255, 250, 240), rim=HIPPO_MOUTH)


def _hippo_back(draw, g, cx, base):
    step = g.step
    sway = g.k(0.0, walk=step * 2.0)
    by = base - g.k(0.0, walk=(0.8 if g.passing else 0.0), ready=-1.6, strike=0.6)
    bx = cx + sway * 0.6
    lift = g.k(0.0, 0.0, -3.0, ready=-4.4, strike=3.0)
    ears = g.k(0.0, 1.0, -0.4, ready=-0.6, strike=-0.6)
    # beyond: the back of the head and its ears over the rump, the weed hanging off it, the jaws' tips past it as it
    # yawns or chomps
    hy = by - 31.0 + lift
    gape = g.k(0.0, 0.0, 1.3, ready=0.4, strike=1.1)
    if gape > 0.3:
        # the jaws' tips past the head, apart: the upper thrown up, the lower's pink under it
        _hp_mass(draw, Poly(oval(bx, hy - 7.0 - gape * 3.0, 11.0, 3.6)), far=True, sh=None, lw=1.0)
        mass(draw, Poly(oval(bx, hy - 4.6 - gape * 1.2, 9.6, 2.6)), HIPPO_MOUTH, sh=None, hi=None, line_col=HIPPO_INK, lw=0.9)
    for s in (-1, 1):
        flick = ears * (12.0 if s < 0 else -6.0)
        _hp_mass(draw, Poly(oval(bx + s * 9.6, hy - 4.6, 3.2, 3.6, s * (20.0 + flick))), far=True, sh=(0.6, 0.6), lw=1.0)
    _hp_mass(draw, [Poly(oval(bx, hy, 12.0, 7.0))], far=True, sh=(1.2, 1.0), gloss=(bx - 4.0, hy - 3.0, 2.6, 0.9))
    sw = g.k(0.0, 0.8, -1.0, walk=step * 0.8)
    _hp_weed(draw, [(bx + 5.0, hy - 6.4), (bx - 1.0, hy - 6.8), (bx - 7.0, hy - 5.0), (bx - 10.6, hy - 2.0)], 0.0, drip=False)
    _hp_weed(draw, [(bx - 9.6, hy - 3.4), (bx - 12.0, hy + 0.4), (bx - 12.6, hy + 4.0), (bx - 12.2, hy + 7.0)], sw)
    if g.strike:
        snap(draw, bx, hy - 10.0, -90.0, r=2.6, col=(255, 250, 240), rim=HIPPO_MOUTH)
    # the rump is all of it, the hind legs one mass with it, the belly's pink between them
    body = [Poly(oval(bx, by - 19.6, 23.4, 14.8))]
    for s in (-1, 1):
        lft = 1.6 if (g.walking and step * s > 0) else 0.0
        lx = cx + s * 13.2
        body.append(Limb([(lx - s * 0.6, by - 14.0), (lx, base - 4.9 - lft)], [6.0, 5.4]))
    spine = Poly(_bez((bx - 26.0, by - 24.0), (bx, by - 20.0), (bx + 26.0, by - 24.0), 8) + [(bx + 26.0, by - 40.0), (bx - 26.0, by - 40.0)])
    under = Poly(_bez((bx - 7.2, by - 8.6), (bx, by - 6.6), (bx + 7.2, by - 8.6), 6) + [(bx + 7.2, base), (bx - 7.2, base)])
    _hp_mass(draw, body, sh=(1.9, 1.7), patches=[(spine, HIPPO_DK, shade(HIPPO_DK, 0.8)), (under, HIPPO_PINK, shade(HIPPO_PINK, 1.2))],
             gloss=(bx - 9.0, by - 29.0, 5.0, 1.4))
    for s in (-1, 1):
        stroke(draw, _bez((cx + s * 7.4, base - 4.6), (cx + s * 7.0, base - 9.0), (cx + s * 10.0, base - 11.6), 5), 0.9, HIPPO_INK)
    # the tail, a stub with a tuft, off the middle and swishing
    tsw = g.k(0.0, 1.0, -1.0, ready=1.2, strike=-1.0, walk=step)
    tail = [(bx + 3.0, by - 27.0), (bx + 6.0 + tsw * 1.0, by - 26.0), (bx + 8.6 + tsw * 2.4, by - 22.6)]
    mass(draw, [Limb(tail, [2.4, 2.0, 1.5]), Poly(lock(tail[-1][0], tail[-1][1] - 0.6, 1.2 + tsw * 1.2, 4.2, 2.0, 0.2))], HIPPO_DK, sh=(0.6, 0.6),
         hi=None, line_col=HIPPO_INK, lw=1.0)
    if g.ready:
        dust(draw, cx + 13.0, base - 0.6, k=0.5, col=(240, 230, 190), rim=(170, 150, 110))


def draw_mob_hippo(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _hippo_side(draw, g, cx, base, d)
    elif back:
        _hippo_back(draw, g, cx, base)
    else:
        _hippo_front(draw, g, cx, base)


MOB_DUNES_DRAW_FUNCTIONS = {
    'mob_scarab': draw_mob_scarab,
    'mob_vulture': draw_mob_vulture,
    'mob_saguaro': draw_mob_saguaro,
    'mob_hippo': draw_mob_hippo,
}


def main():
    for name, draw_func in MOB_DUNES_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
