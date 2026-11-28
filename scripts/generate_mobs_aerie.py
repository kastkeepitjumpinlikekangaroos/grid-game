#!/usr/bin/env python3
"""The mobs of the Aerie (plans/mmo-zones-4-aerie.md; design/mmo.md, *Mobs*): one for each of its five lands.
It is a zone added since the nine, so all five of its mobs are here, its first (the Cloud Sheep) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character has,
four facings by four frames, drawn with the same kit and held to the same rules (scripts/SPRITES.md), and is
read at a glance as a creature of its ground and not as a player. The Aerie is peaks above a sea of cloud
under the sky's bright grade: alpine grass in flower, pale gravel and flagstones, brown earth, dark slate,
midnight paving, and white cloud at every edge. Each of the five is made to hold on its own land's ground
there:

- the Cloud Sheep, of the high meadows (the zone's first), quick, in flocks: low and long, a fleece that is
  a small cumulus, white with a blue-grey underside so it holds on old snow and by the cloud's edge, a dark
  face and legs, small curled horns. Not the Tundra's Crag Ram (brown and heavy-horned);
- the Squall, of the windswept steps, quick: a knee-high whirlwind hovering over its shadow, a slate-blue
  core with white streaks wound round it, grit and a leaf caught in it, two glints for eyes; on pale rock its
  core is the dark thing. Not the Wisp (a ball of light);
- the Roc Hatchling, of the eyries, slow and heavy: it fills the frame, downy gold-buff with a cream belly,
  enormous feet, a heavy dark hooked beak and a bit of its eggshell still on its head. Not the roster's
  Griffin, Hawk or Raptor (sleek and grown), nor the Vulture or the Goose;
- the Thunderling, of the storm fields, quick, and it lets fly from a few cells off: a small thundercloud
  with a scowl, a spark jumping between its two stubby arms, hovering; it lives on dark slate, so it is
  lighter than its ground, a grey body with a pale top and a yellow spark, rim-lit. Not the Jellyfish;
- the Orrery, of the star court, slow and heavy: a walking armillary, brass rings turning round a pale gold
  core, dark blue enamel between them, three legs, a planet on an arm for a fist; it holds on pale
  flagstones and on the blue paving both. Not the Marble Colossus, the Golem, the Sentinel or the Android.

None has the roster's big eye (`ms_eye`): a sheep's small dark eye in a dark face, two glints in a wind, a
chick's small fierce eye, two scowling sparks, and no eye at all.

    python3 scripts/generate_mobs_aerie.py       # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py             # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, blob, cel, creature_setup as _setup, generate_character, ink, leaf, lit, mix,
    shade, sparkle, stroke,
)

STILL = (0, 0, 0, 0)


# ===================================================================
# CLOUD SHEEP -- the high meadows' mob and the zone's first: low and long, a fleece that is a small cumulus,
# white with a blue-grey underside, a dark face and legs, small curled horns
# ===================================================================

# Quick, five to a camp, in flocks. Drawn a little bigger than a sheep is, as the Crow and the Dart Frog are:
# a sheep's size is a puff from a screen away. The fleece is white lit on top and blue-grey below, so it
# reads against the meadow's green, the old snow and the cloud's white alike; the face and legs near black.
WOOL = (244, 246, 252)
WOOL_SHADE = (176, 190, 216)
WOOL_LINE = (118, 132, 168)
SHEEP_FACE = (54, 52, 62)
SHEEP_FACE_LIT = (92, 88, 102)
SHEEP_HORN = (214, 200, 168)
SHEEP_EYE = (236, 214, 150)
SHEEP_K = 1.18


def _fleece(at, k, lobes):
    """The fleece as one cloud: a lobe a (u, v, rx, ry), each a little round, so its outline is a cumulus's."""
    return [Ell(*at(u, v), rx * k, ry * k) for (u, v, rx, ry) in lobes]


def _sheep_leg(draw, at, u, lift, far, k):
    col = shade(SHEEP_FACE, 0.3) if far else SHEEP_FACE
    knee = at(u + 0.3, 3.6 + lift * 0.6)
    foot = at(u + 0.6, 1.4 + lift)
    cel(draw, Limb([at(u, 6.0), knee, foot], [1.3 * k, 1.1 * k, 1.0 * k], cap=True), col, sh=None,
        line_color=ink(col), lw=0.6)
    x, y = foot
    Ell(x, y - 0.3, 1.3 * k, 0.7 * k).draw(draw, fill=shade(col, 0.6))


def _sheep_horn(draw, x, y, s, k):
    """A small curled horn: a ridged curl back and down round the ear."""
    pts = [(x, y), (x - s * 1.4 * k, y - 1.4 * k), (x - s * 2.8 * k, y - 0.6 * k), (x - s * 3.0 * k, y + 1.0 * k),
           (x - s * 2.0 * k, y + 2.0 * k), (x - s * 0.9 * k, y + 1.4 * k)]
    cel(draw, Limb(pts, [1.3, 1.2, 1.1, 0.95, 0.8, 0.6], cap=True), SHEEP_HORN, sh=None,
        line_color=ink(SHEEP_HORN), lw=0.55)


def _sheep_side(draw, cx, base, d, frame):
    K = SHEEP_K
    bob = (0.0, 0.7, 0.0, 0.7)[frame]

    def at(u, v):
        return (cx + d * u * K, base - (v + bob) * K)

    lift_a = (0.0, 1.8, 0.0, 0.0)[frame]     # the near front and far back legs step together
    lift_b = (0.0, 0.0, 0.0, 1.8)[frame]     # ...then the others
    _sheep_leg(draw, at, 5.0, lift_b, True, K)
    _sheep_leg(draw, at, -6.6, lift_a, True, K)
    # the fleece: a cumulus, its underside in blue-grey shade, a tuft of tail behind
    lobes = ((-8.6, 9.4, 4.2, 3.8), (-4.0, 12.4, 5.2, 4.6), (2.4, 12.8, 5.4, 4.6), (7.4, 10.6, 4.0, 3.8),
             (-1.0, 8.4, 9.6, 4.4), (-10.6, 11.6, 2.6, 2.4))
    blob(draw, _fleece(at, K, lobes), WOOL, sh=(1.6, 1.8), tone=WOOL_SHADE, line_color=WOOL_LINE, lw=0.9,
         regions=[(Ell(*at(-1.0, 6.2), 9.8 * K, 2.4 * K), WOOL_SHADE)])
    for (u, v, r) in ((-3.0, 14.6, 1.8), (3.0, 15.0, 1.6), (-8.4, 12.2, 1.4)):
        Ell(*at(u, v), r * K, r * 0.6 * K).draw(draw, fill=(255, 255, 255))
    # the head, dark, out ahead and a little down, its ear and its horn
    hx, hy = at(11.4, 9.2)
    cel(draw, Ell(hx, hy, 3.4 * K, 2.6 * K), SHEEP_FACE, sh=(0.5, 0.5), tone=shade(SHEEP_FACE, 0.5),
        line_color=ink(SHEEP_FACE), lw=0.75, regions=[(Ell(hx + d * 1.4 * K, hy - 0.6 * K, 1.2 * K, 0.8 * K), SHEEP_FACE_LIT)])
    nx, ny = at(13.9, 8.4)
    Ell(nx, ny, 0.9 * K, 1.1 * K).draw(draw, fill=shade(SHEEP_FACE, 0.3))
    ex, ey = at(11.2, 10.0)
    Ell(ex, ey, 0.75 * K, 0.6 * K).draw(draw, fill=SHEEP_EYE)
    Ell(ex + d * 0.2, ey, 0.35 * K, 0.5 * K).draw(draw, fill=(30, 26, 30))
    ax, ay = at(9.2, 10.8)
    cel(draw, Ell(ax - d * 0.8, ay, 1.6 * K, 0.8 * K), SHEEP_FACE_LIT, sh=None, line_color=ink(SHEEP_FACE), lw=0.5)
    _sheep_horn(draw, *at(9.4, 11.6), d, K)
    # a curl of fleece on its brow
    cel(draw, Ell(*at(10.0, 11.8), 1.8 * K, 1.4 * K), WOOL, sh=None, line_color=WOOL_LINE, lw=0.6)
    _sheep_leg(draw, at, 4.2, lift_a, False, K)
    _sheep_leg(draw, at, -7.4, lift_b, False, K)


def draw_mob_cloudsheep(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _sheep_side(draw, cx, base, d, frame)
        return
    K = SHEEP_K
    bob = (0.0, 0.7, 0.0, 0.7)[frame]

    def at(u, v):
        return (cx + u * K, base - (v + bob) * K)

    step = (0, 1, 0, -1)[frame]
    for s in (-1, 1):
        for (u, far) in ((3.2, True), (4.8, False)):
            lift = 1.4 if step * s * (1 if far else -1) > 0 else 0.0
            col = shade(SHEEP_FACE, 0.3) if far else SHEEP_FACE
            foot = at(s * u, 1.4 + lift)
            cel(draw, Limb([at(s * u, 6.2), foot], [1.3 * K, 1.0 * K], cap=True), col, sh=None, line_color=ink(col), lw=0.6)
            Ell(foot[0], foot[1] - 0.3, 1.3 * K, 0.7 * K).draw(draw, fill=shade(col, 0.6))
    lobes = ((-6.8, 10.4, 4.4, 4.2), (6.8, 10.4, 4.4, 4.2), (-3.0, 13.6, 4.8, 4.2), (3.4, 13.8, 4.8, 4.2),
             (0.0, 8.8, 7.8, 4.6))
    blob(draw, _fleece(at, K, lobes), WOOL, sh=(1.6, 1.8), tone=WOOL_SHADE, line_color=WOOL_LINE, lw=0.9,
         regions=[(Ell(*at(0.0, 6.6), 8.0 * K, 2.2 * K), WOOL_SHADE)])
    if back:
        cel(draw, Ell(*at(0.0, 9.0), 2.2 * K, 1.8 * K), WOOL, sh=(0.4, 0.4), tone=WOOL_SHADE, line_color=WOOL_LINE, lw=0.7)
        for (u, v, r) in ((-3.2, 15.4, 1.6), (3.2, 15.6, 1.5)):
            Ell(*at(u, v), r * K, r * 0.6 * K).draw(draw, fill=(255, 255, 255))
        for s in (-1, 1):
            _sheep_horn(draw, *at(s * 3.2, 15.8), -s, K)
        return
    for (u, v, r) in ((-4.4, 14.8, 1.5), (4.8, 15.0, 1.3)):
        Ell(*at(u, v), r * K, r * 0.6 * K).draw(draw, fill=(255, 255, 255))
    # the face toward us, dark, long, the horns curled either side, a curl of fleece on its brow
    for s in (-1, 1):
        _sheep_horn(draw, *at(s * 2.6, 13.0), -s, K)
        cel(draw, Ell(*at(s * 4.2, 11.6), 1.7 * K, 0.8 * K), SHEEP_FACE_LIT, sh=None, line_color=ink(SHEEP_FACE), lw=0.5)
    face = Poly([at(-2.6, 13.2), at(2.6, 13.2), at(2.0, 7.4), at(1.0, 5.8), at(-1.0, 5.8), at(-2.0, 7.4)])
    cel(draw, face, SHEEP_FACE, sh=(0.4, 0.4), tone=shade(SHEEP_FACE, 0.5), line_color=ink(SHEEP_FACE), lw=0.75,
        regions=[(Ell(*at(-0.8, 11.0), 0.9 * K, 1.6 * K), SHEEP_FACE_LIT)])
    for s in (-1, 1):
        ex, ey = at(s * 1.5, 11.0)
        Ell(ex, ey, 0.7 * K, 0.6 * K).draw(draw, fill=SHEEP_EYE)
        Ell(ex, ey, 0.32 * K, 0.5 * K).draw(draw, fill=(30, 26, 30))
        Ell(*at(s * 0.7, 6.6), 0.45 * K, 0.35 * K).draw(draw, fill=shade(SHEEP_FACE, 0.4))
    cel(draw, Ell(*at(0.0, 13.8), 2.2 * K, 1.4 * K), WOOL, sh=None, line_color=WOOL_LINE, lw=0.6)


# ===================================================================
# SQUALL -- the windswept steps' mob: a knee-high whirlwind hovering over its shadow, a slate-blue core with
# white streaks wound round it, grit and a leaf caught in it, two glints for eyes
# ===================================================================

# Quick, four to a camp. On the steps' pale gravel and flagstones its core is the dark thing; the white
# streaks wound round it turn from frame to frame (the wind going round), and so does what it has caught.
SQ_CORE = (78, 94, 132)
SQ_CORE_LIT = (112, 130, 172)
SQ_STREAK = (238, 244, 255)
SQ_GRIT = (120, 104, 84)
SQ_LEAF = (150, 166, 70)
SQ_EYE = (210, 246, 255)


def _squall(draw, cx, base, d, back, frame):
    hover = (3.0, 4.2, 3.0, 1.8)[frame]
    # its streaks swing round and back as it goes (frames 0 and 2 are one standing picture, as every sheet's are)
    turn = (0.0, 0.9, 0.0, -0.9)[frame] * (1 if d >= 0 else -1)

    def at(u, v):
        return (cx + u, base - hover - v)

    lean = d * 1.8

    def mid(v):
        """The middle of the whirl at height v: leaning the way it goes, and twisting as it turns."""
        return lean * v / 24.0 + math.sin(v * 0.26 + turn) * 1.3

    def rad(v):
        return 1.2 + v * 0.46

    # the streaks' far halves first, behind the core and paler
    for k in range(5):
        v = 3.0 + k * 4.6
        r = rad(v) + 2.6
        ph = turn + k * 1.3
        pts = [at(mid(v) + math.cos(math.radians(t) + ph) * r, v + math.sin(math.radians(t) + ph) * 1.5 - 0.6)
               for t in range(0, 361, 15) if math.sin(math.radians(t) + ph) < 0.0]
        if len(pts) > 2:
            stroke(draw, pts, 0.8, mix(SQ_STREAK, SQ_CORE, 0.45))
    # the core: narrow at its foot, wide at its head, its sides twisting
    left = [at(mid(v) - rad(v) * (1.0 + 0.10 * math.sin(v * 0.7 + turn)), v) for v in range(0, 23, 2)]
    right = [at(mid(v) + rad(v) * (1.0 + 0.10 * math.sin(v * 0.7 + turn + 1.7)), v) for v in range(22, -1, -2)]
    core = Poly(left + right)
    crown = [Ell(*at(mid(23.0) + u, 23.4 + vv), rx, ry) for (u, vv, rx, ry) in
             ((-7.4, -0.4, 4.2, 2.6), (-2.6, 1.0, 4.6, 2.8), (2.8, 0.8, 4.4, 2.8), (7.2, -0.6, 3.8, 2.4))]
    blob(draw, [core] + crown, SQ_CORE, sh=(1.8, 0.4), tone=shade(SQ_CORE, 0.5), line_color=ink(SQ_CORE), lw=0.95,
         regions=[(Poly([at(mid(v) - rad(v) * 0.45, v) for v in range(2, 22, 2)] +
                        [at(mid(v) - rad(v) * 0.08, v) for v in range(20, 1, -2)]), SQ_CORE_LIT),
                  (Ell(*at(mid(23.0) - 3.0, 25.6), 5.0, 1.6), SQ_CORE_LIT)])
    # the white streaks wound round it, their near halves over the core and out past its sides
    for k in range(5):
        v = 3.0 + k * 4.6
        r = rad(v) + 2.6
        ph = turn + k * 1.3
        pts = [at(mid(v) + math.cos(math.radians(t) + ph) * r, v + math.sin(math.radians(t) + ph) * 1.5 - 0.6)
               for t in range(0, 361, 15) if math.sin(math.radians(t) + ph) >= 0.0]
        if len(pts) > 2:
            stroke(draw, pts, 1.3 if k % 2 == 0 else 0.9, SQ_STREAK)
    # wisps torn off its crown
    for (u, sgn) in ((-8.6, -1), (8.2, 1)):
        x, y = at(mid(23.0) + u, 24.4)
        stroke(draw, [(x, y), (x + sgn * 2.6, y - 1.6 + (0.0, 1.0, 0.0, -0.6)[frame]), (x + sgn * 4.8, y - 0.8)], 0.8, SQ_STREAK)
    # what it has caught: grit, and a leaf, going round
    for k in range(4):
        a = turn * 1.3 + k * 1.57
        v = 6.0 + k * 4.2
        if math.sin(a) > -0.2:
            x, y = at(mid(v) + math.cos(a) * (rad(v) + 3.6), v + math.sin(a) * 1.2)
            Ell(x, y, 0.8, 0.65).draw(draw, fill=SQ_GRIT)
    a = turn * 0.9 + 2.0
    if math.sin(a) > -0.4:
        lx, ly = at(mid(15.0) + math.cos(a) * (rad(15.0) + 4.4), 15.0 + math.sin(a) * 1.4)
        leaf(draw, lx, ly, math.degrees(a) + 40, 3.6, 1.9, SQ_LEAF, vein=False)
    # two glints for eyes, high in the core, toward whoever it faces
    if not back:
        for s in ((-1, 1) if not d else (1, -0.2)):
            ex, ey = at(mid(19.0) + s * 2.4 + d * 1.6, 19.6)
            sparkle(draw, ex, ey, 1.8, SQ_EYE, core=(255, 255, 255))


def draw_mob_squall(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    _squall(draw, cx, base, d, back, frame)


# ===================================================================
# ROC HATCHLING -- the eyries' mob: it fills the frame, downy gold-buff with a cream belly, enormous feet, a
# heavy dark hooked beak, a bit of its eggshell still on its head
# ===================================================================

# Slow and heavy, three to a camp: a chick the size of a house, round as a chick is, which is what tells it
# from every grown bird in the roster. Gold-buff, darker than the eyries' brown earth is pale, its belly
# cream; the beak near black and the eggshell white, which read from a screen away.
ROC = (222, 178, 96)
ROC_DARK = (168, 124, 60)
ROC_BELLY = (246, 230, 184)
ROC_BEAK = (58, 52, 56)
ROC_BEAK_LIT = (112, 104, 110)
ROC_FOOT = (236, 186, 70)
ROC_CLAW = (64, 58, 60)
ROC_EYE = (40, 30, 24)
SHELL = (246, 242, 230)


def _roc_foot(draw, x, y, d, lift):
    """An enormous foot: a thick scaly leg to the ground and three great toes splayed on it, talons dark."""
    y -= lift
    cel(draw, Limb([(x, y - 9.0), (x, y - 1.8)], [3.2, 2.8], cap=True), ROC_FOOT, sh=(0.8, 0.0), line_color=ink(ROC_FOOT), lw=0.8)
    for k in range(3):
        stroke(draw, [(x - 2.0, y - 7.0 + k * 1.8), (x + 2.0, y - 7.4 + k * 1.8)], 0.5, shade(ROC_FOOT, 0.8))
    y -= 1.0
    toes = ((-6.4, 0.4), (0.4, 0.8), (6.4, 0.4)) if d == 0 else ((-d * 3.6, 0.4), (d * 7.0, 0.8), (d * 3.0, 0.8))
    for (dx, dy) in toes:
        cel(draw, Limb([(x, y - 1.4), (x + dx, y + dy)], [2.0, 1.4], cap=True), ROC_FOOT, sh=None, line_color=ink(ROC_FOOT), lw=0.65)
        tx, ty = x + dx * 1.16, y + dy
        sg = 1 if dx >= 0 else -1
        Poly([(tx - sg * 0.9, ty - 0.9), (tx + sg * 1.6, ty + 0.1), (tx - sg * 0.6, ty + 0.6)]).draw(draw, fill=ROC_CLAW)


def _roc_shell(draw, x, y, w):
    """The bit of eggshell still on its head: a jagged white cap."""
    pts = [(x - w, y + 1.0), (x - w * 0.9, y - 1.6), (x - w * 0.5, y - 0.6), (x - w * 0.2, y - 2.6), (x + w * 0.2, y - 0.9),
           (x + w * 0.55, y - 2.2), (x + w * 0.9, y - 0.8), (x + w, y + 1.0), (x, y + 2.0)]
    cel(draw, Poly(pts), SHELL, sh=(0.6, 0.4), tone=(210, 204, 190), line_color=(150, 140, 126), lw=0.7)


def _down(at, cx, cy, rx, ry, n, k=1.0, skip=()):
    """Tufts of down round an oval's edge, a lobe each: what makes a chick's outline a chick's."""
    out = []
    for i in range(n):
        if i in skip:
            continue
        a = 2 * math.pi * i / n
        out.append(Ell(*at(cx + math.cos(a) * rx, cy + math.sin(a) * ry), 2.6 * k, 2.2 * k))
    return out


def _roc_wing(draw, x, y, s, sway):
    """A stub of a wing, downy: a round lobe or two, darker, a tuft at its tip."""
    lobes = [Ell(x, y, 4.4, 6.2), Ell(x + s * 1.6, y + 4.6 + sway, 3.2, 3.4), Ell(x - s * 0.4, y - 4.2, 3.4, 2.8)]
    blob(draw, lobes, ROC_DARK, sh=(0.8, 0.8), tone=shade(ROC_DARK, 0.6), line_color=ink(ROC_DARK), lw=0.85,
         regions=[(Ell(x - s * 1.0, y - 2.6, 1.8, 2.6), lit(ROC_DARK, 0.3))])


def _roc_side(draw, cx, base, d, frame):
    sway = (0.0, 1.0, 0.0, -1.0)[frame]
    bob = (0.0, 0.8, 0.0, 0.8)[frame]

    def at(u, v):
        return (cx + d * u, base - v - bob)

    def at_l(u, v):
        return at(u, v)

    lift_near = (0.0, 2.4, 0.0, 0.0)[frame]
    lift_far = (0.0, 0.0, 0.0, 2.4)[frame]
    _roc_foot(draw, *at(-4.4, 0.0), d, lift_far)
    # the body: a great round of down, scalloped round its edge, the belly cream, a tuft of tail behind
    body = [Ell(*at(-1.0, 19.0), 14.6, 13.6), Ell(*at(-13.6, 21.0), 4.0, 3.2)] + _down(at_l, -1.0, 19.0, 14.0, 13.0, 14, skip=(3, 4, 5))
    blob(draw, body, ROC, sh=(2.2, 2.2), tone=ROC_DARK, line_color=ink(ROC_DARK), lw=1.05,
         regions=[(Ell(*at(3.6, 14.0), 9.0, 10.0), ROC_BELLY), (Ell(*at(-5.0, 27.0), 7.0, 3.6), lit(ROC, 0.35))])
    _roc_wing(draw, *at(-5.4, 19.0), -d, sway)
    # the head, part of the round of it, the down standing up on its crown, the eggshell on it
    hx, hy = at(5.6, 34.0)
    cel(draw, Ell(hx, hy, 9.4, 8.6), ROC, sh=(1.2, 1.2), tone=ROC_DARK, line_color=ink(ROC_DARK), lw=0.95,
        regions=[(Ell(hx - d * 2.0, hy - 3.6, 4.6, 2.4), lit(ROC, 0.4))])
    for k in (-2, 0, 2):
        stroke(draw, [(hx + d * k * 1.4 - d * 1.0, hy - 8.0), (hx + d * k * 1.8 - d * 2.2, hy - 11.2)], 0.9, ROC_DARK)
    _roc_shell(draw, hx - d * 2.0, hy - 7.4, 5.0)
    # the beak: heavy, dark, deep at its root and hooked down hard at its tip
    bx, by = at(12.4, 32.6)
    beak = Poly([(bx - d * 2.6, by - 4.4), (bx + d * 4.4, by - 4.0), (bx + d * 9.0, by - 1.6), (bx + d * 10.4, by + 1.6),
                 (bx + d * 9.4, by + 5.0), (bx + d * 7.8, by + 2.8), (bx + d * 5.4, by + 3.4), (bx - d * 2.0, by + 4.0)])
    cel(draw, beak, ROC_BEAK, sh=(0.8, 0.8), tone=shade(ROC_BEAK, 0.5), line_color=ink(ROC_BEAK), lw=0.9,
        regions=[(Ell(bx + d * 2.2, by - 2.4, 3.4, 1.0), ROC_BEAK_LIT)])
    stroke(draw, [(bx - d * 2.0, by + 0.8), (bx + d * 7.4, by + 1.2)], 0.7, shade(ROC_BEAK, 0.8))
    # the eye: small and fierce, under a heavy brow
    ex, ey = at(8.0, 36.6)
    Ell(ex, ey, 1.5, 1.6).draw(draw, fill=ROC_EYE)
    Ell(ex + d * 0.4, ey - 0.6, 0.45, 0.45).draw(draw, fill=(255, 248, 220))
    stroke(draw, [(ex - d * 2.2, ey - 2.6), (ex + d * 1.8, ey - 1.6)], 1.1, ROC_DARK)
    _roc_foot(draw, *at(3.0, 0.0), d, lift_near)


def draw_mob_rochatchling(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _roc_side(draw, cx, base, d, frame)
        return
    bob = (0.0, 0.8, 0.0, 0.8)[frame]
    sway = (0.0, 1.0, 0.0, -1.0)[frame]

    def at(u, v):
        return (cx + u, base - v - bob)

    step = (0, 1, 0, -1)[frame]
    for s in (-1, 1):
        _roc_foot(draw, *at(s * 7.4, 0.0), 0, 2.4 if step * s > 0 else 0.0)
    body = [Ell(*at(0.0, 19.0), 15.6, 14.0)] + _down(at, 0.0, 19.0, 15.0, 13.4, 16, skip=(3, 4, 5))
    regions = [(Ell(*at(0.0, 24.0), 10.0, 6.0), lit(ROC, 0.3))] if back else [(Ell(*at(0.0, 15.0), 10.6, 11.0), ROC_BELLY)]
    blob(draw, body, ROC, sh=(2.2, 2.2), tone=ROC_DARK, line_color=ink(ROC_DARK), lw=1.05, regions=regions)
    for s in (-1, 1):
        _roc_wing(draw, *at(s * 15.4, 18.6 + sway * s), s, sway * s)
    hx, hy = at(0.0, 34.0)
    cel(draw, Ell(hx, hy, 9.8, 8.6), ROC, sh=(1.2, 1.2), tone=ROC_DARK, line_color=ink(ROC_DARK), lw=0.95,
        regions=[(Ell(hx - 2.0, hy - 3.8, 4.6, 2.4), lit(ROC, 0.4))])
    for k in (-2, 0, 2):
        stroke(draw, [(hx + k * 1.6, hy - 8.0), (hx + k * 2.2, hy - 11.4)], 0.9, ROC_DARK)
    _roc_shell(draw, hx + 1.4, hy - 7.6, 5.4)
    if back:
        tail = [Ell(*at(0.0, 7.4), 4.4, 3.0), Ell(*at(-2.6, 6.0), 2.4, 2.0), Ell(*at(2.6, 6.0), 2.4, 2.0)]
        blob(draw, tail, lit(ROC, 0.2), sh=(0.6, 0.6), tone=ROC_DARK, line_color=ink(ROC_DARK), lw=0.8)
        return
    # head-on: the beak toward us, heavy and deep, its hooked tip down over the lower; the eyes either side
    beak = Poly([at(-4.6, 35.0), at(4.6, 35.0), at(4.2, 30.4), at(2.0, 25.6), at(0.0, 23.4), at(-2.0, 25.6), at(-4.2, 30.4)])
    cel(draw, beak, ROC_BEAK, sh=(0.9, 0.9), tone=shade(ROC_BEAK, 0.5), line_color=ink(ROC_BEAK), lw=0.9,
        regions=[(Ell(*at(-1.4, 32.0), 1.2, 2.2), ROC_BEAK_LIT)])
    stroke(draw, [at(-3.8, 29.0), at(0.0, 27.8), at(3.8, 29.0)], 0.6, shade(ROC_BEAK, 0.8))
    for s in (-1, 1):
        ex, ey = at(s * 6.0, 36.4)
        Ell(ex, ey, 1.5, 1.6).draw(draw, fill=ROC_EYE)
        Ell(ex - 0.4, ey - 0.6, 0.45, 0.45).draw(draw, fill=(255, 248, 220))
        stroke(draw, [(ex - s * 1.0, ey - 2.4), (ex + s * 2.6, ey - 3.2)], 1.1, ROC_DARK)


# ===================================================================
# THUNDERLING -- the storm fields' mob: a small thundercloud with a scowl, a spark jumping between its two
# stubby arms, hovering; grey with a pale top and a yellow spark, rim-lit
# ===================================================================

# Quick, four to a camp, and it keeps a few cells off and lets fly. It lives on the storm fields' dark slate,
# so it is drawn lighter than its ground: a grey cloud, its top lit pale, rimmed in pale light, the spark
# between its arms yellow and white, the one warm thing about it.
TH = (138, 146, 168)
TH_DARK = (92, 98, 122)
TH_TOP = (218, 226, 242)
TH_RIM = (236, 242, 255)
TH_SPARK = (255, 226, 76)
TH_EYE = (255, 236, 120)


TH_K = 1.15        # drawn this much bigger than it is authored: a scrap of storm is small, and quick


def _thunder_body(draw, at, d, back, frame):
    K = TH_K
    lobes = [Ell(*at(-6.0, 10.0), 5.6 * K, 4.6 * K), Ell(*at(0.0, 13.4), 6.4 * K, 5.6 * K), Ell(*at(6.0, 10.4), 5.4 * K, 4.4 * K),
             Ell(*at(0.0, 8.0), 9.6 * K, 4.4 * K)]
    blob(draw, lobes, TH, sh=(1.4, 1.6), tone=TH_DARK, line_color=TH_RIM, lw=1.0,
         regions=[(Ell(*at(-1.0, 15.6), 6.0 * K, 2.8 * K), TH_TOP), (Ell(*at(-6.6, 12.0), 3.0 * K, 1.6 * K), TH_TOP),
                  (Ell(*at(5.4, 12.2), 2.6 * K, 1.4 * K), lit(TH, 0.4))])
    return lobes


def _thunder_arm(draw, x, y, far=False):
    """A stubby arm: a little grey puff of the cloud, rim-lit as the rest of it is."""
    K = TH_K
    col = TH_DARK if far else TH
    blob(draw, [Ell(x, y, 2.4 * K, 2.1 * K), Ell(x + 1.0, y + 1.4, 1.6 * K, 1.4 * K)], col, sh=(0.4, 0.4), tone=shade(col, 0.5),
         line_color=TH_RIM, lw=0.75)


def _thunder_spark(draw, a, b, frame):
    """The spark jumping between its arms: one bolt of yellow, a white core, sagging a little under its belly, a
    small glow where it leaves each hand."""
    (x0, y0), (x1, y1) = a, b
    n = 4
    pts = []
    for k in range(n + 1):
        t = k / n
        sag = math.sin(t * math.pi) * 2.4
        jit = 0.0 if k in (0, n) else (1.5 if (k + frame) % 2 == 0 else -1.2)
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag + jit))
    layer = draw.sub()
    for (x, y) in (a, b):
        Ell(x, y, 1.8, 1.8).draw(layer, fill=TH_SPARK + (110,))
    draw.merge(layer)
    stroke(draw, pts, 1.6, TH_SPARK)
    stroke(draw, pts, 0.6, (255, 255, 255))


def _thunder_rain(draw, at, frame):
    for (u, v) in ((-4.0, 1.0), (1.0, -0.4), (5.0, 1.4)):
        v -= (frame % 2) * 1.2
        stroke(draw, [at(u, v), at(u - 0.4, v - 2.0)], 0.6, (170, 190, 230))


def _scowl(draw, ex, ey, s):
    """An eye that is a spark, under a brow drawn down hard toward the middle of the face."""
    stroke(draw, [(ex + s * 2.0, ey - 3.0), (ex - s * 1.6, ey - 1.1)], 1.1, TH_DARK)
    Ell(ex, ey, 1.15, 0.95).draw(draw, fill=TH_EYE)


def draw_mob_thunderling(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    hover = (10.0, 11.2, 10.0, 8.8)[frame]
    K = TH_K

    def at(u, v):
        return (cx + u * K, base - hover - v * K)

    _thunder_rain(draw, at, frame)
    if d:
        # in profile: the far arm back, the near arm forward, the spark between them under its belly
        far = at(-d * 8.6, 6.4)
        _thunder_arm(draw, *far, far=True)
        _thunder_body(draw, at, d, back, frame)
        near = at(d * 11.4, 7.2)
        _thunder_arm(draw, *near)
        _thunder_spark(draw, (far[0], far[1] + 1.2), (near[0], near[1] + 1.2), frame)
        ex, ey = at(d * 4.8, 11.0)
        _scowl(draw, ex, ey, -d)
        stroke(draw, [at(d * 4.0, 8.2), at(d * 6.4, 8.6)], 0.7, TH_DARK)
        return
    arms = [at(-12.6, 8.0), at(12.6, 8.0)]
    _thunder_body(draw, at, d, back, frame)
    for (x, y) in arms:
        _thunder_arm(draw, x, y)
    _thunder_spark(draw, (arms[0][0], arms[0][1] + 1.6), (arms[1][0], arms[1][1] + 1.6), frame)
    if back:
        return
    # the scowl: two angry sparks for eyes under brows drawn down, a frown under them
    for s in (-1, 1):
        _scowl(draw, *at(s * 3.0, 10.8), s)
    stroke(draw, [at(-2.2, 7.4), at(0.0, 8.3), at(2.2, 7.4)], 0.8, TH_DARK)


# ===================================================================
# ORRERY -- the star court's mob: a walking armillary, brass rings turning round a pale gold core, dark blue
# enamel between them, three legs, a planet on an arm for a fist
# ===================================================================

# Slow and heavy, three to a camp: it fills the frame. Dark blue enamel behind the rings, so it holds on the
# court's pale flagstones and its midnight paving alike; brass in the light, the core pale gold. Its rings
# turn a little from frame to frame, which is how it walks.
ORR_BRASS = (222, 176, 72)
ORR_BRASS_DARK = (150, 108, 40)
ORR_ENAMEL = (34, 46, 102)
ORR_ENAMEL_LIT = (58, 76, 148)
ORR_CORE = (255, 236, 170)
ORR_PLANET = (120, 150, 214)
ORR_PLANET_BAND = (214, 120, 84)


def _ring(draw, cx, cy, rx, ry, tilt, col, w, front):
    """A brass ring of the armillary: an ellipse turned `tilt` degrees, its near half (front) or its far half."""
    pts = []
    for t in range(0, 361, 10):
        a = math.radians(t)
        x, y = math.cos(a) * rx, math.sin(a) * ry
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        pts.append((cx + x * c - y * s, cy + x * s + y * c, math.sin(a)))
    seg = [(x, y) for (x, y, z) in pts if (z >= -0.05) == front]
    if len(seg) > 2:
        stroke(draw, seg, w + 0.9, ink(col))
        stroke(draw, seg, w, col)
        stroke(draw, seg, w * 0.35, lit(col, 0.6))


def _orrery_body(draw, at, frame, d):
    """The armillary itself, standing on its legs: the enamel sphere, the far halves of its rings, the core,
    the near halves."""
    sx, sy = at(0.0, 27.0)
    R = 13.6
    turn = (0.0, 9.0, 0.0, -9.0)[frame]        # its rings rock as it walks: frames 0 and 2 one standing picture
    cel(draw, Ell(sx, sy, R, R), ORR_ENAMEL, sh=(2.4, 2.4), tone=shade(ORR_ENAMEL, 0.5), line_color=ink(ORR_BRASS_DARK), lw=1.0,
        regions=[(Ell(sx - 4.0, sy - 5.0, 5.0, 3.6), ORR_ENAMEL_LIT)])
    for (x, y) in ((sx - 7.0, sy - 6.0), (sx + 6.0, sy - 8.4), (sx + 8.4, sy + 3.0), (sx - 8.0, sy + 6.0), (sx + 1.4, sy + 9.4)):
        sparkle(draw, x, y, 1.1, (220, 226, 255), core=(255, 255, 255))
    rings = ((R + 1.0, R * 0.32, -18 + turn * 0.6), (R * 0.52, R + 1.0, 14 + turn * 0.5))
    for (rx, ry, tilt) in rings:
        _ring(draw, sx, sy, rx, ry, tilt, ORR_BRASS_DARK, 1.6, False)
    layer = draw.sub()
    Ell(sx, sy, 6.4, 6.4).draw(layer, fill=ORR_CORE + (90,))
    draw.merge(layer)
    cel(draw, Ell(sx, sy, 3.8, 3.8), ORR_CORE, sh=(0.8, 0.8), tone=(236, 196, 110), line_color=ink(ORR_BRASS), lw=0.8,
        regions=[(Ell(sx - 1.2, sy - 1.4, 1.4, 1.0), (255, 252, 236))])
    for (rx, ry, tilt) in rings:
        _ring(draw, sx, sy, rx, ry, tilt, ORR_BRASS, 1.7, True)
    # the meridian it all turns in, and its cap
    stroke(draw, [(sx, sy - R - 2.6), (sx, sy - R + 0.6)], 1.6, ORR_BRASS_DARK)
    cel(draw, Ell(sx, sy - R - 3.4, 2.0, 1.6), ORR_BRASS, sh=(0.4, 0.4), line_color=ink(ORR_BRASS), lw=0.7)
    return sx, sy, R


def _orrery_legs(draw, at, frame, which):
    """Its three legs, brass, from a collar under the sphere to clawed feet; one steps at a time."""
    step = frame % 4
    legs = ((-9.6, 1.4, 1), (9.6, 1.4, 3), (0.0, 0.0, -1))
    for k, (u, v, moves) in enumerate(legs):
        if k not in which:
            continue
        lift = 2.0 if step == moves else 0.0
        top = at(u * 0.4, 14.0)
        knee = at(u * 0.9, 7.0 + lift * 0.5)
        foot = at(u, v + lift)
        col = ORR_BRASS_DARK if k == 2 else ORR_BRASS
        cel(draw, Limb([top, knee, foot], [1.7, 1.4, 1.2], cap=True), col, sh=(0.4, 0.0), line_color=ink(ORR_BRASS_DARK), lw=0.75)
        fx, fy = foot
        cel(draw, Ell(fx, fy - 0.4, 2.4, 1.0), ORR_BRASS_DARK, sh=None, line_color=ink(ORR_BRASS_DARK), lw=0.6)


def _orrery_arm(draw, at, sx, sy, R, s, frame, front):
    """The arm with a planet for a fist: brass, from the sphere's side out and down, the planet banded."""
    swing = (0.0, 1.6, 0.0, -1.6)[frame] * s
    sh_ = (sx + s * (R - 1.0), sy + 1.0)
    elbow = (sx + s * (R + 4.6), sy + 5.0 + swing)
    hand = (sx + s * (R + 6.6), sy + 11.4 + swing * 0.6)
    col = ORR_BRASS if front else ORR_BRASS_DARK
    cel(draw, Limb([sh_, elbow, hand], [1.6, 1.4, 1.2], cap=True), col, sh=None, line_color=ink(ORR_BRASS_DARK), lw=0.7)
    px, py = hand[0], hand[1] + 2.2
    cel(draw, Ell(px, py, 4.0, 4.0), ORR_PLANET, sh=(0.9, 0.9), tone=shade(ORR_PLANET, 0.5), line_color=ink(ORR_PLANET), lw=0.8,
        regions=[(Poly([(px - 4.0, py - 0.4), (px + 4.0, py - 1.4), (px + 4.0, py + 0.4), (px - 4.0, py + 1.4)]), ORR_PLANET_BAND),
                 (Ell(px - 1.4, py - 1.8, 1.2, 0.8), lit(ORR_PLANET, 0.6))])


def _orrery_side_arm(draw, sx, sy, R, d, frame, near):
    """In profile: the near arm hangs in front of the sphere and swings forward as it walks, the far one behind it
    swings back, its planet showing past the sphere's foot."""
    swing = (0.0, 1.6, 0.0, -1.6)[frame] * (1 if near else -1)
    k = 1 if near else -1
    sh_ = (sx + d * 2.0 * k, sy + 4.0)
    elbow = (sx + d * (7.0 + swing) * k, sy + 9.6)
    hand = (sx + d * (10.0 + swing * 1.4) * k, sy + 14.4)
    col = ORR_BRASS if near else ORR_BRASS_DARK
    cel(draw, Limb([sh_, elbow, hand], [1.6, 1.4, 1.2], cap=True), col, sh=None, line_color=ink(ORR_BRASS_DARK), lw=0.7)
    px, py = hand[0], hand[1] + 2.2
    planet = ORR_PLANET if near else shade(ORR_PLANET, 0.4)
    cel(draw, Ell(px, py, 4.0, 4.0), planet, sh=(0.9, 0.9), tone=shade(planet, 0.5), line_color=ink(ORR_PLANET), lw=0.8,
        regions=[(Poly([(px - 4.0, py - 0.4), (px + 4.0, py - 1.4), (px + 4.0, py + 0.4), (px - 4.0, py + 1.4)]), ORR_PLANET_BAND),
                 (Ell(px - 1.4, py - 1.8, 1.2, 0.8), lit(planet, 0.6))])


def draw_mob_orrery(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    bob = (0.0, 0.6, 0.0, 0.6)[frame]

    def at(u, v):
        return (cx + (d * u if d else u), base - v - bob)

    if d:
        sx, sy = at(0.0, 27.0)
        _orrery_legs(draw, at, frame, (2,))
        _orrery_side_arm(draw, sx, sy, 13.6, d, frame, False)
        _orrery_legs(draw, at, frame, (0,))
        sx, sy, R = _orrery_body(draw, at, frame, d)
        _orrery_legs(draw, at, frame, (1,))
        _orrery_side_arm(draw, sx, sy, R, d, frame, True)
        return
    _orrery_legs(draw, at, frame, (2,) if not back else (0, 1))
    sx, sy, R = _orrery_body(draw, at, frame, d)
    for s in (-1, 1):
        _orrery_arm(draw, at, sx, sy, R, s if not back else -s, frame, True)
    _orrery_legs(draw, at, frame, (0, 1) if not back else (2,))


MOB_AERIE_DRAW_FUNCTIONS = {
    "mob_cloudsheep": draw_mob_cloudsheep,
    "mob_squall": draw_mob_squall,
    "mob_hatchling": draw_mob_rochatchling,
    "mob_thunderling": draw_mob_thunderling,
    "mob_orrery": draw_mob_orrery,
}


def main():
    for name, draw_func in MOB_AERIE_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_AERIE_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
