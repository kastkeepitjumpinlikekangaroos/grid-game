#!/usr/bin/env python3
"""The mobs of the Archipelago's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, the Reef Crab, which is in generate_mobs_north.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, each made to hold on the ground of its own land and to be nobody in the roster, nor
the red crab of the reef beside them:

- the Panther, of the jungle, fast and light: low and long, black with a blue-violet sheen along
  its back, a small round-eared head carried under its shoulder blades, two yellow eyes, a long
  tail held in a curve. It lopes: stretched out, then gathered under an arched back;
- the Mudskipper, of the tide flats, fast and light: a small olive-brown fish out of the water,
  propped on two fins like arms, a blunt head with two gold eyes standing on top of it, a wide
  down-turned mouth, a tall teal sail of a fin spotted pale, its tail dragging behind. It skips;
- the Monitor Lizard, of the grassy dunes, slow and heavy: as wide as its tile and flat to the
  ground, dark grey-green banded with yellow speckle, splayed legs with long dark claws, a thick
  tail curled round beside it, a flat head, a pale loose throat, a short forked tongue;
- the Bull Seal, of the coves, slow and heavy: an elephant seal reared up on its fore-flippers, a
  slab of slate grey-brown blubber as tall as the frame tapering to its tail flippers, a paler
  chest, a scarred neck in rolls, a drooping nose over two short tusks. It heaves, roaring.

None of the four has the roster's big eye (`ms_eye`): a cat's slit in yellow, a gold ball in a
turret of skin, a small amber bead under a brow, a small dark bead in a fold.

    python3 scripts/generate_mobs_archipelago.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    TOOTH, Ell, Limb, Poly, arc_pts, bez as _bez, blob, cel, clipped, creature_setup as _setup,
    generate_character, ink, lit, mix, shade, stroke,
)

STILL = (0, 0, 0, 0)


class _Band(object):
    """A region for `blob` and `cel`: the band of a mass that a copy of it moved by `by` no longer
    covers. By (1.6, 1.6) it is the lit rim along the upper left, by (0, -1.6) the strip along its
    lower edge, by (0, 1.6) the one along its top."""

    def __init__(self, shapes, by):
        self.shapes, self.by = shapes, by

    def draw(self, d, fill=None, outline=None, width=1):
        band = d.sub()
        for s in self.shapes:
            s.draw(band, fill=fill)
        for s in self.shapes:
            s.shift(self.by[0], self.by[1]).draw(band, fill=(0, 0, 0, 0))
        d.merge(band)


class _MarkShade(object):
    """A region: the shadow band of a mass (what a copy moved up and left by `sh` leaves
    uncovered) where it crosses `mark`."""

    def __init__(self, shapes, sh, mark):
        self.shapes, self.sh, self.mark = shapes, sh, mark

    def draw(self, d, fill=None, outline=None, width=1):
        band, clip = d.sub(), d.sub()
        for s in self.shapes:
            s.draw(band, fill=fill)
        for s in self.shapes:
            s.shift(-self.sh[0], -self.sh[1]).draw(band, fill=(0, 0, 0, 0))
        self.mark.draw(clip, fill=fill)
        d.merge(band, clip=clip)


def _marks(shapes, marks, sh=(1.2, 1.2)):
    """Regions for a mass of `shapes` shaded by `sh`: each (shape, colour) marking on it, and that
    colour's own shadow tone where the mass's shadow band crosses it (a region is laid flat over
    the shading, so a marking on the shadow side would otherwise come out unshaded)."""
    out = []
    for mark, col in marks:
        out += [(mark, col), (_MarkShade(shapes, sh, mark), shade(col))]
    return out


def _cubic(p0, p1, p2, p3, n=9):
    """Points along a curve from p0 to p3 pulled toward p1 and then p2: a tail's S."""
    out = []
    for i in range(n + 1):
        t = i / float(n)
        a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + e * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + e * p3[1]))
    return out


def _taper(n, w0, w1):
    return [w0 + (w1 - w0) * i / float(n - 1) for i in range(n)]


def _claws(draw, px, py, pts, col=TOOTH, w=1.0):
    """Claws rooted behind a foot at (px, py): each of `pts` is (root offset, tip offset). Drawn
    before the foot, so they come out of it. No ink line: a claw this thin would be all line."""
    for (rx, ry), (tx, ty) in pts:
        nx, ny = -(ty - ry), tx - rx
        ln = math.hypot(nx, ny) or 1.0
        nx, ny = nx / ln * w, ny / ln * w
        Poly([(px + rx + nx, py + ry + ny), (px + rx - nx, py + ry - ny), (px + tx, py + ty)]).draw(draw, fill=col)


def _dots(pts, col, r=1.0):
    return [(Ell(x, y, r, r * 0.9), col) for (x, y) in pts]


# ===================================================================
# PANTHER -- the Archipelago's jungle: a black panther, low and long, a blue-violet sheen along
# its back, a small round-eared head under its shoulder blades, yellow eyes, a long curved tail
# ===================================================================

# Black on bright grass is the easy part; the hard one is that three darks are one blob, so it is
# two tones and a light: the coat, its shadow side, and a sheen (the blue-violet a black coat
# throws back) laid as a hard band along everything's upper edge and as a crescent on the shoulder
# and the haunch. Kept apart from the Wolf and the Jackal by having no muzzle to speak of, round
# ears, a tail as long as its body, and by how it carries its head: lower than its shoulders.
PAN = (40, 38, 66)
PAN_DK = (25, 23, 44)
PAN_SHEEN = (100, 104, 188)
PAN_MUZZLE = (78, 74, 118)
PAN_NOSE = (204, 122, 152)
PAN_EAR_IN = (128, 96, 150)
PAN_EYE = (255, 224, 52)
PAN_PUPIL = (22, 18, 34)
PAN_INK = ink(PAN)


def _pan_eye(draw, ex, ey, s, k=1.0):
    """A cat's eye: a yellow almond, its outer corner (on the side `s`) the higher, a slit for a
    pupil. Not the roster's big eye: this is an animal."""
    Poly([(ex - s * 2.3 * k, ey + 0.8 * k), (ex - s * 0.9 * k, ey - 1.0 * k), (ex + s * 1.0 * k, ey - 1.5 * k), (ex + s * 2.5 * k, ey - 1.2 * k),
          (ex + s * 1.3 * k, ey + 0.9 * k), (ex - s * 0.6 * k, ey + 1.3 * k)]).draw(draw, fill=PAN_EYE)
    Ell(ex + s * 0.2 * k, ey - 0.1 * k, 0.55 * k, 1.3 * k).draw(draw, fill=PAN_PUPIL)


def _pan_tail(draw, pts, col=PAN):
    cel(draw, Limb(pts, _taper(len(pts), 2.2, 1.6)), col, sh=(0.7, 0.7), tone=PAN_DK, hi=(0.5, 0.9), hi_tone=PAN_SHEEN)


def _pan_paw(draw, x, y, d=0, r=2.6, far=False):
    cel(draw, Ell(x + d * 0.9, y, r, r * 0.66), PAN_DK if far else PAN, sh=(0.0, 0.5), tone=PAN_DK)


def _pan_crescent(x, y, rx, ry, thick=1.5, a0=195, a1=285):
    return Poly(arc_pts(x, y, rx, ry, a0, a1, 10) + arc_pts(x, y, rx - thick, ry - thick, a1, a0, 10))


def _pan_head_side(draw, hx, hy, d):
    cel(draw, Ell(hx + d * 0.8, hy - 4.2, 2.0, 2.2), PAN_DK, sh=None)
    skull = [Ell(hx, hy, 5.0, 4.5), Ell(hx + d * 3.5, hy + 1.3, 3.1, 2.7), Ell(hx + d * 1.2, hy + 2.4, 3.8, 2.6)]
    blob(draw, skull, PAN, sh=(1.0, 1.0), tone=PAN_DK,
         regions=[(Ell(hx + d * 4.6, hy + 2.2, 2.6, 1.9), PAN_MUZZLE), (_Band(skull, (0.5, 1.2)), PAN_SHEEN)])
    Ell(hx + d * 6.3, hy + 0.6, 1.1, 0.95).draw(draw, fill=PAN_NOSE)
    stroke(draw, [(hx + d * 6.2, hy + 2.2), (hx + d * 4.2, hy + 3.0), (hx + d * 2.6, hy + 2.6)], 0.6, PAN_INK)
    _pan_eye(draw, hx + d * 2.5, hy - 0.5, -d)
    cel(draw, Ell(hx - d * 2.3, hy - 3.9, 2.5, 2.6), PAN, sh=(0.5, 0.5), tone=PAN_DK)
    Ell(hx - d * 2.1, hy - 3.6, 1.3, 1.5).draw(draw, fill=PAN_EAR_IN)


def _pan_side(draw, cx, base, d, ph):
    # the lope in profile: stand, stretch out (forelegs reaching, hind legs kicked back, the head
    # and the tail level with the back), stand, gather (all four under an arched back, the
    # shoulder blade standing, the tail thrown up)
    stretch, gather = ph > 0, ph < 0
    bx = cx - d * 0.6

    def F(u, v):
        return (bx + d * u, base - v)

    low = 1.2 if stretch else 0.0
    arch = 1.8 if gather else 0.0
    blade = 1.8 if gather else (-0.4 if stretch else 0.6)
    if stretch:
        hx, hy = F(17.0, 14.6)
        _pan_tail(draw, _cubic(F(-13.0, 13.4), F(-18.0, 16.0), F(-19.6, 10.0), F(-21.6, 14.8)))
    elif gather:
        hx, hy = F(15.6, 17.6)
        _pan_tail(draw, _cubic(F(-12.6, 15.4), F(-20.4, 15.0), F(-22.2, 22.0), F(-16.6, 24.4)))
    else:
        hx, hy = F(16.4, 16.2)
        _pan_tail(draw, _cubic(F(-13.4, 14.4), F(-19.6, 15.0), F(-16.0, 3.6), F(-21.6, 7.6)))
    for near in (False, True):
        # the far pair stand a little ahead and higher up the screen, so all four show at a stand
        off, up = (0.0, 0.0) if near else (2.0, 0.9)
        col = PAN if near else PAN_DK
        f0, h0 = 7.0 + off, -9.0 + off
        if stretch:
            fore = [F(f0, 12.0 - low), F(f0 + 4.0, 8.0 + up), F(f0 + 7.4, 4.4 + up)]
            hind = [F(h0, 12.0 - low), F(h0 - 4.4, 7.4 + up), F(h0 - 7.2, 2.4 + up)]
        elif gather:
            fore = [F(f0, 12.4), F(f0 - 0.6, 6.8 + up), F(f0 - 3.6, 2.0 + up)]
            hind = [F(h0, 12.0), F(h0 + 1.6, 7.2 + up), F(h0 + 5.6, 3.0 + up)]
        else:
            fore = [F(f0, 12.2), F(f0 + 0.3, 6.4 + up), F(f0, 2.0 + up)]
            hind = [F(h0, 12.0), F(h0 - 2.0, 6.6 + up), F(h0 - 0.6, 2.0 + up)]
        for pts, w in ((hind, [3.5, 2.4, 2.0]), (fore, [3.0, 2.3, 2.0])):
            cel(draw, Limb(pts, w), col, sh=(0.6, 0.0), tone=PAN_DK)
            _pan_paw(draw, pts[-1][0], pts[-1][1] + 0.6, d, far=not near)
    body = [Ell(*F(-1.0, 13.6 - low + arch * 0.7), 11.6, 4.8), Ell(*F(7.0, 14.2 - low), 5.6, 5.8), Ell(*F(-9.0, 13.6 - low + arch * 0.3), 5.8, 6.0),
            Ell(*F(6.0, 18.0 - low + blade), 4.2, 2.8), Limb([F(8.4, 15.6 - low), (hx - d * 2.4, hy + 1.2)], [4.6, 3.6], cap=False)]
    sx, sy = F(6.6, 14.4 - low)
    qx, qy = F(-9.2, 13.8 - low + arch * 0.3)
    blob(draw, body, PAN, sh=(1.2, 1.2), tone=PAN_DK,
         regions=[(_Band(body, (0.5, 1.5)), PAN_SHEEN), (_pan_crescent(sx, sy, 4.6, 4.6), PAN_SHEEN), (_pan_crescent(qx, qy, 4.8, 4.8), PAN_SHEEN)])
    _pan_head_side(draw, hx, hy, d)


def draw_mob_panther(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _pan_side(draw, cx, base, d, ph)
        return
    wag = float(ph)

    def G(u, v):
        return (cx + u, base - v)

    if back:
        # going away: the hams and the hind paws nearest, the back narrowing to the shoulder
        # blades (which work, one up and one down), the small head beyond them, and the tail
        # standing in a hook to one side
        hy = base - 17.6
        for s in (-1, 1):
            cel(draw, Ell(cx + s * 5.0, hy - 4.4, 2.5, 2.6), PAN_DK, sh=None)
        cel(draw, Ell(cx, hy, 6.6, 5.2), PAN_DK, sh=None, hi=(0.5, 1.0), hi_tone=PAN)
        for s in (-1, 1):
            lift = 1.2 if ph * s < 0 else 0.0
            cel(draw, Limb([G(s * 8.2, 10.0), G(s * 8.8, 5.0 + lift)], [2.3, 2.0]), PAN_DK, sh=None)
            _pan_paw(draw, cx + s * 8.8, base - 4.2 - lift, r=2.3, far=True)
        sho = [Ell(*G(0.0, 15.4), 9.0, 6.4)] + [Ell(*G(s * 5.4, 18.6 + ph * s * 1.4), 4.8, 4.0) for s in (-1, 1)]
        blob(draw, sho, PAN, sh=(1.2, 1.0), tone=PAN_DK, regions=[(_Band(sho, (0.6, 1.5)), PAN_SHEEN)])
        _pan_tail(draw, _cubic(G(2.0, 12.0), G(15.0 + wag, 7.0), G(17.0 + wag, 20.0), G(10.0 + wag * 1.6, 25.0)))
        for s in (-1, 1):
            lift = 1.4 if ph * s > 0 else 0.0
            cel(draw, Limb([G(s * 6.4, 8.0), G(s * 6.6, 2.6 + lift)], [3.2, 2.6]), PAN, sh=(0.6, 0.0), tone=PAN_DK)
            _pan_paw(draw, cx + s * 6.6, base - 1.5 - lift, r=3.0)
        rump = [Ell(*G(0.0, 11.0), 10.2, 7.4), Ell(*G(-5.8, 8.6), 5.2, 5.6), Ell(*G(5.8, 8.6), 5.2, 5.6)]
        blob(draw, rump, PAN, sh=(1.2, 1.2), tone=PAN_DK,
             regions=[(_Band(rump, (0.6, 1.5)), PAN_SHEEN), (Limb([G(0.0, 17.6), G(0.0, 11.6)], [1.1, 0.6]), PAN_SHEEN)])
        stroke(draw, [G(0.0, 8.6), G(0.0, 4.4)], 0.7, PAN_INK)
        return
    # coming at the camera: a stalk. The head low and biggest, the shoulder blades standing over
    # it and working, the haunches beyond, the tail up in a hook behind
    _pan_tail(draw, _cubic(G(4.0, 13.0), G(16.0, 11.0), G(16.0 + wag, 23.0), G(9.4 + wag * 1.6, 26.0)))
    for s in (-1, 1):
        lift = 1.2 if ph * s > 0 else 0.0
        cel(draw, Limb([G(s * 8.2, 9.0), G(s * 8.8, 4.8 + lift)], [2.3, 2.0]), PAN_DK, sh=None)
        _pan_paw(draw, cx + s * 8.8, base - 4.0 - lift, r=2.3, far=True)
        cel(draw, Ell(*G(s * 7.4, 11.6), 4.4, 5.6), PAN_DK, sh=None, hi=(0.5, 1.0), hi_tone=PAN)
    sho = [Ell(*G(0.0, 15.0), 10.4, 7.0)] + [Ell(*G(s * 6.2, 19.4 + ph * s * 1.4), 4.9, 3.9) for s in (-1, 1)]
    blob(draw, sho, PAN, sh=(1.2, 1.0), tone=PAN_DK, regions=[(_Band(sho, (0.6, 1.6)), PAN_SHEEN)])
    for s in (-1, 1):
        fwd = ph * s
        lift = 1.6 if fwd < 0 else 0.0
        cel(draw, Limb([G(s * 5.6, 10.0), G(s * 5.6, 2.6 + lift)], [3.0, 2.6]), PAN, sh=(0.6, 0.0), tone=PAN_DK)
        _pan_paw(draw, cx + s * 5.6, base - 1.5 - lift, r=3.1)
    hx, hy = cx, base - 12.4 + abs(ph) * 0.6
    for s in (-1, 1):
        cel(draw, Ell(hx + s * 6.0, hy - 5.2, 2.9, 3.0), PAN, sh=(0.5, 0.5), tone=PAN_DK)
        Ell(hx + s * 6.0, hy - 4.8, 1.6, 1.8).draw(draw, fill=PAN_EAR_IN)
    skull = [Ell(hx, hy, 8.0, 6.6), Ell(hx - 5.0, hy + 2.6, 3.6, 3.2), Ell(hx + 5.0, hy + 2.6, 3.6, 3.2)]
    blob(draw, skull, PAN, sh=(1.1, 1.0), tone=PAN_DK,
         regions=[(Ell(hx, hy + 3.6, 4.2, 3.0), PAN_MUZZLE), (_Band(skull, (0.6, 1.4)), PAN_SHEEN)])
    Poly([(hx - 1.5, hy + 1.5), (hx + 1.5, hy + 1.5), (hx, hy + 3.1)]).draw(draw, fill=PAN_NOSE)
    stroke(draw, [(hx - 2.6, hy + 4.6), (hx - 1.2, hy + 5.2), (hx, hy + 4.2), (hx + 1.2, hy + 5.2), (hx + 2.6, hy + 4.6)], 0.6, PAN_INK)
    stroke(draw, [(hx, hy + 3.0), (hx, hy + 4.2)], 0.6, PAN_INK)
    for s in (-1, 1):
        _pan_eye(draw, hx + s * 3.9, hy - 0.4, s, 1.1)


# ===================================================================
# MUDSKIPPER -- the Archipelago's tide flats: a fish out of water, propped on two fins like arms,
# gold eyes on top of a blunt head, a wide down-turned mouth, a tall spotted sail of a fin
# ===================================================================

# Its ground is pale sand, so the fish is the dark of wet mud (olive-brown, cream only underneath,
# inside its own line) and its fins are what is seen first: a sail of deep teal spotted pale, the
# same teal in the fans of its two arm-fins and its tail, and in spots along its flank. The eyes
# stand on the head in turrets of its own skin, gold with a round dark pupil: the Reef Crab's are
# white balls on red stalks, and nothing else of this is a crab's (long where that is wide, brown
# where it is red, a fin where it has claws). It skips: up off the mud on straight arms, then down
# with the arms reached out ahead.
MUD = (106, 92, 58)
MUD_DK = (74, 62, 54)
MUD_BELLY = (238, 218, 164)
MUD_SPOT = (72, 210, 196)
MUD_FIN = (36, 132, 150)
MUD_FIN_DK = (26, 86, 116)
MUD_FIN_SPOT = (158, 244, 222)
MUD_EYE = (252, 206, 72)
MUD_PUPIL = (36, 26, 40)
MUD_MOUTH = (52, 36, 44)


def _mud_fan(draw, pts, rays, far=False):
    """A fin's fan: the membrane, and its rays from the root (`rays` are (root, tip) pairs)."""
    cel(draw, Poly(pts), shade(MUD_FIN, 0.8) if far else MUD_FIN, sh=(0.7, 0.7))
    for a, b in rays:
        stroke(draw, [a, b], 0.6, MUD_FIN_DK)


def _mud_eye(draw, x, y, look=(0.0, 0.0), k=1.0, far=False, back=False):
    """An eye in its turret: a dome of the fish's own skin, a gold ball looking out of it, a round
    dark pupil. From behind, the dome alone."""
    cel(draw, Ell(x, y, 3.6 * k, 3.7 * k), shade(MUD, 0.7) if far else MUD, sh=(0.7, 0.7))
    if back:
        return
    bx, by = x + look[0] * 0.6 * k, y + 0.3 * k + look[1] * 0.4 * k
    Ell(bx, by, 2.5 * k, 2.6 * k).draw(draw, fill=shade(MUD_EYE, 0.6) if far else MUD_EYE)
    Ell(bx + look[0] * 0.7 * k, by + look[1] * 0.5 * k, 1.4 * k, 1.7 * k).draw(draw, fill=MUD_PUPIL)
    Ell(bx + look[0] * 0.7 * k - 0.5 * k, by - 0.7 * k, 0.5 * k, 0.5 * k).draw(draw, fill=(255, 255, 255))


def _mud_sail(draw, root0, root1, tips, spots, lean=0.0):
    """The first dorsal fin: `tips` are its rays' ends from front to back (each leaned by `lean`),
    the membrane cut in a little between them; pale spots; a ray to each tip."""
    tips = [(x + lean, y) for (x, y) in tips]
    pts = [root0]
    for i, t in enumerate(tips):
        pts.append(t)
        if i + 1 < len(tips):
            n = tips[i + 1]
            mx, my = (t[0] + n[0]) / 2.0, (t[1] + n[1]) / 2.0
            bx, by = (root0[0] + root1[0]) / 2.0, (root0[1] + root1[1]) / 2.0
            pts.append((mx + (bx - mx) * 0.12, my + (by - my) * 0.12))
    pts.append(root1)
    fin = Poly(pts)
    cel(draw, fin, MUD_FIN, sh=(0.9, 0.9), regions=_marks([fin], [(Ell(x + lean * 0.6, y, r, r), MUD_FIN_SPOT) for (x, y, r) in spots], (0.9, 0.9)))
    n = len(tips)
    for i, t in enumerate(tips):
        f = i / float(n - 1)
        r = (root0[0] + (root1[0] - root0[0]) * f, root0[1] + (root1[1] - root0[1]) * f)
        stroke(draw, [(r[0] + (t[0] - r[0]) * 0.25, r[1] + (t[1] - r[1]) * 0.25), (r[0] + (t[0] - r[0]) * 0.92, r[1] + (t[1] - r[1]) * 0.92)], 0.5, MUD_FIN_DK)


def _mud_side(draw, cx, base, d, ph):
    hop, land = ph > 0, ph < 0
    bx = cx + d * 1.0
    up = 2.6 if hop else 0.0             # the whole fish off the mud
    rear = 2.0 if hop else (-1.4 if land else 0.0)      # how far the head is thrown up
    flick = 2.4 if hop else (0.0 if land else 0.0)      # and the tail

    def F(u, v):
        return (bx + d * u, base - v - up)

    def Gd(u, v):
        return (bx + d * u, base - v)

    def arm(far):
        off, lift = (2.6, 0.9) if far else (0.0, 0.0)
        sh_pt = F(7.6 + off, 6.6 + rear * 0.6)
        if hop:
            elbow, hand = Gd(8.8 + off, 4.4 + lift), Gd(9.6 + off, 1.5 + lift)
        elif land:
            elbow, hand = Gd(11.4 + off, 4.2 + lift), Gd(13.6 + off, 1.5 + lift)
        else:
            elbow, hand = Gd(9.8 + off, 3.8 + lift), Gd(11.6 + off, 1.5 + lift)
        hu, hv = (hand[0] - bx) * d, base - hand[1]
        _mud_fan(draw, [Gd(hu - 1.4, hv + 1.5), Gd(hu + 2.6, hv + 2.2), Gd(hu + 4.8, hv + 0.8), Gd(hu + 4.6, hv - 1.3), Gd(hu - 1.4, hv - 1.5)],
                 [(Gd(hu - 0.4, hv + 0.2), Gd(hu + 3.4, hv + 1.2)), (Gd(hu - 0.4, hv - 0.4), Gd(hu + 3.8, hv - 0.5))], far)
        cel(draw, Limb([sh_pt, elbow, hand], [2.8, 2.4, 2.0]), MUD_DK if far else shade(MUD, 0.4), sh=(0.6, 0.4))

    arm(True)
    _mud_eye(draw, *F(14.0, 16.0 + rear), look=(d, 0.0), k=0.86, far=True)
    t = flick
    _mud_fan(draw, [F(-12.0, 5.4 + t * 0.6), F(-19.4, 8.8 + t * 1.5), F(-21.0, 4.6 + t * 1.5), F(-19.6, 0.9 + t * 1.5), F(-12.0, 1.6 + t * 0.6)],
             [(F(-13.5, 3.6 + t * 0.7), F(-19.0, 6.6 + t * 1.5)), (F(-13.5, 3.2 + t * 0.7), F(-19.2, 2.8 + t * 1.5))])
    # the second dorsal fin, low along the tail
    _mud_fan(draw, [F(-6.4, 7.4), F(-8.6, 11.4), F(-13.6, 8.8 + t * 0.5), F(-14.6, 4.6 + t * 0.6)], [(F(-8.4, 7.4), F(-9.6, 10.2)), (F(-11.0, 6.4), F(-12.8, 8.4))])
    sway = -ph * 1.2 * d
    _mud_sail(draw, F(6.4, 13.4 + rear), F(-6.0, 7.6 + rear * 0.3),
              [F(7.0, 22.8 + rear), F(3.4, 25.2 + rear), F(-0.6, 24.0 + rear), F(-4.6, 20.4 + rear * 0.7), F(-8.2, 14.4 + rear * 0.5)],
              [F(3.6, 19.4 + rear) + (1.4,), F(-0.4, 17.4 + rear) + (1.5,), F(-3.6, 14.4 + rear * 0.6) + (1.3,), F(1.6, 22.2 + rear) + (1.0,), F(-5.4, 17.6 + rear * 0.6) + (1.0,)],
              lean=sway)
    hx, hy = F(11.0, 9.6 + rear)
    body = [Ell(hx, hy, 7.4, 6.2), Limb([F(9.0, 9.2 + rear), F(1.5, 7.2 + rear * 0.5), F(-6.5, 4.8 + t * 0.2), F(-13.5, 3.4 + t * 0.7)], [6.0, 5.3, 3.9, 2.5], cap=False)]
    belly = Poly([F(19.5, 8.0 + rear), F(15.0, 6.4 + rear), F(10.0, 5.6 + rear * 0.9), F(3.0, 4.6 + rear * 0.5), F(-5.0, 3.0 + t * 0.2), F(-14.0, 2.4 + t * 0.7),
                  F(-14.0, -4.0), F(19.5, -4.0)])
    spots = _dots([F(5.4, 10.6 + rear * 0.8), F(1.2, 8.6 + rear * 0.5), F(-3.4, 7.0 + rear * 0.2), F(-8.0, 5.6 + t * 0.3), F(13.6, 11.6 + rear), F(8.4, 12.6 + rear)],
                  MUD_SPOT, 1.2)
    blob(draw, body, MUD, sh=(1.2, 1.2), regions=_marks(body, [(belly, MUD_BELLY)] + spots, (1.2, 1.2)))
    # the mouth: wide, its corner drawn down
    stroke(draw, [F(18.3, 9.6 + rear), F(17.4, 7.8 + rear), F(15.2, 6.4 + rear), F(12.4, 5.4 + rear)], 0.9, MUD_MOUTH)
    stroke(draw, _bez(F(6.6, 12.6 + rear * 0.9), F(4.8, 9.2 + rear * 0.7), F(6.4, 5.6 + rear * 0.6), 5), 0.6, ink(MUD))
    _mud_eye(draw, *F(10.2, 15.4 + rear), look=(d, 0.0))
    arm(False)


def draw_mob_mudskipper(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _mud_side(draw, cx, base, d, ph)
        return
    hop, land = ph > 0, ph < 0
    up = 2.4 if hop else 0.0
    wag = float(ph)

    def G(u, v):
        return (cx + u, base - v - up)

    def Gd(u, v):
        return (cx + u, base - v)

    def arm(s, far=False):
        lift = 0.8 if far else 0.0
        sh_pt = G(s * 6.6, 6.8 + lift)
        if hop:
            elbow, hx, hv = Gd(s * 9.6, 5.4 + lift), 10.2, 1.5 + lift
        elif land:
            elbow, hx, hv = Gd(s * 12.6, 5.2 + lift), 14.4, 1.5 + lift
        else:
            elbow, hx, hv = Gd(s * 11.4, 5.6 + lift), 12.6, 1.5 + lift
        _mud_fan(draw, [Gd(s * (hx - 1.4), hv + 1.5), Gd(s * (hx + 3.0), hv + 2.4), Gd(s * (hx + 5.2), hv + 0.8), Gd(s * (hx + 4.4), hv - 1.3), Gd(s * (hx - 1.4), hv - 1.5)],
                 [(Gd(s * (hx - 0.2), hv + 0.2), Gd(s * (hx + 3.6), hv + 1.2)), (Gd(s * (hx - 0.2), hv - 0.4), Gd(s * (hx + 3.6), hv - 0.4))], far)
        cel(draw, Limb([sh_pt, elbow, Gd(s * hx, hv)], [2.8, 2.5, 2.1]), MUD_DK if far else shade(MUD, 0.4), sh=(0.6, 0.4))

    if back:
        # skipping away: the tail nearest, dragging toward the camera, the back narrowing up to
        # the head and the backs of its two turrets, the sail standing along the spine
        for s in (-1, 1):
            arm(s, far=True)
            _mud_eye(draw, *G(s * 4.2, 17.0), back=True, k=0.92)
        cel(draw, Ell(*G(0.0, 11.6), 8.8, 6.2), shade(MUD, 0.5), sh=(1.0, 1.0))
        w = wag * 1.6
        _mud_fan(draw, [G(1.4 + w, 4.4), G(8.6 + w * 1.4, 6.0), G(10.6 + w * 1.4, 2.8), G(8.6 + w * 1.4, -0.2), G(1.8 + w, 0.4)],
                 [(G(3.0 + w, 2.8), G(8.4 + w * 1.4, 4.4)), (G(3.0 + w, 2.2), G(8.4 + w * 1.4, 1.4))])
        body = [Ell(*G(0.0, 9.6), 7.4, 5.6), Limb([G(0.0, 9.0), G(0.8 + w * 0.4, 5.2), G(3.0 + w, 2.6)], [6.6, 4.8, 2.6], cap=False)]
        spots = _dots([G(-3.6, 11.4), G(3.8, 10.4), G(-2.2, 7.0), G(2.8, 5.6 + 0.0)], MUD_SPOT, 1.2)
        blob(draw, body, MUD, sh=(1.2, 1.2), regions=_marks(body, spots, (1.2, 1.2)))
        _mud_sail(draw, G(-2.4, 11.0), G(2.8, 9.0), [G(-2.6, 21.4), G(-0.4, 24.6), G(1.8, 23.0), G(3.4, 19.6), G(4.2, 14.6)],
                  [G(0.2, 19.8) + (1.3,), G(1.6, 15.6) + (1.3,), G(-0.6, 14.0) + (1.0,)], lean=-wag * 1.0)
        return
    # skipping at the camera: the blunt head is most of it, its two turrets on top, the frown
    # from cheek to cheek, cream under it; the arm-fins elbow out either side, the sail stands
    # behind between the eyes, and the tail trails off to one side
    w = wag * 1.2
    _mud_fan(draw, [G(8.0, 6.6), G(15.0 + w, 10.4), G(17.4 + w, 7.0), G(15.6 + w, 3.4), G(8.0, 3.8)],
             [(G(10.0, 5.6), G(15.0 + w, 8.4)), (G(10.0, 5.0), G(15.2 + w, 5.2))])
    cel(draw, Limb([G(0.0, 9.4), G(6.0, 7.6), G(10.6, 5.4)], [6.0, 4.4, 2.6], cap=False), shade(MUD, 0.8), sh=(0.8, 0.8))
    _mud_sail(draw, G(-3.2, 12.0), G(4.0, 12.0), [G(-3.0, 21.6), G(-0.4, 25.0), G(2.2, 23.6), G(4.4, 20.0), G(5.6, 15.4)],
              [G(0.0, 20.4) + (1.3,), G(2.4, 17.4) + (1.3,)], lean=-wag * 1.0)
    for s in (-1, 1):
        arm(s)
    squash = 0.5 if land else 0.0
    head = [Ell(*G(0.0, 8.4 - squash), 9.6 + squash, 7.0 - squash)]
    frown = _bez(G(-8.4, 5.6 - squash), G(0.0, 10.6 - squash), G(8.4, 5.6 - squash), 8)
    belly = Poly(frown + [G(13.0, -4.0), G(-13.0, -4.0)])
    spots = _dots([G(-6.4, 11.6), G(6.6, 11.2), G(0.4, 12.4), G(-8.0, 8.6), G(8.0, 8.2)], MUD_SPOT, 1.2)
    blob(draw, head, MUD, sh=(1.2, 1.2), regions=_marks(head, [(belly, MUD_BELLY)] + spots, (1.2, 1.2)))
    stroke(draw, frown, 0.9, MUD_MOUTH)
    for s in (-1, 1):
        _mud_eye(draw, *G(s * 4.5, 15.2 - squash), look=(s * 0.3, 0.2), k=1.04)


# ===================================================================
# MONITOR LIZARD -- the Archipelago's grassy dunes: a komodo as wide as its tile and flat to the
# ground, dark grey-green banded in yellow speckle, splayed legs with long claws, a thick tail
# curled round, a flat head over a pale loose throat, a short forked tongue
# ===================================================================

# Grey before it is green, and dark: it lives on golden sand and on grass, and a green lizard on
# grass is the grass. The yellow is only its speckle, in bands across the back and down the tail;
# the claws are dark, since pale ones are lost on sand. Nothing of the roster's Chameleon in it:
# that one is bright green, tall on thin legs under a crest, with two great round eyes and its
# tail in a coil; this is a slab on bowed legs with an eye that is a bead under a brow. The tongue
# is short, and flicks down, not out: nothing reaches past the tile.
MON = (72, 86, 82)
MON_DK = (48, 58, 66)
MON_BELLY = (182, 174, 128)
MON_SPECK = (240, 212, 92)
MON_TONGUE = (242, 96, 120)
MON_CLAW = (38, 36, 50)
MON_EYE = (255, 180, 60)
MON_INK = ink(MON)


def _mon_tongue(draw, root, tip, fork):
    """The tongue from `root` to `tip`, splitting there into two points `fork` either side."""
    (rx, ry), (tx, ty) = root, tip
    ln = math.hypot(tx - rx, ty - ry) or 1.0
    ux, uy = (tx - rx) / ln, (ty - ry) / ln
    stroke(draw, [root, tip], 1.3, MON_TONGUE)
    for s in (-1, 1):
        stroke(draw, [tip, (tx + ux * fork * 1.2 - uy * s * fork, ty + uy * fork * 1.2 + ux * s * fork)], 0.9, MON_TONGUE)


def _mon_tail(draw, pts, widths, specks, col=MON):
    tail = Limb(pts, widths)
    cel(draw, tail, col, sh=(1.0, 1.0), regions=_marks([tail], _dots(specks, MON_SPECK, 0.95), (1.0, 1.0)))


def _mon_side(draw, cx, base, d, ph):
    # lumbering in profile: the back a long low line from the brow to the root of the tail, the
    # belly a hand off the ground, the legs bowed out and moved in diagonal pairs; the tail goes
    # back, turns, and lies along the ground toward its feet
    bx = cx - d * 0.4
    hd = -1.0 * abs(ph)          # the head swings low as a foot comes down

    def F(u, v):
        return (bx + d * u, base - v)

    def foot(x, y, far):
        _claws(draw, x, y, [((d * (3.0 - k * 1.0), 0.3 + k * 0.35), (d * (6.0 - k * 1.3), 1.5)) for k in (0, 1, 2)], MON_CLAW, 0.9)
        cel(draw, Ell(x + d * 1.3, y + 0.5, 2.9, 1.5), MON_DK if far else MON, sh=(0.0, 0.5))

    def legs(far):
        off, up = (2.2, 0.9) if far else (0.0, 0.0)
        p = -ph if far else ph
        col = MON_DK if far else shade(MON, 0.3)
        if p > 0:        # this side's foreleg reaches, its hind leg is left behind
            fore = [F(7.0 + off, 9.0), F(7.4 + off, 5.6 + up), F(12.0 + off, 2.4 + up)]
            hind = [F(-9.0 + off, 9.0), F(-8.2 + off, 5.4 + up), F(-13.4 + off, 1.9 + up)]
        elif p < 0:
            fore = [F(7.0 + off, 9.0), F(2.8 + off, 5.2 + up), F(4.2 + off, 1.9 + up)]
            hind = [F(-9.0 + off, 9.0), F(-3.6 + off, 6.0 + up), F(-5.4 + off, 2.3 + up)]
        else:
            fore = [F(7.0 + off, 9.0), F(4.6 + off, 5.0 + up), F(8.0 + off, 1.9 + up)]
            hind = [F(-9.0 + off, 9.0), F(-5.4 + off, 5.6 + up), F(-9.6 + off, 1.9 + up)]
        for pts, w in ((hind, [3.9, 3.1, 2.4]), (fore, [3.4, 2.9, 2.3])):
            foot(pts[-1][0], pts[-1][1], far)
            cel(draw, Limb(pts, w), col, sh=(0.7, 0.3))

    legs(True)
    tw = ph * 0.5
    tail = [F(-12.0, 10.6), F(-16.8, 9.8), F(-19.8, 7.6), F(-20.4, 4.8), F(-18.4, 2.9), F(-14.0, 2.4 + tw), F(-9.0, 2.2 + tw), F(-4.6, 1.9), F(-1.6, 1.6)]
    _mon_tail(draw, tail, [4.8, 4.5, 3.9, 3.4, 3.0, 2.6, 2.1, 1.5, 0.8],
              [F(-17.0, 10.6), F(-18.6, 8.6), F(-19.8, 5.6), F(-14.0, 3.0 + tw), F(-13.2, 1.6 + tw), F(-8.6, 2.6 + tw)], shade(MON, 0.4))
    body = [Ell(*F(-2.0, 10.6), 12.4, 5.8), Ell(*F(6.6, 11.4), 6.0, 6.0), Ell(*F(-9.4, 10.6), 6.2, 5.8),
            Limb([F(9.0, 12.4), F(14.5, 13.4 + hd)], [5.2, 4.3], cap=False), Ell(*F(12.6, 9.4 + hd * 0.6), 4.6, 3.6),
            Poly([F(12.5, 17.2 + hd), F(17.5, 17.4 + hd), F(21.0, 16.0 + hd), F(24.0, 14.0 + hd), F(24.4, 12.6 + hd), F(23.0, 11.2 + hd), F(18.0, 10.2 + hd),
                  F(13.0, 10.0 + hd)])]
    under = Poly([F(26.0, 12.5 + hd), F(18.0, 12.2 + hd), F(14.0, 11.8 + hd), F(10.4, 8.6), F(3.0, 6.4), F(-8.0, 6.4), F(-15.0, 7.4), F(-15.0, 0.0), F(26.0, 0.0)])
    bands = []
    for i, u in enumerate((8.6, 3.4, -1.8, -7.0, -12.2)):
        bands += [F(u + 0.5, 15.6 - abs(i - 2) * 0.5), F(u - 0.4, 13.6), F(u + 0.5, 11.6), F(u - 0.4, 9.6)]
    bands += [F(14.6, 15.6 + hd), F(17.6, 16.0 + hd), F(15.8, 13.6 + hd)]
    blob(draw, body, MON, sh=(1.3, 1.3), regions=_marks(body, [(under, MON_BELLY)] + _dots(bands, MON_SPECK, 0.95), (1.3, 1.3)))
    # the loose skin of the throat, in folds
    for (a, b, c) in ((F(10.4, 10.2 + hd * 0.4), F(11.6, 8.2 + hd * 0.5), F(13.6, 7.4 + hd * 0.6)), (F(13.0, 10.6 + hd * 0.6), F(14.2, 9.0 + hd * 0.7), F(16.0, 8.6 + hd * 0.8))):
        stroke(draw, _bez(a, b, c, 5), 0.6, ink(MON_BELLY))
    stroke(draw, [F(24.0, 12.9 + hd), F(21.0, 12.4 + hd), F(17.4, 12.3 + hd)], 0.7, MON_INK)
    Ell(*F(22.8, 14.2 + hd), 0.6, 0.5).draw(draw, fill=MON_INK)
    ex, ey = F(18.2, 14.6 + hd)
    Ell(ex, ey, 1.5, 1.3).draw(draw, fill=MON_EYE)
    Ell(ex + d * 0.2, ey, 0.6, 1.0).draw(draw, fill=MON_CLAW)
    stroke(draw, [F(16.0, 16.2 + hd), F(18.4, 16.2 + hd), F(20.4, 15.2 + hd)], 1.0, MON_DK)
    if ph >= 0:
        ln = 2.6 if ph else 1.6
        _mon_tongue(draw, F(22.9, 11.4 + hd), F(23.1, 11.4 + hd - ln), 1.0)
    legs(False)


def draw_mob_monitor(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _mon_side(draw, cx, base, d, ph)
        return
    sway = ph * 0.9

    def G(u, v):
        return (cx + u, base - v)

    def hand(x, y, s, far=False, k=1.0):
        _claws(draw, x, y, [((s * 0.2 * k, 1.0 * k), (s * 0.7 * k, 2.6 * k)), ((s * 1.6 * k, 0.8 * k), (s * 3.3 * k, 2.3 * k)), ((s * 2.6 * k, 0.0), (s * 5.0 * k, 0.9 * k))],
               MON_CLAW, 0.9 * k)
        cel(draw, Ell(x, y, 3.0 * k, 1.9 * k), MON_DK if far else MON, sh=(0.0, 0.6))

    if back:
        # lumbering away: the thick tail nearest, coming down the screen and hooking round; the
        # hind legs bowed out either side of it, the banded back, the forelegs and the small flat
        # head beyond
        cel(draw, Poly([G(-4.8 - sway, 18.0), G(-3.4 - sway, 23.0), G(-sway, 24.4), G(3.4 - sway, 23.0), G(4.8 - sway, 18.0)]), MON_DK, sh=(0.8, 0.8))
        for s in (-1, 1):
            lift = 1.2 if ph * s < 0 else 0.0
            hand(cx + s * 17.2, base - 10.2 - lift, s, far=True, k=0.8)
            cel(draw, Limb([G(s * 8.0, 15.4), G(s * 14.6, 16.6 + lift), G(s * 16.8, 11.0 + lift)], [3.0, 2.7, 2.1]), MON_DK, sh=(0.6, 0.3))
        for s in (-1, 1):
            lift = 1.4 if ph * s > 0 else 0.0
            hand(cx + s * 18.4, base - 1.6 - lift, s)
            cel(draw, Limb([G(s * 8.0, 8.8), G(s * 16.0, 10.2 + lift), G(s * 18.0, 2.6 + lift)], [4.0, 3.4, 2.6]), shade(MON, 0.3), sh=(0.7, 0.3))
        body = [Ell(*G(sway * 0.4, 12.6), 12.4, 8.2), Ell(*G(-sway * 0.4, 18.6), 6.2, 4.6)]
        bands = []
        for (v, half, n) in ((17.6, 6.6, 4), (13.8, 9.6, 5), (10.0, 9.0, 5)):
            bands += [G(-half + 2.0 * half * i / (n - 1.0) + sway * 0.3, v + 1.6 * (1.0 - ((2.0 * i / (n - 1.0)) - 1.0) ** 2)) for i in range(n)]
        blob(draw, body, MON, sh=(1.3, 1.3), regions=_marks(body, _dots(bands, MON_SPECK, 0.95), (1.3, 1.3)))
        stroke(draw, [G(sway * 0.2, 20.0), G(sway * 0.4, 9.0)], 0.7, MON_INK)
        tw = ph * 1.0
        tail = [G(0.0, 9.6), G(0.3, 6.4), G(1.6 + tw * 0.3, 4.2), G(4.6 + tw * 0.6, 3.0), G(8.6 + tw, 3.0), G(11.8 + tw, 4.6), G(13.0 + tw, 7.2)]
        _mon_tail(draw, tail, [5.0, 4.7, 4.2, 3.5, 2.7, 1.8, 0.8], [G(-1.4, 6.6), G(1.6, 6.8), G(3.0 + tw * 0.5, 3.6), G(5.6 + tw * 0.6, 2.4), G(8.8 + tw, 3.4)])
        return
    # lumbering at the camera: the flat head lowest and nearest, wide across the cheeks; the
    # forelegs bowed right out to the tile's edges, claws spread; the back a banded hump behind,
    # the hind feet beyond it, the tail curling round to one side
    tail = _cubic(G(3.0, 16.4), G(15.0, 23.6), G(23.6, 17.0), G(20.4, 9.4 + ph * 0.6), 9)
    _mon_tail(draw, tail, _taper(10, 4.4, 0.8), [tail[2], tail[4], tail[6]], shade(MON, 0.5))
    for s in (-1, 1):
        lift = 1.0 if ph * s > 0 else 0.0
        hand(cx + s * 17.4, base - 8.0 - lift, s, far=True, k=0.8)
        cel(draw, Limb([G(s * 8.0, 12.0), G(s * 14.4, 13.2 + lift), G(s * 17.0, 8.8 + lift)], [3.0, 2.7, 2.1]), MON_DK, sh=(0.6, 0.3))
    hump = [Ell(*G(sway * 0.4, 13.4), 12.6, 8.6)]
    bands = []
    for (v, half, n) in ((18.6, 7.0, 4), (15.0, 10.0, 5)):
        bands += [G(-half + 2.0 * half * i / (n - 1.0) + sway * 0.3, v + 1.8 * (1.0 - ((2.0 * i / (n - 1.0)) - 1.0) ** 2)) for i in range(n)]
    blob(draw, hump, shade(MON, 0.4), sh=(1.3, 1.2), regions=_marks(hump, _dots(bands, MON_SPECK, 0.95), (1.3, 1.2)))
    for s in (-1, 1):
        lift = 1.5 if ph * s < 0 else 0.0
        hand(cx + s * 18.2, base - 1.6 - lift, s)
        cel(draw, Limb([G(s * 8.4 + sway, 9.8), G(s * 16.4, 11.4 + lift), G(s * 18.0, 2.8 + lift)], [3.8, 3.4, 2.7]), MON, sh=(0.7, 0.3))
    hx, hv = cx + sway, 0.6 * abs(ph)       # the head, and how far it dips

    def H(u, v):
        return (hx + u, base - v + hv)

    # the loose throat under the jaw
    throat = Ell(*H(0.0, 4.6), 5.8, 3.4)
    cel(draw, throat, MON_BELLY, sh=(0.8, 0.8))
    for s in (-1, 1):
        stroke(draw, _bez(H(s * 1.6, 3.4), H(s * 2.6, 2.4), H(s * 4.2, 2.8), 4), 0.6, ink(MON_BELLY))
    if ph >= 0:
        _mon_tongue(draw, H(0.0, 3.6), H(0.0, 1.4 if ph else 2.0), 1.1)
    head = Poly([H(-6.4, 13.2), H(-3.0, 13.8), H(0.0, 13.4), H(3.0, 13.8), H(6.4, 13.2), H(8.4, 10.4), H(7.6, 7.4), H(5.2, 4.8), H(2.6, 3.4), H(-2.6, 3.4), H(-5.2, 4.8),
                 H(-7.6, 7.4), H(-8.4, 10.4)])
    lip = _bez(H(-7.6, 7.2), H(0.0, 3.6), H(7.6, 7.2), 8)
    jaw = Poly(lip + [H(9.0, 0.0), H(-9.0, 0.0)])
    cel(draw, head, MON, sh=(1.2, 1.2), regions=_marks([head], [(jaw, MON_BELLY)] + _dots([H(-2.4, 12.2), H(2.4, 12.2), H(0.0, 10.6)], MON_SPECK, 0.95), (1.2, 1.2)))
    stroke(draw, lip, 0.7, MON_INK)
    for s in (-1, 1):
        Ell(*H(s * 1.7, 6.6), 0.6, 0.6).draw(draw, fill=MON_INK)
        ex, ey = H(s * 5.2, 10.2)
        Ell(ex, ey, 1.6, 1.4).draw(draw, fill=MON_EYE)
        Ell(ex, ey, 0.6, 1.1).draw(draw, fill=MON_CLAW)
        stroke(draw, [H(s * 7.4, 12.2), H(s * 5.0, 12.0), H(s * 2.8, 10.8)], 1.1, MON_DK)


# ===================================================================
# BULL SEAL -- the Archipelago's coves: an elephant seal reared up on its fore-flippers, a slab
# of slate grey-brown blubber as tall as the frame, a scarred neck in rolls, a drooping nose
# over two short tusks. It heaves, roaring.
# ===================================================================

# The widest and tallest thing a tile allows, and nothing of it pale but inside its own line: its
# ground is pale sand, so the hide is a dark slate with brown in it, the back darker still, and
# the chest only as light as wet sand. The head is small for the animal and is all nose: a bare
# pink-brown trunk hung over the mouth, two tusks either side of it, the eyes two beads in folds.
# Pink scars across the neck, which is in rolls. It moves as a seal does on land: the chest thrown
# forward and down with the mouth wide, then the hind end gathered up under it.
SEAL = (100, 92, 106)
SEAL_DK = (70, 62, 82)
SEAL_LT = (170, 150, 134)
SEAL_NOSE = (166, 118, 124)
SEAL_SCAR = (228, 164, 160)
SEAL_MAW = (150, 44, 70)
SEAL_TONGUE = (240, 128, 140)
SEAL_EYE = (28, 22, 34)
SEAL_WHISKER = (240, 228, 204)
SEAL_INK = ink(SEAL)


def _seal_tusk(draw, x, y, lean=0.0, k=1.0):
    cel(draw, Poly([(x - 0.9 * k, y), (x + 0.9 * k, y), (x + lean, y + 3.2 * k)]), TOOTH, sh=None, line_color=mix(ink(TOOTH), SEAL_DK, 0.5), lw=0.6)


def _seal_scars(draw, cuts):
    for a, b in cuts:
        stroke(draw, [a, b], 0.9, SEAL_SCAR)


def _seal_side(draw, cx, base, d, ph):
    lunge, rear = ph > 0, ph < 0
    bx = cx + d * 0.2

    def F(u, v):
        return (bx + d * u, base - v)

    if lunge:
        hu, hv, hb, tl = 13.0, 34.4, 0.0, 2.2
    elif rear:
        hu, hv, hb, tl = 10.6, 39.4, 1.8, 0.0
    else:
        hu, hv, hb, tl = 12.0, 37.8, 0.0, 0.0
    gape = 2.8 if ph else 0.0

    def flipper(far):
        off, up = (2.2, 1.0) if far else (0.0, 0.0)
        col = shade(SEAL_DK, 0.8) if far else SEAL_DK
        if lunge:
            el, wr = F(10.4 + off, 9.0 + up), F(11.6 + off, 2.6 + up)
        elif rear:
            el, wr = F(12.4 + off, 10.0 + up), F(15.4 + off, 4.0 + up)
        else:
            el, wr = F(11.4 + off, 9.0 + up), F(13.6 + off, 2.6 + up)
        wu, wv = (wr[0] - bx) * d, base - wr[1]
        tip = 1.2 if rear else 0.0
        fan = Poly([F(wu - 2.2, wv + 1.8), F(wu + 3.4, wv + 1.6 + tip), F(wu + 6.6, wv + 0.4 + tip), F(wu + 8.4, wv - 0.8 + tip), F(wu + 7.4, wv - 2.3 + tip * 0.6),
                    F(wu + 5.6, wv - 1.9 + tip * 0.4), F(wu + 4.4, wv - 2.6 + tip * 0.3), F(wu + 2.2, wv - 2.3), F(wu - 2.0, wv - 2.6)])
        blob(draw, [Limb([F(8.6 + off, 17.0), el, wr], [4.6, 4.0, 3.2]), fan], col, sh=(0.9, 0.7))

    flipper(True)
    # the tail flippers, lying behind (thrown up as it lunges)
    cel(draw, Poly([F(-16.6, 6.6 + tl), F(-20.0, 8.6 + tl * 1.3), F(-23.2, 9.6 + tl * 1.5), F(-22.0, 5.6 + tl * 1.5), F(-23.6, 1.6 + tl * 1.5), F(-20.0, 1.9 + tl * 1.3),
                    F(-17.0, 2.4 + tl)]), SEAL_DK, sh=(0.8, 0.8))
    stroke(draw, [F(-18.4, 5.2 + tl * 1.2), F(-21.6, 5.6 + tl * 1.5)], 0.6, ink(SEAL_DK))
    # the lower jaw and the mouth, under the muzzle
    if gape:
        cel(draw, Poly([F(hu + 1.4, hv - 4.6), F(hu + 8.6, hv - 5.0), F(hu + 7.8, hv - 7.6 - gape), F(hu + 2.0, hv - 7.0 - gape)]), SEAL_MAW, sh=None)
        Ell(*F(hu + 5.2, hv - 6.6 - gape), 2.6, 1.3).draw(draw, fill=SEAL_TONGUE)
    cel(draw, Limb([F(hu + 0.4, hv - 6.6 - gape * 0.5), F(hu + 7.2, hv - 7.6 - gape)], [2.8, 2.1]), SEAL_LT, sh=(0.0, 0.8))
    body = [Limb([F(7.5, 12.0), F(9.2 + (hu - 12.0) * 0.5, 24.0), F(hu - 1.0, hv - 4.5)], [10.5, 9.2, 7.6]),
            Limb([F(6.0, 10.8), F(-4.0, 9.4 + hb), F(-12.5, 7.0 + hb * 0.6 + tl * 0.5), F(-18.5, 5.0 + tl)], [10.8, 9.4, 6.6, 3.4], cap=False),
            Ell(*F(hu, hv), 7.2, 6.6), Ell(*F(hu + 4.6, hv - 2.2), 4.4, 4.0)]
    chest = Poly([F(hu + 3.0, hv - 5.6), F(hu - 0.5, hv - 8.5), F(12.6 + (hu - 12.0) * 0.5, 24.0), F(12.0, 14.0), F(5.0, 7.5), F(-8.0, 5.6 + hb * 0.4), F(-17.0, 4.0 + tl),
                  F(-17.0, -3.0), F(28.0, -3.0), F(28.0, hv - 5.6)])
    saddle = _Band(body, (d * 3.0, 2.6))
    blob(draw, body, SEAL, sh=(1.5, 1.5), regions=_marks(body, [(chest, SEAL_LT), (saddle, SEAL_DK)], (1.5, 1.5)))
    # the neck's rolls, and the scars across them
    stroke(draw, _bez(F(hu - 6.0, hv - 5.4), F(hu - 1.0, hv - 9.2), F(hu + 3.4, hv - 7.0), 6), 0.8, SEAL_INK)
    stroke(draw, _bez(F(2.6 + (hu - 12.0) * 0.4, 27.4), F(8.6 + (hu - 12.0) * 0.4, 23.4), F(15.0 + (hu - 12.0) * 0.4, 25.6), 6), 0.8, SEAL_INK)
    stroke(draw, _bez(F(-1.0, 19.0), F(3.0, 15.4), F(8.0, 15.0), 6), 0.8, SEAL_INK)
    lean = (hu - 12.0) * 0.4
    _seal_scars(draw, [(F(4.6 + lean, 31.6), F(8.0 + lean, 28.8)), (F(6.6 + lean, 33.2), F(10.0 + lean, 30.4)), (F(-6.0, 15.0), F(-2.4, 12.6)), (F(-8.4, 13.2), F(-5.4, 11.2))])
    # the face: an eye in its fold, whiskers, the tusks, and the nose hung over them
    ex, ey = F(hu + 1.4, hv + 1.4)
    Ell(ex, ey, 1.4, 1.5).draw(draw, fill=SEAL_EYE)
    Ell(ex - 0.4, ey - 0.5, 0.45, 0.45).draw(draw, fill=(255, 255, 255))
    stroke(draw, [F(hu - 0.8, hv + 3.0), F(hu + 1.6, hv + 3.6), F(hu + 3.6, hv + 2.6)], 0.8, SEAL_INK)
    for (a, b) in ((F(hu + 3.2, hv - 3.6), F(hu + 0.2, hv - 6.4)), (F(hu + 4.2, hv - 4.4), F(hu + 1.8, hv - 7.6))):
        stroke(draw, [a, b], 0.6, SEAL_WHISKER)
    _seal_tusk(draw, *F(hu + 3.4, hv - 5.2), lean=d * 0.3, k=0.8)
    _seal_tusk(draw, *F(hu + 6.0, hv - 5.4), lean=d * 0.4)
    nose = Limb([F(hu + 5.0, hv + 1.0), F(hu + 7.4, hv - 2.2), F(hu + 6.8, hv - 6.4 + (0.8 if ph else 0.0))], [3.0, 3.1, 2.5])
    cel(draw, nose, SEAL_NOSE, sh=(0.7, 0.7))
    stroke(draw, _bez(F(hu + 5.4, hv - 1.6), F(hu + 7.0, hv - 2.4), F(hu + 9.0, hv - 1.8), 4), 0.6, ink(SEAL_NOSE))
    flipper(False)


def draw_mob_seal(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _seal_side(draw, cx, base, d, ph)
        return
    lean = ph * 1.3             # it rolls from flipper to flipper
    dip = 1.8 if ph else 0.0    # and its head comes down as it heaves
    gape = 2.6 if ph else 0.0

    def G(u, v):
        return (cx + u, base - v)

    def flipper(s):
        lift = 2.2 if ph * s > 0 else 0.0
        el, wr = G(s * 17.6, 9.4 + lift), G(s * 18.4, 3.0 + lift)
        fan = Poly([G(s * 15.6, 4.8 + lift), G(s * 21.0, 4.6 + lift * 1.3), G(s * 23.6, 2.6 + lift * 1.5), G(s * 23.2, 0.9 + lift * 1.5), G(s * 21.6, 1.2 + lift * 1.3),
                    G(s * 20.6, 0.0 + lift * 1.2), G(s * 18.6, 0.5 + lift), G(s * 15.4, -0.1 + lift)])
        blob(draw, [Limb([G(s * 13.0, 15.0), el, wr], [4.6, 4.0, 3.2]), fan], SEAL_DK, sh=(0.9, 0.7))

    for s in (-1, 1):
        flipper(s)
    body = [Ell(*G(lean * 0.3, 13.0), 18.6, 12.4), Ell(*G(lean * 0.7, 23.5), 14.4, 11.5), Ell(*G(lean, 31.5 - dip * 0.5), 10.6, 8.0)]
    hx, hy = cx + lean * 1.3, base - 37.6 + dip
    if back:
        # heaving away: the dark of its back from the crown to the tail, the rolls of the neck,
        # old scars, and nearest the camera the body tapering to the two tail flippers
        saddle = Poly([G(-7.0 + lean, 46.0), G(7.0 + lean, 46.0), G(10.4 + lean * 0.7, 26.0), G(9.0, 9.0), G(-9.0, 9.0), G(-10.4 + lean * 0.7, 26.0)])
        blob(draw, body, SEAL, sh=(1.5, 1.5), regions=_marks(body, [(saddle, SEAL_DK)], (1.5, 1.5)))
        stroke(draw, _bez(G(-9.4 + lean, 27.4), G(lean, 30.6), G(9.4 + lean, 27.4), 7), 0.8, SEAL_INK)
        stroke(draw, _bez(G(-12.6 + lean * 0.6, 19.6), G(lean * 0.6, 23.6), G(12.6 + lean * 0.6, 19.6), 7), 0.8, SEAL_INK)
        _seal_scars(draw, [(G(-7.6 + lean, 25.0), G(-4.0 + lean, 22.4)), (G(-5.6 + lean, 26.4), G(-2.0 + lean, 23.8)), (G(5.0, 17.6), G(8.4, 15.2))])
        head = [Ell(hx, hy, 8.2, 7.0)]
        crown = Poly([(hx - 5.4, hy - 9.0), (hx + 5.4, hy - 9.0), (hx + 6.6, hy + 9.0), (hx - 6.6, hy + 9.0)])
        blob(draw, head, SEAL, sh=(1.2, 1.2), regions=_marks(head, [(crown, SEAL_DK)], (1.2, 1.2)))
        stroke(draw, _bez((hx - 5.6, hy + 4.4), (hx, hy + 6.8), (hx + 5.6, hy + 4.4), 6), 0.8, SEAL_INK)
        tw = ph * 1.2
        flukes = Poly([G(-tw * 0.3, 7.6), G(-4.6 + tw * 0.4, 5.6), G(-10.6 + tw, 3.4), G(-11.0 + tw, 0.6), G(-6.0 + tw * 0.6, 0.0), G(-2.4, 1.4), G(0.0, 3.0), G(2.4, 1.4),
                       G(6.0 + tw * 0.6, 0.0), G(11.0 + tw, 0.6), G(10.6 + tw, 3.4), G(4.6 + tw * 0.4, 5.6)])
        stock = [Ell(*G(-tw * 0.3, 8.4), 8.6, 6.6)]
        blob(draw, stock, SEAL, sh=(1.2, 1.2), regions=_marks(stock, [(Ell(*G(-tw * 0.3, 10.0), 5.6, 6.0), SEAL_DK)], (1.2, 1.2)))
        cel(draw, flukes, SEAL_DK, sh=(0.9, 0.9))
        for s in (-1, 1):
            stroke(draw, [G(s * 3.4 + tw * 0.3, 4.0), G(s * 8.6 + tw * 0.9, 2.0)], 0.6, ink(SEAL_DK))
        return
    # heaving at the camera: a pear of blubber as wide as the tile at the ground, the paler chest
    # down the front of it, the neck in rolls, and the small head on top, all nose
    belly = [(Ell(*G(lean * 0.4, 13.6), 11.6, 13.0), SEAL_LT), (Ell(*G(lean * 0.8, 25.0), 7.4, 7.6), SEAL_LT)]
    blob(draw, body, SEAL, sh=(1.5, 1.5), regions=_marks(body, belly, (1.5, 1.5)))
    stroke(draw, _bez(G(-9.4 + lean, 28.6 - dip * 0.4), G(lean, 25.0 - dip * 0.4), G(9.4 + lean, 28.6 - dip * 0.4), 7), 0.8, SEAL_INK)
    stroke(draw, _bez(G(-12.6 + lean * 0.6, 21.6), G(lean * 0.6, 17.4), G(12.6 + lean * 0.6, 21.6), 7), 0.8, SEAL_INK)
    _seal_scars(draw, [(G(3.6 + lean, 24.4), G(7.4 + lean, 21.8)), (G(5.4 + lean, 26.0), G(9.0 + lean, 23.6)), (G(-9.4, 18.6), G(-6.2, 16.0))])
    # the lower jaw and the mouth, under the muzzle
    cel(draw, Ell(hx, hy + 8.0 + gape, 4.8, 2.6), SEAL_LT, sh=(0.0, 0.8))
    if gape:
        cel(draw, Ell(hx, hy + 7.4 + gape * 0.4, 4.2, 1.4 + gape * 0.7), SEAL_MAW, sh=None)
        Ell(hx, hy + 8.2 + gape * 0.7, 2.6, 1.2).draw(draw, fill=SEAL_TONGUE)
    head = [Ell(hx, hy, 8.4, 7.2), Ell(hx - 3.6, hy + 4.2, 4.2, 3.5), Ell(hx + 3.6, hy + 4.2, 4.2, 3.5)]
    pads = [(Ell(hx + s * 3.8, hy + 4.4, 3.4, 2.8), mix(SEAL, SEAL_LT, 0.45)) for s in (-1, 1)]
    blob(draw, head, SEAL, sh=(1.2, 1.2), regions=_marks(head, pads, (1.2, 1.2)))
    for s in (-1, 1):
        ex, ey = hx + s * 4.9, hy - 1.2
        Ell(ex, ey, 1.5, 1.6).draw(draw, fill=SEAL_EYE)
        Ell(ex - 0.4, ey - 0.5, 0.5, 0.5).draw(draw, fill=(255, 255, 255))
        stroke(draw, [(hx + s * 7.0, hy - 4.0), (hx + s * 4.6, hy - 3.6), (hx + s * 2.6, hy - 2.4)], 0.9, SEAL_INK)
        for (a, b) in (((hx + s * 5.0, hy + 4.2), (hx + s * 9.6, hy + 6.4)), ((hx + s * 4.6, hy + 5.6), (hx + s * 8.6, hy + 8.8))):
            stroke(draw, [a, b], 0.6, SEAL_WHISKER)
        _seal_tusk(draw, hx + s * 3.6, hy + 6.6, lean=s * 0.3)
    nose = Limb([(hx, hy - 1.4), (hx + 0.2, hy + 3.4), (hx, hy + 7.2 + (0.6 if ph else 0.0))], [3.0, 3.8, 3.3])
    cel(draw, nose, SEAL_NOSE, sh=(0.8, 0.8))
    stroke(draw, _bez((hx - 2.6, hy + 2.6), (hx, hy + 1.8), (hx + 2.6, hy + 2.6), 4), 0.6, ink(SEAL_NOSE))
    for s in (-1, 1):
        Ell(hx + s * 1.3, hy + 8.4 + (0.6 if ph else 0.0), 0.6, 0.9).draw(draw, fill=ink(SEAL_NOSE))


MOB_ARCHIPELAGO_DRAW_FUNCTIONS = {
    'mob_panther': draw_mob_panther,
    'mob_mudskipper': draw_mob_mudskipper,
    'mob_monitor': draw_mob_monitor,
    'mob_seal': draw_mob_seal,
}


def main():
    for name, draw_func in MOB_ARCHIPELAGO_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
