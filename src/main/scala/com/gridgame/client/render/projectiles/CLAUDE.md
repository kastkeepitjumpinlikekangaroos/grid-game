# client/render/projectiles

How every projectile type is drawn. `GLProjectileRenderers` is the facade: the registry mapping each
type to a renderer, the lookup, the anchor for tethers, and the drawing of a projectile flying over
the terrain or sinking into what stopped it. The renderers themselves are in a file per family:

| File | Holds |
|---|---|
| `ProjectileKit` | what every renderer shares: the maths, `fadeLine`, glows, trails, ink |
| `Silhouettes` | the local-frame `Part` system for objects with a real-world shape |
| `Orbs` | `energyBolt` and its `ORB_*` styles: whatever is thrown as a ball of something — fire (the fireball, the Phoenix's bird, the Chef's flambé, the magma ball, Ember's coal, the meteor), a soul, the death coil and the death bolt, the Wizard's arcane bolt, a charm, the star bolt, goo, spores, mud, nanites, water, snow |
| `Blades`, `Shafts`, `Lobbed`, `Chains` | thrown weapons, each its thrower's (see *Blades, rockets and boulders*: the Berserker's bearded axe and the Barbarian's labrys, the Gladiator's bronze axe, the Skeleton King's jawbone axe and femur, the Samurai's katana, the Paladin's winged sword and the Crusader's longsword, the Chef's cleaver, the Dullahan's falchion, the Death Knight's and the Revenant's runeblade, the Jester's and the Gambler's cards, the Rogue's and the Assassin's throwing stars); point-first shafts, each its thrower's (see *Arrows, darts, the spear and rounds*: the Ranger's, the Centaur's and the item's arrows, the Valkyrie's winged spear and the Centaur's javelin, the Chameleon's dart, the Assassin's kunai, the Stymphalian Bird's bronze feather, the Serpent's spit, three thorns, four shards of ice and crystal, the void lance); lobbed objects, each its thrower's (see *Lobbed, slams and booms*: the Soldier's frag grenade, the Bombardier's comic bomb and its cluster, the Railgunner's EMP charge, the Pirate's cannonball, the Pilot's napalm bomb, the Plague Doctor's blight bottle, the Mudslinger's mud, the Kraken's ink, the Avalanche's ice boulder, the Gravedigger's spade, the Blacksmith's hammer, the Minotaur's horn); restraints, each its thrower's (see *Tethers, chains and beams*): the pulls on a rope or a chain (the Pirate's grappling hook, the Gladiator's lasso, the Puppeteer's strings, the Chef's meat hook) and what flies free (the Warden's manacle and padlock, the Inquisitor's cross on its chain and his irons, the Sentinel's lock of hexagons, the Puppeteer's wooden soldier and her marionette's cross) |
| `AoeRings` | the ground slams, each its thrower's, as a cartoon shockwave (see *Lobbed, slams and booms*): cracks, a burst, a bold inked ring, dust, and what each throws off |
| `Missiles`, `Bolts`, `Beams` | fists, each its thrower's (the Monk's wrapped fist in golden chi, the Shapeshifter's clawed paw; the rounds are `Arsenal`'s); magic bolts with a shape of their own, each its thrower's (see *Bolts and lightning*): the Voidwalker's tear of starry void, the Chronomancer's temporal rift, the Hacker's pixel arrow and virus, the Glitcher's split arrow and lag spike, holy light five ways (the Cleric's star, sun and winged orb, the Inquisitor's cross, the Paladin's lance), the retired gravity lock and acid bomb; beams, each its thrower's (see *Tethers, chains and beams*): the laser bolts (the Android's, his ion shot, the Photon's prism and rainbow, the Sentinel's, the Cyclops's searing beam), the Railgunner's slug and needle, the Cryomancer's frost comet and the Spaceman's freeze ray, Medusa's eye, the retired blood siphon |
| `Tethers`, `Grabs` | pulls tied to their thrower and reeled back in (see *Tethers, chains and beams*): the tentacles, the vines, the Treant's root, the Bear's and the Gorilla's arms, the Griffin's leash of feathers, the Death Knight's chain, the Chameleon's tongue, the Mummy's bandage, the Shark on its surge; the Grasping Dead's skeletal hands out of their graves (`graveHand`) |
| `Electricity` | lightning and thunder: the Stormcaller's bolt with a crackling burst for a head and his scowling storm cloud, Tesla's arc blue with a plasma globe, the Chronomancer's gold with a clock face |
| `Slashes` | cuts, and what every one of them is painted with (see *A cut is a blade of light*): the Samurai's Crescent Cut, the Reaper's Reap, the band, the smear and the swoosh, and the cheaper `swoosh` every tumbling blade, star and card turns in (the claw marks paint their own: *Kicks, claws, bites and stings*) |
| `Heavies`, `Undead`, `Bites` | the rocket and the boulders, each its thrower's (see *Blades, rockets and boulders*), the Tidecaller's geyser; the Vampire's bats, the Necromancer's dead raised, the wail, the Ghoul's head (Devour), the Reaper's scythe (see *Ghosts and the undead*); the short strikes, each its thrower's (see *Kicks, claws, bites and stings*): the birds' kicks (`birdFoot`), jaws snapping (the Vampire's on a bat's wings, and the mobs' bites, beaks and pincer: `jaws`), claw marks with their claws, the Scorpion's sting and his flung barb, the bee's sting, the horns, the Wolf's spirit, the Shark lunging |
| `Songs`, `Winds`, `Surges` | one character's own look for an attack (see *A projectile is drawn as its thrower's*): sound (see *Relics and songs*) — the Bard's quaver on its stave and his lullaby under a moon, the Musician's chord over its waveform and his snare drum with a hypnotic head (his charm), the Sphinx's Eye of Horus and its golden question mark (its charm), the Harpy's razor feather, the Banshee's screaming face; wind — the Windwalker's, the Cloudrunner's, the Raptor's (see *Wind and vortices*); what surges along the ground — the Tidecaller's, the Sandstorm's, the Inferno's, the Scorpion's, the Barbarian's (see *Water, sand, fire, acid and earth*) |
| `Spirits`, `Necromancy` | the ghosts' own (see *Ghosts and the undead: each its thrower's*): the Wraith's hood, the Phantom's ghost-blade and half-mask, the Poltergeist riding its crockery, the Banshee's tear, the Shade's grin and its chain; the undead's: the Revenant's helm, the Necromancer's skull, the Lich's hand, grave-ice and phylactery, the Shadowfiend's winged eye; and what the ghosts and the undead are drawn with (`Spirits.ghost`, `fire`, `soul`, `soundArc`, `inkTear`) |
| `Relics`, `Venoms` | things with a shape of their own (see *Relics and songs*): the Mummy's scarab and death mask, Anubis's ankh and jackal, the Yokai's fox of foxfire and ofuda, the Djinn's lamp and his twister of smoke, the Runesmith's runestones, the Alchemist's potion with its fuse and his acid flask; poison (see *Venom and the beasts*): the Plague Doctor's fly-blown glob and skull of miasma, the Serpent's cobra, the Hydra's three spits, head and swamp gas, the Chimera's venom in a coil of fire, Medusa's ouroboros turning to stone |
| `Arsenal`, `Elements`, `Vortices` | guns and machines: the Soldier's red-tipped tracer round, the Pirate's musket ball in powder smoke, the Pilot's twin brass rounds and biplane, the Cyborg's and Mech Pilot's banded steel slug, the Spaceman's ray-gun zap, the Mech Pilot's rocket fist, the Graviton's cubes; the Tidecaller's trident, the Sandstorm's sand blade, the Inferno's wheel of fire (*Water, sand, fire, acid and earth*); the vortex bomb three ways — the Graviton's black hole, the Inferno's fire tornado, the Shadowfiend's maw (*Wind and vortices*) |
| `Critters`, `Booms` | the beasts' own (see *Venom and the beasts*): the Jellyfish's jellyfish with its face, the Spider's web with the spider riding it and its web trap, the Mantis lunging, the Gorilla's ground pound; the sonic boom two ways — the Bard's lyre, the Musician's pick |
| `Glyphs` | what the characters' own looks are drawn with: a frame to author a shape in (turned, mirrored, squashed into the ground plane), inked outlines, trails in layers, flame tongues; and shapes read from tables made once, a teardrop (`teardropPts`) and a lump (`lumpPts`), for what is drawn by the hundred |

The renderer (client/render, `ProjectilePainter`) calls in with each projectile's hitbox in screen
space.

Every projectile type is registered in `GLProjectileRenderers.registry` (`Map[Byte, Renderer]`, flattened into `_rendererLUT` for O(1) lookup with no `Option` allocation). Projectiles use **standard alpha blending** for solid, visible shapes — the bloom post-processor provides natural glow on bright elements.

`Renderer` is a single-method trait, `apply(proj, sx, sy, sb, tick)`, not a
`(Projectile, Float, Float, ShapeBatch, Int) => Unit`: `scala.Function5` isn't specialized,
so calling one boxed both coordinates and the tick — three allocations per projectile per
frame. Factory lambdas (`(proj, sx, sy, sb, tick) => …` returned as a `Renderer`) convert to
it directly; a method in the registry goes through `asRenderer(drawX)`, not `(drawX _)`.

## A projectile is drawn as its thrower's

`GLProjectileRenderers.draw` picks a renderer by who threw the projectile as well as by its type:
`getRenderer(proj.ownerCharacterId, proj.projectileType)` is the thrower's own look for the type
where it has one (`only(character, type, renderer)`, a row of 256 characters for each type that has
any), and otherwise the type's, from the registry. The type's own look, for a thrower nobody knows,
is always one of its throwers' looks. The client says whose a projectile is when it first hears of
it: `NetProjectile` is built with `characterIdOf(owner)` into `Projectile.ownerCharacterId` (-1 when
the thrower isn't known yet; the server never sets it). **Only -1 means nobody knows**: an id past 127 is a
negative byte (the MMO's mobs from 128 on), and the lookups asked `>= 0` until a mob had a look of its own (the
Kitsune, 175, throws the fen's ghost light, `MOB_WISP`, in its tails' blue, and the Adbot, 178, the crystal flats'
shard, `MOB_SHARD`, as an advertisement's amber flash; the Arcanum's Familiar, 184, spits the ghost light as violet
witchfire and its Arcane Sentry, 186, bursts the Magma Brute's fist of fire, `MOB_FIRE_SMASH`, as arcane fire, violet
too; the Carnival's Fluff, 189, throws the Snow Monkey's snowball as a ball of spun sugar, pink: `getRenderer`, `glowOf`, and
the blasts' `styleOf` alike; `ProjectileLookTest` holds all five). It is the same shape as the blasts'
`styleOf` and the sounds' tables. `ProjectileLookTest` holds the table to the roster, and
`ProjectileThrowerTest` that a projectile the server tells us of knows whose it is.

Eleven types thrown by fifteen characters used to be one renderer, `wave(kind, …)`: a crescent,
the same lilac, grey or orange arc whether it was a Bard's song, a Musician's riff, a Sphinx's
riddle, a Windwalker's blade, a Hawk's gust or a Barbarian splitting the earth — cheap, and saying
nothing about who threw it. Three characters fire a SONIC_WAVE, four a GUST and two a WIND_BLADE,
so a look per type couldn't fix it. Each is now drawn as its thrower's: the Bard's quaver on a
ribbon of stave, the Musician's hot-pink beamed quavers over the waveform they leave hanging, the
Sphinx's Eye of Horus, the Harpy's volley of razor feathers, the Banshee's own keening face with
her hair streaming behind; the Windwalker's whirl of wind trailing her ribbon and her curls of
wind carrying leaves, the Cloudrunner's goggled cloudlet on its contrails and storm cloud of hail, the
Hawk's whirlwind with its feathers spiralling up it, the Raptor's eagle at the head of its gust (all of
them since redrawn: *Wind and vortices*); the Tidecaller's ridge
of water, the Sandstorm's rolling dust, the Inferno's living flame (a small one of itself), the
Scorpion's squirt of acid, the Barbarian's fissure with rock bursting up at its head, and the
Wolf's spirit lunging with its jaws open. A gust and the tidal wave still carry their bulk behind
the hitbox, where they strike (`ProjectileDef.hitCentreBehind`, design/combat.md).

When the volleys went (design/characters.md, *No volleys of more than three*), the attacks that
replaced them were drawn with the looks their throwers already had: the Windwalker's Gale is her
curls of wind, the Cloudrunner's Hailstorm its storm cloud, the Bard's Lullaby and the Sphinx's
Riddle their own sonic waves (the Lullaby a look of its own since: *Relics and songs*), the Shade's Shadow Bind its grin, the Yokai's Binding Talisman its
ofuda, the Chimera's Serpent Strike its fire and venom, the Puppeteer's Marionette its strings, the
Poltergeist's Fling its crockery, the Djinn's Whirlwind its lamp (a twister of his smoke since: *Relics and
songs*), the Hawk's Pin Down its kick. The
Raptor's eagle is the Gust's own look now, the one thrower it has left, and the Hawk's whirlwind of
feathers went with its Wind Wall. The Tidal Wave and the Sword Wave are each one wide projectile
where a fan or a ring of them was, and are drawn as wide as they strike: the wave across its
`hitRadius` less the half cell a body adds, the crescent's arc by `hitRadius / 1.8`.

The dev tools draw them the same way: the gallery's sheets end with every character's own look
(`TYPE@Character`, also for `--focus=`), the render bench throws each projectile as one of the
characters who throw its type in turn, and the render audit shoots every character's own look too.
Measured back to back (`render_bench --types=` the eleven, 150 of them at 4480x2404, High), the
new looks cost what the crescents did: frame building 5.21 → 5.16 ms, 90.6 → 89.5 million
fragments a frame, allocation unchanged.

The orbs and the rings went the same way. Fifty-one attacks of thirty-six characters were an orb
(the Lich's red one, the Djinn's and the Yokai's pink ones, purple for the Necromancer, the
Shadowfiend and Anubis alike), a ring on the ground in a colour (every vortex bomb and sonic boom, the
seismic slam, the miasma, the poison cloud, the Tidecaller's splash), someone else's blob (four venom
spitters' green blob, three curses' purple ball), or the same slug with a muzzle flash for every gun.
Each is now its thrower's own, out of what the character is: the Wraith's soul a little wraith of
itself, the Phantom's ghost-blade and half-mask, the Poltergeist's crockery (a teacup, a plate, a book, a fork, by
the projectile's id, so a volley is a cupboard emptied), the Lich's bony hand, grave-ice and
phylactery in its navy, gold and cyan, the Necromancer's skull from her staff in its green fire, the
Mummy's scarab and pharaoh's death mask, Anubis's ankh and jackal, the Yokai's foxfire and paper
talismans, the Djinn's lamp, the Runesmith's runestones each with a rune of its own, the Alchemist's
flasks, the Plague Doctor's fly-blown glob and a skull of fog, the Serpent's snake of venom, the
Hydra's braid of three spits, its head and its swamp gas, the Chimera's fire and venom twisted
together, Medusa's ouroboros, the Soldier's red tracer, the Pirate's musket ball in powder smoke, the
Pilot's twin tracers and the biplane of his strafing run, the Spaceman's ray-gun zap, the Mech Pilot's
rocket fist, the Graviton's cubes and black hole, the Inferno's wheel of fire with its face in the hub
and its fire tornado, the Shadowfiend's winged eye and toothed maw, the Tidecaller's trident, the
Sandstorm's sand blade, the Jellyfish's jellyfish, the Spider's web with the spider riding it, the
Mantis's strike, the Gorilla's ground pound with its knuckles printed behind it, the Bard's lyre and
the Musician's pick. A type only one character throws has its look in the registry; a shared one has
the others' in `only`, and its registry look is still one of its throwers'.

The pulls and the short strikes went the same way (see *Pulls are tied to whoever is pulling* and
*Kicks, claws, bites and stings*): eight characters drew someone else's — the Kraken the Spaceman's
green tentacle, the Gorilla the Bear's paw, the Thornweaver the Druid's vine, the Gladiator and the
Puppeteer the Pirate's grappling hook, the Hawk and the Griffin the Raptor's kick, the Bear the
Wolf's claws — and each has its own now. (The Gladiator's rope has since become a type of its own,
the `LASSO`, which holds its catch where the `ROPE` only pulls: his lasso is that type's look in
the registry.)

**A look carries its own colour.** A projectile's light and the embers it sheds were its thrower's
player colour, which is random, and a second light by its element: on a dark map the Necromancer's
green skull could light the ground pink, and Anubis's gold ankh purple. A look says its colour where
it is registered (`glow(type, rgb)`, or `only`'s last argument), `GLProjectileRenderers.glowOf(who,
type)` follows `getRenderer`, and `ProjectilePainter` and `ParticleSpawner` light it and trail its
embers in that colour, both lights; a look with none (-1, every older one) keeps the thrower's.
`ProjectileLookTest` holds each of the fifty-one to a look and a colour of its own, and every
character who shares a type with one of them to a different look; and since the sprite quality pass the
Musician's and the Sphinx's charms too (fifty-three), which were the Enchantress's heart.

Measured back to back against the build before (`render_bench --types=` the 34 types, 150 of them
on the Meadow at `--at=60,16`, 4480x2404, High, five interleaved pairs), the new looks are cheaper:
frame building 6.6 → 5.3 ms, GPU 21.6 → 18.7 ms, 126.7 → 105.2 million fragments a frame (the depth
pass they are drawn in, 63.5 → 43.4), and allocation unchanged (3.4 and 3.3 KB a frame over 3,600
frames). Over every type, after a 1,800-frame warm-up: 9.86 → 9.46 ms and 107.4 → 106.0 million
fragments, 2.5 KB a frame both. With the bench's default 300-frame warm-up, a run of every type
shows one-off slow frames instead: a character's own look first drawn mid-run loads its family's
object and runs interpreted until the JIT has compiled it. The render audit has none of the new
looks among its 24 weakest reads, but only after the pale ones were given a deeper body or heavier
ink: the Banshee's tear read 17.8 on snow (now 85), the Poltergeist's crockery 24 (now 48), the
tracers 19 on planks (now 22-27).

## Silhouettes: how a projectile says whose ability it is

Anything with a recognisable real-world shape — an axe, a katana, a femur, a playing
card, a shovel, a grenade, a spear, an arrow — is authored **once in a local frame**
(+x along the object, +y across it, both roughly within [-1.3, 1.3]) as an array of
convex `Part`s, then stamped through one of two transforms:

| Transform | Used by | What it does |
|---|---|---|
| `blitPartDir`, `dirPoint`, `drawPartsDirUnion` | objects flying point-first (`flyingShaft`, `fistProj`, the rail slug) | pure screen rotation onto the travel vector, narrowing only the cross-axis by `FLAT_Y` |

Since the sprite quality pass (2026-12-09) `drawPartsDirUnion` inks every part by a copy of it fattened by half
the outline's width and filled behind (`Shafts.fillFat`: n vertices where a stroke round it was 2n), all the ink
before any body, so a shape in spans is inked as one; the rail slug, its one user, is the same to the eye and
cheaper. The tumbling stamp (`drawParts`, `blitPart`) went with the old lobbed weapons, which are authored in
`Glyphs`' frame now (*Lobbed, slams and booms*); `Blades` and `Lobbed` turn their pieces themselves, and the
families that fly a shaft point-first author `Part`s here (`Shafts.Look`, `Missiles`, `Tethers`, `Beams`).

The direction-aligned transform deliberately does **not** apply `ISO_Y`: the travel
vector handed to a renderer is already in screen space, and squashing it again shortens a
spear thrown "north" to two thirds of one thrown "east".

`Part`s must be convex — `ShapeBatch.fillPolygon` fan-triangulates from vertex 0 — so a
curved blade is split into two convex spans rather than described in one loop. Each part
carries a material colour plus a `tint` weight toward the projectile's registered colour,
so steel stays steel while the energy parts take the character's palette. The tumbling weapons
in `Blades` have pieces of their own (`Pc`: a tone each, lit by how they have turned, and bevels as
bands) and are inked by fattened copies filled behind them: *Blades, rockets and boulders*.

This exists because the previous `spinner` built its outline from a polar radius per
vertex, which can only ever describe a star: an axe, a katana, a femur and a playing card
all came out as the same spinning lens. A local-frame silhouette can carry a haft at one
end and a head at the other, so it still reads as an axe at every spin angle.

## Heads sit on the hitbox

`(sx, sy)` is where the projectile's hitbox is. Draw the thing that hits **there**, and let
anything elongated — a trail, a tether, a wake, the bolt a lightning strike just drew —
trail *behind* it through `fadeLine`, which narrows and fades to nothing instead of ending
in a hard edge.

Never draw a body out *ahead* of `(sx, sy)`. Seven renderers used to (via a `beamTip`
helper, since removed): beams, the charge shot, the tentacle, the tethers, lightning, the
rocket and the shark jaw each ran a line `worldLen` world units forward and capped it with
a disc. The talon and the blood fang were the same bug in another shape — claws and fangs
running 24-36px forward from a knuckle or gum at the hitbox, so the points that read as the
projectile arrived a third of a tile before the bite did. They now close *on* the hitbox:
the foot/jaw sits a claw's length behind and the points land at `(sx, sy)`. That produced
two problems:
- **It looked wrong.** A stroked line with a ball on the end is the silhouette of a snake,
  not of an ability, and the whip and vine styles wiggled along their length so they
  literally slithered.
- **It lied about the hitbox.** The disc that read as the projectile's head arrived 100–150px
  before the damage did.

## Terrain: stopped by it, or flying over it

**Collision cells match the drawn tiles.** The renderer draws tile `(c, r)` centred on world
`(c, r)`, so it covers `[c − 0.5, c + 0.5)`; `Projectile.getCellX/Y` is the cell round it to
match, and exactly on the line between two cells the one the shot is flying into
(`Projectile.cellEntered`, by its heading: design/combat.md, *Where a hit lands*), which the
client's own walk to a wall's face asks the same way (`TerrainImpact.cellToward`). It used to
truncate (`x.toInt`), which put every wall half a tile down-screen of its
sprite: shots heading toward the camera sank halfway into wall blocks (and, bucketed into the
wall's own draw slot, were drawn *over* the block face) before vanishing, shots heading away
stopped short, and projectiles flew half a tile off the bottom edges of the map.
`Projectile.ricochet` snaps to the faces at `c ± 0.5` for the same reason.
`ProjectileTerrainTest` pins all of this.

**A stopped projectile sinks into what it hit.** The server still removes a projectile on the
first half-cell sub-step that lands in a blocking cell, so the DESPAWN position can be up to
half a cell *inside* the wall. On DESPAWN the client runs `TerrainImpact.resolve`, which walks
back along the heading to the wall face, stops the projectile there, and keeps it in
`GameClient.fadingProjectiles` for `TerrainImpact.FADE_MS` (260 ms). `EntityCollector` puts it
in the depth pass, so walls in front still cover it, and it is dropped once expired.
`GLProjectileRenderers.drawAbsorbed` draws it shrinking toward the impact point while it fades,
with a contact flash, a ring across the face and chips kicked back in the colour of the tile it
struck (`Tile.color`: grey off stone, green off a tree, dust at the map edge). Explosives still
explode, now centred on the face. A despawn at the end of range in open ground fades the same
way, without the puff.

The fade and shrink come from `ShapeBatch.setAlphaMultiplier` / `setScaleAbout`, applied in
`vertex`, so any renderer can be faded or shrunk without knowing it. `begin` resets them.

**Wall-passers fly.** Types with `passesThroughWalls` are drawn `flyLift` above their ground
point (20 px with a slow bob). Their bodies go in `drawFlyingProjectiles`, after the depth pass,
so no wall block can slice through them. Their shadow goes down *in* the depth pass, on the
surface below: `surfaceLift` raises it onto the top face of an elevated tile, so the shadow
climbs over the wall the projectile clears. Their particle trails spawn at the same height.

## Orbs: each a ball of what it is

`energyBolt` draws what is thrown as a ball of something: twenty-five types and the Kitsune's own,
about twenty characters' attacks and six of the mobs'. Until the sprite quality pass (2026-12-09) every
style was one anatomy — a comet tail of light, a soft glow, a lit sphere (`orbBody`) and specks shed off
its back — told apart by what stood outside the sphere, and at the size a player sees them that was not
enough: eleven fire attacks of seven characters (the Wizard's and the Pyromancer's fireballs, their flame
bolts, the Magma Knight's and Cerberus's magma, Ember's embers, the Phoenix's two, the Chimera's lion,
the Chef's flambé, two mobs') were one orange disc with eighteen spikes stood round its back, an egg yolk
in a ruff; the Wraith's haunt a ball with a face; the Wizard's and the Warlock's bolts two planets in
rings; the star bolt and the meteor one star in a tyre; the mobs' splash and snowball a pale dot. Each
style is now drawn as what it is, the way the newer looks are (inked round its whole silhouette, flat
tones lit from the upper left with a hard shine, and moving as it does):

- **Fire is a flame** (`flame`): one teardrop (`Glyphs.teardropPts`) with its round head on the hitbox
  and its tail streaming back and a little up, wavering; inked round, then three tones each inside the
  last on the one spine and a white-hot heart toward its front; licks of flame peeling back off its
  sides, each tucked under the body's ink, flickering longer and shorter; embers rising off it. The
  fireball is that in the type's own orange. The **Chef's flambé** burns orange with a blue heart, as
  brandy does, sugar glinting round it. The **Magma Knight's and Cerberus's magma ball** is a lump of dark
  rock rolling in a wreath of that fire, glowing red at its rim and through three cracks that turn with
  it, dripping lava, trailing smoke. **Ember's embers** are a live coal tumbling, yellow-hot at its heart,
  a small flame licking up off it and sparks fanned out behind. The **Astronomer's meteor** is a cratered
  pale-violet stone in a sheath of gold fire with stars twinkling in its wake. The **Phoenix's two** are
  a bird of flame from above (`BIRD_HALF`: an authored outline, turned on screen to fly along the
  heading, wings beating, inked as one and filled in two tones toward its middle), its head the flame
  with a glowing eye, plumes of fire off its tail.
- **A soul is a little ghost** (the Wraith's haunt, the fen's ghost light, the Kitsune's foxfire in its
  blue): a teardrop body, its tail fluttering, its far side shaded, hollow eyes looking where it flies
  and its mouth open in a wail, wisps shed off its tail.
- **The Warlock's death coil** is a dark orb, black at its heart and lit green at its rim, a swirl of its
  fire turning on its face, two strands of green fire twisted round each other behind it (the half turns
  nearer us over the orb, the far ones under). **His death bolt** is an eclipse: dark at its heart, lit
  violet at its rim and a crescent of light on its edge, inside its orbit (`orbitHalf`), trailing smoke.
- **The Wizard's arcane bolt** is a violet orb with a star twinkling in its heart, sitting in a magic
  circle that turns in the ground plane (inked rings, runes round it, a triangle inscribed), sparkles left
  glittering behind it. **A charm** is a glossy heart beating lub-dub, little hearts floating off it.
  **The star bolt** is a plump five-pointed star struck in ten facets, each a flat tone by how it faces
  the light, so it glints as it turns, little stars left in its gold tail.
- **Stuff is a lump of itself** (`Glyphs.lumpPts`, `gooPts`): the Alchemist's plague bolt a glob of
  bubbling poison drawn out behind, drips hanging off its foot and stretching; the Mudslinger's mud a
  wet glob with duckweed on it, flinging drops; a puffball's spores a puff of four lobes inked as one; the
  Nanoswarm's bolt a hexagonal chip with a lens, nanites as inked cubes on orbits round it, threads of
  light to the near ones; the mobs' splash a drop of water and their snowball packed snow, rolling.

`cometTail` and `shedMotes`, which other families draw with, are as they were; `Glyphs` gained helpers
and changed none, and every other family's look in the gallery is the same bytes as before.

**Measured** back to back (the old `Orbs`, `Glyphs` and `GLProjectileRenderers` compiled against the new
jar and put ahead of it on the classpath; `render_bench --types=` the twenty-five types, 150 in flight on
the Meadow at `--at=60,16`, 4480x2404, alternated pairs after a 900-frame warm-up): at High (three pairs)
139.0 → 114.9 million fragments a frame (the depth pass 83.1 → 62.6, the wall-passers 9.6 → 5.8), frame
building 4.43/4.62/4.57 → 3.98/3.94/3.95 ms of CPU, the GPU's frame 16.0/16.2/16.3 → 15.6/15.7/15.8 ms;
at Low (two pairs) 27.4 → 24.5 million fragments, 2.90/3.09 → 2.90/2.81 ms; 3.2 KB a frame allocated
either way; and, counted (a counting `DrawStream` first on the classpath for both builds), 9.6% fewer
vertices and 9.4% fewer indices a frame, and no type more than it was. The projectile gallery's
`--bench` (its first page, three of these among sixteen): 0.184/0.189 → 0.169/0.179 ms. What keeps it
there:
- **Shapes from tables**: a flame's outline is read from `Glyphs.teardropPts`' tables, not worked out
  with `flamePts`' two `pow`s a point, and a lump's corners from `lumpPts`' unit circles.
- **Ink filled behind, not stroked round**: a teardrop's ink is a copy of it fattened by half the ink's
  width filled behind it (`inkTeardrop`), a ball's its outline pushed out from its middle and fanned
  (`inkFan`); a stroke round an outline is twice the vertices and indices of either.
- **A ball is one `fillFanShaded`** inside its ink (`ball`), where the old orb was an ink oval, a body
  oval and two soft ones; a soft glow fading to nothing is nine segments (its facets don't show).
- `fillFanShaded` is nine indices a point: give a small lump few corners (a snowball's chunk is a
  plain fan).

What was tried and thrown out, each for a reason worth keeping:
- **Flames for a bird's wings are a squid**, then a fish (their tips swept back, beside the body), then a
  beetle (a crescent across its back, its middle under the body and only its thin horns showing). Only a
  bird's outline, authored, is a bird. And laid in the ground plane (squashed up the screen) its wings
  were fins whenever it flew across the screen: it is drawn on screen, the same bird at every heading.
- **Gold eyes on a phoenix's plumes are a squid's suckers.**
- **Arms on a ghost are ears**, out at its sides, then a seal's flippers, hung under its face: at this
  size a ghost is its head, its tail and its face.
- **A coil drawn as one stroke round a helix seen at a slant folds** at every tight turn
  (`GRIDGAME_POLYCHECK=1` named it): two strands, each half turn a stroke of its own ending where it turns
  back, never fold.
- **A lump of twelve corners pulled in and out by an eighth is a rock**, not mud or goo: a glob is sixteen
  corners at a twentieth, drawn out behind.

## Bolts and lightning: each its thrower's

`Bolts` and `Electricity` draw seventeen types thrown by nine characters (and three retired types). Until the
sprite quality pass (2026-12-09) the holy light of three characters' five attacks was one star under a halo; the
Hacker's data bolt, his virus and the Glitcher's lag spike were two pixel shapes (a five-pixel arrowhead that read
as a plus, and a red snowflake); the Voidwalker's void bolt and the Chronomancer's rift were dark discs in rings and
rubble, records lying on the ground beside the Graviton's black hole; and the lightning of all three who throw it a
thin pale zigzag. Each is now its thrower's own, inked round its whole silhouette, flat tones lit from the upper
left with a hard shine:

- **Lightning** is a cartoon bolt, thick and inked, its head whose it is (see *Electricity is fixed to the
  ground*): the Stormcaller's yellow burst, Tesla's plasma globe (`only` rows for his lightning and chain
  lightning), the Chronomancer's clock face (an `only` row). **Thunder Strike** is the Stormcaller's scowling storm
  cloud, raining, its bolt striking a burst onto the ground.
- **The Voidwalker's void bolt** is a tear of the void he is made of: black-violet, its rim a crescent of his eyes'
  magenta along its front (the void set back in the rim), inked outside that so it reads on the dark floors and on
  sand alike, stars drifting back through it and left behind it.
- **The Chronomancer's Temporal Rift** (`GRAVITY_WELL`) is a clock face lying on the ground over a whirlpool of
  time: an inked gold rim marked with the hours, its hands racing backwards, sand from his hourglass spiralling into
  its dark heart, arms of violet light turning in toward it. It stands where it is drawn (`_plain`). The retired
  gravity lock keeps a dark ball with rubble orbiting it, inked.
- **The Hacker's data bolt** (`dataBolt(DATA_HACKER)`) is a chunky pixel arrow, its head a triangle of pixels on a
  shaft, laid as a quad a row of pixels (`ARROW_RUNS`) so its edge is a staircase and its ink one silhouette, its
  spine lit, a stream of bits blinking behind it. **The Glitcher's** (`DATA_GLITCH`, an `only` row) is the same
  arrow coming apart, a magenta and a cyan copy pulling away either side of a pale one, a row torn sideways, dead
  pixels. **The Hacker's virus** is a germ: round, wobbling, dark knobbed spikes turning, glossy red, scowling whichever way
  it flies, shedding corrupted pixels. **The Glitcher's lag spike** is the wheel a stuck screen spins, eight pixels
  round a torn one, the lit one going round and the rest fading after it, hanging for nine ticks in every
  twenty-four and jumping on, a cyan ghost split off it.
- **Holy light** (`holyBolt(kind)`), every one gold inked in a deep gold with a tail of its light: the Cleric's holy
  bolt (`HOLY_STAR`) an eight-pointed star under a halo, plump, faceted so it glints as it rocks; his smite
  (`HOLY_SUN`) a sun in twelve rays turning; his divine judgment (`HOLY_WINGS`) an orb of light on two angel's wings
  beating (three feathers a wing, fanned from its root), haloed; the Inquisitor's (`HOLY_CROSS`) a gold cross,
  upright and rocking, a ruby where its arms cross, rays between them; the Paladin's judgment (`HOLY_LANCE`) a lance
  of light, its point on the hitbox, little white wings swept back off its guard like his helm's.

Each type's look and its light are registered together (`glow` rows: yellow, arc blue, gold, magenta, green), so
the ground and the embers are lit in the look's colour, not the thrower's random one.

**Measured** back to back (the old `Bolts`, `Electricity` and `GLProjectileRenderers` compiled against the new jar
and put ahead of it on the classpath; `render_bench --types=` the seventeen, 150 in flight on the Meadow at
`--at=60,16 --effects`, 4480x2404, alternated pairs after a 900-frame warm-up): at High (three pairs) 95.1 → 89.8
million fragments a frame (the depth pass 40.8 → 37.2, the wall-passers 3.1 → 1.9), frame building 3.53/3.82/3.93 →
3.49/3.65/3.71 ms of CPU, the GPU's frame 14.3-14.9 either way; at Low (two pairs) 21.8 → 21.3 million fragments,
3.01/3.08 → 2.81/2.78 ms; 3.3 KB a frame allocated either way. Counted (a counting `DrawStream` first on the
classpath for both builds) the seventeen together write 31% fewer vertices and 32% fewer indices; one at a time,
every type writes fewer vertices than it did and all but the virus fewer indices (it was nine squares; it is a
germ with a face, 15% more indices of its own). The void bolt, the rift, the gravity lock and the acid bomb were
the dearest of them (rings of strokes, a dozen inked particles each) and are a fifth to a quarter of what they were.
What keeps it there:
- **Shapes from tables and fans**: a disc is the unit circle's table (`Glyphs.unitC`) fanned, a ball's ink its
  outline pushed out and fanned behind it (`inkOut`), its body one `fillFanShaded`; a cloud is a table of radii
  made once; a feather is seven points.
- **No glow strokes along a channel**: a stroke three times a bolt's width is most of its fill and folds at the
  corners. The bloom lights a bolt.
- **`sparkArc`'s four points fold at a head's size** (`[FOLDED]`); a three-point `zap` (one kink) doesn't. A spark of
  four points as short as a head's folds too: bend it once.
- A Scala tuple of four floats out of a `match` allocates a frame: assign each with an `if`.

Tried and thrown out:
- **Light a void's front with a dot and it is an eye**: the rim set off as a crescent along its front says where it
  tears through.
- **A light tail tapering behind a lance is a second blade** (a double-ended spear): light streaming off it is a
  soft `fadeLine`.
- **Brows that rise toward the middle are worried, not angry**: the inner end low.
- **A loading wheel whose pixels touch, round a big middle, is a blob**: small pixels, gaps between them.

## Pulls are tied to whoever is pulling (tethers)

A grab that flies free reads as a glove somebody threw — the Bear's and Gorilla's was a brown
mitten on an empty box-shaped cuff, and seven characters shared a knot with three sausage fingers.
Every pull is drawn tied back to its thrower, out of what the thrower is: the Spaceman's green
tentacle and the Kraken's own, navy and spotted white (suckers down the underside toward the camera,
a tip curling round what it caught); the Druid's thorned vine, the
Thornweaver's in flower and the Treant's gnarled root; the Bear's furred arm reaching out with its paw open and claws out, and the
Gorilla's black one with its hand open; the Griffin's leash of golden feathers to an eagle's foot
(its kick's, `Bites.birdFoot`); a spectral chain to the Death Knight's sickle hook; the Pirate's
grappling hook on a rope, the Gladiator's lasso, the Puppeteer's three strings ending in finger
rings and the Chef's butcher's hook on a steel chain (`Chains`); the Chameleon's tongue with its
sticky pad; the Mummy's bandage, twisting to show its stained face and its back by turns, cracking as
it lashes out and wrapped round what it caught; and the Shark itself lunging out of a surge of water that runs back to it.
`ProjectilePainter.anchorToThrower` says where the thrower stands (`setAnchor`, looked up only for
`wantsAnchor` types: our camera position, or anyone else's smoothed one), and without one (they
died, or a dev tool has no players) the tether runs back to `Projectile.originX/Y`. `layTether`
lays it out — bowed, swaying slowly, a wave or two rippling out along it, cut off at the
projectile's range so a thrower who has blinked away doesn't drag it across the screen, and tied on
behind a head that is longer than its hitbox (a wrist behind a paw, a thigh behind a foot, the
Shark's tail) — `shapeTether` gives it a width per point, fading into the thrower's hand over a
fixed length, and `strokeTether` strokes it in layers with `strokePolylineVar`. The head is still at
the hitbox; the tether only trails it. The Grasping Dead isn't a pull and isn't tethered: skeletal
hands claw up out of graves along its path, on points fixed to the ground, the one at the head
reaching and the ones behind sinking back. Neither is the Graviton's gravity ball, nor the Reaper's
swing, which pull but which nothing holds.

**A pull is reeled back in.** What a pull did at its end used to be a shot's. From 85% of its reach
it took the shot's burn-out (`dynAlpha` to 0.3, `dynScale` to 1.3), so at full stretch a tentacle
was a swollen ghost of itself. Stopped, it shrank toward where it stopped and faded with everything
else stopped (`drawAbsorbed`), so its rope came loose from the thrower's hand and slid off after it.
And a hit dropped it at once while the catch jumped to the thrower with a teleport's flash. Now a
tether is as solid at full stretch as anywhere, and when it stops the client keeps it
(`FadingProjectile`) and `ProjectilePainter.drawReeled` reels it in along its tether: one that
missed — at the end of its reach, on a wall (which still throws off its puff) or a barrier — comes
straight back into the thrower's hands, picking up speed (`RETRACT_MS`, 240 ms); one that caught
someone (`FadingProjectile.caught`, from its HIT) holds on to them with its grip shut (`setHead`'s
`holding`) while the server's pull — a knockback now (design/combat.md) — slides them in
(`KnockbackSlide`, under 300 ms), sorted just in front of them so it is drawn over them, and is then
reeled in from wherever they are (`HOLD_MS`, 340 ms). `GameClientCombatTest` and `ProjectileLookTest`
pin which are kept and which are tied; the in-game look was judged through the real renderer, the
thrower, the catch and a bystander on the Meadow, in six headings, in flight, missing and reeling.

**Slack in flight, taut on a catch.** `layTether` bows, sags and ripples a tether while it flies out and
comes back empty, and lays it straight once it has hold of someone (`_holding`), a twang of a couple of
units running across it: the pull is what draws it tight. A short one (under five of its spacings) is
laid straight whatever it is doing: a bow across three or four points as wide as a tentacle folds it
(`[FOLDED]`, at the launch). Each limb is its ink (a wider stroke under it) and one band lit across
(`shadeTether`, `ShapeBatch.strokePolylineVarShaded`: its edge toward the light lit, its far edge in
shade), where a body, a stripe of light and one of shade were three strokes its whole length; `_lit`
says which side of the laid tether faces the light. See *Tethers, chains and beams*.

## Kicks, claws, bites and stings

The short strikes were balls with sticks on. Every bird's kick (the Raptor's, the Hawk's, the
Griffin's) was a brown ball with three white sticks springing off it, red at their ends: a
matchstick, not a foot. Every claw (the Wolf's, the Bear's and its Maul, Fenrir's two, the Ghoul's,
the Shark's, the Mantis's) was four straight red bars side by side, uniformly thick: a bundle of
dynamite. The Vampire's bite was a red ball with two fangs on it, a drawing pin, and the Scorpion's
sting a stick with a green arrowhead run out ahead of its hitbox. They became a foot, claw marks, jaws and a tail
(2026-11); and in the sprite quality pass (2026-12-09), where the kick was still a thin foot in a glow, every claw mark
a lens trailing a smear in a glow, the Vampire's bite a red lens of lips, the Scorpion's sting a smooth striped tube
(a shrimp) and his paralytic sting the same tail flying free, the bee's sting his tail in yellow, every mob's bite,
beak and pincer claw marks (the great jaws an X of white slashes), the horn a horn among three ghosts of itself in a
haze, and the grasping dead a white stick with a glove on it, each was redrawn its thrower's, bolder and cheaper. Every
one is inked round its whole silhouette, its ink filled behind it (`fillFat`, a fan pushed out, a band fattened), in
flat tones lit from the upper left, with nothing soft under it; and **a strike bursts a cartoon star where it lands**
(`Bites.burst`: an inked star of uneven points, its colour going white at its heart), over the first half of its reach
or as it snaps shut, since a short strike mostly lands early (a melee swing's circle is wide and hangs back toward its
thrower: design/characters.md, *A melee swing strikes wide*). Now:
- `talonKick` — a bird of prey's foot side on (`birdFoot`): four leaf-shaped feathers fanned back off the knee (the
  upper half of each lit, a quill down it; the Hawk's barred pale across, `barred`), the scaled yellow leg with a lit
  stripe, three toes forward and the hind toe back, each hooked into a long slate talon with a glint down its back, all
  meeting on the hitbox; struck out wide as it leaves and clenching shut over the end of its reach, the star bursting
  round its talons, streaks of air and a feather or two shaken loose behind it. The Raptor's in brown, the Hawk's slate
  barred cream (his kick and his Pin Down), the Griffin's gold, each lit in its own colour. The Griffin's grab
  (`Tethers`) ties its leash to the same foot.
- `jaws(JAW_*)` — jaws snapping side on, on the hitbox, turned along the heading (mirrored flying left so the top stays
  up): the upper and the lower on one hinge, swung open as they leave and snapping shut over the end of the bite, each
  inked, glossy toward the light and deep at its rim, its gum along its edge and its teeth into the mouth (their roots
  under the jaw), the gullet between them going to black down the throat (`fillFanShaded` from the throat), a tongue
  on the lower; snap lines flying off the tips as they shut. **The Vampire's** (`JAW_VAMP`) wine-black with crimson
  gums, small teeth and two long fangs, blood dripping off them and flicked behind, flying on a bat's wings (`batWing`:
  a scalloped wing fanned from a point inside it, the near one over the jaws, the far one in shade behind, beating).
  The mobs': **a rat's nip** grey, two big yellow incisors, whiskers; **a jackal's, a badger's, a bat's bite** tan, a
  fang top and bottom; **the great jaws** (the turtle's, the seal's, the hippo's, the caiman's, the dustworm's) olive and
  big, rows of teeth, dust kicked up; **the monitor's venom bite** dark green with yellow spots, a forked tongue
  flicking out, venom dripping off its fang; **the salamander's and the ash hound's scorch** dark red-brown with orange
  spots, its teeth and throat glowing, its head on fire (three tongues of the house fire licking up off it, inked,
  embers); **a beak's peck** (the goose's, the penguin's, the vulture's, the crow's) an orange hooked beak, no teeth;
  **the reef crab's pinch** a red claw, its glossy palm behind the hinge, its finger snapping on its thumb, small teeth
  along both, spray.
- `clawRake` — `n` slashes pointed at both ends and widest toward their head, slanting across the way they fly side by
  side (`///`), swept out one after another as the swipe begins, each a band inked by itself fattened and drawn out past
  both ends (`clawBand`, three ribbons: ink, its colour deepening to its back, white-hot along its leading edge), **the
  claw that cuts it hooked at its head** (slate, a glint down its back); or two sets crossed in an X (the Mantis's
  scythes, with no claws on them); a streak of the swipe behind each, the star as it begins. Each in its own colour
  with what it tears off streaming back: the Wolf's ice-blue with frost glinting (`RAKE_FROST`), the Bear's amber with
  tufts of fur, Fenrir's red with blood, the Ghoul's ragged green with ichor, the Shark's blue with spray; the mobs'
  claws (the panther's, the skeleton's, the werewolf's) steel, the shambler's and the toad's maul ragged and slimy.
- `scorpionSting` — the Scorpion's tail side on, arched over: five armoured segments, capsules along the tail growing
  toward its root, each inked over the one behind it and lit on its top, the venom bulb lit and shining, and a big
  hooked stinger onto the hitbox, green toward its point as his is, venom dripping off it; arcs of its swing outside the
  arch. **His Paralytic Sting** (`drawFlungBarb`, sixteen cells) is the barb alone, flicked point first: the glossy bulb
  with a band of its yellow venom glowing round it, the big hooked stinger on the hitbox, sparks jumping off it all
  round, drops of venom flung behind. **The bee's** (`drawBeeSting`) is its rear jabbing in: a glossy striped abdomen
  pointing down onto a black stinger, a fuzzy thorax, its wings a blur beating over it.
- `goreHorn(HORN_*)` — a horn goring point first, its point on the hitbox and bowing up the screen whichever way it
  flies: one curved band from a round root to its point, inked round, lit along its top and shaded under, darkening
  toward its point, three growth rings round its root and a glint at its point; arcs of the toss over it, dust kicked
  up behind, the star ahead of its point. The Minotaur's (`HORN_MINOTAUR`) ivory with his gold band round its root; the
  mobs' gore (the boar's, the stag's, the ram's, the satyr's: `HORN_BEAST`) dark horn, smaller.
- The Wolf's spirit (`drawSpiritWolf`) — a steel-blue wolf's head in profile, inked as one, its skull glossy, four
  tufts of mane swept back in its own blues streaming into wisps of spirit, a pink inner ear, its jaws opening as it
  leaps (dark inside, fangs top and bottom) and snapping shut with a star at the end, its gold eye glaring under a brow.
- The Shark (`sharkHead`, on its surge in `Tethers`) — its fins, body, jaw and snout each inked by a fattened copy behind,
  its snout glossy, its teeth white and big over a red mouth going dark down its throat, its eye glaring under a brow.
- The Grasping Dead (`Grabs.drawGraspingDead`, `graveHand`) — each grave a lumpy
  mound of fresh earth, inked, lit on its top, its dark hole with green grave-light in it; out of the one at the head
  a skeletal forearm in a ragged sleeve and a hand a size up from it, its palm and its fingers bones inked under them,
  knuckles at every joint, the fingers spread and curling in as it grasps, green wisps rising round it; behind it the
  ones it has passed, only their fingertips still out of the ground, each finger two bones (bent back over in one
  stroke, a finger folds at its knuckle: `[FOLDED]`).

**Measured** back to back (the old `Bites`, `Grabs` and `GLProjectileRenderers` compiled against the new jar and put
ahead of it on the classpath; `render_bench --types=` the twenty-six types, 150 in flight on the Meadow at `--at=60,16
--effects`, 4480x2404, alternated pairs after a 900-frame warm-up): at High (three pairs) 89.4 → 78.7 million fragments a
frame (the depth pass 44.4 → 33.7), frame building 3.48/3.50/3.52 → 3.42/3.38/3.43 ms of CPU, the GPU's frame
13.61-13.64 → 13.46-13.65 ms; at Low (two pairs) 21.3 → 20.0 million fragments, 2.85/2.87 → 2.74/2.84 ms; 4.5 KB a frame
allocated either way. Counted (a counting `DrawStream`, 150 of one look, `--types=TYPE@Character`), every look writes
fewer vertices and fewer indices than it did: all twenty-nine together 30% fewer vertices and 34% fewer indices (a kick
497 → 356 vertices an instance, the Wolf's claws 563 → 302, the great jaws 622 → 370, the Vampire's bite 437 → 395, the
horn 424 → 300, the Scorpion's sting 321 → 319 and its indices 786 → 755, the tightest; the grasping dead 831 → 800). By
group (150 in flight, the depth pass, 25.1 million fragments with nothing in flight): the kicks 19.7 → 7.1 million of
their own, the jaws 28.0 → 5.9, the stings 16.0 → 3.0, the horns 30.0 → 8.1, the claws 29.5 → 11.0, the Wolf's spirit 15.4
→ 6.9, the grasping dead 15.3 → 12.8. What keeps it there:
- **No soft glow under any of them**, the claws' smear gone with it: they were most of what each shaded.
- **A claw paints itself in three ribbons** (`clawBand`): its ink a band fattened behind it, where `Slashes.paint` drew a
  smear, a stroked outline, a body, a hot band and an edge line (and its outline folded on a short claw).
- **Ink filled behind** (`fillFat` for every convex part, a fan pushed out for a wing), a stroke round a part is twice the
  vertices.
- **Few corners where a part is small**: the sting's segments nine, their light six; a mound ten.
- **What turns is worked out once a draw**: a jaw's swing is one cosine and sine for the frame, not one for each point
  laid; a claw's and a horn's profile from tables made once.

Tried and thrown out, each for a reason worth keeping:
- **A thigh as a round puff of feathers is a drumstick**, or an acorn with its spiky skirt; feathers hanging down over the
  knee as kites are a stack of cards. Leaf-shaped feathers fanned back off the knee, each half lit, are feathers.
- **Ivory claws at the heads of claw marks are candy corn**, or tusks; dark slate claws with a glint are claws.
- **A flame whose head is behind a head shows only its tail: a horn.** The salamander's fire is three tongues licking up
  off its head, their heads tucked behind its top.
- **A barb trailing a long streak is a tadpole**: the paralytic barb throws sparks all round instead.
- **White mane tufts radiating from a head are a star**, and a white burst over them a bigger one: the Wolf's mane is in
  its own blues, swept back, and it bursts only as it snaps shut.
- **A scorpion's tail as a smooth tube with stripes is a shrimp**, and as round beads a caterpillar: capsules along it,
  each inked over the one behind and lit on its top.
- **A default parameter added to a shared method breaks the A/B**: the new caller calls `method$default$N`, which the old
  classes haven't got (`NoSuchMethodError`). `birdFoot` takes `barred` through an overload.

**Solid things are drawn solid** (and since the sprite quality pass each its thrower's: *Blades, rockets and
boulders*). The rocket's body was three strokes, its alpha pulsing down to
0.64: the ground showed through a wireframe of a rocket. It is a cartoon rocket now, a red warhead
and fins on a steel body with a yellow band, inked, flame roaring out of its nozzle and smoke
billowing behind. The boulder (the Beetle's, the Gorilla's, the Golem's, the Earthshaker's and the
Cyclops's primary, the Cyclops's rooting one and the Avalanche's ice one) was fanned from a hull
whose corners swung between half and the whole of its radius, with eight cracks radiating from its
middle and highlights spinning round it: a crumpled star. It is a lumpy rock now (no
corner pulled in far enough to dent it), rolling about once a second, lit from the upper left and
shaded on its far side, a crack or two across it, bouncing on its shadow; the Avalanche's pale blue
ice, glinting, and the rooting one trailing roots. The laser bolts (the Android's, the Photon's,
the Sentinel's, the Cyclops's eye beam) wore a glowing brick: their glow, and the Photon's prismatic
fringes, were soft strokes the bolt's length, with square ends. The Revenant's drain blade and the
Death Knight's chill blade, made from the Dullahan's cursed blade, were its red; they are in their
throwers' own colours. And the Spider's web trap, a white blob with twelve spokes tipped with knobs —
a germ — is a sticky net now, flung open over the ground and spreading as it flies, beaded with glue.

Measured back to back against the build before (`render_bench --types=` the 32 changed types, 150 in
flight on the Meadow at `--at=60,16`, 4480x2404, High, six interleaved pairs after a 1,800-frame
warm-up), the new looks are cheaper to fill: 96.8 → 89.4 million fragments a frame (the depth pass
43.8 → 36.3), GPU 18.0 → 17.4 ms, frame building 6.0 ms either way (runs of one build spread
5.4-6.4), 3.4 KB a frame allocated either way and no GC. The render audit scores the claw marks, the
stinger and the lasers lower than before on pale ground (its `strong` counts the big soft glows they
lost) but they read by their ink, judged on its sheets; the kicks, the fang, the grabs and the vines
score higher.

## The last of the hazes (2026-11-13)

A pass over every look in all four headings (`--focus=` for all 236, with `GRIDGAME_POLYCHECK=1`:
nothing misdrawn, no fill folding) found the looks still built the oldest way: a flat shape under a
dark or pale haze, with speed lines, a ribbon, afterimages, a ring, blobs and sparkle stars heaped
round it, none of it inked. Each is its thrower's own now, drawn as the newer looks are:
- **The Reaper's scythe** (`drawScythe`; it, Devour and the bats since redrawn again: *Ghosts and the undead*) was a
  grey pie wedge on a stub of handle. It is the scythe
  off the Reaper's shoulder, tumbling: the long snath with its two grips, the blade curving off its
  head to a point (a band, `SCY_BLADE`, spine and cutting edge), the violet of the swing swept round
  behind the point. **Reap** was three translucent arcs and a row of dots: it is the blade alone,
  spectral, an inked violet crescent deepest toward its heel, souls streaming back out of its hollow.
- **The Ghoul's Devour** was two maroon dentures one above the other whichever way it flew, a
  hamburger. It is the Ghoul's own head, jaws first, side on and the right way up at every heading
  (mirrored flying left): green skin, the yellow eye, crooked teeth round a dark mouth, chewing as it
  comes and shut over the last of its reach.
- **The Vampire's bats** were seven near-black specks circling a smudge. Five bats now fly a ragged V
  behind a big one on the hitbox, plum on crimson wings scalloped in two spans, each beating in its
  own time. A bat faces us whichever way the swarm flies: drawn from above, wings across the heading,
  it is a moth.
- **The Samurai's Crescent Cut** (`drawSwordWave`) was a grey wedge in a haze. It became one inked
  crescent of blue-white light, pointed at both horns, still as wide as it strikes, the air streaking
  back off it and a few petals turned over behind (and, with Reap and the claw marks, has been
  redrawn since: *A cut is a blade of light*).
- **The Minotaur's horn** (its primary and its Horn Toss) was a tube in three joints: its spans were
  each inked (`drawParts`). It is one curved horn drawn to a point, ivory darkening to its tip, inked
  as one (`drawPartsUnion`, `drawPartsDirUnion`), bowing up the screen whichever way it flies (its
  primary since redrawn: *Kicks, claws, bites and stings*, `goreHorn`; the Horn Toss is `Lobbed`'s).
- **The fists** were a beige block 64 units long beside a 48-unit player: a fifth smaller, a rounder
  fist shaded underneath, the thumb across it, hand wraps at the wrist. **The axes** have a bright
  bevel on a darker cheek, and the Skeleton King's is old yellowed bone with white teeth.

`Glyphs.crescentPts` lays a crescent in the ground plane out as a band (for `fillRibbon`, and the
same points its outline): the two cuts are it. Measured back to back (`render_bench --types=` the
thirteen types, 150 in flight on the Meadow at `--at=60,16`, 4480x2404, High, three interleaved
pairs after a 900-frame warm-up): 108.3 → 100.4 million fragments a frame (the depth pass 52.3 →
47.5, the wall-passers 3.8 → 0.7), frame building 2.0-3.1 ms either way, 4.2-5.9 KB a frame
allocated either way, no GC. Left as they are, and the weakest of what remains: the ground rings
(`aoeRing`, twenty-one slams: pale and all alike, but a slam goes off as it is cast, so its ring is
on screen for a tick before its blast), the Wail (retired from the roster; redrawn since), the lobbed hammer and
shovel (the rings and the lobbed redrawn since: *Lobbed, slams and booms*).

## Every heading, not four (2026-11-13)

The Yokai's foxfire drew its tail wrong at some headings and right at others, and the four headings
of a focus sheet did not show it. `--compass=` (below) draws a look at sixteen headings, and
`GRIDGAME_POLYCHECK=1` now also prints `[FOLDED]` for an open stroke folded over itself
(`ShapeBatch.checkFold`). What that pass found, and the rules it leaves:

- **A wide stroke along a bent spine folds.** The foxfire and the Inferno's flame were each four
  `strokePolylineVar` layers, up to 18 wide, along a 30-long wavering five-point spine: where the
  half width passes the radius of the bend the inside edge runs backwards, and each layer folds at a
  different place, so the flame came out in facets, differently at every phase and heading. A flame
  is now one shape, `Glyphs.flamePts` (a teardrop band for `fillRibbon`, its sides set off across the
  tail's straight line so they cannot cross, with smaller ones inside it on the same spine); the
  holy bolt's tail is one too. Thunder Strike's 30-wide glow stroke round a zigzag was the same fold,
  as flat yellow panels: it is gone.
- **A tail that "rises" must have somewhere to go at every heading.** The Inferno's tongues took
  their rise off the tail's length, so flying up the screen they were stubs; the foxfire's tail was
  `-heading * 0.8 - 0.6 up`, which collapses flying down. A tail is now what is behind it plus a
  smaller lift, normalised, so it turns evenly with the heading.
- **A curl is a spiral.** `Tethers.curlTip` swept one radius three quarters round in seven points:
  a hexagon that crossed its own start (tentacles, vines). Fourteen points, tightening.
- **Overlapping see-through bubbles are a tangle.** The swamp gas is inked as one clutch (all ink,
  then solid bodies), with a ground shadow in place of the mist stroke that folded under it.

Redrawn in the same pass, as weak rather than wrong: the holy bolt (an inked eight-pointed star
under a halo with a tail of light, for the five types that share it), the data bolt and the virus
(an arrow and a spiked cell in inked pixels that turn with them; all three each their thrower's own since:
*Bolts and lightning*), `bulletProj` (a slug and a
tracer), the ice shard, the lobbed hammer and spade, and the spirit orb (solid, with a wailing
face). `[FOLDED]` still names eleven call sites, each looked at and left: short thick fingers, the
Eye of Horus's paint, sparks, the genie's smoke (the last two, and the Musician's waveform, fold no longer
since the sprite quality pass: *Relics and songs*; nor the Gorilla's fingers and the grappling hook's tines:
*Tethers, chains and beams*).

Measured as before (old and new interleaved, three pairs, 16 of these types, 150 in flight, Meadow,
4480x2404, High): 111.5 → 100.4 million fragments a frame (depth pass 48.6 → 38.2), frame build
3.4–3.9 → 3.5–4.2 ms CPU (the same within the run-to-run spread, the new a little the higher in
each pair), 5.1 KB a frame allocated either way, no GC.

## Arrows, darts, the spear and rounds

`flyingShaft` used to draw every shaft inside speed lines, a ribbon, two afterimages, a halo on its head
and a star on its point, and the shaft itself as a plank (2026-11-13 took those away); in the sprite
quality pass (2026-12-09) each was redrawn as its thrower's, bolder and inked, and cheaper. A shaft is
authored once in a local frame (+x its point) as convex `Part`s (`Shafts.Look`): the first `inkN` are its
silhouette, pushed out by the ink's width and filled in its own dark ink first (`Shafts.fillFat`, a
polygon's mitred offset: n vertices where a stroke round it is 2n, and a third of the indices), then every
part is filled over them, so the whole is inked as one. Parts before `fillFrom` are ink only (a blade's or
a crystal's whole outline), filled by faces laid side by side, never one over another. It is lit from the
upper left at every heading: the frame is mirrored across the flight (`flipOf`) so its -y side faces the
light. Under it, a shadow along it (`rotEllipsePts`, not an oval lying flat whichever way it flies);
behind it, the air it parts, a wake off its tail and off each side, each a tapered stroke (four vertices,
where a `fadeLine` was forty).

- **Arrows** (`arrowLook`, `broadhead`, `leafhead`): a slim shaft lit along its top, a nock with its
  notch, thread lashing at both ends, a head whose two faces are lit and shaded with a ridge and a shine,
  and three feathers **turning about the shaft as it spins** (`vanes`: those turned away drawn in shade
  before the shaft, those toward us lit after it), the air curling off them in a spiral, a glint running
  down the head's edge. The Ranger's (`ARROW`, `ARROW_HEAVY`) have red hens like his cap's feather, a white
  cock feather and his green lashing on a steel broadhead; his poisoned one green feathers and a head wet
  with it, dripping; the Centaur's (`SHF_CARROW`) hawk feathers barred brown and cream on a dark shaft and a
  bronze leaf point; the arrow item's (`SHF_IARROW`) the item's own (`generate_items.arrow`): orange with a
  white band, an ash shaft, red lashing, a blue-steel broadhead.
- **The spears**: the Valkyrie's (`SPEAR`, `PINNING_SPEAR`) an ash shaft, a leather grip, a gold socket
  with two white feathers a side swept back like her helm's wings, a steel leaf blade; the Centaur's own
  (`SHF_JAVELIN`, an `only` row: his Lance) a dark javelin, a long bronze point, a red horsehair tassel
  streaming from its socket. Both keep the flare on the point that carries the distance-damage ramp. Their
  ink is a fifth finer: on a long pole a head's ink is most of what is drawn.
- **Darts**: the Chameleon's blowpipe dart (`SHF_DART`), a needle green with poison, a bamboo shaft, a
  cone of down whose colour goes round the chameleon's (green, gold, orange, pink, teal) as it flies; the
  Assassin's kunai (`SHF_KUNAI`), dark steel, a grip wrapped navy and red, a ring with his scarf's red
  ribbon streaming off it, venom at its point; the Stymphalian Bird's bronze feather (`SHF_QUILL`), its
  narrow vane lit gold and its broad one in shade, split twice, barbs scored back. The Serpent's Venom Spit
  (`POISON_DART@Serpent`, `drawVenomSpit`) is no dart: a gob of venom drawn out behind, droplets flung off
  it, a drip stretching off its foot.
- **Thorns** (`thornLook`): a thorn broad at its foot and hooked up at its point (three spans), on a sprig
  of stem with a leaf: the Druid's a briar thorn, wine-brown going pale; the Thornweaver's (`SHF_ROSE`, an
  `only` row) a rose's, green going red, a pink bud on its end shedding petals; the Treant's (`SHF_STAKE`) a
  stake of his own wood, grooved, knotted, whittled to a point in two facets, a twig with a leaf.
- **Ice and crystal** (`icicle`): the Cryomancer's icicle in three facets side by side and two splinters, a
  snowflake's glint twinkling in it, frost shed behind; the Shardling's the same in violet crystal
  (`SHF_CRYSTAL`), the Adbot's in amber (`SHF_AMBER`); the Glacier's (`SHF_CHUNK`, his shard and his
  ricochet) a broad chunk with a crust of snow, cracks and his blue gem set in it; the Frostbite's bite
  (`SHF_FANG`, `FROSTBITE`) two jagged icicles hinged at their back, white teeth inward over a dark mouth,
  opening slowly and snapping shut.
- **The void lance** (`GRAVITY_LANCE`): a long tear of starry void, a magenta rim along its front, stars
  drifting back through it, a white-hot point, wisps and two rings of bent space closing on it.
- **Rounds** are all `Arsenal.tracerRound`: a bullet with a rounded nose, inked, its top lit and its
  underside in shade (side by side), a groove and a darker base, a glint sweeping over it from top to foot
  as it spins; behind it a tracer that is ink, its colour and a white-hot core, each one tapered stroke,
  flickering hot where it leaves the base; speed lines either side; the air peeling off its nose. The
  Soldier's copper with a **tracer round's red-painted tip** on red; the Pilot's pair brass on yellow; the
  Cyborg's and Mech Pilot's a steel slug with a **band of cyan light** beating round its waist, on blue.
- **The fists** (`Missiles.fistProj`): a fist end on, inked as one, its thumb inked over it, four knuckles
  each inked and lit, its fingers' grooves in ink, a comet of its thrower's aura behind it, impact lines
  flaring off its knuckles. The Monk's (`CHARGE_FIST`, `FLURRY`) bare and bound in cream wraps out of his
  orange sleeve, his chi gold; the Shapeshifter's (`FIST`, `FST_BEAST`) a paw of grey fur out of his purple
  sleeve, claws out, wild violet, tufts torn loose behind. (They were a beige block in a soft halo with
  two see-through copies of itself behind it.)

The machines in `Arsenal` went the same way: the Pirate's musket ball inked and shining, its wadding still
burning behind it, the powder smoke in round lit puffs (`fillFanShaded`, one layer each, so they fade
cleanly); the biplane inked, its wings lit along their leading edges, guns flashing, the Pilot's scarf
streaming; the Spaceman's zap an inked bolt of plasma ringed by three rings rippling back (it was a capsule
in a haze of corkscrew); the rocket fist's flame the house fire (`ORB_FIRE`'s tones) and its smoke inked
puffs; the Graviton's cubes each inked round its outline as one (their convex hull, `cubeHull`).

Measured back to back (the old `Arsenal`, `Shafts`, `Missiles` and `GLProjectileRenderers` compiled against
the new jar and put ahead of it on the classpath; `render_bench --types=` the 28 types, 150 in flight on
the Meadow at `--at=60,16 --effects`, 4480x2404, 900-frame warm-up, alternated): at High (three pairs)
78.44 → 77.93 million fragments a frame (the depth pass 32.18 → 31.68), frame building 3.34/3.44/3.37 →
3.32/3.32/3.33 ms, the GPU's frame 13.71-13.79 → 13.62-13.74 ms, 3.2 KB a frame either way; at Low (two
pairs) 19.95 → 19.89 million fragments, 2.60/2.54 → 2.59/2.56 ms. Counted (a counting `DrawStream`), every
type writes fewer vertices and indices: all 28 together 32% fewer vertices and 40% fewer indices (an arrow
328 → 189 vertices an instance, a round 306 → 236, the ray zap 490 → 294, a fist 514 → 330). By groups of
types (150 of a group in flight) the fists shade 55% fewer fragments of their own, the machines 5% and the
darts 1% fewer, while the rounds and the shards shade 1% more of theirs and the arrows, the spears, the
thorns and the lance 3-4% more (the bolder ink, filled behind; a fifth of a percent of the frame): what to
watch.

What was tried and thrown out, each for a reason worth keeping:
- **Ink filled behind costs fragments where a stroke costs vertices.** A fat copy is the part's whole area
  shaded again, so faces drawn one over another (a base, then its lit half over it) on top of it were
  three times a crystal's area: faces side by side over an ink-only outline brought the shafts back to
  about what they cost.
- **Thick ink on a long thin pole is most of the pole**: the spears' ink is a fifth finer than a head's.
- **An orange spike with leaves at its back is a carrot**: the briar thorn is wine-brown going pale, its
  leaf hung off the stem's side. A pale cone on a square-ended log is a pencil: the stake's point is cut in
  two facets of tan, its end broken pale.
- **A feather the shape of a leaf is a leaf**: the bronze feather's vanes are uneven, split, with barbs
  scored back across them.
- **Six white feathers either side of a socket are a cross-guard** unless they sweep back: two a side,
  swept, are wings.
- **A cone of down drawn as a puffball is a lollipop**: the dart's tuft is a teardrop, round at its back.
- **Lumpy grey with a dark rim is a rock**: smoke is a round lump of twelve corners pulled in a
  fourteenth, shaded to a soft grey rim.

## Blades, rockets and boulders: each its thrower's

`Blades` and `Heavies` draw twenty-seven types and seven own looks. Until the sprite quality pass (2026-12-09) the
tumbling weapons were flat polygons, each part stroked round on its own, in a haze, with three see-through copies of
themselves behind; the Barbarian threw the Berserker's axe and the Crusader the Paladin's sword; three characters threw
one rocket and four one boulder; and the Tidecaller's geyser was sixteen stacked rings of ovals, a vase. Each is now its
thrower's, bolder, inked and cheaper:

- **A tumbling weapon is authored once** (`Blades.Pc`, convex pieces in a frame with +x its head and +y the side
  it leads with, turned by its spin and squashed into the ground plane): the first `ink` pieces its silhouette, each
  filled fattened behind it in its ink (`Shafts.fillFat`), then its faces in flat tones side by side, the bevels along
  a curved edge as bands (`Band`, `bevelIn`: the edge drawn in toward the eye by a depth that runs out at the toe and
  the heel, so the cheek inside it stays convex). A face tilted to one side (`T_NEG`, `T_POS`) is lit or shaded by how
  far that side has turned to the light, so the steel flashes once a turn and a glint (`Shafts.glint`) fires off its
  edge as it does; a bevel shades less than a face, which keeps it off the cheek; a glowing part takes the look's own
  colour (`T_LOOK`). Under it, its shadow; round it, the wheel of its cuts (`Slashes.swoosh`, *A cut is a blade of
  light*). The Berserker's bearded axe (a dark cheek, a white bevel, his war paint's blue on its grip); the Barbarian's
  labrys (`WPN_LABRYS`, an `only` row: two bits, a spike, a fur grip, cut crimson); the Gladiator's bronze axe with a
  gold edge and his helm's red crest; the Skeleton King's jawbone axe, teeth for an edge, gold lashing, and his femur;
  the Samurai's katana, curved, its spine, its ridge and its hamon three bands, a red-bound hilt and a gold guard; the
  Paladin's sword with gold wings for a guard and a sapphire, and the Crusader's longsword (`WPN_CRUSADER`, an `only`
  row: a gold cross-guard, a red grip, a red cross on its pommel, cut red); the Chef's cleaver, a hole in its blade,
  brass rivets; the Dullahan's falchion, black, widening to a clipped point, its edge burning red with runes down it;
  the Death Knight's and the Revenant's runeblade (`WPN_RUNE`), its fuller burning violet or cyan, a skull for a
  pommel. **A card** flips about its short axis, its face and its back by turns and a glint as it goes edge on: the
  Jester's a red diamond in a red rim, a purple back; the Gambler's ace of spades (`WPN_SPADE`) with a wine back, and
  his wild card (`WPN_JOKER`) gold with a gold star.
- **A throwing star** is four blades each in two faces either side of its ridge, lit a quarter turn apart, so light
  runs round it as it spins and a glint fires off the tip that has it; a hub with a hole: the Rogue's bright steel on
  a teal cord, his toxic one coated green and flinging drips, the Assassin's hooked gunmetal on violet with his
  scarf's red ribbon streaming off it.
- **The rocket** (`rocket(RKT_*)`) is side on, nose on the hitbox, its lit side up toward the light at every heading
  (`Shafts.flipOf`): its hull and warhead one inked outline, filled in three bands lit to shaded and two, a hard shine,
  the far fin in shade, the near one lit, the one toward us a dark sliver; the house fire roaring out of its nozzle in
  four tongues; inked puffs of smoke swelling and rising behind it. The Soldier's olive drab with a red warhead, a
  yellow band and a white star; the Cyborg's gunmetal in bands of his cyan light, its flame cyan at heart (an `only`
  row); the Bombardier's blue-grey with a shark's grin, teeth and eye on its nose and a band of hazard stripes (one too).
- **A boulder** (`boulder(r, ROCK_*)`) rolls the way it flies and bounces on its shadow, squashed as it lands and drawn
  up as it leaves the ground, a thump of dust where it lands and two inked puffs of it kicked up behind. A rock is
  nine corners turned by its roll, in planes laid side by side, each a flat tone with a hard edge: its ink a ring round
  it, its shade a ring left on its far side, its body, its lit top plane; a crack or two and its flecks turning with it.
  The Earthshaker's a clod of brown earth with a tuft of grass on its crown, the Gorilla's grey granite, the Beetle's a
  dung ball (round, shaded as one, straw stuck in it), the Golem's grey stone with moss on its crown and a rune glowing
  cyan (`only` rows, those three); the Cyclops's great lump of sandstone, and his rooting one trailing roots; the
  Avalanche's (and the yeti's and the snowman's) blue ice under a cap of snow, glinting; the Colossus's white marble,
  veined; the mobs' clubs grey-brown stone. What sits on its crown (grass, moss, snow) stays on its crown whichever way
  it has rolled: turning with it, it was a green or a white spot coming and going.
- **The Tidecaller's geyser** is a column of water bursting up out of a pool where it stands as it rolls on: inked as
  one, lit down its left side and deep blue down its right, a white streak up it and foam spiralling up it; a splash
  thrown up off its top in five tongues fanned out, white at heart, a drop flung off each, spray arcing off and falling;
  a pool ringed with foam at its foot, a ripple going out.

Each type's look and its light are registered together (`glow` rows; `only`'s last argument), so the ground and the
embers are lit in the look's colour.

**Measured** back to back (the old `Blades`, `Slashes`, `Heavies` and `GLProjectileRenderers` compiled against the new
jar and put ahead of it on the classpath; `render_bench --types=` the twenty-nine, 150 in flight on the Meadow at
`--at=60,16 --effects`, 4480x2404, alternated pairs after a 900-frame warm-up): at High (three pairs) 100.6 → 83.8 million fragments a frame (the depth pass 51.7 → 35.0, the wall-passers 0.47 → 0.37), frame building 3.59/3.60/3.62 → 3.32/3.43/3.50 ms of CPU, the GPU's frame 14.06-14.14 → 13.69-13.87 ms; at Low (two pairs) 22.6 → 20.6 million fragments, 3.01/2.98 → 2.90/2.73 ms; 3.6 KB a frame allocated either way. Counted (a counting
`DrawStream`), every type writes fewer vertices and fewer or as many indices: all twenty-nine together 38% fewer vertices and 38% fewer indices (an axe 567 → 386 vertices an instance, a throwing star 571 → 334, the Crescent Cut 666 → 418, Reap 844 → 498, the rocket 473 → 372, a boulder 275 → 238, the geyser 2,621 → 825). By
groups of types (150 of a group in flight, the depth pass) the axes 63.1 → 38.6 million, the swords 59.9 → 34.9, the femurs and cards 48.1 → 29.4, the stars 45.6 → 33.2, the cuts 39.3 → 36.8 (with the wall-passers' pass, Reap's), the rocket 37.6 → 35.9, the boulders 39.1 → 33.3, the geyser 119.6 → 52.2 (25.1 with nothing in flight). What keeps it there:
- **No ghosts and no haze**: three see-through copies of a weapon and a soft disc half again its reach were most of
  what a tumbling weapon cost, and the cuts already sell the spin.
- **Ink as a ring, not a fan, under a big thing**: a boulder's ink filled behind it shaded its whole area again, and
  its first draft shaded 5% more than the old; its ink and its shade as rings round it (`ringBand`) and its planes side
  by side shade 40% less.
- **A swoosh in three bands** (`Slashes.swoosh`): `paint`'s stroked ink and edge are four vertices a station where a
  ribbon is two.

Tried and thrown out, each for a reason worth keeping:
- **A rock shaded in one smooth fan is a potato** (or a cookie, flecked): planes with hard edges make it stone.
- **Teeth standing out of a jawbone's edge are a crown**: they are stubs, five of them, on the edge.
- **A geyser's crown as a cap of white on its column is a mushroom**, as round lobes a tree; arcs of water falling
  off either side are legs, and jets out of the top horns: it is a splash thrown up in tongues, a drop off each.

## Water, sand, fire, acid and earth: each its thrower's

`Elements` and `Surges` draw eight looks, one character's each: the Tidecaller's splash and tidal wave, the Sandstorm's
sand shot and sand blast, the Inferno's flame wave and inferno blast, the Scorpion's acid spray and the Barbarian's
earthsplitter. Until the sprite quality pass (2026-12-09) the trident was a thin stick in a thin stream, the sand blast
a beige blob, the acid a lime dot with a trail of balls, the fissure grey spikes, and the fire's tongues and the
wheel's rim stacks of stroked layers. Each is now inked round its whole silhouette in flat tones lit from the upper
left, with what it is made of moving as it does:

- **The Tidecaller's trident** (`drawWaterTrident`): points first on the hitbox, a spear point between two barbed side
  prongs on a fork bowed forward, inked as one (each convex piece's ink filled behind it, `Shafts.fillFat`), lit down
  the side toward the light and shaded down the other (which side is worked out from the heading), her coral on its
  socket and the pearl of her staff glowing in its fork; its shaft runs back into a curling stream of water, a band
  inked round, lit along one bank and deep along the other, foam on its lit bank; drops flung off its points, bubbles
  in the stream, a glint on its point. **Her tidal wave** (`drawBreakingWave`) keeps its model (below, *Something
  standing up off the ground*), in seven columns where it was nine, and gains a **lip**: a band hung forward and down off
  the crest, as long as the face is seen (none from behind, where the crest hides it; less far down from in front,
  where the face is short on the screen), so side on it is a hook, from in front a lip over the dark of the tube (the
  band under the crest is the deepest blue now). Its foam is one inked cap (all five lumps' ink, then their white),
  riding the lip's edge side on and heaped on the crest from in front and behind; drops fall off the lip.
- **The Sandstorm's sand shot** (`drawSandBlade`): a crescent of packed gold sand, his scimitar's curve, whirling flat
  (squashed 0.78, a little nearer the screen than the ground plane's 0.55, so it is a crescent at every turn), pale along its cutting edge
  and deepening to its back, a band of darker grit along it, inked by the band pushed out across itself and drawn to
  a point past each horn; the gap behind its trailing horn swept by an uninked swirl of sand (`Slashes.swoosh`, no ink:
  inked, the swirl closed the crescent into a plate), the sun glinting off it, grains flung off. **His sand blast**
  (`drawDustCloud`): a cloud rolling over the ground in five billows that roll over its top the way it goes (a radius
  per ray, `|sin(2.5θ − roll)|`: five scallops meeting in notches), a flatter belly, inked as one and lit in one fan
  (`fillFanShaded`: cream at its top, tan at its belly), two swirls of grit churning in it, a shine, the sun glinting
  off it, puffs torn off its back thinning behind, streaks of wind off its sides, grit flung off. It was 32 ovals.
- **The Inferno's flame wave** (`drawLivingFlame`): a small one of himself, as his sprite is: a flame whose round head
  is on the hitbox and whose fire streams back and up in the house fire's tones (`Orbs`' fireball: ink, deep, middle,
  light, a white-hot heart behind the face), its spiky crown four licks swept back off its sides, inked as one; and his
  face (`livingFace`): big white eyes inked round with dark pupils glaring where it flies, a brow of ink cut down across
  each eye's top, low at its inner end, a grin with two fangs, a blink now and then. **His inferno blast**
  (`drawFireWheel`): the wanyūdō's wheel of fire, wreathed in a flame streaming back and up, five licks off its rim
  turning with it (longest where they face back), its rim a ring of fire orange to yellow inked inside and out, six
  dark spokes turning, and in its hub his face again. A dark rim was a cartwheel but no fire; a bright rim with no
  spokes a target.
- **The Scorpion's acid spray** (`drawAcidSpray`): a gob of chartreuse acid, its head on the hitbox and its jet wavering
  out behind, one teardrop inked round, lit along the side toward the light and deep along the other
  (`fillRibbonGradient` across it, its two runs ordered by the heading), a light core, a hard shine; bubbles boiling up
  and popping (pale discs with a glint: with a dark ring they were eyes), drops breaking off the jet and falling point
  up, fumes in inked puffs curling up behind, two wisps hissing off its top.
- **The Barbarian's earthsplitter** (`drawFissure`): the crack keeps its lattice fixed to the ground; its lips of torn
  earth, the split in ink, his fury glowing red down it where it is freshest, yellow-hot at its head, branch cracks
  kinked once and thinning out; at the head slabs of rock heaving up and leaning out of the split, each a chunky
  five-sided block, inked, its two faces side by side (the one toward the light lit), over a red glow on the ground;
  chips of rock tumbling off as quads; inked puffs of dust; slabs left behind sinking back.

Each type's look and its light are registered together (`glow` rows: water blue, sand gold, the house fire's orange,
the acid's chartreuse, the fissure's red), so the ground and the embers are lit in the look's colour.

**Measured** back to back (the old `Elements`, `Surges` and `GLProjectileRenderers` compiled against the new jar and
put ahead of it on the classpath; `render_bench --types=` the eight, 150 in flight on the Meadow at `--at=60,16
--effects`, 4480x2404, alternated pairs after a 900-frame warm-up): at High (three pairs) 91.6 → 89.9 million
fragments a frame (the depth pass 38.7 → 37.5, the wall-passers 2.7 → 2.1), frame building 3.40/3.60/3.54 →
3.20/3.14/3.26 ms of CPU, the GPU's frame 14.07-14.14 → 13.84-14.00 ms; at Low (two pairs) 21.5 → 21.3 million
fragments, 2.52/2.47 → 2.17/2.25 ms of CPU; about 3.0-3.3 KB a frame allocated either way (1,800-frame runs: 3.0
against 3.1). Counted (a counting `DrawStream`, 150 of one type), every type writes fewer vertices and indices than it
did: all eight together 21% fewer of each (the sand blast 727 → 378 vertices an instance, the flame wave 659 → 427,
the wheel 814 → 678, the wave 763 → 606, the trident 347 → 340, the fissure 363 → 359). By type (150 in flight, the
depth pass, 25.1 million fragments with nothing in flight, or the wall-passers' pass for the flame wave): the sand
blast 17.3 → 7.0 million, the wheel 27.1 → 24.8, the flame wave 21.7 → 17.2, the acid 5.4 → 4.5, the trident 12.6 →
12.4, the sand shot 9.3 → 9.4, the fissure 6.6 → 6.9, and the wave 16.8 → 18.9 (its lip and its foam: the one look
that shades a good deal more of its own, 12%, where the eight together shade 13% less, 116.8 → 101.1). What keeps it
there:
- **One inked shape, not layers of ovals or strokes**: the sand blast's 32 ovals are one outline inked by a fan behind
  it and lit in one `fillFanShaded`; the flame's five tongues in four layers each are one teardrop and four licks; the
  wheel's four stroked rings are two ribbons.
- **A lip's ink is a line along its edge**: inked as a band filled behind it, it shaded its whole area twice (the
  crest's ink is its root's).
- **Ink a slab with a stroke and its faces side by side**: its ink filled behind it and a lit face over a whole dark
  one was the slab's area two and a half times.
- **Ask an oval for ten segments or more if it is bigger than a speck** (`curveSegments` leaves a request under ten
  alone): the foam's lumps asked for at eight were octagons at High on a HiDPI screen; at twelve they take what they
  need, fewer at Low.

Tried and thrown out, each for a reason worth keeping:
- **A crescent's two runs must pair horn with horn**: the inner arc laid with its angle the other way round paired
  each outer point with the inner point across the blade, and the band filled the crescent's hollow, a half disc.
- **An inked swirl in a crescent's own colour closes it into a plate**; uninked and gold, it is the sand it whirls in.
- **Fingers of foam clawing forward off a crest are horns** flying away and teeth from in front: foam is lumps, inked
  as one cap.
- **A lip whiter than the water makes the wave a white loaf from in front**: the lip is blue, deepening to its edge,
  and the foam is the white.
- **Eyes with a dark ring and a dark pupil are googly** (`©`): an angry eye is a white oval with its top cut by a brow
  of ink.

## Wind and vortices: each its thrower's

`Winds` and `Vortices` draw eight looks: the Windwalker's wind blade and gale, the Cloudrunner's wind blade (an `only`
row) and hailstorm, the Raptor's gust, and the vortex bomb three ways. Until the sprite quality pass (2026-12-09) the wind
was a pale haze: a thin pinwheel in a soft glow, curls one stroke thick, clouds of four ovals a puff, a flat eagle in a glow;
the Inferno's fire tornado was an ice cream cone, the Shadowfiend's maw a wheel of fangs in thick rings of shadow. Each is
now inked and bold, in the cartoon convention of moving air:

- **A curl of wind** (`Winds.curl`) is a streak rolling up into a spiral (read from a table, a turn and four fifths),
  thickest where the two meet, thin at its tail and in the spiral's heart; three strokes on one spine: its ink, its body,
  and a stripe of light shifted toward the light, so it is a lit tube. All of a look's curls are inked before any is
  filled. `dir` rolls it up toward the light or away (the eagle's two roll outward, one off each wingtip). **Its width
  falls with its radius** (to 0.3 of itself as the spiral tightens to 0.4): a spiral stroked at one width folds at its
  heart, and `GRIDGAME_POLYCHECK=1` names it.
- **The Windwalker's wind blade** (`drawWindPinwheel`) is a mitsudomoe of wind spinning flat over the ground (squashed
  0.68): three fat commas of her mint, each a teardrop whose spine is bent round the middle and runs outward as it goes
  back, so each tail sweeps round outside the next comma's head (`commaLocal`: laid out once in units of the blade's
  radius, then only turned and squashed); inked deep teal by a fattened copy filled behind, white along its rim deepening
  to mint at its inner edge, a white-hot heart in its head; an inked eye in the middle, her teal ribbon streaming behind,
  two inked streaks either side. **Her gale** (`drawWindSwirl`) is three fat curls (the front one lit) over two streaks,
  three leaves inked as one tumbling round it (both halves' ink filled behind, `Shafts.fillFat`; the half toward the
  light lit, the other in shade).
- **The Cloudrunner's wind blade** (`drawCloudlet`) is a cloudlet wearing her goggles (inked brass rims, sky-blue glass,
  a glint, the strap round its middle), its front reaching the hitbox whichever way it flies and mirrored to face it,
  on inked contrails, her yellow scarf flying off its back, puffs shed behind. A cloud is one inked shape: the union of
  its puffs as a radius a ray, from a table made once (`cloudRadii`, its belly cut flat), fanned and shaded in one layer,
  white toward the light to blue-grey at its rim. **Her hailstorm** (`drawCloudPuff`) is a storm cloud riding high over its
  own shadow, where it strikes, icy white along its heaped top to slate-blue, a band of deep slate along its belly
  fading up into it (`fillRibbonGradient` between the lower rim and a copy drawn in); eight hailstones, each inked with a
  shine, streaking as they fall and bouncing where they land; frost glinting; two streaks trailing it.
- **The Raptor's gust** (`drawSpiritEagle`) is a bald eagle from above, its beak on the hitbox: an authored outline
  (`EAGLE_HALF`, five primaries splayed at each wingtip and a fanned tail; star-shaped about a point behind its middle,
  which it is fanned from), turned exactly along the heading, the same bird at every heading, its wings beating; inked
  as one, brown with its coverts a golden brown (a copy of the outline drawn in toward its middle), its head and tail
  white, its beak yellow; and its golden wind behind it, where the gust strikes: a fat curl rolling out off each wingtip.
- **The Graviton's black hole** (`drawBlackHole`): a hole of black, a ring of light hugging it, its disk whirling round
  it in four bands (an inked rim, violet, magenta, white-hot at its inner edge) with streaks of gas spiralling in as it
  spins, the far half behind the hole and the near half over it; the far side's light bent up over the top of the hole
  into a halo, inked; his own cubes, pink and cyan (`cube`: an inked hexagon, a lit top face, a face in its colour and
  one in shade), tumbling in round it, in front of the disk or behind by where they are; a violet shade on the ground.
- **The Inferno's fire tornado** (`drawFireTornado`): a funnel of the house fire flaring up from a point (its radius
  1.8 + 17 h^1.5 at height h), swaying in an S and leaning back from where it goes, its sides flickering, inked as one (a
  fattened copy behind) with crimson, orange and a yellow-hot core nested in it; swirls of fire rising across its front
  as it spins, bright and dark by turns, each a swoosh drawn to a point at both ends; flames flung off its sides, curling
  up, their roots behind its edge; his face (`Surges.livingFace`) glaring out of it; a cap of smoke churning up behind
  its lip, lit from under by its fire, a flame licking up through it and smoke rolling off; lumps of burning rock and
  embers whirling round it, in front or behind; the ground scorched under it.
- **The Shadowfiend's maw** (`drawVoidMaw`): a whirlpool of shadow lying on the ground (squashed 0.62), four arms inked
  as one, lit violet along their outer edge and deep along their inner, spiralling in as it turns; lips of violet round
  the void, pink light turning deep in it, ten fangs inked as one round the lips pointing in, short, so the dark stays
  open; the third eye upright, glaring out of the dark; rubble tumbling in along its arms.

Each look's colour is registered with it (`glow`): the Windwalker's mint, the Raptor's golden wind, the Cloudrunner's ice
and her cloudlet's white, beside the vortex bomb's three, which had theirs.

**Measured** back to back (the old `Winds`, `Vortices` and `GLProjectileRenderers` compiled against the new jar and put
ahead of it on the classpath; `render_bench --types=` the five, 150 in flight on the Meadow at `--at=60,16 --effects`,
4480x2404, alternated pairs after a 900-frame warm-up): at High (three pairs) 95.0 → 87.0 million
fragments a frame (the depth pass 42.5 → 34.5), frame building 3.64/3.61/3.73 → 3.58/3.47/3.54 ms of CPU, the GPU's frame
14.58-14.60 → 14.37-14.39 ms; at Low (two pairs) 21.7 → 20.8 million fragments, 3.12/3.11 → 3.13/2.98 ms, the GPU 12.23/12.13 →
12.20/11.88 ms; 3.4-3.6 KB a frame allocated either way. Counted (a counting `DrawStream`, 150 of one
look, `--types=TYPE@Character` for each look of a shared type), every look writes fewer vertices and fewer indices than it did: all eight
together 15% fewer vertices and 13% fewer indices (the Cloudrunner's wind blade 574 → 317 vertices an instance, the
hailstorm 741 → 604, the Windwalker's wind blade 398 → 308, the gust 334 → 288, the gale 359 → 320, the black hole 635
→ 632, the fire tornado 680 → 646, the maw 531 → 506). By look (150 in flight, the depth pass,
25.1 million fragments with nothing in flight): the maw 26.7 → 7.7 million of its own, the hailstorm 19.8 → 9.2, the
black hole 19.2 → 10.0, the Windwalker's wind blade 15.3 → 6.4, the gust 13.9 → 8.6, the Cloudrunner's 10.6 → 6.8, the
fire tornado 13.0 → 12.8, the gale 8.2 → 7.8; the eight 126.7 → 69.3. What keeps it there:
- **No soft glows under them**: the wind blade's, the gust's, the cloudlet's and the gale's, the maw's halo and comet
  tail, the black hole's; the ink and the bloom carry them.
- **A cloud is one shape from a table**, inked by its fan pushed out and shaded in one fan: the hailstorm's four ovals a
  puff were 741 vertices.
- **Shapes laid out once**: a comma in units of the blade, a cube's hexagon, a curl's spiral; a frame only turns and
  scales them.
- **The tornado's smoke and rocks flat**, its embers specks of six corners: it shades as much as the cone did.

Tried and thrown out, each for a reason worth keeping:
- **A thin arc of light over a black hole is a dome**, and the hole a UFO: bent up over the top as a band of the disk's
  own colours, inked, it is a halo.
- **A straight cone with spiral stripes is an ice cream cone**; flared into a trumpet with flames round its rim, a torch or
  a goblet; with puffs of smoke sitting on its lip, a cornet of scoops. A tornado is tall, thin at its foot, swaying in an
  S, with swirls across it, flames flung off its sides and its smoke behind its lip.
- **Fangs reaching the middle of a maw are spokes**: a wheel. Short, the dark stays open. Shards as triangles round it
  were arrowheads; rubble is lumps.
- **An eagle shaded in one fan from its middle streaks radially**: flat tones, a copy drawn in, are its coverts. A streak
  of wind down its middle behind its white tail was an arrow's fletching.
- **A curl off a cloudlet's back is a mouse's ear**, and curls off a storm cloud's flanks a cage when it flies up or
  down the screen: clouds trail streaks.

## Venom and the beasts: each its thrower's

`Venoms` and `Critters` draw thirteen looks: the Plague Doctor's plague bolt (an `only` row) and miasma, the Serpent's,
the Hydra's (an `only` row) and Medusa's (one too) venom bolt, the Hydra's three spits (`VENOM_BOLT_LIGHT`) and swamp gas
(`POISON_CLOUD`), the Chimera's Serpent Strike, the Jellyfish's sting, the Spider's web and its retired web trap, the
Mantis's strike (`SHADOW_HAUNT@Mantis`) and the Gorilla's ground pound (`SEISMIC_SLAM@Gorilla`). Until the sprite quality
pass (2026-12-09) each sat in a soft glow, the venoms were globs and strokes in flat greens, the critters faceless: a
jellyfish of see-through strokes, a mantis that was a green block with two eyes, the ground pound a row of flower pots.
Each is now inked as one silhouette, glossy where it is wet (a fan shaded from the light, `Venoms.gloss`, and a hard
shine), with a face where its thrower has one, and nothing soft under it:

- **The Plague Doctor's glob** is one lumpy shape of pus (`Glyphs.lumpPts`, sixteen corners wobbling) drawn out behind,
  glossy, blotched, a bubble swelling on it and bursting, drips stretching off its belly and falling behind (`drip`),
  six flies (two pale wings beating over a black body) buzzing round it, the near ones over it, and the stink rising off
  it in inked wavy lines. **His miasma** is a skull of fog as one inked shape (`SKULL_R`: the union of its cranium, its
  cheeks and the puffs on its crown, a radius on each of 24 rays, made once) churning at its edge, its jaw a lump of its
  own working under its teeth, its sockets dark and uneven and glowing green, three wisps of fog curling off it.
- **The Serpent's cobra** swims in an S, glossy (a lit ridge toward the light, his yellow belly down the side away from
  it, dark chevrons), its hood spread behind its head with a dark band bent round its back, its eyes yellow under
  glaring brows, its red tongue flicking, venom dripping off its fangs. **The Hydra's head** keeps its jaws and gains its
  sprite's purple: purple horns, purple spines down an inked neck, the head glossy teal, its eye glaring under a brow.
  **Its three spits** are three drops of venom, each with two slit yellow eyes near its front, three little heads of it
  wheeling round each other, the far ones darker, their braids inked behind them. **Medusa's ouroboros** is one of her
  hair's snakes, glossy, a pale belly round its inside, dark scales down its back, and its tail turned to stone where
  it is in its own mouth: grey, lit, cracked across, the stone creeping up and back, flakes of it falling behind.
- **The Hydra's swamp gas** is one cloud from a table (`GAS_R`, the union of six puffs) churning as it rolls, lit lime on
  its crown and going deep green at its edge, violet swirls of the thicker gas turning in it, glossy bubbles swelling on
  its crown and bursting, small ones rising, its shadow under it.
- **The Chimera's Serpent Strike** is its serpent's venom with its lion's fire wound round it: a glossy drop, a coil of
  the house fire (`Orbs`' tones) a turn and three fifths round it, its half behind the drop drawn before the drop and the
  half in front after, streaming back into a flame; embers off the fire, drops off the venom.
- **The Jellyfish's sting** is a little one of itself, bell first: a glossy pink bell squeezing and opening, scalloped at
  its rim, the yellow spots and the gem the Jellyfish has, and its face (big glossy eyes, a blush, a smile, a blink now
  and then) upright on the screen whichever way it swims; four tentacles and two frilled arms inked, and a jagged yellow
  bolt jumping across them twenty times a second.
- **The Spider's web** turns as it flies, its silk inked so it reads on snow, beaded with dew, a dragline paying out; the
  spider rides its hub facing us, as its sprite does: a glossy purple body with the red hourglass, its head under it with
  four red eyes shining and its fangs, eight legs stepping. **The web trap** (no thrower now) is the same web lying open
  over the ground, spreading as it flies, beaded with glue.
- **The Mantis's strike** is the mantis itself lunging, side on and mirrored flying left (`faceFrame`), the right way up
  at every heading: its long abdomen, its wings buzzing up off its back, its thorax reared, its head a triangle with a big
  red eye glaring under its brow and its feelers swept back, its spined raptorial arms snapping out to the hitbox and
  folding back (the far one darker, before its body; the near one lit, after), streaks behind it where it lunged from,
  leaves fluttering in its wake. Its claws' reach is on the hitbox.
- **The Gorilla's ground pound** heaves a bow of earth across its path: chunks inked, leaning the way the shock runs,
  peaked off their middles, the face toward the light lit and the other in shade, a crack down the lit one, turf on every
  other one's top; a wave of dust along their foot, inked puffs behind them, clods flying, a crack along its front; and
  behind it the Gorilla's fists printed in the ground, four knuckles each, left, right, with a crack run out of each.

Each look's light was already registered with it (`glow` rows and `only`'s colours: the Plague Doctor's sickly green, the
Hydra's and Medusa's greens, the Jellyfish's pink, the web's white, the Mantis's green, the Gorilla's earth).

**Measured** back to back (the old `Venoms`, `Critters` and `GLProjectileRenderers` compiled against the new jar and put
ahead of it on the classpath; `render_bench --types=` the eleven types, the venom bolt thrown by each of its three in turn,
150 in flight on the Meadow at `--at=60,16 --effects`, 4480x2404, alternated pairs after a 900-frame warm-up): at High
(three pairs) 105.4 → 93.6 million fragments a frame (the depth pass 42.6 → 32.0, the wall-passers 1.61 → 0.47), frame
building 3.81/3.81/3.76 → 3.64/3.64/3.71 ms of CPU, the GPU's frame 14.18-14.22 → 13.87-13.91 ms; at Low (two pairs) 22.8
→ 21.4 million fragments, 3.02/3.08 → 2.86/2.92 ms; 3.2 KB a frame allocated either way. Counted (a counting
`DrawStream`, 150 of one look, `--types=TYPE@Character`), every look writes fewer vertices and fewer indices than it
did: all thirteen together 22% fewer vertices and 21% fewer indices (the swamp gas 727 → 416 vertices an instance, the
miasma 718 → 444, the web trap 791 → 477, the Chimera's 450 → 323, the Gorilla's 749 → 671, the web 578 → 509, the
Serpent's 302 → 285, its indices 733 → 728). By look (150 in flight, the depth pass, 25.1 million fragments with nothing in flight; the
Mantis's in the wall-passers' pass), every look shades fewer of its own: the Chimera's 25.1 → 4.6 million, the miasma
38.4 → 9.8, the plague bolt 23.2 → 5.3, Medusa's 21.6 → 5.7, the sting 19.4 → 6.8, the Mantis's 17.3 → 5.1, the swamp
gas 15.9 → 8.2, the Hydra's head 15.0 → 7.3, its spits 13.7 → 4.4, the web 13.9 → 5.9, the Serpent's 13.3 → 5.6, the
Gorilla's 13.2 → 12.3, the web trap 5.3 → 4.7. What keeps it there:
- **No soft glow under any of them**: a disc of glow two to three times a look's size was most of what each shaded.
- **Ink filled behind, gloss in one fan**: an outline pushed out from its middle and fanned (`Venoms.inkFan`), then one
  `fillFanShaded` from a point toward the light (`gloss`), where a look was an ink oval, a body oval and a soft one.
- **Few stations where a stroke is long**: the cobra's body nine, the ouroboros fourteen, a braid seven; a helix five a
  half turn.

Tried and thrown out, each for a reason worth keeping:
- **A helix stroked as one folds**, and split at its half turns (where it passes behind) still folds: what is seen turns
  back across the flight where its depth lifts it, a little past each half turn (`atan(0.42 * how much of up the screen
  lies across the flight)`). Split there, each half turn thinned toward its ends as a band is seen edge on, and stopped
  a little short of each turn (`coilPass`), and `GRIDGAME_POLYCHECK=1` names nothing.
- **Two pale dots on a round hood are a face**: the cobra was a turtle, then a ladybird. A dark band bent round its
  back is a hood's mark.
- **A teardrop shaded across is a lemon**; a lump of sixteen corners wobbling, glossy, is pus.
- **Three drops with long tails are tadpoles**; short-tailed, with two slit eyes each, three little heads.
- **A cloud whose edge goes violet is a rock**: its edge stays green, and the violet is its swirls.
- **Chunks of earth with peaked tops and green caps are houses** (and the old ones' narrow feet flower pots): peaked off
  their middles, leaning, turf on a few.
- **Knuckles printed less than a third of a cell apart are a worm**.
- **A spark across two tentacles side by side is a chevron** (and four points of it folded): one across the outermost,
  kinked twice, is lightning.
- **A mantis seen face on is a frog**; side on, a long thorax reared under a triangle of a head with a big eye, and arms
  that fold, is a mantis. Its arm as one stroke round the knee folds as it folds: femur and tibia each a tapered stroke.
- **A blink keyed on `(tick + id) % n` is always shut for a negative id**: `Math.floorMod`.

## Ghosts and the undead: each its thrower's

`Spirits`, `Undead` and `Necromancy` draw nineteen looks of fourteen characters: the Wraith's soul bolt, the Phantom's
ghost-blade (`SOUL_BOLT_HEAVY`) and shadow haunt, the Poltergeist's crockery (its `SOUL_BOLT_HEAVY`, an `only` row, and
its Fling), the Banshee's echo bolt, the Shade's shadow bolt and its Shadow Bind (`drawShadeBind`, a look of its own since
the sprite quality pass), the Vampire's bat swarm, the Necromancer's Raise Dead and death bolt (an `only` row), the
Ghoul's Devour, the Reaper's scythe, the Revenant's life drain, the Lich's leech bolt, frost shard (`only`) and soul
drain, the Shadowfiend's death bolt (`only`), and the retired Wail. Until the sprite quality pass (2026-12-09) each sat
in a soft glow and was inked by strokes round it; Raise Dead and the Wail were the last of the oldest kind (a haze over
a ground ring with five sticks of bone, eight wisps, ten clods and sparkle stars: 1,210 vertices); the Revenant's and
the Necromancer's fire were tongues stroked in three layers, spiky as grass; the Wraith's cloak a stroked sock; the
grave-ice a dart with fins; the phylactery a thin capsule. Each is now inked round its whole silhouette by a fattened
copy filled behind it, in flat tones lit from the upper left, with nothing soft under it:

- **What they are drawn with** (`Spirits`, `private[projectiles]`): `ghost` (one inked teardrop, its shade, and its
  light laid over it toward the key light and shorter), `inkTear` (a teardrop's ink, a fattened copy filled behind),
  `fire` (a tongue of fire the house fire's way in any colour: ink, deep, middle and light on one spine, one shape),
  `soul` (a little ghost with two eyes, for what drains souls), `soundArc` (an inked arc of sound, `)`, two tapered
  strokes), `tailDir`, `frameDir` (a direction of the frame on screen) and `litHeadingFrame` (a heading frame mirrored
  so its local -y faces the light, `Shafts.flipOf`'s rule). To light a teardrop across by its heading with
  `fillRibbonGradient`: its first run is the side (-dy, dx) of its tail (dx, dy), so for a tail straight behind the
  flight the first run is lit when `ndy * KEY_LIGHT_X - ndx * KEY_LIGHT_Y > 0` (got backwards twice: look at two headings).
- **The Wraith** (`drawWraithHood`): its teal hood one shape, round over the dark of its face and drawn up behind it to
  a point that flops, two cold slits of eyes; its cloak streaming back from under it, wavering, two tatters curling off
  its sides lit with its teal fire.
- **The Phantom**: her dagger point first, inked as one, its blade in two faces either side of its ridge (the one toward
  the light bright), sheathed in pale blue ghost-fire streaming back past its hilt, a glint running down its edge; her
  shadow haunt the white half-mask, its far side in shade, her fringe across it and her white plume, on the head of a
  cape of shadow streaming back, her eye glowing in it.
- **The Poltergeist** (`drawPoltergeistThrow`): its crockery by the projectile's id (a teacup, a plate, a book, a fork)
  bigger and inked as one, and the Poltergeist itself riding behind it, a little white sheet ghost with its tongue out
  and its blush, its face upright whichever way it goes.
- **The Banshee's tear**: one glassy teardrop, lit down the side toward the light and deep down the other, a pale heart,
  a hard shine; the echoes of her cry as bold inked arcs of sound behind it (`soundArc`), drops shaken off it.
- **The Shade**: a shadow of itself, one inked shape streaming back, lit violet on its upper left, two horned tufts; its
  grin inked by itself grown (three ribbons: the ink, the glowing lips, the dark of its mouth, where the ink and the
  lips were strokes round it), its teeth and its round lilac eyes. Its Shadow Bind drags a chain of shadow, three links
  flat and edge on by turns, each three fans (its ink, its lilac, the dark through it), a third cheaper than two strokes.
- **The Vampire's bats** (`drawBatSwarm`, a fan of three): a big bat on the hitbox and two little ones behind it (it was
  five a projectile), each facing us, a glossy round body, ears pink inside, red eyes, fangs and a drop of blood on the
  big one, crimson wings scalloped between three fingers and inked by their fan pushed out, the bones down them lit.
- **The Necromancer's Raise Dead** (`drawRaiseDead`, fixed to the ground: `_plain`): one of her dead clawing its way
  along through the earth, a skeleton side on and the right way up whichever way it goes, risen to its ribs out of a
  mound of churned earth lit on top over a grave glowing green, its skull glossy with green burning sockets and a
  chattering jaw, one arm reaching ahead and clawing, the other flung up behind, her green fire licking up round it,
  clods flung back. **Her death bolt**: the skull alight, one inked tongue of her green fire roaring back off its crown
  and a lick either side (`fire`), its sockets black and burning green, sparks and a breath of her purple.
- **The Revenant's helm**: inked as one, its steel lit and shaded, the ridge down its face, rust, rivets and a dent, its
  visor's slit burning cyan; its crown of soul-fire one inked tongue and two licks; the life it drains as drops of red
  drawn out along their way in to the slit.
- **The Lich**: its bony hand bigger, inked, out of a navy sleeve lit down one side and wavering, from a gold cuff, the
  life it leeches in drops of red; its grave-ice a faceted crystal (a lit face and a deep one) with two lesser crystals
  grown unevenly off its foot and leaning after it, a gold band carved with its rune, cold light down its heart, the
  cold it parts streaming off its foot, frost glittering; its phylactery a fat soul-gem in three facets in a gold cage
  under a gold crown, a soul turning in it, the souls it drinks little ghosts with two eyes each (`soul`) spiralling in.
- **The Shadowfiend's eye**: its wings inked by their fan pushed out and lit along their bones, the eye glossy, its pink
  iris ringed deep, its horns and its tail inked by fattened copies.
- **The Ghoul's head**: inked by fattened copies, glossy on its crown, its ragged black hair, its eye under a brow,
  drops of ichor. **The Reaper's scythe**: its swing a `Slashes.swoosh` with no ink in its violet (it was `smear`,
  `fillRibbonSmooth`, three times a hard ribbon's vertices), no ghost copies of its blade; its snath, collar and blade
  inked as one (the blade's ink the band pushed out, `SCY_INK`), dark steel deepening from a pale edge to its spine, the
  edge white, and the little red-eyed skull it wears at its head. **The Wail** (no thrower): a ghost wailing, its
  mouth wide open, its cry ringing out either side.

Each look's light was already registered with it (`glow` rows and `only`'s colours); the Shadow Bind keeps the Shade's.

**Measured** back to back (the old `Spirits`, `Undead`, `Necromancy` and `GLProjectileRenderers` compiled against the new
jar and put ahead of it on the classpath; `render_bench --types=` the eighteen, the shared ones as their own thrower's, 150 in
flight on the Meadow at `--at=60,16 --effects`, 4480x2404, alternated pairs after a 900-frame warm-up): at High (three pairs)
92.5 → 80.9 million fragments a frame (the depth pass 37.7 → 31.6, the wall-passers 9.8 → 4.2), frame building 3.69/3.51/3.58
→ 3.41/3.42/3.28 ms of CPU, the GPU's frame 13.55-13.61 → 13.42-13.67 ms; at Low (two pairs) 21.6 → 20.2 million fragments,
2.69/2.61 → 2.47/2.45 ms; 3.1 KB a frame allocated either way. Counted (a counting `DrawStream`, 150 of one look,
`--types=TYPE@Character`), every look writes fewer vertices and fewer indices than it did: all nineteen together 34% fewer
vertices and 35% fewer indices (Raise Dead 1,210 → 603 vertices an instance, the Wail 1,219 → 221, the bats 638 → 490, the
Necromancer's skull 543 → 396, the Revenant's helm 542 → 380, the scythe 450 → 285, the Banshee's tear 397 → 210; the Shadow
Bind 394 → 361 with its chain, the Phantom's blade 253 → 239 and the grave-ice 191 → 179 the tightest). Each look alone shades
fewer fragments of its own (150 in flight, the depth pass less its 25.6 million with nothing of it in flight, and the wall-passers'
pass): all nineteen 393 → 182 million, every one between 11% (the scythe) and 80% (the Wail) fewer. What keeps it there:
- **No soft glow under any of them**: a disc of glow two or three times a look's size was most of what each shaded.
- **Fire as one shape** (`Spirits.fire`): one tongue and two licks, each three or four ribbons on a spine, where seven tongues
  were each stroked in three layers.
- **Ink filled behind** (`Shafts.fillFat` for convex parts, a fan pushed out for wings and skulls, a fattened teardrop for every
  ghost): a stroke round an outline is twice the vertices.
- **Fewer things**: three bats a projectile, not five; two tatters, not three; no ghost copies of a blade.
- **A ring as three fans** (the chain's links): its ink, its colour and the dark through it, a third cheaper than two strokes.

Tried and thrown out, each for a reason worth keeping:
- **A round hood with a point stuck on it is a pufferfish**, its tatters spines: the hood is one teardrop, round over
  the face and drawn up to its point, and the cloak behind it long and wavering with two tatters, not three spikes.
- **A dagger's afterimages at the size a player sees it are pale blocks behind it**: sheathed in ghost-fire it is a
  ghost's blade.
- **Lesser crystals swept back off a shard either side are fins** (a rocket), and leaning forward either side wings (a
  jet): grown off its foot unevenly, one bigger, they are a crystal.
- **A tongue of fire stroked along a spine is a blade of grass or a spike**: a teardrop on one spine, three tones inside
  it, is fire, and one big one with two licks reads where seven little ones were a crown of spikes.
- **An arc of sound touching a tear's tail is a whale's flukes**: the arcs start clear of the tail.
- **A dark disc behind a white half-mask is a yin-yang**, or the moon: the dark is the head of the cape of shadow.
- **The Poltergeist small and close behind its teacup is hidden by it**: further back and bigger, its face carries it.
- **A sleeve as a teardrop with a lighter one inside it is a party hat**: lit down one side by the heading
  (`fillRibbonGradient`), wavering, it is cloth.

## Relics and songs: each its thrower's

`Relics` and `Songs` draw nineteen looks of eleven characters: the Mummy's curse (`CURSE`) and scarab (`SAND_SHOT@Mummy`),
Anubis's ankh (`DEATH_BOLT@Anubis`) and jackal (`CURSE@Anubis`), the Yokai's foxfire (`MYSTIC_BOLT`) and ofuda
(`BINDING_TALISMAN`), the Djinn's lamp (`MYSTIC_BOLT@Djinn`) and whirlwind (`WHIRLWIND`), the Runesmith's runestone, the
Alchemist's potion (`FIREBALL@Alchemist`) and acid flask; the Bard's song (`SONIC_WAVE`) and lullaby, the Musician's chord
(`SONIC_WAVE@Musician`) and charm, the Sphinx's riddle and charm, the Harpy's screech (`SONIC_WAVE_MED`) and the Banshee's
keening (`SONIC_WAVE_HEAVY`). Until the sprite quality pass (2026-12-09) each sat in a soft glow two or three times its size
and was inked by strokes round it; the Lullaby was the Bard's song again, the Whirlwind the Djinn's lamp again, and the
Musician's and the Sphinx's charms the Enchantress's heart (`only` rows of their own now, with their colours). Each is now
inked round its whole silhouette by a fattened copy filled behind it, in flat tones lit from the upper left with a hard
shine, and its sound drawn the cartoon way, with nothing soft under it:

- **The Mummy**: its death mask bigger and inked as one (crown, lappets, beard and face each `Shafts.fillFat`), the face one
  `fillFanShaded` lit high on its near cheek, the nemes banded in lapis (its far lappet in shade), the eyes burning jade, its
  curse's jade fire licking up either side of it (jade, so not the Necromancer's green); its scarab from above
  (`Spirits.litHeadingFrame`), its wing cases lifted off its abdomen, glossy teal to lapis rimmed in gold, its wings beating
  out from under them, two pairs of legs tucked, the gold rake of its head, inked sand streaming off.
- **Anubis**: the ankh chunky, its loop a ring (`ringPts`, one ribbon) and its arms and shaft flaring, inked, turning about
  its upright with its near half lit and its far half in shade (its back darker), lapis inlaid, a hard shine and a glint; the
  jackal's head snarling (its jaw snapping open on white fangs about its hinge), black inked twice (dark, then his gold rim),
  ears pricked, a scowling gold eye, his collar, violet-black smoke streaming off it as one `Spirits.ghost`.
- **The Yokai**: the foxfire a fox spirit of blue flame (`Spirits.fire`), two ears pricked up off its head, two sly slits of
  eyes and a red kitsune mark, two lesser flames after it; the ofuda bigger, inked as a ribbon pushed out, its paper lit down
  its near edge (`fillRibbonGradient`), a vermilion band across its top, its charm brushed bold, a square red seal.
- **The Djinn**: the lamp bigger and glossy (its body one `fillFanShaded`, lit toward the light on screen whichever way it
  faces), a ruby on its lid, its handle a ring; his smoke a plume narrowing to the spout and billowing into a cloud of three
  puffs in flat tones, inked as one; the **Whirlwind** a twister of the same smoke (`twisterPts`: stations up an S-sway,
  wide at its top), lit down its near side, its dark mouth at the top, three swirls wound round it travelling up it, wind
  whipping round it, gold sparkles going round (those behind first).
- **The Runesmith**: his tablet of dark blue slate (his sprite's), inked, bevelled (the bevels toward the light lit, whichever
  way up it has tumbled), cracked, its rune blazing cyan in two strokes (halo, white-hot heart).
- **The Alchemist**: the explosive potion a round flask with a short fat neck brimming with glowing orange (a lump sloshing,
  one `fillFanShaded`), corked, its fuse fizzing, a shine on the glass up toward the light; the acid flask an inked
  Erlenmeyer, the acid higher in it and lit at its surface, a skull and crossbones, fumes and drips.
- **The Bard**: his quaver glossy (`noteGlyph`'s heads `fillFanShaded`) and inked in his tunic's purple on a bolder stave;
  his **Lullaby** a pale blue quaver nodding on three slow lines of stave, a gold crescent moon rocking behind it
  (`moonPts`: `Glyphs.crescentPts`' shape from a table), Zs rising off it as it snores (`zee`: three strokes each), slower in all it does.
- **The Musician**: his chord's notes bigger and glossy, thumping on the beat (two inked arcs of the thump popping off them,
  `Spirits.soundArc`), the waveform inked without its old 12-wide glow; his charm (**Hypnotic Melody**) his marching snare,
  red with his white zigzag between silver rims (`drumPts`: one convex fan for its silhouette), a hot-pink spiral turning on
  its head, its sticks drumming by turns.
- **The Sphinx**: the Eye of Horus painted in lapis outlined in gold and inked (three tapered strokes a line), its almond
  ringed ink, gold, lapis, its spiral wider (it folded), the riddle ringing out behind in bold gold arcs; its charm a golden
  question mark banded in lapis like its headdress, inked, lit along its upper side, rocking.
- **The Harpy**: one razor feather point first (a broad vane and a narrow one, split, its bare quill behind), two shaken
  loose tumbling about it, the shriek ringing out behind in bold magenta arcs.
- **The Banshee**: her face screaming (an egg inked, lit, weeping blue), her white hair streaming back in one mass
  (`Spirits.ghost`) with strands drawn down it, the scream ringing off her either side in bold arcs.

Each type's light is registered with it (`glow` rows for the songs, which had none, and the whirlwind; the charms' `only` rows).

**Measured** back to back (the old `Relics`, `Songs` and `GLProjectileRenderers` compiled against the new jar and put ahead of
it on the classpath; `render_bench --types=` the nineteen, the shared ones as their own thrower's, 150 in flight on the Meadow
at `--at=60,16 --effects`, 4480x2404, alternated pairs after a 900-frame warm-up): at High (three pairs) 88.2 → 78.9 million
fragments a frame (the depth pass 37.6 → 30.6, the wall-passers 5.0 → 2.7), frame building 3.18/3.25/3.25 → 3.19/3.20/3.24 ms of
CPU, the GPU's frame 13.58/13.66/13.69 → 13.36/13.34/13.53 ms; at Low (three pairs) 21.1 → 20.0 million fragments,
2.47/2.53/2.72 → 2.37/2.41/2.60 ms; 3.0-3.3 KB a frame allocated either way. Counted (a counting `DrawStream`, 150 of one look,
`--types=TYPE@Character`), every look writes fewer vertices and fewer indices than it did: all nineteen together 23% fewer
vertices and 24% fewer indices (the Harpy's 427 → 256 vertices an instance, the Banshee's 544 → 362, the lullaby 484 → 332, the
foxfire 424 → 276, the scarab 448 → 334; the acid flask 314 → 311 and the potion 313 → 285, with 759 → 721 and 744 → 731
indices, the tightest, after their smoke's shaded puffs went flat). Each look alone shades fewer fragments of its own (150 in
flight, the depth pass less its 25.1 million with nothing in flight, and the wall-passers' pass): all nineteen 330 → 149
million, every one between 10% (the scarab, the jackal) and 92% (the Sphinx's charm, which was the heart in its glow) fewer.
What keeps it there:
- **No soft glow under any of them** (the heart's two charms shaded 36 million fragments of their own each; the drum and the
  question mark 7 and 3).
- **Ink filled behind** (`Shafts.fillFat` for convex parts, a ring's ribbon pushed out, a silhouette's fan, a fattened oval
  for a glass bulb): a stroke round an outline is twice the vertices.
- **Flat tones for smoke**: a puff a dark lump and a smaller lit one over it (`puff`), the lamp's cloud three flat puffs back
  to front; shaded fans (nine indices a point) put the potion, the flask and the lamp over their old indices at first.
- **Fewer things**: one feather and two loose ones, not three and two; one mass of hair with strands, not eight stroked locks;
  the drum's silhouette one convex fan of 18 points (`drumPts`) for its ink and one for its shell.
- **Shapes from tables, turned by one sine**: a note's head (`headPts`), the moon (`moonPts`), the drum's spiral, the twister's
  stations, the ofuda's rows, the scarab's wing cases and the eye's almond are worked out once and turned or swayed by a sum of
  angles; the jackal's crown once a frame, not three times; no waver on what is too small to show it (the lesser foxfires, the
  potion's brim). With them worked out by sines a point, the first build cost the render thread 0.02 to 0.07 ms (three pairs)
  more a frame than the old.

What they are drawn with: `Relics.fat` (`Shafts.fillFat` on the outline in `_gx`), `ringPts` (a ring as one ribbon: a loop,
a handle), `puff` (a lump of smoke in a cel's two flat tones, inked), `mote`; `Songs.note` (ink fattened behind, glossy
heads, a shine), `stave`/`staveLines`, `zee`, `feather`/`notch`, `drumPts`.

Tried and thrown out, each for a reason worth keeping:
- **A flame whose head is hidden behind what burns shows only its tail**, and a tail is a spike, a hat, a wing or a bib:
  tongues fanned round the mask's crown were a crown of jade spikes, one big one behind it a wizard's hat, one under its chin
  a bib. Only a tongue as wide as the mask's whole head would stand out round it (the rule *Ghosts and the undead* found
  for a skull), and that is a projectile half as big again; the tongues either side of it read best of what fits.
- **Fire streaming back off the eyes over the face is tears.**
- **A smooth teardrop of smoke is a balloon on a string**; a plume narrowing to the spout into a cloud of three puffs is smoke.
- **A twister is not a teardrop** (a balloon, a carrot) **nor a cone with puffs on its lip** (soft-serve ice cream): an
  S-swaying funnel, its open mouth at the top, dark swirls round it and wind whipping round it.
- **A round flask on a long neck is a magnifying glass** (or a lollipop): a short fat neck and a fuse make it a potion.
- **An arc of sound laid across a feather's back pokes out either side of it as fins**; three feathers splayed from one point
  are a rocket's, side by side a trident of darts, streaks behind them its exhaust. Keep the arcs behind the quill.
- **A fox's ears behind its flame vanish when its tail rises across them** (flying down the screen): drawn after the body then.
- A Scala tuple out of an `if` allocates every frame (as *Bolts and lightning* found): a table of offsets instead (`CLOUD_*`).

## Tethers, chains and beams: each its thrower's

`Tethers`, `Chains` and `Beams` draw thirty-seven looks: every pull on a limb, a rope or a chain, every restraint that
flies free, and every beam. Until the sprite quality pass (2026-12-09) the tethers were thin strokes in three layers
their whole length, the Griffin's leash a string of diamonds, the Death Knight's chain a violet band with dashes on it;
the restraints grey rings and loops in a haze, the Warden's for four characters (the Inquisitor's chain bolt and
shackles, the Sentinel's Suppress, the Puppeteer's primary); the lasers thin capsules in glowing bricks, the Photon's
Prism the Android's red laser; the rail slug a small dart shedding faint rings; the ice beam a thin snowflake in seven
soft puffs, the Spaceman's the Cryomancer's; Medusa's gaze a small almond in a ring of chips. Each is now its thrower's,
bolder, inked round its whole silhouette, in flat tones lit from the upper left, with nothing soft under it:

- **A limb is one band lit across** (`shadeTether`, `ShapeBatch.strokePolylineVarShaded`) over its ink, slack in flight
  and taut on a catch (*Pulls are tied to whoever is pulling*). **The tentacles** a third wider, a stripe of light down
  their back, their pale underside with a sucker at every point (a ring round a dark hollow; the Kraken's spotted
  white along its back), a fatter curl at the tip. **The Druid's vine** its stem lit across, a paler strand wound round
  it, inked thorns raked back, leaves with a lit half and a shaded half either side of the midrib (`leaf`), two leaves
  splayed off its head behind a bud; **the Thornweaver's** roses along it and one at its head (`rose`, her pink 0.86/0.30/
  0.54 lit 1/0.66/0.82, a swirl of petals turning in it). **The Treant's root** (`TETH_ROOT`, an `only` row: it was the
  Druid's vine) knobbly bark lit across, a groove twisting down it, eyes of knots, hair-roots raked back, moss on its back,
  three rootlets clawing open at its head and clenching on a catch. **The arms** lit across under their tufts (the tufts
  on the lit side in the light fur, the others in the dark), the Bear's paw glossy (`Venoms.gloss`) and his blue war paint across his forearm, the Gorilla's fingers
  one straight stroke each (bent at the knuckle they folded). **The Griffin's leash** a braided golden cord bound with
  real feathers (`feather`: a bare quill, two vanes widening to a rounded tip, one lit, a dark tip). **The Death Knight's
  chain** links of spectral steel (`chainLinks`: flat a ring of three fans, on edge a bar), two souls drifting back along
  it to him (`Spirits.soul`), the hook inked filled behind (`fillFat`, a stroke round each span was twice the vertices),
  made fast to a skull whose sockets burn. **The Chameleon's tongue** glossy across with a groove and a wet shine, its pad
  one shaded fan. **The Mummy's bandage** wider, its face lit across, wrapped across where its face shows, jade glints of
  its curse running out along it, its end frayed into three tails cracking a star (`Bites.burst`) over its first three
  cells, and wrapped round a catch. **The Shark's surge** lit across, a crest of foam along its lit side.
- **Ropes and chains** (`Chains`): the rope lit across with the lay of its strands slanting over it; the Pirate's
  grappling hook bigger, its tines arcs of six points (four folded); the Gladiator's lasso bolder, lit along its far rim;
  the Puppeteer's strings without the haze of violet round each (most of what they shaded), a violet glint running out
  along each; the Chef's hook on a chain of links (`chainLinks`).
- **What flies free** (`restraint`): **the Warden's manacle** a ring as one band (`ring`: its ink, its iron, its light
  along its upper left) tumbling, his gold lock plate with its keyhole (`lockPlate`), four links of chain swinging behind
  (`link`); **his padlock** gold and inked in a ring of eight links spinning round it in the ground plane, those behind
  drawn before it and those in front after. **The Inquisitor's chain bolt** (`CHN_CROSS`, an `only` row) the gold cross off
  his rosary, rocking, a ruby where its arms cross, holy lightning crackling off it, on its chain; **his shackles**
  (`CHN_IRONS`) two irons rimmed in his gold on a short chain, whirling round each other in the ground plane: one for each of
  the two they catch. **The Sentinel's Suppress** (`CHN_HEX`, an `only` row) a lock of his shield's light: a hexagon glowing
  at its heart, six small ones orbiting it on a ring of light. **The Puppeteer's chain bolt** (`CHN_PUPPET`) her wooden
  soldier flung tumbling, blue coat, gold buttons and epaulettes, painted face under a shako, limbs flailing, strings
  trailing loose; **her Marionette** (`CHN_CONTROL`) her control cross of pale wood turning over its catch, four strings
  hanging off it to little gold hooks, the thread back to her.
- **The lasers** (`laserBolt`) are an inked capsule (`capsulePts`: a round head, nearly as wide for most of its length, drawn
  to a point; a teardrop narrowed too soon and was a dart), its colour deepening to its tail, a pale core and a white-hot
  one down it, a four-pointed flare on its head and streaks of its speed either side; each its thrower's mark: the
  Android's red with a ring of force running back down it, his ion shot with lightning crackling round its head
  (`BOLT_ION`), the Sentinel's teal turning a hexagon of his shield's light round its head (`BOLT_HEX`), the Photon's white
  gold splitting into a rainbow behind it (`BOLT_PRISM`) and his Prism's three a colour of the rainbow each by which they
  are (`BOLT_SPECTRUM`, an `only` row: it was the Android's laser), the Cyclops's fat searing beam with rings of heat and
  flames licking back off it (`Spirits.fire`).
- **The Railgunner's railgun** a slug inked as one driven down a rail of light that runs straight back off it, coils of
  force widening behind it (one band each, where a ring was fourteen strokes) and sparks jumping off the rail; **his
  sniper's beam** a needle on a hairline of light, a scope's glint flashing on its point.
- **The Cryomancer's ice beam** a big snowflake turning in the ground plane (each arm inked, lit on its upper half, two
  branches and a white core; a faceted hexagon at its heart; a flare), on a beam of frost narrowing behind it, crystals
  of ice left glittering; **the Spaceman's** (`drawFreezeRay`, an `only` row) his ray gun's freeze ray, an inked cyan bolt with
  rings of frost rippling back down it as his zap's do and a small snowflake on its head.
- **Medusa's gaze** one of her eyes, an inked almond, lids of her green skin, a golden iris with a black slit, blinking under
  a scowling brow, three of her snakes rearing up off it in an S, wedge heads turned out, tongues flicking; **Petrify** the
  eye turning to stone (grey lids cracked, stone snakes, a lime iris), chips of stone breaking away. **The blood siphon**
  (retired) three inked arms of blood spiralling into a dark core.

Each type's look and its light are registered together (`glow` rows and `only`'s colours: the Android's red, the Photon's
white gold, the Sentinel's teal, the Cyclops's orange, the Railgunner's blue, the Cryomancer's frost, the Spaceman's cyan,
Medusa's gold and Petrify's lime, the Warden's steel and gold, the Inquisitor's gold, the Sentinel's cyan, the puppet's
blue), so the ground and the embers are lit in the look's colour; `ProjectileLookTest` holds the four shared types
(`aSharedBeamOrRestraintIsDrawnAsEachThrowersOwn`) and the Treant's root.

**Measured** back to back (the old `Tethers`, `Chains`, `Beams` and `GLProjectileRenderers` compiled against the new jar and
put ahead of it on the classpath; `render_bench --types=` the twenty-eight types, each thrown by each of its throwers in turn,
150 in flight on the Meadow at `--at=60,16 --effects`, 4480x2404, alternated pairs after a 900-frame warm-up): at High (three
pairs) 83.3 → 77.4 million fragments a frame (the depth pass 38.1 → 32.2, the wall-passers 0.24 → 0.19), frame building
3.27/3.29/3.40 → 3.23/3.40/3.35 ms of CPU, the GPU's frame 13.40-13.47 → 13.32-13.47 ms; at Low (three pairs) 20.5 → 19.8
million fragments, 2.81/2.86/3.04 → 2.66/2.78/2.78 ms, the GPU 11.61-12.03 → 11.51-11.77 ms; 2.7-2.8 KB a frame allocated
either way. Counted (a counting `DrawStream`, 150 of one look, `--types=TYPE@Character`), no look writes more vertices than
it did and every one fewer indices: all thirty-seven together 38% fewer vertices and 33% fewer indices (the Warden's padlock
1,106 → 350 vertices an instance, the meat hook 802 → 395, the Bear's arm 736 → 462, the Android's laser 297 → 157, the
tentacle 695 → 601; the Treant's root as many as the vine it was, 325, the Death Knight's chain 477 → 470 and the Griffin's
leash 478 → 472 the tightest). By look (150 in flight, the depth pass less its 25.1 million with nothing in flight), all
thirty-seven shade 487 → 261 million fragments of their own (−46%), the beams and the restraints 21% (the railgun) to 82%
fewer each; **but the limbs drawn bolder shade more of their own**: the tentacles 8.2 → 11.0 million (+34%), the vines and
the root +22 to +26%, the Griffin's leash +28%, the tongue +23%, the bandage +13% (a limb's fragments go with its width:
what to watch). What keeps it there:
- **No soft glow under any of them**: a laser's three soft strokes and its soft oval, the frost comet's seven soft puffs, a
  restraint's haze and the strings' violet haze were most of what each shaded. The bloom lights a beam.
- **A limb is two bands** (its ink, and its body lit across) where it was three or four strokes its whole length, its
  details at every second or third point, the vine's strand laid on every other point.
- **Ink filled behind** (`Shafts.fillFat`, a ring's fans, the death hook's spans): a stroke round each part is twice the vertices.
- **Shapes from tables**: a bolt's capsule (16 points), an eye's almond, a feather's outline, the siphon's spiral.

Tried and thrown out, each for a reason worth keeping:
- **A limb lit as a gradient from a pale lit edge is washed out**: its lit side is its own colour a little lifted, its
  shade a half of it, and a thin stripe of light down its back; the pale underside is narrower than a third of it.
- **Feathers pointed at both ends strung on a cord are diamonds**, then paddles: a feather has a bare quill and vanes
  widening to a rounded tip, a dark tip.
- **Links as round discs with a hole are beads** (or buttons with eyes): a link is half again as long as it is wide.
- **A blossom on a root is a spot**, and knots near its head are eyes: the root's knots stay back from its head.
- **A beam's flare bigger than the bolt is a star with a tail**: the flare is under the bolt's width.
- **Snakes standing straight up off an eye with round heads are antennae**, and on stone a snail's: an S, a wedge head
  turned out, a tongue.
- **A tether of three points bowed as wide as a limb folds** (`[FOLDED]` at every launch): a short one is laid straight.

## Lobbed, slams and booms: each its thrower's

`Lobbed`, `AoeRings` and `Booms` draw forty-four looks: thirteen lobbed types and the grenade's three throwers' own,
twenty-one slams and five throwers' own, and the sonic boom two ways. Until the sprite quality pass (2026-12-09) the
grenade was one grey disc for four characters (and the cluster bomb and the napalm strike the same disc), bouncing up
and down over a pulsing target ring in a soft halo, three ghosts of itself and sparkle stars round it; the lobbed
hammer and spade were pale parts each stroked round on its own, spinning flat in the ground plane; the mud and the ink
plain balls; the Avalanche's crush a flat blue diamond; and every slam the same pale ring of three bands over a soft
scorch, told apart by its colour alone (*The last of the hazes* left them so). Each is now its thrower's, inked round its
whole silhouette in flat tones lit from the upper left with a hard shine, with nothing soft under it:

- **One arc over its reach** (`drawLob`): what is lobbed rises off the hand (`HAND`, ten units up) and comes down on its
  shadow at the end of its reach, `u` of the way through it (`_lifePct`) at `HAND·(1−u) + peak·4u(1−u)` (the peak 1.7
  units a cell of reach, 14 to 28, a heavy thing's a little over half that); a swing of a few cells (the spade, the
  hammer's primary) is a hop. **The shadow is the hitbox**, on the ground where it was, smaller and fainter the higher the
  thing is, so where it lands is read off the ground; a bomb's carries a drop zone, a ring in its colour closing in as it
  comes down. The arc it came along is swept behind it, one pale tapered stroke through five points of its own path. It
  tumbles the way it flies (a bomb rocks, heavy), drawn on screen in `Glyphs`' frame, the side toward the light lit
  whichever way it has turned. Lobbed types stay in `_plain` (no launch stretch, no poof), and a bomb comes down whole
  on its shadow (its burn-out held at 0.8) where a weapon burns out as a shot does.
- **The grenade four ways**: the Soldier's frag (`LOB_FRAG`, the type's own look) a ribbed egg of olive drab, its grooves
  in a grid, a steel fuse with its spoon down its side and its pull ring swinging off it, a wisp of the fuse's smoke; the
  Bombardier's comic bomb (`LOB_BOMB`, an `only` row) black and glossy, glaring the way it goes out of two white eyes under
  a scowl, its fuse curling out of its collar fizzing and burning shorter as it flies; the Railgunner's EMP charge
  (`LOB_EMP`) a gunmetal drum with a window of his blue light round its middle and copper coils, arcs crackling off it;
  the Pirate's cannonball (`LOB_CANNON`) pitted black iron in the powder smoke it was fired in, burning powder spitting
  off it. **The cluster bomb** is the Bombardier's bomb with two bomblets strapped to it by a red strap, each fizzing;
  **the napalm strike** the Pilot's finned bomb, olive with a red nose and hot-rod flames painted down its side, its
  arming vane spinning, its nose following its arc down.
- **The Plague Doctor's blight bomb** a stoppered bottle of yellow-green pus, a dirty rag tied round its neck, the plague's
  red cross daubed on it, bubbles rising, flies buzzing round it in figure eights and a wisp of blight off its cork; **the
  Mudslinger's mud** a wobbling wet glob with a lily pad on its crown (a pink bud on it), duckweed, drops flung off;
  **the Kraken's ink** a glossy navy-black glob with one of his white-spotted tentacles rising out of it and curling
  back; **the Avalanche's crush** a great boulder of blue ice rolling (in planes, as `Heavies`' boulders are: an ink ring,
  a shade ring, its body, its lit top plane), a heavy cap of snow on its crown whichever way it has rolled, icicles under
  it, snow shaken off and chips of ice falling.
- **The weapons**: the Gravedigger's spade swung in a swoosh of his grave-light green (`Slashes.swoosh` in the screen's
  plane), its iron blade lit on the face toward the light with a clod of grave-earth stuck to it, clods falling off; the
  Blacksmith's forge hammer in a forge-orange swoosh, its striking face still glowing, sparks flying off it, and his
  primary's swing a clang (`Bites.burst`) over the end of its reach; the Minotaur's horn flung end over end, ivory
  darkening to its point, his gold band round its root, dust shaken off. The retired spiked mine and frost crystal are
  inked too.
- **A slam is a cartoon shockwave** (`drawSlam`), drawn so that any moment of it is the moment, since a match sees it for
  a frame or two before its blast takes over: the ground cracked open in a star of seven (glowing where something shines
  out of the cracks: `glow`, the Golem's rune cyan, lava, Anubis's gold), a dark pit at its heart and a burst of the
  moment over it beating (`Bites.burst`), and a bold inked ring racing out over the ground (two ribbons from the unit
  circle's table: its ink, then its band white-hot along its front into its colour), solid over most of its wave; dust
  thrown up off its front in inked puffs; and what it throws off, by `kind`: rubble (`AOE_QUAKE`, `AOE_SAND`), tongues of
  the house fire round its front (`AOE_FIRE`, `Spirits.fire`), a ring of sound before it and arcs of it racing out
  (`AOE_SONIC`, `Spirits.soundArc`), the ring falling in to a hole as motes or souls are drawn in (`AOE_VOID`,
  `AOE_SOUL`, `Spirits.soul`), roots bursting up thorned with a leaf or a rose (`AOE_NATURE`), spikes of ice (`AOE_FROST`),
  claw marks raked round it in threes (`AOE_CLAW`), lightning out to its front (`AOE_SHOCK`), cards and coins flung up
  (`AOE_LUCK`), an axe's cuts whirling round (`AOE_SPIN`, `Slashes.swoosh` in the ground plane), nanites spiralling out
  (`AOE_SWARM`). What stands up (roots, spikes) is drawn in two halves, the far half before the ring and the near after.
  **Each slam is its thrower's**: the Tremor Slam the Golem's quake in stone with his rune glowing in its cracks (the
  type's own), the Banshee's a wail in her silver-lilac, the Shadowfiend's the dark falling in to a hole in its magenta,
  the Nanoswarm's its nanites, the Harpy's a shriek in her magenta (`only` rows); the Seismic Root the Earthshaker's earth
  and Anubis's sand with gold in its cracks (an `only` row); the rest one each, the Magma Knight's lava, the Pyromancer's
  fire, the Avalanche's and the Cryomancer's ice, the Wolf's and the Shapeshifter's howl and roar, the Graviton's violet
  push, the Necromancer's souls, the Cyborg's and the Jellyfish's lightning, the Berserker's axe, the Bear's and Fenrir's
  claws, the Gambler's luck, the Treant's roots, the Thornweaver's roses, the Crusader's gold, the Beetle's earth.
- **The sonic boom** two ways, each over a burst of the boom beating behind it and two rings of it rippling out over the
  ground (each one ribbon, inked): the Bard's lyre, its gold arms inked in his tunic's purple, four strings ringing, his
  ribbon streaming, notes shaken loose; the Musician's hot-pink pick with its black bolt, flipping and thumping to the
  beat, its burst pink and cyan by turns, sparks off it.

Each type's look and its light are registered together (`glow` rows, `only`'s colours: a light for each, where all but the
booms had the thrower's random one), so the ground and the embers are lit in the look's colour; `ProjectileLookTest` holds the
grenade's four, the Tremor Slam's five and the Seismic Root's two to a look and a light of their own
(`aSharedLobOrSlamIsDrawnAsEachThrowersOwn`).

**Measured** back to back (the old `Lobbed`, `AoeRings`, `Booms`, `Silhouettes` and `GLProjectileRenderers` compiled
against the new jar and put ahead of it on the classpath; `render_bench --types=`, each type thrown by each of its throwers
in turn, 150 in flight on the Meadow at `--at=60,16 --effects`, 4480x2404, alternated pairs after a 900-frame warm-up; the
slams in a group of their own, since the bench never retires a slam and they would swamp the rest). **The lobbed and the
booms** (and the railgun and the sniper's beam, through `Silhouettes`): at High (three pairs) 113.9 → 89.4 million fragments
a frame (the depth pass 59.0 → 34.4), frame building 3.67/3.74/3.73 → 3.65/3.60/3.60 ms of CPU, the GPU's frame
14.36-14.38 → 13.83-13.85 ms; at Low (two pairs) 24.1 → 21.1 million, 3.26/3.27 → 3.13/3.08 ms; 3.3 KB a frame allocated
either way. **The slams**: at High (three pairs) 100.2 → 83.2 million (the depth pass 55.1 → 38.0), 3.50/3.64/3.68 →
3.43/3.65/3.54 ms, the GPU's frame 13.60-13.94 either way; at Low (two pairs) 22.5 → 20.5 million, 3.15/3.12 → 3.00/3.18
ms. Counted (a counting `DrawStream`, 150 of one look, `--types=TYPE@Character`), every look writes fewer vertices and
fewer indices than it did: all forty-eight measured together 41% fewer vertices and 40% fewer indices (a slam 788 → 377
vertices an instance, the Wolf's howl 1,146 → 421, the hammer thrown 475 → 247, the grenade 594 → 388; the cluster bomb
590 → 539 and the Magma Knight's eruption 933 → 832 the tightest, after a bomblet's spark became one glint and the fire
four tongues). Each look alone shades fewer fragments of its own (150 in flight, the depth pass less its 25.1 million with
nothing in flight): all of them 1,513 → 540 million (−64%), each between 27% (the Bard's lyre) and 79% (the retired mine)
fewer, the Avalanche's boulder 116 → 26; but the railgun 7.9 → 8.1 (+1.6%: a fattened copy filled behind shades the part's
area again where a stroke shaded a band, for 5% fewer vertices and 8% fewer indices).

What keeps it there:
- **No soft glow, no ghosts, no sparkle stars**: the lob's halo, its three afterimages and its three sparkles, and the
  slam's soft scorch and its soft glow, were most of what each shaded.
- **A ring is a ribbon from the unit circle's table** (its ink and its band two ribbons, where three stroked ovals were
  three bands each), at twenty-four stations.
- **Ink filled behind** (`Shafts.fillFat` for every convex part, a disc or a fan pushed out for a ball or a glob), and
  `Silhouettes.drawPartsDirUnion` the same now.

Tried and thrown out, each for a reason worth keeping:
- **A glob with a drip hanging off its foot is a maraca** (or a microphone, a lollipop): drops flung off behind it say
  wet without a handle.
- **A tentacle drawn behind a glob shows only its tip, a fuse**: it rises out of the ink in front, spotted, and curls
  back over it.
- **A slam's ring faded over its wave is a ghost of a ring at whichever moment a match catches it**: it holds solid over
  most of its wave and goes only at the end.
- **Fire licks round a hole are a crown of spikes** (the Necromancer's): her souls drawn in say it.
- **A lob arcing as high as a cell's height is out of its cell**: the peak is 1.7 units a cell of reach, at most 28, a
  heavy thing's half of that.

## Every flier is lively (2026-11-13)

`GLProjectileRenderers.draw` gives everything that flies free a cartoon's motion, whatever its
renderer draws, through `ShapeBatch.setStretchAbout` (a stretch along the heading and across it,
about the hitbox, applied in `vertex` like `setScaleAbout`):

- **A launch.** Over its first 2.2 cells (or 40% of a shorter reach) it grows out of nothing, past
  its size (55% → 125% → 100%) and is drawn out a third along its flight, easing off; and it leaves
  a burst (`powStar`, an inked nine-pointed star in its glow colour) where it was thrown from, out
  and gone over the same distance.
- **Never still.** After that it breathes 5% along its flight, squashing across to keep its area.
- **Larger.** `LIVELY_SIZE`, 1.08 of what was authored.
- **A smack and a poof.** What strikes terrain throws a `powStar` off the face (in place of a soft
  flash) with its ring and chips; what runs out of range goes out in a `poof` of four inked lobes.

`_plain` lists the types drawn as they are: the slams, what is fixed to the ground (lightning's
channels, the fissure, the geyser, the grasping dead, the tidal wave, the tornado and black hole),
what is tied to its thrower (tethers, chains), and what is lobbed on an arc of its own over a ground
shadow, all of which a stretch about the hitbox would drag across the ground. A new type of those
kinds goes in it. A projectile already being scaled (one sinking into what stopped it) is left alone
too (`sb.transformed`).

The gallery's sheets go through `draw`, so they show this; `--launch=NAMES` draws a launch, a third
of a cell further in each cell. Measured against the commit before these passes (16 mixed types, 150
in flight): 101.8 → 102.7 million fragments a frame (the size gives back what the redraws saved),
frame build 3.4–3.7 → 3.5–4.0 ms CPU, 5 KB a frame allocated either way, no GC.

## A cut is a blade of light (2026-11-14)

The slashes were the plainest things left: the Crescent Cut and Reap each a thin crescent in one
tone with a pale edge and a few streaks behind it, every claw mark three hairlines 29 units long and
4 wide beside a 48-unit player (and a swing strikes 3.7 cells either side of itself:
design/characters.md, *A melee swing strikes wide*), and every swung blade a small weapon tumbling
in a grey band at two fifths alpha. `Slashes` is one way of drawing a cut, and all of them are drawn
with it:

- **A cut is a band with a leading edge and a trailing one**, laid out as `fillRibbon` wants it:
  `fang` lays a crescent across the way it flies, `sliver` a claw mark along a spine, `comma` the
  swoosh behind a point turning in the ground plane. `paint` draws any of them, back to front: the
  smear it leaves (full where the blade is, nothing where it ends), its ink, its body from its colour
  at the leading edge to a deep one at its back, a hot band over the leading quarter or so, thinner
  toward the horns, and the edge in white. The shading across it is one primitive,
  `ShapeBatch.fillRibbonGradient`.
- **The Crescent Cut** (`drawSwordWave`) is as wide as it strikes still, nearly twice as deep, and
  held 10 units off the ground over its own shadow. It is swung open from one horn over its first
  sixth. Since the sprite quality pass (2026-12-09) it is painted by `cut`, not `paint`: the blade is
  smooth and inked round as one (its band fattened and filled behind it, past each horn too), white-hot
  along its leading edge and deepening to indigo at its back, and its five tongues are light alone,
  streaming back off that smooth back in its colour and fading to nothing, each flickering in its own
  time; a glint (`Shafts.glint`) runs along its edge; each horn peels the air back and scores the
  ground, briefly; two arcs of cut air hang behind it; and seven petals of cherry blossom turn over
  through its wake, each inked by a fattened copy filled behind it.
- **Reap** (`drawReap`) is the same blade in the Reaper's violet, deepest toward its heel, its
  tongues longer (ghost-fire), dragging four souls behind it, each a pale teardrop with its eyes.
- **Claw marks** (`Bites.clawRake`) are 1.65 times the size they were authored at and wider for
  their length, a cut each: the claw's colour deepening to its back, white-hot along its leading
  edge, the middle one of three the longest. They are spaced so that none lies on the next. Since the
  sprite quality pass (2026-12-09) they paint themselves (`clawBand`: three ribbons, their ink a band
  fattened behind them, no smear, the claw that cuts each at its head: *Kicks, claws, bites and stings*),
  not with `paint`, whose stroked outline folded on a short claw (`[FOLDED]`).
- **A swung blade turns in a wheel of its own cuts** (`Blades.bladeSpinner`, for every kind with an
  edge: not the femur or the playing card): a swoosh swept 2.9 radians round behind the point that
  leads it and a smaller one behind its butt, in a colour the registry gives it (`cut =`: the katana's
  blue, the Berserker's axe orange and the Barbarian's crimson, the Gladiator's gold, the Skeleton
  King's corpse green, the Chef's cleaver cream, the Crusader's red) or the weapon's own (holy gold,
  the cursed red, the Revenant's cyan, the Death Knight's violet). The throwing stars have two,
  opposite one another (steel blue, the Assassin's violet, the Rogue's toxic green); the femur and the
  cards one, faint and uninked. Each is `Slashes.swoosh`: the comma in three bands (its ink a fattened
  copy filled behind it and thinning out toward its tail, its body, a hot band white at its rim) where
  `paint` lays five, its arc turned by one sine a station and its depth read from a table.
- **The scythe's swing** is `Slashes.smear`: the swoosh with no ink, fading in from nothing, since
  its own blade is already the biggest thing on it.

Tried and thrown out on the way, each for a reason worth keeping:
- **Every other station of the trailing edge drawn back is a saw**, or a seismograph: a torn edge is
  tongues (`TONGUE`: six stations each, drawn out to a point at the middle and hollow either side),
  of uneven lengths.
- **A streak of one width off each horn is a post.** Flying up or down the screen the two of them
  stood either side of the blade like a goal. They are wedges drawn to a point (`peel`), short, and
  leaning in toward the middle of the wake.
- **An inked swoosh in the steel's own colour is a second blade**: every sword came out a sickle. In
  a colour of its own it is a cut. With no ink and at part alpha (`smear`) it is as faint as the band
  it replaced.
- **A cut flying ahead of a tumbling weapon is a pair of bat wings on it**: the weapon covers its
  middle, and its horns stick out either side.
- **A cut's hot band wider than a third of it makes the whole thing white**, a leaf or a feather;
  the colour has to be most of what shows.
- **A torn back inked round its tongues is a comb**, and flying up the screen, with a streak off each
  horn, a jellyfish: the Crescent Cut and Reap ink only their smooth blade, and their tongues are
  light behind it, fading out (2026-12-09). The streaks off the horns are half as long as they were.

Measured back to back (the old renderers compiled against the new jar and put ahead of it on the
classpath; `render_bench --types=` the 21 types, 150 in flight on the Meadow at `--at=60,16`,
4480x2404, High, three interleaved pairs after a 900-frame warm-up): 99.4 → 104.5 million fragments a
frame (the depth pass 47.0 → 51.5, the wall-passers 0.9 → 1.5), which is the cuts being bigger; frame
building 2.2–4.4 → 2.4–5.3 ms of CPU (the bench's two levels, either build on either), 4.9–5.8 KB a
frame allocated either way, no GC. The whole gallery under `GRIDGAME_POLYCHECK=1` names nothing in
them, and they were looked at in sixteen headings (`--compass=`) and from the throw (`--launch=`).

## Electricity is fixed to the ground

A bolt's channel stays where it was drawn. Its kinks are keyed on points fixed to the ground
along the flight line (`along = x·ux + y·uy`), so as the head flies on it carves the channel
and leaves it standing behind it, fading. A kink every other node alternates sides by an uneven
amount (`kink`: the lightning-bolt zigzag, never more than ~55° off the line, so no mitre
folds), the nodes between are knocked aside by a crackle re-struck twenty times a second, forks
flash off it forward and out, and the head is a ball of light with arcs crackling all round it.
Thunder Strike is a storm cloud rolling over the target spot and striking it fifteen times a
second, onto the hitbox.

Since the sprite quality pass (2026-12-09) the channel is a cartoon bolt: three mitred bands (ink in
the bolt's own colour pulled toward indigo, the colour, a white-hot core), thick at the head and
drawn down to a point where it has been, solid for most of its length and fading only over its last
stretch, its core flaring every fourth strike; a barb of light jumps off a corner or two of the
zigzag, out the way it bends; forks are kinked once and inked, drawn before the channel so its ink
covers their roots; sparks are little bent strokes flung off it. The head says whose it is
(`lightningBolt(r, g, b, heavy, style)`): the Stormcaller's (`ZAP_STORM`, yellow) a burst of six
jagged spikes struck anew with the channel, inked round a white-hot heart; Tesla's (`ZAP_TESLA`,
arc blue: his lightning, chain lightning and fork, and the retired Tesla coil) a plasma globe,
violet inside, its filaments struck anew; the Chronomancer's (`ZAP_CLOCK`, gold) a clock face with
its hands spinning. Thunder Strike's cloud is the union of seven puffs worked out once as a radius
for each of 36 rays (`CLOUD_R`), inked and fanned as one shape, lit toward its top and from under
by its strike, scowling (eyes under heavy brows), rain falling from it; where its bolt lands a
burst lies on the ground. The old wide glow stroke under the channel is gone (it was the fold
`GRIDGAME_POLYCHECK` named, and a haze); the bloom lights a bolt.

The bolt it replaced was a zigzag built relative to the head and re-rolled whole every three
frames, with kinks up to 23px either side of segments 7px long: a sawtooth stick carried along
by the head, jumping to a new shape twenty times a second, every hairpin mitred into a needle,
three prongs out ahead of the head like the legs of a bug. Two tries on the way that don't work:
a smooth meander is a worm, and kinks small beside the stroke's width are a noodle.

**17 pattern factories** (configurable colour + size, most also taking a `kind`):
- `energyBolt(r, g, b, size, style)` — a ball of something (see *Orbs* above). `style` picks
  what, named by the `ORB_*` constants: `ORB_FIRE` (a fireball), `ORB_FLAMBE` (the Chef's, blue
  at its heart), `ORB_MAGMA` (rock in fire), `ORB_EMBER` (a live coal), `ORB_PHOENIX` (a bird of
  flame), `ORB_METEOR` (a stone in gold fire), `ORB_SPIRIT` (a little ghost), `ORB_COIL` (the death
  coil), `ORB_ORBIT` (an eclipse in its orbit), `ORB_RUNE` (an orb in a magic circle),
  `ORB_HEART` (a charm), `ORB_ASTRAL` (a faceted star), `ORB_TOXIC` (a glob of poison),
  `ORB_SPORE` (a puff of spores), `ORB_MUD` (wet mud, with no light at all), `ORB_SWARM`
  (nanites round a chip), `ORB_WATER`, `ORB_SNOW`, and `ORB_PLAIN` (the bare lit orb, which no
  type draws now). (`ORB_SAND` and `ORB_SHOCK` went with the Sandstorm's, the Mummy's and the
  Jellyfish's orbs.) Inner detail is invisible at the size a projectile is displayed: what tells
  one from another is its silhouette and its few big tones. The old rune ring, drawn inside a
  disc, and cloud lobes in the body's own colour behind an inked ellipse were four bolts each,
  all reading as featureless eggs.
- `laserBolt(kind, …)` — blaster bolt: an inked capsule of light, round at the hitbox and drawn to a
  point behind (`capsulePts`), a white-hot core down it and a flare on its head (*Tethers, chains and
  beams*). Kinds: a ring of force running back down it (`BOLT_LASER`), lightning round its head
  (`BOLT_ION`), a hexagon of the Sentinel's light (`BOLT_HEX`), its light splitting into a rainbow
  behind it (`BOLT_PRISM`), a colour of the rainbow each (`BOLT_SPECTRUM`), rings of heat and flames
  off it (`BOLT_EYE`).
- `railSlug(…, sniper)` — the Railgunner's slug driven down a rail of light, coils of force widening
  behind it and sparks off the rail; `sniper`, a needle on a hairline of light with a scope's glint.
- `siphonVortex(kind, …)` — the retired blood siphon as a travelling whirlpool, three inked arms of
  blood spiralling *into* a dark core. (The life and soul drains it also drew are the Revenant's helm
  and the Lich's phylactery now.)
- `tether(kind, …)` — a pull tied back to its thrower (see *Pulls are tied to whoever is
  pulling*): the tentacle (and the Kraken's), the vine (and the Thornweaver's in flower, and the
  Treant's root, `TETH_ROOT`), the Bear's and the Gorilla's arms, the Griffin's leash of feathers to its talons, the death hook on a
  chain, the Chameleon's tongue, the Mummy's bandage, the Shark on its surge.
- `gorgonEye(petrify)` — Medusa's gaze as one of her eyes, golden with a slit pupil, blinking, three
  of her snakes rearing off it; `petrify` the eye turning to stone, chips breaking away.
- `bladeSpinner(kind, …, cut)` — a thrown weapon tumbling, each its thrower's (`WPN_*`: the
  Berserker's axe, the Barbarian's labrys, the Gladiator's, the Skeleton King's jawbone axe and femur,
  the katana, the Paladin's and the Crusader's swords, the cleaver, the Dullahan's falchion, the
  runeblade, three cards: *Blades, rockets and boulders*). Sells the rotation with the cuts its edge
  leaves round it (*A cut is a blade of light*; a faint uninked swoosh for the femur and the cards) and
  its bevels flashing as they turn to the light, never ghosts of the shape or a haze.
- `flyingShaft(kind, …)` — shaft flying point-first, a `SHF_*` kind each its thrower's (the
  arrows, the spears, the dart, the kunai, the bronze feather, the thorns, the shards, the void
  lance: *Arrows, darts, the spear and rounds*).
- `shuriken(r, g, b, size, cut, kind)` — four-bladed throwing star, one blade stamped at exact
  quarter turns, each in two faces either side of its ridge lit by how they have turned, a corded hub
  with a hole (`STAR_ROGUE`, `STAR_TOXIC` dripping, `STAR_ASSASSIN` hooked with a red ribbon). Spin
  reads from two cuts swept round the blade tips and the light going round the faces; nothing is drawn
  on a radius out from the hub.
- `lobbed(kind, …)` — what is thrown on an arc, each its thrower's (`LOB_*`: the frag grenade, the comic bomb
  and its cluster, the EMP charge, the cannonball, the napalm bomb, the blight bottle, mud, ink, the ice boulder,
  the spade, the forge hammer, the horn, the retired mine and crystal), rising off the hand and coming down on its
  shadow at the end of its reach (*Lobbed, slams and booms*).
- `aoeRing(kind, …, glow, dust)` — a ground slam as a cartoon shockwave: cracks, a burst at its heart, a bold
  inked ring racing out, dust thrown up, and what its `kind` throws off (`AOE_*`: rubble, fire, rings of sound, the
  dark falling in, roots, spikes of ice, claw marks, lightning, cards and coins, an axe's cuts, souls, nanites,
  sand); `glow` what shines out of its cracks (*Lobbed, slams and booms*).
- `chainProj(kind, …)` — thrown restraint: a pull on a rope or a chain all the way back to the
  thrower's hand — a grappling hook (`CHN_ROPE`), a lasso (`CHN_LASSO`), puppet strings
  (`CHN_STRING`), a butcher's hook on a chain (`CHN_HOOK`); and what flies free, each its thrower's:
  the Warden's manacle trailing its chain (`CHN_SHACKLE`) and his padlock in a ring of links
  (`CHN_LOCK`), the Inquisitor's cross on its chain crackling (`CHN_CROSS`) and his two irons whirling
  (`CHN_IRONS`), the Sentinel's lock of hexagons (`CHN_HEX`), the Puppeteer's wooden soldier
  (`CHN_PUPPET`) and her marionette's control cross (`CHN_CONTROL`).
- `talonKick(…, barred)`, `jaws(JAW_*, …)`, `clawRake(n, cross, …)`, `scorpionSting(…)`, `goreHorn(HORN_*)` — a
  bird's foot kicking, jaws snapping (the Vampire's, a rat's, a jackal's, the great jaws, the monitor's, the
  salamander's, a beak, a crab's pincer), claw marks, the Scorpion's tail striking, a horn goring (see *Kicks, claws,
  bites and stings*); and `drawFlungBarb`, `drawBeeSting`, `drawSpiritWolf`.
- `fistProj(…, kind)` — a punch, the Monk's (`FST_MONK`) or the Shapeshifter's paw (`FST_BEAST`).

**Specialized `draw*` renderers** for one-off projectiles (the scythe, Devour and the bat swarm among them: *The last of the hazes*; Reap and the Crescent Cut: *A cut is a blade of light*): lightning (`lightningBolt(r, g,
b, heavy, style)` — the colour and the head (`ZAP_*`) are its thrower's: see *Electricity is fixed to
the ground*; `heavy` is chain lightning's thicker bolt), thunder strike, the holy bolts (`holyBolt(HOLY_*)`),
the data bolts (`dataBolt(DATA_*)`), grasping dead, frost comet (the Cryomancer's ice beam) and the
Spaceman's freeze ray, the boulders (`boulder(r, ROCK_*)`: a rock of its thrower's rolling and bouncing on its shadow),
the rocket (`rocket(RKT_*)`), the Vampire's bite, bat swarm, the geyser, wail, raise dead, and more. The fireball is an `ORB_FIRE` orb.
And **76 characters' own looks**: 17 from the crescents (`Songs`, `Winds`, `Surges`, and the Wolf's
in `Bites`) and 51 from the orbs and rings (`Spirits`, `Necromancy`, `Relics`, `Venoms`, `Arsenal`,
`Elements`, `Vortices`, `Critters`, `Booms`, and two tethers), each a `draw*` of its own, listed in
*A projectile is drawn as its thrower's*, and two charms (`Songs`: *Relics and songs*); and 8 for a pull or a strike they shared (`tether`,
`chainProj`, `talonKick`, `clawRake` in their colours and kinds); and since the sprite quality pass five beams and
restraints that were someone else's (*Tethers, chains and beams*).

**The characters' own looks are drawn in a frame** (`Glyphs`): a shape is authored once in glyph
units about its own centre, and `frame` stamps it — turned, mirrored, scaled, and squashed up the
screen for a thing lying in the ground plane (the Sandstorm's blade spinning flat). `faceFrame`
turns a thing with a front (a head in profile, a lamp) the way it flies but mirrors it rather than
turning it upside down when it flies left, leaning it at most a little toward a heading up or down
the screen; `headingFrame` points a thing (a dagger, a bullet, a scarab) exactly along it, its point
on the hitbox. Every shape is inked before it is filled, and a shape in convex pieces is inked as one
(`inkAll` then `fillAll`). Trails are laid once (`trailPts`) and stroked in layers (`trailLayer`:
ink, colour, a lit fold shifted across it with `trailShift`). A thing standing up off the ground
with a real depth to it — a cube, the Pilot's biplane — is turned in 3D or drawn over its own shadow
on the ground, where it strikes.

**Things to watch when editing these files:**
- **Kind constants are `final val`s** (compile-time constants, in the family object that uses
  them). The registry is built while `GLProjectileRenderers` initialises; a plain `val` kind read
  before its object had initialised would read `0`, and silently render the wrong kind.
- **`fillPolygon` fan-triangulates from vertex 0, so it fills convex outlines only** — and
  the failure is silent, because the `strokePolygon` beside it still traces the true shape.
  A star fills as a lopsided blob with its notches bridged; a crescent fills its own hollow
  and reads as a slab. Anything built as a radius per vertex (star, sunburst, faceted hull)
  goes through `fillFan` with the centre those radii were measured from; a band built as an
  outer run plus the reversed inner run goes through `fillRibbon`. Run any client binary
  with **`GRIDGAME_POLYCHECK=1`** and every non-convex call site prints once — the
  projectile gallery covers the whole roster in a single pass. This caught eight renderers
  at once (the shuriken, both crescent blades, the holy star, two faceted hulls, the soul
  wisp's tail) plus three authored `Part` silhouettes.
- **A stroke of uniform width is a bar, whatever colour it is.** `strokeLineSoft` at
  `sz * 0.34` gave `ORB_FIRE` eight flat yellow paddles stuck round a disc — a cog, not a
  flame. Anything meant to taper is either a triangle (`fillPolygon`; a triangle is always
  convex) or a `fadeLine`, which narrows *and* fades to nothing.
- `fillArcBand` ramps alpha **along the sweep**, not radially. A radial falloff has to be
  built by nesting bands at constant alpha; using the ramp for it leaves one horn of a
  crescent bright and the other invisible.
- **A bend in a translucent line needs a joined stroke.** A zigzag or a curve built from
  `strokeLine` quads overlaps itself on the outside of every bend, and with any alpha below 1
  each overlap blends twice: the lightning bolts came out as chains of translucent rectangles.
  `strokePolyline` / `strokePolylineTapered` mitre the joins (see *Strokes are one band*).
- **A shape in convex spans is inked as one.** Ink each span as it is filled and the ink of each
  lies across the one before: a curved horn came out a jointed tube. All the ink first, then all the
  fills (`drawPartsUnion`, `drawPartsDirUnion`, `Glyphs.inkAll`/`fillAll`).
- **A creature seen from above is a different creature.** A bat with its wings across its heading
  is a moth, and a head is a lump: draw it facing us, or side on and mirrored (`Glyphs.faceFrame`).
- **Something standing up off the ground needs depth, not only height.** The Tidecaller's wave was
  first a wall — a band across its path standing straight up the screen — and a wave crossing the
  screen, whose width runs up the screen, came out a sliver. It is now a profile (a long back
  slope, a steep face) swept across its width in the world and projected (`Surges.drawBreakingWave`),
  drawn far side first, and holds its shape at every heading. Check a modelled shape in all four
  columns of `--focus=`. What hangs off a modelled shape and isn't modelled (the wave's lip) is sized by
  how much of the face is seen, and gone where the model would hide it.
- **A band of a modelled surface folds into a dart at some heading**, and a dart fanned from the
  wrong corner fills outside itself. Draw each band as two triangles split along the diagonal
  inside it (`Surges.waveQuad`); `GRIDGAME_POLYCHECK=1` over the focus sheets finds the ones that
  fold.
- **Ink the whole silhouette, not only its leading edge.** A pale shape reads on sand and snow
  only by its outline. The wave crescents were inked along the front alone, with a body at
  35-45% alpha, and all eleven waves faded into the ground behind their front; the audit had
  Acid Spray at 4 strong pixels per 1000 on sand, and 32 once inked round and filled denser.
- **A soft stroke has square ends.** `strokeLineSoft` is soft across its width only: as a glow along
  a bolt it is a glowing brick, and the laser bolts all wore one. A glow along something is a
  `fadeLine` from its middle out each way, which narrows and fades at both ends.
- **A solid thing is filled and inked, at full alpha.** A rocket's body built of strokes under a
  pulsing alpha showed the ground through it, a wireframe; the shot's dynamics (`dynAlpha`) are the
  only thing that should take an object's alpha down.
- **A hull of corners is lumpy, not notched.** A corner pulled in further than about three
  quarters of its neighbours' radius dents the outline, and a hull of dents is a crumpled star,
  whatever it is shaded as (the old boulder).
- **Curved slashes standing up across the way they fly are `)))`** — the sign for sound. Claw
  marks slant (`///`) and curve only a little.
- **A pull is not a shot at its end.** A tether takes none of the burn-out at the end of its reach
  and none of `drawAbsorbed`'s shrink: it is reeled back in (see *Pulls are tied to whoever is
  pulling*).
- **Never flicker a whole projectile toward zero.** `sin(phase * 8)` lands on an unrelated value
  every frame, so a flicker between 0 and 1 is a strobe, and on a dim frame on pale ground the
  shot isn't there. Flicker the core; keep the body up. A slow pulse is no better: every orb,
  the fireball and the inferno blast throbbed down to 20-30% three times a second.
- **In a match the client flies its projectiles** (`NetProjectile`, see *Flown between the
  server's ticks*): `getX`/`getY` is where one is drawn this frame and `getDistanceTraveled` how
  far it has come as the server counts it, as in the gallery, the bench and the audit, which fly
  theirs with `moveStep`. It used to be moved only to where the server said, so the distance was
  0 in a match: the rope measured itself by it, and in a real match no rope was ever drawn. Where
  it started is `Projectile.originX/Y`, the rope's end when nobody is left to hold it.
- A block literal on the line after an expression is parsed as an *argument* to it
  (`val n = 9` followed by `{ … }` becomes `9 { … }`). Use a plain `var`/`while` at
  statement level rather than a `{ … }` wrapper.

To add a new projectile renderer:
1. Add an entry to the `registry` map in `GLProjectileRenderers` (`asRenderer(drawX)` for a
   `draw*` method, the factory call as it is for a pattern), in its family's section
2. Either use a pattern factory (`energyBolt(r, g, b, size, style)`, `bladeSpinner(kind, …)`,
   …), add a `kind`/`Part` array if the object has its own silhouette (Silhouettes), or write a
   specialized `draw*` method in the family file it belongs with
3. The renderer receives screen-space coordinates (sx, sy) already transformed from world space.
   That point is the hitbox: draw the head there and trail anything elongated behind it
4. Check it in the gallery (below) — judge at the size the player sees, over all three
   terrain bands — and then on every map's real ground with the readability audit (below the
   gallery), which is where a pale shape on snow or sand shows up

## Design decisions

- **A projectile is drawn as its thrower's** — a type thrown by characters with nothing in common
  gets a look per character (see *A projectile is drawn as its thrower's*). Eleven types drawn as
  one crescent in fifteen characters' hands said nothing about any of them, and an orb in a colour
  that was nobody's said less.
- **A look lights the ground in its own colour** — not the thrower's random player colour, which
  put a pink pool under a green skull (see *A look carries its own colour*).
- **A projectile's silhouette carries its identity, not its palette** — the pattern
  factories used to describe shapes in polar form (a radius per vertex) or as a stroked
  line from the caster, so a whole family came out identical: every melee weapon was the
  same spinning lens, every thrown object the same grey disc, every wave the same
  triangle, and a spear or arrow was a ~190px hairline drawn `worldLen` world units long.
  Recognisable objects are now authored as convex `Part` silhouettes in a local frame and
  stamped per frame (see *Projectile Rendering System*), and the family factories take a
  `kind`. Colour differentiates within a family; shape differentiates between them.
- **A pull is tied to whoever is pulling** — tentacles, vines, arms, leashes, chains and ropes run
  from the hitbox back to the thrower (see *Pulls are tied to whoever is pulling*), and are reeled
  back in to them, holding whoever they caught. A grab flying free was a glove somebody threw, and
  one that faded where it stopped came loose from its thrower's hand.
- **A bolt's channel is fixed to the ground** — its kinks stay where they were drawn as the head
  flies on (see *Electricity is fixed to the ground*); built relative to the head and re-rolled
  every few frames, it was a sawtooth stick jumping about.
- **An orb is a ball of what it is** — a flame, a ghost, a lump of rock or goo, a star, a heart
  (see *Orbs*). One lit sphere told apart by what stood outside it was an egg yolk in a ruff for
  eleven fire attacks; lit from outside it was a glass marble; pulsing its alpha, a strobe.
- **A projectile's head sits on its hitbox** — nothing is drawn ahead of `(sx, sy)`; trails,
  tethers and wakes stream out behind it and fade (`fadeLine`). Beams, tethers, lightning,
  the rocket and the jaw used to run a line several tiles ahead of the hitbox to a disc,
  which both looked like a snake and showed the head arriving 100–150px before the damage.
  The talon and the blood fang ran their claws and fangs forward the same way; they now
  close on the hitbox with the foot and the gum trailing behind.
- **An energy bolt's identity is its silhouette** — when every `energyBolt` drew the same
  0.90 x 0.68 sz ellipse, a style's shape only existed where it cleared that ellipse, and only if
  it was not a uniform-width stroke: the rune ring drawn *inside* the body, the cloud's lobes in
  the body's own colour and the fire's 9px-wide soft strokes made eleven bolts across nine
  characters plain orbs or a disc with paddles, and a soul's tail swung by a sine was a tadpole.
  Each style is now its own silhouette, inked whole.
- **Standard alpha blending for projectiles** — additive blending (`GL_SRC_ALPHA, GL_ONE`) makes projectiles invisible on bright terrain and removes all visual distinction. Standard blending with high alpha (0.7-0.95) produces solid, visible, distinct shapes. Bloom post-processor handles glow naturally.

## Projectile gallery (dev tool)

```bash
bazel run //src/main/scala/com/gridgame/client:projectile_gallery -- out/dir
bazel run //src/main/scala/com/gridgame/client:projectile_gallery -- out/dir --bench
bazel run //src/main/scala/com/gridgame/client:projectile_gallery -- out/dir --focus=LIGHTNING,TENTACLE
bazel run //src/main/scala/com/gridgame/client:projectile_gallery -- out/dir --focus=SONIC_WAVE@Musician
```

`--launch=NAMES` writes `launch_<NAME>.png`: a launch from the moment it is thrown, two headings, eight
cells each.

`--compass=NAMES` writes `compass_<NAME>.png`: the same sheet with sixteen headings, a sixteenth of a
turn apart on screen, at one distance. It is what shows a tail or a head that goes wrong only on
the diagonals. `ALL` names every look, for either option.

`--focus=` writes one `focus_<NAME>.png` per type instead: four headings across (right, left,
up, down on screen) and four moments down, the projectile further along each row. It is the
loop for anything drawn along or behind the flight path — a tail, a tether, a bolt's channel —
which the contact sheets only ever show flying one way. A character's own look for a type is
named `TYPE@Character`; the contact sheets draw every type's own look, then every character's.
A short strike (a kick, a bite, a claw, two or three cells of reach) has flown three quarters of it
by the focus sheet's first row (1.5 cells) and is burning out further down: judge one on `--launch=`,
which shows it from the throw.

Renders every registered projectile type into contact-sheet PNGs (10 pages x 4 animation
ticks) plus an `index.txt` naming each cell. It also writes `impacts_NN.png` (projectiles sinking
into a wall block across the fade) and `flyers_00.png` (wall-passers crossing one). Each cell draws one projectile over real
isometric tiles banded dark stone / grass / sand, at `CAMERA_ZOOM`, with a 48-unit player
footprint box for scale — a projectile that reads on one ground can disappear on another,
and judging any of this at 1:1 flatters it by a third. Each cell advances the projectile to
**35% of its own effective range**, not a fixed number of steps: at six steps every
short-range type (a talon, a fang, a punch fly 2-3 cells, `maxRange`) was past its end of range
and drawn in its dissipation, at 30% alpha and 130% scale, which is not a state a player
ever aims at. This is the loop to use for any
projectile art change; it needs no server, no login and no match. Its target compiles only the
ten GL files it needs, so it keeps building while unrelated client code is mid-edit.

To measure one look of a type several characters throw, alone, name it as the gallery does:
`render_bench --types=VORTEX_BOMB@Inferno` throws every one of the type as that character (`--types=` the type alone
throws each as each of its throwers in turn).

`--bench` times a screenful of projectiles against a ground-only baseline, so an art
change can be checked against the frame budget instead of guessed at. Measured on this
machine after the orbital-bolt pass: 16 projectiles cost **0.11 ms/frame** over a 0.68 ms
ground+post baseline — about 7us each, against a 16.7 ms budget. (The same 16 cost 0.157 ms
before that pass: an orbit ring drawn as two arcs is cheaper than the swinging tail and the
soft-stroke cloud it replaced.)

The readability audit (every projectile over every map's real ground) is the renderer's:
client/render/CLAUDE.md.
