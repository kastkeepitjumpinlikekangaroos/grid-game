# scripts

The asset generators and their galleries (Python), and the packaging scripts. Every asset in
`sprites/`, `sounds/` and the generated maps in `worlds/` comes from here.

| Assets | Generate | Judge | Doc |
|---|---|---|---|
| tiles | `python3 scripts/generate_tiles.py` → `sprites/tiles.png` (ten seconds) | `python3 scripts/tile_gallery.py /tmp/tilegallery`; `python3 scripts/cliff_art.py /tmp/cliffs` (the rock that stands in masses: every piece, and a mass of each) | below |
| maps | `python3 scripts/generate_maps.py` → every map but the four space arenas | `--preview <dir>`; `python3 scripts/map_audit.py --out <dir>` (is there room to walk on every map) | below |
| the MMO's world | `python3 scripts/generate_realm.py` → its zones (eighteen), `worlds/realm/<zone>.json`, their cells packed (a quarter of a minute, a process a zone; `scripts/realm_same.sh` makes all of it again into scratch and holds it to the tree's, byte for byte); `python3 scripts/tile_zone.py citadel 4 --out <dir>`, a zone laid n by n to measure a big one on (never a map to play: *A big zone to measure on*) | `--plan <dir>` (each zone's layout alone, its shape, lands and ways, in seven seconds: what a layout is drawn by); `--preview <dir>` (the world and each zone a pixel a cell, and their audits); `--only <zones> --out <dir>` for one zone at a time; `--scale 4 --out <dir>` (a scratch world four times as wide: *The scale*); `python3 scripts/zone_walks.py [<dir>]` (how long each zone is on foot, gate to gate and to its town, and how far its ground lies from a way: *How long the walk is*); `python3 scripts/realm_places.py --preview <dir>` (the towns and every place in the wilds, alone); `map_audit.py` holds the zones to their gates' and doors' rules too; `python3 scripts/realm_compare.py <before> <after>` (two runs zone by zone, own ground apart from apron) | below, *The MMO's world* |
| the insides of the MMO's buildings | `python3 scripts/generate_interiors.py` → `worlds/realm/<town>_<building>.json`, a shop, a tavern and a bank in each zone's town (45, a second; after generate_realm.py, whose doors they pair with) | `--preview <dir>` (each room, and its audit); `map_audit.py` holds them to an inside's rules | below, *The MMO's world* |
| the MMO's adventures' halls | `python3 scripts/generate_adventures.py` → `worlds/realm/<zone>_<wonder>.json`, a hall beneath each of the thirty-six wonders (a second; after generate_realm.py, whose wonders' doors they pair with and whose camps say their waves' mobs) | `--preview <dir>` (each hall, where its waves begin, and its audit); `map_audit.py` holds them to a hall's rules | below, *The MMO's world* |
| character sprites | `python3 scripts/generate_<name>.py`, `generate_all_new_characters.py`; the MMO's seventy-five mobs, `generate_mobs.py` → `sprites/mob_*.png` (a mob that draws its own poses: `mob_kit.py`, SPRITES.md, *A mob's own poses*) | `python3 scripts/sprite_gallery.py /tmp/spritegallery` (the roster), `python3 scripts/sprite_review.py /tmp/review --chars wolf --against sprites` (one character, close up and as the game shows it; `--lint`) | [SPRITES.md](SPRITES.md) |
| sounds | `python3 scripts/generate_sounds.py` → `sounds/*.wav` | by ear: `python3 scripts/sound_audition.py /tmp/audition --before HEAD` (a page, a button for each attack of each character); `sound_roster.py`, `sound_gallery.py`, `sound_audit.py --check` | [SOUNDS.md](SOUNDS.md) |
| the MMO's landmarks (the very big things of its wonders) | `python3 scripts/generate_landmarks.py` → `sprites/landmarks/<kind>.png` and `landmarks.json`, which says how each stands on the map (a second; a module a zone, `landmarks_<zone>.py`) | `--gallery <dir>` (each on a floor of cells with a character for scale); `python3 scripts/realm_wonders.py --preview <dir>` (each wonder's ground alone, and its audit) | below, *Landmarks*; the wonders in *The MMO's world* |
| the MMO's curios (the small things scattered over each zone's wilds) | the same script: a module a zone, `curios_<zone>.py`, each registered with `@curio` (`--zone <zones> --curios` draws only them); then `generate_realm.py`, which stands them | `python3 scripts/generate_landmarks.py --gallery <dir> --zone <zone> --curios` (each on its floor, and `<kind>_frames.png` for one that moves) | below, *Curios* |
| the MMO's wildlife | `python3 scripts/generate_wildlife.py` → `sprites/wildlife.png` (a row a look, a column a pose) and `sprites/wildlife.json` (which is which) | `--gallery <dir>` (every pose three times the size, and every look at the game's size beside a character on a ground it lives on; `--only`) | below, *Wildlife* |
| the MMO's pets | `python3 scripts/generate_pets.py` → `sprites/pets.png` (a row a pet, a column a pose) and `sprites/pets.json` (which row each is) | `--gallery <dir>` (every pose twice the size, and each at the game's size beside a character on grass, snow and cobbles; `--only`) | below, *Pets* |
| items, the MMO's coin and chest, and its taverns' mug of beer | `python3 scripts/generate_items.py` → `sprites/items.png` and `sprites/tavern.png` | `python3 scripts/item_gallery.py /tmp/itemgallery` | below |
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
  cell) and four rows down, 172 tiles, and after them the pieces a mass of rock is drawn from, seven
  columns for each of its eight looks (*Rock that stands in masses*, below). The diamond a tile stands
  on is centred at (40, 92). (The game's texture wraps that one row into bands, to stay inside 4096
  texels across: `GLTileRenderer`.)
- **The rows depend on the tile's form** (`TileForm`, mirrored in the script's `TILES`): four
  variants for ground and props, four animation frames for pools and moving blocks, one frame
  four times for a block that doesn't move, unless it is one of a town's, which have four variants
  as a prop has (`VARIED_BLOCKS`).
- **Drawn in MapleStory's style with the characters' own kit**: `sprite_base`'s `cel`, `blob`,
  `ink`, `shade` and `lit`, supersampled 4x and resampled down. Flat cel fills, one hard shadow
  tone away from the upper-left light, outlines in a dark version of each part's hue. Round trees in
  leafy clumps, fat spotted mushrooms, a scalloped grass lip over brown soil on a cliff.
- **A prop is finished as the characters are**: inked `PROP_INK` (1.35) times heavier than it is
  authored, through `PropDraw`, and ringed with the characters' own contour (`add_contour`), so a
  tree reads at the weight of the figure beside it. Inked lighter and unringed, beside sprites drawn
  pixel for pixel (since the renderer filters the tiles as it does the characters), the terrain read
  as cruder art than the characters standing on it.
- **A natural prop has volume** (the natural props' kit in `generate_tiles.py`, 2026-12-10; the
  trees, bushes, brambles, rocks, mushrooms, crystals, cacti, coral, reeds, bamboo, bones, and the
  space maps' jelly and glass). Where the old ones were a ball of one tone with marks on it:
  - **A crown of leaves is clumps** (`_crown`), each a scalloped oval (`_scalloped`: round bumps
    meeting in sharp notches; `pointed` for a maple's points) laid from the bottom of the crown up,
    each over the ones below it as shingles lie: its own tone (a step lighter on the crown's upper
    left, a step deeper on its lower right), a cap of lit leaves on its upper left, and its
    underside in the crown's deep tone, a band that lies over the lit top of the clump below and is
    what gives the crown depth. The crown's core is filled in the deep tone, holes and all
    (`_fill_holes`, which floods from a padded border: a crown that spans its cell cut the outside in
    two). **No seams**: a thin line round every clump made a wood of them a field of broccoli at the
    MMO's zoom; the tone steps carry the clumps.
  - **A thicket is a row of them**, so a bush's edge is only gently scalloped (`depth` 0.1, big
    clumps): spiky small clumps made a thicket a texture where the old round mounds were shrubs.
  - **A trunk** (`_trunk`) flares into roots and forks into limbs that reach up into the crown, lit
    down its left, bark in three strokes, a knot. A bare tree (`_bare_tree`) bends at each limb's
    knee and forks into twigs at its end, lit down every left edge.
  - **A rock** (`_facet_rock`) is a chunk of a few straight facets: its top lit, its left face its own
    tone, its right in shade, a ridge line between them and an edge down from where it turns.
  - **A mushroom** (`_shroom`) is a fat stem with a skirt under a domed cap, its gills a band under
    the brim, big round spots, a shine; **a crystal** (`_gem`) three long faces and a faceted point, a
    glint on the tallest.
  - **The four variants differ by shape**, not by colour alone: a tree broad, tall, wide and low,
    forked; a rock one boulder, two, a leaning slab, a heap; a cactus a saguaro, a tall one, barrels, a
    prickly pear; coral a staghorn, a fan, a brain coral, an anemone.
  - **Each keeps its height class and stays inside its cell under its `PROP_SCALE`**, which scales about
    the foot (a cypress at 1.2 drawn to y 4 ran off the cell's top: authored, its top is no higher than
    y 17). The renderer trims each cell's quad to its art's top (`GLTileRenderer`), so a taller prop is
    more fill: the redraw's quads are 0.2% shorter than the old ones over the 108 cells.
  - **A land's mob is told from its land's props** (SPRITES.md, *The mobs*): mushrooms keep smooth
    brims and no faces (the Sporeling's brim is wavy and violet), crystals violet to magenta (the
    Shardling is cyan), cacti no faces (the Saguaro's), the nest no chick (the Roc Hatchling).
- **A made thing has volume too** (the built props' kit in `generate_tiles.py`, 2026-12-10: the towns' street
  furniture, the buildings' insides and signs, the wilds' camps and ruins, the graves, the lights, the machines).
  Its parts go on one layer and `_done` finishes it as a whole: `_rim` lifts a band along its whole upper left edge
  toward a warm white and lays one along its lower right in a violet shade, and `_ring` inks its whole outline, so a
  lamp of six parts reads as one solid at the figure's weight. What it is built of:
  - **A box stands corner on** (`_vbox`: its top lit, its left face its tone, its right in shade, a bevel of light along
    the top's front edges and down its front corner, a band of shade at its foot); **a drum** (`_vcyl`, `_cyl_bands`: a
    column, a post, a pot) is lit down its left, in shade over its right half and deeper at its edge; a fluted shaft
    (`_fluted`) has its grooves in shade on their left wall and lit on their right; a slab lying askew (`_tbox`, a
    fallen lintel), a drum lying (`_lying_drum`).
  - **Its stuff**: stone chipped at its edges (`_chip`) and cracked with the crack's far lip lit (`_crack2`, which also
    cuts a carving: a grave's cross, a glyph); wood with grain (`_grain`) and nails with a glint (`_nail`); metal and
    glass with a glint (`_glint`); marble with its shade lilac (`MARBLE_TONES`: `shade` of a near white is a grey,
    and a white column was flat); snow with its shade blue.
  - **The light is never inside the ring**: a fire (`_blaze`: an inked outer tongue, a hotter middle, a pale heart, a
    white core), a candle's flame, sparks (`_sparks`), a cauldron's bubbles and smoke (`_smoke`, translucent) are drawn
    after `_done`, and what burns lays its warmth on what is beside it (`_warmth`, a soft light under the contour's
    threshold). Inside the ring a flame's tip and a spark were ink. A campfire is three layers: the stones behind and
    the pit (inked), the fire and its logs, the stones and the pot or spit in front (inked).
  - **Whatever is of another stuff goes over the ring, inked in its own colour**: ivy, a bird, a twig arm. Ringed with
    the post's brown, a signpost's blue bird was a crow and ivy a dark scribble.
  - **Thin parts** (a post, a rod under five pixels across) get their shade a step under their tone and a lighter
    ring, or they are all ink.
  - **A sign of use or life, one touch a variant**: a cat asleep on a barrel, flowers left at a grave and a candle
    burnt down at another, a pigeon on a statue's hat, a chalkboard before a stall, a tally chalked on a barrel, a
    note taped to a vending machine's glass, a mug left on a server rack, offerings at a stone lantern's foot, a
    green neon cross whose last letter is out.
  - **What a land's mob is stays the mob's**: the scarecrow prop has no crow and nothing lit in its eyes (the Citadel's
    Scarecrow mob has both; the prop's pie tin rattles instead), the snowman prop stands upright with the smallest
    ball for its head and coal eyes unlit (the Tundra's Snowman mob leans, its head the biggest ball, its eyes alight),
    the carved pumpkin smiles with round eyes (the Hollow's Lantern Jack's cut eyes slant over a jagged grin), the
    statues stand on their plinths and are never marble cracked with gold (the Acropolis's Colossus).
  - **A glow, smoke or a spark over a prop raises its trimmed quad** (`GLTileRenderer` trims to the art's top), so they
    are kept no higher than the flame: the redraw's quads are 0.8% taller over the 152 cells, the graves 2 rows, and the fragments
    a frame flat within a tenth of a percent in the Metropolis's stacks, the Necropolis's graves and the Citadel's market.
  - The old helpers (`_iso_box`, `_post`, `_barrel`, `_crate`, `_sack`, `_drum`...) are kept: the rooftop block draws
    with `_iso_box`. The decent old drawings are kept as `<name>_parts` (the stall, the well, the tent, the haystack,
    the scarecrow, the signpost, the urn, the torii, the statue's figures; the table, the barrel, the shelf, the
    strongbox, the signs, the counter), each finished by its new function with the kit and its touches.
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
    blocks in a wall. What is on a side face shows only on the outside of a mass of blocks. (What
    is left drawn so is what is built a cell at a time: a town's buildings, a gatehouse, a fence, the
    energy field. Rock and the two stone walls are drawn as masses, inked round their whole
    outline: *Rock that stands in masses*, below.)
  - **The fence** (`fence`, what a Fence item puts down on every map) is a barricade: three thick
    planks lit along their tops across a stout post where two cells meet (half of it in each), a
    brace nailed across them, the dark of the gaps between; its top the planks' ends. **The energy
    field** is a slab of violet light, deep in its middle and bright toward its top and foot, a
    honeycomb of lit lines over its faces and top, a few of its cells flaring white in each frame.
    **The game runs each cell's four frames at a phase of its own** (`tileFrame + 7x + 13y`, as a
    pool's), so in an animated block nothing that changes comes near a face's edge: a honeycomb
    rising up the faces jumped a quarter of a row at every cell of a wall. A wall of it twinkles.
  - **Walkable ground stays quiet.** It covers most of the screen and everything has to read on
    it. The first pass sprinkled little flowers and light flecks on every grass tile, and in game
    the meadow read as confetti. No crumbs either: specks of a pixel or two (on the path, the sand,
    the snow) read as noise beside the characters' clean shapes; a few pebbles or ripples a tile do
    the job. And a detail that one variant has alone sits at the same spot in every tile of it: a
    lone white flower on a grass variant was a grid of dots.
  - **A ground's variants are scattered** (`Tile.variantAt` for every ground, and open space's
    skies: `Tile.scattered`, which `tile_gallery.py` mirrors; 2026-12-10). By the rule a town's
    walls keep, a cell and the one a step down the screen from it, (x + 1, y + 1), were always the
    same variant, so a field of any ground was its four tiles in upright stripes, each mark of one
    repeated straight down the screen at every cell (a beach's starfish stood in columns).
    `TileTest` holds it. The deck's plates and the star paving pick theirs as before.
  - **What a ground is drawn with** (the ground's kit in `generate_tiles.py`, 2026-12-10: new helpers
    beside the old `tuft` and `pebble`, which props still draw with): *lays* (`_lay`,
    `_lays`), a few big soft patches a few levels off the ground's own tone, one lit where the sun
    falls and one deeper where it is worn, damp or lusher, somewhere else in each variant, which is
    what makes it read as a painted surface rather than a flat fill; and what lies or grows in it
    drawn whole, as a prop is but smaller and uninked: a clump of grass (`_clump`: its shadow, the
    blades behind a shade darker than those in front), a stone or a clod (`_stone_lying`: its
    shadow, its lit top, its shaded side), a leaf or a maple leaf lying with its fold and its shadow,
    a cushion of moss or heather lit on its crown (`_cushion`), a ripple of sand or snow (`_wind_ripple`:
    a lit crest over its lee, tapering), a crack with its far lip lit (`_crackline`), a posy of
    flowers in its leaves (`_posy`). What that taught: a clump with its contact shadow reads as
    standing in the ground where the old tuft read as a mark on it; two or three a cell is enough
    (five, with lays, was busy round the characters); a lay's edge is cel-hard, so it is lobed and
    only a few levels off, or it is a pale ellipse; pebbles a pixel or two lighter than the dirt were
    a sprinkle of dots in game, so they are few, the size of a clod and near the dirt's own tone.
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
  (`rounded_block`): as blocks filling their cells they met in a staircase of seams. The jelly has drips
  down its faces and puddles at its foot (one a bone sunk in it, one slumped over its front), the glass a
  top cut in a lit and a dark facet (one chipped, one with shards standing off its back), the plasma core a
  capsule of hot pink light, white at its heart, on a socket of bolted steel with a vent lit on it and under a
  steel cap ring (its plasma swirling, an orb ringed, the glass cracked and spitting sparks, cables off the socket);
  each keeps the rounded block's footprint and height, since it is cover.
- **The volcano, the graveyard and the desert** (tiles 42-55) follow the same rules, each in its
  own light. The volcano's floor (`cinder`) is dark and warm with nothing glowing on it, so the lava
  beside it is what glows; its trees are burnt black and broken short, embers in their bark (one
  snapped with its heart aglow, one split, one burnt to a smoking stump of a trunk; the cracks kept short,
  since down a whole trunk they striped a wood of them), and its boulders (`magma_rock`) are chunks in
  facets split by glowing cracks. The graveyard is painted as moonlight makes it
  (grey-green `dead_grass`, lilac stone, wood gone grey) and the game dims it a little further and
  lets its `lantern`s (a lamp on a post, a carved pumpkin with a friendly face, a lamp hung from a crooked
  post, candles on a stone: a light each in the
  game) put the warmth back; its wood is `cypress`es with bare `dead_tree`s among them, since bare
  trees alone, thin as they are, stood beyond the wall like the bars of a cage. A cypress is one flame,
  full at its foot and tapering convex to its point, lit down its left, tufts up it in upturned strokes
  (stacked clumps made it a pile of plates); one bends at its tip, one is a pair. A dead tree forks into
  twigs, a crow on one and an owl looking out of another's hollow. The desert's cacti are a saguaro, a
  tall one in flower, barrels and a prickly pear, and its bones ribs, a horned skull, a pair of tusks
  arching out of the sand and a heap. The desert's deep
  sand (`dune`) is the pale beach sand's darker, rippled kin, so the two can lie in drifts across
  one another; `mesa` is the red rock that closes its maps in. A mark on every cell of its top was
  a grid of dots over a plateau of them: as a mass (*Rock that stands in masses*) one of its four
  whole tops has a crack and the rest only lays, and which top a cell has is picked by
  `Tile.scattered`, which doesn't come round along a row.
- **A landmark's footing** (tile 139, `_footing`) draws nothing: it is what a landmark of the MMO's wonders
  stands on (*Landmarks*, below), a prop with no art, so the game lays the ground round it under it and
  draws the landmark's own picture over its cells.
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
  - **A building shows a sign of life in the middle of a face** (2026-12-10): the house's window lit
    warm with red curtains drawn back and a lantern lit on a bracket by its door; the cottage's window
    lit between its open shutters, a horseshoe over its door, a cart wheel against its boards, a footing
    of fieldstones and a post of a log where two cells meet; the keep's torch burning in a sconce with
    its light on the stones, moss at its foot; the hall's stained glass lit; the temple's marble veined;
    the Shogunate's paper screen lit and a red paper lantern hung from the beam; an air conditioner under
    a tower's window. Warm light, never white: a street of it reads as lived in by day and by night, and
    each is clear of the face's edges, as anything one variant has is.
  - **The props** (`stall`, `crates`, `statue`, `banner`, `lamp`, `haystack`, `tent`, `column`,
    `well`) have four variants each, picked by `Tile.scattered`. Whatever has corners is drawn
    corner on, as a block is (`_iso_box`: a crate, a counter, a plinth, a bale, a trough; a ridge
    tent and an awning from the same `iso` points), so it stands square with the walls beside it;
    only round things are drawn square to the eye. A stall's counter runs the way a block's left
    face does, so stalls side by side along x are a row of shops; a chalkboard stands before each. A
    statue's plinth has a bronze plaque, its mage a pigeon on his hat's brim and its hero flowers at his
    feet; a banner hangs in folds with a gold fringe; a column's capital has its scrolls and its shaft
    its flutes; the crates have a cat asleep on a barrel; a tent has guy ropes out to pegs, one a lantern
    lit by its door; the ruins (26) are a broken column with ivy, a stump with its drum fallen beside
    it, a corner of wall broken away in steps and a doorway whose lintel has fallen askew. A lamp's four differ only in what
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
  - **The props**: `reeds` (which grow out of `marsh`; a dragonfly on one clump), `stump` (a stump, a
    fallen mossy log, a stump with toadstools, a snag), `scarecrow` (dirt; put in a field it stands in the field,
    `Tile.groundUnder`), `signpost` (path), `brazier` (stone), `pylon` (dirt: the space colony's
    light mast), `urn` (stone), `campfire` (dirt) and `standing_stone`; all but the reeds and the
    stump pick their variant by `Tile.scattered`. The brazier, the campfire and the pylon light the
    ground round them in the game (`TerrainPainter`), so all four of each are alight: none is a
    cold hearth. A blade or a leg under two pixels across comes out all ink (`blob`'s line is cut
    from inside the shape), so the reeds' blades are over four at the root. Three cup marks under
    the stone's carved spiral were a face, and its lichen as discs with a darker heart a rash of
    rings: it is ragged patches now. The scarecrow has no crow (the Citadel's Scarecrow mob rides one): a
    pie tin hangs from one's arm to rattle in the wind. The standing stone is a slab of facets, a cairn of
    pebbles left at two's foot.
- **The buildings players walk into** (94-105: the MMO's shop, tavern and bank in every town and their
  insides, design/mmo.md, *Buildings*). `tile_gallery.py`'s `buildings.png` is where they are judged:
  a street of doors, the step and the signs on snow, sand, a deck and boards, and a tavern, a shop and a
  bank inside, laid out as `generate_interiors.py`'s plans are.
  - **`threshold`** (94), the step before a marked building's door, which is where stepping in takes
    you inside (and, in the gap in a room's near wall, out): made to be seen, as a gate's floor is, but
    warm. A slab of sandstone a cell, a strip of brass let into it and a red mat bordered in gold on
    it, built in pieces as flagstones are, so a step of three by two reads as a doorway from a screen
    away on cobbles, snow, sand, a deck and boards alike; the game lights it besides (render/CLAUDE.md,
    *The terrain's own light*). On sand and on boards the sandstone is near the ground's own tone, and
    the mat's red is what carries it.
  - **`floorboards`** (95) are built in the fields' rows: three oak boards a cell along world x, joined
    by a line a shade darker, not the boardwalk's dark gap (the water under it). A board ends in one
    row in two cells, somewhere else in each variant; an end in every row of every cell, a nail either
    side of each, was a brick pavement. Knots and grain are a shade off the wood and no more, so a
    floor of it stays quiet under the tables and everyone on it.
  - **`rug`** (96) is a panel a cell: deep red inside a band of gold that lies on the cell's edge, half
    in each of two cells, and a medallion square with the panel. A border inset from the edge would make
    each cell a mat of its own; on the edge, a rectangle of rug is one carpet in panels with its own
    gold border round it, and the quarter rosettes at a cell's corners are whole where four cells meet.
    Its four variants are one panel: a carpet's pattern repeats.
  - **The signs** (97-99), one family, are the only thing that marks a building as one to walk into: a
    post on a stone foot, an iron arm, and a big board hung from it in a gold rim, a foaming tankard
    on green (the tavern), a sack of goods on blue (the shop), stacks of gold coins on purple (the
    bank), told apart by colour first and picture second. The board is drawn square to the eye, as a
    banner is, and is most of the sign: 42 by 38 pixels, where the first, 28 by 31 under a post a
    lamp's height, was a post with a stamp on it from down a street. The shop's sack has a loaf and an
    apple standing out of it: a plain tied sack was a purse, the bank's picture. Two of the four stand
    the other way round; ivy or a lamp on the arm is all that else differs.
  - **The furniture** (100-105) stands on the boards; each picks its variant by `Tile.scattered`. The
    `counter` runs the whole length of its cell along x, so counters side by side are one counter.
    Ringed (`add_contour`) and inked all round as a prop is, it would have a dark line across it at
    every cell, where the next cell's counter is drawn over the end of the last: it is inked as a block
    is, along its length and at its right end, and `TOUCHING_PROPS` takes the ring off again at its left
    end, where a thin joint is drawn instead, so a long counter is one of panels. Its four tops (bare, a
    tap and mugs, goods and scales, a ledger and coins) are picked by position as any prop's are, so a
    bar, a shop's counter and a bank's each show all four.
  - **`shelf` and `hearth` stand against a room's walls.** The plans put shelves down a side wall as
    well as along the back one, and a shelf open toward high y alone would stand end on to a side wall,
    showing the room its side. So it fills its cell and is open on both faces the camera sees: a row of
    them along a back wall (the room's low y) and a column down a side wall (its low x) are each one
    wall of shelves, every case covering the side of the one before it. The hearth's opening faces the
    room's high y (the back wall the plans put it on); it is always alight, and the game lights the
    floor round it, as a brazier's.
- **The Hollow's tiles** (106-112, 2026-11-27: the first new zone's, design/mmo.md, *The world*),
  judged in `tile_gallery.py`'s `wilds.png` (its *the hollow* scene) and then in the game. Adding them
  moved nothing: the 106 columns before them and the rock's pieces after them are the same pixels.
  - **`autumn_grass`** (106) is the Hollow's plain ground, the grass gone ochre and olive, its tufts to
    straw, as quiet as the grass. It has a layer of its own (`GroundEdges`), over every other ground's.
    **`red_leaves`** (107, fallen
    maple leaves, red over gold, a few to a cell) and **`heather`** (108, low purple cushions) are its
    detail grounds and share its layer.
  - **`maple`** (109) is the round tree in the Hollow's colours, the brightest thing on its ground: a
    crown of pumpkin orange, of russet red, of gold, in clumps whose edges run in points as its leaves do
    (`_crown`, `pointed`, its deep tone only a step under: a maple's darkest was a wood gone dark), and the
    fourth half bare, leaves lying at its foot. It stands on
    `autumn_grass` (`Tile.groundUnder`); the Shogunate's groves take it too. Two leaves of another colour
    set in a crown, with its shading, were a face: a crown is its colours in patches and nothing set in it.
  - **`pumpkins`** (110) is a field built in rows as `wheat` is: dark soil in rows along world x, a vine
    down each row, the pumpkins on it at steps that come round with the cell, so a field of any shape is
    one field; no layer, straight edges, walked over.
  - **`iron_fence`** (111) is a block of black wrought-iron railings 40 high on a stone foot, spear
    points along their top, built a cell at a time as the wooden fence is: the manor's graves and the
    town's churchyard and castle are railed with it.
  - **`cauldron`** (112) is a prop on `marsh`, a witch's pot on its fire (on a tripod, on stones,
    boiling over), a tenth bigger than a prop's scale (`PROP_SCALE`), its variant by `Tile.scattered`;
    the game lights the ground round it green (`TerrainPainter`).
- **The Tangle's tiles** (113-117, 2026-11-27: the second new zone's, a jungle river's delta), judged in
  `tile_gallery.py`'s `wilds.png` (its *the tangle* scene) and then in the game. Adding them moved
  nothing: the 113 columns before them and the rock's pieces after them are the same pixels. Drawn for a
  bright grade a shade under the sky's: what reads from a screen away is black water against bright moss,
  the flowers, and the glowcaps' cyan in the dark lands.
  - **`jungle_tree`** (113) is the great tree the canopy is a wood of, a prop on grass, a seventh bigger
    than a prop's scale (`PROP_SCALE`): a grey trunk on buttress roots flaring to the ground, a crown of
    clumps of deep green lit lime where the sun gets in (`_crown`), vines hanging from it, all inside its
    cell (drawn bigger, it ran past the cell and was cut: at its scale its clumps are authored below y 14 and
    between x 7 and 73). One has an orchid on its vine, one moss on its
    buttresses, one a parrot in its crown, **scattered and the parrot rare** (`Tile.JungleTree.variantAt`:
    one tree in sixteen): by the usual rule a wood of them had a parrot on every fourth tree along every row,
    a lattice of red dots, and one in four scattered is still a flock.
  - **`mangrove`** (114) stands on `marsh` on a cage of stilt roots arching down to the mud from a short
    trunk, a small olive crown of four or five big clumps over them (small clumps in a mangrove wood were a
    lattice), the roots lit along their tops, a mud crab on one; the generator stands it in a pool's edge
    (`_rim`). Its roots are six and spread wide: closer together they were a thicket of lines.
  - **`blackwater`** (115) is the delta's water, a pool flown over as any water is (`stopsProjectile`
    false), still: its four frames are four stillnesses picked by position, not an animation
    (`STILL_POOLS`), a faint sheen on two, a lily pad on one and a lily pad with a lotus on another.
    **A pad is one cell in twelve and a lotus one in forty-eight** (`Tile.Blackwater.variantAt`, a hash of
    its own beside `Tile.scattered`, which `tile_gallery.py` mirrors): a pad sits in the middle of its cell,
    so on one cell in two, as four scattered variants put them, the pads stood on the cells' grid and a
    channel was polka dots. `TileTest` holds both to it. It has a layer of its own (`GroundEdges`), **under the water's**: where the two meet the
    water spills over it, and every ground that grows over it (marsh, grass) with its own edge; it has no
    ink, riser or foam of its own. The layers are in the order they are drawn over one another and a new
    one goes where it lies among them, the ones above it moving up a number: a layer's number is its
    place in that order and nothing else, and renumbering them so changed no frame (every golden frame
    drawn with the old numbering and the new, the same bytes). The game shows reflections in it as in
    water (`TerrainPainter`), and `map_audit.POOLS` counts it as water.
  - **`giant_flower`** (116) is a flower as tall as a character on a stem with two broad leaves, a
    seventh bigger than a prop's scale: a magenta orchid, an orange hibiscus, a gold one like a
    sunflower's head and a blue bell, the zone's only warm colours and few. Drawn smaller at first,
    they did not read as giant beside a character: a bloom is a third of the cell across or more.
  - **`glowcap`** (117) is the Tangle's lamp, a prop on `marsh` drawn three tenths bigger: glowing
    toadstools in a cluster (three together, a fan of them on a rotten stump, two big and a little one, a
    ring), fat pale stems under domed caps of cyan-green with spots of white light (`_shroom`), a soft glow
    round each, its variant by `Tile.scattered`; the game lights the ground round it a cool green (`TerrainPainter`).
- **The Aerie's tiles** (118-122, 2026-11-27: the third new zone's, peaks above a sea of cloud), judged in
  `tile_gallery.py`'s `wilds.png` (its *the aerie* scene) and then in the game. Adding them moved nothing:
  the 118 columns before them and the rock's pieces after them are the same pixels, **once its colours had
  names of their own**. A colour's name is the module's: the Aerie's first `SLATE` (its storm fields'
  ground) and `BRASS` (its lightning rods') were second bindings of the towns' `SLATE` (the blue of their
  slate roofs) and the threshold's `BRASS`, and repainted every slate roof, hall and threshold in the world
  in the Aerie's colours, which nothing caught but the golden frames (every town's scenes changed). They are
  `STORM_SLATE` and `ROD_BRASS`; hold the old columns to the last commit's atlas (`git show
  HEAD:sprites/tiles.png`) byte for byte once everything is drawn, not to a copy taken partway.
  - **`cloud`** (118) is the sea the Aerie's peaks stand in, a pool flown over as water is, still (its four
    frames four stillnesses picked by position, `STILL_POOLS`): a step under white, billows of it lit along
    their crowns with a soft hollow of shade under their far side on three of them, a faint swell on the
    fourth, all of it a few levels off its colour, nothing inked and nothing near its edges. It is most of its zone, so it is as quiet as a ground:
    with its hollows darker and more of them, a sea of it was a sprinkle of grey dashes. It has a layer of
    its own (`GroundEdges`), the lowest but open space's, and **whatever ground meets it stands on a drop of
    bare rock** that the game draws (render/CLAUDE.md, *Where two kinds of ground meet*): the tile has no edge
    of its own, and no ground needs one to stand over the cloud. `map_audit.POOLS` counts it as water.
  - **`slate`** (119) is the storm fields' ground, dark blue-grey rock lying flat, a seam or two across it and
    a flake lifted here and there, pale along its broken edge: its own layer, under the grass's and over every
    other (only grass spills over it), so the storm fields read as bare rock the meadows grow onto.
  - **`star_paving`** (120) is the star court's floor, midnight-blue flags built in pieces as a gate's floor is,
    a faint lit bevel along their far edges, and **a constellation in gold line on one flag in three**
    (`Tile.StarPaving.variantAt`, a hash of its own beside `Tile.scattered`, which `tile_gallery.py` mirrors):
    by the usual rule half the flags had stars, on the cells' grid. `TileTest` holds the share to it.
  - **`nest`** (121) is a prop on dirt, a roc's nest a cell across and low: a ring of crossed sticks round a
    hollow lined with down, two great speckled eggs in it, or broken shell, or a pebble, a feather caught in
    it, each stick lit along its top. Drawn as sticks and hollow, so a nest never reads as a bush, and with
    no chick in it (the Roc Hatchling is the mob).
  - **`lightning_rod`** (122) is the Aerie's lamp, a prop on stone: a brass rod on a stone foot, coils, a ball
    or a vane on it, a crackle of pale blue jumping from its point; the game lights the ground round it a pale
    blue (`TerrainPainter`).
- **The Shogunate's tiles** (123-130, 2026-11-28: the fourth new zone's, a country in spring), judged in
  `tile_gallery.py`'s `wilds.png` (its *the shogunate* scene, a bridge in it) and then in the game. Adding them
  moved nothing: the 123 columns before them and the rock's pieces after them are the same pixels, held to the
  last commit's atlas once everything was drawn, and no name of the module's bound twice (its colours are
  `SAKURA_*`, `PETAL_*`, `BAMBOO_*`, `PADDY_WATER`, `RICE_GREEN`, `VERMILION`, `TORII_BLACK`, `SHIMENAWA`,
  `LANTERN_*`, `SHOJI_*` and `RED_DECK`: the towns' `PLASTER` is their houses' cream). The Hollow's `maple`
  stands in its groves and on its shrine steps, and in its town where a pine would have (the pine is a snowy
  fir).
  - **`sakura`** (123) is the round tree in blossom, a prop on grass: its crown sakura pink, deep pink, pale
    pink or white on a dark trunk, in clumps (`_crown`) with blossom in clusters over them, a round crown,
    one spreading low, a broad one and a tall one, inked as every tree is so that a crown as pale as that
    holds beside the green ones, its four looks scattered (`Tile.Sakura.variantAt`): by the usual rule an orchard was one colour.
  - **`petals`** (124) is grass strewn with fallen petals, a detail of grass (`GroundEdges.detailOf`): six or
    seven drifts, each a soft pink with petals of two pinks heaped on it and its shadow on the grass, loose petals
    between them and a clump of grass, uninked, a fifth to a quarter of the diamond
    pink, so a swathe of it is pink from a screen away (a drift or two a cell was a meadow with specks in it).
    **Each mark is placed by what it really reaches** (`spots`' box round a drift's side lobes and the petals
    tossed over it, a petal's tilt), no further out than 0.86 of the way to the edge: placed by its middle at
    0.9, a petal came to two pixels of the diamond's top corner and the grass there was a level off the colour
    that spills over an edge (`GroundEdgesTest` caught it).
  - **`bamboo`** (125) is a prop on grass, three or four culms jointed at their nodes leaning a little apart,
    sprays of narrow leaves off their upper nodes and a crown of them, inked, the ground showing between,
    each culm lit down its left; a young shoot at one stand's foot, a culm broken short in another; a culm is
    four pixels and more across at its foot (the reeds' rule). A wood of it is the densest thing in the game.
  - **`paddy`** (126) is a field built in rows as `wheat` is: standing water the colour of jade, rice in three
    rows a cell along world x, a tuft at steps that come round with the cell, a glint of the sky between;
    walked through, no layer, straight edges.
  - **`torii`** (127) is a prop on stone, square to the eye and the tallest a cell allows: two vermilion posts on
    black feet, two lintels, the upper swept up at both ends; a straw rope, a plaque or moss by
    `Tile.scattered`. It stands beside a way, never over it; the shrine steps' walks are rows of them
    (`colonnade`).
  - **`stone_lantern`** (128) is the Shogunate's lamp, a prop on stone drawn a seventh bigger (`PROP_SCALE`): a
    square foot, a post, the fire-box with its window lit warm, a roof like a broad hat; the game lights the
    ground round it as a lamp (`TerrainPainter`).
  - **`shoji`** (129) is a building's wall, a block 50 high: white plaster between dark timbers on a footing of
    dressed stone, under the eaves of the towns' blue-grey slate, four variants by where a cell is
    (`VARIED_BLOCKS`: a paper screen, a sliding door, plain plaster, upright slats), its faces resampled
    apart (`SPLIT_FACES`).
  - **`red_planks`** (130) is a bridge's deck in vermilion built in pieces as `planks` is: the land's `bridge`
    (the three long bridges tip to tip, and every bridge over its river) and the town's ways over its moats.
- **The Metropolis's tiles** (131-138, 2026-11-28: the fifth new zone's, a night city on canals), judged in
  `tile_gallery.py`'s `wilds.png` (its *the metropolis* scene: towers, a stack of racks, a canal, containers, a
  pool of coolant) and then in the game. Adding them moved nothing: the 131 columns before them and the rock's
  pieces after them are the same pixels as the last commit's atlas, and no name of the module's is bound twice
  (its colours are `ASPHALT_*`, `TOWER_*`, `WINDOW_*`, `ROOF_FELT`, `NEON_*`, `VEND_*`, `RACK_BODY`,
  `CONTAINER_COLOURS` and `COOLANT_*`). Drawn for the night: what reads from a screen away is the lit windows and
  the neon against dark asphalt.
  - **`asphalt`** (131) is the Metropolis's plain ground, wet, near black: a sheen where a light lies on the
    wet, a puddle faintly the colour of a sign (magenta, cyan) on two of its four and a seam mended with a strip
    of tar on the others, nothing else, the quietest and darkest ground in the game, so everything reads on it and the
    city's own lights colour it. It has a layer of its own (`GroundEdges`), over the two pavings and under ice,
    with an ink line and no riser or shore: flagstones and cobbles worn through it and the deck's plate under it
    meet it in the soft edge every ground with a layer has.
  - **`tower`** (132) is a building's wall and the face of the Metropolis's range, a block 54 high: dark glass
    between steel in storeys of four panes, lit amber, lit cyan or dark but for a glint, or a lit lobby door under
    a canopy edged in neon, by where the cell is (`VARIED_BLOCKS`), a plinth of dark steel, a coping along its top,
    its faces resampled apart (`SPLIT_FACES`). Its windows are painted, never the game's lights.
  - **`rooftop`** (133) is a tower's flat roof a storey over its walls, a block 72 high: grey felt, a seam, and in
    one variant each a vent, a tank's lid or a skylight; its faces a parapet with a line of neon along its top,
    magenta on the lit face and cyan on the shaded one in every variant, so the neon traces every roofline.
  - **`neon_sign`** (134), a prop on asphalt drawn a seventh bigger: a panel framed in dark steel, square to the
    eye, on a slim post, its face washed by its tube's colour, the tube bent round its edge and into a picture (a
    cocktail glass, an arrow, a steaming cup, a cross whose last letter is out), white-hot down its middle;
    magenta, cyan, amber or green by `Tile.scattered`, which is the colour of the light the game gives it too
    (`TerrainPainter`).
  - **`vending`** (135), a prop on asphalt, corner on: a tall painted box, its +y face a window lit onto three
    shelves of cans, a band of light across its head, lit buttons and the mouth a can drops into, a stripe down its
    side; a can left on one, a dent and a sticker on one, a crushed can at one's foot, a note taped to one's glass;
    a small cold light of its own in the game.
  - **`server_rack`** (136), a prop on the deck's plate drawn a quarter bigger: a cabinet of dark steel corner
    on, both faces a door of mesh with rows of small lights behind it, green and cyan and a few amber, each washing
    the mesh round it, in a pattern by its variant; one with its alarm lit red, one with cables over its top, one
    with a note and a mug. No light of the game's: the stacks set them out in long rows, which would use the light
    pool up.
  - **`container`** (137), a block 34 high: a ribbed steel box in red, blue, yellow or teal by `Tile.scattered`
    (a clump of one colour read as a block of it), its ribs pressed channels lit on their left, a corner casting
    at each corner, rust running down from its top rail and gathered at its foot, its doors' bars and handles on
    the face the camera sees lit and a code stencilled in white on the other, its top ribbed across with a
    casting at each corner (a stack of them reads as so many boxes) and a stain of rust on one in four: the
    docks' stack yards, the strip's clumps, the stacks' cover.
  - **`coolant`** (138), the reactor's, a pool (flown over, as water is) in four frames of an animation:
    acid-green in slow swirls, a bubble rising. It has a layer of its own, a pool's, under the pavings, with a
    pale acid foam where anything meets it; the game lights it as lava is but a light to every third cell
    (`TerrainPainter`), and `map_audit.POOLS` counts it as water.
- **The Arcanum's tiles** (140-147, 2026-12-12: the first zone added to the world four times as wide, a mages' country
  in a violet twilight broken into shards over chasms of aether; plans/mmo-bigger-world-zone-arcanum.md), drawn to the
  sprite quality pass's kits from the first and judged in the atlas and then in the game. Adding them moved nothing: the
  140 columns before them and the rock's pieces after them are the same pixels as the last commit's atlas, and no name
  of the module's is bound twice (its first `RUNE_HOT` was the gatehouse's, and would have repainted every gate's runes:
  it is `RUNE_WHITE`; the rest are `GLOAM_*`, `MOTE*`, `AETHER_*`, `RUNE_ROCK`, `RUNE_GLOW`, `SHELF_WOOD`, `BOOK_SPINES`,
  `PAGE`, `ALEMBIC_*` and `INSTRUMENT_BRASS`). What reads from a screen away is the violet ground, the pale paving and
  the cyan light of the runes and the aether.
  - **`gloam`** (140) is the Arcanum's grass, short turf in a blue violet to its edge, lays and two or three clumps of
    deeper blades with their shadows, as quiet as the grass. It has a layer of its own (`GroundEdges`), on top of every
    other. **`glimmer`** (141) is a detail of it (`detailOf`, its colour to its edge): motes of pale cyan caught in the
    turf, three variants of them a third each, and **a rune scratched in the turf one cell in eleven**
    (`Tile.Glimmer.variantAt`, `Tile.oneIn` and `Tile.scatteredOf`, which `tile_gallery.py` mirrors; `TileTest` holds
    the shares).
  - **`aether`** (142) is the chasms' raw magic, a pool flown over as water is, in four frames of an animation: two
    ribbons of pale cyan and violet light drifting and curling over their own shade, specks coming and going, nothing that
    stays put. A layer of its own, a pool's, over the coolant, glowing where anything meets it; the game lights it here
    and there (`TerrainPainter`), and `map_audit.POOLS` counts it as water.
  - **`rune_stone`** (143), a prop on gloam: a standing stone of grey violet in a few facets, runes cut down its lit face
    glowing cyan and the light pooled at its foot (tall, broad, leaning, a pair), by `Tile.scattered`; the land's light
    and its roads' (the game lights the ground round it cyan).
  - **`bookshelf`** (144), a prop on flagstones: a shelf of dark wood corner on, its books' spines in six colours;
    leaning on a stone, fallen on its back, or a heap of books by a lectern. **`pages`** (145) is flagstones with loose
    pages blown over them, a detail of the flagstones (`detailOf`), a fallen book on one.
  - **`alembic`** (146), a prop on marsh: glassware on a brass stand (a retort over a burner, a flask on a tripod, a
    still dripping into a jar, a rack of vials), its brew green or violet, a wisp of vapour over it drawn after the ring;
    the game lights the ground round it by its brew.
  - **`telescope`** (147), a prop on flagstones: the stargazers' brass (a telescope on a tripod, an armillary sphere, a
    sundial on a plinth with its gnomon's shadow, a copper dome with its slit open).
- **The Carnival's tiles** (148-155, 2026-12-12: the second zone added to the world four times as wide, a fair that never
  packs up on seaside downs round a bay, under a rose dusk; plans/mmo-bigger-world-zone-carnival.md), drawn to the sprite
  quality pass's kits and judged in the atlas, the tile gallery's *the carnival* scene and the game. Adding them moved
  nothing: the 148 columns before them and the rock's pieces after them are the same pixels as the last commit's atlas.
  **A name is the module's, a function's too**: its first paper lantern was `_lantern`, which is the graveyard's lantern's
  draw function, and would have redrawn every lantern in the game (found by asking the module for names bound twice, `ast`,
  before the atlas was made; it is `_paper_lantern`); its colours are all `FAIR_*`. What reads from a screen away is the
  green, the gold sawdust, the red and white stripes and the lanterns' warm light.
  - **`turf`** (148) is the Carnival's grass, a deep seaside green to its edge, trodden (lays of it lit and worn), two or
    three clumps of bluer blades with their shadows, as quiet as the grass. It has a layer of its own (`GroundEdges`), on
    top of every other. **`sawdust`** (149) is a detail of the path (`detailOf`, the path's colour to its edge): drifts of
    golden sawdust and wisps of straw lying every way, nothing loud on any one variant (a ticket on a cell in four would
    stand in a lattice).
  - **`boards`** (150) is the pier's planking, the boardwalk's three boards to a cell along world x (`_boards`) weathered
    a grey brown: a paving, so its tile is its pattern to its edge (`GroundEdgesTest`'s `paved`), with a layer of its own
    over the cobbles, whatever grows spilling over its edge, and a riser of dark piles where it stands over the water.
  - **`booth`** (151), a prop on sawdust: a counter painted red with a gold band, a back cloth and an awning of red and
    white stripes scalloped along its front (`_awning`), and what is played at it: a ring toss of bottles, a coconut shy, a
    prize stall of bears (`_teddy`); the fourth variant the high striker, its striped post, its scale, its bell and its
    mallet.
  - **`festoon`** (152), a prop on turf drawn a seventh bigger: a pole striped red and white with a gilt knob, a string of
    paper lanterns (`_paper_lantern`, its glow drawn after the ring) swagged from it both ways, one way with a pennant, hung
    from a crossbar, or a star of bulbs on top; the game lights the ground round it warm gold (`TerrainPainter`): the
    land's light and its roads'.
  - **`wagon`** (153), a prop on turf: a circus wagon corner on, red with gold trim on four spoked wheels in the plane of
    the face the camera sees (`_wheel`: drawn as upright ovals beside the box, its first wheels read as gold scrolls on a
    cabinet), a shaft out of its front: a cage wagon with its door open, a blue caravan with a curved roof and a smoking
    chimney, a calliope with brass pipes, a ticket wagon with its sign and a lamp.
  - **`mirror`** (154), a prop on flagstones: a tall mirror in a gilt frame on two feet, the dusk's sky lying in its glass
    and a streak of shine across it: an oval, a wavy funhouse one, a screen of three panels, an oval cracked across.
  - **`ghost_car`** (155), a prop on gravel: a length of track along world x (sleepers under two rails), and on it the
    ghost train's car, purple with a grinning skull for its front, two smaller cars coupled, a buffer stop with a red lamp,
    or a signal with its lamp lit green.
- **The Ironpeaks' tiles** (156-163, 2026-12-13: the third zone added to the world four times as wide, mountains that are
  worked, three terraces under a cold overcast; plans/mmo-bigger-world-zone-ironpeaks.md), drawn to the sprite quality pass's
  kits and judged in the atlas, the tile gallery's *the ironpeaks* scene and the game. Adding them moved nothing: the 156
  columns before them and the rock's pieces after them are the same pixels as the last commit's atlas, and no name of the
  module's is bound twice (`IRON` is the iron fence's colour already: its colours are all `PEAK_*`). What reads from a screen
  away is the iron grey and near-black slag, the rust, the pines' dark green and the forges' orange.
  - **`slag`** (156) is the slag heaps' floor, the furnaces' clinker, near black gone grey-brown to its edge, a lay of rust
    over it and lumps of clinker lying in it, a rusted bolt on one variant and a glassy cinder on another, as quiet as gravel.
    It has a layer of its own (`GroundEdges`), over the dirt's and under the path's, with a low riser of clinker.
    **`needles`** (157) is a detail of the dirt (`detailOf`, the dirt's colour to its edge): drifts of fallen needles, a
    rusty brown lay with needles lying every way over it, a cone on two variants.
  - **`fir`** (158), a prop on grass: a dark green spruce, the snowy fir's drawing (`_pine`'s tiers, `_spruce`) with no snow
    and a darker, bluer green: a tall one, a broad one, a pair, one a storm snapped, its stub splintered pale. `pine` is the
    Tundra's snowy fir, and stood in a land with no snow it was one.
  - **`hexstone`** (159), the giants' causeway's floor: the tops of basalt columns, three across a cell along world x and four
    rows down it, each row half a column along from the last (`_hex_corners`: each top the cell of the lattice its neighbours
    leave it), so a column at a cell's edge runs on into the next and is the same in all four variants, its tone by where it
    lies in the lattice, as the cobbles' setts are; each top lit along its far edges and shaded along its near ones in joints
    a step darker. A paving with a layer of its own (over the boards: `GroundEdgesTest`'s `paved`), whatever grows spilling
    over its edge, and a riser of dark column faces.
  - **`forge`** (160), a prop on cobbles drawn a tenth bigger: a smith's forge of grey stone, its fire's mouth on the face the
    camera sees, a hood and a chimney stub smoking, the bellows; a smelter of brick in iron bands, iron running white-hot from
    its tap into a mould; a charcoal clamp of turf, smoking, a vent in it glowing, split logs by it; an open hearth with its
    fire, the tongs and a hammer on its edge and a bucket by it. What burns is drawn after the ring with its warmth; the game
    lights the ground round it a forge's orange, flickering (`TerrainPainter`).
  - **`anvil`** (161), a prop on cobbles: an anvil on its block of oak with the hammer on its face and a horseshoe cooling on
    the block; a quench trough of stone, its water dark, the tongs standing in it, steam off it; a grindstone in its frame; a
    rack of horseshoes and tongs.
  - **`scrap`** (162), a prop on slag drawn a twentieth bigger: rusted iron, orange and brown, the old grey showing through: a
    boiler on its side in its hoops, its seam burst; a heap of girders; a great cogwheel leaning, a tooth broken; a rail bent
    up out of the slag over two sleepers, a spoked wheel against it. No cart: the forge vale's Runaway Cart is a mob.
  - **`derrick`** (163), a prop on gravel, the tallest a cell allows: a timber derrick, its boom and a block of cut stone
    hanging from its hook, a winch at its foot; a stack of cut blocks with the chisel's marks; a great block half split, iron
    wedges along the split; a windlass with its rope wound on.
- **The Reef's tiles** (164-171, 2026-12-13: the fourth and last zone added to the world four times as wide, the sea's floor
  at the lowest tide there ever was, in full daylight; plans/mmo-bigger-world-zone-reef.md), drawn to the sprite quality
  pass's kits and judged in the atlas, the tile gallery's *the reef* scene and the game. Adding them moved nothing: the 164
  columns before them and the rock's pieces after them are the same pixels as the last commit's atlas, and no name of the
  module's is bound twice (`CORAL`, `SAND` and `SHELL` are other tiles' already: its colours are all `REEF_*`, its helpers
  `_reef_*`, `_coral_bit`, `_weed_strand`, `_kelp_blade` and `_kelp_stem`). What reads from a screen away is the pearl
  ground, the turquoise of the mosaics, the coral's pink and the kelp's brown-green.
  - **`seabed`** (164) is the Reef's floor, the sea's bed dried pale, a pearl sand to its edge, cooler and paler than the
    beach's sand, the water's ripple marks set in it (`_wind_ripple`), a small pale shell on one variant and a pebble on
    another, as quiet as sand. It has a layer of its own (`GroundEdges`), over the sand's and under the dune's, with a low
    riser. **`coral_sand`** (165) and **`wrack`** (166) are details of it (`detailOf`, its colour to its edge): drifts of
    pink grit with broken twigs of coral lying on them, a starfish now and then; and weed the tide stranded, ribbons of the
    kelp's brown-green with gold bladders on them, which is also every shore's strand (the biome's `coast`).
  - **`mosaic`** (167), the drowned city's paving: tesserae eight to a side of the cell along the world's axes, each its own
    tone by where it lies (the same in all four variants, so a floor of it is one floor), in panels bordered in pearl along
    two sides of the cell, a ring of coral pink round a pearl heart in each, the rest the sea's turquoise; barnacles on one
    variant, a tessera cracked on another, a drift of sand over a corner on a third. A paving with a layer of its own (over
    the hexstone: `GroundEdgesTest`'s `paved`), whatever grows spilling over its edge, the seabed's sand over it.
  - **`coral_tree`** (168), a prop on seabed drawn a tenth bigger: branching coral standing as a tree, a great staghorn in
    coral pink its tips paler (`_reef_branches`, forks of knobbly `Limb`s), a tall orange sea fan with a mesh of veins, a
    violet table coral in three tiers of plates with ragged pale rims and pores in rows on a foot of branches, and a tree of
    pearl-white coral its tips pink. A table coral's first drawing, one plate on a stalk, was a violet mushroom: tiers and a
    branching foot make it coral.
  - **`kelp`** (169), a prop on seabed that sways with the wind as a tree does (`Wind.swayOf`, 3.8): stalks from a
    holdfast, broad ruffled blades drooping off them by turns (`_kelp_blade`: a ribbon rising then drooping, its edges
    rippled, lit along its upper edge), a gold bladder at each blade's root and a frond at the top. Its first drawing, short
    stiff leaves off thin stalks, was bamboo: the blades are long, broad and drooping, and the stalks thick.
  - **`wreck`** (170), a prop on seabed: a hull's ribs standing out of the sand along its half-buried keel, one broken short;
    a broken bow lying on its side with its bowsprit and a carved figurehead; an anchor driven into the sand, its chain
    trailing, by a cannon lying on its side; a sea chest burst open and empty, its lid off, between two barrels. Barnacles
    (`_reef_barnacles`) and weed on all of them. The chest is scenery and looks it (open, empty, broken), nothing like the
    MMO's chest of gold.
  - **`shell_lamp`** (171), the Reef's lamp, a prop on seabed drawn a tenth bigger: a great conch lit from inside on a post of
    driftwood, its mouth glowing; glowing anemones on a rock; a ship's lantern hung from a mast's stump; a pearl glowing in
    an open shell on a plinth of marble. What glows is drawn after the ring with its warmth; the game lights the ground round
    it a pearly pink (`TerrainPainter`): the land's light and its roads'.
- **Rock that stands in masses** (`cliff_art.py`, which `generate_tiles.py` runs; `Cliffs` in
  common/model; render/CLAUDE.md, *A mass of rock is one rounded solid*). The mountain, the cliff, the
  mesa, basalt and ice, and the two walls of built stone (`wall` and `crypt`), are not drawn a cube a
  cell. A cube a cell made of every range, rim and mausoleum a flat slab with a staircase for an
  outline, which beside the round trees and the ground's soft inked edges was the old blocky look. A
  mass of one is drawn as a single rounded solid instead, its outline run the way the ground's edges
  are (where a bilinear blend of the cells' "rock here" is one half: a straight run stays straight, a
  corner is rounded, a staircase becomes a curve), and the natural ones rise in levels toward their
  middle with pines, boulders and cacti standing on their tops (`Cliffs`).
  - **The pieces.** A cell is four quarters, one at each corner of its diamond, and what a quarter
    shows depends only on the three cells that meet it at that corner: six cases (a rounded corner, a
    straight edge either way, an edge that turns outward and fills the open cell's corner either
    way, all top) for each of four corners, a frame each, six columns of four rows; a seventh column
    is the whole top of a cell with rock all round it, four variants. Seven columns a look, in
    `cliff_art.LOOKS`' order, after the tiles' own columns: the mountain's rock and its snow (a
    mountain's higher levels), the cliff, the mesa, basalt, ice, the wall, the crypt. Which tile has
    which look is said in three places that must agree: `CLIFF_TILES` here, `cliff_art.TILE_LOOKS`
    (for the gallery), and `Cliffs.looksById`; a look's `height` here is twice its `Cliffs.heights`
    (`CliffsTest` holds the atlas to them, and every piece to its own half of the cell).
  - **A tile's own column is one cell of its rock alone and square**, cut to a block's outline
    (`render_block`): what the map editor stands in a cell. The game and the menus' map pictures
    draw the pieces; this gallery does too (`cliff_art.draw_rock`, its levels simply two cells in from
    an edge, where the game's wander).
  - **How a piece is drawn.** A pixel column at a time: the ground points under the column that
    are in the rock (the blend of the nine cells the piece knows of, those it doesn't taken as
    open, which is the least rock there can be), and for each pixel the lowest of them within the
    look's height below it: the top if it is the whole height down, else the face that far above
    its foot, painted by `Look.wall_colour` (how far below the top's edge, how far above the foot,
    where across the cell, and which of three ways the face is turned, from the blend's slope at
    its foot). The line round the silhouette is what is covered less what is covered well inside
    it. Supersampled 3x and resampled down.
  - **A piece keeps to its own quarter's column**, with its half of a fillet (the rock filling an
    open cell's corner, shared between the two cells beside it), and runs on 3 pixels under the
    pieces drawn after it, which are the ones below it on the screen. That is what lets a mass be
    drawn a cell at a time among the players and still be one solid without a seam.
  - **A cut between two pieces is hard and on the pieces' own line; only the silhouette is soft.**
    Every pixel the solid covers is painted, the piece's own or not, the picture resampled with its
    colour weighted by its cover, and then cut to the pixels most of whose rock is the piece's own.
    Resampled as an ordinary picture with soft cuts, every cut mixed the rock's colour with clear
    black and a mass was crossed by a grid of faint lines; a whole top painted on a clear cell
    carried the same line 8 pixels outside its diamond (it is painted on a cell filled with its own
    colour now).
  - **A piece never runs back over one drawn before it.** Each cut was first grown a pixel all
    round, to keep the silhouette's soft edge. But past its own quarter a piece only knows the least
    rock there can be, so the pixel it drew over the piece before it was a face turned another way,
    its foot a little higher: a line a pixel wide, lighter or darker, down every wall at every
    cell, and a tick in the foot's line. A piece runs on only under what is drawn after it, which
    covers whatever it guessed.
  - **What crosses a face comes round with the cell** (40 pixels: a band's wander, a lip's lobes,
    the stones, the courses), so a face runs on from one cell's pieces to the next's; what is up
    and down it is measured from its top or its foot.
  - **What each face is, and what was tried** (redrawn 2026-12-10; before it, the faces were the
    plainer kin of what follows). A mountain's is **slabs** (`Facets`, `FacetedRock`): a Voronoi of
    a few seeds a cell, two slabs across it and a break across each at a different height, each slab's
    top a lit ledge, its left edge lit, its underside and right edge in shade, its right plane a step
    darker than its left, a dark crack between two, and the lower third of the face a step darker,
    away from the sky. Before it a few big round stones (`piled`, a cobbled look); strata alone were
    a layer cake; courses of blocks a built wall; buttresses a retaining wall. Small chunks (three
    rows of them, or three slabs a cell drawn tall) were a crazy paving or a field of crystals in a
    mass; snow on every slab's ledge was white dashes in a lattice, so the peaks' slate carries its
    snow only in its deep, lobed lip (in blue shade where it turns under). A mesa's is **beds**: five,
    of different thickness and tone, each bed's foot a lit ledge standing over the bed under it,
    which lies in its shade a few pixels down, the ledges' edges hanging in lobes: joints up a bed
    made it plaid, or brickwork. A cliff's is soil in beds with three stones set in it (each lit
    round its upper left and in shade round its lower right, a dark rim round it) and two roots
    hanging out from under **the turf's lip, in the top's own green**, two big round lobes and two
    small a cell, a blade of grass hanging in each notch, a band of the lip's darker green where it
    turns under and an ink line round its feet. Basalt's is **columns, three to a cell**, each a
    prism lit down its left face and in shade down its right with a bright arris between them, dark
    between two columns, a break across each at a different height, their heads at different
    heights (four to a cell were thin lines at the MMO's zoom). Ice's is clear blue going deep and
    bluer toward its foot, frost under the snow, a broad streak of shine and a thin one across it, a
    fracture caught inside, and icicles hanging off the snow's lip. **The two built walls are
    masoned** (`Masoned`): courses of stones of mixed lengths cut at places that come round with the
    cell, each stone a tone of its own, lit along its top and its left, in shade along its foot and
    its right, mortar between; the wall's sandstone under a coping lit along its edge, the crypt's
    big blocks under moss that hangs in drips, moss in its upper joints and on two stones, a crack
    through one, damp at its foot. A lip (snow, grass, moss, a wall's coping) hangs over the face and
    shades it.
  - **A face's colour is worked out once a look** (`render_solid`'s memo, by where across the cell,
    how far above the foot and which way it faces: everything across a face comes round every 40
    pixels), so a face may be as costly a function as it likes: the eight looks draw in four seconds.
  - **A whole top is dressed as a ground is** (its `tops`, drawn at the ground's height with
    generate_tiles' ground kit, `spots`, `_lays`, `_crackline`, `_clump`, and raised to the top by
    `render_top`): lays a few levels off its tone, and **one cell in four** with something on it, a
    crack, a stone poking through the snow, an ice window, a cushion of moss (a grass cliff's top is
    a meadow's turf, its clumps of grass with their shadows). A pebble or a hexagon on most cells was
    a lattice of dots over a plateau, and a cluster of column heads a lattice of blobs. The pieces'
    tops stay their flat colour, lit along their front edge (`top_rim`, a bevel four pixels deep).
  - **A built wall's walk is laid in the cell's own coordinates** (`top_at`, `has_top`): slabs two a
    cell each way, each course half a slab along from the last, worked out for every pixel of a
    piece's top and of a whole top from where on the cell it lies, so the two meet as one walk; the
    crypt's joints have moss in them.
  - **A new rock or wall**: a `Look` (its colours, height, face and lip, what lies on its whole
    tops) added to `LOOKS`; its tile in `CLIFF_TILES`, `TILE_LOOKS` and `Cliffs.looksById` (its
    levels, and what stands on them, there), with a `ground` of its own in `Tile.scala`; then
    `cliff_art.py /tmp/cliffs` for a mass of it, the gallery, and the game.
- **A prop a map sets out at even steps picks its variants another way** (`Tile.scattered`, for the
  tombstone, the lantern, a town's props, most of the wilds' and the buildings'): rows of graves every fourth cell were one stone
  repeated, because the usual rule (`Tile.variantAt`) repeats every four cells along a row or a
  column.
- Water and ice have no tile overlay in `TerrainPainter.drawOverlays`: the tiles animate and
  shine on their own. The old glints, ripples and frost needles had never actually been drawn,
  because they were collected only for walkable tiles. Once pools were drawn with the ground they
  turned a sea into static and a frozen pond into flocks of white birds. Lava keeps its overlay
  (a vent blistering and bursting), on about a cell in five: a lake of it is more cells than there
  are overlays to go round, and its tile is calmer for the same reason, slow swirls and one plate of
  crust (two plates and a hot spot a cell were confetti over a lake).
- **A pool that animates has nothing on it that stays put** (2026-12-10). Its four frames are a
  cycle each cell is at its own place in (`TerrainPainter`), and a 4-frame cycle is a second, a frame
  a quarter of a second with no blend between: whatever is in all four frames is on every cell of a
  lake, so a lay on water was a lattice of blots, and whatever moves far between frames flickers. So
  water's and the deep's crests each rise, stand, break and go flat in turn, a crest a step behind
  the last, drifting a pixel a frame, with a glint winking on the lake's first (none on the deep: a
  glint a cell was static; the deep's crests at six tenths of the lake's contrast, a sea calmer than a
  pond. Its projectiles measure 6 points "weaker" in the render audit than over the old deep water,
  whose glints winked between the audit's two captures: render/CLAUDE.md, *Readability audit*); the coolant's swirls drift and curl over their own shade and its bubble
  rises and bursts; and lava's plate of crust has a cycle of its own (its crack dim, glowing, the
  plate broken in two along it, the halves sinking apart), so a lake shows every stage of it at once
  instead of one plate stamped on every cell. The still pools (open space, the black water, the
  cloud) are variants picked by position, and may have lays.
- **Cobbles are setts laid in courses that run on into the next cell** (`_cobble`, 2026-12-10):
  four courses a cell along world x, each half a sett along from the last, a sett crossing a cell's
  edge the same in all four variants (its tone by where it lies in its course) and only the setts
  wholly inside a cell changing with the variant, as a field's rows do. Kept off the cell's edge,
  as they were, each cell's nine stones sat in a margin of mortar, a grid of doubled joints over a
  square; and pale stones in dark mortar were the busiest ground in the game, so the setts are a
  shade under the paving's colour and the mortar only a step under them. They keep the old cobbles'
  mean tone: a step paler, projectiles on them under a bright sky measured 4 points weaker in the
  render audit (and traps under the night's grade stronger). A paving's tile is held to no colour at its edge (`GroundEdgesTest`'s
  `paved`), which is what lets a sett cross it.
- **Judge a change in the gallery, then in the game.** `tile_gallery.py` writes a contact sheet,
  each tile as a patch in a field (seams and grids show up here; a patch of rock is drawn as the
  game draws a mass of it), little scenes with characters
  in them for scale, a town, the wilds (each detail ground in swathes over its plain ground, a
  farm's fields, each biome's props), the buildings (a street of doors, three rooms inside), and
  optionally a window of a real map. The engine's grade still changes
  everything, so finish with `render_bench -- --map=... --at=x,y --screenshot=out.png`.
- `TileTest` checks the atlas has a column for every tile and draws each as its form says (a
  ground tile covers its diamond, a prop leaves its ground showing), and that a counter reaches the
  end of its cell with nothing of its own past it.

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
without one among the lobbies' maps: the sky's (Cloudrunner, Windwalker, Stormcaller, Harpy, Griffin,
Valkyrie, whose ground the MMO's world has since 2026-11-27: the Aerie, design/mmo.md), the swamp's
(Mudslinger, Hydra, Plague Doctor; `marsh`, `moss` and `thorns` are drawn and unused), the
castle's (the medieval dozen; `wall`, `cobblestone` and `stone` are there) and Greek myth's.

- **A map's cells are written one of two ways, and read and written by one pair of functions**
  (2026-12-11, plans/mmo-bigger-world-1-maps.md). A map's file has one layer, every cell of it: a
  **`grid`**, a row a string of tile ids with spaces between (what the map editor saves, and what the
  lobbies' maps, the buildings' insides and the adventures' halls are: two and a half bytes a cell, which
  on a small map is nothing and can be read by eye), or, a zone of the MMO's world, **`packed`**: every
  cell row by row from the top, a tile's id a byte, deflated (zlib) and written as base64 in one string,
  about a ninth of a byte a cell. A zone was 1.5 to 2.2 MB as a grid and is 75 to 135 KB packed (`worlds/`
  went from 48 MB to 3.7, the world's whole file gone with it: below); at four times its width a grid
  would be 22 to 28 MB a zone and the game's loader a second and a third reading one, where packed it is
  about a megabyte and an eighth of a second. **Every script that reads a map's file or writes one goes
  through `map_audit.cells_of` and `layer_of`** (`load` and `save` for a file; the generators, the
  insides' and halls', `realm_compare.py`, `tile_gallery.py --map`, `tile_zone.py`), so nothing else
  knows there are two; the game reads either (`WorldLoader.parseLayer`), and **refuses a map with a cell
  that is no tile, or a packed layer that isn't exactly the map's cells**, where an unknown id used to
  load as grass and say nothing. A tile's id must fit a byte to be packed (140 of them today; `layer_of`
  refuses one past 255 and says why: a 257th tile needs a wider cell there and in `WorldLoader.readPacked`).
  The bytes a zone packs to are zlib's, so two machines with different zlibs may write the same zone as
  different files: `realm_compare.py` compares cells, and says "the same map, written differently". (The
  three pythons on the machine these were made on, 3.9, 3.12 and 3.13, all pack with the system's zlib
  1.2.12, to the same bytes.) The map editor opens a packed map and saves it as a grid.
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
- **The audit looks at a map a row at a time** (2026-12-11, plans/mmo-bigger-world-4-generator.md). A set of
  a map's cells (its open ground, the spine, the roomy ground, the lanes, what a walk reaches) is a list of
  ints, one a row, bit x of row y the cell (`map_audit.bits_of`; `Cells`, which answers as the set of pairs
  it stands for: `(x, y) in audit.roomy`). The cells with a block of open ground round them are an AND of
  the rows above and below and of a row shifted against itself (`shrink`), what is within a step of a set an
  OR (`grow`), a walk a row filled a run at a time (`flood`: adding a run's seeds to the run carries through
  it from the lowest of them to its top, and the same on the row turned end for end fills it down), the
  pieces of a set a walk from each cell not yet taken (`pieces_of`), the props that stand alone a count of
  each cell's neighbours two bits deep (`_lone`), and how far every cell is from the nearest of a set a ring
  at a time (`rings`: rows of bytes). It was a tuple and a set's entry a cell: the audit of every map in
  `worlds/` took 43 seconds and takes one, and a zone's block of the MMO's world held 550 MB while it was
  audited where the whole of its making now holds a hundred. **What it says is what it said**: every map in
  `worlds/` line for line, everything an `Audit` knows and each fill cell for cell on 1,184 maps made at
  random to have faults (`plans/mmo-bigger-world-tools/audit_same.py`, which holds the tree's to the one
  before it), every picture any of the tools draws pixel for pixel (280 of them), and the generators' maps
  byte for byte (`scripts/realm_same.sh`: *The MMO's world*). Two things it no longer does. Of two pieces as
  big, the first was whichever a set of pairs happened to hand over; it is the one whose first cell comes
  first, a row at a time from the top (it matters only where two pieces a fill takes touch corner to corner:
  in no map made, in five of a thousand made at random). And a piece of ground at the map's edge read the
  cell past it (the far side of the map, by a list's negative index, or an `IndexError`); a cell past the
  edge is nobody's cover now. Every map there is has a rim of cover.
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
  Snow and embers are the only weather drawn. `space` and `ocean` are as they were; `cityscape`, which no map
  uses, is the MMO's Metropolis at night in the rain since 2026-11-28 (client/render/CLAUDE.md, *Grading*).
  See client/render/CLAUDE.md, *Grading*, for how each is graded.

## The MMO's world

`scripts/generate_realm.py` makes The Realm, the MMO's world (design/mmo.md): 17,340 cells by 8,700,
eighteen zones on a grid of blocks 2,880 cells across (four times what they were until 2026-12-11, 720: *The
scale*, below; a zone's layout is still written in the cells of a block 720 across), six columns
by three rows since the Carnival began a sixth east of the Metropolis, 2026-12-12 (every cell of the five a zone since the
Arcanum took the one south of the Metropolis, the same day; the sixth's north cell the Ironpeaks and its south cell the Reef
since 2026-12-13, so every cell of the grid is a zone: a grid that grows as zones are added, a cell of it
the sea until its zone comes: *The grid*, below),
each a shape of its own laid out by hand with its region somewhere in it, a border along every line
between two blocks with a gatehouse where each road crosses it, and the sea round it all. It
writes the world as its zones, a map each (`worlds/realm/<zone>.json`, below), which are what is
played: a zone is a block (and what its map shows of the blocks beside it), and the world is the
zones side by side. **No file is the whole world** (2026-12-11, plans/mmo-bigger-world-1-maps.md):
`worlds/the_realm.json` was, 22 MB of it, until then; nothing played it, the tests that read it now
read the zones, and at four times the zones' width it would have been 340 MB and wider than a map may
be. The generator keeps each block's cells as its process handed them back, deflated, and never the world
whole (`World`: each zone's apron is cut from the blocks beside it), and `--preview` still draws it (`the_realm.png`); **each zone's file says where its map lies in it**
(`origin`: its map's corner, in the generator's own cells, which never move as zones are added, so the
Aerie's is (-720, 0)), which is what lines two zones up (`map_audit.world_origin`, `pair_problems`;
`WorldMapsTest` holds each to the registry's grid by it, and every cell of a zone's apron to the own
ground of the zone that lies there), and what a map of the whole world would be laid out by when one is
wanted. None of it is a lobby's map (not in `WorldRegistry`'s list) or symmetric, but all of it
is held to the same rules as every map (`WorldMapsTest`). `--preview` and `--plan` take Homebrew's
python3 (Pillow); `--out <dir>` writes the zones there (`<dir>/realm/`) instead of `worlds/`.

- **The grid** (2026-11-27, plans/mmo-zones-1-groundwork.md): it is what `REGIONS` says it is, from
  the least `col` among its zones to the most and the same of `row` (`regrid`: `COLS`, `ROWS`, and the
  world's box, `X0` to `X1` and `Y0` to `Y1`, the blocks and the sea's margin round them), and a cell no
  zone has is empty: the sea. **The generator's own coordinates never move**: the Tundra's block begins at
  `MARGIN` whatever is added, and a block of column -1 at `MARGIN - BLOCK`, below nought, so every noise
  and hash the nine read is the one they always read (`Noise.at` floors, which is what `int()` was for
  every cell of theirs; every clamp and box is the world's, not nought to a size). A line between two
  columns or rows is at `line_after(i)`, and its border's noise is seeded by its number in `LINE_K` (the
  nine's four keep 0 and 1 each way; the line west of the Tundra's column is 2 and east of the
  Archipelago's 3; east of the Metropolis's, a sixth column's, 4, written 2026-12-12 before any zone used it, and the
  Carnival's border with the Metropolis the first to;
  a fourth row's would need its own, written down before using it). A zone's cell seeds
  what is hashed by zone (`cell_seed`: `col * 3 + row`, the nine's 0 to 8, -3 to -1 in column -1, 9 to
  11 in column 3, the empty cell south of the Metropolis's 11 among them, and 12 to 14 in a sixth column; a fourth
  row would meet the next column's). **Each side of a block is a border or the
  world's edge** (`zone_beyond`, `span_of`): a border where a zone is past it (and an apron in the zone's
  map), and where none is, whether the grid ends there or the cell is empty, the sea's margin (`MARGIN`
  more cells), no border and no apron, and the sea round the world measured to that side (`lay_shape`).
  A border's half runs the length of its block's side, into its margins of sea. Where two zones' margins
  meet at an empty cell's corner, each zone's map has its own and the world as the generator holds it
  (what a third zone's apron there is cut from) the first zone's in `REGIONS` (`World.box`, `zone_json`);
  `WorldMapsTest` holds every cell of a zone's apron to the own ground of the zone that lies there, the
  first of them in the registry's order where two do. Two zones side by side may begin at different places along their line (one with a margin at an
  end of it, the other a border), so their gates are lined up in the world's cells
  (`map_audit.pair_problems`, given each zone's origin, which `map_audit.py` reads from each zone's own
  file, `world_origin`). **A way to a gate `GATES` hasn't got is left out**
  (`Plan.left_out`, and a note in the zone's line): a zone's layout names every gate it will have, and
  `GATES` has a row once both its zones are in `REGIONS`; the zone's other ways keep their sway (their
  place in the layout's list seeds it). The world's picture (`--preview`) is drawn with its least cell at nought;
  a zone's `origin` is in the generator's own cells, where the Tundra's block begins at `MARGIN` whatever is added.
- **Adding a zone changes more than it**: the old neighbour it is beside changes throughout (its block
  begins somewhere else once its margin there is a border, and its places, camps, chest's spots and wild
  givers are hashed on its own coordinates), and every zone whose apron shows that neighbour changes in
  its apron, while its own ground stays as it was. **Compare two runs with `realm_compare.py`**, which
  says of each zone whether it is the same byte for byte, else what of its own ground and its lists
  changed, how many cells of its apron, and whether its own ground lies somewhere else in the world (its
  `origin`; the same cells and lists in a file that differs, a grid against a packed layer, is "the same map,
  written differently"):
  ```bash
  python3 scripts/generate_realm.py --out /tmp/before && python3 scripts/generate_interiors.py --out /tmp/before
  # ...the change, then the same into /tmp/after
  python3 scripts/realm_compare.py /tmp/before /tmp/after
  ```
- **Trying a zone out before it is one** (a scratch zone: how the grid's rules were proved, 2026-11-27).
  A script in a scratch folder adds the rows to the module before it plans anything, and forks the
  blocks' processes from itself, so nothing in the repo is touched; then `--plan`, a full run into a
  scratch folder with `--preview`, `realm_compare.py` against a run of the tree, and the script deleted:
  ```python
  import multiprocessing, sys
  sys.path.insert(0, "<repo>/scripts")
  import generate_realm as gr, realm_places as places
  gr.REGIONS.append(dict(key="westmark", make=places.acropolis, col=-1, row=1, R=places.ACROPOLIS_R, rim=8,
                         sky="sky", gate=gr.STONE, half=4, biome="olive", mob=("MarbleColossus", 2)))
  gr.ZONES["westmark"] = dict(city=(420, 360), ways=("north", "east", "south", "west"), barrier="range",
      lobes=(("meadows", 420, 360, 205), ("groves", 160, 180, 120), ("hills", 180, 560, 120)),
      seas=((0, 0, 0, 720, 50),), rivers=(),
      roads=((("city", "east"), ("gate", "east")), (("city", "north"), ("gate", "north"))),   # north: left out
      trails=((("city", "west"), (250, 330), (160, 180)), ((250, 400), (180, 560))))
  gr.GATES += (("westmark", "necropolis", 440),)
  gr.GIVERS["westmark"] = (("thalia", "town"), ("melissa", "town"), ("unitseven", "town"), ("theron", "hills"))
  gr.CAMPS_PER_10K["westmark"] = 1.6
  gr.regrid()                                    # what follows from REGIONS: by key, by cell, the grid
  if __name__ == "__main__":
      multiprocessing.set_start_method("fork")   # the blocks' processes see the rows added
      gr.main()                                  # python3 that.py --plan <dir>, or --out <dir> --preview <dir>
  ```
  Borrowing a town that has its doors (the Acropolis's, the Citadel's) keeps the town's checks happy:
  its doors lead to insides nobody made, which the check passes over. Two scratch zones (that one, and
  one at column 3, row 0 east of the Archipelago, with a road through its coves to the gate) were made,
  looked at and taken out again: each with its pass, gatehouse and blend toward its neighbour, the
  Necropolis and the Archipelago with a border, a pass and a gatehouse where their margin of sea was, the
  Tundra, the Cinderlands, the Wildwood and the Colony the same on their own ground and changed only in
  their aprons, the Citadel, the Dunes and the Acropolis byte for byte.
  **At four times the width, and a sixth column** (2026-12-12, plans/mmo-bigger-world-7-zones-groundwork.md): a
  scratch zone is proved at the world's own scale, since at a scale of one the fourteen's own layouts, drawn for four,
  fail 33 of the generator's checks. Two were made the same way, `southmark` in the empty cell (3, 2) and `eastmark` at
  (4, 1), each the Acropolis's REGIONS row, GIVERS and CAMPS_PER_10K under its own key and the Acropolis's layout
  (southmark's as it is: its north and west roads meet its two neighbours' gates and its seas are where the world's edge
  is; eastmark's with the north road ending in the meadows' head as a trail), with **no wonders** (a wonder is its own
  zone's: the Acropolis's two in a second zone are "acropolis's", a problem), and the old neighbours' roads to the new
  gates a zone's agent would write (the Metropolis's south street on to its gate, its last row of docks and its east
  column of the reactor park brought to 708, twelve of the layout's cells off the line; its east gate on the street
  across the sixth row, 570, since at the east street's end, 385, the pass went through the Sun Engine; the Acropolis's
  east sea, `(720, 0, 720, 720, 60)`, given up for a road east to its gate at 330). `--plan` is 40 seconds for sixteen
  zones with `--jobs 2`; the world of sixteen with `--preview` nine minutes (17,340 cells by 8,700) and no problem;
  `realm_compare.py worlds <scratch>` (the tree's `worlds/` is the committed generator's, byte for byte) said: the
  Metropolis and the Acropolis made again (their own ground 2,880 where their margin of sea was, their gates, camps and
  chests' spots where their own hash now puts them), the Colony, the Shogunate and the Dunes the same on their own
  ground and changed only in their aprons (10,499, 1,478 and 78 cells), the nine others byte for byte. The script is
  plans/mmo-bigger-world-tools/sixth_column.py (git-ignored, as plans/ is).
- **A zone is laid out by hand** (`ZONES`, a table a zone, in the cells of its block from the block's
  corner; design/mmo.md, *The world*, says what each is): where its region stands (`city`) and which
  sides of it have a way in (`ways`); **its lobes**, rounds `(land, x, y, r)` and lengths
  `(land, x1, y1, x2, y2, r)` of ground, and rectangles `("rect", land, x1, y1, x2, y2)`, a cell's depth in one
  its distance in from the nearest side (`rect_depth`), each one of its biome's lands, which together are its shape;
  what the rest of its block is (`barrier`: the range that closes its biome in, or the sea; `seas`,
  where it is the sea in a zone closed in by ranges; `lakes`, water or lava cut out of the ground;
  `ridges`, shapes as a lobe's that are the range standing in the zone's ground: a wood in the
  Citadel's fields, a mesa out in the Dunes' sand sea, a stand of crags on the Tundra's snow, each walled
  as its biome's border is, stopping a walk and a shot, with a cut through it for any way drawn across
  it; 2026-12-11, for a lobe that at four times the width was a plain round a thousand cells across);
  its roads, trails and rivers, each through its points, with `("city", side)` for where a way in
  comes out and `("gate", side)` for the mouth of a gate's pass. `GATES` says how far along its line
  each of the twenty-five roads crosses. **A zone laid out square** (`straight`, the Metropolis's: blocks of
  rectangles on canals) has none of a shape's wander: no `LAND_WARP` or `COAST_ROUGH`, no patches along the
  line between two lands, its roads and trails straight lines between their points turning square at each
  (`polyline`), its quays (`coast`) exactly `SHORE` cells wide and its shallows exactly `SHALLOWS`; its passes
  still wind, and the blend toward the next zone is as anywhere. **`--plan <dir>` draws a layout in seconds** (`plan_block`: each
  land a colour, the range dark, water blue, the ways, the passes, and what each land comes to in
  cells; `world_plan.png`, the nine side by side), which is what a layout is worked on by; then
  `--only <zone> --preview`, a quarter of a minute, for what the block makes of it (`--only` makes a zone
  with the sea for an apron wherever the zone beside it wasn't made: compare full runs). What drawing
  the nine taught:
  - **A zone reads as a shape by its water and by what is missing**: a bay, a lake in the middle, a
    caldera, straits, a range between two arms. Lobes that only overlap into one blob are the old box
    with a ragged edge.
  - **A lobe's radius is what the land comes to**: under sixty and the outline's wandering (22 cells
    either way) eats it; a land wants 30,000 cells and more for its camps (55 apart) to be several.
  - **Ground a way doesn't reach is no ground** (`lay_shape` drowns an islet the wandering cut off,
    and a pocket in a range is the range's): every lobe has a road or a trail into it.
  - A gate's pass is 64 to 72 cells of range from its line: a region nearer its border than 150 has
    its road turn hard into the pass. A way kept clear of a line by a hundred cells is never walled
    in by the line's own range.
  **What laying the fourteen out four times as wide taught** (2026-12-11, plans/mmo-bigger-world-5-world.md;
  the tools are in `plans/mmo-bigger-world-tools/layout/`, with a README):
  - **Where a zone's feel is the grain of its shape, write the grain small and more of it.** Everything of a
    layout is multiplied, a radius too: a channel of the Tangle's written 24 wide is 200 cells of water
    nothing is shot across, and a boardwalk of the Archipelago's 700 cells of plank. A channel is written 6 to
    8 (and there are eight islands and banks), a canal 10 (forty-nine blocks), an island 36 to 48 with 14 to
    22 between it and the next (thirty of them), the Aerie's arm 40 either side of its middle with 14 of cloud
    to the next winding. A part of a cell is fine (`6.5`). What a zone's shape is *made of* is not grain: the
    Wildwood's lake and the Cinderlands' caldera are a thousand cells across, and are what they were.
  - **The outline wanders eighty cells either way at four** (`LAND_WARP` and its slower wander), so a gap
    written 13 wide (52 cells) between two lobes closes or doubles: a strait a bridge crosses wants 18 to 22
    written, and measuring (`bridges.py`: the Shogunate's three were 130, 121 and 111 cells with their horns'
    tips 21 apart as written, 88, 72 and 46 with them 13 apart, and all three closed at the first try, where
    another noise fell). An island under 35 round may be eaten.
  - **A walk is not a length.** A step straight across the screen (a cell each way with opposite signs, north-east
    or south-west on the map) takes two intervals, a step along the other diagonal one: a road that runs
    north-east costs its two legs added, one that runs south-east the longer of them. So a road is made a
    minute longer by a point 100 to 125 of the layout's cells aside of its straight line, either side (it
    adds the sideways distance, once), and a gate moved along its border helps the zone on one side of it and
    not the other. `planwalk.py` says the walk by road in seconds, before anything is made.
  - **A lobe that is a plain round wants something standing in it**: `ridges` (a wood, a mesa, a stand of
    crags) where its far ground would have been, a lake, and its roads swung so no quarter of it is a road's
    width from nothing. A ridge at a lobe's rim only notches its outline.
  - **A land half trees is walked twice as far as it is wide** (the Tangle's canopy, the Cinderlands' burnt
    forest, the Hollow's russet wood, the Shogunate's bamboo): its glades are shut in by its woods, and a trail
    is what joins them (nothing grows within six cells of a trail's middle). The plan's measure, which knows
    no woods, said 300 where the made zone said 600. Lay a trail down each flank of such a land, then make the
    zone and ask `far.py` where the pockets are: the last few are a glade each, and the trail has to end *in*
    it (a trail ending twelve cells short of the Tangle's last one left it 405 cells away). Each trail added
    moves the places and woods hashed round it, so measure again after each.
  - **A river walked on is ground** (the Dunes' wadi, the Colony's wash, the Tundra's ice): where it ran on
    through the range to the block's edge it was a gorge of open ground a thousand cells from any way. The
    wadi ends inside the zone's lobes now.
  - **A wonder in the water is put by its shore a cell at a time** (`fine.py`: its canvas over the shape):
    which way its pier, causeway or quay runs is its canvas's (the Kraken's Reach's pier runs west from its
    shore end, the Sea Gate's west from its court, the Titan's causeway south-east from its island, the
    Colossus's quay faces south-east, the Moon Lotus's boardwalk lands east, the Drifting Isles hang north-west
    of their terrace), so it wants a shore that faces the other way, and a spur that ends three of the
    layout's cells short of its disc.
- **A block is made by itself, start to finish** (`Block`, `build_block`), and the fourteen side by side,
  a process each (`--jobs`): four to seven minutes on this eight-core Mac for the world four times as wide (a
  minute a block and 0.85 GB; a quarter of a minute and four seconds a block when a block was 720 across:
  *A block's grids are rows of bytes* and *The scale*, below). Nothing in one depends on another: where the regions stand, each zone's shape and ways,
  where each road crosses a line and how its pass winds (`Plan`) follow from the tables and a few hashes, the noise is the world's (a
  point's value depends only on where it is: `Noise`), and a border is closed but at its gatehouses,
  so each block is audited and opened up alone. `--only citadel,dunes --preview <dir> --out <dir>`
  makes just those, each exactly as the whole run makes it on its own ground, for looking at one while working on it
  (it writes nothing into `worlds/`: the world is one piece, and a zone made alone has the sea for an apron).
- **A block's grids are rows of bytes, and what is asked of every cell is asked of rows of bits** (2026-12-11,
  plans/mmo-bigger-world-4-generator.md: a block four times as wide is nine million cells). A `Block` kept
  fourteen lists of lists, a pointer a cell, and more while a step ran (the shape's fields as lists of floats,
  a walk's rings as lists of pairs, the range's cells as a list and a dict of them), and the audit a set of
  pairs for each thing it knew: a kilobyte a cell, 550 MB a block. Now a grid is a `bytearray` a row
  (`rows_of`: a tile, a flag, which of a few things a cell is), a cell's land its number among the block's lands
  (`Block.lands`, `land_no`: nought for none), the shape's fields and the noises' lattices rows of doubles
  (`array('d')`), and every walk (what the ways reach, the rings out from the water, the range's faces and how
  deep behind one a cell is, how far from a road) `map_audit`'s rows of bits (*Maps*, above: `bits_of`,
  `flood`, `pieces_of`, `rings`, `grow`). A block is four seconds and a hundred megabytes at its peak (91 to
  102 by zone), and the run's own process, which held the world whole, a list a row, to cut the aprons from
  (195 MB of its own, and sixteen times the cells to come), keeps each block's cells deflated and opens the
  few a zone's map needs (`World`: 63 MB).
  **`scripts/realm_same.sh` is the proof that a change to a generator changed nothing**: it makes everything
  again into a scratch folder (the zones, the insides, the halls, and the lobbies' maps, `generate_maps.py
  --out`) and holds each file to the tree's with `cmp`. Run it after any change to a generator, or to
  `map_audit.py`, that is meant to leave the maps as they are (twenty seconds); what follows `--` goes to
  `generate_realm.py` (`scripts/realm_same.sh /tmp/same -- --jobs 2`), and a folder named is kept to look at.
- **The scale** (2026-12-11, plans/mmo-bigger-world-4-generator.md): a zone's layout (`ZONES`, `GATES`) is
  written in the cells of a block 720 across (`LAYOUT`) and laid out `SCALE` times as wide (`BLOCK = LAYOUT *
  SCALE`). **`SCALE` is 4 in the tree** since the world was made again four times as wide (2026-12-11,
  plans/mmo-bigger-world-5-world.md: a block 2,880 cells, and every layout drawn again for that size, *What
  laying the fourteen out four times as wide taught*, below); **`--scale N`** (or `REALM_SCALE=N` in the
  environment) makes a scratch world at another, with `--out`, `--only`, `--plan` or `--check`, never into
  `worlds/` (`set_scale`; the flag sets the environment too, since each block's process reads the module
  afresh). At a scale of one the generator's rules are what they were before there was a scale (it wrote the
  world of 2026-12-10 byte for byte with the layouts of that day), but the layouts are not: they are drawn for
  four, a canal ten of their cells wide and a channel six, and at one they are a toy.
  - **What is multiplied is where things are**: a zone's `city`; its lobes', lakes' and seas' places and
    radii (`shape`); the points of its roads, trails and rivers (`Plan.points`, `Plan.river`: a river's
    point told from the region is that many times as far out from its rim, and one written inside the rim,
    the Citadel's river's ends in its moat, where it is); its wonders' spots (which may be written to a
    part of a cell); a gate's place along its line (`GATES`); and how far a way runs straight out of a
    region's way in, and into a pass's mouth, before it turns (`LEAD`, 26).
  - **What is not is a size of a thing or a reach of the game**: a road's, trail's, bridge's and river's
    width; a pass (its depth, its bends, its court) and its gatehouse; `APRON` and `MARGIN`, and the sea round
    the world's edge; a region and everything in it (its makers are called for a size of their own and never
    see the scale); a place, a plot, a small thing, a wonder's ground; a camp's radius and every distance
    kept from a camp, a spawn point, an arrival, a way, a region's rim or a wonder (`CAMP_APART`,
    `CAMP_FROM_WAYS`, `CAMP_FROM_REGION`, `CHEST_APART`, `CHEST_FROM_WAYS`, `NPC_FROM_REGION`, the curios'
    and their kin: they are the mobs' leashes and reaches and how far a screen shows, and no distance kept
    from a region's rim was ever a share of the block); the steps things are looked for on (`CAMP_STEP`,
    `CHEST_STEP`, `CURIO_STEP`, `STAMP_STEP`, `PLOT_STEP`); and every noise's own size (a drift is as many
    cells across, a wood's clumps as big: `Share`, `Patches` and `Woods` read the threshold a share needs
    off the noise's spread over the same 640 cells whatever the block: over the Citadel's block at four a
    land's drifts and woods cover the share they are asked to within a hundredth, and the patches between
    two lands and of the blend, `Share`, 46.5% where a half is asked, 49.7% at one, a sample 640 cells a side
    being a little off the world's: `plans/mmo-bigger-world-tools/shares_at_scale.py`).
  - **A shape that still wanders at the size** (`SLOW_WARP`, `SLOW_ROUGH`, `slow`). An outline that wanders
    22 cells either way reads as a coast on a lobe 120 across and as a ruled line on one 480 across. Past a
    scale of one the outline and the lines between lands (which wander with it: `LAND_WARP`), the outline's
    roughness (`COAST_ROUGH`), a way's sway (`wander`) and a river's each gain a slower wander on top of the
    one they have, `SCALE` times as long and `SCALE - 1` times as far: at four the outline 60 cells either
    way over 160 and its bights 15 deep and 48 across, a road 15 either way over half a thousand, a river
    as far. None at a scale of one, and a `straight` zone (the Metropolis) gains none. The patches along
    the line between two lands (`LAND_EDGE`) are as wide as they were: the line they lie along is what
    wanders.
  - **A way's curve turns by how far apart its points are** (`smooth_by_chords`, past a scale of one: a
    centripetal Catmull-Rom spline). The plain spline leans a curve at each point by half the way from the
    point before to the point after, which is right while a way's points are about as far apart as each
    other. But the point straight out from a pass's mouth is a few dozen cells from it and the next of a
    road a thousand off in a zone four times as wide: the Citadel's roads at four ran on eighty cells past
    their gates' mouths and came back, their points too far apart on the way to cut them through the range,
    and two gates of four were walled in. So a way's shape at four is not its shape at one four times as
    big, where its points are unevenly spaced. Judge it in `--plan`.
  - **The blend toward the next zone is as deep as the scale's square root** (`BLEND_ACROSS`, 110: `BLEND`
    is 220 at four, 156 at two; its front wanders `BLEND_WARP` as it did). The client's `Gate.BlendCells`
    has to be `BLEND`, and `WorldMapsTest`'s strips go by it: both are the world's next making's to move.
  - **Things by the ground they have.** Camps: `CAMPS_PER_10K` alone (the most a zone could have, sixty,
    went; `CAMPS_FEWEST` and two in every land stay). The chest's spots: a land at a time where the zone has
    the ground (above, *Where a zone's chest of gold may stand*). Places: past a scale of one, as many as
    the zone's ground outside its town comes to at the rate it had on the maps of 2026-12-11
    (`PLACES_PER_100K`, 6.3 to 10.5 to every hundred thousand cells, by zone; `PLACES_PER_100K_NEW` for a
    zone with no number yet), looked for sixteen times as often at four (`WILD_TRIES` for each block of the
    layout's size), and **three of a kind in no round of the zone 700 cells across** (`WILD_KINDS`,
    `WILD_KIND_ACROSS`: a fourth is refused where three of its kind stand within 350 of it) where it was
    three a zone. Curios: a kind's `many` to every 300,000 cells of the ground of the lands it stands in
    (`CURIO_GROUND`: one at the least), where `many` was how many a zone had.
  - **Whatever walked every thing put down so far to keep its distance asks a grid of buckets** (`Near`:
    the camps and the chest's spots, the places of the wilds, the curios standing): a camp was asked of
    each of forty, and of seven hundred by every point of a grid of eighty thousand it is an hour. The
    answers are the walk's (the same things, measured the same).
  - **How long and how much** (2026-12-11, the M4): a zone at four is 56 seconds alone and 65 to 75 with
    three or four beside it, its process 0.85 GB at its most (`BLOCK_MB`: 60 MB and 95 bytes a cell); the
    fourteen are four minutes, four or five at once (seven with `--jobs 2`, which is what a machine with
    half its memory taken has room for), and made twice are the same bytes. **`--jobs` is by the memory there is** when nobody
    says (`jobs_for`: a core each, and no more than four fifths of what the machine has free holds, by
    `vm_stat` or `/proc/meminfo`, half of what is inactive counted): a block over its share is a process in
    swap. The run's own process holds 115 to 131 MB at its most (63 at one): the blocks' cells deflated, and four
    of them open at a time. The zones are 0.9 to 1.7 MB each, packed (17 MB with their insides and halls).
  - **`--plan` is a pixel to `SCALE` cells** (`plan_block`, `Block.shape_cells(step)`): at a scale of one
    the block's own shape, as it was; past it the shape of every `SCALE`-th cell each way, so the picture is
    the size it was and takes the seconds it took (ten for the fourteen at four), with no cuts through the
    range, and whatever of the ground a walk over the picture's own cells doesn't reach from the town in
    dull red (the block will drown it; told to `SCALE` cells, so a neck narrower than that reads as cut).
    `--preview` is a pixel a cell of each zone, 2,880 a side at four, and the world's picture a pixel to
    `SCALE` cells.
  - **A wonder is the size it was, and so is how far it stands from the way that leads to it.** Its spot
    is multiplied with the rest, so a spot is written to a part of a layout's cell (a quarter of one is a
    cell of the map), and its spur ends a few of the map's cells short of its disc, which is two or three
    of the layout's. With the layouts of 2026-12-10 only multiplied, the Frozen Leviathan stood 150 cells
    past the end of its spur and the ones that stand off a shore (the Kraken's Reach, the Sea Gate, the
    Titan's Forge, the Drifting Isles) out at sea, islands no walk reached. Each was laid again for the
    size, the twenty-two on land as far from their ways as they were and **the six that stand in water put
    by the shore they stand off, a cell at a time**: how much of a wonder's disc is water is the measure
    (the Kraken's Reach nine tenths, the Moon Lotus three quarters, the Drifting Isles and the Titan's Forge
    two thirds, the Sea Gate three fifths, the Colossus a third: within a few points of what each was).
- **Six regions are the large maps' arenas**, made by calling `generate_maps.py`'s own generators
  (`tundra()`, `wildwood()`, `archipelago()`, `necropolis()`, `cinderlands()`, `dunes()`) and cut
  out as a disc of the arena and eight cells of its border (`rim`); **the Colony** is
  `the_colony.json`'s deck and ten cells of its open space. A change to a large map's generator
  changes its region here too, next time this is run.
- **Eleven are towns, made in `scripts/realm_places.py`** on its `Canvas` (cells by their offset from
  the middle of what is being built, and the few shapes a town is made of: `rect`, `building`,
  `mass`, `frame`, `disc`, `blob`, `arc`, `ring_of`, `grid_of`), of the town's tiles (*Tile Sprites*,
  above): `citadel()`, the hub, `acropolis()`, `hollow()`, `tangle()`, `aerie()`, `shogunate()`, `metropolis()`, `arcanum()`, `carnival()`, `ironpeaks()` and `reef()` (design/mmo.md, *The world*,
  says what is in each).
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
    --preview <dir>` draws the towns and one of every place in the wilds, with their audits, in a
    few seconds.
  - **What the Hollow's taught** (2026-11-27): its first drawing filled 79 cells and left two chokes.
    A round wall is `d >= R` (with `d > R` a ring of single cells stood inside it), its towers stand
    outward from it (`R + 3.2`, not on it), trees go four or five cells in from the wall, not against it,
    and whatever stands in a quarter keeps five cells from its fence or wall (the castle's wings, the
    churchyard's last row of graves): after that, none filled. Rows of houses are `hollow_row`, a front
    and a run of houses along it with gaps; a door is put on the first house of a row past a given x
    (`door`), so the shop is wherever the old town's third row starts.
  - **What the Tangle's taught** (2026-11-27): a town on water is decks, and every gap between two decks,
    or a deck and its boats, is a choke: its first drawing filled 32 cells. Its four ways run plank
    through the rim to the jungle (narrowed at the rim, they were two cells wide between the trees); a
    deck's boats and crates stand in full rows or stacked in its corners, never a cell or two off its
    edge; a building on a deck has a deck of its own, its door's step on it (the bank's vault behind the
    Great Tree has its own deck, which the plaza's round did not reach); and a lily pool's outline wanders
    less (`blob`'s wobble 0.15) or a notch of it is a choke. After that, none filled.
  - **What the Aerie's taught** (2026-11-27): it filled none from the first, being drawn to the last two's
    rules, and what went wrong was the drawing. A round thing's middle is where the quarter says it is: a
    rotunda written at `y - 80` for a middle at -80 wasn't there at all, which only the preview showed. A
    house in a row is the row's width (widened by two for its door, the Mews' shop left the lanes either side
    of it three wide); a door goes in the house as it is (`x0 + (w - 3) // 2`). And a field of paving is a
    shape, not a quarter: the Landing paved its whole quarter to the rim, ways and all, and is a rounded
    field now, the bare ground round it kept bare by its distance from the field.
  - **What the Shogunate's taught** (2026-11-28): its first drawing filled 56 cells, a choke above the bank
    under the castle's moat and the temple's hall past the ring road; moved and relaid, seven, and then none.
    Its round wall had the Hollow's lesson to learn again (`d > R` stood a single cell inside it on each axis:
    `d >= R`), a door's light and the lantern at the end of its alley were a cell apart (the shop's door moved
    along its house), and a row of stalls ending a cell short of a lantern was a gap of one. And **a town's
    stone is a country's**: the castle stone (`castle`) has battlements and heraldic shields painted on it,
    and as the castle's base and the wall's bastions it made the Shogunate a knight's town; they are `wall`,
    the built stone drawn as a mass, round and plain. Look at a town's walls and gates in the game, not only
    its middle.
  - **What the Metropolis's taught** (2026-11-28): its town filled none from the first, and what went wrong
    was a material. **Steel (and lit glass) is built in pieces**, so it takes no part in the ground's soft
    edges (`GroundEdges`): a cell of it is drawn as itself to its cell's edge, so laid round or in a drift its
    edge is a staircase of cells against whatever is beside it, the old blocky look. The Core's plaza was a disc
    of steel and its ring road a ring of it, and every land had drifts of steel or glass (the reactor park stood
    on steel), and in the game each was a staircase blob: the plaza is a square now, the ring road the asphalt
    itself, the drifts grounds that have layers (flagstones and cobbles in the strip, asphalt over the stacks'
    deck, bare earth in the green belt and the reactor park, which stands on asphalt), a pond's rim stone or
    nothing, and the roads cobbled (steel winding down a pass was the same staircase). Steel is laid only
    square to the grid: a quay, a bridge, a court, a plot's pavement, a pad. And no drift of the Shogunate's
    own grounds (gravel, petals, moss, snow): `WorldMapsTest`'s blend holds the Metropolis by their border to
    none of them past where the two meet.
  - **What the Arcanum's taught** (2026-12-12, the first zone of the world four times as wide; plans/mmo-bigger-world-zone-arcanum.md):
    its town, the Collegium, filled none from the first (the four rules above, kept), and the work was its shape. **A
    shattered disc is lengths along arcs**: each shard two arcs of lengths about the hub, an inner and an outer
    overlapping, their ends' round caps the shard's corners, the chasms between them what the lobes leave (the zone's
    `sea`, aether, as the Aerie's is cloud); written 18 to 22 of the layout's cells, as the Archipelago's straits are.
    **A crack in from a shard's inner edge makes a pocket**: the ring chasm on one side and the crack on the other shut a
    corner off from the ring of trail (`planwalk.py` named it at 480 cells, past the 400); the cracks run in from the
    outer rims only, and a spur that ran on past the end of a crack's shore ended out over the aether. **A shard's rim
    toward a border it blends across** wants a length along it twelve of the layout's cells off the line (the north
    shard's), or the next zone's ground has nowhere to come in. **A town alone in its zone's middle is a minute from a
    gate at four times the width** (1:06 straight up, 1:07 by its road): a road that runs along one axis costs its
    length and no more, so a zone with its town in the middle has no minute to spare. The old neighbours were made again as row 7's scratch zone said they would be, and **a gate's place along its line is
    both zones' walk**: the Metropolis's south gate at 360 left its north and south gates 2:46 apart (under three
    minutes), and at 255 (the column of its north gate's road and of the Idol's street) they are 3:07, with the
    Arcanum's north road bent west to meet it. **A cliff is a meadow wherever it stands**: its turf is the grass's own green, and the heights' crags of it
    (the land's clumps, its outcrops and the range's faces) were squares of lawn in the gloam, in the game; they are the
    mountain's grey slabs (`MOUNTAIN`), pale rock as the concept said, a boulder where a snowman would stand on their tops
    (`Cliffs.NoSnowmenUnder`).
    **Its sights** (row 8b, the same day): its two wonders, the Unfinished Spell and the Stacks, its six curios, its keepers
    and its pet (the zone's own plan has where each went and why). **A wall of tall landmarks is a row of them end to end**
    (the Stacks' bookcases, each five cells along x and a cell deep, its books on the face the camera sees): each its own
    picture and its own strips, the seams between them the bays', and what flies over the way in front of them (books on
    their covers as wings, five to seven people up) drawn on the case's own picture, over heads. **Look at a wonder's
    grounds in its zone's light before laying them**: `RUBBLE` is the Necropolis's dead grass with stones on it, a green
    patch on the gloam, and gravel under the twilight's grade is orange; the Spell's court kept to flagstones, glimmer and
    loose rocks. **Rock laid in a wonder shows its crown** (what `Cliffs.crown` stands on a wide top: a pine, snowed on):
    the Stacks' canyon was first backed by a mass of `MOUNTAIN`, seen only where nothing stood in front of it, a pale wall
    with a snowy pine on it; the cases' backs are to the ruins now. **A tall landmark is cut off from in front at 1080
    lines**: the camera shows 338 units over whoever stands in its middle, so the Spell's sphere, 176 over the tower's
    foot, is off the top of the screen from ten cells in front of it; it is seen whole from its spur, which comes at it
    down the screen from the north, and from beside it.
  - **What the Carnival's taught** (2026-12-12, the second zone of the world four times as wide, a sixth column's first;
    plans/mmo-bigger-world-zone-carnival.md): its town, the Ringside, filled 55 cells at its first drawing and none after
    two mends. **A lamp against a round hedge stands in an inner corner of its steps**: festoons put a cell or two in from
    a ring of hedge (`d >= R`) left pockets a cell wide along its diagonals; one touching the hedge both ways (`carnival`'s
    `spot`) leaves none. **A way in runs on out past the hedge** to the canvas's edge, or its end is a tongue a cell wide.
    And **an arc of wagons nose to tail is one piece of cover** (`Canvas.arc`), where wagons set round a ring a cell or two
    apart were a row of chokes. **A horseshoe is three bands of lengths** (the back, the two arms), each about 105 of the
    layout's cells either side of its middle line, and grain in each (a boating lake, ponds in hollows, a wood, a hill, a
    maze of hedges as `ridges`), its pier a length 22 either side of its line out into the bay and turning toward the
    south arm's tip; a trail down each arm's middle and spurs to its rims (`planwalk.py` names them) keep every cell
    within 400 of a way. **The Metropolis's east gate is at 483**, not at 385 (the Sun Engine) nor at 570 (row 7's
    scratch, three minutes short): its road down the town's south street, east along the sixth row's and up the last
    column a block, its east-west 3:18 and its town 1:10 from its west gate as before, the Carnival's town 1:27 from it.
    **Its sights** (row 9b, the same day): the Grand Wheel and the Laughing Gate, its six curios, its keepers and its pet
    (the zone's own plan has where each went and why). **A plot's rows run to its edges at a cost**: a plot keeps a lane
    of three round it (`place_plots`), and where cover stood past that lane, a lane between two of its rows (a fair's
    booths, hedges and ghost train's sidings, `vineyard`) or the inside of its fence (`paddock`) was reached only by a way
    three wide, and the zone's audit (a meadow reached only by a way under five becomes cover) filled the whole of it:
    4,272 cells of the Carnival's plots and 18,406 cells in all were filled as too tight, nearly all of them those lanes.
    Its rows stand two cells in from the plot's edges on its floor (`vineyard(..., edge=2)`) and its fences two in
    (`paddock(..., inset=2)`, a pen too small for five cells across inside it left unfenced), so every lane opens onto
    five cells of open ground round the plot: 4 and 9,102 in the world as made. A plot is counted only where it lays a tile, so a zone whose
    vineyards and paddocks have no floor of their own (most of the fourteen's) says less than it fills; they keep
    `edge=0` and `inset=0`, cell for cell. **A road is not where its layout's line is**: a road is a spline through its
    points, and the pier's ran three of the layout's cells off the line drawn between them where the Grand Wheel went;
    ask a `Block` where it is (`lay_roads`, then `keep[y][x] >= ROAD`) before laying a wonder beside one. And
    `wonder_room` counts every cell of a wonder's canvas against the water, its cleared ones too, but only those it sets
    against a way: a wonder beside a road leaves its rim on that side to the land (nothing set within its road's half
    width and a cell), and one on a narrow neck of land (the pier's end) has nowhere for its rim at all.
    **A face front on is seen from its forecourt** (the Laughing Gate, as the Jaguar Gate is): from a spur's end eighteen
    cells down the screen from it only its jowls were in sight; the spur ends at the forecourt's corner now, the face's
    eyes in sight from there at 1080 lines. And **a forecourt of flagstones under a face's lights is white**: cobbles.
  - **What the Ironpeaks' taught** (2026-12-13, the third zone of the world four times as wide, the first with two
    neighbours built already; plans/mmo-bigger-world-zone-ironpeaks.md): its town, Anvilgate, is laid on the Ringside's
    plan of quarters (a round wall where the Ringside has its hedge, the square where it has its ring, the foundry, the
    mead hall, the ironmongers and the miners' rows where it has its ticket hall, cook tent, prize booths and caravans), in
    its own wall, buildings and things; its first drawing filled two cells (a cottage added in the miners' rows a cell
    from a stack of crates) and none once it went. **A staircase is terraces as lengths**: three bands of lengths about 85
    of the layout's cells either side of their lines, 57 to 68 of the layout's cells of range between two (`LAND_WARP`
    eats fifteen either side), a bulge or two on each so no edge is a ruled line, a crag (`ridges`) standing in each; the
    road crosses a wall between two by its cut. **Gravel is the Shogunate's by its border** (`WorldMapsTest`'s blend: a
    zone's ground that comes over a border is held to none of it past where the two meet, 245 cells in): the Ironpeaks
    lays no gravel, moss, petals or snow anywhere, its strand along its pools bare earth and its quarry's floor earth and
    pale bedrock. **A gate's place is both zones' walk, and with two neighbours built three zones' walks**: the
    Shogunate's west to east was 3:00 by the plan's walk with its gate at 400 on the shrine steps' tip, and 3:09 at 350
    (a road that runs north-east costs both its legs: the gate moved north along the line adds the north leg); the
    Carnival's north gate at 260, so the Ironpeaks' town is a minute and more from it (1:26, the road swung east into the
    vale and back west under it). **A coast that becomes a border keeps its sea where it can**: the Shogunate's sea down
    its whole east line gave way to two strips, north of its first inlet and south of its second, so the fan of peninsulas
    still opens onto the sea there and only the shrine steps' tip comes to the line, its gate on it; where the sea meets
    the line the border's range stands in it.
    **Its sights** (row 10b, the same day): the Sleeping Giant and the Great Lift, its six curios, its keepers and its pet
    (the zone's own plan has where each went and why). **A face that is a cliff is set in rock the wonder lays**: the
    Sleeping Giant's canvas is `MOUNTAIN` from the row behind his face's band back to its disc's edge, and either side of
    his band down to its front row, so his shoulders go into a wall of the zone's own rock (risen in levels as any of it
    is) and the face is the cliff's; `wonder_room` holds the whole disc to the zone's ground, so the wall is the wonder's
    and not the range's, and the bay of the causeway he lies in has the range close behind it. **Two footings that meet
    at a corner leave nooks a cell wide**: his hand's band laid against his chin's row left two the audit filled, and a
    boulder in each left two more; the hand lies three cells clear of his chin, a way round it. **Things that belong
    together say where the other stands on both ends**: the hand's anchor from the face's (`realm_wonders.GIANT_HAND`,
    `landmarks_ironpeaks.HAND_AT`) and the winding house's from the Lift's (`LIFT_HOUSE`, `HOUSE_AT`), since the house's
    picture draws the rope from the wheel's top (its tangent toward the gable, `lift_rope_top`) and must know where the
    wheel is.
  - **What the Reef's taught** (2026-12-13, the fourth and last zone added to the world four times as wide, its sights
    row 11b's; plans/mmo-bigger-world-zone-reef.md): **the Maelstrom** is an afloat wonder that is not a quay: its tower's
    footing out in the trench and everything else it sets four cells and more inland of the shore (`MAEL_SHORE`, the way
    the water lies from its middle), so nothing of it is laid out over the sea and the sea in its disc stays the sea; its
    spot was found by scanning the block's shape for one where every cell it sets is land three clear of water and the
    tower's six clear of land (the shore's line wanders by `LAND_WARP`, so a spot read off `--plan` was a few cells off).
    A tower of water that stands in the trench is seen whole from level with it: its lookout is on the shore across the
    screen from it and the spur comes in along the shore, never down at it from behind. **The Pearl** stands at the far
    corner of a court of mosaics square to the world (a paving laid in a round, or along the screen's diagonal, is a
    staircase), its temple's gate at the near corner on the spur's line; **a band across the screen reaches further along
    the grid's axes at its ends than its front row says**: the clam's band thirteen halves wide reaches (-9, -3) from the
    wonder's middle, and columns stood off its front row's ends were three cells from its back rows' (the preview named the
    two cells between). **What stands in front of a landmark covers it from everywhere**: a picture is where it is on the
    screen whoever looks, so the temple's gate (216 units to its pediment's top) first stood eighteen steps of x + y before
    the clam and covered its bowl and the pearl's foot; at twenty-six it stands under them. Neither lays `MOUNTAIN`: rock in a wonder shows the mountain's snowy crown, and the sea's floor
    has none; their walls are the clam, the gate's marble and heads of coral.
- **A region's ways in** (`cut_gates`): through its rim on each side its layout says (`ways`), nine
  cells wide (`half` 4; seven over water or open space), of the region's own way (`gate`: snow, path,
  planks, cobbles, ash, flagstones, deck; the Citadel's cobbles through its wall and planks over its
  moat), from fourteen cells inside its arena, where every large map has a road or open ground on
  its axes, to three past its rim. **Roads and trails** (`Plan.points`, `smooth`, `wander`,
  `lay_roads`): each a smooth curve through its layout's points (a Catmull-Rom spline; past a scale of one,
  one that turns by how far apart its points are, `smooth_by_chords`: *The scale*), swaying a few
  cells either side of itself on the way and none at its ends; a road seven wide, a trail five;
  nothing grows within nine cells of a road's middle, six of a trail's. A road to a gate ends in **its
  pass** (`Plan.approach`): from the pass's mouth to the line, straight at the gate and winding
  between, which the road comes into square (a point of the curve straight out from the mouth, `LEAD`
  cells out, as there is one straight out from a region's way in).
- **The shape** (`Block.lay_shape`, after the roads are known): every cell of the block is the zone's
  ground, the sea, a lake, or the range. Ground is the lobes together, each cell read a little aside
  from where it is (`LAND_WARP`: the outline and the lines between lands wander with one noise) and
  rough besides (`COAST_ROUGH`); the world's edge is always the sea. **A way is never stopped**: a
  road or a trail across a range has a cut through it (`DEFILE`: three and a half cells wider than
  the way either side, its walls ragged), and across water a bridge, seven wide at the least
  (`BRIDGE_HALF`: a trail's five would be a choke along a diagonal), in the land's own `bridge`; a
  river across a range has a gorge. Ground no way reaches goes under the water beside it or back to
  the range. The water is painted here, shallow within seven cells of the land and deep beyond
  (`SHALLOWS`), or **what the zone's `sea` says** (a pair, the near tile and the far: the Aerie's is
  `(CLOUD, CLOUD)`, a sea of cloud with no deeps, round its edge of the world too; a zone's `lakes` keep
  their own water), and how far every cell is from it is kept (`Block.shore`) for the strand along it (a
  land's `coast`, three cells) and for the woods, which keep seven back.
- **The plan is drawn by hand where it is a matter of taste, and by hash where it isn't.** A zone's
  shape, its lands, its ways and its rivers are its layout's; how each way sways, how long each pass
  is and which way it bends follow from hashes. Change a layout and one zone changes (and what the
  zones beside it show of it); nothing in one block depends on another's.
- **The lands** (`LANDS`, `land()`, `Block.lay_shape`): a zone's wilds are five lands,
  each its biome's but for what it says itself: its ground and the drifts over it (`patches`: a
  tile, how many cells across a drift is, the share of the land it covers: `Patches` reads the
  threshold a share needs off the noise's own spread, as `Share` does), what it grows in clumps and
  how much of it (`woods`, `grain`: `Woods`, two sizes of noise read a little aside from where a cell
  is, so a clump is a ragged shape and not the lattice's squares; its edge is the land's second tile,
  its heart its first), its loose props, its small things and its plots (below). A cell's land is
  that of the lobe it is deepest in (`lay_shape`), read a little aside from where the cell is so the
  line between two lands wanders (`LAND_WARP`), and within nine cells of that line one or the other in
  patches (`LAND_EDGE`: one question asked the same from both sides, is this cell the land's whose
  name comes later, or the patches would flip along the line). **A land is a sub-area of its zone**
  (design/mmo.md): `Block.own` keeps which each cell is (whatever of the next zone's has come in over
  it), every camp says which it stands in (`area`), and **every land has a mob of its own** (`MOBS`,
  beside `LANDS`: for each biome, each land's mob by the name the game knows it by and how many to a
  camp; the first named is the zone's first mob, its quest's, which `REGIONS`' `mob` says too), which
  is what its camps hold. **Two lands have to look like two places from a screen of
  either** (judged in the game, 2026-11-26: with only drifts of long grass and leaves to tell them
  apart, a zone's five were one country): another ground where the biome has one (`ground=MARSH`,
  gravel and earth over half a heath, paving through the ruins), woods at 0.4 for a wood and 0.02
  for a field, another thing for its clumps (toadstools, thorns, cliffs), plots over nine tenths of
  a worked land. **The drifts are what make a land look like somewhere**: the grounds with a
  little something on them (*Tile Sprites*) cost nothing to draw and are laid 15 to 50% of a land, in
  drifts ten cells across; under 10% they are specks.
- **A land's small things** (`place_stamps`, `realm_places`: `pond`, `outcrop`, `copse`, `ringlet`,
  `cluster`, `wallbit`): one to a point of a grid fourteen cells across (`STAMP_STEP`), each a little
  off its point, where the land's `stamps` say (each a chance) and there is room. Most points find
  none (a road, a place, another thing), so chances are tried 2.4 times as often as written
  (`STAMPS_THICK`): 40 to 150 a zone. **Its plots** (`place_plots`: `wheatfield`, `ploughland`,
  `paddock`, `orchard_plot`, `vineyard`, `hedged`, `graveplot`, `pad`, `colonnade`, and the Hollow's
  `pumpkin_patch` and `ironyard`, graves in black iron), for a land that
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
- **The river** (`Plan.river`, `lay_rivers`, `bridge`): a smooth curve through its layout's points
  (a point may be told from the region: `("city", degrees, cells out from its rim)`, as the Citadel's
  two are, in to its moat and out), winding aside from it (less by the region, none at its ends), five
  or six cells wide and wider at its mouth, a bank beside it if it has one, nothing growing within
  four cells. Where a road or a trail crosses there is a bridge (the way's own cells, in the land's
  `bridge` or the river's), and one besides wherever it would run sixty cells without: seven wide,
  square to the river, a stub of path at each end. A river nobody needs a bridge over (ice, a dry
  bed) has none. It stops at whatever is built or is water already: the region's rim (the Citadel's
  joins its moat), a lake, the sea, a border's range, a pass; through the range round the zone's shape
  it has a gorge (`lay_shape`).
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
  stops a walk and a shot as surely. Nothing grows within six cells of a face. **And the range goes on
  round the zone's shape**: every cell of the block that `lay_shape` left neither ground nor water is
  the range too, walled the same way (a face wherever it meets ground or water), so a zone's outline
  is its biome's own wall and most of a block's range is never seen.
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
  (it was laid so when any other edge to paving was a staircase; the ground beside it spills over a
  paving's edge now, `GroundEdges`, whichever way it runs). `dress` stands things against
  its walls (the last open cell before the wall, so they touch it): banners through the court, a
  light and a marker by turns beyond, a pair of markers at the mouth.
- **A gatehouse where each road crosses the line** (twenty-five): the way through, the road's width, paved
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
- **The places in the wilds** (`place_wilds`, `realm_places.WILDS`): 310 to 534 a zone, as many as its
  ground comes to at the rate it had when it was 720 cells across (up to 34 then, of which 16 to 29 found
  room), and three of a kind in no round of it 700 cells across (*The scale*), each made by a function of a seed that draws on a `Canvas` and says its radius; the first at
  the far ends of the trails (on past each end, a little aside), then every other one beside a trail,
  the rest anywhere, clear of the region, the borders and their passes, the water, the roads, the
  river and each other, no more than three of a kind. Each is of the land the ground is where it
  stands. Its cells are laid over the wilderness and it keeps the woods and loose rocks a few cells
  back (a cell it sets to `None` is ground it wants clear and leaves to the land). A new kind is a
  function and a line in `WILDS`; the generator's output notes any place the audit had to fill cells of.
- **The curios** (`Block.place_curios`; design/mmo.md, *Curios*; *Curios*, below, for drawing one): the small
  things standing about in a zone's wilds, each a landmark of a kind the landmarks' index marks as a curio of
  the zone's (`realm_wonders.curios_of`: which lands, how many at the most in a zone as wide as its layout
  (`many`: in a wider one that many to every 300,000 cells of those lands' ground, `CURIO_GROUND`), on the land
  or in the water).
  **Stood last** (after the camps, the chest's spots and the people), on the block as everything else left it,
  so nothing else moves for them and a world made again with a curio added or taken away differs only in
  footing and the zone's `landmarks`. Found as the camps are, on a grid `CURIO_STEP` across, each point a
  little off itself and the points in an order of their own, a kind at a time in the index's order: on open
  ground of one of its lands (the zone's own: not the next zone's coming in toward a border) with
  `CURIO_CLEAR` (5) cells of open ground all round every cell it stands on, off every road and trail, in no
  place of the wilds, `CURIO_FROM_REGION` (16) out from the town's rim, `CURIO_FROM_WONDER` (16) out from a
  wonder's edge, `CURIO_FROM_CAMPS` (16) from a camp's middle, 12 from a spot for the chest, 9 from anyone
  with a quest, 16 from a gate's arrival, `CURIO_APART` (34) from the next curio and `CURIO_SAME` (110) from
  the next of its kind; **and out of the strip along each border that the zone across shows as its apron**
  (`APRON` cells and the clear ring: a zone's map has the footing of whatever stands in its apron but not
  the landmark, which is the other zone's, so one there was bare ground seen from across the border, and
  `WorldMapsTest` found it as footing with nothing standing on it). Three in five of a kind are taken from the points `CURIO_BESIDE` (6 to 20) rings off a
  road or a trail, where they are seen from it, the rest from anywhere. One that stands in the water has all
  its footing and two cells round it water (no bridge, no river, nothing of a wonder's) and is
  `CURIO_OFFSHORE` (3 to 7) cells off the nearest land, which is one of its lands. Then **the map's rules are
  run again with them standing** (`map_audit.Audit`, `wonder_problems`: a curio stands in no wonder, anything
  else in one), two seconds a zone. A kind with nowhere to stand is a note, not a fault. 104 to 187 a zone
  (the summary line says), 2,363 in the world (eighteen to twenty-four and 299 while a zone was 720 across).
- **The wonders** (`Block.place_wonders`, `realm_wonders.py`; design/mmo.md, *Wonders*): two a zone, the
  places made to be found and looked at, each a hand-laid piece of ground a screen or two across with
  landmarks standing in it (*Landmarks*, below). **They are placed by hand**: a zone's layout says which and
  where (`ZONES`' `wonders`: `(key, x, y)`, the wonder's middle in the cells of its block), in two different
  lands, far from its town and from each other, and gives each a way to it (a spur of trail that ends short
  of its edge, or an existing trail's end: a way may not run into a wonder, whose cells are laid after the
  ways and never over them). They are laid first of everything put in the wilds, so the places, the plots and
  the small things find their room round them; one with no room where it was put is a fault that says what is
  in its way (`wonder_room`: the region, a border or a pass, water, a way), and `--plan` rings each where it
  will stand. A wonder is a function of a seed that draws on a `Canvas` and says its radius
  (`@wonder(key, name, zone)` in `realm_wonders.py`), as a place of the wilds is, and stands its landmarks with
  `stand(c, kind, x, y)`: the landmark's footing becomes `footing` (tile 139), the cells it only passes over
  are kept clear, and the zone's map says where its anchor is (`landmarks`), with the wonder's name and disc
  (`wonders`). `afloat=True` is for one that stands in water (or cloud, or lava): it may be put on the sea or a
  lake, and what it sets is laid over the water. **Nothing else of the zone stands in one**: a camp's middle is
  30 cells out from a wonder's edge (`CAMP_FROM_WONDER`: whoever stands looking is out of every mob's reach), a
  spot for the chest 12, and no quest giver stands inside one. `python3 scripts/realm_wonders.py --preview <dir>`
  draws each alone on its zone's ground with its audit, in a second; `--only <zone> --preview` then shows it in
  its zone (ringed in white, its footing cyan), and prints where it is. What laying the first two taught:
  - **A landmark's footing is cover like any other**: it touches other cover or stands three clear cells from
    it, and a way between two landmarks is five wide (a wing's footing two cells from a lantern was a gap the
    audit filled).
  - **Its own grounds are the biome's and the ones that share their edges** (bare earth, gravel, the grounds
    with a little something on them), laid in blobs: a way of gravel and rubble a cell at a time under the
    ribs was a patchwork of inked scraps in the game.
  - **Leave a wonder's rim to the land** (`_clear`, cells of None): it ends in the wilds round it, not on a line.
  - **What stands tall hides the ground up the screen from it** (toward -x and -y), for its height: the game
    fades a landmark while it hides the player looking, but put what matters in front of it or beside it.
  - **The preview is not the zone** (the Tundra's, the Wildwood's and the Archipelago's taught): `--preview`
    lays a wonder on its zone's plain ground with a seed of its own, so the water round an afloat one isn't
    there and a blob is another shape. Something a cell or two off water (reeds by a pool, crates by a
    deck's edge) left a strip of ground too narrow to walk in the zone, which the zone filled and noted
    ("cells of the wonder ... were filled as too tight"): stand such a thing on the water's edge itself, or
    three clear of it, and read the zone's notes as well as the preview's count.
  - **A wonder can't stand in its region's own land** when that land is the town's round (the Wildwood's
    glades end within the sixty cells past the town's rim): put it in the next land the idea suits (the
    Fairy Ring went to the downs, where fairy rings grow).
  - **Every cell a wonder sets keeps off the range, a cleared one (None) too**: `wonder_room` counts a cell on
    a border's band as on it whatever is laid there, and the range that closes a zone's shape in is band
    (`lay_borders`), down to a sliver of it on a lake's shore that `--plan` hardly shows. An afloat wonder whose
    disc takes in a shore clears only round what it lays (the Titan's Forge: its island and its causeway's
    corridor, where `_clear` of the whole disc put 29 cells on a sliver of the caldera's range).
  - **A chessboard is the one ground laid as a staircase of squares** (the King's Game): squares of three cells
    by three, square to the grid, flagstone and slate (a board with squares of turf lost its edge in the
    meadow; asphalt's black swallowed the black pieces' feet). A piece is a cell of cover in the middle of its
    square, so no two stand on squares side by side (two cells between them is tight ground), and diagonal
    neighbours are fine.
  - **What is long is seen best broadside**, its length across the screen (along x = -y): the Titan's anvil
    drawn along x was a foreshortened block, across the screen it was an anvil. Its footing is then a band of
    cells (|x - y| up to so many, x + y from so far back to 0, the anchor on the front row), and its parts solids
    of flat faces in a turned frame (`landmarks_cinderlands._rot`). And a round thing lying along the camera's
    own line (along x = y, straight up the screen) reads as standing up: the Fallen Ark's engine laid so was a
    silo with a lit door until it was laid along x.
  - **A dusk is not a dark**: the Cinderlands under the volcano's grade, and the Colony under the space grade,
    leave their ground a mid tone, where lights show well but fire added over the ground burns out to white
    (the Phoenix Roost's bird was a white blur): paint such a glow over (`blend="over"`) in deep flame colours
    with only a little white at its heart, and let its `lights` do the lighting.
  - **The Acropolis's meadows and the Hollow's pumpkin fields are their towns' rounds too** (as the Wildwood's
    glades): the fields reach sixty cells past the rim only in a strip along the Necropolis's border, in its blend and
    by the east road. Old Jack went to a clearing of the russet wood with a patch of its own (`PUMPKINS` in rects),
    the Wooden Horse to a meadow of its own among the olive groves. To find room, ask the plan itself rather than
    reading its picture: a `Block` with `place_region`, `cut_gates`, `lay_roads` and `lay_shape` run knows every
    cell's kind, land, blend and way, and `plan.rivers` the river (not yet in `keep`). And **the Hollow's plan
    picture is thirty cells wider than its layout's coordinates** (its sea's margin, west: `plan.corner` against
    `x0`), so a point read off it is thirty along.
  - **A wonder can stand at a shore afloat, to have the sea in front of it** (the Colossus): its court laid out over
    the water as a quay, the rest of the disc cleared only on the land's side; whatever it leaves None over the sea
    stays sea. Put it where the shore crosses the screen (along x = -y), so the sea is down the screen from what
    faces us.
  - **A spur decides where a wonder is first seen from.** One too tall to be seen whole from in front (the Colossus)
    is seen whole from behind it, up the screen, six to eight steps back: its spur comes in from there and the way
    runs down between its legs to the sea. Old Jack's spur comes round to his face, the Rose Window's up its nave's
    axis. **But only while whoever walks in is outside its picture**: the whole landmark fades while any solid part
    of it is over them, so the thin parts go on the side the way comes in from and the broad ones on the far side.
    The Colossus redrawn (2026-11-29) had his shield and his cloak on the trail's side, and faded for the last
    twenty steps of the walk in; mirrored, the trail passes his raised arm and he stays whole until it turns in
    between his legs.
  - **What stands behind a big landmark front on is seen through it, faded** (the court behind the Jaguar Gate's
    head): hidden from in front, and from inside the court the head is over whoever stands within its picture's
    height of it, at a third. Put what the court is for beside it, further across the screen than half its width
    (the stelae), or more than its height behind it (its height in tens of units is how many steps of x + y); and a
    picture has one side, so from behind it shows its face.
  - **A tall one is seen whole from level with it** (the Great Orrery): from in front of it, at the corner of its own
    court, only its plinth was in sight. Bring its spur in level with it on the screen (along x + y = its own), from
    a side, and it comes into sight whole as one walks up.
  - **The cloud's edge is the side of a gap as cover is** (the Drifting Isles' terrace; water's and lava's too): columns
    two cells in from where the land ends left the terrace's corner too tight, and the zone filled it; three in.
  - **Isles in the cloud want land that points up the screen into it** (the Drifting Isles): a terrace on the tip of a
    bend, with cloud up the screen and to both sides of it, the isles in it to the left and right of the terrace's far
    corner and above it; one more than ten steps of x + y up the screen from where one can stand has its top out of
    sight. An isle's footing is the cells under it in the cloud (cover there touches nothing), its picture the isle
    hung high and its water falling to them.
  - **Walk at a tall thing down the screen** (the Nine-Roof Pagoda, the Sea Gate, the Idol, the Sun Engine): a way that
    comes at it along +x or +y (down the screen to the right or the left) has it ahead and below, seen whole all the way
    in; one along -x or -y has it ahead and above, its top out of sight until one is at its foot. The pagoda's avenue
    comes in from the west, the Idol's spur down from the north, the Sun Engine stands at the end of a trail out of the
    town to the east. **A pier square to the grid puts what spans it three-quarters on** (the Sea Gate's torii across a
    pier along x is seen corner-on, its far end higher), so lay the pier the way that keeps it down the screen: along
    y into the inlet north of the tip, the torii's top was out of sight until one stood under it.
  - **The world's edge is in sight from fifteen cells** (the Sea Gate): a zone's map ends at its sea's margin and the
    painted sky beyond it showed in a picture's corner from a landing fifteen cells off; keep a wonder's far end thirty
    from the map's edge.
  - **Lay a wonder's grounds before its landmarks**: a blob of petals laid after the bell tower stood took a cell of its
    footing ("the cell it stands on is not footing", and its other cells "footing with no landmark"), and a cherry's
    blob that fell over the water, the Sea Gate moved, was a scrap of ground the zone filled back to sea (`diffw.py` in
    group 5's scratch tools says which cells of a wonder the made map changed, with the zone's own seed).
- **Kept to the rules** (`Block.open_up`): `map_audit.fill_tight`, `fill_side_rooms` and
  `fill_stranded` until they find nothing, then the audit: a meadow the woods closed in, reached
  only by a way under five cells (or only past two corners), becomes wood too (and a spit of ground
  shut in by nothing but water or lava, a pond in its neck, goes under it: `fill`). A choke inside a
  region is reported as a fault, not filled: the regions came made to the rules. `REALM_TIMES=1`
  prints what each step of a block took and the most memory its process had held by the end of it: the shape
  and the paint are half of it (the audit's passes were two thirds, until they were done a row at a time).
- **The zones**: each block with the sea beside it at the world's edge (2,910 cells a side at the
  corners, 2,880 by 2,910 along the edges, 2,880 square in the middle), **and round that its apron**
  (`APRON`, `zone_json`, `Plan.zone_box`): forty cells of the world past each line the block ends on,
  cut from the blocks beside it once all of them are made, so a zone's map shows the next zone through
  its gates and over its borders instead of ending on the line. The file says which part is the
  zone's own (`bounds`), which is all the game plays on (`WorldData.play`: design/mmo.md, *Cut into
  zones*); everything in it is in the map's coordinates, which begin at the apron's corner, so a
  point of a zone's layout, four times as far from its block's corner as it is written, is forty cells
  further along in a map with an apron on that side (and
  thirty where the sea's margin is), and a gate's pad forty cells in from the map's edge: read where
  a region or a gate is from the zone's file. It has
  its region and no other (`regions`, the Citadel's the hub), its region's spawn points, its sky its
  region's (`background`), and its gates (`Plan.gates_of`): one for each road leaving it, named for
  the side it is on, its pad the zone's half of the way through the gatehouse (a rectangle against
  the edge of its own ground), the zone and gate it leads to, where an arrival through it stands, on
  the road five cells in from the gate's floor (`ARRIVE`), in the court, and the sky of the zone
  across; then its town's doors (below). `--only` makes the zones asked for with the sea for an apron wherever the zone beside
  wasn't made.
- **Where a zone's mobs live** (`Block.place_camps`, `camps` in a zone's file; design/mmo.md, *Mobs*):
  discs of open ground six cells round their middles (`CAMP_RADIUS`), **as many as the zone's wilds
  come to at the rate it always had** (`CAMPS_PER_10K`: 1.37 to 1.87 camps to every ten thousand
  cells of wilds that can be walked, by zone, measured on the maps of 2026-11-25, when a zone was a
  square 480 across; the owner's, 2026-11-26: bigger zones, the mobs as thick as they were), which is
  563 to 929 a zone (36 to 46 while a zone was 720 across; under sixteen is a fault, `CAMPS_FEWEST`, and so is a
  land of the zone with fewer than two; there was a most, sixty, which no zone came to, and it went
  on 2026-12-11). The points are taken in an order of their own until that
  many stand, so they are spread over the whole zone and thinned evenly wherever more would find
  room. Each says which of the zone's lands it stands in (`area`: `Block.own`, `Camp.area`) and holds that
  land's mob and so many of it (`MOBS`: the name the game knows it by,
  `common/model/roster/Mobs.scala`, and how many to a camp, three or fewer of the ones that lumber and
  four or five of the ones that run; design/mmo.md, *Mobs*, has the seventy and where each lives).
  A zone's line in the generator's output says each land's camps and what is in them. A camp takes nothing and changes no cell: it is found on the
  block as everything else left it, once the block is audited, so a zone's map with camps is the map
  without them and a list at its end, and changing where camps go changes nothing else in any file.
  It is looked for on a grid ten cells across (`CAMP_STEP`), each point a little off itself and the
  points in an order of their own (hashes of the point, so the same every run), and stands where
  there is room: 55 cells from every other (`CAMP_APART`: a fight kept inside one camp's leash is out
  of every other camp's reach, which `WorldMapsTest` holds the maps to from the mobs' own numbers); 45
  out from the region's rim (`CAMP_FROM_REGION`) and from where an arrival through a gate stands
  (`map_audit.CAMP_CLEAR`), so nobody comes into the zone or back from a death within a mob's leash;
  24 from every cell of a road or a trail as the crow flies (`CAMP_FROM_WAYS`), so whoever keeps to a
  way is left alone; on no place, border or pass; on the
  audit's roomy ground, 85% of its disc open, its middle open all round, and with three times the
  cells its mobs need to stand on. **The ways are measured as the crow flies**: a walk of eight ways
  out from them, a ring at a time, settles most cells, and the few it can't (17 to 23 rings out) are
  measured. By the walk alone, a camp stood ten cells further off a way running along a diagonal
  than off one running along the grid, which kept camps off a tenth of the ground they can stand on
  (six to fourteen cells in a hundred, by zone). **Spacing and the grid set how many**: seventy apart
  on a grid of twenty was eleven to fourteen a zone; 55 apart, a grid of twenty finds room for
  sixteen to twenty-six and a grid of ten for twenty to thirty-one. `--preview` rings each camp in
  red; `--only` prints where they are.
- **Where a zone's quest givers stand** (`Block.place_npcs`, `npcs` in a zone's file; design/mmo.md,
  *Quests*): who, and where, is `GIVERS`' (five a zone, by the name the game knows them by:
  `common/model` `NpcDef`; "town", or the land whose mob they ask for; and the zone's traveller, a third
  "town", who waits there to be taken home: design/mmo.md, *Escorts*), and each is found, as a camp
  is, on the block as everything else left it, after its camps and its chest's spots, taking nothing
  and changing no cell (regenerating the world with the thirty-six of 2026-11-27 changed nothing else
  in any file). Every one on open ground two cells all round it (`map_audit.NPC_ROOM`: walked round,
  and seen whole) on the audit's roomy ground, three cells or more from every spawn point
  (`NPC_CLEAR`), nine from each other (`NPC_APART`: two talks' reach) and 35 from every camp's middle
  and spot for the chest (`NPC_FROM_CAMPS`: whoever stands talking to one is outside every camp's
  leash, 30); none found is a fault.
  - **The zone's first, straight in front of the middle of the region as the game draws it** (the
    same number of cells along x as along y from the middle, which is nearer the eye, so the fountain,
    tomb or temple that stands there is behind them and hides nothing of them), the first such cell
    there is room on, no further than thirty from the middle (`NPC_REACH`). Five to thirteen cells
    out, by what the middle is: beside the fir on the Tundra's ice, on the deck by the Archipelago's
    pool, past the Cinderlands' crater's ring.
  - **The town's second beside them**: the nearest cell to them in front of the middle, as near the
    eye as they are (as many cells along x as back along y from them) where there is room, the right
    before the left; seven to eleven cells across from them, and on the Archipelago's island, which
    has no room on that line, the nearest a step further back. **The town's third, its traveller**, by
    the same rule, which leaves them the left of the first (ten to sixteen cells from them; regenerating
    the world with the nine of 2026-11-27 changed nothing but each zone's `npcs`).
  - **The rest out in the wilds** (`wild_spot`), each in its land (`own`), beside a road or a trail
    where it runs through it: two to five rings out from a cell of the way (`NPC_BESIDE`,
    `rings_from_ways`), on ground laid as the zone's own land (not the next zone's, which comes in
    toward a border), on no border or pass, forty cells past the region's rim (`NPC_FROM_REGION`), and
    of all such cells the deepest in the land (`depth_in`: the most of sixty-four points on four rings
    round it, eight to thirty-two cells out, that are the land's own open ground; a hash of the cell
    between two as deep), **among those with four camps or more of the land within 400 cells**
    (`map_audit.NPC_CAMPS_NEAR`, `NPC_CAMPS_WITHIN`, `camps_in_reach`; all the land's camps, in a land
    with fewer than four: 2026-12-12, plans/mmo-bigger-world-6-play.md). A land four times as wide is a
    thousand cells across, and its deepest cell beside a way could be a long walk from anything to
    hunt; a quest is an errand of minutes. The rule moved none of the forty-two (each had thirteen
    camps and more in reach where it stood: `scripts/realm_same.sh` made the world again with it, the
    same bytes), and is there for the zones to come; the audit's `npc_problems` says it of a zone's
    file, and `plans/mmo-bigger-world-tools/play/quests_reach.py` prints every giver's reach. A wild
    giver's entry says its land (`area`), as a camp's does.

  `--only` prints where each stands (and a wild one's land); `--preview` squares each in gold;
  `map_audit.py` checks a zone's (`npc_problems`).
- **Where a zone's chest of gold may stand** (`Block.place_chests`, `chests` in a zone's file;
  design/mmo.md, *The chest*): up to twelve cells deep in its wilds (`CHESTS`; seven to twelve find
  room, and under five is a fault, `map_audit.CHESTS_FEWEST`), of which the game has a chest at one
  at a time with its guards round it. **In a zone with the ground for a chest in each of its lands at
  once, the spots are found a land at a time** (2026-12-11; `map_audit.chest_a_land`, which is the
  server's rule, `Chests.landsOf`: 600,000 cells of open ground for each of the lands its camps name,
  `GROUND_A_CHEST`, which no zone 720 across has and every zone four times as wide does): up to twelve
  in each land, and **each nearer a camp of the land it stands in than any other land's**, since to
  the game a spot's land is the land of the map's camp nearest it (`Chest.landOf`: a spot's entry says
  no land, and nothing reads one) and a land's chest stands only at its own spots; two in every land at
  the least (`CHESTS_A_LAND`: with one, a land's chest is back where it was five minutes after it is
  opened), which `map_audit.chest_problems` holds a zone's file to by the same nearest camp, and the
  generator besides to each spot's own land (`land_of`: `Block.own`). A zone's line says how many each
  land has. **Every zone has sixty, twelve in each of its five lands** (840 in the world, 2026-12-11: the
  least ground a zone has to walk is the Archipelago's 3.28 million cells, over the three million five lands
  want). A zone 720 across was found as a whole, twelve spots (one to six to a land, the Citadel and
  the Tangle with a land that had none: they had the one chest, at any spot). A spot takes nothing and changes no cell, as a camp does, and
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
  (`CHEST_CLEAR`), and room in the rest of the disc for three times its guards (one more than the
  nearest camp has, of its kind, which is what the game stands there: `map_audit.chest_guards`,
  `chest_guard_camp`; `Chest.guardedLike`). **How far from the camps sets how many**: the
  camps, 55 apart, fill the wilds, and measured on all nine blocks before it was written (a scratch
  script, 2026-11-25) spots 80 apart, 32 from every way and 55 from every camp were to be had at one to
  four places a zone; 45 from every camp, at five to eleven; 40, at eight to fifteen, of which the
  generator, on its own grid and in its own order and stopping at twelve, takes seven to twelve. Forty leaves a fight within a guard's own reach of the chest (23 cells) out of the nearest
  camp's reach and no more: led toward a camp, a fight for the chest can wake it, which a camp's
  spacing rules out between two camps. `--preview` crosses each spot in white; `--only` prints where
  they are; `map_audit.py` checks a zone's (`chest_problems`).
- **Every town has three marked buildings, a shop, a tavern and a bank, each with a door that is a
  gate into its inside** (design/mmo.md, *Buildings*; `Block.place_buildings`, `door_gates`). In a
  zone's file a door comes after the gates through its borders, the three in the order shop, tavern,
  bank (`map_audit.BUILDINGS`, which is `WorldRegistry.MmoBuildings`), each a gate with `door`, named
  for its building, leading to its inside (`<zone>_<building>`) and to that one's door out (`door`),
  with no `sky`: no light turns toward what is through a door. **Its pad is threshold on the street
  before the building's wall**, three cells along the wall and two out from it, before the building's
  +y face or its +x face, which are the faces the camera sees, so the door, its step and its sign are
  seen; the building's sign (the tavern's, the shop's, the bank's: tiles 97 to 99) stands against the
  wall at one end of the pad and a light of the town's at the other; whoever comes out of the building
  stands three cells out from the pad, before its middle (`realm_places.door`, `DOOR_ARRIVE`). A pad
  is off the region's ways in and the roads everyone walks (nobody steps onto one by accident), and on
  the audit's roomy ground (in no nook).
  - **The Citadel's and the Acropolis's are buildings the town has**, given doors in `realm_places`
    and changed no further than a door needs. In the Citadel's market quarter the shop is the
    warehouse nearest the north avenue (its door where its crates stood, toward the square), the bank
    the guildhall (its door in the wing toward the plaza, between the banners at its mouth), and the
    tavern the nearer of the two rows of houses across the street west of the square (its door in its
    end toward the square). In the Acropolis the bank is the great temple (its door in its front
    toward the south way, the column before it taken out), the shop the stoa along the agora's far
    side (its door in its end, on the square's corner), and the tavern the villa nearest the temple.
  - **An arena's are built for it** (`BUILDINGS`, `realm_places.marked_building`; each site an offset
    from the region's middle, its size, the face its door is in and how far along, its wall and roof):
    buildings in the town style, six to nine across, near the middle where a town's heart would be, on
    open ground off the region's axes, BUILT_CLEAR cells clear of other cover and of every spawn
    point (`Block.build` takes up any cover of BUILT_MOVES cells or fewer in the way, a rock, a
    snowman, a tree, a row of graves, and says how many; anything bigger is a fault). The Tundra's
    stand round its frozen pond (timber under slate, the bank stone), the Wildwood's in the quarters
    between its ways and the ring path round its pond (timber under red tile, a thatched shop, a stone
    bank: only six across fit there without narrowing the ways into the trees' horseshoes), the
    Colony's round the obsidian ring on its deck (halls under slate), the Dunes' at the corners of the
    paved square round the great tomb (sandstone), the Cinderlands' out past the ring road and the arcs
    of lava, north-west, north-east and south-west (basalt), the Necropolis's each in the middle of a
    walled plot on a diagonal (the crypt's stone, the bank a keep's; its graves taken up: the blocks
    round the square are mausoleums in their courts, and every other block a wood), and the
    Archipelago's on three of the four islands on the diagonals round the middle one (thatch, the bank
    stone: the middle island has no ground off its boardwalks clear of its eight spawn points; the
    fourth, on the diagonal the quest giver looks down, is left alone). Their lights are the zone's:
    lamps, the graveyard's lanterns, braziers, the Colony's masts.
  - **Nothing else changes.** A zone with its buildings is the zone without them but for those cells,
    all in its region: its spawn points, camps, quest giver and chest's spots were where they were
    (each zone's grid diffed against the one before, 2026-11-25), and a building's door needs nothing
    of the wilds.
- **The insides** (`scripts/generate_interiors.py` → `worlds/realm/<town>_<building>.json`, 42 in a
  second; design/mmo.md, *Buildings*): each a zone of its own, a cutaway room, its floor inside a ring
  of walls a cell thick and nothing past them (the game draws its `indoors` background there). Its
  doorway is three cells of threshold in its near wall (the map's last row, toward the camera) against
  the map's edge: its one gate, `door`, leading back to its town's door of the same building, and
  stepping onto it from inside is going out. Whoever comes in stands three or four cells inside it (`a`
  in a plan, or `A` where it stands on a rug, the bank's runner); a death inside brings them back to one
  of its spawn points (`s`), eight, spread over the floor, open all round and four cells and more from the
  doorway. Its one region is the room, named
  for the building (`TITLES`, which `WorldMapsTest` holds to `WorldRegistry.mmoZoneTitle`), its middle
  the room's and its radius out to the farthest cell of its floor: the server stands the building's
  townsfolk on that floor, a cell with open floor all round each.
  - **A plan a kind, the town's own walls, floors and light** (`PLANS`, rows of characters read by
    `LEGEND`; `THEMES`), each a room bigger than the screen (half as big each way until 2026-11-29, when
    the owner asked for them bigger: design/mmo.md, *Buildings*). The tavern (42 by 30 of floor): a bar
    counter along the back wall's left third with barrels behind it and its barkeep behind its middle (`k`
    in the plan, who by `KEEPERS`' taverns: design/mmo.md, *Taverns*), a hearth on the back wall between two
    lights with a rug before it, lamps on the back and side walls, tables in five rows either side of the way
    in, barrels in the corners and in pairs against the side walls. The shop (30 by 21): shelves along the
    back wall, a counter standing free before them (stalls instead in the Dunes' bazaar and the
    Acropolis's emporium), its keeper behind its middle (`k` in the plan, written as the map's one
    `npcs` entry, who by `KEEPERS`: design/mmo.md, *Shops*), a rack of shelves standing free either side of
    the way in, its goods toward the door, crates and barrels against the side walls and in the corners,
    three display tables. The bank (36 by 24): a counter across the room with a row of strongboxes behind
    it against the back wall and the vault between them five deep, a way six wide round each end, a rug
    down the middle from the doorway to the counter between three pairs of columns, a banner and a light on
    each side wall, statues in the near corners; nobody's spawn point behind the counter's middle, where a
    banker would stand.
    Walls and floors are the town's: the Citadel's house, hall and keep, the Acropolis's marble on
    flagstones, the Wildwood's thatch and timber, the Tundra's timber and a bank of ice, the
    Archipelago's thatch on planks, the Necropolis's crypt stone, the Colony's halls on steel plate
    and a bank walled in a force field, the Cinderlands' basalt, the Dunes' sandstone on sand and
    flagstones, the Hollow's timber on boards and a bank of castle stone, the Tangle's thatch on planks
    and a bank of dressed stone, the Aerie's dressed stone and timber on boards and a bank of marble on
    flagstones, the Shogunate's white plaster between timbers on boards and a bank of dressed stone on
    flagstones, the Metropolis's towers' lit walls on steel and a bank walled in a force field on the deck's
    plate; and their lights the towns' (lamps, lanterns, braziers, masts, the Tangle's glowcaps, the
    Shogunate's stone lanterns).
  - **Furniture is sparse because of the two rules.** A shelf and the hearth have their backs to the
    low-y side of their cell (their art), so they stand against the back wall, or free with nothing behind
    them the camera sees (the shop's racks); a counter is a row along x; whatever stands free stands three
    clear cells from anything else (tables four apart), and what is bigger than a table leaves ways five
    wide round it or shuts off no more than an alcove behind it (the strip behind the tavern's bar, three
    deep, is one: under 48 cells; the bank's counter is too long for that, so its vault is five deep and a
    way of its own). In the rooms half as big a rack of shelves standing free in the shop cut off whichever
    corner it stood nearer; there is room for two now, each three clear of its side wall, which shuts off
    only an alcove. What did not fit: lights a cell off the bank's strongboxes (a gap of one). Shelves
    down the shop's side wall fit, and went: they would face along the wall, not into the room.
    `--preview` draws each room fourteen pixels a cell (spawn points black, the arrival cyan, the
    region's edge green) beside its audit.
  - **Checked before writing**, every inside: the maps' two rules, and `map_audit.door_problems`: its
    one door against the map's edge and leading back to its town's door of the same name (and that one
    to it, in the town's zone as written: under `--out` if it is there, else `worlds/realm/`), left only
    by its door (no walk from its floor and no shot reaches the map's edge but there), its region over
    every cell of its floor, its spawn points; and its people (`_keeper_problems`): a shop's one and a
    tavern's one (`KEPT`), its keeper, on open floor with a counter or a stall in front of them, floor walked
    to from the room before it within a talk of them (`TALK_CELLS`), three cells from every spawn point; a bank
    nobody. Run it after generate_realm.py whenever a town's doors move.
- **Each wonder's door down into its adventure** (`Block.place_adventure_doors`, the very last step of a block;
  design/mmo.md, *Adventures*): a pad of the gates' rune floor (`ADVENTURE_PAD`, 56) three cells by two, a gate with
  `door` named for the wonder's key and leading to `<zone>_<wonder>`'s door out, after the town's three doors in the
  zone's gates. **Laid last, on open ground that stays open ground, so nothing else in a zone moves for it** (each zone's
  map, made again with them, differed in its two pads' twelve cells and its gates' list alone). Found, not laid by hand:
  in the wonder's disc, `ADVENTURE_FROM_EDGE` (3) in from its edge if there is room, else no more than `ADVENTURE_BEYOND`
  (10) past it; on the roomy ground and on no road or trail, open ground a cell all round it and round its arrival
  (`ADVENTURE_ARRIVE`, 3 cells toward +y: down the screen, in sight); out from under every landmark's picture of the
  wonder, its rectangle on the screen from the index (the ground is drawn before them); `CAMP_CLEAR` from every camp's
  middle, and from every spot for the chest where it can be (`map_audit.chest_problems` passes over a wonder's door, which
  its wonder keeps apart from them); and **walked round** (`walked_round`: the ground round the wonder audited again with
  the pad as cover is no tighter, no more of it behind a choke, none of it out of reach of the arrival). Of those, the
  nearest the wonder's middle. Fourteen of the twenty-eight first spots narrowed a way (the Moon Lotus's on its
  boardwalk) before that rule, which is why it is there. Then the doors' rules again (`map_audit.door_problems`), and the
  camps' and the chest's with the new arrivals.
- **The adventures' halls** (`scripts/generate_adventures.py` → `worlds/realm/<zone>_<wonder>.json`, 28 in a second, after
  generate_realm.py, whose zones it reads; design/mmo.md, *Adventures*): one plan for now, a cut-away room as an inside
  is, `HALL_W` (21) cells of floor across and `HALL_L` (120) long, running up the screen from its door (a doorway three
  wide of rune floor in its near wall, against the map's edge, its one gate `door` leading back to the wonder's door),
  pairs of pillars every `PILLARS` (24) cells, lights against its side walls every `LIGHTS` (12), in its zone's stone
  (`generate_interiors.THEMES`, its town's bank's walls, floor and light); arrival four cells in, eight spawn points near
  the door, its one region the hall named beneath its wonder (`title_of`, as `WorldRegistry.mmoZoneTitle` names it), and
  `waves`: the mobs (its zone's camps' kinds, its wonder's nearest camp's first, then by their nearest camp) and the
  rectangle of its far end, `WAVE_ROWS` (8) deep, where each wave begins. Held before writing to the maps' rules and a
  hall's (`map_audit.door_problems`: an inside's, with rune floor for threshold and nobody in it), its door paired with
  the wonder's in the zone as written, and its waves' (every mob one its zone's camps hold, where they begin open floor
  half the hall from the door). A wonder's door is matched to its wonder as the one nearest it.
- **Checked before writing**, every zone, on its own ground (a block is audited before it has an
  apron, and `map_audit.py` reads only what is in a file's `bounds`): every spawn point on open
  ground with open ground a cell all round it (the Colony's pods have no more) and in its region, the
  audit's rules, and `map_audit`'s `gate_problems` and `pair_problems` (its docstring): every pad open
  ground against one edge, an arrival on open ground clear of the pads, a walk from the zone's ground
  reaching its edge only on a pad, no shot flying out across an edge it shares with a neighbour but
  through a pad, and every gate paired with the one it names; and its camps (`camp_problems`: each on
  the zone's ground and three quarters open, room for its mobs, none overlapping, none within 45 cells
  of a spawn point or a gate's arrival; under sixteen in a zone is a fault), and its quest givers (`npc_problems`: on the zone's ground with open ground two cells all round, three from every spawn point, in its town within thirty cells of its region's middle or out in its wilds in no region and in a land its camps name, 35 from every camp's middle and chest's spot, nine from each other), and the spots its chest may stand at (`chest_problems`: each disc on the zone's ground and three quarters open, open ground two cells all round the chest and room for its guards, 45 cells from every spawn point and gate's arrival, 40 from every camp, 80 from every other spot, five of them at the least), and its wonders (`wonder_problems`: each disc on the zone's own ground, 60 cells out past its region's rim and 150 from the zone's other; each landmark of a kind the index has, in a wonder (a curio in none), every cell it stands on footing and every cell it passes over open ground; no footing with no landmark on it), and its town's doors (`door_problems`: the three, in order, after its gates; each pad threshold, three along a +x or +y wall and two out, on the roomy ground and walked onto, its sign beside it, an arrival open all round a few cells out, and paired with its inside's door out; `gate_problems` and `pair_problems` pass over a door but for walking round its pad). The world is the blocks side by side,
  so it is checked with them (`WorldMapsTest` holds each zone to the maps' rules as well, and every two
  side by side to each other). The regions
  go into the files as discs (`regions`: name, background, x, y, radius, hub), each the arena's radius
  and its rim.
- **How long the walk is** (`scripts/zone_walks.py [<folder>] [--only <zones>] [--rules]`; 2026-12-11,
  plans/mmo-bigger-world-4-generator.md): each zone on foot, the yardstick its roads are laid by. From where
  an arrival through each gate stands to where the next gate's does and to the town (the first cell of its
  region's disc), **by the shortest way there is and keeping to its roads**, and the open ground furthest
  from any road or trail (how many cells' walk, where, and how much of the zone's open ground is over 400).
  The walk is the game's (`Movement.intervalsFor`, `WorldData.canStep`): a step to any of the eight cells
  round one, a diagonal only between two open cells, one interval a step but straight across the screen,
  which takes two; 50 ms an interval at speed 1.0 (`--speed`). It walks the zone's open ground a ring at a
  time as rows of bits (`walk`: a second a zone today, six to eighteen at four). **By road** is the same walk
  kept to the cells of the zone's roads and their passes (the layout's, at the scale the zone's size says:
  a zone's file doesn't say where they run, so a world is measured with the generator that made it, and a
  map with no open ground where the tree's layout draws its roads says so and has no times by road) and
  through the town. `--rules` holds each zone to plan 5's three: its opposite gates three to four minutes
  apart by road, its town a minute or more from every gate, no open ground over 400 cells' walk from a way.
  **Every zone is inside all three** (2026-12-11, the world as made: opposite gates 3:13 to 3:47 apart by
  road, the town 1:06 to 1:54 from its nearest gate, the furthest ground 294 to 396 cells from a way;
  design/mmo.md, *Four times as wide*, has the table). The zones as they were, 720 across: 38 to 51 seconds,
  8 to 25 seconds, and 135 to 336 cells; the same layouts multiplied by four and nothing more: 2:26 to 3:21,
  0:42 to 1:54, and 605 to 1,585 cells (3 to 23% of a zone's open ground over 400), which is what the roads
  were swung and the trails laid for. Run it after any change to a layout: the furthest ground is by the
  walk over the zone as made, woods and all, and a trail added moves what is hashed round it.
- **Looking at it.** `--plan <dir>` is the layout alone (a pixel to `SCALE` cells: *The scale*); `--preview <dir>` is a pixel a cell. In the game: the render bench with
  `--map=realm/<zone>.json --at=x,y --mmo` (or `--at=` a place of the map's by name: `town`, `camp:<n>`,
  `gate:<side>`, `wonder:<n>`, `giver`), or the golden frames' launcher on a scratch class of your
  own (client/CLAUDE.md; `plans/mmo-bigger-world-tools/layout/look.sh` shoots two dozen places of a zone, read
  from its file, and tiles them into a sheet), which is how every land of every zone and every kind of gate was judged:
  a land that reads as texture in the preview can be bare in the game, and a range that reads as a
  range can be a flat slab.

### A big zone to measure on

```bash
python3 scripts/tile_zone.py citadel 4 --out /tmp/big            # /tmp/big/citadel_x4.json: 3,200 cells a side
python3 scripts/tile_zone.py citadel 4 --out /tmp/big --joined   # ...citadel_x4_joined.json, all of it one walk
python3 scripts/tile_zone.py citadel 4 --out /tmp/big --grid     # ...citadel_x4_grid.json, 25 MB of numbers
```

**The zones are that size now** (2026-12-11: 2,950 to 2,960 a side, and measured as themselves), so this is
how they were measured before they were: a zone laid 4 by 4 today would be 11,800 cells a side, past what a
map may be (`Constants.MAX_WORLD_SIZE`, 4,096), and the numbers below are of the Citadel as it was, 800 a side.

`scripts/tile_zone.py <zone> <n> --out <dir>` lays a zone's map side by side with itself, n by n: what
the loader, the client and a zone's server were measured on at a size no zone had yet
(plans/mmo-bigger-world-0-overview.md: a zone four times as wide is 2,960 a side; the Citadel 4 by 4 is
3,200, 10.2 million cells, 640 camps of 2,480 mobs, 192 spots for its chest, 816 landmarks). **Not a
map to play, and held to none of the maps' rules**: it is never written into `worlds/` (the script
refuses), and a bench is given it by its whole path (`world_bench --map=/tmp/big/citadel_x4.json`,
`render_bench --map=/tmp/big/citadel_x4.json --zone=citadel --mmo --at=400,400`).

- **Laid with every copy**: the cells (each copy's apron with it), the camps, the spots for the chest and
  the landmarks (their footing is in every copy's cells). **In the first copy only**, top left: the region
  (the town), the spawn points, the gates and doors, the people, the wonders' names. So everyone arrives
  and every bot begins in the first; the rest is country with mobs asleep in it.
- Its own ground (`bounds`) runs from the first copy's to the last's, so every copy's camps are on ground
  the game takes as there. What lay on an apron between two copies is then ground like any other: eighty
  cells of the next zones' borders, which wall the copies off from each other, and here and there a pass
  going on past a gate, a pocket of open ground nobody reaches.
- **A walk from the town reaches the first copy and no more** (313,620 of the 4 by 4's 5.1 million open
  cells). `--joined` lays a road seven cells wide straight across the whole map through the middle of
  every copy's region, and one straight down it, over whatever was there: then a walk reaches 5.07 of 5.17
  million, which is what a walk over a whole zone has to be measured on (the server's `WorldWays`, a bot
  going anywhere, a flood fill of a test's).
- It keeps the zone's name (a client's wildlife and light go by it) and its `origin`, and is written
  packed (`--grid` for the numbers, to compare the loader on: `WorldLoader` read the 4 by 4 Citadel in
  1.25 s as a grid before 2026-12-11, 0.12 s as the same grid after, and 0.05 s packed; cold, a JVM's
  first load, 1.4 s, 0.22 and 0.12).
- **What the client makes of a map goes by its size** (the picture Tab holds up is a texel a cell to
  1,536 cells across and a square of several past that: client/render/CLAUDE.md, *The zone's map Tab holds
  up*), and a zone four times as wide will be 2,960: the 4 by 4 is three cells a texel, where a real zone
  will be two. **To look at the Tab map as a zone that size will show it, lay it 3 by 3** (2,400 a side,
  two cells a texel): `render_bench --map=<dir>/citadel_x3.json --zone=citadel --mmo --scoreboard
  --at=549,400 --screenshot=<png>`. The heap and the times are measured on the 4 by 4, which is the bigger.

## Landmarks

```bash
# Requires Pillow
python3 scripts/generate_landmarks.py                       # -> sprites/landmarks/<kind>.png and landmarks.json
python3 scripts/generate_landmarks.py --only wyrm_skull     # just these (commas): the index is written whole
python3 scripts/generate_landmarks.py --gallery /tmp/lm     # look at them: each on a floor of cells, the cells
                                                            # it stands on tinted, a character in front and beside
python3 scripts/realm_wonders.py --preview /tmp/wonders     # each wonder's ground alone, with its audit
```

The very big things of the MMO's wonders (design/mmo.md, *Wonders*): a dragon's skull, a pair of ribs to
walk under, a monolith, each one picture several characters tall, where no tile stands taller than a tree.
`generate_landmarks.py` has the kit, the registry and the gallery; each zone's are drawn in a module of its
own (`landmarks_<zone>.py`, which registers them with `@landmark(...)` as it is imported: the modules there
are, are `ZONES` in the script). It writes a picture a kind and **the index, `sprites/landmarks/landmarks.json`**,
which is the one place that says how a landmark stands on the map: the game reads it for how to draw each
(client/render `LandmarkDef`), and the world's generator for what cells each stands on (`realm_wonders.stand`,
`map_audit.wonder_problems`), neither needing Pillow. So **draw a landmark and write the index before a wonder
stands it**, and after changing what one stands on, make the world again.

- **Units.** A landmark is authored in the world's units: a cell's diamond is 40 across and 20 down, a
  character stands about 44 tall, and line widths are in units too (1.0 is a display pixel, a prop's outline;
  a landmark's outer line is 1.3 to 1.6). `m.at(x, y, h)` is the point of the picture at cell (x, y) from the
  landmark's **anchor** cell and `h` units up: +x runs down the screen to the right, +y down it to the left,
  and a cell runs half a cell either side of its middle. The picture is written at two texels a unit, as the
  tiles are (drawn at twice that and resampled), and ringed as the characters and props are (`add_contour`).
- **What a landmark says of itself** (`@landmark(kind, size, anchor, cells, ...)`): its picture's `size` in
  units (even each way) and where the middle of its `anchor` cell's diamond is in it; `cells`, the cells it
  stands on, each from the anchor (`rect(w, h)`: a footing with the anchor its nearest corner); `under`, the
  cells it passes over without standing on them (the way under an arch); `body`, a box round the part of the
  picture that may hide whoever stands behind it (all of what is solid above the anchor's line, unless it says;
  leave it unset: the game fades a landmark only where its picture is solid over whoever is behind it, read off
  its own pixels, so an arch's opening, a belly or the gap between legs never fades it); `glow`, `lights`,
  `emit` (below).
- **The game draws it in upright strips, each as deep as the nearest cell of footing in its column**
  (render/CLAUDE.md, *A landmark is drawn in upright strips*), so someone walking round it is in front of the
  part they are in front of. For that to look right: **the anchor is the footing's nearest corner** (or the
  middle of an arch's way); **what is drawn over a column of the screen stands on that column's cells**; **at
  ground level the art stays inside its footing** (what overhangs it is over heads, 50 units up and more);
  and **the footing is no bigger than what the art covers of the ground** (a cell of footing with nothing
  drawn on it is bare ground nobody can walk onto: the skull's first footing was a cell too wide each way).
- **In the game's hand** (`sprite_base`: `cel`, `blob`, `Limb`, `Poly`, `ink`, `shade`, `lit`): flat fills, one
  hard shadow tone away from the light (upper left), outlines in a dark version of each part's own hue, no
  gradients. The kit adds the big solids as the screen sees them (`box`, `drum`, `courses` of stone, and
  `lathe`, a round solid turned from its outline, a list of (height, half-width) from its foot up: the King's
  Game's chess pieces, the Titan's hearth) and `pool`, a round shadow on the ground under a thing. **A shadow is a pool under the thing, not its cells**:
  the footing's diamonds filled dark (`shadow`) were a square carpet under a skull.
- **A glow is a second picture of what is lit** (`glow=dict(period=ms, lo=, hi=)`, drawn on `g`: `glow_dot`,
  `glow_shape`, or any line or shape in a bright colour): the game lays it over the first as light (added),
  its strength rising and falling between `lo` and `hi`, each landmark in its own time. It is what makes a
  rune, an eye or a window alive, and it can be the whole of a thing (the Soul Well's column of fire is only
  on its glow, and hides nobody). In a bright zone added light shows little on pale ground: there
  `blend="over"` paints the glow instead.
- **Lights** (`lights=[dict(x=, y=, w=, rgb=, a=, mode=)]`, from the anchor on the screen, up is less) go to
  the game's light map with the terrain's own (`mode`: `pulse`, `flicker`, `spark`, or steady): they are what
  shows of a landmark across a dark zone, and nothing on a bright one. **`emit`** is what it throws into the
  air (`sparks`, `embers`, `mist`, `motes`, `falls`, `petals`, `wisps`; `rate` a second): a few, not a storm,
  for the particles are the fight's too.
- **What they cost.** A zone's landmarks are on the GPU only while it is the zone drawn (a texture a kind);
  the script says what each zone's come to and marks one over 20 MB (`ZONE_MB`): the Necropolis's seven are
  10 MB. A picture 300 by 340 units with a glow is 4.4 MB.
- **Judging them.** The gallery is for the drawing (silhouette, size against the character, where the
  footing is); **the game is the judge**: a zone made with `generate_realm.py --only <zone> --out <dir>` and
  looked at through the real renderer (the golden frames' `wonder_<zone>_1` and `_2` once it is in `worlds/`;
  a scratch harness on any cell before that: client/CLAUDE.md), walking round each landmark and under each
  arch. The gallery shows a glow at its full strength, added: bigger and brighter than the game, where it
  rises and falls between `lo` and `hi`.
- **The camera sees 225 to 460 units above us, by the window**: the world is drawn at `Constants.CAMERA_ZOOM`
  (1.6 window units a world unit, at the settings' zoom of 100%), so a 1280 by 720 window shows 225 units above
  whoever stands in its middle, a laptop's 1512 by 982 307, 1920 by 1080 338, 2560 by 1440 450, and the MMO zooms
  a window taller than 1472 in until it shows no more than its player is told of (`Sight.zoomToFit`: 460 at
  the most). The harness's 1600 by 900 shows 281 (measured 2026-11-28: a picture is about 1000 units across and
  570 down, the King's Game's board, 24 cells and 960 units across, filling 1420 of a picture's 1500 pixels; the
  HUD's top bar covers the top 40 of them. It was written here first as 420, from a bigger window), so a tall landmark's
  top is in sight only from beside it, level with it, or from behind it (where it fades): from in front, its
  foot is already up the screen. Keep what matters of it under about 270 units over its foot (the Kingsblade's
  pommel, first at 360, was off the screen even from beside it), and less at its far end, which is ten units
  further up the screen for every cell further back. The Elder Oak's crown, first drawn up to 540, was off the screen
  from everywhere in front of the tree, and lowered it was still a cap seen only from beside the trunk; drawn
  **wide** instead (2026-11-29: 880 units across, limbs forking low from a trunk at 0.6 of its height, an arm out over
  the way and one over the pool, the lanterns hung from them), it fills the top of the screen from the way in. A
  thing that has to read as huge from in front grows sideways and toward the viewer over people's heads, not up.
  The Frozen Leviathan's fluke, at the berg's far end, was out of sight from beside it until the berg came down by a
  seventh.
- **Parts don't make a thing: a mass does** (the Fallen Ark, 2026-11-29). An engine, three bare frames and a fin set
  out in the dust read as scattered parts; one broken length of hull lying between them (plates, portholes, its
  livery, torn open at one end with its frames showing) made them one ship. A long round thing turned a little off
  square across the screen (22 degrees) shows its rings as narrow ovals and still reads as long: exactly across, its
  frames were edge on, upright bars. Where two landmarks' footings meet, close the one- and two-cell gaps along their
  seam, or the audit fills them.
- **A figure drawn in parts reads as a doll** (the Colossus's first, 2026-11-28: tubes for limbs, a box for a chest, a
  slab for a cloak, legs spread from little hips like a pair of compasses; the owner's word was "terrible"). Redrawn,
  2026-11-29: every mass a smooth outline through a few points (`landmarks_acropolis._cr`, a Catmull-Rom curve), a
  leg's outer and inner edges each their own (the calf swells high outside and low inside), an arm one `Limb` from
  shoulder to wrist (an arm of two, or a ball for a shoulder, was a doll's joint), what makes him a kind of figure at
  a glance (a cuirass cast with a chest, a skirt of straps, greaves, a round shield with a sun on it, a cap of curls
  under a gilt band) and one mass that ties him together (a cloak streaming out behind). His head is drawn at 1.15 of
  a man's for him, to read from a screen away.
- **A point worked out for the decorator's `lights` or `emit` about a zero anchor is moved by `m.ax`, `m.ay` before
  it is drawn**, or it lands in the picture's corner (the Ark's lamp, spark and fin lamp at first); and the gallery
  adds a glow at its full strength, which made the Ark's bell a white blob there and was right in the game.
- **A crown's clumps sit on its limbs, not centred on them** (centred, they hid the limbs), and leaves high over near
  ground are drawn low on the screen: an arm's tip over the way comes down on the screen to the trunk's foot.
- **Solids of flat faces** (the kit's `hull`, `solid`, `tones`, `mask_of`, `clip_to`; the Tundra's ice and rock): a
  mass from a cloud of its corners, each face one of three tones by how it is turned to the light (its top
  lit, its left face mid, its right in shade, as `box` has them), a line only where the tone changes. Tall
  and narrow, a hull reads as a crystal: a berg wants broad masses with low peaks, a cliff tiers (a broad one,
  a narrower one set back on it, snow on the ledge between, strata across their faces); the Frostfall's first
  crags were blades of crystal.
- **Something seen inside ice** (the Leviathan's beast): drawn on a layer of its own clipped to the ice's
  faces (`mask_of` what `solid` returned, `clip_to`) at four fifths, a milky veil over the lit faces after.
  It reads through the lit and the mid faces and not the shaded ones, so set it behind the side the light is on.
- **A thing raised off the ground** (the galleon's bow, reared up on its broken end): its footing is the
  cells it touches, and the cells under its raised part, over heads, are its `under`, open ground drawn in
  front of it; a footing under art in the air was ground with nothing on it. (And `Limb`'s widths are half
  its breadth: the toadstools' first stems were twice as thick as meant.)
- **Pools that overlap add up**: past an alpha of 100 the picture's contour (`add_contour`) rings the overlap, a dark
  lens on the ground (the Sky Arch's first shadows, a pool under each leg and one under the way). Keep overlapping
  pools faint enough that together they stay under it (58 and 30).
- **An arch's opening never fades it** (since 2026-11-29): a landmark fades only where its picture is solid over
  whoever is behind it (`LandmarkMask`, read off the picture's own pixels as it is decoded). Until then the test was
  a rectangle (`body`) which took in an arch's opening, so the whole arch faded for anyone walking the nave behind
  it, whom nothing hid (the Rose Window's), and the boxes cut down to keep clear of the openings (the Colossus's to
  its torso) left whoever stood behind the parts they cut hidden with no fade. Those boxes are gone: leave `body`
  unset.
- **`cel`'s `hi` lights the side away from its shift**: a rim of light down a thing's left, the light's side, is
  `hi=(+x, 0)`; a negative x put it on the right, over the shade band (the Colossus's first legs).
- **A broadside arch of rock can be drawn flat** (the Sky Arch): its front is its outline in (u, z) with the opening
  cut out of it, and the same outline shifted up the screen by its depth, drawn first in its top's tone, shows over
  the front as its top. Keep that copy to the span: on the legs' sloping flanks it showed as flaps at their feet.
- **A lit thing at dusk keeps its light in what is lit** (Old Jack): a halo of glow over the whole pumpkin, added,
  washed it to pale yellow; the light in the cuts and a small deep halo round the face read as a candle inside.
- **Judge a lit landmark's drawing apart from its glow** (the Moon Lotus): the gallery adds the glow at its full
  strength, which hides the drawing under it (the lotus was a white blob there). Look at the base alone and with its
  glow at `lo` and at `hi` over the colour of the ground it stands on (group 4's scratch `view.py` does it). The
  lotus with every petal lit on its glow was white even at `lo`; the light from its heart, a soft halo and its
  petals' insides faintly lit kept their pink and their lines, and its pod gold in its own light, not white.
- **A face front on wants its features low** (the Jaguar Gate): from its forecourt, three cells in front of it, the
  view reaches about 220 over its foot, and the head's brow and ears were off the screen until everything over its
  upper lip was drawn at three quarters of its height (`_jz`), its jaws and the way through them as tall as before.
- **Glyphs in square blocks read as sums** (a stela's first ÷ and ×): rounded blocks, each with a face, a curl, a
  knot of dots or a shell cut in it, read as writing.
- **What swings back stands higher on the screen** (the Great Orrery's worlds): a part of a landmark that is Y units
  behind its middle over the ground is drawn Y / 2 higher. Worlds swung back on arms as high as those out to the sides
  were over the picture's top and every camera's reach; keep a thing's height plus half how far back it is under
  about 210 over its middle, and lean on what goes out to the sides (along u) for width.
- **A round thing seen from above in rings** (the lotus's petals, the orrery's rings and plinth): a ring of radius R in
  a plane is points `c + R (cos t a + sin t b)`, each drawn at x and up, its depth seen at half (`_proj`); draw the far
  half of every ring before what is inside it and the near half after (`_runs` splits a ring by depth). A petal is the
  same: the cupped rings' near petals show their backs.
- **A tower of many roofs is drawn as if seen from lower down** (the Nine-Roof Pagoda): nine roofs in the camera's reach
  is a storey every seventeen units, and a pagoda's roofs reach out far past its storeys, so drawn as the camera truly
  sees it each roof's near corner hung lower than the storey over it and the nine stacked into one cone with red
  stripes. A storey shows between two roofs by its step less the roof's rise less 20 x its overhang in cells x the depth
  the tower is drawn at: the tower over its platform is drawn with its depth at a third of the truth (`SQUASH`, its
  platform true), its roofs nearly flat (a rise of 4) with their eaves swept up at the corners, a fascia of vermilion
  under each, and the storeys show as red bands.
- **A figure of light burns out to white over anything pale behind it** (the Idol): her light is added, and wherever the
  ground up the screen from her was pale (the plaza's steel, a drift of flagstones the land laid in the wonder's rim, a
  mast standing behind her shoulders and its light) she went white; against wet asphalt she kept her cyan and magenta.
  Lay the ground up the screen from such a thing dark, as far as it rises (set it: a cell left None takes the land's
  drifts), and keep lit props off that band. The gallery's floor showed none of it.
- **A landmark's `lights` light the ground at their own point on the screen**: written at the height of what sheds them
  (the Idol's middle, the Sun Engine's sun), they lit the ground up the screen behind the landmark, where it burnt its
  yard of steel and her plaza white. Put them at its foot (`y` a little under 0), as wide as the ground it lights.
- **A sun in a cage** (the Sun Engine): a glow added over steel shows the steel through it, so its sun is a disc of fire
  in the picture as well (it hides the torus's far half behind it) and its light on the glow, cut away along the ribs
  that pass in front of it (a line in CLEAR on the glow). A ring lying flat is drawn in two halves, the far one (its
  inner wall and top) before what is in it, the near one (its outer wall and top) after.
- **A wonder's landmark can move as a curio does** (the Grand Wheel, the first, 2026-12-12): `frames` and `fps` on its
  `@landmark`, each picture `m.phase` through a turn that comes round to itself (the wheel turns one cabin's step, its
  cabins hanging straight down from their pivots in every picture). It costs what a curio's frames cost, at a wonder's
  size: the wheel's four pictures 272 by 288 with their glow are 13.4 MB of the Carnival's 25.5 (`ZONE_MB` 26), so its
  ticket booth and its mirrors went without a glow of their own. A wheel broadside to the screen is a true circle (the
  plane of `u` and height is the screen's), its footing a band of cells along its foot (`_band_cells`), a deck drawn over
  all of it; seen from up the screen (the pier's road comes down it) it is in sight whole, and from in front only near it.
  **Keep what turns narrow** (the Great Lift, the second, 2026-12-13): a headframe's wheel turning over its shaft, its
  four pictures 146 by 276 and no glow, 3.4 MB; what stands still beside it and is wide (its winding house, the rope
  from the wheel's top to its gable) is a landmark of its own drawn once, the rope in the still one's picture. The
  Ironpeaks' ten kinds came to 14.8 MB.
  **The Maelstrom** (the third, 2026-12-13), a tower of water turning with three ships caught in its wall: six pictures
  212 by 320 and no glow, 8.7 MB, a third of a turn over them (its ships' step), its bands and the foam on its skirt a
  sixth of a turn apart (a third of a step a picture, so the eye reads them going forward: a step of two thirds reads
  backward) and its crest's lobes going round half as fast. A ship caught in it is drawn where it is on its path (a
  height that rises and falls with its angle comes round with it), upright, heeled along the path and turned to face the
  way it goes; one behind the tower drawn before it, so only what of it shows past the tower's sides is seen. The wreck
  it threw out, wide and still, is a landmark of its own. The Reef's ten kinds came to 19.0 MB.

### The finish (the sprite quality pass, 2026-12-11)

The Citadel's, the Wildwood's, the Tundra's and the Archipelago's landmarks and curios were redrawn or finished on a
kit added to `generate_landmarks.py` (nothing that was there changed, so no other zone's picture moved):

- **`done(d, fn, rim=, rim_k=, deep=, deep_k=, lw=, line=)`** draws a part on a layer of its own and finishes it
  whole (`finish`): a band along its edge toward the light (upper left) lifted a step (`lit_px`, `lit` worked on every
  pixel), a band along the edge away from it sunk a step (`shade_px`), and one line `lw` wide round the whole part in
  the ink of the colour it borders (`ink_px`) or in `line`. Its own lines inside stay light, so a part reads as one
  inked thing: the tiles' made things' `_done`, for pictures. It works only on the part of the layer with anything on
  it (a margin past it as wide as its furthest reach), so a small part on a big picture costs little.
- **`band(d, mask, toward, width, col)`**: a band `width` deep inside a region (`mask_of` of faces, or what `lathe` or
  `done` returned) along its edge facing `toward`. What a solid of flat faces wants: **a hull's faces are triangles,
  and a bevel drawn round each was a crazed pane** (the first ice slabs); take each tone's faces as one region (lit, mid,
  shade) and band that: a bevel of light along the upper left of what is lit, the deep of ice or a rock's foot low in
  what faces us, a bounce of the snow's or the grass's light along the foot of what is turned away
  (`landmarks_tundra._ice_finish`, `_rock`; `landmarks_citadel._stone_finish`).
- **A lathe's piece** (the chess pieces): veins clipped to its mass, a bounce of light up its shaded side and a bevel
  down its lit side (`band` on the mass `lathe` returns), gilt bands at its collars (`landmarks_citadel._turned`).
- **What changed, and why**: the old pieces were flat fills with thin lines; what read better at the game's size was
  bold outer ink, a lit and a shaded side, the colour of a stuff (snow lilac-blue in its shade, whitewash lilac, ice deep
  blue low and white at its bevel, a red boat bottom up) and **one touch of story** a piece (a tip-up's flag sprung by
  an ice hole, a fish frozen in a slab, a fairy's door in a toadstool's stem, boots on the Elder Oak's step, the
  farmer's hat on the hay, a plank scored with a castaway's days, a lei on the tiki). Detail inside a part that has
  no tone of its own (grain, rings) is lost at the game's size.
- **The index must not move, and it is worked out from the art**: a landmark's `body` is the box round the opaque
  part of its picture (its first frame's), so a redraw that reaches a unit further left, up or right than the old
  changes `landmarks.json`. Keep the extents: a pennant, a foam's droplets, a fish rack, a twinkle on a corner, a
  toadstool at a root's foot each moved the box once; move or trim them, never set `body` by hand. Agent 38's
  `rk.py` (`review/38-…/tools/`) renders kinds into `sprites/landmarks/` without the index and says, of each that
  moved, which edge and where its pixel is.
- A polygon's `outline` width is drawn inside it (PIL): a bolder outline doesn't widen a silhouette; moving its points
  does.
- **The Necropolis's, the Colony's and the Cinderlands'** (the same pass, after): the wyrm's skull redrawn as a solid
  (a lit top running back from its profile, narrowing to nothing at the snout so the snout's reach is kept, its side, its
  underside and jaw in a cold lilac, a window of bone, holes lit on their far wall), its ribs and wing as finished bone
  and torn leather, the monoliths on plinths, the Soul Well's wall in toned stones with skulls set in it; the anvil
  given a pinched waist (broadside, its ends are edge on: only its near face is drawn) and a red-hot horn; the shards
  and the Ark finished. What they taught:
  - **In a dark or molten zone the light comes from below**: `landmarks_cinderlands._put_lit` draws a solid on a layer
    and bands its regions with the lava's orange along the foot of what faces us and, stronger, of what is turned away
    (`_lit_from_below`); it is what makes the Cinderlands' iron and basalt read as standing in fire. Hot iron is rings of
    colour clipped to the solid's faces, eight steps from the iron's own violet to orange at the hot point; five steps
    showed as a target.
  - **`solid` under `done` keeps its own outline** (`lw` 1.5): its lines are centred on the edges and its tips reach half
    a line past them; with a thin one and only `done`'s ring (which is inside) every crystal's reach shrank a unit and
    moved the index. Likewise a `lathe` drawn with no line under `done` is half a unit narrower each side than one with
    its own: widen its profile half a unit (the hearth, the hab).
  - **What moves the index is a small thing at an extreme**: a rag knotted round a rib, moss at a monolith's foot, a
    line three wide along a wall's foot (half its width past the edge), a windsock's tail, a bellows' nozzle, a boss on a
    beam's end. `rk.py` names the edge and the height; pull the thing in rather than the part it sits on.
  - **A moving curio's index is its first frame's**: its beat can be re-timed freely as long as frame 0 reaches what the
    old one did (the spatter cone's five frames now swell, burst, top out, fall back and land, frame 0 the low swell the
    old frame 0 was).
  - **Judge a lit thing without its glow**: the Soul Well's wall under its column at the glow's middle strength is a
    white wash; the stones and skulls are seen only with the glow off, which is how they read when the column is low.
- **The Dunes', the Acropolis's, the Hollow's and the Tangle's** (the same pass, after): their biggest pieces redrawn
  rather than finished, since a finish on the old shapes left them reading as before. What they taught:
  - **Bands must be wide to show at the game's size**: `cel`'s shade band a few units deep on a limb forty across was
    invisible; the Colossus reads as bronze only with `landmarks_acropolis._metal` (a shade band about a third of the
    mass with a deep core and a rim of reflected light at its very edge, a lit band with a hot streak of sun in it), and
    the horse as a barrel only with its belly's shade thirty units deep (`_planked(core=, hi=)`).
  - **A carved round body is lofted, not hulled** (`landmarks_dunes._loft`, the sphinx): sections along it from the far
    end to the near, each filled in the tone of what faces us and ringed in its side's shade, its rounding's mid and its
    top's light; `_clean` (a `ModeFilter(7)`) wipes the sections' seams out, and a swell lofted onto a body (a haunch, a
    shoulder) draws only its outer arc (`arc=60`), or its hidden top is painted over the body's.
  - **A pumpkin is ribs** (`landmarks_hollow._pumpkin`, Old Jack and his kin): each lobe its own tone by where it is
    round the globe, lit down its left and turning into its groove on its right, the underside dark, the dusk's cool
    light along the far edge, a gloss on the lit shoulder.
  - **A solid in the noon sun** (`landmarks_dunes._fin`): a bevel of sun along the upper left of what is lit, the sand's
    warm light thrown up the foot of what is turned away; a white stone's ring is `ink(LIME)`, not the ink of its pixels
    (white's ink is slate blue, and the pyramid's lit edge came out violet).
  - **A built thing reads built by its courses** (the Jaguar Gate's blocks, the Rose Window's stones each lit along their
    top): drawn clipped to the mass, under its features.
  - **`cel`'s `sh` is where the light pushes the shape**: `sh=(0, +k)` leaves the shade along the bottom; several old
    pieces (the fallen column's drums, the hand) had it along the top.
  - **The story is a big thing a player can name from a screen away**: a robbers' hole and their rope, a stela between
    the sphinx's paws, the carvers' ladder against Old Jack, a soldier's crest in the horse's hatch, gulls on the
    Colossus's rays, a face carved weeping in a rock; small touches (a ring, a map) are for the close look only.
  - **What moved the index this time**: blocks laid in front of a footing (outside it, which the footing rule forbids
    too), a drift's toe, a broom's tip, a pole's stroke 0.4 wider at its top, blades a unit wider; and a bird on a
    post's top that reached a moving curio's top rows (the generator's assert).
- **The Aerie's, the Shogunate's and the Metropolis's** (the same pass, the last): every big piece redrawn, on two
  new functions in the kit (nothing that was there changed). **`tint(d, mask, rgb, mode)`** multiplies (a shade) or
  screens (a light) what is already drawn under a mask, keeping its colours and its detail; **`light_mass(d, mass, sh,
  hi, ...)`** lights a mass drawn in its flat colours and its details first, as a painter shades over local colour: the
  crescent of it `sh` deep from the light multiplied, a core in it, the ground's light screened into its very edge, a
  lit crescent and a hot streak toward the light. `_metal`'s opaque bands paint over what is under them; `light_mass`
  is for a mass with something on it (a world's lands and clouds, the bell's bosses and verdigris, the umbrellas' rings,
  a stone fox, a crate's paint). What they taught:
  - **Brass and lacquer read as stuff by their bands, as bronze did**: a ring of the orrery is a round bar (`landmarks_
    aerie._tube`: inked, its half from the light in shade, a lit stripe toward the light and a glint where the ring
    turns most to it), a pillar of the Sea Gate glossy lacquer (`landmarks_shogunate._lacquer`: a third in shade, the
    sea's light in its edge, a shine down its lit side).
  - **A roof's two faces in two tones are a tower**: the pagoda's nine roofs, both faces one blue-grey, were a cone of
    stripes; its left faces lit with a bevel of sun along their eaves and its right faces deep, they are a tower lit
    from the left.
  - **Rock afloat reads by its underside**: the isles' cones were slabs until crags hung under them (`teeth`: small
    hulls drawn first, the mass covering their roots) and the sea of cloud's white light was thrown up into their
    undersides. A bevel on the faces `mask_of` gives of several hulls crazed across faces hidden under others: band the
    tone regions **as they show** (`landmarks_aerie._tone_mask`, the pixels of one tone).
  - **In the night city the light is the thing's own**: the Sun Engine's steel is warm on every face turned to its sun
    and in the city's cold light on the rest, and the warm rims are on its glow too, so they pulse with the sun.
  - **A figure of light is cel-shaded in light** (the Idol, redrawn as a chibi singer: a big head, big eyes, a mouth
    open in song, twin tails in long curls): each part its fill, a deeper band down its right, a pale rim down its
    left, all at its glow's alpha; outlines smooth through a few points (`landmarks_metropolis._cr`), not slabs.
  - **The story**: a crank on the orrery's drum and a face on its sun as stern as its Orreries', a step stool under the
    telescope; a rope bridge's broken end hanging off the great isle, a kite from the meadows snagged in a pine, a roc's
    feather; a cherry in bloom at the pagoda's corner, the bell's red and white rope, a heron resting on the Sea Gate's
    lintel, crabs at the sea lanterns' feet; fans' offerings at the Idol's dais (a bear, a bouquet, light sticks), a
    technician's ladder and hard hat on a pylon of the Sun Engine, a warning sign on its coils, a fan's pennant on the
    projectors. A touch on a landmark that stands in a row is met once a lantern (the crabs along the pier).
  - **What moved the index this time**: water poured from a paddle's tip (a round stroke's cap reaches past where it
    starts: start it inside), a rail's ink 0.4 wider, a screen's cross-rail, a ring's ink, a spray's puffs, the grass
    skirt's teeth half a unit wider. A centred line (`d.line`) reaches half its width past an edge where `done`'s ring
    is inside it: an umbrella's rim drawn by the line kept its reach only with the line put back.

## Curios

```bash
python3 scripts/generate_landmarks.py --gallery /tmp/c --zone citadel --curios   # look at a zone's
python3 scripts/generate_landmarks.py --zone citadel --curios                    # -> sprites/landmarks/, the index
python3 scripts/generate_realm.py                                                # ...and stand them in the world
```

The small things scattered over each zone's wilds to come upon (design/mmo.md, *Curios*): a windmill, a
camp, a boat at anchor, six kinds a zone. **A curio is a landmark** (everything above holds: units, footing,
depth, the hand, glow, lights, `emit`), drawn in a module of its zone's own, `curios_<zone>.py`, and registered
with `@curio(...)`, which is `@landmark(...)` and where the generator stands it:

```python
@curio("citadel_windmill", size=(156, 182), anchor=(77, 165), cells=rect(2, 2), lands=("pasture", "fields"), many=5,
       frames=6, fps=5)
def citadel_windmill(d, g, m): ...
```

- **`lands`** are the zone's lands it may stand in, by their keys (`generate_realm.ZONES`' lobes: what a camp's
  `area` says); none said, anywhere in its wilds. **`many`** is how many of it the zone has at the most.
  **`on="water"`** stands it out in the zone's water (or lava, or cloud), all its footing in it, a few cells
  off a shore: a boat, a buoy, a whale. A kind is `<zone>_<name>`, and one zone's.
- **Small.** Footing of one to six cells, pictures mostly under 170 units each way: a hut, a cart, a statue.
  They stand many times in a zone, so nothing that would be odd to meet five times in a land, nothing a
  player could take for a mob, a chest, a door or someone to talk to, and no letters.
- **What makes them worth standing is that they move**, by the cheapest thing that serves:
  - **`sway=units`** (free): the game shears the picture about its anchor's line with the wind where it
    stands, its top over by that much at the most. Cloth, rigging, a kite, a tree, a balloon: whatever
    should move is high in the picture and what stands on the ground is low.
  - **`emit`** (free) and **`glow`**, **`lights`**: a chimney's smoke, a fire, a lantern, as any landmark.
  - **`frames=n, fps=`**: the function is called once a picture with `m.frame` (0 to n - 1) and `m.phase` (how
    far through the turn, 0 to 1, never 1), and the game shows them in turn, round and round. For a part that
    must really turn, pump, tip or bob. **It must loop**: draw from `m.phase` so the picture after the last is
    the first (`angle = m.phase * 2 * math.pi / spokes`: a wheel need only turn through one spoke's angle), and
    draw everything that doesn't move the same in every picture. Each picture keeps two units clear at its top
    and foot (the script asserts it: they lie one under the other in the file, and the game reads a little
    past a picture's edge).
- **What they cost**: a picture is `w * h * 16 * 4/3` bytes of texture, twice that with a glow, and that for
  every frame: a zone's six come to 3 to 7 MB (the script says), where 8 frames of 184 by 216 was 6.8 MB by
  itself. So one that has `frames` is small (under about 150 by 170 with 4 to 6 pictures) and has no glow (what
  is lit is painted into the pictures, a lamp blinking by being lit in one of four, with a `lights` entry at
  its foot). A glow has one period for the whole picture: parts that light at different times are `frames`.
- **Standing them** is the generator's (`Block.place_curios`, the last step of a block, in *The MMO's world*
  above: after everything, so nothing else moves for them). It reads the index, so **write the index
  (`--zone ... --curios`, or the whole script) before making the world**, and after adding or taking away a
  kind, or changing what one stands on, make the world again.
- **How they were drawn** (2026-12-04): the Citadel's windmill, balloon and camp by hand as the pattern, the
  other eighty-one by three agents one after another, a group of zones each, to a brief with the rules above
  and a table of the eighty-four ideas; each zone's six took an agent about three minutes and ten thousand
  tokens a curio, looked at in the gallery two or three rounds each. What they learned is in the rules above;
  and: never import one curios module from another (it registers that module's curios under the importing
  zone, since `load_zones` says whose a module's are as it imports it), and a figure drawn front on in a few
  shapes reads as a totem (turn it side on, give it one gesture).
- **Redrawn** (2026-12-11, the sprite quality pass: the Citadel's, the Wildwood's, the Tundra's and the
  Archipelago's) on the finish above (*The finish*), each picture's size, frames and index kept. What it taught for
  curios: **a thing of the game's own kind reads as that kind** (wicker crab pots in domes were beehives; creels lying
  along the jetty read); a heap of soft things is a mass of mud unless each layer has its own tone and a fringe (the
  sled's pelts, stacked as folded slabs); **an upturned boat shows its bottom** (red antifouling up, a white boot-top,
  blue topsides); a moving one's extra (the bell buoy's ring, drawn only at the ends of its swing; the geyser's spray)
  goes in frames that already move, and drawn steam with an alpha over 100 is ringed by the contour, so steam is the
  `emit`'s. The Necropolis's, the Colony's and the Cinderlands' eighteen after (each with its touch: a skull in a gibbet
  cage, a lily laid by the angel's candles, a wreath on the coffins, coins in the gargoyle's basin, a skull looking out of
  the barrow, a candelabra on the organ; a windsock flapping, a rover holding up a crystal, a pool of oil round the
  wellhead, the surveyor's case, a parachute collapsed by the pod, a garden under a glass bell; a quarrier's pick in the
  obsidian, a sack of sulphur, a crown on the sentinel, a chimney standing over the burnt hut, eggs that rock as they
  glow): **a figure drawn in one layer reads as a slab** (the angel's head and hands drawn with her robe were one
  silhouette; on a layer of their own, inked, they read), and **an inked ring round something thin and pale turns it to
  ink** (the hab's glass bell): thin pale things are drawn after the ring, unringed.
  The Dunes', the Acropolis's, the Hollow's and the Tangle's twenty-four after, each finished with a real lit and
  shaded side and given its touch: a ring and a gilt bracelet on the colossus's hand, coffee set out on the nomads' rug,
  a flower grown in the skull's eye, the noria's jars pouring as they come over, the wind pump's blades painted by turns
  so its turning shows; poppies in the fallen column, the sculptor's drawing by his unfinished god, wine run from the
  press into a jar, offerings at Pan's step; a cauldron under the witch's hut, a moon carved for the wolf to howl at, a
  jug of cider on the barrels, the coachman's hat left on his box, a cobweb on the carousel; the day's catch in the
  dugout, nectar dripping from the flytrap's lip, a map on the explorer's crate, a face carved weeping in the rock.
  The Aerie's, the Shogunate's and the Metropolis's eighteen last, each lit whole and given its touch: a barometer on
  the wind mast and its sock flapping, a grin painted on the kite, a chick hatching from the roc's egg, scorch marks
  round the coil's foot, the compass's star cut in facets, the skiff's propeller turning; rice bales at the pump hut, a
  key and a jewel in the foxes' mouths and fried tofu before the shrine, a frog on the scarer's basin that jumps at the
  knock, a duck afloat in the bath, the snake's-eye rings on the umbrellas and the maker's bare frame, the carp scaled
  and wide-eyed under a turning pinwheel; the Idol herself among the pylon's posters, a ginger cat asleep on the server
  kiosk's step, a smiling face sprayed on the vent stack, flowers in the planter, a crate slung from the crane's hook,
  indigo curtains with a fish on the noodle cart.
- **The Arcanum's six** (row 8b, 2026-12-12, on the finish and the sprite quality pass's bar from the first): a waystone
  of the rune fields afloat over its socket and bobbing, three pebbles going round it a third of a turn over its four
  frames; a scribe's desk out in the library's ruins with a quill writing in its book by itself, to and fro along a line,
  the scholar's spectacles left on the pile of books; a geode of the crystal gardens split open and lit (its glow and
  its motes, no frames), the gardener's trowel left by it; the marsh's still, a copper pot over its fire with the brew
  bubbling in its globe and its coil dripping green into a flask; a stargazer's dome on the heights, its telescope nodding
  at the sky; and anywhere a flying carpet hovering with a ripple running along it, a cushion and a teapot on it. **Runes
  cut in a stone are shapes, never letters** (the first waystone's read X, phi, A and F down its face: a curio has no
  letters), and **a thing set on a pot stands in its neck** (the still's globe first hung a hand's breadth over its pot).
- **The Carnival's six** (row 9b, 2026-12-12): a high striker on the midway, its puck shot up its scale to ring the bell
  and falling back over its four frames, the mallet leant on its pad; the human cannonball's cannon in the big top
  grounds, red with gilt bands and stars on a carriage of spoked wheels, a ladder up to its mouth, a whiff of smoke out of
  it (its `emit`) and the cannonball's helmet left by its wheel; an empty carousel in the hall of mirrors' gardens still
  turning a pole's step over its frames, its brass poles bare; a handcar on a stub of track at a buffer stop in the ghost
  train's yards, its handle pumping by itself, its lantern blinking violet, a crow on the buffer; a candy-floss cart on
  the pier, its floss spinning in its drum, a puff of it caught on its umbrella; and anywhere a bunch of balloons tied to
  a sandbag, swaying. **Nothing a land's own mob is stands about as a curio** (a carousel horse off its pole in the
  gardens is the gardens' Carousel Horse to whoever sees it): the carousel's poles are bare, which is the story. **A
  thing that turns is drawn with the symmetry of its step**: everything on the carousel's turning part (eight poles,
  sixteen panels of two colours, sixteen bulbs in two) comes round to itself after a pole's turn, as the Grand Wheel's
  do after a cabin's (two dozen cabins, four dozen spokes, eight dozen bulbs in fours of colour: a pattern of five would
  jump as the frames came round).
- **The Ironpeaks' six** (row 10b, 2026-12-13): the work of worked mountains, left where the miners, smiths and woodcutters
  downed tools, and some of it still going: a blasting charge in the quarry, a boulder drilled and packed with red sticks
  of powder, its fuse sputtering (its `emit` of sparks), the wire run to a plunger box on a crate; a trip hammer in the
  forge vale, its cam wheel turning and its head on its oak helve rising and falling on a bar glowing on its anvil (four
  frames, the blow's sparks drawn in the third and `emit` beside it); an old boiler gone to rust in the slag heaps, its
  safety valve still puffing steam (`emit`), its firebox's door hanging open on a glow painted in; a fir log on a sawbuck
  on the pine steeps with a bow saw half through it, sawing to and fro by itself (four frames), sawdust falling (`emit`
  of motes); the giant's clay pipe dropped on the causeway, its bowl still smoking, a face moulded on it as clay pipes
  have, a sparrow on its stem; and anywhere a waymarker cairn, an iron crook out of its top with a brass bell swinging
  from it (four frames). **A saw cuts across what it saws**: the bow saw's first blade ran along the log, its length the
  log's; across it, it reads as sawing. **A hammer lands where it falls**: the trip hammer's first head came down a
  span short of its anvil and through the ground; the pivot's height and the helve's length are worked out from where the
  bar lies on the anvil at the blow. No cart stands as a curio where a Runaway Cart is the forge vale's mob, and no mob's
  likeness anywhere.
- **The Reef's six** (row 11b, 2026-12-13): what the sea left behind when it went out, some of it still going as if the
  water were there: a smoker of the deep sea floor in the coral forest, a chimney of minerals crusted orange and white still
  smoking (`emit`), its tube worms' red plumes waving at its foot (four frames); the kelp-cutters' drying rack in the kelp
  woods, the woods' blades hung over its pole and swaying (`sway`), a basket of them and a sickle under it; the biggest
  sandcastle anybody ever built on the tide flats, its moat still wet, a red bucket and a spade by it, its pennant flapping
  (four frames); a ship's helm on its pedestal in the wreck field's silt, a plank of her deck under it and the binnacle
  beside it, its wheel turning a little in the wind (four frames, a spoke's step); a fountain of the drowned city still
  running, the sea's water out of a stone fish's mouth into a shell and over into its basin (`emit` of falls); and anywhere
  a channel marker, a pile banded red and white whose lamp still blinks for ships (a glow painted over, the zone being
  bright). **Nothing a land's own mob is**: no eel, urchin, pufferfish, anglerfish or clam stands about as a curio (the
  Pearl's clam is a wonder's, the size of a hall). Its curios came to 4.8 MB.

## Wildlife

```bash
python3 scripts/generate_wildlife.py                   # -> sprites/wildlife.png, sprites/wildlife.json
python3 scripts/generate_wildlife.py --gallery /tmp/w  # every pose three times the size, and every look at the game's
                                                       # size beside a character on its ground (--only rabbit,crab)
```

The small creatures of the MMO's zones (design/mmo.md, *Wildlife*; client/render `Wildlife`, which says what
lives where and how each goes on, and `WildlifeSprites`, which reads these two files). One sheet: **a row a
look** (a creature in one zone's colours: `rabbit`, `hare_snow`, `crow`, `butterfly_blue`), **a column a
pose** (seven), in cells 24 units square at **three texels a unit**; and the index, which says which row each
look is and which columns are its poses standing (`idle`), going (`move`), in the air (`fly`) and with its head
under (`dip`).

- **A pose's list is a sequence the client's beat goes round**, so it says how long each picture is held: a
  bird's `fly` is `[3, 4, 5, 6]` (out, down, folded, up), a butterfly's `[0, 1, 2, 3, 2, 1]`. At rest a hopper's
  and a flock's beat goes four a second (`IDLE_BEATS`, the client's `Wildlife.IdleBeats`, each creature from a
  beat of its own), so their `idle` is their life at rest in quarter seconds, written with `seq((column, beats),
  ...)`: a rabbit sits, flicks an ear and blinks, sits up to look about; a bird pecks, looks up and sings; a crab
  snaps its claws; a lizard does a push-up and flicks its tongue; a rat sits up; a frog croaks. A hopper's run is
  four pictures a stride (push off, stretched out, gathered, landing), its look's `move`, in that order.
- **Three texels a unit**: the game draws a unit of a creature a canvas pixel across times its kind's `size`
  (about 1.2), which at High on a HiDPI screen at the camera's widest is about four of the screen's: at two
  texels a unit the sheet was blown up near twice there, soft beside the characters. A fourth texel would be
  twice the graphics memory again for nothing at the widest view.
- **A look is a drawing function and a palette** (`also(name, fn, poses, **colours)`): the same rabbit is the
  Citadel's brown one, the Tundra's white hare (its ears tipped dark, as an arctic hare's) and the Hollow's dusk
  one. **In the characters' hand, chibi**: a big head and a big glossy eye (`eye`: dark, a catchlight toward
  the light and a fleck away from it; a frog's with a gold iris), a blush, each part a `mass` (a flat fill, one
  hard shadow band down and right, a rim of light up and left, patches of other colours clipped to it and
  shaded in its band, a gloss on what is round, and one line round several shapes drawn as one, `_ring`, so a
  body and its head have no line across their seam), ringed as the characters are (`add_contour`).
- **Drawn facing right**, standing on the line `FOOT` down the cell, the middle of it across: the client turns
  one over that is going left. **What flies is drawn from above** (a bird's flying columns, a butterfly, a
  dragonfly, a soaring bird, a koi under the water), since the client turns it the way it flies: a bird flying
  to the right, a butterfly head up. A bat and a drone are drawn upright and never turned.
- **A bird from above is its wings' shape** (`_top_wing`): a wrist forward of the root, a tip swept back, a
  trailing edge scalloped by its feathers (a raptor's broken into spread fingers), a band of lighter coverts
  along the leading edge, a round head with an eye each side. Wings straight out with even depth, a rectangle
  for a tail, were an aeroplane. The beat is four shapes of the wing (out, swept down, folded back along the
  body, rising forward), not one wing at four spans.
- **What is afloat is cut at the water** (`_cut`, `WATER`), a bright broken line along it; the client draws the
  ring round it. Glass is see-through (a dragonfly's wings at about half, tinted with its body; under about 100
  of alpha it gets no ring and reads as sticks).
- **Clear of its cell's edge by two texels**, every pose (`WildlifeSpritesTest`): a picture is turned and
  filtered, and one that touched its edge would show its neighbour's. A soaring bird's fingers and a lizard's
  tongue are what reach it first.
- A look the game doesn't use, or a kind of the game's whose look isn't drawn, fails `WildlifeSpritesTest`:
  the kinds are `Wildlife.Fauna` in the client, each naming its look.
- What the redraw taught (2026-12-09): judge them at the game's size first (`wildlife_scale_2x.png`, then the
  render bench standing in a zone): a part that reads at three times the size (a crab's claw as a pointed
  lozenge, a koi's fins out square, a swan's neck shaded in a band) is noise at the game's; what reads there is
  a silhouette (a pac-man claw, googly eyes on stalks, a dabbling duck's round rear and orange feet). A patch on
  a thin part (a gull's black wingtip) wants to be a third of the part, or the line round it eats it. `curve`
  cuts the corners of the points it is given (a shape comes out thinner than its points); `spline` goes
  through them.

## Pets

```bash
python3 scripts/generate_pets.py                   # -> sprites/pets.png, sprites/pets.json
python3 scripts/generate_pets.py --gallery /tmp/p  # look at them: every pose twice the size (pets.png), and each pet
                                                   # beside a character on grass, snow and cobbles at the game's own
                                                   # ratio, a 1x screen's size and a HiDPI one's (pets_scale*.png)
python3 scripts/generate_pets.py --gallery /tmp/p --only corgi,kitten   # just those, every pose in the scale strips
```

The pets a town's shop sells (design/mmo.md, *Pets*; common/model `Pet`, whose keys are the rows' names; client/render
`PetSprites`, which reads these two files, and `PetFollow`, which says which pose is drawn when). One sheet: **a row a
pet**, in `Pet.all`'s order, **a column a pose**: standing, standing with its eyes shut (a blink), a step and the next
(legs reaching out and gathered under, or wings up and down, a hem rippling, jets flickering), sitting (its head tilted),
and happy (its eyes shut in a smile, its mouth open, a little off the ground, paws or flippers or wings up), in cells 32
units square at **four texels a unit**, twice the characters'.

- **Four texels a unit, because of how the game draws them** (render/CLAUDE.md, *The sheet at four texels a unit*): a
  pet's cell is drawn 1.2 of its units where a character's 64-unit frame is drawn at 48, so a pet is shown 1.6 times
  bigger a unit than a character. At two texels a unit a HiDPI screen blew the sheet up nearly twice (and the shop
  card's well nearly three times): soft and plain beside the figure it follows, which no redrawing at that size could
  fix. The gallery's scale strips are at the game's own ratio (`PET_TO_FRAME`); the old one stood pets at the
  characters' size a unit, five eighths of what the game shows.
- **Made to be cute** (the owner's ask): a chibi's proportions (a head bigger than the body), big glossy eyes (`eye`: a
  coloured iris darker at its top and lit at its foot, a pupil, a big catchlight toward the light and a small one under
  it, a lid's line; the far eye of a three-quarter head narrower), a blush with a fleck of light (`blush`), a button nose
  (`nose`), a small mouth (`mouth_w`, a cat's "w"; `mouth_smile`; `mouth_open`, a D with its tongue, a fang for the
  kitten and the dragon), stubby legs that are one mass with their paws (`leg`). **Each wears something of its town**,
  which is also a colour of its own: the corgi a blue kerchief, the penguin a red scarf, the hedgehog an apple caught on
  its spines, the turtle a starfish on its shell, Beep a heart for its antenna's lamp, the fennec turquoise beads and a
  gold charm, the kitten an orange collar and a bell, the lamb its blue ribbon and bell, the red panda a cherry blossom;
  the axolotl's gill tips glow (its description's neon); the Reef's seahorse (2026-12-13, the eighteenth) a string of the
  Reef's pearls and a scallop shell for a crown, floating (a seahorse swims; the client lifts it).
- **Shaded as the characters are, with more of it** (`part`): a flat fill, one hard shadow band down and right, a rim of
  light along the upper left (`hi`), patches of other colours on it (a white bib, a belly, a blaze) clipped to it and
  darkened where they lie in its band, a soft gloss on what is round (a head, a shell, a hull), then its line in its own
  hue. `fluff` is `sprite_base.blob` (a ruff, a tail, a cloud of wool as one mass with one line). Lines are 0.7 units
  outside and 0.5 inside (`LW`, `LW_IN`): at the game's 1.6 the old 0.9 was heavier than the characters' own line.
- **Poses are turns, not redrawings** (`Turned`): a ScaledDraw seen through a turn, a scale and a shift about a point,
  everything the kit draws landing turned (`cel`'s bands and `blob`'s line too). A head tilts as it sits and as it is
  happy, a body squashes as it lands and stretches as it springs, a wing beats about its root, the dragon's spade turns
  with its tail. `bound` is a trotting pet's pose (its body's spring, its legs' reach and lift, its head's tilt, its
  tail's swing): a step is a bound, legs reaching out and then gathered under, which reads as a bounce at the game's size
  where a trot's crossed legs read as nothing.
- **Each pet has a size of its own** (`@pet(..., size=)`, drawn scaled about its foot): what one low and small to the
  ground has of its cell to grow into (the turtle 1.22, the frog 1.18, the owlet 1.16, the lamb 1.15, the hedgehog 1.14);
  the tall ones (the fennec's ears, the corgi's) fill their cells already. "Small" was half the owner's complaint.
- **Drawn facing right, three quarters to us**, its feet on the line `FOOT` down its cell, the client turning one over
  that goes left. **What floats or flutters is drawn standing on the line all the same**: the client lifts it off the
  ground by its gait (`PetDef.gait`), and puts its shadow under it.
- **Each pose a picture of its own, on its feet and clear of its cell's edge** (`PetSpritesTest`, which measures the
  foot in units: a unit under the line at the most and three over it): the test found the turtle's front flippers and
  the owlet sitting three units under the line, and the frog's landing and sitting drawn as its standing (now a squash
  and a settle), the axolotl's sitting too (its legs tucked under); in the 2026-12 redraw, a scarf's end hanging below
  the line once the penguin was drawn bigger. The shop card's well is drawn so a pet whose top is within two and a half
  units of its cell's top pokes out of it (`QuestPanelPainter.portrait`): keep a standing, sitting or happy pet lower.
- **What the redraw taught** (the sprite quality pass, 2026-12-09):
  - **Draw order hides what you add**: a white ruff and a fluffy rear drawn before the body and head they belong to
    showed only as their dark outline, a grey smudge; a collar under the chin was hidden by the head. Whatever is a
    feature goes after what would cover it, or low enough to show below it.
  - **A dark cap that ends in a line across the body is a helmet**: the penguin chick's hood runs down its back to its
    scarf and its white face sits in it, big; a tuft of grey down on its crown makes it a chick.
  - **A bat's wing is a bone along its front to three fingers with the skin scalloped between them**; a polygon of
    straight sides was a box on the dragon's back. Drawn in a turn about its root, one shape gives every beat.
  - **A pale detail needs a dark ground under it**: the hedgehog's pale spine tips are patches clipped to the dome at
    each spike's point; strokes of them on its back read as scratches.
  - **A collar on a black kitten is orange, not purple**: in its own hue's family it disappears.
- A new pet is a `PetDef` in `Pet.all` (its town, its gait), a function here under its key, a line each in the catalogs
  (`pet.<id>.name`, `.desc`: `gencontent` writes the English), and the script run.

## Item Sprites
```bash
python3 scripts/generate_items.py                    # -> sprites/items.png (Pillow only)
python3 scripts/item_gallery.py /tmp/itemgallery     # look at it, from the draw functions as they are
python3 scripts/generate_items.py --out /tmp/x       # or write the atlas somewhere else first
```

- **Output**: `sprites/items.png`, a 4x5 grid of 128x128 cells: the gem's eight frames (0-7), the
  heart, the star, the shield and the fence (8-11), a twinkle (12), the MMO's gold (13-15: a
  coin, its chest shut, its chest open; below), and on a row of its own the items of 2026-12-07 (16-18:
  a blood drop, a cross, an arrow; 19 free), added under the rest so nothing above them moved by a texel.
  `ItemSprites.scala` reads the same numbers, and `ItemSpritesTest` holds the atlas to them.
- **Drawn with the characters' kit, as the props are, pushed toward a treasure's shine** (the sprite
  quality pass, 2026-12-09). The generator's own kit, over `sprite_base`:
  - `form`, a lit solid: its colour flat, a shadow band down and right (`sh`), a narrower band of
    light thrown back along its very edge inside that shadow (`bounce`, which is what makes a round
    thing round), a rim of light up and left (`rim`), `regions` clipped under the light, a hard white
    `shine` on top, and **one line round the whole mass** worked out on its alpha (`line_round`).
  - `facets` and `bevel_star`, for what is cut or struck: a low pyramid, a face from its apex to each
    edge of its rim, each face one flat tone by how it faces the light (`tones`). The star, the coin's
    star, the shield's and the cross's stones are faceted, and the gem is modelled (below). Faceting,
    more than anything, is what turned flat yellow into gold and a flat green into cut stone.
  - `glint` (a four-pointed light, its sides drawn in), `_rivet` (a domed head), `outline_only` (the
    line alone, round a mass whose faces were drawn another way).
  - Lines are `ITEM_INK` (1.5) times the kit's weight (a cell's unit is a little smaller than a
    character's), and every line is worn in from the edge by turns with a square and a cross
    (`_erode`): a square alone wore a slanting edge back half as far again, and the arrow's diagonal
    shaft came out all line. Supersampled 4x, and the characters' contour ring round each
    (`add_contour`): an item lies among the characters and has to look as if it belongs to them, and
    the renderer filters it as it filters them (client/render/CLAUDE.md, *An item is drawn as the
    characters are*).
- **What each is.** The **heart** plump and glossy, a paler heart set in it toward the light and a broad
  crescent of shadow down its right lobe and under its point (`sh` of six units, not two: at the game's
  size a band of two was invisible and the heart read as flat); the **star** struck in ten facets, a
  ridge up each point, its lit side near white; the **gem** a brilliant seen from 29 degrees down, its
  crown in seven tones from a flash to a deep blue, its pavilion's facets a step darker by turns (its
  fire: what keeps it sparkling as it turns), two stripes of light across its table, a lit girdle and a
  big glint fixed where the light is; the **shield** a steel rim of rivets round a purple field lit down
  its left, a lilac chevron, a gold boss set with a faceted purple stone; the **fence** three boards
  each leaning its own way, lit down their left, grain and a knot a shade off the wood, iron nails, the
  boards' shadows on the rails; the **blood drop** its tip curling over, a deep belly, the light thrown
  back pink along its lower edge, a little drop falling off its right; the **cross** a cross pattee of
  green stone, each arm bevelled along its length (lit and shaded halves, mitred at the crossing), in a
  rim of silver studded at each end, a faceted pale gem where the arms cross; the **arrow** flying up to the
  right, a steel broadhead with a ridge, lashed on with red thread, an ash shaft with its grain, the
  fletching notched, barbed and banded white, the far vane in shade, a nock: drawn thicker than an arrow
  is so it weighs what the others do in a slot, in a frame along and across it (`arrow`'s `at`), shifted
  along itself so its box is centred on the cell. Each keeps its colour (the cross's
  green is most of it, and a rim of gold was half of it once: `ItemSpritesTest` holds an item's
  coloured texels to its own colour) and its silhouette.
- **A cell is 64 authoring units, drawn 40 world units across** (`CELL_UNITS`; `ItemPainter.CELL`),
  and an item's art is about 45 of the 64, centred on the cell's middle: the renderer floats, turns
  and swells an item about that point, and the HUD sizes its picture by the cell. The art keeps six
  texels clear of its cell's edge (`MARGIN`), so the texture's halvings never mix one cell with the
  next. `build_atlas` refuses art that is off centre or in the margin. 3.2 texels a world unit is a
  texel a pixel at High on a HiDPI screen at the camera's widest, so density is not what limits an
  item (as it was the pets'); only the chest, drawn 58 units across from a 40-unit cell, is shown at
  1.45 texels a pixel.
- **The gem is modelled, not drawn**: an eight-sided brilliant (a table, a crown of sixteen facets,
  a pavilion of eight) seen from a little above, each facet a flat tone by how it faces the light,
  the edges between them thin and pale, the outline inked. Its eight frames are eight steps of the
  45 degrees that bring it back to where it began, so the renderer loops them and the stone turns
  for ever. The other items are one picture each, moved by the renderer (the heart's beat, the star's
  rocking); the **twinkle** is white, for the renderer to tint, turn and size (the glint on every
  item, pile of gold and free chest): four needle rays with their sides drawn in, a shorter cross of
  rays between them, a thin line round it, which is what shows on snow.
- **Big shapes, two or three colours each.** At Low on an ordinary screen an item is under 30
  pixels across: a silhouette nobody else has (a cut stone, a heart, a fat star, a heater shield,
  three boards on two rails) and nothing thinner than about two units survive that. The colours
  are each item's own (`ItemType.colorRGB`, which tints its slot in the HUD), a little lighter, so
  its shadow tone and its ink have room under it. **Detail is a shade off what it sits in** (grain,
  rivets, a coin's milling and beads, the mug's dimples): it enriches the picture at High and melts
  into it at Low; the reads at Low are the big tones (a star's lit and shaded halves, a heart's
  crescent).
- **The taverns' mug of beer is an atlas of its own**, `sprites/tavern.png` (`TAVERN_COLS` x `TAVERN_ROWS`
  cells, `MUG`; `beer_mug`), drawn with the same kit and held to the same checks (centred, clear of its margin):
  a dimpled glass mug seen a little from above, its thick handle on the right running on into it, the beer
  amber and lighter under the foam, the dimples' hollows lit on their lower right, bubbles rising, glass walls
  and a thick foot, a shine down the glass, and a head of foam heaped high over the rim with bubbles in it and
  runs down its front (design/mmo.md, *Taverns*: over a barkeep's plate, on their card, in a drinker's hand, in
  the HUD's pill). Its own file so that nothing in items.png moved for it: a fifth row would have changed every
  cell's place in the texture by a fraction that isn't a power of two.
- **The MMO's gold is three cells of it** (design/mmo.md, *Gold*, *The chest*; `coin`, `chest`,
  `chest_open`), in the same hand. **The coin** is a fat disc seen a little from above, its milled edge
  showing under its face, a raised rim lit on its upper left round a sunk field with a ring of beads,
  and a star struck in facets in the middle: the HUD's sign for gold at twenty units, what rises from
  a mob that dropped some, and, squashed to an oval, each coin of a pile on the ground
  (`GoldPilePainter`), so it stays bright gold (its edge and field a step or so under the face, not
  two). **The chest** is a barrel-lidded box of boards, its lid's joins curving round it and its crown
  lit, a gold strap near each end carried over the lid and riveted, a gold lip where the lid closes,
  iron caps on its foot's corners, and a little shield of a lock on its front with a ruby in it;
  **open**, its lid stands back behind the box showing its red lining, gold heaped over the brim (coins
  lying every way and two stood on their edges, a sapphire and a ruby among them) and a string of pearls
  hung over the front, the lock hanging lower. The box is in the same place in both (`_BOX_L`,
  `_BOX_TOP`, `_BOX_FOOT`), and both are as tall (the open lid's top is the shut one's), so the renderer
  swaps one for the other where it sat and neither moves: it stands the chest's foot on the ground by
  how far down the cell that is (`ChestPainter.Foot`, 51 of 64), and `ItemSpritesTest` holds both
  pictures to one foot. A chest sits; it doesn't float, turn or beat, so it is drawn bigger than an
  item (58 world units a cell for 40) and its art needs no more of its cell than an item's.
- **What the quality pass taught**: judge at the game's size first (`item_gallery.py`'s game sheet,
  then the golden frames). At four times the size a two-unit shadow band, a ring of beads or a grain
  line looked like a richer item; at the size the player sees it only the big tones moved, so the bold
  moves are the ones that read: facets with a near-white lit side, a shadow crescent a sixth of the
  item wide, a glint fixed where the light is. And a darker, richer coin squashed into a pile went
  brown: anything also drawn small (the coin in the purse, the shop card's prices) keeps its main
  tone light.
- **Judge it in `item_gallery.py`'s game sheet** (`items_game.png`): the eight, the gold and the mug beside a character,
  floating over their shadows on the maps' five grounds in the engine's colours, at High and at Low
  on a HiDPI and an ordinary screen (at Low drawn small and scaled back up, as the display does).
  `items_close.png` is every cell enlarged, for faults. Then in the game: the golden frames'
  `meadow_items`, `snowglobe_items`, `lagoon_items` and `hive_items` (the HUD's tray in each),
  `gold_chest_<zone>`, `gold_chest_opened`, `gold_drops`, `shop_card` and `tavern_card`, at
  `--quality=low` too.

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
