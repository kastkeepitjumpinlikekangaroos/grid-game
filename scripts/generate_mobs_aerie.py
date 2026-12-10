#!/usr/bin/env python3
"""The mobs of the Aerie (plans/mmo-zones-4-aerie.md; design/mmo.md, *Mobs*): one for each of its five lands.
It is a zone added since the nine, so all five of its mobs are here, its first (the Cloud Sheep) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character has,
four facings by eight poses, drawn with the same kit and held to the same rules (scripts/SPRITES.md), and is
read at a glance as a creature of its ground and not as a player. The Aerie is peaks above a sea of cloud
under the sky's bright grade: alpine grass in flower, pale gravel and flagstones, brown earth, dark slate,
midnight paving, and white cloud at every edge. Each of the five is made to hold on its own land's ground
there, and lays its poses out itself (`mob_kit`: SPRITES.md, *A mob's own poses*):

- the Cloud Sheep, of the high meadows (the zone's first), quick, in flocks: low and long, a fleece that is
  a small cumulus heaped up over its back, white with a cool blue-grey shadow side and underside and a bold
  slate-blue line so it holds on old snow and by the cloud's edge, a dark face under a topknot, gold eyes
  glowering from under it, small cream curls of horn, a pink alpine flower in its mouth. Not the Tundra's
  Crag Ram (brown and heavy-horned). It bounds, grazes and bleats, lowers its horns and butts;
- the Squall, of the windswept steps, quick: a whirlwind hovering over its shadow, a funnel of slate-blue
  rings with white streaks wound round it, its mouth a cup with the wind going round in it, a howling face,
  wisps for arms ending in claws, grit and a leaf caught in it; on pale rock its blue is the dark thing. Not
  the Wisp (a ball of light). It leans as it goes, cackles, puffs its cheeks, blows a gust and rakes;
- the Roc Hatchling, of the eyries, slow and heavy: it fills the frame, a ball of deep gold down with a cream
  belly and a head as big as its body, a heavy dark hooked beak, enormous feet, its eggshell still on its
  head and round its hips. Not the roster's Griffin, Hawk or Raptor (sleek and grown), nor the Vulture or
  the Goose. It waddles, gapes to be fed, rears with its beak wide and chomps;
- the Thunderling, of the storm fields, quick, and it lets fly from a few cells off: a little thundercloud
  that is all head, a face of fury, a bolt of lightning standing up on its crown, a spark jumping between its
  two stubby fists, hovering in its own drizzle; it lives on dark slate, so it is lighter than its ground,
  lavender-grey with a near-white top, inked dark. Not the Jellyfish. It drifts, flashes inside, charges a
  ball of lightning between its fists and throws a bolt;
- the Orrery, of the star court, slow and heavy: a walking armillary, a sphere of bright blue enamel set
  with gold stars inside two brass rings, a sun with a stern face at its heart, a crescent moon on its
  crown, three brass legs on a geared drum, two worlds on brass arms for fists; it holds on pale flagstones
  and on the midnight paving both. Not the Marble Colossus, the Golem, the Sentinel or the Android. It
  stomps, turns its rings and flares, heaves its ringed world up and smashes it down.

None has the roster's big eye (`ms_eye`): a sheep's gold eye with a bar of a pupil, eyes of pale light in a
wind, a chick's small black bead, slits of yellow light, and a sun's slit eyes.

    python3 scripts/generate_mobs_aerie.py       # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py             # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, RRect, arc_pts, burst, creature_setup as _setup, generate_character, glow, leaf, lit, mix, shade,
    sparkle, stroke, xform, zigzag,
)
from mob_kit import Gait, bead, brow, dust, fang, frame_at, lock, mass, oval, snap, spline, streaks

STILL = (0, 0, 0, 0)


def _turn(pts, cu, cv, deg):
    """Points of a part's own frame turned `deg` degrees about (cu, cv) in it (positive swings its front down): a
    jaw dropped open about its hinge."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cu + (u - cu) * c - (v - cv) * s, cv + (u - cu) * s + (v - cv) * c) for (u, v) in pts]


def _lobes(at, cu, cv, rx, ry, n, r, a0=0.0, a1=360.0, k=1.0):
    """Round lobes along an ellipse's edge in a body's frame (`frame_at`), from the angle `a0` to `a1` (0 forward, 90
    down): `n` of them, `r` across and a little less by turns. Shapes for a mass: a cumulus's edge, a fleece's."""
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        rr = r * k * (1.0 if i % 2 else 0.84)
        out.append(Poly(at(oval(cu + rx * math.cos(a), cv + ry * math.sin(a), rr, rr, n=16))))
    return out


# ===================================================================
# CLOUD SHEEP -- the high meadows' mob and the zone's first: low and long, a fleece that is a small cumulus,
# white with a cool blue-grey shadow side and underside, a dark face under a topknot, small curled horns
# ===================================================================

# Quick, five to a camp, in flocks. A sheep's size is a puff from a screen away, so it is drawn a little
# bigger than a sheep is, and its fleece is a cumulus of big round lobes, white lit on top and a cool
# blue-grey on its shadow side and under it, inked in a deep slate blue: white on the cloud's white and the
# old snow wants a cool shadow and a bold line (SPRITES.md, *What the Aerie's five taught*). Its face and legs
# near black. Not the Tundra's Crag Ram (brown and heavy-horned). A chibi of a sheep (2026-12-10, `mob_kit`):
# its head a size up (`SHEEP_K`), a dark face long to a grey muzzle, **a topknot of fleece falling over its
# brow** so its gold eyes, with a goat's bar of a pupil, glower from under it, ears out flat to the sides,
# small cream curls of horn, and **a pink alpine flower it is chewing** in the corner of its mouth (the
# meadows' own, and the one warm thing on it). It bounds (stretched out, aloft with its legs tucked, landing
# gathered), a puff of cloud shed behind it; idles grazing and then bleating with its head up; for "ready"
# lowers its head with its horns forward, the fleece bristling and a fore hoof scraping; and butts, thrown
# forward, a flash at its brow and puffs of fleece knocked loose.
WOOL = (250, 251, 255)
WOOL_SH = (184, 198, 232)      # its shadow side: a cool blue-grey
WOOL_UNDER = (150, 166, 210)   # under it, deeper
WOOL_INK = (58, 70, 120)       # a bold slate-blue line
WOOL_CURL = (176, 190, 226)
SHEEP_FACE = (56, 52, 70)
SHEEP_FACE_LT = (104, 98, 122)
SHEEP_INK = (22, 20, 32)
SHEEP_MUZZLE = (120, 108, 126)
SHEEP_EAR_IN = (176, 118, 140)
SHEEP_LEG = (62, 58, 76)
SHEEP_HOOF = (28, 26, 36)
SHEEP_HORN = (238, 220, 176)
SHEEP_RIDGE = (172, 142, 100)
SHEEP_EYE = (255, 210, 80)
SHEEP_MOUTH = (150, 46, 74)
BLOOM = (255, 110, 168)
BLOOM_HEART = (255, 226, 80)
BLOOM_STEM = (80, 150, 60)
SHEEP_DUST = (232, 236, 220)
SHEEP_K = 1.34      # the head a size up: a sheep is read by its dark face in its white


def _sheep_horn(draw, at, cu, cv, k=1.0, far=False):
    """A small cream curl of horn about (cu, cv) of a head's frame: from its root up, back, down and round under
    itself, two ridges across it."""
    mid, ws = [], []
    n = 16
    for i in range(n + 1):
        t = i / float(n)
        a = math.radians(-60.0 - 270.0 * t)
        r = 3.0 - 1.6 * t
        mid.append((cu - r * math.cos(a), cv + r * math.sin(a)))
        ws.append((1.55 - 0.8 * t) * k)
    col = shade(SHEEP_HORN, 1.2) if far else SHEEP_HORN
    horn = Limb(at(mid), ws, cap=True)
    mass(draw, horn, col, sh=(0.8, 0.8), tone=shade(SHEEP_HORN, 0.9), hi=None, lw=0.85, line_col=(96, 72, 46))
    for i in (4, 9):
        (x0, y0), (x1, y1) = at([mid[i]])[0], at([mid[i + 1]])[0]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        w = ws[i] * 0.9
        stroke(draw, [(x0 - dy / ln * w, y0 + dx / ln * w), (x0 + dy / ln * w, y0 - dx / ln * w)], 0.5, SHEEP_RIDGE)


def _sheep_eye(draw, x, y, k, toward, glare=0.0, shut=False):
    """A gold eye with a goat's bar of a pupil (no white, no lashes), glowering from under the topknot."""
    if shut:
        stroke(draw, [(x - 1.4 * k, y - 0.1 * k), (x, y + 0.6 * k), (x + 1.4 * k, y - 0.1 * k)], 0.8, SHEEP_INK)
        return
    bead(draw, x, y, 1.45 * k, col=SHEEP_EYE, ring=None, glint=None, squash=0.9)
    Poly(oval(x + toward * 0.15 * k, y + 0.1 * k, 0.95 * k, 0.42 * k)).draw(draw, fill=SHEEP_INK)
    Ell(x - toward * 0.55 * k, y - 0.5 * k, 0.4 * k, 0.4 * k).draw(draw, fill=(255, 255, 240))
    # the lid's line, slanting down toward the nose as it glowers
    stroke(draw, [(x - toward * 1.7 * k, y - (1.0 - glare * 0.1) * k), (x + toward * 1.6 * k, y - (0.4 - glare * 0.5) * k)], 1.0, SHEEP_INK)


def _bloom(draw, x, y, k=1.0, tilt=0.0):
    """The pink alpine flower it chews: five round petals and a gold heart, lined dark so it holds on the face and
    the grass alike."""
    for i in range(5):
        a = math.radians(tilt - 90.0 + i * 72.0)
        px, py = x + math.cos(a) * 1.05 * k, y + math.sin(a) * 1.05 * k
        Ell(px, py, 1.05 * k, 1.05 * k).draw(draw, fill=shade(BLOOM, 2.2))
    for i in range(5):
        a = math.radians(tilt - 90.0 + i * 72.0)
        px, py = x + math.cos(a) * 1.05 * k, y + math.sin(a) * 1.05 * k
        Ell(px, py, 0.78 * k, 0.78 * k).draw(draw, fill=BLOOM)
    Ell(x, y, 0.62 * k, 0.62 * k).draw(draw, fill=BLOOM_HEART)


def _sheep_topknot(at, u, v, k, bristle=1.0, droop=0.0):
    """The topknot: round lobes of fleece on the crown, falling forward over the brow by `droop`."""
    return [Poly(at(oval(u + du, v + dv + droop * t, r * bristle, r * bristle, n=16)))
            for (du, dv, r, t) in ((-3.0, 0.2, 2.5, 0.0), (-0.8, -1.2, 2.9, 0.2), (1.8, -0.8, 2.7, 0.6), (3.8, 0.8, 2.1, 1.0))]


def _sheep_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, chew=0.0, glare=0.0, droop=0.0, bloom=True):
    """The head in profile about (hx, hy), its muzzle toward `d`: a dark face running long to a grey muzzle, an ear
    out flat behind, a curl of horn round its root, a gold eye glowering from under the topknot, the flower in the
    corner of its mouth. `gape` opens the mouth (a bleat), `chew` works the jaw."""
    at = frame_at(hx, hy, d * tilt, d, k)
    # the far ear, beyond the head
    mass(draw, Poly(at(lock(-0.6, -1.4, -4.4, -0.6, 1.2, 0.3))), shade(SHEEP_FACE, 0.5), sh=None, hi=None, lw=0.9, line_col=SHEEP_INK)
    face = Poly(at(spline([(-3.6, -2.8), (0.4, -4.4), (4.4, -3.6), (7.4, -1.0), (8.6, 1.8), (7.8, 4.2 + chew * 0.4), (5.0, 5.2 + chew * 0.6),
                           (1.2, 4.8), (-2.4, 3.2), (-4.0, 0.2)], n=5)))
    muzzle = Poly(at(oval(6.4, 2.2, 2.6, 2.5)))
    cheek = Poly(at(oval(1.0, -2.2, 2.6, 1.2, -10.0)))
    (gx, gy), = at([(2.2, -2.8)])
    mass(draw, face, SHEEP_FACE, sh=(1.2, 1.2), hi=(0.7, 0.7), hi_tone=SHEEP_FACE_LT, line_col=SHEEP_INK, lw=1.1,
         patches=[(muzzle, SHEEP_MUZZLE, shade(SHEEP_MUZZLE, 0.8)), (cheek, SHEEP_FACE_LT, SHEEP_FACE)], gloss=(gx, gy, 1.4, 0.6))
    (nx_, ny_), = at([(8.0, 1.0)])
    Ell(nx_, ny_, 0.55 * k, 0.4 * k).draw(draw, fill=SHEEP_INK)
    if gape > 0.3:
        mass(draw, Poly(at([(8.2, 3.4), (4.4, 3.6), (4.6, 4.6 + gape * 1.6), (7.6, 5.4 + gape * 1.0)])), SHEEP_MOUTH, sh=None, hi=None, lw=0.6,
             line_col=SHEEP_INK)
    else:
        stroke(draw, at([(8.2, 3.6), (6.6, 4.0 + chew * 0.4), (4.6, 3.6)]), 0.75, SHEEP_INK)
    if bloom:
        # the flower, its stem in the corner of the mouth
        stem = at([(4.8, 3.8), (3.8, 5.0 + chew * 0.4), (2.4, 6.2 + chew * 0.6)])
        stroke(draw, stem, 1.4, shade(BLOOM_STEM, 1.6))
        stroke(draw, stem, 0.7, BLOOM_STEM)
        (bx_, by_), = at([(2.0, 6.6 + chew * 0.6)])
        _bloom(draw, bx_, by_, k * 0.95, tilt=d * tilt + chew * 20.0)
    (ex, ey), = at([(3.2, -0.6)])
    _sheep_eye(draw, ex, ey, k * 0.92, d, glare=glare, shut=g.idle and g.t == 2)
    # the near ear out flat behind, pink inside, and the curl of horn round its root
    ear = Poly(at(lock(-1.6, 0.4, -5.0, 1.4, 1.5, 0.35)))
    inner = Poly(at(lock(-2.0, 0.5, -3.4, 1.0, 0.7, 0.2)))
    mass(draw, ear, SHEEP_FACE, sh=None, hi=None, lw=0.9, line_col=SHEEP_INK, patches=[(inner, SHEEP_EAR_IN, SHEEP_EAR_IN)])
    _sheep_horn(draw, at, -2.8, -1.6, k * 0.9)
    # the topknot, over the brow
    mass(draw, _sheep_topknot(at, 0.6, -4.2, k, droop=droop), WOOL, sh=(0.9, 0.9), tone=WOOL_SH, hi=None, line_col=WOOL_INK, lw=1.0)
    return at


def _sheep_puffs(draw, pts):
    """Little puffs of fleece shed or left behind: a round lobe or two each, white over its cool shade, lined."""
    for (x, y, r) in pts:
        mass(draw, [Ell(x, y, r, r * 0.86), Ell(x + r * 0.7, y + r * 0.2, r * 0.7, r * 0.6)], WOOL, sh=(0.6, 0.6), tone=WOOL_SH, hi=None,
             line_col=WOOL_INK, lw=0.8)


# the bound, by frame: stretched out (1), aloft with the legs tucked (2), landing gathered (3); a foot's (x, lift)
# off its hip, fore and hind, and how far up the body is
_SH_FORE = ((0.0, 0.0), (4.2, 0.6), (-1.6, 3.2), (-2.8, 0.0))
_SH_HIND = ((0.0, 0.0), (-4.4, 0.4), (2.0, 3.4), (3.2, 0.0))
_SH_HOP = (0.0, 0.8, 4.4, 0.0)


def _sheep_side(draw, g, cx, base, d):
    """Bounding in profile: the cumulus of its fleece, the dark head carried out before it, thin dark legs under."""
    f = g.frame
    hop = g.k(0.0, 0.0, 0.3, ready=-1.2, strike=0.6, walk=_SH_HOP[f])
    lean = g.k(0.0, 2.0, -4.0, ready=6.0, strike=4.0, walk=(0.0, -3.0, -1.0, 5.0)[f])
    sl = g.k(1.0, ready=0.95, strike=1.07, walk=(1.0, 1.07, 1.0, 0.93)[f])
    bx = cx + d * g.k(-3.4, ready=-4.6, strike=-1.6)
    by = base - 13.6 - hop
    at = frame_at(bx, by, d * lean, d)
    bristle = g.k(1.0, ready=1.16, strike=1.06)
    breath = g.breath * 0.5

    def leg(near, fore):
        col = SHEEP_LEG if near else shade(SHEEP_LEG, 0.6)
        u0 = (7.0 if fore else -8.2) * sl + (0.0 if near else 1.6)
        (x0, y0), = at([(u0, 4.0)])
        if g.walking:
            fx, lift = (_SH_FORE if fore else _SH_HIND)[f]
            if not near:
                fx, lift = fx * 0.7 - 0.6, lift * 0.8
        elif g.ready:
            fx, lift = ((2.6, 0.0) if fore else (-2.4, 0.0))
            if fore and near:
                fx, lift = 1.0, 1.6
        elif g.strike:
            fx, lift = ((3.4, 0.4) if fore else (-4.6, 0.0))
        else:
            fx, lift = 0.0, 0.0
        footx, footy = x0 + d * fx, base - hop * 0.0 - lift - (hop if g.walking and f == 2 else 0.0)
        if g.walking and f == 2:
            footy = by + 9.2 - lift
        knee = ((x0 + footx) / 2.0 + d * (0.8 if fore else -0.9), (y0 + footy) / 2.0)
        mass(draw, Limb([(x0, y0), knee, (footx, footy - 1.4)], [1.5, 1.2, 1.1]), col, sh=None, hi=None, lw=0.8, line_col=SHEEP_INK)
        mass(draw, Poly([(footx - 1.3, footy), (footx - 1.1, footy - 1.8), (footx + 1.2, footy - 1.8), (footx + 1.6, footy)]),
             shade(SHEEP_HOOF, 0.3) if not near else SHEEP_HOOF, sh=None, hi=None, lw=0.6, line_col=SHEEP_INK)

    leg(False, False)
    leg(False, True)
    # the tail, a tuft of fleece off the rump
    wag = g.k(0.0, 0.6, -0.8, ready=1.6, strike=-1.2, walk=g.step * 0.8)
    # the fleece: a cumulus of big round lobes, lit on top, its shadow side and underside a cool blue-grey
    shapes = [Poly(at(oval(0.0, 0.0, 12.0 * sl, 6.8 + breath)))]
    shapes += _lobes(at, -0.4, -0.8, 10.4 * sl, 6.4, 6, 4.0, 195.0, 345.0, k=bristle)
    shapes += _lobes(at, 0.0, 1.0, 10.0 * sl, 5.6, 5, 3.2, 25.0, 155.0)
    shapes += [Poly(at(oval(-12.4 * sl, -0.6, 4.0 * bristle, 4.0 * bristle))), Poly(at(oval(11.6 * sl, 0.2, 3.8, 3.8)))]
    shapes += [Poly(at(oval(u * sl, v - bristle * 0.6, r * bristle, r * bristle))) for (u, v, r) in ((-4.4, -8.6, 4.4), (1.2, -9.6, 4.8))]
    shapes.append(Poly(at(oval(-14.6 * sl, -4.0 + wag, 2.2, 1.9))))
    under = Poly(at([(-18.0, 3.0), (0.0, 4.2), (18.0, 3.0), (18.0, 14.0), (-18.0, 14.0)]))
    (gx, gy), = at([(-2.4, -12.0)])
    mass(draw, shapes, WOOL, sh=(2.4, 2.2), tone=WOOL_SH, hi=None, line_col=WOOL_INK, lw=1.3, gloss=(gx, gy, 3.8, 1.2),
         patches=[(under, WOOL_SH, WOOL_UNDER)])
    for (u, v) in ((-7.4, -3.0), (-1.6, -9.2), (5.4, -3.4), (-2.6, 0.8)):
        (x, y), = at([(u, v)])
        stroke(draw, arc_pts(x, y, 1.7, 1.2, 200.0, 340.0, 6), 0.8, WOOL_CURL)
    leg(True, False)
    leg(True, True)
    # the head, carried out before it: down to graze, up to bleat, low with its horns forward to butt
    tilt = g.k(0.0, 22.0, -26.0, ready=34.0, strike=20.0, walk=(0.0, -4.0, -8.0, 6.0)[f])
    (hx, hy), = at([(13.0 * sl, -4.4 + g.k(0.0, 2.2, -1.8, ready=2.0, strike=1.4))])
    hat = _sheep_head_side(draw, g, hx, hy, d, lean + tilt, SHEEP_K, gape=g.k(0.0, 0.0, 1.0, ready=0.6, strike=0.0),
                           chew=g.k(0.0, 1.0, 0.0), glare=g.k(0.0, ready=1.0, strike=1.0), droop=g.k(0.0, ready=0.8, strike=0.6))
    if g.walking and f == 2:
        (px, py), = at([(-17.0, 2.4)])
        _sheep_puffs(draw, [(px, py, 2.4)])
    if g.ready:
        (fx, _), = at([(7.0 * sl, 4.0)])
        dust(draw, fx + d * 2.6, base - 0.4, k=0.34, col=SHEEP_DUST)
    if g.strike:
        (sx, sy), = hat([(1.6, -5.6)])
        burst(draw, sx + d * 1.6, sy - 0.4, 3.0, (255, 244, 200), points=5, rot=-30.0 if d > 0 else 210.0)
        (px, py), = at([(-6.0, -8.6)])
        _sheep_puffs(draw, [(px - d * 1.0, py - 1.2, 1.6), (px - d * 5.4, py + 0.6, 1.2)])


def _sheep_face(draw, g, hx, hy, k, gape=0.0, chew=0.0, glare=0.0, droop=0.0, tuck=0.0):
    """The face coming at the camera: ears out flat either side, a curl of horn over each, a long dark face to a grey
    muzzle, gold eyes glowering from under the topknot, the flower at the corner of its mouth. `tuck` drops the
    chin (butting): the face shorter, the topknot and the horns coming at us."""
    sq = 1.0 - tuck * 0.2

    def H(u, v):
        return (hx + u * k, hy + v * k * (sq if v > 0 else 1.0))

    for s in (-1, 1):
        ear = Poly([H(s * u, v) for (u, v) in lock(3.4, -0.6, 5.6, 1.4 - tuck * 1.0, 1.5, 0.35)])
        inner = Poly([H(s * u, v) for (u, v) in lock(4.0, -0.4, 3.6, 1.0 - tuck * 0.6, 0.7, 0.2)])
        mass(draw, ear, SHEEP_FACE, sh=None, hi=None, lw=0.9, line_col=SHEEP_INK, patches=[(inner, SHEEP_EAR_IN, SHEEP_EAR_IN)])
    face = Poly([H(u, v) for (u, v) in spline([(-4.4, -4.2), (0.0, -5.4), (4.4, -4.2), (5.0, -0.6), (3.8, 4.4), (2.4, 6.8), (0.0, 7.4),
                                                  (-2.4, 6.8), (-3.8, 4.4), (-5.0, -0.6)], n=5)])
    muzzle = Poly([H(u, v) for (u, v) in oval(0.0, 5.4, 3.0, 2.2)])
    mass(draw, face, SHEEP_FACE, sh=(1.2, 1.2), hi=(0.7, 0.7), hi_tone=SHEEP_FACE_LT, line_col=SHEEP_INK, lw=1.1,
         patches=[(muzzle, SHEEP_MUZZLE, shade(SHEEP_MUZZLE, 0.8))], gloss=H(-2.0, -1.6) + (1.3 * k, 0.6 * k))
    for s in (-1, 1):
        stroke(draw, [H(s * 0.6, 4.8), H(s * 1.6, 4.2)], 0.75, SHEEP_INK)
        _sheep_horn(draw, lambda pts, s=s: [H(s * u, v) for (u, v) in pts], -5.8, -2.6, k * 0.9)
        _sheep_eye(draw, *H(s * 2.6, -0.4), k * 0.9, -s, glare=glare, shut=g.idle and g.t == 2)
    my = 6.6
    if gape > 0.3:
        mass(draw, Poly([H(u, v) for (u, v) in oval(0.0, my, 1.6, 0.6 + gape * 0.7)]), SHEEP_MOUTH, sh=None, hi=None, lw=0.6, line_col=SHEEP_INK)
    else:
        stroke(draw, [H(-1.4, my - 0.2 + chew * 0.3), H(0.0, my + 0.3), H(1.4, my - 0.2 - chew * 0.3)], 0.7, SHEEP_INK)
    # the flower, out of the corner of its mouth
    stem = [H(1.2, my), H(2.8, my + 0.6 + chew * 0.3), H(4.0, my + 1.2 + chew * 0.5)]
    stroke(draw, stem, 1.4, shade(BLOOM_STEM, 1.6))
    stroke(draw, stem, 0.7, BLOOM_STEM)
    _bloom(draw, *H(4.4, my + 1.6 + chew * 0.5), k * 0.95, tilt=chew * 20.0)
    mass(draw, [Poly([H(u, v) for (u, v) in oval(du, dv + droop * t, r, r, n=16)])
                for (du, dv, r, t) in ((-3.2, -4.6, 2.5, 0.3), (-1.0, -5.8, 2.7, 0.6), (1.4, -5.6, 2.7, 1.0), (3.4, -4.4, 2.3, 0.4),
                                       (0.2, -3.8, 2.2, 1.0))], WOOL, sh=(0.9, 0.9), tone=WOOL_SH, hi=None, line_col=WOOL_INK, lw=1.0)


def _sheep_front(draw, g, cx, base, back):
    """Coming at the camera (or going away): the cumulus of its fleece, the head before it (or the ears, horns and
    topknot showing over it), thin dark legs under."""
    f = g.frame
    step = g.step
    hop = g.k(0.0, 0.0, 0.3, ready=-1.0, strike=0.6, walk=_SH_HOP[f] * 0.8)
    sq = g.k(1.0, ready=0.94, strike=1.02, walk=(1.0, 0.95, 1.04, 0.94)[f])
    sway = g.k(0.0, walk=step * 1.4)
    by = base - 13.6 - hop
    bx = cx + sway
    bristle = g.k(1.0, ready=1.16, strike=1.06)
    breath = g.breath * 0.5
    kk = SHEEP_K
    hy = by - 4.2 + g.k(0.0, 2.6, -2.4, ready=2.2, strike=3.4)
    if back:
        # going away it looks back over its shoulder: its dark face in profile past the rump's right, an ear and
        # its curl, the flower
        _sheep_head_side(draw, g, bx + 9.6 - sway * 0.4, by - 7.0 + g.k(0.0, 1.0, -1.4, ready=1.6, strike=2.4), 1, g.k(-6.0, 6.0, -20.0, ready=14.0, strike=20.0),
                         kk, gape=g.k(0.0, 0.0, 1.0, ready=0.6, strike=0.0), chew=g.k(0.0, 1.0, 0.0), glare=g.k(0.0, ready=1.0, strike=1.0),
                         droop=g.k(0.0, ready=0.8, strike=0.6))
    # the legs: the far pair (beyond), then the near
    for (u, near) in ((7.4, False), (4.4, True)) if not back else ((4.4, False), (7.4, True)):
        for s in (-1, 1):
            up = g.walking and (step * s > 0) == near
            lift = (1.6 if up else 0.0) if f != 2 else 3.0
            fx = bx + s * u * (1.0 + (0.08 if g.ready else 0.0))
            fy = base - lift if f != 2 else by + 9.0
            col = SHEEP_LEG if near else shade(SHEEP_LEG, 0.6)
            mass(draw, Limb([(fx, by + 3.0), (fx, fy - 1.4)], [1.5, 1.2]), col, sh=None, hi=None, lw=0.8, line_col=SHEEP_INK)
            mass(draw, Poly([(fx - 1.4, fy), (fx - 1.2, fy - 1.8), (fx + 1.2, fy - 1.8), (fx + 1.4, fy)]), SHEEP_HOOF, sh=None, hi=None,
                 lw=0.6, line_col=SHEEP_INK)
    shapes = [Poly(oval(bx, by, 12.4, (7.4 + breath) * sq))]
    shapes += [Poly(oval(x, y, r, r, n=16)) for (x, y, r) in
               [(bx + 12.0 * math.cos(math.radians(a)), by - 1.0 + 7.0 * math.sin(math.radians(a)) * sq, (3.9 if i % 2 else 3.3) * bristle)
                for i, a in enumerate((190.0, 218.0, 246.0, 270.0, 294.0, 322.0, 350.0))]]
    shapes += [Poly(oval(bx + s * 11.2, by + 2.4, 3.4, 3.2)) for s in (-1, 1)]
    shapes += [Poly(oval(bx + u, by + v * sq - bristle * 0.6, r * bristle, r * bristle)) for (u, v, r) in ((-4.0, -9.4, 4.4), (2.6, -10.2, 4.6))]
    if back:
        wag = g.k(0.0, 0.6, -0.8, ready=1.6, strike=-1.2, walk=step * 0.8)
        shapes.append(Poly(oval(bx + 4.4 + wag, by - 2.4, 2.2, 2.0)))
    under = Poly([(bx - 18.0, by + 3.4), (bx + 18.0, by + 3.4), (bx + 18.0, by + 14.0), (bx - 18.0, by + 14.0)])
    mass(draw, shapes, WOOL, sh=(2.4, 2.2), tone=WOOL_SH, hi=None, line_col=WOOL_INK, lw=1.3, gloss=(bx - 5.0, by - 7.6, 3.8, 1.2),
         patches=[(under, WOOL_SH, WOOL_UNDER)])
    for (u, v) in ((-7.0, -2.0), (6.4, -3.0), (-1.0, -4.6), (8.0, 1.6), (-8.4, 2.4)):
        stroke(draw, arc_pts(bx + u, by + v, 1.7, 1.2, 200.0, 340.0, 6), 0.8, WOOL_CURL)
    if back:
        if g.strike:
            burst(draw, cx - 7.4, hy - 6.0, 3.0, (255, 244, 200), points=5, rot=-70.0)
        return
    k = kk * g.k(1.0, strike=1.08)
    hx = bx + sway * 0.4
    _sheep_face(draw, g, hx, hy + 2.6, k, gape=g.k(0.0, 0.0, 1.0, ready=0.6, strike=0.0), chew=g.k(0.0, 1.0, 0.0),
                glare=g.k(0.0, ready=1.0, strike=1.0), droop=g.k(0.0, ready=0.8, strike=0.6), tuck=g.k(0.0, ready=0.6, strike=1.0))
    if g.ready:
        dust(draw, cx + 8.4, base - 0.4, k=0.34, col=SHEEP_DUST)
    if g.strike:
        burst(draw, hx - 5.4, hy - 4.6 * k, 3.0, (255, 244, 200), points=5, rot=-60.0)
        _sheep_puffs(draw, [(bx + 12.4, by - 7.6, 1.6), (bx - 13.0, by - 5.0, 1.3)])


def draw_mob_cloudsheep(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _sheep_side(draw, g, cx, base, d)
    else:
        _sheep_front(draw, g, cx, base, back)


# ===================================================================
# SQUALL -- the windswept steps' mob: a whirlwind hovering over its shadow, a funnel of slate-blue storm
# in lumpy rings, its mouth a cup with the wind going round in it, white streaks wound round it, a
# howling face on its upper rings, wisps for arms that end in claws, grit and a leaf caught in it
# ===================================================================

# Quick, four to a camp. On the steps' pale gravel, flagstones and earth its storm blue is the dark thing,
# and the white streaks wound round it, the far half of each dimmer than the near (SPRITES.md, *What the
# Aerie's five taught*: a wind is a twist, not a cone), are what turns. Not the Wisp (a ball of light). A
# chibi of a whirlwind (2026-12-10, `mob_kit`): the funnel a stack of rings of storm, lumpy at its edges,
# wide at the top and twisting down to a point, **its mouth a cup seen from above with a white spiral of
# wind going round in it and a white lip**, **a face on its upper rings** (eyes of pale light slanted down
# in a glare under a dark brow, a mouth open to howl with two fangs), and **two wisps for arms that end in
# three hooked claws** (its blow is claws). A round head on the funnel was a teardrop, an onion or, with
# wisps at its corners, a cat or a ram: the funnel and its cup are the whirlwind. It goes leaning the way
# it goes, its streaks and what it has caught going round; idles grinning, then cackling with its eyes
# screwed shut as it whirls faster and flings its grit wide; for "ready" puffs its cheeks full and draws
# its claws back; and strikes leaning in, blowing a gust from its mouth and raking its claws ahead.
SQ = (80, 100, 150)
SQ_DK = (52, 64, 104)
SQ_LT = (140, 164, 216)
SQ_FAR = (66, 82, 128)
SQ_INK = (26, 32, 62)
SQ_STREAK = (244, 248, 255)
SQ_STREAK_RIM = (64, 84, 136)
SQ_EYE = (214, 250, 255)
SQ_EYE_GLOW = (150, 226, 255)
SQ_MOUTH = (24, 28, 58)
SQ_TONGUE = (200, 230, 255)
SQ_GRIT = (122, 100, 78)
SQ_GRIT_INK = (60, 46, 36)
SQ_LEAF = (156, 178, 64)
SQ_DUST = (226, 214, 190)


def _sq_streak(draw, pts, w, far=False):
    """A white streak of wind on a blue rim, so it holds on the cloud's white and the pale flagstones; its far
    half dimmer. `pts` a run of points, or a list of runs."""
    if pts and isinstance(pts[0][0], (tuple, list)):
        for run in pts:
            _sq_streak(draw, run, w, far)
        return
    if len(pts) < 2:
        return
    if far:
        stroke(draw, pts, w + 0.6, SQ_DK)
        stroke(draw, pts, w * 0.7, mix(SQ_STREAK, SQ, 0.45))
        return
    stroke(draw, pts, w + 1.0, SQ_STREAK_RIM)
    stroke(draw, pts, w, SQ_STREAK)


def _sq_band(cx, cy, r, ry, ph, near, span=230.0):
    """The runs of a streak of wind going `span` degrees round (cx, cy) from the angle `ph` (radians), `r` across and
    `ry` deep: the near half's (in front of what it winds round) or the far half's. A list of runs of points."""
    runs, cur = [], []
    n = int(span / 10.0)
    for i in range(n + 1):
        a = ph + math.radians(span * i / float(n))
        z = math.sin(a)
        if (z >= 0.0) == near:
            cur.append((cx + math.cos(a) * r, cy + z * ry))
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return [c for c in runs if len(c) > 1]


def _sq_claws(draw, x, y, ang, k=1.0, spread=1.0):
    """A wisp's three hooked claws, fanned from (x, y) along `ang`: white points lined in the storm's ink."""
    for i in (-1, 0, 1):
        a = math.radians(ang + i * 28.0 * spread)
        ln = (3.4 if i == 0 else 2.8) * k
        tip = (x + math.cos(a) * ln, y + math.sin(a) * ln)
        hook = (tip[0] + math.cos(a + 1.6) * 1.0 * k, tip[1] + math.sin(a + 1.6) * 1.0 * k)
        mass(draw, Limb([(x, y), tip, hook], [0.95 * k, 0.55 * k, 0.2 * k], cap=False), SQ_STREAK, sh=None, hi=None, lw=0.6,
             line_col=SQ_INK)


def _sq_arm(draw, root, mid, tip, k=1.0, far=False):
    """A wisp for an arm: a curl of the storm from the head's side, tapering, a white streak along it."""
    col = SQ_FAR if far else SQ
    pts = spline([root, mid, tip], closed=False, n=5)
    mass(draw, Limb(pts, [2.4 * k, 1.9 * k, 1.5 * k, 1.2 * k, 1.0 * k, 0.9 * k, 0.8 * k, 0.8 * k, 0.8 * k, 0.8 * k, 0.8 * k][:len(pts)], cap=True),
         col, sh=(0.6, 0.6), tone=SQ_DK, hi=None, lw=1.0, line_col=SQ_INK)
    if not far:
        stroke(draw, pts[2:-2], 0.6, mix(SQ_STREAK, SQ, 0.25))


def _sq_eye(draw, x, y, s, k=1.0, glare=1.0, shut=False, small=1.0):
    """An eye of pale light slanted down toward the middle of the face in a glare (`s`: which side of it this is),
    with a halo; screwed shut it is a dark ^."""
    if shut:
        stroke(draw, [(x - 1.7 * k, y + 0.5 * k), (x, y - 0.9 * k), (x + 1.7 * k, y + 0.5 * k)], 1.1, SQ_INK)
        return
    glow(draw, x, y, 3.6 * k * small, SQ_EYE_GLOW, strength=0.75)
    w, h = 1.9 * k * small, 1.35 * k * small
    slope = 0.9 * glare * k * small
    pts = [(x - w, y - h * 0.2 + s * slope), (x - w * 0.3, y - h + s * slope * 0.4), (x + w * 0.5, y - h - s * slope * 0.3),
           (x + w, y - h * 0.3 - s * slope), (x + w * 0.6, y + h * 0.8), (x - w * 0.5, y + h * 0.9)]
    mass(draw, Poly(spline(pts, n=4)), SQ_EYE, sh=None, hi=None, lw=0.7, line_col=SQ_INK)
    Ell(x + s * 0.2 * k, y + 0.2 * k, 0.6 * k * small, 0.6 * k * small).draw(draw, fill=(255, 255, 255))


def _squall(draw, g, cx, base, d, back):
    """A funnel of stacked rings of storm, lumpy, twisting, wide at its top, where its mouth shows as a cup with the
    wind going round in it, and narrowing to a point over its shadow; its face on the funnel's upper rings toward
    whoever it faces (none from behind), its wisps from its sides."""
    f = g.frame
    step = g.step
    s_ = d if d else 1
    hover = g.k(4.4, 4.8, 3.8, ready=3.4, strike=5.0, walk=(4.4, 5.4, 6.8, 4.2)[f])
    lean = g.k(1.4, 0.4, -0.6, ready=-3.6, strike=5.0, walk=4.0 + step * 1.4) * (d if d else 0.0)
    sway = 0.0 if d else g.k(0.0, -0.8, 0.8, ready=0.0, strike=0.0, walk=step * 1.6)
    ph = g.k(0.0, 0.7, 1.6, ready=-0.5, strike=2.2, walk=(0.0, 0.9, 1.8, 2.7)[f])
    whirl = g.k(1.0, 1.0, 1.2, ready=0.92, strike=1.1, walk=1.05)
    tall = g.k(1.0, 1.0, 1.04, ready=0.88, strike=1.04)
    tipx = cx - lean * 0.5 + sway * 0.3 + g.k(0.0, walk=-step * 0.9) * (d if d else 1.0)
    tipy = base - hover
    topx = cx + lean + sway
    H = 25.0 * tall

    def at(t):
        """The funnel's middle at t (0 its point, 1 its top)."""
        return (tipx + (topx - tipx) * t + math.sin(t * 5.0 + ph) * 1.2 * (1.0 - t * 0.5), tipy - H * t)

    def rad(t):
        return (1.4 + 10.6 * t ** 1.25) * whirl ** 0.4

    rings = [0.0, 0.16, 0.32, 0.48, 0.63, 0.77, 0.89, 1.0]
    (hx, hy) = at(0.71)                 # where its face is
    # the far halves of its streaks and the far wisp, behind it all
    for i, t in enumerate(rings[1:-1]):
        (mx, my) = at(t + 0.08)
        _sq_streak(draw, _sq_band(mx, my, rad(t + 0.08) + 2.2 * whirl, rad(t + 0.08) * 0.26 + 0.6, ph + i * 1.3, False), 1.0, far=True)
    reach = g.k(0.0, 0.4, 1.4, ready=-2.6, strike=4.0, walk=step * 0.8)
    rise = g.k(0.0, -0.6, -2.4, ready=-5.0, strike=0.6)
    if d:
        (rx_, ry_) = at(0.5)
        root = (rx_ - d * 2.4, ry_)
        mid = (rx_ - d * (8.0 - reach * 0.4), ry_ + 1.0 + rise * 0.4)
        tip = (rx_ - d * (10.6 - reach), ry_ - 2.4 + rise)
        _sq_arm(draw, root, mid, tip, far=True)
        _sq_claws(draw, tip[0], tip[1], (180.0 if d > 0 else 0.0) - d * 40.0 + (d * 100.0 if g.strike else 0.0), k=0.85)
    # the funnel: rings of storm stacked as one lumpy mass, its sides joined, lit down its left
    shapes = []
    for t in rings:
        (mx, my) = at(t)
        r = rad(t)
        shapes.append(Poly(oval(mx + math.sin(t * 7.0 + ph) * 0.8, my, r, r * 0.32 + 1.0, n=24)))
    left = [(at(t)[0] - rad(t) * 0.8, at(t)[1]) for t in rings]
    right = [(at(t)[0] + rad(t) * 0.8, at(t)[1]) for t in rings[::-1]]
    shapes.append(Poly(left + right))
    puffc = g.k(0.0, ready=1.0)
    if puffc > 0.0 and not back:
        for sd in ((-1, 1) if not d else (d,)):
            shapes.append(Poly(oval(hx + sd * 5.2 + (d * 2.4 if d else 0.0), hy + 3.4, 3.8, 3.2)))
    lit_strip = [(at(t)[0] - rad(t) * 0.7, at(t)[1]) for t in rings] + [(at(t)[0] - rad(t) * 0.2, at(t)[1]) for t in rings[::-1]]
    mass(draw, shapes, SQ, sh=(2.4, 1.0), tone=SQ_DK, hi=(1.0, 1.0), hi_tone=SQ_LT, lw=1.3, line_col=SQ_INK, patches=[(Poly(lit_strip), SQ_LT, SQ)])
    # its mouth at the top: a cup with the wind going round in it
    (tx, ty) = at(1.0)
    rt = rad(1.0)
    cup = Poly(oval(tx, ty - 0.4, rt * 0.8, rt * 0.3 + 0.2, n=24))
    mass(draw, cup, SQ_DK, sh=None, hi=None, lw=0.9, line_col=SQ_INK)
    sp = []
    for i in range(18):
        u = i / 17.0
        aa = -ph * 1.2 + u * 3.4 * math.pi
        r = rt * (0.12 + 0.6 * u)
        sp.append((tx + math.cos(aa) * r, ty - 0.4 + math.sin(aa) * r * 0.36))
    _sq_streak(draw, sp, 0.8)
    # the cup's near lip, white: the wind coming round its rim toward us
    _sq_streak(draw, _sq_band(tx, ty - 0.4, rt * 0.86, rt * 0.3 + 0.5, 0.0, True, span=360.0), 1.1)
    # the near halves of its streaks, over the funnel and out past its sides
    for i, t in enumerate(rings[1:-1]):
        (mx, my) = at(t + 0.08)
        w = 1.4 if i % 2 == 0 else 1.1
        if not back and i in (3, 4, 5):
            continue        # leave its face clear
        _sq_streak(draw, _sq_band(mx, my, rad(t + 0.08) + 2.2 * whirl, rad(t + 0.08) * 0.26 + 0.6, ph + i * 1.3, True), w)
    # what it has caught going round: grit, and a leaf
    fling = g.k(1.0, 1.0, 1.4, ready=0.9, strike=1.3)
    for i in range(3):
        aa = ph * 1.3 + i * 2.1
        t = 0.2 + i * 0.22
        (mx, my) = at(t)
        x, y = mx + math.cos(aa) * (rad(t) + 3.6) * fling, my + math.sin(aa) * 1.6
        Ell(x, y, 1.05, 0.9).draw(draw, fill=SQ_GRIT_INK)
        Ell(x - 0.15, y - 0.15, 0.75, 0.6).draw(draw, fill=SQ_GRIT)
    aa = ph * 0.9 + 2.0
    (mx, my) = at(0.46)
    leaf(draw, mx + math.cos(aa) * (rad(0.46) + 4.6) * fling, my + math.sin(aa) * 2.0, math.degrees(aa) + 40.0, 4.0, 2.2, SQ_LEAF, vein=True)
    if not back:
        # the face: eyes of pale light in a glare, a mouth open to howl
        fx = hx + (d * 3.4 if d else 0.0)
        ey = hy - 1.6
        glare = g.k(1.0, 0.8, 0.0, ready=1.4, strike=1.6)
        shut = g.idle and g.t == 2
        if d:
            _sq_eye(draw, fx + d * 4.2, ey + 0.2, -d, 1.2, glare, shut, small=0.78)
            _sq_eye(draw, fx - d * 1.4, ey, d, 1.2, glare, shut)
            brow(draw, fx - d * 4.0, ey - 3.0, fx + d * 0.8, ey - 1.6 + glare * 0.4, 1.0, 0.4, SQ_INK)
        else:
            for sd in (-1, 1):
                _sq_eye(draw, fx + sd * 4.0, ey, -sd, 1.3, glare, shut)
                brow(draw, fx + sd * 6.6, ey - 3.0, fx + sd * 1.4, ey - 1.6 + glare * 0.5, 1.0, 0.4, SQ_INK)
        gape = g.k(0.6, 0.5, 1.0, ready=0.0, strike=1.0, walk=0.6)
        my = hy + 3.0
        mx = fx + (d * 1.6 if d else 0.0)
        if gape > 0.1:
            mw, mh = (2.6 if not d else 2.0) * (1.0 + gape * 0.2), 0.8 + gape * 1.6
            if shut:
                mw *= 1.4
            mouth = Poly(spline([(mx - mw, my - mh * 0.3), (mx, my - mh * 0.5), (mx + mw, my - mh * 0.3), (mx + mw * 0.6, my + mh * 0.7),
                                 (mx, my + mh), (mx - mw * 0.6, my + mh * 0.7)], n=4))
            mass(draw, mouth, SQ_MOUTH, sh=None, hi=None, lw=0.7, line_col=SQ_INK,
                 patches=[(Poly(oval(mx, my + mh * 0.5, mw * 0.5, mh * 0.35)), SQ_TONGUE, SQ_TONGUE)])
            fang(draw, mx - mw * 0.45, my - mh * 0.35, 0.2, 0.9, w=0.45, col=SQ_STREAK)
            fang(draw, mx + mw * 0.45, my - mh * 0.35, -0.2, 0.9, w=0.45, col=SQ_STREAK)
        else:
            stroke(draw, [(mx - 1.8, my + 0.4), (mx, my - 0.2), (mx + 1.8, my + 0.4)], 0.9, SQ_INK)
    # the near wisp (both head-on), from the funnel's side, curling out with its claws
    (rx_, ry_) = at(0.5)
    for sd in ((s_,) if d else (-1, 1)):
        if d:
            root = (rx_ + d * 1.6, ry_ + 0.6)
            mid = (rx_ + d * (7.4 + reach * 0.5), ry_ + 2.4 + rise * 0.3)
            tip = (rx_ + d * (10.6 + reach), ry_ - 0.6 + rise)
            ang = (0.0 if d > 0 else 180.0) - d * (40.0 if not g.strike else -20.0)
        else:
            root = (rx_ + sd * 4.8, ry_)
            mid = (rx_ + sd * (10.0 + reach * 0.3), ry_ + 2.0 + rise * 0.3)
            tip = (rx_ + sd * (12.8 + reach * 0.3), ry_ - 1.4 + rise)
            ang = (0.0 if sd > 0 else 180.0) - sd * (50.0 if not g.strike else -40.0)
        _sq_arm(draw, root, mid, tip)
        _sq_claws(draw, tip[0], tip[1], ang, k=1.0, spread=g.k(1.0, ready=1.3, strike=1.2))
    if g.strike:
        if d:
            # the gust from its mouth and the claws' rake ahead
            streaks(draw, hx + d * 13.0, hy + 3.0, 0.0 if d > 0 else 180.0, length=4.6, n=3, gap=1.9, col=SQ_STREAK, rim=SQ_STREAK_RIM, w=0.9)
            for i in range(3):
                x0, y0 = rx_ + d * (14.0 + i * 0.9), ry_ - 1.4 + i * 2.2
                _sq_streak(draw, [(x0, y0), (x0 + d * 2.0, y0 + 2.6)], 0.8)
        elif not back:
            for i in range(3):
                x0, y0 = cx - 3.6 + i * 2.8, tipy - 1.0 + i * 0.4
                _sq_streak(draw, [(x0, y0 - 2.4), (x0 + 1.4, y0 + 1.0)], 0.8)
        else:
            snap(draw, cx + 9.0, hy - 10.0, -60.0, r=2.6, col=SQ_STREAK, rim=SQ_STREAK_RIM)
    if g.ready and d:
        dust(draw, tipx, base - 0.4, k=0.32, col=SQ_DUST)


def draw_mob_squall(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    _squall(draw, Gait(frame), cx, base, d, back)


# ===================================================================
# ROC HATCHLING -- the eyries' mob: it fills the frame, a ball of gold down with a cream belly, a big head
# with a heavy dark hooked beak, enormous feet, the eggshell it hatched from still on its head and round
# its bottom
# ===================================================================

# Slow and heavy, three to a camp: a chick the size of a house, round as a chick is, which is what tells it
# from every grown bird in the roster (the Griffin, the Hawk, the Raptor: sleek and grown; nor the Vulture
# or the Goose). Down a deep gold, warmer and brighter than the eyries' brown earth, its belly cream, lined
# in a dark brown; the beak near black and the eggshell white, which read from a screen away. A chibi of a
# chick (2026-12-10, `mob_kit`): **its head as big as its body**, a tuft of down standing up through **a cap
# of its eggshell**, small fierce black eyes under brows of down drawn down in a scowl, a heavy hooked beak
# on a hinge (pink inside), stubby wings of down, enormous scaly feet with dark talons, and **the bottom half
# of its egg still round its hips** like a pair of shorts. It waddles, rocking foot to foot with its wings
# out; idles peeping, then gaping up to be fed with its wings flapping and down flying; for "ready" rears
# back with its beak wide and its wings flung up; and chomps, pitched forward, the beak slammed shut on a
# snap. Head-on its head is turned three-quarters (a beak down the middle of a round face is an owl); from
# behind it looks back over its shoulder, its beak past its head's edge.
ROC = (246, 188, 62)
ROC_DK = (204, 128, 40)
ROC_LT = (255, 228, 134)
ROC_FAR = (222, 160, 52)
ROC_INK = (94, 52, 20)
ROC_BELLY = (255, 242, 200)
ROC_BELLY_DK = (238, 204, 140)
ROC_BEAK = (60, 54, 62)
ROC_BEAK_LT = (126, 118, 132)
ROC_BEAK_INK = (20, 16, 24)
ROC_MOUTH = (226, 92, 110)
ROC_TONGUE = (255, 150, 160)
ROC_FOOT = (240, 150, 50)
ROC_FOOT_DK = (196, 104, 30)
ROC_CLAW = (48, 40, 46)
ROC_EYE = (24, 16, 18)
SHELL = (252, 250, 242)
SHELL_SH = (206, 210, 226)
SHELL_INK = (96, 98, 124)
ROC_DUST = (230, 208, 170)


def _roc_down(at, cu, cv, rx, ry, n, r, a0=0.0, a1=360.0):
    """Tufts of down round an oval's edge in a frame (`at`), a lobe each from the angle `a0` to `a1` (0 forward, 90
    down): what makes a chick's outline a chick's."""
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        rr = r * (1.0 if i % 2 else 0.82)
        out.append(Poly(at(oval(cu + rx * math.cos(a), cv + ry * math.sin(a), rr, rr * 0.9, n=14))))
    return out


def _roc_foot(draw, x, y, d=0, lift=0.0, far=False, splay=1.0):
    """An enormous foot standing on (x, y): a thick scaly shank to the ground, three great toes splayed on it (two
    out to the sides head-on, forward in profile) and a dark talon on each."""
    y -= lift
    col = mix(ROC_FOOT, ROC_FOOT_DK, 0.5) if far else ROC_FOOT
    shank = Limb([(x, y - 9.0), (x, y - 2.0)], [3.0, 2.6], cap=True)
    if d:
        toes = [(-d * 3.6, 0.0), (d * 6.4, 0.0), (d * 3.2, 0.4)]
    else:
        toes = [(-6.0 * splay, 0.0), (0.0, 0.6), (6.0 * splay, 0.0)]
    shapes = [shank] + [Limb([(x, y - 1.6), (x + dx * 0.6, y + dy * 0.5 - 0.6), (x + dx, y + dy - 0.4)], [2.0, 1.6, 1.3], cap=True)
                        for (dx, dy) in toes]
    mass(draw, shapes, col, sh=(0.8, 0.6), tone=ROC_FOOT_DK, hi=None, lw=1.0, line_col=ROC_INK)
    for i in range(3):
        stroke(draw, [(x - 2.2, y - 7.4 + i * 1.9), (x + 2.2, y - 7.8 + i * 1.9)], 0.55, ROC_FOOT_DK)
    for (dx, dy) in toes:
        tx, ty = x + dx * 1.14, y + dy - 0.4
        sg = (1 if dx > 0 else -1) if abs(dx) > 0.5 else 0
        if sg:
            Poly([(tx - sg * 1.0, ty - 1.2), (tx + sg * 2.0, ty + 0.1), (tx - sg * 0.6, ty + 0.8)]).draw(draw, fill=ROC_CLAW)
        else:
            Poly([(tx - 1.0, ty - 0.8), (tx + 1.0, ty - 0.8), (tx, ty + 1.0)]).draw(draw, fill=ROC_CLAW)


def _roc_shell_cap(draw, x, y, w, tilt=0.0):
    """The bit of eggshell still on its head: a jagged white cap, its broken edge down, shaded cool."""
    pts = [(-w, 0.6), (-w * 0.92, -2.6), (-w * 0.55, -4.2), (0.0, -4.8), (w * 0.55, -4.2), (w * 0.92, -2.6), (w, 0.6), (w * 0.7, -0.6),
           (w * 0.42, 1.2), (w * 0.1, -0.4), (-w * 0.22, 1.4), (-w * 0.52, -0.2), (-w * 0.8, 1.4)]
    pts = xform(pts, x, y, tilt)
    mass(draw, Poly(pts), SHELL, sh=(1.0, 0.8), tone=SHELL_SH, hi=None, lw=1.0, line_col=SHELL_INK,
         patches=[(Ell(*xform([(w * 0.2, -2.6)], x, y, tilt)[0], 0.9, 0.7), (255, 255, 255))])


def _roc_shell_shorts(draw, at, cu, cv, rx, ry, top):
    """The bottom half of its egg round its hips: the lower part of an oval below a jagged broken edge at `top`."""
    n = 14
    zig = []
    for i in range(n + 1):
        u = -rx + 2.0 * rx * i / n
        zig.append((cu + u, top + (-1.6 if i % 2 else 1.0)))
    arc = [(cu + rx * math.cos(math.radians(a)), cv + ry * math.sin(math.radians(a))) for a in range(0, 181, 12)]
    arc = [p for p in arc if p[1] > top - 0.5]
    mass(draw, Poly(at(zig + arc)), SHELL, sh=(2.0, 1.4), tone=SHELL_SH, hi=None, lw=1.1, line_col=SHELL_INK,
         patches=[(Poly(at(oval(cu - rx * 0.45, top + 2.6, rx * 0.22, 0.9))), (255, 255, 255))])


def _roc_crest(at, u, v, k=1.0, raise_=0.0):
    """The tuft of down standing up on its crown, three locks."""
    return [Poly(at(lock(u + du, v, dx + raise_ * du * 0.3, -3.4 - raise_ - abs(du) * 0.1, 1.2 * k, 0.4)))
            for (du, dx) in ((-1.8, -1.6), (0.0, 0.6), (1.8, 2.2))]


def _roc_eye(draw, x, y, k, toward, glare=1.0, shut=False, r=1.85):
    """A small fierce black eye (no white: no roster eye) under a brow of down drawn down hard toward the beak."""
    if shut:
        stroke(draw, [(x - 1.6 * k, y + 0.2), (x, y - 0.8 * k), (x + 1.6 * k, y + 0.2)], 0.9, ROC_EYE)
    else:
        bead(draw, x, y, r * k, col=ROC_EYE, glint=(255, 250, 230))
    bx0, by0 = x - toward * 2.6 * k, y - (2.8 + glare * 0.2) * k
    bx1, by1 = x + toward * 2.0 * k, y - (1.4 - glare * 0.7) * k
    mass(draw, Poly(lock(bx0, by0, bx1 - bx0, by1 - by0, 1.0 * k, 0.2)), ROC_DK, sh=None, hi=None, lw=0.7, line_col=ROC_INK)


def _roc_beak_side(draw, hat, gape=0.0):
    """The beak in profile in the head's frame: the upper mandible deep at its root and hooked hard down at its
    tip, the lower on a hinge (`gape` 0 shut to 1 wide), pink inside."""
    upper = spline([(4.6, -4.4), (9.6, -4.6), (14.2, -2.6), (16.6, 0.6), (16.2, 3.8), (14.6, 4.4), (14.6, 2.0), (12.4, 0.8), (6.2, 1.0),
                    (4.0, 0.4)], n=4)
    lower = _turn([(5.0, 0.6), (12.6, 1.0), (13.8, 2.0), (12.0, 3.8), (6.6, 3.6), (4.8, 2.6)], 5.0, 0.8, gape * 34.0)
    if gape > 0.15:
        inside = _turn([(5.2, 0.8), (13.0, 1.4), (12.0, 2.6), (6.0, 2.6)], 5.0, 0.8, gape * 17.0)
        mass(draw, Poly(hat(inside + [(14.0, 1.6), (13.0, 0.8)])), ROC_MOUTH, sh=None, hi=None, lw=0.8, line_col=ROC_BEAK_INK,
             patches=[(Poly(hat(_turn(oval(8.4, 1.8, 3.0, 1.0), 5.0, 0.8, gape * 20.0))), ROC_TONGUE)])
    mass(draw, Poly(hat(lower)), shade(ROC_BEAK, 0.4), sh=None, hi=None, lw=0.9, line_col=ROC_BEAK_INK)
    mass(draw, Poly(hat(upper)), ROC_BEAK, sh=(1.0, 1.0), hi=(0.6, 0.6), hi_tone=ROC_BEAK_LT, lw=1.0, line_col=ROC_BEAK_INK)
    (nx_, ny_), = hat([(8.0, -2.4)])
    Ell(nx_, ny_, 0.7, 0.45).draw(draw, fill=ROC_BEAK_INK)


def _roc_wing(draw, root, s, flap=0.0, k=1.0, far=False):
    """A stub of a wing, downy: a fat lobe hanging from the shoulder at `root` down the body's side `s` (-1 to the
    left, 1 to the right), three round tufts along its trailing edge; `flap` swings it out (1 straight out) and up
    (1.6 flung up)."""
    x, y = root
    a = math.radians(80.0 - flap * 70.0)
    ca, sa = math.cos(a), math.sin(a)
    L = 9.6 * k

    def W(u, v):
        return (x + s * (u * ca - v * sa), y + (u * sa + v * ca))

    pts = [W(0.0, -3.0), W(L * 0.5, -3.6), W(L, -1.6), W(L * 1.08, 0.6), W(L * 0.8, 2.2), W(L * 0.4, 2.8), W(0.0, 2.6)]
    tufts = [Poly(oval(*W(L * t, 2.2), 1.8 * k, 1.6 * k)) for t in (0.45, 0.75, 1.0)]
    col = ROC_FAR if far else ROC
    mass(draw, [Poly(spline(pts, n=4))] + tufts, col, sh=(1.0, 1.0), tone=ROC_DK, hi=None if far else (0.7, 0.7), hi_tone=ROC_LT, lw=1.0,
         line_col=ROC_INK)


def _roc_puffs(draw, pts):
    for (x, y, r) in pts:
        mass(draw, [Ell(x, y, r, r * 0.86), Ell(x + r * 0.6, y - r * 0.3, r * 0.6, r * 0.5)], ROC_LT, sh=(0.5, 0.5), tone=ROC, hi=None,
             lw=0.7, line_col=ROC_INK)


def _roc_side(draw, g, cx, base, d):
    """Waddling in profile: a ball of down on enormous feet, the big head with its beak out before it."""
    f = g.frame
    step = g.step
    lean = g.k(0.0, -2.0, -12.0, ready=-14.0, strike=12.0, walk=step * 4.0 - (2.0 if g.passing else 0.0))
    hop = g.k(0.0, 0.0, 0.8, ready=0.0, strike=0.0, walk=(0.0, 0.0, 1.6, 0.0)[f])
    px = cx + d * g.k(-3.0, ready=-4.6, strike=-4.4)
    py = base - 6.0 - hop
    at = frame_at(px, py, d * lean, d)
    breath = g.breath * 0.6
    lift_near = 2.6 if (g.walking and f == 1) else 0.0
    lift_far = 2.6 if (g.walking and f == 3) else 0.0
    fsw = g.k(0.0, ready=-1.0, strike=2.2, walk=step * 2.4)
    _roc_foot(draw, px - d * (4.2 + fsw * 0.6), base, d, lift_far, far=True)
    flap = g.k(0.0, 0.4, 1.0, ready=1.7, strike=0.6, walk=0.5 + step * 0.2)
    (sx, sy), = at([(-2.6, -17.6)])
    _roc_wing(draw, (sx, sy), -d, flap * 0.9, k=0.9, far=True)
    # the body: a ball of down scalloped round its edge, its belly cream, a tuft of tail behind
    shapes = [Poly(at(oval(0.0, -12.0, 13.4, 12.0 + breath)))]
    shapes += _roc_down(at, 0.0, -12.0, 12.8, 11.4 + breath, 11, 2.8, 120.0, 400.0)
    shapes.append(Poly(at(lock(-11.6, -15.0, -4.6, -3.4 + g.k(0.0, ready=-1.4, strike=1.0), 2.2, 0.4))))
    belly = Poly(at(oval(5.2, -9.6, 8.4, 8.6)))
    (gx, gy), = at([(-4.0, -20.0)])
    mass(draw, shapes, ROC, sh=(2.4, 2.4), tone=ROC_DK, hi=(1.2, 1.2), hi_tone=ROC_LT, lw=1.3, line_col=ROC_INK, gloss=(gx, gy, 3.6, 1.2),
         patches=[(belly, ROC_BELLY, ROC_BELLY_DK)])
    _roc_shell_shorts(draw, at, 0.6, -6.4, 14.2, 7.6, -6.8)
    _roc_foot(draw, px + d * (3.0 + fsw), base, d, lift_near)
    # the near wing
    (sx, sy), = at([(-1.0, -17.6)])
    _roc_wing(draw, (sx, sy), -d, 0.3 + flap * 0.9, k=1.1)
    # the head, nearly as big as the body, its beak out before it
    tilt = g.k(0.0, -8.0, -34.0, ready=-8.0, strike=26.0, walk=step * -3.0)
    (hx, hy), = at([(4.4 + g.k(0.0, ready=-3.6, strike=2.6), -27.4 + g.k(0.0, -0.6, -0.4, ready=-0.4, strike=3.4))])
    hat = frame_at(hx, hy, d * (lean + tilt), d)
    gape = g.k(0.0, 0.4, 1.0, ready=1.0, strike=0.0, walk=0.0)
    raise_ = g.k(0.0, 0.4, 1.4, ready=1.8, strike=0.6)
    head = [Poly(hat(oval(0.0, 0.0, 10.6, 9.6)))] + _roc_down(hat, 0.0, 0.0, 10.2, 9.2, 9, 2.0, 120.0, 300.0)
    mass(draw, _roc_crest(hat, -1.6, -8.4, raise_=raise_), ROC, sh=None, hi=None, lw=1.0, line_col=ROC_INK)
    (gx, gy), = hat([(-3.0, -5.0)])
    mass(draw, head, ROC, sh=(1.8, 1.8), tone=ROC_DK, hi=(1.0, 1.0), hi_tone=ROC_LT, lw=1.3, line_col=ROC_INK, gloss=(gx, gy, 2.8, 1.0),
         patches=[(Poly(hat(oval(5.0, 4.4, 4.4, 3.6))), ROC_BELLY, ROC_BELLY_DK)])
    _roc_beak_side(draw, hat, gape)
    (ex, ey), = hat([(3.6, -1.6)])
    _roc_eye(draw, ex, ey, 1.0, d, glare=g.k(1.0, 0.6, 0.4, ready=1.4, strike=1.4), shut=g.idle and g.t == 2)
    (cx_, cy_), = hat([(-2.2, -7.4)])
    _roc_shell_cap(draw, cx_, cy_, 6.4, tilt=d * (lean + tilt) - d * 12.0 + g.k(0.0, ready=-6.0, strike=8.0) * d)
    if g.idle and g.t == 2:
        _roc_puffs(draw, [(sx - d * 9.6, sy - 6.0, 1.4)])
    if g.strike:
        (bx_, by_), = hat([(15.6, 5.4)])
        snap(draw, bx_, by_, 40.0 if d > 0 else 140.0, r=2.6, col=(255, 248, 226), rim=ROC_INK)
        (ax, ay), = at([(-10.0, -20.0)])
        _roc_puffs(draw, [(ax, ay, 1.4)])
    if g.ready:
        dust(draw, px + d * 4.0, base - 0.4, k=0.36, col=ROC_DUST)


def _roc_face(draw, g, hx, hy, k, gape=0.0, glare=1.0, shut=False, raise_=0.0):
    """The head coming at the camera, turned three-quarters to its right: the beak out and down to that side, the
    near eye big and the far one small by the beak's root, the crest and the shell cap on top."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    head = [P(oval(0.0, 0.0, 11.2, 9.8))] + [P(oval(11.2 * 0.95 * math.cos(math.radians(a)), 9.8 * 0.95 * math.sin(math.radians(a)),
                                                    2.2 if i % 2 else 1.8, 2.0 if i % 2 else 1.6, n=14))
                                             for i, a in enumerate(range(130, 410, 28)) if not 20 < (a % 360) < 160]
    mass(draw, [P(lock(u, -8.2, dx + raise_ * u * 0.3, -3.6 - raise_, 1.2 * k, 0.4)) for (u, dx) in ((-3.4, -1.6), (-1.6, 0.4), (0.2, 2.0))],
         ROC, sh=None, hi=None, lw=1.0, line_col=ROC_INK)
    mass(draw, head, ROC, sh=(1.8, 1.8), tone=ROC_DK, hi=(1.0, 1.0), hi_tone=ROC_LT, lw=1.3, line_col=ROC_INK,
         gloss=H(-4.6, -4.6) + (2.6 * k, 1.0 * k), patches=[(P(oval(2.6, 5.4, 5.6, 3.6)), ROC_BELLY, ROC_BELLY_DK)])
    # the eyes: the near one big on the left, the far one small by the beak's root
    _roc_eye(draw, *H(-3.6, -1.6), k, 1, glare=glare, shut=shut)
    _roc_eye(draw, *H(6.4, -2.0), k * 0.72, -1, glare=glare, shut=shut)
    # the beak, out toward us and down to its right, its hook over the lower; open on pink
    if gape > 0.15:
        mass(draw, P([(0.6, 1.4), (7.6, 1.6), (6.4, 4.4 + gape * 3.4), (2.0, 4.4 + gape * 3.0)]), ROC_MOUTH, sh=None, hi=None, lw=0.8,
             line_col=ROC_BEAK_INK, patches=[(P(oval(4.0, 4.0 + gape * 2.6, 2.0, 1.0)), ROC_TONGUE)])
        mass(draw, P([(1.2, 4.0 + gape * 2.6), (6.8, 4.2 + gape * 3.0), (5.4, 6.8 + gape * 3.2), (2.6, 6.6 + gape * 3.0)]), shade(ROC_BEAK, 0.4),
             sh=None, hi=None, lw=0.9, line_col=ROC_BEAK_INK)
    upper = spline([(-0.4, -1.4), (3.6, -2.4), (8.2, -1.0), (9.0, 2.4), (7.6, 6.4 - gape * 1.6), (6.2, 8.4 - gape * 2.0), (5.4, 5.6 - gape * 1.4),
                    (3.4, 3.4 - gape * 0.6), (0.4, 2.0)], n=4)
    mass(draw, P(upper), ROC_BEAK, sh=(1.0, 1.0), hi=(0.6, 0.6), hi_tone=ROC_BEAK_LT, lw=1.0, line_col=ROC_BEAK_INK)
    Ell(*H(4.0, -0.6), 0.7 * k, 0.45 * k).draw(draw, fill=ROC_BEAK_INK)
    _roc_shell_cap(draw, *H(-2.4, -8.2), 6.6 * k, tilt=-10.0)


def _roc_front(draw, g, cx, base, back):
    """Coming at the camera (or going away): the ball of down on its feet, its wings out to the sides, the shell
    round its hips, the big head over it."""
    f = g.frame
    step = g.step
    sway = g.k(0.0, walk=step * 2.0)
    hop = g.k(0.0, 0.0, 0.8, ready=-1.0, strike=0.6, walk=(0.0, 0.0, 1.6, 0.0)[f])
    by = base - 17.4 - hop
    bx = cx + sway
    breath = g.breath * 0.6
    for sd in (-1, 1):
        up = g.walking and step * sd > 0
        _roc_foot(draw, cx + sd * 7.6 + sway * 0.4, base, 0, 2.6 if up else 0.0, far=back, splay=0.9)
    flap = g.k(0.0, 0.4, 1.1, ready=1.7, strike=0.4, walk=0.5 + step * 0.3)
    if back:
        hy = by - 12.6 + g.k(0.0, -0.4, -1.0, ready=-1.6, strike=2.6)
        # going away it looks back over its shoulder: the hooked tip of its beak past its head's right edge
        hat = frame_at(bx + 2.0, hy + 0.6, g.k(10.0, 4.0, -16.0, ready=-12.0, strike=18.0), 1, 1.0)
        _roc_beak_side(draw, hat, g.k(0.0, 0.4, 1.0, ready=1.0, strike=0.0))
    shapes = [Poly(oval(bx, by, 14.8, 12.4 + breath))]
    shapes += [Poly(oval(bx + 14.2 * math.cos(math.radians(a)), by + 11.8 * math.sin(math.radians(a)), 2.8 if i % 2 else 2.3, 2.5, n=14))
               for i, a in enumerate(range(140, 400, 26))]
    if back:
        wag = g.k(0.0, 0.8, -1.0, ready=1.4, strike=-1.2, walk=step * 1.2)
        shapes.append(Poly(lock(bx - 4.0, by + 2.0, -4.4 + wag, 2.8, 2.4, 0.5)))
    patches = [] if back else [(Poly(oval(bx + 0.6, by + 2.4, 9.4, 8.4)), ROC_BELLY, ROC_BELLY_DK)]
    mass(draw, shapes, ROC, sh=(2.4, 2.4), tone=ROC_DK, hi=(1.2, 1.2), hi_tone=ROC_LT, lw=1.3, line_col=ROC_INK,
         gloss=(bx - 6.0, by - 7.0, 3.6, 1.2), patches=patches)
    _roc_shell_shorts(draw, lambda pts: [(x, y) for (x, y) in pts], bx, by + 4.4, 15.6, 8.4, by + 4.0)
    for sd in (-1, 1):
        _roc_wing(draw, (bx + sd * 12.6, by - 4.4), sd, flap, k=1.0)
    if back:
        hx, hy2 = bx - sway * 0.3, by - 12.6 + g.k(0.0, -0.4, -1.0, ready=-1.6, strike=2.6)
        head = [Poly(oval(hx, hy2, 11.0, 9.6))] + [Poly(oval(hx + 10.6 * math.cos(math.radians(a)), hy2 + 9.2 * math.sin(math.radians(a)), 2.1, 1.9, n=14))
                                                   for a in range(150, 400, 30)]
        mass(draw, [Poly(lock(hx + u, hy2 - 8.2, dx, -3.4 - g.k(0.0, 0.4, 1.4, ready=1.8, strike=0.6), 1.2, 0.4)) for (u, dx) in ((-1.8, -1.6), (0.0, 0.6), (1.8, 2.2))],
             ROC, sh=None, hi=None, lw=1.0, line_col=ROC_INK)
        mass(draw, head, ROC, sh=(1.8, 1.8), tone=ROC_DK, hi=(1.0, 1.0), hi_tone=ROC_LT, lw=1.3, line_col=ROC_INK, gloss=(hx - 4.0, hy2 - 4.6, 2.6, 1.0))
        _roc_shell_cap(draw, hx + 1.0, hy2 - 7.8, 6.6, tilt=8.0)
        if g.strike:
            snap(draw, cx + 14.0, hy2 - 4.0, -40.0, r=2.6, col=(255, 248, 226), rim=ROC_INK)
        return
    k = g.k(1.0, strike=1.08)
    hx = bx + sway * 0.3
    hy = by - 13.0 + g.k(0.0, -0.4, -1.4, ready=-2.0, strike=3.0)
    _roc_face(draw, g, hx, hy, k, gape=g.k(0.0, 0.4, 1.0, ready=1.0, strike=0.0), glare=g.k(1.0, 0.6, 0.4, ready=1.4, strike=1.4),
              shut=g.idle and g.t == 2, raise_=g.k(0.0, 0.4, 1.4, ready=1.8, strike=0.6))
    if g.idle and g.t == 2:
        _roc_puffs(draw, [(bx - 17.0, by - 10.0, 1.4), (bx + 17.4, by - 8.4, 1.2)])
    if g.strike:
        snap(draw, hx + 7.6 * k, hy + 9.6 * k, 70.0, r=2.8, col=(255, 248, 226), rim=ROC_INK)
    if g.ready:
        dust(draw, cx + 9.0, base - 0.4, k=0.34, col=ROC_DUST)


def draw_mob_rochatchling(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _roc_side(draw, g, cx, base, d)
    else:
        _roc_front(draw, g, cx, base, back)


# ===================================================================
# THUNDERLING -- the storm fields' mob: a little thundercloud with a scowl and a bolt of lightning standing
# up on its crown for a cowlick, a spark jumping between its two stubby fists, hovering in its own drizzle
# ===================================================================

# Quick, four to a camp, and it keeps a few cells off and lets fly. It lives on the storm fields' dark slate,
# so it is drawn lighter than its ground: a lavender-grey cloud, its top lit near white, its underside a deeper
# storm grey, inked dark; the spark and the bolt on its crown yellow and white, the warm things about it. Not
# the Jellyfish. A chibi of a storm (2026-12-10, `mob_kit`): **the cloud is all head**, a heap of round lobes
# over a flat underside; **a face of fury on it** (eyes of yellow light slit under brows drawn down hard, a
# grimace of jagged teeth), **a bolt of lightning standing up from its crown like a cowlick**, two stubby fists
# of cloud held well out from it with one bolt jumping between them under its belly (SPRITES.md, *What the
# Aerie's five taught*: no glow round its middle), and rain under it. It drifts, bobbing and leaning, its
# drizzle going with it; idles rumbling, then flashing, lightning lighting it from inside and its cowlick
# crackling; for "ready" draws its fists in under its chin (in profile back behind it) with a ball of lightning
# crackling between them; and strikes throwing it, a fist thrust out with a bolt leaving it.
TH = (170, 176, 208)
TH_DK = (120, 124, 162)
TH_TOP = (232, 236, 250)
TH_UNDER = (128, 130, 168)
TH_FAR = (140, 144, 180)
TH_INK = (40, 40, 72)
TH_FLASH = (255, 246, 196)
TH_SPARK = (255, 224, 70)
TH_SPARK_RIM = (150, 96, 20)
TH_EYE = (255, 238, 120)
TH_EYE_GLOW = (255, 214, 80)
TH_MOUTH = (36, 30, 60)
TH_TOOTH = (246, 246, 255)
TH_RAIN = (176, 204, 250)
TH_RAIN_RIM = (66, 84, 140)


def _th_bolt(draw, pts, w=1.6, rim=True):
    """A bolt of lightning through `pts`: yellow on a dark amber rim, a white core."""
    if rim:
        stroke(draw, pts, w + 1.1, TH_SPARK_RIM)
    stroke(draw, pts, w, TH_SPARK)
    stroke(draw, pts, max(0.4, w * 0.4), (255, 255, 255))


def _th_cowlick(at, u, v, k=1.0, flare=0.0, lean=0.0):
    """The bolt standing up from its crown: a zigzag, fat at its root and pointed, a size up as it crackles."""
    s = 1.0 + flare * 0.25
    pts = [(-1.6, 0.6), (-0.6, -4.2), (-2.6, -4.0), (0.2, -9.6), (0.0, -5.6), (2.4, -5.8), (1.4, 0.6)]
    return Poly(at([(u + (x + lean * -y * 0.12) * s * k, v + y * s * k) for (x, y) in pts]))


def _th_fist(draw, x, y, k=1.0, far=False):
    """A stubby fist of cloud: two round lobes, lit as the rest of it is."""
    col = TH_FAR if far else TH
    mass(draw, [Ell(x, y, 2.9 * k, 2.6 * k), Ell(x + 1.2 * k, y + 1.6 * k, 2.0 * k, 1.8 * k), Ell(x - 1.4 * k, y + 1.2 * k, 1.8 * k, 1.6 * k)],
         col, sh=(0.8, 0.8), tone=TH_DK, hi=None if far else (0.6, 0.6), hi_tone=TH_TOP, lw=1.0, line_col=TH_INK)


def _th_spark(draw, a, b, frame, sag=2.4):
    """The spark jumping between its fists: one jagged bolt sagging under its belly, a small flash at each fist."""
    (x0, y0), (x1, y1) = a, b
    n = 5
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        jit = 0.0 if i in (0, n) else (1.4 if (i + frame) % 2 == 0 else -1.2)
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + math.sin(t * math.pi) * sag + jit))
    layer = draw.sub()
    for (x, y) in (a, b):
        Ell(x, y, 2.2, 2.2).draw(layer, fill=TH_SPARK + (120,))
    draw.merge(layer)
    _th_bolt(draw, pts, 1.0)


def _th_rain(draw, x, y, w, frame, slant=0.0):
    """Its drizzle, under it: short slanting streaks on dark rims, moved on a step each frame."""
    for i, (u, v) in enumerate(((-0.7, 0.4), (-0.2, -0.6), (0.3, 0.9), (0.75, -0.2))):
        vv = v + ((frame + i) % 3) * 1.1
        p = [(x + u * w, y + vv), (x + u * w - 0.5 - slant, y + vv + 2.2)]
        stroke(draw, p, 1.3, TH_RAIN_RIM)
        stroke(draw, p, 0.6, TH_RAIN)


def _th_eye(draw, x, y, toward, k=1.0, glare=1.0, small=1.0):
    """An eye of yellow light, slit, its top slanting down toward the middle of the face (`toward`: which way that
    is, -1 or 1), under a brow drawn down hard the same way, a halo round it."""
    glow(draw, x, y, 3.4 * k * small, TH_EYE_GLOW, strength=0.7)
    w, h = 1.9 * k * small, 1.05 * k * small
    slope = (0.7 + 0.5 * glare) * k * small
    outer, inner = x - toward * w, x + toward * w
    mass(draw, Poly([(outer, y - h * 0.4 - slope * 0.5), (inner, y - h * 0.4 + slope * 0.5), (x + toward * w * 0.6, y + h),
                     (x - toward * w * 0.6, y + h)]), TH_EYE, sh=None, hi=None, lw=0.6, line_col=TH_INK)
    brow(draw, x - toward * 2.6 * k * small, y - (2.6 + glare * 0.2) * k * small, x + toward * 2.4 * k * small,
         y - (0.6 - glare * 0.5) * k * small, 1.3 * k * small, 0.45 * k * small, TH_INK)


def _th_mouth(draw, x, y, w, open_=0.3, s=0):
    """A grimace of jagged teeth, its corners turned down; open to roar."""
    h = 0.9 + open_ * 2.2
    pts = [(x - w, y + 0.6), (x - w * 0.5, y - h * 0.4), (x + w * 0.5, y - h * 0.4), (x + w, y + 0.6), (x + w * 0.4, y + h * 0.7),
           (x - w * 0.4, y + h * 0.7)]
    mass(draw, Poly(pts), TH_MOUTH, sh=None, hi=None, lw=0.7, line_col=TH_INK)
    # a row of jagged teeth along the top, and along the bottom
    n = 4
    for i in range(n):
        tx = x - w * 0.6 + (w * 1.2) * (i + 0.5) / n
        fang(draw, tx - 0.35, y - h * 0.4 + 0.1, 0.35, 0.9 + open_ * 0.3, w=0.42, col=TH_TOOTH)
    for i in range(n - 1):
        tx = x - w * 0.45 + (w * 0.9) * (i + 0.5) / (n - 1)
        fang(draw, tx - 0.35, y + h * 0.65, 0.35, -0.8, w=0.4, col=TH_TOOTH)


def _thunderling(draw, g, cx, base, d, back):
    f = g.frame
    step = g.step
    k = 1.0
    hover = g.k(10.0, 10.4, 9.4, ready=10.4, strike=10.6, walk=(10.0, 11.2, 12.6, 9.6)[f])
    lean = g.k(0.0, 0.0, 0.0, ready=-1.6, strike=2.4, walk=1.8 + step * 0.6) * (d if d else 0.0)
    sway = 0.0 if d else g.k(0.0, -0.6, 0.6, walk=step * 1.4)
    swell = g.k(1.0, 1.04, 1.08, ready=1.06, strike=1.0)
    flash = g.k(0.0, 0.0, 1.0, ready=0.5, strike=0.3)
    bx = cx + lean + sway
    by = base - hover - 9.6        # the cloud's middle
    tilt = g.k(0.0, 0.0, 0.0, ready=-6.0, strike=8.0, walk=4.0 + step * 2.0) * (d if d else 0.0)

    def at(pts):
        return xform([(u * swell, v * swell) for (u, v) in pts], bx, by, tilt)

    def A(u, v):
        return at([(u, v)])[0]

    _th_rain(draw, bx - lean * 0.5, base - hover - 0.6, 9.0, f, slant=-(d * 1.0 if d else 0.0) - lean * 0.2)
    # the fists: held well out (in profile the far one back, the near one forward), heaved up over its crown to
    # charge, the near one thrown out to strike
    if d:
        far = A(-d * g.k(14.6, 14.6, 15.2, ready=14.4, strike=15.0), g.k(7.0, 6.6, 5.6, ready=3.0, strike=6.0) + (step * 1.2 if g.walking else 0.0))
        near = A(d * g.k(14.2, 14.2, 14.8, ready=-7.0, strike=15.4), g.k(7.4, 7.0, 6.0, ready=8.4, strike=2.6) - (step * 1.2 if g.walking else 0.0))
        _th_fist(draw, *far, k=1.2, far=True)
    else:
        sp = g.k(16.4, 16.6, 17.2, ready=4.4, strike=17.4)
        fy = g.k(6.8, 6.4, 5.4, ready=9.0, strike=4.6)
        fists = [A(-sp, fy + (step * 1.0 if g.walking else 0.0)), A(sp, fy - (step * 1.0 if g.walking else 0.0))]
        if back:
            for fx_, fy_ in fists:
                _th_fist(draw, fx_, fy_, k=1.2, far=True)
    # the bolt on its crown, behind the cloud's top lobe
    lean_c = g.k(0.0, 0.6, -0.6, ready=0.0, strike=-1.6, walk=-1.4) * (d if d else 1.0)
    cl = _th_cowlick(at, 1.0, -9.2, k=1.0, flare=flash, lean=lean_c)
    if flash > 0.6:
        (gx, gy), = at([(1.4, -13.6)])
        glow(draw, gx, gy, 6.0, TH_SPARK, strength=0.8)
    mass(draw, cl, TH_SPARK, sh=(0.6, 0.6), tone=(240, 176, 40), hi=None, lw=1.0, line_col=TH_SPARK_RIM,
         patches=[(Poly(at([(0.2, -9.0), (0.6, -14.0), (1.2, -9.0)])), (255, 255, 230))])
    # the cloud: a heap of round lobes over a flat underside, lit near white on top, storm grey under
    lobes = [(-8.6, -1.2, 4.6), (-3.8, -5.4, 5.4), (2.4, -6.6, 5.8), (7.6, -3.2, 4.8), (10.2, 1.0, 3.8), (-11.2, 1.8, 3.6)]
    rumble = g.k(0.0, 1.0, 0.0, ready=0.6, strike=0.0)
    shapes = [Poly(at(oval(0.0, 0.6, 12.6, 6.4)))]
    shapes += [Poly(at(oval(u, v - rumble * 0.4 * (1 if i % 2 else -1), r, r * 0.94, n=20))) for i, (u, v, r) in enumerate(lobes)]
    shapes.append(Poly(at([(-12.4, 3.0), (12.4, 3.0), (11.6, 6.4), (-11.6, 6.4)])))
    top = [(Poly(at(oval(-3.0, -7.6, 5.2, 3.0, -10.0))), TH_TOP, TH), (Poly(at(oval(-9.2, -3.2, 2.8, 1.6))), TH_TOP, TH)]
    under = [(Poly(at([(-14.0, 3.6), (14.0, 3.6), (14.0, 10.0), (-14.0, 10.0)])), TH_UNDER, shade(TH_UNDER, 0.6))]
    lit = []
    if flash > 0.0:
        # lightning inside the cloud, lighting it from within
        lit = [(Poly(at(oval(0.0, 4.8, 11.0 * flash, 3.4 * flash))), mix(TH_UNDER, TH_FLASH, 0.75), mix(TH_UNDER, TH_FLASH, 0.45)),
               (Poly(at(oval(-4.0, -6.0, 4.6 * flash, 2.4 * flash))), TH_FLASH, mix(TH, TH_FLASH, 0.6))]
    mass(draw, shapes, TH, sh=(2.2, 2.0), tone=TH_DK, hi=(1.0, 1.0), hi_tone=TH_TOP, lw=1.3, line_col=TH_INK, patches=under + top + lit,
         gloss=None)
    if flash > 0.6:
        _th_bolt(draw, at([(-8.0, 4.4), (-4.4, 6.0), (-2.0, 4.2), (2.4, 6.2), (5.0, 4.6)]), 0.9, rim=False)
    if not back:
        # the face: eyes of yellow light under brows drawn down hard, a grimace of jagged teeth
        glare = g.k(1.0, 1.2, 0.8, ready=1.4, strike=1.6)
        roar = g.k(0.3, 0.1, 0.9, ready=0.5, strike=1.0)
        if d:
            fu = d * 4.4
            _th_eye(draw, *A(fu + d * 4.2, -1.6), -d, k, glare, small=0.76)
            _th_eye(draw, *A(fu - d * 1.4, -1.8), d, k, glare)
            _th_mouth(draw, *A(fu + d * 1.6, 2.8), 2.8, roar)
        else:
            for s in (-1, 1):
                _th_eye(draw, *A(s * 4.0, -1.8), -s, k, glare)
            _th_mouth(draw, *A(0.0, 2.8), 3.4, roar)
    if d:
        _th_fist(draw, *near, k=1.2)
        if g.ready:
            mid_ = ((far[0] + near[0]) / 2.0, (far[1] + near[1]) / 2.0)
            glow(draw, mid_[0], mid_[1], 4.8, TH_SPARK, strength=0.85)
            burst(draw, mid_[0], mid_[1], 3.2, TH_SPARK, points=6, rot=f * 15.0, rim=TH_SPARK_RIM)
            _th_spark(draw, (far[0], far[1]), (near[0], near[1]), f, sag=1.0)
        elif g.strike:
            # the bolt leaving its near fist toward its aim
            _th_bolt(draw, zigzag((near[0] + d * 2.0, near[1]), (near[0] + d * 6.4, near[1] + 3.0), kinks=3, amp=1.1), 1.5)
            burst(draw, near[0] + d * 2.4, near[1], 3.0, TH_SPARK, points=5, rot=0.0, rim=TH_SPARK_RIM)
            _th_spark(draw, (far[0], far[1] + 1.0), (near[0] - d * 1.6, near[1] + 2.4), f, sag=2.0)
        else:
            _th_spark(draw, (far[0], far[1] + 1.2), (near[0], near[1] + 1.2), f, sag=4.0)
        return
    if not back:
        for fx_, fy_ in fists:
            _th_fist(draw, fx_, fy_, k=1.2)
    (l, r_) = fists
    if g.ready:
        mid_ = ((l[0] + r_[0]) / 2.0, (l[1] + r_[1]) / 2.0 + 1.6)
        glow(draw, mid_[0], mid_[1], 5.2, TH_SPARK, strength=0.85)
        burst(draw, mid_[0], mid_[1], 3.4, TH_SPARK, points=6, rot=f * 15.0, rim=TH_SPARK_RIM)
        _th_spark(draw, (l[0], l[1] + 1.0), (r_[0], r_[1] + 1.0), f, sag=1.2)
    elif g.strike:
        tip = (cx + 1.0, by + 12.0) if not back else (cx + 6.0, by - 12.0)
        _th_bolt(draw, zigzag((r_[0] - 1.4, r_[1] + 1.4), tip, kinks=3, amp=1.3), 1.5)
        burst(draw, tip[0], tip[1], 3.0, TH_SPARK, points=5, rot=10.0, rim=TH_SPARK_RIM)
        _th_spark(draw, (l[0], l[1] + 1.4), (r_[0], r_[1] + 1.4), f, sag=3.0)
    else:
        _th_spark(draw, (l[0], l[1] + 1.4), (r_[0], r_[1] + 1.4), f, sag=4.2)


def draw_mob_thunderling(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    _thunderling(draw, Gait(frame), cx, base, d, back)


# ===================================================================
# ORRERY -- the star court's mob: a walking armillary, a sphere of blue enamel set with gold stars inside
# brass rings, a sun with a stern face burning at its heart, a crescent moon on its crown, three brass legs
# on a geared drum, and two worlds on brass arms for fists
# ===================================================================

# Slow and heavy, three to a camp: it fills the frame. Its sphere is a bright blue enamel, brighter and bluer
# than the court's midnight paving and dark against its pale flagstones, so it holds on both; the brass and
# the sun gold. Not the Marble Colossus, the Golem, the Sentinel or the Android. A chibi of a machine
# (2026-12-10, `mob_kit`): the sphere is its head and most of it, and **the sun at its heart has a face**, as
# the old astronomers' suns had, slit eyes under a brow cut down in a V and a hard mouth (a machine glares
# with a V over its light: SPRITES.md, *What the Colony's five taught*), in a corona of rays and a halo;
# **a crescent moon on a spike for a crest**, two brass rings round the sphere (three were a tangle: *What the
# Aerie's five taught*), a geared drum under it on three chunky brass legs with clawed feet, and **a ringed
# world and a red one with its moon on brass arms for fists**. A machine's idle is its lights and its moving
# parts: it stomps on its tripod, its rings rocking; idles with its rings turning and its sun looking aside,
# then flaring, the stars in its enamel glinting and its worlds swinging up; for "ready" heaves the ringed
# world up over its sphere, its sun white-hot; and smashes it down on the ground before it in dust and a
# flash of gold. From behind the sun's rays show round the sphere with no face.
ORR_BRASS = (234, 186, 78)
ORR_BRASS_LT = (255, 228, 142)
ORR_BRASS_DK = (168, 114, 40)
ORR_BRASS_FAR = (192, 140, 56)
ORR_INK = (80, 46, 14)
ORR_ENAMEL = (50, 82, 186)
ORR_ENAMEL_LT = (96, 132, 226)
ORR_ENAMEL_DK = (30, 46, 116)
ORR_ENAMEL_INK = (16, 22, 60)
ORR_STAR = (255, 236, 150)
ORR_SUN = (255, 208, 80)
ORR_SUN_LT = (255, 246, 196)
ORR_SUN_DK = (230, 140, 40)
ORR_SUN_INK = (124, 58, 14)
ORR_SUN_HOT = (255, 252, 236)
ORR_RED = (220, 90, 64)
ORR_RED_DK = (150, 52, 40)
ORR_RINGED = (236, 200, 126)
ORR_RINGED_DK = (190, 140, 74)
ORR_BAND = (200, 132, 80)
ORR_HALO = (214, 196, 240)
ORR_MOON = (236, 240, 255)
ORR_DUST = (222, 214, 198)
ORR_R = 13.8        # the sphere: its head and most of it


def _orr_ring(draw, cx, cy, rx, ry, tilt, w, front, col=ORR_BRASS, upright=False):
    """A brass ring of the armillary round (cx, cy): an ellipse turned `tilt` degrees, its near half (`front`) or its
    far half, on a dark line, lit along its middle. A ring lying level has its near half below its middle; one
    standing up (`upright`, a meridian turned three-quarters to us) its right half."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    run, runs = [], []
    for t in range(0, 368, 8):
        a = math.radians(t)
        x, y = math.cos(a) * rx, math.sin(a) * ry
        p = (cx + x * c - y * s, cy + x * s + y * c)
        z = math.cos(a) if upright else math.sin(a)
        if (z >= -0.02) == front:
            run.append(p)
        elif run:
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    for r in runs:
        if len(r) < 2:
            continue
        stroke(draw, r, w + 1.2, ORR_INK)
        stroke(draw, r, w, col if front else ORR_BRASS_DK)
        if front:
            stroke(draw, r, w * 0.34, ORR_BRASS_LT)


def _orr_sun(draw, x, y, k=1.0, face=True, look=0.0, flare=0.0, glare=1.0, hot=0.0, squint=0.0):
    """The sun at its heart: a corona of rays, a gold disc, and a stern face (slit eyes under a brow cut down in a V,
    a hard mouth), looking `look` aside; `flare` lengthens its rays and its halo, `hot` whitens it."""
    r = 5.6 * k
    glow(draw, x, y, (9.0 + flare * 3.0) * k, ORR_SUN, strength=0.6 + flare * 0.3)
    rays = []
    n = 12
    for i in range(n * 2):
        a = math.radians(i * 180.0 / n + 7.5)
        rr = r * (1.42 + flare * 0.22 if i % 2 == 0 else 1.04)
        rays.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    body = mix(ORR_SUN, ORR_SUN_HOT, hot * 0.7)
    mass(draw, Poly(rays), mix(ORR_SUN_DK, ORR_SUN, hot * 0.5), sh=None, hi=None, lw=0.8, line_col=ORR_SUN_INK)
    mass(draw, Ell(x, y, r, r), body, sh=(1.0, 1.0), tone=mix(ORR_SUN_DK, ORR_SUN, 0.4 + hot * 0.4), hi=(0.7, 0.7), hi_tone=ORR_SUN_LT, lw=0.9,
         line_col=ORR_SUN_INK)
    if not face:
        return
    fx = x + look * 1.4 * k
    for sd in (-1, 1):
        ex, ey = fx + sd * 2.1 * k, y - 0.4 * k
        h = (0.7 - squint * 0.35) * k
        Poly([(ex - 1.3 * k, ey - h - sd * -0.5 * glare * k * 0.0), (ex + 1.3 * k, ey - h), (ex + 1.1 * k, ey + h), (ex - 1.1 * k, ey + h)]).draw(
            draw, fill=ORR_SUN_INK)
        Ell(ex + look * 0.5 * k, ey, 0.42 * k, 0.42 * k).draw(draw, fill=ORR_SUN_HOT)
        # the brow cut down in a V toward the middle
        brow(draw, fx + sd * 3.6 * k, ey - (1.9 + glare * 0.2) * k, fx + sd * 0.4 * k, ey - (0.7 - glare * 0.5) * k, 0.8 * k, 0.35 * k, ORR_SUN_INK)
    stroke(draw, [(fx - 1.8 * k, y + 2.9 * k), (fx, y + 2.4 * k + glare * 0.2), (fx + 1.8 * k, y + 2.9 * k)], 0.75, ORR_SUN_INK)


def _orr_world(draw, x, y, kind, k=1.0, far=False):
    """A world on an arm for a fist: the ringed one (gold, banded, a lavender ring round it), or the red one with its
    little moon."""
    r = 4.2 * k
    if kind == "ringed":
        col, dk = (ORR_RINGED, ORR_RINGED_DK) if not far else (shade(ORR_RINGED, 0.7), shade(ORR_RINGED_DK, 0.7))
        ring = [(x + math.cos(math.radians(t)) * r * 1.6, y + math.sin(math.radians(t)) * r * 0.46 - math.cos(math.radians(t)) * r * 0.28)
                for t in range(180, 361, 10)]
        stroke(draw, ring, 2.2 * k, ORR_INK)
        stroke(draw, ring, 1.2 * k, ORR_HALO)
        mass(draw, Ell(x, y, r, r), col, sh=(1.2, 1.2), tone=dk, hi=(0.8, 0.8), lw=1.0, line_col=ORR_INK,
             patches=[(Poly([(x - r, y - 1.4 * k), (x + r, y - 2.4 * k), (x + r, y - 0.8 * k), (x - r, y + 0.2 * k)]), ORR_BAND),
                      (Poly([(x - r, y + 1.2 * k), (x + r, y + 0.4 * k), (x + r, y + 1.4 * k), (x - r, y + 2.2 * k)]), ORR_BAND)])
        ring = [(x + math.cos(math.radians(t)) * r * 1.6, y + math.sin(math.radians(t)) * r * 0.46 - math.cos(math.radians(t)) * r * 0.28)
                for t in range(0, 181, 10)]
        stroke(draw, ring, 2.2 * k, ORR_INK)
        stroke(draw, ring, 1.2 * k, ORR_HALO)
    else:
        col, dk = (ORR_RED, ORR_RED_DK) if not far else (shade(ORR_RED, 0.7), shade(ORR_RED_DK, 0.7))
        mass(draw, Ell(x, y, r, r), col, sh=(1.2, 1.2), tone=dk, hi=(0.8, 0.8), lw=1.0, line_col=ORR_INK,
             patches=[(Ell(x + 1.4 * k, y + 1.0 * k, 1.4 * k, 1.0 * k), ORR_RED_DK), (Ell(x - 1.8 * k, y + 1.8 * k, 0.9 * k, 0.6 * k), ORR_RED_DK)])
        mass(draw, Ell(x + r * 1.1, y - r * 1.0, 1.4 * k, 1.4 * k), ORR_MOON, sh=(0.4, 0.4), hi=None, lw=0.7, line_col=ORR_ENAMEL_INK)


def _orr_arm(draw, root, hand, s, far=False):
    """A brass arm from the sphere's side to its world: a strut with a knuckle at its elbow."""
    (x0, y0), (x1, y1) = root, hand
    ex, ey = (x0 + x1) / 2.0 + s * 1.6, (y0 + y1) / 2.0 - 0.6
    col = ORR_BRASS_FAR if far else ORR_BRASS
    mass(draw, Limb([(x0, y0), (ex, ey), (x1, y1)], [1.9, 1.6, 1.4]), col, sh=(0.5, 0.5), tone=ORR_BRASS_DK, hi=None, lw=0.9, line_col=ORR_INK)
    mass(draw, Ell(ex, ey, 1.7, 1.7), col, sh=None, hi=None, lw=0.8, line_col=ORR_INK)


def _orr_leg(draw, top, foot, s, lift=0.0, far=False):
    """A chunky brass leg from the drum to a clawed foot: curved out like an astrolabe's stand."""
    (x0, y0), (x1, y1) = top, foot
    y1 -= lift
    knee = (x0 + (x1 - x0) * 0.75 + s * 1.6, y0 + (y1 - y0) * 0.45)
    col = ORR_BRASS_FAR if far else ORR_BRASS
    mass(draw, Limb([(x0, y0), knee, (x1, y1 - 2.0)], [2.6, 2.1, 1.8]), col, sh=(0.8, 0.4), tone=ORR_BRASS_DK, hi=None if far else (0.5, 0.0),
         hi_tone=ORR_BRASS_LT, lw=1.0, line_col=ORR_INK)
    # a clawed foot: a pad and three claws
    mass(draw, [Ell(x1, y1 - 1.0, 2.8, 1.5)] + [Poly([(x1 + u - 0.7, y1 - 0.6), (x1 + u + 0.7, y1 - 0.6), (x1 + u + 0.4 * (u / 2.2 if u else 0.0), y1 + 0.8)])
                                                  for u in (-2.2, 0.0, 2.2)], ORR_BRASS_DK if far else ORR_BRASS, sh=None, hi=None, lw=0.8,
         line_col=ORR_INK)


def _orr_drum(draw, x, y, turn=0.0):
    """The geared drum the sphere sits on: a short brass cylinder with teeth round its rim."""
    w, h = 7.4, 2.4
    teeth = []
    for i in range(9):
        a = math.radians(turn * 20.0 + i * 40.0)
        if math.sin(a) > -0.15:
            tx = x + math.cos(a) * w
            teeth.append(Poly([(tx - 0.8, y + 1.6), (tx + 0.8, y + 1.6), (tx + 0.6, y + 3.2), (tx - 0.6, y + 3.2)]))
    mass(draw, [RRect(x - w, y - h, x + w, y + h, 1.6), Ell(x, y + h, w, 1.6)] + teeth, ORR_BRASS, sh=(1.2, 0.8), tone=ORR_BRASS_DK,
         hi=(0.6, 0.6), hi_tone=ORR_BRASS_LT, lw=1.0, line_col=ORR_INK)
    stroke(draw, [(x - w + 0.6, y - 0.4), (x + w - 0.6, y - 0.4)], 0.6, ORR_BRASS_DK)


def _orr_crest(draw, x, y, tilt=0.0):
    """The crescent moon on a spike over its crown, pale silver, its horns to one side as a moon's are (horns up,
    it was a pair of horns)."""
    stroke(draw, [(x, y), (x, y - 3.4)], 2.6, ORR_INK)
    stroke(draw, [(x, y), (x, y - 3.4)], 1.4, ORR_BRASS)
    mass(draw, Ell(x, y - 3.4, 1.5, 1.2), ORR_BRASS, sh=None, hi=None, lw=0.7, line_col=ORR_INK)
    mx, my = x - 0.6, y - 7.6
    R0, R1 = 4.6, 3.6
    outer = [(math.cos(math.radians(t)) * R0, math.sin(math.radians(t)) * R0) for t in range(40, 321, 10)]
    inner = [(2.6 + math.cos(math.radians(t)) * R1, -0.4 + math.sin(math.radians(t)) * R1) for t in range(300, 59, -10)]
    pts = xform(outer + inner, mx, my, tilt)
    mass(draw, Poly(pts), ORR_MOON, sh=None, hi=None, lw=1.0, line_col=(84, 96, 150),
         patches=[(Poly(xform([(-3.6, 0.6), (-1.6, 3.4), (0.6, 4.2), (-0.6, 4.8), (-3.4, 3.4)], mx, my, tilt)), ORR_HALO)])


def _orrery(draw, g, cx, base, d, back):
    f = g.frame
    step = g.step
    R = ORR_R
    bob = g.k(0.0, -0.4, -0.8, ready=-1.0, strike=1.8, walk=(0.0, 0.6, -0.8, 0.6)[f])
    rock = g.k(0.0, 0.0, 0.0, ready=-6.0, strike=8.0, walk=step * 4.0) * (d if d else 0.0)
    sway = 0.0 if d else g.k(0.0, walk=step * 1.4)
    sx, sy = cx + sway + (d * 1.0 if d else 0.0), base - 31.0 + bob
    turn = g.k(0.0, 14.0, 30.0, ready=-12.0, strike=22.0, walk=step * 12.0 + (8.0 if g.passing else 0.0))
    flare = g.k(0.0, 0.3, 1.0, ready=0.7, strike=0.4)
    hot = g.k(0.0, 0.0, 0.3, ready=1.0, strike=0.6)
    # the legs: a tripod, one steps at a time (the far one, then the near ones by turns)
    dy = sy + R - 1.0
    if d:
        legs = ((-d * 8.4, -d * 13.4, 3, False), (d * 7.6, d * 12.2, 1, False))
        far_leg = (0.0, -d * 1.0, 2)
        lift = (0.0, 2.4, 0.0, 2.4)[f] if g.walking else 0.0
        ft = (sx + far_leg[0] * 0.4, dy + 2.6)
        _orr_leg(draw, ft, (sx + far_leg[1] + (step * -2.4 * d if g.walking else 0.0), base), -d, lift if f == 2 else 0.0, far=True)
    else:
        legs = ((-6.8, -12.4, 1, False), (6.8, 12.4, 3, False))
        if not back:
            _orr_leg(draw, (sx, dy + 2.2), (sx + sway * 0.2, base - 3.4), 0, 2.0 if (g.walking and f == 2) else 0.0, far=True)
    # the far arm and its world, behind the sphere
    raise_ = g.k(0.0, 0.0, 1.0, ready=0.0, strike=0.0)
    if d:
        swing = g.k(0.0, walk=-step * 1.6)
        root = (sx - d * 4.0, sy + 3.0)
        hand = (sx - d * (R + 2.4) + swing * d, sy + 8.6 - raise_ * 4.0)
        _orr_arm(draw, root, hand, -d, far=True)
        _orr_world(draw, hand[0], hand[1] + 1.6, "red", k=0.92, far=True)
    elif back:
        for sd in (-1, 1):
            root = (sx + sd * (R - 2.0), sy + 2.4)
            up = g.ready and sd < 0
            hand = (sx + sd * (R + 3.0), sy + (-R - 4.0 if up else 9.6 - raise_ * 4.0))
            _orr_arm(draw, root, hand, sd, far=True)
            _orr_world(draw, hand[0], hand[1] + 1.6, "ringed" if sd < 0 else "red", far=True)
    _orr_drum(draw, sx, sy + R + 0.4, turn=turn / 10.0)
    for (top_u, foot_u, moves, _) in legs:
        lift = 2.4 if (g.walking and f == moves) else 0.0
        fu = foot_u + (step * 2.0 * (1 if top_u > 0 else -1) if g.walking else 0.0) * (1 if d else 0)
        _orr_leg(draw, (sx + top_u * 0.6, dy + 2.0), (sx + fu, base), 1 if top_u > 0 else -1, lift)
    # the crest behind the sphere's top
    _orr_crest(draw, sx + rock * 0.12, sy - R + 0.6, tilt=g.k(-8.0, 0.0, 10.0, ready=-14.0, strike=12.0, walk=step * 6.0))
    # the sphere: blue enamel set with gold stars, its shadow side down and right
    tw = g.k(0.0, 1.0, 1.0, ready=0.6, strike=0.4)
    mass(draw, Ell(sx, sy, R, R), ORR_ENAMEL, sh=(2.8, 2.8), tone=ORR_ENAMEL_DK, hi=(1.2, 1.2), hi_tone=ORR_ENAMEL_LT, lw=1.3,
         line_col=ORR_ENAMEL_INK, gloss=(sx - 5.6, sy - 6.4, 3.4, 1.8))
    stars = ((-7.6, -5.0), (6.8, -7.6), (9.2, 2.8), (-8.4, 6.0), (2.0, 9.8), (-3.0, -10.2), (10.4, -2.6), (-11.0, 0.4))
    for i, (u, v) in enumerate(stars):
        big = (i + f + (2 if g.idle and g.t == 2 else 0)) % 3 == 0
        sparkle(draw, sx + u, sy + v, (1.6 if big else 1.0) * (1.0 + tw * 0.2 * (i % 2)), ORR_STAR, core=(255, 255, 255))
    rings = ((R + 1.6, R * 0.34, -12.0 + turn * 0.4 + rock * 0.4, 2.0, False), (R * 0.5, R + 1.6, 14.0 + turn * 0.6, 1.8, True))
    for (rx, ry, tilt, w, up) in rings:
        _orr_ring(draw, sx, sy, rx, ry, tilt, w, False, upright=up)
    # the sun at its heart
    if back:
        _orr_sun(draw, sx, sy - 1.0, k=1.0, face=False, flare=flare, hot=hot)
    else:
        _orr_sun(draw, sx + (d * 3.0 if d else -1.0), sy - 1.2, k=1.0, face=True,
                 look=g.k(0.0, -1.0, 0.0, ready=0.0, strike=0.0) + (d * 0.8 if d else 0.0), flare=flare,
                 glare=g.k(1.0, 0.6, 1.0, ready=1.6, strike=1.6), hot=hot, squint=g.k(0.0, 0.0, 0.6, ready=0.3, strike=0.6))
    for (rx, ry, tilt, w, up) in rings:
        _orr_ring(draw, sx, sy, rx, ry, tilt, w, True, upright=up)
    # the near arm(s) and world(s): the ringed world heaved up over the sphere to "ready", smashed down to strike
    if d:
        swing = g.k(0.0, walk=step * 1.0)
        root = (sx + d * 2.0, sy + 4.0)
        if g.ready:
            hand = (sx - d * 4.0, sy - R - 4.4)
        elif g.strike:
            hand = (sx + d * (R + 2.4), base - 5.4)
        else:
            hand = (sx + d * (R + 1.4) + swing * d, sy + 9.6 - raise_ * 4.6)
        _orr_arm(draw, root, hand, d)
        _orr_world(draw, hand[0], hand[1] + (1.6 if not g.ready else 0.0), "ringed", k=1.0)
        if g.strike:
            dust(draw, hand[0] - d * 0.4, base - 0.4, k=0.5, col=ORR_DUST)
            burst(draw, hand[0] + d * 1.6, hand[1] - 2.0, 3.0, ORR_STAR, points=6, rot=0.0, rim=ORR_INK)
        return
    if back:
        return
    for sd in (-1, 1):
        root = (sx + sd * (R - 2.0), sy + 2.4)
        if g.ready and sd < 0:
            hand = (sx - 7.4, sy - R - 3.6)
        elif g.strike and sd < 0:
            hand = (sx - R - 2.0, base - 5.0)
        else:
            hand = (sx + sd * (R + 2.4), sy + 9.4 - raise_ * 4.0 + (step * sd * 1.2 if g.walking else 0.0))
        _orr_arm(draw, root, hand, sd)
        _orr_world(draw, hand[0], hand[1] + (1.6 if not (g.ready and sd < 0) else 0.0), "ringed" if sd < 0 else "red", k=1.0)
    if g.strike:
        dust(draw, sx - R - 1.4, base - 0.4, k=0.5, col=ORR_DUST)
        burst(draw, sx - R + 1.4, base - 9.6, 3.0, ORR_STAR, points=6, rot=0.0, rim=ORR_INK)


def draw_mob_orrery(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    _orrery(draw, Gait(frame), cx, base, d, back)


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
