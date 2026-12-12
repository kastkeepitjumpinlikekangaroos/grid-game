#!/usr/bin/env python3
"""The mobs of the Arcanum (plans/mmo-bigger-world-zone-arcanum.md; design/mmo.md, *Mobs*): one for each of its five
lands, five things a college of mages made, grew, summoned or set to watch, and lost hold of. It is a zone added since
the nine, so all five of its mobs are here, its first (the Living Tome) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character has, four facings
by eight poses, drawn with the same kit and held to the same rules (scripts/SPRITES.md), and is read at a glance as a
creature of its ground and not as a player. The Arcanum is a violet twilight lit by its runes and its aether: the
library's pale flagstones and violet grass, the rune fields' violet grass, the crystal gardens' grass and crystal, the
alembic marsh's olive wet ground, the observatory heights' gravel and paving. Each of the five lays its poses out itself
(`mob_kit`: SPRITES.md, *A mob's own poses*), and is coloured to hold on its own land's ground:

- the Living Tome, of the library's ruins (the zone's first), quick and many: a fat old book of red leather with gold
  corners flying on two fans of its own pages, a face on its front cover (two glaring eyes under the brass clasp drawn
  down as a brow), its page edges along its foot for a mouth of teeth, a ribbon bookmark trailing under it for a tail.
  It flaps, its pages riffling; lifts its cover to show a maw of page-teeth; and lunges and snaps it shut;
- the Runeguard, of the rune fields round the town, slow and heavy: it fills the frame, a standing stone that got up,
  pale grey going violet in its shade, moss on its shoulders, two slanted eyes and runes down its front glowing cyan,
  stubby stone legs and fists like boulders. It stomps, its runes pulsing; heaves a fist over its head and slams it
  down, the runes blazing;
- the Familiar, of the crystal gardens, quick, and it throws from a few cells off: a small black cat-spirit with bat's
  wings, a head a size up with big violet eyes and a gold crescent on its brow, a long tail with a cyan flame at its
  tip, hovering over its shadow. It flits, its wings beating; rears with witchfire gathering between its paws and is
  kicked back as it spits the bolt;
- the Homunculus, of the alembic marsh, quick, and it throws from a few cells off: a little lumpy man in a pale lilac
  with green blotches, grown in a flask whose broken neck is still round his middle like a skirt of glass, a cork for a
  hat, big round eyes, stubby arms. It waddles; holds a vial of brew up and hurls it, a splash at the end of the throw;
- the Arcane Sentry, of the observatory heights, slow and heavy: a floating eye of brass, a sphere of riveted plates
  round one great eye of cyan and violet, its lid a plate drawn down as a brow, two rings of runes orbiting it, fins at
  its sides, the aether's glow under it. It drifts; its plates part and the eye blazes; and it bursts arcane fire at
  arm's length. Not the Aerie's Orrery (an armillary of rings) nor the Adbot (a screen).

None has the roster's big eye (`ms_eye`): a mob's eyes are beads, slits and lenses.

    python3 scripts/generate_mobs_arcanum.py     # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py             # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (  # noqa: E402
    Ell, Limb, Poly, RRect, burst, creature_setup as _setup, generate_character, glow, ink, lit, mix, shade, stroke, xform,
)
from mob_kit import Gait, bead, dust, frame_at, mass, oval, snap, spline, streaks  # noqa: E402

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself
RUNE = (110, 230, 255)   # the runes' and the aether's cyan, and its hot heart
RUNE_HOT = (236, 254, 255)


def _rune_marks(draw, pts, k=1.0, col=RUNE, hot=RUNE_HOT, strength=1.0):
    """Runes cut and glowing: each a little mark of two straight strokes, a glow under it, a white heart."""
    shapes = ((-1.2, -1.4, 1.2, 1.4), (-1.2, 1.4, 1.2, -1.4), (0.0, -1.7, 0.0, 1.7), (-1.4, 0.0, 1.4, 0.0))
    for (x, y, kind) in pts:
        if strength > 0.6:
            glow(draw, x, y, 2.8 * k, col, 0.35 * strength)
        a, b = shapes[kind % 4], shapes[(kind + 1) % 4]
        for (x0, y0, x1, y1) in (a, (b[0] * 0.6, b[1] * 0.6 - 1.2, b[2] * 0.6, b[3] * 0.6 - 1.2)):
            seg = [(x + x0 * k, y + y0 * k), (x + x1 * k, y + y1 * k)]
            stroke(draw, seg, 1.2 * k, mix(shade(col, 1.2), col, strength))
            if strength > 0.4:
                stroke(draw, seg, 0.45 * k, hot)


# ===================================================================
# LIVING TOME -- the library's mob and the zone's first: a fat red book flying on fans of its own pages, a face on its
# cover, a mouth of page-teeth, a ribbon for a tail
# ===================================================================

TOME = (176, 48, 60)
TOME_DK = (118, 26, 40)
TOME_LT = (226, 98, 98)
TOME_GOLD = (240, 196, 84)
TOME_GOLD_DK = (176, 120, 40)
TOME_PAGE = (246, 238, 214)
TOME_PAGE_SH = (206, 190, 160)
TOME_MAW = (54, 18, 30)
TOME_EYE = (255, 222, 96)
TOME_RIBBON = (96, 52, 168)
TOME_INK = (60, 14, 24)
_TOME_HOVER = 9.0      # its foot over the ground, standing


def _tome_wing(draw, x, y, side, flap, far=False):
    """A fan of five loose pages out of the book's side at (x, y), beating as a wing: `flap` -1 (down) to 1 (up)."""
    base_ang = -24.0 + flap * 30.0
    col = TOME_PAGE if not far else shade(TOME_PAGE, 0.5)
    for i in range(5):
        a = math.radians(base_ang - i * 13.0 + 6.0)
        ln = 13.0 - i * 1.2
        ex, ey = x + side * math.cos(a) * ln, y + math.sin(a) * ln * -1.0
        w = 2.6
        nx, ny = -math.sin(a) * w, -math.cos(a) * w
        pts = [(x, y), (ex + side * nx * 0.2, ey + ny), (ex + side * nx * 0.9, ey + ny * 0.1), (x + side * 0.6, y + 1.6)]
        mass(draw, Poly(pts), col, sh=(0.0, 0.8), hi=None, lw=0.6, line_col=mix(TOME_INK, TOME_PAGE_SH, 0.4), tone=TOME_PAGE_SH)
        stroke(draw, [(x + side * 1.6, y + 0.4), (ex - side * 2.0, ey + 0.6)], 0.35, TOME_PAGE_SH)


def _tome_face(draw, at, g, w, front=True, far=1.0):
    """The face on its front cover, in the cover's own units (`at`: u across, -w..w, v down from its top): two
    glaring eyes under the brass clasp, which is drawn down in a V as its brow, gold corner pieces; the clasp's strap
    running down to the foot. Narrowed and blazing as it bites."""
    hot = g.ready or g.strike
    look = g.k(0.0, -0.6, 0.6, ready=0.0, strike=0.0)
    blink = g.idle and g.t == 2
    for (u0, v0, su, sv) in ((-w, 1.0, 1, 1), (w, 1.0, -1, 1), (-w, 25.0, 1, -1), (w, 25.0, -1, -1)):
        mass(draw, Poly(at([(u0, v0 - sv * 1.0), (u0 + su * 6.0, v0 - sv * 1.0), (u0, v0 + sv * 6.0)])), TOME_GOLD, sh=(0.5, 0.5), hi=None,
             lw=0.7, line_col=TOME_GOLD_DK, tone=TOME_GOLD_DK)
    for s in (-1, 1):
        ex = s * w * 0.42 + look
        if blink:
            stroke(draw, at([(ex - 2.2, 11.0), (ex + 2.2, 11.4)]), 1.0, TOME_INK)
            continue
        r = 2.2 * (far if s > 0 else 1.0)
        squash = 0.7 if hot else 1.0
        (x, y), = at([(ex, 11.2)])
        bead(draw, x, y, r, col=TOME_INK, ring=TOME_EYE, squash=squash)
    # the clasp: a strap of brass, drawn down in a V over the eyes as a brow, a stud at its point
    dip = 2.6 if hot else 1.6
    clasp = [(-w + 1.0, 6.4), (0.0, 8.4 + dip), (w - 1.0, 6.4), (w - 1.0, 8.8), (0.0, 10.8 + dip), (-w + 1.0, 8.8)]
    mass(draw, Poly(at(clasp)), TOME_GOLD, sh=(0.0, 0.8), hi=(0.0, 0.5), lw=0.8, line_col=TOME_GOLD_DK, tone=TOME_GOLD_DK)
    (sx, sy), = at([(0.0, 9.6 + dip)])
    Ell(sx, sy, 1.4, 1.2).draw(draw, fill=lit(TOME_GOLD, 0.6))


def _tome_body(draw, g, cx, foot, w, h, thick, d, back, frame):
    """The book itself, its foot at `foot`: the front cover `w` either side of `cx` and `h` tall, the page block's edge
    along its foot as a mouth (open as it bites), `thick` of its spine showing on the side away from the way it goes."""
    gape = g.k(0.0, 0.0, 0.2, ready=1.0, strike=0.3, walk=0.0)
    top = foot - h

    def at(pts):
        return [(cx + u, top + v) for (u, v) in pts]

    # the spine and the page block behind the cover, a sliver of each on the side away from the way it goes
    sd = -d if d else 1
    if thick:
        spine = [(cx + sd * w, top + 1.0), (cx + sd * (w + thick), top - 1.6), (cx + sd * (w + thick), foot - 1.4), (cx + sd * w, foot)]
        mass(draw, Poly(spine), TOME_DK, sh=None, hi=None, lw=1.0, line_col=TOME_INK)
        for v in (5.0, h - 6.0):
            stroke(draw, [(cx + sd * w, top + v), (cx + sd * (w + thick), top + v - 1.6)], 1.2, TOME_GOLD)
    # the cover, its foot lifted off the pages as it gapes
    lift = gape * 7.0
    cover = RRect(cx - w, top - lift * 0.2, cx + w, foot - lift, 2.0)
    mass(draw, Poly(cover.pts), TOME, sh=(2.0, 1.4), hi=(1.0, 1.0), lw=1.3, line_col=TOME_INK, tone=TOME_DK, hi_tone=TOME_LT)
    # the mouth: the pages' edges along its foot, teeth of page corners; a dark maw behind them as the cover lifts
    if not back:
        if lift > 0.5:
            maw = Poly([(cx - w + 1.4, foot - lift - 0.2), (cx + w - 1.4, foot - lift - 0.2), (cx + w - 2.0, foot + 0.6), (cx - w + 2.0, foot + 0.6)])
            mass(draw, maw, TOME_MAW, sh=None, hi=None, lw=0.9, line_col=TOME_INK)
            n = 5
            for i in range(n):
                u = -w + 2.6 + (2 * w - 5.2) * i / (n - 1)
                Poly([(cx + u - 1.6, foot - lift - 0.2), (cx + u + 1.6, foot - lift - 0.2), (cx + u, foot - lift + 3.2)]).draw(draw, fill=TOME_PAGE)
                Poly([(cx + u - 1.4 + 0.8, foot + 0.6), (cx + u + 1.8 + 0.8, foot + 0.6), (cx + u + 0.8, foot - 2.4)]).draw(draw, fill=TOME_PAGE)
        else:
            edge = Poly([(cx - w + 1.0, foot - 2.4), (cx + w - 1.0, foot - 2.4), (cx + w - 1.6, foot + 0.8), (cx - w + 1.6, foot + 0.8)])
            mass(draw, edge, TOME_PAGE, sh=(0.0, 0.8), hi=None, lw=0.8, line_col=mix(TOME_INK, TOME_PAGE_SH, 0.3), tone=TOME_PAGE_SH)
            for i in range(6):
                u = -w + 2.4 + (2 * w - 4.8) * i / 5
                Poly([(cx + u - 1.0, foot - 2.4), (cx + u + 1.0, foot - 2.4), (cx + u, foot - 0.2)]).draw(draw, fill=TOME_PAGE_SH)
        _tome_face(draw, lambda pts: [(cx + u, top - lift * 0.2 + v) for (u, v) in pts], g, w, far=0.85 if d else 1.0)
    else:
        # its back cover: the gold corners and a library's label, and the strap of the clasp round its edge
        for (u0, v0, su, sv) in ((-w, 1.0, 1, 1), (w, 1.0, -1, 1), (-w, h - 1.0, 1, -1), (w, h - 1.0, -1, -1)):
            mass(draw, Poly(at([(u0, v0 - sv * 1.0), (u0 + su * 6.0, v0 - sv * 1.0), (u0, v0 + sv * 6.0)])), TOME_GOLD, sh=(0.5, 0.5), hi=None,
                 lw=0.7, line_col=TOME_GOLD_DK, tone=TOME_GOLD_DK)
        mass(draw, RRect(cx - 5.0, top + 9.0, cx + 5.0, top + 15.0, 1.0), TOME_PAGE, sh=(0.6, 0.6), hi=None, lw=0.6, line_col=TOME_GOLD_DK)
        for v in (11.0, 13.0):
            stroke(draw, [(cx - 3.4, top + v), (cx + 3.0, top + v)], 0.4, (120, 100, 90))
        mass(draw, Poly([(cx - 1.4, top + 17.0), (cx + 1.4, top + 17.0), (cx + 1.4, foot), (cx - 1.4, foot)]), TOME_GOLD, sh=(0.4, 0.0), hi=None,
             lw=0.6, line_col=TOME_GOLD_DK)


def draw_mob_tome(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    flap = g.k(0.2, -0.4, 1.0, ready=1.0, strike=-0.8, walk=(1.0, -0.6, 0.2, -1.0)[frame] if g.walking else 0.2)
    bob = g.k(0.0, -0.8, -1.6, ready=-2.4, strike=0.8, walk=(-1.4 if g.passing else 0.0 + step * 0.4))
    foot = base - _TOME_HOVER + bob
    lean = g.k(0.0, 0.0, 0.0, ready=-1.0, strike=1.0, walk=0.6)
    w, h = (12.4, 26.0) if not d else (10.4, 25.0)
    bx = cx + (d * lean * 2.0 if d else 0.0)
    if g.strike and d:
        bx += d * 2.0
    # the ribbon bookmark, trailing under it and swaying
    sway = g.k(0.0, 1.0, -1.0, ready=-1.6, strike=2.0, walk=step * 1.6)
    rx = bx + (-d * 3.0 if d else 2.6)
    ribbon = [(rx, foot - 1.0), (rx + sway - d * 2.0, foot + 3.4), (rx - sway * 0.6 - d * 3.4, foot + 6.4)]
    stroke(draw, ribbon, 2.2, shade(TOME_RIBBON, 1.0))
    stroke(draw, ribbon, 1.4, TOME_RIBBON)
    Poly([(ribbon[-1][0] - 1.4, ribbon[-1][1]), (ribbon[-1][0] + 1.4, ribbon[-1][1]), (ribbon[-1][0], ribbon[-1][1] + 2.2)]).draw(draw, fill=TOME_RIBBON)
    wy = foot - h * 0.66
    if d:
        _tome_wing(draw, bx - d * 3.0, wy - 1.0, -d, flap * 0.8, far=True)
        _tome_body(draw, g, bx, foot, w, h, 4.0, d, False, frame)
        _tome_wing(draw, bx + d * 1.0, wy, d if False else -d, flap)
    else:
        _tome_wing(draw, bx - w + 1.0, wy, -1, flap)
        _tome_wing(draw, bx + w - 1.0, wy, 1, flap)
        _tome_body(draw, g, bx, foot, w, h, 0.0, 0, back, frame)
    if g.strike:
        if back:
            snap(draw, bx + 9.0, foot - h - 3.0, -90.0, r=3.4, col=(255, 246, 220))
        elif d:
            snap(draw, bx + d * (w + 5.0), foot - 3.0, 0.0 if d > 0 else 180.0, r=3.6, col=(255, 246, 220), lines=False)
            streaks(draw, bx - d * (w + 1.0), foot - h * 0.5, 0.0 if d > 0 else 180.0, length=4.0, n=3, gap=2.4, col=TOME_PAGE, rim=TOME_DK)
        else:
            snap(draw, bx, foot + 2.0, 90.0, r=3.6, col=(255, 246, 220), lines=False)


# ===================================================================
# RUNEGUARD -- the rune fields' mob: a standing stone that got up, runes down its front glowing cyan
# ===================================================================

RG = (178, 176, 196)            # pale stone, so it holds on the violet grass
RG_DK = (122, 114, 150)
RG_LT = (222, 222, 236)
RG_MOSS = (104, 168, 112)
RG_INK = (52, 44, 74)


def _rg_fist(draw, x, y, r, hot=False):
    """A fist like a boulder, in facets, lit on its upper left, its runes' glow on it as it strikes."""
    pts = [(x - r, y + r * 0.2), (x - r * 0.7, y - r * 0.8), (x + r * 0.2, y - r), (x + r, y - r * 0.3), (x + r * 0.9, y + r * 0.7),
           (x + r * 0.1, y + r), (x - r * 0.8, y + r * 0.8)]
    mass(draw, Poly(pts), RG, sh=(1.6, 1.6), hi=(0.9, 0.9), lw=1.2, line_col=RG_INK, tone=RG_DK, hi_tone=RG_LT,
         patches=[(Poly([(x - r * 0.2, y - r * 0.4), (x + r * 0.6, y - r * 0.6), (x + r * 0.5, y + r * 0.2), (x - r * 0.1, y + r * 0.3)]), RG_DK)])
    for k in (-1, 0, 1):
        stroke(draw, [(x + k * r * 0.34, y + r * 0.1), (x + k * r * 0.34 + 0.4, y + r * 0.62)], 0.6, RG_INK)
    if hot:
        glow(draw, x, y, r * 1.2, RUNE, 0.45)


def _rg_leg(draw, x, foot, w, lift, far=False):
    """A stubby leg of stone, a block a little wider at its foot, lifted as it steps."""
    col = RG if not far else shade(RG, 0.6)
    pts = [(x - w * 0.8, foot - 9.0 - lift), (x + w * 0.8, foot - 9.0 - lift), (x + w, foot - lift), (x - w, foot - lift)]
    mass(draw, Poly(pts), col, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1, line_col=RG_INK, tone=RG_DK, hi_tone=RG_LT)


def _rg_slab(draw, at, g, front, wide):
    """The stone itself, in its own frame (u across, v up from its foot, negative upward), `wide` either side at its
    shoulders: a slab that narrows to a rounded top, moss on its shoulders; on the front two slanted eyes and runes down
    its middle, on the back a crack and lichen."""
    hot = g.ready or g.strike
    slab = spline([(-wide * 0.78, -2.0), (-wide, -21.0), (-wide * 0.86, -32.0), (-wide * 0.42, -38.6), (0.0, -40.0),
                   (wide * 0.5, -38.2), (wide * 0.9, -31.0), (wide, -19.0), (wide * 0.8, -2.0), (0.0, 0.6)], n=4)
    facet = [(wide * 0.18, -41.0), (wide * 0.9, -33.0), (wide, -20.0), (wide * 0.8, -2.0), (wide * 0.3, -0.4), (wide * 0.42, -24.0)]
    moss = [(-wide * 0.95, -27.0), (-wide * 0.8, -36.0), (-wide * 0.3, -41.4), (-wide * 0.05, -38.0), (-wide * 0.5, -33.0),
            (-wide * 0.7, -26.0)]
    mass(draw, Poly(at(slab)), RG, sh=(2.0, 1.6), hi=(1.2, 1.0), lw=1.4, line_col=RG_INK, tone=RG_DK, hi_tone=RG_LT,
         patches=[(Poly(at(facet)), mix(RG, RG_DK, 0.45), RG_DK), (Poly(at(moss)), RG_MOSS)])
    if front:
        pulse = g.k(0.75, 0.6, 1.0, ready=1.0, strike=1.0, walk=0.75)
        # its eyes: two slits cut slanting down to the middle, glowing
        for s in (-1, 1):
            e = at([(s * wide * 0.5, -31.4), (s * wide * 0.14, -29.2)])
            stroke(draw, e, 2.6, RG_INK)
            stroke(draw, e, 1.5 if hot else 1.2, RUNE)
            stroke(draw, e, 0.5, RUNE_HOT)
        marks = [(0.0, -22.0, 0), (-1.0, -15.0, 2), (0.6, -8.4, 1)]
        _rune_marks(draw, [(x, y, k) for ((x, y), (_, _, k)) in zip(at([(m[0], m[1]) for m in marks]), marks)], k=1.15,
                    strength=pulse)
        if hot:
            glow(draw, *at([(0.0, -16.0)])[0], 9.0, RUNE, 0.3)
    else:
        stroke(draw, at([(wide * 0.2, -36.0), (wide * 0.05, -28.0), (wide * 0.3, -20.0), (wide * 0.1, -12.0)]), 0.8, RG_INK)
        stroke(draw, at([(wide * 0.2 + 0.7, -36.0), (wide * 0.05 + 0.7, -28.0), (wide * 0.3 + 0.7, -20.0)]), 0.4, RG_LT)
        for (u, v) in ((-wide * 0.4, -14.0), (wide * 0.5, -30.0)):
            Ell(*at([(u, v)])[0], 2.4, 1.8).draw(draw, fill=(214, 200, 120))


def draw_mob_runeguard(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    rise = g.k(0.0, -0.4, -0.8, ready=-1.4, strike=1.2, walk=(-1.2 if g.passing else 0.0))
    rock = g.k(0.0, 0.0, 0.0, ready=-4.0, strike=6.0, walk=step * 3.0)
    if d:
        wide = 11.0
        bx = cx - d * 1.0
        at = frame_at(bx, base - 7.0 + rise, d * rock, d)

        def leg(near):
            sw = step * (1.0 if near else -1.0)
            _rg_leg(draw, bx + d * (sw * 3.6 + (2.6 if near else -3.4)), base - (0.0 if near else 0.6), 4.2, 2.4 if sw > 0 else 0.0,
                    far=not near)
        # the far fist, behind it
        far_fist = at([(-wide * 0.2 + g.k(0.0, ready=-3.0, strike=6.0), -19.0 + g.k(0.0, ready=-6.0, strike=4.0))])[0]
        _rg_fist(draw, far_fist[0], far_fist[1], 5.2)
        leg(False)
        leg(True)
        _rg_slab(draw, at, g, True, wide)
        # the near fist: swung back and up, then down in front
        fu = g.k(wide * 0.5, wide * 0.5, wide * 0.4, ready=-wide * 0.9, strike=wide * 1.45, walk=wide * 0.5 - step * 3.0)
        fv = g.k(-15.0, -15.0, -16.0, ready=-35.0, strike=-6.0, walk=-15.0)
        (fx, fy), = at([(fu, fv)])
        arm = at([(wide * 0.3, -26.0), ((wide * 0.3 + fu) / 2.0, (fv - 26.0) / 2.0 - 2.0)])
        mass(draw, Limb(arm + [(fx, fy)], [4.0, 3.6, 3.2]), RG, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1, line_col=RG_INK, tone=RG_DK, hi_tone=RG_LT)
        _rg_fist(draw, fx, fy, 6.2, hot=hot)
        if g.strike:
            dust(draw, fx + d * 1.0, base - 0.6, k=0.85, col=(214, 206, 226))
            burst(draw, fx, fy + 4.0, 4.0, RUNE_HOT, points=6, rot=8.0, rim=RG_INK, fat=1.2)
        return
    wide = 13.4
    at = frame_at(cx, base - 7.0 + rise, rock, 1)
    for s in (-1, 1):
        sw = step * s
        _rg_leg(draw, cx + s * 6.0, base, 4.6, 2.4 if sw > 0 else 0.0)
    # the fists: one raised over its head to strike, brought down in front of it
    raise_ = g.k(0.0, 0.0, -1.0, ready=1.0, strike=0.0)
    slam = 1.0 if g.strike else 0.0
    for s in (-1, 1):
        lead = s == (1 if not back else -1)
        fu = s * (wide + 3.4)
        fv = -14.0 + step * s * 1.2
        if lead and raise_ > 0.5:
            fu, fv = s * (wide + 3.0), -35.0
        if lead and slam:
            fu, fv = s * 7.0, -3.0
        (fx, fy), = at([(fu, fv)])
        if back or not (lead and raise_ > 0.5):
            pass
        if not (lead and (raise_ > 0.5 or slam)):
            _rg_fist(draw, fx, fy, 5.6)
    _rg_slab(draw, at, g, not back, wide)
    for s in (-1, 1):
        lead = s == (1 if not back else -1)
        if lead and (raise_ > 0.5 or slam):
            fu, fv = (s * (wide + 3.0), -35.0) if raise_ > 0.5 else (s * 7.0, -3.0)
            (fx, fy), = at([(fu, fv)])
            _rg_fist(draw, fx, fy, 6.4, hot=hot)
            if slam and not back:
                dust(draw, fx, base - 0.4, k=0.9, col=(214, 206, 226))
                burst(draw, fx, fy + 3.0, 4.0, RUNE_HOT, points=6, rot=8.0, rim=RG_INK, fat=1.2)


# ===================================================================
# FAMILIAR -- the crystal gardens' mob: a small black cat-spirit on bat's wings, big violet eyes, witchfire
# ===================================================================

FAM = (58, 44, 84)               # black going violet, so it holds on the violet grass as a dark shape
FAM_DK = (32, 22, 50)
FAM_LT = (110, 92, 150)
FAM_WING = (88, 58, 124)
FAM_WING_DK = (54, 32, 84)
FAM_EYE = (196, 132, 255)
FAM_GOLD = (246, 206, 92)
FAM_FIRE = (186, 120, 255)
FAM_FIRE_HOT = (240, 224, 255)
FAM_INK = (20, 12, 34)
_FAM_HOVER = 7.0


def _fam_wing(draw, x, y, side, beat, far=False):
    """A bat's wing off its shoulder at (x, y): three fingers and the membrane between them, `beat` -1 (down) to 1."""
    col, dk = (FAM_WING, FAM_WING_DK) if not far else (shade(FAM_WING, 0.6), shade(FAM_WING_DK, 0.6))
    a0 = -20.0 + beat * 34.0
    tips = []
    for i, (ang, ln) in enumerate(((a0, 12.5), (a0 - 26.0, 11.0), (a0 - 52.0, 8.4))):
        a = math.radians(ang)
        tips.append((x + side * math.cos(a) * ln, y + math.sin(a) * ln))
    pts = [(x, y + 1.6)] + [tips[0]] + [((tips[0][0] + tips[1][0]) / 2.0 - side * 0.6, (tips[0][1] + tips[1][1]) / 2.0 + 2.2)] + \
          [tips[1]] + [((tips[1][0] + tips[2][0]) / 2.0 - side * 0.4, (tips[1][1] + tips[2][1]) / 2.0 + 1.8)] + [tips[2], (x + side * 1.4, y + 3.4)]
    mass(draw, Poly(pts), col, sh=(0.0, 1.2), hi=None, lw=0.9, line_col=FAM_INK, tone=dk)
    for t in tips:
        stroke(draw, [(x, y), t], 0.7, FAM_INK)


def _fam_head(draw, hx, hy, g, d, back, k=1.0):
    """Its head, a size up: round, two big ears, big violet eyes (beads with a ring), a gold crescent on its brow, a
    small grin with two fangs; narrowed and lit as it spits."""
    hot = g.ready or g.strike
    r = 8.6 * k
    ear_l = [(hx - r * 0.95, hy - r * 0.2), (hx - r * 0.82, hy - r * 1.45), (hx - r * 0.2, hy - r * 0.8)]
    ear_r = [(hx + r * 0.95, hy - r * 0.2), (hx + r * 0.82, hy - r * 1.45), (hx + r * 0.2, hy - r * 0.8)]
    if d:
        ear_l = [(hx - d * r * 0.6, hy - r * 0.6), (hx - d * r * 0.55, hy - r * 1.55), (hx + d * r * 0.1, hy - r * 0.9)]
        ear_r = [(hx + d * r * 0.1, hy - r * 0.85), (hx + d * r * 0.55, hy - r * 1.5), (hx + d * r * 0.9, hy - r * 0.45)]
    head = Poly(oval(hx, hy, r, r * 0.92))
    mass(draw, [head, Poly(ear_l), Poly(ear_r)], FAM, sh=(1.8, 1.6), hi=(1.0, 1.0), lw=1.2, line_col=FAM_INK, tone=FAM_DK, hi_tone=FAM_LT,
         patches=[(Poly(spline([ear_l[0], ear_l[1], ear_l[2]], closed=True, n=2)), shade(FAM_WING, 0.2))])
    if back:
        return
    look = g.k(0.0, -1.0, 1.0, ready=0.0, strike=0.0)
    ex_off = (-r * 0.42, r * 0.42) if not d else (d * r * 0.06, d * r * 0.62)
    for i, ox_ in enumerate(ex_off):
        far = d and i == 0
        rr = r * 0.34 * (0.8 if far else 1.0)
        bead(draw, hx + ox_ + look * 0.8, hy + r * 0.08, rr, col=(28, 12, 48), ring=FAM_EYE if not hot else FAM_FIRE_HOT,
             squash=0.6 if hot else 1.0)
    cx = hx + (d * r * 0.34 if d else 0.0)
    moon = [(cx - 2.4, hy - r * 0.58), (cx, hy - r * 0.86), (cx + 2.4, hy - r * 0.58), (cx, hy - r * 0.7)]
    Poly(moon).draw(draw, fill=FAM_GOLD)
    mx = hx + (d * r * 0.55 if d else 0.0)
    my = hy + r * 0.52
    stroke(draw, [(mx - 2.4, my - 0.4), (mx, my + 0.6), (mx + 2.4, my - 0.4)], 0.8, FAM_INK)
    for s in (-1, 1):
        Poly([(mx + s * 1.4 - 0.5, my + 0.1), (mx + s * 1.4 + 0.5, my + 0.1), (mx + s * 1.4, my + 1.6)]).draw(draw, fill=(250, 246, 240))


def draw_mob_familiar(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    beat = g.k(0.4, -0.4, 1.0, ready=1.0, strike=-0.6, walk=(1.0, -0.8, 0.2, -1.0)[frame] if g.walking else 0.4)
    bob = g.k(0.0, -0.6, -1.4, ready=-2.6, strike=1.0, walk=(-1.6 if g.passing else step * 0.5))
    foot = base - _FAM_HOVER + bob
    hot = g.ready or g.strike
    kick = g.k(0.0, strike=-2.6)
    bx = cx + (d * kick if d else 0.0)
    # its tail, curling up behind it, a cyan flame at its tip
    tsw = g.k(0.0, 1.4, -1.0, ready=-1.6, strike=2.0, walk=step * 1.8)
    tx = bx - (d * 6.0 if d else 5.0)
    tail = [(bx - (d * 3.0 if d else 2.0), foot - 6.0), (tx - (d * 2.0 if d else 1.0), foot - 3.0), (tx - (d * 3.0 if d else 3.0) + tsw, foot - 11.0),
            (tx - (d * 1.0 if d else 1.0) + tsw * 1.4, foot - 17.0)]
    mass(draw, Limb(tail, [1.8, 1.6, 1.3, 1.0]), FAM, sh=(0.6, 0.6), hi=None, lw=0.9, line_col=FAM_INK, tone=FAM_DK)
    fx, fy = tail[-1]
    glow(draw, fx, fy - 1.6, 3.4, RUNE, 0.7)
    Poly([(fx - 1.6, fy), (fx, fy - 4.6), (fx + 1.6, fy)]).draw(draw, fill=RUNE)
    Ell(fx, fy - 1.0, 0.7, 1.0).draw(draw, fill=RUNE_HOT)
    hy = foot - 15.0
    if d:
        _fam_wing(draw, bx - d * 2.4, foot - 11.0, -d, beat * 0.8, far=True)
    else:
        _fam_wing(draw, bx - 5.6, foot - 11.0, -1, beat)
        _fam_wing(draw, bx + 5.6, foot - 11.0, 1, beat)
    # its body, small and round, paws tucked under, lit violet as the witchfire gathers
    body = Poly(oval(bx - (d * 1.0 if d else 0.0), foot - 5.4, 6.2 if not d else 7.0, 5.4))
    mass(draw, body, FAM, sh=(1.4, 1.4), hi=(0.8, 0.8), lw=1.2, line_col=FAM_INK, tone=FAM_DK, hi_tone=FAM_LT)
    for s in ((-1, 1) if not d else (d,)):
        px = bx + (s * 2.6 if not d else d * 4.6)
        mass(draw, Poly(oval(px, foot - 0.8 + (g.k(0.0, ready=-3.0) if not d else 0.0), 1.8, 1.4)), FAM, sh=(0.4, 0.4), hi=None, lw=0.8,
             line_col=FAM_INK, tone=FAM_DK)
    if d:
        _fam_wing(draw, bx + d * 0.6, foot - 11.0, -d, beat)
    _fam_head(draw, bx + (d * 2.6 if d else 0.0), hy, g, d, back, k=1.0)
    if hot and not back:
        fx_ = bx + (d * 11.0 if d else 0.0)
        fy_ = foot - (4.0 if not d else 8.0)
        r = 3.2 if g.ready else 4.4
        glow(draw, fx_, fy_, r * 2.2, FAM_FIRE, 0.7)
        mass(draw, Poly(oval(fx_, fy_, r, r)), FAM_FIRE, sh=None, hi=None, lw=0.6, line_col=shade(FAM_FIRE, 1.4))
        Ell(fx_, fy_, r * 0.55, r * 0.55).draw(draw, fill=FAM_FIRE_HOT)
        if g.strike:
            burst(draw, fx_, fy_, 4.2, FAM_FIRE_HOT, points=6, rot=10.0, rim=shade(FAM_FIRE, 1.6), fat=1.2)
            if d:
                streaks(draw, fx_ - d * 5.0, fy_, 0.0 if d > 0 else 180.0, length=3.4, n=3, gap=2.0, col=FAM_FIRE_HOT, rim=FAM_FIRE)


# ===================================================================
# HOMUNCULUS -- the alembic marsh's mob: a little lumpy man grown in a flask, its broken neck a skirt of glass, a cork
# for a hat
# ===================================================================

HOM = (220, 176, 214)            # a pale lilac, so it holds on the marsh's olive
HOM_DK = (168, 118, 170)
HOM_LT = (246, 220, 242)
HOM_BLOTCH = (150, 206, 120)
HOM_GLASS = (196, 236, 244)
HOM_GLASS_DK = (120, 176, 196)
HOM_CORK = (198, 150, 96)
HOM_BREW = (150, 236, 116)
HOM_INK = (70, 34, 74)


def _hom_glass(draw, cx, y, w, d=0):
    """The flask's broken neck round its middle, a skirt of glass, its top edge jagged, a shine down it."""
    jag = [(cx - w, y - 1.0), (cx - w * 0.6, y - 3.4), (cx - w * 0.3, y - 0.8), (cx, y - 3.8), (cx + w * 0.35, y - 1.0), (cx + w * 0.7, y - 3.2),
           (cx + w, y - 0.6), (cx + w * 1.06, y + 5.0), (cx - w * 1.06, y + 5.0)]
    layer = draw.sub()
    Poly(jag).draw(layer, fill=HOM_GLASS + (190,))
    draw.merge(layer)
    stroke(draw, jag + [jag[0]], 0.8, HOM_GLASS_DK)
    stroke(draw, [(cx - w * 0.6, y + 0.6), (cx - w * 0.5, y + 4.0)], 0.7, (255, 255, 255))


def _hom_cork(draw, x, y, k=1.0, tilt=0.0):
    """Its hat: a cork stuck in its head, a band of darker cork round it."""
    pts = xform([(-3.6 * k, 0.0), (-3.0 * k, -5.6 * k), (3.0 * k, -5.6 * k), (3.6 * k, 0.0)], x, y, tilt)
    mass(draw, Poly(pts), HOM_CORK, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=0.8, line_col=shade(HOM_CORK, 2.0), tone=shade(HOM_CORK, 0.8))
    for (u, v) in ((-1.4, -1.6), (1.0, -3.6), (0.2, -2.0)):
        Ell(*xform([(u * k, v * k)], x, y, tilt)[0], 0.4, 0.4).draw(draw, fill=shade(HOM_CORK, 1.0))


def _hom_vial(draw, x, y, k=1.0):
    """A vial of brew it holds up or throws: a little glass, green, a stopper."""
    mass(draw, RRect(x - 1.6 * k, y - 4.4 * k, x + 1.6 * k, y + 1.4 * k, 1.2 * k), HOM_GLASS, sh=(0.4, 0.4), hi=None, lw=0.6, line_col=HOM_GLASS_DK)
    Poly([(x - 1.3 * k, y - 1.2 * k), (x + 1.3 * k, y - 1.2 * k), (x + 1.3 * k, y + 1.0 * k), (x - 1.3 * k, y + 1.0 * k)]).draw(draw, fill=HOM_BREW)
    Ell(x, y - 4.6 * k, 1.0 * k, 0.8 * k).draw(draw, fill=HOM_CORK)
    glow(draw, x, y, 3.0 * k, HOM_BREW, 0.4)


def draw_mob_homunculus(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    waddle = g.k(0.0, 0.0, 0.0, ready=-3.0, strike=6.0, walk=step * 7.0)
    hop = g.k(0.0, -0.4, -1.0, ready=-1.0, strike=0.0, walk=(-2.2 if g.passing else 0.0))
    bx = cx + (d * g.k(0.0, ready=-1.4, strike=2.0) if d else 0.0)
    at = frame_at(bx, base + hop, d * waddle if d else waddle * 0.6, d or 1)
    # its feet: two stubs, stepping
    for s in (-1, 1):
        lift = 1.8 if step * s > 0 else 0.0
        fx = (s * 3.6 if not d else s * 2.4 + d * step * s * 1.6)
        mass(draw, Poly(oval(*at([(fx, -1.4 - lift)])[0], 2.6, 1.6)), HOM_DK if (d and s == -d) else HOM, sh=(0.6, 0.6), hi=None, lw=0.9,
             line_col=HOM_INK, tone=HOM_DK)
    # its body: a lumpy pear, a head a size up on it, blotches of green
    body = spline([(-7.4, -3.0), (-8.6, -10.0), (-6.6, -16.6), (-8.4, -21.0), (-7.6, -28.6), (-3.6, -32.6), (1.4, -33.2), (6.4, -30.6),
                   (8.4, -24.6), (7.0, -18.6), (8.8, -11.0), (7.6, -3.0), (0.0, -1.6)], n=4)
    blotches = [Poly(at(oval(-4.0, -12.0, 2.6, 2.0))), Poly(at(oval(4.4, -22.0, 2.2, 1.8))), Poly(at(oval(-3.0, -27.0, 1.6, 1.3)))]
    # an arm behind, raising a vial or not
    arm_v = g.k(-12.0, -12.0, -13.0, ready=-30.0, strike=-20.0, walk=-12.0 + step * 1.0)
    arm_u = g.k(8.6, 8.6, 8.6, ready=5.0, strike=13.0, walk=8.6)
    side = d if d else 1
    if back:
        side = -1
    mass(draw, Poly(at(body)), HOM, sh=(1.8, 1.6), hi=(1.0, 1.0), lw=1.2, line_col=HOM_INK, tone=HOM_DK, hi_tone=HOM_LT,
         patches=[(b, HOM_BLOTCH) for b in blotches])
    _hom_glass(draw, *at([(0.0, -11.0)])[0], 9.4, d)
    if not back:
        look = g.k(0.0, -0.8, 0.8, ready=0.0, strike=0.0)
        eyes = ((-3.2, 2.4), (3.2, 2.4)) if not d else ((d * 0.8, 1.9), (d * 5.0, 2.6))
        for i, (u, r) in enumerate(eyes):
            (ex, ey), = at([(u + look * 0.6, -24.6)])
            Ell(ex, ey, r + 0.8, (r + 0.8) * 1.1).draw(draw, fill=HOM_INK)
            Ell(ex, ey, r + 0.2, (r + 0.2) * 1.1).draw(draw, fill=(250, 246, 232))
            Ell(ex + (d * 0.6 if d else look * 0.4), ey + 0.3, r * 0.45, r * 0.5).draw(draw, fill=(30, 22, 34))
            Ell(ex - r * 0.3, ey - r * 0.35, r * 0.18, r * 0.18).draw(draw, fill=(255, 255, 255))
        (mx, my), = at([(d * 3.0 if d else 0.0, -19.6)])
        if hot:
            mass(draw, Poly(oval(mx, my, 2.2, 1.6)), (90, 30, 60), sh=None, hi=None, lw=0.6, line_col=HOM_INK)
        else:
            stroke(draw, [(mx - 2.0, my - 0.4), (mx, my + 0.6), (mx + 2.0, my - 0.2)], 0.8, HOM_INK)
    (ax, ay), = at([(side * arm_u, arm_v)])
    (sx, sy), = at([(side * 6.6, -16.0)])
    mass(draw, Limb([(sx, sy), ((sx + ax) / 2.0, (sy + ay) / 2.0 + 1.0), (ax, ay)], [2.0, 1.8, 1.6]), HOM, sh=(0.6, 0.6), hi=None, lw=0.9,
         line_col=HOM_INK, tone=HOM_DK)
    if g.ready:
        _hom_vial(draw, ax, ay - 3.0, 1.0)
    (ox2, oy2), = at([(-side * 7.4, -15.0 + step * 0.8)])
    mass(draw, Poly(oval(ox2, oy2, 2.0, 2.2)), HOM, sh=(0.5, 0.5), hi=None, lw=0.9, line_col=HOM_INK, tone=HOM_DK)
    _hom_cork(draw, *at([(1.0 if not d else d * 1.4, -32.4)])[0], 1.0, tilt=(d * 6.0 if d else -6.0) + g.k(0.0, strike=d * 6.0 if d else 6.0))
    if g.strike and not back:
        tx, ty = (bx + d * 13.0, base - 24.0) if d else (bx + 6.0, base - 34.0)
        _hom_vial(draw, tx, ty, 0.9)
        burst(draw, tx + (d * 3.0 if d else 0.0), ty - 1.0, 3.4, HOM_BREW, points=6, rot=12.0, rim=shade(HOM_BREW, 1.8), fat=1.2)
        if d:
            streaks(draw, tx - d * 3.0, ty, 0.0 if d > 0 else 180.0, length=3.4, n=3, gap=2.0, col=(240, 255, 230), rim=HOM_BREW)


# ===================================================================
# ARCANE SENTRY -- the observatory heights' mob: a floating eye of brass, rings of runes orbiting it
# ===================================================================

SEN = (214, 168, 70)             # brass
SEN_DK = (150, 104, 36)
SEN_LT = (252, 226, 150)
SEN_STEEL = (96, 84, 120)
SEN_IRIS = (110, 214, 255)
SEN_IRIS_DK = (128, 84, 220)
SEN_FIRE = (190, 120, 255)
SEN_FIRE_HOT = (246, 232, 255)
SEN_INK = (68, 42, 22)
_SEN_HOVER = 12.0
_SEN_R = 13.6


def _sen_ring(draw, x, y, rx, ry, ang, spin, front_half, col=RUNE):
    """A ring of runes orbiting it, seen at a slant: only its near half (`front_half`) or its far half, a mark on it every
    so often, turning with `spin`."""
    a0, a1 = (0, 180) if front_half else (180, 360)
    pts = []
    for t in range(a0, a1 + 1, 12):
        a = math.radians(t)
        pts.append((x + math.cos(a) * rx, y + math.sin(a) * ry))
    pts = xform([(px - x, py - y) for (px, py) in pts], x, y, ang)
    stroke(draw, pts, 1.6, shade(col, 1.6) if not front_half else shade(col, 0.6))
    stroke(draw, pts, 0.7, col if front_half else shade(col, 0.4))
    for k in range(6):
        t = (spin * 30.0 + k * 60.0) % 360.0
        if (a0 <= t <= a1) or (a1 == 360 and t < 1):
            a = math.radians(t)
            (mx, my), = xform([(math.cos(a) * rx, math.sin(a) * ry)], x, y, ang)
            Ell(mx, my, 1.1, 1.1).draw(draw, fill=RUNE_HOT if front_half else shade(col, 0.6))


def _sen_body(draw, g, x, y, d, back, frame):
    """The sphere of brass plates round its eye: a ball, its plates' seams, rivets, a lid plate drawn down as a brow over
    the eye (lifting as it opens wide), the eye (iris cyan over violet, a slit, a glint), fins at its sides."""
    hot = g.ready or g.strike
    R = _SEN_R
    open_ = g.k(0.5, 0.4, 0.7, ready=1.0, strike=1.0, walk=0.5)
    ex = x + (d * R * 0.42 if d else 0.0)
    # its fins, behind
    for s in ((-1, 1) if not d else (-d,)):
        fx = x + s * (R + 1.0) if not d else x - d * R * 0.9
        fin = [(fx, y - 4.0), (fx + s * 6.0 if not d else fx - d * 5.0, y - 1.0), (fx + s * 4.0 if not d else fx - d * 3.4, y + 4.0), (fx, y + 3.0)]
        mass(draw, Poly(fin), SEN_STEEL, sh=(0.6, 0.6), hi=None, lw=0.9, line_col=SEN_INK, tone=shade(SEN_STEEL, 0.8))
    ball = Poly(oval(x, y, R, R * 0.96))
    seams = []
    mass(draw, ball, SEN, sh=(2.4, 2.2), hi=(1.2, 1.2), lw=1.3, line_col=SEN_INK, tone=SEN_DK, hi_tone=SEN_LT, gloss=(x - R * 0.4, y - R * 0.45, 3.0, 2.0))
    # the seams of its plates, a band round it, rivets along the band
    band_y = y + R * 0.38
    stroke(draw, [(x - R * 0.96, band_y - 2.0), (x, band_y + 1.2), (x + R * 0.96, band_y - 2.0)], 1.0, SEN_INK)
    for k in range(5):
        u = -R * 0.7 + k * R * 0.35
        Ell(x + u, band_y - 0.6 + abs(u) * -0.05, 0.8, 0.8).draw(draw, fill=SEN_DK)
        Ell(x + u - 0.2, band_y - 0.8, 0.35, 0.35).draw(draw, fill=SEN_LT)
    if back:
        # its back: a vent of three slots, a rune engraved over it
        for k in (-1, 0, 1):
            stroke(draw, [(x - 5.0, y + k * 3.0 - 1.0), (x + 5.0, y + k * 3.0 - 1.0)], 1.4, SEN_INK)
        _rune_marks(draw, [(x, y - 8.0, 2)], k=1.1, strength=0.8)
        return
    # the eye: a socket of steel, the iris, the slit, the glint; the lid plate over it drawn down as a brow
    er = R * 0.58 * (0.75 if d else 1.0)
    sock = Poly(oval(ex, y - 0.6, er + 1.6, er + 1.2))
    mass(draw, sock, SEN_STEEL, sh=(0.6, 0.6), hi=None, lw=1.0, line_col=SEN_INK)
    look = g.k(0.0, -1.4, 1.4, ready=0.0, strike=0.0)
    iris = mix(SEN_IRIS, (255, 255, 255), 0.3) if hot else SEN_IRIS
    Ell(ex + look * 0.6, y - 0.6, er * 0.92, er * 0.88).draw(draw, fill=SEN_IRIS_DK)
    Ell(ex + look * 0.6 - 0.4, y - 1.2, er * 0.74, er * 0.7).draw(draw, fill=iris)
    Ell(ex + look * 0.6, y - 0.6, er * 0.16, er * (0.5 if not hot else 0.72)).draw(draw, fill=(30, 18, 60))
    Ell(ex + look * 0.6 - er * 0.32, y - 0.6 - er * 0.38, er * 0.16, er * 0.14).draw(draw, fill=(255, 255, 255))
    if hot:
        glow(draw, ex, y - 0.6, er * 1.5, SEN_IRIS, 0.45)
    lid_y = y - 0.6 - er * (0.95 - 0.4 * (1.0 - open_))
    lid = [(ex - er - 2.6, lid_y - 3.6), (ex + er + 2.6, lid_y - 3.6), (ex + er + 2.2, lid_y - 0.2), (ex, lid_y + 1.6 + (1.0 - open_) * 1.6),
           (ex - er - 2.2, lid_y - 0.2)]
    mass(draw, Poly(lid), SEN, sh=(0.0, 1.0), hi=(0.0, 0.6), lw=1.0, line_col=SEN_INK, tone=SEN_DK, hi_tone=SEN_LT)
    for s in (-1, 1):
        Ell(ex + s * (er + 0.6), lid_y - 1.8, 0.7, 0.7).draw(draw, fill=SEN_DK)


def draw_mob_sentry(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    bob = g.k(0.0, -1.0, -2.0, ready=-3.0, strike=1.4, walk=(-1.6 if g.passing else step * 0.6))
    y = base - _SEN_HOVER - _SEN_R + bob
    x = cx + (d * g.k(0.0, ready=-1.6, strike=3.0) if d else 0.0)
    glow(draw, cx, base - 6.0, 7.0, RUNE, 0.35)
    spin = (frame + (4 if g.idle else 0) + (2 if hot else 0)) % 6
    tilt = (-20.0 if not d else d * 24.0)
    rx, ry = _SEN_R + 5.4, 4.4
    _sen_ring(draw, x, y + 2.0, rx, ry, tilt, spin, False)
    _sen_ring(draw, x, y - 2.0, rx - 2.0, ry - 1.0, -tilt * 0.6 + 10.0, spin + 3, False, col=(200, 160, 255))
    _sen_body(draw, g, x, y, d, back, frame)
    _sen_ring(draw, x, y + 2.0, rx, ry, tilt, spin, True)
    _sen_ring(draw, x, y - 2.0, rx - 2.0, ry - 1.0, -tilt * 0.6 + 10.0, spin + 3, True, col=(200, 160, 255))
    if hot and not back:
        fx = x + (d * (_SEN_R + 3.0) if d else 0.0)
        fy = y + (2.0 if d else _SEN_R + 4.0)
        if g.ready:
            glow(draw, fx, fy, 5.0, SEN_FIRE, 0.6)
            Ell(fx, fy, 2.2, 2.2).draw(draw, fill=SEN_FIRE_HOT)
        else:
            glow(draw, fx, fy, 8.0, SEN_FIRE, 0.8)
            burst(draw, fx, fy, 4.6, SEN_FIRE, points=8, rot=6.0, rim=shade(SEN_FIRE, 1.8), fat=1.3)
            burst(draw, fx, fy, 3.2, SEN_FIRE_HOT, points=6, rot=30.0, rim=None, fat=1.2)
            if not d:
                dust(draw, fx, base - 0.6, k=0.6, col=(206, 196, 220))


MOB_ARCANUM_DRAW_FUNCTIONS = {
    "mob_tome": draw_mob_tome,
    "mob_runeguard": draw_mob_runeguard,
    "mob_familiar": draw_mob_familiar,
    "mob_homunculus": draw_mob_homunculus,
    "mob_sentry": draw_mob_sentry,
}


def main():
    for name, draw_func in MOB_ARCANUM_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_ARCANUM_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
