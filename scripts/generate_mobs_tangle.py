#!/usr/bin/env python3
"""The mobs of the Tangle (plans/mmo-zones-3-tangle.md; design/mmo.md, *Mobs*): one for each of its five
lands. It is a zone added since the nine, so all five of its mobs are here, its first (the Caiman)
among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character
has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player. The
Tangle is a jungle river's delta under a bright grade a shade under the sky's: brown mud and black
water, moss and flowers, dark leaf litter under great trees, pale temple stone. Each of the five is made
to hold on its own land's ground there:

- the Caiman, of the mangroves (the zone's first), slow and heavy: low and long, an olive back in rows
  of scutes, a pale jaw line and belly, jaws a third of its length; on brown mud. Not the Monitor
  Lizard (slimmer, sand-coloured, the Archipelago's) nor the roster's Serpent or Hydra;
- the Dart Frog, of the orchid glades, quick, and it spits from a few cells off: small and sitting,
  cobalt blue blotched yellow, the brightest mob in the world on purpose, and it hops; on moss and
  flowers. Not the Mudslinger (the roster's brown-green swamp frog) nor the Giant Toad (big, warty,
  olive); drawn bigger than a frog is, as the Carrion Crow is (a frog's size is a pin from a screen
  away);
- the Giant Sloth, of the canopy, slow and heavy: it fills the frame, shaggy grey-brown gone green
  along its back, a cream mask of a face with a dark stripe through each eye, arms to the ground ending
  in three hooks; on dark leaf litter its pale shag holds. Not the Gorilla, the Bear or the Yeti;
- the Bloodfly, of the blackwater, quick: a mosquito the size of a dog hovering over its shadow, a
  dark thorax, an abdomen banded red, blurred pale wings, a needle; on dark mud. Not the Giant Bee
  (round, yellow and black) nor the Mantis;
- the Army Ant, of the sunken temple, quick: low and long, glossy brick red, a head mostly jaws, six
  legs and elbowed feelers; on pale stone and moss. Not the Scarab (round, blue-black and gold), the
  Beetle or the Spider.

None has the roster's big eye (`ms_eye`): a reptile's slit on a bump, a frog's black bead, small dark
eyes in a mask, a fly's dark compound eye, an ant's bead.

    python3 scripts/generate_mobs_tangle.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py             # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    TOOTH, Ell, Limb, Poly, arc_pts, blob, cel, creature_setup as _setup, generate_character, ink, lit, mix,
    shade, stroke,
)

STILL = (0, 0, 0, 0)


# ===================================================================
# CAIMAN -- the mangroves' mob and the zone's first: low and long, an olive back in rows of scutes, a
# pale jaw and belly, jaws a third of its length
# ===================================================================

# Slow and heavy, three to a camp: it lies along the ground the whole width of a tile, so it is long
# rather than tall. Olive, darker than the mangroves' mud is brown, with a pale jaw line that reads from a
# screen away, and two rows of scutes down its back.
CAI = (92, 108, 58)
CAI_DARK = (60, 72, 40)
CAI_BELLY = (214, 202, 150)
CAI_SCUTE = (72, 86, 46)
CAI_EYE = (232, 196, 64)
CAI_MOUTH = (150, 62, 58)


def _caiman_leg(draw, at, u, lift, far):
    """A short splayed leg at `u` along the body: down and out from it, a foot of three toes on the ground,
    lifted `lift` off it mid-stride."""
    col = CAI_DARK if far else CAI
    knee = at(u + 1.6, 2.6 + lift * 0.8)
    foot = at(u + 3.2, lift)
    cel(draw, Limb([at(u, 5.4), knee, foot], [2.6, 2.0, 1.6], cap=True), col, sh=(0.6, 0.4), tone=shade(col, 0.8), lw=0.8)
    for k in (-0.9, 0.0, 0.9):
        x, y = foot
        stroke(draw, [(x, y), (x + 1.8 * (1 if at(1, 0)[0] > at(0, 0)[0] else -1), y + 0.2 + k * 0.4)], 0.8, shade(col, 0.6))


def _caiman_side(draw, cx, base, d, ph, frame):
    def at(u, v):
        return (cx + d * u, base - v)

    gape = 1.6 if frame == 1 else 0.0
    sway = (0.0, 1.2, 0.0, -1.2)[frame]
    lift_a = (0.0, 1.6, 0.0, 0.0)[frame]     # the near front and far back legs step together
    lift_b = (0.0, 0.0, 0.0, 1.6)[frame]     # ...then the others
    # the far legs, under the body
    _caiman_leg(draw, at, 5.0, lift_b, True)
    _caiman_leg(draw, at, -8.0, lift_a, True)
    # the tail, tapering behind, swaying a little
    tail = Poly([at(-9.0, 8.8), at(-17.0, 7.4 + sway * 0.3), at(-23.5, 5.0 + sway), at(-25.2, 4.2 + sway),
                 at(-23.0, 3.6 + sway), at(-16.0, 3.4 + sway * 0.4), at(-9.0, 2.8)])
    cel(draw, tail, CAI, sh=(0.8, 0.8), tone=CAI_DARK, line_color=ink(CAI_DARK), lw=0.9,
        regions=[(Poly([at(-9.0, 3.6), at(-16.0, 3.4 + sway * 0.4), at(-23.0, 3.6 + sway), at(-16.0, 4.6), at(-9.0, 5.0)]), CAI_BELLY)])
    # the body, long and low, its belly pale
    body = [Ell(*at(-1.0, 6.2), 11.0, 4.4), Ell(*at(5.6, 6.4), 4.6, 3.8)]
    blob(draw, body, CAI, sh=(1.2, 1.2), tone=CAI_DARK, line_color=ink(CAI_DARK), lw=0.95,
         regions=[(Poly([at(-12.0, 3.4), at(8.0, 3.6), at(9.0, 5.2), at(-12.0, 5.0)]), CAI_BELLY)])
    # the head: a long flat snout, the upper jaw over the pale lower one, teeth along the line between
    jaw_top = Poly([at(5.0, 9.0), at(10.0, 9.4), at(14.0, 8.6), at(24.0, 7.6), at(25.4, 6.8), at(24.6, 5.8 + gape * 0.5),
                    at(12.0, 5.8 + gape * 0.5), at(6.0, 5.6)])
    jaw_low = Poly([at(6.0, 5.6), at(12.0, 5.4 - gape * 0.4), at(23.8, 5.0 - gape), at(24.4, 4.2 - gape), at(12.0, 3.6 - gape * 0.4),
                    at(6.0, 3.8)])
    if gape:
        Poly([at(10.0, 5.8 + gape * 0.5), at(24.0, 5.6 + gape * 0.5), at(23.8, 5.0 - gape), at(10.0, 5.2)]).draw(draw, fill=CAI_MOUTH)
    cel(draw, jaw_low, CAI_BELLY, sh=(0.6, 0.4), lw=0.8)
    cel(draw, jaw_top, CAI, sh=(0.9, 0.9), tone=CAI_DARK, line_color=ink(CAI_DARK), lw=0.9)
    for k in range(6):
        x, y = at(12.0 + k * 2.1, 5.7 + gape * 0.5)
        Poly([(x - 0.5, y - 0.2), (x + 0.5, y - 0.2), (x, y + 1.1)]).draw(draw, fill=TOOTH)
    # nostrils at its tip, the eye on its bump
    nx, ny = at(24.2, 7.6)
    Ell(nx, ny, 0.7, 0.5).draw(draw, fill=CAI_DARK)
    bx, by = at(8.4, 9.6)
    cel(draw, Ell(bx, by, 2.4, 1.8), CAI, sh=(0.4, 0.4), tone=CAI_DARK, line_color=ink(CAI_DARK), lw=0.7)
    ex, ey = at(8.9, 9.8)
    Ell(ex, ey, 1.1, 0.8).draw(draw, fill=CAI_EYE)
    stroke(draw, [(ex, ey - 0.7), (ex, ey + 0.7)], 0.45, (40, 30, 20))
    # the scutes, two rows along its back and on down the tail
    for k in range(9):
        u = 6.0 - k * 2.4
        v = 10.4 - abs(u + 1.0) * 0.12 if u > -9 else 9.0 - (-9 - u) * 0.18
        for off in (0.0, -1.3):
            x, y = at(u, v + off)
            cel(draw, Ell(x, y, 0.95, 0.7), CAI_SCUTE, sh=None, line_color=ink(CAI_SCUTE), lw=0.5)
    for k in range(4):
        x, y = at(-11.5 - k * 3.0, 8.0 - k * 1.1 + sway * k * 0.2)
        Poly([(x - 0.9, y + 0.6), (x, y - 1.0), (x + 0.9, y + 0.6)]).draw(draw, fill=CAI_SCUTE)
    # the near legs, over the body
    _caiman_leg(draw, at, 4.0, lift_a, False)
    _caiman_leg(draw, at, -7.0, lift_b, False)


def draw_mob_caiman(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _caiman_side(draw, cx, base, d, ph, frame)
        return

    def at(u, v):
        return (cx + u, base - v)

    step = (0, 1, 0, -1)[frame]
    # head-on and from behind it is a low wide thing: its legs splayed out either side, the body a broad
    # oval; head-on the flat snout toward us, a pale jaw line across it, the eyes up on their bumps; from
    # behind its back in rows of scutes and the tail toward us
    for s in (-1, 1):
        lift = 1.4 if step * s > 0 else 0.0
        for (v0, far) in ((7.0, True), (4.0, False)):
            col = CAI_DARK if far else CAI
            foot = at(s * (16.0 if not far else 13.0), (0.6 if not far else 2.4) + lift)
            cel(draw, Limb([at(s * 7.0, v0), at(s * 12.0, v0 + 1.2 + lift * 0.4), foot], [2.6, 2.1, 1.6], cap=True), col,
                sh=(0.6, 0.4), tone=shade(col, 0.8), lw=0.8)
    if back:
        tail = Poly([at(-4.4, 4.0), at(4.4, 4.0), at(2.2, -1.0), at(0.0, -1.4), at(-2.2, -1.0)])
        cel(draw, tail, CAI, sh=(0.6, 0.6), tone=CAI_DARK, line_color=ink(CAI_DARK), lw=0.9)
    body = [Ell(*at(0.0, 7.4), 10.4, 5.6)]
    blob(draw, body, CAI, sh=(1.2, 1.2), tone=CAI_DARK, line_color=ink(CAI_DARK), lw=0.95)
    if back:
        for row in range(4):
            for s in (-1, 1):
                x, y = at(s * 2.4, 10.6 - row * 2.2)
                cel(draw, Ell(x, y, 1.1, 0.8), CAI_SCUTE, sh=None, line_color=ink(CAI_SCUTE), lw=0.5)
        hx, hy = at(0.0, 13.0)
        cel(draw, Ell(hx, hy, 5.2, 2.6), CAI, sh=(0.6, 0.6), tone=CAI_DARK, line_color=ink(CAI_DARK), lw=0.8)
        for s in (-1, 1):
            cel(draw, Ell(hx + s * 2.6, hy - 1.4, 1.6, 1.2), CAI, sh=None, line_color=ink(CAI_DARK), lw=0.6)
        return
    # the snout toward us: broad and flat, the pale jaw under it, the teeth along the line
    gape = 1.2 if frame == 1 else 0.0
    snout = Poly([at(-6.0, 9.4), at(6.0, 9.4), at(5.4, 4.6 + gape * 0.5), at(-5.4, 4.6 + gape * 0.5)])
    jaw = Poly([at(-5.6, 4.8), at(5.6, 4.8), at(4.6, 2.6 - gape), at(-4.6, 2.6 - gape)])
    if gape:
        Poly([at(-5.0, 4.9 + gape * 0.5), at(5.0, 4.9 + gape * 0.5), at(4.6, 3.6 - gape), at(-4.6, 3.6 - gape)]).draw(draw, fill=CAI_MOUTH)
    cel(draw, jaw, CAI_BELLY, sh=(0.0, 0.5), lw=0.8)
    cel(draw, snout, CAI, sh=(0.8, 0.8), tone=CAI_DARK, line_color=ink(CAI_DARK), lw=0.9)
    for k in range(-2, 3):
        x, y = at(k * 1.9, 4.7 + gape * 0.5)
        Poly([(x - 0.5, y - 0.2), (x + 0.5, y - 0.2), (x, y + 1.0)]).draw(draw, fill=TOOTH)
    for s in (-1, 1):
        nx, ny = at(s * 1.4, 8.4)
        Ell(nx, ny, 0.6, 0.45).draw(draw, fill=CAI_DARK)
        bx, by = at(s * 4.2, 11.0)
        cel(draw, Ell(bx, by, 2.2, 1.7), CAI, sh=(0.3, 0.3), tone=CAI_DARK, line_color=ink(CAI_DARK), lw=0.7)
        Ell(bx, by - 0.1, 1.1, 0.8).draw(draw, fill=CAI_EYE)
        stroke(draw, [(bx, by - 0.7), (bx, by + 0.6)], 0.45, (40, 30, 20))


# ===================================================================
# DART FROG -- the orchid glades' mob: small and sitting, cobalt blue blotched yellow, the brightest
# mob in the world on purpose; it hops, and it spits from a few cells off
# ===================================================================

FROG = (40, 96, 232)
FROG_DARK = (24, 58, 156)
FROG_SPOT = (252, 214, 44)
FROG_BELLY = (92, 140, 246)
FROG_EYE = (16, 18, 34)
FROG_K = 1.35       # drawn this much bigger than it is authored, about its feet: a frog's size is a pin


def _frog_spots(at, marks):
    return [(Ell(*at(u, v), rx * FROG_K, ry * FROG_K), FROG_SPOT) for (u, v, rx, ry) in marks]


def _frog_side(draw, cx, base, d, frame):
    K = FROG_K
    hop = (0.0, 6.0, 0.0, 3.4)[frame]
    up = base - hop

    def at(u, v):
        return (cx + d * u * K, up - v * K)

    air = hop > 0.5
    stretch = (0.0, 1.0, 0.0, 0.6)[frame]
    # the far legs
    if air:
        cel(draw, Limb([at(-3.0, 3.6), at(-7.0 - stretch * 2.0, 1.6), at(-10.0 - stretch * 3.0, 0.6)], [1.6, 1.2, 0.8], cap=True),
            FROG_DARK, sh=None, lw=0.7)
    # the body, rising to the head; in the air stretched out level
    if air:
        body = [Ell(*at(0.0, 5.4), 6.6 * K, 3.6 * K), Ell(*at(4.8, 6.4), 3.8 * K, 3.2 * K)]
    else:
        body = [Ell(*at(-0.6, 4.8), 5.6 * K, 4.4 * K), Ell(*at(3.8, 7.2), 3.8 * K, 3.4 * K)]
    spots = _frog_spots(at, ((-1.4, 7.0, 1.4, 1.0), (2.6, 9.4, 1.2, 0.8), (-3.6, 4.0, 1.1, 0.9)) if not air else
                        ((-1.8, 7.4, 1.3, 0.9), (3.0, 8.6, 1.1, 0.8), (-4.6, 5.8, 1.0, 0.8)))
    blob(draw, body, FROG, sh=(1.0, 1.0), tone=FROG_DARK, line_color=ink(FROG_DARK), lw=0.9,
         regions=spots + [(Poly([at(-6.0, 2.0), at(6.0, 2.6), at(6.0, 4.4), at(-6.0, 3.6)]), FROG_BELLY)])
    # the near hind leg: folded beside it sitting, kicked out behind in the air
    if air:
        leg = Limb([at(-2.6, 4.2), at(-7.4 - stretch * 2.0, 3.0), at(-11.0 - stretch * 2.6, 1.6)], [2.4, 1.6, 0.9], cap=True)
    else:
        leg = Limb([at(-2.4, 4.8), at(-5.0, 2.4), at(0.6, 0.6), at(3.0, 0.3)], [2.6, 2.4, 1.2, 0.8], cap=True)
    cel(draw, leg, FROG, sh=(0.5, 0.5), tone=FROG_DARK, line_color=ink(FROG_DARK), lw=0.8,
        regions=[(Ell(*at(-4.2, 3.4), 1.2 * K, 0.8 * K), FROG_SPOT)])
    # the near front leg, under its chin, reaching forward in the air
    arm = Limb([at(3.6, 4.6), at(5.4 + stretch * 2.0, 2.0 - stretch * 0.6), at(6.4 + stretch * 3.0, 0.4 - stretch * 0.4)],
               [1.4, 1.1, 0.8], cap=True)
    cel(draw, arm, FROG, sh=None, line_color=ink(FROG_DARK), lw=0.7)
    # the eye, a black bead up on its head, a glint in it
    ex, ey = at(4.6, 9.4 if not air else 8.4)
    cel(draw, Ell(ex, ey, 1.6 * K, 1.4 * K), FROG, sh=None, line_color=ink(FROG_DARK), lw=0.7)
    Ell(ex + d * 0.3, ey, 1.1 * K, 1.0 * K).draw(draw, fill=FROG_EYE)
    Ell(ex + d * 0.8, ey - 0.6, 0.45, 0.45).draw(draw, fill=(240, 246, 255))
    # its mouth line
    stroke(draw, [at(7.4, 6.6 if not air else 5.8), at(4.8, 6.0 if not air else 5.2)], 0.5, FROG_DARK)


def draw_mob_dartfrog(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _frog_side(draw, cx, base, d, frame)
        return
    K = FROG_K
    hop = (0.0, 6.0, 0.0, 3.4)[frame]
    up = base - hop
    air = hop > 0.5

    def at(u, v):
        return (cx + u * K, up - v * K)

    # head-on and from behind: sitting square, its hind legs' knees out either side, its front legs
    # under its chin; in the air its legs hang out under it, its feet spread
    for s in (-1, 1):
        if air:
            leg = Limb([at(s * 3.0, 3.0), at(s * 6.0, 0.8), at(s * 7.2, -1.4)], [2.0, 1.4, 0.9], cap=True)
        else:
            leg = Limb([at(s * 3.2, 3.6), at(s * 7.0, 4.4), at(s * 6.0, 0.6), at(s * 3.6, 0.3)], [2.4, 2.2, 1.2, 0.8], cap=True)
        cel(draw, leg, FROG, sh=(0.4, 0.4), tone=FROG_DARK, line_color=ink(FROG_DARK), lw=0.8,
            regions=[(Ell(*at(s * 6.0, 3.6), 1.1 * K, 0.8 * K), FROG_SPOT)])
    body = [Ell(*at(0.0, 5.0), 5.8 * K, 4.6 * K), Ell(*at(0.0, 8.0), 4.6 * K, 3.2 * K)]
    marks = ((-2.4, 6.6, 1.3, 0.9), (2.2, 7.6, 1.2, 0.9), (0.0, 3.4, 1.0, 0.7)) if not back else \
        ((0.0, 8.0, 1.4, 1.0), (-2.6, 5.4, 1.2, 0.9), (2.8, 4.8, 1.1, 0.8), (0.6, 3.0, 0.9, 0.7))
    blob(draw, body, FROG, sh=(1.0, 1.0), tone=FROG_DARK, line_color=ink(FROG_DARK), lw=0.9, regions=_frog_spots(at, marks))
    if not back:
        for s in (-1, 1):
            arm = Limb([at(s * 2.4, 3.4), at(s * 2.8, 0.4)], [1.3, 0.9], cap=True)
            cel(draw, arm, FROG, sh=None, line_color=ink(FROG_DARK), lw=0.7)
        stroke(draw, arc_pts(*at(0.0, 6.6), 3.2 * K, 0.9 * K, 20, 160, 8), 0.55, FROG_DARK)
    for s in (-1, 1):
        ex, ey = at(s * 3.0, 10.0)
        cel(draw, Ell(ex, ey, 1.6 * K, 1.4 * K), FROG, sh=None, line_color=ink(FROG_DARK), lw=0.7)
        if not back:
            Ell(ex, ey + 0.2, 1.1 * K, 1.0 * K).draw(draw, fill=FROG_EYE)
            Ell(ex - 0.5, ey - 0.4, 0.45, 0.45).draw(draw, fill=(240, 246, 255))


# ===================================================================
# GIANT SLOTH -- the canopy's mob: it fills the frame, shaggy grey-brown gone green along its back, a
# cream mask of a face, arms to the ground ending in three hooks
# ===================================================================

SLOTH = (156, 138, 112)
SLOTH_DARK = (110, 94, 74)
SLOTH_GREEN = (122, 150, 84)
SLOTH_MASK = (238, 226, 196)
SLOTH_STRIPE = (66, 50, 38)
SLOTH_HOOK = (232, 222, 196)


def _shag(at, pts, n=3, k=1.0):
    """A shaggy edge: tufts of fur hanging off the points, each a short drop of the coat."""
    out = []
    for (u, v) in pts:
        x, y = at(u, v)
        out.append(Poly([(x - 1.4 * k, y - 0.6), (x + 1.4 * k, y - 0.6), (x + 0.4 * k, y + 2.4 * k)]))
    return out


def _sloth_arm(draw, pts, widths, col, d):
    """A long arm through `pts`, shaggy: tufts of fur hanging off its back edge, a few strokes of fur
    down it."""
    tufts = []
    for (x, y) in pts[:-1]:
        tufts.append(Poly([(x - d * 1.6 - 1.2, y - 0.6), (x - d * 1.6 + 1.2, y - 0.6), (x - d * 3.0, y + 3.4)]))
    blob(draw, [Limb(pts, widths, cap=True)] + tufts, col, sh=(0.8, 0.6), tone=shade(col, 0.8),
         line_color=ink(SLOTH_DARK), lw=0.9)
    for k in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        for t in (0.35, 0.7):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            stroke(draw, [(x - 0.6, y - 1.2), (x + 0.2, y + 1.4)], 0.5, shade(col, 0.9))


def _sloth_hooks(draw, x, y, d):
    """Three long hooks off a hand at (x, y), curled toward the ground ahead (or toward us)."""
    for k in (-1, 0, 1):
        if d:
            pts = [(x + k * 0.5, y), (x + d * 2.6 + k * 0.4, y + 1.6 + k * 0.3), (x + d * 3.4 + k * 0.4, y + 3.4 + k * 0.2),
                   (x + d * 2.4 + k * 0.4, y + 4.2)]
        else:
            pts = [(x + k * 1.6, y), (x + k * 2.0, y + 2.0), (x + k * 1.8 + 0.6, y + 3.8), (x + k * 1.2 + 0.4, y + 4.4)]
        cel(draw, Limb(pts, [1.0, 0.8, 0.6, 0.25], cap=False), SLOTH_HOOK, sh=None,
            line_color=mix(ink(SLOTH_HOOK), SLOTH_HOOK, 0.3), lw=0.5)


def _sloth_face(draw, fx, fy, d, k=1.0):
    """The cream mask, a dark stripe from each small eye back across the face, the dark nose, a smile."""
    if d:
        cel(draw, Ell(fx, fy, 3.6 * k, 3.2 * k), SLOTH_MASK, sh=(0.4, 0.4), lw=0.7)
        stroke(draw, [(fx - d * 2.8 * k, fy - 0.8 * k), (fx + d * 0.6 * k, fy - 0.4 * k)], 1.2 * k, SLOTH_STRIPE)
        Ell(fx + d * 0.4 * k, fy - 0.5 * k, 0.7 * k, 0.7 * k).draw(draw, fill=(20, 16, 12))
        cel(draw, Ell(fx + d * 2.9 * k, fy + 0.6 * k, 1.0 * k, 0.8 * k), (52, 40, 32), sh=None, lw=0.5)
        stroke(draw, [(fx + d * 2.4 * k, fy + 1.8 * k), (fx + d * 1.0 * k, fy + 2.1 * k)], 0.5, SLOTH_STRIPE)
        return
    cel(draw, Ell(fx, fy, 5.0 * k, 4.0 * k), SLOTH_MASK, sh=(0.4, 0.4), lw=0.7)
    for s in (-1, 1):
        stroke(draw, [(fx + s * 1.2 * k, fy - 0.8 * k), (fx + s * 4.4 * k, fy - 0.2 * k)], 1.3 * k, SLOTH_STRIPE)
        Ell(fx + s * 1.6 * k, fy - 0.8 * k, 0.75 * k, 0.75 * k).draw(draw, fill=(20, 16, 12))
    cel(draw, Ell(fx, fy + 0.9 * k, 1.2 * k, 0.9 * k), (52, 40, 32), sh=None, lw=0.5)
    stroke(draw, arc_pts(fx, fy + 1.6 * k, 1.8 * k, 0.9 * k, 20, 160, 6), 0.5, SLOTH_STRIPE)


def _sloth_side(draw, cx, base, d, frame):
    def at(u, v):
        return (cx + d * u, base - v)

    reach = (0.0, 2.6, 0.0, -2.6)[frame]     # the arms swing slowly, one forward as the other goes back
    lift = (0.0, 1.4, 0.0, 1.4)[frame]
    # the far arm, behind the body
    far_hand = at(9.0 - reach, 4.6 + (lift if frame == 3 else 0.0))
    _sloth_arm(draw, [at(4.0, 26.0), at(8.6 - reach * 0.4, 14.0), far_hand], [3.4, 2.8, 2.0], SLOTH_DARK, d)
    _sloth_hooks(draw, far_hand[0], far_hand[1] - 0.2, d)
    # short bowed legs
    for (u, col) in ((-6.0, SLOTH_DARK), (-2.0, SLOTH)):
        cel(draw, Limb([at(u, 12.0), at(u - 1.0, 5.0), at(u + 0.6, 1.2)], [4.0, 3.4, 2.8], cap=True), col, sh=None,
            line_color=ink(SLOTH_DARK), lw=0.9)
        fx, fy = at(u + 0.6, 0.6)
        cel(draw, Ell(fx + d * 1.4, fy, 3.0, 1.2), shade(col, 0.4), sh=None, lw=0.7)
    # the body: a great shaggy round leaning forward, gone green along the back
    body = [Ell(*at(-1.0, 20.0), 11.0, 11.6), Ell(*at(3.0, 26.0), 8.0, 7.0)]
    shag = _shag(at, [(-10.6 + k * 2.6, 10.2 + abs(k - 3) * 0.4) for k in range(8)] + [(-11.6, 15.0), (-12.0, 20.0)])
    blob(draw, body + shag, SLOTH, sh=(1.6, 1.4), tone=SLOTH_DARK, line_color=ink(SLOTH_DARK), lw=1.0,
         regions=[(Poly([at(-12.0, 22.0), at(-6.0, 30.6), at(2.0, 33.4), at(5.0, 33.0), at(-2.0, 27.0), at(-9.0, 18.0)]), SLOTH_GREEN)])
    for k in range(5):
        stroke(draw, [at(-8.0 + k * 2.6, 22.0 - (k % 2) * 2.0), at(-8.8 + k * 2.6, 18.0 - (k % 2) * 2.0)], 0.5, SLOTH_DARK)
    # the head, small and round, forward and low on its shoulders
    hx, hy = at(9.6, 27.0)
    cel(draw, Ell(hx, hy, 5.2, 4.8), SLOTH, sh=(0.8, 0.8), tone=SLOTH_DARK, line_color=ink(SLOTH_DARK), lw=0.9)
    _sloth_face(draw, hx + d * 1.6, hy + 0.6, d)
    # the near arm, long, down to the ground ahead of it, the hooks curled on the ground
    hand = at(12.0 + reach, 4.6 + (lift if frame == 1 else 0.0))
    _sloth_arm(draw, [at(4.6, 25.0), at(10.4 + reach * 0.4, 13.4), hand], [3.8, 3.0, 2.2], SLOTH, d)
    _sloth_hooks(draw, hand[0], hand[1] - 0.4, d)


def draw_mob_giantsloth(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _sloth_side(draw, cx, base, d, frame)
        return

    def at(u, v):
        return (cx + u, base - v)

    swing = (0.0, 1.8, 0.0, -1.8)[frame]
    # head-on: the great round of it, the mask, the arms hanging to the ground either side, the hooks curled
    # on it; from behind, its back gone green, the arms the same
    for s in (-1, 1):
        cel(draw, Limb([at(s * 3.6, 12.0), at(s * 4.4, 4.0), at(s * 3.4, 0.8)], [4.0, 3.4, 2.8], cap=True), SLOTH_DARK,
            sh=None, line_color=ink(SLOTH_DARK), lw=0.9)
    body = [Ell(*at(0.0, 19.0), 12.6, 12.0)]
    shag = _shag(at, [(-12.6 + k * 3.15, 7.6 + abs(k - 4) * 0.5) for k in range(9)])
    regions = [(Ell(*at(-2.6, 25.0), 7.0, 5.0), SLOTH_GREEN), (Ell(*at(3.4, 22.0), 6.0, 4.4), SLOTH_GREEN),
               (Ell(*at(-1.0, 18.4), 4.0, 2.6), SLOTH_GREEN)] if back else \
        [(Ell(*at(0.0, 15.0), 7.0, 6.4), lit(SLOTH, 0.4))]
    blob(draw, body + shag, SLOTH, sh=(1.6, 1.4), tone=SLOTH_DARK, line_color=ink(SLOTH_DARK), lw=1.0, regions=regions)
    hx, hy = at(0.0, 32.0)
    cel(draw, Ell(hx, hy, 6.0, 5.4), SLOTH, sh=(0.8, 0.8), tone=SLOTH_DARK, line_color=ink(SLOTH_DARK), lw=0.9,
        regions=[(Ell(hx, hy - 3.6, 5.0, 2.0), SLOTH_GREEN)] if back else [])
    if not back:
        _sloth_face(draw, hx, hy + 0.8, 0)
    for s in (-1, 1):
        sw = swing * s
        hand = at(s * 15.6, 4.6 + max(0.0, sw) * 0.8)
        _sloth_arm(draw, [at(s * 10.0, 26.0), at(s * 15.0 + sw * 0.3, 13.0), hand], [3.8, 3.0, 2.2], SLOTH, -s)
        _sloth_hooks(draw, hand[0], hand[1] - 0.6, 0)


# ===================================================================
# BLOODFLY -- the blackwater's mob: a mosquito the size of a dog, hovering over its shadow: a dark
# thorax, an abdomen banded red, blurred pale wings, a needle
# ===================================================================

FLY = (66, 58, 72)
FLY_DARK = (40, 34, 46)
FLY_RED = (184, 40, 54)
FLY_BAND = (96, 22, 34)
FLY_WING = (226, 236, 242, 150)
FLY_WING_LINE = (150, 170, 186, 200)
FLY_EYE = (120, 24, 36)


def _fly_wing(draw, root, tip, w, back=False):
    """A wing, blurred in its beat: a long pale ellipse from root to tip, seen through, a vein or two."""
    (x0, y0), (x1, y1) = root, tip
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    ln = math.hypot(x1 - x0, y1 - y0)
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    pts = [(mx + math.cos(math.radians(ang)) * ln * 0.5 * math.cos(math.radians(t)) - math.sin(math.radians(ang)) * w * math.sin(math.radians(t)),
            my + math.sin(math.radians(ang)) * ln * 0.5 * math.cos(math.radians(t)) + math.cos(math.radians(ang)) * w * math.sin(math.radians(t)))
           for t in range(0, 360, 20)]
    layer = draw.sub()     # seen through: laid over what is under it, not in place of it
    Poly(pts).draw(layer, fill=FLY_WING, outline=FLY_WING_LINE, width=0.6)
    stroke(layer, [root, (x0 + (x1 - x0) * 0.85, y0 + (y1 - y0) * 0.85)], 0.45, FLY_WING_LINE)
    draw.merge(layer)


def _fly_legs(draw, at, frame, side=True):
    """Six long thin legs dangling under it, a little apart, swinging a little as it hovers."""
    sw = (0.0, 0.8, 0.0, -0.8)[frame]
    for (u, spread, ln) in ((2.4, 3.6, 11.0), (0.0, 1.0, 12.0), (-2.2, -2.6, 11.0)):
        knee = at(u + spread * 0.5 + sw * 0.3, -3.0)
        foot = at(u + spread + sw, -3.0 - ln * 0.6)
        stroke(draw, [at(u, 1.0), knee, foot], 0.7, FLY_DARK)


def _fly_side(draw, cx, base, d, frame):
    hover = (16.0, 17.4, 16.0, 14.8)[frame]

    def at(u, v):
        return (cx + d * u, base - hover - v)

    beat = (0.0, 1.0, 0.0, -1.0)[frame]
    # the far wing, then the legs
    _fly_wing(draw, at(0.6, 4.0), at(-9.0, 9.0 + beat * 6.0), 2.4)
    _fly_legs(draw, at, frame)
    # the abdomen, long and tilted down behind, banded red and dark
    abd = Poly(arc_pts(*at(-9.0, 0.6), 10.0, 3.6, 0, 360, 24))
    bands = [(Poly([at(-4.0 - k * 4.0, 5.0), at(-2.4 - k * 4.0, 5.0), at(-2.4 - k * 4.0, -4.0), at(-4.0 - k * 4.0, -4.0)]), FLY_BAND)
             for k in range(4)]
    cel(draw, abd, FLY_RED, sh=(0.8, 0.8), tone=shade(FLY_RED, 0.7), line_color=ink(FLY_BAND), lw=0.8, regions=bands)
    # the thorax, a dark hump
    cel(draw, Ell(*at(1.6, 2.4), 4.6, 4.0), FLY, sh=(0.8, 0.8), tone=FLY_DARK, line_color=ink(FLY_DARK), lw=0.85)
    # the head, a dark eye over most of it, the needle down and ahead of it
    hx, hy = at(6.4, 1.2)
    cel(draw, Ell(hx, hy, 2.6, 2.4), FLY, sh=(0.4, 0.4), tone=FLY_DARK, line_color=ink(FLY_DARK), lw=0.7)
    Ell(hx + d * 0.5, hy - 0.3, 1.6, 1.6).draw(draw, fill=FLY_EYE)
    Ell(hx + d * 0.9, hy - 0.9, 0.5, 0.5).draw(draw, fill=(250, 200, 200))
    stroke(draw, [at(7.6, 0.0), at(12.0, -3.6), at(15.0, -6.4)], 0.8, FLY_DARK)
    stroke(draw, [at(8.0, 2.4), at(10.6, 4.6)], 0.5, FLY_DARK)
    # the near wing
    _fly_wing(draw, at(1.8, 4.4), at(-8.0, 10.0 + beat * 7.0), 2.8)


def draw_mob_bloodfly(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _fly_side(draw, cx, base, d, frame)
        return
    hover = (16.0, 17.4, 16.0, 14.8)[frame]

    def at(u, v):
        return (cx + u, base - hover - v)

    beat = (0.0, 1.0, 0.0, -1.0)[frame]
    # head-on: the thorax, the head under it with the needle down toward us, wings out either side, the
    # legs dangling; from behind, the abdomen toward us, its red bands, the wings over it
    for s in (-1, 1):
        for (u, ln) in ((2.0, 11.0), (4.0, 10.0), (0.8, 12.0)):
            stroke(draw, [at(s * u * 0.6, 0.0), at(s * (u + 1.4), -3.4), at(s * (u + 2.6), -3.4 - ln * 0.6)], 0.7, FLY_DARK)
    if back:
        for s in (-1, 1):
            _fly_wing(draw, at(s * 1.4, 4.2), at(s * 14.0, 8.4 + beat * 6.0), 2.8)
        abd = Poly(arc_pts(*at(0.0, -1.4), 4.2, 7.0, 0, 360, 24))
        bands = [(Poly([at(-6.0, 2.6 - k * 3.2), at(6.0, 2.6 - k * 3.2), at(6.0, 1.2 - k * 3.2), at(-6.0, 1.2 - k * 3.2)]), FLY_BAND)
                 for k in range(4)]
        cel(draw, Ell(*at(0.0, 4.2), 4.4, 3.6), FLY, sh=(0.8, 0.8), tone=FLY_DARK, line_color=ink(FLY_DARK), lw=0.85)
        cel(draw, abd, FLY_RED, sh=(0.8, 0.8), tone=shade(FLY_RED, 0.7), line_color=ink(FLY_BAND), lw=0.8, regions=bands)
        return
    for s in (-1, 1):
        _fly_wing(draw, at(s * 1.4, 4.6), at(s * 14.0, 8.4 + beat * 6.0), 2.8)
    cel(draw, Ell(*at(0.0, 5.0), 4.6, 3.8), FLY, sh=(0.8, 0.8), tone=FLY_DARK, line_color=ink(FLY_DARK), lw=0.85,
        regions=[(Ell(*at(0.0, 8.0), 2.2, 1.0), FLY_RED)])
    hx, hy = at(0.0, 1.0)
    cel(draw, Ell(hx, hy, 3.0, 2.4), FLY, sh=(0.4, 0.4), tone=FLY_DARK, line_color=ink(FLY_DARK), lw=0.7)
    for s in (-1, 1):
        Ell(hx + s * 1.5, hy - 0.4, 1.3, 1.4).draw(draw, fill=FLY_EYE)
        Ell(hx + s * 1.1, hy - 1.0, 0.45, 0.45).draw(draw, fill=(250, 200, 200))
    stroke(draw, [at(0.0, -1.0), at(0.4, -6.0), at(0.6, -10.0)], 0.8, FLY_DARK)


# ===================================================================
# ARMY ANT -- the sunken temple's mob: low and long, glossy brick red, a head mostly jaws
# ===================================================================

ANT = (174, 60, 38)
ANT_DARK = (112, 34, 24)
ANT_GLOSS = (240, 150, 116)
ANT_JAW = (92, 32, 22)
ANT_EYE = (24, 14, 12)
ANT_K = 1.22        # drawn bigger than it is authored, about its feet: an ant the size of a dog, low and long


def _ant_legs(draw, at, frame, far):
    """Six legs, three a side, walked in turns: the front and back of one side with the middle of the
    other, then the rest. A leg is a thigh up and out from the waist and a long shin down to the ground."""
    col = ANT_DARK if far else ANT
    sets = ((0, 2) if far else (1,), (1,) if far else (0, 2))
    for k, (u0, reach) in enumerate(((3.6, 5.0), (1.0, 1.0), (-1.6, -4.6))):
        moving = k in sets[0] if frame == 1 else k in sets[1] if frame == 3 else False
        lift = 1.6 if moving else 0.0
        sw = 1.4 if moving else 0.0
        knee = at(u0 + reach * 0.5 + sw * 0.5, 7.0 + lift)
        foot = at(u0 + reach + sw, lift)
        cel(draw, Limb([at(u0, 4.4), knee, foot], [1.1, 0.85, 0.55], cap=True), col, sh=None, line_color=ink(ANT_DARK), lw=0.55)


def _ant_side(draw, cx, base, d, frame):
    K = ANT_K

    def at(u, v):
        return (cx + d * u * K, base - v * K)

    wave = (0.0, 1.2, 0.0, -1.2)[frame]
    _ant_legs(draw, at, frame, True)
    # the gaster, a big glossy oval behind; the waist's two little nodes; the thorax; the head and its jaws
    gaster = Ell(*at(-10.6, 5.6), 6.4 * K, 4.2 * K)
    cel(draw, gaster, ANT, sh=(1.0, 1.0), tone=ANT_DARK, line_color=ink(ANT_DARK), lw=0.85,
        regions=[(Ell(*at(-12.0, 7.6), 3.0 * K, 1.3 * K), ANT_GLOSS)])
    for u in (-3.6, -2.0):
        cel(draw, Ell(*at(u, 5.4), 1.2 * K, 1.3 * K), ANT, sh=None, line_color=ink(ANT_DARK), lw=0.6)
    thorax = [Ell(*at(1.0, 5.6), 3.4 * K, 2.2 * K), Ell(*at(3.4, 6.4), 2.0 * K, 1.8 * K)]
    blob(draw, thorax, ANT, sh=(0.8, 0.8), tone=ANT_DARK, line_color=ink(ANT_DARK), lw=0.8,
         regions=[(Ell(*at(0.4, 7.0), 1.6 * K, 0.6 * K), ANT_GLOSS)])
    hx, hy = at(8.4, 6.8)
    cel(draw, Ell(hx, hy, 4.4 * K, 3.8 * K), ANT, sh=(0.8, 0.8), tone=ANT_DARK, line_color=ink(ANT_DARK), lw=0.85,
        regions=[(Ell(*at(7.4, 9.0), 2.0 * K, 0.8 * K), ANT_GLOSS)])
    Ell(*at(9.6, 7.8), 0.9 * K, 0.8 * K).draw(draw, fill=ANT_EYE)
    # the jaws, two great curved blades out ahead of it, dark to pale tips, opening and shutting as it goes
    gape = (0.8, 2.0, 0.8, 0.3)[frame]
    for (sgn, col) in ((1, shade(ANT_JAW, 0.3)), (-1, ANT_JAW)):
        jaw = Limb([at(11.4, 6.0 + sgn * 0.8), at(14.8, 6.0 + sgn * (1.2 + gape)), at(17.0, 5.6 + sgn * gape * 0.5)], [2.4, 1.8, 0.4], cap=False)
        cel(draw, jaw, col, sh=None, line_color=ink(ANT_JAW), lw=0.6)
        tx, ty = at(16.4, 5.6 + sgn * gape * 0.55)
        Ell(tx, ty, 0.9, 0.6).draw(draw, fill=(214, 150, 110))
    # the feelers, elbowed, waving
    stroke(draw, [at(10.0, 9.4), at(11.6, 13.4 + wave), at(15.0, 14.0 + wave * 1.4)], 0.6, ANT_DARK)
    _ant_legs(draw, at, frame, False)


def draw_mob_armyant(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _ant_side(draw, cx, base, d, frame)
        return
    K = ANT_K

    def at(u, v):
        return (cx + u * K, base - v * K)

    wave = (0.0, 1.2, 0.0, -1.2)[frame]
    # head-on: the head and its jaws toward us, the feelers up, the legs out either side; from behind, the
    # glossy gaster toward us and the head beyond it
    for s in (-1, 1):
        for k, (v0, out) in enumerate(((5.6, 6.0), (5.0, 8.0), (4.4, 7.0))):
            moving = (frame == 1 and (k % 2 == 0) == (s > 0)) or (frame == 3 and (k % 2 == 0) == (s < 0))
            lift = 1.4 if moving else 0.0
            cel(draw, Limb([at(s * 2.0, v0), at(s * out, v0 + 2.6 + lift), at(s * (out + 2.4), lift + k * 0.4)], [1.0, 0.8, 0.55], cap=True),
                ANT_DARK if k == 1 else ANT, sh=None, line_color=ink(ANT_DARK), lw=0.55)
    if back:
        hx, hy = at(0.0, 8.2)
        cel(draw, Ell(hx, hy, 3.4 * K, 2.6 * K), ANT_DARK, sh=None, line_color=ink(ANT_DARK), lw=0.8)
        for s in (-1, 1):
            stroke(draw, [at(s * 1.6, 9.6), at(s * 3.4, 13.0 + wave * s), at(s * 6.0, 13.6 + wave * s)], 0.6, ANT_DARK)
        cel(draw, Ell(*at(0.0, 5.4), 3.2 * K, 2.2 * K), ANT, sh=(0.6, 0.6), tone=ANT_DARK, line_color=ink(ANT_DARK), lw=0.8)
        cel(draw, Ell(*at(0.0, 3.4), 5.4 * K, 4.4 * K), ANT, sh=(1.0, 1.0), tone=ANT_DARK, line_color=ink(ANT_DARK), lw=0.85,
            regions=[(Ell(*at(-1.6, 5.0), 2.2 * K, 1.2 * K), ANT_GLOSS)])
        return
    cel(draw, Ell(*at(0.0, 7.8), 4.4 * K, 2.8 * K), ANT_DARK, sh=None, line_color=ink(ANT_DARK), lw=0.8)
    hx, hy = at(0.0, 6.2)
    cel(draw, Ell(hx, hy, 5.2 * K, 4.4 * K), ANT, sh=(0.8, 0.8), tone=ANT_DARK, line_color=ink(ANT_DARK), lw=0.85,
        regions=[(Ell(*at(-1.6, 8.6), 2.2 * K, 0.9 * K), ANT_GLOSS)])
    for s in (-1, 1):
        Ell(*at(s * 2.6, 6.6), 0.9 * K, 0.9 * K).draw(draw, fill=ANT_EYE)
        stroke(draw, [at(s * 1.4, 8.4), at(s * 3.6, 12.6 + wave * s), at(s * 6.4, 13.2 + wave * s)], 0.6, ANT_DARK)
    gape = (0.8, 2.0, 0.8, 0.3)[frame]
    for s in (-1, 1):
        jaw = Limb([at(s * 2.6, 3.0), at(s * (4.4 + gape), 1.0), at(s * (1.0 + gape * 0.6), -1.0)], [2.4, 1.8, 0.4], cap=False)
        cel(draw, jaw, ANT_JAW, sh=None, line_color=ink(ANT_JAW), lw=0.6)
        tx, ty = at(s * (1.4 + gape * 0.6), -0.6)
        Ell(tx, ty, 0.8, 0.6).draw(draw, fill=(214, 150, 110))


MOB_TANGLE_DRAW_FUNCTIONS = {
    "mob_caiman": draw_mob_caiman,
    "mob_dartfrog": draw_mob_dartfrog,
    "mob_sloth": draw_mob_giantsloth,
    "mob_bloodfly": draw_mob_bloodfly,
    "mob_ant": draw_mob_armyant,
}


def main():
    for name, draw_func in MOB_TANGLE_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_TANGLE_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
