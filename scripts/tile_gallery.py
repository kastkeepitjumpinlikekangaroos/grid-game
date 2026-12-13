#!/usr/bin/env python3
"""Contact sheets and little scenes for the terrain tileset.

The review loop for tile art, in the same spirit as sprite_gallery.py and the
projectile gallery: a tile is never seen alone. Ground is seen as a field of
itself, where any mark near an edge becomes a grid; a tree is seen in a forest
of itself; and everything is seen with a character standing in it for scale.

    python3 scripts/tile_gallery.py /tmp/tilegallery           # draws the atlas from generate_tiles.py
    python3 scripts/tile_gallery.py /tmp/tilegallery --atlas   # uses the committed sprites/tiles.png
    python3 scripts/tile_gallery.py /tmp/tilegallery --map worlds/the_meadow.json --at 60,60

Writes:
  sheet.png    every tile, its four rows side by side, labelled
  fields.png   each tile laid out as a patch in a field of grass (a town's blocks as two walls
               meeting, so each face shows its four variants)
  scenes.png   the bright maps' biomes and the space maps' arena, composed
  town.png     a town: its buildings (a ring of walls round a core of roof) and its streets' props
  wilds.png    the detail grounds lying in swathes over their plain ground, a farm's fields, and
               the wilds' props, biome by biome
  buildings.png  the MMO's buildings players walk into: a street of their doors (each its step
               and its sign), the step and the signs on every ground, and a tavern, a shop and a
               bank inside, a room each
  map_*.png    with --map: a window of a real map around --at (default: its centre)

Scenes are composed the way GLGameRenderer draws the world -- ground, pools and
the ground under props first, then blocks and props back to front -- at atlas
resolution, which is 1.25x what a 1x screen shows and 0.6x a HiDPI one.
"""

import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cliff_art  # noqa: E402
import generate_tiles as gt  # noqa: E402
from sprite_base import DRAW_SIZE, FOOT_LINE  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CW, CH = gt.CELL_W, gt.CELL_H
FORMS = {tid: form for (tid, name, form, fn) in gt.TILES}
NAMES = {tid: name for (tid, name, form, fn) in gt.TILES}
# A prop's own ground (Tile.ground in Tile.scala); grass unless listed
PROP_GROUND = {18: 16, 19: 16, 24: 3, 25: 2, 28: 16, 31: 21, 37: 2, 38: 8, 39: 8,
               43: 42, 44: 42, 46: 45, 47: 45, 49: 45, 51: 50, 52: 50, 54: 50, 55: 45,
               65: 22, 66: 22, 67: 3, 68: 22, 69: 22, 72: 3, 73: 22,
               85: 23, 87: 21, 88: 6, 89: 3, 90: 21, 91: 3, 92: 21,
               97: 22, 98: 22, 99: 22, 100: 95, 101: 95, 102: 95, 103: 95, 104: 95, 105: 95,
               109: 106, 112: 23, 114: 23, 117: 23, 121: 21, 122: 3, 127: 3, 128: 3,
               134: 131, 135: 131, 136: 16, 143: 140, 144: 3, 146: 23, 147: 3,
               151: 149, 152: 148, 153: 148, 154: 3, 155: 33,
               158: 0, 160: 22, 161: 22, 162: 156, 163: 33,
               168: 164, 169: 164, 170: 164, 171: 164}


def _font(size):
    for path in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                 "/System/Library/Fonts/Helvetica.ttc",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


# Props a map sets out in rows, which pick their variant by Tile.scattered
SCATTERED = {46, 49, 65, 66, 67, 68, 69, 70, 71, 72, 73, 87, 88, 89, 90, 91, 92, 93,
             97, 98, 99, 100, 101, 102, 103, 104, 105, 112, 117, 118, 121, 122, 123, 127, 128,
             134, 135, 136, 137, 143, 144, 146, 147, 151, 152, 153, 154, 155, 158, 160, 161, 162, 163,
             168, 169, 170, 171}   # (113, 115, 120 and 141 pick theirs below)


def scattered(x, y, n=4):
    """Tile.scattered (Tile.scatteredOf with n): a variant that doesn't repeat along a row or a column (Int arithmetic)."""
    h = ((x * 73856093) ^ (y * 19349663)) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 0x5bd1e995) & 0xFFFFFFFF
    h ^= h >> 15
    return (h & 0x7FFFFFFF) % n


def one_in(x, y, n):
    """Tile.oneIn: whether (x, y) is one cell in n, by a hash of its own (Int arithmetic)."""
    h = ((x * 83492791) ^ (y * 50331653)) & 0xFFFFFFFF
    h ^= h >> 15
    h = (h * 0x2c1b3c6d) & 0xFFFFFFFF
    h ^= h >> 12
    h = (h * 0x297a2d39) & 0xFFFFFFFF
    h ^= h >> 15
    return (h & 0x7FFFFFFF) % n == 0


def variant_at(tid, x, y):
    """Tile.variantAt, for the tiles that pick a variant by position."""
    if tid == 113:   # the great tree: scattered, its parrot (3) one tree in sixteen
        v = scattered(x, y)
        return 2 if v == 3 and not one_in(x, y, 4) else v
    if tid == 115:   # the black water: a pad one cell in twelve, a lotus one in forty-eight, else a sheen
        if one_in(x, y, 12):
            return 3 if one_in(y, x, 4) else 1
        return scattered(x, y) & 2
    if tid == 120:   # the star paving: a constellation (2, 3) one flag in three, else plain (0, 1)
        return 2 + (scattered(x, y) & 1) if one_in(x, y, 3) else scattered(x, y) & 1
    if tid == 141:   # the Arcanum's glimmer: its rune (3) one cell in eleven, else motes (0 to 2)
        return 3 if one_in(x, y, 11) else scattered(x, y, 3)
    if tid == 16:    # the deck: a quarter of a plate two cells across (Tile.Circuit.variantAt)
        return (x & 1) + 2 * (y & 1)
    if FORMS.get(tid) == gt.GROUND or tid == 17:   # every ground, and open space's skies: scattered
        return scattered(x, y)
    return scattered(x, y) if tid in SCATTERED else ((x * 7 + y * 13) & 0x7FFFFFFF) % 4


def cell(atlas, tid, frame):
    return atlas.crop((tid * CW, frame * CH, tid * CW + CW, frame * CH + CH))


def ground_under(grid, x, y):
    """Tile.groundUnder: the prop's own ground if it is next to some, else the first
    walkable neighbour (south, east, west, north), else its own."""
    own = PROP_GROUND.get(grid[y][x], 0)
    first = None
    for (nx, ny) in ((x, y + 1), (x + 1, y), (x - 1, y), (x, y - 1)):
        if 0 <= ny < len(grid) and 0 <= nx < len(grid[0]):
            t = grid[ny][nx]
            if FORMS.get(t) == gt.GROUND:
                if t == own:
                    return own
                if first is None:
                    first = t
    return first if first is not None else own


def ground_beside(grid, x, y):
    """Cliffs.groundUnder: the ground or pool that shows under a cell of rock where its corners are
    rounded off, which is at a corner neither of whose two edge neighbours is its own rock: the first
    among the neighbours at such corners (south, east, west, north); a prop's own ground for a prop;
    None where none shows."""
    own = grid[y][x]

    def open_(nx, ny):
        return not (0 <= ny < len(grid) and 0 <= nx < len(grid[0])) or grid[ny][nx] != own
    s_, e_, w_, n_ = open_(x, y + 1), open_(x + 1, y), open_(x - 1, y), open_(x, y - 1)
    for (dx, dy, at_corner) in ((0, 1, s_ and (e_ or w_)), (1, 0, e_ and (s_ or n_)), (-1, 0, w_ and (s_ or n_)),
                                (0, -1, n_ and (e_ or w_))):
        nx, ny = x + dx, y + dy
        if at_corner and 0 <= ny < len(grid) and 0 <= nx < len(grid[0]):
            t = grid[ny][nx]
            if FORMS.get(t) in (gt.GROUND, gt.POOL):
                return t
            if FORMS.get(t) == gt.PROP:
                return PROP_GROUND.get(t, 0)
    return None


def compose(atlas, grid, tick=0, sprites=()):
    """Draw a grid of tile ids ([row][col], row = world y) the way the game does."""
    h, w = len(grid), len(grid[0])
    width = (w + h) * 40 + CW
    height = (w + h) * 20 + CH + 20
    ox, oy = h * 40 + 20, CH - 10
    img = Image.new("RGBA", (width, height), (150, 200, 240, 255))

    def at(x, y):
        return ox + (x - y) * 40, oy + (x + y) * 20

    def put(tid, frame, x, y):
        sx, sy = at(x, y)
        c = cell(atlas, tid, frame)
        img.alpha_composite(c, (int(sx - 40), int(sy - (CH - 20))))

    # the rock that stands in masses, drawn as the game draws it (Cliffs, cliff_art.py)
    rock = cliff_art.grid_levels(grid)
    for y in range(h):
        for x in range(w):
            t = grid[y][x]
            form = FORMS[t]
            variant = ((x * 7 + y * 13) & 0x7FFFFFFF) % 4
            if form == gt.GROUND:
                put(t, variant_at(t, x, y), x, y)
            elif form == gt.POOL:
                put(t, variant_at(t, x, y) if t in gt.STILL_POOLS else (tick + x * 7 + y * 13) % 4, x, y)
            elif form == gt.PROP:
                g = ground_under(grid, x, y)
                put(g, variant_at(g, x, y), x, y)
            elif (x, y) in rock:
                under = ground_beside(grid, x, y)
                if under is not None:
                    put(under, (tick + x * 7 + y * 13) % 4 if FORMS[under] == gt.POOL else variant_at(under, x, y), x, y)
    for y in range(h):
        for x in range(w):
            t = grid[y][x]
            form = FORMS[t]
            if (x, y) in rock:
                sx, sy = at(x, y)
                cliff_art.draw_rock(img, atlas, len(gt.TILES), grid, rock, x, y, sx, sy)
            elif form == gt.BLOCK:
                put(t, (tick + x * 7 + y * 13) % 4, x, y)
            elif form == gt.PROP:
                put(t, variant_at(t, x, y), x, y)
            for (sxw, syw, spr) in sprites:
                if (sxw, syw) == (x, y):
                    sx, sy = at(x, y)
                    # soles on the cell's middle, as the game stands a frame (its foot line)
                    img.alpha_composite(spr, (int(sx - spr.width / 2),
                                              int(sy - spr.height * FOOT_LINE / float(DRAW_SIZE))))
    return img


def character(name="wizard"):
    """One idle frame, scaled so it stands in the scene as it does in game (48 display
    px against a 40-px-wide cell, so 96 atlas px)."""
    sheet = Image.open(os.path.join(ROOT, "sprites", name + ".png")).convert("RGBA")
    return sheet.crop((0, 0, 128, 128)).resize((96, 96), Image.LANCZOS)


def sheet(atlas, out):
    tiles = sorted(FORMS)
    cols = 6
    font = _font(13)
    pad = 8
    tile_w = CW * 4 + pad * 5
    tile_h = CH + 26
    rows = (len(tiles) + cols - 1) // cols
    img = Image.new("RGBA", (tile_w * cols, tile_h * rows), (92, 96, 110, 255))
    d = ImageDraw.Draw(img)
    for i, tid in enumerate(tiles):
        x0, y0 = (i % cols) * tile_w, (i // cols) * tile_h
        for f in range(4):
            img.alpha_composite(cell(atlas, tid, f), (x0 + pad + f * (CW + pad), y0))
        d.text((x0 + pad, y0 + CH + 4), f"{tid} {NAMES[tid]} ({FORMS[tid]})", font=font, fill=(255, 255, 255))
    img.save(os.path.join(out, "sheet.png"))


def fields(atlas, out):
    """Each tile as a 5x5 patch (props and blocks a cluster, pools a pond) in grass."""
    tiles = sorted(FORMS)
    font = _font(14)
    patches = []
    for tid in tiles:
        g = [[0] * 7 for _ in range(7)]
        form = FORMS[tid]
        for y in range(1, 6):
            for x in range(1, 6):
                if form in (gt.GROUND, gt.POOL):
                    g[y][x] = tid
                elif tid in gt.VARIED_BLOCKS:
                    # two walls meeting: four cells along each, so each face shows its four variants
                    if (y == 4 and x <= 4) or (x == 4 and y <= 4):
                        g[y][x] = tid
                elif (x, y) in ((2, 2), (3, 2), (2, 3), (4, 4), (3, 4), (4, 3)):
                    g[y][x] = tid
        if form == gt.PROP and PROP_GROUND.get(tid, 0) != 0:
            own = PROP_GROUND[tid]
            for y in range(7):
                for x in range(7):
                    if g[y][x] == 0:
                        g[y][x] = own
        p = compose(atlas, g)
        ImageDraw.Draw(p).text((10, 8), f"{tid} {NAMES[tid]}", font=font, fill=(20, 30, 40))
        patches.append(p.resize((p.width // 2, p.height // 2), Image.LANCZOS))
    cols = 6
    pw, ph = patches[0].size
    img = Image.new("RGBA", (pw * cols, ph * ((len(patches) + cols - 1) // cols)), (150, 200, 240, 255))
    for i, p in enumerate(patches):
        img.alpha_composite(p, ((i % cols) * pw, (i // cols) * ph))
    img.save(os.path.join(out, "fields.png"))


# Scene legend: one character per tile
LEGEND = {
    ".": 0, "f": 20, "p": 6, "d": 21, "s": 2, "n": 8, "i": 9, "k": 40, "c": 22, "o": 3,
    "w": 1, "W": 7, "L": 10, "T": 5, "B": 34, "R": 35, "M": 36, "P": 37, "N": 38, "S": 39,
    "C": 29, "V": 17, "O": 28, "X": 18, "#": 16, "I": 41, "F": 12, "K": 25, "Y": 24, "U": 26,
    "H": 31, "A": 11, "Z": 4, "E": 15, "G": 32, "m": 27, "g": 33,
    "r": 42, "a": 30, "t": 43, "q": 44, "e": 45, "+": 46, "y": 47, "Q": 48, "l": 49,
    "u": 50, "j": 51, "b": 52, "D": 53, "x": 54, "z": 55,
    "1": 58, "2": 59, "3": 60, "4": 61, "5": 62, "6": 63, "7": 64, "8": 65, "9": 66, "0": 67,
    "!": 68, "*": 69, "h": 70, "^": 71, "|": 72, "@": 73,
}

SCENES = {
    "meadow": [
        "TTTTTTTTTTTT",
        "TTTBBTTTTBTT",
        "TB....fff.BT",
        "T..M..ppp..T",
        "T.fB..p.R..T",
        "T....pp..www",
        "TR..pp..wwww",
        "T..pp.C.wwww",
        "T.pp..C..www",
        "TppffMB....T",
        "Tp....f..MTT",
        "TTTTTTTTTTTT",
    ],
    "lagoon": [
        "WWWWWWWWWWWW",
        "WwwwwwwwwwwW",
        "WwssssssssWW",
        "WssP..sKsssw",
        "Wss..kkkk.sw",
        "Wws.Pk..k.sw",
        "Wwss.kwwkRsw",
        "Wws..kwwk.sw",
        "WwsR.kkkkPsw",
        "WwssP..ssssw",
        "WwwssssssswW",
        "WWWWwwwwwwWW",
    ],
    "snowglobe": [
        "NNNNNNNNNNNN",
        "NNNnnNNNnnNN",
        "Nn..nnnn..nN",
        "Nn.S.iii.RnN",
        "NnnniiiiinnN",
        "NnniiiIiiinN",
        "NnnniiiiinnN",
        "NnR.niiinS.N",
        "Nn..Nnnnn.nN",
        "NnnnnnnIInnN",
        "NNnnnnnnnnNN",
        "NNNNNNNNNNNN",
    ],
    "volcano": [
        "GGGGGGGGGGGG",
        "GLLLLLLLLLGG",
        "GLrrrrrrrLLG",
        "GLrtrraarrLG",
        "GLrrraaqrrLG",
        "GLrrrrrrrtLG",
        "GLqrrLLrrrLG",
        "GLrrLLLLrrLG",
        "GLrtrLLrqrLG",
        "GLLrrrrrrLLG",
        "GGLLLLLLLLGG",
        "GGGGGGGGGGGG",
    ],
    "graveyard": [
        "zzyzzzzyzzzz",
        "zQQQQzzQQQQz",
        "yQeeeeeee+Qy",
        "yQe+e+eceeQy",
        "yye+eleceyey",
        "yeeeeeecc+ey",
        "yQeyeecce+Qy",
        "yQe+eeceleQy",
        "yQeeeQQceeQy",
        "yQ+e+QQe+eQy",
        "zQQQQzyQQQQz",
        "zzzyzzzzzyzz",
    ],
    "desert": [
        "DDDDDDDDDDDD",
        "DDuuuuuuuDDD",
        "DuujuuuubuuD",
        "DuuuussuuuuD",
        "DubuswwsujuD",
        "DuuuswwsuuuD",
        "DuxuussuuuuD",
        "DuuuuuuooZuD",
        "DujuuuuoobuD",
        "DDuuubuuuuDD",
        "DDDuuuuuuDDD",
        "DDDDDDDDDDDD",
    ],
    "space": [
        "OOOOOOOOOOOO",
        "OVVVVVVVVVVO",
        "OVV######VVO",
        "OV###XX###VO",
        "OV##X####XVO",
        "OV##X#OO#XVO",
        "OV#####OO#VO",
        "OV##X####XVO",
        "OV###XX###VO",
        "OVV######VVO",
        "OVVVVVVVVVVO",
        "OOOOOOOOOOOO",
    ],
}


def scenes(atlas, out):
    wizard = character("wizard")
    druid = character("druid")
    imgs = []
    for name, rows in SCENES.items():
        grid = [[LEGEND[ch] for ch in row] for row in rows]
        spr = [(5, 5, wizard), (7, 4, druid)]
        imgs.append(compose(atlas, grid, sprites=spr))
    w = sum(i.width for i in imgs[:2])
    rows_n = (len(imgs) + 1) // 2
    h = max(i.height for i in imgs) * rows_n
    img = Image.new("RGBA", (w, h), (150, 200, 240, 255))
    for k, im in enumerate(imgs):
        img.alpha_composite(im, ((k % 2) * imgs[0].width, (k // 2) * im.height))
    img.save(os.path.join(out, "scenes.png"))


# A town: houses and a hall (a ring of walls round a core of roof), a keep, a temple with its
# colonnade, cottages on a lawn, and what stands in the square between them
TOWN = [
    "cccccccccccccccccccc....",
    "c1111111c11111c33333c.h.",
    "c1222221c12221c34443c...",
    "c1222221c12221c34443c.^.",
    "c1111111c11111c34443c...",
    "cc*cccc!cccc*cc33333c555",
    "cccccccccccccccccc*cc555",
    "c8888cc@cc99cc6666666555",
    "ccccccccccc9cc6444446...",
    "c!cc0cc*cc!ccc6444446.h.",
    "oooooooooocc*c6444446...",
    "o|o|o|o|oocccc6666666.^.",
    "o7777777oocc8cccccccc...",
    "o7222227o|cc8cc!cc*cc.h.",
    "o7222227oocccccccccc5555",
    "o7777777o|c0ccc@cccc5555",
    "oooooooooocccccccccc5555",
]


def town(atlas, out):
    grid = [[LEGEND[ch] for ch in row] for row in TOWN]
    wizard, druid = character("wizard"), character("druid")
    img = compose(atlas, grid, sprites=[(5, 6, wizard), (11, 10, druid), (12, 15, wizard), (21, 12, druid)])
    img.save(os.path.join(out, "town.png"))


# The wilds: each detail ground in swathes over the plain ground it is a kind of (where a swathe
# shows as a lattice, or as confetti, is here), a farm's fields in rows, and the props of each
# biome. (A legend each: the scenes above have used the alphabet up.)
WILDS = [
    ("wood", {".": 0, "t": 74, "l": 75, "m": 27, "f": 20, "T": 5, "S": 86, "M": 93},
     ["TTTTTTTTTTTTTTTT",
      "TllllTT...ttttTT",
      "Tlllllll..tttttT",
      "TlSllllll..ttttT",
      "T.lllSll....tt.T",
      "T..lll.....M...T",
      "Tmmm......M.M.fT",
      "Tmmmmm......fffT",
      "TmmmSmmm..fffffT",
      "TTTTTTTTTTTTTTTT"], ((8, 4), (3, 6))),
    ("farm", {".": 0, "p": 6, "w": 83, "u": 84, "d": 21, "C": 87, "H": 70, "G": 88, "T": 5},
     ["................",
      ".wwwwwwpuuuuuuu.",
      ".wwwwwwpuuuuCuu.",
      ".wwwCwwpuuuuuuu.",
      ".wwwwwwpuuuuuuu.",
      "pppppppGpppppppp",
      ".wwwwwwp.H..H..T",
      ".wwwwwwp.......T",
      ".wwwwwwp..dCd..T",
      ".......p..ddd.TT"], ((6, 5), (2, 2), (10, 3))),
    ("badlands", {"d": 21, "c": 82, "m": 23, "g": 33, "R": 85, "F": 92, "Y": 90, "r": 35},
     ["dddddddddddddddd",
      "dcccccdddgggggdd",
      "dccccccddggggggd",
      "dcccYcccddgggrdd",
      "ddccccdddFddgddd",
      "dddddddddddddYdd",
      "ddmmmmmRdddddddd",
      "dmmmRmmmmmddcccd",
      "dmmmmmRmmmdccccd",
      "dddmmmmmdddddddd"], ((7, 4), (3, 7), (12, 2))),
    ("cold", {"n": 8, "s": 76, "i": 9, "k": 77, "N": 38, "I": 41},
     ["NNNNNNNNNNNNNNNN",
      "NnnnssssnnnnnnnN",
      "NnnssssssnnnnnnN",
      "NnnnsssssnniiinN",
      "NnnnnsssnniikkiN",
      "NnssnnnnniikkkiN",
      "NssssnnnniikkkiN",
      "NsssssnnnniikiiN",
      "NnsssnnnnnniiinN",
      "NNNNNNNNNNNNNNNN"], ((6, 3), (12, 5))),
    ("shore and desert", {"s": 2, "h": 78, "w": 1, "u": 50, "r": 79, "U": 91, "J": 51, "o": 3, "b": 89},
     ["wwwwwwwwwwwwwwww",
      "wwssshhhhsssuuuu",
      "wsshhhhhssuuuuuu",
      "wsshhhsssuurrrru",
      "wssssssuuurrrrru",
      "wshhhssuuurrrJuu",
      "wsshhhsuuuurruuu",
      "wsssssoooooouuuu",
      "wssssobUoUboJuuu",
      "wwsssoooooouuuuu"], ((5, 3), (11, 4), (8, 8))),
    ("volcano and graveyard", {"r": 42, "c": 80, "L": 10, "q": 44, "e": 45, "x": 81, "+": 46, "l": 49, "M": 93},
     ["LLLLLLLLeeeeeeee",
      "Lrrccccreexxxxee",
      "Lrcccccreexxxx+e",
      "Lrccqccreeexxxee",
      "Lrrccccre+eeelee",
      "Lrrrrrrreeexxeee",
      "Lrcccrrreexxxxxe",
      "Lccccqrre+exxxMe",
      "Lrcccrrreeeeeeee",
      "LLLLLLLLeeeeeeee"], ((3, 4), (12, 3))),
    ("the hollow", {".": 106, "l": 107, "h": 108, "M": 109, "p": 110, "F": 111, "c": 112, "m": 23, "L": 49, "S": 87,
                    "r": 35, "D": 47},
     ["MMMMMMMMMMMMMMMM",
      "MllllM...hhhhhhM",
      "MlllllMl..hhhhhM",
      "MllLllll...hhh.M",
      "M.lll.....hhhr.M",
      "FFFFFFF.mmmmmm.M",
      "Fpppppp.mmcmmm.M",
      "FpppSpp.mmmmmD.M",
      "Fpppppp..mmm...M",
      "FFFFFFF........M"], ((8, 4), (3, 6), (11, 3))),
    ("the tangle", {".": 0, "m": 27, "f": 20, "l": 75, "t": 74, "w": 115, "M": 114, "J": 113, "G": 116, "g": 117,
                    "a": 23, "p": 40, "r": 85, "s": 3, "S": 67},
     ["JJJJJJJllllJJJJJ",
      "JlllllJllglllJJJ",
      "JllgllllllllllJJ",
      "aaaaaaappaaaaaaa",
      "aMwwwwwppwwwwMaa",
      "awwwwwwppwwwwwwa",
      "aMwwwwwppwwwMwaa",
      "aaaraaappaaagaaa",
      "mmGmmmmppffmmGmm",
      "mmmmfmmppmmfmmmm"], ((8, 2), (8, 8), (4, 8))),
    ("the aerie", {".": 0, "t": 74, "f": 20, "g": 33, "d": 21, "c": 118, "s": 119, "*": 120, "n": 121, "R": 122,
                   "P": 38, "o": 28, "C": 72, "S": 3, "r": 35},
     ["cccccccccccccccc",
      "ccggggggccccsssc",
      "cg..t...gccssRsc",
      "cg.f..P.gccsosss",
      "cg......gccsssss",
      "cgg..f.ggcccsssc",
      "ccgSSSSgcccccccc",
      "cdd*****ddddddcc",
      "cdd*C**CddnddddR",
      "cdddddddnddrdddc"], ((4, 3), (13, 4), (10, 8))),
    ("the shogunate", {".": 0, "p": 124, "S": 123, "B": 125, "y": 126, "T": 127, "L": 128, "H": 129, "r": 130, "w": 1,
                       "s": 3, "M": 109, "l": 75, "m": 27, "g": 33},
     ["BBBBBllll.SSpppp",
      "BBlllllB..SpppSp",
      "BlllLllll.ppSppp",
      "wwwwwwrrrwwwwwww",
      "wwwwwwrrrwwwwwww",
      "yyyyyy...sssssss",
      "yyyyyy..TsLsTsLs",
      "yyyyyy...sssssss",
      "yyyyyy..mmM.gHHH",
      "yyyyyy...mm.gHHH"], ((8, 2), (7, 6), (13, 2))),
    # a street between towers (walls lit where it runs, roofs a storey up behind), signs and a vending machine against
    # them; a quay and the canal; the stacks' racks on the deck; the reactor's coolant in its steel rim; containers
    ("the metropolis", {".": 131, "k": 13, "1": 132, "2": 133, "N": 134, "V": 135, "R": 136, "c": 16, "C": 137,
                        "o": 138, "w": 1, "W": 7, "P": 90},
     ["2222211..kkk..1122",
      "222221N..kkk..V122",
      "1111111..kkk..1111",
      "....P....kkk.....N",
      "kkkkkkkkkkkkkkkkkk",
      "wwwwwwwwwkkkwwwwww",
      "WWWWWWWWWkkkWWWWWW",
      "kkkkkkkkkkkkkkkkkk",
      "cRRRRRcc..kkkkookk",
      "cccccccc..kkooookk",
      "cRRRRRcc.C.kkookkk",
      "cccccccc.CC..kkk.."], ((4, 3), (11, 3), (8, 9))),
    ("the arcanum", {".": 140, "g": 141, "a": 142, "R": 143, "B": 144, "p": 145, "A": 146, "T": 147, "s": 3, "m": 23,
                     "v": 33, "c": 24},
     ["ssspsBsBsBpss..g",
      "spssspsssspsR..g",
      "ssppss.....g....",
      "....R...R...R.g.",
      "aaaaaaa..aaaaaaa",
      "aaaaaaa..aaaaaaa",
      "mmmAmm....vvvvvv",
      "mmmmmmg...vvTvvv",
      "mmAmm.c.c.vvvvTv",
      "mmmmm..c..vvvvvv"], ((4, 2), (8, 5), (12, 8))),
    # the Carnival's: the midway's sawdust between booths and festoons, turf and a wagon, the pier's boards over the bay,
    # the mirrors' paving and its mirrors in a hedge, the ghost train's yard on gravel
    ("the carnival", {".": 148, "s": 149, "b": 150, "B": 151, "F": 152, "W": 153, "M": 154, "G": 155, "w": 1, "p": 3,
                      "h": 34, "v": 33, "c": 22},
     ["BBBBs...F..hhhhh",
      "ssssss....MpppMh",
      "sFsssss...ppppph",
      "BBBBs..W..pMpMph",
      "wwwwbbbbbbbbbwww",
      "wwwwbbbbFbbbbwww",
      "..W...vvvvvvvv..",
      ".....vGGGvvvGvv.",
      "..F..vvvvccvvvv.",
      "......vvGvvvvvF."], ((4, 2), (8, 5), (12, 8))),
    # the Ironpeaks': the slag heaps' clinker with rusted scrap and a quench pool, the forge vale's cobbles with forges and
    # anvils, the pine steeps' needles under firs, the causeway's columns' tops, the quarry's gravel with its derricks
    ("the ironpeaks", {".": 0, "s": 156, "n": 157, "f": 158, "x": 159, "F": 160, "A": 161, "S": 162, "D": 163,
                       "c": 22, "v": 33, "d": 21, "w": 1},
     ["sssSssccccFcc..f",
      "sSsswscAcccccn.f",
      "ssswwsccFccAcnnf",
      "sssssScccccccnfn",
      "xxxxx..vvvvvvnnn",
      "xxxxxx.vDvvDvvnf",
      "xx.xxx.vvvvvvvnn",
      "xxxxx..vvDvvvvfn",
      "..xx...vvvvvDvnn",
      ".......vvvvvvvff"], ((4, 2), (8, 5), (12, 8))),
    # the Reef's: the coral forest's grit under branching coral, the kelp woods' weed under the kelp, the drowned city's
    # mosaics with a column standing on them, the wreck field's silt with its wrecks, a tide pool, a shell lamp on the seabed
    ("the reef", {".": 164, "g": 165, "w": 166, "m": 167, "T": 168, "K": 169, "W": 170, "L": 171, "c": 72, "p": 1,
                  "d": 21, "s": 2},
     ["ggTgg..wwKwwKw..",
      "gTgggg.wKwwwwK..",
      "ggggTg..wwKww...",
      "......L.........",
      "mmmmmm...dddWdd.",
      "mcmmmc..dWddddd.",
      "mmmmmm..ddddWdd.",
      "mmcmmm....ppp...",
      "..........pppss.",
      "....L.....sssss."], ((4, 3), (8, 6), (12, 8))),
]


def wilds(atlas, out):
    people = (character("wizard"), character("druid"))
    font = _font(14)
    imgs = []
    for (name, legend, rows, at) in WILDS:
        grid = [[legend[ch] for ch in row] for row in rows]
        im = compose(atlas, grid, sprites=[(x, y, people[i % 2]) for i, (x, y) in enumerate(at)])
        ImageDraw.Draw(im).text((10, 8), name, font=font, fill=(20, 30, 40))
        imgs.append(im)
    w, h = imgs[0].size
    img = Image.new("RGBA", (w * 2, h * ((len(imgs) + 1) // 2)), (150, 200, 240, 255))
    for k, im in enumerate(imgs):
        img.alpha_composite(im, ((k % 2) * w, (k // 2) * h))
    img.save(os.path.join(out, "wilds.png"))


# The MMO's buildings: a street of doors, each marked by its sign with its step before it (which is
# where stepping in takes you inside), the step and the signs on every other ground, and a room of
# each kind inside (the near walls left off, as a doll's house). The two walls behind a room are
# its back walls; its door out is a gap in the left one, the step in it.
BUILDINGS = [
    ("a street of doors", {"c": 22, "1": 58, "2": 59, "3": 60, "4": 61, "5": 62, "T": 94, "S": 97, "s": 98, "b": 99,
                           "*": 69, "!": 68, "@": 73},
     ["cccccccccccccccccccc",
      "c11111cc33333cc5555c",
      "c12221cc34443cc5555c",
      "c11111cc33333cc5555c",
      "cTTTSccsTTTcccTTTbcc",
      "cTTTcccccTTTccTTTccc",
      "c*cccc@cccccc!ccc*cc",
      "cccccccccccccccccccc"], ((5, 6), (9, 7), (16, 6))),
    ("the step and the signs on snow, sand, a deck and boards", {"n": 8, "u": 2, "#": 16, ".": 95, "T": 94, "S": 97,
                                                                "s": 98, "b": 99, "N": 38, "P": 37, "X": 18},
     ["nnnnnnnnnnuuuuuuuuuu",
      "nNnnnnnnnnuuuuuuuPuu",
      "nnTTTSnnnnuuTTTsuuuu",
      "nnTTTnnnnnuuTTTuuuuu",
      "nnnnnnnnnnuuuuuuuuuu",
      "##########..........",
      "##TTTb####..TTTS....",
      "##TTT#####..TTT.....",
      "#X########..........",
      "####################"], ((4, 4), (14, 4), (4, 8), (14, 8))),
    ("a tavern", {"H": 58, ".": 95, "r": 96, "T": 94, "t": 100, "B": 101, "C": 102, "S": 103, "F": 104, "L": 69},
     ["HHHHHHHHHHHHHHH",
      "HBBBBBB..LFL.BH",
      "H........rrr..H",
      "H........rrr..H",
      "HCCCCCC..rrr..H",
      "H.............H",
      "H..t...t...t..H",
      "H.............H",
      "HB..t...t...t.H",
      "HHHHHHTTTHHHHHH"], ((4, 1), (6, 5), (10, 7))),
    ("a shop", {"H": 58, ".": 95, "T": 94, "B": 101, "C": 102, "S": 103, "k": 66, "F": 104, "t": 100},
     ["HHHHHHHHHHHHHHH",
      "HSSSSSSSSSSSSkH",
      "HS...........BH",
      "HS.....CCCCC..H",
      "HS............H",
      "HS...t....t...H",
      "HS............H",
      "Hk.........B..H",
      "Hkk.........BBH",
      "HHHHHTTTHHHHHHH"], ((5, 2), (6, 5))),
    ("a bank", {"L": 63, ".": 3, "r": 96, "T": 94, "C": 102, "S": 103, "X": 105, "F": 104, "O": 72, "*": 69},
     ["LLLLLLLLLLLLLLL",
      "L.*XXXXXXXXX*.L",
      "L.............L",
      "L..CCCCCCCCC..L",
      "L.....rrr.....L",
      "L.O...rrr..O..L",
      "L.....rrr.....L",
      "L.O...rrr..O..L",
      "L.....rrr.....L",
      "LLLLLLTTTLLLLLL"], ((4, 2), (7, 6))),
]


def buildings(atlas, out):
    people = (character("wizard"), character("druid"))
    font = _font(14)
    imgs = []
    for (name, legend, rows, at) in BUILDINGS:
        grid = [[legend[ch] for ch in row] for row in rows]
        im = compose(atlas, grid, sprites=[(x, y, people[i % 2]) for i, (x, y) in enumerate(at)])
        ImageDraw.Draw(im).text((10, 8), name, font=font, fill=(20, 30, 40))
        imgs.append(im)
    w = max(i.width for i in imgs)
    h = max(i.height for i in imgs)
    img = Image.new("RGBA", (w * 2, h * ((len(imgs) + 1) // 2)), (150, 200, 240, 255))
    for k, im in enumerate(imgs):
        img.alpha_composite(im, ((k % 2) * w, (k // 2) * h))
    img.save(os.path.join(out, "buildings.png"))


def map_window(atlas, out, path, at, radius=14):
    import map_audit   # (the one reader of a map's cells, whichever way they are written)
    data = json.load(open(path))
    rows = map_audit.cells_of(data)
    cx, cy = at if at else (data["width"] // 2, data["height"] // 2)
    x0, y0 = max(0, cx - radius), max(0, cy - radius)
    x1, y1 = min(data["width"], cx + radius), min(data["height"], cy + radius)
    grid = [row[x0:x1] for row in rows[y0:y1]]
    img = compose(atlas, grid, sprites=[(cx - x0, cy - y0, character("wizard"))])
    name = os.path.splitext(os.path.basename(path))[0]
    img.save(os.path.join(out, f"map_{name}_{cx}_{cy}.png"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--atlas", action="store_true", help="use the committed sprites/tiles.png")
    ap.add_argument("--map", help="also compose a window of this world file")
    ap.add_argument("--at", help="x,y the map window is centred on")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    if args.atlas:
        atlas = Image.open(os.path.join(ROOT, "sprites", "tiles.png")).convert("RGBA")
    else:
        atlas = gt.build_atlas()
    sheet(atlas, args.out)
    fields(atlas, args.out)
    scenes(atlas, args.out)
    town(atlas, args.out)
    wilds(atlas, args.out)
    buildings(atlas, args.out)
    if args.map:
        at = tuple(int(v) for v in args.at.split(",")) if args.at else None
        map_window(atlas, args.out, args.map, at)
    print(f"Wrote {args.out}/sheet.png, fields.png, scenes.png, town.png, wilds.png, buildings.png")


if __name__ == "__main__":
    main()
