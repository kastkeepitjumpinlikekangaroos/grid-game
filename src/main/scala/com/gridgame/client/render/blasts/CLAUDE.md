# client/render/blasts

`client/render/blasts/`. A blast is what an area attack sets off: an explosion
(`explosionConfig`) where it stopped, a splash where it struck (`aoeOnHit`) or at the end of its
range (`aoeOnMaxRange`), a ground slam (a zero-range projectile with both), or a mine going off.
There used to be two animations for all of them — a fireball and a set of rings — tinted with the
thrower's random player colour (`Player.generateColorFromUUID`), so a Pyromancer's and a Plague
Doctor's could come out the same green. A slam was both at once: every slam in the game, a Wolf's
howl, the Spider's web, Medusa's gaze, went off as a grenade and played the grenade's bang over its
own sound.

- **Picked by who threw it** (`styleOf(characterId, projectileType)`): a table by projectile type
  and a second by (character, type) for a type thrown by characters with nothing in common — the
  same shape as `AbilitySounds`' two tables. Five characters slam a `TREMOR_SLAM` (the Banshee's
  wail, the Shadowfiend's burst, the Nanoswarm's swarm, the Harpy's shriek, the Golem's quake; the
  Beetle's tremor went with it to its Horn Flip) and four throw a `GRENADE` (the Soldier's frag, the
  Bombardier's comic bomb, the Railgunner's EMP, the Pirate's cannonball). The client records the
  thrower's character with each blast (`GameClient.blast`, through `characterIdOf` when the packet
  arrives). `BlastStyleTest` holds the roster to it: every attack that blasts has a style, and no
  two characters share one.
- **78 styles, 17 engines.** An engine is a family's anatomy — the fireball every explosion shares,
  a liquid's splat and droplets, a quake's cracks and rubble, electricity's bolts and burnt scar —
  and a style is its thrower's palette and motif: a skull rises out of the Plague Doctor's miasma,
  souls stream in to the Necromancer, the Chronomancer's clock runs backwards, the Wolf's howl has
  a moon. One change to an engine reaches every blast in its family, as with the projectile
  factories and the sound engines.
- **Two layers.** GROUND (the scorch, cracks, webs, glyphs, the ring racing out, and the back half
  of anything standing up out of the ground) is drawn in the ground pass after the traps, so the
  players standing in a blast and the walls in front of it cover it. AIR (the flash, fireballs,
  debris, smoke, the front half of what stands up) is drawn over everything, where all of it used
  to be: a scorch mark lay across the sprites of everyone standing in it.
- **The real footprint.** A blast of radius r reaches r cells in every direction, which on screen
  is an ellipse √2·r half-tiles across (`footprintW`/`footprintH`). The old rings were drawn at r,
  71% of the area that was hit.
- **One blast per event** (`GameClient.getBlasts`, keyed by projectile and server tick,
  `blastKey`): the HIT on whoever a splash struck and the HITs on everyone it caught arrive in one
  tick, and are one blast; a piercing splash that goes off again later is another. A splash at the
  end of a range isn't drawn where the terrain stopped the shot first, since the server sets none
  off there.
- **Sound**: `explosion.wav` plays only for an explosion that deals damage. A slam's, the web's and
  the ink's explosion (0/0 damage) exists only to be drawn, and their own sound played when they
  were cast.
- **Light and shudder**: each style has a light colour and strength (none for mud and ink) and a
  heaviness, which drives the post-processor's radial warp and a small camera shake, once, when a
  heavy blast goes off within 6 cells of us.

**Cost.** Everything is a function of the blast's progress and seed: no state, no allocation.
Measured back to back against the old animations (`render_bench --blasts=14`, the same stream of
events, the Meadow at High on a 3200x1800 framebuffer): blasts shaded 3.1 million fragments a frame
against 5.9, frame building fell from 4.25 to 3.9 ms and GPU time from 15.2 to 14.5 ms, allocation
stayed at 3.1 KB a frame with no GC; at Low, 0.4 million fragments against 0.9. In the ordinary busy
scene (150 projectiles) the blasts went from 3.3 to 2.2 million. The old explosion's 800x600 flash
rectangle alone was more fragments than a dozen of the new blasts. A crowd of blasts draws fewer of
its small things (`detail`, from 1 down to 0.5, and 0.65 at Low); what makes each recognisable —
its shape, its glyph — is always drawn whole.

Rules learned making them, in the spirit of the projectile ones:
- **What an explosion throws is drawn before its fireball**, so it comes out of it. Drawn after,
  the chips were grey specks painted across the flame.
- **A fireball comes apart as it cools**: its lobes drift apart, rise and shrink. Held together to
  the end, it went down its heat ramp as one dark red ball.
- **Smoke is lit a tone, not highlighted.** Lit hard from one side, every puff was a glass marble
  and a cluster of them a pile of pebbles. Dust rolling along the ground is big, flat and barely
  inked.
- **A splat's outline is a sum of waves**, not a random radius per point, which came out a jagged
  polygon. A blob's gloss is a small offset glint: a lit core in its middle made every glob of lava
  a coin and every glob of sludge an eye.
- **Anything standing on the ground is drawn by the layer it stands in** (`mine(y)`), far to near.
- **A cross lying on the ground runs along the screen's axes**; along the ground's own, it is an X.
- **A curl belongs at the tip** (`tendril` weights it that way): bent more than about a radian and
  a half, a vine or a tentacle bows over into a croquet hoop.

**Judge a change in the gallery**: `projectile_gallery -- out --blasts` (or `--blasts=wail,web`,
by style name) writes one row per style at five moments of its life, at its real size over four
grounds (dark stone, grass, sand, snow), with a stand-in player in the middle so the two layers can
be told apart; `blasts_NN.txt` names each row and who sets it off. `--blasts=... --cover` writes
`cover.txt` instead: how much of a player each blast's air layer hides (the share of seven
stand-ins' pixels it changes, at forty moments, two seeds), to hold a redraw to hiding nobody more
than the old one did; run it with the old classes first on `--main_advice_classpath` (the
gallery's FIRST argument) and compare. Then look at it in a match: `render_bench --blasts
--screenshot=out.png`, on a bright map and a dark one; `--blasts-of=frag,tesla_fork` keeps the
bench to those styles, for an A/B of a family's own blasts.

To give an attack a blast: add a style constant and its `style(...)` line (name, duration, light,
heaviness), draw it in its family's engine (or add an engine), and map it with `byType`, or with
`only` for one character's take on a shared type. `BlastStyleTest` fails until every attack that
blasts has a style of its own.

## Bold and inked: the cartoon kit (2026-12-10)

The sprite quality pass redrew the thirty-one blasts of `Explosions`, `Fire`, `Electric`, `Sonic`
and `Nanites` on a kit of their own (`Toon`), so that each reads as the end of its thrower's new
projectile and as a cartoon blast: a flash, a pop, a peak, a clean fade. Every shape in it is read
from a table made once, turned by one sine and cosine a shape, inked by its own outline pushed out
and filled behind it, and shaded in one fan: a cloud lit from a point toward the upper left to its
shade at its edge (`ShapeBatch.fillFanGradient`, a third of `fillFanShaded`'s indices; the burst
stars keep `fillFanShaded`, whose middle band is their yellow):
- **The flash** (`flashStar`): the first 40-55ms, a white-hot inked burst over where it went off,
  its points in the style's colour. It replaced a soft disc the size of the footprint.
- **The fireball** (`Explosions.fireball`): five to seven clouds of fire (`cloudInk`, `cloudBody`: a
  scalloped outline of six bumps, lit toward the upper left) popping out past their size over a
  twelfth of the blast (`popBack`), rolling, running down the heat ramp from white-hot to smoke
  outer ones first, drifting apart, rising and shrinking away; inked as one mass, every ink before
  any body. About as big as the old lobes, which were three ovals a lobe.
- **What it throws** (`chunks`): pieces of what blew up, each its thrower's (the frag's olive casing
  and its pull ring, the rocket's red fins, the comic bomb's black shell, the cluster's red strap,
  the shark rocket's teeth, gunmetal, copper coils, splinters, hazard plates, lava and crust), on
  arcs that fall with their weight, a shadow under them while they fly, bouncing once and lying
  there. **Sparks** (`sparks`) are solid inked streaks, not added light: no blend switch.
- **Smoke** (`smoke`): clouds rolling up off the fireball and above the heads in it, swelling, then
  shrinking away and thinning: the comic bomb's black, the cannon's white powder bank, napalm's oil,
  the eruption's ash; its eyes peer out of the Bombardier's. A rocket's ring of smoke rolls out
  along the ground (`puffRing`).
- **On the ground**: a scorch, a ragged star of soot fading to its tips in one fan (`soot`); and the
  ring (`shock`: two ribbons, its ink and its band white-hot along its front) racing out to the edge of what was hit by two fifths of the
  way through and thinning there, which is the hit area to read.
- **Fire** (`flame`, `flameField`): a tongue of ten points round a point a third of the way up it,
  its tip leaning, a lick curling up off one side, inked, a hotter teardrop of six inside it.
- **Electricity** (`zap`): fat cartoon bolts of few kinks (they don't fold), ink toward indigo, a hot
  core, struck afresh as they fade, **lying on the ground under whoever stands in them**; Tesla's
  plasma globe at his blasts' heart, the Stormcaller's scowling storm cloud over his thunder, the
  Jellyfish's bell of light with its little face and lightning for tentacles, the Cyborg's hexagons
  turning out over the ground (`hexBand`) with data cubes (`cube`) flung off them.
- **Sound**: a boom bursting at its heart and rings of it as bold ribbons, broken into arcs
  (`ringArc`), waving (the Wolf's, `shapedRing`) or jagged (the roar's and the shriek's); the
  Musician's equaliser; claw marks gouged in three bands; the Wolf's moon an inked crescent.

**Hiding nobody more**: the air layer of twenty-three of the thirty-one hides as much of a player as
it did or less (`--cover`, above), the other eight (the sounds' and the nanites', each with a boom or
cubes at its heart where there was a soft flash) a tenth to three tenths of a point of a player's box
more over their lives, and the most at any moment is lower for most. A fast pop hides more for its first tenth, which is paid for by a fireball that
cools and shrinks sooner and smoke that rises over the heads in it; arcs and the Pyromancer's racing
wall of fire went into the ground layer, where fat bolts drawn over players had hidden them.

**Measured** against the old (the old engines compiled against the new jar and put first on the
classpath). Counted with a counting `DrawStream`, each blast's two layers drawn once a moment as a
frame draws them, eighty moments and two seeds: all thirty-one together 22% fewer vertices and 21%
fewer indices at a 4K screen's density (2.8 pixels a unit), 22% and 21% at 1.6, 21% and 20% at 1.0
(Low's), and every one of them fewer at all three. On the render bench (`--blasts=16
--blasts-of=` the family, no projectiles, the Meadow, 4480x2404, alternated pairs) the air layer
shades 0.48 million fragments a frame where it shaded 1.17-1.22 and the ground layer as many as it
did (1.23-1.27 against 1.20-1.27) at High, the frame 71.7-71.8 million against 72.4-72.6; at Low
0.06 against 0.14 (19.12 against 19.20 in all), at Medium 0.12 against 0.29; a frame built in
3.55/3.45/3.39 ms against 3.16/3.56/3.44 at High and 2.01/2.06 against 2.09/1.97 at Low, within the
bench's noise. In the ordinary busy scene (`--blasts`, 150 projectiles, every family's blasts) the
air layer 1.76 against 2.14, 86.7 against 87.0 in all, 3.37/3.44 ms against 3.43/3.53. Nothing more
allocated (2.4 KB a frame either way, 2.7 in the busy scene).

**What a table costs follows its size on the screen**, or it doesn't hold at every tier: an oval's
segments follow how big it is on the screen (`curveSegments`), and a table of points doesn't. Drawn
at a 4K screen's density the first tables were cheaper than the old ovals and at Low's dearer; a
cloud is now twenty-four points, eighteen under 34 pixels across or twelve under 20, and a ring
twenty-eight stations or twenty under 150 (`sb.pixelsPerUnit`). Count at more than one density.

Rules learned making them:
- **A blue flame is a drop of water**: the Chef's flames are orange round a blue heart, as his
  projectile is.
- **A plain teardrop is a candle flame**; a lick curling off one side makes it fire. Keep the lick on
  one side for a flame's life (its sign is the flame's, not its flicker's), or it flips.
- **A smoke ring drawn as a band is a tyre**: a ring of puffs rolls.
- **Opaque smoke held to its end sits on whoever is in it**: let it rise over their heads and thin.
- **Blasts cool from the outside in**: a fireball whose outer clouds go to smoke first reads hot at
  its heart to the end.
- **One stand-in measures the hash, not the blast**: where three chunks happen to land decides one
  box. `--cover` takes seven stand-ins and two seeds. It draws the ground layer twice (with the air
  and without), so don't count vertices through it: count with each layer drawn once a moment.

## Wet, frozen, stony and growing: the kit's matter (2026-12-10)

The sprite quality pass then redrew the thirty blasts of `Liquids`, `Water`, `Ice`, `Earth`,
`Nature` and `Stone` (and the generic) on `Toon` and a second kit beside it, `Matter`: what those
elements burst into, drawn the same way (tables, ink pushed out and filled behind, one gradient fan
lit from the upper left). Each reads as the end of its thrower's projectile, in its palette:
- **A splat** (`splat`): a lobed puddle, inked, glossy toward the upper left, a glint, drops lying
  round it; **its pop** (`splatPop`): a flower of goo bursting out past its size for the first tenth
  and slumping into it, white at its heart. Both lie on the ground: the pop first stood up in the air
  and hid whoever it struck.
- **Drops with weight** (`drops`, `teardrop`): flung on arcs, each pointing the way it flies, its tail
  stretched by its speed (shorter for goo and mud than for water, or a lime drop is a leaf), a small
  splat where it lands; from a height (`z0`) for the geyser's rain.
- **A crown of water** (`crown`): a wall popping up round the splash and flaring, its rim scalloped
  to points with a ball of water sitting on each that leaves it and falls; its far half in the ground
  layer seen from inside, its near half in the air, lit at its rim and see-through toward its foot.
  Thin jets with balls on them read as icicles. Mud's is the same wall in mud.
- **A column** (`column`, `streak`): the geyser's water and Anubis's sand spouts, a band lit across
  from its left edge to its right, foam or a puff of sand off its top.
- **Cracks** (`cracks`): a star of tapered inked lines with a lit lip along their far side, a fork
  each, a glow down the middle where the style has one (the Golem's cyan rune, Anubis's gold, the
  meteor's fire); a crack kinks by a share of its own length, so a short one is straight, and is never
  wider than its steps carry: it never folds. The lip only where it is three pixels wide.
- **Dust rolling out** (`dust`, `puff`): flat puffs of four round bumps along the ground, turning as
  they roll, swelling and thinning, barely inked, **in the ground layer**: dust at everyone's feet that
  hides nobody (the quakes', the avalanche's snow, the miasma's and the swamp gas's fog). What rises is
  still `Toon.smoke`, and rises over the heads in it.
- **Crystals and rock spikes** (`crystal`, `crystalRing`): popping up past their height on a ring, a
  lit face and a shaded one meeting on a ridge with a band of body up the lit one, a glint up its
  edge; sinking back, or with `shatter` gone at once and thrown as shards (`shatter`, off the ring
  they stood on).
- **Leaves and petals** (`leaves`, `leaf`): burst up fast, then drifting down slowly, swaying and
  tumbling (their width with a turn), lying where they land; a petal rounder, with a light heart.
- **Bubbles** (`bubbles`) rising and popping into a ring; **a star** (`star`) for the Astronomer; a
  **frost star** (`frostStar`) of six long points and six short with a chevron across each arm; a
  **bowl** (`bowl`) for a crater, dark at its far wall; a **swoosh** (`swoosh`), a crescent cut drawn to
  a point at both ends, white-hot along its outer edge (the Berserker's); and `burstG`, `Toon.burst` in
  two tones (a flare behind the Gorgon's eye and Anubis's ankh).

The styles, each its thrower's: the Plague Doctor's goo (its flies buzzing out, its stink rising),
his bottle (glass, the label with the plague's red cross, its cork, pus, purple gas welling at the
feet) and his miasma (a fog with a skull laughing up out of it, jaw working); the Alchemist's potion
(bubbles pink, cyan and lime) and his flask (glass, acid fizzing, holes burnt, steam); the Scorpion's
venom spattered and sizzling; the Mudslinger's mud (a crown of it, globs, his lily pad flung spinning
with its bud); the Kraken's ink and his navy tentacles spotted white; the Hydra's swamp gas with its
heads of gas rising out of it, slit-eyed; the Tidecaller's splash and geyser; the Avalanche's ice
quake (a frost star, crystals in two rings shattering) and his crush (boulder chunks, snow-cap clumps,
snow rolling out); the Cryomancer's nova (crystals popping up behind the ring); the Cloudrunner's
storm cloud and hail (a star of frost where each stone strikes); the Earthshaker's spikes and rubble;
the Beetle's dirt and bronze chitin; the Golem's stone blocks round his cyan rune; the Gorilla's crater
and torn turf; the Mech Pilot's hex shock, sparks, plates and steam; Anubis's gold runes, sand spouts
and ankh; the Berserker's three swooshes; the Astronomer's KA-BOOM of gold fire, crater, purple stone
and stars flung out; the Thornweaver's thorns and rose petals, and her vines blooming roses; the
Druid's leaves, some gold; the Treant's splinters and sap, and his roots, which now bow up and away
from their run on the screen (a root running up the screen was a post going up and down its own line,
and folded); Medusa's eye opening between green lids in a flare of gold over a wave of stone leaving
the ground grey and cracked. The retired Spider's web is as it was.

**Hiding nobody more**: every one of the thirty hides as much of a player as it did or less over its
life (`--cover`: summed 175.8 → 117.8 points; the avalanche 11.8 → 2.4, the venom cloud 12.9 → 6.8,
the miasma 12.1 → 5.4, the quakes about half), the most at any moment lower for nineteen: the rest
are a pop's first frames. Liquid pops, dust and fog went to the ground layer; smoke rises higher and
thinner; a crown's near wall is see-through toward its foot.

**Measured** with the counting harness (each blast's two layers once a moment, eighty moments, two
seeds): the thirty together 16% fewer vertices and indices at Low's density (1.0 pixel a unit), 18% at
1.6, 22-23% at 2.8, and every one of them fewer of both at all three. On the render bench
(`--blasts=16 --blasts-of=` the thirty, no projectiles, the Meadow, 4480x2404, the old engines first on
the classpath, alternated) the air layer shades 0.65-0.66 million fragments a frame where it shaded
2.41-2.47 at High, and the ground layer 2.83-2.88 where it shaded 2.47-2.52 (the pops, dust and fog
moved there), the frame 73.8 million against 75.2-75.3; at Medium 28.8 against 29.2 (air 0.16 against
0.59, ground 0.71 against 0.64); at Low 19.33 against 19.48 (air 0.08 against 0.26-0.27, ground 0.34
against 0.31). A frame built in 3.12/2.97/3.11 ms against 3.23/2.91/3.34 at High, within the bench's
noise; 2.4 KB allocated a frame either way. In the busy scene (`--blasts`, 150 projectiles) the frame
85.9 million against 86.7, air 0.77-0.79 against 1.77-1.78, ground 2.34-2.37 against 2.17-2.18.

**`Pieces.cracks` no longer folds** (it did for every caller, the explosions' and the lava pools', in
the frames its cracks grow): a growing crack kinks by its share of its grown length and is no wider than
its steps, the same rule as `Matter.cracks`. Grown, every crack is what it was, pixel for pixel (the
gallery's cells after growing are byte-identical; only the growing frames moved).

Rules learned making them:
- **A thin spike with a ball on its tip is an icicle**: a water crown is a wall with a scalloped rim.
- **A pointed drop in lime is a leaf**: goo's drops are round, their tails short.
- **A scalloped puff of two points a bump is a hexagon** at a puff's size: give a bump three or four.
- **Anything that bursts up over where it struck hides whoever it struck**: lay a liquid's pop on the
  ground, and keep dust and fog there; only what rises goes in the air, and it rises over the heads.
- **A root along a ray toward the top of the screen is a post**: bow arches sideways on the screen.
- **Count at Low's density first**: tables don't thin as ovals do, so a style under budget at 4K can be
  over at Low (`fillFanShaded` is three times a gradient fan's indices; use it only where its middle
  band is the look).

## Light, the dark, the pull and luck: the kit's arcana (2026-12-10)

The sprite quality pass then redrew the sixteen blasts of `Holy`, `Dark`, `Inward` and `Luck` on `Toon`,
`Matter` and a third kit beside them, `Arcana`, each the end of its thrower's projectile and in its palette:
a pop, a peak, a clean fade, and a ring or a sigil on the ground the size of what was hit. The kit:
- **A beam** (`beam`): light driven down out of the sky, inked down both sides, pale at its edges going
  white down its middle, solid low down and fading out above; eight quads. Where it stands behind the
  middle of its blast it is the ground layer's (`mine`, as anything standing on the ground is), so whoever
  stands in front of it is drawn over it.
- **A pop lying flat** (`popFlat`): a burst on the ground bursting past its size and gone, white at its
  heart; it hides nobody, so the blasts whose air layer must hide almost nothing (the black hole, the
  repulse, the maw) pop on the ground.
- **A sigil** (`sigil`): a band inked as `Toon.ring` draws one, a hairline ring inside it, runes cut into
  it as small inked wedges. **An arm of a whirlpool** (`spiralArm`): a crescent drawn to a point at both
  ends, built in the ground's own polar frame (each station's two edges on one ray from the middle), so it
  never folds however tight it winds; the old arms were strokes as wide as the spiral was tight and folded.
  **A disc** (`disc`): a hole's floor, a whirlpool, a clock's face. **A twinkle**: a four-pointed star.
- **A ghost** (`ghost`): a sheet ghost, round over its top, its hem scalloped and trailing the way it came
  from, inked, lit, two eyes and a wailing mouth. A teardrop with its point down and two eyes was a map
  pin. **An eye** (`eye`): an almond inked, a ringed iris, a slit, a glint, blinking. **A bone** (`bone`):
  a shaft and two knobs at each end, inked as one.

The styles, each its thrower's: the Cleric's smite, a beam of his gold out of the sky onto a sun of
twelve rays burnt into the ground with a white cross at its heart, feathers drifting; his judgment, a
golden sigil, a crown of beams driven down round it one after another, each striking a burst where it
lands, the feathers of the wings that carried it; the Crusader's shield bash, his shield (gold, white,
his red cross) flashing up over a quake of gold cracks, a gold ring and dust; the Gambler's jackpot,
coins flipping and falling with their weight to lie gold on the ground, his cards (the ace of spades, a
heart, their backs his wine) fluttering down, two dice tumbling, bouncing and coming to rest, gold stars;
the Necromancer's harvest, souls popping up out of the ground round her green sigil, rising over the heads
and streaming in to her as her fire flares; her raised dead, hands of bone clawing up out of their graves
(the grave-light green in each) and closing, souls rising out of the graves furthest back, clods and
bones flung; the Skeleton King's bones bursting out of a pop of corpse-light, his skull hopping out of it;
the Banshee's echo, her tear splashing in silver-lilac, rings of sound echoing out fainter each time, a
ghost wailing up; her wail, her face screaming in a mass of white hair (her projectile's) over waving rings,
the scream ringing off her in arcs, ghosts flung out; the Shadowfiend's burst, a pool of void with his
pink eyes opening and blinking in it, tendrils of shadow lashing out over the ground, its smoke rising;
his void pull, his maw opening on the ground, arms of shadow spiralling in to its lips, fangs round the
dark, his third eye, snapping shut into a burst; Fenrir's frenzy, claw slashes torn three at a time all
round, blood flung, the life drawn up to him; the Graviton's black hole, a disk white-hot at its edges
whirling in, his cubes dragged in over the ground, rings of bent light closing, collapsing into a flash;
his repulse, a pop and rings shoving out over the ground, his cubes flung out along it, nothing over the
heads; the Inferno's whirl, arms of the house fire turning in and flames dragged round at its rim, going
up as a fireball as it ends; the Chronomancer's rift, a gold clock over a violet whirlpool (his
projectile's, where the old blast was teal; its light too), its hands racing backwards, sand spiralling
in, his hourglass turning over above it and running again.

**Hiding nobody more**: every one of the sixteen hides as much of a player as it did or less over its life
(`--cover`: summed 48.0 → 33.2 points; the maw 4.4 → 0.1, the shield bash 5.0 → 1.4, the fire whirl 4.6 → 2.7, the
smite 3.0 → 2.4), the most at any moment lower for twelve of them (the raise dead, the judgment, the frenzy and the wail
are up 0.2-1.1 points at their peak, and down or level over their lives). What did it: the pops on the
ground, beams behind the middle drawn with the ground, what is flung up arcing over the heads, souls rising
over the heads before they stream in, the fire whirl's flames kept out at its rim, past whoever is in it,
until the last of the pull.

**Measured** against the old (its engines, and `Grabs` and `GLProjectileRenderers` as they were, compiled against
the new jar and put first on the classpath; they draw HEAD's gallery byte for byte). Counted with the counting harness
(each blast's two layers once a moment, eighty moments, two seeds): the sixteen together 16% fewer vertices and 14% fewer
indices at Low's density (1.0 pixel a unit), 19% and 17% at 1.6, 22% and 21% at 2.8, and every one of them fewer of both at
all three (the tightest the shield bash at Low, 60,702 vertices against 60,664). On the render bench (`--blasts=16
--blasts-of=` the sixteen, no projectiles, the Meadow, 4480x2404, alternated) the air layer shades 0.38-0.39 million
fragments a frame where it shaded 0.99-1.00 at High, and the ground layer 1.98-2.05 where it shaded 2.24-2.26, the frame
72.5-72.6 million against 73.4-73.5; at Medium 28.52 against 28.72 (air 0.10 against 0.25), at Low 19.21 against 19.31 (air
0.05 against 0.12, ground 0.26 against 0.28). A frame built in 3.45/3.13/3.27 ms against 3.15/3.56/3.47 at High,
level within a speed level of the bench (its runs fall on two: 3.13-3.27 against 3.15 on the faster, 3.45 against
3.47-3.56 on the slower; a first build that worked out a sine, a cosine and a `pow` a station of every whirlpool's arm in
both its passes was a few hundredths of a millisecond up: an arm's stations are turned on from one sine now, its width
from a table), 1.92/1.96 against 1.98/1.99 at Low, 2.79 against 2.97 at Medium; 2.4 KB allocated a frame either way. In the busy scene (`--blasts`,
150 projectiles, every family's blasts) the frame 85.70-85.76 million against 85.85-85.87, air 0.64 against 0.77-0.78,
3.37/3.35 ms against 3.40/3.44.

Rules learned making them:
- **A teardrop with its point down is a map pin**, even with eyes: a ghost is a sheet, round on top and
  scalloped at its hem.
- **A flame-shaped mass on top of a head is a hat** (the projectiles found it too): the Banshee's hair falls
  round her face, bigger than it, and her scream is arcs off its sides.
- **Two long tapered locks off a head are antlers**; **three small flames round a point a crown of
  spikes**; **a ring of many small fangs a watch's dial** (eight, broad, are teeth); **claw marks white
  along their edge are rashers of bacon on sand** (red to a deep red).
- **A vertical beam covers everything in its column above its foot**: draw the ones behind the middle with
  the ground, keep them narrow, and short-lived.
- **Thin strokes are cheap in vertices and dear in indices**: a three-point tapered line is six and twelve,
  a small oval's eight and eighteen; a pip a quad. Count at Low first.
- **Seeded spots decide cover**: put things where the old put them (its hashes) before comparing.

## The files

`GLBlastRenderers` is the facade: the styles (`S_*`) and their table (name, duration, light,
heaviness), who throws what (`byType`, `only`, `styleOf`, `trapStyle`), the footprint, and `draw`,
which sends each style to its engine. `BlastKit` is the blast being drawn (where, how big, how far
through its life, its seed and layer), its timing arithmetic and hashes; `Pieces` the building
blocks the older engines still share (a point on the ground, cracks, Sonic's notes, leaves, feathers
and flecks, tendrils, a burnt scar, motes, swirls, glints, a splat and a pool of lava, streaks, a
crown; the rest went when no engine called it any more); `Toon` the cartoon kit the
explosions, fire, electricity, sound and nanites are drawn with (*Bold and inked*, above: flashes,
fireball and smoke clouds, comic bursts, rings as ribbons, flames, sparks, chunks, bolts, cubes,
scorches); `Matter` the kit's matter the liquids, water, ice, earth, nature and stone are drawn with
(*Wet, frozen, stony and growing*, above: splats and their pops, drops, a crown, columns, cracks,
dust, crystals, shards, leaves and petals, bubbles, stars, a frost star, a bowl, a swoosh); `Arcana`
the kit's arcana the holy, the dark, the inward and luck are drawn with (*Light, the dark, the pull
and luck*, above: a beam, a pop lying flat, a sigil, a whirlpool's arm, a disc, a twinkle, a ghost, an
eye, a bone). Each engine is a file:
`Explosions`, `Fire`, `Liquids`, `Water`, `Electric`, `Earth`, `Ice`, `Nature`, `Dark`, `Inward`,
`Holy`, `Sonic`, `Nanites`, `Stone`, `Luck`. The frame's blasts are gathered and drawn by
`BlastPainter` (client/render/world).

**The volleys' replacements** (design/characters.md, *No volleys of more than three*) set off ten
blasts of their own, each its thrower's: the Pyromancer's Combust (a ring of fire racing out, its
haste's streaks), the Cloudrunner's Hailstorm (a storm cloud breaking, hail hammering down onto a
ring of frost), the Cleric's Divine Judgment (a crown of beams round a golden glyph), the Graviton's
Repulse (violet rings shoving out), the Jellyfish's Electric Burst (pink arcs), the Gambler's Lucky
Streak (cards and coins thrown up on a gold ring), the Berserker's Axe Spin (cuts whirling round),
the Bear's Maul (claw marks raked all round), Fenrir's Blood Frenzy (red slashes, blood drawn up to
him) and the Astronomer's Meteor (a crater, glowing cracks, rubble and stars). The Cryomancer's
Frost Nova took the frost the retired frost traps went off in, with a ring racing out added; the
smite's beam and the judgment's are one (`Arcana.beam`).

## Design decision

- **A blast is its thrower's** — picked by who threw it as well as what (see *Blasts*), drawn in a
  layer on the ground under the players and a layer over them, at the footprint it really hits.
  Every blast was one of two animations in the player's random colour, and a slam was both.
