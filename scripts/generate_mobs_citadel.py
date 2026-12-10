#!/usr/bin/env python3
"""The mobs of the Citadel's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by eight poses, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player. These
four lay their poses out themselves (`mob_kit`: SPRITES.md, *A mob's own poses*): an idle of their own
and an attack drawn back and then thrown.

Four here, the farmland's and the heath's, beside the zone's own Giant Rat (generate_mobs_middle.py):

- the Scarecrow, slow and heavy, in the wheat: a scarecrow come down off its pole and still lashed
  to its crossbar, as tall as the frame and as wide as its tile. A sack for a head, two holes with
  an ember in each lighting the sack and a stitched mouth, under a battered hat with a crow riding
  on its brim; a patched blue coat, straw bursting from its cuffs, its collar and its boots; stick
  legs it lurches along on. It smashes with the crossbar, swung round and down;
- the Goose, quick and light, in the pastures: a big white farm goose with its neck stretched low
  and forward, hissing, the orange beak open on a pink tongue, wings half raised, orange feet;
- the Badger, quick and light, in the woodlots: low, wide and long. A grizzled silver back over
  black legs and a black underside, a white head with a black stripe through each small hot eye,
  round white-tipped ears, long pale claws, its hackles standing as it squares up to bite;
- the Ogre, slow and heavy, on the heath: a fat grey-green brute, a small bald head sunk between
  huge shoulders, a heavy brow over two small mean eyes, an underbite with two tusks, ears like
  jug handles (a gold ring in one), a belly over a belt of hides, arms to its knees and a studded tree
  limb over its shoulder, heaved up over its head and brought down onto the ground.

None of the four has the roster's big eye (`ms_eye`): two holes with a light in them, a bird's
ringed bead under a scowl, two hot points in a stripe, two mean dots under a brow.

    python3 scripts/generate_mobs_citadel.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, RRect, arc_pts, bez as _bez, cel, creature_setup as _setup,
    generate_character, glow, ink, lit, mix, rot_pts as _rot, shade, slash, stroke,
)
from mob_kit import Gait, bead, brow, dust, fang, frame_at, lock, mass, oval, snap, spline

# No bob from the kit, which lifts the feet with the body: the two that lumber are too heavy to
# bounce, and the two that run keep their feet on the ground under a body that rises.
STILL = (0, 0, 0, 0)


class _Band(object):
    """A region for `mass` and `cel`: the band of a mass that a copy of it moved by `by` no longer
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


def _tuft(x, y, dx, dy, w):
    """A lock of fur, a feather's tip or a straw: a spike rooted at (x, y), `w` either side of it,
    its point at (x + dx, y + dy). One of a mass's shapes, so its edge is ragged and its line unbroken."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)])


# ===================================================================
# SCARECROW -- the wheat fields' mob: a scarecrow come down off its pole, still lashed to the
# crossbar through its sleeves. A sack head under a battered hat, a patched blue coat, straw at
# every opening, stick legs
# ===================================================================

# Slow and heavy, and upright, so it is built to be nobody's character: four heads tall under
# its hat, the head a sack, the arms straight out along a bar as wide as the tile. It stands
# in gold wheat, on green grass and on brown ploughland, so the coat is the one colour none of
# them is, a deep blue, the hat and the boots near black, the legs maroon; the straw and the sack
# are the field's own colours and are kept small, at the coat's edges. It lurches: the whole cross
# of it tips over the planted foot as the other swings round stiff. What tells it from the fields'
# own scarecrows (a prop on a pole, `scarecrow`): it walks, it leans, and embers burn in its eyes,
# lighting the sack round them; standing, its head lolls over and back; drawn back, it twists the
# whole cross round to raise one arm of it, its stitched mouth torn open on the fire inside; and it
# smashes with the bar itself, swung round and down, the straw flying from its cuff.
SC_HAT = (92, 64, 66)
SC_BAND = (192, 62, 58)
SC_HAT_PATCH = (150, 118, 92)
SC_SACK = (226, 194, 136)
SC_HOLE = (56, 34, 46)
SC_EMBER = (255, 146, 36)
SC_EMBER_HOT = (255, 240, 156)
SC_COAT = (56, 80, 156)
SC_PATCH = (176, 58, 76)
SC_CLOTH = (214, 180, 124)
SC_STRAW = (252, 216, 92)
SC_ROPE = (238, 224, 184)
SC_WOOD = (150, 104, 72)
SC_LEG = (128, 66, 80)
SC_BOOT = (70, 52, 62)
SC_ARC = (255, 222, 120)
SC_CROW = (54, 52, 76)
SC_CROW_BEAK = (240, 196, 92)
SC_HEAD_K = 1.06        # the sack a size up on its first drawing: a head is what a figure is read by


def _sc_bunch(u, v, du, dv, w0, w1):
    """A bunch of straw from (u, v) to (u + du, v + dv), `w0` either side of its root and `w1` of
    its end, which is cut ragged: three points and the two notches between them."""
    ln = math.hypot(du, dv) or 1.0
    tx, ty = du / ln, dv / ln
    nx, ny = -ty, tx
    pts = [(u + nx * w0, v + ny * w0)]
    for i, (t, back) in enumerate(((1.0, 0.6), (0.5, 2.4), (0.05, -0.6), (-0.45, 2.2), (-1.0, 0.2))):
        pts.append((u + du + nx * w1 * t - tx * back, v + dv + ny * w1 * t - ty * back))
    pts.append((u - nx * w0, v - ny * w0))
    return pts


def _sc_straw(draw, at, bunches, col=SC_STRAW):
    """Straw bursting out of a cuff, a collar, a boot: `bunches` of it (`_sc_bunch`'s arguments) as
    one mass, lined lighter than the kit would line it. Drawn as spikes it was all line, and brown."""
    shapes = [Poly(at(_sc_bunch(*b))) for b in bunches]
    mass(draw, shapes, col, sh=(1.28, 1.28), hi=(0.7, 0.7), lw=0.91, line_col=mix(ink(col), col, 0.25))
    for (u, v, du, dv, w0, w1) in bunches:
        stroke(draw, at([(u + du * 0.25, v + dv * 0.25), (u + du * 0.72, v + dv * 0.72)]), 0.6, shade(col, 2.2))


def _sc_flying(draw, x, y, ang, k=1.0):
    """Straws flung off a cuff in a swing, `ang` the way it went: short gold strokes fanning out, each on a
    darker line so they hold on the wheat."""
    for i, (da, ln, off) in enumerate(((-34.0, 4.2, 2.4), (-6.0, 5.4, 4.0), (22.0, 4.0, 2.8), (46.0, 3.2, 1.6))):
        a = math.radians(ang + da)
        x0, y0 = x + math.cos(a) * off * k, y + math.sin(a) * off * k
        x1, y1 = x0 + math.cos(a + 0.3) * ln * k, y0 + math.sin(a + 0.3) * ln * k
        stroke(draw, [(x0, y0), (x1, y1)], 1.5, shade(SC_STRAW, 2.0))
        stroke(draw, [(x0, y0), (x1, y1)], 0.8, SC_STRAW)


def _sc_hat(draw, at, u, v, rx=13.0, crown=7.2, dip=0.0, patch=True):
    """The hat, the middle of its brim at (u, v): a wide brim that hangs on one side with a bite out
    of its front edge, a low dented crown, a red band, a patch sewn on. `dip` tips the brim (in profile, down at
    the front)."""
    brim = []
    for i in range(28):
        a = 2.0 * math.pi * i / 28.0
        x, y = rx * math.cos(a), 3.0 * math.sin(a) + 1.5 * max(0.0, math.cos(a)) ** 2
        if i == 9:
            x, y = x * 0.92, y - 2.0
        brim.append((u + x, v + y))
    brim = _rot(brim, u, v, dip)
    mass(draw, [Poly(at(brim))], SC_HAT, sh=(1.6, 1.28), hi=(0.84, 0.84))
    c = crown
    top = [(-c, -0.4), (-c * 0.94, -5.0), (-c * 0.64, -7.8), (-c * 0.17, -8.2), (c * 0.11, -6.8), (c * 0.44, -8.1), (c * 0.83, -6.8),
           (c * 0.97, -4.2), (c * 1.03, -0.4)] + arc_pts(0.0, -0.4, c, 1.5, 0, 180, 8)[1:-1]
    band = [(-c - 1.0, -3.4), (c + 2.0, -3.4), (c + 2.0, 2.0), (-c - 1.0, 2.0)]
    crown_shape = Poly(at([(u + x, v + y) for (x, y) in top]))
    marks = [(Poly(at([(u + x, v + y) for (x, y) in band])), SC_BAND)]
    if patch:
        marks.append((Poly(at([(u + c * 0.15, v - 7.0), (u + c * 0.75, v - 7.2), (u + c * 0.8, v - 4.2), (u + c * 0.2, v - 4.0)])), SC_HAT_PATCH))
    mass(draw, [crown_shape], SC_HAT, sh=(1.92, 1.6), hi=(0.84, 0.84), patches=marks)
    if patch:
        _sc_stitches(draw, at, [(u + c * 0.15, v - 7.0), (u + c * 0.8, v - 7.2)], drop=0.6, col=shade(SC_HAT_PATCH, 2.0))


def _sc_hole(draw, at, pts, ember=1.0):
    """An eye: a hole torn in the sack, and the ember alight in it, lighting the sack round it."""
    u = sum(p[0] for p in pts) / len(pts)
    v = sum(p[1] for p in pts) / len(pts)
    (ex, ey), = at([(u, v + 0.3)])
    glow(draw, ex, ey, 3.6 * ember, SC_EMBER, strength=0.75)
    Poly(at(pts)).draw(draw, fill=SC_HOLE)
    Ell(ex, ey, 1.2 * ember, 1.2 * ember).draw(draw, fill=SC_EMBER)
    Ell(ex, ey - 0.1, 0.55 * ember, 0.55 * ember).draw(draw, fill=SC_EMBER_HOT)


def _sc_stitches(draw, at, pts, every=1, drop=1.3, col=SC_HOLE):
    """A stitched seam through `pts`: the cut, and a stitch across it at every point."""
    stroke(draw, at(pts), 0.9, col)
    for (x, y) in pts[::every]:
        stroke(draw, at([(x - 0.3, y - drop), (x + 0.3, y + drop)]), 0.7, col)


def _sc_mouth(draw, at, pts, gape):
    """The stitched grin torn open `gape`: a jagged hole along `pts` with the fire inside showing, the stitches
    still across it."""
    top = [(x, y - 0.3 - gape * (0.5 if i % 2 else 0.9)) for i, (x, y) in enumerate(pts)]
    bot = [(x, y + 0.3 + gape * (1.1 if i % 2 else 0.6)) for i, (x, y) in enumerate(pts)][::-1]
    Poly(at(top + bot)).draw(draw, fill=SC_HOLE)
    inner = [(x, y + gape * 0.25) for (x, y) in pts[1:-1]]
    stroke(draw, at(inner), 0.9 + gape * 0.5, SC_EMBER)
    for (x, y) in pts[1:-1:2]:
        stroke(draw, at([(x - 0.3, y - 1.2 - gape * 0.6), (x + 0.3, y + 1.2 + gape * 0.6)]), 0.6, SC_HOLE)


def _sc_head(draw, at, d, back, gape=0.0, ember=1.0):
    """The head in its own frame (its middle at 0, 0): a sack stuffed square, tied at the neck with rope, its mouth a
    frill under the knot. Head-on two torn holes, one bigger, the embers in them, and a crooked stitched mouth; from
    behind the sack's seam."""
    w0, w1 = (7.6, 7.6) if not d else (6.8, 7.4)
    sack = [Poly(at(RRect(-w0, -7.2, w1, 5.8, 4.8).pts)),
            Poly(at([(-4.4, 4.0), (4.4, 4.0), (3.4, 7.2), (5.6, 9.6), (3.0, 8.8), (1.0, 10.2), (-1.2, 8.8), (-3.2, 10.0), (-5.6, 9.4), (-3.4, 7.2)]))]
    (gx, gy), = at([(-3.4, -4.0)])
    mass(draw, sack, SC_SACK, sh=(2.08, 1.76), hi=(0.84, 0.84), gloss=(gx, gy, 2.4, 1.0))
    cel(draw, Limb(at([(-3.5, 6.9), (3.5, 6.9)]), 1.0, cap0=True), SC_ROPE, sh=None, lw=0.6)
    seam = shade(SC_SACK, 2.2)
    if d:
        _sc_hole(draw, at, [(2.2, -2.6), (5.4, -1.6), (4.8, 2.0), (2.6, 2.2)], ember)
        if gape > 0.2:
            _sc_mouth(draw, at, [(5.6, 3.6), (4.6, 4.2), (3.6, 4.4), (2.6, 4.0), (1.6, 3.8)], gape)
        else:
            _sc_stitches(draw, at, [(5.6, 3.4), (3.6, 4.2), (1.6, 3.6)], drop=1.0)
        _sc_stitches(draw, at, [(-3.6, -4.0), (-4.0, -1.0), (-3.8, 2.0)], drop=0.0, col=seam)
        for k in (-2.6, 0.4, 3.2):
            stroke(draw, at([(-5.2, k), (-2.5, k + 0.2)]), 0.7, seam)
    elif back:
        _sc_stitches(draw, at, [(0.4, -4.0), (-0.2, -1.0), (0.5, 2.0), (0.0, 4.4)], drop=0.0, col=seam)
        for k in (-2.6, 0.4, 3.2):
            stroke(draw, at([(-1.4, k), (1.6, k + 0.3)]), 0.7, seam)
    else:
        _sc_hole(draw, at, [(-5.6, -2.8), (-1.2, -1.2), (-2.0, 2.2), (-4.8, 2.4)], ember)
        _sc_hole(draw, at, [(1.4, -0.8), (5.2, -2.2), (4.6, 1.8), (2.2, 2.0)], ember * 0.85)
        if gape > 0.2:
            _sc_mouth(draw, at, [(-5.0, 3.6), (-3.8, 4.4), (-2.6, 4.8), (-1.3, 4.6), (0.0, 4.4), (1.3, 4.8), (2.6, 5.0), (3.8, 4.4),
                                 (5.0, 3.2)], gape)
        else:
            _sc_stitches(draw, at, [(-5.0, 3.6), (-2.6, 4.8), (0.0, 4.4), (2.6, 5.0), (5.0, 3.2)], every=2, drop=1.2)


def _sc_boot(draw, fx, fy, d, near=True):
    """A boot on the end of a stick, straw standing out of its top."""
    col = SC_BOOT if near else shade(SC_BOOT, 0.8)
    straw = SC_STRAW if near else shade(SC_STRAW, 1.0)
    tips = ((-3.0, -2.4), (3.0, -2.4), (0.0, -3.4)) if not d else ((-d * 3.2, -2.0), (d * 2.4, -2.8), (-d * 0.6, -3.4))
    mass(draw, [_tuft(fx, fy - 2.2, du, dv, 1.7) for (du, dv) in tips], straw, sh=None, hi=None, lw=0.78, line_col=mix(ink(straw), straw, 0.25))
    mass(draw, [Ell(fx + d * 1.8, fy, 4.8, 2.6)], col, sh=(0.0, 1.12), hi=(0.84, 0.84))


def _sc_crow(draw, at, u, v, face, g):
    """The crow that rides on its hat's brim, in the head's frame, its feet at (u, v), facing `face` along the
    head's u: sitting; looking down at its feet and then cawing as the scarecrow stands; its wings half up in
    alarm as the scarecrow draws back; and flung up off the brim, wings high, as it strikes."""
    lift = 0.8 if g.strike else (0.4 if g.walking and g.passing else 0.0)
    v = v - lift
    u = u + (3.0 * face if g.strike else 0.0)
    wing = g.k(0.0, 0.0, 0.0, ready=0.6, strike=1.0)
    look = g.k(0.0, 1.0, -1.0)                    # 1 head down at its feet, -1 thrown back to caw

    def p(pts):
        return at([(u + x * face, v + y) for (x, y) in pts])

    if not g.strike:
        for k in (-0.8, 0.8):
            stroke(draw, p([(k, -1.4), (k + 0.3, 0.0)]), 0.6, SC_CROW_BEAK)
    tail = Poly(p([(-2.2, -2.6), (-6.4, -1.4 - wing * 2.0), (-6.0, -0.4 - wing * 1.6), (-1.6, -1.4)]))
    body = Poly(p(oval(0.0, -3.0, 3.4, 2.4, -12.0 * face)))
    hx, hy = 2.6, -5.6 + look * 1.4
    head = Poly(p(oval(hx, hy, 2.0, 1.9)))
    mass(draw, [tail, body, head], SC_CROW, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=0.9, hi_tone=(96, 100, 140))
    if wing > 0.1:
        w = Poly(p([(-0.6, -3.6), (-3.4 - wing * 1.6, -5.8 - wing * 1.8), (-0.6 - wing * 1.0, -7.0 - wing * 2.2), (1.4, -4.0)]))
        mass(draw, [w], shade(SC_CROW, 0.6), sh=None, hi=None, lw=0.8)
    else:
        mass(draw, [Poly(p(oval(-0.6, -3.0, 2.4, 1.4, -10.0 * face)))], shade(SC_CROW, 0.5), sh=None, hi=None, lw=0.6)
    gape = 0.9 if (g.t == 2 or g.ready) else 0.0
    cel(draw, Poly(p([(hx + 1.4, hy - 0.6), (hx + 4.4, hy + 0.2 + look * 0.6), (hx + 1.6, hy + 0.4)])), SC_CROW_BEAK, sh=None, lw=0.5)
    if gape:
        cel(draw, Poly(p([(hx + 1.4, hy + 0.6), (hx + 3.8, hy + 1.6 + gape), (hx + 1.4, hy + 1.2)])), SC_CROW_BEAK, sh=None, lw=0.5)
    (ex, ey), = p([(hx + 0.6, hy - 0.4)])
    Ell(ex, ey, 0.6, 0.6).draw(draw, fill=(255, 255, 255))
    Ell(ex + 0.15 * face, ey, 0.3, 0.3).draw(draw, fill=(20, 18, 30))


def _sc_head_at(at, tilt, roll, d):
    """The head's own frame: its middle where the body's frame puts the neck's top, turned with the body and
    lolled `roll` degrees further, a size up."""
    (hx, hy), = at([(0.4 if d else 0.0, -26.8)])
    return frame_at(hx, hy, tilt + roll, d or 1, SC_HEAD_K)


def _scarecrow_side(draw, g, cx, base, d):
    # lurching in profile: the whole of it leaning ahead of its legs, which swing stiff from the
    # hip; the bar is seen nearly end on, and turns with each stride, its near end forward. Drawn
    # back it leans away with the near arm of the bar swung up behind its head; it strikes leaning
    # far over, the arm brought down in front of it
    step = g.step
    lean = g.k(6.0, 7.0, 9.0, ready=-6.0, strike=14.0, walk=6.0 + abs(step) * 2.0)
    hipx, hipy = cx - d * 2.0 + d * g.k(0.0, ready=-1.4, strike=1.2), base - 16.0
    at = frame_at(hipx, hipy, d * lean, d)
    tw = step * 3.4
    uf = -(7.6 + tw)                     # the bar's far cuff
    if g.ready:
        cu, cv = -10.4, -29.6            # the near cuff up behind the head
    elif g.strike:
        cu, cv = 13.4, -4.2              # brought down before it
    else:
        cu, cv = 8.6 + tw, -16.2

    def leg(near):
        sw = (step if near else -step) * 4.4
        if g.strike:
            sw = 4.6 if near else -3.4
        elif g.ready:
            sw = -2.4 if near else 2.6
        lift = 1.8 if (sw > 0 and g.walking) else 0.0
        hx = hipx + d * (-0.8 if near else 1.4)
        fx = hx + d * sw
        cel(draw, Limb([(hx, base - 17.0), (fx, base - 3.6 - lift)], [2.8, 2.3]), SC_LEG if near else shade(SC_LEG, 0.9), sh=(0.7, 0.0))
        _sc_boot(draw, fx, base - 2.1 - lift, d, near)

    if g.strike:
        (px, py), = at([(-1.0, -17.0)])
        a0, a1 = (-120.0, 40.0) if d > 0 else (-60.0, -220.0)
        slash(draw, px, py, 16.4, a0, a1, SC_ARC, width=3.4, rim=shade(SC_STRAW, 2.6))
    # the far half of the bar, its sleeve and its straw, beyond the body
    cel(draw, Limb(at([(0.0, -18.0), (uf - 3.6, -19.6)]), 1.3), shade(SC_WOOD, 1.0), sh=None)
    _sc_straw(draw, at, [(uf, -18.4, -2.6, 6.2, 2.0, 3.4), (uf, -18.6, -4.2, 0.6, 1.6, 2.2)], shade(SC_STRAW, 1.0))
    mass(draw, [Poly(at([(-1.0, -20.6), (uf, -21.8), (uf - 0.6, -16.6), (-1.0, -13.4)]))], shade(SC_COAT, 1.0), sh=(1.28, 1.28), hi=None)
    leg(False)
    leg(True)
    flap = abs(step) * 1.2 + g.k(0.0, ready=0.8, strike=1.6)
    coat = Poly(at([(-5.8, -20.0), (4.8, -20.4), (6.4, -11.0), (7.0, 0.2), (5.4, 3.4), (3.0, 0.8), (0.6, 3.8), (-2.0, 0.8),
                    (-4.6, 3.6 - flap * 0.4), (-7.6 - flap, 1.0 - flap * 0.6), (-7.0, -10.0)]))
    marks = [(Poly(at([(-12.0, -9.2), (12.0, -7.6), (12.0, -5.6), (-12.0, -7.2)])), SC_ROPE)]
    if d > 0:
        marks.append((Poly(at([(-5.0, -4.6), (0.4, -5.0), (0.8, 0.0), (-4.6, 0.6)])), SC_PATCH))
    else:
        marks.append((Poly(at([(-3.4, -4.6), (2.0, -5.0), (2.4, 0.0), (-3.0, 0.4)])), SC_CLOTH))
    (gx, gy), = at([(-3.4, -16.0)])
    mass(draw, [coat], SC_COAT, sh=(2.24, 1.92), hi=(0.98, 0.98), gloss=(gx, gy, 2.0, 1.4), patches=marks)
    # the collar's straw, the head on it, the hat
    _sc_straw(draw, at, [(2.0, -20.6, 5.0, 2.4, 1.8, 3.0), (-1.6, -20.6, -5.2, 2.0, 1.8, 3.0), (0.4, -20.0, 0.6, 5.4, 2.4, 3.6)])
    roll = g.k(0.0, -5.0, -10.0, ready=-10.0, strike=-8.0, walk=-abs(step) * 3.0)
    hat = _sc_head_at(at, d * lean, d * roll, d)
    _sc_head(draw, hat, d, False, gape=g.k(0.0, ready=1.0, strike=1.6), ember=g.k(1.0, 1.1, 1.25, ready=1.3, strike=1.5))
    _sc_hat(draw, hat, 0.4, -4.6, rx=12.4, crown=6.6, dip=5.0 + g.k(0.0, 2.0, 5.0, ready=-4.0))
    _sc_crow(draw, hat, -7.6, -5.4, 1, g)
    # the near half of the bar: its sleeve out to the cuff, the rope at its wrist, the straw hand hanging off the
    # end of it, the bar's end standing out of the straw
    (sx0, sy0), (cxp, cyp) = at([(-1.0, -17.0), (cu, cv)])
    ln = math.hypot(cxp - sx0, cyp - sy0) or 1.0
    tx, ty = (cxp - sx0) / ln, (cyp - sy0) / ln
    cel(draw, Limb([(cxp - tx * 1.0, cyp - ty * 1.0), (cxp + tx * 3.6, cyp + ty * 3.6)], 1.4), SC_WOOD, sh=None)
    hang = math.degrees(math.atan2(ty, tx))
    flat = frame_at(cxp, cyp, 0.0, 1)
    sway = g.k(0.0, 0.6, 1.2)
    _sc_straw(draw, flat, [(tx * 0.6, ty * 0.6, tx * 2.4 - ty * 0.0 + sway * 0.4, 6.4 + ty * 1.6, 2.2, 4.0),
                           (tx * 0.4, ty * 0.4, tx * 4.6, ty * 4.6 + 1.0, 1.8, 2.4)])
    nx, ny = -ty, tx
    sleeve = Poly([(sx0 + nx * 4.2, sy0 + ny * 4.2), (cxp + nx * 2.8, cyp + ny * 2.8), (cxp - nx * 2.8, cyp - ny * 2.8), (sx0 - nx * 4.2, sy0 - ny * 4.2)])
    rope = Poly([(cxp - tx * 3.0 + nx * 4.0, cyp - ty * 3.0 + ny * 4.0), (cxp - tx * 1.4 + nx * 4.0, cyp - ty * 1.4 + ny * 4.0),
                 (cxp - tx * 1.4 - nx * 4.0, cyp - ty * 1.4 - ny * 4.0), (cxp - tx * 3.0 - nx * 4.0, cyp - ty * 3.0 - ny * 4.0)])
    mass(draw, [sleeve, Ell(sx0, sy0, 4.2, 4.2)], SC_COAT, sh=(1.92, 1.92), hi=(0.84, 0.84), patches=[(rope, SC_ROPE)])
    if g.strike:
        _sc_flying(draw, cxp + tx * 4.0, cyp + ty * 4.0, hang)


def draw_mob_scarecrow(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _scarecrow_side(draw, g, cx, base, d)
        return
    step = g.step
    # head-on and from behind: a cross. The whole of it tips over the planted foot each stride,
    # and the other leg swings out stiff. Head-on it is the face, the patches and the rope round
    # its middle; from behind, the broken stake still lashed to the bar, and the sack's seam. Drawn
    # back, the cross is twisted round to raise its right arm (the camera's left head-on); it strikes
    # by swinging it down across, the arc of the swing behind the straw it throws
    m = -1.0 if back else 1.0       # its right side: the camera's left head-on, the camera's right from behind
    tilt = g.k(0.0, 0.0, 0.0, ready=m * 6.0, strike=-m * 8.0, walk=step * 4.0)
    swing = g.k(0.0, ready=m * 20.0, strike=-m * 22.0)
    hipx, hipy = cx - step * 1.0 + g.k(0.0, ready=m * 1.2, strike=-m * 1.6), base - 16.0
    at = frame_at(hipx, hipy, tilt, 1)
    (chx, chy), = at([(0.0, -17.2)])
    atb = frame_at(chx, chy, tilt + swing, 1)          # the bar's own frame, about the middle of the chest

    def bar(pts):
        return atb([(u, v + 17.2) for (u, v) in pts])
    for s in (-1, 1):
        up = step * s < 0 and g.walking
        lift = 2.0 if up else 0.0
        out = 1.8 if up else 0.0
        if g.ready:
            out = 1.6
        elif g.strike:
            out = 2.6 if s == -m else -0.4
        fx = cx + s * (5.4 + out)
        cel(draw, Limb([(hipx + s * 4.0, base - 17.0), (fx, base - 3.6 - lift)], [2.8, 2.3]), SC_LEG, sh=(0.7, 0.0))
        _sc_boot(draw, fx + s * 0.6, base - 2.1 - lift, 0)
    if g.strike:
        # the arc of its right arm swung down across (on the camera's left head-on, its right from behind)
        if not back:
            slash(draw, chx, chy, 16.0, 200.0, 150.0, SC_ARC, width=3.6, rim=shade(SC_STRAW, 2.6))
        else:
            slash(draw, chx, chy, 16.0, -20.0, 30.0, SC_ARC, width=3.6, rim=shade(SC_STRAW, 2.6))
    cel(draw, Limb(bar([(-22.0, -17.2), (22.0, -17.2)]), 1.4, cap0=True), SC_WOOD, sh=(0.0, 0.6))
    sway = g.k(0.0, 0.6, 1.4, walk=-step * 0.8)
    for s in (-1, 1):
        _sc_straw(draw, bar, [(s * 17.8, -16.6, s * 1.6 + sway, 7.4, 2.2, 4.2), (s * 17.6, -16.8, s * 4.4, 1.0, 1.8, 2.4)])
    coat = [Poly(at([(-8.6, -20.2), (8.6, -20.2), (9.6, -10.0), (10.6, 0.4), (9.2, 3.4), (7.0, 0.8), (4.6, 3.8), (2.2, 1.0), (-0.4, 3.6),
                     (-3.0, 0.8), (-5.6, 4.0), (-8.0, 1.0), (-9.8, 3.4), (-10.6, 0.4), (-9.6, -10.0)]))]
    for s in (-1, 1):
        coat.append(Poly(bar([(s * 5.0, -21.6), (s * 17.2, -19.6), (s * 18.2, -15.4), (s * 16.8, -13.6), (s * 15.4, -15.0), (s * 12.0, -12.2),
                              (s * 6.0, -12.4)])))
    marks = [(Poly(at([(-12.0, -8.6), (12.0, -7.8), (12.0, -5.8), (-12.0, -6.6)])), SC_ROPE)]
    marks += [(Poly(bar([(s * 14.6, -22.0), (s * 16.4, -22.0), (s * 16.8, -12.0), (s * 15.0, -12.0)])), SC_ROPE) for s in (-1, 1)]
    if back:
        marks.append((Poly(at([(1.6, -5.0), (7.6, -5.6), (8.0, 0.4), (2.0, 0.8)])), SC_PATCH))
        marks.append((Poly(at([(-7.6, -16.0), (-3.0, -16.6), (-2.6, -11.6), (-7.2, -11.2)])), SC_CLOTH))
    else:
        marks.append((Poly(at([(-m * 7.4, -17.4), (-m * 2.0, -18.0), (-m * 1.6, -12.4), (-m * 7.0, -12.0)])), SC_PATCH))
        marks.append((Poly(at([(m * 2.4, -4.6), (m * 8.0, -5.0), (m * 8.2, 0.6), (m * 2.8, 0.8)])), SC_CLOTH))
    (gx, gy), = at([(-4.6, -16.6)])
    mass(draw, coat, SC_COAT, sh=(2.24, 1.92), hi=(0.98, 0.98), gloss=(gx, gy, 2.6, 1.4), patches=marks)
    if back:
        # the stake it was nailed up on, broken off short, the rope that lashed it to the bar
        cel(draw, Poly(at([(-1.9, -23.0), (1.9, -23.0), (2.0, -7.0), (0.9, -4.6), (0.2, -7.4), (-0.8, -3.8), (-1.9, -7.6)])), SC_WOOD, sh=(0.8, 0.0))
        for k in (-1, 1):
            stroke(draw, at([(-3.6, -17.2 + k * 2.8), (3.6, -17.2 - k * 2.8)]), 1.3, SC_ROPE)
    else:
        stroke(draw, at([(0.4, -19.0), (0.2, -9.0)]), 0.7, ink(SC_COAT))
        stroke(draw, at([(0.2, -5.4), (0.6, 1.6)]), 0.7, ink(SC_COAT))
        # the rope's knot and its two ends
        for (u, v) in ((-1.4, -2.0), (1.6, -1.2)):
            stroke(draw, at([(0.2, -7.0), (u, v)]), 1.3, SC_ROPE)
        cel(draw, Poly(at(Ell(0.2, -7.2, 1.7, 1.5).pts)), SC_ROPE, sh=None, lw=0.6)
    _sc_straw(draw, at, [(s * 2.4, -20.8, s * 6.0, 1.8, 1.8, 3.0) for s in (-1, 1)] + [(s * 1.6, -20.0, s * 2.6, 5.6, 2.2, 3.2) for s in (-1, 1)])
    roll = g.k(0.0, m * 7.0, m * 13.0, ready=-m * 12.0, strike=m * 8.0, walk=-step * 3.0)
    hat = _sc_head_at(at, tilt, roll, 0)
    _sc_head(draw, hat, 0, back, gape=g.k(0.0, ready=1.1, strike=1.7), ember=g.k(1.0, 1.1, 1.25, ready=1.3, strike=1.5))
    _sc_hat(draw, hat, 0.2, -4.6, patch=not back)
    _sc_crow(draw, hat, 8.6 if not back else -8.6, -4.6, 1 if not back else -1, g)
    if g.strike:
        # straw flung off the cuff that struck
        (fx_, fy_), = bar([(-m * 18.6, -12.4)])
        _sc_flying(draw, fx_, fy_, 100.0 if m > 0 else 80.0, 0.75)


# ===================================================================
# GOOSE -- the pastures' mob: a big white farm goose, hissing, its neck stretched low and forward,
# wings half raised, orange beak and feet
# ===================================================================

# Quick and light, and five to a camp. White, which no ground of the farmland is, with one
# blue-grey shadow tone so the white has planes (the kit's own shade of white is a grey too near
# it to see in the game), grey-blue flight feathers, and orange at both ends: the beak, open on a
# pink tongue and a row of the little teeth a goose's bill has, and the big flat feet. It stands
# with its head up on an S of a neck, scowling; it comes on with the neck held out low before it and
# the wings half up (nothing in the roster carries its head lower than its back), honks with its head
# thrown up, and strikes as a snake does: the neck coiled back over its body and the wings flung open,
# then shot out straight and low, the bill wide.
GS_WHITE = (252, 252, 252)
GS_TONE = (170, 188, 226)
GS_FAR = (206, 216, 240)
GS_FAR_TONE = (150, 168, 212)
GS_INK = (76, 84, 124)
GS_QUILL = (164, 176, 212)
GS_QUILL_TONE = (122, 134, 178)
GS_BEAK = (252, 150, 34)
GS_NAIL = (255, 226, 176)
GS_FOOT = (250, 132, 40)
GS_MOUTH = (150, 38, 62)
GS_TONGUE = (255, 142, 160)
GS_EYE = (30, 28, 48)
GS_TEETH = (255, 248, 236)


def _gs_mass(draw, shapes, far=False, sh=(2.0, 2.2), patches=(), gloss=None, hi=(1.1, 1.1)):
    mass(draw, shapes, GS_FAR if far else GS_WHITE, sh=sh, tone=GS_FAR_TONE if far else GS_TONE, hi=hi,
         hi_tone=GS_WHITE, line_col=GS_INK, patches=patches, gloss=gloss)


def _gs_eye(draw, x, y, side, r=1.35, w=0.95):
    """A goose's eye: a dark bead in an orange ring, and the feathers drawn down over it toward the bill in a
    scowl (`side`: which way the bill is)."""
    bead(draw, x, y, r, GS_EYE, ring=GS_BEAK)
    brow(draw, x - side * 2.2, y - 2.4, x + side * 2.2, y - 0.9, w, 0.3, GS_INK)


def _gs_foot(draw, x, y, d, near=True, flat=True):
    """A webbed foot, flat on the ground or lifted with its toes hanging; head-on a fan of three toes."""
    col = GS_FOOT if near else shade(GS_FOOT, 0.9)
    if d:
        if flat:
            pts = [(x - d * 1.8, y - 2.0), (x + d * 1.0, y - 2.2), (x + d * 5.4, y - 0.4), (x + d * 4.0, y + 0.3), (x + d * 2.8, y - 0.2),
                   (x + d * 1.6, y + 0.4), (x - d * 1.6, y + 0.2)]
        else:
            pts = [(x - d * 1.8, y - 2.4), (x + d * 0.8, y - 2.8), (x + d * 3.6, y + 1.4), (x + d * 1.4, y + 1.0), (x - d * 0.6, y + 1.8), (x - d * 2.0, y - 0.4)]
    else:
        pts = [(x - 1.2, y - 3.0), (x + 1.2, y - 3.0), (x + 4.0, y - 0.2), (x + 2.6, y + 0.2), (x + 1.6, y - 0.6), (x, y + 0.5), (x - 1.6, y - 0.6),
               (x - 2.6, y + 0.2), (x - 4.0, y - 0.2)]
    cel(draw, Poly(pts), col, sh=None, lw=0.7)


def _gs_bill_side(draw, at, gape, teeth=True):
    """The bill in the head's own frame (the head's middle at 0, 0, the bill along +u): the upper half with its
    pale nail, the lower swung open `gape`, between them the mouth, the tongue and the little teeth along the
    upper edge."""
    upper = Poly(at([(2.6, -2.2), (5.6, -1.8), (9.6, -0.2), (10.4, 0.8), (9.4, 1.4), (3.0, 1.2)]))
    lower = Poly(at([(3.0, 1.2 + gape * 0.2), (8.6, 1.2 + gape * 1.4), (9.0, 2.2 + gape * 1.6), (3.4, 3.0 + gape * 0.4)]))
    if gape > 0.3:
        Poly(at([(3.0, 0.6), (9.4, 1.0), (8.8, 2.0 + gape * 1.6), (3.2, 2.8 + gape * 0.3)])).draw(draw, fill=GS_MOUTH)
        stroke(draw, at([(3.8, 1.8 + gape * 0.3), (7.8, 1.6 + gape * 0.9)]), 1.2, GS_TONGUE)
        if teeth:
            for u in (4.6, 6.2, 7.8):
                (rx, ry), (tx, ty) = at([(u, 1.1 + (u - 3.0) * 0.06), (u + 0.3, 2.0 + (u - 3.0) * 0.06)])
                fang(draw, rx, ry, tx - rx, ty - ry, 0.42, GS_TEETH)
    cel(draw, lower, shade(GS_BEAK, 0.4), sh=None, lw=0.6)
    cel(draw, upper, GS_BEAK, sh=None, lw=0.6, regions=[(Poly(at([(8.6, -1.2), (11.0, 0.0), (11.0, 2.0), (8.4, 2.0)])), GS_NAIL)])
    stroke(draw, at([(4.2, -1.0), (6.0, -0.9)]), 0.5, shade(GS_BEAK, 1.6))


def _gs_head_side(draw, hx, hy, d, tilt, gape, k=1.0):
    at = frame_at(hx, hy, d * tilt, d, k)
    _gs_mass(draw, [Poly(at(oval(0.0, 0.0, 5.0, 4.3))), Poly(at(oval(2.2, 0.8, 3.4, 3.0)))], sh=(1.26, 1.4),
             gloss=at([(-1.6, -2.2)])[0] + (1.8, 0.9))
    _gs_bill_side(draw, at, gape)
    (ex, ey), = at([(1.0, -0.8)])
    _gs_eye(draw, ex, ey, d)


def _gs_wing_pts(spread=0.0):
    """A wing in its own frame, the shoulder at 0, 0 and the tip back along -u: the leading edge humped over the
    wrist, three feathers' points down the trailing edge. `spread` opens it (a wing raised is a wing opened)."""
    s = spread
    return ([(2.4, -0.6), (1.4, -3.0 - s * 1.2), (-4.0, -4.2 - s * 2.0), (-11.0, -3.4 - s * 2.4), (-17.0 - s * 1.6, -1.2 - s * 1.6),
             (-14.6 - s * 1.0, 0.6), (-16.0 - s * 1.0, 2.0 + s * 0.6), (-12.0, 2.6 + s * 0.8), (-12.8, 4.2 + s * 1.4), (-8.4, 4.0 + s * 1.2),
             (-8.6, 5.6 + s * 1.6), (-4.0, 5.0 + s * 1.0), (0.8, 3.8)])


def _gs_quills(at, spread=0.0):
    """The flight feathers at the wing's end, grey-blue: a patch for the wing's mass."""
    s = spread
    return Poly(at([(-10.6, -3.6 - s * 2.4), (-17.6 - s * 1.6, -1.2 - s * 1.6), (-16.4 - s * 1.0, 2.6 + s * 0.6), (-12.2, 3.6 + s * 1.0),
                    (-9.0, 4.6 + s * 1.2), (-8.0, 0.4)]))


def _goose_side(draw, g, cx, base, d):
    step = g.step
    charge = g.walking
    # the body: tipped forward to charge, back to coil, forward again to strike; waddling, rocked
    lean = g.k(-5.0, -5.0, -9.0, ready=-12.0, strike=10.0, walk=6.0) + step * 2.5
    bx = cx - d * 3.4 + d * g.k(0.0, ready=-0.6, strike=-1.4)
    by = base - 12.4 - (0.8 if g.passing else 0.0) + g.k(0.0, -0.2, -0.6, ready=0.6, strike=0.4)
    at = frame_at(bx, by, d * lean, d)
    # the head's place, from the body's middle, and the neck through it
    if g.strike:
        neck = [(6.4, -3.8), (10.0, -3.6), (13.6, -2.6), (16.6, -2.0)]
        tilt, gape = 2.0, 2.4
    elif g.ready:
        neck = [(6.0, -4.4), (9.2, -8.6), (7.6, -13.6), (3.2, -16.4)]
        tilt, gape = -10.0, 2.0
    elif charge:
        neck = [(6.4, -3.8), (10.6, -6.2), (14.0, -4.6), (16.4, -3.0 + (0.6 if g.passing else 0.0))]
        tilt, gape = 6.0, 1.2
    else:
        peak = g.k(0.0, 0.5, 1.0)
        neck = [(6.0, -4.2), (8.2, -8.8 - peak * 0.4), (6.8, -13.4 - peak * 0.8), (8.6 + peak * 0.6, -16.8 - peak * 1.6)]
        tilt, gape = -4.0 - peak * 14.0, peak * 1.8          # the honk: head thrown up, bill open
    wing_a = g.k(0.0, 4.0, 10.0, ready=44.0, strike=30.0, walk=26.0 + step * 6.0)
    spread = g.k(0.0, 0.1, 0.2, ready=1.0, strike=0.7, walk=0.4)
    shoulder = (3.6, -3.6)
    (sx, sy), = at([shoulder])
    if g.acting or charge:
        # the far wing, up behind the body
        far = frame_at(sx - d * 1.6, sy - 0.6, d * (wing_a + lean + 8.0), d, 0.92)
        _gs_mass(draw, [Poly(far(_gs_wing_pts(spread)))], far=True, sh=(1.4, 1.68), hi=None,
                 patches=[(_gs_quills(far, spread), GS_QUILL_TONE)])
    for near in (False, True):
        sw = (step if near else -step) * 3.8
        up = sw < -0.5
        (h0x, h0y), = at([(1.6 if near else 3.6, 5.2)])
        if g.strike:
            fx = h0x - d * (2.4 if near else -1.0)
        elif g.ready:
            fx = h0x + d * (1.6 if near else -1.4)
        else:
            fx = h0x + d * sw
        fy = base - 0.6 - (2.2 if up else 0.0) - (0.0 if near else 0.6)
        cel(draw, Limb([(h0x, h0y), (fx - d * 0.4, fy - 1.6)], [1.6, 1.3]), GS_FOOT if near else shade(GS_FOOT, 0.9), sh=None, lw=0.7)
        _gs_foot(draw, fx, fy, d, near, flat=not up)
    # the body, the tail cocked up behind, the neck and the head, as one white mass
    wag = g.k(0.0, 0.8, -0.8) + step * 0.8
    body = [Poly(at(oval(-1.0, 0.0, 10.8, 7.4))), Poly(at(oval(5.0, -0.6, 6.6, 6.6))),
            Poly(at(lock(-8.0, -2.2, -9.8, -4.6 - wag, 3.6, 0.2)))]
    nk = spline(neck, closed=False, n=3)
    body.append(Limb(at(nk), [3.6] + [3.4 - 0.7 * i / (len(nk) - 1) for i in range(1, len(nk))], cap0=True))
    under = Poly(at([(-22.0, 1.6), (-6.0, 3.0), (4.0, 3.4), (10.0, 2.0), (14.0, 0.0), (14.0, 14.0), (-22.0, 14.0)]))
    (gx, gy), = at([(-3.0, -4.6)])
    _gs_mass(draw, body, patches=[(under, GS_TONE, GS_FAR_TONE)], gloss=(gx, gy, 4.4, 1.5))
    hx, hy = at([neck[-1]])[0]
    _gs_head_side(draw, hx + d * 1.2, hy - 0.4, d, tilt + lean, gape)
    # the near wing over the body: folded, half up as it comes on, thrown up and open to strike
    near_w = frame_at(sx, sy, d * (wing_a + lean), d)
    _gs_mass(draw, [Poly(near_w(_gs_wing_pts(spread)))], sh=(1.68, 1.96), patches=[(_gs_quills(near_w, spread), GS_QUILL, GS_QUILL_TONE)])
    if g.strike:
        (bx_, by_), = frame_at(hx + d * 1.2, hy - 0.4, d * (tilt + lean), d)([(9.4, 2.6)])
        snap(draw, bx_, by_, 0.0 if d > 0 else 180.0, r=2.4, col=(255, 246, 220))


def _gs_wing_front(draw, x, y, s, a, spread, k=1.0):
    """A wing either side of the body coming at the camera or going away, its shoulder at (x, y), on the side `s`:
    the profile's wing turned out to that side and swung `a` degrees below level (folded down the flank at 75,
    held out at 10, thrown up at -40), its quills grey-blue."""
    at = frame_at(x, y, s * a, -s, k)
    _gs_mass(draw, [Poly(at(_gs_wing_pts(spread)))], sh=(1.68, 1.68), patches=[(_gs_quills(at, spread), GS_QUILL, GS_QUILL_TONE)])


def _goose_front(draw, g, cx, base, back):
    step = g.step
    charge = g.walking
    rock = step * 1.2
    by = base - 12.8 - (0.8 if g.passing else 0.0) + g.k(0.0, ready=0.8, strike=0.4)
    spread = g.k(0.0, ready=1.0, strike=0.6, walk=0.3)
    m = -1 if back else 1
    # head-on the head's place: up on the neck, down in front of the breast to charge, high to coil, at us to strike
    if g.strike:
        hx, hy, hk = cx + rock, base - 12.6, 1.16
    elif g.ready:
        hx, hy, hk = cx, base - 31.0, 0.94
    elif charge:
        hx, hy, hk = cx + rock * 1.6, base - 16.4, 1.14
    else:
        hx, hy, hk = cx, base - 28.4 - g.k(0.0, 0.5, 1.2), 1.0
    for s in (-1, 1):
        a = g.k(76.0, 72.0, 66.0, ready=-38.0, strike=-12.0, walk=10.0 - s * step * 8.0)
        _gs_wing_front(draw, cx + s * 6.4, by - 4.4, s, a, spread, g.k(0.78, ready=1.0, strike=0.94, walk=0.9))
    for s in (-1, 1):
        up = step * s * m < 0
        fy = base - 0.6 - (2.0 if up else 0.0)
        fx = cx + s * (5.4 + (0.8 if g.ready else 0.0))
        cel(draw, Limb([(fx - s * 0.4, by + 5.0), (fx, fy - 2.4)], [1.6, 1.4]), GS_FOOT, sh=None, lw=0.7)
        _gs_foot(draw, fx, fy, 0, flat=not up)
    under = Poly([(cx - 14.0, by + 2.2), (cx, by + 4.6), (cx + 14.0, by + 2.2), (cx + 14.0, base + 2), (cx - 14.0, base + 2)])
    if back:
        # going away: the tail's point up over the round rump, and beyond the back the neck and head, the bill past
        # it to the side the head is turned to
        if not g.strike:
            hx2, hy2 = cx + step * 1.0 + 1.0, hy + (2.0 if not (charge or g.ready) else -1.0)
            if charge:
                hy2 = base - 22.6
            nk = Limb([(cx, by - 4.0), (hx2, hy2 + 2.0)], [3.8, 3.4])
            (ax, ay), (bx2, by2) = (hx2 + 3.4, hy2 - 0.6), (hx2 + 8.4, hy2 + 0.6)
            cel(draw, Poly([(ax, ay - 1.4), (bx2, by2), (ax, ay + 1.6)]), GS_BEAK, sh=None, lw=0.6)
            _gs_mass(draw, [nk, Poly(oval(hx2, hy2, 4.8, 4.2))], sh=(1.4, 1.68), gloss=(hx2 - 1.4, hy2 - 2.0, 1.8, 0.8))
        rump = [Poly(oval(cx, by, 10.8, 9.0))]
        wag = g.k(0.0, 0.8, -0.8) + step * 0.8
        tail = Poly([(cx - 5.6, by - 2.8), (cx - 3.6 + wag, by - 9.6), (cx - 1.2 + wag, by - 7.6), (cx + wag, by - 11.4), (cx + 1.2 + wag, by - 7.6),
                     (cx + 3.6 + wag, by - 9.6), (cx + 5.6, by - 2.8)])
        _gs_mass(draw, rump + [tail], patches=[(under, GS_TONE, GS_FAR_TONE)], gloss=(cx - 4.0, by - 4.0, 3.6, 1.4))
        if g.strike:
            snap(draw, cx + 14.6, base - 30.0, -70.0, r=2.8, col=(255, 246, 220))
        return
    # coming at the camera: the round breast, and before it the neck and the head
    breast = [Poly(oval(cx, by, 10.6, 9.2))]
    if not g.strike and not charge:
        # the neck up out of the breast, one mass with it (drawn apart, the line across its foot was a scarf)
        breast.append(Limb([(cx, by - 4.0), (cx + 1.0, (by + hy) / 2.0), (hx, hy + 2.0)], [4.0, 3.2, 3.4]))
    _gs_mass(draw, breast, patches=[(under, GS_TONE, GS_FAR_TONE)], gloss=(cx - 4.0, by - 4.0, 3.6, 1.6))
    if charge:
        # the neck out low in front of the breast: its shadow on the breast brings it forward of it
        _gs_mass(draw, [Limb([(cx, by - 3.0), (hx, hy - 1.0)], [3.4, 3.6], cap0=True)], sh=(1.4, 1.68))
    _gs_face(draw, hx, hy, hk, g.k(0.0, 0.0, 0.8, ready=1.8, strike=2.4, walk=1.6))


def _gs_face(draw, hx, hy, k, gape):
    """The head coming at the camera: a round white head, the bill pointing down at us with the nail on its tip,
    open on the tongue and the teeth, two dark beads either side scowling down at it."""
    _gs_mass(draw, [Poly(oval(hx, hy, 5.0 * k, 4.6 * k))], sh=(1.4, 1.54), gloss=(hx - 1.6 * k, hy - 2.2 * k, 1.8 * k, 0.9 * k))
    top = hy + 0.2 * k
    if gape > 0.3:
        Poly(oval(hx, top + 4.0 * k + gape * 0.6, 2.4 * k, 1.6 * k + gape * 0.9)).draw(draw, fill=GS_MOUTH)
        Ell(hx, top + 4.6 * k + gape * 1.1, 1.3 * k, 0.9 * k + gape * 0.3).draw(draw, fill=GS_TONGUE)
        for s in (-1, 1):
            fang(draw, hx + s * 1.5 * k, top + 3.2 * k, 0.0, 1.0 * k, 0.42, GS_TEETH)
        lower = Poly([(hx - 2.4 * k, top + 3.6 * k + gape * 1.6), (hx + 2.4 * k, top + 3.6 * k + gape * 1.6), (hx + 1.2 * k, top + 6.0 * k + gape * 1.8),
                      (hx - 1.2 * k, top + 6.0 * k + gape * 1.8)])
        cel(draw, lower, shade(GS_BEAK, 0.4), sh=None, lw=0.6)
    upper = Poly([(hx - 2.8 * k, top), (hx - 1.4 * k, top - 1.4 * k), (hx + 1.4 * k, top - 1.4 * k), (hx + 2.8 * k, top), (hx + 2.4 * k, top + 3.6 * k),
                  (hx, top + 4.8 * k), (hx - 2.4 * k, top + 3.6 * k)])
    cel(draw, upper, GS_BEAK, sh=(0.6, 0.6), lw=0.6, regions=[(Ell(hx, top + 4.2 * k, 1.7 * k, 1.0 * k), GS_NAIL)])
    for s in (-1, 1):
        Ell(hx + s * 0.9 * k, top + 0.6 * k, 0.45 * k, 0.35 * k).draw(draw, fill=shade(GS_BEAK, 1.8))
        _gs_eye(draw, hx + s * 2.9 * k, hy - 0.9 * k, -s, 1.2 * k, 0.6)


def draw_mob_goose(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _goose_side(draw, g, cx, base, d)
    else:
        _goose_front(draw, g, cx, base, back)


# ===================================================================
# BADGER -- the woodlots' mob: low, wide and long. A grizzled silver back over black legs and a
# black underside, a white head with a black stripe through each eye, long digging claws
# ===================================================================

# Quick and light, and it shares a zone with the Giant Rat, which is grey too: so it is the rat
# turned over. The rat is dark along its back and pale under; this is frosted along its back and
# black under, flat where the rat is humped, with no tail to speak of and none of the rat's pink.
# What says badger is the head: white, a black stripe from the nose through each eye to the ear,
# seen in every facing (from behind, over the back, as the two stripes on the crown). Its coat is
# a shag with a ragged fringe along its back that bristles as it squares up, its claws long and
# cream, and it bites: drawn back, it hunkers down snarling with its hackles up and a paw raised;
# then it throws itself forward off its hind legs, jaws wide and both fore paws raking out.
BG_GREY = (164, 166, 186)
BG_FROST = (232, 234, 244)
BG_STREAK = (118, 116, 142)
BG_BLACK = (48, 42, 60)
BG_FAR = (70, 64, 88)
BG_WHITE = (252, 250, 244)
BG_TONE = (184, 190, 220)
BG_NOSE = (30, 24, 38)
BG_EYE = (255, 150, 30)
BG_EYE_HOT = (255, 240, 170)
BG_CLAW = (246, 232, 196)
BG_MOUTH = (150, 36, 56)
BG_TONGUE = (240, 110, 130)


def _bg_claws(draw, x, y, ang, ln=3.0, spread=1.6, w=0.8):
    """Three digging claws out of a paw at (x, y), pointing along `ang` (degrees: 0 to the right, 90 down),
    curved a little down at their points. No line: a claw this thin would be all line."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    nx, ny = -sa, ca
    for k in (-1, 0, 1):
        rx, ry = x + nx * k * spread, y + ny * k * spread
        tx, ty = rx + ca * ln * (1.0 if k else 1.15), ry + sa * ln * (1.0 if k else 1.15)
        mx, my = rx + ca * ln * 0.55 + nx * 0.25, ry + sa * ln * 0.55 + ny * 0.25 + 0.3
        Poly([(rx + nx * w, ry + ny * w), (mx + nx * w * 0.6, my + ny * w * 0.6), (tx, ty + 0.4),
              (mx - nx * w * 0.6, my - ny * w * 0.6), (rx - nx * w, ry - ny * w)]).draw(draw, fill=BG_CLAW)


def _bg_ear(draw, x, y, k=1.0, far=False):
    """A small round ear, black, its rim white along the top (white all over its top half, it was
    a ball on the head, and beside the eye a second eye)."""
    ear = Ell(x, y, 2.7 * k, 2.5 * k)
    mass(draw, ear, BG_FAR if far else BG_BLACK, sh=None, hi=None, lw=1.04,
         patches=[(_Band([ear], (0.0, 1.5 * k)), BG_WHITE if not far else BG_TONE, BG_TONE)])


def _bg_eye(draw, x, y, r=1.35, k=1.0):
    """A hot little eye in the stripe: orange, its glint white-hot."""
    Ell(x, y, r * k + 0.4, r * k + 0.4).draw(draw, fill=BG_NOSE)
    Ell(x, y, r * k, r * k).draw(draw, fill=BG_EYE)
    Ell(x + 0.1, y + 0.1, r * 0.45 * k, r * 0.6 * k).draw(draw, fill=(60, 20, 20))
    Ell(x - r * 0.38 * k, y - r * 0.4 * k, r * 0.4 * k, r * 0.4 * k).draw(draw, fill=BG_EYE_HOT)


def _bg_head_side(draw, hx, hy, d, tilt, gape, k=1.0):
    """The head in profile about (hx, hy): a wedge of white, the black stripe from the nose through the eye to the
    ear (its top edge drawn down at the eye toward the nose: a scowl), the throat black; `gape` opens the jaw."""
    at = frame_at(hx, hy, d * tilt, d, k)
    if gape > 0.3:
        # the open mouth behind the jaws, the lower jaw swung down, its fangs up
        Poly(at([(1.0, 1.6), (9.4, 1.8), (9.0, 3.6 + gape * 1.6), (1.0, 4.6 + gape)])).draw(draw, fill=BG_MOUTH)
        stroke(draw, at([(3.0, 3.6 + gape * 0.6), (7.4, 3.2 + gape * 1.2)]), 1.1, BG_TONGUE)
        jaw = Poly(at([(-4.0, 3.0), (2.0, 3.6 + gape * 0.5), (8.2, 3.2 + gape * 1.9), (8.4, 4.6 + gape * 2.0),
                       (2.0, 6.6 + gape * 0.8), (-4.0, 6.4)]))
        mass(draw, jaw, BG_BLACK, sh=(0.96, 0.96), hi=None, lw=1.04)
        for (u, v) in ((7.0, 3.2 + gape * 1.7), (4.4, 3.6 + gape * 1.0)):
            (fx, fy), (tx, ty) = at([(u, v), (u + 0.2, v - 1.9)])
            fang(draw, fx, fy, tx - fx, ty - fy, 0.55)
    skull = [Poly(at(oval(0.0, 0.0, 6.9, 5.9))),
             Poly(at(spline([(1.0, -5.2), (6.0, -3.0), (9.8, -0.4), (10.6, 1.4), (9.2, 2.8), (4.4, 3.6), (0.0, 5.2)], closed=False, n=4)))]
    stripe = Poly(at([(11.0, 0.4), (8.4, -1.0), (5.6, -2.9), (3.0, -2.6), (0.6, -3.0), (-8.0, -3.6), (-8.0, 0.6), (-1.0, 0.8),
                      (4.6, 1.4), (11.0, 2.0)]))
    throat = Poly(at([(-8.0, 3.6), (1.6, 4.2), (6.0, 3.6), (6.0, 10.0), (-8.0, 10.0)]))
    (gx, gy), = at([(-1.6, -3.8)])
    mass(draw, skull, BG_WHITE, sh=(1.6, 1.76), hi=None, tone=BG_TONE, line_col=ink(BG_GREY), gloss=(gx, gy, 2.4, 1.2),
         patches=[(stripe, BG_BLACK, BG_NOSE), (throat, BG_BLACK, BG_NOSE)])
    if gape > 0.3:
        for (u, v) in ((8.2, 1.9), (5.6, 2.3)):
            (fx, fy), (tx, ty) = at([(u, v), (u - 0.2, v + 2.0 + gape * 0.3)])
            fang(draw, fx, fy, tx - fx, ty - fy, 0.6)
    (nx_, ny_), = at([(10.4, 1.3)])
    cel(draw, Ell(nx_, ny_, 1.9 * k, 1.6 * k), BG_NOSE, sh=None, lw=0.6)
    Ell(nx_ - 0.5, ny_ - 0.6, 0.6, 0.45).draw(draw, fill=(150, 140, 170))
    (ex, ey), = at([(3.8, -0.8)])
    _bg_eye(draw, ex, ey, k=k)
    (ax, ay), = at([(-4.6, -5.2)])
    _bg_ear(draw, ax, ay, k)


BG_K = 1.08     # the whole of it a size up: at its first size it was a grey dash beside a player


def _bg_top(u):
    """How high the back is over the body's middle at `u` along it (local units, the body's own frame)."""
    return -7.2 * math.sqrt(max(0.0, 1.0 - ((u + 2.4) / 14.0) ** 2)) - 0.4


def _badger_side(draw, g, cx, base, d):
    K = BG_K
    step = g.step
    crouch = g.k(0.0, 0.2, -0.3, ready=2.0, strike=-0.8, walk=-0.9 if g.passing else 0.0)
    bristle = g.k(1.0, 1.1, 1.3, ready=2.1, strike=1.5)
    stretch = g.k(0.0, ready=-2.0, strike=1.6)          # the rump stays; the front draws back, then is thrown out
    lean = g.k(0.0, ready=3.0, strike=-6.0)            # degrees, positive dips the front
    bx = cx - d * 1.4
    by = base - 11.2 + crouch
    at = frame_at(bx, by, d * lean, d, K)
    # the tail, a frosted stub
    tail_up = g.k(0.0, 0.4, 0.9, ready=2.6, strike=1.6) + step * 0.8
    tail = [Poly(at(lock(-14.6, -1.0, -4.4, -1.6 - tail_up, 2.4, 0.4)))]
    (tx_, ty_), = at([(-18.4, -2.6 - tail_up)])
    mass(draw, tail, BG_GREY, sh=(0.96, 1.44), hi=None, patches=[(Ell(tx_, ty_, 2.4, 2.4), BG_FROST)])

    def leg(near, front):
        col = BG_BLACK if near else BG_FAR
        u0 = (6.4 + stretch if front else -9.4) + (0.0 if near else 2.0)
        (hx0, hy0), = at([(u0, 2.6)])
        if g.strike:
            if front:
                fx, fy = hx0 + d * (6.0 if near else 4.2), base - (6.0 if near else 4.6)
            else:
                fx, fy = hx0 - d * (6.0 if near else 4.6), base - 0.4
        elif g.ready:
            if front and near:
                fx, fy = hx0 + d * 3.0, base - 4.0            # a paw raised, its claws showing
            else:
                fx, fy = hx0 + d * (-1.4 if front else -2.6), base
        else:
            sw = step * (1.0 if front else -1.0) * (1.0 if near else -1.0) * 3.8
            fx, fy = hx0 + d * sw, base - (1.6 if sw > 0 else 0.0) - (0.0 if near else 0.6)
        knee = ((hx0 + fx) / 2.0 - d * (0.8 if front else -0.6), (hy0 + fy) / 2.0)
        cel(draw, Limb([(hx0, hy0), knee, (fx, fy - 2.2)], [3.8, 3.4, 2.9]), col, sh=(0.7, 0.0), lw=0.9)
        cel(draw, Ell(fx + d * 1.0, fy - 1.6, 3.6, 2.1), col, sh=(0.0, 0.6), lw=0.8)
        if near or g.strike:
            up = front and (g.strike or (g.ready and near))
            _bg_claws(draw, fx + d * 3.4, fy - 1.4, (0.0 if d > 0 else 180.0) + d * (-20.0 if up else 12.0),
                      ln=3.6 if front else 2.2, spread=1.0)

    leg(False, False)
    leg(False, True)
    breath = g.breath * 0.4
    body = [Poly(at(oval(-2.4 + stretch * 0.5, 0.0, 12.6 + stretch * 0.4, 7.4 + breath))), Poly(at(oval(5.4 + stretch, 0.8, 7.8, 7.0))),
            Poly(at(oval(-9.8, 0.4, 6.8, 6.8 + breath)))]
    lean_back = -1.2 - step * 0.5 + g.k(0.0, ready=-0.4, strike=-1.4)
    for i in range(6):
        u = -14.0 + i * 4.1
        h = (1.9 + 0.6 * ((i * 5) % 3) / 2.0) * bristle
        body.append(Poly(at(lock(u, _bg_top(u) + 1.6, lean_back - h * 0.5, -h, 2.4 - 0.2 * bristle, 0.4))))
    skirt = Poly(at([(16.0, 14.0), (16.0, 2.4)] + [(13.0 - i * 3.1, 3.0 + (1.4 if i % 2 else -1.0)) for i in range(11)]
                    + [(-20.0, 3.0), (-20.0, 14.0)]))
    marks = [(Poly(at(lock(u, v, -2.8, 0.4, 0.55, 0.2))), BG_STREAK) for (u, v) in ((-11.0, -2.6), (-6.0, -4.4), (-1.0, -4.2), (3.6, -3.0), (-8.0, 0.2), (-2.6, -0.8))]
    (gx, gy), = at([(-6.0, -4.8)])
    mass(draw, body, BG_GREY, sh=(2.08, 2.24), hi=(0.0, 2.8), hi_tone=BG_FROST, gloss=(gx, gy, 4.0, 1.4),
         patches=marks + [(skirt, BG_BLACK, BG_NOSE)])
    leg(True, False)
    leg(True, True)
    # the head: carried low before the shoulder, drawn back and down to snarl, thrown out to bite
    hdx = 9.2 + stretch * 1.1
    hdy = g.k(0.4, 1.2, -0.8, ready=1.2, strike=-1.0) + (0.4 if g.walking and not g.passing else 0.0)
    tilt = g.k(0.0, 7.0, -8.0, ready=8.0, strike=-10.0)
    gape = g.k(0.0, ready=1.3, strike=2.2)
    (hx, hy), = at([(hdx, hdy)])
    _bg_head_side(draw, hx, hy, d, tilt + lean, gape, 1.14)
    if g.strike:
        (sx, sy), = frame_at(hx, hy, d * (tilt + lean), d, 1.14)([(8.4, 3.4)])
        snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.8, col=(255, 244, 226))


def _bg_face(draw, g, hx, hy, k, gape):
    """The face coming at the camera: white, its two black stripes from the muzzle up over the eyes to the ears,
    drawn in toward the middle over the eyes (a scowl), the nose at the foot of the muzzle and a mouth under it."""
    for s in (-1, 1):
        _bg_ear(draw, hx + s * 7.6 * k, hy - 5.4 * k, k)
    skull = [Poly(oval(hx, hy - 0.4 * k, 9.2 * k, 6.8 * k)),
             Poly(spline([(hx - 6.2 * k, hy + 1.4 * k), (hx - 3.2 * k, hy + 6.6 * k), (hx, hy + 8.2 * k), (hx + 3.2 * k, hy + 6.6 * k),
                          (hx + 6.2 * k, hy + 1.4 * k)], closed=False, n=4))]
    stripes = []
    for s in (-1, 1):
        stripes.append((Poly([(hx + s * 1.6 * k, hy + 5.6 * k), (hx + s * 1.3 * k, hy + 1.6 * k), (hx + s * 1.0 * k, hy - 2.2 * k),
                              (hx + s * 1.8 * k, hy - 7.6 * k), (hx + s * 8.8 * k, hy - 8.0 * k), (hx + s * 6.8 * k, hy - 3.0 * k),
                              (hx + s * 5.8 * k, hy + 0.8 * k), (hx + s * 4.2 * k, hy + 3.6 * k), (hx + s * 2.8 * k, hy + 6.4 * k)]),
                        BG_BLACK, BG_NOSE))
    mass(draw, skull, BG_WHITE, sh=(1.76, 1.6), hi=None, tone=BG_TONE, line_col=ink(BG_GREY), patches=stripes)
    if gape > 0.3:
        mouth = Poly(oval(hx, hy + 7.6 * k + gape * 0.6, 3.0 * k + gape * 0.5, 1.2 * k + gape * 1.0))
        cel(draw, mouth, BG_MOUTH, sh=None, lw=0.7)
        Ell(hx, hy + 8.4 * k + gape * 1.1, 1.8 * k, 0.8 * k + gape * 0.35).draw(draw, fill=BG_TONGUE)
        for s in (-1, 1):
            fang(draw, hx + s * 1.9 * k, hy + 7.0 * k + gape * 0.1, s * 0.3, 1.8 + gape * 0.25, 0.6)
            fang(draw, hx + s * 2.2 * k, hy + 8.6 * k + gape * 1.6, s * 0.2, -1.5, 0.55)
    else:
        stroke(draw, [(hx - 2.0 * k, hy + 8.4 * k), (hx - 0.9 * k, hy + 8.9 * k), (hx, hy + 8.2 * k), (hx + 0.9 * k, hy + 8.9 * k),
                      (hx + 2.0 * k, hy + 8.4 * k)], 0.6, BG_NOSE)
    cel(draw, Ell(hx, hy + 6.0 * k, 2.5 * k, 1.8 * k), BG_NOSE, sh=None, lw=0.6)
    Ell(hx - 0.7 * k, hy + 5.4 * k, 0.8 * k, 0.5 * k).draw(draw, fill=(150, 140, 170))
    for s in (-1, 1):
        _bg_eye(draw, hx + s * 3.7 * k, hy - 0.8 * k, k=k)


def _badger_front(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.2, -0.2, ready=1.6, strike=-0.6, walk=-0.8 if g.passing else 0.0)
    bristle = g.k(1.0, 1.1, 1.35, ready=2.1, strike=1.6)
    by = base - 13.2 + crouch
    # the haunches far behind, wide, and the back's hump over them
    for s in (-1, 1):
        cel(draw, Ell(cx + s * 13.4, base - 3.6, 3.4, 2.0), BG_FAR, sh=None, lw=0.8)
    hump = [Poly(oval(cx, by, 15.6, 8.4 + g.breath * 0.4))]
    hump += [_tuft(cx + u, by - 7.4 + abs(u) * 0.16, u * 0.08, -2.6 * bristle * (1.0 - abs(u) / 22.0), 2.0)
             for u in (-10.5, -6.3, -2.1, 2.1, 6.3, 10.5)]
    mass(draw, hump, BG_GREY, sh=(2.08, 1.6), hi=(0.0, 3.08), hi_tone=BG_FROST,
         patches=[(Poly([(cx + u - 1.4, by - 2.6), (cx + u, by - 3.6), (cx + u + 1.4, by - 2.6), (cx + u, by - 1.6)]), BG_STREAK)
                  for u in (-8.0, 0.0, 8.0)])
    cel(draw, Ell(cx, base - 6.8 + crouch * 0.5, 10.6, 5.2), BG_BLACK, sh=None, lw=0.8)
    spread = g.k(10.4, ready=12.6, strike=11.0)
    for s in (-1, 1):
        if g.strike:
            # both fore paws up beside the head, claws raking out
            px, py = cx + s * 13.8, base - 15.6
            cel(draw, Limb([(cx + s * 9.6, base - 8.6), (cx + s * 12.6, base - 12.0), (px, py)], [3.6, 3.3, 3.0]), BG_BLACK, sh=None, lw=0.9)
            cel(draw, Ell(px, py, 3.4, 2.8), BG_BLACK, sh=None, lw=0.8)
            _bg_claws(draw, px + s * 0.4, py - 2.0, -90.0 + s * 28.0, ln=3.4, spread=1.1)
            continue
        fwd = step * s
        lift = 1.6 if fwd < 0 else 0.0
        if g.ready and s > 0:
            lift = 3.0
        fy = base - lift
        cel(draw, Limb([(cx + s * (spread - 0.8), base - 8.8 + crouch * 0.5), (cx + s * spread, fy - 3.0)], [3.7, 3.2]), BG_BLACK,
            sh=(0.6, 0.0), lw=0.9)
        cel(draw, Ell(cx + s * spread, fy - 2.4, 3.8, 2.1), BG_BLACK, sh=None, lw=0.8)
        _bg_claws(draw, cx + s * spread, fy - 1.2, 90.0, ln=2.8, spread=1.25)
    k = g.k(1.08, ready=1.08, strike=1.18)
    hx = cx + step * 0.7 + g.k(0.0, 0.3, -0.3)
    hy = base - 11.0 + g.k(0.0, 0.5, -0.8, ready=1.2, strike=-1.4) + (0.5 if g.walking and not g.passing else 0.0)
    _bg_face(draw, g, hx, hy, k, g.k(0.0, ready=1.2, strike=2.0))


def _badger_back(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.2, -0.2, ready=1.2, strike=-0.4, walk=-0.8 if g.passing else 0.0)
    bristle = g.k(1.0, 1.1, 1.35, ready=2.1, strike=1.6)
    # beyond the back: the crown of the head, white with its two black stripes, and the ears; down to bite
    hy = base - 19.2 + g.k(0.0, 0.4, -0.6, ready=1.8, strike=3.0) + (0.4 if g.walking and not g.passing else 0.0)
    hx = cx + step * 0.6
    for s in (-1, 1):
        _bg_ear(draw, hx + s * 6.8, hy - 2.8, 1.0)
    crown = Poly(oval(hx, hy, 7.8, 5.4))
    stripes = [(Poly([(hx + s * 1.2, hy - 6.0), (hx + s * 4.4, hy - 6.0), (hx + s * 5.8, hy + 6.0), (hx + s * 1.6, hy + 6.0)]), BG_BLACK, BG_NOSE)
               for s in (-1, 1)]
    mass(draw, crown, BG_WHITE, sh=(1.6, 1.6), hi=None, tone=BG_TONE, line_col=ink(BG_GREY), patches=stripes)
    if g.strike:
        # its claws raking out either side of the head, the bite beyond it
        for s in (-1, 1):
            _bg_claws(draw, cx + s * 14.4, base - 22.4, -90.0 + s * 38.0, ln=3.6, spread=1.1)
        snap(draw, cx + 11.6, base - 27.4, -70.0, r=2.6, col=(255, 244, 226))
    by = base - 10.4 + crouch
    for s in (-1, 1):
        lift = 1.6 if step * s < 0 else 0.0
        if g.strike:
            lift = 2.6
        fx = cx + s * g.k(11.0, ready=12.8, strike=10.0)
        cel(draw, Limb([(cx + s * 9.0, by + 2.0), (fx, base - 2.6 - lift)], [4.0, 3.6]), BG_BLACK, sh=(0.6, 0.0), lw=0.9)
        cel(draw, Ell(fx, base - 1.9 - lift, 4.2, 2.3), BG_BLACK, sh=None, lw=0.8)
        for k in (-1, 0, 1):
            Ell(fx + k * 1.7, base - 1.4 - lift, 0.8, 0.6).draw(draw, fill=BG_FAR)
    breath = g.breath * 0.4
    body = [Poly(oval(cx, by, 16.2, 8.4 + breath))]
    for i, u in enumerate((-12.0, -7.2, -2.4, 2.4, 7.2, 12.0)):
        h = (1.9 + 0.6 * ((i * 5) % 3) / 2.0) * bristle * (1.0 - abs(u) / 30.0)
        body.append(Poly(lock(cx + u, by - 6.6 + abs(u) * 0.2, u * 0.1, -h, 2.5 - 0.2 * bristle, 0.3)))
    skirt = Poly([(cx - 19.0, by + 14.0), (cx - 19.0, by + 4.4)] + [(cx - 16.0 + i * 3.2, by + 5.0 + (1.4 if i % 2 else -1.0)) for i in range(11)]
                 + [(cx + 19.0, by + 4.4), (cx + 19.0, by + 14.0)])
    mass(draw, body, BG_GREY, sh=(2.08, 1.92), hi=(0.0, 2.8), hi_tone=BG_FROST, gloss=(cx - 5.0, by - 4.6, 4.4, 1.4),
         patches=[(skirt, BG_BLACK, BG_NOSE)])
    # the tail: a short shaggy brush off to one side of the rump, frosted at its tip, cocked up as it squares up
    up = g.k(0.0, 0.6, 1.2, ready=3.0, strike=2.2) + abs(step) * 0.4
    tdx = 2.6 + step * 1.0
    tail = [Poly(lock(cx + 1.4, by + 2.4, tdx, 4.2 - up, 2.3, 0.4)), Poly(lock(cx + 0.4, by + 2.0, tdx - 1.6, 3.6 - up, 1.8, 0.4))]
    mass(draw, tail, BG_GREY, sh=(1.12, 1.28), hi=None, line_col=ink(BG_STREAK),
         patches=[(Poly(oval(cx + 1.4 + tdx, by + 2.4 + 4.2 - up, 2.4, 1.8)), BG_FROST)])


def draw_mob_badger(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _badger_side(draw, g, cx, base, d)
    elif back:
        _badger_back(draw, g, cx, base)
    else:
        _badger_front(draw, g, cx, base)


# ===================================================================
# OGRE -- the heath's mob: a fat grey-green brute, a small bald head sunk between its shoulders,
# an underbite with two tusks, a belly over a belt of hides, a tree limb over its shoulder
# ===================================================================

# Slow and heavy, and upright, so its build is what keeps it from being anyone's character: the
# trunk as wide as the tile, the head the smallest thing on it and no higher than its shoulders,
# the free arm to its knee. Its ground is brown gravel and bare earth, so the skin is a dull
# green, the belly a paler one, and the browns (the hides, the club) are kept inside the green.
# Not the roster's Cyclops (tan, one great eye, a horn, a player's build) nor its Golem (stone):
# two small yellow eyes under one dark brow, and the tusks. The club is in its right hand in
# every facing: on the camera's left head-on, on its right from behind, the near arm walking
# right and the far one walking left. A gold ring in its left ear, three hairs on its crown, iron
# studs in the club's head. It breathes with its belly; it stamps along, its weight going over onto
# each foot; drawn back, it heaves the club up over its head in both fists, roaring; and it brings it
# down onto the ground before it, the dust flying.
OG_SKIN = (112, 148, 100)
OG_BELLY = (186, 204, 130)
OG_DARK = (58, 86, 74)
OG_HIDE = (124, 78, 60)
OG_FUR = (240, 222, 184)
OG_STRAP = (78, 50, 56)
OG_BONE = (246, 238, 214)
OG_CLUB = (160, 110, 70)
OG_CUT = (232, 192, 132)
OG_IRON = (132, 136, 156)
OG_EYE = (255, 220, 60)
OG_MAW = (90, 36, 52)
OG_TONGUE = (214, 96, 110)
OG_NAIL = (232, 222, 184)
OG_TUSK = (252, 244, 220)
OG_GOLD = (252, 202, 64)
OG_DUST = (226, 204, 168)
OG_ARC = (255, 232, 170)


def _og_club(draw, grip, tip, w0=1.9, w1=5.6, far=False, end=False, studs=True):
    """The club from its grip to its head: a limb torn off a tree, thickest at its far end, a knot and the stub of
    a branch on it, iron studs driven into its head; `end`, the broken end turned to the camera."""
    col = shade(OG_CLUB, 0.9) if far else OG_CLUB
    (ax, ay), (ex, ey) = grip, tip
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    nx, ny = -ty, tx
    side = 1.0 if nx * -1.0 + ny * -1.0 > 0 else -1.0          # the stub off the side that is uppermost-left
    sx, sy = ax + (ex - ax) * 0.62, ay + (ey - ay) * 0.62
    wm = w0 + (w1 - w0) * 0.62
    stub = Limb([(sx + nx * side * wm * 0.6, sy + ny * side * wm * 0.6), (sx + nx * side * (wm + 3.0) + tx * 1.8, sy + ny * side * (wm + 3.0) + ty * 1.8)],
                [1.8, 1.3])
    body = Limb([(ax - tx * 2.0, ay - ty * 2.0), (ax + (ex - ax) * 0.5, ay + (ey - ay) * 0.5), (ex, ey)], [w0, (w0 + w1) * 0.52, w1])
    mass(draw, [body, stub], col, sh=(1.92, 1.6), hi=(0.84, 0.84), lw=1.17)
    for kk in (0.3, 0.78):
        mx, my = ax + (ex - ax) * kk, ay + (ey - ay) * kk
        w = w0 + (w1 - w0) * kk
        stroke(draw, [(mx - nx * w * 0.6, my - ny * w * 0.6), (mx + tx * 1.4 - nx * w * 0.1, my + ty * 1.4 - ny * w * 0.1)], 0.7, ink(col))
    if studs:
        for (kk, o) in ((0.86, 0.55), (0.92, -0.45), (0.74, -0.2)):
            mx, my = ax + (ex - ax) * kk + nx * o * w1, ay + (ey - ay) * kk + ny * o * w1
            cel(draw, Ell(mx, my, 1.0, 1.0), OG_IRON, sh=None, lw=0.5)
            Ell(mx - 0.3, my - 0.3, 0.35, 0.35).draw(draw, fill=lit(OG_IRON, 1.6))
    if end:
        cel(draw, Ell(ex + tx * 0.6, ey + ty * 0.6, w1 * 0.66, w1 * 0.62), OG_CUT if not far else shade(OG_CUT, 0.9), sh=None, lw=0.6)
        Ell(ex + tx * 0.6, ey + ty * 0.6, w1 * 0.26, w1 * 0.24).draw(draw, fill=shade(OG_CUT, 1.6))


def _og_fist(draw, x, y, col=OG_SKIN, k=1.0, knuckles=0, ang=0.0):
    cel(draw, Poly(oval(x, y, 5.0 * k, 4.4 * k, ang)), col, sh=(0.8, 0.8))
    for i in range(knuckles):
        u = (i - (knuckles - 1) / 2.0) * 2.4 * k
        stroke(draw, [(x + u, y + 1.0 * k), (x + u, y + 3.0 * k)], 0.6, ink(col))


def _og_arm(draw, shoulder, elbow, wrist, col=OG_SKIN, w=(5.6, 5.2, 4.6)):
    """An arm from the shoulder through the elbow to the wrist, as one mass: thick, the forearm heavier than a
    man's upper arm."""
    mass(draw, [Limb([shoulder, elbow], [w[0], w[1]], cap0=True), Limb([elbow, wrist], [w[1], w[2]])], col, sh=(1.92, 1.44), hi=(0.84, 0.84))


def _og_foot(draw, x, y, d, col=OG_SKIN, nails=True):
    cel(draw, Ell(x + d * 2.2, y, 6.2, 2.9), col, sh=(0.0, 0.7))
    if nails:
        for k in ((-1, 0, 1) if not d else (0, 1)):
            nx = x + (k * 2.6 if not d else d * (6.8 - k * 2.4))
            Ell(nx, y + (1.2 if not d else 0.8 + k * 0.4), 1.05, 0.9).draw(draw, fill=OG_NAIL)


def _og_hide(draw, x0, x1, y0, y1, n=5, flap=0.0):
    """The hides hung from its belt, x0 to x1 from the belt at y0 to a ragged hem about y1: dark, pale fur along
    the hem; `flap` swings the hem."""
    pts = [(x0, y0), (x1, y0)]
    for i in range(n * 2 + 1):
        t = 1.0 - i / float(n * 2)
        x = x0 + (x1 - x0) * t + flap * (1.0 - abs(t - 0.5) * 2.0)
        pts.append((x, y1 + (0.0 if i % 2 else 3.6) - (0.0 if i % 2 else 0.0)))
    hide = Poly(pts)
    mass(draw, hide, OG_HIDE, sh=(1.92, 1.6), hi=None, lw=1.17, patches=[(_Band([hide], (0.0, -2.0)), OG_FUR, shade(OG_FUR, 0.8))])


def _og_face(draw, hx, hy, k=1.1, roar=0.0, back=False, tilt=0.0):
    """The head coming at the camera (or going away): narrow at the crown and wide at the jaw, jug ears, a gold
    ring in its left ear; head-on one dark shelf of a brow drawn down to the middle over two small yellow eyes, a
    blob of a nose, the lower jaw out past the upper with a tusk up from each corner; `roar` opens it."""
    dark = shade(OG_SKIN, 1.9)
    for s in (-1, 1):
        ex_, ey_ = hx + s * 8.6 * k, hy - 0.6 * k
        mass(draw, [Poly(oval(ex_, ey_, 3.6 * k, 4.6 * k, s * 14.0))], OG_SKIN, sh=(0.96, 0.96), hi=None, lw=1.17)
        if not back:
            Ell(ex_ + s * 0.2, ey_ + 0.2, 1.6 * k, 2.6 * k).draw(draw, fill=dark)
    ring_side = 1 if not back else -1             # its left ear: the camera's right head-on
    rx_, ry_ = hx + ring_side * 10.4 * k, hy + 3.0 * k
    stroke(draw, arc_pts(rx_, ry_, 1.6 * k, 1.8 * k, 0, 360, 14), 0.9, ink(OG_GOLD))
    stroke(draw, arc_pts(rx_, ry_, 1.6 * k, 1.8 * k, 0, 360, 14), 0.55, OG_GOLD)
    head = [Poly(oval(hx, hy - 0.8 * k, 6.8 * k, 6.4 * k)), Poly(spline([(hx - 7.6 * k, hy + 0.4 * k), (hx - 8.0 * k, hy + 5.6 * k),
                                                                             (hx - 4.6 * k, hy + 8.6 * k), (hx + 4.6 * k, hy + 8.6 * k),
                                                                             (hx + 8.0 * k, hy + 5.6 * k), (hx + 7.6 * k, hy + 0.4 * k)], closed=True, n=4))]
    mass(draw, head, OG_SKIN, sh=(1.92, 1.6), hi=(0.84, 0.84), gloss=(hx - 2.6 * k, hy - 4.4 * k, 2.4 * k, 1.1 * k))
    for kk in (-1.4, 0.2, 1.8):
        stroke(draw, [(hx + kk * k, hy - 6.8 * k), (hx + kk * 1.6 * k + 0.4, hy - 9.6 * k)], 0.7, OG_DARK)
    if back:
        # the roll of its neck
        stroke(draw, [(hx - 5.0 * k, hy + 5.2 * k), (hx, hy + 6.2 * k), (hx + 5.0 * k, hy + 5.2 * k)], 0.8, ink(OG_SKIN))
        return
    # the mouth: the underbite, the tusks up from its corners; open, the maw and a tongue
    my = hy + 5.4 * k
    if roar > 0.3:
        maw = Poly(oval(hx, my + roar * 0.8, 4.8 * k, 1.4 * k + roar * 1.3))
        cel(draw, maw, OG_MAW, sh=None, lw=0.7)
        Ell(hx, my + roar * 1.6 + 0.6, 2.6 * k, 0.9 * k + roar * 0.4).draw(draw, fill=OG_TONGUE)
        for s in (-1, 1):
            fang(draw, hx + s * 1.4 * k, my - 0.6 * k, s * 0.1, 1.2, 0.55, OG_TUSK)
    else:
        stroke(draw, [(hx - 5.2 * k, my - 0.2 * k), (hx - 2.0 * k, my + 0.6 * k), (hx + 2.0 * k, my + 0.6 * k), (hx + 5.2 * k, my - 0.2 * k)], 0.9, OG_MAW)
    for s in (-1, 1):
        cel(draw, Poly([(hx + s * 2.6 * k, my + 1.0 * k + roar), (hx + s * 5.2 * k, my + 0.6 * k + roar), (hx + s * 4.6 * k, my - 3.6 * k + roar * 0.4)]),
            OG_TUSK, sh=None, lw=0.5)
    cel(draw, Ell(hx, hy + 2.2 * k, 2.8 * k, 2.1 * k), shade(OG_SKIN, 0.5), sh=None, lw=0.6)
    for s in (-1, 1):
        Ell(hx + s * 1.1 * k, hy + 2.8 * k, 0.65 * k, 0.6 * k).draw(draw, fill=dark)
        Ell(hx + s * 3.4 * k, hy - 0.4 * k, 1.5 * k, 1.25 * k).draw(draw, fill=OG_EYE)
        Ell(hx + s * 3.1 * k, hy - 0.2 * k, 0.65 * k, 0.75 * k).draw(draw, fill=OG_MAW)
    lift = roar * 0.4
    cel(draw, Poly([(hx - 7.2 * k, hy - 4.4 * k - lift), (hx - 3.4 * k, hy - 4.6 * k - lift), (hx, hy - 1.6 * k), (hx + 3.4 * k, hy - 4.6 * k - lift),
                    (hx + 7.2 * k, hy - 4.4 * k - lift), (hx + 6.8 * k, hy - 2.0 * k), (hx + 3.2 * k, hy - 1.4 * k), (hx, hy + 0.2 * k),
                    (hx - 3.2 * k, hy - 1.4 * k), (hx - 6.8 * k, hy - 2.0 * k)]), OG_DARK, sh=None)


def _og_head_side(draw, hx, hy, d, roar=0.0, tilt=0.0, k=1.1):
    """The head in profile: a small bald dome carried forward, the jaw thrust out past the snout with a tusk up
    from its corner, one dark shelf of a brow over a small yellow eye, a jug ear well back."""
    at = frame_at(hx, hy, d * tilt, d, k)
    dark = shade(OG_SKIN, 1.9)
    head = [Poly(at([(-3.0, 0.4), (6.0, 2.0), (9.4, 3.0 + roar * 0.6), (9.8, 5.8 + roar * 1.4), (6.6, 8.2 + roar), (-3.0, 7.6), (-6.0, 3.4)])),
            Poly(at(oval(0.0, -0.8, 6.7, 6.1))), Poly(at(oval(6.6, 0.9, 2.7, 2.3)))]
    (gx, gy), = at([(-2.0, -4.2)])
    if roar > 0.3:
        Poly(at([(2.0, 3.0), (8.8, 3.4), (8.8, 4.4 + roar * 1.4), (2.0, 5.2 + roar)])).draw(draw, fill=OG_MAW)
    mass(draw, head, OG_SKIN, sh=(1.76, 1.6), hi=(0.84, 0.84), gloss=(gx, gy, 2.2, 1.0))
    if roar > 0.3:
        Poly(at([(1.6, 3.2), (8.6, 3.6), (8.4, 4.0 + roar * 1.3), (1.8, 4.6 + roar * 0.9)])).draw(draw, fill=OG_MAW)
        stroke(draw, at([(3.0, 4.2 + roar * 0.7), (7.0, 4.0 + roar * 1.1)]), 1.0, OG_TONGUE)
    else:
        stroke(draw, at([(8.9, 3.9), (5.0, 4.3), (2.0, 3.7)]), 0.9, OG_MAW)
    cel(draw, Poly(at([(5.6, 4.4 + roar * 1.2), (8.2, 4.4 + roar * 1.2), (7.6, 0.0 + roar * 0.8)])), OG_TUSK, sh=None, lw=0.5)
    (nx_, ny_), = at([(7.6, 1.6)])
    Ell(nx_, ny_, 0.7 * k, 0.6 * k).draw(draw, fill=dark)
    (ex, ey), = at([(4.6, -1.1)])
    Ell(ex, ey, 1.5 * k, 1.3 * k).draw(draw, fill=OG_EYE)
    Ell(ex + d * 0.4, ey + 0.1, 0.65 * k, 0.75 * k).draw(draw, fill=OG_MAW)
    cel(draw, Poly(at([(0.2, -4.8 - roar * 0.4), (6.0, -4.0 - roar * 0.3), (7.4, -2.0), (3.6, -1.7), (0.6, -2.4)])), OG_DARK, sh=None)
    for kk in (-2.4, -0.6, 1.0):
        stroke(draw, at([(kk, -6.6), (kk - 1.0, -9.4)]), 0.7, OG_DARK)
    (ax, ay), = at([(-3.4, -0.4)])
    mass(draw, [Poly(oval(ax, ay, 2.9 * k, 4.0 * k))], OG_SKIN, sh=(0.96, 0.96), hi=None, lw=1.17)
    Poly(arc_pts(ax + d * 0.4, ay + 0.2, 1.5, 2.5, 90, 270, 8) if d > 0 else arc_pts(ax + d * 0.4, ay + 0.2, 1.5, 2.5, -90, 90, 8)).draw(draw, fill=dark)
    if d < 0:
        # its left ear is the near one walking left: the gold ring in it
        stroke(draw, arc_pts(ax, ay + 4.2, 1.4, 1.6, 0, 360, 12), 0.9, ink(OG_GOLD))
        stroke(draw, arc_pts(ax, ay + 4.2, 1.4, 1.6, 0, 360, 12), 0.55, OG_GOLD)


def _og_trunk_front(draw, bx, ty, breath, back, jiggle=0.0):
    """The trunk, head-on or from behind: a belly as wide as the tile under two great humps of shoulder."""
    trunk = [Poly(oval(bx, ty, 16.8, 12.8 + breath * 0.6)), Poly(oval(bx - 9.8, ty - 9.6 - breath * 0.4, 9.2, 7.8)),
             Poly(oval(bx + 9.8, ty - 9.6 - breath * 0.4, 9.2, 7.8))]
    if back:
        mass(draw, trunk, OG_SKIN, sh=(2.56, 2.24), hi=(1.12, 1.12), gloss=(bx - 9.0, ty - 13.0, 3.6, 1.4))
        stroke(draw, [(bx + 0.4, ty - 13.0), (bx - 0.4, ty - 4.0), (bx + 0.4, ty + 5.0)], 0.9, ink(OG_SKIN))
        for s in (-1, 1):
            stroke(draw, _bez((bx + s * 4.0, ty - 9.0), (bx + s * 9.0, ty - 6.4), (bx + s * 10.0, ty - 1.4), 5), 0.8, ink(OG_SKIN))
        for (u, v) in ((-7.6, -12.6), (-11.0, -8.4), (6.4, -13.4), (9.6, 2.6), (-6.0, 3.6)):
            Ell(bx + u, ty + v, 1.2, 1.1).draw(draw, fill=shade(OG_SKIN, 1.9))
        return
    belly = Poly(oval(bx + jiggle, ty + 3.0, 12.2, 9.6 + breath * 0.8))
    mass(draw, trunk, OG_SKIN, sh=(2.56, 2.24), hi=(1.12, 1.12), gloss=(bx - 10.0, ty - 13.0, 3.6, 1.4),
         patches=[(belly, OG_BELLY, shade(OG_BELLY, 0.9))])
    Ell(bx + 0.4 + jiggle, ty + 6.4 + breath * 0.4, 1.0, 1.3).draw(draw, fill=shade(OG_BELLY, 2.4))
    for s in (-1, 1):
        stroke(draw, _bez((bx + s * 1.6, ty - 6.4), (bx + s * 6.0, ty - 4.6), (bx + s * 9.8, ty - 7.8), 5), 0.8, ink(OG_SKIN))
    for (u, v) in ((-12.0, -10.0), (11.4, -12.6), (13.4, 3.0)):
        Ell(bx + u, ty + v, 1.1, 1.0).draw(draw, fill=shade(OG_SKIN, 1.9))


def _ogre_front(draw, g, cx, base, back):
    step = g.step
    m = -1.0 if back else 1.0          # its left side: the camera's right head-on, the camera's left from behind
    sink = g.k(0.0, walk=0.0 if g.passing else 1.2) + g.k(0.0, ready=0.4, strike=1.6)
    lean_x = g.k(0.0, walk=-step * 0.8, strike=-m * 2.0)
    bx = cx + lean_x
    ty = base - 24.4 + sink
    breath = g.breath
    # the legs, planted wide; the weight goes over onto one, the other comes up off the ground
    for s in (-1, 1):
        lift = 2.2 if (g.walking and step * s > 0) else 0.0
        lx = cx + s * 7.8
        cel(draw, Limb([(lx - s * 0.6 + lean_x * 0.5, base - 15.0), (lx + s * 0.6, base - 4.2 - lift)], [6.0, 5.2], cap=False), shade(OG_SKIN, 0.9),
            sh=(0.9, 0.0))
        _og_foot(draw, lx + s * 1.2, base - 2.3 - lift, 0, OG_SKIN if not back else shade(OG_SKIN, 0.6), nails=not back)
    flap = g.k(0.0, walk=step * 1.4, strike=-m * 1.6)
    _og_hide(draw, bx - 15.4, bx + 15.4, ty + 3.0, base - 9.0, n=5, flap=flap)
    club_side = -m                     # its right
    head_y = ty - 14.2 + g.k(0.0, 0.2, 0.6, ready=-0.6, strike=2.4)
    roar = g.k(0.0, 0.0, 0.0, ready=1.6, strike=2.2)
    if back and g.ready:
        _og_club(draw, (bx - club_side * 3.0, ty - 25.4), (bx + club_side * 18.6, ty - 23.4), 2.2, 5.4)
    _og_trunk_front(draw, bx, ty, breath, back, jiggle=g.k(0.0, walk=step * 0.6))
    cel(draw, Limb(_bez((bx - 15.6, ty + 5.0), (bx, ty + (16.0 if back else 19.0)), (bx + 15.6, ty + 5.0), 8), 1.8, cap=False), OG_STRAP, sh=None)
    if not back:
        cel(draw, Ell(bx, ty + 12.0, 2.6, 2.4), OG_BONE, sh=(0.5, 0.5), lw=0.7)
        Ell(bx, ty + 12.0, 0.9, 0.9).draw(draw, fill=OG_STRAP)
    sh_free = (bx + m * 14.6, ty - 9.8 - breath * 0.4)
    sh_club = (bx + club_side * 14.6, ty - 9.8 - breath * 0.4)
    if g.ready:
        # the club heaved up over the head in both fists, the head's top showing between the arms
        fists = [(bx + club_side * 4.6, ty - 24.8), (bx - club_side * 3.4, ty - 24.0)]
        _og_face(draw, bx, head_y, roar=roar, back=back)
        if not back:
            # over the crown, before the fists that hold it
            _og_club(draw, (bx - club_side * 3.0, ty - 25.4), (bx + club_side * 18.6, ty - 23.4), 2.2, 5.4)
        for s, f in ((club_side, fists[0]), (-club_side, fists[1])):
            sh_ = sh_club if s == club_side else sh_free
            _og_arm(draw, sh_, (bx + s * 18.0, ty - 16.6), f)
            _og_fist(draw, f[0], f[1], OG_SKIN, 0.9, knuckles=0 if back else 3)
        return
    if g.strike:
        # brought down onto the ground on its right, the arc of the swing, the dust flying; the other fist clenched
        grip = (bx + club_side * 9.6, ty - 2.4)
        tip = (cx + club_side * 17.6, base - 5.6)
        if not back:
            slash(draw, bx + club_side * 2.0, ty - 4.0, 19.0, -90.0 - club_side * 20.0 if club_side < 0 else -70.0,
                  -200.0 if club_side < 0 else 20.0, OG_ARC, width=3.4, rim=OG_DARK)
        _og_face(draw, bx - club_side * 0.6, head_y, roar=roar, back=back)
        _og_arm(draw, sh_free, (bx + m * 19.4, ty + 2.0), (bx + m * 17.4, base - 14.0))
        _og_fist(draw, bx + m * 17.8, base - 11.2, OG_SKIN, 0.96, knuckles=0 if back else 3)
        _og_arm(draw, sh_club, (bx + club_side * 17.6, ty - 1.4), grip)
        _og_club(draw, grip, tip, 2.2, 5.8, end=False)
        _og_fist(draw, grip[0], grip[1], OG_SKIN, 0.94, knuckles=0 if back else 3)
        dust(draw, tip[0] - club_side * 1.6, base - 1.0, 0.9, OG_DUST)
        return
    # standing or walking: the free arm to the knee, the fist swinging against the stride; the club on its shoulder
    a = -step * m * (-1.0 if back else 1.0)
    drop = 1.0 if a > 0 else (-1.6 if a < 0 else 0.0)
    tap = g.k(0.0, 2.0, 4.0)
    pts = _bez((bx + m * 14.6, ty - 9.8), (bx + m * 19.6, ty + 2.0 + drop * 0.5), (bx + m * 18.0, base - 13.4 + drop), 5)
    mass(draw, [Limb(pts, [5.6, 5.9, 6.0, 5.8, 5.4, 5.0], cap0=True)], OG_SKIN, sh=(1.92, 1.44), hi=(0.84, 0.84))
    _og_fist(draw, bx + m * 18.2, base - 10.2 + drop, OG_SKIN, 0.98, knuckles=0 if back else 3)
    if back:
        _og_arm(draw, sh_club, (bx + club_side * 18.8, ty - 4.6), (bx + club_side * 16.8, ty + 2.4 - tap * 0.2))
        _og_face(draw, bx, head_y, back=True)
        _og_club(draw, (bx + club_side * 12.0, ty - 9.0), (bx + club_side * (17.0 - tap * 0.3), ty - 25.6 + tap * 0.3), 2.8, 5.6)
        return
    fist = (bx + club_side * 9.6, ty - 3.6 - tap * 0.15)
    _og_arm(draw, sh_club, (bx + club_side * 18.2, ty + 0.8), fist)
    _og_club(draw, (bx + club_side * 6.4, ty + 1.4), (bx + club_side * (17.2 - tap * 0.4), ty - 25.6 + tap * 0.5), 2.0, 5.6)
    _og_fist(draw, fist[0], fist[1], OG_SKIN, 0.94, knuckles=3)
    _og_face(draw, bx, head_y, roar=g.k(0.0, 0.0, 0.5))


def _ogre_side(draw, g, cx, base, d):
    step = g.step
    sink = g.k(0.0, walk=0.0 if g.passing else 1.2) + g.k(0.0, ready=-0.6, strike=1.8)
    lean = g.k(0.0, ready=-1.6, strike=2.4)
    bx = cx - d * 1.6 + d * lean
    ty = base - 23.4 + sink
    near_club = d > 0
    sw = step * 3.6
    breath = g.breath

    def leg(near):
        s = (-sw if near else sw) * (1.0 if not near_club else -1.0)
        lift = 1.8 if (g.walking and s > 0) else 0.0
        if g.strike:
            s = 3.0 if near else -2.4
        hipx = bx + d * (-1.6 if near else 2.2)
        fx = hipx + d * s
        cel(draw, Limb([(hipx, base - 15.0), (hipx + d * (s * 0.5 + 0.8), base - 8.6), (fx, base - 4.0 - lift)], [5.8, 5.2, 4.6], cap=False),
            shade(OG_SKIN, 0.9 if near else 1.8), sh=(0.9, 0.0))
        _og_foot(draw, fx, base - 2.3 - lift, d, OG_SKIN if near else shade(OG_SKIN, 0.9), nails=near)

    def trunk():
        _og_hide(draw, bx - d * 11.0, bx + d * 12.0, ty + 3.4, base - 8.8, n=4, flap=d * g.k(0.0, walk=step * 1.2, strike=1.6))
        tr = [Poly(oval(bx + d * 2.0, ty + 1.0, 12.8, 12.2 + breath * 0.6)), Poly(oval(bx - d * 3.6, ty - 8.6, 10.6, 9.8))]
        belly = Poly(oval(bx + d * 8.4, ty + 3.0, 8.4, 9.6 + breath * 0.8))
        (gx, gy) = (bx - d * 6.0, ty - 13.0)
        mass(draw, tr, OG_SKIN, sh=(2.4, 2.08), hi=(1.12, 1.12), gloss=(gx, gy, 3.4, 1.4), patches=[(belly, OG_BELLY, shade(OG_BELLY, 0.9))])
        for (u, v) in ((-9.6, -11.0), (-11.4, -6.4), (-7.0, -4.6)):
            Ell(bx + d * u, ty + v, 1.1, 1.0).draw(draw, fill=shade(OG_SKIN, 1.9))
        cel(draw, Limb(_bez((bx - d * 10.6, ty + 4.6), (bx + d * 2.0, ty + 14.8), (bx + d * 14.6, ty + 7.8), 7), 1.7, cap=False), OG_STRAP, sh=None)

    roar = g.k(0.0, ready=1.6, strike=2.0)
    head = (bx + d * 9.2, ty - 14.2 + g.k(0.0, 0.2, 0.6, ready=-1.0, strike=2.2))
    tilt = g.k(0.0, 0.0, -4.0, ready=-10.0, strike=8.0)
    if g.ready or g.strike:
        # both fists on the club: up behind the head, then down onto the ground ahead
        if g.ready:
            grip = (bx - d * 5.0, ty - 21.0)
            tip = (bx - d * 15.4, ty - 24.4)
        else:
            grip = (bx + d * 11.0, ty - 2.0)
            tip = (cx + d * 18.4, base - 5.2)
        if g.strike:
            slash(draw, bx + d * 1.0, ty - 3.0, 17.6, -140.0 if d > 0 else -40.0, 30.0 if d > 0 else -210.0, OG_ARC, width=3.4, rim=OG_DARK)
        _og_arm(draw, (bx + d * 1.6, ty - 10.4), (bx + d * (6.0 if g.strike else -2.0), ty - (4.0 if g.strike else 16.0)), grip,
                shade(OG_SKIN, 1.2))
        leg(False)
        leg(True)
        trunk()
        _og_head_side(draw, head[0], head[1], d, roar, tilt)
        if g.ready:
            _og_club(draw, grip, tip, 2.2, 5.6)
        _og_arm(draw, (bx - d * 2.4, ty - 10.0), (bx + d * (8.4 if g.strike else 2.4), ty - (2.0 if g.strike else 17.0)), grip)
        if g.strike:
            _og_club(draw, grip, tip, 2.2, 5.6)
            dust(draw, tip[0] - d * 2.2, base - 1.0, 0.8, OG_DUST)
        _og_fist(draw, grip[0], grip[1], OG_SKIN, 0.96, ang=d * 20.0)
        return
    sw_arm = sw

    def free_arm(near):
        a = sw_arm if near else -sw_arm
        off = 0.0 if near else 6.0
        col = OG_SKIN if near else shade(OG_SKIN, 1.2)
        wx, wy = bx + d * (4.4 + off + a), base - 13.4 + (0.0 if a <= 0 else -1.0)
        pts = _bez((bx + d * (-1.6 + off * 0.8), ty - 10.4), (bx + d * (5.6 + off + a * 0.4), ty + 0.6), (wx, wy), 5)
        mass(draw, [Limb(pts, [5.4, 5.6, 5.6, 5.4, 5.0, 4.6], cap0=True)], col, sh=(1.92, 1.44), hi=(0.84, 0.84))
        _og_fist(draw, wx + d * 0.8, wy + 3.0, col)

    tap = g.k(0.0, 2.0, 4.0)
    fist = (bx + d * 10.6, ty + 3.2 - tap * 0.15)
    club_grip, club_tip = (bx + d * 14.0, ty + 7.0), (bx - d * (11.4 - tap * 0.3), ty - 24.6 + tap * 0.4)
    if near_club:
        free_arm(False)
    else:
        _og_club(draw, club_grip, club_tip, 2.0, 5.4, far=True)
        _og_fist(draw, fist[0] + d * 2.2, fist[1] - 0.4, shade(OG_SKIN, 1.2), 0.8)
    leg(False)
    leg(True)
    trunk()
    _og_head_side(draw, head[0], head[1], d, g.k(0.0, 0.0, 0.5), tilt)
    if near_club:
        _og_club(draw, club_grip, club_tip, 2.0, 5.4)
        _og_arm(draw, (bx - d * 2.4, ty - 10.4), (bx - d * 1.0, ty + 3.6), fist)
        _og_fist(draw, fist[0], fist[1], OG_SKIN, 0.92)
    else:
        free_arm(True)


def draw_mob_ogre(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _ogre_side(draw, g, cx, base, d)
    else:
        _ogre_front(draw, g, cx, base, back)


MOB_CITADEL_DRAW_FUNCTIONS = {
    'mob_scarecrow': draw_mob_scarecrow,
    'mob_goose': draw_mob_goose,
    'mob_badger': draw_mob_badger,
    'mob_ogre': draw_mob_ogre,
}


def main():
    for name, draw_func in MOB_CITADEL_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
