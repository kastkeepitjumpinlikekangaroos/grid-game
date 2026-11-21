# The MMO

One world everybody online shares, instead of matches of a few: the top bar's **MMO** button puts
the player straight into it, as the character they last picked, and they stay until they leave. It
was built on 2026-11-16 as a first version to try out (the capacity research before it is in
`plans/mmo-findings.md`), in which everyone heard everything said in the world, as in a match. Since
2026-11-21 **each player is told only what is near them** (*Told only what is near*), which is what
lets it hold a thousand and more rather than a match's worth (*How many it holds*). A match is told
as it always was: none of this is a match's.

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
  asked for; sent which match and the map, their own join, their inventory and their state
  (`JoinRequests.admit`); and, as the world's next tick ends, the sight cell the server has them in
  and everyone and everything in sight of it, while whoever is in sight of them is told who has
  arrived (*Told only what is near*). The hub is wider than anyone sees: two who arrive at once may
  not be told of each other at all.
- **Leaving** is leaving any match (the Esc menu's **Leave the world**, pressed twice, or losing the
  connection): whoever knew them is told (PLAYER_LEAVE), and the last to leave closes the world. Opening it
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
  match), traps, the kill feed and runs of kills, the scoreboard Tab holds up (headed MMO) — of
  what is in sight: the feed is the kills seen (and our own, wherever), the board whoever is in
  sight, with the kills and deaths the server says each has (*Told only what is near*).

## Told only what is near

A match tells every player everything that happens in it: what that costs grows with the square of
its players, and a world of hundreds was past what one server sends (*How many it holds*). The
world tells each player what happens **in sight of them** and nothing of the rest
(`GameInstance.tellOnlyWhoIsNear`, which `MatchLauncher.openWorld` sets; server/game `Nearby`).

- **Sight is cells** (`common/model/Sight`). The world is cut into sight cells, nine units a side,
  along the screen's axes, not the map's: the view is isometric, so what a window shows is a
  rectangle in `x - y` and `x + y` and a diamond on the map, and cells square to the map would have
  to cover that diamond's corners, half again as much ground as anyone sees and every packet about
  it. A player is told of the cells within six (`Sight.Reach`) of the one the server has them in,
  which holds until they are two units past its edge (`Sight.settle`: walking up and down an edge
  isn't a strip of the world sent at every turn). So two players within 52 units of each other along
  both axes (`Sight.Certain`) are always told of each other, and none more than 64 apart ever: a
  1440p window's widest view is 40 by 45 from its middle.
- **A bigger window is drawn closer in.** In the world a window shows no further than
  `Sight.Certain` less a figure's width from its middle (`Sight.zoomToFit`, in `GLGameRenderer`):
  one wider or taller than that is zoomed in until it fits, or its edges would show ground where
  someone stands and nobody is drawn. A 1080p or 1440p window is as it is in a match; 2560x1600 is
  109%, an ultrawide 3440x1440 117%, a 4K one at 100% scaling 147%.
- **Everything said waits for the tick's end, and is handed out in one place.** A broadcast is
  kept with where it happened (`Nearby.tell`: an update where its player is, a shot's packets where
  the shot is, an item, trap or fence where it lies, a kill where the victim fell, chat where its
  speaker stands), and as the projectile tick ends `Nearby.pass` gives each to whoever is in sight
  of it, by UDP into their datagram of the tick and by TCP a frame each, in the order said. What
  has no place (a match's clock) still goes to everyone. Doing it in one place and one order is
  what keeps a player's picture whole: what comes into their sight is read off the world and sent
  before anything said since is, so nothing is told of a thing they were never shown, and nothing
  shown is missed going. (A TCP packet no longer overtakes the tick's datagram here; a kill still
  says where the victim fell.)
- **Nothing is kept of what any player knows.** Who is told what is worked out from where each
  stands, by a rule the client keeps to as well (below): there is no list a player of who they have
  been shown. What the pass does each tick:
  1. finds everyone's sight cell, and the cell it has each connected player in;
  2. tells a player whose cell changed which it is now (GAME_EVENT `SIGHT`, by TCP), then what
     that brought into sight: who stands there (who they are and how: a join and their state) and
     the items, traps and fences lying there (by TCP);
  3. makes a player who stepped into another cell known to whoever is in sight of them now and
     wasn't (the same join and state), and tells whoever no longer is that they are out of sight
     (GAME_EVENT `OUT_OF_SIGHT`);
  4. says everyone again to whoever is in sight, every 2.5s (`Sight.SayAgainMs`): how they are, and
     every other time who they are;
  5. hands out what was said since the last tick.
- **Who someone is, how they are and that they have gone go by datagram, and may be lost**: that is
  what 4 is for, and it is also all that tells of someone standing still, or dead (whose client
  says nothing). Only an arrival's first sight of the world comes by TCP, whole. By TCP a respawn
  into a crowd was two frames and two signatures a bystander.
- **A kill and a respawn go by TCP to whom they concern** — the victim and the killer, the one
  brought back, wherever they are — **and with the datagram to everyone else who saw**. A match
  tells everyone both by TCP (design/networking.md, *Position authority*); here a death in a crowd
  was a frame to each of hundreds, most of what the world sent that way. A bystander who loses the
  datagram hears the dead said again, dead, within 2.5s. A trap's owner is told of it wherever
  they are (their client counts their traps), and whoever picked an item up that they did.
- **Word of a player goes where the player is as the tick ends**, not where each update says they
  were: their steps, their state and their leaving all go to whoever is in sight of the cell the
  pass has just found them in (a leaver's, the last it found them in), who are exactly who it has
  made them known to. Sent by its own place, a step into someone's sight and out again within one
  tick left them standing on that screen with nobody to say they had gone.
- **A join there carries the player's kills and deaths** (`PlayerJoinPacket.inWorld`, where its
  timestamp goes): nobody hears every kill, so no client could count them as a match's do.

### The client's side

`client/game/InSight`. The server's first `SIGHT` is what makes a world told by range of it
(`toldByRange`); until then, and in every match, nothing below happens.

- **`players` is who is in sight**, so everything that draws or counts players is unchanged.
  Someone who goes out of sight is kept apart (512 at most, the longest unheard-of going first), so
  the kill feed still names them and they are themselves when they come back.
- **Out of sight** is: our own cell moved and no longer reaches where we last heard they were
  (worked out here, by the server's rule: it says nothing); the server said they stepped out
  (`OUT_OF_SIGHT`, unless we have newer word of them); or nothing was heard of them for 6s
  (`Sight.SilentMs`: two sayings lost, and a second).
- **Back in sight** is the first newer word of them: a join (which there says who someone is, again
  and again, and changes nothing else about a player we have), an update, or a step.
- **What lies out of sight is forgotten as our cell moves**: items, traps (never our own) and the
  fences put up there, each put back to what stood before (`WorldState.handleTileUpdate` notes it).
  Nothing more would be said of any of it, its going included; walked back to, it is sent again.
- **A leaver is gone and forgotten**, and nothing older than their leaving is taken after it
  (in a match they are kept for the scoreboard).

### A step is eleven bytes

Told by range, two thousand players still cost 1.8 Gbit/s and more datagrams than one thread
sends, nearly all of it steps and the per-tick position of every shot. So in the world:

- **A plain step is told as a step** (`PLAYER_STEP`, `PlayerStepPacket`; `Nearby.stepOrState`):
  eleven bytes in the tick's datagram for an update's 64 — its number, the player's alias and where
  they are. The alias is the short number the world has for a player while they are in it
  (`Nearby.aliasOf`), which every whole update about them carries (PLAYER_UPDATE [33-36]). An
  update goes as a step only if nothing about the player but their place differs from their last
  whole update told, and nothing is on them at all: an effect's flag is a lease each whole update
  renews (a shield, a gem, a phase), or comes with how long it has left. Every eighth in a row goes
  whole all the same, so whoever lost the datagram with their state has it within a few steps. A
  client drops a step it can't place (an alias it hasn't been told the owner of), and a step about
  someone it has met and lost sight of brings them back.
- **A shot flying straight is told every third tick** (`ProjectileEffects.MoveToldEvery`), not
  every one. Every client flies a projectile on from its last word at its own speed
  (client/game/CLAUDE.md, *Flown between the server's ticks*), no more than four ticks past it, so
  the ticks between said nothing it didn't know: drawn frame for frame as when told every tick
  (`ProjectileFlightTest`). A turn (a bounce, a boomerang's way back) is told the tick it comes,
  and its end always. The price: with one of those lost, six ticks pass without word, and the shot
  waits out two of them before going on (60ms, on a network that loses datagrams).
- **With too much waiting on the socket, datagrams are dropped** (`Outbox`, 32MB:
  `gridgame.packets.dropped` `udp_backlog`), in a match as in the world. Kept, a server saying more
  than its UDP thread sends grew its backlog until it had no memory left, every update seconds old
  by then; dropped, it is a lossy network, and what is lost is said again within moments.

## How many it holds

`bazel run //src/test/scala/com/gridgame/server:world_bench -- --players=1000,2000 --spread=world`
plays the Realm with that many in it: a real `GameInstance` on its own clocks, every player walking
(a third standing still) and firing their primary twice a second through the match's own handler
and validator, everything sent through the real `Outbox` down a UDP socket on loopback and a channel
a player (src/test/CLAUDE.md). It is a harder world than players make — they are spread over the
regions' spawn points, every one fighting all the time and dead within seconds — and it leaves out
their packets' way in (the signatures, the UDP socket: not measured, reckoned at a fifth of a core
for two thousand).
On the M4, JDK 17, 2026-11-21, the server's own threads:

| Players | Told | In sight of each | Cores | of them the UDP thread | Out, in all | Each |
|---|---|---|---|---|---|---|
| 100 | everything | 100 | 0.25 | 0.19 | 236 Mbit/s | 2.4 Mbit/s |
| 200 | everything | 200 | 0.50 | 0.41 | 889 Mbit/s | 4.4 Mbit/s |
| 400 | everything | 400 | the UDP thread full, three datagrams in ten dropped | | | |
| 100 | by range | 3 | 0.11 | 0.04 | 4 Mbit/s | 38 kbit/s |
| 400 | by range | 11 | 0.24 | 0.13 | 38 Mbit/s | 95 kbit/s |
| 1,000 | by range | 27 | 0.33 | 0.21 | 190 Mbit/s | 190 kbit/s |
| 2,000 | by range | 73 | 0.68 | 0.46 | 826 Mbit/s | 413 kbit/s |
| 3,000 | by range | 139 | 1.33 | 0.93, 4% dropped | 1.9 Gbit/s | 623 kbit/s |

- **What it costs is its crowds, not its players.** "In sight of each" is how many players a
  packet goes to; with twice the players on the same spawn points, twice as many are in sight of
  each. Everyone in the hub at once, 400 are 156 in sight of each (0.31 cores, 730 kbit/s each) and
  800 are 473 (0.76 cores, 1.7 Mbit/s each, the first datagrams dropped). With nobody firing, 4,000
  spread over the world are 108 in sight of each and 0.97 cores, 208 kbit/s each.
- **One thread sends a process's datagrams**, and it is what fills first: about 250,000 a second
  here. At 3,000 in this bench it is full and the excess is dropped (the server stays up and its
  ticks on time: 10ms each, of 30). The tick's own thread is a third of a core at 3,000.
- **The world seats 1,000** (`Constants.MMO_MAX_PLAYERS`; `GRIDGAME_WORLD_PLAYERS` says otherwise
  for a server that holds more or fewer): half of what was measured held, for a cloud's slower
  cores and for the way in.
- **What the same bench said along the way**, each at 2,000: told by range alone, 2.0 cores and
  1.84 Gbit/s; placing the dead no longer measuring every spawn point against everyone in the
  world, and the grids' keys no longer colliding (a `Long` of `x` and `y` in its halves hashes to
  `x ^ y`, the same for a whole diagonal of a big map), 1.35 cores; a shot told every third tick,
  1.06 cores and 1.27 Gbit/s; a step in eleven bytes, 0.86 cores and 838 Mbit/s; a kill and a
  respawn by datagram to bystanders, 0.68 cores (TCP's threads from 0.17 of a core to 0.02).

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

- **More than one thread sending datagrams** (several sockets on the one port, `SO_REUSEPORT`, a
  thread each: Linux shares what arrives among them), which is what a full world runs out of
  first; and **less to send**: a shot's position in a dozen bytes as a step's is, and players far
  across the screen told at half the rate.
- **The world on more than one server.** One process plays it, on the central server
  (`plans/mmo-findings.md`, *Past one server*, has the ways to go and what each costs: regions as
  servers of their own, with what happens at their borders; the telling handed to servers of its
  own beside one world; or copies of the world).
- **A crowd past what one screen should be told**: nothing yet caps how many are in sight, so a
  thousand in the hub is a thousand told of each other.
- **A world bigger than 1,000 cells a side**: a `Position` is held to `Constants.GRID_SIZE`
  (1,000), and a step carries two bytes of each (65,535).
- **Fences never come down**: in a world that doesn't end they gather for as long as anyone is in
  it.
- **A map of the world** to find one's way by, and **bots** (monsters) in it: neither is there.
  The bots' paths search arrays the size of the world, which is nearly a million cells here.
- **Nothing is kept** between visits: health, items and kills start afresh each time.

## Tests

`MmoWorldTest` (server: through `GameServer` as clients drive it, each told only what is near them),
`GameClientMmoTest` and `GameClientResetTest` (the client's side), `WorldMapsTest` (the world against
the maps' rules, its regions and hub), `WorldLoaderTest` (regions read, and which one a cell is in),
`MapEditorTest` (the editor keeps them), and `RealNetworkTest` (two players in it over real sockets,
on its own clocks: in each other's sight and told who the other is, one put down a region away and
neither told of the other, back and in sight again, the last to leave closing it).

Told by range: `SightTest` (common: the cells, what a cell reaches, the hold, two players within
`Sight.Certain` always told of each other whatever way each walked, the zoom a window is fitted
with), `NearbyTest` (server: who hears a step, a shot, a blow, a kill, a respawn, a trap's end; what
an arrival is sent and who is told of them; what walking brings into sight and takes out of it;
everyone said again; a step told as a step and anything else whole; a shot told every third tick and
a bounce at once; and, over thousands of random steps, jumps, arrivals and leavers, every player's
client — a model of it, reading TCP before the tick's datagram and after — knowing exactly who and
what is in its sight after every tick), `GameClientSightTest` (the client: the server's cell, a join
saying who, out of sight by the server's word, our own cell and silence, back as themselves, steps,
leavers, what lies out of sight forgotten and a fence put back), `PacketBatchTest` and
`PacketRoundTripTest` (a step's eleven bytes among whole packets), `ProjectileFlightTest` (a shot
told every third tick drawn where it was told every one), `TickDatagramsTest` (datagrams dropped
past the socket's backlog). Each of these rules was broken by hand to see its test fail.
