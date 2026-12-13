# Character sprites

The original 12 characters each have a dedicated generator script (`scripts/generate_<name>.py`;
the Spaceman's is `generate_spaceman.py` -> `sprites/character.png`). The other 100 live in seven
category files (`generate_{elementals,undead,medieval,scifi,beasts,mythological,specialists}.py`)
and are generated in batch.

```bash
# Individual character (original 12)
python3 scripts/generate_gladiator.py   # -> sprites/gladiator.png
python3 scripts/generate_wizard.py      # -> sprites/wizard.png
# etc.

# Batch generate the other 100 (all ~10s, pure Pillow, no numpy)
python3 scripts/generate_all_new_characters.py
```

Each sprite sheet is 4 facings (a row each: down, up, left, right) by 8 poses (a column each),
1024 x 512: standing (column 0, which is also the portrait every menu cuts), the walk (1, 2, 3: a
stride, the legs passing, the other stride), standing idle (4 and 5: breathing in, and the breath's
peak), and an attack (6, drawn back ready; 7, the strike). The game plays standing as 0, 4, 5, 4
round and round, a walk as 1, 2, 3, 2, and an attack as 7 the instant it is thrown and then 6 as it
recovers, turned to face where it was aimed. See *Poses*, below: nobody in a match is ever still.

**A character stays inside its tile**: nothing in any frame more than 26.6 of the 64 authoring units
either side of the frame's middle, which is 20 of the 48 it is drawn at, a tile's half-width. The
renderer puts a sprite in front of a wall or behind it as one no wider than its tile, so whatever
reaches past it lies over the corner of a wall level with it, as the Chameleon's tongue did until it
was drawn shorter. `CharacterRosterTest` checks every sheet.

**Every script goes through `sprite_base.generate_character`** — the individual
ones only own their `draw_<name>` function, they do not run their own render
loop. That single chokepoint is what lets a rendering change apply to all 112
characters at once, so keep it that way rather than re-adding a per-script loop.

## Judging a change: the sprite gallery

```bash
python3 scripts/sprite_gallery.py /tmp/spritegallery                  # contact sheets
python3 scripts/sprite_gallery.py /tmp/spritegallery --chars wolf,bear
python3 scripts/sprite_gallery.py /tmp/spritegallery --detail         # 4x4 per character
```

The review loop for character art, in the same spirit as `sound_gallery.py` and
the projectile gallery: 112 characters cannot be judged one at a time, and the
faults that matter are the ones that only show up when they sit side by side —
a roster where forty characters share one bald head, or where every silhouette
is the same rounded slab. Each cell draws the character as the game shows it
(the engine's colours, on its shadow: `sprite_review.in_game`), head-on at the
size a HiDPI screen shows it (154px a frame) and then front, side and back at an
ordinary screen's (`PLAYER_DISPLAY_SIZE_PX` 48 x `CAMERA_ZOOM` 1.6 ~= 77px), on the
deck, the grass and the snow. **Run it after any change here**; judging a sprite
at its 128px sheet resolution and in its sheet's own colours flatters it, and
judging it on one ground hides contrast faults. `sprite_base.render_sheet(draw_func)`
returns a sheet as an image without writing it, for a scratch preview while
iterating on one character.

## Working on one character: the review sheets

```bash
python3 scripts/sprite_review.py /tmp/review --chars wolf,bear --against sprites
python3 scripts/sprite_review.py /tmp/review --lint                 # the whole roster, measured
```

The gallery shows the roster from the sheets in `sprites/`; this is the other half of the loop,
one character at a time, drawn from the draw functions as they are now, so nothing has to be
written to `sprites/` to look at an edit. For each character: all sixteen frames enlarged pixel
for pixel (`_close_a/b.png`, the ground a red line), the character **as the game shows it**
(`_game.png`: standing and striding in every facing, 154px and 77px a frame, on the maps' five
grounds, in the engine's colours, on its shadow), and with `--against` a directory of sheets,
before beside after (`_compare_a/b.png`). The close-ups find faults; the game page is the judge.

**The engine does not show a sheet's colours as they are.** Its grade and lighting lift the dark
end, brighten the middle and compress the light end: a sheet's 40 is shown as about 62, its 128 as
158, its 220 as 225 and its 255 as 240, on grounds brighter than the tiles' own colours. Darks
stay apart (two tones 40 apart at the dark end are about 48 apart in a match), so a dark character
keeps its planes; it is pale-on-pale detail that flattens (white on cream, pale blue on white), on
the very characters that also have to hold on snow and sand. The tool's `ENGINE` and `GROUNDS` were
measured from the render audit's pictures (2026-11-10): the pixels well inside a flat area of each
sheet against the same place in the frame the engine drew, a quadratic for each channel, the bright
maps and the space maps' deck apart, within four or five levels on average. They want measuring
again if the grade changes, **and from flat areas**: a line fitted through every pixel of a frame
against the engine's picture of it came out 0.58 x + 77, far flatter than the truth, because the two
pictures never line up to the pixel and every stray pair pulls the slope toward nothing. A review of
the whole roster was briefed on that figure ("darks merge into one lump") before it was caught. The
render audit (client/render/CLAUDE.md) is still the last word, through the real renderer.

`--lint` prints what can be measured: a sheet cut off by its frame or wider than its tile (`FAIL`),
and what is worth a look and may be meant (`look`): hovering over its shadow, standing at different
heights in different facings, two standing frames that differ, a stride that is the same frame
twice, a rim close to a ground's colour.

## The mobs

The MMO's seventy mobs (design/mmo.md, *Mobs*: one for each of the five lands of each of its fourteen
zones) are characters nobody plays, and each has a sheet as a character has, drawn with the same kit
to the same rules: `sprites/mob_<name>.png`. The first nine, one a zone, are in
`scripts/generate_mobs_north.py`, `_middle.py` and `_south.py`, a file for each row of the world (the
Yeti, the Wild Boar, the Reef Crab; the Shambler, the Giant Rat, the Scrap Drone; the Magma Brute,
the Jackal, the Marble Colossus); the four that came to each zone's other lands are in a file for the
zone, `scripts/generate_mobs_<zone>.py` (`generate_mobs_citadel.py`: the Scarecrow, the Goose, the
Badger, the Ogre); a zone added since has its five in its file (`generate_mobs_hollow.py`: the
Werewolf, the Lantern Jack, the Carrion Crow, the Haunted Armour, the Mandrake; `generate_mobs_tangle.py`:
the Caiman, the Dart Frog, the Giant Sloth, the Bloodfly, the Army Ant; `generate_mobs_aerie.py`: the Cloud
Sheep, the Squall, the Roc Hatchling, the Thunderling, the Orrery; `generate_mobs_shogunate.py`: the Kappa, the
Karakasa, the Tanuki, the Kitsune, the Oni; `generate_mobs_metropolis.py`: the Bitmite, the Adbot, the Mowbot, the
Coolant Ooze, the Crusher). `python3
scripts/generate_mobs.py` writes all seventy, and a zone's file run by itself its four (or five); `sprite_roster.MOBS` lists them after the roster, in id order, so the gallery and
the review take them by name (`sprite_review.py /tmp/review --chars mob_yeti`, `--lint`).
`MobRosterTest` holds each sheet inside its tile and its frame. **Then look at it in the game**: the
golden frames have a scene for every land's mob at a camp of its own, on its own ground under its
zone's light (`golden_frames -- /tmp/g --scenes=mobs_tundra_icefield`: client/render/CLAUDE.md), which
is where a mob is judged against the ground it really stands on. The review page has five grounds and
none of them is the volcano's rock, the graveyard's grass or the Colony's earth.

What is a mob's own:

- **It reads as a creature of its zone, not as a player.** None has the roster's face (the tall
  glossy eyes): a blank light in a socket, a beast's small eye, a lens. The two that walk upright
  (the Shambler, the Colossus) have proportions no player has: a hump over a hung head, a small head
  on a slab of a torso.
- **It stands on its own zone's ground, and is drawn to hold on it**: the Yeti is slate blue because
  its ground is snow, the Jackal black-backed because its ground is sand, the Magma Brute mostly
  molten because its ground is dark rock, the Shambler mauve because the graveyard's grass is
  grey-green. The review's game page has the maps' five grounds: judge each mob on the one nearest
  its own.
- **The ones that lumber fill the frame and the ones that run are low and long**: a Yeti is the
  widest and tallest thing a tile allows, a rat about a character's waist high. The frame is the
  frame, as for the roster: a mob is no bigger than a character can be.
- **A land's mob is told from its land's scenery**: the Sporeling's cap is violet among the glades'
  red, blue, green and orange toadstools, its brim wavy, and it has feet, arms and a face, the Shardling is cyan among magenta crystals,
  the Snowman is bigger than the snowfields' snowmen, leans, and has a light in its eyes, the Saguaro
  has a face the mesas' cacti have not.
- **A flier hovers over its shadow** (the Scrap Drone, the Giant Bat, the Wisp, the Giant Bee, the
  Bloodfly, the Squall, the Thunderling, the Adbot):
  nothing of it on the foot line, wings up in one stride frame and down in the other; the lint's
  note that it "hovers" is meant.
- **What the Hollow's five taught** (2026-11-27, `generate_mobs_hollow.py`, each judged on the
  Hollow's own grounds in a scratch picture before the golden frames): the lint is right about
  reach, the Werewolf's head first reaching 26.5 units sideways, a hair inside the tile's 26.6, and
  set back to 12.6 from its middle; a stride whose frames are alike is a mob sliding (the Carrion
  Crow's two hops were one picture until the second was drawn lower, its wings and tail moved); a bird
  drawn a bird's size is a pin from a screen away, so the Crow is drawn a third bigger than it would
  be (`CROW_K`) and its back view kept dark, a sheen down its middle and no more (since 2026-12-10 its wings
  crossing over its tail: *What the Hollow's five taught, redrawn*, below); a coat in profile
  opens at its front edge, not down the middle (the Lantern Jack's); and claws and toes a unit or two
  past the soles, which the lint names, are meant.
- **What the Tangle's five taught** (2026-11-27, `generate_mobs_tangle.py`, judged the same way): a
  part that lets the frame show through (the Bloodfly's wings) is drawn on a layer of its own
  (`draw.sub()`) and merged onto the frame, since drawn straight onto it its pixels replace what is under
  them rather than lying over it; a reach downward is cut by the frame's foot (the Giant Sloth's hooks,
  which the lint failed, hang from hands raised to its knees); a patch drawn as a box on a body reads as
  a box (the moss on the Sloth's back is blobs) and an arm drawn as a slab as a plank (its arms are
  shaggy, `_sl_arm`); a small creature is drawn bigger than its size, as the Crow is (the Dart Frog
  `FROG_K` 1.5 since 2026-12-10, the Army Ant `ANT_K` 1.2 with its head bigger again, `ANT_HEAD_K`, and
  its legs thin, which is what says ant); and a mob that lies low is long rather than tall (the Caiman,
  its snout 26 units out from its middle, inside the tile's 26.6, and toes past its soles, both of which
  the lint names). Redrawn with poses of their own since: *What the Tangle's five taught, redrawn*, below.
- **What the Aerie's five taught** (2026-11-27, `generate_mobs_aerie.py`, judged the same way): **a thing
  with no legs still walks in four frames whose first and third are one standing picture** (the lint holds
  frames 0 and 2 the same): the Squall and the Orrery rock, nothing, one way, nothing, the other
  (`(0, +, 0, -)[frame]`), where a turn that went on round made frame 2 another picture (redrawn with poses of
  their own, every mob's passing frame is its own picture, drawn a little higher). A wind is not a
  cone: a funnel drawn as a cone read as a traffic cone, and as a twist of lobes narrowing to its foot with
  white streaks wound round it, the far half of each streak dimmer than the near, it reads as turning. A
  chick is down, not feathers: its outline is scallops (`_roc_down`), its wings round lobes (drawn as a slab
  each was a plank), and what says *roc* is what is too big for it (the hooked beak, the feet, a bit of
  eggshell on its head); a tail drawn as a small round tuft low on its back read as a navel. A cloud's face
  is two brows: level ones over a small mouth were worried, and a scowl (brows down to the middle: `_th_eye`)
  makes the Thunderling a storm; its spark is one bolt jumping between arms held well out from the body,
  with no glow round its middle (a glow there and stubby arms close in made a jellyfish with a stalk). Rings
  seen edge on are lines: the Orrery's three rings were a tangle, two are its armillary, and its side view
  needs its arm drawn as seen from the side (`_orrery`'s profile arm) or it is the front view moved over. And
  what is pale is pale on its ground's terms: the sheep's fleece has a blue-grey underside so it holds
  against cloud and flagstones, and the Thunderling is lighter than the dark slate it lives on. Redrawn with
  poses of their own since: *What the Aerie's five taught, redrawn*, below.
- **What the Shogunate's five taught** (2026-11-28, `generate_mobs_shogunate.py`, judged the same way): **what
  hops carries its leg up with it**: the Karakasa's one leg, drawn from the ground to the body, came apart from
  the umbrella at the top of each hop; drawn from the body down by the hop's own height, it goes up with it. A
  tail drawn before the body is gone in the back view, the one view where it should show most: the Tanuki's
  ringed tail is drawn after its body when it faces away. **A fox's tails are plumes, not spikes**: three
  straight ones, white and tipped in blue, were a trident; curved, fat in the middle and drawn to a point
  (`_fox_tail`, `_fx_tail` since), with the body and head made bigger against them, they are a kitsune's. The lint's reach is
  the ink too: the Oni's legs, `Limb`s whose round end caps hung past its feet, reached y = 56.5, under the
  foot line, until their ends were drawn a few units up. And a blow shared by mobs of two lands can be drawn
  as one of them's own (`GLProjectileRenderers.only`): the Kitsune throws the fen's ghost light in its tails'
  blue. Its id is 175, a negative byte, and the look by thrower took any id under nought for "nobody knows"
  (only -1 is): a mob past 127 got the type's own look until that was mended (`ProjectileLookTest`). Redrawn with
  poses of their own since: *What the Shogunate's five taught, redrawn*, below.
- **What the Metropolis's five taught** (2026-11-28, `generate_mobs_metropolis.py`, judged the same way), all
  of them machines, which the kit draws as readily as creatures if each has one thing that says what it is:
  **legs read from where they leave the body**: the Bitmite's first legs, drawn from beside a body sitting
  low, were a pink box on brackets (a bus, from the front), and its grid of segments read as windows; raised
  on thin legs angled out from its underside, a seam down its wing case, it is a beetle. **What is drawn last
  is what shows**: the Mowbot's wheels drawn before its skirt of blades were gone in profile, and two slots on
  its back, side by side, were a pair of eyes looking out of the wrong side (a hatch off to one side now). A line
  in a shade of the body's black is gone at the game's size: the Crusher's grille is steel. The Adbot's blow
  is the crystal flats' shard drawn as its own, an advertisement's amber flash (`GLProjectileRenderers.only`,
  a thrower past 127 again). Redrawn with poses of their own since: *What the Metropolis's five taught,
  redrawn*, below.

### A mob's own poses (`mob_kit.py`)

Until 2026-12-10 no mob drew its poses: each fell back on `_pose_as_picture`, the standing picture
stretched to breathe and squashed and thrown to attack, which at the game's size is a figure shrugging. The
Citadel's five (the Giant Rat, the Scarecrow, the Goose, the Badger, the Ogre: `generate_mobs_middle.py`,
`generate_mobs_citadel.py`) were the first redrawn with poses of their own, and the Wildwood's, the
Tundra's, the Archipelago's, the Necropolis's, the Colony's, the Cinderlands', the Dunes', the Acropolis's, the Hollow's, the Tangle's, the Aerie's, the Shogunate's and the Metropolis's the next (below), so that all seventy draw their own, on a kit of their own, `scripts/mob_kit.py` (nothing in `sprite_base` changed, so no other sheet
moved). What it taught:

- **Read the pose once and drive a few numbers with it**: `g = Gait(frame)` asks `pose()` (every column is
  then the function's own), and `g.k(stand, idle_in, idle_peak, ready=, strike=, walk=)` is a value a pose: a
  crouch, a stretch, a lean, a head's tilt, a jaw's gape, a wing's angle. One drawing, moved by six numbers, is
  what keeps the four facings and eight columns one creature; drawing code branched by pose drifts apart.
- **Lay a body out in its own frame** (`frame_at(x, y, d * lean, d, k)`: turned, mirrored for the facing,
  scaled), and **the head in a frame of its own at the neck**, so a tilt, a loll, a gape or a size up is one
  argument. A fixed weapon (the Scarecrow's crossbar) swings about the chest in a frame of its own: the whole
  figure turned about its hips to swing it looked like falling over.
- **The walk is 1, 2, 3, 2**: frames 1 and 3 the two extremes (a runner's bound stretched out, then gathered in;
  a lumberer's weight over one foot, then the other), frame 2 the passing frame, drawn a unit higher.
- **Idle is one or two small things**, as for the roster: a sniff (the head dips, then lifts and the ears
  perk), a honk with the head thrown back, a belly that swells and a club tapped on the shoulder, a head that
  lolls and embers that flare, a tail's tip, a crow looking down and then cawing.
- **Ready is another silhouette**: crouched, the striking part drawn back (a head pulled down to snarl, a neck
  coiled over the back, a club heaved up behind the head), hackles and fur stood up (`lock`s that grow), the
  mouth open. **The strike throws that part out** to its reach (jaws, a bill on a straight neck, the bar swung
  down, the club on the ground), with the kit's mark at the end of the blow: `snap` for a bite or a peck,
  `slash` for a swing, `dust` where a club lands. The game lunges the figure 3.2 units toward its aim itself.
- **Head-on a strike cannot go forward**: the head comes nearer (a size bigger, lower), the jaws wide, paws or
  wings thrown up either side of it. **From behind**, the mark goes up the screen beside the head, and the head
  ducks out of sight to bite.
- **Reach is the commonest fail, and it is the back that fails**: a runner lunging forward swings its tail out
  behind (the rat's reached 28 units in its strike). Keep a mark's middle within 21 of the frame's middle and
  its radius under 3. And a hat, a crow on it and a lolling head reach the frame's top: measure every frame.
- **From behind, nothing round in the middle of a round rump**: a tail stub pointing at the camera from its
  middle read as a tooth, then as worse; dark marks on a rump read as a face. A brush off to one side.
- **What makes it clearly better at the game's size is weight, not detail**: the kit's `mass` is lined 1.3
  units (the kit's `cel` is 1.0) with a shadow band 2 units deep a quarter step darker than `shade`, a rim of
  light, and a gloss; a head a size up; and **one touch of personality a mob**: the rat's bitten ear and scruffy
  cheeks, the goose's scowl and the teeth in its bill, the crow on the scarecrow's hat, the ogre's gold earring
  and studded club, the badger's hackles. At 4x such weights look heavy; at 150 pixels they are right.
- **Judge at the game's size**: `sprite_review.py --chars mob_x --against <old sheets>`, `--lint` (read every
  line: piped through `tail`, a FAIL scrolls past), and the golden frames' `mobs_<zone>_<land>` for each land
  (the camp's `area`: the Citadel's are `orchards`, `fields`, `pasture`, `woodlot`, `heath`).

**What the Wildwood's five taught** (2026-12-10: the Wild Boar in `generate_mobs_north.py`, the Stag, the
Sporeling, the Giant Toad and the Snapping Turtle in `generate_mobs_wildwood.py`), on the same kit:

- **Push the drawing, not only the poses**: a head a size up (`BOAR_K` 1.18, `STAG_K` 1.28 and a tenth more
  head-on, the turtle's face 1.3 head-on) and one thing on the silhouette that wasn't there (the boar's crest
  over a big round head, the stag's ruff and the ivy caught in its rack, the turtle's keel spikes and saw-edged
  shell, the toad's warts on its outline) is what a player who knew the old mob sees standing still. Detail
  inside the outline alone (lids, blotches) read as the old mob in the golden frame.
- **`mass`'s line is drawn inside the silhouette**, so a part under about 2.5 units across is all line at its
  1.3: the stag's antlers came out muddy brown until lined at 0.6 (bone and horn: 0.6; toes and arms of 2 to
  4 units: 1.0).
- **A part lined on its own over a body is a separate thing**: the toad's thigh, a mass of its own over its
  flank, was a wheel, and the boar's near legs drawn over its barrel were dark slabs. Put such a part in the
  body's mass (one line round both) with a crease drawn across it, or draw the legs before the body so it
  covers their tops.
- **A round head-on face with two eyes over a beak in its middle is an owl**: the turtle is a wide, flat,
  warty wedge, its eyes at the top corners, the snout coming at us with the horn's hook a small point under it,
  a mouth across the whole head, the horn a dull tone (a bright yellow beak was a bird's).
- **A mob among its land's look-alikes** (the Sporeling among the glades' toadstools of every colour) is told
  by what the scenery hasn't got: a wavy brim, a face on its stalk (MapleStory's mushroom mobs are the pattern:
  two dark ovals under cross brows, pink cheeks, a small frown), stubby arms and feet, spores drifting; and a
  size up, since a sporeling smaller than the toadstools round it was one of them.
- **A marking that says which kind** changes the read more than detail does: a natterjack's yellow stripe down
  the toad's back and the glands behind its eyes say toad and not frog; a pale throat drawn as a whole oval
  inside the body was a plate, so it is a pale chin patch standing and a bubble only as it breathes.
- **A shooter draws back and puffs**: the Sporeling squats with its cap pulled down over its eyes, then springs
  up with a ring of spores round its brim and a small puff toward its aim (the game draws the spores' flight).
  A tongue is a fat club on a limb (the toad's), head-on a big pink disc coming at us over the chin.
- **The golden frames read the sheets in `sprites/` as they run** (no rebuild): regenerate, then run the
  scenes (the Wildwood's are `downs`, `oldwood`, `mire`, `glades`, `lakes`).

**What the Tundra's five taught** (2026-12-10: the Yeti in `generate_mobs_north.py`, the Penguin, the Crag Ram,
the Snow Monkey and the Snowman in `generate_mobs_tundra.py`), on the same kit:

- **A head-on trot in diagonal pairs is one picture twice**: each side has a near and a far leg and one of them
  is up in both strides, so the Ram's frames 1 and 3 head-on differed in 1% of their pixels. Sway the body over
  the planted fore hoof (`step * 1.3`) and lift the near pair more than the far. A profile waddle the same: a lean
  of `base + abs(step)` is one lean for both strides (the Penguin's 19%); `base + step * k` rocks it (50%).
  Measure it: the share of a figure's pixels that differ between columns 1 and 3, 0 and 6, 6 and 7, per facing
  (agent 22's `tools/diffs.py`).
- **A chibi head hides what is drawn near it**: an arm drawn after it crosses the face, drawn before it is gone.
  The Monkey throws overarm, its arm whipping forward just over its crown; the Yeti's near arm is drawn before its
  head and bowed out ahead of its belly, so the fist hangs clear under the chin and the profile is a hump, a face
  and an arm, not a block with a column down it.
- **Two pale round things side by side are one blob or a pair of eyes**: the Monkey's snowball and the snow on its
  crown, both white lined in blue, read as two balls on its head until the ball was held back over its rump and
  the cap moved forward on the crown and flattened (a cap is wide and low, a ball round).
- **A cold light burns when it has a halo** (`glow`) a size wider than its socket: the Yeti's and the Snowman's
  eyes, the one thing in their faces seen from a screen away. **Asymmetry reads at 77 px** where detail does not:
  the Yeti's snapped horn is its touch of personality.
- **Fleece is a few big lobes** (radius 3 and more, six along a back, `_fluff`) and a few cupped strokes for curls
  (`_ram_curls`): nine small lobes ran together into a smooth bean, a pig.
- **A strike's arc round a head is a halo**: head-on, a lumberer bringing both arms down (the Snowman) leaves dust
  at its feet and a frost burst at each claw; in profile the arc is a crescent ahead of it, below the face. And
  the Snowman, a tile tall with its hat, its branches up and its hat jumping, has the frame's top to budget: every
  frame's top is under -5 (no higher up the frame than that; its edge is -6: `tops.py`), the head the biggest ball
  and the hat sat lower on it.
- A dark saddle in the middle of a back read as a hole again (the Monkey's, as agent 20 found on rumps): a back is
  its coat and its lobes, the head and what it holds.

**What the Archipelago's five taught** (2026-12-10: the Reef Crab in `generate_mobs_north.py`, the Panther, the
Mudskipper, the Monitor Lizard and the Bull Seal in `generate_mobs_archipelago.py`), on the same kit:

- **A crab's claw is a round palm and two fingers closing in a C**, the ground showing in the gap between their tips
  (`_crab_claw`): a palm with two fingers side by side and a pale stripe down one of them was a paddle, a mitten.
  The crab's change at a glance was its eyes two sizes up (`CRAB_EYE_K` 1.36) under lids drawn down in a scowl and
  the crusher half again the little claw (1.56 against 0.86) with barnacles on it; its shell and its legs were the
  old crab's.
- **A pale throat or chin under a dark body is a brown bowl at the game's size** (the Monitor's dewlap, as the toad's
  throat was a plate): draw it in the body's colour with a pale strip along its underside.
- **A chibi head in front of a low body hides the fore legs**: the Monitor's body was raised a unit and a half so its
  legs show under its jaw, and its head-on view is the head, wedge-shaped and long down the screen with the eyes
  bulging from its sides at the back: round, with a wide grin, it was a frog.
- **A back view wants one thing of the front**: the Bull Seal looks over its shoulder (its trunk of a nose, a whisker
  pad and one eye past the head's edge); the Monitor's head is on a neck at the far end of a long back, its snout
  pointing away. Two pale marks on the back of a head are a pair of eyes (the Monitor's speckle: one, off to a side).
- **A fin seen edge on is a crystal shard**, and a sail whose rays end in deep notches is a crystal too: the
  Mudskipper's sail is a rounded fan with a short spine past its edge at each ray (`_mud_sail`), and from behind it is
  laid over to one side so its face shows.
- **What hangs from a mouth is thin**: venom drawn a unit wide hung under the Monitor's jaw like a third leg (it is
  0.55 on a 1.2 rim, with a drop). A tongue flicks down, not out: out, it leaves the tile.
- **A small mob a size up is one argument where it is laid out in a frame** (`frame_at(..., k)`: the Mudskipper's body
  at 1.12) and a scale about the head's middle where it is laid out in page units (its head-on sail, `S`).

**What the Necropolis's five taught** (2026-12-10: the Shambler in `generate_mobs_middle.py`, the Giant Bat, the
Skeleton, the Wisp and the Gargoyle in `generate_mobs_necropolis.py`), on the same kit:

- **In a camp, half the mobs face away**: the golden frames' camps had more backs than faces, and the backs I had
  left alone were the old mob in the engine. A back wants one thing of the front, drawn big: the Shambler's head
  lolling over its shoulder with its stitches and hairs, the tear over its ribs and a sewn patch; the Gargoyle's
  horns over wings half open; the Skeleton's cracked dome. Pale marks low on a back read as a face (the
  Gargoyle's spine knobs were buttons, its pale back under its head a blank face): darken a back, mark its spine
  with a groove.
- **A ghost of fire is a round head with one curling tongue on top and a hem of round scallops** (`_wisp_body`):
  three tongues and locks all round made a burr, and a crest as wide as the head made an onion. Its arms are
  stubby round nubs; lined on their own over the body they were boxes (in profile a mug at its mouth), so in
  profile the near arm is part of the body's mass, one line round both, and only a reaching arm is lined apart.
  A `glow` round the whole of it was a soap bubble: halos are for small lights (sockets, eyes, a crack).
- **A head-on grab is hands beside the head with the fingers toward us**; hands raised over the head were a cheer.
  In profile a reaching arm crossing a big head is a hood over it: throw the head back and draw the arm before it,
  the hands coming out past the jaw (the Shambler's ready).
- **A flier's wings are what meet the tile's edge**: the Bat's body went a size up (`BAT_K` 1.24) only once its wings
  were scaled apart from it (`BAT_WING_K`, and head-on `kk * 0.75`). A thin far ear and a far wing's dark arm beside
  the near ear were three antennae: in profile it has one ear, leaf-shaped (`_tongue`), and the far wing is membrane.
- **A light inside stone says alive**: the Gargoyle's crack down its chest with its eyes' amber in it (`_gar_crack_lit`)
  is what reads from a screen away, more than lichen or carving; its horns a mid stone with ridges (white horns
  drowned its face).
- **A dragged foot is one stride drawn differently, not a second step**: the Shambler's far foot trails tipped on its
  toes with a puff of dust while the near one steps (strides 1 and 3 still differ by half their pixels).

**What the Colony's five taught** (2026-12-10: the Scrap Drone in `generate_mobs_middle.py`, the Scrub Stalker, the
Shardling, the Drill Bot and the Dustworm in `generate_mobs_colony.py`), on the same kit:

- **A machine glares with a brow plate cut in a V over its lens** (the Drone's visor, the Drill Bot's bumper over its
  slot): the lens alone was a target. Mid steel, darker than the hull, with a lit edge: in the hull's own pale steel
  it was gone. A machine's idle is still its lights (the lens looks along its slot, a beacon goes round in a halo, an
  aerial's lamp blinks), and one that fires hunches forward with its lens charging in a halo for "ready" and is kicked
  back, nose up, for the strike.
- **A single eye under a V is a beak** if it points down: the Shardling's kite of a facet with a V over it was an
  owl's beak, and a brow wider than the eye a pair of sunglasses. Wider than tall (a hexagon) with a dark slit down
  it, under a V a little wider than itself, it glares; a jagged crack of its core's light under it grins.
- **A round thing's back is a face if it has two marks or a band across it** (the Drone's grille slot was a visor):
  a plate askew over its top and its nozzle under its belly, blue jet and all, say back. A worm's back has no front
  thing to give: its lips' points past its head were a cat's ears and their rim over it a halo, so it is plates.
- **Six legs run as an insect's do**, in two sets of three (the near fore and hind with the far middle): strides 1
  and 3 then differ in 42% and more of their pixels in profile.
- **A crest of quills is thicker than it looks**: 1.9 units either side of the root, lined 1.0 in the body's ink,
  they were dark spikes; 2.7 either side, lined 0.9 in a dark pink of their own, they are the pink crest.
- **Claw marks are three short pale strokes on dark rims** (`_st_rake`); a `slash` arc beside a head-on head was a
  tusk or a horn. Put them ahead of the claws, not over the head.
- **A lumbering machine wants a dark line on hazard yellow** over brown earth (the Drill Bot's ink mixed three
  quarters toward its dark steel) and a domed top, which makes its hull a head; and an open claw pointed up spreads
  its fingers sideways, past the tile, so measure every frame's reach (`tops.py`).
- **What changes a worm at a glance is its mouth**: four pointed pink lips round the round toothed maw, flared as it
  opens and drawn in to a bud as it rears (`_dw_mouth`), and one gold tooth in the ring.

**What the Cinderlands' five taught** (2026-12-10: the Magma Brute in `generate_mobs_south.py`, the Salamander, the Ash
Hound, the Cinder Imp and the Glasshorn in `generate_mobs_cinderlands.py`), on the same kit:

- **A halo over a dark body is a grey or brown ring**: on obsidian, charcoal or a black salamander the kit's `glow` round an
  eye read as a pair of goggles. There the halo is tight (2.4 to 2.6 units, half strength, the eye's hot tone) and the eye
  itself bigger, with a hot core; on a molten body or grey crust the full halo burns, as the Yeti's does on its dark face.
- **A rhino is its head low**: a big head held up with a tall ear, over a back of spikes, was a spiky wolf in the camp.
  Carried at its knees, the horn on its snout leaning back over its brow and the ears small, it is a rhino. And a horn
  that stands straight up swings out past the tile as the head dips: lean it back, and let "ready" lower the head
  rather than tilt it (`_glasshorn_side`).
- **Smoke in a column of puffs is a horn** (the Brute's vent, head-on and from behind, over its skull): a cloud with a
  lobe either side, drifting off to one side (`_bru_smoke`); and two crags at a skull's top corners are a cat's ears, so
  its crown is four low crags.
- **Flames standing along a spine seen from above stack into a stripe** (the Salamander's crest): two flames, apart,
  leaning opposite ways. In profile the same crest is its new silhouette.
- **Glowing cracks are few and bold**: many thin ones over grey plates were decals at 77 px; 1.3 units wide (a dark lip,
  the fire, a hot thread), one or two a plate, a jagged seam with a fork across a body of black glass.
- **A smiling seam head-on is a pumpkin's grin**: a mouth of fire across a face reads by its curve, so a mob that scowls
  has its ends turned down.
- **A dark mob among look-alikes stays dark**: the Glasshorn's lit facets near the glass flats' violet columns merged with
  them; its body is black glass and only its facets, seams, eye and horn are light. The engine darkens such a body
  further, so judge it in the golden frame, not the pose sheet.
- **A wind-up in profile goes behind the chibi head**: the Imp's throwing arm drawn after its head covered its face; drawn
  before it, the ember peeks out behind its horns, swollen.

**What the Dunes' five taught** (2026-12-10: the Jackal in `generate_mobs_south.py`, the Scarab, the Vulture, the Saguaro
and the Hippo in `generate_mobs_dunes.py`), on the same kit:

- **A crown is a mass of its own in a bright colour, drawn before the head** (the Scarab's toothed shovel fanned out like
  a sun's rays, `_sc_crown`): teeth in the head's own dark were spikes at 77 px; gold, lined dark, the head covering their
  roots, they are what a player sees first. And a near-black head over a jewel of a body hides the jewel head-on: the
  head is a deep tone of the body's own lapis, so the camp stays blue.
- **A broad body seen from in front or behind slides if only its legs move**: the Scarab's strides from behind were 11%
  apart until the whole beetle swayed a unit and a half to the side of the leg that steps (38%). A lean of
  `base + abs(step)` in profile is one lean twice (the Saguaro's 10%): lean by `step` and swing the arms against it (78%).
- **A pinned ear goes out and down**: the lock's tip moves back (profile) or out (head-on) and its height shrinks; with
  the signs the other way the Jackal's ears grew taller as it crouched. Check a pose's numbers by its picture.
- **Ink round black fur is near black**: the Jackal's warm brown ink read as a rust strip along the top of its black
  saddle. Head-on, a dark cap and long eye lines were a mask, dark and busy in the camp: a cream lower face with a rust
  bridge down the muzzle and short flicks at the eyes' corners reads as a jackal's.
- **A folded wing head-on is a cloak only if it hangs**: at the arm's own length the Vulture's brown coverts were two arms
  raised to its head; its primaries hang half as long again (`flen` 1.55) and the brown is a cape over the shoulder, and
  its idle's peak, wings spread wide to sun, is the biggest silhouette it has.
- **A tuft hung under an arm's root shuts a hole of ground in** between the arm, the tuft and the trunk: a dark notch
  like a letter B at the game's size (the Saguaro's). Hang it from further along the arm. From behind the Saguaro looks
  over its shoulder: one hollow and its light at the edge of its head, clipped to it.
- **A mob whose mouth is its blow shuts it to walk**: the Hippo's mouth gaped on every stride before, so its walk and its
  chomp were one picture; it plods shut, yawns at idle's peak (jaws up, eyes shut), parts them to stamp, and chomps wide.
  A wet gloss along its back and brow, and a strand of the oasis's pondweed over its head, say where it lives; green
  over grass is lost, so the weed lies over the body.

**What the Acropolis's five taught** (2026-12-10: the Marble Colossus in `generate_mobs_south.py`, the Giant Bee, the
Satyr, the Stymphalian Bird and the Bronze Bull in `generate_mobs_acropolis.py`), on the same kit:

- **A white mass needs its shadow side painted in**: the Colossus's trunk is overlapped at its sides by its arms and
  shoulders, so `mass`'s band down its right edge was hidden and the trunk read flat white. Its shadow side is a patch,
  the third of the trunk away from the light curved round the chest, and its pecs and shoulder blades are shadow patches
  under them, not carved lines (lines on marble were mush). In profile the shadow side is the screen's right: the chest
  facing right, the back facing left.
- **A head-on face has to cover the body behind it**: the Bee's head drawn too small let its banded tail show under
  the chin, and the bands with the mandibles read as a skull's teeth. The head a size up and low, a cream ruff its own
  mass under it, and only the tail's tip and sting below. Locks on a round head poke out as shoulders: fuzz is a collar
  of its own.
- **Horns as big as the head either side are the Satyr**, and the face between them is ruddier than the horns' pale
  bone (a tan face between ivory horns was one blob). In profile the horn's curl sits on the back half of the head, or
  it hides the face; the face comes forward with a snub nose, the eye and a grin.
- **Seams round a barrel body are hoops**: the Bull's three verdigris seams with rivets made it a barrel, and head-on a
  seam across the muzzle or beside the face was a cage. One seam at the shoulder, a furnace grate on the flank. **A line
  down the middle of a round rump is a cleft** (its glowing spine seam): the back has the horns, smoke rising beyond
  them and the tail swung off to the side with a flame for its tuft. Grey puffs beside a face are rivets or whiskers:
  put the smoke above the head.
- **Knives fanned from a wing's wrist are a hand** (a cheer, head-on): fan them along the whole arm, the inner ones out
  and down, the outer up. Standing, a Stymphalian's wings are half open (its identity), not folded.
- **Tilting a head down swings what is on top of it forward**: the Bull's horns reached past the tile once its head
  hung nose down; and a lumberer as long as its tile in profile has room for a chibi head only if its body shortens.

**What the Hollow's five taught, redrawn** (2026-12-10: the Werewolf, the Lantern Jack, the Carrion Crow, the Haunted
Armour and the Mandrake, all in `generate_mobs_hollow.py`), on the same kit:

- **A bird head-on with its beak down the middle of a round head between two eyes is an owl** (the Crow's first, red
  eyes and all): its head is turned three-quarters (`_cw_face`), the heavy beak out and down to one side, the near eye
  big and the far one small by the beak's root. And two strokes of sheen over two eyes on a black head were goggles: a
  brow on black is the head's own colour cutting the eye's top, with one thin line of sheen over the near eye at most.
- **A black wing is one blade, not its feathers** (`_cw_wing`): feathers drawn one by one, lined black on black, were a
  hedgehog; a blade (shoulder, wrist, five fingered tips with notches between, a scalloped trailing edge) with the
  coverts a band of the body's own blue-black along its leading edge, by pose tables (`_CW_SIDE`, `_CW_FRONT`). **From
  behind a folded bird is its two wings crossing over its tail**, wide and low: tucked in close it was an egg with a
  cleft and legs.
- **A scowl in a helm is two slots slanting down to the ridge between them**: one band across the face in a V was a
  grin (the Cinderlands' pumpkin lesson, in steel). In profile the slot runs down toward the front.
- **What stands on a head eats the frame's top**: the Armour's plume of ghost-fire, and the helm lifting off its empty
  neck at idle's peak, went over the -6 line until the figure came down 3.4 units (shorter legs: chibi anyway), the
  plume shrank and the lift was capped at 3. Measure every frame's top (`tops.py`).
- **The thing a mob is named for is its second brightest thing**: the Lantern Jack's iron lantern at 1.0 was a dark
  speck at 77 px; at 1.3 with its panes lit and a warm halo it reads swinging in every frame, and its strike is the
  lantern smashed on the ground in a burst of fire (its blow is a fist of fire).
- **A shadow patch laid in a head's own frame mirrors with the facing**: the pumpkin's patch on its right put its face in
  shade facing right. Lay patches on the screen's right head-on and from behind, and none in profile, where the face's
  side has to be lit; `mass`'s band already shades it.
- **A pale ruff under a chibi head head-on is hidden by the head**: the Werewolf's was gone until it was widened to show
  either side of the chin and the head went up a unit; in profile it sticks out past the near arm, which hung over it as
  a plank. Its touch is the man it was: ragged breeches on a rope belt, torn off at the knee, its tail out through them.
- **A patch on a coat is a box** (the Tangle's lesson again): tilted and a step off the coat's tone, it is a patch.
- **A plant on a head is a rosette of broad wavy leaves** (`_md_leaf`), and a mark of its own in it (the Mandrake's purple
  flower, in its spores' violet) is what tells it from the leaf tufts round it; it screams with its mouth wide and its
  leaves flung up, the puff of spores at its mouth (head-on under it, so the scream shows).

**What the Tangle's five taught, redrawn** (2026-12-10: the Caiman, the Dart Frog, the Giant Sloth, the Bloodfly and the
Army Ant, all in `generate_mobs_tangle.py`), on the same kit:

- **A rider is a touch that reads from a screen away, if it is white and a size up**: the egret on the Caiman's back
  (`_egret`) was a grey-blue blob at the kit's weights; at `EGRET_K` 1.36, lined 0.6 in a pale slate and shaded a step
  off white, it is a white bird in every camp, and it moves with the mob (looks down, stretches, wings up in alarm, flung
  off its back at the strike).
- **A lid is clipped to its eye** (`_cai_eye`, `_frog_eye`): a lid drawn as a box of the head's colour over the eye was a
  hat; drawn on a layer clipped to the eye's ring, its edge one line across, it is a heavy lazy lid (or a smug one).
- **A crocodile head-on is a long snout down the screen** from a broad skull, the eyes up on bumps at its back corners, a
  grin of teeth up and down by turns along the snout's edge (`_cai_face`): round and wide it was a frog. From behind, a
  dome with spots on it was a turtle: a long back running up the screen, chevrons of scutes down its spine.
- **A hop is three pictures**: crouched to spring (1), aloft and stretched out, the highest (2), landing on its hands (3).
  Index a pose table by the walk's frame with standing first, `(stand, 1, 2, 3)[g.frame]`: mine were one off and the
  take-off came out highest.
- **An arm crossing a chibi face in profile is a hood**: the Sloth's reaching arm is drawn before its head. **A face turned
  to look back over a shoulder sits at the head's edge**, clipped to it: a little off the middle, the Sloth's back read as
  its front.
- **A scowl cut over a compound eye in a dark head is a visor** (the Bloodfly's first, a grey box on its head): a heavy
  brow only. White bands all along thin legs are a barcode (one ring at each joint); a drop on a needle's tip is a
  lollipop unless it is a small teardrop; a belly behind a head-on head peeks over it as a cap (it hangs low behind,
  between the legs).
- **Legs from under a body to knees over its back cross the body in an X**: in profile an ant's knees go below and beyond
  its body (a running λ), and head-on the fore pair comes forward beside the head while the others splay out to the sides
  (all six out either side were bars, a cage).
- **A whole mob a size up about its feet** is a `ScaledDraw` that maps its points (`_Grown`, the Sloth at 1.12, its line
  weights as they are, as the tiles' `PropDraw`), rather than every coordinate edited: a lumberer fills the frame.

**What the Aerie's five taught, redrawn** (2026-12-10: the Cloud Sheep, the Squall, the Roc Hatchling, the Thunderling
and the Orrery, all in `generate_mobs_aerie.py`), on the same kit:

- **A whirlwind is its funnel, and its mouth seen from above**: a round head with a face on a funnel was a teardrop or
  an onion; wisps at its upper corners were a cat's ears, then (curled) a ram's horns; one wisp swept back was a
  pompadour. A stack of lumpy rings of storm wide at the top and twisting to a point, its mouth a cup with a white
  spiral going round in it and a white lip, is a whirlwind from a screen away; the face sits on its upper rings and
  the streaks wound round it skip the face's rings (the Squall).
- **A brow's slope is read before the face**: the Thunderling's first brows, their inner ends high, came out sad, a
  sign wrong in the helper. Hand an eye `toward` (which way the middle of the face is) rather than which side it is, and look.
- **A spark between two fists is a mouth if it crosses the face**: thin (a unit) and sagging under the cloud's
  underside, the fists a size up and well out, it is the Thunderling's spark; and its "ready" draws the fists in
  under its chin with the ball between them (fists raised round its crown merged with its cowlick of lightning).
- **A crescent with its horns up on a head is a pair of horns**, and one under ~3 units across is all line: turned
  on its side, fat, pale and lined a mid blue, it is the Orrery's moon. A ring standing up in an armillary has its
  near half on one side, not below its middle (`_orr_ring`'s `upright`): chosen by y it cut the sun's face in two.
- **A machine's face can be the thing it is built round**: the Orrery's sun with slit eyes under a V and a hard
  mouth is its glare; its enamel a brighter blue than the court's midnight paving, or the sphere was gone there.
- **What it hatched from says hatchling**: the bottom half of its egg round its hips (a zigzag edge, cool shade,
  a dark-blue line) as well as the cap on its head, its head as big as its body, its beak three-quarters head-on.
- **A fleece is a cloud when it is heaped**: two big lobes piled over the back make the Cloud Sheep a cumulus; a horn
  curled round the eye in profile was a gold ring round it (behind and above the eye), and head-on, inside the face,
  a pair of gold brows (out over the ears). From behind, a low head is lost behind the fleece: it looks back over
  its shoulder, its dark face in profile at the rump's edge.
- **A flier's rain stays short**: drizzle falling to the foot line reads as legs and takes the hover away.

**What the Shogunate's five taught, redrawn** (2026-12-10: the Kappa, the Karakasa, the Tanuki, the Kitsune and the
Oni, all in `generate_mobs_shogunate.py`), on the same kit:

- **A yokai of a thing reads by the thing at its most itself**: the Karakasa shut was a red stick; half open, a cone
  wide at a scalloped hem with the ribs' tips under it, pleats lit and shaded by turns and a tan ring under its tip
  (`_ks_cone`), it is an umbrella from a screen away. Opening and shutting it is its attack (snapped shut and leant
  back for "ready", popped open to twice its width at the strike, the tongue lashed out): a change of silhouette no
  arm makes.
- **A red half-moon under a white muzzle head-on is an open mouth**: the Kitsune's shrine bib was a gaping maw until
  it was a kerchief, a band round the neck and a point down the chest, lower, a gold hem along the point
  (`_fx_bib`); from behind its knot at the nape is the front's one thing.
- **A cap of hair that comes down past the eyes is a helmet**: the Kappa's bob is a cap over the crown, a short
  fringe and long locks down the sides outside the eyes; from behind it stops above a band of green nape, or the head
  was a dark bowl. Its bill head-on is a duck's, wide and flat across the bottom of the face with its corners turned
  down: a beak between the eyes would be the owl again.
- **Palms shoving at the camera go beside the face**: two palms over a chibi face hid it (and read as a leaf on its
  belly); either side of the bill, fingers up, the flashes outside them, the open mouth shows between.
- **Tails fanned from behind bow away from the middle** (`bend` signed away from it), or their roots cross into a bow
  and the back is a bundle of plumes; bowed out, the head, its ears and the bib's knot show between them. **Rings on
  a tail are turned across it** (`oval(..., deg)` along the tail's own direction): ovals square to the page were dark
  blots (the Tanuki's).
- **A body that tips up takes its points with it**: the Tanuki sitting up to drum had its paws at the shoulder's
  `u`, which turned up over its face; they go at the belly's `u`. And a head placed in a leaning body's frame swings
  out past the tile (the Kappa's bill at 31 units leaning into the charge): place it off the neck point, unturned.
- **A sitter walks as a trotter**: the Kitsune sitting with a paw lifted was a slide; walking it gets up, level and
  long on four legs with its tails streaming (a second body pose by `g.walking`), and sits again to stand.
- **What stands on a head eats the frame's top again** (the Oni's horns, its towel and the steam off it): the
  figure came down 1.8 and the steam stays under its horns. A wind-up in profile goes behind the chibi head (the
  Cinderlands' lesson): the Oni's near arm and club drawn before its head, its fist after.
- **A touch a mob is known by is a thing of its land's life**: the Kappa's sumo belt and its salt thrown over the
  ring, the Tanuki's sake flask (the shop statues' tanuki always has one) and its belly drum, the Kitsune's shrine
  bib, the Oni's bath towel folded on its head and the steam off it (it has been in the hot spring a week).

**What the Metropolis's five taught, redrawn** (2026-12-10: the Bitmite, the Adbot, the Mowbot, the Coolant Ooze and
the Crusher, all in `generate_mobs_metropolis.py`, the last of the seventy), on the same kit:

- **Three machines with faces on a box are one family**: the Adbot's screen, the Crusher's press and the Bitmite's first
  head (a block with a faceplate) read alike, a pink robot among the bugs. Keep them apart by shape before face: the
  screen square with ears and rotors, the press wide with a jaw, the bug's head round with curved pincers.
- **A box in profile is a fridge with a light**: turned three-quarters toward the way it goes, its face (two eyes, the
  grin) on a front face and a side face a tone darker behind it, the Crusher walks with its face showing.
- **A crusher's jaw is a bulldog's**: a few big teeth over a dark maw, the plate wider than the box (an underbite), its
  teeth before the box's and a tusk at each corner. Seven small teeth in a row were a dotted line, and a V brow drawn as
  a filled plate a slab: a band of steel in a V, notched into the visor so its light is two slanted eyes.
- **A rider and its smoke eat the frame's top** (the gull on the Crusher's lid, the stacks' puffs): its alarm spreads
  its wings back, not up, the puffs stay low, the heave is small. `tops.py` found the smoke, not the gull.
- **A screen's face is the screen**: pixel eyes under brows and a grin in the screen's own dark on its amber, a ticker of
  bars under it, a glitch keyed on the pose (a band slipped, its edges magenta and cyan) and a wink at idle's peak, a
  white flash and blaring speakers at the strike. From behind, a cover with a screw at each corner and a vent low in it:
  a barcode beside a vent was two marks, a face.
- **A slime is a dome, not a cone** (a cone was an onion); its eyes of light want a dark socket ring, or their halos wash
  to white blobs; and from behind its eyes' light seen through the jelly is its back's one thing of the front. What it
  swallowed, inside it and mixed a third toward its green (a worker's hard hat), says jelly better than gloss. Drips
  drawn inside its outline were little shields: it drools from its maw instead.
- **A wheeled thing tips about whichever wheel stays down**: the Mowbot rears about its back wheel and slams about its
  front one; tipped about the back both ways, its front wheel sank through the ground at the strike.
- **A bug's wing case from behind is one dome**: two lobes with a seam down them were a rump. Its legs head-on are three
  kinds, not three of one: the fore pair over the head's lower corners (drawn after it, or the head hides them), the
  middle splayed wide, the hind up behind, their lower parts diverging (parallel, they were a ladder: the Tangle's cage
  again). In profile its knees stand up past its body, or the legs are a table's.
- **At night a lit part carries a mob**: the Mowbot's lens has a small halo standing, the Bitmite's feelers blink, the
  Adbot's rim is neon; the Crusher's yellow and the Ooze's acid green carry themselves.

**What the Arcanum's five taught** (2026-12-12: the Living Tome, the Runeguard, the Familiar, the Homunculus and the
Arcane Sentry, all in `generate_mobs_arcanum.py`, a zone added once the world was four times as wide;
plans/mmo-bigger-world-zone-arcanum.md), drawn on the same kit from the first:

- **A mob's colour is its land's opposite before it is its own**: the Arcanum's grass is a mid violet, so the Runeguard,
  a standing stone, is a pale grey going violet only in its shade (the rune stones the land is set with are darker), the
  Familiar a black going violet (a dark shape on it), and the Homunculus, of the marsh's olive ground, a pale lilac with
  green blotches where a green man was lost in the reeds.
- **Nobody draws a mob's own shadow**: the game lays one under every player and mob. A floating thing (the Tome, the
  Familiar, the Sentry) only hovers over the game's, and a shadow of its own was a second one, which the lint reads as
  something lying at its feet.
- **What is raised goes beside the head, not over it**: a fist heaved over a standing stone's head was cut by the
  frame's top in the ready pose (the lint); over its shoulder it reads the same and fits.
- **A book is a face if the cover is**: the clasp drawn down in a V as a brow over two bead eyes, the page edges along
  its foot as teeth, and a fan of loose pages either side for wings say a book that bites at a glance; open, the cover
  lifts off the pages and the teeth are page corners above and below a dark maw.

**What the Carnival's five taught** (2026-12-12: the Carousel Horse, the Clockwork Monkey, the Fluff, the Jack-in-the-Box
and the Strongman, all in `generate_mobs_carnival.py`; plans/mmo-bigger-world-zone-carnival.md), on the same kit:

- **A beast in profile is short-legged and big-headed or it is a llama**: the Carousel Horse's first legs were thirteen
  units on a body nine tall with its head at life size, a camel's walk; at twelve, thicker (`Limb` 2.9 to 1.9), its body
  scaled a tenth up and its head in a frame of its own scaled 1.3 (`frame_at`'s `k`), it is a toy horse.
- **A lunge's reach is the whole figure's, back as well as front**: pulling the horse's strike back to keep its bite
  inside its tile swung its tail and its hind legs past the other side (the lint names which side). Shorten what trails
  when the front reaches, and keep the hind legs' throw under the gallop's.
- **What a mob is a toy of says what it is**: the monkey's fez, wind-up key and cymbals, the floss's paper cone, the
  jack's box with its crank and a glove on a spring, the strongman's striped leotard and barbell are each one shape a
  screen away; nothing small inside them is needed.
- **A thing that hops in a box keeps its box on the ground line** and moves the spring: the jack's head sinks as it gets
  ready and springs out to strike, the box only hopping as it walks.

**What the Ironpeaks' five taught** (2026-12-13: the Kobold Miner, the Rust Wasp, the Runaway Cart, the Cave Bear and the
Rock Troll, all in `generate_mobs_ironpeaks.py`; plans/mmo-bigger-world-zone-ironpeaks.md), on the same kit:

- **A quadruped rears in profile badly**: the Cave Bear's first ready turned its whole frame sixty degrees about its hips,
  and its far legs and head went with it into a knot. In profile it stays on all fours, its near fore paw raised for the
  ready and brought down in the swipe; head-on it stands up, its arms up and wide, where a rear reads.
- **A lumbering mob head-on is as wide as its tile allows**: the bear's first front view was a body twenty-two units
  across and read as a teddy; at thirty, its legs a unit thicker and a shaggy ridge over its shoulders, it is a bear.
- **What hangs over a blow's end counts against the tile**: the Rock Troll's fist brought down thirteen units out in
  profile, with its dust, reached twenty-seven units from its middle (the lint's FAIL; the tile is 26.6); nine is enough.
- **A thing that hovers** (the Rust Wasp) needs its walk to move it, or its strides are one picture twice (the lint's
  "frame 3 is frame 1"): it sways a unit either way with the stride.

**What the Reef's five taught** (2026-12-13: the Moray, the Sea Urchin, the Pufferfish, the Anglerfish and the Giant Clam,
all in `generate_mobs_reef.py`; plans/mmo-bigger-world-zone-reef.md), on the same kit:

- **A long body lying on the ground reaches the frame's foot head-on**: the Moray's coils, laid at the soles' line with
  their width under it, came to the frame's bottom edge in every front pose (the lint's FAIL, "being cut off"); its coils
  sit two units up, which still reads as lying on the ground.
- **A ball of spines sits on its lowest spines**: the Sea Urchin's ball first stood a unit over the ground with its spines
  running on under it off the frame's foot; it is raised by its spines' reach, and those pointing down are shorter.
- **A lure out before a lunge counts against the tile**: the Anglerfish's lure swinging out at its strike, with its glow,
  reached 29.5 units from its middle; at its strike it hangs over the brow instead.
- **Anything that moves only in profile walks one picture twice head-on** (the Pufferfish and the Giant Clam, like the Rust
  Wasp before them): each sways a unit either way with the stride where it faces us.

## Poses: nobody is still

Until 2026-12-04 a sheet was four frames of a walk, and a character standing was one frame for as
long as it stood, attacking or not: the owner's word was "too static". A sheet's eight columns are
eight things its character is seen doing (the table in `sprite_base`, *Poses*), and a draw function
is called for each in each facing: still as `draw(draw, ox, oy, direction, frame)`, `frame` the
walk's own 0 to 3 (0 for the other four columns), with what the column is in **the pose**: `r.pose`
on a rig, or `pose()` for a function that lays itself out (`p.kind` is "walk", "idle", "ready" or
"strike"; `p.idle`, `p.ready`, `p.strike`, `p.acting`; `p.breath` 0, 0.5 or 1; `p.t` idle's step, 0
to 2).

**What a function gets without asking**, so every sheet has all eight columns from the day the
layout changed:

- A humanoid on `rig` breathes (shoulders and head up a unit at the peak, the feet where they
  were), and reaches for its attack: the body leans back for "ready" and into "strike" with a step,
  and the attacking arm (`main`: a side; the near arm in profile and both head-on if none is named)
  is raised and then thrust out by `arm_pts`, so whatever is drawn at `hand_at` goes with it.
- Anything else is drawn standing and moved as a picture (`_pose_as_picture`): stretched up from its
  feet as it breathes, squashed back for "ready", thrown forward for "strike". So is a rig's own
  pose that carried something out of its tile or its frame, or that moved nothing (a creature that
  takes a rig for its head alone).

That is the floor, and it reads as a figure shrugging. **A character is finished when its poses are
its own**, which is most of what the pass of 2026-12 is (the Gladiator is the pattern,
`generate_gladiator.py`; the table below has one for each kind of attack):

- **Say what kind of attack it is, and with which hand**: `rig(..., main=side, attack="swing",
  long=17)` (or set `r.main`, `r.attack`, `r.long` once the facing is known). `attack` is one of
  `ATTACKS`: "swing" (a sword, an axe, a claw: up behind the head, then down across in front),
  "thrust" (a spear, a fist), "cast" (a spell from a hand, a wand, a staff), "shoot" (a gun, a bow:
  levelled, then kicked back), "throw" (a bomb, a knife). The rig then puts that hand where the kind
  of blow has it in each pose, and `weapon_angle(r, side, rest)` is the angle to draw what it holds
  at (`rest` standing, lifted a little by the breath), `weapon_scale(r, side)` how long (seen end on
  in a blow toward the camera or away, it is shorter). `long` is how long that thing is: in profile
  a swung thing longer than the tile has room for is cut down steeper and a levelled one is held
  further back, since **nothing may leave the tile** (26 units either side: the lint fails a frame
  that does, and a rig's pose that would is thrown away for the picture's).
- **Or place the arms yourself** (`main=0`, then `rig_arm_to(r, draw, side, x, y, sleeve, glove,
  hand=False)`, the weapon, `rig_hand_at`): what the Gladiator does, for a pose a preset doesn't have
  (a shield brought across, two hands on one haft, a bow drawn).
- **The strike changes the silhouette.** At 77px a hand moved three units is nothing: the weapon
  goes from one side of the figure to the other, the body leans, a foot steps. Ready and strike are
  two different outlines, and either is told from standing at a glance.
- **What is swung leaves an arc, what is cast or fired a flash, on the strike's frame only**:
  `slash(draw, cx, cy, rad, a0, a1, colour)` from where the weapon was to where it is (its thin end
  where the swing began), in a colour of the character's own with a rim that holds on snow;
  `burst(draw, x, y, rad, colour)` at a muzzle or a casting hand. Head-on and in profile the arc is
  in front of everything but the weapon; from behind, the blow lands beyond the body, so the arc is
  drawn before the body and the weapon ends out to its side, where it can be seen. In profile it is
  a crescent in front of the face, not a ring round the head (the head is half the figure: an arc
  from the shoulder crosses the eyes).
- **Standing, something besides the breath moves**: what hangs or flies (a plume, a cape's hem, hair,
  a tail: `r.wind`, which is the stride's phase walking, a little with the breath, and hard forward in
  a strike), what burns or glows (a flame's `sway`, a `glow`'s radius by `p.t`), what floats (bobbing
  by `r.breath`), a glint that runs up a blade (`p.t`). One or two things, small: idle is played as 0,
  4, 5, 4, so each frame is a step on from the last and the peak is as far as anything goes.
- **The feet stay where they are while standing**, and nothing in idle moves more than a unit or
  two: a crowd of figures hopping on the spot reads as a glitch.
- **The head is half the figure, so a raised hand is beside the jaw.** A hand "over the head" is
  inside the skull: ready poses carry the hand out past the cheek head-on and behind the nape in
  profile, and the weapon rises from there.
- **A mouth, a brow.** `head_face(..., mouth="open")` in the strike and a set one drawn back cost
  nothing and are most of what makes an attack look meant.
- **A creature poses itself with `pose()`**: a bite (the head thrown forward, the jaw open, the body
  stretched after it), a pounce (crouched for ready: lower and shorter; long and off its back feet in
  the strike), wings up and then down, a tail lashed. Asking for the pose switches the picture's own
  motion off, so every column is then the function's to draw, idle too (`p.breath`: a chest that
  swells, ears that turn, a tail's tip).

What the first batch taught (the Spaceman, the Wraith, the Wizard, the Tidecaller, the Soldier,
2026-12-04), and which to read as a pattern for what:

| A pattern for | Read | How it attacks |
|---|---|---|
| a fighter with a weapon and a shield, every pose placed by hand | `generate_gladiator.py` | sword back over the shoulder, cut down across, the arc |
| a caster with a staff taller than the frame, and a free hand | `generate_wizard.py`, `generate_tidecaller.py` | the staff tipped at the target and its head dropped, a burst at it; a spell gathered over the free hand and thrown |
| a gun | `generate_soldier.py`, `generate_spaceman.py` | levelled with a flash; kicked up with smoke |
| something that floats and lays itself out | `generate_wraith.py` | rises and sinks standing; a claw raised, then thrust out with a burst |
| a preset (`r.main, r.attack, r.long`, `weapon_angle`) finished by hand: two hands on the hilt, an arc | `generate_samurai.py` | the katana raised, cut down with a step, a crescent |
| a bird that lays itself out | `generate_raptor.py` | wings thrown up and open; talons forward off the ground, a rake |
| a thrown weapon, placed by hand | `generate_assassin.py` | a star cocked back by the ear, flung across with an arc |
| a chain, a lantern: something swung or thrust on a tether | `generate_warden.py`, `generate_plaguedoctor.py` | whirled up, lashed out taut with a flash; a lantern thrust with a tongue of fire (`gout`) |
| a cloak that is the attack | `generate_vampire.py` | swept up across the face, thrown open like wings |
| casters in a shared file (`generate_elementals.py`): a bare hand, a two-handed staff, a rod and a cloud, fists and a boulder, a fan | `draw_pyromancer`, `draw_cryomancer`, `draw_stormcaller`, `draw_earthshaker`, `draw_windwalker` | each its own element, thrown its own way |

- **Whatever was keyed on `frame` is dead standing still.** A blink, bubbles or sparkles written as
  `frame % 2` or `SPARK_AT[frame]` froze, because `frame` is 0 in every idle and attack column. Key
  them on `frame if p.kind == "walk" else p.t`.
- **Idle is played 0, 4, 5, 4, so anything that goes one way goes back the same way**: bubbles that
  rise sink again, souls that circle turn back. What sways, swells, bobs or flickers is right both
  ways.
- **A staff planted on the ground and as tall as the frame can be neither raised nor thrust**: there
  is no room over it or ahead of it, and a preset's pose for it is thrown away for the picture's. It
  is tipped toward the target and its head dropped, and the blow is the light at its head.
- **A gun's ready and strike are nearly one pose**: what tells them apart is a flash against a puff of
  smoke, and a kick of fifteen degrees or so.
- **From behind, the weapon stays in the hands**, its ends showing either side of the body, and
  something else is on the back (a slung tube, a mantle's rune, a moon and star on a robe): a rifle
  slung on the back for that one view changed hands as its owner turned.
- **A white prop in a white glove is nothing**: the ray gun's body is orange.
- **Reading `r.pose` (or calling `pose()`) says the poses are the function's own**, and then a frame
  that leaves the tile fails the lint, as it should. A function that never asks keeps the rig's
  poses, and one of those that leaves the tile is quietly drawn standing and moved as a picture: a
  pose that "isn't showing up" is that.
- **A flash is rimmed, a halo's rim is not the figure**: `burst` lays its star on a slightly bigger
  one of a deeper tone (pale flashes were gone on snow, sand and white cloth), and `glow`'s outermost
  ring is fainter than what the lint and the tests count as drawn, so a halo by the tile's edge is
  not the figure reaching it.
- **A head wider than about 13 units hides a pauldron head-on** (a bubble, a hood, a broad helmet):
  `pauldron(..., drop=, out=)` moves it down the arm and out. And an arm is shorter than such a head
  is wide: `rig_arm_to(..., stretch=1.6)` for a hand that has to show past it.

And the second (the Raptor, the Assassin, the Warden, the Samurai, the Plague Doctor, the Vampire):

- **An arc over the head, seen from behind, is a halo**: put the blow's marks to either side.
- **An arc's colour is chosen against what it crosses, not only the ground**: pale gold was gone
  over the Raptor's yellow feet, as crimson would have been over the Vampire's lining.
- **What tells a caster's strike from its ready is the thing thrown along the aim** (`gout`: a tongue
  of fire, a jet, a lance of light; a chain pulled taut), not the star behind the prop. A `burst`
  with a prop drawn over its heart is a few stray rays: `fat=1.6`, a `glow` under it, or the gout.
- **From behind, an arm drawn back comes toward the camera**: low at the hip, not up by the head.
- **Plates across a 13-unit chest are a striped box**: shoulder guards go out on the arm, two
  plates, one rim.
- **A drape that reaches the feet is a slab**: stop it at the shins with a shaped hem, and turn the
  lining over along its top edge.
- **What is strapped to a back is drawn after the arms**, or they hide it.
- **Two hands on one hilt**: `second_grip(at, angle)` is where the other hand goes; draw that arm to
  it with `rig_arm_to`. An older private helper that calls `arm_pts` itself (a sleeve, a gauntlet)
  wants a `pts=None` argument once the arms are placed by hand.
- **A light can be kept inside a shape**: `clipped(draw, shape, lambda l: glow(l, ...))`.
- **The kit's "short" hair under a hat drops its fringe over the near eye in profile**: the Samurai
  has a style of his own with a higher fringe.

And the third (the Pyromancer, the Cryomancer, the Stormcaller, the Earthshaker, the Windwalker:
five masters of an element in one file):

- **Casters are told apart by what their hands do, not by the colour of one pose**: a bare palm
  that throws fire, a staff swung in both hands like a great wand, a rod levelled under a cloud,
  fists raised to a boulder, a fan swept across.
- **A staff as tall as the frame leaves no room ahead of its head in profile**: what it throws
  wants about ten units, so its head has to stay within sixteen of the middle. A caster who should
  point and shoot carries a focus short enough to level (the Stormcaller's rod).
- **At the camera, a caster's blow is a flash low in front of the body**, and it has to hold
  against the robe behind it, not only the ground. A `gout` pointed down the screen is a cone.
- **Thin, pointed, wriggling streamers are tendrils; cloth is a band with a square end and a slow
  wave.** And a prop in its owner's palest colour reads as something else (a white fan was a leaf):
  give it the darkest tone and a rim of the trim.
- **A near-white arc or flash gets a darker rim by itself** (`_rim_of`: the wind's blade was gone on
  snow with a pastel one). `zigzag(p0, p1)` makes a bolt's points for `bolt`.
- The lint says which facing and column reaches furthest, and which are cut by the frame.

And the fourth (the Magma Knight, Frostbite, the Sandstorm, the Thornweaver, the Cloudrunner):

- **A blow away from the camera shows only where it clears the head.** From behind, the head and
  body hide whatever is done in front of them: `beside_head(r, side)` is the clear spot either side,
  where the weapon's end, a `flare` or the thing thrown belongs. A jet from each hand splayed
  outward there is a pair of wings (or a T-pose): keep what is thrown near upright.
- **Straight at the camera, what is thrown is seen end on**: `flare`, a ball of the element with
  its heart off-centre, low in front of the body, where a `gout` pointed down the screen was a cone.
- **A closed loop with thorns all round is a cogwheel**: a coiled whip or vine is an open crook
  with a few thorns. And a whip in a green dress on grass has to be brown: a lash's colour is chosen
  against the dress and the ground.
- **Puffs of dust either side of the feet are slippers**: an element on the ground wants a shape of
  its own (a twist of lobes) set off to one side.
- **A tail ending in what the hands hold is a third arm with a third weapon.**
- **A staff carried in the far hand in profile frees the near hand for the attack**, and its lower
  half is hidden behind the body for nothing.
- **Three pale rims across a front are three stripes** (a helm's band, the pauldrons', the
  tassets'): thin or drop the lowest.

And the fifth (the Inferno, the Glacier, the Mudslinger, the Ember, the Avalanche: creatures of
their element, three of them laying themselves out):

- **Draw the shot as the game draws it in flight.** A crescent "wave" ahead of two hands was a
  two-headed axe held in them; a head of fire with tongues streaming back (`comet`) is the flame
  the game then flies. Look up the projectile (render/projectiles) before inventing its start.
- **A thrown thing level with the mouth is a mug being drunk from, and in front of the legs a ball
  at the feet**: clear of the body, off to a side, with a gap from the hand.
- **Something wound back beside more of its own kind is one more of it** (an ice spike by a cluster
  of crystals): wind back low at the hip, where it is alone.
- **A pale flat box on a back is a sheet of paper**: a carried thing needs its material (staves,
  hoops, straps). A rim wider than the limb it rings is a strap across the chest, and a mote beside
  a glowing tip is a second ember on it.
- **A creature's trunk in profile is as deep as a trunk**, not as wide as its front: the Glacier
  side on was a box with three balls on it.
- **Two creatures of one element are told apart by the count of their outline** (three tongues
  against one curl), a prop, and what moves standing.
- A creature that lays itself out can take its carriage from `carry(direction)` (how far up, down,
  back and forward a body goes in each pose, in the rig's own measures), and `--pick down:7,right:6`
  draws chosen frames big and as the game shows them, for looking hard at one pose.

And the sixth (the Necromancer, the Skeleton King, the Banshee, the Lich, the Ghoul):

- **Two robed casters are told apart over the head and in the hands**: a crown against a peak, a
  floating focus against a staff, and which hand is the blow. The Lich gave up its staff so as not
  to be the Necromancer twice.
- **The shot can be the limb itself, or the prop's own head**: look the projectile up first (the
  Lich's leech bolt is its hand; the Necromancer's staff throws its skull, alight).
- **Lighting a face's eyes for the attack frames (`glow=`) swaps the character for a blank with two
  dots.** Keep the face; light something beside it.
- **A cry is shown at the mouth and by what it becomes** (the Banshee's keening ghost): rings of
  sound over a body are a collar, and either side of a head they are horns.
- **A band laid across a fringe makes fangs of it. Trim over fur hides the fur, and too low under
  it is a shelf. A book with a stud at each corner and a stone in its middle is a die.**
- **From behind, a round thing thrown that touches the head's outline is a bobble**: a gap and a tail.
- **A thin lined shape in ivory comes out dark violet** (claws, teeth): leave it unlined. And a
  glint on something already at the tile's edge fails the lint: keep it inside the blade.
- **An arc in the ground's own hue is lost whatever its rim** (a green cut on grass): a paler body
  and a rim said outright.
- The undead need not breathe: a jaw that works, eyes that wander each its own way, a head that
  lolls, a soul that drifts about a hand and back.

And the seventh (the Reaper, the Shade, the Revenant, the Gravedigger, the Dullahan):

- **A weapon as tall as the frame is not scaled down to be swung**: whole and smaller, the scythe
  was a sickle. The blade stays full size and the haft foreshortens or passes behind the body.
- **An attack can be the character's trade**: the Gravedigger drives his spade into the ground,
  then heaves it up and across with the earth flying, a ready no sword pattern has.
- **Look the projectile's colour up as well as its shape** (the Dullahan's fire is green, his
  blades fly crimson).
- **A thrown thing straight under the face joins the face** (eyes, a round mouth and a flying grin
  stacked were one screaming skull): off to a side. A round thing on a tail directly over the hand
  is a hand mirror on a stick: move the hand away and cut the tail.
- **Tooth gaps right across a crescent grin are a skeleton's bared teeth**: short marks up from
  the lower lip keep the smile. A level haft with a pale cap and two pale hands on it is a barbell.
- **A headless figure's fire must not be head-sized and head-shaped**: tongues, with a darker
  outer tone and enough mass to hold on grass. `pauldron` takes a head between its two caps for
  granted: without one, `out=` and `drop=` by hand.
- A helper private to a file that sways by `r.ph` (the undead's `_torn_cape`) is dead standing
  still: `r.wind`.

And the eighth (the Phantom, the Mummy, the Death Knight, the Shadowfiend, the Poltergeist):

- **A ghost need not float**: among three that drift on tails, legs and a lunge told the fourth
  apart (the Phantom is a masked duellist now).
- **When the blow is a part of the creature, it is gone from the creature in the strike** (the
  Shadowfiend's third eye, shut on its brow because it has flown).
- **A strike that holds a thing, leaves a gap and shows the thing thrown has about 26 units in
  profile**, from the body's middle to the tile's edge: hand out to 9 or 10, a gap of 3, and what
  is thrown in the 12 that are left.
- **Two plumes standing off a head are a rabbit's ears** (one feather, arched over and drooping).
  A bow's loop at the back of a head in profile is an ear, and two ends from one knot seen from
  behind are a hoop: one broad end and a stub.
- **A loose end hanging from a hand head-on is more arm. Spurs on shoulders under the head are
  arrowheads stuck on the wings, and a pale hoof is a white shoe.**
- **A rapier under about 17 units is a dagger**, and a thin white blade wants a mid-blue line at
  `lw` 0.5, not the kit's ink.
- `pauldron(spike=)`'s horn is too small to show past a wide helm: draw a bigger spike behind the
  plate. `ms_eye` has no "wide" mood, whatever its comment says: it draws "bright".

And the ninth (the Paladin, the Ranger, the Berserker, the Crusader, the Druid):

- **A bow is drawn, then loosed** (`_rng_bow`, `_rng_arrow`, `_rng_wake` in `generate_medieval.py`:
  the kit's own `bow` only stands upright; the next archer starts from these). At full draw the
  hand cannot reach the cheek in profile, the arm being shorter than the head is wide: draw to the
  collar at chest height and bend the limbs hard, so the upper tip stops under the chin. Up or down
  the screen a bow upright stands on the face and one flat across with its arrow square to it is a
  crossbow: canted about 28 degrees across the body, it is a bow.
- **A shot flown away from the camera along a canted aim hugs the head's outline and is hidden**:
  set it three units wide.
- **Two knights are told apart by the off hand and the face**: two hands on one haft against a
  shield punched forward, an open face against a closed helm. The Paladin gave up his kite shield
  so as not to be the Crusader in gold.
- **A weapon's head beside a pauldron under a helm's wing is three pale things in a heap**: carry
  it where the silhouette is empty (level at the hips).
- **A hammer head waisted to its haft is a bow tie, and a slab with a lozenge on it a playing
  card**: faces of another metal standing proud of the block, and a round boss.
- **A wash of light over a weapon on top of a flash makes it a ghost**: the flash behind, the
  weapon solid.
- **An axe's bit adds its own breadth to the reach on the side it faces**: steepen the haft, or
  turn the bit up or in.
- One hue from helm to boot again (a blond paladin in gold plate; a brown-haired druid in a brown
  robe with a brown staff): the hair or the robe moves to another hue.

And the tenth (the Bard, the Monk, the Cleric, the Rogue, the Barbarian):

- **A blow of the body needs legs of its own**: `rig(bob=)` sinks the feet with the body, so a
  crouch or a long lunge over planted feet is the function's own legs (`_monk_legs`).
- **Half-lidded "calm" eyes on a shaven head are a sleepy child**: "sharp" under heavy brows is a
  fighter. (`ms_eye`'s "closed" is a happy arc: right for a prayer, and there is no level shut eye.)
- **A levelled staff whose shaft passes behind the body leaves its ring in the hand as a hand
  mirror**: lay the shaft across the body, under the near arm.
- **A ringed disc on a back is an archery target**: spokes and one rim line make it a straw hat.
- **From behind, a tongue of fire or chi standing beside the head is a torch in the hand**: a star
  flash there.
- **Two blades held forward from hands close together are a pair of shears**: one up ahead, the
  other reversed, down and back. Axe bits that fan out from the haft are a bow tie: crescents on
  narrow necks, their horns swept back.
- **A braid as thick as an arm is a hose**: about 2.5 units, close to the skull. A note's flag
  pointing into the hair is clutter: notes are mirrored in profile so the flag flies back.
- **A raised prop and its flash together can reach the frame's top where the prop alone did not.**
- `rig_hood` over the kit's hair wants a flattened style of its own, or the spikes come through.

And the eleventh (the Enchantress, the Jester, the Valkyrie, the Warlock, the Inquisitor):

- **What hangs beside a head takes the place a raised hand wants** (twin tails, a hat's brim, a
  helm's wings): the wind-up goes low or behind.
- **A spear is thrust on one grip**: drawn back level across the chest with most of it behind, then
  the full arm with a step, the point travelling a dozen units to the tile's edge. In profile it
  is drawn as long as that grip keeps inside the tile (about 34 units of an upright 53): not a dart.
  A flare, thrust lines and a gold collar together at its head are a gold trident: one flare,
  behind the blade's foot.
- **A folded wing head-on has its wrist out past the head at cheek height and a nearly smooth
  outer edge**: a fan of tips by the hips is a skirt of leaves, and blue-white all over an ice
  crystal (white, shaded blue). `_val_wing` in `generate_medieval.py` spreads and beats: the next
  winged character starts from it.
- **A card turned edge on is a dark stick**: flip it to its back. A whoosh that touches the
  throwing hand is a sickle in it: a gap. Something flown away up the screen on a comet tail is a
  balloon unless the tail is short and trails outward.
- **Motley is counter-changed**: each sleeve the other colour from its half, or the arms are lost
  against the body.
- The kit's "long", "swept" and "short under a hat" hair all drop a lock over the near eye in
  profile: four of these five have a profile style of their own. `_inq_chain` draws a chain along
  a path, and `_inq_cross` a cross at an angle.

And the twelfth (the Cyborg, the Hacker, the Mech Pilot, the Android, the Chronomancer: the first
of the machines):

- **A machine's idle is its lights**: coils lit in turn, a scan line down a screen and back, a
  beacon, a stack that puffs (`puff`), a hull that settles on its knees. **And its fight can be a
  colour**: every light on the Android turns from cyan to the laser's red.
- **A machine that fires is kicked back**, and the game throws a figure toward its aim as it
  strikes: the recoil drawn in the frame and the lunge partly cancel, so draw the recoil in the
  body's lean and the weapon's kick, not as the whole figure moved back.
- **A pixel icon at sprite size loses its slopes**: the game's data bolt, a three-row head on a
  one-pixel tail, was a cross, and on the back of a hood a crucifix. A four-row head on a
  three-wide tail is an arrow.
- **Two round shells either side of a chest core are a bust**: small, and out on the arm.
- **What hangs from something must be seen hanging from it** (a pendulum whose top is behind the
  head was a cane). Lines across a pale band down a robe are a ladder: studs.
- **Glass over a white helmet is one white ball**: bluer glass, a few units of it showing all round.
- **A thin pipe on a back is a sword's hilt**: short, fat, a lit mouth and a puff. A gun hanging
  head-on is a hand with fingers until its mouth is drawn as an oval seen from above, and a ring
  drawn square to a hanging forearm slants into the belt's line: a level oval.
- The lint's reach is about 0.8 units past the authored shape (ink and contour): draw to 25.

And the thirteenth and fourteenth (the Graviton, the Tesla, the Nanoswarm, the Voidwalker, the
Photon; the Railgunner, the Bombardier, the Sentinel, the Pilot, the Glitcher: the rest of the
machines and the casters of physics):

- **A disc of light between gold hair and gold rays makes them two shapes** (the Photon was one gold
  ball): keep the rays past the disc in every pose, or it is a parka's hood.
- **A prop the colour of the suit it crosses disappears**: the rail rifle is paler than the suit.
  The longest gun is held further back, not shortened; aimed at the camera it is its side view,
  short and pointed down and out (a tunnel of rings round its mouth was a spring).
- **A tail or an arc that ends at the throwing hand is a jet from the palm or a bow held in it**:
  short speed strokes behind the thrown thing, with a gap from the hand.
- **A character whose kit fires and who holds no gun fires from what it holds** (the Sentinel's
  shield).
- **Wings in pairs were a red bar at 77px**: one broad wing a side, with a roundel, reads as a wing.
- **A pixel arrow on a slant needs each pixel turned with it** (the Glitcher's own helper), or keep
  it level or upright: the Hacker's square pixels on a slant were a blob.
- **Glitches keyed on `frame` are the same tear in every idle and attack column**: they follow the
  pose. And a glitch is a figure first: one or two bold slips.
- A parameter named `lit` hides the kit's `lit()`.

And the fifteenth (the Wolf, the Serpent, the Spider, the Bear, the Scorpion: the first of the
beasts, each laying itself out with `pose()`):

- **A beast wears one mark of the genre, small, in one trim colour**: a studded collar with a stone,
  a glowing rune, woad, a circlet. Never a costume.
- **A line from the mouth to a round thing thrown is a lollipop on its stick**: short streaks with
  a gap. A web is thrown as the game draws it, round, spoked and ringed, in white silk.
- **Front legs raised straight up in profile are a rabbit's ears**: arch them over the head, the
  feet hooked down.
- **Two rings over a curve on the back of a hood are a face looking the wrong way** (the cobra's
  false eyes): a rune there instead.
- **A pale round belly makes a teddy**, and stripes round a short upper arm are cuffs at the wrist:
  a grizzly is darker limbs and a ruff over the shoulders.
- **A tail whipped at the camera is the nearest thing in the frame**: drawn after the body.
- **Claw marks** are `_wolf_rake` in `generate_beasts.py`, in the colours the game draws each
  beast's swipe in: the next swiping beast starts from it.

And the sixteenth (the Hawk, the Shark, the Beetle, the Treant, the Phoenix):

- **A falcon stoops where an eagle rakes**: wings folded back to points and talons thrown out, the
  head bobbing standing. Two birds are two species with two attacks, not two colours.
- **A row of grit dots behind a thrown rock is a thought's bubbles**: two short strokes with a gap,
  or nothing. A thrown thing whose tail overlaps the flash behind it is an axe.
- **A fin in the body's own colour is only its ink line**: a darker tone with a rim of light. And a
  dorsal fin drawn before the body in profile is hidden unless its tip stands clear of it.
- **Head-on, wings swept up behind the head in a narrow V are horns**: broad at the wrist, they are
  wings.
- **A gold ring with a tooth hanging from it, on a fin, is a flower. A cream thigh with bar strokes
  is a little face. A hood over the back of a bird's head is a helmet**: a small cup at the nape.
- **Fire as a creature**: every tongue deep crimson outside, orange, gold at the heart and white
  only at the core (the Phoenix).

And the seventeenth (the Hydra, the Mantis, the Jellyfish, the Gorilla, the Chameleon):

- **Several heads get one job each in a pose**: one strikes, one rears to follow, one recoils.
  From behind, side heads turned out in profile read as heads; the backs of three skulls are a lump.
- **A band right under a head is a muzzle**: put it mid-neck.
- **Two scarf tails down the middle of a back are a necktie**: knot it at the side, one broad tail
  over the shoulder.
- **Raising a lying wing in profile bares the belly band under it as a pale plate**: turn the
  abdomen and the wing up together.
- **A tongue's pad peeking at the lips in ready is a clown's nose**, and head-on a long shaft off to
  the side ending in the pad is a drumstick: seen end on, a stub and a big round pad.
- **What the attack is comes out of the walk**: a tongue that flicked on a walk frame (played 1, 2,
  3, 2) flicked every other step, and is the strike's now.

And the eighteenth (the Minotaur, Medusa, the Cerberus, the Centaur, the Kraken: the monsters of
myth as a fantasy MMO's bosses):

- **Three heads in profile**: the one that throws goes on top, where there is room ahead of it, and
  the far head a tone darker. A collar drawn square to a neck that runs sideways is a bar or a bone
  under the jaw: head-on, bow it down at the throat.
- **Head-on, a centaur is four socked legs**: two legs under a waist are trousers. The haunch behind
  is wider than the rider, so what it wears shows either side of her.
- **In profile, an arc that starts at a long muzzle is a tongue**: start it at the brow, ahead of
  the muzzle's tip, and keep steam off it.
- **Small snakes with red open jaws are red flowers at 77px**: a forked tongue says "hiss".
- **A level slab of brow over an eye looks sleepy**: a lid in skin colour with a dark fold, low at
  the inner corner and flicking up past the outer.
- **Cream fletchings massed behind a rider are popcorn.**
- Three archers now draw their bows from the Ranger's `_rng_bow`, `_rng_arrow`, `_rng_wake`
  (copied into each file): a kit `bow` that draws and looses is owed.

And the nineteenth (the Sphinx, the Cyclops, the Harpy, the Griffin, Anubis):

- **A cobra standing off a head in profile is a cat's ear**: set it into the brow band.
- **From behind, two round haunches with a line between them are buttocks**: one pear-shaped mass.
- **A flash behind a rock thrown at the camera is a spiked mace**: dust puffed off its back instead.
- **An iron band under a club's head is a cuff, and the club a fist. A thin ankh with a lapis line
  along its bar is a key**: thick gold and a small eye.
- **A volley either side of a head seen from behind is a pair of horns**: one, off to a side.
- **A gold torc on gold feathers disappears**: enamel between gold rims.
- **A "sharp" eye on a bird's head in profile looks sleepy**: round and open under a heavy brow.
- **A wing raised head-on reads only with its wrist out at about 45 degrees**, or the big head
  hides it; in profile it is swung back to show.
- In profile `pauldron` sits on the rig's shoulder, not on an arm placed by hand: under a big head
  it landed on the chest as a dome.

And the twentieth (the Yokai, the Golem, the Djinn, the Fenrir, the Chimera):

- **A light that runs through a figure standing still**: one part lit an idle step (the core, then
  the shoulders, then the fists), and the 0, 4, 5, 4 loop carries it out and back.
- **A line of light across a fist is a smiling mouth**: a fist has finger grooves.
- **A mane drawn as spikes round one point is a frilled lizard's collar in profile**: locks along
  the neck from the jaw to the shoulders. From behind, a mane with an even hem is a bowl haircut.
- **A round ear on a round head in profile is a bear**: a tongue of the mane over the cheek makes it
  a lion.
- **Two arrow-shaped runes in a row are arrows pointing up**: runes without arrowheads. From behind,
  two glowing marks (or a rune with two legs) are eyes.
- **A pale ball on a dark tail's tip is a club**: shade the tip inside the tail's own outline.
- **A smoke trail drawn as a tapering jet is an axe blade in the hand**: smoke is puffs, rising away
  from the face.
- **A charm drawn as a stroke down and one across is a cross.**
- **Two beasts of one kind** (the Wolf and the Fenrir) are told apart by bulk, a mane, what binds
  them and which paws strike: a pounce with one against a slam with both.
- Claw marks are now copied twice (`_wolf_rake`, `_fnr_rake`), and `carry()` has nothing for rearing
  up (`_fnr_rot` turns a body about its hips): both are owed to the kit.

And the twenty-first (the Alchemist, the Puppeteer, the Gambler, the Blacksmith, the Pirate: the
trades, each with its tools):

- **A trade's blow is the trade's own**: the smith brings his hammer down as onto an anvil, sparks
  off its face; the puppeteer jerks the bar and the puppet lunges on taut strings.
- **A `comet` tail in the thrown thing's own colour, joined to it, is a green gourd**: speed strokes
  with a gap. (A helper for them, and for a glowing string, is owed: the Bombardier's, the
  Alchemist's and `_pup_string` are each hand-rolled.)
- **A flat sweep arc drawn across the body from the throwing hand is a gold wand head-on and a halo
  from behind**: let the thrown card's own spin carry the blow.
- **A control bar tipped up, with two strings spreading to a puppet, is a drawn bow**: level, the
  strings converging.
- **A hammer shouldered in profile with its head behind the neck is a box on the back. A glowing
  bar held in tongs down by the feet is a lit candle**: out at 45 degrees by the knee, and bigger.
- **A startled parrot's wing thrown up toward its owner's head hides his face**: outward.
- **A white glove held in front of a pale face in profile vanishes into it.**
- Two characters of one prop (the Jester's cards, the Gambler's) are told apart by the throw (an
  overhand flick from the ear against a backhand sweep) and what else is in the hands (a die).

And the twenty-second, the last (the Chef, the Musician, the Astronomer, the Runesmith, the
Shapeshifter):

- **A small instrument held at the chin is a stick at game size**: a big round one at the waist (a
  drum) reads from every side. The Musician drums so as not to be the Bard again.
- **A tool pointed at a floating thing with the thing at its tip is a war hammer**: a gap, or keep
  them apart.
- **A band across the back of a ball of hair reads as a belt**: a thin arc with a knot and one broad
  tail.
- **A creature showing through a man** (the Shapeshifter's wolf half) is drawn on the near half in
  profile both ways, so it swaps sides as he turns, as a weapon hand does.

What the pass left owed to the kit, each now copied in more than one generator: claw marks
(`_wolf_rake`, `_fnr_rake`, `_ss_rake`), speed strokes behind a thrown thing, a glowing string, a
bow that draws and looses (`_rng_bow`), chain links, a rearing body (`_fnr_rot`), and a high fringe
in profile (every kit hair style drops a lock over the near eye there, and most characters of the
pass carry a profile style of their own). And a trap in reading the pose: column 0, the standing
frame, is the walk's frame 0 (`p.kind == "walk"`, `p.t == 0`) though idle plays it, so idle motion
keyed `if p.idle:` never shows its first step standing (the Golem's runes never light the core).

**Judging it**: `sprite_review.py --chars x` now draws every column close up (`_close_a/b.png`), the
standing, idle, ready, strike and stride frames as the game shows them (`_game.png`), what moves
between each pair of poses laid over one another (`_motion.png`: cyan what only the first frame has,
red what only the second, yellow where both are but differ) and a film of the character as the game
plays it, for a person to watch (`<slug>.gif`: a breath or two standing, an attack, a walk, an attack
on the move, in each facing). `--lint` says of each sheet whether a facing stands dead still or has
no strike, and fails any column that leaves its tile or its frame, as `CharacterRosterTest` does.

In the game the poses are played by `SpritePose` (client/render/CLAUDE.md, *A player is never
still*), which also throws a figure a few units toward its aim at the instant it strikes: draw the
strike as the blow's end, not its middle.

## Style: MapleStory's proportions in a fantasy MMO's dress

The roster keeps MapleStory's proportions and face, and since 2026-12-04 wears what a fantasy MMO's
characters wear (the owner's reference: World of Warcraft, "an inspiration for aesthetics"): gear
that is oversized, layered and trimmed, a class read from the silhouette alone, and a glow on
whatever is magic. Each rule lives in one place in `sprite_base`, so a new character gets it by
using the kit rather than by imitation:

| Rule | Where it lives |
|---|---|
| **About 2 heads tall**: a huge round head (12.4 x 11.2 units, crown at y ≈ 9) over a small slim body 22 units from chin to sole, short legs, small round shoes. With the feet at y = 54 of a 64-unit frame, a taller figure is only possible by shrinking the skull | `rig` |
| **Eyes are the face**: a tall white nearly filled by the iris, the iris darkening toward the top, a heavy upper lash flicking out at the outer corner, a big catchlight upper-left and a small one lower-right. No nose; a tiny mouth; thin high brows | `ms_eye`, `ms_brow`, `ms_mouth`, `head_face` |
| **Hair is silhouette**: one mass of crown, fringe and side locks with a gloss band across the crown | `rig_hair` + `HAIR_STYLES` |
| **Flat cel shading**: every shape is a flat fill, one hard-edged shadow tone on the side away from the light (upper left), an optional hard highlight. No gradients, no noise | `cel` |
| **Outlines dark but never black**: each part is lined in a dark, slightly richer version of its own hue | `ink`, applied automatically by `ScaledDraw` |
| **Gear is oversized**: staffs taller than the wearer, hats wider than the shoulders, shields half the body | by convention, and the gear helpers (`blade`, `spear`, `bow`, `round_shield`) |
| **Armour is layered and trimmed**: a shoulder plate wider than the arm on anyone who fights in armour (`pauldron`: a domed cap rimmed along its foot, plates lapping down the arm, a horn if it suits), bracers, greaves, a belt with a stone in its buckle, a tabard or a half cape with a device on it; every plate rimmed in one pale metal that is the character's trim | `pauldron`, `gem`, `rune`, by convention |
| **Metal is three tones and a glint**: the fill, the shadow band, a rim of light (`cel(..., hi=)`) and one small bright fleck where the light catches it | `cel` |
| **What is magic glows**: an enchanted edge, a rune, a staff's stone, eyes under a hood: a small soft light (`glow`), or a wash over the thing (`shine`). Small: a halo the size of the figure is fog | `glow`, `shine`, `rune` |
| **A class is read from the silhouette**: the plate wearer's shoulders, the caster's hat and staff, the rogue's hood and twin blades, the hunter's bow and beast. If two characters share an outline, one of them changes it | by convention |

**The proportions are deliberately chibi, and that is not a fault to fix.** An earlier pass
moved the rig to realistic thirds and it was a straight downgrade: the sprites came out small,
spindly and interchangeable, and the roster lost its charm. Do not shrink the head. What the
fantasy MMO's dress adds is on the body the rig already has: a `build` of 1.15 to 1.3 for anyone in
plate, and gear drawn over it.

**The ground they stand on is the same style turned down** (scripts/CLAUDE.md, *Tile Sprites*, *What a
ground is drawn with*): flat tones and one hard shadow, the light from the upper left, but uninked, a few
levels off its own colour, and what stands in it (a clump of grass, a stone, a leaf) small and whole with its
contact shadow, a few to a cell. A figure reads on it by its ink and its silhouette, so the ground keeps its
darks and its brights well inside the figures' and its marks under their size.

**What stands on the ground is the style at full weight** (scripts/CLAUDE.md, *A natural prop has volume*): a
tree, a bush, a rock, a mushroom is inked as a figure is and has volume, its lit side and its shade side, a crown
of leaves in clumps each lit on its upper left and deep underneath, a rock in facets. But a prop is seen in
masses, a wood or a thicket of one, so its detail is in big shapes and tone steps, never in lines inside its
outline: a seam round every clump of a crown, or a spiky edge on a bush, was texture from a screen away where the
same shapes in tone read as trees.

**What stands tall and frames the fight is the style in big planes** (scripts/CLAUDE.md, *Rock that stands in
masses*, and the town's tiles): a crag's face is two slabs a cell, each lit on its ledge and its left and in shade
on its right, inked dark between, a mesa's beds each a lit ledge over a band of shade, a wall's stones each lit
along its top and left; the top of any of them is its flat colour with lays and a thing on one cell in four, never
on every cell. A face repeats every cell along a wall (its pieces know nothing of where they are), so its motif is
big and few: three rows of chunks, or three tall slabs a cell, were a paving or a field of crystals in a mass. A
building shows life by a small warm light in the middle of a face (a lit window, a lantern, a torch), clear of its
edges.

**What people made is the style at full weight, built of solids** (scripts/CLAUDE.md, *A made thing has volume
too*): a lamp, a grave, a stall, a sign is boxes corner on and drums, each lit on its left and in shade on its right,
inked once round its whole outline with a rim of light along its upper left, stone chipped and cracked, wood grained
and nailed, metal with a glint, and one touch of use or life a variant (a cat on a barrel, a candle at a grave). What
it taught: the light is never inside the ink (a flame's tip, a spark or a bubble inside the ring is ink: they go over
it); whatever is of another stuff goes over the ring in its own ink (a blue bird ringed in a post's brown was a crow);
a post or a rod is shaded a step and ringed lighter or it is all ink; a near white takes its shade from a colour of
its own (marble lilac, snow blue), since `shade` of it is a grey and a white column was flat; and a prop is read at the
game's size as a silhouette and a light and a dark side, so the detail that shows is planes, the glow and one touch.

**What a player walks out of the way to see is the style at its boldest** (scripts/CLAUDE.md, *Landmarks*, *The
finish*): a landmark or a curio is a picture many props big, so each of its masses is finished whole (a bold line
round it, a rim of light on its upper left, a band of shade on its lower right), what is of one stuff has its stuff's
colour in its shade (snow and whitewash lilac-blue, ice deep blue low and white at its bevel, marble veined and
gilt-banded), and each carries one touch of story a player finds on a second look (a fish frozen in a slab, a fairy's
door in a toadstool, boots on a step, a hat left on the hay). A solid of flat faces is finished by its tones' regions,
never face by face: a bevel round every triangle of a hull was a crazed pane. In a dark or molten zone the light comes
from below as well (the Cinderlands' iron and basalt banded with the lava's orange along their feet, a red-hot horn
cherry to orange to white), and bone and stone under the moon take a cold lilac shade under a warm lit top. Its
shading is in broad bands a third of a mass deep, or it doesn't show at the game's size: polished bronze a shade band with
a deep core and a reflected rim at its edge and a lit band with a hot streak (the Colossus), a pumpkin a rib a lobe each
lit on its left, a body carved round lofted from sections (the sphinx); and its story is a thing big enough to name
from a screen away (a robbers' rope down the pyramid, the carvers' ladder against Old Jack). A mass with something on it
is drawn in its flat colours and its detail first and lit whole after (`light_mass`: its shade multiplied over it, so
a world's lands, a bell's bosses, an umbrella's ring go on into its shade a step darker), brass and lacquer are bars and
masses a third in shade with a shine, a roof's two faces are two tones, and a figure of light (the Idol) is cel-shaded
in light: its fill, a deeper band, a pale rim.

What the first redraw taught (the Gladiator, 2026-12-04):

- **Trim on every tier is stripes.** Pauldrons of two plates each rimmed in pale gold were four
  stripes a shoulder, a stack of burger buns from behind. The cap alone is rimmed; the plates under
  it are a tone darker and plain.
- **In profile the shoulder is under the chin**: a cap drawn on it is hidden by the head, and only
  its rim showed, as a striped collar. `pauldron` seats a profile's cap on the upper arm.
- **An arc in white is gone on snow and sand.** It is drawn in a colour of the character's own (the
  Gladiator's pale gold) with a thin rim of a deeper tone of it (`slash`'s `rim`).
- **A back wants what the front has**: the half cape with its device (a sun, as on the shield), the
  crest's tail down the helmet. A cape hides the back plate, so it carries the detail instead.

## The kit (`sprite_base.py`)

Everything is drawn as polygons (`Poly`, `Ell`, `RRect`, `Limb`), because a polygon maps exactly
through `ScaledDraw`, can be shifted (which is how `cel` finds a shape's shadow side), and has one
continuous outline — a limb built as a polygon plus a separate round cap had a line drawn across
its tip.

| Helper | What it is for |
|---|---|
| `cel(draw, shape, color, sh=, hi=, regions=)` | fill flat, lay the shadow band (`sh` is how far the lit face shifts toward the light), optional highlight rim, extra `(shape, colour)` regions clipped to the shape, then the ink line on top |
| `blob(draw, shapes, color)` | the union of several shapes as **one** cel-shaded mass with one outline — beards, clouds, fur ruffs, foliage, smoke. Drawing overlapping ellipses one by one inks a line across every seam |
| `bez(p0, p1, p2, n)` | points along a curve from `p0` to `p2` pulled toward `p1`, for an edge that has to bend where an arc won't do — a widow's peak, a collar's wing, a grin |
| `draw.sub()` / `draw.merge(layer, clip=)` | a transparent layer in the same coordinate space; drawing `fill=CLEAR` on it erases. How hoods cut their face opening and how `cel` cuts a shadow band |
| `shade(c)`, `lit(c)`, `ink(c)`, `mix(a, b, t)` | one cel step darker (hue-shifted toward violet, not toward mud), one step lighter, the line colour, a blend |
| `Fixed(r, g, b)` | an outline colour used exactly as given, never re-inked from the fill |
| `rig` + `rig_legs` / `rig_torso` / `rig_robe` / `rig_arms` / `rig_hand` / `rig_head` / `rig_hair` / `rig_hood` / `rig_cape` / `rig_belt` | the humanoid, see below |
| `pose()`, `r.pose`, `r.breath`, `r.wind`, `r.act`; `ATTACKS`, `weapon_angle`, `weapon_scale`; `arm_to`, `rig_arm_to`, `rig_hand_at` | which pose a frame is, and posing an attack: by a preset, or an arm to a point (*Poses*, above) |
| `glow`, `shine`, `slash`, `burst`, `gout`, `comet`, `flare`, `puff`, `zigzag`, `rune`, `pauldron`, `second_grip`, `beside_head`, `carry` | light and motion: a soft light, a wash of light over a shape, a swung weapon's arc, a flash, what a strike sends along its aim, the shot once it has left and the same seen end on, a bolt's points, a sigil in lines of light, a shoulder plate, where a second hand holds a hilt, where a blow made away from the camera can be seen |
| `head_skull`, `head_face`, `face_anchor` | a head without the standard face, a face without the skull, and where the eyes sit — for masks, visors, beards and eyepatches |
| `blade`, `spear`, `bow`, `round_shield`, `gem`, `xform` | gear authored once in a local frame (+x along the object from the grip) and placed with `xform(pts, x, y, angle, scale, flip)` |
| `flame`, `cloud`, `crystal`, `bolt`, `leaf`, `sparkle`, `star` | effects in flat cel tones |
| `creature_setup`, `eye_pair`, `quad_legs`, `draw_paw`, `rot_pts` | the non-humanoids: frame layout, a pair of eyes (far one narrowed in profile), a quadruped's trot |

A humanoid is `rig(...)` plus the rig calls, with its costume hung off the anchors
(`shoulder(side)`, `hand(side)`, `hand_at(r, side, reach, lift, out)`, `foot(side)`, `hip(side)`,
`sh_y`, `waist_y`, `hip_y`, `head_cy`, `hx`) in between. `build` scales the body's width — 1.3 is a
bruiser, 0.9 a waif — and `head` the skull, for the few whose hat needs headroom. `r.d` is the facing
(-1/0/+1), `r.back` the up view, `r.near(side)` whether a limb is on the camera side, `r.ph` the
stride phase. Draw order changes with the facing, which is what the `layer` arguments are for:

```
rig_hair(layer="back") -> rig_cape(layer="under") -> rig_legs -> rig_arms(layer="far")
  -> rig_torso / rig_robe -> rig_arms(layer="near") -> rig_head(hair=, style=) -> hat
  -> rig_cape(layer="over")
```

The far arm is behind the torso in profile; long hair and capes are behind the body head-on but
over it from behind. Anything a hand holds is drawn after the arm and before `rig_hand`, so the
fingers close over it. Pass `hat=True` to `rig_head`/`rig_hair` when something is worn on the
crown: the gloss band is left off and the brows are drawn so the hat can sit on them.

Things learned the hard way, all of which the gallery caught:

- **Everything around the head is sized to the head.** `rig_head`, `rig_hair` and `rig_hood`
  derive from `r.head_rx`/`head_ry`; anything hand-placed (a helm, a crown, a mask) has to be
  checked against it, or the headgear ends up too small for its own skull.
- **Headroom is 15 units over a bare crown, and none under the feet.** The frame shows y = -6 to
  58 of the space a draw function authors in (`HEADROOM`; *Rendering pipeline* below), the crown
  near y = 9 and the soles on 54. A hat, crest or flame may go up to y = -5.5; what hangs lower
  than y = 57.5 (a sword's tip, a cloud underfoot) is cut off. `sprite_review.py --lint` fails a
  sheet drawn up to either edge. Until 2026-11-10 the frame was y = 0 to 64, nine characters' hats
  and flames were cut flat by its top, fifteen more were drawn hard against it, and the advice
  here was to shrink the skull.
- **Streaming hair must fall.** Hair locks that rise away from the head read as horns or wings at
  77px (the banshee came back horned twice). Start every lock at the head and let it fall, curling
  at the tip.
- **Draw order is load-bearing.** A glow painted *after* the thing it lights swallows it; auras,
  wings, tails and back hair go behind.
- **Value contrast, not just hue.** Three near-identical darks merge into one blob at 77px (the
  gorilla, the first death knight and magma knight were both "dark ball with horns"). Give every
  character one shape nobody else in its category has — the magma knight's helm is a volcano.
- **Claws and fangs authored at 3.5 units land at four screen pixels** and read as a row of shark
  teeth. Keep them ~2.
- **A quadruped seen dead-on has no silhouette.** The DOWN/UP rows of the animals are the animal
  coming at (or leaving) the camera, head biggest, body falling away behind.
- **Similar creatures need different species, not different colours.** The Raptor is a bald eagle
  (white head, brown body), the Hawk a slate-blue falcon with a barred chest, the Griffin a gold
  eagle-lion, the Phoenix a bird made of fire.
- **`rig(bob=)` takes the bob for this frame**, a number, not the per-frame list. And a list of
  four indexed by `frame` (`[0, 1, 0, -1][frame]`) is still right: `frame` is the walk's own, 0 for
  the idle and attack columns, whose pose is `pose()`'s.
- **The kit's profile ear is a ring, and a ring by an eye reads as an eye.** Beside the
  Cyclops's one eye it was a second one, beside the Jester's wink a monocle: leave the ear off
  in profile, or draw it as a C well back from the face.
- **A lash flick on an eye with no partner reads as a wink.** The Cyclops's eye is drawn by
  hand, with a heavy lid and no flick.
- **White lined in the kit's ink reads as hair.** Snow heaped on the Glacier's head came out a
  white wig, and a band of it round the crown a headband. Snow lies on top, in lumps, lined in a
  pale blue (`_snow`).
- **A palette says things the shapes don't.** The Jester in red and green motley was a
  Christmas elf at 77px whatever its hat did; in red and purple it is a jester.
- **Characters drawn as a pair of halves keep each half on its own side as they turn.** The
  Jester's right half is red head-on (the camera's left), from behind (the camera's right) and
  walking right, where his right side is the near one; a profile drawn the same colour both ways
  swaps colours as he turns round.

From the roster-wide review of 2026-11 (every character looked at in all four facings, close up
and as the game shows it, by `sprite_review.py`):

- **The facing nobody looked at is where a character is unfinished.** Most of what that review
  found was in the UP rows and the profiles: a featureless ball of hair colour over a plain back,
  a prop that only existed head-on (a staff, a wand, a quiver, the Minotaur's axe), a weapon that
  changed hands as its owner turned. Players run up the screen as much as down it. A back wants
  what its owner carries there: the cape's emblem, the quiver, the braid, the pack, the pelt's
  tail, the mask's cord tied at the nape.
- **What a character wears has to read as what it is.** The Berserker's wolf pelt was a grey
  steel dome until it got ears, a snout over his brow, fangs and a tail; the Deathknight's "skull
  visor" was dark sockets on a dark helm, and there was no skull on the sheet; the Banshee's
  streaming hair was a white spider. Name the thing, then check a stranger would name it too, at
  77px.
- **One hue from head to foot is one shape**, whatever the linework inside it says. The Griffin
  was a yellow chick until its head went pale gold and its wings got teal tips; the Centaur's
  hair, horse and bow were three browns; the Yokai's white hair, white robe and white mask were
  one pale mass, and on snow not even that. Give a character two or three areas that differ in
  hue or value, and let the linework be detail.
- **A four-legged body head-on needs depth, not four legs in a row**: chest and forelegs
  forward, haunches behind, narrower and a tone darker (the Centaur was a girl sitting in a box;
  the Sphinx a pharaoh's head on a stool).
- **A staff held straight up in the near hand cuts the face in two in profile.** Lean it, hold it
  out to the side, or carry it across the body.
- **Thin things are all outline.** A shape under about 2.5 units wide inked at `lw=1.0` is mostly
  its own line: pale staffs, gold hems, bolts and ribbons come out dark, and a 1.6-unit trim band
  reads as ink, not as colour. Draw it wider, ink it lighter (`lw` 0.6), or leave the line off.
  The same goes for hairlines inside a shape: the MagmaKnight's lava cracks and a mummy's
  half-unit wrap lines were gone at 77px; fewer, wider marks read.
- **Headroom is for silhouettes.** With fifteen units over a crown, the Reaper's scythe, the
  Chronomancer's clock, the Samurai's kasa, the Druid's antlers and the Chef's toque grew into
  the size that makes them the character's outline.
- **Something that circles a character crosses its face on every stride.** The Yokai's foxfires
  sat on her mouth, the Poltergeist's teacup on its; hold what floats out to the sides and let it
  bob.
- **From behind, the skull under the hair's hem is hair.** `rig_hair` fills it with the hair's
  shadow tone: bare, every haired head seen from behind had a row of pale teeth at its nape,
  which three reviewers reported separately.

## Rendering pipeline (`sprite_base.py`)

Draw functions author in a 64-unit space with the soles on y = 54. They never draw at that size:

```
ScaledDraw onto a 256px canvas  →  the pose as a picture  →  Lanczos down to 128  →  finish_frame  →  quantize
   (supersampling)                 (only for a function        (contour ring)                          (255-colour
                                    that drew it standing)                                              palette)
```

- **The frame is y = -6 to 58 of that space** (`HEADROOM` = 6: `render_frame` hands every draw
  function `oy = HEADROOM`, and everything one draws hangs off `oy`). So in a sheet's frame the
  soles are on `FOOT_LINE`, 60 of its 64 units, and that line is what the game stands on the
  ground: the renderer and the menus place a frame by `Constants.SPRITE_FOOT_LINE`, which has to
  change with `HEADROOM`. It was y = 0 to 64, with ten empty units under the feet and none over
  the head, and the renderer stood the frame's bottom edge on the ground: every character hung
  7.5 units over its own shadow.

- **`ScaledDraw`** proxies `ImageDraw` and multiplies every coordinate, radius and stroke width.
  It also re-inks outlines: any dark outline on a filled shape is replaced with `ink(fill)`, so
  even an old call site passing `OUTLINE` gets a coloured line. Box primitives map `x1` to
  `(x1 + 1) * scale - 1` so a scaled rectangle exactly covers its source pixels; `point` fills a
  whole `scale x scale` block.
- **`finish_frame`** is just `add_contour`: a one-pixel ring outside the silhouette in a darker
  version of the edge it borders, laid *behind* the frame so the anti-aliased edge survives. It
  is what keeps a character readable over both pale sand and dark water. The shading itself is
  authored in the art by `cel`: the previous image-space pass (bevel, rim light, occlusion ramp
  and a fixed grain field) was painterly by design and fought flat colour everywhere.
- Sheets are saved as a **255-colour palette PNG** with alpha in `tRNS`. Palette alphas ≥250 are
  snapped to 255 (the octree splits on alpha too, and would otherwise leave every body pixel at
  252-254). Both loaders expand it back to RGBA: `stbi_load_from_memory(..., 4)` on the GL side,
  `javafx.scene.image.Image` on the UI side.

A sprite is displayed at `PLAYER_DISPLAY_SIZE_PX` (48) times `CAMERA_ZOOM` (1.6) ≈ 77px, where
one authoring unit is about 1.2 screen pixels. **Judge any change at that size**, not at the
128px sheet resolution.
