# The MMO

One world everybody online shares, instead of matches of a few: the top bar's **MMO** button puts
the player straight into it, as the character they last picked, and they stay until they leave. It
was built on 2026-11-16 as a first version to try out (the capacity research before it is in
`plans/mmo-findings.md`): everyone in the world still hears everything said in it, as in a match,
so it holds what one match holds (`Constants.MMO_MAX_PLAYERS`, 64). Sending players only what is
near them is the next thing to build (*Not built yet*, below).

## The world: The Realm

`worlds/the_realm.json`, 960 cells square (sixteen times a large map), made by
`scripts/generate_realm.py` (scripts/CLAUDE.md, *The MMO's world*). Nine regions on a three by
three grid, each the ground of a theme of characters, joined by wilderness and roads, the sea all
round:

| | west | middle | east |
|---|---|---|---|
| **north** | The Tundra (`snow`) | The Wildwood (`sky`) | The Archipelago (`sea`) |
| **middle** | The Necropolis (`night`) | **The Citadel** (the hub, `sky`) | The Colony (`space`) |
| **south** | The Cinderlands (`volcano`) | The Dunes (`desert`) | The Acropolis (`sky`) |

- **Six are the large maps' own arenas**, made by the same generators, each with a rim of its own
  border round it (the forest, the sea, the pines, the moat of lava, the cemetery's wall, the
  mesas); **the Colony** is the hand-drawn space map's deck in a pit of open space. Each is as big as
  its map is, and plays as it does.
- **Two are new.** The Citadel is a walled town, a moat round it and a gate on each side: a plaza
  with a fountain, avenues out to the gates and along the diagonals, city blocks of houses, halls,
  gardens and yards. Everyone arrives there. It is also the castle's ground, which the medieval
  characters had none of. The Acropolis is Greek myth's: a temple in a colonnade on a plateau ringed
  by cliffs, broken colonnades round pools, cypress groves.
- **A region is entered by its gates**: a way nine cells wide through its rim facing each of its
  neighbours on the grid (seven planks over the Archipelago's sea, a deck seven wide over the
  Colony's open space, a drawbridge over the Citadel's moat). A road seven wide winds from each gate
  to the facing gate of the next region: a ring of roads round the Citadel and four out from it.
- **The wilderness takes the look of the region nearest it**: snowfields and pines by the Tundra,
  meadows and woods by the Wildwood, beaches and palms by the Archipelago, dead grass and dead trees
  by the Necropolis (its roads lit by lanterns), farmland by the Citadel, rocky badlands by the Colony,
  ash and burnt trees by the Cinderlands, sand and mesas by the Dunes, flowers and cypresses by the
  Acropolis. The borders between them wander. Woods come in clumps with open country between, there
  are ponds (frozen by the Tundra, lava by the Cinderlands), and loose props.
- **It is held to the lobby maps' rules** (`WorldMapsTest`): spawn points on open ground, all open
  ground one region, and room to walk and to fight everywhere (`MapRoom`: no gap under three cells,
  nothing of any size behind a way under five).
- **The regions are written into the map** as discs (`regions`: a name, a background, the middle,
  the radius, and the hub), read into `WorldData.regions` (`common/model/Region`). The wilderness is
  in none: it is the world's own background (`sky`). It is no map a lobby can pick, so it isn't in
  `WorldRegistry`'s list; its file is `WorldRegistry.MmoWorld`.

## Going in, and leaving

- **The button.** `Chrome`'s top bar has it on every page after login, gold, with a globe, after
  the tabs. It isn't a tab: pressing it runs the page's own leave (out of a lobby, out of the ranked
  queue) and asks to go in (`Screens.enterMmo`, `GameClient.joinMmo`: LOBBY_ACTION `MMO_JOIN`,
  carrying the selected character). The match window opens as the server says it is starting. If the
  server refuses, the lobby browser comes up saying why (`Theme.worldFailureMessage`: the world full,
  the server with no room to open it, too soon after the last time, already in a lobby).
- **The server** (`LobbyHandler.handleWorldJoin`) keeps the world as one lobby, `Lobby.Mmo` its match
  type, in play from the moment its first player asks until its last has left. The first to ask
  opens it (`MatchLauncher.openWorld`: the world's match made, `persistent`, and started with nobody
  in it, always on the central server, never a match server, since players come and go while it
  runs). Everyone after is seated in it while it runs (`Lobby.addToWorld`, the only lobby that takes
  anyone once its match has started). Each is sent JOINED, then GAME_STARTING (which takes the
  client into its match's window and starts it afresh), and is put in it by `MatchLauncher.arrive`.
- **Arriving** (`GameInstance.arrive`, in `server/game/Arrivals.scala`): put at the hub, on a spawn
  point of the Citadel with nobody alive within twelve cells of it if there is one, as the character
  asked for; sent the world as it stands, as a player coming back to a match is (`JoinRequests.admit`:
  which match, the map, their own join, everyone else, items, traps, tiles); and everyone else told
  where they are (their PLAYER_JOIN).
- **Leaving** is leaving any match (the Esc menu's **Leave the world**, pressed twice, or losing the
  connection): the rest are told (PLAYER_LEAVE), and the last to leave closes the world. Opening it
  again starts it afresh: its items, traps and scores went with it.
- **Opening, arriving and the last leaving are one at a time** (`LobbyHandler.worldLock`): two
  arriving at once each opened a world of their own, and one arriving as the last left could be
  seated in a world being closed. An arrival is a second from the same player's last.
- It is listed nowhere (the lobby browser leaves it out) and a lobby JOIN can't reach it.

## A world that doesn't end

`GameInstance.persistent`:

- **No opening** (no ceasefire, no wall) and **no end**: no deadline is booked, the time left is 0,
  it is never time up, and no TIME_SYNC is sent. The HUD has no clock.
- **R is ready from the first moment**, as in practice (`firstResetFrom`, and the client's
  `startResetCooldown`): the world began long before most of its players arrive.
- **A death brings a player back near where it happened** (`worldSpawn`): at a spawn point of the
  region they fell in, or, in the wilderness, of the region whose edge is nearest; one with nobody
  alive within twelve cells of it if there is one, else the one furthest from anyone. Every region
  has spawn points (the large maps' own, 56 each, the Colony's 49).
- Everything else is a free-for-all match's: combat, items (forty on the ground at most, as in any
  match), traps, the kill feed and runs of kills, the scoreboard Tab holds up (headed MMO).

## How it looks

- **The light, the weather and what shows past the world's edge follow the region the player stands
  in** (`GLGameRenderer`: `world.regionAt` each frame, `setGrade`). A region crossed into eases the
  grade over (bloom, vignette, the lights' gain and the ambient light, two thirds of the way in half
  a second, `easeGrade`): walking into the Necropolis is dusk falling, not a switch thrown; snow
  falls in the Tundra and embers rise in the Cinderlands. A new world's grade is set at once, so
  every map a lobby plays (which has no regions) is drawn exactly as before.
- **The HUD names the region** where a match's clock goes (`hud/RegionPainter`): a pill with a pin in
  the region's colours, "THE WILDS" between them. Walking into a region announces it, its name
  lettered big where a kill is announced, in its theme's colours (the hub gold, the volcano ember,
  the night violet, the sea and space sky, the snow dusk, the green leaf). A region left and come
  back to within twenty seconds isn't announced again, nor anything before the server has placed us.
- The render bench draws it: `--map=the_realm.json --at=x,y --mmo` (client/CLAUDE.md).

## Not built yet

- **Updates by range.** Everyone hears everything in the world, as in a match: a step anywhere is
  a datagram to everyone. The research (`plans/mmo-findings.md`) puts the next limit at one
  simulation thread and the all-hear-all fan-out; nearby-only updates decided where the tick's
  packets are kept (`UdpBatches`) are the next step, then the compact entry a visible player.
- **More than one world, or copies of a region** under heavy load (the sticky copies the plan
  describes), and the world on match servers.
- **A map of the world** to find one's way by, and **bots** (monsters) in it: neither is there.
  The bots' paths search arrays the size of the world, which is nearly a million cells here.
- **Nothing is kept** between visits: health, items and kills start afresh each time.

## Tests

`MmoWorldTest` (server: through `GameServer` as clients drive it), `GameClientMmoTest` and
`GameClientResetTest` (the client's side), `WorldMapsTest` (the world against the maps' rules, its
regions and hub), `WorldLoaderTest` (regions read, and which one a cell is in), `MapEditorTest` (the
editor keeps them), and `RealNetworkTest` (two players meeting in it over real sockets, on its own
clocks, the last to leave closing it).
