# scripts

The asset generators and their galleries (Python), and the packaging scripts. Every asset in
`sprites/`, `sounds/` and the generated maps in `worlds/` comes from here.

| Assets | Generate | Judge | Doc |
|---|---|---|---|
| tiles | `python3 scripts/generate_tiles.py` → `sprites/tiles.png` | `python3 scripts/tile_gallery.py /tmp/tilegallery` | below |
| maps | `python3 scripts/generate_maps.py` → every map but the four space arenas | `--preview <dir>`; `python3 scripts/map_audit.py --out <dir>` (is there room to walk on every map) | below |
| the MMO's world | `python3 scripts/generate_realm.py` → `worlds/the_realm.json` and its nine zones, `worlds/realm/*.json` (half a minute, a process a zone) | `--preview <dir>` (the world and each zone a pixel a cell, and their audits); `--only <zones> --out <dir>` for one zone at a time; `python3 scripts/realm_places.py --preview <dir>` (the Citadel, the Acropolis and every place in the wilds, alone); `map_audit.py` holds the zones to their gates' rules too | below, *The MMO's world* |
| character sprites | `python3 scripts/generate_<name>.py`, `generate_all_new_characters.py`; the MMO's mobs, `generate_mobs.py` → `sprites/mob_*.png` | `python3 scripts/sprite_gallery.py /tmp/spritegallery` (the roster), `python3 scripts/sprite_review.py /tmp/review --chars wolf --against sprites` (one character, close up and as the game shows it; `--lint`) | [SPRITES.md](SPRITES.md) |
| sounds | `python3 scripts/generate_sounds.py` → `sounds/*.wav` | by ear: `python3 scripts/sound_audition.py /tmp/audition --before HEAD` (a page, a button for each attack of each character); `sound_roster.py`, `sound_gallery.py`, `sound_audit.py --check` | [SOUNDS.md](SOUNDS.md) |
| items, and the MMO's coin and chest | `python3 scripts/generate_items.py` → `sprites/items.png` | `python3 scripts/item_gallery.py /tmp/itemgallery` | below |
| the app icon | `python3 scripts/generate_icon.py` (`generate_wizard.py` runs it too) | | below |
| readability | (the client's `render_audit`) | `python3 scripts/render_audit.py /tmp/audit` | client/render/CLAUDE.md |

`scripts/balance/` is not an asset's: it is the balance passes' kit, the simulator's runs and the
fit that moves the roster's numbers (*Balance*, at the foot of this file).

The macOS `.app`, the Windows `.exe` and the Linux app and `.deb` (`build_macos_app.sh`,
`build_windows_exe.ps1`, `build_linux_package.sh`) are in src/main/scala/com/gridgame/client/CLAUDE.md
(*Packaging the apps*).

The generators need Pillow (and numpy for the sounds and the audit): `pip install Pillow numpy`,
in a virtualenv if the system Python has neither.

Sprites are pre-rendered images loaded at runtime.

## Tile Sprites
```bash
# Requires Pillow: pip install Pillow
python3 scripts/generate_tiles.py                  # -> sprites/tiles.png
python3 scripts/tile_gallery.py /tmp/tilegallery   # look at it
python3 scripts/tile_gallery.py /tmp/tilegallery --map worlds/the_meadow.json --at 60,52
```

- **Output**: `sprites/tiles.png`, one 80x112 cell per tile id across (2x the 40x56 display
  cell) and four rows down, 94 tiles. The diamond a tile stands on is centred at (40, 92). (The
  game's texture wraps that one row into bands, to stay inside 4096 texels across: `GLTileRenderer`.)
- **The rows depend on the tile's form** (`TileForm`, mirrored in the script's `TILES`): four
  variants for ground and props, four animation frames for pools and moving blocks, one frame
  four times for a block that doesn't move, unless it is one of a town's, which have four variants
  as a prop has (`VARIED_BLOCKS`).
- **Drawn in MapleStory's style with the characters' own kit**: `sprite_base`'s `cel`, `blob`,
  `ink`, `shade` and `lit`, supersampled 4x and resampled down. Flat cel fills, one hard shadow
  tone away from the upper-left light, outlines in a dark version of each part's hue. Round trees,
  fat spotted mushrooms, a scalloped grass lip over brown soil on a cliff.
- **A prop is finished as the characters are**: inked `PROP_INK` (1.35) times heavier than it is
  authored, through `PropDraw`, and ringed with the characters' own contour (`add_contour`), so a
  tree reads at the weight of the figure beside it. Inked lighter and unringed, beside sprites drawn
  pixel for pixel (since the renderer filters the tiles as it does the characters), the terrain read
  as cruder art than the characters standing on it.
- Three rules specific to terrain, all from how the renderer tiles it:
  - **Ground and pools are seamless.** They are cut to the same hard-edged diamond the tileset
    has always used, so neighbours meet exactly. Nothing on them is outlined or shaded toward an
    edge, because any mark that touches the edge of one tile shows up as a grid across a field
    of them. Details sit in the middle. A ground that grows is its own flat colour, its tile's
    `color`, all the way to its edge: where two kinds of it meet, the renderer draws one soft, inked
    edge over the tiles' staircase and paints the higher ground's colour over its neighbour's corner
    (`GroundEdges`; render/CLAUDE.md, *Where two kinds of ground meet*), so the tile must be that
    colour there (`GroundEdgesTest` checks the atlas). This gallery doesn't draw those edges: judge
    them in the game.
  - **A block only inks its bottom edge.** Its top meets its neighbours' and its side faces are
    covered by the block in front, so a line anywhere else draws a seam between every pair of
    blocks in a wall. What is on a side face shows only on the outside of a mass of blocks, which
    is exactly where a cliff's grass lip belongs.
  - **Walkable ground stays quiet.** It covers most of the screen and everything has to read on
    it. The first pass sprinkled little flowers and light flecks on every grass tile, and in game
    the meadow read as confetti. No crumbs either: specks of a pixel or two (on the path, the sand,
    the snow) read as noise beside the characters' clean shapes; a few pebbles or ripples a tile do
    the job. And a detail that one variant has alone sits at the same spot in every tile of it, which
    the renderer picks by position: a lone white flower on a grass variant was a grid of dots.
- Props can be drawn bigger than they are authored (`PROP_SCALE`, through `PropDraw`), which scales
  about the prop's foot but leaves line weights alone, so every prop is inked at the same weight.
- **The space maps' tiles** follow the same rules. The deck (`circuit`) is plates two cells across:
  its four frames are a plate's four quarters, which the game picks by where a cell is
  (`Tile.variantAt`), so every cell draws the whole plate and keeps its quarter; a plate a cell was a
  grid of bathroom tiles, and the thin bright circuit traces before them read as static. Open space
  (`void`) is a pool, flat, its four frames four skies picked by position rather than an animation
  (`STILL_POOLS`, `Tile.animates`): animated, every cell showed the same stars and they stood in a
  lattice. The deck meets it in a rim drawn by the game (`GroundEdges`). The cover (`toxic` jelly,
  `obsidian` glass, `plasma` cores) is props, each cell one rounded object inked all round
  (`rounded_block`): as blocks filling their cells they met in a staircase of seams.
- **The volcano, the graveyard and the desert** (tiles 42-55) follow the same rules, each in its
  own light. The volcano's floor (`cinder`) is dark and warm with nothing glowing on it, so the lava
  beside it is what glows; its trees are burnt black and broken short, embers in their bark, and its
  boulders (`magma_rock`) are split by glowing cracks. The graveyard is painted as moonlight makes it
  (grey-green `dead_grass`, lilac stone, wood gone grey) and the game dims it a little further and
  lets its `lantern`s (a lamp on a post, a carved pumpkin, candles on a stone: a light each in the
  game) put the warmth back; its wood is `cypress`es with bare `dead_tree`s among them, since bare
  trees alone, thin as they are, stood beyond the wall like the bars of a cage. The desert's deep
  sand (`dune`) is the pale beach sand's darker, rippled kin, so the two can lie in drifts across
  one another; `mesa` is the red rock that closes its maps in, with nothing on its top (a mark on
  each was a grid of dots over a plateau of them).
- **The gatehouses between the MMO's zones** (tiles 56 and 57, `_gate_floor` and `_gatehouse`) are
  made to be seen, not to stay quiet: the way through is dark slabs a cell, each set with one of four
  runes in lines of light (cyan, a hot white core; the game lights the floor besides,
  render/CLAUDE.md, *The terrain's own light*), built in pieces as flagstones are; a tower is the
  tallest block but the mesa and the cliff (70), pale cool stone unlike any border's, a band of gold
  under its top and a red banner down each face. A block's top repeats in every cell of a mass of
  them, so a tower has no battlements: a grid of merlons over its top. See *The MMO's world*.
- **A town's tiles** (58-73) are what the MMO's Citadel and Acropolis are built of, and what stands
  out in its wilds. **A building is a mass of blocks**: a ring of its wall, a cell thick (`house`,
  plaster between dark timbers; `hall`, dressed stone; `marble`, a temple's), round a core of its
  roof a storey higher (`roof`, red clay; `slate_roof`); a cottage is all `thatch` and a keep's wall
  all `castle`. So a wall's top is painted as its roof's eaves, a shade deeper than the roof over
  them so the two read as two slopes, and a roof's faces show only their top: 24 pixels over a
  house, 18 over a hall, 16 over a temple (a dormer is drawn inside 16). The roofs are what a town
  reads by from a screen away: red, blue and straw, each its own shape of tile (round feet, blunt
  points, ragged bundles: slates cut square were blue bricks lying flat, and thatch laid in long
  bands was a straw mat).
  - **A roof's covering lies in the picture's own rows**, not along the cell's axes (`_covering`):
    a tile is 20 by 10 and every other row half a tile along, which comes round 40 across and 20
    down, a cell's own step, so every cell's rows meet its neighbours' and a roof of any shape is
    one roof. Rows across the picture read as a slope coming down toward the eye. A few tiles in a
    cell are a tone lighter or darker, by a rule that comes round with the cell too.
  - **These seven blocks have four variants, by where a cell is** (`VARIED_BLOCKS`,
    `Tile.variantAt`: along a wall the four come round in turn): a window, a door, a plain wall, a
    fourth thing. What differs sits in the middle of a face; what runs through a wall (its courses,
    its timbers, its eaves) is at the same heights in all four. What stands at intervals stands
    where two cells meet, half in each: a house's post, a temple's column, a castle's merlon. A
    course of stone has no joint at a cell's edge (`_ashlar`). On a top the four differ by one
    tile's tone or a line of moss and no more: a variant is every fourth cell of a row, and
    anything seen from a screen away (blobs of moss, a thatch's crossed spars) was a lattice.
  - **A castle's battlements are painted on its faces**, the walk's colour running out between the
    merlons, for the reason a gatehouse's tower has none.
  - **A block's top goes on last and its faces are resampled apart.** The top is painted after the
    faces and 1.6 pixels past its own edge (`TOP_GROW`): the darker face under an eaves bled into
    the top's edge as it was resampled, a dashed line between every two cells of a roof. And the two
    faces are resampled as two halves (`SPLIT_FACES`): as one picture, a left face's last column
    took a little of the right face's shade, a faint upright line at every cell along a wall of
    dressed stone.
  - **The game's `sky` grade lifts the dark tones.** The castle's stone is drawn darker and bluer
    than it is meant to look: at the colour it was first given it was the hall's pale grey in game.
    The hall's stone is warm because the cobbles it stands on are a cool grey.
  - **The props** (`stall`, `crates`, `statue`, `banner`, `lamp`, `haystack`, `tent`, `column`,
    `well`) have four variants each, picked by `Tile.scattered`. Whatever has corners is drawn
    corner on, as a block is (`_iso_box`: a crate, a counter, a plinth, a bale, a trough; a ridge
    tent and an awning from the same `iso` points), so it stands square with the walls beside it;
    only round things are drawn square to the eye. A stall's counter runs the way a block's left
    face does, so stalls side by side along x are a row of shops. A lamp's four differ only in what
    hangs on the post: the game lights the ground under every one of them (`TerrainPainter`). A
    prop stops a pixel or two short of its cell's edges, so the tallest (a banner, a lamp, a
    statue) are about 88 pixels over their foot, and a character in a hat is taller than that.
- **The wilds' tiles** (74-93, and `marsh`, `moss` and `gravel`, 23, 27 and 33, painted again) are
  what the MMO's world lays over its plain ground and stands in it, so a stretch of wilderness
  isn't one tile from end to end. `tile_gallery.py`'s `wilds.png` is where they are judged.
  - **A detail ground is a plain ground with a little something on it**, as `flowers` is grass in
    flower: `tall_grass`, `leaf_litter` and `moss` are grass, `snow_drift` snow, `cracked_ice` ice,
    `shells` sand, `ripples` the desert's `dune`, `scoria` the volcano's `cinder` (nothing glowing
    on it either), `rubble` the graveyard's `dead_grass`, and `cracked_earth`, `marsh` and `gravel`
    dirt. Each shares its plain ground's layer (`GroundEdges.detailOf`), so it is that ground's
    flat colour to its edge (`GroundEdgesTest` holds each to it) and nothing is drawn where the two
    meet: a map lays one in swathes over the plain ground, and since ground is one opaque diamond a
    cell whatever its tile, the variety costs the renderer nothing. What a swathe of each, beside
    its plain ground, taught:
    - **Every variant has the same few things, each somewhere else on it** (`spots` places them,
      clear of each other and of the edge). The old rule, and it isn't enough:
    - **They lie anywhere on the diamond short of its edge, not round its middle.** Kept to the
      middle (`scatter`'s 0.2 to 0.8, and less for anything tall, whose top has to stay inside),
      each cell's were a clump, and a swathe was a lattice of clumps with bare ground between. A
      mark may come within a seventh of the way to the edge, as the grass's own tufts do, so long
      as it doesn't touch it.
    - **Few, pebble-sized or bigger, uninked, and near the ground's own tone.** Five small leaves a
      cell were confetti; bright cracks and snow on ice were the flock of white birds again; one
      white chip of bone a cell was a grid of white dots, and one blue puddle a cell a grid of blue
      ones. What is seen from a screen away is the brightest thing in a cell, once a cell, so
      nothing in a cell is much brighter than the rest of it.
    - `cracked_earth` is one web of cracks most of a cell wide, a short crack or two beyond it:
      several small webs were scratches. `gravel`'s pebbles are no paler than the dirt's own.
  - **A farm's fields** (`wheat`, `furrows`) are built in rows as a boardwalk is in boards: no
    layer, straight edges, for rectangles of them. The rows run along world x, three to a cell and
    at the same places in every cell and every variant, and what stands along a row stands at steps
    that come round with the cell (each row a third of a step further along than the last, so the
    fourth row is the first again): a field of any shape is one field. Here a mark may cross a
    cell's edge, since a cell's art is its neighbour's moved a whole number of pixels. A plain dark
    line between two rows made either a deck of planks: the wheat's ears stand up over the line,
    and the furrows' line wanders (by a rule that comes round with the cell) and is broken by the
    clods along it. The variants differ by an ear's tone or a clod in the middle, and no more.
  - **The props**: `reeds` (which grow out of `marsh`), `stump` (a stump, a fallen mossy log, a
    stump with toadstools, a snag), `scarecrow` (dirt; put in a field it stands in the field,
    `Tile.groundUnder`), `signpost` (path), `brazier` (stone), `pylon` (dirt: the space colony's
    light mast), `urn` (stone), `campfire` (dirt) and `standing_stone`; all but the reeds and the
    stump pick their variant by `Tile.scattered`. The brazier, the campfire and the pylon light the
    ground round them in the game (`TerrainPainter`), so all four of each are alight: none is a
    cold hearth. A blade or a leg under two pixels across comes out all ink (`blob`'s line is cut
    from inside the shape), so the reeds' blades are over four at the root. Three cup marks under
    the stone's carved spiral were a face, and its lichen as discs with a darker heart a rash of
    rings: it is ragged patches now.
- **A prop a map sets out at even steps picks its variants another way** (`Tile.scattered`, for the
  tombstone, the lantern, a town's props and most of the wilds'): rows of graves every fourth cell were one stone
  repeated, because the usual rule (`Tile.variantAt`) repeats every four cells along a row or a
  column.
- Water and ice have no tile overlay in `TerrainPainter.drawOverlays`: the tiles animate and
  shine on their own. The old glints, ripples and frost needles had never actually been drawn,
  because they were collected only for walkable tiles. Once pools were drawn with the ground they
  turned a sea into static and a frozen pond into flocks of white birds. Lava keeps its overlay
  (a vent blistering and bursting), on about a cell in five: a lake of it is more cells than there
  are overlays to go round, and its tile is calmer for the same reason, slow swirls and one plate of
  crust (two plates and a hot spot a cell were confetti over a lake).
- **Judge a change in the gallery, then in the game.** `tile_gallery.py` writes a contact sheet,
  each tile as a patch in a field (seams and grids show up here), little scenes with characters
  in them for scale, a town, the wilds (each detail ground in swathes over its plain ground, a
  farm's fields, each biome's props), and optionally a window of a real map. The engine's grade still changes
  everything, so finish with `render_bench -- --map=... --at=x,y --screenshot=out.png`.
- `TileTest` checks the atlas has a column for every tile and draws each as its form says (a
  ground tile covers its diamond, a prop leaves its ground showing).

## Maps
Nineteen maps in `WorldRegistry` (display names come from the file names; a map's index is kept
with every match played on it, so a new map goes on the end of the list): four space arenas, **The
Cell, The Hive, The Nexus, The Colony** (a deck of plates floating in open space, rimmed and glowing
where it ends, volcanic glass round its edge and jelly and glass for cover), and fifteen that
`scripts/generate_maps.py` writes.

Every map has the same shape, because it plays well: a round arena of about 0.4x the world's
width in radius, in a square world, closed off by terrain nobody can cross, with cover in horseshoes,
arcs and blocks over 2-8% of the arena. They differ in size and in what they are made of. A theme
has a small, a medium and a large map (the Colony's size, 240 cells: a long walk between fights,
for a full lobby); the three bright themes that came first have a medium one and, since 2026-11-14,
a large one:

| Map | Size, arena | Ground | Cover | Beyond the arena |
|---|---|---|---|---|
| The Meadow | 120, r 46 | grass, flower patches, dirt paths (a wheel round a pond) | fairy rings (a horseshoe of trees open to the pond, a giant mushroom at its back), giant mushrooms, grass-topped cliff outcrops, hedges, rocks | a forest behind a flowering hedge; `sky` |
| The Wildwood | 240, r 100 | the Meadow's, with a river round it bridged on the axes and diagonals (seven planks wide), two ring roads | the Meadow's, thickets in solid clumps, rings of old stones on cobbles | the same forest; `sky` |
| The Lagoon | 130, r 50 | sandy beach round grassy middle, boardwalks out from a deck five planks wide round a pool | palm groves (horseshoes), rock pools with coral at the water on two sides, a ring of broken columns, rocks | shallows, then deep sea; `sea` |
| The Archipelago | 240, r 100 | seventeen islands (one in the middle, eight round it, eight far out) joined by boardwalks seven planks wide along the axes, the diagonals and two rings; over a third of the arena is water, which shots fly over | palms, rock pools, coral, columns | the same sea; `sea` |
| The Snowglobe | 100, r 38 | snow, a frozen pond with a fir in the middle, icy patches | snowmen round the pond, snow forts (short ice walls facing the middle), L-shaped ice blocks, pine groves (horseshoes) | a pine forest; `snow` |
| The Tundra | 240, r 100 | snow, a frozen lake, a frozen river winding round it (ice all the way: crossed anywhere), hot springs | crags of rock (`mountain`) and pine woods in solid clumps, pine groves, ice blocks and forts, snowmen | the same forest; `snow` |
| The Crucible | 90, r 34 | scorched rock (`cinder`), drifts of ash, a pool of lava in the middle and one on each axis | basalt columns, horseshoes of burnt trees, hot boulders, the odd spire of volcanic glass | a moat of lava, then the crater's wall of basalt; `volcano` |
| The Caldera | 140, r 54 | the same, round a lake of lava with an island in it (four causeways five wide), a river of lava crossed on the axes and diagonals (seven wide), a ring road of ash, a pair of pools either side of each road out | the same, and basalt outcrops | the same; `volcano` |
| The Cinderlands | 240, r 100 | the same, round a great crater (an island round its heart, four causeways seven wide), eight lesser ones off the roads, two rivers of lava, roads of ash | the same, and burnt woods in solid clumps | the same; `volcano` |
| The Crypt | 90, r 34 | grey-green grass (`dead_grass`), four cobbled paths from a crypt in a paved yard | graves in rows of three with a lantern at the head of a row, broken mausoleum walls, copses of cypress and bare trees (horseshoes) | the cemetery's wall, a dark wood beyond; `night` |
| The Graveyard | 140, r 54 | the same, round a ruined chapel (four doors five wide), a ring road | the same, and four walled vaults eleven cells across with a gate five wide in each side | the same; `night` |
| The Necropolis | 240, r 100 | the same, as a city: cobbled avenues every 26 cells, a boulevard round the middle, a great tomb in its square, a lantern at each corner of a block | each block one of four things: a mausoleum in its walled court (gates five wide), a dead wood round a clearing, a plot with a corner of wall at each corner, rows of graves | the same; `night` |
| The Tomb | 90, r 34 | deep sand (`dune`) with drifts of pale sand, four paved ways from a square tomb in a paved court | obelisks lining the ways, ruined walls, cacti, rocks, bones | a plateau of red rock (`mesa`); `desert` |
| The Oasis | 140, r 54 | the same, round a pool with palms at the water, grass and a beach, a lesser pool on each diagonal | ruined courts on the axes (eleven across, gates five wide), palm and cactus groves, mesa outcrops | the same; `desert` |
| The Dunes | 240, r 100 | the same, round a great tomb; eight oases, a dry river bed winding round | mesas standing in clumps, courts, ruins, groves | the same; `desert` |

The three newest themes are for the characters who had no ground of their own (2026-11-14): the
fire elementals and the Phoenix (the volcano), the fifteen undead and their kind (the graveyard),
and the Mummy, Anubis, the Sphinx, the Sandstorm, the Scorpion and the Djinn (the desert). Still
without one: the sky's (Cloudrunner, Windwalker, Stormcaller, Harpy, Griffin, Valkyrie), the swamp's
(Mudslinger, Hydra, Plague Doctor; `marsh`, `moss` and `thorns` are drawn and unused), the
castle's (the medieval dozen; `wall`, `cobblestone` and `stone` are there) and Greek myth's.

- **Symmetric under all eight of the square's symmetries.** Every decision about a cell is made
  from its offset to the centre with the signs dropped and the axes sorted. That makes a Teams
  match the same match from either half (the divider is the centre column), and
  `WorldMapsTest` checks every generated map is a mirror image across it. The four space maps are
  centred half a cell off the divider's line, so they are only nearly symmetric.
- **Checked before writing**, as `WorldMapsTest` checks every registered map: spawn points on open
  ground with open ground two cells all round them, none on the divider's column, as many in each
  half, all open ground one region, and room to walk everywhere (next). Spawns come from slots in
  one eighth of the arena, mirrored into the other seven. `--preview <dir>` draws each map
  top-down, and beside it `<map>_audit.png`, the audit's picture of it; the script prints each
  map's cover (what stops a shot) apart from its water and lava (what only stops a walk).
- **There is room to walk and to fight everywhere, on all nineteen** (2026-11-15; the report was
  the Archipelago's bridges, "too narrow and hard to walk in", and choke points one cell wide on
  others). A player stands on one cell and one key walks a *diagonal* of the grid (W is (-1, -1));
  a diagonal step goes between two open cells only, and a blocked one slides along whichever side
  is open. So a gap one cell wide in a wall is slid straight past unless the player stops in
  front of it and holds two keys, a staircase of planks along a diagonal can only be walked down
  its middle, and a bridge three wide leaves nowhere to step aside from a shot that flies over
  the water. `scripts/map_audit.py` measures it (its docstring has the terms) and two rules hold,
  which `generate_maps.py` checks before it writes a map and `WorldMapsTest` (`MapRoom`) for
  every registered one:
  - **no tight ground**: every open cell has a 3x3 of open ground round it or beside it, and
    those join up. No gap, door or path is one or two cells wide, and no two corners squeeze a way
    between them;
  - **nothing of any size behind a choke**: the same with 5x5, counting no lone prop (a rock or a
    tree by itself is walked round either side), leaves no piece of ground bigger than an alcove
    (48 cells: a spawn pod, the cup of a horseshoe of trees). So a bridge, a causeway, a gate into
    a court and the way round any wall is five cells wide or more.

  Before it: 64% of the Archipelago's ground was tight (boardwalks three wide, two round the
  rings, a single plank over the middle pool), 29% of the Tundra's, 22% of the Graveyard's, and
  every map had some; the Graveyard's vaults had gates of one cell, every space map's spawn pods a
  door of one, and the woods of the Wildwood, the Tundra, the Cinderlands and the Necropolis were
  trees one or two cells apart. How a map is kept to the rules:
  - What is built is built to them: a bridge or a causeway is `on_axis(a, 2)` and up
    (`on_diagonal(a, b, 4)`: a diagonal wants more, being walked down its middle), a court's gate
    five (`square_ring`), a grove of trees a `horseshoe` with one wide mouth facing the middle
    (they were rings with three or four gaps of two or three cells), a pool's palms or coral stand
    at the water, not a cell back from it, and nothing built stands on an axis or a diagonal of a
    big map but the roads, or just past a crossing.
  - Loose cover (the odd rock, tree, cactus) goes on last, by `Arena.scatter`, which leaves out
    any that would stand within three cells of other cover (of two such, the one that drew lower).
  - Woods, crags and mesas are solid clumps of noise, kept `off_the_ways` (the axes, the diagonals,
    the arena's edge) and a dozen cells from whatever is built: something to go round.
  - Graves stand three side by side, five cells to the next three and to the next row
    (`grave_at`), a lantern at the head of a row (they stood every fourth cell both ways).
  - `Arena.open_up` ends every map: ground still too narrow becomes the cover beside it
    (`map_audit.fill_tight`: two clumps a cell apart become one, the strip between a rock and the
    edge closes), and a pocket that leaves is filled (`fill_pockets`); more than 60 cells walled
    in is a fault in the map, reported, not filled.
- **The four space arenas were drawn by hand**, so they were repaired, once, by
  `python3 scripts/map_audit.py --repair worlds/the_cell.json ...`: a door one cell wide into a
  spawn pod became three (five into the Colony's big pods), a pod's mouth squeezed between two
  corners lost the corners, and what was still tight became jelly or the deck's edge (the Hive's
  and the Cell's two-wide corridors round their cores, the strip of deck behind a pod at the
  rim). By hand before it: the Nexus's core block came out (the room round it was a corridor
  three wide), and three cells of jelly left standing in its doorway after. A map edited in the
  map editor is held to the same rules by `WorldMapsTest`; `--out <dir>` shows where it fails
  (red one cell wide, orange tight, yellow behind a choke).
- **A big map is made of the small one's parts** (`on_axis`, `on_diagonal`, `knot`, `ell`, `bar`,
  `square_ring`, `horseshoe`, `ring_cell`): more of them, further apart, with something that takes a walk to get
  round (a river with crossings, a ring of islands, a city's blocks) rather than the small map
  scaled up, which would be the Colony again: a plain with cover a long way apart.
- **Lava and water are flown over** (design/combat.md): a river of either stops a walk and not a
  shot, so a crossing is somewhere to be shot at from both banks.
- **Backgrounds.** `sky` is MapleStory's: blue paling to the horizon, fat outlined clouds, rolling
  hills with round trees on them. `sea` is open water to a horizon with islands on it: the
  Lagoon's sea runs to the edge of the world, and the sky's green hills behind it read as the
  sea stopping at a field. `snow` is winter hills with firs, with snow falling in front of the
  world. `desert` is the sky's again over dunes, with buttes and a pair of pyramids on the horizon
  (it was an orange dusk from before the bright maps, which no map used). `volcano` is a sky black
  with smoke over a glowing horizon, a mountain with fire in its mouth, embers rising in front of
  the world; `night` a big moon in a violet sky over hills with crosses and bare trees along them.
  Snow and embers are the only weather drawn. `space`, `cityscape` and `ocean` are as they were.
  See client/render/CLAUDE.md, *Grading*, for how each is graded.

## The MMO's world

`scripts/generate_realm.py` writes `worlds/the_realm.json`, The Realm, the MMO's world drawn whole
(design/mmo.md): 1500 cells square, nine regions on a three by three grid of blocks 480 cells across,
each in the middle of its block with its wilds round it, a border along every line between two blocks
with a gatehouse where each road crosses it, and the sea round it all. And it writes the world's nine
zones, a map each (`worlds/realm/<zone>.json`, below), which are what is played: a zone is a block
(and what its map shows of the blocks beside it), and the world is the nine side by side. The whole world is not played, but it is still made: a map
of the world would be drawn from it. None of it is a lobby's map (not in `WorldRegistry`'s list) or
symmetric, but all of it is held to the same rules as every map (`WorldMapsTest`). `--preview` takes
Homebrew's python3 (Pillow); `--out <dir>` writes the world and its zones there instead of `worlds/`.

- **A block is made by itself, start to finish** (`Block`, `build_block`), and the nine side by side,
  a process each (`--jobs`): half a minute on this eight-core Mac, a minute and a half of one core's
  time. Nothing in one depends on another: where the regions stand, where each road crosses a line and how
  it winds (`Plan`) follow from the table of regions and a few hashes, the noise is the world's (a
  point's value depends only on where it is: `Noise`), and a border is closed but at its gatehouses,
  so each block is audited and opened up alone. `--only citadel,dunes --preview <dir> --out <dir>`
  makes just those, each exactly as the whole run makes it, for looking at one while working on it
  (it writes nothing into `worlds/`: the world is one piece).
- **Six regions are the large maps' arenas**, made by calling `generate_maps.py`'s own generators
  (`tundra()`, `wildwood()`, `archipelago()`, `necropolis()`, `cinderlands()`, `dunes()`) and cut
  out as a disc of the arena and eight cells of its border (`rim`); **the Colony** is
  `the_colony.json`'s deck and ten cells of its open space. A change to a large map's generator
  changes its region here too, next time this is run.
- **Two are towns, made in `scripts/realm_places.py`** on its `Canvas` (cells by their offset from
  the middle of what is being built, and the few shapes a town is made of: `rect`, `building`,
  `mass`, `frame`, `disc`, `blob`, `arc`, `ring_of`, `grid_of`), of the town's tiles (*Tile Sprites*,
  above): `citadel()`, the hub, and `acropolis()` (design/mmo.md, *The world*, says what is in each).
  What the building of them taught:
  - **A building is a ring of its walls round a core of its roof** (`Canvas.building`, or `mass` for
    any shape: a cell with a neighbour outside the building is wall, the rest roof), and **it is five
    to seven cells across**, so its roof is a strip a storey over its eaves with a wall's face
    showing all along it. Thirteen across, the first town's houses were flat red squares the size of
    a field: a block of the town is four small houses round a garden, an L or three wings round a
    court, two rows either side of a hedge, never one mass. A hall that has to be big is wings (the
    guildhall's three, the cathedral's nave and transept, the keep's roof round a tower).
  - **Not symmetric.** The Citadel was one eighth mirrored eight times, as a lobby's map has to be;
    four quarters each their own (the castle, the market, the houses, the cathedral and its park) is
    what makes it a town. A quarter is laid out in its own frame, both axes counted outward from the
    plaza (`quarter`, `qpoint`), on a grid of blocks thirteen across with streets of five
    (`block_origin`).
  - **Cover touches other cover or stands three cells from it**: a crate against a wall, stalls in a
    row, a lamp against a block's front (the avenues' are put down after the blocks, where a front
    stands or the ground behind is open). **A way that runs along a diagonal of the grid is five wide
    only if it is seven across**: the theatre's aisles are eight. A court inside a building is five
    wide and open to the street, or it is a garden nobody walks (hedges, a tree). Bare paving eleven
    cells each way gets a round of lawn with a tree.
  - A region ends on `map_audit.fill_tight`, which makes cover of whatever ground is still too
    narrow, and says how much (`Place.filled`, a note in the generator's output): a few cells along
    the wall's towers; anything more is a place drawn wrong. `python3 scripts/realm_places.py
    --preview <dir>` draws the two towns and one of every place in the wilds, with their audits, in a
    few seconds.
- **A region's ways in** (`cut_gates`): through its rim toward each neighbour on the grid, nine cells
  wide (`half` 4; seven over water or open space), of the region's own way (`gate`: snow, path,
  planks, cobbles, ash, flagstones, deck; the Citadel's cobbles through its wall and planks over its
  moat), from fourteen cells inside its arena, where every large map has a road or open ground on
  its axes, to three past its rim. **Roads** (`Plan`, `lay_roads`): seven wide from each way in to
  the gatehouse on the border it faces and on to the facing way in of the next region, a cubic curve
  swaying a few cells either side of itself, to a straight stretch fourteen cells either side of the
  line between the two blocks (`GATE_STRAIGHT`), which it crosses square on, aside from the middle by
  a wander of the road's own; nothing grows within nine cells of a road's middle. **A trail** five
  wide rings each region about 166 cells from its middle (`TRAIL_AT`), thirteen nearer where a road
  crosses it and as much further toward the corners (`TRAIL_DIP`: a pass's mouth is 170 to 176 from
  the middle on the road's line, and the trail has to pass inside it), and **a spur** off it runs out
  toward each corner of the block (`SPURS`: the angle of each, by hand, aside from where the river
  runs), to a place at its end.
- **The plan is drawn by hand where it is a matter of taste, and by hash where it isn't.** Which
  land lies where (`LAYOUT`), where each river runs (`RIVERS`: the points it winds through, by angle
  and distance from the region's middle) and where the spurs go are tables; how each winds, where a
  road crosses its line, how long its pass is and which way it bends follow from hashes of the table.
  Change a table and one zone changes; nothing in one block depends on another's.
- **The lands** (`LANDS`, `land()`, `Block.land_at`, `lay_lands`): a zone's wilds are five lands,
  each its biome's but for what it says itself: its ground and the drifts over it (`patches`: a
  tile, how many cells across a drift is, the share of the land it covers: `Patches` reads the
  threshold a share needs off the noise's own spread, as `Share` does), what it grows in clumps and
  how much of it (`woods`, `grain`: `Woods`, two sizes of noise read a little aside from where a cell
  is, so a clump is a ragged shape and not the lattice's squares; its edge is the land's second tile,
  its heart its first), its loose props, its small things and its plots (below). A cell's land is
  that of the nearest of its zone's twelve sites (`Plan.sites`: eight round the region, four in the
  corners), read a little aside from where the cell is so the line between two lands wanders
  (`LAND_WARP`), and within fourteen cells of that line one or the other in patches (`LAND_EDGE`: one
  question asked the same from both sides, is this cell the later site's, or the patches would flip
  along the line). **The drifts are what make a land look like somewhere**: the grounds with a
  little something on them (*Tile Sprites*) cost nothing to draw and are laid 15 to 50% of a land, in
  drifts ten cells across; under 10% they are specks.
- **A land's small things** (`place_stamps`, `realm_places`: `pond`, `outcrop`, `copse`, `ringlet`,
  `cluster`, `wallbit`): one to a point of a grid fourteen cells across (`STAMP_STEP`), each a little
  off its point, where the land's `stamps` say (each a chance) and there is room. Most points find
  none (a road, a place, another thing), so chances are tried 2.4 times as often as written
  (`STAMPS_THICK`): 40 to 150 a zone. **Its plots** (`place_plots`: `wheatfield`, `ploughland`,
  `paddock`, `orchard_plot`, `vineyard`, `hedged`, `graveplot`, `pad`, `colonnade`), for a land that
  is worked: rectangles twelve to sixteen cells a side on a grid 23 across (`PLOT_STEP`), so there is
  a lane seven wide between any two, tried a little aside and then smaller before a square is given
  up. What stands at a pool's edge stands *in* its edge (`_rim`: a reed takes one of the pool's
  outermost cells), as on every map; a vineyard's rows are six apart, a lane five wide between.
- **What is taken is kept cell by cell** (`Block.claim`): a place claims its whole disc, a plot its
  rectangle and three cells round it, a small thing its disc and three. Kept as circles round
  centres, a place took five squares of the plots' grid and the fields round the Citadel were one
  field in three; by cells, plots nestle between a farmstead, a road's verge and the river. `keep`
  says what a cell is kept for besides (to stay open, a road, a trail or a bridge, the river), which
  the woods and the loose props go by.
- **The river** (`Plan.river`, `lay_rivers`, `bridge`): a Catmull-Rom spline through its table's
  points, winding aside from it (less between the region and its trail, none at its ends), five or
  six cells wide and wider at its mouth, a bank beside it if it has one, nothing growing within four
  cells. Where a road or the trail crosses there is a bridge (the road's own cells, in the land's
  `bridge` or the river's), and one besides wherever it would run sixty cells without: seven wide,
  square to the river, a stub of path at each end. A river nobody needs a bridge over (ice, a dry
  bed) has none. It stops at whatever is built: the region's rim (the Citadel's joins its moat), a
  border's range, a pass.
- **The borders** (`lay_borders`): along each line between two blocks, from the sea at one end of the
  world to the sea at the other, each block's half **a range** five cells deep at the least (`BAND`)
  and sixteen deeper where a slow noise says it stands thick (`RANGE`), its face wandering two either
  way, of what closes in the land each cell of it is (`wall`: a function of whether the cell is on a
  face, whether it is deep in the range, a smooth noise and a rough one). A face is found, not
  assumed: a cell of the range with open ground beside it, which along a pass is its wall. Every tile
  of one stops a shot (never water or lava): nothing is shot across a border. **A range of rock all
  one block is a tableland**, its tops one flat field of colour as wide as the range (the first crags
  round the Colony's gates were a white slab a screen across), so wherever the smooth noise runs low
  there is a gully in it of what grows there (boulders and scrub, cactus, burnt trees, olives), which
  stops a walk and a shot as surely. Nothing grows within six cells of a face.
- **The passes** (`PASS`, `hall_half`, `Block.hall`, `court`): round each gate the range is as deep
  as the pass is long, 64 to 72 cells (by the gate), that deep for 32 to 44 cells either side of it
  and falling away over 36 to 64 more (each flank its own, or the twelve are one stamp). The pass is
  cut where the road goes: `hall_half` cells either side of the road's middle by how far from the
  line (the gatehouse's width at the gate; a court to thirty cells out, `FORECOURT`, up to ten either
  side; then 5.4, eleven wide, with one wider room two thirds of the way; a mouth that opens), its
  wall ragged by a cell. **The road winds in it** (`PASS_BENDS`, `PASS_TURN`: a sine across its way,
  none at the gate nor at the mouth), which is what makes it long: a straight pass 56 cells deep was
  walked in under three seconds, a character covering twenty cells a second, and its gate was in
  sight from the trail. The court is paved in its zone's paving and ends on a line of the grid
  (paving is built in pieces: any other edge to it is a staircase). `dress` stands things against
  its walls (the last open cell before the wall, so they touch it): banners through the court, a
  light and a marker by turns beyond, a pair of markers at the mouth.
- **A gatehouse where each road crosses the line** (twelve): the way through, the road's width, paved
  with `gate_floor` (dark slabs set with runes in lines of light, which the game lights besides) for
  six cells each side (`GATE_BAND`), and a tower either side of each mouth (`gatehouse`: pale dressed
  stone, gold under its top, a red banner down each face), three cells out of the gate's floor and one
  back along it (`TOWER`, `TOWER_OUT`, `TOWER_IN`). The two tiles are the gate's own (tiles 56 and 57),
  so a gate reads as a door from a screen away on any ground.
- **The wilds turn into the next block's toward the line between them** (`Block.zone_at`, `BLEND`,
  `Share`). A cell is its block's, but that along each line the block ends on the same question is
  asked on both sides of it (is this cell the high side's?) of the same noise, and the share of the
  world that says yes rises evenly from none 110 cells before the line through a half on it to all
  110 past it. A cell that is the next zone's is laid as that zone's land there (its sites are in
  the plan, so any block can ask). Everything that goes by land follows: the ground and its drifts,
  the woods, the props, the road's tile, the range's wall, the small things, plots and places, the
  lights, what stands down the pass. `Share` reads the threshold a share needs off the noise's own
  spread; the front wanders eighteen cells either way (`BLEND_WARP`). Each gate in a zone's file
  names the sky of the zone across (`sky`), and the client turns its light by the same share over the
  same distance (`Gate.BlendCells`, which has to be `BLEND`: client/render/CLAUDE.md, *Grading*).
- **The places in the wilds** (`place_wilds`, `realm_places.WILDS`): up to 22 a zone (15 to 20 find
  room), each made by a function of a seed that draws on a `Canvas` and says its radius; the first at
  the ends of the trail's spurs, then every other one beside the trail, the rest anywhere, clear of
  the region, the borders and their passes, the sea, the roads, the river and each other, no more
  than two of a kind. Each is of the land the ground is where it stands. Its cells are laid over the
  wilderness and it keeps the woods and loose rocks a few cells back (a cell it sets to `None` is
  ground it wants clear and leaves to the land). A new kind is a function and a line in `WILDS`; the
  generator's output notes any place the audit had to fill cells of.
- **Kept to the rules** (`Block.open_up`): `map_audit.fill_tight`, `fill_side_rooms` and
  `fill_stranded` until they find nothing, then the audit: a meadow the woods closed in, reached
  only by a way under five cells (or only past two corners), becomes wood too. A choke inside a
  region is reported as a fault, not filled: the regions came made to the rules. `REALM_TIMES=1`
  prints what each step of a block took: the audit's passes are two thirds of it.
- **The zones**: each block with the sea beside it at the world's edge (510 cells a side at the
  corners, 480 by 510 along the edges, 480 square in the middle), **and round that its apron**
  (`APRON`, `zone_json`, `Plan.zone_box`): forty cells of the world past each line the block ends on,
  cut from the blocks beside it once all nine are made, so a zone's map shows the next zone through
  its gates and over its borders instead of ending on the line. The file says which part is the
  zone's own (`bounds`), which is all the game plays on (`WorldData.play`: design/mmo.md, *Cut into
  zones*); everything in it is in the map's coordinates, which begin at the apron's corner, so a
  middle zone's region is at (280, 280) and a gate's pad forty cells in from the map's edge. It has
  its region and no other (`regions`, the Citadel's the hub), its region's spawn points, its sky its
  region's (`background`), and its gates (`Plan.gates_of`): one for each road leaving it, named for
  the side it is on, its pad the zone's half of the way through the gatehouse (a rectangle against
  the edge of its own ground), the zone and gate it leads to, where an arrival through it stands, on
  the road five cells in from the gate's floor (`ARRIVE`), in the court, and the sky of the zone
  across. `--only` makes the zones asked for with the sea for an apron wherever the zone beside
  wasn't made. In `the_realm.json`, which carries no gates, a gatehouse is floor like any other.
- **Where a zone's mobs live** (`Block.place_camps`, `camps` in a zone's file; design/mmo.md, *Mobs*):
  discs of open ground six cells round their middles (`CAMP_RADIUS`), up to forty a zone (`CAMPS`;
  twenty to thirty-one find room, and under sixteen is a fault, `CAMPS_FEWEST`), each holding the
  zone's mob and so many of it (`REGIONS`' `mob`: the name the game knows it by,
  `common/model/roster/Mobs.scala`, and how many to a camp, three or fewer of the ones that lumber and
  four or five of the ones that run). A camp takes nothing and changes no cell: it is found on the
  block as everything else left it, once the block is audited, so a zone's map with camps is the map
  without them and a list at its end, and changing where camps go changes nothing else in any file.
  It is looked for on a grid ten cells across (`CAMP_STEP`), each point a little off itself and the
  points in an order of their own (hashes of the point, so the same every run), and stands where
  there is room: 55 cells from every other (`CAMP_APART`: a fight kept inside one camp's leash is out
  of every other camp's reach, which `WorldMapsTest` holds the maps to from the mobs' own numbers); 45
  out from the region's rim (`CAMP_FROM_REGION`) and from where an arrival through a gate stands
  (`map_audit.CAMP_CLEAR`), so nobody comes into the zone or back from a death within a mob's leash;
  24 from every cell of a road or a trail as the crow flies (`CAMP_FROM_WAYS`), so whoever keeps to a
  way is left alone, which puts every camp out past the trail; on no place, border or pass; on the
  audit's roomy ground, 85% of its disc open, its middle open all round, and with three times the
  cells its mobs need to stand on. **The ways are measured as the crow flies**: a walk of eight ways
  out from them, a ring at a time, settles most cells, and the few it can't (17 to 23 rings out) are
  measured. By the walk alone, a camp stood ten cells further off a way running along a diagonal
  than off one running along the grid, which kept camps off a tenth of the ground they can stand on
  (six to fourteen cells in a hundred, by zone). **Spacing and the grid set how many**: seventy apart
  on a grid of twenty was eleven to fourteen a zone; 55 apart, a grid of twenty finds room for
  sixteen to twenty-six and a grid of ten for twenty to thirty-one. `--preview` rings each camp in
  red; `--only` prints where they are.
- **Where a zone's quest giver stands** (`Block.place_npcs`, `npcs` in a zone's file; design/mmo.md,
  *Quests*): who is `REGIONS`' `npc` (the name the game knows them by: `common/model` `NpcDef`), and
  where is found, as a camp is, on the block as everything else left it, taking nothing and changing
  no cell: **straight in front of the middle of the region as the game draws it** (the same number
  of cells along x as along y from the middle, which is nearer the eye, so the fountain, tomb or
  temple that stands there is behind them and hides nothing of them), the first such cell with open
  ground two cells all round it (`map_audit.NPC_ROOM`: walked round, and seen whole) that is three
  cells or more from every spawn point (`NPC_CLEAR`), no further than thirty from the middle
  (`NPC_REACH`; none found is a fault). Five to thirteen cells out, by what the middle is: beside the
  fir on the Tundra's ice, on the deck by the Archipelago's pool, past the Cinderlands' crater's
  ring. `--only` prints where; `map_audit.py` checks a zone's (`npc_problems`).
- **Where a zone's chest of gold may stand** (`Block.place_chests`, `chests` in a zone's file;
  design/mmo.md, *The chest*): up to twelve cells deep in its wilds (`CHESTS`; seven to twelve find
  room, and under five is a fault, `map_audit.CHESTS_FEWEST`), of which the game has a chest at one
  at a time with its guards round it. A spot takes nothing and changes no cell, as a camp does, and
  is found the same way, after the camps, on the block as everything else left it: looked for on a
  grid six cells across (`CHEST_STEP`), each point a little off itself and the points in an order of
  their own, and taken **where a chest is hidden**: 32 cells from every cell of a road or a trail as
  the crow flies (`CHEST_FROM_WAYS`: a camp is 24; `Block.far_from_ways`, which the camps use too,
  measures it) and 40 from every camp's middle (`map_audit.CHEST_FROM_CAMPS`), which is the wilds
  between the camps, where nobody goes for a camp's sake; 45 out from the region's rim
  (`CHEST_FROM_REGION`) and from where an arrival through a gate stands, as a camp is, since its
  guards are one; 80 from every other spot (`CHEST_APART`), so the next chest is a walk from the
  last; on no place, border or pass; on the audit's roomy ground, 85% of its disc of five cells open
  (`map_audit.CHEST_ROOM`: where its guards live), open ground two cells all round the chest itself
  (`CHEST_CLEAR`), and room in the rest of the disc for three times its guards (one more of the
  zone's mob than a camp of it has: `chest_guards`). **How far from the camps sets how many**: the
  camps, 55 apart, fill the wilds, and measured on all nine blocks before it was written (a scratch
  script, 2026-11-25) spots 80 apart, 32 from every way and 55 from every camp were to be had at one to
  four places a zone; 45 from every camp, at five to eleven; 40, at eight to fifteen, of which the
  generator, on its own grid and in its own order and stopping at twelve, takes seven to twelve. Forty leaves a fight within a guard's own reach of the chest (23 cells) out of the nearest
  camp's reach and no more: led toward a camp, a fight for the chest can wake it, which a camp's
  spacing rules out between two camps. `--preview` crosses each spot in white; `--only` prints where
  they are; `map_audit.py` checks a zone's (`chest_problems`).
- **Checked before writing**, every zone, on its own ground (a block is audited before it has an
  apron, and `map_audit.py` reads only what is in a file's `bounds`): every spawn point on open
  ground with open ground a cell all round it (the Colony's pods have no more) and in its region, the
  audit's rules, and `map_audit`'s `gate_problems` and `pair_problems` (its docstring): every pad open
  ground against one edge, an arrival on open ground clear of the pads, a walk from the zone's ground
  reaching its edge only on a pad, no shot flying out across an edge it shares with a neighbour but
  through a pad, and every gate paired with the one it names; and its camps (`camp_problems`: each on
  the zone's ground and three quarters open, room for its mobs, none overlapping, none within 45 cells
  of a spawn point or a gate's arrival; under sixteen in a zone is a fault), and its quest giver (`npc_problems`: on the zone's ground with open ground two cells all round, within thirty cells of its region's middle, three from every spawn point), and the spots its chest may stand at (`chest_problems`: each disc on the zone's ground and three quarters open, open ground two cells all round the chest and room for its guards, 45 cells from every spawn point and gate's arrival, 40 from every camp, 80 from every other spot, five of them at the least). The world is the blocks side by side,
  so it is checked with them (`WorldMapsTest` holds it whole to the maps' rules as well). The regions
  go into the files as discs (`regions`: name, background, x, y, radius, hub), each the arena's radius
  and its rim.
- **Looking at it.** `--preview <dir>` is a pixel a cell. In the game: the render bench with
  `--map=realm/<zone>.json --at=x,y --mmo`, or the golden frames' launcher on a scratch class of your
  own (client/CLAUDE.md), which is how every land of every zone and every kind of gate was judged:
  a land that reads as texture in the preview can be bare in the game, and a range that reads as a
  range can be a flat slab.

## Item Sprites
```bash
python3 scripts/generate_items.py                    # -> sprites/items.png (Pillow only)
python3 scripts/item_gallery.py /tmp/itemgallery     # look at it, from the draw functions as they are
python3 scripts/generate_items.py --out /tmp/x       # or write the atlas somewhere else first
```

- **Output**: `sprites/items.png`, a 4x4 grid of 128x128 cells: the gem's eight frames (0-7), the
  heart, the star, the shield and the fence (8-11), a twinkle (12), and the MMO's gold (13-15: a
  coin, its chest shut, its chest open; below). `ItemSprites.scala` reads the same numbers, and
  `ItemSpritesTest` holds the atlas to them.
- **Drawn with the characters' kit, as the props are**: `cel`, `ink`, `shade`, `lit`, flat tones
  with one hard shadow away from the upper-left light, supersampled 4x, the lines 1.5 times the
  kit's weight (`ITEM_INK`: a cell's unit is a little smaller than a character's) and the
  characters' contour ring round each (`add_contour`). An item lies among the characters and has to
  look as if it belongs to them; the renderer filters it as it filters them
  (client/render/CLAUDE.md, *An item is drawn as the characters are*).
- **A cell is 64 authoring units, drawn 40 world units across** (`CELL_UNITS`; `ItemPainter.CELL`),
  and an item's art is about 45 of the 64, centred on the cell's middle: the renderer floats, turns
  and swells an item about that point, and the HUD sizes its picture by the cell. The art keeps six
  texels clear of its cell's edge (`MARGIN`), so the texture's halvings never mix one cell with the
  next. `build_atlas` refuses art that is off centre or in the margin.
- **The gem is modelled, not drawn**: an eight-sided brilliant (a table, a crown of sixteen facets,
  a pavilion of eight) seen from a little above, each facet a flat tone by how it faces the light,
  the edges between them thin and pale, the outline inked. Its eight frames are eight steps of the
  45 degrees that bring it back to where it began, so the renderer loops them and the stone turns
  for ever. The other four are one picture each, moved by the renderer (the heart's beat, the star's
  rocking); the twinkle is white, for the renderer to turn and size, with a thin line round it,
  which is what shows on snow.
- **Big shapes, two or three colours each.** At Low on an ordinary screen an item is under 30
  pixels across: a silhouette nobody else has (a cut stone, a heart, a fat star, a heater shield,
  three boards on two rails) and nothing thinner than about two units survive that. The colours
  are each item's own (`ItemType.colorRGB`, which tints its slot in the HUD), a little lighter, so
  its shadow tone and its ink have room under it.
- **The MMO's gold is three cells of it** (design/mmo.md, *Gold*, *The chest*; `coin`, `chest`,
  `chest_open`), in the same hand. **The coin** is a fat disc seen a little from above, its edge
  showing under its face, a raised rim and a star struck in the middle: the HUD's sign for gold at
  twenty units and what rises from a mob that dropped some, so it is one shape and two tones.
  **The chest** is a barrel-lidded box of two boards, a gold strap near each end carried over the
  lid, a gold lip where the lid closes and a lock on its front; **open**, its lid stands back
  behind the box showing its lining, gold heaped over the brim with three coins lying on it, the
  lock hanging lower. The box is in the same place in both (`_BOX_L`, `_BOX_TOP`, `_BOX_FOOT`), and
  both are as tall (the open lid's top is the shut one's), so the renderer swaps one for the other
  where it sat and neither moves: it stands the chest's foot on the ground by how far down the cell
  that is (`ChestPainter.Foot`, 51 of 64), and `ItemSpritesTest` holds both pictures to one foot.
  A chest sits; it doesn't float, turn or beat, so it is drawn bigger than an item (58 world units
  a cell for 40) and its art needs no more of its cell than an item's.
- **Judge it in `item_gallery.py`'s game sheet** (`items_game.png`): the five beside a character,
  floating over their shadows on the maps' five grounds in the engine's colours, at High and at Low
  on a HiDPI and an ordinary screen (at Low drawn small and scaled back up, as the display does).
  `items_close.png` is every cell enlarged, for faults. Then in the game: the golden frames'
  `meadow_items`, `snowglobe_items`, `lagoon_items` and `hive_items`, at `--quality=low` too.

## Application Icon
```bash
python3 scripts/generate_icon.py   # -> sprites/icon_wizard_{128,256,1024}.png, .ico, and on a Mac .icns
```
Renders the wizard's standing front frame (frame 0 of `generate_wizard.py`'s `draw_wizard`)
standalone, crops/centers it, and exports at icon sizes. It draws through `sprite_base.ScaledDraw` at
`RENDER_SCALE` and applies the same `finish_frame` detail pass at each output size, so the
1024px icon is rendered at native resolution rather than a 64px sprite blown up 16x.
**`generate_wizard.py` runs it after writing his sheet**, because the icon is the in-game wizard:
when he was redrawn and it wasn't, both apps went on showing the old wizard.
The PNGs are the JavaFX Stage/Taskbar icon (`ClientMain.loadAppIcons`/`setDockIcon`,
`MapEditorApp`) and the GLFW in-game window icon (`GLWindow.setIcon`), read from `sprites/` on the
classpath, so every binary carries them, the `_windows` ones (the Windows release jar) included.
The `.icns` is consumed by `scripts/build_macos_app.sh`, the `.ico` by
`scripts/build_windows_exe.ps1`, and the 256px PNG by `scripts/build_linux_package.sh` (the Linux
app's and its menu entry's icon). Pillow writes `.ico` directly (cross-platform); `.icns` needs
macOS's `iconutil`, so elsewhere the committed one is left as it is.

## Balance

`scripts/balance/` is what a balance pass is made with (design/characters.md, *Balance in
free-for-alls against bots*, says what the passes found and what they aim at): thousands of
free-for-alls of bots played on candidate rosters, and a fit that moves each attack's damage and
each character's health toward the middle of its role.

```bash
export BALANCE_DIR=/tmp/balance            # a work folder, outside the repo
scripts/balance/setup.sh                   # the simulator built, the roster's sources kept, numpy
P="$BALANCE_DIR/venv/bin/python"; cd scripts/balance
./round.sh base "$BALANCE_DIR/cand/base/levers.json" 101      # the roster as it is, both ways
$P analyze.py "$BALANCE_DIR/cand/base/roster.tsv" "$BALANCE_DIR"/runs/base_{A,B}.csv
$P solve.py "$BALANCE_DIR/r1.json" base    # a step toward the targets...
./round.sh r1 "$BALANCE_DIR/r1.json" 102   # ...built and played, on line-ups of its own
$P solve.py "$BALANCE_DIR/r2.json" base:0.5 r1               # and so on, older rounds counting less
$P snap.py r5 "$BALANCE_DIR/final.json" 0.3 r4 r5            # the last one, without its nudges
./round.sh final "$BALANCE_DIR/final.json" 101               # the same line-ups as `base`: before and after
$P compare.py base base final final; $P changes.py final
cp "$BALANCE_DIR"/cand/final/roster/*.scala ../../src/main/scala/com/gridgame/common/model/roster/
$P web.py "$BALANCE_DIR/cand/final/roster.tsv" ../../docs/index.html ../../docs/index.html
```

- **The simulator** is `//src/test/scala/com/gridgame/server:balance_sim` (`BalanceSim.scala`):
  mixed free-for-alls of fourteen bots (five fighters, nine ranged, dealt evenly from the roster by
  the seed, every map in turn), launched as a lobby's are and played on a clock of their own
  (`SimKit`), five minutes in about three seconds. The same seed and the same code play the same
  match, to the byte of the results, however busy the machine: two rosters played on one seed meet
  the same line-ups. It writes a line a player: kills, deaths, place, and what dealt each kill (from
  the match's journal). `run.sh` plays a run's matches in several processes at once.
- **Two ways of playing** (`round.sh`): `_A`, the bots as they are, and `_B`, the way a player
  plays, every bot firing its primary each half second (`pace=500,550`) and the melee ones swinging
  at all a swing will strike (`reach=1`). Both are settings on `BotController` that nothing in the
  game sets. What a character is steered by is a mix of the two (`solve.py`'s `WA`), and why is in
  design/characters.md.
- **A candidate roster is the roster's own sources with levers applied** (`build.sh`): a multiplier
  for each projectile type on every damage number it has (the hit, a splash, a blast's centre and
  edge, a poison's and a burn's total, a charge's and a distance's two ends), a health for a
  character, a cooldown for an ability (`levers.json`: `proj` by type id, `hp` by character id,
  `cd` by `<id>:q|e`, `trap` by name). `apply.py` writes them into a copy of the sources as they
  were at `setup.sh` (never onto a candidate, so rounding doesn't add up) and keeps the roster's
  rules as it goes (no hit over 55, a blast's edge at most three quarters of its centre), `sync.py`
  moves each ability's listed damage with its projectile's, and the toolchain's own `scalac`
  compiles the result against the simulator's jars in a few seconds; its classes go first on the
  simulator's classpath. Nothing is built in the tree, and a pass ends by copying the last
  candidate's sources into it: `RosterDump` (in `BalanceSim.scala`) run on the tree's build then
  writes the same `roster.tsv` as the candidate's, which is the check that the tree has what was
  measured.
- **The fit** (`solve.py`): a character's score moves by a slope times the log of its damage,
  each attack counted by its share of the character's kills, and a slope times the log of its
  health. `calib.py` measures the slopes on a roster with every lever moved at random
  (`perturb.py`), played on the baseline's seed; on 2026-11-15 they were 28.5 kills less deaths a
  match per log of damage for a ranged character and 21.5 to 25 for a fighter, 14 and 23 per log
  of health, and that model alone foretold a change with r = 0.96. A step is ridge least squares
  toward each role's target, inside the bounds; rounds on other seeds are pooled, carried to the
  current roster by the model. Raise the pull on health (`MU`) while attacks can still move, and
  lower it (60) when two who share an attack are stuck on either side of the middle.
- **Reading it**: `analyze.py` (every character, both ways and the mix), `compare.py` (a pass's
  before and after: the roles, the spread within each, who wins most), `show.py` (who is still off
  its target, and its numbers then and now), `changes.py` (every number a candidate moves).
  `snap.py` drops the levers worth next to nothing to every thrower of their attack. Judge that by
  what a move is worth, not its size: a point on a 22-damage primary is more than a kill less a
  death a match.
- **The website's numbers** (`web.py`): the damage on every character card's ability lines written
  from a `roster.tsv`, the rest of each line left as it is (`gendocs` writes the health pills:
  tools/CLAUDE.md).
- A round of 1,184 matches each way takes about eight minutes on an idle machine. Check a
  finished pass on a seed no round used.
