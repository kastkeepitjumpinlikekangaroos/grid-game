# client/render

The game's renderer: `GLGameRenderer.render` draws one frame, pass by pass, into the post-processor's
scene target and then over the finished frame. Three Bazel libraries, each on the ones before it:

- **core** — this directory but for GLGameRenderer: `RenderContext` (what every painter shares:
  the batches and which is open, the fonts, the light map and post-processor, the particle
  systems, the camera, the frame's clock, size, camera offsets and the cells on screen), and the
  utilities below.
- **world/** and **hud/** — the painters, a class each, each owning its scratch buffers and drawing
  one part of the frame. A painter imports the context (`import ctx._`) and names any other painter
  it uses in its constructor, so what it depends on is in its first line.
- **GLGameRenderer** — makes the painters, sets up each frame, and runs the passes in order. Its
  public API is small: `render`, `drawCursor`, `camera`, `onCamera` (where the match's window reads
  the pointer into the world, once each frame's camera has moved), `resetVisualPosition`, `dispose`,
  `seedRandom`.

| Painter | Draws |
|---|---|
| `world/BackgroundPainter` | the sky, sea, city, desert, space, snow, volcano, night, dusk, jungle, clouds, blossom, the Arcanum's violet twilight, the Carnival's rose dusk, the Ironpeaks' cold overcast or the Reef's daylight over the sea's floor behind the map, or the warm dark behind a building's inside (`indoors`: *Grading*), cached in a target of its own |
| `world/TerrainPainter` | the ground (every flat tile as an opaque diamond), animated tile overlays, water reflections, block shadows, each block or prop in the depth pass, and the light the terrain itself sheds (*The terrain's own light*) |
| `world/CliffPainter` | the rock that stands in masses (mountain, cliff, mesa, basalt, ice) and the two walls of built stone: a cell of one in the depth pass, each level's whole top or its four pieces and what stands on it, and the shadow along its foot (*A mass of rock is one rounded solid*) |
| `world/GroundEdgePainter` | one soft, inked edge wherever two kinds of natural ground meet, over the ground's diamonds (*Where two kinds of ground meet*) |
| `world/PlayerPainter` | players (everyone else where RemoteMotion has them, and us): sprite, in the pose and the facing `SpritePose` says (*A player is never still*), and the effects on them in the depth pass, their shadows and our ring on the ground before it (`drawGroundMarks`); notes their barriers, glows and name plates for later passes; their lights; a drunk figure leaning and swaying about its feet and hopping as it hiccups, drawn as a sheared quad (`DrunkLook`; a sober one exactly as before) |
| `world/DrunkPainter` | being drunk (design/mmo.md, *Taverns*): whoever just drank drawn drinking it in the depth pass after their figure (the tavern's mug raised, tipped, three gulps, foam flying, a puff of bubbles); everyone drunk's hiccups, "hic!" popping out beside the head, over the finished frame with the name plates; and the drinker's own screen's bubbles rising up its sides, under the HUD (*The MMO's taverns*) |
| `world/StatusEffectPainter` | frost, stun stars, poison, roots, a slow, a speed boost, a shield bubble, a blood drop's life steal (a crimson pool beating at their feet, drops of blood drawn in to them) |
| `world/GlowEffectPainter` | the glowing effects (a gem, a charge, a phase, a burn, a hit's flash, a cast's flash), deferred to one additive pass |
| `world/ItemPainter`, `world/ItemTrack` | items on the ground, each a sprite of `ItemSprites`' floating over its shadow in the depth pass, its shadow and the light it sheds drawn with the ground (`drawGroundMarks`), popping into being as it appears and going with a puff when taken (`ItemTrack` says which is which); the items' pictures in the HUD's inventory (`drawIcon`) (*An item is drawn as the characters are*) |
| `world/ProjectilePainter` | projectiles through GLProjectileRenderers: their lights (in their look's own colour where it has one, `glowOf`, else the thrower's), wall-passers lifted over the terrain, stopped ones fading, pulls reeled back in to their throwers (`drawReeled`: render/projectiles, *Pulls are tied to whoever is pulling*) |
| `world/NpcPainter` | the MMO's people (design/mmo.md, *Quests*): each of the zone's quest givers standing where its map says, as the character whose look they wear, in the depth pass (`EntityCollector` files them, and their shadow is on the ground with the players'), a gold ring under them, their plate (their own name in gold over what they are, no health) and the mark of their quest over it drawn over the finished frame with the players' plates (*The MMO's quests*); a shop's keeper the same, behind their counter, with a coin over their plate (*The MMO's shops*), and a tavern's barkeep behind their bar with a mug of beer over theirs, rocking (*The MMO's taverns*) |
| `world/LandmarkPainter` | the landmarks of the MMO's wonders (design/mmo.md, *Wonders*): each a picture many characters tall, drawn in the depth pass in upright strips, each strip after the blocks of the diagonal its nearest cell of footing is on; fading while it hides us; its glow over it as light, its lights to the light map, what it throws to the particles (*A landmark is drawn in upright strips*) |
| `world/WildlifePainter` | the wildlife of the MMO's world (design/mmo.md, *Wildlife*; `Wildlife` says where each creature is and what it is doing, `WildlifeSprites` has its pictures): those on the ground in the depth pass (`EntityCollector` files them), their shadows, the rings where something went into the water and what swims under it drawn with the ground (`drawGround`), and what is in the air over the depth pass, turned the way it flies, with the lights of those that are lights (`drawAir`) (*A world that lives*) |
| `world/PetPainter` | the MMO's pets (design/mmo.md, *Pets*), ours and everyone's in our sight, at every tier: each walked by `PetFollow` after where its owner is drawn, in the depth pass among the walls and the players (`EntityCollector.filePet`), its shadow with the ground (`drawGround`), and over the depth pass the puffs as one is put down or let go and the hearts over a happy one (`drawOver`) (*The MMO's pets*) |
| `world/CloudShadowPainter` | the shadows of clouds crossing a zone of the MMO's world under an open daylight sky: shade in the light map, not paint over the scene (*A world that lives*) |
| `world/ChestPainter` | the MMO's chest of gold while it stands in our sight (design/mmo.md, *The chest*): a sprite of `ItemSprites`' sitting on its cell in the depth pass (`EntityCollector` files it), its shadow and the light it sheds drawn with the ground (`drawGroundMarks`), still and dull red while a guard of it lives, breathing and glinting gold once it can be opened, and shown a second with its lid up in a burst of coins when it is opened in front of us (`drawOpened`) (*The MMO's gold*) |
| `world/GoldPilePainter` | the gold lying on the MMO's ground (design/mmo.md, *Gold*): each pile a few of `ItemSprites`' coins lying flat on its cell in the depth pass (`EntityCollector` files it), more of them the more it is worth, its shadow and light drawn with the ground (`drawGroundMarks`), tossed up as it falls, a glint on it while it lies, a few sparks as it goes (`drawGone`), and a big one's sum written over it with the name plates (`drawOverlay`) (*The MMO's gold*) |
| `world/DoorPainter` | the MMO's marked buildings (design/mmo.md, *Buildings*): over each of a town's doors on screen, a plate naming what is inside, the kind of building in gold ("Tavern") over its own name, and inside one, "Way out" over the town; over a wonder's door down, "Adventure" over the adventure's name ("Beneath the Wyrm's Rest": *Adventures*); drawn over the finished frame with the name plates, one size at any zoom, its words made once a world (the door itself, its lit step and its sign, is the map's: scripts/CLAUDE.md, *Tile Sprites*) |
| `world/BarrierPainter` | raised barriers (design/barriers.md): walls of light in their team's colour, a lattice shimmering across them, a crystal at each end, flashing, cracking and rippling where shots strike (*A barrier is a wall of light*) |
| `world/OpeningPainter` | the Teams wall (design/match-flow.md); the opening's countdown is the HUD's (`hud/MatchInfoPainter`) |
| `world/TrapPainter` | traps on the ground and going off (design/traps.md): inked on a seat of darker ground, ours sending a ring over the ground they watch, a glint now and then on every one (*A trap reads on every ground*) |
| `world/AimArrowPainter`, `world/AimGeometry` | our attack's aim while we aim it, in one hand (*An aim is drawn in one hand*): a charged shot's lane on the ground to its whole reach, walls or not (*A charged shot's aim is a lane on the ground*), and any other attack being aimed, a shot, a fan, a dash, a blink or a trap, where it will go (*An aimed attack shows where it will go*); where it lies, which moves with us as our sprite does (`AimGeometry`: *An aim moves with us*) |
| `world/DeathAndTeleportPainter` | deaths and teleports, and a cross's heal where it was held up (a ring of green light out over the ground as far as it heals, a cross of light rising, little crosses round: `drawHealBursts`, from the client's `getHealBursts`; design/combat.md, *Item Types*) |
| `world/BlastPainter` | the frame's blasts, in their two layers, their lights and the air they shake (render/blasts) |
| `world/BloodPainter`, `world/Blood` | the blood a hit draws: its drops in the air over the frame, their splats on the ground (*A hit draws blood*) |
| `world/WorldOverlayPainter` | name plates, health bars and damage numbers, over the finished frame; in the MMO's world a plate of a kind (a town's people's sky blue, a wanted player's berry with WANTED over it: *The MMO's townsfolk*; a traveller walking with someone, their own name in the gold of the world's people: *The MMO's quests*; our hireling's leaf, a party of ours their health alone, and anyone else's steel: *The MMO's hirelings*; one of our party of players their own name in a friend's leaf: *The MMO's parties*) |
| `world/ParticleSpawner` | what the frame throws into the particle systems: weather, footsteps, trails (a projectile's embers in its look's colour, as its light), sparks, bursts |
| `hud/HudPainter`, `hud/HudStyle` | the HUD, in the menus' dark glass (*The HUD is the menus' dark glass*): the tray along the bottom (`HudTray`: the ability slots, the items and how many we carry, the charge's gauge over it), the notice that we are too full to pick up the item within reach (design/combat.md, *Item Types*), the notice that F8 marked a moment for a problem report (`Diagnostics`' for three seconds; design/diagnostics.md; the golden scene `lagoon_moment_marked`), and the parts below; `HudStyle` is the look they all draw with (the palette, panes of glass, wells, keycaps, small capitals, a character's bust) |
| `hud/RegionPainter`, `hud/RegionTitles` | the MMO's part (design/mmo.md): the region we stand in named where a match's clock goes (or the wonder: a place out in the wilds made to be found, named the same way and lettered under DISCOVERED as it is walked into), and under it, while a town wants us, whose people are after us (*The MMO's townsfolk*), or in an adventure's hall how its waves stand (a pill in gold, the party fallen in berry: design/mmo.md, *Adventures*), a region walked into announced big in its theme's colours, and the zone a gate leads into lettered over the frame as it fades through it (*Through a gate*); which region is named and which lettered, and when, is `RegionTitles`' to say (no GL: `RegionTitlesTest`), and a new world takes down whatever the last had lettered |
| `hud/AbilityBarPainter`, `MatchInfoPainter`, `KillBannerPainter`, `ChatPainter`, `PracticePainter`, `DeathScreenPainter` | the ability slots (the one being aimed ringed: *An aimed attack shows where it will go*) and R's beside them, its seconds left over its sweep (design/characters.md, *R resets the cooldowns*), each cooldown swept inside its own slot with its seconds left; the clock, our score and our run of kills in a row beside it, the opening's countdown and FIGHT! as it ends, the kill feed; a kill of ours announced (*A kill is announced*); chat; practice's pill and key; the respawn countdown and game over screen |
| `hud/PartyPainter` | our party in the MMO's world (*The MMO's hirelings*, *The MMO's parties*): a pane of its own at the top right while anyone is in it with us (the rest of our party of players, a row each: face, name, the leader's in gold, their zone while it is another, a bar of their health while in sight; then HIRED and our hirelings, a row each: face, the look's name, the hire's time left, a bar of their health; then an ask standing for us and P), the kill feed under it; and the party's card P brings up (`PartyPanel` lays it out) |
| `hud/PitPainter` | a tavern's pit in the MMO's world (*The MMO's taverns' pits*): its pane at the top while we are in a tavern (THE PIT, the kind of bout, how it stands, B), its card over the HUD (`PitPanel` lays it out), the book's word under the pane; at a bout, whom we watch and the keys, and as it ends who won over its scoreboard |
| `hud/QuestPainter`, `hud/QuestPanelPainter` | the MMO's quests' part of the HUD (*The MMO's quests*): the tracker down the left under our score, the prompt to talk to whoever we stand by (or, by a shopkeeper, to buy from them; by a barkeep, to order a drink; by one of a town's people, to hire them), the notice of a change; and the cards over the HUD, the talk with a quest giver, the quest log, a shop's goods, a tavern's drinks and a hire (`QuestPanel` lays them out and says what each button does; *The MMO's shops*, *The MMO's taverns*, *The MMO's hirelings*) |
| `hud/GoldPainter` | the MMO's gold's part of the HUD (*The MMO's gold*): our purse under our score, each gain rising from where in the world it was earned (drawn with the name plates, over the finished frame), the prompt to open the chest we stand by (or that it is guarded, and by how many), the notice of a chest opened, of what we dropped by dying, of what we bought at a shop or drank at a tavern, or of a request refused; and while we are drunk a pill beside the purse saying how drunk (*The MMO's taverns*) |
| `hud/ScoreboardPainter` | the scoreboard Tab (a controller's Back) holds up, over most of the screen, over the HUD: everyone placed as the match's end will place them (`LiveStandings`), a section a team in Teams (*The scoreboard Tab holds up*) |
| `hud/ZoneMapPainter` | what Tab (a controller's Back) holds up in the MMO's world instead: the map of the zone we are in, its card where the scoreboard's is, the zone from above laid as the match lays it, us, its town and buildings, its gates and where they lead, its people with their quests' marks, its wonders, its camps (a quest's over its land, the nearest three beating, the rest only round us) and an escort's next gate (*The zone's map Tab holds up*) |
| `hud/MatchMenuPainter` | the menu Esc (a controller's Start) brings up, over everything but the pointer: the graphics settings and the way out of the match (`MatchMenu`; *The menu Esc brings up*) |
| `hud/CursorPainter` | the mouse's pointer, a crosshair over everything, drawn by `drawCursor` after the frame (*The pointer is ours*) |

The painters are all one render thread's: nothing in them is synchronized, and none allocates per
frame (see *Performance*).

## The utilities in core

| File | Purpose |
|------|---------|
| `GameCamera.scala` | Holds visualX/Y, smooth lerp, screen shake, and the zoom each frame is drawn at (`playersZoom`: the settings' camera zoom, *The camera's zoom*), which the mouse is read into the world with. Provides camera offsets, on the render target's pixel grid when it is told the grid. |
| `MatchMenu.scala` | The menu Esc brings up in a match: open or not, its layout in the window's units, what each control does, the mouse's press and drag, the keyboard's and a controller's focus, leaving on a second press (*The menu Esc brings up*). No GL: `hud/MatchMenuPainter` draws it |
| `DrunkLook.scala` | How being drunk looks (design/mmo.md, *Taverns*), each motion a function of how drunk, the frame's time and a seed of whoever it is, never jumping: a figure's lean and sway, its hiccups (when, and their hop), and the drinker's own view's sway, wobble, double image and beat (*The MMO's taverns*). No GL: `DrunkLookTest` |
| `QuestPanel.scala` | The MMO's cards, the talk with a quest giver, the quest log, a shop's goods (and its pets: *The MMO's pets*), a tavern's drinks and a hire (ours, Dismiss on a second press): which is up, the talk's stage by where we are with the quest, their layout in the window's units, the mouse's press and release, the keyboard's and a controller's focus, the log scrolled by the wheel and by the keyboard's way down it, giving a quest up on a second press, a shop's Buy asking for one of its row's item, a card put away once we are no longer by whoever it is with (*The MMO's quests*, *The MMO's shops*). No GL: `hud/QuestPanelPainter` draws it |
| `PartyPanel.scala` | Our party's card (design/mmo.md, *Parties*), P in the MMO's world: open or not, its controls (an ask standing for us, Join and Not now; Put out on each of the others' rows while we lead it; Ask on a row each for the nearest four we may ask; Leave party; Close), their layout in the window's units, the mouse's press, the keyboard's and a controller's focus; what each does is a callback the renderer points at the client. No GL: `hud/PartyPainter` draws it |
| `PitPanel.scala` | A tavern's pit's card (design/mmo.md, *The tavern's pit*): open or not, its controls for the pit's phase (a kind of bout to challenge with, a seat to take, our seat given up, called off, begun; each offer's Bet or Take off, our stake, odds of our own and Offer; Watch), their layout in the window's units, the mouse's press, the keyboard's and a controller's focus, and the stake, side and odds chosen; what each does is a callback the renderer points at the client. No GL: `hud/PitPainter` draws it |
| `TextLines.scala` | A paragraph broken into lines for a card (a quest giver's words): at spaces, between the characters of a script written without them, never before a mark that closes a clause; made once and kept |
| `LiveStandings.scala` | Where everyone stands in the match being played, for the scoreboard Tab holds up: gathered from the client, placed as `MatchResults` places them, in arrays it keeps (*The scoreboard Tab holds up*) |
| `ZoneMaps.scala` | The picture the MMO's zone's map is drawn from (`hud/ZoneMapPainter`): a texel a cell in its tile's colour (a square of several cells a texel, blended, on a map more than 1,536 across: `scaleFor`), what stands up lit from the top left and its lee shaded, the apron darkened and fading out, made by whoever loads the map (`TerrainTables.prepare`) and kept by the map itself (`WorldData.kept`), with what its card marks (`ZoneMapMarks`: the towns, gates, doors, people and camps with their mobs), and handed to the GPU a band of rows a frame in the frames after the world's first (`ZoneMapUpload`; *A world's first frame*). No GL but `upload` and `ZoneMapUpload`: `ZoneMapsTest` |
| `ZoneMapLayout.scala` | Where the zone's map lies in its card and where on it a cell is (laid as the match lays the map: up on the map is up on the screen), which way each gate points out, whether a quest of ours still wants a camp's mob, which of those camps are nearest us (`nearestWanted`) and how strongly a camp round us is drawn (`nearAlpha`), and the gate an escort goes home by next. No GL: `ZoneMapLayoutTest` |
| `IsometricTransform.scala` | `worldToScreen(wx,wy,cam)`, `screenToWorld(sx,sy,cam,zoom)`, `viewInsideWorld` (is the whole screen over the map?) |
| `EntityCollector.scala` | Collects items/projectiles/players for the depth pass by the diagonal of the map they are drawn on (`diagonalOf`: `floor(x + y)`), each where it is drawn, us where the camera draws us. Diagonals are a flat array over the visible window, each a linked list of pooled entries back to front (`takeDiagonal` / `takeRemaining`) — no map, no boxed keys, no allocation per frame. See *Everything is sorted where it is drawn* |
| `RemoteMotion.scala` | Where another player is drawn: walked along the cells the server has put them on, at their measured pace, never past the newest, and slid by a knockback. See *Other players are walked along the cells they were heard on* |
| `GLTileRenderer.scala` | Loads `sprites/tiles.png` as a GL texture, filtered and mipmapped, each cell in a slot with a gutter of its own border texels (*The terrain is filtered as the characters are*); returns full or transparent-margin-trimmed TextureRegion per tile ID + frame, and `drawDiamond` draws a flat tile as exactly its diamond |
| `SpritePose.scala` | Which of its sheet's eight poses someone is drawn in at a moment, and which way they face: standing idle, the walk, a charge held, an attack's strike and recovery, the lunge into it (*A player is never still*). No GL: `SpritePoseTest` |
| `GLSpriteGenerator.scala` | Packs character sprite sheets into one growable, mipmapped GL atlas, each read and decoded on a thread of its own in a match and uploaded at the top of a frame (*A character's sheet costs a frame an upload*) |
| `SheetSlots.scala` | Which character's sheet sits in which slot of that atlas: a free slot, a slot of an atlas grown twice as tall (and what the smaller held waiting to be moved), or the slot of whoever was drawn longest ago. No GL: `SheetSlotsTest` |
| `TerrainTables.scala` | What the terrain's painters read of a map that takes a look at every cell to work out (the rock's levels and what each cell of it shows, each cell's layer of ground and where two meet), worked out once a map by whoever loads it, on its thread, and kept by the map itself (*A map's tables are made by whoever loads it*): five bytes a cell and nothing but bytes, whether an edge passes through a cell a bit of its layer's byte (`Edged`); `keepUp` is the ground painter's, once a frame: the map says which tiles have changed (`WorldData.tileChanges`), and with none it reads one number. A tile kept in a byte of it (what stands on a rock's top, the ground under its corner) is its id and one, read back unsigned (`keep`, `tileIdIn`): read signed, as it was until 2026-11-27, a tile of id 127 and past stood on no rock and lay under no corner. `TerrainTablesTest` |
| `LandmarkDefs.scala` | What `sprites/landmarks/landmarks.json` says of each kind of landmark (scripts/generate_landmarks.py writes it): its art's size and anchor, the cells it stands on and passes over, its glow, lights and emitters; and from those the strips its art is drawn in and how deep each is (`LandmarkDef`: no GL, `LandmarkDefTest`) |
| `LandmarkSprites.scala` | The landmarks' art on the GPU, a texture a kind, kept only while the map drawn has that kind standing in it: read, decoded and halved by whoever loads the map (`TerrainTables.prepare`), with which kind each landmark is (`Plan`), and handed to the GPU in the frames after the world's first, what is in sight first, the last world's given back a few a frame (*A world's first frame*) |
| `DoorPlates.scala` | What the plates over a map's marked doors say (`world/DoorPainter`), found by whoever loads the map and kept by it. No GL |
| `Wind.scala` | The wind over the MMO's world: how far something standing at a point leans at a moment (`lean`), in gusts that travel downwind (`gust`), a function of the place and the time alone, its sines from a table; and which of the terrain's tiles lean with it and how far (`swayOf`). No GL: `WindTest` (*A world that lives*) |
| `Wildlife.scala` | The wildlife of the MMO's world: the kinds there are and how each goes on (`Kind`), what lives on which ground of which zone (`Fauna`), where each plot's home is (a hash of the plot), and the creatures alive now, those of the plots on the screen and a few cells round it, in arrays (`update`: a frame of them all, told who is walking about). No GL: `WildlifeTest` (*A world that lives*) |
| `PetFollow.scala` | Where each pet in sight is and what it is doing (design/mmo.md, *Pets*): told each frame who has pets and where they are drawn, it walks them along their owner's trail, gathers them beside their owner on open ground they can be seen on, puts one far off down with a puff, and works out each one's pose, gait (a trot, a hop, a waddle, a float, a flutter), blinks and happy moments with their hearts; arrays for 48 owners, nothing allocated a frame. No GL: `PetFollowTest` (*The MMO's pets*) |
| `PetSprites.scala` | The pets' art on the GPU: `sprites/pets.png`, a row a pet and a column a pose (standing, a blink, two steps, sitting, happy), and `sprites/pets.json`, which says which row (scripts/generate_pets.py writes both); decoded by whoever loads a map of the MMO's world (`TerrainTables.prepare`), handed to the GPU the first frame anyone with a pet is drawn in. `PetSpritesTest` |
| `WildlifeSprites.scala` | The wildlife's art on the GPU: `sprites/wildlife.png`, a row a look and a column a pose, and `sprites/wildlife.json`, which says which (scripts/generate_wildlife.py writes both); decoded by whoever loads a map that has wildlife (`TerrainTables.prepare`), handed to the GPU in that world's first frame. `WildlifeSpritesTest` |
| `ItemSprites.scala` | Loads `sprites/items.png` (the eight items, the gem's eight frames of turning, a twinkle, and the MMO's coin and its chest shut and open) as a GL texture, filtered through two halvings of its own, its clear texels given the colour of the art beside them; a TextureRegion per item and frame; and the taverns' mug of beer from an atlas of its own, `sprites/tavern.png`, loaded the same way the first time it is drawn (`mug`) |
| `ParticleSystem.scala`, `DamageNumberSystem.scala` | pooled particles and damage numbers |
| `FrameClock.scala` | where the renderer reads the time: the system's, a match window's frame (`onFrames`: *Everything moving is placed at the frame's time*), or GoldenFrames' stopped one |
| `Backgrounds.scala` | every background a map may be drawn under, a row each (*Grading*, *A background is a row*): its name and id, its grade, its ambient light, the HUD's face for a region of it, its weather as numbers; `BackgroundsTest` |

## Rendering Pipeline
```
PostProcessor.beginScene()        -- bind scene FBO (sized by the quality tier)
GLGameRenderer.render()           -- all game drawing into scene FBO
  Background (only if the screen runs off the map) → Ground (opaque diamonds) →
  the edges where two kinds of ground meet → tile overlays, reflections → blood's splats → Traps → Blasts' ground layer → our aim → block shadows →
  the items' shadows and light, the MMO's people's rings, its chest's and its gold's, its wildlife's shadows and
  the rings on its water, the players' shadows and our ring →
  depth pass (a diagonal of the map at a time, far to near: its blocks and props (what grows leaning with the
  wind), then the strips of any landmark whose footing is on it, then the
  items, projectiles, players with their effects, pets and wildlife standing on it, back to front) →
  the wildlife in the air → the pets' puffs and hearts → flying projectiles → Barriers → the opening's wall → deferred glows → items being taken,
  a chest being opened, gold being taken →
  deaths, teleports → Blasts' air layer → blood in the air → particles
PostProcessor.endScene()          -- bloom extract → blur H → blur V →
                                     composite (scene + bloom + vignette + overlay)
                                     upscales to the real framebuffer
World overlay                     -- name plates, health bars, damage numbers, the MMO's
                                     people's plates and marks, the sums over big piles of gold,
                                     gold just earned rising from where it was: world positions,
                                     drawn after the composite at full resolution, one size on
                                     the screen at any zoom
HUD                               -- drawn after the composite, always at full resolution;
                                     in the MMO's world our purse, the chest's prompt and
                                     notice, our party's pane, the quests' tracker, prompt and
                                     notice, and over
                                     them whichever of the quests' cards is up
Scoreboard, menu                  -- while Tab is held (in the MMO's world the zone's map) / while
                                     Esc has the menu up, over the HUD
GLGameRenderer.drawCursor()       -- the pointer, last, where the mouse is as the frame is done
                                     (not over the menu: the system's arrow shows there)
```

## Design decisions

- **A tile's form decides how it is drawn** (`TileForm` in `Tile.scala`). Walkable *ground* and
  flat *pools* (water, lava, the space maps' open space) are drawn in the ground pass. *Blocks*
  (a town's buildings, a gatehouse, a fence; and rock and stone walls, which are drawn as masses:
  *A mass of rock is one rounded solid*, below) and *props* (trees, rocks, bushes, snowmen, the space
  maps' jelly, glass and plasma) are drawn in depth order with the players. A prop's
  sprite leaves the ground round it showing, and the ground pass lays under it whatever it is
  standing in (`Tile.groundUnder`: its own `ground` if a neighbour is that, else the first
  walkable neighbour, else its own). So one palm serves a beach and a meadow, and a tree deep in
  a forest still has grass under it. Only blocks cast the edge shadows; a prop carries its own
  round shadow. Water used to be a raised 14px block, which read as an aquarium, not a pond.
  Frames mean different things per form: ground, props and blocks have four variants picked by
  position (`Tile.variantAt`: every ground's scattered, `Tile.scattered`, since by the blocks' rule a
  cell and the one a step down the screen from it were the same variant and a field was four tiles in
  upright stripes; the space maps' deck picks a quarter of a plate two cells across by
  where a cell is; most blocks have one frame four times, and a town's walls four faces, a window, a
  door, a plain wall, so a street isn't one house stamped along it), a tile that animates four
  frames of it (`Tile.animates`: pools, but open space, which shows four skies scattered by position, or its
  stars would stand in a lattice; and the one block that moves, the energy field). An animated pool's
  cycle is a cell's own by `(tileFrame + 7x + 13y)`, so a lake shows every frame of it at once, and
  whatever is in all four frames is on every cell (scripts/CLAUDE.md, *Tile Sprites*).
  The map editor draws the same passes, but for the edges between kinds of ground.
- **Where two kinds of ground meet** (`world/GroundEdgePainter`, `GroundEdges` in common/model,
  which says which ground spills over which and how its edge looks). The tiles meet in a staircase
  of diamonds, which a map makes of every curve and slope it draws: the Meadow's paths and pond,
  the Lagoon's beaches, the Snowglobe's frozen pond, the round edge of every space arena. Over that,
  every cell an edge passes through is drawn again, after the ground, by a shader. Grass, snow, sand,
  path, dirt, ice, water, deep water, the space maps' deck and the open space round it, and since
  the volcano, graveyard and desert maps lava, scorched rock, ash, the graveyard's grass and the
  desert's deep sand each have a layer, and so, low among them, do the two pavings (flagstones and
  cobbles: below), and since the Hollow, on top of them all, its autumn grass, and since the Tangle,
  under the water, its black water, and since the Aerie its cloud, the lowest of all but open space, and its
  slate, under the grass, and since the Metropolis its coolant, a pool under the pavings, and its asphalt, over
  them and under ice, and since the Arcanum its aether, a pool over the coolant glowing where anything meets it, and
  its violet grass, the gloam, on top of them all, and since the Carnival its boards, a paving over the cobbles with a
  riser of dark piles where they stand over water, and its trodden turf, on top of them all, and since the Ironpeaks its
  hexstone, the giants' causeway's columns' tops, a paving over the boards on a riser of dark column faces, and its slag,
  the furnaces' clinker, over the dirt, and since the Reef its mosaics, the drowned city's paving, over the hexstone, and
  its seabed, the sea's floor dried pale, over the sand on a low riser of its own; thirty-one, six bits each in
  a quad's colour (five until 2026-12-12, room for
  thirty-one), with room for forty in the shader's uniforms (`GroundEdges.MostCount`: six arrays of them, in the
  256 vec4s OpenGL 3.3 promises a fragment shader). A layer's number is its place in the order they lie over one another and nothing else: a
  new one goes where it lies, those above it moving up a number, and when the Tangle's went in under the
  water every golden frame drawn with the old numbers and the new was the same bytes. At each
  pixel a bilinear blend of the cells' "this layer or higher", a value at each
  cell's centre, says what shows there: the edge runs where it is one half, so a straight run of
  cells keeps its edge on the cells' own edge, a corner is rounded, and a staircase turns into a
  curve. The higher ground is inked along its edge as the characters are, and stands on a riser
  where the edge faces the camera: a step of soil or snow, or, for the deck over open space, its
  hull, nearly three times as tall (`GroundEdges.RiserHeights`). **Whatever ground meets the Aerie's
  cloud stands on a drop of bare rock**, the hull's height, whichever ground it is and whatever riser it
  has of its own (`GroundEdges.CliffRiser`: one rule in `shade` and the shader, keyed on the cloud's layer
  being the lower, not a riser of the cloud's: a layer's riser is the higher ground's, and every ground of
  the Aerie meets the cloud somewhere, so grass over it was a step of soil a few units tall and gravel
  nothing at all), and the cloud carries a soft blue-grey shade a little way out from the foot of it (its
  shore, faded as space's glow is): peaks standing out of a sea of cloud (2026-11-27, my call; the
  golden frames' scenes in the Aerie hold it). Water carries foam where anything
  meets it, lava a band of its white heat fading into it under a step of dark crust, and space a
  glow that fades out from the deck's edge, the field that keeps the arena
  in; a pixel showing the cell's own ground is left alone, so its tile shows through. Ground built in
  pieces that stands by itself (boardwalks, metal, a gate's floor, a field's rows, a room's floor)
  and blocks take no part: a cell reads one as its own ground, so they keep their straight edges. A
  tile has its layer's colour all the way to its edge (`GroundEdgesTest` checks the atlas; the
  deck's plates, two cells across, are an exception, a shade off its margin, and the pavings
  another: below), which is what lets the higher ground spill over a neighbour without a seam.
  - **Whatever grows spills over a paving's edge.** Flagstones and cobbles took no part either,
    until 2026-11-26: a road laid on a slant (the Tomb's, the Graveyard's) met the sand or the
    grass in a staircase of slabs, the last of the old blocky look on the ground once rock was
    drawn in masses. They are layers now, lower than everything that grows and higher than water,
    lava and open space, so sand and grass lie over a road's edge in their own soft inked line (a
    square in a town is set into its lawn, the grass's step its kerb), and a paving stands over
    water as a quay. A paving's tile is its slabs and the joints between them, not one colour: what
    it paints over the water beside it is its colour without its joints, half a cell of it at most.
    The pavings beside each other (cobbles over flagstones) meet in the same line.
  - Everything a pixel reads is in its cell and the eight round it, the point a riser's height above
    it included, so each cell's quad carries their nine layers in its colour and the shader reads no
    texture; a pixel with nothing but its cell's own ground round it is let go at once, and a quarter
    of a cell that is all such pixels isn't drawn. Read from a texture of the map's layers, nine
    fetches a pixel over every cell an edge touched (a third of the screen round the Meadow's pond)
    cost 2-3 ms of GPU a frame at 2560x1600. Now, on the render bench (the Meadow, 16 players, 150
    projectiles, back to back with the build before), a frame takes as long to build on the CPU and
    the GPU within the bench's noise and allocates nothing more; the GPU profiler puts 0.65 ms more
    in the ground phase. **The shader visits only the layers there** (`nextAbove`: the lowest among
    the twelve corners above the last): it stepped through every layer between the lowest there and the
    highest there, passing over those not there, and grass over a paving's edge was twelve turns for
    two layers. That was 0.44 of the edges' 0.77 ms of a frame in the Citadel's town at High on the
    4480x2404 iMac, for the same pixels byte for byte (*Performance*, *The ground's edges and the post
    chain*). Of the 1.2 million pixels a frame there that reach the loop, 0.13 million come out other
    than clear.
  - `GroundEdges.shade` is the same thing on the CPU, line for line, for the menus' map pictures
    (ui/MapArt); `GroundEdgesTest` holds it to one edge, the same drawn from either cell it passes
    between, mirrored with the ground, never over the middle of a cell, and holds the cloud's drop: grass,
    dirt and slate over the cloud each on rock as tall as the hull, grass over a path still on its soil and
    dirt over water on nothing, and no rock in front of the cloud (it failed with the rule taken out). A change to one is a change
    to the other. Nothing is drawn at a cell's centre, so a player stands on what their cell is; a
    riser and its foam come closest, hanging into a pool in a corner of higher ground.
  - The layers are read from the map once, by whoever loads it and on its thread (`TerrainTables`:
    *A map's tables are made by whoever loads it*), and again round any cell whose tile has changed (a fence
    put down or gone), looked for among the cells on screen every frame.
  - With the restyled tiles (scripts/CLAUDE.md, *Tile Sprites*), the render audit of the three bright
    maps (2026-10-15) has characters, projectiles and traps reading as they did on every ground:
    each median, 10th percentile and minimum within a point or two, but the boardwalk's lowest
    projectile (22 to 20) and trap (91 to 84).
- **A mass of rock is one rounded solid** (`world/CliffPainter`; `Cliffs` in common/model, which says
  which tiles, how a mass rises in levels and which piece each quarter of a cell is;
  scripts/CLAUDE.md, *Rock that stands in masses*, for the pieces' art). The mountain, the cliff, the
  mesa, basalt and ice, and the two walls of built stone (`wall`, `crypt`), were blocks like any
  other, a cube a cell: a range was a flat slab a screen wide with a staircase for an outline, the
  one thing left in a match that looked nothing like the round trees and the ground's soft inked
  edges beside it (2026-11-26). A mass of one is now a single solid whose outline on the ground runs
  the way the ground's own edges do (a bilinear blend of the cells' "this rock" at one half), raised
  to the rock's height, inked round its silhouette and along its foot, its face lit in three flat
  tones as it turns. The natural ones rise in levels: a few cells in from a level's edge (how far
  wanders from place to place) the next stands on it, each level below the highest drawn a step
  darker (`Cliffs.light`), and deep inside a wide mass the highest breaks up into separate heights;
  here and there on a wide top stands a prop of the map's own (a pine, a boulder, a cactus:
  `Cliffs.crown`), drawn from its own tile's art; never a snowman under the Shogunate's spring or among the
  Metropolis's towers, where a boulder
  stands in its place (`Cliffs.NoSnowmenUnder`, by the sky of the zone whose ground the cell is,
  `WorldData.skyOfGround`, which `TerrainTables` and the menus' pictures ask as they work out the crowns).
  - **It is drawn a cell at a time in the depth pass, where its block was.** A cell with its rock all
    round it at a level draws that level's whole top, one quad that is exactly its diamond
    (`GLTileRenderer.drawTop`), as the ground's diamonds are, and a little past its two near edges,
    under whatever is drawn after it; a cell at a level's edge draws four pieces, one for each
    corner of its diamond, picked by the three cells that meet it there, the back corner first and
    the front one last (`GLTileRenderer.drawPiece`: the box round each piece's art, measured at
    load). A level the next level covers whole isn't drawn. Each piece is the part of the solid
    that stands over its own quarter of the cell, so it lies inside its cell's column, and two
    cells' columns that overlap on the screen are on different diagonals, the nearer the later: a
    mass drawn a diagonal at a time covers whoever stands behind it and is covered by whoever
    stands in front, exactly as blocks are, with no rule of its own (`DepthOrderTest` still holds).
    An inside corner is filled a little way into the open cell's corner (two fifths of the way from
    the corner to the cell's middle at most, where nobody stands: a step never cuts a wall's
    corner), by the two cells of rock beside that cell, half each.
  - **Ground shows only under a rounded corner** (`Cliffs.groundUnder`): the first ground or pool
    beside the cell there, laid in the ground pass as a prop's is, and its layer is what the
    ground's edges see (`GroundEdges.layerAt`). Along a straight edge and inside a mass the rock
    covers its cell, nothing is laid under it, and it takes no part in the edges, as a block. At
    the corner of a map there is nothing to lay, and the sky shows.
  - **Its shadow follows its foot** (`CliffPainter.drawFootShadow`, with the blocks' shadows): a
    band as deep and as dark as a block's, below the line the pieces' feet are drawn to
    (`Cliffs.footlines`), where that faces the camera.
  - **What stands tall is culled as tall**: the view's lower bound allows for the tallest rock
    there is and what stands on it (`Cliffs.Tallest`), where it allowed for a cell's own art.
    A player right behind a mass is hidden no further up than a block hid them: the first level is
    lower than the old block was (28 units against 34), and each level above it stands at least two
    cells further in, which on the screen is further down than it is tall.
  - **What a map's rock needs is worked out once** (its levels, which cells have a level all round
    them, what stands on each, what ground shows under each: `Cliffs.levels` and four bytes a
    cell), 40-80ms for a zone of the MMO's world, by whoever loads the map and on its thread, never
    in a frame (`TerrainTables`: *A map's tables are made by whoever loads it*). A frame reads it
    and allocates nothing.
  - **Measured** on the render bench where rock fills most of the frame (the Citadel's zone at
    464,278, 4480x2404, High, 16 players, 150 projectiles that travel; the same build drawing its
    rock the old way and the new, alternated, three pairs, the screen locked): a frame took 0.25 ms
    more CPU to build (2.47 to 2.72 ms: a level's edge is four pieces a cell, and a mountain has
    three levels), as long on the GPU within the bench's noise (12.8 ms), and allocated what it did
    (4.8KB). The GPU shaded 6% fewer fragments (84.1 to 78.7 million: a whole top is its diamond,
    where a block was its cell's rectangle, blended). The pieces are 5MB more of the tile atlas's
    texture (29MB with its halvings, 24 of it the tiles): only the box round each piece's art is
    in it, the boxes packed on shelves under the tiles' bands (`GLTileRenderer`). In cells of their
    own, as the tiles are, most of each clear, they were 12MB.
  - **Its faces were redrawn on 2026-12-10** (slabs, beds, columns, masonry: scripts/CLAUDE.md) with every piece's
    box and silhouette as it was: on the render bench in the Tundra's mountains and the Citadel's streets, old and
    new alternated three times, the same fragments a frame (35.63 M, the depth pass 11.74; 40.7 M, 16.60), the same
    CPU and GPU time within the bench's noise, the same 5.3 KB a frame allocated and graphics memory.
  - The hole check (`GRIDGAME_HOLECHECK=1`) finds no pixel uncovered in the Citadel's, the Dunes',
    the Cinderlands', the Tundra's and the Necropolis's rock or the Tomb's rim; the menus' map
    pictures draw a mass the same way (ui/MapArt); the map editor stands each cell's own art in its
    cell, one cell of the rock alone and square. The golden frames `rock_mountain`, `rock_mesa`,
    `rock_basalt`, `rock_ice`, `rock_crypts`, `rock_rim` and `rock_cliff` hold its look. A dev
    scene that stands someone on a cell of rock (the golden frames' `edge_*`) now draws them inside
    it: nobody in a match stands there.
- **Everything is sorted where it is drawn, diagonal by diagonal** (`EntityCollector`, the depth
  pass in `GLGameRenderer.render`). The blocks and props are drawn a diagonal of the map at a time
  (`v = wx + wy`, how far down the screen), far to near, and after each diagonal's blocks
  everything standing on it, back to front: whatever is drawn at (x, y) goes after every block on
  diagonal `floor(x + y)` and before every block on the next. A block on a later diagonal is
  nearer than anything on an earlier one wherever the two overlap, so that is right for anyone
  anywhere between two cells, with a sprite narrower than a tile (the widest sheet reaches 19.5
  units either side of the feet at 48, a tile 20; only the chameleon's, 22, is wider).
  - It was walked a row at a time, each entity on the cell it was rounded to and us on the cell
    we stand on, which is the one we are stepping into or were pushed to. We are drawn where the
    camera is, a step's glide and the camera's ease behind that (~1.2 cells as we walk, up to 1.7,
    several in a knockback's slide), so a wall in front of where we were drawn but in an earlier
    row was drawn under us, and we stood on its top; one behind us in a later row was drawn over
    us. And for anyone between two rows with a wall on either side no cell in row order was right
    (stepping from (x, y) to (x, y+1), the wall on (x+1, y) needs drawing after them and the one on
    (x-1, y+1) before them, and rows put (x+1, y) first). Modelled over walks in every direction
    beside the walls and props of all seven maps (a wall a 36-unit cube, the sprite a 27x41
    billboard), we were drawn over a wall by 25 pixels or more in 2.4% of the frames a wall
    overlapped us, up to 513 of the sprite's ~1100, and under one behind us in 3.2%, up to 1017;
    anyone else, rounded, in 0.5% and 0.7%; now in none. Shots are sorted the same way, so a big
    one behind a tree is no longer drawn over it.
  - The players' shadows (56 units across) and our ring (68) are wider than a tile. Drawn with the
    sprite, in its place among the walls, they lay over the foot of a wall beside or behind the
    player, and the diagonal order alone would have laid them on a wall level with us on our left,
    which rows happened to draw after us. They are drawn with the ground instead
    (`PlayerPainter.drawGroundMarks`, after the blocks' shadows), so a wall covers its part of them
    as it covers a trap.
  - What no order could draw right is gone from the game instead. A diagonal step (one of W, A, S
    or D alone takes one) may no longer cut a wall's corner (design/characters.md, *A diagonal step
    goes between open cells*): the sprite stood in the wall on both sides of the corner for half the
    step. And no sprite is wider than its tile: the Chameleon's tongue reached 22 units out, and
    `CharacterRosterTest` holds every sheet within 20. Still drawn over the whole depth pass on
    purpose: barriers, glows, deaths and teleports, name plates. A sprite swelling on a hit (18%,
    fading over half a second) reaches a few units past its tile while it lasts.
  - `DepthOrderTest` pins it, and fails with us sorted on our cell or anyone rounded to one; the
    golden frames `colony_knocked_by_pillar` (drawn beside the Colony's pillar, standing past it)
    and `cell_beside_wall` hold it. Measured back to back on the render bench (the Colony and the
    Hive, High, 16 players, 150 shots), it costs nothing: a frame as quick to build within the
    bench's noise (3.4-4.4 ms either way), and 2.6KB allocated a frame either way over 3600 frames
    on the Colony (900-frame runs differ by a tenth or two of a KB from run to run, a one-off
    spread over the frames, not a cost of each).
- **A landmark is drawn in upright strips, each at its own depth** (`world/LandmarkPainter`, `LandmarkDef`;
  design/mmo.md, *Wonders*; scripts/CLAUDE.md, *Landmarks*, for the art). The MMO's wonders have things in
  them many times a character's height and many cells wide (a dragon's skull, a pair of ribs to walk under,
  a monolith), where nothing the terrain is made of stands taller than a tree: each one picture
  (`sprites/landmarks/`), anchored to a cell of the map (`WorldData.landmarks`), standing on cells of
  `footing` (a tile that draws nothing, stops a step and a shot, and has the ground round it laid under it:
  `Tile.groundUnder`).
  - **One picture at one depth would be wrong for everyone beside it**: sorted where its nearest corner is,
    it covers whoever stands in front of its far end, and sorted further back it is covered by whoever
    stands behind its near end. So it is cut into strips half a diamond wide, a strip for each column of
    cells down the screen (`u = x - y`), and each strip is drawn after the blocks of the diagonal its nearest
    cell of footing in that column is on (`v = x + y`) and before whoever stands on that diagonal, exactly as
    a block on that cell would be: whoever is on a nearer diagonal is drawn over it, whoever is further back
    under it. A column with no footing of its own takes the column's beside it (half of whose cells' diamonds
    it shares), then the nearest strip's that has one, so art that overhangs its footing is as near as the
    footing's end. **An arch** names the cells it passes over (`under`): they give their columns a depth and
    block nobody, so whoever walks under it passes from behind its plane to in front of it at the cell they
    cross it on. Strips side by side at one depth are one quad (a run: a monolith is five, a skull seven
    cells long nine), filed by diagonal each frame in an array sorted in place and drawn as the depth pass
    reaches each (`drawThrough`, after a diagonal's blocks; `drawRest` for one standing below the screen's
    foot that reaches up into it). `LandmarkDefTest` holds the depths.
  - **It fades while it hides us** (`LandmarkPainter.Faded`, eased over a seventh of a second): what stands
    that tall covers the ground behind it for a screen's height, and a player who walked behind one was
    gone. While we are behind the strip over where we stand and its picture is solid over a good part of a
    box our size (`HideShare`, three tenths: `LandmarkMask`, a grid of four-unit cells over the picture, each
    solid where most of its texels are, made as the picture is decoded and kept with its texture), it is
    drawn at a third of itself. Standing in an arch's opening, under the Wooden Horse's belly or between the
    Colossus's legs, the picture is clear over us and we are seen through it, so it doesn't fade; the first
    rule, a rectangle round the picture's solid part (`body`, now only a bound), faded the whole arch there,
    and boxes cut down to avoid that left us hidden with no fade (`LandmarkMaskTest` fails with the rectangle
    put back). Only for us: everyone's name and health are over the frame as always, and a wonder is laid out
    so that what is behind a landmark is seldom ground to stand on.
  - **Its glow is a second picture** (the right half of its file: what is lit in it, a rune, an eye, a
    column of fire), drawn over each run as light, added, its strength rising and falling, each landmark
    in its own time (or painted over, for one that says so: added light is lost on a pale ground). **Its
    lights** go to the light map with the terrain's own (*The terrain's own light*: steady, a slow pulse, a
    fire's flicker, or lightning's flash now and then), and **what it throws into the air** (sparks, embers,
    mist, motes, falling water, petals, wisps: a few a second) to the combat particles.
  - **Its texture is made ready by whoever loads the map** (`LandmarkSprites`, which `TerrainTables.prepare`
    calls): the file read and decoded, its clear texels given the colour of the art beside them, its two
    halvings worked out, and which kind each landmark is (`LandmarkSprites.Plan`), all off the render thread;
    **not in the world's first frame but in the frames after it** each of its kinds is handed to the GPU (a
    copy: those in sight in the second frame, behind a crossing's dark, the rest one a frame), and the last
    world's are given back, four a frame (a building's inside, which has none, gives back the town's); the
    first frame sets up the rest of each landmark (its lights, what it throws, whether it hides us, read from
    its picture's mask) as before, so a landmark is only not drawn there (*A world's first frame*). A zone's landmarks are 8 to 19 MB of graphics memory while it is the zone drawn
    (scripts/CLAUDE.md, *Landmarks*), and nothing otherwise. **A kind is a slot, changed only under its own
    lock**, and what the loader made ready for a zone nobody went into is let go of by its next `prepare`,
    but never a kind of the world being drawn, which the render thread pins as it changes worlds: through a
    gate, the loader is making ready the zone just left (its gate is a few cells behind) while the render
    thread hands the new zone's pictures to the GPU, and an early version let the new zone's go before they
    were handed over, so they weren't drawn that visit (`LandmarkSpritesTest`, which fails with the pin taken
    out). Let go of in the frame's race before the pin, a picture is read again in the frame that wants it.
    **A map the client keeps in hand has its pictures made ready again once the next world is drawn**: the
    zone we leave is kept, not read again (design/mmo.md, *Crossing*), so nothing loads it behind us and
    reads its landmarks' pictures as it does; the painter says when it has drawn its first frame of a world
    and given the last one's back (`setWorld`, `GameClient.nowDrawing`), and the client has
    `TerrainTables.prepare` run again on the loaders' thread for whatever map it holds, which reads what
    is missing. Without it the first frame back in a town, out of its shop's door, read every landmark of the
    zone on the render thread.
  - **What rises from it stays where it rose**: a particle is a thing of the screen's and knows nothing of
    the camera, which is right for weather and a spark that lives half a second; a wisp that rises for three
    seconds from a well walked along with whoever walked past it. A landmark's are anchored to the world
    (`ParticleSystem.emit`'s `anchored`) and moved by the camera's own move each frame (`shiftAnchored`;
    `ParticleSystemTest`).
  - A map with none costs a frame one comparison, and the 32 golden frames of lobby maps and rock compared
    before and after it (2026-11-28) are byte for byte the same, with the tile atlas a column wider for
    the footing. The golden frames `wonder_<zone>_1` and `_2` are each zone's wonders with their names up.
    The painter allocates nothing per frame. **Measured** (2026-11-28) on the render bench standing in the
    Wyrm's Rest (`--map=realm/necropolis.json --at=150,148 --mmo`, 4480x2404, High, 16 players, 150 shots, its
    ribs, skull and wings filling the frame), the same map with its landmarks and without them (the footing
    left, drawn as ground), three pairs alternated: the GPU's own time 10.40 ms a frame against 10.07 (+0.3,
    each pair the same way), the frame built in the same 1.9 to 2.7 ms either way, 3.5 to 3.8 KB allocated a
    frame either way. Big quads blended over the ground are the cost, and there are a dozen.
  - **One that moves, and one that sways** (2026-12-04, for the curios: design/mmo.md, *Curios*; scripts/CLAUDE.md,
    *Curios*). A landmark whose index entry says `frames` has that many pictures in its file, one under the other
    (each the picture and, to its right, its glow), and is shown one at a time, `fps` a second, round and round
    (`LandmarkDef.frameAt`: the clock taken round an hour first, which every whole number of pictures a second
    divides, so nothing skips where it comes round; each landmark in its own time, by its place in the map's
    list): a mill's sails, a pump nodding, a boat at anchor. It costs a frame nothing but another `v`. Its mask
    (what hides us) is its first picture's. One that says `sway` is sheared about its anchor's line by the wind
    where it stands (`Wind.lean`, below), its top over by that many units at the most and what is under the line
    a little the other way, every run of its strips alike so they still meet: a balloon on its tether, a
    banner, a kite. Not at Low, where nothing leans. What a landmark throws into the air is now scaled by the
    tier's particle scale, as the weather is. `LandmarkDefTest` holds the turn and the index's words.
  - **Redrawing one costs a frame nothing** as long as its picture keeps its size and frames and the index its
    words (the sprite quality pass, 2026-12-11, the Citadel's, Wildwood's, Tundra's and Archipelago's sixty-two):
    its quads and strips are the picture's, so the fragments are the same to the hundredth of a million (the King's
    Game on the render bench, `--at=616,556`, High, two pairs alternated: the depth pass 5.47 million either way,
    the frame built in 2.63-2.72 ms either way, 5.3 KB allocated, graphics memory 239 MB); only the hide mask, read
    off the new pixels, moves with the art. The Necropolis's, Colony's and Cinderlands' forty after them the same (the
    Wyrm's Rest, `--at=150,148`, High, two pairs alternated: 37.14/37.14 million fragments old, 37.15/37.12 new, the
    depth pass 9.86 million every run, 5.2-5.3 KB allocated, graphics memory 229 MB); standing behind the wyrm's skull
    it fades to a third as it did. The Aerie's, Shogunate's and Metropolis's thirty-six last (the Great Orrery,
    `--at=384,66`, High, two pairs alternated: 34.96/34.90 million fragments old, 34.95/34.93 new, the depth pass 7.92
    million every run, the frame built in 2.66-2.72 ms either way, 5.3 KB allocated, graphics memory 236 MB); standing
    behind the Nine-Roof Pagoda it fades to a third, the cherry at its corner with it.
- **A world that lives** (2026-12-04; design/mmo.md, *Curios*, *Wildlife*, the owner's "The world should feel
  alive"). A zone of the MMO's world under the open sky (`RenderContext.living`: `client.isMmoMode` and not a
  building's inside) has three things a match's map doesn't, and a match's map is drawn exactly as it was (the
  sixty golden frames on lobby maps drawn by the renderer before all this, its classes put first on the
  classpath, and by this one: byte for byte the same, every one):
  - **The wind** (`Wind`, in core). Everything that leans with it asks one function, `lean(x, y, t)`: 0 upright
    to 1 right over, downwind, which is the gust's strength where it stands (two waves along the wind, a long
    slow one and a shorter one over it, with a slow waver across so a gust's front isn't a ruled line: they
    travel downwind at about six cells a second) and on top of it a quick shake of its own, each thing in its
    own time by its cell. So a gust goes over a wood as a wave, the trees it has reached leaning and shaking
    while those ahead still stand quiet. The terrain's plants are sheared by it as they are drawn
    (`TerrainPainter.drawBlock`, and `CliffPainter` for a pine on a mountain's top): the art's foot where it
    was and its top over by `Wind.swayOf(tile)` units at the most (a tree 2.6, bamboo 3.6, the Reef's kelp 3.8, a bush 1.2; nothing
    for anything that isn't a plant or a cloth), as far as its art is tall, so whatever its cell draws sways
    with it (the dragonfly on a clump of reeds, the parrot in a great tree's crown, the smoke off a charred
    stump) and a redrawn plant sways as before while it keeps its height. It is the same quad with two
    corners moved: no pixel more for the GPU, and for the CPU a table's sine or three a plant (a `Math.sin`
    each would have been a tenth of a frame's making over a wood). A function of the place and the time alone:
    nothing is kept, two clients see the same gust, and the golden frames' stopped clock stops it.
  - **Clouds' shadows** (`world/CloudShadowPainter`), under an open daylight sky (`Backgrounds`' `cloudShadows`:
    the sky, the sea, the desert, the snow, the blossom and the Aerie's own; not a night, a dusk, a canopy or
    a city's rain): the sky is a lattice of plots 44 cells square, most with a cloud by a hash of the plot,
    drifting downwind at a fifth of a gust's pace, and each cloud in reach of the screen is **shade in the
    light map** (`LightSystem.addShade`: the ambient less by up to a fifth at its middle, a little bluer,
    fading to nothing at its edge, laid over the cleared map before the lights are added). So the ground, what
    stands on it and whoever walks under one are shaded alike, and a patch a third of the screen across is a
    quarter-size oval in a quarter-size target: 0.04 million fragments a frame. Painted over the scene the same
    patches would have been a few million blended pixels at a 4K display's own lines. Hence none at Low, which
    has no light map.
  - **Wildlife** (`Wildlife`, `WildlifeSprites`, `world/WildlifePainter`). Where each creature lives is the
    map's (design/mmo.md, *Wildlife*): the map is cut into plots seven cells square, a hash of a plot picks its
    home cell, and the ground there and the zone's table (`Fauna`) say what lives on it, most plots nothing.
    Only the plots on the screen and four cells round it are settled; one a plot further out is kept (so
    walking to and fro across a plot's edge doesn't make its creatures anew) and anything beyond forgotten: a
    hundred and ninety-two slots in parallel arrays, nothing allocated after the first. A zone's table is
    written by kinds of ground (green, in bloom, crops, sand, bare, paved, snow, wet, pond, deep), not by its
    own tiles, since its wilds turn into the next zone's toward a border; what a table doesn't mention has a
    plain set of its own (`anywhere`). About three plots in ten of a zone's ground have something on them. Each kind has a way
    of going on (`Hopper`, `Flock`, `Flutter`, `Paddler`, `Leaper`, `Soarer`, `Roller`), and each frame the
    painter tells them who is walking about (us where the camera draws us, and everyone `EntityCollector`
    collected: players, mobs, townsfolk). What a creature shows is a pose and a beat of it, which the painter
    takes round its look's list of pictures, a sequence (scripts/CLAUDE.md, *Wildlife*): at rest a hopper's and a
    flock's beat goes `IdleBeats` (four) a second from a beat of its own, so a rabbit's list is its life at rest
    in quarter seconds (sitting, an ear flicked, sat up), and a hopper's run is four pictures a stride. **Those on the ground are sorted among the walls and the players**
    (`EntityCollector.fileWildlife`, after `collect`; an entry holds its slot's number, nothing is made to hold
    it): a rabbit behind a tree is behind it. **Those in the air are drawn over the depth pass** (`drawAir`),
    turned the way they fly (a bird's flying pictures are drawn from above, flying to the right; a butterfly's
    head up), their shadows on the ground under them with everyone's (`drawGround`), smaller and fainter the
    higher they are. A kind's picture is drawn its `size` times a canvas pixel a unit, about 1.2 (a fifth bigger
    than they were until 2026-12-09, when the owner found them tiny; a soaring bird 1.4, as it was). One sheet for
    all of them, 504 by 3672 texels, three texels a unit, a row a look and seven poses (`sprites/wildlife.png`):
    its pictures are decoded (43 ms) by whoever loads the map and handed to the GPU in the world's first frame,
    behind its fade (`WildlifeSprites.warm`, 1.6 ms), 9.7 MB with its two halvings. It was 288 by 2448 at two
    texels a unit, 3.8 MB, until the redraw of 2026-12-09, which measured (render bench, Citadel's pastures,
    `--at=549,400`, six players, eight shots, three alternated pairs a tier, the old sheet and classes against
    the new): the frame's build 2.63-2.74 against 2.69-2.73 ms at High and 2.35-2.41 against 2.36-2.55 at Medium,
    the GPU's frame 13.48-13.57 against 13.48-13.57 ms, 4.7 KB allocated a frame either way, fragments 30.33 against
    30.41 million at High (the depth pass 3.52 to 3.62: the pictures a fifth bigger) and 18.28 against 18.30 at
    Medium, graphics memory 231 against 236 MB.
    A wisp is no picture, only a light, and so is a glowing moth's halo and a drone's lamp: added, and in a
    dark zone a light in the light map too.
  - **By tier** (gl/CLAUDE.md, *Graphics quality tiers*): High has all of it; Medium half the wildlife (every
    other plot's) and the rest; **Low none of it**, the frame built and filled as it always was (the curios
    are the map's and are drawn at every tier, turning; they don't sway there).
  - **Measured** (2026-12-04, M4 iMac, 1080 lines, the render bench standing by a windmill in the Citadel's
    pastures with six players and eight shots, `--mmo --map=realm/citadel.json --at=549,400 --nofinish`: the
    zone with its curios and everything on, against the zone as it was before any of this, its old map and
    `--still`, which the bench has for this; three pairs alternated a tier, twice over, the second time with
    the wildlife as thick as it ended up):

    | | a frame built (render thread, ms) | allocated a frame | fragments shaded a frame | graphics memory |
    |---|---|---|---|---|
    | High, as it was | 1.85, 1.74, 1.76; then 1.97, 1.97, 2.01 | 3.4 KB | 17.10 million | 144 MB |
    | High, living | 1.86, 1.83, 1.92; then 2.00, 1.95, 1.99 | 3.4 KB | 17.22 (the depth pass 0.70 against 0.58) | 154 MB |
    | Medium, as it was | 1.72, 1.85, 1.91; then 1.97, 1.88, 1.89 | 3.4 KB | 16.83 | 142 MB |
    | Medium, living | 1.70, 1.91, 1.86; then 1.92, 1.93, 1.97 | 3.4 KB | 16.95 | 153 MB |
    | Low, as it was | 1.87, 1.88, 1.91; then 1.91, 1.95, 1.90 | 3.4 KB | 14.00 | 127 MB |
    | Low, living (its curios, and nothing else) | 1.80, 1.92, 1.88; then 1.86, 1.93, 1.92 | 3.4 KB | 14.04 | 135 MB |

    So a frame costs the GPU seven parts in a thousand more at High and Medium and three at Low, the render
    thread nothing that shows over the bench's own run-to-run spread (a twentieth at the most, in the first
    three pairs at High), nothing more is allocated, and a zone's curios and the wildlife's sheet are 8 to 11
    MB of graphics memory. **Not read: the GPU's own time, and how far apart frames came.** The owner's own
    client was drawing on the same GPU all through (with frames back to back to keep the GPU busy the bench
    would have stuttered their game), and for the second set the screen had locked, when JavaFX's pulse is a
    timer: what a frame took to build, what it allocated and the fragments it shaded hold either way; whether
    a refresh is ever missed is theirs to see, with the screen on.
- **A player is never still** (`SpritePose`, `PlayerPainter`; common/model `SpriteSheet`;
  scripts/SPRITES.md, *Poses*, for the art). Until 2026-12-04 a character standing was one frame of
  its sheet for as long as it stood, swollen and shrunk 2% to breathe, whatever it did: it attacked
  without moving, faced the way it last walked while it shot the other way, and showed its back as
  it walked to the right (the owner's word: "too static"). A sheet now has eight poses for each
  facing, and which is drawn is a function of the frame's time and what the client knows of whoever
  it is (`SpritePose.column`), nothing kept from frame to frame:
  - **Standing, it breathes**: the sheet's idle frames, columns 0, 4, 5, 4 round and round, 300ms
    each, each figure in its own time by its id, so a crowd doesn't breathe as one. What breathes is
    drawn in the art (shoulders up, a plume stirring, a glint up a blade), and nothing is scaled for
    it any more; the MMO's people who stand where their map puts them do the same (`NpcPainter`).
  - **Walking, it strides**: columns 1, 2, 3, 2, 85ms each on the frame's clock (it was five
    rendered frames each, so a walk at 120 Hz was twice as quick as at 60), and the standing frame
    is no part of a walk.
  - **An attack is its strike, then its recovery**: the strike's frame for 120ms from the instant
    the attack is made, then the ready frame (drawn back to strike, which is also where a blow
    comes back through) until 270ms, walking or not. Ours is from the moment we fire or cast
    (`Attacks.attacked`), everyone else's from the moment the server says their projectile was
    thrown (its SPAWN: `EventAnimations.recordAttack`, `attackSeen`; a mob's and a town's people's
    too, being players to the client). **A charge is held in the ready frame**, and let go as the
    strike.
  - **It faces what it is doing, as the screen sees it** (`SpriteSheet.facing`, `facingAim`). The
    world lies as a diamond, a step up the screen being (-1, -1) and one to the right (1, -1), and a
    figure's row was picked by `Direction.fromMovement`, the world's own axes, which the game's
    rules go by: walking right showed the back, walking left the front. Now a step straight up or
    down the screen shows the back or the front, one straight across a profile, and on a diagonal
    of the screen a figure keeps whichever of the two it already had (the profile if neither).
    **An attack turns it to face its aim** while it is drawn, and it goes on facing that way until
    it next steps another way; a slam or a burst all round, aimed nowhere, turns nobody. Ours is the
    client's (`LocalPlayer.localFacing`, set by every step and attack); everyone else's is kept
    here, from the cells they are heard on (a knockback's slide turns nobody). `Direction` itself is
    untouched: where an unaimed shot goes and which way a fence is laid are the server's too.
  - **It is thrown toward its aim as it strikes** (`SpritePose.lunge`): 3.2 units along the aim on
    the screen at the instant, gone by the end of the strike's frame, quickest at first; the shadow
    stays where it is.
  `SpritePoseTest` holds the poses' timing and both facings (it fails with `Direction.fromMovement`
  put back for a step to the right). The menus' picked character is shown through the same frames
  (ui `SpriteGenerator.reelColumn`: a breath standing, an attack, a walk, in each facing).
- **A player stands on the ground** (`PlayerPainter`, `Constants.SPRITE_FOOT_LINE`). A sprite is
  drawn with its soles on the point of the ground its player is at: where its shadow and our ring
  are drawn, where a trap under it lies and where a shot at it arrives. A sheet's frame has room
  under the soles (they are on 60 of its 64 units: scripts/SPRITES.md, *Rendering pipeline*), so
  it is the frame's foot line that goes on the ground, not its bottom edge, and a sprite swells
  about that line as it breathes or is hit, the feet staying where they are. What is drawn on a
  player (a shield's bubble, a stun's stars, the glows, a death) is centred on the middle of the
  figure, 16.5 units above the soles, and the health bar and name hang from 40.5 above them: six
  clear of a bare crown and over the tallest hat a frame has room for (`PLAYER_MIDDLE_ABOVE_FEET`,
  `PLAYER_PLATE_ABOVE_FEET`). The menus stand their characters the same way (`WorldBackdrop.stand`,
  the character panel's hero).
  - Until 2026-11-10 a frame was stood on its bottom edge with the soles ten of its 64 units above
    that, so every character hung 7.5 units over the ground and 8.5 over the middle of its own
    shadow (27 pixels on a HiDPI screen, measured in the render audit's pictures): clear of the
    shadow's dark middle altogether, feet in the back quarter of the cell, standing still the top
    of a hop. In front of a wall the feet were 2.5 units from its foot and the ring lay out in
    front of them; behind one the whole figure showed over it, shins and all, where now the wall
    covers the legs it stands in front of. A knock-up's lift read as less than it was, since
    everyone was already off the ground.
  - Everything hung off the frame moved down with it and keeps its place on the figure: the plate
    is as far over a head as it was, the effects where they were on the body. The measurements
    are from the soles now, so they hold whatever a frame's margins are; `SPRITE_FOOT_LINE` is the
    one number that has to follow the sheets (`sprite_base.HEADROOM`), and `CharacterRosterTest`
    checks the roster's soles are on it.
- **Tiles are culled against the visible diamond, not its bounding box** — the screen rect
  maps to a diamond in world space, whose AABB holds ~2.7x as many cells as are on screen.
  `render` computes bounds in the projection's own axes (`u = wx - wy`, `v = wx + wy`) and
  clips each row (the ground: `rowLo`/`rowHi`, verified against brute force over 400 camera
  positions with zero tiles missed and 6% overdraw) or diagonal (the depth pass: `diagLo`/`diagHi`,
  rounded in, so exactly the cells on screen; `DepthOrderTest` checks it against brute force over
  400 camera positions and screen shapes). The depth pass walks a few diagonals further for the
  entities (`entPad`), because a player sprite and its name plate hang above their own cell.
- **The ground is drawn as opaque diamonds** (`GLTileRenderer.drawDiamond`) — every ground and
  pool tile is exactly its diamond, so the ground pass draws each tile as a quad through the four
  corners, with blending off, and covers every pixel once. Drawn as the cell's bounding rect it
  shaded and blended the whole screen twice, since each tile's transparent corners lie under its
  neighbours (7.4 → 3.7 million fragments a frame at 2560x1440). Neighbours meet exactly because
  their shared corners are computed from the integer lattice (`u = wx - wy`, `v = wx + wy`), so
  they are the same floats. The tile's edge in the PNG is a staircase either side of the true edge,
  so the pixels just inside it sample texels just outside, which are transparent — and black in the
  PNG: their neighbours' colour is given them at load (*The terrain is filtered as the characters
  are*). `TileTest`
  checks every flat tile is its whole diamond and nothing outside it; `GRIDGAME_HOLECHECK=1`
  shows any gap in magenta. Blocks and props are still trimmed quads (`getTrimmedRegion` /
  `getTrimTopPx`), measured per cell at load, since they rise above their diamond. So a prop's art
  that reaches higher in its cell is more fill wherever it stands, which in a wood is most of the
  depth pass: a prop is redrawn within its old height (the natural props' redraw, 2026-12-10: the
  render bench in the Citadel's woodlot, `--mmo --map=realm/citadel.json --at=205,317`, 22.59 M
  fragments a frame in the depth pass against 23.01 before, and the same build time, allocation and
  graphics memory).
- **The background is only drawn where the map ends** — every cell's ground or block covers its
  own diamond (`TileTest` checks a block covers its footprint; a mass of rock covers every cell of
  it but its rounded corners, which have the ground beside them laid under them), so mid-map, which
  is most of a match, the background can't be seen at all. It used to be redrawn every few frames and blitted
  every frame anyway: a fifth of the frame's pixels, all painted over.
  `IsometricTransform.viewInsideWorld` decides it from the screen's four corners.
- **The cached background is flipped on the way out** (`flippedRegion`). It is drawn into its
  target with the world's projection, which puts the top of the screen at v = 1, and it was
  blitted with the plain full region, top edge v = 0: every background came out upside down —
  hills and trees hanging from the top of the screen, clouds along the bottom — wherever the edge
  of a map let it show.
- **The camera sits on the pixel grid** (`GameCamera.update`'s `pixelsPerUnit`, the scene
  target's pixels per unit). The terrain used to be sampled nearest-neighbour at a scale that isn't
  a whole number (80 texels onto 64 or 128 pixels), so at a sub-pixel offset which texels got
  doubled or dropped depended on the offset, and with the camera gliding between pixels every
  tile's detail crawled whenever anyone moved. It is filtered now, but an offset on the grid keeps
  the ground's diamonds' hard edges and the edge pass's lines steady. Entities still move smoothly:
  only the offset is rounded, never their positions. The mouse reads the same offsets. `CameraTest`
  pins it.
- **The terrain is filtered as the characters are** (`GLTileRenderer`): linearly, through two
  halvings. Picked a texel per pixel, every line and outline in the tile art was a staircase of
  doubled and dropped texels beside the characters' smooth ones, which is most of why the terrain
  read as cruder art than the characters standing on it. Filtered, a pixel reads a little round its
  texel, so at load each atlas cell is laid in a slot of its own with a four-texel gutter of its own
  border texels round it, and its clear texels take the colour of the art beside them, ring by ring
  (`GLTexture.padTransparentRings`): a sample at the edge of a cell, or a halving of one, never
  reads the next cell in the atlas or the black a PNG leaves in a clear texel. Without them every
  corner of the ground's diamonds carried a dark dash. On the render bench (the Hive, and the Meadow
  with the edge pass off) it costs nothing that shows. The texture is 9MB with its halvings (6MB
  before), and the process's footprint is what it was: the texture is built a slot at a time, the
  halvings made by `GLTexture.halve`, in three small buffers. With the volcano's, the graveyard's
  and the desert's tiles (56 in all) it is 12MB, and the one row of tiles the PNG is, 4928 texels
  across in slots, is wrapped into two bands of 28 so the texture stays inside 4096 across, which
  is all the oldest GPUs this runs on promise. **As many bands as keep each to 46 slots** (`GLTileRenderer.bandsFor`,
  2026-12-12): the 140 tiles of the fourteen zones were four bands of 35, 3,080 texels across, the fourth from tile 105
  drawn in every golden frame with the MMO's grounds in it, and the 148 of the fifteen (the Arcanum's eight, the same
  day) are four bands of 37, 3,256 across, the fourth from tile 111, and the 156 of the sixteen (the Carnival's eight)
  four bands of 39, 3,432 across, the fourth from tile 117, and the 164 of the seventeen (the Ironpeaks' eight, 2026-12-13) four bands of 41, 3,608 across, the fourth from tile 123, and the 172 of the eighteen (the Reef's eight, the same day) four bands of 43, 3,784 across, the fourth from tile 129: every cell of the grid a zone, and a fifth band begins at 185. Worked out from the texels the tiles came to, as it was,
  139 tiles had been three bands of 47, 4,136 across (the Metropolis's last tile to the footing's), and 185 would
  have been again; a zone brings six to eight, so four more zones are four bands of 43 and eight more five of 41
  (`TileAtlasTest`, every count a byte names). Halved by the driver
  (`glGenerateMipmap`) it took 11MB more graphics memory than it holds, and a 7MB copy of the
  atlas, freed, stayed dirty in the process all match (macOS keeps a large freed block). It loads
  in ~90ms at the start of a match.
- **Name plates, health bars and damage numbers are drawn over the finished frame** — after
  the composite, at the display's full resolution, with the world's projection so each lands
  where it did. In the scene they were only as sharp as the scene (a third of the display's
  pixels at Low), dimmed by the light map and tinted by the grade: a white damage number on a
  dark map was muddy grey, a pale yellow one on snow all but invisible. Damage numbers now have
  a heavy eight-copy outline; a name on its dark plate needs no outline at all, which was four
  more copies of every glyph. Name text is 12 world units high (it was 14 with a wider plate,
  and a crowd's plates covered the heads of whoever stood a row behind). The overlay fades in
  with the match, as the world does.
- **A hit draws blood** (`world/BloodPainter`, which draws it, and `world/Blood`, which works it out;
  `HitLog` in client/game). Every hit the server tells us of (a HIT or a PIERCE: a shot, a splash, a
  slam or an explosion catching someone; never a shielded or phased player, whom nothing strikes)
  splashes a star of red out of the wound for a moment and spurts a few drops of blood from the
  middle of the struck figure, where it is drawn: 5 for the
  lightest blow, more the harder the type can strike, 12 at most (`Blood.dropsFor`; an arrow's 25 is
  8), and none for a type that can hurt nobody (a haste). They fly away from the projectile: from
  where a blast went off, and the way a shot was going, since a shot's hit circle can find a figure
  from just past its middle (a melee swing does); about a quarter of them back out the way it came;
  all round for a slam on top of them. Each arcs down under a gravity snappier than the world's (460
  units a second each second; a figure is 48 units), slowing as it flies out, and lands within two
  cells, leaving a splat where it lands on ground anyone can walk on (none in water, a
  wall or off the map): spreading for 60ms as it lands, darkening as it dries, fading out between
  2.3 and 3.5 seconds after the hit. A drop in the air is a glossy crimson teardrop (the blood drop
  item's crimson, `generate_items.blood_drop`) with a dark wine rim and a shine on its lit side,
  drawn out behind it the faster it goes, drawn over the frame after the blasts' air layer, so it
  shows over the hit's own flash; a splat is a cartoon puddle, its edge in lobes, splashing out a
  little past its size as it lands, glossy at its heart up toward the light while it is wet, darkening
  to the wine of its rim at its edge, a fleck or two thrown past a big one; it is drawn with the
  ground before the traps, so a trap still reads where
  a fight has been, and under the players' shadows and whatever stands in front of it. Blood is
  opaque and deep red, never added as light: the hit's flash (`GlowEffectPainter`) is a glow in the
  colour of what struck, which on sand and snow adds next to nothing, and in a firefight is one glow
  among the shots' and the blasts'. Hits were hard to see (2026-11-13).
  - Each hit is heard once, in order, through a ring the packet thread writes and the render thread
    reads (`HitLog`: who, where the projectile was as it struck, its heading and type, when), so a
    fan's three shots striking in one tick are three spurts. The renderer takes them as each frame
    begins (`BloodPainter.collect`, after the entities are collected), from where the struck player
    is drawn then, lifted with them if knocked up; a hit heard longer ago than a spurt lasts (before
    this match's window drew anything, or under the game over screen), on someone who has left, or
    more than a screen away is dropped.
  - Every drop's whole flight is worked out as its hit is taken, from a seed of the hit's own, and
    where it is at any moment is a function of the time since the hit (`Blood.flight`, `velocity`):
    frames at any rate draw it the same, the golden frames' stopped clock draws one moment of it, and
    nothing steps it from frame to frame. It is timed on the frame's time of day (`frameTimeMs`), as
    the hit's flash is. 96 spurts are kept, the oldest giving way.
  - It costs nothing that shows. On the render bench with `--hits` (the Hive at 67,65, High,
    4480x2404, 16 players, 150 travelling projectiles, every blow a hit: 21 a second, more than any
    real fight), built with and without it and run alternately, a frame took as long to build within
    the bench's noise (3.32 ms against 3.27 on its slower level, 2.01 against 2.02 on its faster), and
    the GPU shaded 0.07 million more fragments of 66.5 million. Taking hits and making spurts allocate
    nothing (`BloodTest`, which also holds every drop's arc, which way each kind of hit sprays, what
    bleeds and how much, and where a splat may lie); the golden frames `meadow_blood`,
    `snowglobe_blood`, `hive_blood`, `oasis_blood` and `caldera_blood` hold its look, players struck
    20ms to 2.9s before the frame.
  - **Redrawn juicier in the sprite quality pass (2026-12-09)**: a drop 1.4 times as big, glossy; the
    wound's splash, a star of red for 120ms; and a splat a puddle twice as wide, lobed, shaded in one fan
    (`ShapeBatch.fillFanShaded`: a glossy heart toward the light while it is wet, its body, a rim
    darkening to its ink at its edge), where a fan, a fleck and a sheen were each a layer of their own;
    a second fleck and a drop's shine only on the biggest. Against the old, with `--hits` it writes about
    as many vertices a frame and a tenth to a fifth more indices (counted, as for the traps), shades 0.08
    million more fragments (the splats are bigger), and builds a frame in the same time (48 players
    struck, three pairs: 3.11, 3.17, 3.12 ms old against 3.07, 3.04, 3.03 new), allocating nothing more.
- **In daylight a shot carries no light** (`RenderContext.projectileLights`, off for `sky`, `sea` and
  `snow`): its pool only brightened the sand or snow round it toward white, washing out the pale
  projectiles in exactly the place they were hardest to see.
- **A trap reads on every ground** (`world/TrapPainter`; design/traps.md, *Drawn*). Each kind fills
  most of its cell (32 units of its 40), inked in a dark version of its own colour on a seat of
  darker ground, with something bright on it: white teeth, a yellow-and-black hazard band, a
  glowing split, a white-hot or pale glyph, silk. The ink and the seat carry it over snow and sand,
  the bright part over the dark floors, and on a dark map a rune, a pod and a lit diode light the
  ground round them. Something on each moves, on the frame's clock and each trap in its own time:
  ours and our allies' send a ring out over the ground they watch as they arm and every three
  seconds after, and every armed trap catches a glint now and then, which is how an enemy's (drawn
  at half strength) is found. The glows and glints of all of them go into one additive pass after
  the traps, so the blend switches once a frame, not once a trap. They were flat decals 24 units
  across in their own colour: the snare's pale web was gone on snow and ice, the bear trap's tan in
  sand and paths, and an enemy's, at 30%, was nothing at all on most ground. Judged with the render
  audit's traps (*Readability audit*): the weakest ground for one of ours went from 0 strong (the
  snare on snow; 27-46 for the other kinds) to 47 (89-110 for the others), and for an enemy's from
  0 for five kinds of six to 38-99. Measured with the render bench's `--traps` back to back (the
  Hive, High, 16 players, 150 projectiles, 30 traps on screen), a frame takes as long to build
  within the bench's noise (1.7-2.4 ms against 1.8-2.0), allocates nothing more (3.1-4.2KB a frame
  either way, no GC), and the pass the traps are drawn in shades about half a million fragments
  more of the frame's 70 million. Every golden frame with no trap in it is byte for byte as it was.
  - **Redrawn bolder in the sprite quality pass (2026-12-09)**, the way the items are drawn: each kind
    inked round its whole silhouette, its parts in flat tones lit from the upper left with a hard white
    shine, and more of its own (design/traps.md, *Drawn*): the bear trap's iron jaws, the near one a
    step darker, fangs big and small by turns, coiled springs, a chain to a stake, a shiver now and
    then; the mine's shaded casing, rivets and steel fuse; the pod's three glossy lobes and warts, its
    breath a squash and stretch, a puff of spores now and then; the runes' band between two inked rings,
    marks long and short, a flame or two locked squares at the heart; the web trembling, its spider at
    the hub. Each pops onto the ground as it lands with a puff of dust, ours click (a star) as they arm,
    and each goes off with a cartoon burst of the moment and something of its own. What doesn't move (a
    tooth, a sigil, a spring's coils, the chain) is a table in the companion, moved to the trap each
    frame. Judged with the golden frames `traps_<map>` (every kind, ours, an enemy's, arming and going
    off, on grass and a path, snow and ice, sand, the Hive's deck, scorched rock and the graveyard by
    night) and the render audit's traps: ours' weakest ground went from 47 strong to 71 (the snare on
    snow) and 72-115 to 104-131 for the others, every median up 16 to 34; an enemy's is still drawn at
    half strength with its glint, and is found where it was hardest to (the snare's weakest 19 to 40,
    the bear trap's 29 to 46). It costs a trap about a quarter more vertices (313 to 393, counted by a
    counting `DrawStream` put first on the bench's classpath for both builds: a count holds on a busy
    machine where times don't), its pass 0.2 million more fragments of the frame's 62.6 with 30 traps
    (+0.3%) and nothing more allocated; a frame took as long to build and to draw within the bench's
    noise (the Hive, `--traps --barriers --hits`, three alternated pairs: High 7.25 ms against 7.31 of
    build on a machine another program was loading, the GPU's frame 19.2 against 19.0; Low 4.60
    against 4.73 and 12.5 against 12.7). **Use plain ovals for its parts**: `fillOvalSmooth` is four
    times a hard oval's vertices at a trap's size, and three smooth silhouettes were most of the first
    draft's pod.
- **A barrier is a wall of light, its ends plain** (`world/BarrierPainter`; design/barriers.md,
  *Drawn*; redrawn 2026-12-09). Its sheet is two ribbons, one over the other and never over each
  other (`fillRibbonGradient`): deepest at its foot fading up to a belt a little past halfway, then lit
  again in its team's light under its crest, where it was three translucent bands laid over one
  another. Up its height it is on average as opaque as those three were (about 0.24), so nothing behind
  it is hidden more than it was. A diamond lattice of light across it (two ways of slanted lines,
  drifting, a sheen running along them) is what makes it read as a force field and not a pane of
  glass; its crest is a polyline with a point every half cell (`CREST`), a soft glow, an ink line (its
  pale edges were lost on snow), its colour and a white-hot core, shimmering, and a ripple runs out
  along it from where a shot struck (`wave`, 520ms). At each end an edge of light and a crystal bobbing
  over it say how far it reaches. A first draft had posts at the ends and studs where its pieces meet,
  and read as a fence: nothing on it may look like a post or a rail. A shot's mark (320ms) is a flash,
  cracks in its plane, sparks off its face and a ring; going up it flares, going down it breaks into
  shards. It costs about 210 more vertices a barrier and 0.01 million more fragments a frame for the
  bench's four, and no more time within the noise (eight barriers, two pairs: 3.08 and 3.03 ms of build
  old against 2.96 and 2.76 new). The golden frames `barriers_<map>` hold it, facing every way on five
  grounds, going up, coming down and struck.
- **An item is drawn as the characters are** (`world/ItemPainter`, `ItemSprites`;
  `scripts/generate_items.py`, scripts/CLAUDE.md, *Item Sprites*). The items are sprites,
  drawn with the characters' own kit: flat cel tones, a hard shadow away from the light with the light
  thrown back along its edge, what is cut or struck (the gem, the star, the coin's star, the cross)
  faceted a flat tone a face, every part inked in a dark version of its own colour, the contour ring
  round the whole (redrawn richer in the sprite quality pass, 2026-12-09: the same cells, the same
  size, the same draws, so a frame costs what it did). A cell of their
  atlas is 128 texels for the 40 units it is drawn across (a texel a pixel at High on a HiDPI screen
  at the camera's widest; a character's frame is 128 for 48), filtered linearly through two halvings
  as the characters' and the terrain's atlases are, so at every tier an item is exactly as smooth as
  the figure beside it. They were built every frame out of the shape batch's hard-edged polygons: a
  flat six-sided gem with half-unit lines to its middle, a heart of two discs and a triangle, none
  of them inked. Beside inked, shaded, filtered sprites they read as placeholders, and at Low, where
  the world is drawn at a third of the display's pixels and scaled up, every edge of one was a
  coarse staircase in a frame where everything else was smooth (2026-11-13). The HUD's inventory
  showed the same shapes, and shows the same sprites now (`drawIcon`).
  - **It floats over the middle of its cell**, its middle 16 units above the ground, rising and
    falling 2, over a soft shadow on the point of the ground it lies at, where a player's is. It was
    drawn centred on that point with its shadow 13 units under it, in the cell below. Each kind has
    a life of its own: the gem turns (eight frames are an eighth of a turn of an eight-sided stone,
    so they loop, 90ms each), the heart beats, the star rocks ten degrees either way and the shield
    and the fence four, and a glint comes and goes on each every 1.7 seconds at one of three places
    (the atlas's twinkle, white, four needle rays and a shorter cross between them, with a thin line
    round it, which is what shows on snow). All of it
    is placed by the frame's clock, each item in its own time (its id). The old ones moved by
    counting frames, twice as fast at 120 Hz as at 60.
  - **What lies under it is drawn with the ground** (`drawGroundMarks`, before the players'
    shadows): its shadow, and the light it sheds, every item's in one additive pass. A wall in front
    of an item covers them as it covers a trap. Round the item itself is a soft disc of the same
    light, blended as everything in the depth pass is, so the blend never changes for an item and
    the wall covers that too. In daylight (`projectileLights` off) an item sheds no light on the
    ground, as a shot sheds none, and the disc is at two fifths: added light only washed sand and
    snow toward white, the item's own shadow with them, and there the ink, the contour and the
    shadow carry an item as they carry a character. The old glows (two ovals up to 84 units across and two turning wedges of
    light, per item) went into the additive pass after the whole depth pass, over any wall in front.
  - **It pops into being once, and goes with a puff when it is taken** (`world/ItemTrack`). Every
    item on the client's ground is looked at every frame, on screen or not (`collect`): one is new
    the first frame it is there, and grows from nothing a little past its size and back over 420ms;
    one that was on screen a frame ago and is nowhere now was taken, and swells, rises and fades
    where it floated over 220ms (`drawTaken`, after the depth pass) in ten sparks, little stars of
    light on a dark map and of the item's own colour in daylight. The painter used to remember only
    the items it had drawn: walking away from one was taken for a pickup, its sparks thrown at the
    screen's edge, and walking back to it made it pop into being again. The sparks were hard
    six-sided dots that all began on one point. After a gap between frames (the game over screen, a
    rejoin, a replay's jump) nothing is shown going. An item is known by its id, since the client
    makes a new `Item` whenever its SPAWN is said again.
  - It costs nothing that shows. On the render bench (the Hive at 67,65, 16 players, 150 travelling
    projectiles, ten items in view), the old painter's classes put ahead of the new on the
    classpath for every other run: a frame took as long to build within the bench's noise (Low: 1.29
    to 1.91 ms against 1.28 to 1.91) and allocated a little less (3.6KB against 4.0KB), and in a
    quiet scene at High on 4480x2404 the GPU shaded 34.95 million fragments a frame against 35.24:
    the old glows were 0.56 million in the effects pass, the new shadows and light add 0.14 to the
    ground marks and the sprites and their discs 0.12 to the depth pass. The atlas is 1.3MB of
    texture with its halvings. An item's sprite is one more texture among the depth pass's two, so
    an item can end a draw call either side of it; ten of them showed in nothing measured.
  - `ItemSpritesTest` holds the atlas to what the renderer takes it for (a cell for every frame,
    each item in the middle of its cell and clear of its edge, the gem's frames stepping round, each
    item in its own colour); `ItemTrackTest` and `ItemPainterTest` hold appearing and being taken
    (the second fails with the old remembering put back); the golden frames `meadow_items`,
    `snowglobe_items`, `lagoon_items` and `hive_items` hold the look, each kind twice at two moments
    of its motion. Judge a change to the art with `scripts/item_gallery.py` (the items beside a
    character on five grounds at High and at Low), then in those frames at `--quality=low`.
- **The character atlas is mipmapped** (two levels, 128px frames down to 32) and its sheets are
  padded like the tiles. A frame is drawn at 77px at High on an ordinary screen and 42px at Low;
  minified that far without a mip chain, bilinear filtering skips texels, and the one-texel
  contour that keeps a character readable broke up and shimmered as it moved.
- **The character atlas grows instead of reserving every slot** — sized for sixty-four
  characters it holds 128MB of texture memory, which kept for the whole session however few
  characters a match uses would be a real cost. A sheet is 1024 by 512 (eight poses for each of
  four facings: *A player is never still*; it was 512 square until 2026-12-04), four to a row of
  the atlas, which starts at 16 slots (32MB) and doubles to at most 64, 4096 by 8192
  (`SheetSlots`). The old texture is retired for `GLSpriteGenerator.beginFrame` to free at the
  top of a later frame — never mid-frame, where a batch may still hold queued vertices naming it.
- **A character's sheet costs a frame an upload** (`GLSpriteGenerator`). Reading a sheet's file,
  decoding it, padding its clear texels and halving it twice is 5 to 20 ms on an M4, and it was
  done on the render thread the first time a character was asked for, followed by the driver
  rebuilding the whole atlas's halvings (`glGenerateMipmap`). In a match that is the first frames,
  behind the fade; in the MMO's world someone new walks into sight every few seconds (a zone's
  mob, a town's eight looks, the players passing), and each was a frame 6 to 22 ms long. So:
  - **In a match's window a sheet is made ready on a thread of its own** (`inBackground`, which
    `MatchWindow` sets; the loader's thread, `SpriteSheets`): asked for as its character comes
    into the match or into sight (`preload`, from `GLGameRenderer`, a sight's reach before they
    are on the screen), it is read, decoded, padded and halved there, and the render thread
    uploads its three pictures into its slot at the top of a frame (`beginFrame`: two sheets a
    frame at most). Until then the character has no picture and whoever draws them draws nothing
    (`getSpriteRegion` is null, which every caller already took for a sheet that failed).
  - **A dev tool's renderer loads a sheet where it is first asked for**, by the same steps, on the
    render thread (`inBackground` unset): the golden frames, the galleries and a test draw one
    frame and keep it, and every character must be in it.
  - **A sheet's halvings are its own** (`GLTexture.halve`, as the tile atlas's are), uploaded
    under it level by level; the atlas is allocated with every level and cleared
    (`GLTexture.allocate`, `clearLevels`). The golden frames differ from the driver's halvings by
    one level of 255 (two in eleven frames) in the HUD's small busts and nowhere else.
  - **A full atlas grows behind the frames.** A texture can't be made bigger, so a bigger one is
    made and what the smaller held has to get into it. Copied on the GPU (`glCopyTexSubImage2D`,
    or a blit between two framebuffers) that was 60 to 75 ms of one frame on macOS, and decoded
    again in that frame, as it used to be, longer. So the smaller atlas goes on being drawn from
    while its sheets are decoded again on the loader's thread and uploaded into the bigger, two a
    frame, each character's picture changing over as its own arrives (`SheetSlots.awaitsMove`), and
    the smaller is retired when the last has. It doesn't grow again while it is still moving: a
    character who finds no slot meanwhile asks again a third of a second on.
  - **As tall as it gets, it gives up the sheet drawn longest ago** (`SheetSlots.take`). Sixty-four
    slots are twice the biggest lobby and fewer than the characters a walk through the MMO's
    world meets (a sheet is kept for any id a byte holds, `MAX_CHARACTERS` 256: at 128, as it was
    while no id went past 120, the mobs from the Snapping Turtle on were never drawn at all); the sixty-fifth used to be refused for good and was never drawn. Its slot is the
    one whose character was drawn longest ago, if that is a second or more (any not in this frame,
    for a renderer of single frames); with sixty-four different characters all on the screen the
    next still waits, and is said once.
- **Everything moving is placed at the frame's time** (`GameClient.frameNanos`). A match's frame is
  timed on the display's cadence (`gl/FramePacer`: gl/CLAUDE.md, *A frame is timed on the
  display's cadence*), and `MatchWindow` gives the client that time as each frame begins
  (`beginFrame`) and the renderer a clock that reads it (`FrameClock.onFrames`): our steps are taken
  by it (the input handlers), glided on it (`LocalMovement`, design/characters.md, *A step glides
  from when it fell due*), a dash and a knockback's slide are drawn by it, the projectiles are flown
  to it (`flyProjectiles`), and everyone else is walked on it (`RemoteMotion`, with the frame's
  paced delta). Anything with no window pacing it (a test, a dev tool) reads the client's own clock
  (`nanoClock`). The rest of the frame's time (`frameTimeMs`: a sprite's stride, a pulse, an
  effect's seconds left) stays the system's time of day, which their timestamps are on; a
  millisecond off there moves nothing a step's worth.
  - Our steps used to glide from the frame that took them, over the gap since the step before, on
    the system's time of day. A step is taken on the first frame after it falls due: at 60 fps a
    melee character's 53ms step comes three frames after the last and now and then four, and a
    ranged character's 50ms one on every third frame only while the frames keep exact time (a
    millisecond's wander or a busy machine puts some on the second or the fourth). Each step that
    came a frame early or late cut a glide short and jumped the rest, or ran it out early and stood
    still. Measured walking the Hive in the real loop and renderer (the screen on, 60 Hz), as the
    Ghoul: the sprite stood still in 18 frames of 470 and moved up to 1.68 times its pace in others,
    and the camera, which follows it (and draws us), moved the whole world under us 0.59 to 1.19
    times its average 20 pixels a frame (sd 14%); as the Spaceman on a busy machine, a third of the
    steps came off their frame, and the world moved 0.5 to 1.6 times its average (sd 22%). Glided
    from when each step fell due, the glides follow on from one another exactly: the same walks
    (the same steps on the same frames) are drawn at their pace to within 1% from frame to frame,
    the world scrolling 20 or 21 pixels a frame (the camera's whole pixels: sd 2%).
  - A dash was drawn on the cell it had reached, which comes a whole one every other frame or so (10
    cells in 350ms is 0.48 a frame): it moved in jumps of a cell. It is drawn along its line now.
- **Other players are walked along the cells they were heard on** (`RemoteMotion`, one per player
  in `EntityCollector`). Every cell the server puts them on is a waypoint; the drawn player walks
  from one to the next at the pace they come in at (measured, so a bot's slower walk, a slow and a
  boost come out right), keeping far enough behind the newest that a step that arrives a little late
  finds it still walking. Further behind than walking leaves it (a dash), it catches up; a
  move of more than 4.5 cells between two updates (a blink, a respawn) is drawn at once. It is
  never drawn past the newest cell, and it is sorted where it is drawn (*Everything is sorted where
  it is drawn*). It used to guess a velocity from the time between the last two changes it saw and
  run them on at it for up to 75ms after the news stopped, through whatever was in the way: two
  updates a frame apart read as 55 cells a second, and a dash (a cell a frame, 60 cells a second)
  ran the drawn player up to four cells past where it ended, into the tree that ended it, before
  pulling them back. Measured in a live match, a dashing player was drawn ahead of where the server
  had them in 18% of frames, up to 3 cells; now in none. `RemoteMotionTest` pins it; six of its
  seven cases fail on the old smoothing.
  - A walker keeps an even pace, but their cells don't come evenly: each step is taken on one of
    their frames, the first after it falls due (a 50ms step two, three or four frames after the
    last at 60 fps), and the network adds its own. So the pace is measured over the last 0.6s of
    cells unless the last quarter second is more than a fifth off that (a slow, a boost, a stop:
    then that); and the walk is eased toward having 45ms of its pace left to walk to the newest
    cell as the next one arrives (`BUFFER_S`, the most a walker's frame, a home network and the
    server's tick make a step late), judged at each arrival and averaged over four. Until 2026-11-12 the pace was the
    last quarter second's, moving with every step a frame early or late, and the walk kept 0.8 of a
    cell behind the newest, judged every frame: that rose a cell with each arrival and fell away
    till the next, so the walk sped up and slowed down with it three times a step, and in cells it
    was a third less time in hand for a diagonal walker (whose steps are 1.4 cells) than for one
    walking straight, so it caught up with the newest cell and stood still whenever one came a
    little late. Catching up begins past 2 cells or 0.13s of the pace, whichever is more, for the
    same reason. On a diagonal walk heard as another client steps it (its frames wandering a
    millisecond, the network 20-28ms), drawn by the real loop and renderer with the screen on, a
    frame's step was anything from nothing to 1.25 times the pace (sd 19%; 10 frames of 294 under
    half of it, 4 standing still), and is now 0.80 to 1.26 (sd 3.5%, none); over simulated walks
    on a Wi-Fi's 60-90ms, frames under half the pace went from 19-32 in ten seconds to under one.
    The price is that everyone else is drawn about 45ms behind the newest cell heard of them, where
    it was about 25ms.
  - **Since 2026-11-15 the server holds every step it relays for its tick's datagram** (up to 30ms:
    design/networking.md, *One datagram a tick*), so cells come on the tick's beat, not the
    walker's, and the walk keeps 45ms of its pace in hand (`BUFFER_S`, was 30), catching up past 0.13s
    of it (was 0.1). Simulated (`RemoteMotionTest`: walks at a ranged and a melee pace, straight and
    diagonal, stepped on the walker's own frames, 10-14ms each way and the tick wherever it falls), the
    old 30ms drew a walk relayed on the tick up to 28-92% off its pace in a frame now and then, a melee
    walker nearly stopping about once in 2,560 frames (sd 3.8-4.6%, against 1.7-3.3% before the
    tick); with 45ms, never more than 23% off (sd 3.1-4.1%). A bigger buffer alone made it worse, even
    without the tick: it put the walk past the old 0.1s into catching up more often. The price is
    15ms more: a walker is drawn 96-99ms behind where they really are, which was 63-66ms before the
    tick (81-84 with the tick and the old buffer), the network's 20-28 included.
- **A knockback is slid, not walked or jumped.** A push is a server move the server also counts as
  a knockback (design/combat.md), and a new count in a player's updates makes `RemoteMotion` slide
  them from where they are drawn to where it put them: out faster than anyone runs and slowing to
  a stop (`KnockbackSlide`, ~200ms for 3 cells, the same whatever pace they had been walking at),
  with the walk going on from its end. `PlayerPainter` holds their stride while it lasts (a shove
  is not a walk), and they are neither turned to face the way they were thrown nor shown
  teleporting (`OtherPlayers`). A short push used to be walked there at their own pace (a bot's
  at half a player's), a long one jumped, with a teleport's flash; the local player blinked
  there, and the camera glided after. Filmed through the real server tick, two clients and this
  renderer, the victim moved 9 cells in one frame under a Tidal Wave from three cells and 25 under
  a fan of gusts; now 3 and 5 cells over 9 and 11 frames, never more than a cell a frame.
- **An aim is drawn in one hand** (`AimArrowPainter`). Whatever is aimed, its aim is made of the
  same few things: a sheet of translucent gold lying on the ground in the shape of what it shows (a
  lane, a disc, a row of dots), rimmed in the HUD's gold (the aimed slot's rim: 1, 0.85, 0.51) with
  a dark ink line just outside the rim, and every edge faded over a pixel (gl/CLAUDE.md, *Smooth
  edges*). A lane is one band with rounded ends, fading in from just outside our ring, cut square at
  the end of its range, and a soft light runs out along it every 1.3 seconds (a dash's in 0.65, a
  charge's quicker as it builds); a disc where something lands has a dot at its heart, and a lane
  pointing at a disc stops a little short of it. The ink carries it over snow and sand and the gold
  over grass and the dark floors: four palettes were put side by side over snow, sand, grass and the
  Hive's teal, and the HUD's gold with a fill of (1, 0.78, 0.26) and the ink at 75% read on all four.
  It replaced aims drawn in hard-edged strokes, which looked cut out of the pixel grid: a lane was
  two pale cream rails with chevrons marching between them, crossing and doubling at every joint,
  rings and ellipses were staircases, the dots octagons, a dash's lane ran on under its landing
  ring, a gem's three shots were three lanes tangled into one another, and on snow and sand the
  cream was only its thin ink. What each kind of aim shows is in the two bullets below, and where it
  lies as we walk in *An aim moves with us*.
- **A charged shot's aim is a lane on the ground** (while we charge a primary that scales with
  charge): one lane on to where a full charge would carry the shot, filled as far as the charge would
  carry it now and only a faint promise beyond, so the charge reads as distance, with a disc where it
  would land now. It runs its whole reach whatever is in the way, through walls and props, though
  the shot will stop at the first of them: from 2026-09 to 2026-11 it was cut square at that face,
  but a lane whose length jumped with every wall the pointer swept past was harder to aim with than
  one that always shows the range (the user's call, 2026-11-08); the wall is there on screen to see,
  and the aim, drawn in the ground pass, runs under it. Its gold is deep
  as it starts and bright at full, when a ripple breathes off the disc as the gauge's does round our
  feet; never the gauge's white-hot, which on snow left only the ink. On a dark map weak lights 1.2
  cells apart light the ground it runs over: away from our own light the light map dimmed the gold to
  khaki, and lights further apart glowed in beads. Before the lane it was a translucent "cylinder"
  that read as a glitch: a slab 3.6 cells wide over a darker body, both in the player's random colour
  mixed with a green-to-red heat ramp (a grey-olive smear on the Hive's teal floor, a dirt track on
  snow); a spine of 14 separate quads whose width stepped at each; half-rings on one side of it only,
  racing along it on the frame count; and the whole throbbing twice a second. The golden frames
  `hive_charging` and `snowglobe_charged` (its whole reach through the trees) hold it.
- **An aimed attack shows where it will go** (`AimArrowPainter.drawAimed`). Q or E is aimed from its
  key to the click that casts it, and the primary while its button is held (design/characters.md,
  *Casting mode*), and while one is its aim lies on the ground, worked out by what the cast itself
  will do — except that a shot's lane always runs its whole range (as the charged lane does,
  above): a shot is a lane to the end of its range, through any wall in the way, rounded there, with
  the disc of the blast it sets off at the end of its range, an explosive's or a splash's; a gem's
  three shots, five degrees apart, are one lane widening to take them in; a fan is a narrower lane
  for each of its projectiles, each its whole range, and an arc at their reach; a dash is the lane to a disc where it ends
  (`GameClient.dashLanding`, over whatever lies between, as a dash goes), inside a thin ring of how
  far it can go, since it stops at the cursor; a blink is dots to a disc where it lands
  (`blinkLanding`: its whole range, short of the first cell it can't land on); a trap is dots to the
  ground it watches where it lands (`trapLanding`), inside the ring of how far it can be thrown. A
  slam goes off as its key goes down, so has no aim. It is gold while the click (or, for the primary,
  letting go) would set it off, and a dimmer stone grey while it wouldn't (the primary's half second,
  a ceasefire, a hold, a root under a dash or a blink), easing between the two over 70ms, with white
  lights rather than gold. An ability's shows as its key goes down and fades in over 90ms; the
  primary's only once held 60ms, so a click shows nothing. The HUD rings the ability's slot in the
  same gold or grey (`hud/AbilityBarPainter`), so which ability the next click casts can be read off
  the HUD too. The aim is drawn in the ground pass, so a wall or a tree in front of it covers it, and
  lit as that is on a dark map. `GameClientAimTest` holds what is shown to what is cast, and the
  golden frames `meadow_aim_blast`, `hive_aim_fan`, `colony_aim_dash`, `snowglobe_aim_blink`,
  `cell_aim_trap`, `meadow_aim_primary`, `meadow_aim_gem` and `colony_aim_ceasefire` (grey) how each
  looks, aimed by the first character in the roster with one (`devtools/HeldAims`, so a scene
  survives a kit changing).
- **An aim moves with us** (`world/AimGeometry`, which works out where it lies for the painter).
  Our cell, which every cast starts from, runs up to a cell and a half ahead of where we are drawn
  as we walk: a step puts us on the next cell at once (every 50ms at a ranged character's pace), the
  sprite glides there over the step, and the camera follows the sprite. The aim was worked out from
  our cell and drawn from the sprite, so it swung with every step, 20 times a second: filmed walking
  with the pointer still and six cells off, a lane's angle on the screen sawed between 150.8 and
  158.3 degrees in jumps of up to 5.7, while standing it pointed at 141.3, at the pointer; and a
  dash's, blink's or throw's landing hopped a cell at a time. The pointer was read into the world
  after each frame, with that frame's camera, too, so the aim drawn in the next was a frame of the
  camera's travel behind the crosshair. Now:
  - The pointer is read into the world as soon as each frame has moved the camera, before anything
    is drawn (`GLGameRenderer.onCamera`, which `MatchWindow` points at
    `GLMouseHandler.refreshWorldPosition`), and the aim runs from where we are drawn toward it, so
    walking with the mouse still it stays put on the screen, as our sprite does: the same walk holds
    the lane between 141.27 and 141.41 degrees, the camera's rounding to whole pixels. A cast still
    goes from our cell toward the pointer, so a shot and its lane meet at the pointer.
  - A landing is snapped to a cell as the cast snaps it, but from where we are drawn
    (`AimGeometry.openLanding`: each cast's own rule with nothing in the way, in its own arithmetic),
    and moved by whatever the terrain, the map's edge or a barrier takes off the cast's own landing.
    On open ground it moves exactly as we do, and standing it is the very cell the cast puts us or
    the trap on. What the terrain takes off is worked out from our cell, so it shifts as we step along
    a wall, and is eased (60ms, or 35ms for a change of a cell and a half or more), as the snapped
    landing is from cell to cell as the pointer sweeps it (35ms).
  - A controller's stick aims a way from our cell (`ControllerHandler`: a point ten cells out), not a
    point on the screen, so its aim keeps the stick's heading from where we are drawn
    (`RenderContext.aimAtPointer` is false while the stick aims, and in the dev tools, which set the
    aim point themselves and never walk).
  `AimGeometryTest` walks us as the renderer would and holds all of it: the aim not turning, a
  landing not moving on open ground and the cast's own cell standing, what a wall takes off shown,
  the stick's heading, and `openLanding` to the casts aimed every way at every distance.
  What it costs was measured back to back with the build before, alternating, in a copy of the
  render bench drawn into a hidden window (the screen was locked, which the bench's own window, made
  from the JavaFX thread, doesn't survive): the Hive, High, 2560x1440, 16 players, each kind of aim
  turning slowly round us. A frame took as long to build within the noise (0.8-1.2 ms both ways, its
  median jumping between two levels from run to run), allocated nothing more (1.7KB a frame, or 2.4KB
  with a trap aimed, both builds), and the pass the aim is drawn in shaded about as many fragments:
  0.05-0.16 million against 0.06-0.22, a fan's three lanes 0.11 against its spokes' 0.06, of the
  frame's 15.5. A lane's stations are a quarter of a cell apart only where its fill changes along it
  (as it fades in, round its light) and a cell and a half apart elsewhere, which halves its vertices.
- **The pointer is ours** (`hud/CursorPainter`). Over the match's window the system's arrow is
  hidden and the renderer draws a crosshair where the mouse is, last, over everything, the HUD
  included: the arrow, small and thin, was lost in a fight among the blasts, sparks and name plates.
  It is a gold ring with four white ticks crossing it and a white dot on the hotspot, 40 units
  across (macOS's arrow is 10 by 17), every line inked and the whole casting a soft shadow: the
  ink carries it over snow, sand and a blast's white heart, the white and the gold over the dark
  maps. Tried over the golden frames' firefights on four grounds at 1x and 2x, a white crosshair
  the size of the arrow read as one more name plate (white on dark ink is what a plate is), and a
  cross with no ring was lost among the sparks; the gold ring is on no plate or panel and stayed
  easy to find on every ground. It is drawn from a picture made once with Java2D at the display's
  pixel density and put down a texel to a pixel: the shape batch's shapes have hard edges, which
  make a ring a staircase at 1x, and this is the one thing the eye is always on. The picture is an
  odd number of pixels across at 1x, so the hotspot is a pixel's centre and a 3-unit line covers
  three whole pixels, and even at 2x, where the hotspot is a corner (`artSize`, `cornerPx`).
  - It is drawn by a call of its own after the frame (`GLGameRenderer.drawCursor`, from
    `MatchWindow`), where the mouse is as the frame is finished (`GLWindow.readPointer`) rather than
    where it was when the frame began. A pointer the game draws is still a frame or so behind the
    hand, where the system's is moved by the window server; every game that draws its own crosshair
    pays that, and the aim and the way we face are that far behind anyway, so the crosshair is on
    what we are aiming at.
  - It is only drawn over the window's content while the window has the focus: over the title bar,
    another window, or with another app in front, the system's pointer is showing and ours would be a
    second one. Nor while a controller's right stick aims (`ControllerHandler.stickAiming`): the aim
    is the stick's then, and a crosshair where the mouse rests would lie about it.
  - The system's is hidden by a blank cursor on the window (`GLWindow.hideSystemCursor`), not
    `GLFW_CURSOR_HIDDEN`: on macOS GLFW hides that for the whole app (`[NSCursor hide]`) and shows it
    again only when the mouse leaves the window, so a match window closed under the mouse, which is
    every game over, would leave the menus with no pointer. A cursor set on a window is that
    window's alone, and `GLWindow.retire` puts the arrow back before it hides the window.
  - Measured with the render bench (the Hive, 16 players, 150 projectiles, back to back), it costs
    nothing that shows: a frame took 4.5 and 5.0 ms to build without it and 4.5 and 5.3 with it,
    within the bench's noise, and allocated 3.6-3.8KB either way (the picture is made once, at the
    first frame). `CursorTest` holds the picture (whole at every scale, the dot on the hotspot, put
    down on whole pixels) and where it is ours; the golden frames `hive_cursor` and
    `snowglobe_cursor` hold it where we aim, and the render bench draws it circling the screen.
- **The camera's zoom** is the player's (`RenderQuality.zoomPercent`, `GameCamera.playersZoom`). The
  widest view, 100%, is `Constants.CAMERA_ZOOM` (1.6 of the window's units a unit of the world), the
  view every match had before the setting (2026-11-13); the player can come in to 200% in steps of
  10, in the settings' card (ui/screens/SettingsDialog) or the match's menu (below), kept with the
  quality and the resolution. Nothing else changes it (gl/CLAUDE.md, *Graphics quality tiers*) —
  but that in the MMO's world, where each player is told only what is near them, a window that
  would show past what its player is certain to be told of is drawn closer in until it doesn't
  (`Sight.zoomToFit`, taken with the player's zoom in `GLGameRenderer.render` while
  `client.toldByRange`: a 1080p or 1440p window is as in a match, a 4K one at 100% scaling 147%;
  design/mmo.md, *Told only what is near*). Its edges would otherwise show ground where someone
  stands and nobody is drawn.
  - The renderer reads it each frame: the view is the window over it (`canvasW`, `canvasH`), and the
    culling, the light map and the particles follow; the cached background is drawn again when the
    view changes size. The camera keeps the zoom of each update, so the mouse is read into the world
    with the frame's own (`screenToWorld`), and a shake moves the view as far on the screen at any
    zoom (`CameraTest`).
  - **Name plates, health bars and damage numbers keep their size on the screen.** They are drawn in
    the widest view's units, each where its player is drawn times the zoom over the widest
    (`RenderContext.overlayScale`, in `WorldOverlayPainter`). Drawn with the world, they grew with it:
    at 200% a plate was wider than its character, and a crowd's plates buried the fight (the golden
    frame `meadow_zoomed` is that crowd).
  - Zoomed in, the art is magnified: on a HiDPI screen a tile's 80 texels across its 40 units are 3.2
    pixels a texel at 200% (1.6 at 100%), a character's frame 1.9 (1.2). The filtered atlases keep it
    soft rather than blocky.
  - At 100% every number in the frame is what it was (the factors are exactly 1, and a product with
    1 is the number itself): built from one snapshot of the tree with and without the zoom, every
    golden frame but the two zoomed scenes came out byte for byte the same, at High and at Low. The
    dev tools draw at 100% unless `--zoom=` says (the render bench's `--zoom=200`).
  - Closer is a little cheaper on the whole and dearer at its worst: on the render bench (the Hive at
    67,65, High, 4480x2404, 16 players, 150 shots that travel, alternated with 100%), at 200% a frame
    took 1.44-1.46 ms of CPU to build against 1.52-1.53 and the GPU 13.6 ms on average against
    14.3-14.7 (fewer cells on screen), but 22.7 at the 99th percentile against 17.6-18.0: a blast or
    a glow covers four times the pixels.
- **The menu Esc brings up** (`MatchMenu`, which lays it out and says what each control does, and
  `hud/MatchMenuPainter`). Esc used to arm leaving the match, the HUD asking for a second within three
  seconds; it brings up a menu now, and Esc again, or Resume, puts it away. A card of the menus' dark
  glass over a shade: the graphics quality, the resolution (the display's own and those below it, as
  the settings' card offers them), the camera's zoom (a step out, a track, a step in), Leave match (End
  practice in practice) and Resume, and the keys worth knowing. Each setting is taken and saved as it
  is picked, as the settings' card takes it, and seen at once in the match under it.
  - Nothing pauses a match others are playing: it goes on round the card. The card can't be seen
    through: the name plates under it are white text too, and at 94% they read through it.
  - While it is up it has the keyboard, the mouse and a controller: nothing walks, aims, fires or
    casts, what was aimed or held is put away as it comes up (as the chat puts it away), a click it
    took fires nothing even let go of after it has gone, and the aim stays where it was. F7, F8 and
    F11 work as ever. The system's arrow shows over it (`GLWindow.showSystemCursor`), as over the
    menus, and the crosshair isn't drawn.
  - Leaving takes Leave pressed twice within three seconds: the first turns it red ("Press again to
    leave"), anything else pressed takes it back. That is what Esc's own two presses were for: a
    stray press never ends a match.
  - The arrow keys move between its rows and change the setting on one (held, they go on), Enter or
    Space presses the button picked (Resume, as it comes up); a controller's Start brings it up and
    puts it away, its pad, A and B work it. Where they are shows in sky blue once they are used.
    Words too wide for their button (a translation) are drawn smaller.
  - It costs the GPU the shade over the whole window: 1.0-1.6 ms a frame on the render bench at High
    on the 4480x2404 iMac (`--menu`), the CPU nothing that shows, and it allocates nothing more
    (3.7-3.9 KB a frame either way). Nobody fights from the menu.
  - `MatchMenuTest` holds the model, `GameClientMenuTest` the real handlers with it; the golden frames
    `meadow_menu`, `snowglobe_menu_leave` (at 150%) and `practice_menu_end` how it looks.
- **The MMO's quests** (design/mmo.md, *Quests*; `world/NpcPainter`, `hud/QuestPainter`,
  `hud/QuestPanelPainter`, `QuestPanel`). What each part is for, and what the first frames of each
  taught:
  - **A quest giver is a map's, drawn among the players.** `EntityCollector` files each of the
    zone's people (`WorldData.npcs`) on the diagonal of their cell with everyone else, so a wall in
    front of one covers them as it covers a player; they are in `standing` too, so their shadow is
    drawn with the players'. They wear a roster character's sheet (`NpcDef.look`, loaded with the
    match's characters), so **everything else has to say they are no player**: they stand still,
    facing us; their rim is gold where another player's is red; a soft gold ring lies under them
    (ours pulses, theirs doesn't); their plate is their own name in gold over what they are, in
    smaller grey, with no health bar; and the mark hangs over it.
  - **The mark is the one thing read from across the screen**: a gold `!` (a quest to take), a grey
    `?` (ours, under way), a gold `?` (ours, every kill made: theirs to take back), nothing once it
    is handed in. Lettered with the damage numbers' font and its heavy outline, thirty units tall in
    the overlay's units (the same size on the screen at any zoom), bobbing a couple of units, a soft
    gold glow behind the two that ask for something. It is noted in the depth pass and drawn over
    the finished frame, as a name plate is, so the grade and a dark map never dim it.
  - **The talk stands against the window's right side, not over the middle.** First it stood on
    the tray, centred, as the notices do, and covered both of us: the card is half a 720-line
    window's height, and we and whoever we talk to are in the middle of the window by definition. It
    is no wider than 38% of the window (`QuestPanel.talkWidth`), half way down, clear of the tray.
  - **A card doesn't shade or take the game**, unlike the menu: the talk has no shade at all (the
    world goes on beside it), the quest log a light one, and the input handlers give a card only
    its own keys and the mouse's clicks (`input/GLKeyboardHandler.questKey`, `GLMouseHandler`). The
    pointer over a card is still the crosshair: the aim still follows it.
  - **The tracker is down the left under our score and our purse of gold**, where nothing else is: the kill feed has the
    right, the chat the bottom left, the region's name the top middle. A row a quest (its name, what
    is to be killed and the count, a thin bar, lit for a moment as a kill counts: `questKillAt`), or
    "Return to" its giver in gold; five at the most, and fewer in a short window, with a count of
    the rest. Nothing while we hold no quest.
  - **The log scrolls** (`QuestPanel.scroll`, `rowsAbove`, `rowsBelow`): as many rows as the window
    has room for (six in a 720-line one), from the first scrolled to, the rest reached by the mouse's
    wheel over the card (`GLMouseHandler.onScroll`, a row a notch, a trackpad's fractions added up) or
    by the arrow keys and the pad, whose way down the rows brings each it stops on into view, scrolling
    no more than it has to. A thin bar in the card's margin beside the rows says where in the log they
    are, and the count of the rest stays under them. With nine quests in the world it never had to;
    with forty-five (fifty since the Hollow, fifty-five since the Tangle, sixty since the Aerie, sixty-five since the Shogunate, seventy since the Metropolis, seventy-five since the Arcanum, eighty since the Carnival), holding more than six is ordinary, and a quest under way past the last row could
    not be given up.
  - **Its words are made when the log changes** (`GameClient.questsVersion`, a count's string when
    its number moves, a giver's sentences broken into lines once: `TextLines`), never per frame, and
    its notices and the tracker's flash are timed on the frame's clock (`frameTimeMs`), so the golden
    frames hold them.
  - **A traveller on an escort walks with whoever has them, and is no longer where they waited**
    (design/mmo.md, *Escorts*). Drawn as anyone in the match is (a player of it nobody plays), but in the
    gold of the world's people: the givers' gold rim (`PlayerPainter`, by `Escort.is`, ours or anyone
    else's alike), their own name in gold on a gold-rimmed plate (`WorldOverlayPainter.Traveller`, the
    name made once a traveller), and their health under it, which a giver has none of. While anyone has
    them (the zone's word: `GameClient.travellerOut`), and once we took them home, the map's figure of
    them isn't drawn, nor its ring and plate (`GameClient.standsHere`, asked by `EntityCollector` and
    `NpcPainter`), and nobody is talked to there; fallen, they are back under the gold `!` of a quest to
    take. The tracker's row for one says the way home (the gate out of the zone we are in toward it, or
    into its town: `GameClient.escortNextGate`), over a bar of their health in leaf (whole until they are
    in sight); its words made again only when the way changes. The talk's well says whom to take and
    where ("ESCORT  Nessa, home to The Necropolis") and how many gates away. **As they
    come home, their thanks come up by themselves** (`QuestPanel.openArrival`, put up once by
    `QuestPanelPainter` from the client's `escortHome`, waiting for a frame after it was heard as a gain
    of gold does): the talk with nobody to stand by, up until it is put away, we walk up to someone other
    than whoever we stood by as it came up, or `QuestPanel.ArrivalMs` is over.
  The golden frames' `quest_giver_<zone>` (each zone's first on their own ground), `quest_giver_<key>`
  (the other seventy-four where each stands: the town's second beside the first, the wilds' three by
  their ways, the travellers on the first's other side, two players beside each for scale),
  `escort_talk_offer`, `escort_walking`, `escort_fight`, `escort_failed`, `escort_taken`, `escort_home`, `escort_log`, `quest_talk_offer`, `_underway`, `_ready` (the
  keyboard's ring on Later), `_thanks`, `quest_talk_wilds` (one of the longest offers, out in the
  Cinderlands' ash dunes), `quest_tracker`, `quest_tracker_long` (the longest titles), `quest_log`,
  `quest_log_many` (more than the window holds), `quest_log_scrolled` (the keyboard down it) and
  `quest_log_empty` are where it is looked at; `--lang=ko` and `zh_CN` for how the words fit.
- **The MMO's gold** (design/mmo.md, *Gold*, *The chest*; `world/GoldPilePainter`,
  `world/ChestPainter`, `hud/GoldPainter`, `ItemSprites`). What each part is for, and what its first
  frames taught:
  - **Gold on the ground is the items' coin, lying flat.** A pile is drawn from the one coin in the
    atlas (the atlas has no cell left for a heap), its cell drawn 23 units wide and 14 tall, so the
    disc is an oval on the ground about fifteen by nine: one for what a rat drops (under 15), three
    for a yeti's (under 50), five up to 250, seven for a fortune, set about the cell's middle and
    drawn back to front (`GoldPilePainter.coinsOf`, the offsets beside it). **From fifty up its sum
    is written over it** (`Gold.SumFrom`; the text is made as the pile is heard of, on the packet
    thread, `Gold.Pile.label`), in the gains' gold with the damage numbers' outline, noted in the
    depth pass and drawn over the finished frame with the name plates: what is seen from across the
    screen is the number, and a fortune lying in the open is what a fight goes to. Under that it is
    a mob's worth, and the coins say enough.
  - **It is tossed up as it falls** (thirteen units over a third of a second, growing to its size as
    it lands: it can't be taken for its first 0.4 seconds, `Gold.SettleMs`, and this is what that
    looks like), a glint comes and goes on it every 2.3 seconds, each pile in its own time (its
    number), and **it goes in a few sparks** where it lay (`drawGone`, read once each off the
    client's `goldGone`, as the gains are read): bright ones for one someone took, three dim ones
    for one that lay its minute out. Our own comes with its sum rising from the same place (the
    purse's word, below) and its sound.
  - Its shadow is on the ground with the players' and its light added only where the maps' own
    lights show (`projectileLights`), as an item's is. It is filed on its cell's diagonal by
    `EntityCollector`, so a wall in front of it covers it.
  - **The chest is the items' art, and sits where an item floats.** A coin, the chest shut and the
    chest open are three cells of the items' atlas (`scripts/generate_items.py`, cells 13 to 15),
    drawn with the same kit and filtered the same way, so they are as smooth as the figure beside
    them at every tier. An item bobs over its cell; a chest is heavy, so its foot is stood on the
    point of the ground its cell is (`ChestPainter.Foot`, how far down its cell's art the foot is:
    `ItemSpritesTest` holds the shut and the open picture to one foot and to that number, so the box
    doesn't move as its lid goes up) and it swells about that foot, never off the ground. Its cell
    is drawn 58 world units across where an item's is 40: a chest a little wider than a character.
    `EntityCollector` files it on its cell's diagonal, so a tree in front of it covers it, which is
    part of how it is hidden.
  - **It says by itself whether it can be opened.** Guarded: still, a little dimmed, a dull red
    light under it. Free: breathing, gold light pulsing on the ground round it (added light only on
    the dark maps, `projectileLights`; a ring and a wash of the gold's own colour everywhere, which
    is what shows on grass, sand and snow), and a glint every 1.3 seconds at one of three places on
    it, which is what is seen from across the screen. Opened in front of us: the open picture for
    1.1 seconds, fading over the last of it, gold light rising off it and twenty-six coins thrown up
    out of it (`drawOpened`, after the depth pass, as an item taken is shown going).
  - **Our purse is a pill under our score** (`GoldPainter.PurseTop`): a coin and the sum, its
    thousands apart, tinted gold and its coin swollen for half a second as more comes in. The
    quests' tracker begins under it (`QuestPainter.TrackerTop` is worked out from it).
  - **A gain rises from where it was earned**: a coin and `+7` in gold with the damage numbers'
    heavy outline, from where the gold lay, 46 units up over a second and a half and
    fading over the last third; a hundred and more (a quest's pay, a chest's hoard, what someone
    dropped by dying) bigger (24 units for 15) and higher. Drawn in the overlay's units with the name plates, so it is the same size at any zoom
    and the grade never dims it. They are read off the client's `goldLog` once each
    (`takeGains`), timed from when each was heard, on the frame's clock: one from after the frame's
    time waits for the next frame (the packet thread stamps as the frame is drawn), and one more
    than 1.2 seconds old (frames not drawn for a while) only lights the purse.
  - **The prompt is the quests' own**, in the same place, and never both: with someone to talk to,
    F talks. A chest in reach says `F  Open the chest` in gold, or, while a guard lives, in a
    notice's berry and with no key, that it is guarded and by how many.
  - **Its words are made when what they say changes** (the purse's sum, the prompt's count, a
    notice), never per frame; a gain's text is made as it is taken off the log.
  The golden frames' `gold_chest_<zone>` (the chest on each zone's own ground beside one of its
  camps: guarded in the Wildwood, the Necropolis, the Colony, the Dunes and the Hollow, free in the
  rest, the prompt and the purse with it), `gold_chest_opened`, `gold_drops` (piles of 7, 30, 85 and
  1,254, one in the air as it falls, one we took a moment ago with its sparks and its sum rising,
  one someone else took, and a quest's pay) and `gold_dropped` (the notice of what we dropped, the
  purse empty, the pile under us) are where it is looked at; `--lang=ko` and `zh_CN` for how
  the words fit.
  - **What it costs, at its heaviest, is a third of a millisecond.** On the render bench with `--mmo
    --gold` (the Citadel's wilds at 160,499, High, 4480x2404, 16 players, 150 travelling
    projectiles; a dozen piles lying round us, one falling and one taken every twenty frames, so four
    or five sums rising at once, the chest two cells off, guarded and free by turns: far more gold
    than a fight has in view), run three times by turns with the same scene without it: a frame built
    in 4.12, 4.39 and 4.49 ms of CPU against 3.90, 4.00 and 4.30 (0.2 to 0.4 more), the GPU done in
    19.5, 19.8 and 20.2 ms against 19.0, 19.1 and 19.5 (0.5 to 0.8 more), 4.3 KB allocated a frame
    against 3.9 to 4.0 (the piles' three iterators, and the bench's own making of a pile on the
    render thread), no collections either way. Each pile first put a light of its own in the light
    map: a dozen of them were another 0.3 to 0.8 ms of the GPU's frame, for a glow the ground marks
    already give the dark maps, so a pile has none. The chest alone, before there were piles,
    measured within the bench's noise.
- **The MMO's shops** (design/mmo.md, *Shops*; `world/NpcPainter`, `hud/QuestPanelPainter`, `QuestPanel`,
  `hud/GoldPainter`). A shop's keeper is one of the world's people, drawn as a quest giver is, behind the
  counter of their town's shop; their talk is their goods.
  - **Over a keeper's plate hangs a coin**, the items' own, as big as a quest's mark and bobbing as it does in
    the same soft gold glow (`NpcPainter.Selling`): what is done here is spent, readable from across the room.
    The prompt over the tray says `F  Buy from Flint`.
  - **The shop's card is a third card of `QuestPanel`'s** (`openShop`, which `openTalk` opens for a keeper), so
    the input handlers, which hand every key and click to the panel, needed nothing new. It stands where the
    talk does, against the window's right side and no wider than the talk: the keeper's portrait, name and word;
    a row a good (`QuestPanel.GoodsRowH`): its picture in a well, its name and its price beside a coin on one
    line, what it does under them, running on under the price to its Buy (first drawn beside the price, the
    longest two lines were shrunk to fit; under it, every line is its full size in English, Korean and Chinese);
    Buy at the row's end. Our purse and how many items we carry at its foot, and Close. A good we haven't the
    gold for has its price in berry, its coin dimmed and its Buy dimmed glass; with no room every Buy is dimmed
    and the count is in the tray's gold. The keyboard's ring is the menus' sky blue.
  - **Its words are made once** (the goods' names, words and prices, as the card's words are), the keeper's
    when the keeper changes and the purse's and the count's when their numbers move: nothing per frame.
  - **A purchase is a notice**, under the region's name with the gold's others (`Gold.Notice`: bought, in the
    gold of news; or what was refused, in a refusal's berry), and the purse's sum and the tray's count
    changing; no gain rises from the keeper.
  The golden frames' `shop_keeper_<town>` (each keeper behind their counter, the coin and the prompt), `shop_card`,
  `shop_card_poor` (the keyboard on a row), `shop_card_full`, `shop_bought` and `shop_too_poor` are where it is
  looked at; `--lang=ko` and `zh_CN` for how the words fit.
- **The MMO's taverns** (design/mmo.md, *Taverns*; `world/DrunkPainter`, `DrunkLook`, `world/PlayerPainter`,
  `world/NpcPainter`, `hud/QuestPanelPainter`, `hud/GoldPainter`, the composite). A barkeep is one of the world's
  people as a shopkeeper is, behind their bar; their talk is their drinks; whoever drinks is drunk for a while, which
  everyone sees and the drinker sees most. What each part is for, and what its first frames taught:
  - **Over a barkeep's plate hangs a mug of beer**, the tavern's own art (`ItemSprites.mug`, `sprites/tavern.png`:
    a dimpled glass mug, its head of foam heaped over the rim, drawn with the items' kit), as big as a quest's mark, bobbing
    and rocking a little in the soft gold glow (`NpcPainter.Pouring`). The prompt says `F  Order a drink from Old
    Garrick`.
  - **The tavern's card is a fourth of `QuestPanel`'s** (`openTavern`, which `openTalk` opens for a barkeep;
    `layoutTavern`, `drawTavern`), where the shop's stands: the barkeep's portrait, name and word, a row a drink
    (its mug in a well, its name and price beside a coin, what it is under them, Drink), and at its foot our purse
    and how drunk we are, a word in the beer's amber and a pip for each drink in us of the six a barkeep pours.
    Drink is dimmed without the gold or with six in us. Its words are made once, as the shop's are.
  - **Drinking** (`DrunkPainter.drawDrinking`, after the drinker's figure in the depth pass, so in front of it):
    from the DRANK everyone in sight is told, a second and a half: the mug from the hip to the mouth, tipped back,
    three gulps with foam flying off its rim, and down with a puff of bubbles. On the side the drinker faces.
  - **A drunk figure sways** (`PlayerPainter.figure`): every copy of the figure (its rim and itself) drawn as a
    quad sheared about the feet's line, its head out to one side and back, the body a little from side to side
    behind it (`DrunkLook.lean`, `sway`), each person in their own time; and hops as it hiccups (`hop`). A sober
    figure is the very `draw` it always was. How drunk a figure looks is eased from the level its updates say
    (`Drunkenness`: in over 2.6 seconds, out over 4.5), so a level said never switches anything from one frame to
    the next.
  - **Hiccups** (`DrunkPainter.note` in the depth pass, `drawOverlay` with the name plates): "hic!" in a warm white
    with the damage numbers' heavy outline, popping out beside the head (which side, by when it began), rising and
    fading over 0.9 seconds. When is `DrunkLook.hiccupAge`: in windows of 3.2 seconds, each person's windows their
    own (by their seed, so a room of drunks doesn't hiccup on one beat; the golden frames' time sits on a window's
    edge, and with every window on one grid no hiccup could be caught mid-way there), whether and when in each by
    a hash. Bubbles rising off a drunk head were tried, and were specks on the name plate over it.
  - **The drinker's own screen**: the view sways under the HUD as the camera's own (`GameCamera.update`'s `swayX`,
    `swayY`, as far on the screen at any zoom as a shake: the mouse is read into the world with it, so every aim and
    shot goes where it always did); the composite's distortion carries a wobble (two slow waves across the
    picture), a second image of the scene drifting apart and back together past tipsy, a warmer, rosier grade and
    edges darkening on a slow beat (`PostProcessor.drunk`, `drunkWave`, `drunkGhost`, `drunkPulse`; gl/CLAUDE.md,
    *Post-Processing*); a hiccup jolts the view (a small shake); bubbles rise up the screen's sides under the HUD
    (`DrunkPainter.drawScreen`: rims of light with a glint, swaying as they rise and bursting short of the top, up to
    28 smashed); and a pill beside the purse (`GoldPainter.drawDrunk`) says how drunk, a mug rocking in it and the
    pips. The HUD, the name plates and the pointer never sway or double: they are drawn after the composite.
  - **Every motion is a function of the frame's time** (`DrunkLook`, each on a period of whole milliseconds), so the
    golden frames' stopped clock draws one moment of it and nothing is kept from frame to frame but the hiccups'
    notes, in arrays. Nothing is allocated (`DrunkLookTest` measures it).
  The golden frames' `tavern_keeper_<town>` (each barkeep behind their bar, the mug and the prompt), `tavern_card`,
  `tavern_card_tipsy` (the pill, the notice), `tavern_had_enough`, `tavern_drinking` (the mug at our mouth mid-gulp),
  `tavern_tipsy`, `tavern_drunk` and `tavern_smashed` (our screen at each level, a crowd at the bar swaying, one
  drinking, hiccups) and `tavern_crowd` (the same crowd seen sober) are where it is looked at; `--lang=ko` and
  `zh_CN` for how the words fit. Each is drawn with the room's name lettered as it was walked into come and gone
  (`Scene.titled = false`: a frame three seconds before the rest), since it covers the mug over the barkeep's
  plate. The sway and the hiccups are motion, and stills only show a moment of them: `--later=<ms>` draws every
  scene that much later on its clock, a frame of a film (`--scenes=tavern_smashed --later=0`, `200`, `400`...),
  and `render_bench --drunk` has it all moving, and measured.
- **The MMO's townsfolk** (design/mmo.md, *Townsfolk*; `world/PlayerPainter`, `world/WorldOverlayPainter`,
  `hud/RegionPainter`). A town's people are players to the renderer, wearing roster characters' looks,
  so everything has to say they are no player, and say who they are after:
  - **One of them is a friend until the town wants us**: rimmed in sky blue where another player's rim
    is red, its plate (its look's name) in a pale sky blue on a sky-rimmed pill, its health bar sky blue
    (`WorldOverlayPainter.Townsperson`). While the town wants us their rims are red, as an enemy's are.
    Told from a player by its id (`Townsfolk.is`), which allocates nothing.
  - **Whoever a town wants has WANTED over their plate**, in berry with the damage numbers' heavy outline,
    pulsing a little, and their name in a pale berry on a berry-rimmed pill (`WorldOverlayPainter.Wanted`):
    what a bystander reads from across the screen, since anyone may strike them without breaking the
    peace. The word is made once; nothing is drawn for the dead. Ours too, while we are wanted.
  - **While a town wants us** a pill in a notice's berry hangs under the region's name, its dot beating
    twice a second: "Wanted: the people of The Citadel are after you" (the region we were nearest as it
    began: `client.wantedBy`), made again only when that changes.
  - They are nobody on the scoreboard (`LiveStandings` leaves out whoever `Townsfolk.is`), and a KILL of
    one is a death and no more, as a mob's is; their kill of us is under "Townsfolk" in the feed and on
    the death screen, with their look's face.
  The golden frames' `townsfolk_<zone>` (each zone's people about its middle, one turned on a wanted
  player with a blow in the air) and `townsfolk_wanted_us` (the notice, our plate, their red rims) are
  where it is looked at; `--lang=ko` and `zh_CN` for how the words fit.
- **The MMO's hirelings** (design/mmo.md, *Hirelings*; `QuestPanel`'s hire card, `hud/QuestPanelPainter`, `hud/PartyPainter`,
  `hud/QuestPainter`, `world/PlayerPainter`, `world/WorldOverlayPainter`). One of a town's people, hired, walks
  with whoever hired them (up to six of them, a party), a player to the renderer as a traveller is; everything has to
  say whose they are:
  - **Ours is a friend at our side**: rimmed in leaf (the HUD's `Leaf`, a friend's), their plate the look's name in a
    pale leaf on a leaf-rimmed pill and their health leaf (`WorldOverlayPainter.Hired`); **two or more of ours have
    no name over them, their health in leaf alone** (`HiredInAParty`): six full plates within a couple of cells of us
    overlapped one another and buried our own (`hire_party`, looked at both ways). **Anyone else's** is rimmed
    red as the player whose side they are on, but on a steel-rimmed plate, the look's name in a pale steel
    (`HiredByAnother`): told from a player by their plate, which matters, since striking one is someone's hire ended
    (a quiet difference in the golden frames: whether it is enough is the owner's to judge).
    Told by their ids (`Hireling.is`, `GameClient.isOurHireling`), allocating nothing.
  - **The hire's card is a fifth of `QuestPanel`'s** (`openHire`; `layoutTalk`, the talk's own layout, so it
    stands where the talk does, against the window's right side): the townsperson's portrait and the look's name
    in a friend's sky blue, "One of the town's people", "Hire for an hour" with a coin and the price at the end
    of its line (berry while we haven't it), what they say of a hire, a well with their bust, whom and for how long
    or, in berry, why not ("6 hirelings at most", the town after us, not the gold), and Hire (gold while it can be
    had, dimmed glass otherwise) and Not now. Our own's (whichever of our party it was opened on, by their id:
    `GameClient.hiredOne`): their name in leaf, the card rimmed leaf, "With you", how long their hire has left over
    a bar of their health in the well, Close, and Dismiss in a refusal's red, solid once pressed and waiting for its
    second (`dismissArmed`, as giving a quest up waits), which lets that one go (`onDismiss` is handed their id).
    Its words are made once, the time left as its second changes (`QuestPanelPainter.clock`). **It stays on whoever
    it was opened for while they are within a talk of us** (`QuestPanel.frame` is told `GameClient.inHireReach` of
    them), whoever walks nearer: it was put away the moment anyone else was the nearest, and with a party walking
    about us the card asking a townsperson closed as one of ours came nearer (the owner's bug, 2026-12-07).
  - **The prompt** over the tray, by one of a town's people with nobody of the zone's people and no chest in reach,
    is the talk's own, "F  Hire the Crusader", made as the look changes; none for our own hirelings, always beside us,
    whom F talks to only with none of a town's people in reach (`GameClient.hireInReach`: a town's people first, then
    ours). Finding who is in reach walks the players in sight once a frame (an iterator, as `EntityCollector` makes
    one), only while we stand in a region (a town, where its people live) with nobody else in reach.
  - **Our party is a pane of its own** (`hud/PartyPainter`; the owner's ask, 2026-12-07, where it was a row of the
    quests' tracker), at the top right while anyone walks with us for hire, where nothing else is in the MMO's world
    but the kill feed, which begins under it (`PartyPainter.feedTop`; anywhere else, and with nobody hired, at the top
    as it was): PARTY in small capitals and how many of the six places are taken, then a row a hireling in the order
    of their places, as tall as a kill feed's row and their face as big (`HudStyle.bust` in a well), the look's name,
    how long their hire has left in the muted grey (`QuestPanelPainter.clock`), and a bar of their health under the
    name, leaf, berry under a third (whole until they are in sight, empty while they lie fallen with us, their name
    faint). **It is opaque** (`HudStyle.glass`'s `solid`): in the HUD's glass a town's signs and the name plates over
    the frame showed through it among its rows (`hire_party`, a shop's sign behind it, looked at both ways). A card
    standing against the right side covers its foot while it is up. Its words are made as a look, a second of a
    hire's time or the count changes; a frame of it allocates nothing more. The quests' tracker is the quests' alone.
  The golden frames' `hire_prompt`, `hire_card`, `hire_card_poor`, `hire_card_full` (every place taken),
  `hire_walking` (ours beside us and someone else's by a player of the town, the notice, the party's pane of one),
  `hire_party` (six round us, hurt more and less: their bars, the pane's rows, the kill feed under it),
  `hire_card_own` (Dismiss pressed once) and
  `hire_fight` (at the Citadel's first camp, a blow of theirs in the air) are where it is looked at; `--lang=ko` and
  `zh_CN` for how the words fit.
- **The MMO's pets** (design/mmo.md, *Pets*; `PetFollow`, `PetSprites`, `world/PetPainter`, `QuestPanel`'s pet card,
  `hud/QuestPanelPainter.drawPets`). A pet is the client's own to walk: the server says only who has which (the client's
  `Pets`), and each frame the painter tells `PetFollow` who in sight has pets and where they are drawn (us where the camera
  draws us, anyone else where `RemoteMotion` walks them, a dead owner where they lie) and files every pet among the walls
  and the players, where the depth pass draws it, as a player there is drawn.
  - **It goes where its owner went.** An owner leaves a trail of where they were drawn, a point every quarter of a cell
    (32 kept), and each pet walks to the point of it so far back: the first a cell and a fifth, each after it a cell
    more, closing on it at eleven cells a second for every cell it is off (up to 32), so three are a little procession
    round whatever corner their owner took, and never cut through a wall. Further than seven cells off where it should
    be (a gate, a star, a respawn far away, an owner come into sight), it is put there with a puff: a soft ring and six
    sparks, the pet grown from small over a quarter second.
  - **Still, it gathers where it can be seen.** Its owner still most of a second, each pet goes to a spot of its own
    beside them (one to their left on the screen and a little down it, one to their right, one in front, and further
    ones where those won't do), passing over any spot that isn't open ground, isn't reached from them in a straight
    line over open ground, or has open ground missing in front of it down the screen, where a stall, a tree or a wall
    would be drawn over it: filmed walking a loop of the Citadel's market, a Samurai who stopped at the end of a row of
    stalls had her three gathered on the far side of it, hidden, until both of the last two rules went in. A pet
    standing faces its owner; still four and a half seconds, those that walk sit.
  - **Each goes by its gait** (`PetDef.gait`): a trot's bounce of 1.8 units a stride, a frog's hops of 5.5 units landing
    between, a waddle leaning 1.6 units side to side, a float bobbing six units over the ground, a flutter eleven up with
    its wings beating (its two steps by turns, quicker on the move). Drawn on the move in its two steps, by how far it has
    gone; standing, a blink now and then; sitting; and happy (its eyes shut in a smile) as it is adopted and now and then
    standing by its owner, a pink heart going up over it, swaying and fading (three as it is adopted), each pet in its own
    time by a hash of its owner and place.
  - **Drawn a fifth bigger than its sheet's cell** (`PetPainter.PetScale`: at the sheet's own size a corgi was a third
    of a character's height beside it in the game, too small to read as cute), its feet on the sheet's line, turned over
    to go left, its top sheared over on a waddle; its shadow with the players' (`drawGround`), smaller and fainter the
    higher it floats. At every tier, and in a building's inside too.
  - **What it costs**: no draw call of its own but its sprites in the depth pass's batches and a shadow each; nothing
    allocated a frame but the iterator over whoever else has pets (`PetFollowTest`: ten thousand frames of twenty owners
    with three each). The sheet is 8.9 MB of graphics memory once the first pet is drawn (seventeen pets; four texels a unit: *The
    sheet at four texels a unit*, below). **Measured** (2026-12-09, M4
    iMac, the screen on, the render bench in the Citadel at High, `--mmo --map=realm/citadel.json --at=285,292`, its
    sixteen players and 150 shots, frames paced at 60; without and with `--pets`, fifty-one pets in the frame, alternated
    twice): a frame built in 2.35 and 2.40 ms without, 2.40 and 2.51 with (a tenth of a millisecond at the most); the
    GPU's own time 9.55 and 9.63 ms without, 9.51 and 9.75 with (the bench's own spread); 3.9 KB allocated a frame
    either way (the bench's); graphics memory 319 MB and 321.
  - **The sheet at four texels a unit** (the sprite quality pass, 2026-12-09; scripts/CLAUDE.md, *Pets*). A pet's cell is
    drawn 1.2 of its units on the canvas where a character's 64-unit frame is drawn at 48, so a pet is shown 1.6 times
    bigger a unit than a character; at the characters' two texels a unit, a HiDPI screen blew the sheet up nearly twice
    in the world and nearly three times in the card's well, soft beside the crisp figure it follows. At four, a pet's
    cell is 128 texels and the code is as it was (it reads the cell and the texels a unit from `pets.json`). What it
    cost, measured old sheet against new on the same build (the bench as above, alternated three times): a frame built
    in 2.45, 2.51, 2.46 ms with the old sheet and 2.35, 2.45, 2.50 with the new; the GPU's own time 9.62, 9.66, 9.77 and
    9.57, 9.64, 9.56; 4.0 KB allocated a frame either way; graphics memory 319 to 321 MB and 326. Off the frame: the
    sheet decoded and halved in 34 ms where it was 10 (whoever loads the map's thread), and handed to the GPU in 1.3 ms
    where it was 0.3 (5.8 ms where it was 4.8 the first time in a run: the render thread's, once, in the first frame a
    pet is drawn in).
  - **The pet card** (`QuestPanel.openPets`, `layoutPets`; `QuestPanelPainter.drawPets`): the shop's card's Pets, at its
    head with a paw before it, turns the card to the keeper's pets; the pet their shop sells in a big well, breathing,
    blinking and sitting now and then (the card's own clock), happy as ours is adopted; our three places below it, a Let
    go each that asks on a second press; Goods takes it back. Looked at in the golden frames `shop_card_pets`, `pet_card`,
    `pet_card_full` and `pet_adopted`; the pets in the world in `pets_gathered`, `pets_floating` and `pets_all`.
- **The MMO's parties** (design/mmo.md, *Parties*; `PartyPanel`, `hud/PartyPainter`, the client's `Fellows`). Players
  ask one another into a party, which is one side; everything has to say who is in it:
  - **One of our party is a friend at our side**, as our hireling is: rimmed in leaf, and on a leaf-rimmed plate, but
    by **their own name** (`WorldOverlayPainter.Fellow`, where anyone else's plate names their character), their health
    leaf. Their traps are drawn as ours (`Traps.isFriendlyTrap`), and a barrier of theirs is noted as an ally's.
  - **The party's pane is the hirelings' pane** (`hud/PartyPainter`), grown: the rest of our party first, a row each in
    the order they came in (their face; their name, the leader's in gold; the zone they are in, while it is another; a
    bar of their health while they are in sight, none while they aren't, since nothing is told of them then), then
    HIRED and our hirelings as before, then an ask standing for us (their face, "Bob asks you to join" in leaf, and P's
    keycap). PARTY's count is of our party of players while we are in one. Its words are made as the party or the zone
    we are in changes (`partyVersion`); a frame of it allocates nothing.
  - **P's card** (`PartyPanel`) stands where the talk does, a card of the HUD's glass rimmed in leaf: PARTY and how
    many (or that we are in none), an ask standing for us with Join (gold) and Not now, our party a row each (us "(you)",
    the leader marked) with Put out in berry while we lead it, whoever we may ask (the nearest four in sight within
    twelve cells, `GameClient.askable`, their name and character) with Ask in gold, or why nobody (none near, the party
    full, not ours to ask), Leave party in berry and Close. It is put away by a quests' or the pit's card coming up, and
    by being out of the world or dead. Finding whom we may ask walks the players in sight once a frame while it is up.
  The golden frames' `party_pane` (two others of our party, one beside us at a third of her health and one in the
  Wildwood, and two hirelings: the pane's rows of both kinds, her plate by her own name, the notice of her joining) and
  `party_card` (in no party: an ask standing, Join and Not now, the two nearest with Ask, and the pane's ask row) are
  where it is looked at; `hire_party`, the pane with our hirelings alone, is as it was. Not yet in `--lang=ko` or
  `zh_CN`.
- **The MMO's taverns' pits** (design/mmo.md, *The tavern's pit*; `PitPanel`, `hud/PitPainter`, the client's `Pits`).
  Whoever is in a tavern may challenge the room to a bout, take its seats, bet on it and watch it; the bout is a
  match like any other, played where a lobby's are:
  - **A pane at the top while we are in a tavern**, under the region's name (lower while a town wants us, under
    that pill): THE PIT in gold, the kind of bout, and how it stands in a line (nothing on, a challenge filling
    and its time, bets closing, the fight's time left, who won), with B's keycap and "The pit" at its right. It is
    the one thing that says a tavern has a pit at all; its words are made when the pit changes or its seconds
    do.
  - **The card** (B, where the talk stands: against the window's right side, a card of the HUD's glass, opaque):
    THE PIT and the tavern's name, the kind and how it stands, the seats (a duel's two either side of "vs", three
    a side's in two columns in its teams' sky blue and berry, a free-for-all's in rows; "(open)" where nobody
    sits, " (gone)" after a fighter out of the bout), then what can be done now: a button for each kind of bout,
    Join (Join Blue, Join Red), Leave seat, Call it off, Begin; the book open, a row for each offer, six at the
    most, fewer on a window too short for six and the card clear of the tray, the rest counted (whose, ours as You, its odds and on whom, what it still covers, and **Bet**, or **Take off** on ours),
    our stake's − and + (`Arena.StakeSteps`), and odds of our own (‹ side ›, ‹ odds ›, Offer); fought, **Watch the
    fight**. At its foot what we have in the book, our purse, Close. Its keys: B and Esc close it, the arrows go
    through its buttons, Enter and Space press, F puts it away for the barkeep. A button that can't be pressed is
    dimmed glass. Its rows' words are made once a version of the pit (`arenaVersion`), the rest when what they
    say changes: nothing per frame.
  - **The book's word** a pill under the pane for five seconds (`Pits.NoticeMs`), gold for what went our way and
    berry for a refusal or a loss, with the gold it came to.
  - **At a bout** it is a match's HUD and Tab's scoreboard. **Watching** we are nobody in it: no tray, no score
    of ours and no ring on the ground (`client.isWatching`, read by `HudPainter`, `MatchInfoPainter` and
    `PlayerPainter`), the camera on whom we watch (`client.watchedPlayer`, followed as the camera follows us), a
    pill under the clock naming them ("WATCHING  Annika (Samurai)", the keys under it). **As it ends its
    scoreboard comes up by itself** (`GLGameRenderer.drawOverHud`, while `arenaTrip.over`), with who won in a
    pill at its foot over it (as the book is settled, its words made once a trip, `GameClient.boutWinnerWords`, `boutWinner`: a fighter who left lost, wherever the
    scoreboard places them), and "Back to the tavern in a moment": a bout's end is never the menus' scoreboard,
    since we go back into the world.
  The golden frames' `pit_pane`, `pit_card_idle`, `pit_card_teams`, `pit_card_betting`, `pit_won`, `pit_watching`
  and `pit_bout_over` are where it is looked at, with `pit_card_full_book` (a full book of three a side on the frames'
  720-line window: fewer offers shown than six, the rest counted, so the card stands clear of the tray, `PitPanel.layout`;
  with all six it stood over the tray's top) and `pit_bout_forfeit` (the fighter ahead gone: "You won!"); `--lang=ko` and `zh_CN` for how the words fit (every one fits, 2026-12-07).
- **The scoreboard Tab holds up** (`LiveStandings`, `hud/ScoreboardPainter`). Held, Tab (a
  controller's Back) puts the match's standings over most of the screen, between the HUD's top row
  (the clock, our kills and deaths) and its bar along the bottom, which stay showing (half under its
  card they read as clutter: `TopClear`, `BottomClear`, to move with them, which the zone's map shares); let go
  of, it goes, and
  the game can be played under it. Everyone in the match, us in gold, anyone dead just now with a skull
  and anyone who has left (still scored by the server), each with the character they play, its
  portrait, the player's name, kills, deaths and score (kills less deaths), placed exactly as the
  match's end will place them (`MatchResults`: the score, then kills, identical lines sharing a place;
  in Teams a section a team with its kills and score, the one ahead marked); along its top the mode,
  the map, the time left and our ping, and in practice its tallies along the bottom.
  - The kills and deaths are the client's own count of the match's KILLs (`MatchProgress.killsOf`,
    `deathsOf`): each carries its killer's count as the server keeps it, and whoever they killed has
    a death more. The whole run of them comes by TCP from the match's start, so it is the count the
    match's end scores.
  - Not in the MMO's world, where Tab holds up the zone's map (*The zone's map Tab holds up*); a mob would
    be nobody on the board (`gather` leaves out whoever's character is a mob's: design/mmo.md, *Mobs*).
  - Rebuilt in arrays it keeps when a KILL, a join or a leave changes them, and once a second for the
    rest; nothing allocated as it is drawn. Never left up: the chat, the menu and the window losing the
    focus take it down, and Tab let go of always does.
  - It is held up mid-fight, so it is cheap: the game round it is shaded, not the game under its card,
    which can't be seen through. Shaded under the card as well, it cost the GPU 2.6 ms a frame on the
    render bench at High on the 4480x2404 iMac (`--scoreboard`), where a frame already takes 14-15;
    now 0.2-0.3 ms, the CPU about 0.05 ms, allocating nothing more (3.8-3.9 KB a frame either way).
  - `LiveStandingsTest` holds its places to `MatchResults`' over random lines; the golden frames
    `meadow_scoreboard` and `hive_scoreboard_teams` how it looks.

- **The zone's map Tab holds up** (design/mmo.md, *The zone's map*; `hud/ZoneMapPainter`, `ZoneMaps`,
  `ZoneMapLayout`). In the MMO's world Tab (a controller's Back) holds up a map of the zone we are in where a
  match holds up its scoreboard (`GLGameRenderer.drawOverHud` picks by `client.isMmoMode`; the window still
  only says Tab is held, `scoreboardShown`, and the match's recording notes which was up: `FrameFlags.ZoneMap`).
  Its card is the scoreboard's (`ScoreboardPainter.TopClear`, `BottomClear`), shaded round, opaque.
  - **The ground is one textured quad**: the zone's picture, a texel a cell seen from straight above, drawn
    as a diamond with the map's corners at the diamond's (`SpriteBatch.drawQuad`: the corners' places in the
    texture are the picture's own, `ZoneMapPicture.u1`, `v1`), so the GPU lays it as the
    match lays the map and filters it through its two halvings. **A texel is a cell only while the map is
    1,536 cells across or less** (`ZoneMaps.MostAcross`, `scaleFor`): past that it is a square of as many
    cells a side as brings the picture to that many texels or under (2 for a zone 2,960 across), their blend
    as a halving blends four (colour weighted by alpha, a cell of the square past the map's edge a clear
    one). A zone that size a texel a cell is 46 MB on the heap and the same again on the GPU; at two it is
    11.5, and it is exactly what the first of the old picture's halvings was. The card shows such a zone at
    1.3 pixels a cell across and two thirds of one down the screen on the biggest screen there is (4480
    across), so the GPU was already drawing it more from that halving than from the picture: looked at side
    by side there (2026-12-11, the Citadel laid 3 by 3, 2,400 a side, at two cells a texel against one) the
    two can't be told apart at a pixel to a pixel; at three cells a texel (laid 4 by 4, 3,200 a side: no
    real zone is) the thinnest roads are a little softer. Today's zones, 800 across, are a texel a cell as
    they were, and every golden frame of the map the same bytes. Whatever is placed on the map is placed by
    cells (`ZoneMapLayout`), whatever the picture's scale. Its picture is the map's tiles' own colours
    (`Tile.color`), a shade under them and its pools more, lit from the top left by height (a mass of rock's
    levels from `TerrainTables`, a block one, a prop a little, a pool under the ground), the apron darkened
    and fading to nothing at the map's edge (its texels' alpha); its texture is the map's size rounded up to
    four each way, the texels past the map clear in the colour of its edge, halved weighting colour by alpha.
    A room of a building's inside, magnified a dozen times, is magnified texel for texel
    (`GLTexture.allocate`'s `magnifyNearest`): filtered, it was a blur.
  - **Made by whoever loads the map** (`ZoneMaps.prepare`, from `TerrainTables.prepare`: 10 to 32 ms a zone
    on that thread; a row of cells at a time, a tile asked what it is once a cell, with nothing held of the
    map but the rows in hand: 0.1 s for a zone 3,200 a side, where the whole map's heights and a texel for
    every cell, 80 MB of them, were made first), and kept by the map itself as its tables are
    (`WorldData.kept`); **handed to the GPU a band of rows a frame in the frames after the world's first**
    (`ZoneMapUpload`, about a megabyte a frame: a dozen frames for a zone four times as wide, behind the
    crossing's dark and its light coming back; `ZoneMapPainter.setWorld`, which `GLGameRenderer.render` calls
    every frame in the world: a look, unless the world is new or its picture is on its way), the last world's
    texture given back the frame after its last. Held up before it is all there, the rest goes at once. Handed
    over whole in the world's first frame, as it was until 2026-12-12, it was 3 to 9 ms of that frame on a
    zone 800 across and 2 to 3 of a frame already long on one four times as wide (*A world's first frame*);
    uploading it the frame Tab first went down would have been a hitch in play. A world nobody prepared (a dev
    tool's) has its picture made in its first frame.
  - **The marks are found once a map, with the map, by whoever loads it** (`ZoneMapMarks`, kept by the map:
    its regions, wonders, gates and which side each is on, doors and what is behind them, people, camps and
    their mobs' ids; seven hundred camps' mobs found by name were a part of a world's first frame) and **what
    our quests make of them once a change** (`GameClient.questsVersion`: each person's mark, `NpcPainter.markOf`, the one the world hangs
    over them; whether they stand at their spot, `standsHere`; which camps a quest still wants; an escort's
    next gate, the tracker's), so a frame of it allocates nothing: the render bench's 3.5 KB a frame with it
    up, 3.7 without.
  - **Not every camp is drawn** (2026-12-12, design/mmo.md, *The zone's map*): a zone four times as wide has
    563 to 929 of them, and drawn every one they were a carpet of dots over every land, a quest's land of them a
    mass of berry round the town. Now the camps of a mob a quest of ours still wants, each a dot; the three of
    those nearest us larger, a ring beating out from each (`ZoneMapLayout.nearestWanted`, allocating nothing; the
    first three while we are in neither zone); and every other camp only within a screen or two of us
    (`nearAlpha`: wholly to 60 cells, fading out by 100). Held up over the render bench in the wide Citadel's
    town (1080 lines, no quest taken, two pairs alternated), a frame is built in 0.99 to 1.00 ms where the build
    before built it in 1.37 to 1.43 (0.93 to 1.06 ms with the map down, either build); the GPU's time the same.
    `ZoneMapLayoutTest` holds which camps beat and how strongly one round us is drawn.
  - **Every mark sits in a well of the HUD's glass** (a dark disc rimmed in its colour) so it reads on grass,
    sand, snow, cloud and the city's night alike; names are on pills of the glass rimmed in their colour, and
    **none is laid over another**: each takes the first of its places clear of those placed before it, the
    gates' zones first (inside the border from the well, as far in as keeps the pill clear of it by which way
    it points, or further in: a gate's name away from its gate named something else, the town's when it took
    its place first, 2026-11-29), then the town's (over its ring, under it, a step further each way), the
    wonders' and then the doors' words, a building's way out and a wonder's way down (`placeNear`: under it,
    over it, beside it either way, a step further under or over it). Every zone's names were looked at,
    the golden frames' `zone_map_<zone>`: three towns sat on a gate's or a wonder's name before, and in a zone
    four times as wide the Shogunate's Sea Gate's way down lay over the Nine-Roof Pagoda's name, three hundred
    cells off, when a door's word had only under and over to go to (2026-12-12). Us last, over everything: a gold arrow inked in
    the dark, the way we were last seen going (eased, so a diagonal step's halves don't flick it), a ring
    beating out from it. The rings that beat (ours, a quest's camps, an escort's gate) beat together, every
    1.6 s.
  - The golden frames' `zone_map_<zone>`, `zone_map_escort`, `zone_map_wilds` and `zone_map_inside` are where
    it is looked at (`Scene.whole`: the map as loaded, all of it, where other scenes take only what they are
    about); the render bench holds it up with `--mmo --scoreboard` on a zone's map.

- **The HUD is the menus' dark glass** (`hud/HudStyle`, which every HUD painter draws through). The
  menus were made to look like the HUD (ui/CLAUDE.md, *The look*), and then looked better than it: the
  HUD was hard-edged rounded rectangles in a dozen shades of navy, a dark bar the width of the screen
  along the bottom, a kill feed of 14-unit lines hugging the screen's right edge (sliding in, the newest
  ran off it), and practice's tallies as lines of plain text down the left with a green PRACTICE over
  the grass, nearly invisible, where the clock goes. Now everything is in the menus' terms (ui/theme.css's
  palette, as constants): panes of navy glass, lighter toward the top, with a rim of light brightest
  along the top and a soft shadow that stands them off a bright map; dark wells for what sits in them
  (a slot, a face); keycaps as the menus draw them, with a lip; labels in small capitals in the muted
  grey (12 units); names in 17; numbers in Exo 2 Black, as the scoreboard's stat tiles set theirs (26);
  and what is said big lettered in Exo 2 Black Italic, inked and with a hard shadow, as the
  scoreboard's "Victory!" is (`gl/DisplayFont`). The gold is ours and what is picked; kills are the
  scoreboard's green and deaths its red. Every edge is smooth (`ShapeBatch.fillRoundedRectSmooth`,
  `strokeRoundedRectSmooth`, `shadowRoundedRect`: gl/CLAUDE.md, *Smooth edges*), as JavaFX draws the
  menus'.
  - Where things are, in the window's units: our score top left (kills, deaths, and kills less deaths,
    what the match is won on: design/match-flow.md), and our run of kills beside it while there is one;
    the clock top centre, the opening's countdown under it; the kill feed down the right (in the MMO's world under our
    party's pane, if we have one); a kill of ours
    announced big over the top of the screen (*A kill is announced*); one tray of glass along the
    bottom, centred (`HudTray`), the ability slots and, past a hairline, the item slots with how many we
    carry (gold when it is all we may), each slot its key's keycap at its corner, an item's count on a
    badge, a cooldown's seconds over its sweep; the charge's gauge over the tray, in the gold of its lane
    on the ground; notices over the tray as pills with a dot of their colour; chat over the tray at the
    left, the line being typed in a field rimmed in sky blue with its keys under it.
  - Nothing is text straight on the world: a hint in the muted grey on grass or sand could not be read
    (the chat's keys, practice's Esc), so every line has a pane under it.
  - The feed shows who killed whom by their characters' faces, each a bust cut from the first frame of
    its sheet facing us (`HudStyle.bust`): from just over the top of its art (`GLSpriteGenerator.artTop`,
    measured as its sheet loads), so a squat character's head is in it as a tall one's hat is. A row
    is a pane, ours on gold and our death on berry, a skull between the two; it slides in, flashes, and
    after seven seconds fades and closes up, so those under it move up rather than jump.
  - Practice has the menus' own three tallies where a match's score goes (kills in green, its best run
    in gold, its accuracy in sky blue: practice's results show them in those colours), a pill where the
    clock goes saying PRACTICE in its green with the time the session has left, and the key that ends
    it on a pane under its tallies. It drew a white cross over our own character at every kill; a kill
    of ours is announced as a match's is.
  - The respawn's pane, over the middle of the screen where the fight is, is opaque (`solid`): name
    plates showing through, even at 95%, read as part of it.
  - It costs nothing that shows, once its text and pictures are drawn in as few textures as it can.
    Every change of texture is a draw (gl/CLAUDE.md, *One stream for shapes and sprites*), and its first
    version changed at nearly every element: five font atlases, the characters' and the items'
    pictures, each label in a size of its own beside the next. The HUD's fonts now share their pages
    (`gl/GlyphPages`: all but the damage numbers' large one), and the feed draws every row's pane and
    faces before any of its names. Measured on the render bench (the Hive at 67,65, High, 4480x2404,
    16 players, 150 travelling projectiles; with and without `--kills`), the old HUD and the new built
    and run alternately: 72 to 76 draws a frame either way (what is in view moves it), a frame's CPU
    2.06-2.10 ms with the old and 1.77-1.96 with the new (the bench's runs land on two levels), and
    3.9-5.2 KB allocated a frame either way, no collections. The display font's letters (the
    capitals, digits and marks of every title, at 60 units on a HiDPI screen) take two pages of
    coverage, 1MB, where RGBA would take four; the three new fonts' glyphs share the pages the old two
    had.
- **A kill is announced** (`hud/KillBannerPainter`; `MatchProgress.killStreak`, `lastKill` in
  client/game). Every kill of ours puts up a title big over the top of the screen (its middle 18% of
  the way down), lettered as the menus' titles are, saying what our run of kills in a row has come to:
  ELIMINATED, DOUBLE KILL, TRIPLE KILL, MEGA KILL, RAMPAGE, UNSTOPPABLE, GODLIKE, then LEGENDARY for
  every kill after; FIRST BLOOD for the match's first kill if it is ours (not in practice, whose
  targets don't fight back). From the second its count stands beside it (×2, ×3), and its colour heats
  up as the run goes on: gold, ember, berry, violet. It pops in (half as big again, landing a little
  under its size over 110ms and settling on it by 190), a burst of its colour behind it, light runs
  over its letters, and a ring goes out from a run of five or more; under it, on a pill, whom we took,
  by their face and name. It is up for 2.4s, going over the last 0.38 as it rises a little, and the
  next kill puts it up again a count higher. A kill was a line in the corner's feed, the size of
  everyone else's, and practice alone counted kills close together, in a box the size of the feed's
  lines (the user asked for kills to be flagged big, and a run's count to keep climbing, 2026-11-13).
  - Our run is our kills since our last death (`LocalPlayer.died`, whether the update or the KILL told
    us first), and a new match starts without one. In practice nothing kills us, so a run there also ends
    when the next kill is more than `PracticeComboMs` (4s) coming; its best is practice's Best Combo.
    Practice's old combo lapsed after 2s, and the HUD lapsed it by writing the client's state from the
    render thread.
  - While the run is two or more, a pane beside the score keeps its count (IN A ROW, ×N, a flame in
    a badge of its colour), bumping with every kill; in practice a bar along its foot runs out with the
    time left for the next.
  - The packet thread hands the renderer our newest kill as one object (`KillMoment`: when, the run,
    whom, first blood), so a frame never draws one kill's count with another's name. Every title is
    rasterized as the match begins (`DisplayFont.prewarm`): the first kill is no moment to rasterize one.
  - The opening's end is said the same way: FIGHT! lettered big where a kill is announced, for 1.4s.
  - `KillBannerTest` holds the titles, the colours, how a title lands and every word in every language;
    `GameClientMatchTest` the run (ours and nobody else's, ended by a death however we heard of it, in
    practice by a pause too, first blood once a match and never in practice, nothing carried into the
    next match) and the feed's characters, teams and which kills are ours; `DisplayFontTest` the letters
    themselves. The golden frames `meadow_first_blood`, `hive_triple_kill` (with its light running over
    it), `snowglobe_rampage` (its ring, on snow), `lagoon_practice_combo` and `practice_chat` hold the
    look; the render bench's `--kills` puts a kill in the frame every 70 frames, every other one ours.

## Grading

**A bright map is graded differently from a dark one.** The composite's ACES curve lifts
mid-tones and pulls highlights down. That is what keeps the space maps legible, and it turned a
meadow pastel: authored grass (0.50, 0.81, 0.31) came out (0.62, 0.76, 0.45). So `GLGameRenderer.setGrade`
sets the grade whenever the world's background changes, and for `sky`, `sea` and `snow`:
- `toneMap` 0: the art's own colours, only rolled off above 0.8 (`softClip`) instead of clipped.
  The shader branches on the uniform rather than mixing both curves for every pixel.
- bloom only above 0.97 luma, at 0.16 strength. At the dark maps' 0.8, sunlit sand and snow
  bloomed and screen-blended a haze over the whole frame.
- vignette 0.12, since 0.25 greys a snowfield's edges.
- `LightSystem.gain` 0.35 and an ambient of 0.625, which the composite's x1.6 makes exactly 1. In
  daylight the warm pool of light round every player reads as a spotlight on the grass.
  Explosions still flash.
`desert` is one of the bright ones too, since its maps were made (2026-11-14).

**In a world made of regions the grade is the region's** (the MMO's: design/mmo.md). The background
the frame is graded by, its weather falls in and its edge shows is the one of the region the player
is drawn in (`WorldData.regionAt`, a few comparisons a frame), the world's own between them; the
region is the frame's `currentRegion`, which the HUD names. A region crossed into eases the grade
over to its own (bloom's threshold and strength, the vignette, the lights' gain and the ambient,
two thirds of the way in half a second: `easeGrade`), and what falls in the last region's weather
falls out; a new world's grade is set at once, as it always was. So a map with no regions, every
map a lobby plays, is graded exactly as before.

**In a zone of the MMO's world the light turns toward the next zone's as the ground does**
(`blendTowardTheNextZone`; design/mmo.md, *The world*). A zone's wilds turn into the next zone's
from 220 cells off the border between them (`Gate.BlendCells`: 110 while a zone was 720 cells across), patches of its ground growing to a
half of it on the border, and each gate names the sky of the zone across (`Gate.sky`). So each frame
the grade is the zone's own turned toward that sky's by the share of the ground there that is already
that zone's (`WorldData.skyShare`, a few comparisons a gate: none 220 cells from the border, a half
on it), for every border within reach, and eased toward as a region's is, since the share moves with
every step; a new world's is set at once, its shares with it, behind the gate's fade. Only the
numbers are mixed (bloom's threshold and strength, the vignette, the lights' gain, the ambient
light: `gradeOf`), which every pair of the world's skies can be, all of them being drawn without
the tone map; the weather that falls, whether a shot carries a light, and the sky that shows past
the border stay the zone's own. So on the road from the Citadel to the Necropolis the ambient light
falls from 0.625 to 0.57 by the gate, and from 0.57 to the graveyard's 0.52 over the same distance
beyond it: it was noon up to the gate and night past it. A map with no gates, every map a lobby
plays, never asks (the golden frames are byte for byte what they were).

**Through a gate** into the next zone of the MMO's world (design/mmo.md, *Crossing*) the frame fades
through the zone's name, on the client's `zoneChange` (`ZoneChangeState`, timed on `frameNanos`):
dark over 160ms from the cut (the zone left saying we are crossing), held dark while we are in
neither zone, light again over 450ms once the next zone's join echo has placed us, never before the
dark would have been whole. The next zone is never drawn half dark: from the moment its world is set
(`switchedNs`, in `setWorld`) the frame is wholly dark however far the fade had got, since a crossing
on a fast network is over in a few milliseconds, well inside the 160 (and between its WORLD_INFO and
the join echo we stand on a spawn point of its, not yet where it puts us), and the frame the join echo
places us the view is put there at once (`viewPlacedFor`): eased, as the camera follows us, it swept
across the zone from that spawn point, in the light coming back on a slow network. The zone's name is
lettered in its region's colours a quarter of the way down the screen (clear of us in the middle as
the light comes back, and of the HUD), a
soft glow behind it, as a region's announcement is, from the cut until half a second after the light
comes back, fading over 450ms (`hud/RegionPainter.drawZoneTitle`), and it is the announcement of the
zone's region (a zone has one), which walking into it from the gate doesn't make again. Judged in the
real renderer frame by frame through a crossing (2026-11-22, a throwaway harness on the golden
frames' launcher): before the view was put at the arrival and the title counted, the region's own
announcement went up over the zone's as the view swept in. The dark is the composite's overlay
(`postProcessor.overlayA`, black, the larger of it and any other overlay), so it costs no pass of its
own, and the nine titles' letters are made once, the first time one is drawn. Behind the dark the
next zone's world, and its grade with it, is set at once, as any new world's: nobody sees the switch.
A refused crossing is said over the tray for 2.5s, in a notice's berry
(`HudPainter.renderCrossingNotice`).

**A building's inside is lamplight in the dark** (`indoors`, the background of every inside's map:
design/mmo.md, *Buildings*). It is a room cut away from the town round it, its floor in a ring of
walls and nothing past them, so what shows past the walls is a warm dark, deepening toward the foot of
the screen, with the room's own warmth faint on it (`BackgroundPainter.drawIndoorsBg`): drawn under
the sky, the room floated in the sky's clouds, and nothing past its walls may look like somewhere to
go. It is graded as the dark maps are (the art's own colours, no tone map, bloom above 0.9), with an
ambient of 0.58 (its row in `Backgrounds`) that the hearth's fire, the doorway's glow, shots and
players light, and no weather.

`space` is a station's deck floating in the dark, and is graded nearly as the bright maps are:
`toneMap` 0, bloom above 0.9 at 0.2 (shots and blasts still glow in the dark), vignette 0.16,
`LightSystem.gain` 0.6 and an ambient of 0.55, the art a little dimmed so shots and players still
light it. Under the old dark grade, ACES over the art at 60%, the deck and everyone on it came out
murky. `volcano` and `night` are graded the same but for the ambient, 0.54 and 0.52: their tiles are
painted as dark as they should look, the game dims them a little further, and what lights them back
up is in the scene (*The terrain's own light*). With lanterns as bright as the first ones were (96
units wide at 0.55) and the deck's ambient, the graveyard was a pale haze: every lantern and every
player's pool of light added to ground already near its full brightness has nothing left to do but
wash it out. How dark they may be is set by the characters, who are ringed in dark ink and need
ground lighter than it: the render audit (2026-11-14, High) put the volcano's first floor, a darker
rock at an ambient of 0.50, at an edge of 26.6 for the median character and 18.6 for the worst,
under the weakest ground there was (the space deck: 41.0, lowest tenth 32.3, worst 27.6). Lightened
and at these ambients the scorched rock is 33.9 (27.9, 24.5: the Monk, brown on brown), ash 36.2
(31.1, 28.1), the graveyard's grass 36.5 (31.0, 27.5) and its cobbles 38.0 (32.8, 27.7): the deck's
company, and no lighter than they need be. The desert's grounds measure as the bright maps' do (deep
sand 64.9, 55.9, 43.0). `ocean` keeps the old settings; no map uses it. `cityscape`, which no map used
either, has been the Metropolis's since 2026-11-28 (below).

`dusk` is the Hollow's (2026-11-27: design/mmo.md, *How it looks*), graded with `volcano` and `night`
(shots carry light, lanterns matter) at an ambient of 0.56, a shade over the night's, since its autumn
grass and fallen leaves are warm and have to stay warm (my call; the render audit's edges were not
measured on them). Its sky (`drawDuskBg`) is three bands of gradient, violet overhead through rose to
orange at the horizon, still stars, a harvest moon low and big with a glow round it, three ranks of
hills near black, the farthest rimmed rose with a castle on it, two windows lit, bare trees along the
nearest, and a warm haze over them: nothing in it moves but the weather. Its weather is leaves
(`Backgrounds.Leaves`): seven a second, orange, red and gold, falling slowly and drifting sideways in
front of the world as snow does, each a small lozenge with a midrib, turning and swaying as it falls,
drawn by the particle system's own case for it with nothing allocated (`ParticleSystem.KIND_LEAF`: a
weather's `kind` says what each of it is, and snow and embers are `KIND_AUTO`, the dots they always
were). The HUD letters its regions in pumpkin orange on violet (`Face.Pumpkin`).

`jungle` is the Tangle's (2026-11-27: design/mmo.md, *How it looks*), graded with the bright ones (no
tone map, a shot carries no light) at an ambient of 0.58, under the sky's 0.625 for the shade of its
canopy and over the dark ones' (my call: its moss and glades are the brightest ground in the world and
the canopy and the blackwater the darkest of the bright, so a bright grade dimmed a little; the render
audit's edges were not measured on its grounds). Its sky (`drawJungleBg`) is no sky: three bands of
green gradient, deep overhead, five shafts of light falling slantwise through it (added light), three
ranks of great trunks fading into a green haze with the canopy's scalloped underside over them, and
vines hanging down; nothing in it moves but the weather. Its weather is fireflies
(`Backgrounds.Fireflies`): four a second, green-gold motes that rise a little, drift sideways and go
out, the embers' weather fewer and slower (`KIND_AUTO`, added light). The HUD letters its regions in
mint on a deep green (`Face.Jungle`).

`clouds` is the Aerie's (2026-11-27: design/mmo.md, *How it looks*), graded with the bright ones at the sky's
own ambient, 0.625 (my call: it is the sky's light with nothing over it, and its ground is the brightest in
the world, cloud a step under white; the render audit's edges were not measured on its grounds). Its sky
(`drawCloudsBg`) is above the weather: a deep clear blue overhead paling to the horizon, the sun high with a
thin halo, and below the horizon not hills but the tops of a sea of cloud in three ranks (`drawCloudRank`:
each a sheet of its colour to the foot of the screen with fat cel clouds along its top, lit on top), the far
one blue with distance and the nearest white, two far peaks with snow on their tops standing out of the
far rank; nothing moves in it but the cloud, drifting slowly. It has no weather. The HUD letters its regions
in brass inked in midnight blue (`Face.Brass`).

`blossom` is the Shogunate's (2026-11-28: design/mmo.md, *How it looks*), graded with the bright ones at the sky's
own ambient, 0.625 (my call: a clear spring day, its ground grass and fallen petals; the render audit's edges were
not measured on its grounds). Its sky (`drawBlossomBg`) is a pale clear blue going to peach and pink at the
horizon in three bands of gradient, a few of the sky's cel clouds drifting; the mountain large and off to one
side (`drawBlossomMountain`: its outline a cone swept in at the sides and cut flat at the top, laid out as a
ribbon over its own heightfield as the hills are, its right flank a shade darker, a white cap with a ragged foot);
and before it three ranks of hills (`drawHills`), the far one blue-grey with a pagoda's outline on it here and
there (`drawPagoda`: five tiers, each a roof with its ends turned up over a narrower storey, a spire), the middle
one pink with blossom in clumps along its top, a pale one and a deep one by turns, the nearest a darker
blue-grey; nothing moves in it but the clouds. Its weather is petals (`Backgrounds.Petals`): ten a second, pink,
coming down slowly on a breeze in front of the world, more than the Hollow's leaves and fewer than snow, each a
petal turning as it falls, drawn by the particle system's own case for it with nothing allocated
(`ParticleSystem.KIND_PETAL`: the leaf's case, but an oval of eight points turned with the petal where the leaf
is a lozenge with a midrib). The HUD letters its regions in blossom pink inked in midnight (`Face.Blossom`).

`cityscape` is the Metropolis's (2026-11-28: design/mmo.md, *How it looks*), re-classed from the old ACES grade,
which no sky of the MMO's world may have, to the dark scenes' (`Lit`: shots carry light, the terrain's own lights
matter) at an ambient of 0.50, the night's and a shade under (my call: its asphalt is the darkest ground in the
world and its signs, masts and coolant are what light it; the render audit's edges were not measured on its
grounds). Its sky (`drawCityscapeBg`) is the skyline it always was, a night over ranks of towers with lit windows,
with neon strips on a third of the far towers in four colours (a soft glow under each), red beacons on their tops,
a magenta band of glow along the horizon and the rain's haze low over the nearest rank. Its weather is rain
(`Backgrounds.Rain`): thirty drops a second falling fast, slanting a little, each a thin soft streak drawn out
along its fall (`ParticleSystem.KIND_RAIN`, `strokeLineSoft` back along its velocity, so a quicker drop is a longer
streak), pale blue at a fifth of full, never blended as light, thinner than any snowflake: rain over a night
city that brightened it would be fog. The HUD letters its regions in neon, cyan down to magenta, inked in its
night's violet (`Face.Neon`).

**A background is a row** (`Backgrounds`, in core, since 2026-11-27: plans/mmo-zones-1-groundwork.md).
Its name (one of common/model `Background.Names`, which the map editor offers), its id (what the frame
keeps, `bgType`, and `world/BackgroundPainter` draws its sky by), its grade (`Bright`, the daylight
settings above; `Lit`, the dark scenes their own lights light; `Toned`, the old ACES grade, which no
map uses and no sky of the MMO's world may be, since its light is mixed with the next zone's toward a
gate), its ambient light, the colours `hud/RegionPainter` letters a region of it in, and its weather,
as numbers (`Backgrounds.Weather`: how many a second, where each is placed, how it moves and lives, its
colour, how much nearer ones are bigger and brighter; snow and embers are its two rows, drawn by
`world/ParticleSpawner.spawnWeather`, and the frame lets one fall wherever the background has one). A
background's name used to be known in six places that had to agree (`setGrade`'s ids and its two lists,
`gradeOf`'s, `LightSystem.ambientFor`, the painter, the HUD's face, the map editor's list), and a name in
only some of them was drawn as the sky with a dark ambient; a name no row has is now the sky's
throughout. A new background is a row, its name in `Background.Names`, and its painter (a method of
`BackgroundPainter` and a case for its id in `renderBackground`). Moved onto it with every golden frame
byte for byte and the render thread allocating what it did (the old classes put first on the render
bench's classpath by turns: 3.5-3.7 KB a frame against 3.6 on a zone of the MMO's world, 3.5-3.6
against 3.6 on the Snowglobe, its weather falling).

**The terrain's own light** (`TerrainPainter.drawGround`, as it lays each cell). Lava lights the
ground beside it: one light to every four cells each way, 120 units wide, so a lake's run together.
A light a cell, as it was when no map had lava, filled the light pool from a lake's far rows and
left its near ones dark (the pool holds the strongest, and equal lights are kept in the order they
come). A lantern sheds a warm pool 80 units wide, flickering a little, each in its own time, and a
hot boulder a small one, and a town's street lamp (`lamp`) a pool a little wider and steadier than a
lantern's, which is what lights the Citadel's streets where its wilds have turned toward a dark
zone's. Three of the wilds' props are lights too (a new one goes here, a branch beside the lamp's:
the pool keeps the 96 strongest lights on screen). A `brazier`'s fire is a lamp's deepened and
livelier: 88 units wide, (1, 0.72, 0.36) at 0.44, two flickers over one another so it never
settles. A `campfire`'s lies low on the ground, the widest and reddest of them and the least
steady: 104 wide, (1, 0.66, 0.30) at 0.46. A `pylon` (the space colony's light mast) is the one
cool light a prop sheds: 100 wide, the cyan of a gate's runes (0.5, 0.86, 1) at 0.42, steady but
for a slow pulse, so a colony's badlands are lit as a gate is and not as a town is. A light lifts
the ground by its own colour times the ground's, so on brown earth a paler cyan (0.62, 0.92, 1 at
0.36) was a grey patch and no more. The way through a gatehouse between two of the MMO's zones (`gate_floor`)
is lit by its runes: a cool light to every third cell each way, 96 units wide so they run together,
breathing slowly; on the bright maps it is the floor's own colours that carry it, at night the light.
The step before a building's door (`threshold`, which is where stepping in takes you inside) is lit as
a doorway is, warm and steady: (1, 0.8, 0.5) at 0.24, 76 units wide, a light on every other cell as a
chessboard's black squares are, so any two cells of it side by side have one (a light to every other
cell each way would leave a step one cell deep on an odd row unlit) and a step of three by two is one
pool.
A `hearth` is a brazier's fire a little wider and redder, low in the wall at the back of its cell:
96 wide, (1, 0.68, 0.32) at 0.46, two flickers over one another. The Hollow's `cauldron` (a witch's pot on
its fire, out in its briars) is the one green light a prop sheds: the green of its brew (0.62, 1, 0.42) at
0.44, 84 wide, swelling and sinking as it bubbles. The Tangle's `glowcap` (glowing toadstools, its lamps
along its roads and in its dark lands) sheds a cool cyan-green (0.49, 0.96, 0.78) at 0.4, 72 wide, low on
the ground and breathing slowly, each in its own time. The Aerie's `lightning_rod`, its road lights, sheds a
pale blue (0.62, 0.84, 1) at 0.4, 92 wide, from the crackle at its tip 22 units up: steady but for a flicker
now and then as the crackle jumps, each rod in its own time. The Shogunate's `stone_lantern`, its road light,
sheds a lamp's warm light from its fire-box 20 units up: (1, 0.82, 0.52) at 0.4, 90 wide, flickering a little,
each in its own time. The Metropolis's `neon_sign` sheds its own colour, the colour of its panel (magenta, cyan,
amber or green by its variant), from the panel 22 units up: 86 wide at 0.44, humming a little, each in its own
time; its `vending` machine a little cold white, 58 wide at 0.3, from its glass; and its reactor's `coolant` is lit
as lava is but a light to every third cell each way (a pool of it is a few cells across where lava's are lakes),
96 wide, acid green at 0.22, pulsing slowly. The busiest view of the Metropolis on a 4K screen asks for 108 of
the terrain's lights (in the reactor park, 93 of them its force fields' glows, 35 wide at 0.08, the weakest light
there is), past the pool's 96, which keeps the strongest: a dozen of those glows go, nothing else; counted from
its map by these rules over every view. The Ironpeaks' `forge`, its vale's light, sheds a forge's orange
(1, 0.56, 0.24) at 0.46 from its mouth 12 units up, 96 wide, flickering as a fire does, each in its own time (its
roads are lit by the `brazier`s). The Reef's `shell_lamp`, the light of its ways, sheds a pearly pink (1, 0.80, 0.74) at
0.40 from its shell 14 units up, 104 wide, breathing slowly, each in its own time: in full daylight, at the bright grade's
gain, only as much of a pool as daylight lets a light show. The volcano's embers are weather, as the snow is
(`ParticleSpawner`): few, small and rising, so none is taken for a shot. The props that are lights draw a soft
warmth of their own round their fires, panes and screens (scripts/CLAUDE.md, *A made thing has volume too*,
2026-12-10): paint in the tile, under the characters' contour's threshold and no higher than the flame, which neither
adds a light nor moves one; the light on the ground is still only these.

## Performance

### In game: nothing is made in a frame that could have been made before it
A frame that takes five times as long as the ones round it is a stall the player sees, however
low the average. Each of these was one, found with the live bench's watch on the render thread
(client/CLAUDE.md, *Memory and performance*: a real session in the MMO's world against one in an
arena, 2026-11-26, M4, 4480x2404, High). Standing still, a frame of a zone costs what a frame of an
arena does (the render bench, every zone's town, a camp, a gate and a chest's spot: 12 to 15 ms on
the GPU, 1.3 to 2.8 to build, against 12.8 to 13.9 and 1.4 to 2.0 on three arenas); what the world
had that a match didn't was first times, which never stop coming there:

| What | When | The frame took | Now |
|---|---|---|---|
| The rock's levels and the ground's layers of a map (*A map's tables are made by whoever loads it*) | the first frame of every map: into the world, through a gate, in and out of a building | 78 ms and 21 ms | made on the thread that loads the map |
| A character's sheet (*A character's sheet costs a frame an upload*) | each character, mob or townsperson first in sight | 6 to 22 ms a sheet; every sheet again when the atlas grew | decoded on the loader's thread, uploaded at a frame's top |
| The projectiles' looks (`GLProjectileRenderers` builds its whole table the first time it is asked for one; `GLBlastRenderers` its styles the same way, unmeasured) | the match's first shot, its first blast | 17 to 21 ms | made as the window opens (`ProjectilePainter.warmUp`, `BlastPainter.warmUp`, from `ensureInitialized`) |
| A glyph (gl/CLAUDE.md, *Rules the primitives follow*) | the first time a figure is drawn in one of the two number fonts (a blow's damage, a cooldown's seconds, gold), or a letter no catalog holds | 0.3 to 1 ms a glyph (a dev tool with no catalog loaded made a word's worth at a time: 7 to 17 ms) | printable ASCII made with each text font, the figures with the two number fonts (`ensureFonts`) |
| A composite program's first draw (gl/CLAUDE.md, *The composite is a program per combination of its parts*) | the first hit taken, the first blast near us, whenever the system's cache of compiled programs had lost it | 55 to 75 ms | each sibling drawn once, into one pixel, in the frame they are made in |
| What a new world hands the GPU (its landmarks' kinds, the Tab map's picture) and what the painters worked out of its map (the card's seven hundred camps' mobs, three hundred landmarks' kinds, the doors' plates) (*A world's first frame*) | the first frame of every world in a zone four times as wide: through a gate, in and out of a building | 12.6 to 17.3 ms through a gate, 11 to 13 out of a door | worked out by whoever loads the map; handed to the GPU in the frames after, a little a frame |

A match had the last three too, once each. The longest frame to build of a minute in the world
went from 78 and 84 ms to 5 to 9, and what the render thread allocated there from 6.4 to 9.9KB a
frame to 1.4 to 2.1 (a sheet's padding was 1.8MB of it each time; a match's 1.2 to 1.5).

**What a player sees of it**, with the screen on, the build before and this one alternated (the
live bench, a minute's walk each, the old classes compiled beside the new and put first on the
classpath):

| | frames a second | frames late (a refresh missed) | of them two refreshes or more | longest to build |
|---|---|---|---|---|
| The world, High at 1080 lines, before | 59.8 | 11 | 4 | 40.7 ms |
| The world, High at 1080 lines, now | 60.0 | 3 | 0 | 3.2 ms |
| An arena against 7 bots, the same, now | 59.9 | 5 | 0 | 2.8 ms |
| The world, High at the display's 2404 lines, before (two runs) | 53.6, 51.3 | 384, 511 | 3, 4 | 44.5, 95.3 ms |
| The world, High at the display's 2404 lines, now (three) | 55.5, 49.2, 57.0 | 268, 647, 180 | 0, 1, 0 | 4.9, 9.1, 4.8 ms |
| An arena, the same, before and now | 47.5, 44.3 | 749, 943 | 0, 0 | 4.5, 5.5 ms |

At 1080 lines the GPU has room (8 to 9 ms a frame), every late frame the world had was a stall, and
it is now as even as a match. At the display's own lines (4480x2404) High sits at the GPU's budget,
in an arena more than in the world, and a refresh is missed here and there whatever is built (from
one run to the next by a factor of three: compare the frames that missed two, and the longest to
build); the player's resolution setting is what answers that (gl/CLAUDE.md, *Graphics quality
tiers*). **Measure how far apart frames came only with the screen on, and kept on**: locked, JavaFX's
pulse is a timer and the lock screen's pictures share the GPU, and five minutes after the last key
the screen saver does the same without locking anything (`caffeinate -d -u -t <seconds>` holds it
off for a run of benches). The render thread's own times, its stacks and what it allocates hold
either way.

**A map's tables are made by whoever loads it** (`TerrainTables`). The rock's levels
(`Cliffs.levels`, and which cells have a level all round them, what stands on each, what ground
shows under each) and the ground's layers (`GroundEdges.layers`, and where an edge passes) take a
look at every cell of the map: 300,000 for a zone. The painters worked them out in their first
frame of a map. Now whoever loads a map makes them, on the thread it loads on
(`TerrainTables.prepare`, `loadMap`): the packet thread as the server names a match's map
(`MatchWindow.loadWorld`), and the thread that loads the next zone's ahead of a gate
(`GameClient.zoneMapLoader`, which `ClientMain` sets). `TerrainTables.of` is what the painters ask,
which works one out only for a map nobody prepared
(a dev tool's) and waits for one being made; each map's under a lock of its own, so the render
thread never waits behind another map's. The ground's are the ground painter's to keep up from
there, as tiles change: **the map counts the tiles changed in it and says which** (`WorldData.tileChanges`,
`tileChange`: every change the game makes goes through `setTile`), and `TerrainTables.keepUp`, once a frame,
reads the layers again round each one it hasn't taken in, on screen or off. A frame with nothing changed
reads one number. The painter used to look at every cell on screen (and two past it: the box round the
screen's diamond, fifteen thousand cells on a big one) each frame to see whether its tile was still the one
its tables had read, each cell's tile kept beside the tables for it, four bytes a cell. (Kept as its id in a
byte instead, which was tried first, that look asked each cell's tile its id: a call that can't be inlined,
there being a hundred and thirty kinds of tile, and 0.05 ms more to build every frame, 0.75 ms to 0.80 at
the median over six runs of the live bench each. At the display's own resolution, where the GPU is at its
budget, that was more frames late. Nothing a frame does may ask a tile what it is cell by cell.)

**They are kept by the map itself and by nothing else** (`WorldData.kept`, a slot an owner on the map:
the tables', the Tab map's picture's), so they go when the map does, in the same collection. They were
kept beside the map in a table of weak keys, which lets go of a key's value only when the table is next
looked in after the key has been collected: a zone left through a gate kept its tables and its picture
(155 MB of a zone 3,200 a side, three quarters of what the zone held) until the next map was loaded, and
then until the collection after that. `TerrainTablesTest` holds a map's tables and picture to going with
it, with nobody having asked for another map's.

**A zone four times as wide is nine million cells**, and what the client holds of one is counted in
bytes a cell (2026-12-11, the Citadel laid 4 by 4, `scripts/tile_zone.py citadel 4`: 3,200 a side, 10.24
million cells; a scratch probe that loads the map and calls `TerrainTables.prepare`, the build before
against this one):

| | bytes a cell, before | now |
|---|---|---|
| The map's own tiles (`WorldData.tiles`: a reference a cell) | 4 | 4 |
| The tables | 10 (five bytes, a reference to each cell's tile, a boolean) | 5 (five bytes: the edge a bit of `layers`, no tile kept) |
| The Tab map's picture, with its halvings | 5.25 (a texel a cell) | 0.6 at three cells a texel (1.3 at two, a zone of 2,960's) |
| **A zone ready to draw** | **20.0: 205 MB** | **9.9: 102 MB** (105 the first a JVM makes). Laid 3 by 3 (2,400 a side, two cells a texel as a real zone will be): 11.0 a cell, 63.6 MB, which is 97 MB for a zone of 2,960 |

- **Ready in 0.43 to 0.48 s** (the map read 0.07, its tables 0.26, its picture 0.10), and 1.0 s the first a
  JVM makes (0.3 s of that the pictures of what stands in the zone, read once), where it was 0.89 s
  and 1.5; the heap at its most 176 to 184 MB over where it began, where it was 223 to 270. What it took:
  - **A tile is asked what it is once a cell** (`WorldData.tileIds`, a byte a cell). There are a hundred
    and more kinds of tile, so asking one its id, its form or its colour is a call that can't be inlined,
    and every pass asked each cell's and its neighbours'. `Cliffs.levels` and `GroundEdges.layers` take
    the ids, and tables by id say the rest (which tiles are rock and how many levels, a prop's ground,
    which are ground, each one's layer; the picture's colour, pool and height by id).
  - **The rock's levels are worked out over the cells of rock alone** (an eighth of the Citadel's), kept
    as a list in the map's order, each level over the cells of the level before: six passes a level over
    every cell of the map, with a copy of the map's tiles to ask, were 350 ms and 80 MB; 90 ms and 55.
  - **A cell's layer of ground asks nothing of the map for nearly all of it**: plain ground is its tile's
    own layer; a prop's (a third of the Citadel's cells are trees) is found among its four neighbours'
    ids as `Tile.groundUnder` finds it; rock with its own rock on both sides of it one way has no
    rounded corner for ground to show under. 175 ms to 33.
  - **The picture is shaded a row at a time** (above).
  - **Every map's tables and picture are what they were**: each table and the whole picture a texel a
    cell, digested for the 103 maps in `worlds/` and the tiled zone as the build before made them and as
    this one does, the same (`plans/mmo-bigger-world-tools`, `TablesDump`).
- **Two zones in hand** (one drawn, the one across the nearest gate ready beside it: design/mmo.md,
  *Crossing*) are 217 MB of heap live in the renderer (`render_bench --ahead=`); in the probe 209 MB
  live and 284 at the most while the second is made, where the build before held 410 and reached 536, of
  the client's 768.
- **On the render bench** (`--mmo --map=<the zone> --zone=citadel --at=549,400 --players=6 --projectiles=8`,
  the tiled zone against today's Citadel, the build before and this one alternated): a frame is built as
  quickly there as on today's zone (1.49 ms against 1.45; an hour later, the machine running slow, 2.52
  against 2.52 to 2.60) with as much allocated (4.6 KB a frame); graphics memory 219 MB against today's 216,
  where the picture a texel a cell had it at 334; the process 1,031 MB against 850, where it was 1,309
  (958 against 852 with the heap sized as the client's is, `-Xms64m -Xmx768m` and `HeapTuning`'s ratios,
  from 1,203). Handed to the GPU (timed alone on a context of its own; in the zone's first frame until 2026-12-12: *A world's first frame*), the
  picture of the 3,200 zone takes 1.3 ms where a texel a cell took 6.5, and the zone's landmarks 3.2 ms,
  which is what today's zone's take: a zone has its own few kinds however many stand in it.
- **On the real zones, as made** (2026-12-12, the wide Citadel's town, `--mmo --map=realm/citadel.json --at=town
  --players=6 --projectiles=8`, the client's heap): 102.7 MB of heap live, and 194.7 with the Dunes held ready
  beside it (`--ahead=realm/dunes.json`); a frame built in 1.13 ms where the Citadel 800 across took 1.16 to
  1.19 in the same quarter hour; graphics memory 224 MB against 216; the process 949 MB, and 1,148 with two
  zones in hand, against 844 to 890 (client/CLAUDE.md, *What a client takes in the MMO's world*).

**A world's first frame hands the GPU nothing and works nothing out of its map** (2026-12-12,
plans/mmo-bigger-world-6-play.md). In the zones four times as wide, a world's first frame through a gate took
12.6 to 17.3 ms to build where the old world's took 7.4 to 11.4, and out of a building's door 11 to 13 ms where
it took 6.6 to 9.3, a refresh missed seven times of eight. The live bench sampled the whole of such frames (the
render thread's stack every fifth of a millisecond from the frame's start: client/CLAUDE.md, *Memory and
performance*): of 35 to 39 samples out of a door, 16 to 19 in the landmarks' textures handed to the GPU
(`LandmarkSprites.texture`: a zone's twenty-odd kinds, a few megabytes each), 8 to 12 in the Tab map's picture
(`ZoneMaps.upload`: 1,480 texels a side and its halvings, 11.5 MB), and the rest the frame itself and what the
painters worked out of the map as it came (the card's marks, seven hundred camps' mobs found by name; three
hundred landmarks' kinds; the doors' plates). Now:
- **What a painter works out of a map is made with the map**, by whoever loads it (`TerrainTables.prepare`: the
  loaders' thread for a zone ahead of a gate, the packet thread for the world gone into), and kept by it
  (`WorldData.kept`): `ZoneMapMarks`, `LandmarkSprites.Plan`, `DoorPlates`. The first frame looks them up. A map
  nobody prepared (a dev tool's) has them made in that frame, as its tables are.
- **What goes to the GPU goes in the frames after the first**, behind a crossing's dark and its light coming back
  (*Through a gate*: from the moment a new world is set its frame is wholly dark): the textures of the landmarks
  in sight in the second frame, then the rest of the world's kinds one a frame, and the last world's given back
  four a frame (`LandmarkPainter.handOver`); the Tab map's picture a band of rows a frame, about a megabyte
  (`ZoneMapUpload`, `ZoneMaps.bands`: a dozen frames for a zone four times as wide), the last world's given back
  the frame after its first, and the rest at once if Tab is held before it is all there. Everything else of a
  landmark is its own from the first frame (its lights, what it throws into the air, whether it hides us, read
  from its picture's mask, which whoever loaded the map decoded), so a landmark is only not drawn in that frame,
  which is dark.
- **Measured** (2026-12-12, the live bench at 1080 lines in the world as made, `--mmo --cross --seconds=240` and
  `--doors`, the build before put first on the classpath and this one by turns, a server a run; each world's
  first frame said apart, its stack every fifth of a millisecond):

  | | the build before | now |
  |---|---|---|
  | through a gate, to build (ms) | 13.45, 13.88, 19.25 | 2.22, 2.40 |
  | out of a building's door | 10.40 to 11.78 (six) | 0.96 to 3.14 (seven) |
  | in at a door | 1.85 to 3.49 (six) | 0.62 to 2.87 (seven) |
  | the gap after it | 32 to 34 ms: a refresh missed, every one out of a door or through a gate | 15.7 to 17.1: none |
  | the longest of the thirty frames after it | 0.6 to 3.5 ms | 1.1 to 3.6 (the handing over) |
  | samples naming a `setWorld`, a landmark's texture or the Tab picture's upload | 16 to 34 a first frame out of a door or through a gate | none, in any |

  What the old world's first frames took (7.4 to 11.4 ms through a gate, 6.6 to 9.3 out of a door) is more than
  these. The runs' late frames are what they were (through a gate 6 and 6 a run before, 7 and 4 now; in and
  out of doors 3 and 4, 3 and 2).
- Every golden frame is byte for byte what it was (458 of 458): a scene's picture is its fourth frame, and the
  zone's map, held up from a scene's first, is handed over whole when it is held. `ZoneMapsTest` holds the marks
  and the plates to being made with the map and a picture's bands to covering every row of every level once,
  each within the band's bytes; `LandmarkSpritesTest` the landmarks' kinds made with the map and a picture
  readied without the GPU.

### In game: the render thread allocates next to nothing
A busy frame allocated 167KB (10MB/s) and now allocates ~3.5KB, with no GC during a
15-second bench run where there were nine. What it took, and what to keep that way:
- `EntityCollector` is a flat array of linked lists (by diagonal now, by cell then), not a
  `Map[Long, ArrayBuffer]` — the boxed cell key looked up for every visible cell was two thirds
  of all allocation, and cells the renderer removed from the map never returned their buffers to
  the pool.
- `GLProjectileRenderers.Renderer` is a trait, not a `Function5` (which boxes its floats).
- Batches map and write through raw addresses (see Batch Management).
- `GLFontRenderer` looks glyphs up in a flat Latin-1 table / `LongMap` — a
  `getOrElseUpdate` builds a closure per character drawn.
- Per-frame state lives in primitive arrays updated in place: no `java.lang.Float` map
  values, no destructured tuples in a loop.
- A card laid out every frame it is up lays itself out with loops, not collections: the pit's card
  (`PitPanel.layout`) made an `ArrayBuffer`, a tuple a button, a filtered copy of the book's offers and a
  sorted copy of the seats' sides each frame, and its status line a new string (`PitPainter.statusNow`
  makes it again only when its clock's second changes). `PitPanelTest` lays it out 30,000 times.

The same bench measured frame-build CPU ~20% lower (2.9 vs 3.6ms at Low).

### In game: where the GPU's pixels go
`GRIDGAME_GPU_PROFILE=1` makes the render bench count, per phase of the frame, the fragments the
GPU shaded (occlusion queries) and the time it took. **Compare fragments, not time**: the weak
GPUs this targets are fill-rate bound, so fragments are their cost, and a fragment count is the
same on every machine. Time is only meaningful on a desktop GPU; Apple's GPUs are tile-based
and run a whole render pass at once, so time inside a pass lands on whichever phase closed it,
and can come out negative. (Their GL answers timestamp queries with zeros, which is why it
uses elapsed-time queries.)

Mid-map on the Meadow, 16 players, at High on a 2560x1440 framebuffer, the fixed costs went:
background redraw + blit 6.7 → 0 million fragments a frame (it can't be seen mid-map), ground
7.4 → 3.7 (opaque diamonds, once per pixel), light map 1.5 → 0.4-0.6 (quarter res) — about
30 → 19-23 million in all, depending on what is in view (props and projectiles are what
varies). What is left is the post chain (6.9: the full-resolution composite and the bloom
passes) and whatever the scene holds; 150 projectiles are ~30 million on their own. The name
plates, health bars and damage numbers are ~1.3 million at full resolution whatever the tier,
the price of their staying sharp.

Measured back to back on the Hive (this machine, High, 2560x1440), render-thread CPU per frame
went 5.6 → 4.9 ms with 150 projectiles and 3.4 → 2.7-3.1 ms with 30, and GPU frame time
13.6 → 12.3 ms and 11.9 → 9.5-10.2 ms; allocation stayed at 3.6KB a frame with no GC. The CPU
came from oval segments sized to the screen, arcs rotated incrementally instead of a sin/cos per
vertex, and a four-times larger staging buffer (a busy frame flushed every few projectiles).
Bench numbers drift 20% or more between runs on this machine as it warms: compare runs made
back to back, and repeat them.

### In game: the render bench's projectiles are mostly ground slams
The render bench throws every projectile type in turn and retires each at the end of its range,
but a ground slam (speed 0, range 0: Shield Bash's shockwave, Axe Spin, the Howl, Frost Nova and
sixteen more) never travels past 0, so it is never retired. A few seconds in, 120 of the bench's
150 projectiles are those twenty slams six deep, each an expanding `aoeRing`, and that is the scene
every number above with 150 projectiles was measured on: a CPU profile of it was half `AoeRings`
and the rings it strokes. In a match a slam goes off at once. With only the types that travel
(2026-10-15, the Hive, High, 2560x1440) a frame took 1.6-2.0 ms to build where the default mix took
2.2-3.3, and the shapes it drew were 259,000 vertices a frame where the slams made 345,000. Profile
with a mix that travels (`--travelling`) before optimising for projectiles.

### In game: what the GPU's time goes to (ablation, 2026-11-08)
Fragment counts say what a weak GPU pays; on this machine (M4, a 4480x2404 display) the render
bench was also run with each part of the frame switched off in turn, to see what each costs in time
(`--travelling --novsync --at=65,65` on the Hive). The one surprise was the composite: its shader's
arithmetic, every branch included, was a third of the frame at Low, which is why it is now a
program per combination (gl/CLAUDE.md, *The composite is a program per combination of its parts*).
After that, at High: the 150 projectiles ~1.5 ms, the bloom chain ~0.9, the ground ~0.7, the
composite's sharpened full-resolution pass the most of what is left; at Low a frame is mostly the
composite at the display's resolution and the time it takes the GPU to answer a `glFinish`.

### In game: what the GPU's time goes to (the GPU kept flat out, 2026-11-26)
**At sixty frames a second this GPU isn't trying.** An M4's GPU slows its clock while there is
slack: the same frame took 1.7 to 2 times as long on the GPU paced at 60 as it did with frames
coming back to back (High, 4480x2404: an empty scene 7.8 ms against 3.9, a busy one 9.7 against
5.2, Low 2.8 against 1.5), and with another program drawing beside it every scene alike came out at
about 10. So at 60 a part switched off can show no saving at all (150 projectiles, 30 million
fragments, measured as nothing), and a frame's end lies 10 to 13 ms after its start whatever was
saved, until the GPU is asked for more than its slow clock has. What a part costs has to be read
with the GPU kept busy:

```bash
# frames back to back (JavaFX's pulses as fast as they come), and the GPU's own time on each frame
bazel run //src/main/scala/com/gridgame/client:render_bench -- \
  --jvm_flag=-Djavafx.animation.fullspeed=true --quality=high --travelling --at=67,65 --novsync
```

`GPU's own time` is a timer query round the whole frame (`GL_TIME_ELAPSED`, read back eight frames
on; left out with `--nofinish`, since a query still open makes the swap wait as a `glFinish` would),
which agrees with the wait for `glFinish` less a couple of milliseconds and, unlike the
phases' own timers (*Where the GPU's pixels go*), is one number for the frame and so means
something on a tile-based GPU. Two builds are compared by alternating whole runs; a part of the
frame by switching it off for forty frames at a time within one run and comparing with the forty
either side (the switches were a scratch object the painters asked, taken out again after).

What that found, at High on the display's own 4480x2404 (the Hive; 16 players, 150 projectiles of
the kinds that travel, status effects, barriers, traps, a dozen blasts, hits: 6.2 ms of the GPU's
time a frame; a quiet scene of 8 players and 10 projectiles 3.95):

| Part | ms of the GPU's frame | |
|---|---|---|
| the bloom chain | 2.1 to 2.4, busy or quiet | the extract 1.0, the two blurs 0.6, the wide pair 0.5: bytes moved, not pixels shaded. Now 0.8 to 1.2 (gl/CLAUDE.md, *The bloom of a dense scene*) |
| 150 projectiles | 1.7 to 1.9 | 0.012 each; a free-for-all against 15 bots has 4 in sight on average and 15 at most |
| 100 players in a town | 1.4 to 1.6 | 0.015 each: the sprite is drawn five times (four of them its outline) |
| 16 players, effects on each | 0.3 to 0.7 | |
| a dozen blasts | 0.55 | |
| the ground, and its edges | 0.2 and 0.2 | 10.8 million opaque fragments for a fifth of a millisecond |
| the composite's sharpen, grain, light map and bloom fetches | 0.1 to 0.3 together | |
| a hit's colour split, a blast's warp (the composite's moment parts) | 0.2, nothing | |
| name plates, the HUD, particles, traps, blood, barriers, glows | nothing to speak of | |
| four more render passes of 64x64 | 0.09 | a pass costs by its size, not for being one |
| a frame kept for the history (gl/FrameHistory), four a second | 0.36 | |

What is left of a quiet frame is the scene written once and read twice (the bloom's extract, the
composite) and the display written once: 43 MB each at this size, which is what a display this big
costs at its own resolution, and what the player's resolution setting is for.

### In game: nothing reads the window back with a frame still queued
Four times a second the match's window keeps a small picture of the frame for a problem report
(gl/FrameHistory). Read back before the swap, as it was, the swap waited for the GPU to finish the
frame: a frame of 8 to 16 ms in the making every quarter second, and a refresh skipped whenever the
GPU had more to do than that, which is what a player hunting mobs in the MMO's world saw as frames
stalling, at High and at Low alike. It is read at the top of the next frame now, and the same hunt
went from 427 and 444 frames over 8 ms in two minutes (9 and 17 over 16, 3 and 5 refreshes skipped)
to 1 and 1 (none, none): gl/CLAUDE.md, *The history is read back at the top of a frame*. **A frame's
cost is to be read through its swap** (the live bench's `frame through swap`, the render bench's
`swap (wall)` with `--nofinish`): timed to before it, as both benches timed a frame until then, a
wait on the GPU inside the swap is nowhere in the numbers.

### In a match nothing is collected on a timer
The app has G1 collect every 30 seconds when nothing else has (that is when it gives a match's heap
back, in the menus), and a match allocates so little (2 KB a frame on the render thread, half a
megabyte a second in all) that nothing else does for a minute or two at a time: so in a match it was
the timer that collected, and every 30 seconds the world stopped twice, for a young collection and
for the cycle's remark. In a free-for-all against 15 bots under the app's own settings (the live
bench, 130 s) there were six pauses of more than a millisecond, 2.2 to 5.6 ms, every one the
timer's; a frame being built when one falls reaches the GPU that much late. No bench had seen them:
only the app set the timer. Now it runs in the menus only (`diagnostics/HeapTuning`: off as a
match's window opens, on again as it closes; `HeapTuningTest`), and the same two minutes had two
pauses, 2.6 and 3.0 ms, a minute and a half apart: the collections the match filled the heap for.
The live bench keeps the heap as the app does in a match, and `--jvm_flag=-XX:G1PeriodicGCInterval=30000`
before its own flags puts the timer back (`-Xlog:gc,safepoint:file=...` says what stopped the world
and for how long).

### In game: what building a frame costs
On that fair mix, after `ShapeBatch` came to share its vertices (gl/CLAUDE.md, *A shape's
vertices are shared*), a frame builds in about 1.6 ms at High: projectiles are half of the
render thread's Java time and blasts a seventh, their own geometry more than the primitives that
draw it, and of the time in the driver most goes to the 130 or so draw calls a frame (a switch
between the shape and the sprite batch, or an additive toggle, ends one) and the rest to copying
the vertices (since 2026-11-08 a switch between shapes and sprites is no longer one: gl/CLAUDE.md,
*One stream for shapes and sprites*; since 2026-12-08 nor is a change of texture, up to four: gl/CLAUDE.md,
*A draw samples up to four textures*). The GPU shades about 39 million fragments a frame: the depth pass 21, the post chain
6.9, the ground 3.7, the light map 1.9.

### In game: where building a frame goes (2026-12-08)
Timed phase by phase on the render thread (a scratch copy of `GLGameRenderer` with a clock read between
its passes, put ahead of the jar; paced at sixty, the last 300 frames of a run, M4, 4480x2404), a frame
of the Citadel's town at High (16 players, 15 shots) took about 2.6 ms to build and an arena at Low
(the Hive, 16 players, 15 shots, effects, blasts, hits) 2.3: the depth pass 0.72 to 0.81 ms of it
(shots 0.28 to 0.33, about 20 µs each; the walls and props 0.19 to 0.23; players 0.09 to 0.19; the
wildlife 0.05 for sixty-odd), the ground 0.31 to 0.41, the post chain's GL calls 0.10 to 0.17, the
overlay over the world 0.15 to 0.21, the HUD 0.12 to 0.20, the ground's edges 0.03 to 0.15, and nothing
else over 0.15. Most of it is vertices written (a shot's few hundred, the ground's four a cell) and what
the driver does with them. Of a frame's draw calls in the town, 63 of 93 were a change of texture in
the depth pass and the overlays, now none (gl/CLAUDE.md, *A draw samples up to four textures*); what is
left is a change of blend (normal to additive and back: a health bar's low-health pulse, a quest giver's
mark, a death, the particles), about 25 a frame.

### In game: the ground's edges and the post chain (2026-12-08)
Where the GPU's time goes was read part by part **inside one run**: a part switched off for forty frames
and on for forty, over and over, each block of forty compared with the blocks either side of it (the
median of a dozen such pairs). Whole runs alternated land on one of two speed levels about a tenth apart,
which hid anything smaller; blocks within a run don't. Frames back to back (the GPU kept busy), M4,
4480x2404. What a part cost at High in the Citadel's town (`--map=realm/citadel.json --at=406,422 --mmo
--projectiles=15`, 3.6 ms of the GPU's time a frame): the composite 1.0 ms (its sharpen's four fetches 0.35,
the two blooms' fetches 0.29, the light map's 0.14, grain and the tone curve nothing to speak of), **the
ground's edges 0.77**, the bloom 0.69 (its extract 0.55 of it: reading the whole scene, and no cheaper for
reading a quarter of the texels), the depth pass 0.47, the overlay and the HUD 0.3, the ground's diamonds 0.28,
the light map 0.03. At Medium in the Wildwood the composite was 0.94 of 2.55 and the edges 0.30; at Low on the
Hive the composite 1.29 of 2.1 (it writes the display, 43 MB, whatever the scene's size).

- **The ground's edges** (*Where two kinds of ground meet*): the shader's loop stepped through every layer
  between the lowest and the highest round a pixel, passing over those not there (grass over cobbles is
  twelve turns for two layers); it visits only the layers there now, the same pixels byte for byte (every
  golden frame at every tier). Whole runs alternated, four pairs, the old class put ahead of the new: the
  Citadel's town at High 3.59 → 3.31 ms of the GPU a frame (−7.8%, every pair), the Wildwood at Medium 2.60 →
  2.46 (−5.6%); the Hive, which has no such edges, the same within its noise.
- **The composite's fetches at High** (gl/CLAUDE.md, *Post-Processing*): the sharpen in two bilinear fetches
  where it was four, and the wide glow added into the bloom's texture by its last pass, so the composite reads
  one bloom where it read two. The Citadel's town at High 3.29 → 3.10 ms (−5.6%, every pair); the Hive at High
  with 150 shots within its noise (−4.2% in four pairs, −0.9% in eight more). Medium and Low are drawn byte for
  byte as they were.
- **The grade at Low from a table** (gl/CLAUDE.md, *Post-Processing*, `GradeLut`): where the composite fetches
  the scene alone its time was the grade's arithmetic, at every pixel of the display; read from a 48^3 table
  made of the same lines, the Hive at Low went 2.13 → 2.02 ms of the GPU a frame (six pairs, every one; 2.23 →
  1.98 with a 64^3 one), within a level of 255. At Medium it measured no better and at High worse, so there the
  grade is worked out as before, byte for byte.
- **Together**, against the renderer before both FPS passes (bb7bd26) and before this one (9f40c9b), the three
  alternated whole runs at a time, four rounds, GPU's own time a frame: the Citadel's town at High 3.56 / 3.61 /
  3.19 ms, the Wildwood at Medium 2.67 / 2.50 / 2.44, the Hive at Low 2.42 / 2.22 / 2.01, the Hive at High
  with 150 shots 6.09 / 6.14 / 6.21 (that scene's spread is ±0.3). Medium's and Low's runs spread ±0.2 too:
  each change's own pairs above are the firmer numbers.
- **Not done: a figure's outline in one pass.** A figure is drawn five times, four of them its outline (and a
  damage number's glyph nine). With the four copies simply left out, in blocks inside one run, the frame was
  4.5% quicker in the Citadel's town (16 players) and 12% with a crowd of a hundred on the screen
  (`--players=100 --spread=screen`); the text's outline copies 5%. That is the most there is to win: one pass
  that samples the five places still makes the five fetches, and saves only the blends and the fragments, so
  it would be less, and it needs the frame's bounds in every vertex. Worth measuring for a crowd.

## Readability audit (dev tool)

```bash
bazel run //src/main/scala/com/gridgame/client:render_audit -- --out=/tmp/audit
bazel run //src/main/scala/com/gridgame/client:render_audit -- --out=/tmp/audit --maps=the_snowglobe --what=projectiles
bazel run //src/main/scala/com/gridgame/client:render_audit -- --out=/tmp/audit --what=traps
python3 scripts/render_audit.py /tmp/audit     # report.txt and worst_*.png (needs numpy and Pillow)
```

The gallery judges a projectile over three flat bands under the dark maps' grade. This judges
the whole roster, every projectile and every kind of trap over every map's real ground — each
walkable tile covering 2% of its open ground, and each pool covering 2% of it (no trap lies on a
pool) — through the real `GLGameRenderer`: the map's own background, grade, lighting, name plates,
at the player's size. A projectile is shot as every type's own look and then as every character's
own look for a type it throws (`TYPE@Character`, render/projectiles: *A projectile is drawn as its
thrower's*); a trap as ours and as an enemy's, armed. A map whose ground and sky an earlier one
already had (the four space arenas) is shot once. Every picture is taken twice, as rendered and
with what is judged taken out (a character keeps its shadow, light and name plate and loses only
its sprite; a projectile or a trap goes altogether), so the difference between the two is exactly
what it adds to the frame. The script measures that difference as CIE76 colour difference in Lab:
for characters, `edge` (the upper quartile over the silhouette's outer 6px, which is what
separates a figure from the ground); for projectiles and traps, `strong` (pixels per 1000 of its
box differing by more than 20, what reads at a glance; a trap's box is its cell and the next), with
each trap's weakest ground listed. `edge` means little for a trap that lights the ground round it,
since its whole box differs. It writes the worst of each, and the worst on each map, as contact
sheets beside the same ground without them.

Measured at High (2026-09-23): every character's edge is at least 23 on the space maps'
circuit (Windwalker, Mudslinger, Serpent and Nanoswarm, teal and green on a teal floor, are the
lowest, still readable by their contour) and at least 39 on every bright ground. The weakest
projectiles on bright ground were down to 0.6-4 strong: the lightning family and the eleven
wave crescents, pale, translucent, and in lightning's case strobing. After inking the waves
round and joining the lightning's strokes, the lowest on any ground is 8 (the Sniper Beam, a
small inked dart on snow) and the 10th percentile on snow went from 18 to 30. Traps, measured
2026-10-14: *A trap reads on every ground*.

Characters measured again 2026-11-11, after the roster's art was reviewed and redrawn where it
was weak (scripts/SPRITES.md) and with every sprite standing on its shadow (*A player stands on
the ground*): at least 27.6 on the circuit (the Mudslinger, Serpent, Mantis and Windwalker, as
before) and at least 34 on every bright ground (the Photon's pale rays on the boardwalk; everyone
else 40 or more), with medians of 41 on the circuit, 54 on the boardwalk, 60 to 62 on path, sand,
snow and ice, and 78 on grass. Standing on its shadow costs a figure about three points of `edge`
whatever its art, since the rim at its feet now lies over the shadow: the same art measured under
the old placement and the new differed by that much on every ground, and the new art under the
new placement measured the same as the old art or better (the lowest tenth on grass 67.8 to 69.7).
Compare a change to the art between two audits made with the same renderer.

Three things in its numbers are the audit's own, found redrawing the ground (2026-12-10). **A field's `min` for
characters is the Spaceman's first shot of it** (slot one, `px` about 40: his sheet not yet drawn), so read the
medians and tenth percentiles. **On an animated pool `strong` counts the pool's own change** between the two
captures, which are frames apart: old deep water's glints winking added about 6 per 1000 to every projectile over
it, and calmer water read 6 points "weaker" with its projectiles exactly as strong once each shot's change outside
the boxes was taken off. **A trap's numbers move between two runs of the same art**, its glint's phase at the
capture its own (one field's median by up to 5 and its tenth percentile by up to 15, about 1 on average over 69
fields), so read a trap's change over many fields, not one. With the ground and pools redrawn (scripts/CLAUDE.md,
*Tile Sprites*), every map's characters held within a point of their medians and tenth percentiles (the lobby maps'
18 fields and the fourteen zones' 118: the mean change +0.1), projectiles on the lobby maps' 22 within a point and a
quarter but the deep water's artifact above, and traps on average where they were (+0.0 the medians, +0.4 the tenth
percentiles over the zones' 118). The first draft of the cobbles, a step paler, cost projectiles on them under a bright
sky 4 points; the setts keep the old cobbles' mean tone. A picture is about 4 MB, so the fourteen zones' pictures are
18 GB at once: audit them a map at a time.

A prop moves the audit only where it stands in front of what is shot, so its redraw is read the same way, over many
fields. With the natural props redrawn (scripts/CLAUDE.md, *A natural prop has volume*, 2026-12-10): characters on the
lobby maps' 18 fields +0.04 on the medians and +0.19 on the tenth percentiles, on the zones' 114 -0.08 and +0.03, no
field past what two runs of the same art move (half a point a median, a point a tenth percentile: the Wildwood's leaf
litter -1.6 in one run and -0.6 in the next); projectiles on the lobby maps' 22 within 0.4; traps +0.16 and -0.36,
the crypt's cobbles' median 2.8 lower in two runs out of about 130 (its tenth percentile and every trap's weakest
ground as they were), the bare trees' new twigs covering a trap behind them a little more.

The blocks and the rock masses redrawn (scripts/CLAUDE.md, *Rock that stands in masses* and the town's tiles,
2026-12-10: no piece's or block's silhouette moved, only what is painted inside it) moved the audit by no more than
two runs of the same art do: characters on the lobby maps' 18 fields -0.04 on the medians and -0.14 on the tenth
percentiles, on the zones' 114 +0.03 and -0.14, no field past 1.2; projectiles on the lobby maps' 22 -0.05 and
-0.12, none past 1.3; traps -0.37 and +0.28, the largest drops (the Lagoon's sand and boards, 3 to 4 on a median out
of about 135) on a map with no block of the family on it. A wall's busier face behind a figure costs it nothing the
audit sees: what separates a figure is its ink and its rim, and a face's darks are its cracks and joints, thin.

The built props redrawn (scripts/CLAUDE.md, *A made thing has volume too*, 2026-12-10: every made thing inked round
whole with a rim of light, the ruins four shapes where there was one) moved it no further: characters on the lobby
maps' 18 fields +0.03 on the medians and +0.31 on the tenth percentiles, on the seven zones where most of them stand
(the Necropolis, the Metropolis, the Acropolis, the Dunes, the Citadel, the Aerie, the Hollow: 54 fields) -0.02 and
-0.13, none past 1.1; projectiles on the lobby maps' 22 +0.05 and -0.03, none past 0.9; traps -0.11 and +0.09, the
largest drops the Crucible's ash (3.5 on a median out of about 130, a map with none of them on it) and the Wildwood's
cobbles (2.7, round its rings of ruins: the wall's corner and the doorway are broader than the old broken column).

## Golden frames (dev tool)

```bash
bazel run //src/main/scala/com/gridgame/client:golden_frames -- /tmp/golden                 # every scene, High
bazel run //src/main/scala/com/gridgame/client:golden_frames -- /tmp/golden --quality=low   # (or medium)
bazel run //src/main/scala/com/gridgame/client:golden_frames -- /tmp/golden --scenes=meadow,snow
bazel run //src/main/scala/com/gridgame/client:golden_frames -- /tmp/golden --scenes=meadow_menu --lang=ko --zoom=150
bazel run //src/main/scala/com/gridgame/client:golden_frames -- /tmp/g400 --scenes=tavern_smashed --later=400
                                                     # every frame 400ms on: a moment later of what moves
```

Fixed scenes — players, projectiles, blasts, barriers, traps, the divider, the HUD (R cooling down
among it; a kill announced and a run of them; practice's), the edges of the maps, a charged shot's aim, every kind of attack being aimed, the pointer,
walls in front of and beside us, a hit's blood at every stage (on grass, snow, the Hive's deck, sand and scorched rock: `*_blood`), every kind of trap, ours, an enemy's, arming and going off, on six grounds (`traps_<map>`), barriers facing every way, going up, coming down and struck, on five (`barriers_<map>`), the five items on four grounds, the
menu Esc brings up, the scoreboard Tab holds up, the camera zoomed all the way in, and each zone of the MMO's world with
its map Tab holds up there (`zone_map_<zone>`, `zone_map_escort`, `zone_map_wilds`, `zone_map_inside`: *The zone's
map Tab holds up*),
each of its five lands' mobs at a camp of that land (`mobs_tundra_taiga` … `mobs_acropolis_terraces`, the land by the generator's name for it, which camps there are read from the zones' maps as the tool starts: design/mmo.md, *Mobs*) and its five quest givers each where they stand, with the quests' HUD and cards (`quest_*`: *The MMO's quests*), its chest of gold and the gold's HUD (`gold_*`: *The MMO's gold*), its shops and taverns, their keepers, cards and drinkers (`shop_*`, `tavern_*`: *The MMO's taverns*), and its town's people with someone wanted among them (`townsfolk_*`: *The MMO's townsfolk*), and each zone's two wonders with their landmarks, walked into, the name up (`wonder_<zone>_1`, `_2`: *A landmark is drawn in upright strips*) — drawn by the real GLGameRenderer on a stopped clock (`FrameClock`) with its randomness seeded
(`seedRandom`), so the same build draws the same pixels every time. It is the check for a change to
the renderer that is meant to change nothing: write the frames from both builds and compare them
byte for byte (`cmp`). A change that is meant to show must be judged by eye, in the galleries and in
a match.
