#!/usr/bin/env python3
"""The MMO's mobs of the north row: the Tundra's, the Wildwood's and the Archipelago's (design/mmo.md, *Mobs*).

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by eight poses, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its zone and not as a player.

Three here, each made to hold on its own zone's ground and to be nobody in the roster:

- the Yeti, slow and heavy: a hulk of slate-blue shag as wide as its tile, a big head sunk between
  its shoulders, a dark bare face under a shelf of pale brow, two cold lights burning, ram's horns
  (its left one snapped), arms to its knees. Blue, because it stands on snow. It lays its poses out
  itself (`mob_kit`): it huffs frost standing, stamps, heaves both fists up over its head roaring
  and hammers them down onto the ground before it;
- the Wild Boar, fast and light: low and long, dark brown under a black crest of bristles, a pink
  snout between two pale tusks. It lays its poses out itself (`mob_kit`: SPRITES.md, *A mob's own
  poses*): it roots and snorts standing, gallops, paws the ground with its head down, and charges
  with its head tossed up and its tusks thrown forward;
- the Reef Crab, slow and heavy: a wide red shell with dark spots and spines along its rim, cream
  underneath, big angry eyes on stalks, one claw much bigger than the other and crusted with
  barnacles. It lays its poses out itself (`mob_kit`): it scuttles sideways, clicks its claws and
  froths bubbles standing, throws both claws up open to threaten, and brings the crusher down snapping.

None of the three has the roster's big eye (`ms_eye`): two cold lights, two small hot eyes under
a brow, two balls on stalks. That, as much as the shapes, is what says nobody is playing them.

    python3 scripts/generate_mobs_north.py      # -> sprites/mob_*.png for these three (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, FIRE, TOOTH, Ell, Limb, Poly, RRect, arc_pts, bez as _bez, blob, bolt, cel, clipped, cloud,
    creature_setup as _setup, crystal, eye_pair as _eyes, flame, flame_pts, generate_character, ink,
    glow, leaf, lit, mix, ms_eye, ms_mouth, draw_paw as _paw, quad_legs as _quad_legs, rot_pts as _rot, shade,
    sparkle, star, stroke, xform,
)
from mob_kit import Gait, bead, brow, dust, fang, frame_at, lock, mass, oval, snap, spline


# ===================================================================
# YETI (114) -- the Tundra's mob: a hulk of slate-blue shag, a big head sunk between its shoulders,
# a dark bare face under a shelf of pale brow, two cold lights burning, ram's horns (one snapped),
# arms that hang to its knees
# ===================================================================

# It stands on snow, so nothing of it is white: the coat is three blues (a dark mantle over the
# shoulders and down the back, the coat, a pale bib, brow and beard), the bare skin of the face,
# hands and feet the darkest thing on it, the horns the colour of old bone. Upright, horned and
# ragged at every edge, its fists hanging clear of the ground, where the roster's Gorilla is a
# smooth dark knuckle-walker with a silver back and the Bear a brown barrel with a pale belly. A
# chibi of a yeti (2026-12-10, `mob_kit`): its head a size up and sunk between shoulders as wide as
# its tile, the cold lights burning with a halo under a shelf of brow, a jaw with two fangs up out of
# it, a shaggy pale beard, and its left horn snapped off short. Standing, its chest swells and it
# huffs frost; it stamps from foot to foot; it heaves both fists up over its head roaring, and
# hammers them down onto the ground before it, snow and ice flying.
YETI = (70, 100, 160)
YETI_DK = (46, 64, 120)
YETI_LT = (152, 192, 228)
YETI_SKIN = (40, 44, 76)
YETI_HORN = (228, 198, 142)
YETI_EYE = (140, 238, 255)
YETI_MOUTH = (34, 22, 48)
YETI_TONGUE = (196, 84, 120)
YETI_INK = ink(YETI)
YETI_FROST = (226, 244, 255)
YETI_FROST_RIM = (78, 118, 190)
YETI_K = 1.16       # the head a size up: a yeti is read by its face and its horns


def _yeti_horn(draw, at, root, bend, tip, w=2.9, far=False, broken=False):
    """A horn from its root at the temple out and up to its tip (`at` lays the points out): bone, ridged across, lit
    along its top; `broken` snaps it off two thirds of the way, a jagged end showing the paler bone inside."""
    pts = at(_bez(root, bend, tip, 8))
    widths = [w, w * 0.97, w * 0.9, w * 0.8, w * 0.68, w * 0.54, w * 0.38, w * 0.22, 0.2]
    if broken:
        pts, widths = pts[:6], widths[:6]
    col = shade(YETI_HORN, 1.3) if far else YETI_HORN
    horn = Limb(pts, widths, cap=False)
    mass(draw, horn, col, sh=(1.0, 1.0), hi=None if far else (0.7, 0.7), lw=1.1, line_col=ink(shade(YETI_HORN, 0.6)))
    ridges = []
    for i in range(1, len(pts) - 1, 1):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
        ln = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / ln * widths[i] * 1.1, (x1 - x0) / ln * widths[i] * 1.1
        ridges.append([(pts[i][0] + nx, pts[i][1] + ny), (pts[i][0] - nx, pts[i][1] - ny)])
    clipped(draw, horn, lambda layer: [stroke(layer, r, 0.6, shade(YETI_HORN, 1.6)) for r in ridges])
    if broken:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        ln = math.hypot(x1 - x0, y1 - y0) or 1.0
        tx, ty = (x1 - x0) / ln, (y1 - y0) / ln
        nx, ny = -ty * widths[-1], tx * widths[-1]
        Poly([(x1 + nx, y1 + ny), (x1 + tx * 0.9 + nx * 0.4, y1 + ty * 0.9 + ny * 0.4), (x1 + tx * 0.2, y1 + ty * 0.2),
              (x1 + tx * 1.1 - nx * 0.3, y1 + ty * 1.1 - ny * 0.3), (x1 - nx, y1 - ny)]).draw(draw, fill=lit(YETI_HORN, 1.2))


def _yeti_eye(draw, x, y, k=1.0, flare=1.0, squash=1.0):
    """One cold light in its socket, burning, a halo spilling out."""
    glow(draw, x, y, 3.4 * flare * k, YETI_EYE, strength=0.85)
    Ell(x, y, 1.9 * k, 1.5 * k * squash).draw(draw, fill=YETI_EYE)
    Ell(x - 0.3 * k, y - 0.2 * k, 0.8 * k, 0.65 * k * squash).draw(draw, fill=(255, 255, 255))


def _yeti_frost(draw, x, y, side, k=1.0):
    """A huff of frost from its mouth, curling away to one side (`side`)."""
    for (u, v, r) in ((1.6, 0.6, 1.4), (3.6, -0.2, 1.9), (5.8, -1.4, 1.5)):
        px, py = x + side * u * k, y + v * k
        Ell(px, py, r * k + 0.6, r * k * 0.9 + 0.6).draw(draw, fill=YETI_FROST_RIM)
    for (u, v, r) in ((1.6, 0.6, 1.4), (3.6, -0.2, 1.9), (5.8, -1.4, 1.5)):
        Ell(x + side * u * k, y + v * k, r * k, r * k * 0.9).draw(draw, fill=YETI_FROST)


def _yeti_shards(draw, x, y, k=1.0):
    """Chips of ice thrown up where its fists land."""
    for (u, v, a, ln) in ((-8.0, -3.0, -130.0, 3.4), (-4.4, -6.4, -105.0, 3.0), (4.6, -6.0, -75.0, 3.2), (8.4, -2.6, -50.0, 3.6)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        px, py = x + u * k, y + v * k
        pts = [(px - sa * 0.9 * k, py + ca * 0.9 * k), (px + ca * ln * k, py + sa * ln * k), (px + sa * 0.9 * k, py - ca * 0.9 * k)]
        mass(draw, Poly(pts), YETI_FROST, sh=None, hi=None, lw=0.7, line_col=YETI_FROST_RIM)


def _yeti_fist(draw, x, y, k=1.0, far=False, claws=True, d=0):
    col = shade(YETI_SKIN, 0.7) if far else YETI_SKIN
    if claws:
        for i in ((-1, 0, 1) if not d else (0, 1, 2)):
            if d:
                rx, ry, tx, ty = d * (2.4 - i * 1.4), 2.0 + i * 0.6, d * (5.0 - i * 2.0), 4.0 + i * 1.0
            else:
                rx, ry, tx, ty = i * 2.4, 2.6, i * 2.9, 5.8
            fang(draw, x + rx * k, y + ry * k, (tx - rx) * k, (ty - ry) * k, 1.0 * k, shade(YETI_HORN, 0.6) if far else YETI_HORN)
    mass(draw, Poly(oval(x, y, 4.9 * k, 4.1 * k)), col, sh=(1.2, 1.2), hi=None if far else (0.8, 0.8), hi_tone=lit(YETI_SKIN, 1.8), lw=1.1)
    if not far:
        for i in (-1, 0, 1):
            stroke(draw, [(x + i * 1.9 * k, y - 0.6 * k), (x + i * 2.0 * k, y + 1.6 * k)], 0.55, ink(YETI_SKIN))


def _yeti_arm(draw, pts, d_out, far=False, cape=None):
    """An arm through `pts` (shoulder to wrist), shaggy along its outer side (`d_out`: which way that is on the page),
    as one mass with the mantle's dark cap over its top."""
    shapes = [Limb(pts, [5.4, 5.6, 5.9, 6.1, 6.0, 5.4][:len(pts)], cap0=True)]
    for i in (2, 3, 4):
        if i < len(pts):
            x, y = pts[i]
            shapes.append(Poly(lock(x + d_out * 4.6, y - 0.4, d_out * 2.2, 3.4, 2.0, 0.4)))
    col = shade(YETI, 1.3) if far else YETI
    mass(draw, shapes, col, sh=(1.9, 1.6), hi=None if far else (1.0, 1.0), hi_tone=lit(YETI, 0.9),
         patches=[(cape, YETI_DK, shade(YETI_DK, 0.8))] if (cape is not None and not far) else ())


def _yeti_face(draw, g, hx, hy, k, roar=0.0, flare=1.0, back=False):
    """The head coming at the camera (or going away): horns out and up from the temples (its left one snapped: the
    camera's right head-on, its left from behind), a shaggy skull, a shelf of pale brow over two cold lights, a dark
    bare face, a jaw with two fangs up out of it (open on a maw when it roars), a pale beard."""
    for s in (-1, 1):
        def at(pts, s=s):
            return [(hx + s * u * k, hy + v * k) for (u, v) in pts]
        broken = (s > 0) != back
        _yeti_horn(draw, at, (5.4, -4.2), (14.6, -5.4), (13.2, -15.0), 3.0, broken=broken)
    skull = [Poly(oval(hx, hy, 9.6 * k, 9.0 * k))]
    for (u, v, du, dv) in ((-4.0, -7.2, -1.6, -3.4), (0.0, -8.2, 0.2, -4.0), (4.0, -7.2, 1.8, -3.2)):
        skull.append(Poly(lock(hx + u * k, hy + v * k, du * k, dv * k, 2.1 * k, 0.4)))
    for s in (-1, 1):
        for (v, du, dv) in ((0.0, 3.6, 2.0), (3.6, 3.0, 3.2)):
            skull.append(Poly(lock(hx + s * 8.6 * k, hy + v * k, s * du * k, dv * k, 2.2 * k, 0.4)))
    if back:
        crest = Poly([(hx - 4.0 * k, hy - 14.0 * k), (hx + 4.0 * k, hy - 14.0 * k), (hx + 4.6 * k, hy - 1.4 * k), (hx + 2.4 * k, hy + 1.0 * k),
                      (hx + 3.0 * k, hy + 4.6 * k), (hx + 1.0 * k, hy + 3.6 * k), (hx, hy + 10.0 * k), (hx - 1.0 * k, hy + 3.6 * k),
                      (hx - 3.0 * k, hy + 4.6 * k), (hx - 2.4 * k, hy + 1.0 * k), (hx - 4.6 * k, hy - 1.4 * k)])
        mass(draw, skull, YETI, sh=(1.9, 1.7), hi=(1.0, 1.0), gloss=(hx - 4.4 * k, hy - 4.4 * k, 2.4 * k, 1.1 * k),
             patches=[(crest, YETI_DK, shade(YETI_DK, 0.8))])
        return
    mass(draw, skull, YETI, sh=(1.9, 1.7), hi=(1.0, 1.0), gloss=(hx - 5.0 * k, hy - 5.0 * k, 2.4 * k, 1.1 * k))
    # the bare face and its jaw
    face = [Poly(oval(hx, hy + 1.6 * k, 6.8 * k, 5.6 * k)), Poly(oval(hx, hy + 4.8 * k + roar * 0.8, 6.0 * k, 3.6 * k + roar * 0.6))]
    mass(draw, face, YETI_SKIN, sh=(1.0, 1.0), hi=(0.6, 0.6), hi_tone=lit(YETI_SKIN, 1.8), lw=1.1)
    my = hy + 5.0 * k
    if roar > 0.3:
        maw = Poly(oval(hx, my + roar * 0.6, 4.4 * k, (1.2 + roar * 1.2) * k))
        maw.draw(draw, fill=YETI_MOUTH)
        Ell(hx, my + (1.0 + roar * 1.3) * k, 2.4 * k, (0.7 + roar * 0.4) * k).draw(draw, fill=YETI_TONGUE)
        for s in (-1, 1):
            fang(draw, hx + s * 2.0 * k, my - (0.4 + roar * 0.4) * k, 0.0, 1.8 * k, 0.7 * k)
    else:
        stroke(draw, [(hx - 4.6 * k, my - 0.4 * k), (hx - 1.6 * k, my + 0.4 * k), (hx + 1.6 * k, my + 0.4 * k), (hx + 4.6 * k, my - 0.4 * k)], 0.9,
               YETI_MOUTH)
    for s in (-1, 1):
        fang(draw, hx + s * 3.6 * k, my + (0.8 + roar * 1.2) * k, s * 0.3 * k, -3.2 * k, 1.0 * k)
    # the beard: pale shag under the jaw
    beard = [Poly(oval(hx, hy + 9.4 * k + roar * 1.2, 5.6 * k, 2.4 * k))]
    for (u, dv) in ((-4.0, 3.6), (-1.4, 4.6), (1.4, 4.6), (4.0, 3.6)):
        beard.append(Poly(lock(hx + u * k, hy + (9.6 + roar * 1.2) * k, u * 0.18 * k, dv * k, 1.9 * k, 0.4)))
    mass(draw, beard, YETI_LT, sh=(1.0, 1.0), hi=None, lw=1.0)
    for s in (-1, 1):
        _yeti_eye(draw, hx + s * 3.2 * k, hy + 0.4 * k, k, flare)
    # the brow: a shaggy pale shelf drawn down to the middle over the eyes
    brow_pts = [(-8.0, -3.6), (-4.0, -5.0), (0.0, -3.4), (4.0, -5.0), (8.0, -3.6), (7.6, -0.8), (4.0, -1.2 - roar * 0.3), (0.0, 0.6),
                (-4.0, -1.2 - roar * 0.3), (-7.6, -0.8)]
    shelf = [Poly([(hx + u * k, hy + v * k) for (u, v) in brow_pts])]
    for s in (-1, 1):
        shelf.append(Poly(lock(hx + s * 7.0 * k, hy - 2.0 * k, s * 2.8 * k, 1.8 * k, 1.5 * k, 0.4)))
    mass(draw, shelf, YETI_LT, sh=(0.8, 0.8), hi=None, lw=1.0)
    if g.idle and g.t == 2:
        for s in (-1, 1):
            _yeti_frost(draw, hx + s * 4.6 * k, my + 1.2 * k, s, k * 0.9)


def _yeti_head_side(draw, g, hx, hy, d, k, roar=0.0, flare=1.0, tilt=0.0):
    """The head in profile about (hx, hy), the face toward `d`: the far horn beyond, a shaggy skull, a bare dark face
    with its jaw thrust out and a fang up from it, a cold light under the pale brow, the pale beard, the near horn up
    from behind the brow (its left: snapped when it goes left)."""
    at = frame_at(hx, hy, d * tilt, d, k)
    _yeti_horn(draw, at, (1.6, -5.6), (-1.6, -13.2), (4.4, -16.4), 2.6, far=True, broken=d > 0)
    skull = [Poly(at(oval(0.0, 0.0, 8.8, 8.4)))]
    for (u, v, du, dv) in ((-3.0, -6.6, -2.6, -3.6), (1.0, -7.6, -0.8, -4.0), (-6.8, 2.0, -3.8, 2.4), (-6.0, 5.4, -2.8, 3.2)):
        skull.append(Poly(at(lock(u, v, du, dv, 2.2, 0.4))))
    (gx, gy), = at([(-3.0, -4.4)])
    mass(draw, skull, YETI, sh=(1.9, 1.7), hi=(1.0, 1.0), gloss=(gx, gy, 2.4, 1.1))
    face = [Poly(at(oval(4.6, 0.6, 5.0, 4.6))), Poly(at(oval(6.4, 3.8 + roar * 0.6, 4.6, 3.4 + roar * 0.4)))]
    mass(draw, face, YETI_SKIN, sh=(1.0, 1.0), hi=(0.6, 0.6), hi_tone=lit(YETI_SKIN, 1.8), lw=1.1)
    if roar > 0.3:
        Poly(at([(10.6, 2.6), (5.0, 3.2), (5.6, 5.0 + roar * 1.6), (10.0, 5.6 + roar * 1.2)])).draw(draw, fill=YETI_MOUTH)
        fang(draw, *at([(9.0, 2.8)])[0], 0.0, 1.6 * k, 0.6 * k)
    else:
        stroke(draw, at([(10.4, 3.6), (7.6, 4.4), (4.6, 3.8)]), 0.9, YETI_MOUTH)
    (fx, fy), = at([(8.6, 5.0 + roar * 1.4)])
    fang(draw, fx, fy, d * 0.4 * k, -3.0 * k, 0.95 * k)
    beard = [Poly(at(oval(3.6, 7.2 + roar, 4.4, 2.4)))] + [Poly(at(lock(u, 7.6 + roar, du, 4.2, 1.9, 0.4))) for (u, du) in ((1.0, -0.6), (4.0, 0.2), (6.6, 1.0))]
    mass(draw, beard, YETI_LT, sh=(1.0, 1.0), hi=None, lw=1.0)
    (ex, ey), = at([(6.0, -0.2)])
    _yeti_eye(draw, ex, ey, k, flare)
    shelf = [Poly(at([(0.4, -4.4), (5.0, -5.6), (9.6, -2.6), (9.2, -0.4), (5.0, -1.4 - roar * 0.3), (0.6, -1.6)])),
             Poly(at(lock(1.0, -2.6, -3.4, 1.6, 1.6, 0.4)))]
    mass(draw, shelf, YETI_LT, sh=(0.8, 0.8), hi=None, lw=1.0)
    _yeti_horn(draw, at, (-1.4, -5.2), (-6.8, -12.6), (1.0, -16.6), 3.0, broken=d < 0)
    if g.idle and g.t == 2:
        (mx, my), = at([(8.4, 5.4)])
        _yeti_frost(draw, mx, my, d, k * 0.5)
    return at


def _yeti_front(draw, g, cx, base, back):
    """Head-on and from behind: as wide as its tile, the shoulders higher than the chin, the arms bowed out and hanging
    to the knees; each stride the weight goes over onto the planted foot. Head-on it is the face, the bib under it and
    the mantle's dark caps on the shoulders; from behind the mantle is the whole upper back, ragged along its hem, and
    a crest up the skull. Ready, both fists go up over its head; at the strike they come down on the ground before it."""
    step = g.step
    sway = g.k(0.0, walk=-step * 0.9)
    sink = g.k(0.0, 0.0, -0.6, ready=-1.4, strike=2.4, walk=(-1.0 if g.passing else 0.6))
    bx = cx + sway
    breath = g.breath
    for s in (-1, 1):
        lift = 2.0 if (g.walking and step * s > 0) else 0.0
        lx = cx + s * 7.6
        mass(draw, [Limb([(lx - s * 0.6 + sway * 0.5, base - 14.0), (lx, base - 3.6 - lift)], [5.4, 4.8], cap=False),
                    Poly(lock(lx + s * 3.6, base - 9.4 - lift, s * 2.0, 3.2, 1.8, 0.4))], YETI_DK, sh=(1.0, 0.0), hi=None, lw=1.2)
        mass(draw, Poly(oval(lx + s * 0.8, base - 2.2 - lift, 5.6, 2.6)), YETI_SKIN, sh=(0.0, 0.8), hi=None, lw=1.1)
        if not back:
            for t in (-1.8, 0.0, 1.8):
                fang(draw, lx + s * 0.8 + t, base - 1.4 - lift, t * 0.1, 1.6, 0.6, YETI_HORN)
    ty = base - 22.4 + sink
    trunk = [Poly(oval(bx, ty, 14.8, 13.4 + breath * 0.6)), Poly(oval(bx - 9.6, ty - 8.6 - breath * 0.4, 9.0, 7.8)),
             Poly(oval(bx + 9.6, ty - 8.6 - breath * 0.4, 9.0, 7.8))]
    for u in (-10.0, -5.0, 0.0, 5.0, 10.0):
        trunk.append(Poly(lock(bx + u, ty + 13.4 * math.sqrt(1.0 - (u / 15.0) ** 2) - 1.6, u * 0.08, 4.6, 2.6, 0.4)))
    for s in (-1, 1):
        trunk.append(Poly(lock(bx + s * 14.4, ty - 14.0, s * 3.0, -2.8, 2.3, 0.4)))
    if back:
        mantle = Poly([(bx - 20.0, base - 46.0), (bx + 20.0, base - 46.0), (bx + 15.0, ty - 2.4), (bx + 11.6, ty + 2.0), (bx + 9.4, ty - 1.0),
                       (bx + 6.2, ty + 5.2), (bx + 3.4, ty + 1.2), (bx, ty + 8.0), (bx - 3.4, ty + 1.2), (bx - 6.2, ty + 5.2), (bx - 9.4, ty - 1.0),
                       (bx - 11.6, ty + 2.0), (bx - 15.0, ty - 2.4)])
        mass(draw, trunk, YETI, sh=(2.4, 2.2), hi=(1.2, 1.2), gloss=(bx - 9.0, ty - 12.0, 3.4, 1.3), patches=[(mantle, YETI_DK, shade(YETI_DK, 0.8))])
    else:
        bib = Poly([(bx - 8.0, ty - 11.0), (bx + 8.0, ty - 11.0), (bx + 7.6, ty - 2.0), (bx + 5.2, ty + 0.6), (bx + 3.8, ty + 4.2), (bx + 1.8, ty + 2.2),
                    (bx, ty + 7.2), (bx - 1.8, ty + 2.2), (bx - 3.8, ty + 4.2), (bx - 5.2, ty + 0.6), (bx - 7.6, ty - 2.0)])
        caps = [Poly(oval(bx + s * 11.4, ty - 11.0, 7.4, 4.6, s * 10.0)) for s in (-1, 1)]
        mass(draw, trunk, YETI, sh=(2.4, 2.2), hi=(1.2, 1.2), gloss=(bx - 9.6, ty - 12.6, 3.4, 1.3),
             patches=[(bib, YETI_LT, shade(YETI_LT, 0.9))] + [(c, YETI_DK, shade(YETI_DK, 0.8)) for c in caps])
    k = YETI_K * g.k(1.0, strike=1.06)
    hy = base - 36.6 + sink + g.k(0.0, -0.4, -1.0, ready=1.4, strike=3.4)
    roar = g.k(0.0, 0.0, 0.5, ready=1.6, strike=1.8)
    flare = g.k(1.0, 1.1, 1.3, ready=1.4, strike=1.3)
    if g.ready:
        # both fists heaved up over the head, the face roaring between the arms
        _yeti_face(draw, g, bx, hy, k, roar, flare, back)
        for s in (-1, 1):
            pts = _bez((bx + s * 12.6, ty - 9.0), (bx + s * 18.6, ty - 24.0), (bx + s * 6.2, base - 51.0), 5)
            _yeti_arm(draw, pts, s, cape=Poly(oval(bx + s * 13.0, ty - 12.0, 7.0, 6.0)))
            _yeti_fist(draw, bx + s * 5.0, base - 51.6, 1.0, claws=False)
        return
    if g.strike:
        # brought down together onto the ground before it, the face hunched over them
        if not back:
            _yeti_face(draw, g, bx, hy, k, roar, flare, back)
        for s in (-1, 1):
            pts = _bez((bx + s * 12.6, ty - 9.0), (bx + s * 17.0, ty + 2.0), (bx + s * 6.0, base - 7.4), 5)
            _yeti_arm(draw, pts, s, cape=Poly(oval(bx + s * 13.0, ty - 12.0, 7.0, 6.0)))
            if not back:
                _yeti_fist(draw, bx + s * 5.4, base - 5.6, 1.08, claws=False)
        if back:
            _yeti_face(draw, g, bx, hy, k, roar, flare, back)
            _yeti_shards(draw, bx, base - 40.0, 1.0)
        else:
            dust(draw, bx, base - 1.6, k=0.8, col=YETI_FROST, rim=YETI_FROST_RIM, spread=1.3)
            _yeti_shards(draw, bx, base - 6.0, 1.1)
        return
    for s in (-1, 1):
        sw = -step * s * (-1.0 if back else 1.0)        # toward the camera: lower on the screen
        drop = 1.0 if sw > 0 else (-1.4 if sw < 0 else 0.0)
        heave = g.k(0.0, 0.4, 1.0)
        kx, ky = bx + s * 17.0, base - 10.4 + drop - heave
        pts = _bez((bx + s * 12.8, ty - 9.0 - heave), (bx + s * 19.6, ty + 2.4 + drop * 0.5), (kx, ky - 2.6), 5)
        _yeti_arm(draw, pts, s, cape=Poly(oval(bx + s * 13.0, ty - 12.0 - heave, 7.0, 6.0)))
        _yeti_fist(draw, kx, ky, claws=not back)
    _yeti_face(draw, g, bx, hy, k, roar, flare, back)


def _yeti_side(draw, g, cx, base, d):
    """Lumbering in profile: a great hump behind the head, the head low and forward of it, the arms hanging before the
    knees and swinging against the legs. Ready, both fists heaved up behind its head; at the strike they come down onto
    the ground before it."""
    step = g.step
    lean = g.k(6.0, 6.0, 3.0, ready=-6.0, strike=14.0, walk=7.0)
    sink = g.k(0.0, 0.0, -0.6, ready=-0.8, strike=2.0, walk=(-1.0 if g.passing else 0.6))
    bx = cx - d * g.k(3.0, ready=1.6, strike=5.4)
    at = frame_at(bx, base - 22.0 + sink, d * lean, d)
    arm_sw, leg_sw = step * 3.4, -step * 3.4

    def leg(near):
        sw = leg_sw if near else -leg_sw
        if g.strike:
            sw = 2.4 if near else -3.0
        off = 0.0 if near else 3.0
        lift = 1.8 if (g.walking and sw < 0) else 0.0
        hipx = bx - d * (3.4 - off)
        fx = hipx + d * sw
        knee = (hipx + d * (sw * 0.5 + 2.0), base - 8.6)
        shag = [Limb([(hipx, base - 15.0), knee, (fx, base - 3.6 - lift)], [6.0, 4.8, 3.8], cap=False),
                Poly(lock(knee[0] - d * 3.8, knee[1] + 0.6, -d * 2.4, 3.4, 1.9, 0.4))]
        mass(draw, shag, YETI_DK if near else shade(YETI_DK, 0.9), sh=(1.0, 0.4), hi=None, lw=1.2)
        mass(draw, Poly(oval(fx + d * 2.0, base - 2.2 - lift, 5.8, 2.6)), YETI_SKIN if near else shade(YETI_SKIN, 0.7), sh=(0.0, 0.7), hi=None, lw=1.1)
        if near:
            for t in (0.0, 1.6):
                fang(draw, fx + d * (6.4 - t * 1.4), base - 2.2 - lift + t * 0.3, d * 1.4, 0.8, 0.55, YETI_HORN)

    def arm(near):
        sw = arm_sw if near else -arm_sw
        off = 0.0 if near else 3.0
        (sx, sy), = at([(1.6 + off * 0.4, -8.0)])
        cape = Poly(at(oval(1.4, -9.4, 6.8, 6.4)))
        if g.ready:
            pts = _bez((sx, sy), (sx - d * (6.0 - off * 0.6), sy - 10.0), (sx - d * (2.4 - off), sy - 19.6), 5)
            fist = (pts[-1][0], pts[-1][1] - 1.4)
        elif g.strike:
            pts = _bez((sx, sy), (sx + d * (12.0 - off * 0.4), sy + 2.0), (sx + d * (15.4 - off), base - 8.6), 5)
            fist = (pts[-1][0] + d * 0.6, base - 5.4)
        else:
            lift = 1.2 if sw < 0 else 0.0
            heave = g.k(0.0, 0.4, 1.0)
            kx, ky = bx + d * (13.6 + off * 0.4 + sw), base - 10.0 - lift - heave
            pts = _bez((sx, sy - heave), (bx + d * (17.0 + off * 0.4 + sw * 0.3), base - 22.0), (kx - d * 0.4, ky - 2.8), 5)
            fist = (kx, ky)
        _yeti_arm(draw, pts, -d, far=not near, cape=cape)
        _yeti_fist(draw, fist[0], fist[1], 1.0, far=not near, claws=not (g.ready or g.strike), d=d)

    leg(False)
    arm(False)
    trunk = [Poly(at(oval(-3.0, -1.0, 11.6, 14.0))), Poly(at(oval(-5.6, -9.0, 9.8, 8.8))), Poly(at(oval(0.0, 5.0, 10.0, 8.4)))]
    for (u, v, du, dv) in ((-14.8, -9.0, -3.4, 2.4), (-14.4, -2.0, -3.4, 3.0), (-12.6, 5.0, -3.2, 3.4)):
        trunk.append(Poly(at(lock(u, v, du, dv, 2.5, 0.4))))
    for (u, v) in ((-9.0, 9.4), (-4.0, 11.6), (1.0, 11.8), (6.0, 10.4)):
        trunk.append(Poly(at(lock(u, v, -0.6, 4.6, 2.5, 0.4))))
    mantle = Poly(at([(-24.0, -24.0), (4.0, -24.0), (2.0, -8.0), (-1.6, -4.4), (-3.4, -7.4), (-5.6, -1.4), (-8.0, -4.6), (-10.0, 1.6), (-12.4, -1.6),
                      (-24.0, 4.0)]))
    belly = Poly(at([(3.0, -1.0), (14.0, -1.0), (14.0, 14.0), (4.6, 14.0), (6.0, 8.4), (3.8, 6.6), (5.0, 3.0)]))
    (gx, gy), = at([(-8.0, -11.0)])
    mass(draw, trunk, YETI, sh=(2.4, 2.2), hi=(1.2, 1.2), gloss=(gx, gy, 3.2, 1.3),
         patches=[(mantle, YETI_DK, shade(YETI_DK, 0.8)), (belly, YETI_LT, shade(YETI_LT, 0.9))])
    leg(True)
    roar = g.k(0.0, 0.0, 0.5, ready=1.6, strike=1.8)
    flare = g.k(1.0, 1.1, 1.3, ready=1.4, strike=1.3)
    tilt = g.k(0.0, 0.0, -6.0, ready=-14.0, strike=12.0, walk=2.0 * step) + lean * 0.5
    (hx, hy), = at([(10.4, -10.4 + g.k(0.0, -0.4, -1.0, ready=0.0, strike=2.0))])
    arm(True)
    _yeti_head_side(draw, g, hx, hy, d, YETI_K * g.k(1.1, strike=1.14), roar, flare, tilt)
    if g.strike:
        dust(draw, bx + d * 14.4, base - 1.6, k=0.66, col=YETI_FROST, rim=YETI_FROST_RIM)
        _yeti_shards(draw, bx + d * 14.4, base - 5.0, 0.9)


def draw_mob_yeti(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _yeti_side(draw, g, cx, base, d)
    else:
        _yeti_front(draw, g, cx, base, back)


# ===================================================================
# WILD BOAR (113) -- the Wildwood's mob: low, long and quick, dark brown under a black crest of
# bristles, a pink snout between two pale tusks
# ===================================================================

# Lower than the Wolf and longer than it is tall, with no neck: a big head carried low before the
# shoulder, which is the highest thing on it but for the crest. Four values: the black crest and
# hooves, the brown coat (darker along the back), the tan jowls and belly, and the two things seen
# first, the pink snout and the white tusks. A chibi of a boar (2026-12-10, `mob_kit`): its head a
# size up on a short barrel, a scowl of black brow over each small red eye, the tusks long enough
# to read at a glance, scruffy tan cheeks, and a crest that stands up as it squares up. It snorts as
# it stands (rooting, then its snout up and steam out of it), gallops, paws the ground with its head
# down, and charges with its head tossed up, the tusks thrown forward.
BOAR = (124, 82, 60)
BOAR_DK = (82, 54, 50)
BOAR_FAR = (70, 48, 50)
BOAR_MANE = (44, 32, 44)
BOAR_LT = (194, 146, 104)
BOAR_SNOUT = (244, 164, 150)
BOAR_NOSTRIL = (120, 52, 62)
BOAR_EAR = (232, 140, 132)
BOAR_TUSK = (255, 250, 232)
BOAR_EYE = (240, 54, 40)
BOAR_EYE_HOT = (255, 226, 150)
BOAR_MOUTH = (120, 34, 48)
BOAR_STEAM = (248, 250, 255)
BOAR_K = 1.18       # the head a size up on the body: a boar is read by its face


def _boar_tusk(draw, at, root, bend, tip, w=1.9, far=False):
    """A tusk from its root in the jaw, curving out and up to its point: thick, ivory, lined in a warm grey.
    `at` lays its points out (a head's frame)."""
    pts = at(_bez(root, bend, tip, 6))
    col = shade(BOAR_TUSK, 1.2) if far else BOAR_TUSK
    cel(draw, Limb(pts, [w, w, w * 0.94, w * 0.8, w * 0.6, w * 0.38, 0.2], cap=False), col, sh=None,
        line_color=(118, 92, 84), lw=0.9)
    if not far:
        stroke(draw, pts[1:4], 0.7, (255, 255, 255))


def _boar_hoof(draw, x, y, d=0, far=False, r=2.6):
    """A black hoof, split at its toe (a notch of the coat's tone); `d` the way it points, 0 head-on."""
    col = shade(BOAR_MANE, 0.5) if far else BOAR_MANE
    mass(draw, Ell(x + d * 0.6, y, r, r * 0.72), col, sh=None, hi=None, lw=0.9)
    if d:
        stroke(draw, [(x + d * (r * 0.9), y - 0.6), (x + d * (r * 0.4), y + r * 0.5)], 0.6, (96, 80, 96))
    else:
        stroke(draw, [(x, y - 0.4), (x, y + r * 0.6)], 0.6, (96, 80, 96))


def _boar_eye(draw, x, y, side, k=1.0, glare=0.0):
    """A small hot eye under a heavy black brow drawn down toward the snout (`side`: which way the snout is
    from it on screen, 0 head-on with the other eye's side given by the sign of `glare`'s caller). Not the
    roster's: a red bead with a white-hot glint."""
    bead(draw, x, y, 1.45 * k, col=BOAR_EYE, ring=(255, 236, 196), glint=BOAR_EYE_HOT)
    Ell(x + side * 0.25 * k, y + 0.15 * k, 0.55 * k, 0.75 * k).draw(draw, fill=(40, 16, 24))
    brow(draw, x - side * 2.9 * k, y - (2.6 + glare * 0.3) * k, x + side * 2.8 * k, y - (1.0 - glare * 0.5) * k, 1.4 * k, 0.5 * k, BOAR_MANE)


def _boar_crest(u0, u1, top, h, lean, n, k=1.0):
    """Points for a crest of bristles along a back: `n` locks from u0 to u1 (each at the back's height
    `top(u)`), `h(i)` tall and swept back by `lean`; one shape list, for one black mass."""
    out = []
    for i in range(n):
        t = i / float(max(1, n - 1))
        u = u0 + (u1 - u0) * t
        hh = h(i, t)
        out.append(lock(u, top(u) + 1.6, -lean * hh, -hh, 1.9 * k, 0.45))
    return out


def _boar_head_side(draw, g, hx, hy, d, tilt, gape, k, perk, snort, bristle=1.0):
    """The head in profile about (hx, hy), the snout toward `d`: a big round skull, a short muzzle to a pink disc,
    the tan cheek with a scruff of locks at the jaw, a scowl over the red eye, a laid-back ear, a tuft of the crest
    on its crown, and the tusk up from the jaw past the snout. `gape` opens the jaw (charging), `perk` lifts the
    ear, `snort` blows steam."""
    at = frame_at(hx, hy, d * tilt, d, k)
    # the crest's front on the crown, the far ear and the far tusk: behind the skull
    tuft = [Poly(at(lock(u, -6.4 - u * 0.12, -2.0 - 0.4 * bristle, -(3.6 + 0.8 * i) * bristle, 1.9, 0.4))) for i, u in enumerate((2.4, -0.6, -3.6))]
    mass(draw, tuft, BOAR_MANE, sh=None, hi=(0.6, 0.6), hi_tone=(96, 84, 108), lw=1.1)
    mass(draw, Poly(at(lock(-3.0, -5.6, -5.4 - perk * 1.6, -4.4 - perk * 2.6, 2.4, 0.3))), BOAR_FAR, sh=None, hi=None, lw=1.0)
    _boar_tusk(draw, at, (5.4, 4.6), (10.0, 5.0), (9.2, -1.4), 1.6, far=True)
    if gape > 0.3:
        # the open mouth, the lower jaw swung down under the snout
        Poly(at([(0.6, 2.8), (9.8, 2.6), (9.6, 4.4 + gape * 1.4), (1.0, 4.8 + gape)])).draw(draw, fill=BOAR_MOUTH)
        jaw = Poly(at([(-3.6, 3.6), (3.0, 4.2 + gape * 0.6), (9.0, 4.2 + gape * 1.6), (8.8, 6.0 + gape * 1.7), (2.0, 7.6 + gape * 0.7),
                       (-3.6, 7.2)]))
        mass(draw, jaw, BOAR_LT, sh=(1.2, 1.2), hi=None, lw=1.1)
    skull = [Poly(at(oval(0.0, 0.0, 8.4, 7.8))),
             Poly(at(spline([(0.6, -6.6), (6.0, -5.0), (9.4, -3.0), (10.8, 0.2), (10.4, 3.6), (7.0, 5.6), (1.0, 7.2), (-3.4, 6.6)],
                            closed=False, n=4)))]
    # a scruff of tan locks at the back of the jaw: the cheek is what widens the face
    for (v, du, dv) in ((1.0, -4.4, 1.0), (3.8, -3.8, 2.8), (6.0, -2.0, 3.6)):
        skull.append(Poly(at(lock(-6.2, v, du, dv, 2.0, 0.3))))
    cheek = Poly(at([(-14.0, 1.0), (-5.0, 0.6), (1.0, 2.2), (6.0, 3.2), (14.0, 2.6), (14.0, 12.0), (-14.0, 12.0)]))
    (gx, gy), = at([(-2.0, -4.6)])
    mass(draw, skull, BOAR, sh=(2.0, 2.0), hi=(1.1, 1.1), gloss=(gx, gy, 3.0, 1.4), patches=[(cheek, BOAR_LT, shade(BOAR_LT, 1.0))])
    # the snout's pink disc, seen edge on, and its nostril
    (sx, sy), = at([(10.8, 0.6)])
    disc = Poly(oval(sx, sy, 2.4 * k, 3.9 * k, d * tilt))
    mass(draw, disc, BOAR_SNOUT, sh=(0.8, 0.9), hi=None, lw=1.0)
    (nx_, ny_), = at([(11.3, 0.2)])
    Ell(nx_, ny_, 0.75 * k, 1.3 * k).draw(draw, fill=BOAR_NOSTRIL)
    # the mouth's line back from the tusk, a frown
    if gape <= 0.3:
        stroke(draw, at([(7.8, 4.4), (4.6, 5.0), (1.8, 4.4)]), 0.9, ink(BOAR_LT))
    (ex, ey), = at([(3.6, -1.8)])
    _boar_eye(draw, ex, ey, d, k * 1.1, glare=max(0.0, gape))
    # the near ear, laid back, pink inside
    ear = Poly(at(lock(-1.4, -6.4, -6.4 - perk * 1.4, -4.6 - perk * 3.0, 2.8, 0.35)))
    mass(draw, ear, BOAR_DK, sh=(0.8, 0.8), hi=None, lw=1.1,
         patches=[(Poly(at(lock(-2.0, -6.6, -4.6 - perk * 1.0, -3.4 - perk * 2.2, 1.3, 0.3))), BOAR_EAR, shade(BOAR_EAR, 0.6))])
    lift = 1.6 if gape > 0.3 else 0.0
    _boar_tusk(draw, at, (6.2, 5.0), (12.0, 6.0 + lift), (11.8, -2.8), 2.3)
    if snort:
        # two puffs of steam blown out of the snout
        for (u, v, r) in ((12.4, 3.4, 1.3), (14.0, 2.2, 1.6)):
            (px, py), = at([(u, v)])
            r *= snort
            Ell(px, py, r + 0.6, r * 0.9 + 0.6).draw(draw, fill=(150, 156, 180))
            Ell(px, py, r, r * 0.9).draw(draw, fill=BOAR_STEAM)
    return at


def _boar_top(u):
    """How high the back is over the body's middle at `u` along it: the shoulder the highest, the rump lower."""
    return -7.0 - 2.6 * math.exp(-((u - 3.0) / 6.0) ** 2) + (0.3 * (-9.0 - u) if u < -9.0 else 0.0)


def _boar_side(draw, g, cx, base, d):
    step = g.step
    # the gallop: stretched out (frame 1), legs under it and up (2), gathered in (3); hunched to charge, then thrown
    stretch = g.k(0.0, ready=-1.4, strike=2.0, walk=1.4 * step)
    crouch = g.k(0.0, 0.3, -0.3, ready=1.8, strike=-0.4, walk=-1.4 if g.passing else (0.0 if step > 0 else 0.4))
    lean = g.k(0.0, 2.0, -3.0, ready=6.0, strike=-7.0, walk=-3.0 * step)
    bristle = g.k(1.0, 1.0, 1.25, ready=1.8, strike=1.35, walk=1.0 + 0.15 * abs(step))
    bx = cx - d * (4.2 - (1.0 if g.strike else 0.0))
    by = base - 13.8 + crouch
    at = frame_at(bx, by, d * lean, d)

    # the tail, a thin flick with a black tuft
    flick = g.k(0.0, 1.0, -1.4, ready=1.8, strike=-1.0, walk=step * 1.4)
    tail = at(_bez((-13.4, -3.6), (-16.8, -6.0 - flick), (-16.4, -10.0 + flick * 0.6), 5))
    (ax, ay), (ex, ey) = tail[-2], tail[-1]
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    mass(draw, [Limb(tail, [1.2, 1.1, 1.0, 0.9, 0.9, 0.8], cap=False), Poly(lock(ex - tx * 0.6, ey - ty * 0.6, tx * 4.2, ty * 4.2, 1.9, 0.3))],
         BOAR_MANE, sh=None, hi=None, lw=0.9)

    def leg(near, front):
        col = BOAR_DK if near else BOAR_FAR
        u0 = (4.6 + stretch * 0.7 if front else -8.4 - stretch * 0.3) + (0.0 if near else 1.8)
        (hx0, hy0), = at([(u0, 3.6)])
        if g.strike:
            if front:
                fx, fy = hx0 + d * (5.0 if near else 3.6), base - (4.6 if near else 3.4)
            else:
                fx, fy = hx0 - d * (6.0 if near else 4.4), base
        elif g.ready:
            if front and near:
                fx, fy = hx0 + d * 3.0, base - 3.8           # a fore hoof raised to paw the ground
            else:
                fx, fy = hx0 + d * (-1.0 if front else -2.6), base
        else:
            sw = (stretch * 2.6 if front else -stretch * 2.4) + (0.9 if near else -0.9) * (1.0 if front else -1.0) * abs(step)
            fx = hx0 + d * sw
            lift = 1.8 if (g.passing and front != near) else 0.0
            fy = base - lift - (0.0 if near else 0.6)
        if front:
            knee = ((hx0 + fx) / 2.0 + d * 0.7, (hy0 + fy) / 2.0)
            cel(draw, Limb([(hx0, hy0), knee, (fx, fy - 2.0)], [3.4, 2.6, 2.3]), col, sh=(0.8, 0.0), lw=1.0)
        else:
            knee = ((hx0 + fx) / 2.0 - d * 1.8, (hy0 + fy) / 2.0 + 0.4)
            cel(draw, Limb([(hx0, hy0), knee, (fx, fy - 2.0)], [4.2, 2.7, 2.3]), col, sh=(0.8, 0.0), lw=1.0)
        _boar_hoof(draw, fx + d * 0.4, fy - 1.4, d, far=not near)

    # the legs under the barrel (it covers their tops): the far pair darker
    leg(False, False)
    leg(False, True)
    leg(True, False)
    leg(True, True)
    # the crest: black bristles along the back, tallest over the shoulder
    crest = _boar_crest(-12.6, 6.6, _boar_top, lambda i, t: (2.0 + 3.6 * math.sin(math.pi * (0.2 + 0.8 * t)) + (0.5 if i % 2 else -0.3)) * bristle,
                        0.55 - 0.15 * stretch, 8)
    mass(draw, [Poly(at(c)) for c in crest], BOAR_MANE, sh=None, hi=(0.7, 0.7), hi_tone=(96, 84, 108), lw=1.1)
    breath = g.breath * 0.5
    body = [Poly(at(oval(-3.0 + stretch * 0.4, 0.0, 10.4 + stretch * 0.4, 8.0 + breath))), Poly(at(oval(3.4 + stretch * 0.7, -1.0, 7.6, 8.8 + breath))),
            Poly(at(oval(-9.6, 0.6, 5.8, 7.2)))]
    saddle = Poly(at([(-20.0, -18.0), (14.0, -18.0), (12.0, -5.0), (5.0, -6.0), (-2.0, -4.8), (-9.0, -3.4), (-20.0, -2.4)]))
    belly = Poly(at([(14.0, 5.2), (5.0, 5.8), (-3.0, 5.4), (-10.0, 4.4), (-10.0, 14.0), (14.0, 14.0)]))
    (gx, gy), = at([(-5.6, -4.8)])
    mass(draw, body, BOAR, sh=(2.0, 2.0), hi=(1.0, 1.2), gloss=(gx, gy, 3.6, 1.4),
         patches=[(saddle, BOAR_DK, shade(BOAR_DK, 0.8)), (belly, BOAR_LT, shade(BOAR_LT, 1.0))])
    # the head: low before the shoulder; rooting, then snorting; down to charge; tossed up as it gores
    hdx = 10.4 + stretch * 1.0
    hdy = g.k(1.8, 3.4, 0.0, ready=3.2, strike=0.6) + (0.5 if g.walking and not g.passing else 0.0)
    tilt = g.k(0.0, 12.0, -10.0, ready=10.0, strike=-18.0, walk=2.0 * step)
    gape = g.k(0.0, ready=0.0, strike=1.6)
    perk = g.k(0.0, 0.0, 1.0, ready=-0.6, strike=-0.4)
    snort = g.k(0.0, 0.0, 1.0)
    (hx, hy), = at([(hdx, hdy)])
    hat = _boar_head_side(draw, g, hx, hy, d, tilt + lean, gape, BOAR_K, perk, snort, bristle)
    if g.strike:
        (sx, sy), = hat([(9.8, -3.0)])
        snap(draw, sx, sy, -40.0 if d > 0 else 220.0, r=2.8, col=(255, 248, 228))
    if g.ready:
        dust(draw, bx + d * 13.0, base - 0.6, k=0.42, col=(226, 210, 170))


def _boar_face(draw, g, hx, hy, k, gape, perk, snort, bristle):
    """The face coming at the camera: a big round head, ears out to the sides, a scruff of tan cheeks, the pink disc
    of the snout in the middle, the tusks up either side of it, two red eyes under a scowl, the crest over the brow."""
    crest = [lock(hx + u * k, hy - 6.6 * k + abs(u) * 0.12, u * 0.18, -(4.8 - abs(u) * 0.35) * bristle * k, 1.9 * k, 0.3)
             for u in (-4.2, -2.1, 0.0, 2.1, 4.2)]
    mass(draw, [Poly(c) for c in crest], BOAR_MANE, sh=None, hi=(0.6, 0.6), hi_tone=(96, 84, 108), lw=1.1)
    for s in (-1, 1):
        ear = Poly(lock(hx + s * 6.0 * k, hy - 5.0 * k, s * (6.4 + perk * 0.6) * k, -(3.2 + perk * 1.6) * k, 2.6 * k, 0.3))
        inner = Poly(lock(hx + s * 6.6 * k, hy - 5.0 * k, s * (4.8 + perk * 0.5) * k, -(2.4 + perk * 1.2) * k, 1.2 * k, 0.3))
        mass(draw, ear, BOAR_DK, sh=(0.8, 0.8), hi=None, lw=1.1, patches=[(inner, BOAR_EAR, shade(BOAR_EAR, 0.6))])
    skull = [Poly(oval(hx, hy, 9.6 * k, 8.4 * k))]
    for s in (-1, 1):
        for (v, du, dv) in ((0.6, 4.2, 0.8), (3.4, 3.6, 2.6), (5.8, 2.2, 3.2)):
            skull.append(Poly(lock(hx + s * 7.8 * k, hy + v * k, s * du * k, dv * k, 1.9 * k, 0.3)))
    cheeks = Poly([(hx - 14.0 * k, hy + 0.4 * k), (hx - 5.0 * k, hy + 1.6 * k), (hx, hy + 0.2 * k), (hx + 5.0 * k, hy + 1.6 * k),
                   (hx + 14.0 * k, hy + 0.4 * k), (hx + 14.0 * k, hy + 14.0 * k), (hx - 14.0 * k, hy + 14.0 * k)])
    mass(draw, skull, BOAR, sh=(1.9, 1.7), hi=(1.0, 1.0), gloss=(hx - 4.2 * k, hy - 4.4 * k, 2.8 * k, 1.3 * k),
         patches=[(cheeks, BOAR_LT, shade(BOAR_LT, 1.0))])
    if gape > 0.3:
        Poly(oval(hx, hy + 7.2 * k + gape * 0.6, 3.6 * k, 1.2 * k + gape * 1.0)).draw(draw, fill=BOAR_MOUTH)
        Ell(hx, hy + 7.8 * k + gape * 1.1, 2.0 * k, 0.6 * k + gape * 0.4).draw(draw, fill=(232, 110, 128))
    else:
        stroke(draw, [(hx - 3.4 * k, hy + 7.4 * k), (hx, hy + 6.8 * k), (hx + 3.4 * k, hy + 7.4 * k)], 0.8, ink(BOAR_LT))
    for s in (-1, 1):
        def at(pts, s=s):
            return [(hx + s * u * k, hy + v * k) for (u, v) in pts]
        _boar_tusk(draw, at, (3.4, 6.4), (9.8, 8.0 + gape * 0.4), (10.4, -1.0), 2.0)
    disc = Poly(oval(hx, hy + 3.6 * k, 4.8 * k, 3.6 * k))
    mass(draw, disc, BOAR_SNOUT, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1, gloss=(hx - 1.8 * k, hy + 2.2 * k, 1.4 * k, 0.6 * k))
    for s in (-1, 1):
        Ell(hx + s * 1.7 * k, hy + 3.9 * k, 0.85 * k, 1.3 * k).draw(draw, fill=BOAR_NOSTRIL)
        _boar_eye(draw, hx + s * 4.6 * k, hy - 2.6 * k, -s, k * 1.05, glare=g.k(0.0, ready=1.0, strike=1.0))
    if snort:
        for s in (-1, 1):
            for (u, v, r) in ((4.6, 7.4, 1.3), (6.6, 9.4, 1.7)):
                r *= snort
                Ell(hx + s * u * k, hy + v * k, r + 0.6, r * 0.9 + 0.6).draw(draw, fill=(150, 156, 180))
                Ell(hx + s * u * k, hy + v * k, r, r * 0.9).draw(draw, fill=BOAR_STEAM)


def _boar_front(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.4, -0.3, ready=1.6, strike=0.6, walk=-1.2 if g.passing else 0.0)
    bristle = g.k(1.0, 1.0, 1.2, ready=1.7, strike=1.4)
    by = base - 13.0 + crouch
    # the haunches beyond, dark, their hooves showing either side
    for s in (-1, 1):
        lift = 1.2 if step * s > 0 else 0.0
        cel(draw, Limb([(cx + s * 9.4, by + 3.0), (cx + s * 10.4, base - 2.0 - lift)], [2.6, 2.2]), BOAR_FAR, sh=None, lw=0.9)
        _boar_hoof(draw, cx + s * 10.4, base - 1.6 - lift, far=True, r=2.2)
    # the shoulders and the crest down the back, over the head's top
    back = [Poly(oval(cx, by - 1.0, 13.0, 8.4 + g.breath * 0.4))]
    mass(draw, back, BOAR_DK, sh=(1.6, 1.6), hi=(0.8, 0.8))
    crest = [lock(cx + u, by - 7.6 + abs(u) * 0.2, u * 0.22, -(5.6 - abs(u) * 0.38) * bristle, 2.0, 0.3) for u in (-8.0, -4.0, 0.0, 4.0, 8.0)]
    mass(draw, [Poly(c) for c in crest], BOAR_MANE, sh=None, hi=(0.6, 0.6), hi_tone=(96, 84, 108), lw=1.1)
    # the fore legs, stocky; one pawing the ground as it squares up; tucked up either side of the head as it charges
    for s in (-1, 1):
        fwd = step * s
        lift = 1.6 if fwd < 0 else 0.0
        fx = cx + s * 6.8
        if g.ready and s > 0:
            lift = 3.2
        if g.strike:
            lift, fx = 4.4, cx + s * 8.4
        fy = base - lift
        cel(draw, Limb([(cx + s * 6.0, by + 4.0), (fx, fy - 2.2)], [3.4, 2.8]), BOAR_DK, sh=(0.7, 0.0), lw=1.0)
        _boar_hoof(draw, fx, fy - 1.6, r=2.8)
    k = g.k(BOAR_K, ready=BOAR_K, strike=BOAR_K * 1.1)
    hx = cx + step * 0.7
    hy = by - 1.4 + g.k(0.0, 1.4, -1.0, ready=2.4, strike=2.2) + (0.5 if g.walking and not g.passing else 0.0)
    _boar_face(draw, g, hx, hy, k, g.k(0.0, ready=0.0, strike=1.6), g.k(0.0, 0.0, 1.0, ready=-0.6, strike=-0.4), g.k(0.0, 0.0, 1.0),
               bristle)
    if g.strike:
        snap(draw, hx - 9.0 * k, hy - 1.6 * k, -120.0, r=2.6, col=(255, 248, 228))
    if g.ready:
        dust(draw, cx + 9.0, base - 0.4, k=0.4, col=(226, 210, 170))


def _boar_back(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.3, -0.3, ready=0.6, strike=-0.4, walk=-1.2 if g.passing else 0.0)
    bristle = g.k(1.0, 1.0, 1.2, ready=1.7, strike=1.4)
    by = base - 13.2 + crouch
    # beyond the back: the ears and the crest's front on the crown, down to root, up to snort; lowered, then tossed up
    hy = by - 8.4 + g.k(0.0, 1.6, -0.8, ready=2.2, strike=-1.6) + (0.4 if g.walking and not g.passing else 0.0)
    hx = cx + step * 0.6
    perk = g.k(0.0, 0.0, 1.0, ready=-0.6, strike=-0.4)
    for s in (-1, 1):
        ear = Poly(lock(hx + s * 4.4, hy + 0.6, s * (6.2 + perk * 0.6), -(3.4 + perk * 1.8), 2.6, 0.3))
        mass(draw, ear, BOAR_DK, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.1)
    mass(draw, Poly(oval(hx, hy + 1.6, 7.2, 5.0)), BOAR, sh=(1.4, 1.4), hi=(0.8, 0.8))
    if g.strike:
        # the tusks tossed up either side of the crown, the blow beyond it
        for s in (-1, 1):
            def at(pts, s=s):
                return [(hx + s * u, hy + v) for (u, v) in pts]
            _boar_tusk(draw, at, (4.2, 0.6), (8.6, 0.0), (8.8, -4.8), 1.7)
        snap(draw, hx + 10.6, hy - 5.8, -70.0, r=2.6, col=(255, 248, 228))
    # the fore legs beyond, dark
    for s in (-1, 1):
        lift = 1.4 if step * s > 0 else 0.0
        cel(draw, Limb([(cx + s * 8.8, by + 3.0), (cx + s * 10.0, base - 2.2 - lift)], [2.7, 2.3]), BOAR_FAR, sh=None, lw=0.9)
        _boar_hoof(draw, cx + s * 10.0, base - 1.6 - lift, far=True, r=2.3)
    # the hind legs, nearest: short and stout under the hams; one kicking back as it paws, both braced in the charge
    for s in (-1, 1):
        lift = 1.6 if step * s < 0 else 0.0
        if g.ready and s < 0:
            lift = 3.0
        if g.strike:
            lift = 0.0
        fx = cx + s * g.k(6.2, ready=7.0, strike=7.4)
        cel(draw, Limb([(cx + s * 5.8, by + 3.0), (fx, base - 2.2 - lift)], [3.8, 3.1]), BOAR_DK, sh=(0.8, 0.0), lw=1.0)
        _boar_hoof(draw, fx, base - 1.6 - lift, r=3.0)
    # the crest: bristles standing along the spine where the back runs away over the shoulders, their roots under the rump
    crest = [lock(cx + u, by - 5.6 + abs(u) * 0.25, u * 0.45, -(9.4 - abs(u) * 0.8) * bristle, 2.2, 0.3) for u in (-4.6, -2.3, 0.0, 2.3, 4.6)]
    mass(draw, [Poly(c) for c in crest], BOAR_MANE, sh=None, hi=(0.6, 0.6), hi_tone=(96, 84, 108), lw=1.1)
    breath = g.breath * 0.4
    rump = [Poly(oval(cx, by, 12.4, 8.8 + breath)), Poly(oval(cx - 6.0, by + 2.8, 6.4, 6.6)), Poly(oval(cx + 6.0, by + 2.8, 6.4, 6.6))]
    saddle = Poly([(cx - 4.0, by - 14.0), (cx + 4.0, by - 14.0), (cx + 2.6, by - 3.6), (cx + 1.0, by - 0.6), (cx - 1.0, by - 0.6), (cx - 2.6, by - 3.6)])
    mass(draw, rump, BOAR, sh=(2.2, 2.0), hi=(1.2, 1.2), gloss=(cx - 6.0, by - 4.4, 3.6, 1.4), patches=[(saddle, BOAR_DK, shade(BOAR_DK, 0.8))])
    # the cleft between the hams, a short line low down (nothing round in the middle of the rump)
    stroke(draw, [(cx, by + 4.4), (cx, by + 8.6)], 0.9, ink(BOAR))
    # a few bristles of the crest lying down the middle of the back
    crest = [lock(cx + s * 0.6, by - 6.4 + i * 2.4, s * 2.4, -2.0 * bristle, 1.5, 0.3) for i in range(2) for s in (-1, 1)]
    mass(draw, [Poly(c) for c in crest], BOAR_MANE, sh=None, hi=None, lw=0.9)
    # the tail, off the top of the rump to one side, swinging, its black tuft at its end
    swing = g.k(0.0, 0.6, 1.2, ready=1.6, strike=-0.6, walk=step * 1.0)
    tail = _bez((cx + 1.0, by - 5.6), (cx + 6.0 + swing * 0.8, by - 8.4 - swing * 0.6), (cx + 7.6 + swing * 1.2, by - 2.4 - swing * 1.4), 5)
    (ax, ay), (ex, ey) = tail[-2], tail[-1]
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    mass(draw, [Limb(tail, [1.2, 1.1, 1.0, 0.9, 0.9, 0.8], cap=False), Poly(lock(ex - tx * 0.6, ey - ty * 0.6, tx * 3.8, ty * 3.8, 1.9, 0.3))],
         BOAR_MANE, sh=None, hi=None, lw=0.9)
    if g.ready:
        dust(draw, cx - 8.0, base - 0.4, k=0.4, col=(226, 210, 170))


def draw_mob_boar(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _boar_side(draw, g, cx, base, d)
    elif back:
        _boar_back(draw, g, cx, base)
    else:
        _boar_front(draw, g, cx, base)


# ===================================================================
# REEF CRAB (115) -- the Archipelago's mob: a wide red shell spotted dark, spiked at its rim, cream
# underneath, angry eyes on stalks, one claw much bigger than the other and crusted with barnacles.
# It walks sideways.
# ===================================================================

# Red where the Scorpion is orange, and wide where it is long. The big claw is its own right one in
# every facing: on the camera's left when it faces the camera (the DOWN row and both sideways rows,
# since a crab going left or right is still facing you), on the camera's right from behind. What
# tells the sideways rows from the DOWN row and from each other: the shell tips up on the side it
# is going, that side's claw is raised and reaching out, the other is drawn in, and both eyes lean
# and look that way. A chibi of a crab (2026-12-10, `mob_kit`): the shell a dome with three spines
# along each side of its rim, the eyes a size up on their stalks under lids drawn down in a scowl, the
# big claw a crusher half the crab's size **with barnacles crusted on it**, a little frowning mouth that
# froths bubbles. It scuttles (the legs in two sets, the shell bobbing over them), clicks its claws and
# froths standing, throws both claws up open to threaten, and brings the crusher down snapping.
CRAB = (232, 80, 56)
CRAB_DK = (160, 40, 52)
CRAB_FAR = (184, 56, 52)
CRAB_LEG = (196, 56, 50)
CRAB_LT = (255, 212, 168)
CRAB_PUPIL = (40, 28, 48)
CRAB_BARNACLE = (236, 226, 204)
CRAB_BUBBLE = (226, 244, 255)
CRAB_K = 1.0        # the shell
CRAB_EYE_K = 1.36   # the eyes two sizes up: a crab is read by its eyes on stalks and its claws
CRAB_BIG = 1.56     # the crusher against the little claw's 0.86


def _crab_claw(draw, x, y, ang, k, flip, gape, big=False, far=False):
    """One claw, its wrist at (x, y), pointing along `ang`: a fat palm running out into a fixed finger with the
    movable finger hinged over it, `gape` (0 shut, 1 wide) opening them; the palm's underside and the fixed finger
    pale; barnacles on the crusher's back."""
    def at(pts):
        return xform(pts, x, y, ang, k, flip)

    col = CRAB_FAR if far else CRAB
    hinge = (7.2, -2.4)
    turn = -gape * 30.0
    dac = _rot(spline([(5.8, -4.0), (9.6, -5.0), (12.8, -3.4), (14.0, -1.0), (12.4, -1.4), (9.6, -2.0), (7.4, -1.6)], n=3), hinge[0], hinge[1], turn)
    mass(draw, Poly(at(dac)), col, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=1.1)
    for u in (9.6, 11.8):
        (rx, ry), (tx, ty) = at(_rot([(u, -1.9 + (u - 9.6) * 0.1), (u + 0.2, -0.9 + (u - 9.6) * 0.1)], hinge[0], hinge[1], turn))
        fang(draw, rx, ry, tx - rx, ty - ry, 0.5 * k, CRAB_LT)
    palm = oval(4.4, 0.0, 5.4, 4.6)
    pollex = spline([(6.6, 3.8), (10.6, 3.2), (13.4, 1.2), (14.0, -0.8), (12.2, 0.0), (9.2, 0.6), (7.0, 0.4)], n=3)
    (gx, gy), = at([(2.6, -2.4)])
    mass(draw, [Poly(at(palm)), Poly(at(pollex))], col, sh=(1.4, 1.4), hi=(0.9, 0.9), lw=1.2, gloss=(gx, gy, 1.8 * k, 0.9 * k),
         patches=[(Poly(at([(7.6, 0.2), (16.0, -1.6), (16.0, 6.0), (7.6, 6.0)])), CRAB_LT)])
    # the teeth on the fixed finger's edge
    for u in (9.4, 11.6):
        (rx, ry), (tx, ty) = at([(u, 0.4 - (u - 9.4) * 0.2), (u + 0.2, -0.6 - (u - 9.4) * 0.2)])
        fang(draw, rx, ry, tx - rx, ty - ry, 0.5 * k, CRAB_LT)
    if big:
        for (u, v, r) in ((2.0, -3.0, 1.3), (4.6, -3.6, 1.05), (3.0, -0.8, 0.9), (6.0, -1.8, 0.75)):
            (bx, by), = at([(u, v)])
            rr = r * k
            Ell(bx, by, rr + 0.45, rr * 0.9 + 0.45).draw(draw, fill=shade(CRAB_BARNACLE, 2.2))
            Ell(bx, by, rr, rr * 0.9).draw(draw, fill=CRAB_BARNACLE)
            Ell(bx + 0.15, by + 0.1, rr * 0.42, rr * 0.36).draw(draw, fill=(120, 96, 92))


def _crab_eye(draw, root, ball, look, side, k=1.0, back=False, up=0.0):
    """An eye on its stalk: `look` is where the pupil sits in the ball, `side` which eye it is on screen, for the
    lid drawn down toward the other one (raised by `up`, wide-eyed to threaten)."""
    mass(draw, Limb([root, ball], [1.9 * k, 1.6 * k]), CRAB_LEG, sh=None, hi=None, lw=1.0)
    bx, by = ball
    r = 3.5 * k
    eye = Ell(bx, by, r, r * 1.04)
    if back:
        mass(draw, eye, CRAB_LEG, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=1.0)
        return
    eye.draw(draw, fill=(252, 252, 255))

    def inside(layer):
        Ell(bx + look[0] * k, by + 0.6 * k + look[1] * k, 1.9 * k, 2.1 * k).draw(layer, fill=CRAB_PUPIL)
        Ell(bx + look[0] * k - 0.7 * k, by + look[1] * k - 0.2 * k, 0.65 * k, 0.65 * k).draw(layer, fill=(255, 255, 255))
        lo, hi_ = (0.6 - up * 2.0) * k, (-2.6 - up * 1.0) * k
        Poly([(bx - side * 4.0 * k, by + lo), (bx + side * 4.0 * k, by + hi_), (bx + side * 4.0 * k, by - 4.4 * k),
              (bx - side * 4.0 * k, by - 4.4 * k)]).draw(layer, fill=CRAB)
        stroke(layer, [(bx - side * 4.0 * k, by + lo), (bx + side * 4.0 * k, by + hi_)], 0.9, CRAB_DK)

    clipped(draw, eye, inside)
    eye.draw(draw, fill=None, outline=ink(CRAB), width=1.1)


def _crab_bubbles(draw, x, y, n, k=1.0):
    """Froth at the mouth: `n` bubbles over (x, y), each a pale disc lined in blue with a glint."""
    for (u, v, r) in ((-1.8, -0.6, 1.3), (1.6, -1.4, 1.0), (-0.2, -2.8, 0.85), (2.8, -3.4, 0.7))[:n]:
        bx, by, rr = x + u * k, y + v * k, r * k
        Ell(bx, by, rr + 0.4, rr + 0.4).draw(draw, fill=(70, 120, 170))
        Ell(bx, by, rr, rr).draw(draw, fill=CRAB_BUBBLE)
        Ell(bx - rr * 0.35, by - rr * 0.35, rr * 0.3, rr * 0.3).draw(draw, fill=(255, 255, 255))


def draw_mob_crab(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    g = Gait(frame)
    step = g.step
    k = CRAB_K
    # the scuttle: the shell bobs over its legs and shifts toward the side it goes (or sways, head-on)
    bob = g.k(0.0, -0.3, -0.6, ready=-2.4, strike=0.6, walk=-1.2 if g.passing else 0.0)
    shift = (d * step * 0.9) if d else step * 0.8
    scx = cx - d * 2.0 + shift
    sy = base - 15.2 + bob
    tilt = -d * 7.0 + (0.0 if d else step * 2.6) + g.k(0.0, ready=0.0, strike=(4.0 if back else -4.0) if not d else -d * 2.0)

    def at(pts):
        """Points of the shell's own frame (its middle at 0, 0) on the page."""
        return xform([(u * k, v * k) for (u, v) in pts], scx, sy, tilt)

    def leg(i, s):
        hip = at([(s * 12.4, 0.4 + i * 1.2)])[0]
        group = 1 if (i + (s > 0)) % 2 else -1          # two sets of three, stepping in turn
        sw = group * step
        lift = 1.8 if (sw > 0 and g.walking) else 0.0
        reach = (1.6 if s == d else -2.0) if d else 0.0
        spread = g.k(0.0, ready=1.4, strike=0.6)
        knee = (scx + s * (17.2 + i * 0.6 + reach * 0.5 + spread), base - 17.4 + i * 3.6 + bob * 0.6 - abs(sw) * 0.8)
        foot = (scx + s * (19.0 - i * 1.4 + reach + spread) + sw * 1.0, base - 7.6 + i * 3.4 - lift)
        col = shade(CRAB_LEG, 0.9) if i == 0 else CRAB_LEG
        mass(draw, Limb([hip, knee, foot], [2.8, 2.4, 0.9]), col, sh=(0.6, 0.6), hi=(0.4, 0.4) if i else None, lw=1.0)

    # which claw is which, and what each is doing
    big_side = 1 if back else -1                      # the crab's own right

    def claw(s, far=False):
        big = s == big_side
        ck = CRAB_BIG if big else 0.86
        click = g.k(0.0, 0.4, 0.0) * (1 if big else -1)
        if g.ready:
            wrist, elbow = at([(s * (11.4 if big else 12.4), -8.8)])[0], at([(s * 17.2, -1.6)])[0]
            ang, gape = -90.0 + s * (-2.0 if big else 12.0), 1.0
        elif g.strike and big:
            # the crusher brought down and across in front, snapping shut
            if back:
                wrist, elbow = at([(s * 11.4, -6.8)])[0], at([(s * 16.8, 0.6)])[0]
                ang, gape = -90.0 + s * 16.0, 0.0
            else:
                wrist, elbow = at([(s * 12.6, -4.4)])[0], at([(s * 17.4, 1.6)])[0]
                ang, gape = 90.0 + s * 52.0, 0.0
        elif g.strike:
            wrist, elbow = at([(s * 14.4, -7.6)])[0], at([(s * 18.0, -0.6)])[0]
            ang, gape = -90.0 + s * 14.0, 0.8
        elif d and s == d:        # going this way: raised and reaching out, open
            wrist, elbow = at([(s * (13.4 if big else 14.6), -6.6 - step * 0.6)])[0], at([(s * 17.6, 1.2)])[0]
            ang, gape = -90.0 + s * (10.0 if big else 38.0), 0.4 + abs(step) * 0.2
        elif d:                   # coming from this way: drawn in before the shell, shut
            wrist, elbow = at([(s * 12.6, 3.4)])[0], at([(s * 16.6, 5.6)])[0]
            ang, gape = -90.0 + s * 10.0, 0.2
        else:
            wrist, elbow = at([(s * (14.2 if big else 15.0), -5.0 - (step * s) * 0.8)])[0], at([(s * 18.0, 1.6)])[0]
            ang, gape = -90.0 + s * (4.0 if big else 20.0), 0.55 + max(0.0, click) - (0.35 if (g.walking and step * s > 0) else 0.0)
        col = CRAB_FAR if far else CRAB_LEG
        shoulder = at([(s * 12.2, 3.0)])[0]
        mass(draw, Limb([shoulder, elbow, wrist], [2.9, 2.7, 2.4]), shade(col, 0.3), sh=(0.6, 0.6), hi=None, lw=1.0)
        _crab_claw(draw, wrist[0], wrist[1], ang, ck, -s, gape, big=big, far=far)
        return big, wrist, ang, ck

    dome = arc_pts(0.0, 1.6, 17.0, 13.4, 180, 360, 24) + arc_pts(0.0, 1.6, 17.0, 6.4, 0, 180, 20)[1:-1]
    shell = [Poly(at(dome))]
    for s in (-1, 1):
        for (a, ln) in ((196.0, 3.8), (212.0, 3.4), (228.0, 2.6)):
            ang = math.radians(a if s < 0 else 540.0 - a)
            ux, uy = 17.0 * math.cos(ang) * 0.98, 1.6 + 13.4 * math.sin(ang) * 0.98
            nx_, ny_ = math.cos(ang), math.sin(ang)
            shell.append(Poly(at(lock(ux - nx_ * 0.8, uy - ny_ * 0.8, nx_ * ln + s * 0.8, ny_ * ln - 0.6, 1.6, 0.2))))
    (gx, gy), = at([(-6.4, -6.6)])
    spots = [(Poly(at(oval(u, v, a, b, r))), CRAB_DK) for (u, v, a, b, r) in ((-8.6, -5.4, 3.0, 2.2, -10), (6.0, -6.8, 3.4, 2.4, 8), (11.6, -1.6, 2.2, 1.6, 20),
                                                                          (-1.4, -9.4, 2.0, 1.4, 0), (-12.4, 0.0, 1.8, 1.3, -20))]

    if back:
        # walking away: the claws and the eyes beyond the shell, the whole spotted back, the legs fanned out under its rim
        big_w = None
        for s in (-1, 1):
            b, w, a, ck = claw(s, far=True)
            if b:
                big_w = (w, a, ck)
        for s in (-1, 1):
            _crab_eye(draw, at([(s * 4.8, -8.4)])[0], at([(s * 5.8, -16.4 + g.k(0.0, ready=-1.0))])[0], (0.0, 0.0), s, CRAB_EYE_K, back=True)
        for i in range(3):
            for s in (-1, 1):
                leg(i, s)
        mass(draw, shell, CRAB, sh=(2.2, 2.0), hi=(1.2, 1.2), gloss=(gx, gy, 4.0, 1.6), patches=spots + [
            (Poly(at([(-20.0, 4.0), (20.0, 4.0), (20.0, 12.0), (-20.0, 12.0)])), shade(CRAB, 0.6))])
        stroke(draw, at([(-10.0, 5.6), (0.0, 6.8), (10.0, 5.6)]), 0.9, shade(CRAB, 1.8))
        if g.strike and big_w:
            (wx, wy), a, ck = big_w
            snap(draw, wx + math.cos(math.radians(a)) * 12.0 * ck, wy + math.sin(math.radians(a)) * 12.0 * ck, a, r=2.8, col=(255, 248, 228))
        if g.ready or g.strike:
            dust(draw, scx + (10.0 if g.strike else -12.0), base - 0.4, k=0.4, col=(236, 226, 186))
        return

    for i in range(3):
        for s in (-1, 1):
            leg(i, s)
    apron = Poly(at([(-19.0, 2.4)] + _bez((-16.4, 2.4), (0.0, 6.4), (16.4, 2.4), 8) + [(19.0, 2.4), (19.0, 13.0), (-19.0, 13.0)]))
    mass(draw, shell, CRAB, sh=(2.2, 2.0), hi=(1.2, 1.2), gloss=(gx, gy, 4.0, 1.6), patches=spots + [(apron, CRAB_LT, shade(CRAB_LT, 1.0))])
    # the mouth: a little frown under the shell's front edge, a mandible either side; froth when it idles
    stroke(draw, at([(-2.8, 7.2), (0.0, 6.2), (2.8, 7.2)]), 1.0, CRAB_DK)
    for s in (-1, 1):
        stroke(draw, at([(s * 1.2, 6.6), (s * 1.6, 8.0)]), 0.8, CRAB_DK)
    froth = int(g.k(0, 2, 4, ready=0, strike=0))
    if froth:
        (mx, my), = at([(0.4, 6.0)])
        _crab_bubbles(draw, mx, my, froth, k)
    # the eyes on their stalks, leaning and looking the way it goes; up and wide to threaten
    up = g.k(0.0, 0.0, 0.3, ready=1.0, strike=0.2)
    look = (d * 1.0, -0.4) if d else ((0.0, 0.6) if not g.acting else (0.0, 0.2))
    if g.idle and g.t == 2:
        look = (0.6, -0.8)
    for s in (-1, 1):
        lean = d * 1.6 + g.k(0.0, ready=s * 1.0)
        _crab_eye(draw, at([(s * 4.6, -8.8)])[0], at([(s * 5.8 + lean, -16.6 - up * 1.4)])[0], look, s, CRAB_EYE_K, up=up)
    # the claws, before the shell
    big_w = None
    order = (-d, d) if d else (-1, 1)
    for s in order:
        b, w, a, ck = claw(s)
        if b:
            big_w = (w, a, ck)
    if g.strike and big_w:
        (wx, wy), a, ck = big_w
        snap(draw, wx + math.cos(math.radians(a)) * 12.4 * ck, wy + math.sin(math.radians(a)) * 12.4 * ck, a, r=2.8, col=(255, 248, 228))
    if g.ready or g.strike:
        dust(draw, scx + (-12.0 if g.strike else 12.0), base - 0.4, k=0.4, col=(236, 226, 186))


MOB_NORTH_DRAW_FUNCTIONS = {
    'mob_yeti': draw_mob_yeti,
    'mob_boar': draw_mob_boar,
    'mob_crab': draw_mob_crab,
}


def main():
    for name, draw_func in MOB_NORTH_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
