# common/model

The game's rules as data and plain logic, shared by the server (which runs them), the client (which
predicts and draws them) and the bots. Nothing here does I/O or knows about a match's threads.

What the rules are is written up by feature in `design/`: characters.md (the roster, roles, cast
behaviors, movement), combat.md (projectiles, on-hit effects, items), barriers.md, traps.md,
match-flow.md (the opening, and who wins). This file is how the package is put together.

## The registries

- **A character's sheet** — `SpriteSheet`: how `sprites/<name>.png` is laid out (a row a facing, eight
  columns of poses: standing, the walk's three, idle's two, an attack's ready and strike), which the
  art's generator writes and the client's renderer, menus and tests all read from here; and which way
  a figure faces on the screen for a step or an aim of the world's (`facing`, `facingAim`), which is
  not `Direction.fromMovement`, the world's own axes the rules go by (client/render/CLAUDE.md, *A
  player is never still*; scripts/SPRITES.md, *Poses*).
- **Characters** — `CharacterDef` (its schema; `Ability.scala` for abilities and their
  `CastBehavior`s; `CombatRole`) serves every character by id from `roster/`, a file per category
  (`Originals` … `Specialists`, and `Retired` for definitions no character throws any more).
  `Roster` gathers them. Initializing `CharacterDef` registers every `ProjectileDef`: each category's
  definitions first, then the variants (`Roster.variants`), which copy their base's numbers from the
  registry and set an effect or a damage of their own. Some exist only so their thrower's damage can
  differ from the others who throw the base (the Maul, the Arena Axe, the Throwing Star, the Mantis
  Scythe; see design/characters.md, *Balance*; and the Gambler's Card Heavy and the Puppeteer's Chain
  Bolt Heavy, *No volleys of more than three*), and the Gladiator's Lasso so that his rope can hold
  its catch while the ranged characters' Rope only pulls (*A fighter can finish what it starts*); a
  new one needs its look, preview and sound (the base's) in `GLProjectileRenderers`,
  `AbilityPreviewPalette` and `AbilitySounds`.
- **Mobs** — the MMO's creatures (design/mmo.md, *Mobs*) are characters nobody plays: `roster/Mobs.scala`
  defines them (ids 112 to 201, one for each land of each zone: past 127 an id is a negative byte, so
  whatever counts by it counts `id & 0xFF`; their blows made as the roster's variants are, mobs that
  strike alike sharing one, `ProjectileType.MOB_*`; a `MobTraits` each), and
  `CharacterDef` serves them by id with the rest (`get`, `isKnown`) and lists them apart (`mobs`,
  `isMob`, `mobNamed` for the name a map gives one). **`all` and `isValid` are what a player may
  be**, and never a mob: whatever lists the characters to pick, or holds a client's pick to the
  roster, asks those; whatever draws, names or looks up whoever is in a match asks `get` and
  `isKnown`. `Mob` has the rules every mob keeps (its leash and how far past it it chases, how far a hurt one looks, how long it
  stays dead, how near a player wakes its camp, its stroll) and its ids (`Mob.id`, `Mob.is`: bots'
  ids from 2^40 up, so `TeamAssignment.isBot` holds for a mob too).
- **The MMO's people and their quests** — `NpcDef.all` (five a zone, one for each of its lands' mobs,
  and a traveller in each town: a name, what they are, the roster character whose look they wear, the
  name a map calls them by; and after them the fourteen shopkeepers, each in the inside of their town's
  shop, and the fourteen barkeeps, each behind their town's tavern's bar (a zone added since has its two after its own
  people: the Arcanum's 117 and 118, the Carnival's 124 and 125, the Ironpeaks' 133 and 134, the Reef's 142 and 143), who `keeps` their building and say a
  `greeting` as their card comes up, with no quest: `keepers`, `keeperOf`, `keepsShop`, `keepsTavern`) and `QuestDef.all` (one each, a quest for every mob: its giver, the mob to
  kill and how many, and what its giver says at each stage; and the fourteen escorts, each a traveller
  taken home to the zone `to`, no mob, one of it, nothing said under way and no thanks, the travellers
  of the nine in a ring of their own, those of the zones added west of them in another and the east
  column's two in a third, every ring whole from the Metropolis, which closed the last, 2026-11-28, until the
  Arcanum, 2026-12-12, whose ring is the Reef's, so `Escort.ringless` held "arcanum" until the Reef closed it, and the
  Carnival, the same day, whose ring is the Ironpeaks', which held "carnival" until the Ironpeaks closed it, both
  2026-12-13, and every ring whole again since, `ringless` empty: design/mmo.md, *Escorts*), served by id
  (`get`) and looked up by a map's name (`NpcDef.named`), by giver (`QuestDef.givenBy`) and by the
  mob a kill of which counts (`QuestDef.countingKillsOf`, allocating nothing). **An id is an `Int` from 0 to 255**
  (`NpcDef.MostIds`, `QuestDef.MostIds`, 2026-12-12: a signed byte until then, 112 NPCs and 84 quests of 128, where a
  zone brings eight and six): a QUEST carries a quest's in a byte read unsigned, and a traveller's id an NPC's in its
  low byte (`Escort.npcIdOf`). The fourteen's quests have their givers' ids; a zone added since has its people from 112,
  after the fourteen's keepers, and its quests from 84, in its givers' order (QuestTest, ShopTest, TavernTest). Their English text is
  here as a character's is; the client's catalogs have it in each language (design/mmo.md, *Quests*).
- **The MMO's gold** — `Gold` works out what each thing is worth from how hard it is, so both ends
  agree and a number moved moves the gold with it (design/mmo.md, *Gold*): what a mob drops
  (`droppedBy`: a coin for so much of its health and so much of its blow, a table by character id,
  allocating nothing), what a quest pays (`paidFor`, kept on each `QuestDef` as `reward`), what a
  purse does (`plus`: only grows, no further than `Most`), and the rules of gold lying on the ground
  (how near it is taken from, `PickupCells`; how long before it can be, `SettleMs`; how long it
  lies, `LiesMs`; how many piles lie in a zone, `MostPiles`). `Chest` has the rules of a zone's chests
  that both ends keep (how near one is opened from and the server's slack, what it holds, how long a
  land is without one, where its guards stand, how many, which camp they are like, `guardedLike`,
  the nearest, and which land a spot lies in, `landOf`, that camp's: a zone with the ground for it, `GroundAChest` of
  walkable ground a land, has a chest standing in each of its lands at once, at one of the land's own spots,
  and any other zone one chest: design/mmo.md, *The chest*). `Shop` has the shops' (design/mmo.md, *Shops*): what one sells
  (`Goods`, every item that lies on the ground, in the tray's order) and for how much (`priceOf`, the same
  in every town), the item a client's id names if a shop sells it (`goodsOf`), and the nearest keeper
  within a talk of a point (`keeperNear`, allocating nothing), which the server judges a purchase by and the
  client offers one by. What each item does, in a line, is its `ItemType.description`, which a shop's card
  says. `Tavern` has the taverns' (design/mmo.md, *Taverns*): what one pours (`Drinks`, a `Drink` each: a beer)
  and for how much, the nearest barkeep within a talk of a point (`barkeepNear`), and how drunk: a time a drinker,
  `MsPerDrink` more a drink (`soberAfterOneMore`), so many drinks in them (`drinksIn`), as one of four levels
  (`levelOf`) told in two bits of every update (`flagsOf`, `levelIn`, `DrunkShift`), and enough at `MostDrinks`
  (`mayPour`). `Drunkenness` is how drunk someone looks on a client, eased from the level the server last said,
  and when they last drank (`Player.drunk`; the client's own).
- **The MMO's escorts** — `Escort` (design/mmo.md, *Escorts*): a traveller walking with whoever is
  taking them home is a character nobody plays, told by their id alone (`Escort.id`, `is`: mobs' ids
  from 2^29 past the mobs', below a town's people's, so `Mob.is` and `TeamAssignment.isBot` hold for
  them and `Townsfolk.is` doesn't; the low byte which traveller, `whoIs`), three times as tough as their
  look (`healthOf`, which `Player.setCharacterId` asks on both ends); where a player is with one (the
  log's progress while it is under way: `With`); the numbers of how one follows and fights; and the way home, a
  gate at a time across the world's grid (`gatesBetween`, `nextGate`: the fewest gates, by a search over the
  zones side by side, `WorldRegistry.mmoNeighbour`, worked out once for every two zones, so a way goes round an
  empty cell of the grid and never into it; where two are as short, east or west first); and which zones wait
  for the ring of travellers they belong to before they have one (`ringless`: empty while every ring is
  whole, as every one was from the Metropolis until the Arcanum, which waited there for the Reef, and is again since the
  Reef wrote both of theirs; the Carnival waited there for the Ironpeaks, which wrote both of their travellers).
- **The MMO's hirelings** — `Hireling` (design/mmo.md, *Hirelings*): one of a town's people hired to walk with
  whoever paid them is a character nobody plays, told by their id alone (`Hireling.id`, `is`: mobs' ids from 2^28
  past the mobs', below the travellers', so `Mob.is` holds for them and `Townsfolk.is` and `Escort.is` don't), **as
  tough as a player of their look** (`healthOf`, which `Player.setCharacterId` asks on both ends: the townsperson
  they were is twice that) and striking as often as one's primary (`AttackEveryMs`, `Constants.SHOOT_COOLDOWN_MS`), at
  their look's own walk after anyone and a traveller's following (`FightPace`, `FollowPace`); what a hire costs and how
  long it lasts (`Price`, `ForMs`, an hour, and `onTheWire`, how long is left as a GOLD carries it), how many may walk
  with one hirer at once and the places of their party (`MostAtOnce`, six; `isPlace`, which a client's DISMISS is
  held to), how near the townsperson one is hired from (`inReach`), and the numbers of how one follows (a
  traveller's), and `FoeMs`, how long a quarrel with a player lasts after its last blow. The server's `game/Hires`
  runs them.
- **The MMO's pets** — `Pet` (design/mmo.md, *Pets*): the eighteen (`all`, a `PetDef` each: its id from 1, the key its
  art goes by, its name, the zone whose town's shop sells it, how it goes along, `gait`, and what its row on a shop's
  card says), which town's shop sells which (`soldIn`, `soldBy` a keeper), what one costs (`Price`), how many follow
  anyone at once and their places (`MostAtOnce`, three; `isPlace`, `freePlace`, `count`), and three places as the wire
  carries them in three bytes (`pack`, `unpack`, `placeIn`) and made good from whatever a client or a link says
  (`cleaned`). The server's `game/Pets` keeps who has which; each client walks them (render `PetFollow`).
- **The MMO's taverns' pits** — `Arena` (design/mmo.md, *The tavern's pit*): the three kinds of bout (`Duel`,
  `Teams`, `Brawl`: their seats, the fewest that begin one, their sides and which seat is on which, how many
  minutes, the match's mode, the small maps each is fought on), a pit's phases and how long each lasts, the ladder
  of odds (`Ladder`, an `Odds` each, `Evens` its place of 1/1), what a stake wins (`profitOf`, rounded down) and
  the biggest stake an offer's gold still covers (`coveredBy`), the stakes there may be (`LeastStake`,
  `MostStake`, `StakeSteps`, `MostOffers`, `MostBets`), who may bet on what (`mayBack`, `mayLay`: a fighter only
  on their own side winning), who won a bout from its standings and who stayed in it (`winnerOf`: a side nobody
  stayed in loses, a draw is no winner), and the words the wire says it in (`Refusal`, `Word`). `ArenaBook` is a
  bout's book, the central server's (`server/cluster/ArenaDirector`): its seats (`ArenaSeat`), offers
  (`ArenaOffer`: the gold put up, what nobody has backed, what is staked on it) and bets (`ArenaBet`), opened,
  offered, backed, withdrawn and closed (what nobody backed handed back), and settled once (`settle`, an
  `ArenaPayout` each: what it pays and what each put in), **paying out exactly what was put in**; no clock and no
  lock of its own, the director's lock its own.
- **The MMO's townsfolk** — `Townsfolk` (design/mmo.md, *Townsfolk*): the people of a zone's town are
  characters nobody plays, as mobs are, but wearing roster characters' looks (`zones`, `looksIn`: eight a
  town, by the region's name). Told by their ids alone (`Townsfolk.id`, `is`: mobs' ids from 2^30 past
  the mobs', so `Mob.is` and `TeamAssignment.isBot` hold for them too); twice as tough as their look
  (`healthOf`, which `Player.setCharacterId` asks on both ends); and the numbers of the peace they keep
  (how long whoever breaks it is wanted, how far past the town they go after them, how quick, how often
  they strike, the flag a PLAYER_UPDATE carries it in). The server's `game/Towns` runs them.
- **The MMO's own bots** — `WorldBot` (design/mmo.md, *Bots*): the characters nobody plays that walk each
  zone as its players do (server/bots `WorldBots`) are players to everyone but the server, which tells them
  apart by their ids alone (`WorldBot.id`, `is`: lobbies' bots' ids from 2^39, below every mob's, so
  `TeamAssignment.isBot` holds for them and `Mob.is` doesn't: struck, scored and counted as players, but
  never counted in `playerCount` or the characters players pick, and carrying gold, which no lobby's bot
  or mob does). Nothing else of them is here: the client never needs to know one from a player.
- **Projectiles** — `ProjectileDef` (what a type does; `ProjectileType` names the ids,
  `OnHitEffect.scala` the effects) is a registry filled by `CharacterDef`; `ProjectileDef.get`
  makes sure `CharacterDef` has initialized, so the first lookup anywhere finds every type.
  `ProjectileDefRegistryTest` checks that, alone in its JVM.
- **Traps** — `TrapDef` in `Trap.scala` fills its own registry (`TrapDef.all`), so nothing can look a
  trap up before it is there; `TrapDef.register` is how a test adds one the roster lacks.
- **Tiles** — `Tile.all`: an id is its column in `sprites/tiles.png`, so ids have no gaps (`Tile.byId` is the
  tile at an id, `Tile.isId` whether there is one: a map's loader asks both; `fromId` takes anything else for grass).

## The rest

- `Player` — a player's state as the server holds it (health, position, effect timers, a barrier,
  server moves and how many were knockbacks) and as the client mirrors it for everyone else.
- `Projectile` — one in flight: its movement step, collision cells, ricochet, distance travelled,
  and the `Cast` it was fired in (every projectile one press of an attack fired, which pushes a
  player once however many of them strike).
- `WorldData`, `Tile` (with `TileForm`: ground, pool, block, prop), `TeamDivider`, `MatchOpening`.
  A map counts its ground that can be walked on once (`walkableCells`: of the part the game is played on,
  as its tiles were when first asked), which a zone of the MMO's world lays its items by; and **where a life
  begins when no spawn point will do** (`getValidSpawnPoint`: a walkable cell fifty cells from everyone, or
  on a map too small for that twenty-five, twelve, five, one, any such cell as likely as any other) is found
  by drawing cells at random, every cell looked at only where few will do and nothing made for any of them:
  every cell was looked at every time, and a `Position` made for each that would do, nine million in a zone
  four times as wide (`WorldDataTest` holds the places to those the long way finds).
  A map says every cell's tile by its id in one array of bytes when asked (`tileIds`, made anew each time:
  for whoever is about to look at every cell and its neighbours, `Cliffs.levels` and `GroundEdges.layers`
  among them, since a tile asked what it is is a call a cell), and has a place for what whoever draws it
  has worked out of it (`kept`, a slot an owner: the client's terrain tables and the picture its map is
  drawn from), **held by the map and by nothing else**, so it goes when the map does
  (client/render/CLAUDE.md, *A map's tables are made by whoever loads it*). **It counts the tiles changed in
  it through `setTile`** and says which (`tileChanges`, and `tileChange(n)` for the cell of each of the
  newest `ChangesKept`, 4,096): whoever keeps something worked out of the tiles up to date reads one number
  to learn nothing has changed, which is nearly always (the client's ground tables, once a frame, where
  every cell on screen was looked at each frame to see). Every change the game makes to a map goes through
  `setTile` (a fence put down by a player or a bot, a fence the client is told of, one it puts back as it
  goes out of sight); a tile written straight into `tiles` (the map editor's, a test's) is no change to
  anyone who asks there.
  A world made of several parts (the MMO's) has `regions` (`Region`: a named disc with the
  background it is graded by, one of them the hub), and says which one a point is in (`regionAt`,
  allocating nothing), the background there (`backgroundAt`) and the one whose edge is nearest
  (`nearestRegion`); a lobby's map has none (design/mmo.md). A zone of the MMO's world (its maps in
  worlds/realm/) says which part of its map is its own ground (`play`, a `Playable`; null for a map
  that is all its own): the rest is its apron, a strip of the zones beside it past its borders, which
  is terrain to whatever draws the map and nothing to the game. **`inPlay` is the one question**:
  `isTileWalkable` and `stopsProjectile` ask it first, so nothing stands on an apron or flies over
  one, and whatever asks about the map's edge for the game's sake (a shot off the map, a gate's side,
  how far a point is from a border) asks about the edge of what is in play, not `width` and `height`,
  which are for drawing. It has `gates` too (`Gate`: a name, the zone and gate it leads to, its pad, a
  rectangle of ground against the edge of the zone's own ground, where an arrival through it stands,
  and the sky of the zone across), and says which pad a cell is on (`gateAt`, allocating nothing), which gate a name is
  (`gate`), and how much of what is at a point is the zone's across each gate (`skyShare`: none
  `Gate.BlendCells` from the border the gate is a door through, a half on it; the wilds are laid to
  that share and the client's light follows it: design/mmo.md, *The world*), and the sky of the zone whose
  ground a cell is (`skyOfGround`: the map's own on its own ground, on its apron the sky the gate through that
  border names), which what stands on a mountain's top asks (`Cliffs.crown`). And it has `camps` (`Camp`: a disc of
  open ground in its wilds, the mob that lives there by name and how many, and which of the zone's
  sub-areas it stands in, `area`: each of a zone's five lands has a mob of its own, which is its
  camps'), which the server stands
  its mobs in (design/mmo.md, *Mobs*); a lobby's map has none. And `npcs` (`Npc`: who, by the name
  the code knows them by, the cell they stand on, and for someone out in the zone's wilds rather than
  its town the land they stand in, `area`, as a camp's), which the client draws and the server judges a
  talk by (`npcNear`, the nearest within so many cells, allocating nothing; `npc`, by name): an NPC is
  the map's, never a player of the match. And `chestSpots` (`ChestSpot`: a cell deep in its wilds),
  the places its chest of gold may stand, of which the server has it at one at a time and tells only
  whoever is in sight (design/mmo.md, *The chest*); a lobby's map has none. And its **wonders**
  (`wonders`, and `wonderAt`, allocating nothing: design/mmo.md, *Wonders*), the places out in its wilds
  made to be found, each a `Region` for its name and its disc and for nothing else (its background its
  zone's: no town, nobody arriving), and the **landmarks** standing in them (`landmarks`, `Landmark`: the
  name its art goes by and the cell it is anchored to). A landmark is nothing to the game: the cells it
  stands on are `Tile.Footing` in the map, a prop with nothing of its own to draw that nobody walks or
  shoots through, under which the ground round it is laid (`Tile.groundUnder`, which for a footing shut in
  by others, or standing in water, takes the nearest ground or pool a ring of cells at a time); a client
  draws the landmark's art over them (client/render, `LandmarkPainter`). The zone's **curios** are landmarks
  too, in the same list after its wonders' (design/mmo.md, *Curios*): the small things scattered over its wilds,
  in no wonder, which the map tells from the wonders' in no way and the game not at all (the landmarks' index
  says which kinds are curios, for the generator and the map's tests). `Crossing` is the rules
  of a gate, which both ends keep (design/mmo.md, *Crossing*): a step from a cell on no pad onto one is
  the crossing (`onto`, allocating nothing), nobody crosses within `FightMs` (3s) of taking or dealing
  damage (`inAFight`, on `Player.lastFoughtAt`), no fence goes up on a pad or within `FenceClearCells` of
  one (`WorldData.nearAPad`, `Gate.cellsFromPad`: a building's door is three cells wide, and a fence never
  comes down: *Shops*), an arrival is safe for `SafeMs` (2s) or until they act
  (`Player.safeUntil`: `isSafe` counts as the shield, `hasShield`), and the client loads the zone across
  within reach of a gate (`loadAheadCells`: a twentieth of the zone's width, 40 cells at the least, as
  today's zones always had, and 200 at the most; `cellsFrom`) and keeps it
  `KeepAheadCells` (40) past that (client/game `ZoneChange`; design/mmo.md, *Crossing*). `Player.startCrossing` lets a player go through
  once.
- `Adventure`, `WaveSpawn`, `WaveWord` — the MMO's adventures (design/mmo.md, *Adventures*): an adventure's hall's map
  says where its waves come from and of what (`WorldData.waves`, a `WaveSpawn`: the mobs by name, and the rectangle of
  the hall's far end; null for any other map, `isAdventure`), and `Adventure` has the rules both ends keep: when the
  first wave comes, the breather between two, how long after a party falls the first comes again, how many a wave is
  (`sizeOf`, so much of its kind's health), which kind wave n is (`kindOf`), and the march (`MarchCells`, `MarchPace`);
  `WaveWord` what GameEvent.WAVE says of them. The server's `game/Waves` runs them.
- `Quest`, `QuestState`, `QuestLog` — the rules of a quest that both ends keep (design/mmo.md,
  *Quests*): how near its giver one is taken or handed in (`Quest.TalkCells`, and the server's slack),
  and a player's log, which is where the rules are: a quest taken once (`accept`), a kill of its mob
  counted while it is active and no further than its count (`killed`), handed in only with them all
  (`turnIn`), given up only while active (`abandon`), and a log said by someone else (`set`,
  `restore`: the server to a client, a zone to the next) kept inside those. An escort is picked up
  (`pickUp`), failed as its traveller falls (`fail`: no longer held, to be picked up afresh), done as they
  come home (`deliver`), never taken or handed in so, and one at a time (`escorting`; *Escorts*); that one
  player in the world has each traveller at a time is the server's to keep, which alone knows who else
  has whom. The server keeps one a player, the client its copy of ours; every method locks, and the
  readers allocate nothing.
- `Sight` — the sight cells a world told by range is cut into (the MMO's: design/mmo.md, *Told
  only what is near*): which cell a point is in (along the screen's axes, `x - y` and `x + y`),
  which cells a player is told of (`sees`: within `Reach` of theirs), the cell the server keeps
  them in as they walk (`settle`, which holds a little past its edge), how far apart two players
  are certain to be told of each other (`Certain`) and how far apart they can be and one still be
  told of the other (`Farthest`, which is what a mob's camp wakes by), and the zoom that fits a window
  inside that (`zoomToFit`). The server sends by it and the client forgets by it, so it is here.
- `GroundEdges` — (a cell's layer in a grid of them is its byte's low six bits, `LayerMask`: the bits over
  them are whoever keeps the grid's, and `hasEdge` reads through the mask; `layers` over a map's `tileIds`
  asks the map nothing for plain ground, for a prop with ground beside it or for rock with no rounded corner)
  where two kinds of ground meet, which spills over which (a layer per ground that
  meets its neighbours that way: the natural ones, lava, the space maps' deck over open space, and
  low among them the two pavings, flagstones and cobbles, which whatever grows spills over; other
  ground built in pieces, and blocks, take none; thirty-one layers of the forty the edges' shader has
  uniforms for, `MostCount`, six bits a layer in a quad's colour since 2026-12-12, where five held thirty-one: room
  for each of four more zones of the MMO's world to bring two; and a ground that is one of them with a little something on it
  shares its layer: `detailOf`) and how the one soft, inked edge between them looks,
  with `shade`, the edge at a point, which the menus' map pictures draw and the match's shader
  follows line for line (client/render/CLAUDE.md, *Where two kinds of ground meet*). Nothing in it
  is a rule of the game: a cell is walkable or not as its tile is.
- `Cliffs` — the rock that stands in masses (mountain, cliff, mesa, basalt, ice) and the two walls
  of built stone (`Wall`, `Crypt`), which the game draws as one rounded solid a mass and not a cube a
  cell (client/render/CLAUDE.md, *A mass of rock is one rounded solid*; scripts/CLAUDE.md, *Rock that
  stands in masses*): which tiles they are and each one's looks, level by level (`looksById`: the
  atlas's columns after the tiles' own, seven a look; `heights`, `lift`, `light`); how a mass rises
  in levels toward its middle (`levels`, worked out over the cells of rock alone, by their tiles' ids: a
  level begins a few cells in from the edge of the one
  below, how far wandering from place to place, the highest breaking up deep inside a wide mass;
  the map's edge is a mass's edge, and so is the edge of a picture of part of a map; built stone has
  one level); which piece each quarter of a cell is, from the three cells that meet it at its
  corner (`caseOf`), and the order they are drawn in; what stands on a wide top (`crown`: a prop of
  the map's own, here and there, more together in some places, and under a sky nobody builds a snowman
  under, `NoSnowmenUnder`, the Shogunate's spring and the Metropolis's city, a boulder where a snowman would
  stand); the line a quarter's foot is drawn
  to where it faces the camera (`footlines`, for its shadow); and what ground shows under a
  rounded corner (`groundUnder`, which `GroundEdges.layerAt` asks too). Like `GroundEdges`, nothing
  in it is a rule of the game: a cell of rock is a block to whoever walks or shoots, wherever its
  drawn edge runs. `CliffsTest` holds it, and the atlas to it.
- `Movement` (the one rule that turns a character's pace into a step interval, and a step into how many
  of them it takes: two straight across the screen, `intervalsFor`, which the input handlers walk by, and
  everything the MMO's servers walk: its bots, mobs, towns' people and travellers), `Teleport` (the
  landing cell of a star or a blink, picked the same way on both sides), `TrapPlacement`,
  `Barrier` (the shape both sides stop shots on and draw), `TeamAssignment`, `MatchResults`.

## Adding a New Tile Type
1. Add case object to `Tile.scala` with the next id (an id is its atlas column, so no gaps),
   name, walkable, color. A non-walkable tile that isn't a block overrides `form` (`Pool` or
   `Prop`), and a prop names the `ground` it grows out of. A pool whose frames aren't an animation
   overrides `animates`, as does a block whose frames are one (the energy field's: any other block's
   four frames are four variants of it, picked by position as a prop's are), and a tile whose variants
   aren't picked at random by position overrides `variantAt` (`Tile.scattered` for a prop a map sets
   out at even steps: the usual rule repeats every four cells, and a cell and the one a step down the
   screen from it are the same variant by it; every ground is scattered already, by the trait's own
   `variantAt`). A ground that should meet its neighbours in a soft edge (not one built in
   pieces) gets a layer in `GroundEdges`, its `color` the one its tile is painted (`GroundEdgesTest`
   checks the atlas), and its edge's look there: a place in the order (what spills over what) and an
   entry in each of the arrays beside it, of the forty layers the edges' shader has room for
   (`GroundEdges.MostCount`; six bits a layer, `Bits`; thirty-one are taken: the Arcanum's aether, over the coolant, and its gloam, on top; the Carnival's boards, a
   paving over the cobbles, and its turf, on top; the Ironpeaks' hexstone, a paving over the boards, and its slag, over the dirt; the Reef's mosaics, a paving
   over the hexstone, and its seabed, over the sand, the latest). A new layer goes where it lies among the others, those above it moving up a
   number: a layer's number is its place in that order and nothing else (the Tangle's blackwater went in
   under the water, and every golden frame drawn with the old numbers and the new was the same bytes),
   and each array beside the order takes its entry at the same place. A ground
   that is another ground with a little something on it (tall grass, snow in drifts, cracked earth:
   the detail grounds a map lays in swathes over the plain one) is meant to share: list it with its
   plain ground in `GroundEdges.detailOf`, which gives it the layer and has `GroundEdgesTest` hold its
   tile to that ground's colour at its edge. Its own `color` is the plain ground's a shade toward
   what lies on it; nothing draws with it (the menus' map pictures and the map editor draw the tile
   art; a blocking tile's `color` is the colour of the chips a shot knocks off it). A
   non-walkable tile stops projectiles unless it overrides `stopsProjectiles` (water and lava do:
   shots fly over them).
2. Add to `Tile.all` sequence, and bump the count in `WorldDataTest`
3. Write its draw function in `scripts/generate_tiles.py` and add it to `TILES` with its form. A
   block also needs `BLOCK_HEIGHTS` (and `ANIMATED_BLOCKS` if its frames move, or `VARIED_BLOCKS` if
   they are four variants of it, as a town's walls are; otherwise its one frame is drawn four times).
   Rock, or a wall of stone, that maps lay in masses is not a block with a draw function but one of
   the cliffs': a `Look` in `scripts/cliff_art.py` and a line in `Cliffs.looksById` (scripts/CLAUDE.md,
   *Rock that stands in masses*, has the steps), and a `ground` of its own, for what shows under a
   rounded corner with no ground beside it.
   Its id goes in `generate_maps.py`'s names and `PREVIEW_COLOURS` for a generator to use it, and
   in `map_audit.py`'s `WALKABLE` if it can be walked on (the generators and the audit take what is
   open ground from there). A small prop can
   be enlarged with `PROP_SCALE`. A prop whose ground isn't grass goes in `tile_gallery.py`'s
   `PROP_GROUND`, and one that picks its variant by `Tile.scattered` in its `SCATTERED`.
   A tile that sheds light gets it in the client's `TerrainPainter.drawGround`, beside the lamp's
   (client/render/CLAUDE.md, *The terrain's own light*).
4. Run `python3 scripts/generate_tiles.py`, then look at it with `scripts/tile_gallery.py` and in
   the render bench (`TileTest` fails until the atlas has the new column)
5. Use in world JSON files (the map editor's palette lists every tile)

## Adding New World Layer Type
1. Add case in `WorldLoader.parseLayer()` match statement
2. Implement tile placement logic
3. Supported layer types (`common/world/WorldLoader`): `fill`, `rect`, `border`, `circle`, `line`, `points`, `grid`,
   `packed`

**Every map in `worlds/` is one layer, all of its cells** (`WorldLoaderTest`): a `grid` (a row a string of
tile ids: what the map editor saves, and what the lobbies' maps and the MMO's insides and halls are), or, a
zone of the MMO's world, `packed` (every cell row by row, a tile's id a byte, deflated and written as base64:
scripts/CLAUDE.md, *Maps*; scripts/map_audit.py's `layer_of` writes it). The loader reads either a row at a
time, finding each tile by `Tile.byId`: a zone of 3,200 cells a side in a twentieth of a second with little
on the heap but its tiles (it was a second and a quarter, splitting every row with a regex and searching the
tiles for each cell's). **A cell that is no tile is refused**, the map with it (`Tile.isId`; once it was read
as grass, and a map made against a tile the build hasn't loaded with grass where its walls were on one end
and not the other), and so is a packed layer that isn't exactly the map's cells. A tile's id must fit a byte
to be packed: a 257th tile needs a wider cell in `WorldLoader.readPacked` and `layer_of` first. A zone's file
also says where its map lies in the world (`origin`: `WorldData.originX`, `originY`; nothing to the game),
since no map is the whole world (design/mmo.md, *The world*).

Where the generated maps come from, and the rules every map is held to, are in
scripts/CLAUDE.md (*Maps*).
