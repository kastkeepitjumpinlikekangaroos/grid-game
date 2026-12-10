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

## The files

`GLBlastRenderers` is the facade: the styles (`S_*`) and their table (name, duration, light,
heaviness), who throws what (`byType`, `only`, `styleOf`, `trapStyle`), the footprint, and `draw`,
which sends each style to its engine. `BlastKit` is the blast being drawn (where, how big, how far
through its life, its seed and layer), its timing arithmetic and hashes; `Pieces` the building
blocks the engines share (flashes, rings, scorches, cracks, debris, smoke, flames, spikes,
tendrils, bolts, motes, splats, and the cards and coins of luck); `Toon` the cartoon kit the
explosions, fire, electricity, sound and nanites are drawn with (*Bold and inked*, above: flashes,
fireball and smoke clouds, comic bursts, rings as ribbons, flames, sparks, chunks, bolts, cubes,
scorches). Each engine is a file:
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
smite's beam is shared with the judgment (`Holy.lightBeam`), pixel for pixel as it was.

## Design decision

- **A blast is its thrower's** — picked by who threw it as well as what (see *Blasts*), drawn in a
  layer on the ground under the players and a layer over them, at the footprint it really hits.
  Every blast was one of two animations in the player's random colour, and a slam was both.
