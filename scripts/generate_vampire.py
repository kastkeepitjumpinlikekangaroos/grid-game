#!/usr/bin/env python3
"""Generate sprites/vampire.png -- the Vampire.

A cartoon count: blue-black hair slicked back to a sharp widow's peak, long
pointed ears, pale lilac skin, big red eyes and a grin with two fangs; a
plum cape lined in crimson, with a tall two-tone collar standing up behind
his head and a bat-wing hem, clasped in gold at each shoulder and with a
crimson bat across its back; a tailcoat over a red waistcoat, a white jabot
pinned with a ruby, and white gloves.

He is never still (sprite_base, "Poses"): standing, the cape's hem stirs, the
ruby catches the light and a red light comes and goes round his eyes. His
attack is the bite: he sweeps the cape up across his face, only his eyes over
its edge ("ready": wrapped, narrow), and throws it open like a bat's wings as
he lunges, claws out and fangs bared, a slash of blood-red hanging in the air
("strike": as wide as his tile).
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    Ell, Poly, arc_pts, bez, blob, cel, clipped, face_anchor, gem, generate_character, glow, head_face,
    head_skull, ink, lit, rig, rig_arm_to, rig_arms, rig_hand_at, rig_legs, rig_torso, shade, slash, sparkle, stroke,
)

CAPE = (58, 42, 86)
COAT = (70, 52, 100)
LINING = (222, 40, 66)
VEST = (186, 30, 58)
SKIN_V = (240, 234, 250)
HAIR = (46, 40, 78)
IRIS = (228, 36, 62)
WHITE = (248, 246, 252)
GOLD = (246, 200, 84)
MOUTH_IN = (122, 26, 52)
ARC = (255, 216, 226)           # the bite's slash through the air: pale, so it shows on the cape's own crimson,
ARC_RIM = (196, 24, 58)         # and rimmed in the lining's red, which holds it on snow and sand


# One wing of the collar, in (out from the head's middle, y): the edge
# against the head rising to the top tip, then the scalloped outer edge back
# down to the shoulder. The lining is the same wing with that edge pulled in.
def _wing(hy, y0):
    inner = [(4.6, y0 + 0.4)] + bez((8.0, y0 - 1.0), (12.6, hy + 3.0), (15.0, hy - 8.4), 6)
    outer = [(16.8, hy - 4.8), (19.6, hy - 3.4), (17.4, hy + 1.4), (19.8, hy + 4.8), (13.4, y0 + 1.4)]
    lining = [(15.4, hy - 3.2), (17.8, hy - 2.4), (15.8, hy + 1.8), (17.6, hy + 4.4), (12.4, y0 + 0.4)]
    return inner, outer, lining


def _collar(r, draw):
    """The tall stand-up collar: two scalloped wings rising behind the head,
    crimson inside and plum outside."""
    hx, hy, d = r.hx, r.head_cy, r.d
    y0 = r.sh_y - 0.6
    inner, outer, lining = _wing(hy, y0)
    if d:
        # in profile the collar stands behind the head: its crimson inside
        # faces the camera, rimmed by the plum outside along its back edge,
        # so it is a lined collar and not more hair
        k = -d
        edge = [(-1.6, y0 + 0.6), (2.0, y0 - 2.0)] + bez((4.0, hy + 4.4), (8.0, hy - 3.0), (14.8, hy - 8.6), 5)
        back = bez((16.8, hy - 3.6), (19.0, hy + 3.0), (11.0, y0 - 0.2), 5)
        lining = bez((15.4, hy - 3.4), (17.2, hy + 2.6), (9.6, y0 - 1.2), 5)
        cel(draw, Poly([(hx + k * u, y) for (u, y) in edge + back]), CAPE, sh=None,
            regions=[(Poly([(hx + k * u, y) for (u, y) in edge + lining]), LINING)])
        return
    if r.back:
        # from behind, the plum outside of the same two wings either side of
        # the head, the lining just showing over the edge against it
        for s in (-1, 1):
            peek = inner[1:] + [(u + 2.4, y + 0.8) for (u, y) in inner[:0:-1]]
            cel(draw, Poly([(hx + s * u, y) for (u, y) in inner + outer]), CAPE, sh=(0.0, 0.8),
                regions=[(Poly([(hx + s * u, y) for (u, y) in peek]), LINING)])
        return
    for s in (-1, 1):
        rim = Poly([(hx + s * u, y) for (u, y) in inner + outer])
        cel(draw, rim, CAPE, sh=None,
            regions=[(Poly([(hx + s * u, y) for (u, y) in inner + lining]), LINING)])


def _hem(x1, x0, y, dip, n):
    """A bat-wing hem from x1 to x0: n scallops arching up between points
    that hang down."""
    pts = []
    for i in range(n):
        a = x1 + (x0 - x1) * i / float(n)
        b = x1 + (x0 - x1) * (i + 1) / float(n)
        seg = bez((a, y), ((a + b) / 2.0, y - dip * 2.0), (b, y), 5)
        pts += seg if i == 0 else seg[1:]
    return pts


def _scallops(tips, dip=1.2):
    """A bat-wing edge through the given points: an arch up between each two of them."""
    pts = [tips[0]]
    for a, b in zip(tips, tips[1:]):
        mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        nx, ny = (b[1] - a[1]) / ln, -(b[0] - a[0]) / ln
        if ny > 0:
            nx, ny = -nx, -ny
        pts += bez(a, (mx + nx * dip * 2.0, my + ny * dip * 2.0), b, 5)[1:]
    return pts


def _bat(draw, x, y, k=1.0):
    """The device on the cape's back: a bat, in the lining's crimson."""
    wing = [(0.8, -1.0), (3.4, -2.2), (6.4, -2.8), (5.8, 0.2), (4.4, -0.6), (3.2, 1.2), (2.0, 0.2), (0.8, 1.4)]
    for s in (-1, 1):
        Poly([(x + s * u * k, y + v * k) for (u, v) in wing]).draw(draw, fill=LINING)
        Poly([(x + s * 0.3 * k, y - 1.4 * k), (x + s * 1.4 * k, y - 3.2 * k), (x + s * 1.5 * k, y - 1.0 * k)]).draw(draw, fill=LINING)
    Ell(x, y, 1.5 * k, 2.0 * k).draw(draw, fill=LINING)


def _wide(r, hands):
    """The cape thrown open, head-on or from behind: from the shoulders out along the arms to
    each hand, a wing's tip beyond it, and a bat-wing hem back down to his heels."""
    cx, w = r.cx, r.sh_w
    top = r.sh_y - 2.6
    (lx, ly), (rx_, ry_) = hands[-1], hands[1]
    tips = [(rx_ + 6.4, ry_ + 5.2), (cx + 15.0, r.base_y - 13.0), (cx + 8.0, r.base_y - 5.4), (cx, r.base_y - 2.4),
            (cx - 8.0, r.base_y - 5.4), (cx - 15.0, r.base_y - 13.0), (lx - 6.4, ly + 5.2)]
    return [(cx - w + 0.2, top), (cx + w - 0.2, top), (rx_ + 1.0, ry_ - 2.2)] + _scallops(tips, 1.0) + [(lx - 1.0, ly - 2.2)], tips


def _cape(r, draw, how="hang", hands=None):
    """The cape. `how` is "hang", "wrap" (drawn in round him: `_drape` then lays its edge across
    his face) or "wide" (thrown open to his `hands`, a wing)."""
    cx, d = r.cx, r.d
    sway = r.wind * 1.4
    bottom = r.base_y - 0.8
    top = r.sh_y - 2.6
    if d:
        k = -d
        if how == "wide":
            # streaming out behind him as he lunges: a wing, its hem a bat's
            tip = (cx + k * 21.6, r.sh_y + 0.6)
            hem = _scallops([tip, (cx + k * 17.4, r.base_y - 12.6), (cx + k * 10.6, r.base_y - 6.0), (cx + k * 2.4, r.base_y - 3.0)], 1.0)
            cel(draw, Poly([(cx + k * 0.6, top), (cx + k * 5.0, top + 0.4)] + hem + [(cx - k * 1.4, r.hip_y)]), LINING, sh=None,
                line_color=ink(CAPE))
            cel(draw, Poly([(cx + k * 0.8, top + 0.2), (cx + k * 5.0, top + 0.6), tip, (cx + k * 15.0, r.sh_y + 4.4),
                            (cx + k * 4.6, r.sh_y + 3.6)]), CAPE, sh=None)
            return
        tail = cx + k * ((11.4 if how == "hang" else 8.6) + abs(sway))
        lining = Poly([(cx + k * 0.6, top), (cx + k * 5.0, top + 1.6), (tail, bottom)] +
                      _hem(tail, cx + k * 1.6, bottom, 1.1, 3)[1:] + [(cx - k * 1.4, r.hip_y)])
        cel(draw, lining, LINING, sh=None, line_color=ink(CAPE))
        cel(draw, Poly([(cx + k * 0.8, top + 0.2), (cx + k * 5.0, top + 1.8), (tail, bottom), (cx + k * 8.0, bottom - 1.6),
                        (cx + k * 4.6, r.waist_y)]), CAPE, sh=None)
        return
    w = r.sh_w
    if how == "wide":
        pts, tips = _wide(r, hands)
        if r.back:
            cel(draw, Poly(pts), CAPE, sh=(2.0, 0.0))
            for (tx, ty) in tips:
                stroke(draw, [(cx + (tx - cx) * 0.2, r.sh_y + 1.0), (tx - (tx - cx) * 0.04, ty - 0.8)], 0.8, lit(CAPE, 1.1))
            _bat(draw, cx, r.sh_y + 6.0)
            return
        # its crimson inside, the plum outside turned over along the arms
        over = [(Poly([(cx + s * (w - 0.4), top - 1.0), (hands[s][0] + s * 8.0, hands[s][1] + 4.0),
                       (hands[s][0] + s * 5.0, hands[s][1] + 6.6), (hands[s][0] - s * 1.0, hands[s][1] + 1.6),
                       (cx + s * (w - 0.4), top + 3.2)]), CAPE) for s in (-1, 1)]
        cel(draw, Poly(pts), LINING, sh=(1.6, 0.0), regions=over, line_color=ink(CAPE))
        for (tx, ty) in tips[1:-1]:
            stroke(draw, [(cx + (tx - cx) * 0.45, r.sh_y + 4.0 + abs(tx - cx) * 0.1), (tx - (tx - cx) * 0.05, ty - 1.0)], 0.7,
                   shade(LINING, 0.9))
        return
    reach = 6.2 if how == "hang" else 3.4
    x0, x1 = cx - w - reach + sway, cx + w + reach + sway
    pts = [(cx - w + 0.2, top), (cx + w - 0.2, top)] + _hem(x1, x0, bottom, 1.2, 4)
    if r.back:
        shape = Poly(pts)
        cel(draw, shape, CAPE, sh=(2.0, 0.0))
        # ribbed like a bat's wing: a fold from the shoulders to each point
        # of the hem
        for i in range(1, 4):
            hx_ = x1 + (x0 - x1) * i / 4.0
            stroke(draw, [(cx + (hx_ - cx) * 0.25, r.sh_y + 1.0), (hx_, bottom - 0.6)], 0.8, lit(CAPE, 1.1))
        _bat(draw, cx + sway * 0.3, r.sh_y + 6.0)
        return
    # crimson inside, the plum outside wrapping round each edge
    edges = [(Poly([(cx + s * (w - 0.2), top), (cx + s * 40.0, top), (cx + s * 40.0, bottom + 3.0),
                    (cx + s * (w + 4.4) + sway, bottom + 3.0), (cx + s * (w + 0.4), top + 3.0)]), CAPE)
             for s in (-1, 1)]
    cel(draw, Poly(pts), LINING, sh=(1.6, 0.0), regions=edges, line_color=ink(CAPE))


def _drape(r, draw, hand):
    """The cape swept up across him, its edge held under his eyes by `hand`: the plum outside
    of it, from that hand down over his front to a bat-wing hem at his shins (to his feet it
    was a slab), its crimson lining turned over along the top edge and his elbow pushing it out."""
    cx, d = r.cx, r.d
    hx_, hy_ = hand
    hem = r.base_y - 5.2
    if d:
        edge = [(cx - d * 3.4, r.sh_y - 1.6)] + bez((cx + d * 2.0, hy_ + 2.4), (cx + d * 7.0, hy_ + 0.6), (hx_ + d * 1.0, hy_ - 1.2), 5)
        pts = edge + [(hx_ + d * 2.4, hy_ + 1.0), (cx + d * 12.2, r.sh_y + 3.0), (cx + d * 10.4, hem - 6.0)] + \
            _scallops([(cx + d * 10.0, hem - 1.2), (cx + d * 3.8, hem), (cx - d * 2.8, hem - 0.6)], 1.0)
        folds = [((hx_ - d * 0.6, hy_ + 3.0), (cx + d * 6.6, hem - 3.0)), ((cx + d * 4.0, r.sh_y + 1.0), (cx + d * 1.6, hem - 2.6))]
    else:
        s = 1 if hx_ > cx else -1                  # the side the hand has carried it to
        edge = [(cx - s * (r.sh_w + 4.6), r.sh_y - 0.4)] + \
            bez((cx - s * 6.0, hy_ + 3.6), (cx + s * 1.0, hy_ + 1.8), (hx_ + s * 0.6, hy_ - 1.4), 6)
        pts = edge + [(hx_ + s * 2.6, hy_ + 0.6), (cx + s * 13.4, r.sh_y + 1.8), (cx + s * 11.4, hem - 7.0)] + \
            _scallops([(cx + s * 11.6, hem - 1.6), (cx + s * 4.0, hem), (cx - s * 4.0, hem), (cx - s * 11.4, hem - 1.6)], 1.0) + \
            [(cx - s * 10.8, r.sh_y + 7.0)]
        folds = [((hx_ - s * 1.6, hy_ + 3.6), (cx + s * 6.0, hem - 2.6)), ((cx + s * 0.6, hy_ + 5.4), (cx - s * 1.6, hem - 2.2)),
                 ((cx - s * 5.4, hy_ + 7.0), (cx - s * 7.4, hem - 3.0))]
    turned = Poly(edge + [(x, y + 2.1) for (x, y) in edge[::-1]])
    cel(draw, Poly(pts), CAPE, sh=(1.6, 0.6), regions=[(turned, LINING)])
    for a, b in folds:
        stroke(draw, [a, b], 0.8, lit(CAPE, 1.1))


def _claws(draw, x, y, ang, near=True):
    """A glove's fingers, spread to claw: three points off the hand, along `ang`."""
    col = WHITE if near else shade(WHITE, 0.5)
    for da in (-34.0, 0.0, 34.0):
        a = math.radians(ang + da)
        ca, sa = math.cos(a), math.sin(a)
        bx, by = x + ca * 1.6, y + sa * 1.6
        cel(draw, Poly([(bx - sa * 0.8, by + ca * 0.8), (x + ca * 4.2, y + sa * 4.2), (bx + sa * 0.8, by - ca * 0.8)]), col,
            sh=None, lw=0.5)


def _streak(a, b, w):
    """A streak of shine from a to b, pointed at both ends and w wide."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
    return [a, (mx + nx, my + ny), b, (mx - nx, my - ny)]


def _gloss(r, oy):
    """Combed-back streaks of shine across the crown."""
    hx, d = r.hx, r.d
    if d:
        return [_streak((hx + d * u0, oy + y0), (hx + d * u1, oy + y1), 0.8)
                for (u0, y0, u1, y1) in ((5.0, -9.4, -5.4, -7.2), (3.2, -6.4, -7.6, -3.4))]
    if r.back:
        return [_streak((hx + x0, oy + y0), (hx + x1, oy + y1), 0.8)
                for (x0, y0, x1, y1) in ((-2.4, -9.6, -5.0, -3.0), (2.4, -9.6, 5.0, -3.0), (0.0, -10.6, 0.0, -4.0))]
    return [_streak((hx + x0, oy + y0), (hx + x1, oy + y1), 0.8)
            for (x0, y0, x1, y1) in ((-2.6, -10.0, -6.0, -5.4), (2.6, -10.0, 6.0, -5.4))]


def _hair(r, draw):
    """Slicked straight back from a sharp widow's peak, with pointed sideburns
    and flicks at the nape: the count's silhouette."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    v = 1.3
    oy = hy - 0.5
    shine = lit(HAIR, 2.4)
    if r.back:
        outer = arc_pts(hx, oy, rx + v, ry + v, 140, 400, 44)
        lb, rb = outer[0], outer[-1]
        nape = hy + 11.2
        pts = outer + [(rb[0] - 1.6, nape - 0.6), (hx + 4.6, nape + 0.4), (hx + 3.0, nape + 2.2), (hx + 1.2, nape + 0.6),
                       (hx - 1.2, nape + 0.6), (hx - 3.0, nape + 2.2), (hx - 4.6, nape + 0.4), (lb[0] + 1.6, nape - 0.6)]
    elif d:
        def P(u, y):
            return (hx + d * u, y)
        R, cu = rx + v, -0.6
        outer = [P(cu + R * math.cos(math.radians(a)), oy + (ry + v) * math.sin(math.radians(a)))
                 for a in (-58 - 147 * i / 30.0 for i in range(31))]
        # down the back to two flicks at the nape, round the ear to a sideburn
        # that stops behind the near eye, then up the hairline to the brow
        pts = outer + [P(cu - R - 1.4, hy + 7.6), P(cu - R + 2.2, hy + 6.4), P(cu - R + 1.6, hy + 9.2),
                       P(-5.0, hy + 6.2), P(-3.4, hy + 2.0), P(-2.2, hy + 4.6), P(-1.0, hy - 0.4)]
        pts += [P(u, y) for (u, y) in bez((-0.4, hy - 2.8), (3.0, hy - 5.0), (rx * 0.66, hy - 7.8), 5)]
    else:
        outer = arc_pts(hx, oy, rx + v, ry + v, 172, 368, 40)
        # the hairline, right temple to left, dipping to the peak
        right = [(hx + rx + 0.2, hy + 4.6), (hx + rx - 1.6, hy + 0.4)] + \
            bez((hx + rx - 2.2, hy - 2.6), (hx + rx - 3.6, hy - 6.8), (hx + 5.2, hy - 6.9), 4) + \
            bez((hx + 4.0, hy - 6.6), (hx + 1.6, hy - 6.0), (hx, hy - 2.6), 4)[1:]
        left = [(2 * hx - x, y) for (x, y) in right[::-1]][1:]
        pts = outer + right + left
    shape = Poly(pts)
    if not r.back:
        # the hair's shadow on the forehead
        clipped(draw, Ell(hx, hy, rx, ry), lambda l: shape.shift(0.3, 1.1).draw(l, fill=shade(SKIN_V)))
    cel(draw, shape, HAIR, sh=(1.0, 1.3))
    clipped(draw, shape, lambda l: [Poly(seg).draw(l, fill=shine) for seg in _gloss(r, oy)])


def _ears(r, draw):
    hx, hy, rx, d = r.hx, r.head_cy, r.head_rx, r.d
    if d:
        ex = hx - d * 2.6
        ear = Poly([(ex + d * 1.2, hy + 0.6), (ex - d * 5.2, hy - 2.8), (ex - d * 1.0, hy + 5.0), (ex + d * 1.4, hy + 4.4)])
        cel(draw, ear, SKIN_V, sh=(0.3, 0.3))
        stroke(draw, [(ex, hy + 2.2), (ex - d * 2.6, hy + 0.2)], 0.5, shade(SKIN_V, 1.4))
        return
    for s in (-1, 1):
        ex = hx + s * (rx - 1.2)
        cel(draw, Poly([(ex, hy - 0.2)] + bez((ex + s * 3.0, hy - 1.0), (ex + s * 5.0, hy - 2.0), (ex + s * 6.6, hy - 3.8), 3) +
                       bez((ex + s * 5.0, hy + 1.0), (ex + s * 3.4, hy + 4.4), (ex + s * 0.6, hy + 5.4), 3)), SKIN_V, sh=(0.4, 0.4))
        if not r.back:
            stroke(draw, [(ex + s * 1.0, hy + 2.8), (ex + s * 4.0, hy - 1.4)], 0.55, shade(SKIN_V, 1.5))


def _mouth(r, draw, bite=False):
    """A grin with two fangs, wider than the kit's: the one feature that says
    vampire at a glance. In the `bite` it is thrown open, the fangs long."""
    _, _, _, mx, my = face_anchor(r)
    d = r.d
    w = (2.4 if not d else 1.7) * (1.25 if bite else 1.0)
    deep = 3.0 if bite else 1.9
    mx -= d * 0.2
    Poly([(mx - w, my - 0.7), (mx + w, my - 0.7)] + arc_pts(mx, my - 0.7, w, deep, 0, 180, 10)[1:-1]).draw(
        draw, fill=MOUTH_IN)
    Ell(mx + d * 0.4, my + (1.5 if bite else 0.7), w * 0.55, 0.6).draw(draw, fill=(232, 102, 120))
    for s in (-1, 1):
        fx = mx + s * w * 0.56
        Poly([(fx - 0.62, my - 0.75), (fx + 0.62, my - 0.75), (fx, my + (1.9 if bite else 1.25))]).draw(draw, fill=WHITE)


def draw_vampire(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.96, main=0)       # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    t = p.t if p.idle else 0
    how = "wrap" if p.ready else ("wide" if p.strike else "hang")
    # --- where the hands are, in the bite: one carrying the cape's edge up under his eyes, then both thrown wide ---
    hands = {}
    if p.ready:
        if d:
            hands[d] = (r.hx + d * 10.6, r.head_cy + 3.6)
        elif not r.back:
            hands[-1] = (r.hx + 7.4, r.head_cy + 4.2)            # his right arm, across his face
    elif p.strike:
        if d:
            hands[d], hands[-d] = (cx + d * 11.4, r.sh_y + 2.4), (cx - d * 7.0, r.sh_y + 5.0)
        else:
            for s in (-1, 1):
                hands[s] = (cx + s * (r.sh_w + 8.6), r.sh_y - 2.2 if not r.back else r.sh_y - 3.4)

    def arm(side):
        """An arm thrown out to its hand, the glove clawed."""
        x, y = hands[side]
        h = rig_arm_to(r, draw, side, x, y, COAT, cuff=WHITE, hand=False)
        ang = (-60 if side > 0 else 240) if not d else ((8 if d > 0 else 172) if side == d else (150 if d > 0 else 30))
        _claws(draw, h[0], h[1], ang, r.near(side))
        rig_hand_at(r, draw, side, h, WHITE)

    if not r.back:
        _cape(r, draw, how, hands)
        _collar(r, draw)
    if d:
        if p.strike:
            arm(-d)
        else:
            rig_arms(r, draw, COAT, WHITE, layer="far", cuff=WHITE)
    rig_legs(r, draw, shade(COAT, 0.8), (40, 32, 52))
    rig_torso(r, draw, COAT)
    if not r.back:
        vx = cx + d * 1.8 + r.lean * 0.8
        vw = 3.4 if not d else 2.4
        # the waistcoat between the coat's lapels, buttoned in gold
        cel(draw, Poly([(vx - vw, r.sh_y - 1.6), (vx + vw, r.sh_y - 1.6), (vx + vw * 0.9, r.waist_y + 2.6),
                        (vx, r.waist_y + 3.8), (vx - vw * 0.9, r.waist_y + 2.6)]), VEST, sh=(0.8, 0.0))
        for y in (r.sh_y + 3.6, r.sh_y + 6.0):
            cel(draw, Ell(vx, y, 0.75, 0.75), GOLD, sh=None, lw=0.5)
        # the cape's clasps, gold, a chain from each to under the jabot
        for s in ((-1, 1) if not d else (d,)):
            kx = vx + s * (5.2 if not d else 3.6)
            stroke(draw, bez((kx, r.sh_y - 0.6), (vx + s * 2.6, r.sh_y + 1.8), (vx, r.sh_y + 0.8), 5), 0.7, GOLD)
            cel(draw, Ell(kx, r.sh_y - 0.8, 1.5, 1.5), GOLD, sh=(0.4, 0.4), lw=0.6)
        # a frilled jabot, pinned with a ruby
        blob(draw, [Ell(vx, r.sh_y - 0.6, 2.8 if not d else 2.0, 1.8), Ell(vx - 1.0, r.sh_y + 1.6, 1.8, 1.6),
                    Ell(vx + 1.0, r.sh_y + 1.6, 1.8, 1.6), Ell(vx, r.sh_y + 2.8, 1.4, 1.4)], WHITE, sh=(0.6, 0.6))
        gem(draw, vx, r.sh_y - 0.7, 1.15, LINING)
        if t == 2:
            sparkle(draw, vx - 0.3, r.sh_y - 1.0, 2.2, (255, 255, 255))        # the ruby catches the light
    if p.strike:
        if not d and not r.back:
            for s in (-1, 1):
                arm(s)
    elif p.ready and (d or r.front):
        # the other arm hangs; the one that holds the cape is under it
        if not d:
            rig_arms(r, draw, COAT, WHITE, layer="near", cuff=WHITE, sides=(1,))
    else:
        rig_arms(r, draw, COAT, WHITE, layer="near", cuff=WHITE)
    if r.back:
        _cape(r, draw, how, hands)
        if p.strike:
            for s in (-1, 1):
                arm(s)
        _collar(r, draw)
    head_skull(r, draw, SKIN_V, ears=False)
    if not r.back:
        # a red light round his eyes: it comes and goes as he stands, and burns in the bite
        e1, e2, ey, _, _ = face_anchor(r)
        burn = (0.0, 0.35, 0.6)[t] if not p.acting else 0.95
        if burn:
            for ex in (e1, e2):
                glow(draw, ex, ey + 0.4, 4.2, IRIS, burn, rings=2)
        head_face(r, draw, SKIN_V, iris=IRIS, mood="sharp", mouth=None, blush=True, brows=True,
                  brow_color=HAIR, lash=(52, 30, 60), tilt=0.5 if p.acting else 0.0)
        _mouth(r, draw, bite=p.strike)
    _hair(r, draw)
    _ears(r, draw)
    if p.ready and (d or r.front):
        side = d if d else -1
        _drape(r, draw, hands[side])
        rig_hand_at(r, draw, side, hands[side], WHITE)
    if p.strike and not r.back:
        if d:
            a0, a1 = (-48, 28) if d > 0 else (228, 152)
            slash(draw, cx + d * 4.0, r.sh_y + 3.0, 16.0, a0, a1, ARC, width=4.0, rim=ARC_RIM)
            arm(d)
        else:
            slash(draw, cx, r.sh_y - 1.0, 15.0, 152, 28, ARC, width=3.8, squash=0.86, rim=ARC_RIM)


def main():
    generate_character("vampire", draw_func=draw_vampire)


if __name__ == "__main__":
    main()
