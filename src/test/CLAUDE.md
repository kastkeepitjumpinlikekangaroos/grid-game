# Testing

```bash
bazel test //src/test/...                                        # everything
bazel test //src/test/scala/com/gridgame/server:combat_test      # one target
```

Each test file is its own `scala_junit_test` target, so each runs in a JVM of its own: a new test
file is a line in the list in its directory's BUILD.bazel (its target name, its file, and any
`data` it reads). The suites mirror the source tree:

- `common/` — the model, the wire protocol (every packet round-trips in `PacketRoundTripTest`; a
  tick's datagram, `PacketBatch`, taken whole or refused and never thrown on in `PacketBatchTest`,
  a world's step in eleven bytes of one among whole packets; a
  server's identity is written as SSH writes a host key's in `ServerIdentityTest`),
  telemetry looking for the collector once at startup (`CollectorProbeTest`, and
  `TelemetryWithoutCollectorTest` / `TelemetryWithCollectorTest`, a JVM each since `init` takes
  effect once) and its exporters giving up for good on one that goes away (`ExportGiveUpGateTest`),
  the roster's data (`CharacterRosterTest`, every sprite sheet within its tile too), and the maps
  (`WorldMapsTest`: spawns on open ground, all open ground one region, and room to walk and to fight
  on every map: `MapRoom`, scripts/map_audit.py's two rules, held to rooms made for it with doors
  of one to five cells, a spawn pod, a row of lone rocks and a squeeze between two corners; and the
  MMO's world held to the same as its zones, `worlds/realm/` (no map is the whole of it since 2026-12-11:
  design/mmo.md, *The world*), with its seventeen regions, a zone each, wilderness between every two, and its
  hub; each zone lying where the registry's grid says in the world (its file's `origin`), and **every two
  side by side agreeing**: each cell of a zone's apron the own ground of the zone that lies there, cell for
  cell, by their origins, the deep sea where none does (and where two zones' margins of sea meet at an empty
  cell's corner, nobody walking in either), its own
  ground its block and the sea's margin on each side with no zone past it (`WorldRegistry.mmoNeighbour`),
  a gate each way between every two zones side by side, one region each, and held to their own rules besides: `ZoneBorders`, scripts/map_audit.py's
  `gate_problems` and `pair_problems`, every pad open ground against the edge of the zone's own ground,
  an arrival on open ground clear of the pads, nothing walked or shot off that ground but through a pad,
  every gate's pair leading back to it, and its apron (the forty cells of the next zone its map shows
  past each border: `WorldData.play`) walked on and flown over nowhere, and under the sky of the zone whose ground it is (`WorldData.skyOfGround`, which what stands on its mountains asks); each rule also broken by hand on a copy of the Citadel's zone, a hole through its
  border, water in it, a corner of it, a pad moved, a gate leading nowhere; and a zone's wilds turning
  into the next zone's toward its border: each gate naming the sky across, and the ground that is the
  next zone's alone a good part of the ground by the border, less of it further in, none past where
  the two meet; and its mobs' camps, design/mmo.md, *Mobs*: sixteen and more a zone (hundreds, each four times as wide as it was), as thick over its
  wilds as they always were (1.3 to 1.95 to ten thousand cells walked), each saying which of the zone's
  lands it stands in, in five lands with two or more in each, one kind of mob in all of a land's
  camps, five kinds a zone and every mob there is living in one land of one zone, few of the ones
  that lumber to a camp and more of the ones that run,
  none in its region, and `ZoneCamps`, scripts/map_audit.py's `camp_problems`: on the zone's own
  ground, mostly open, room for its mobs, none overlapping, 45 cells from every spawn point and gate's
  arrival, and one map_audit.py can't measure, knowing nothing of the mobs: no two camps so near that
  a fight at one, kept inside its leash, is in reach of the other's mobs (`ZoneCamps.reach`); each
  broken by hand on a copy of the Citadel's zone; and its wonders, design/mmo.md, *Wonders*: two a zone,
  each a name of its own, out in its wilds 60 cells past its town's rim and 150 from the other, with a
  landmark standing in it, no camp within a mob's reach of its edge, nobody with a quest and no spot for the
  chest in it; and `ZoneWonders`, scripts/map_audit.py's `wonder_problems`: every landmark of a kind the
  landmarks' index has, in a wonder, each cell it stands on footing and each it passes over open ground,
  and no footing with no landmark on it, each broken by hand on a copy of the Necropolis's zone; no
  lobby's map with a wonder, a landmark or a cell of footing; and its curios, design/mmo.md, *Curios*:
  fourteen to forty a zone of five kinds or more, each out of the town, clear of the wonders, the camps, the
  chest's spots, the people and the gates' arrivals, a walk from the next, open ground five cells all round
  what it stands on (or open water, and a shore in sight), every curio drawn standing somewhere, and a curio
  stood in a wonder found). **Its walks over every cell of a map are on flat arrays** (`Cells`, `Pieces`:
  `MapRoom`, the one region all open ground is, `ZoneBorders`' and `ZoneDoors`' floods, the footing no
  landmark stands on), with no pair of numbers made a cell: a zone four times as wide is nine million cells,
  and as rows of rows of boxed pairs the suite was 77 seconds alone on today's fourteen (0.64 million cells
  each) and would have been twenty minutes on those. It is 5 seconds now; on the Citadel laid 4 by 4 and
  joined (`scripts/tile_zone.py citadel 4 --joined`, 3,200 a side, all of it one walk) `MapRoom.problems` is
  half a second and 150 MB, and a zone's every rule together under two seconds (the one region 0.13, the
  gates' 0.18, the border's 0.3, the town's doors' and the wonders' doors' 0.3 each). **On the world as it
  is, fourteen zones 2,950 to 2,960 cells a side (2026-12-11), the suite is 66 to 75 seconds** (alone and in
  a whole run: a minute was what was reckoned), every zone's tiles held at once (35 MB each: half a gigabyte,
  in a test JVM whose heap is a quarter of the machine's memory), inside its `timeout = "long"` with no
  shards (a shard would load every zone again for a few of the cases). What it holds of the zones' size: a
  block 2,880 across (`Block`, with `Margin` and `Apron`, in one place), sixty spots for the chest a zone,
  two to twelve in each land its camps name and the ground for a chest a land in every zone
  (`Chest.GroundAChest`), a quest asking for no more of its mob than the zone holds (it asked for two thirds
  of them and more while a land held a dozen camps), 80 to 240 curios a zone and no more of a kind than its
  `many` to every 300,000 cells, and the blend's strips by `Gate.BlendCells` (220).
  **`MapRoom` says exactly what it said**: held to the old one fault for fault (and its roomy ground cell for
  cell) on every map in `worlds/` and the world's whole map as it was, 3,000 maps made at random to have
  faults, and 42 zones broken at random, with the floods and the doors' rules beside it, before the old went
  (plans/mmo-bigger-world-1-maps.md). `MobRosterTest` is the mobs as data
  (the eighty ids after the roster's, those past 127 among them, each served by id and nobody's
  pick, a mob told from a player and from a lobby's bot by its id, the two kinds' bands and the ones
  that shoot, each blow a type no character throws and shared only within a kind, every sheet inside
  its tile and its frame). `ProjectileDefRegistryTest`
  must be the first thing in its JVM to look a projectile up, which is why it is a target, and a
  single test, of its own. `WorldLoaderTest` (common/world) reads maps made for it, a layer type
  at a time (fill, rect, border, circle, line, points, grid, and their order; and a zone's `packed`, every
  cell a byte, an id past 127 among them, a map of more rows than the reader's buffer, and one that is not
  exactly the map's cells, not base64, not deflated or cut short refused), **a cell that is no tile
  refused by either kind of layer, where it was once read as grass**, a world's regions
  and which one a point is in, a zone's gates and which pad a cell is on, the sky each gate names and
  the share of a point that is the zone's across it, a zone's apron (on the map, its own tiles, and
  nobody's to stand on or shoot over), where a zone says it lies in the world (`origin`), and every map in
  `worlds/` (the MMO's zones among them) one layer of all its cells, a grid but for the seventeen zones' own
  maps, which are packed, every cell a tile the game has. `SightTest` (common/model)
  is the sight cells a world told by range is cut into (design/mmo.md, *Told only what is near*):
  the cell a point is in, what a cell reaches, the hold, two players within `Sight.Certain` told of
  each other whatever way each walked, and the zoom a window is fitted with. `AbilityDescriptionTest` holds every number an ability's description
  gives a player (seconds, cells, how many, what a burn takes, bounces) to the rule it describes.
- `server/` — matches driven by hand through `ServerTestKit.scala`: `TestMatch` builds a
  `GameInstance` that is begun but never started (`GameInstance.begin`), so the test calls
  `tickProjectiles` / `tickPlayers` / `respawn` itself (**a tick by hand, `TestMatch.tick`, wakes everyone
  first**: the mobs of a camp asleep and the people of a town asleep are passed over by a match's ticks,
  `ClientRegistry.sleeps`, and woken by the mobs' clock's look, ten times a second on a server; a test that
  stands someone beside a camp and ticks without that clock would shoot at mobs that are not there to be
  hit. A match played on by its clocks, `SimMatch.advance`, wakes and rests them as a server does); every player gets an `EmbeddedChannel` for
  TCP and a UDP address on a channel attached with `Outbox.attachUdpChannel`, and
  `tcpSent` / `udpSent` decode what each was sent. What goes by UDP waits for the tick's end, one
  datagram a player (design/networking.md, *One datagram a tick*): `udpSent` sends whatever is still
  waiting and reads it all, so a test of what players are told needn't tick for it, and
  `datagramsSent` reads only what went out, a datagram at a time (`TickDatagramsTest` holds when, and
  how it is packed). The server's Outbox is given one UDP channel, or as many as the JVM says
  (`-Dgridgame.test.udpSockets=4`: `tick_datagrams_test_4_sockets` and `nearby_test_4_sockets` run
  those suites again so, each player's datagrams leaving by one of them, as a server with several UDP
  threads sends them). A `TestMatch` is a match already under way, so
  a Teams one has no opening divider over it unless the test asks (`opening = true`).
  `LobbyFlowTest` and `SessionTest` go in through `GameServer.handleIncomingPacket` and the real
  TCP handler (signed packets) instead, and so does `MmoWorldTest`, the MMO's world (design/mmo.md):
  through `GameServer`, which keeps the world's lobby, and the zone server it plays the world on
  (`GameServer.startOwnZoneServer`, the one a server with no control port starts inside itself, once a
  JVM: the same control link and director as a cluster's), each client sent its ticket and logging in
  there with it on a `PeerChannel` of its own, its datagrams on a channel the test attached to the zone
  server's Outbox. The world opened by the first to ask and put at its hub, everyone after arriving in
  the same one and told of each other once in each other's sight, each told only what is near them
  (through the zone server's own relay of a step, by a datagram to the client's address), no opening,
  end or clock and R ready, a death brought back in its region (or the nearest, from the wilderness),
  listed nowhere and not joined as a lobby, no arrival from a lobby or past its seats, the last to
  leave (or lose the connection to `GameServer`) closing it, a session on the zone server renewed
  past its token's hour, and one walked through the Citadel's north gate into the Wildwood (on the same
  zone server, which hosts every zone) and back, her connection and session to each zone her own, the old
  one closed; its matches begun, not started (the zone server's `launcher.startMatch = _.begin()`). The
  shared server (`ServerTestKit`) closes an empty zone at once (`zoneLingerMs = 0`), so a test's world
  starts afresh; `TestMatch.arrive` puts a player into a world through a gate, carrying what they had. `TestSession` is a logged-in client on that real handler
  (a session token, the address it logged in from, signed and numbered packets, and what it was
  sent), and `TestMatch.seat` puts a few of them in a match through an in-game lobby.
- A world told by range (design/mmo.md, *Told only what is near*): `NearbyTest` is a `TestMatch`
  made `byRange`, on a clock of the test's own, with what `GameServer` does with a step it took
  (the rest are told). Everything such a world says, by either transport, waits for the tick's
  end, which `TestMatch.sent`, `udpSent` and `clearSent` run first. Who hears a step, a shot, a
  blow, a kill (the two it concerns by TCP, bystanders by datagram), a respawn, a trap's end; an
  arrival's first sight and who is told of them; a strip walked into sight and someone stepping out
  of it; everyone said again; a step told as a step, anything else whole, one whole in every eight;
  sixty steps in one datagram; a shot told every third tick and a bounce the tick it turns; and
  `afterEveryTickEveryoneKnowsExactlyWhoAndWhatIsInTheirSight`: random steps, jumps across the
  world, arrivals, leavers, items, traps and fences between ticks, and after every tick each
  player's client — a model of `InSight`'s rules, one reading TCP before the tick's datagram and
  one after — holding exactly the players (and where), items, traps and fences in its sight. It is
  what found a step into someone's sight and out again within a tick leaving a ghost, a leaver who
  stepped as they left, a trap whose owner jumped away, and an introduction skipped for a watcher
  whose own cell had moved; a failure prints the seed and the last moves. Its world has a gate (a
  zone's, design/mmo.md, *Crossing*): players stepping onto its pad are out of the world, the cut
  (CROSSING GOING) said to them alone and once, and gone from everyone's model as leavers are (now and
  then one is put down beside the pad and steps onto it: the players' own drifts, which their random
  ids pick, took as few as three through it in a run, and its floor of six failed a run in four); a
  third of the arrivals come through it, carrying what they had; and half the leavers are moved out
  with the zone instead, its server draining (`moveOut`: the cut, once, by no gate). To extend it, give the
  run another thing to do and the model what a client makes of it. Its listeners' halves (game/
  `Listeners`: the pass's handing out, one half for each UDP socket) are played inside the tick on
  the EmbeddedChannels a `TestMatch` gives the Outbox, which run everything on their caller: one half
  in `nearby_test`, four in `nearby_test_4_sockets`; and `nearby_test_3_halves` runs it all again
  with three halves each on a thread of its own (`-Dgridgame.test.halvesOnThreads=true`: the match's
  UDP sockets are `ServerTestKit.ThreadedUdp`, LocalChannels on event loops of their own whose far
  ends keep what they are sent, the TCP channels `PeerChannel`s, and the match waits for its halves,
  and for what they wrote to arrive, before anything is read or after a tick). `NearbyThreadsTest`
  is what only those threads make possible, each case failing with its rule broken by hand: the same
  world played twice from one seed, with an Outbox of its own so its packets are numbered alike, its
  halves played in the tick and on threads held back for stretches while the world ticks on (a seed
  with them on the sockets' loops, a seed beside them: `Nearby.HandOut`, `handOutExecutor`; players
  arriving, leaving and back as someone new, the server telling a player things itself meanwhile),
  and every player sent the same bytes by TCP, by datagram and by the server itself (a tape played
  out of order, before the one before it, or written again before every half had played it, shows as
  a difference); a half held past `Listeners.MaxBehind` dropping those ticks' datagrams, counted, and
  nothing else (TCP whole, every datagram after it caught up as before: it kept its listeners' cells);
  a world closed with ticks waiting on its halves sending none of them; nothing written by the
  tick's thread; and a world handing out nowhere (the bench's `--hand-out=none`, which no server can be
  told) sending nothing of its pass, its one tape let go of and written again every tick. Its world ticks far faster than every 30ms, so it lifts the mark where halves need
  to run free (`Nearby.maxBehind`) and waits for those it doesn't hold where they mustn't fall behind.
- The MMO's mobs (design/mmo.md, *Mobs*): `MobsTest` is a `SimMatch` made `persistent` (a world that
  doesn't end: `TestMatch`'s parameter, which is what gives a map's camps their mobs) on a map of the
  test's own with one camp, the mobs' clock run by the clockwork with the match's others (`clocked`:
  "mobs"; its dead are the camp's to bring back, not the clockwork's). Players stand where the test
  puts them. A blow is read off the projectile tick alone (`blowsOn`): someone made tough enough to
  take a hundred of them mends hundreds of health at every player tick. Its cases are listed in
  design/mmo.md, *Tests*. `GameClientMobsTest` (client/) is the other end.
- The MMO's quests (design/mmo.md, *Quests*, whose *Tests* lists the cases): `QuestTest` (common/model)
  is the quests as data and a quest log's rules; `QuestsTest` (server/) a `SimMatch` made
  `persistent` on a map of the test's own with one camp and one quest giver (`WorldData.npcs`),
  players standing where the test puts them, a request sent as a client's bytes
  (`PacketSerializer.deserialize` of a `QuestPacket`) and the answers read off `tcpSent`, a mob
  killed by a shot of the player's launched beside it (`kill`: put at one health first, and the
  shooter put back after); a log is carried out through a gate by a real step onto its pad, with a
  `ZoneRules` of the test's that keeps what the zone's server would be told. `WorldMapsTest`'s
  `ZoneNpcs` holds each zone's five quest givers to where the generator stands them (two in its town,
  three out in its wilds, each in the land of the mob they ask for, out of every camp's reach and with four
  camps of that land within 400 cells: an errand of minutes however wide the land), and its
  traveller, the town's third. On the client,
  `GameClientQuestsTest` (client/) drives the real `GLKeyboardHandler` and `GLMouseHandler` with a
  `QuestPanel` on the client's own log, as `GameClientMenuTest` does the menu; `QuestPanelTest` and
  `TextLinesTest` (client/render) are the cards and their words with no window. End to end:
  `RealNetworkTest.aPlayerTakesAQuestKillsForItAndHandsItIn` (its kills made by putting her down a
  dozen cells from a rat with nothing between them, again for each shot, and made tough,
  `E2EServer.tough`: an arrow flies twenty-two cells, a rat left alone mends a twentieth of its
  health every half second, and three arrows kill one that was whole, so the count after "a kill"
  is one or more), and `ZoneServerTest`'s crossing and drain carry a quest log (`E2EServer.setQuest`,
  `quests`).
- The MMO's escorts (design/mmo.md, *Escorts*, whose *Tests* lists the cases): `EscortTest` and
  `QuestTest` (common/model) are a traveller's id, health and way home (round a grid's empty cell, never
  into it), the travellers as data (one waiting in every zone and one taken to every zone, each wearing a look
  of their home town's people; none in a zone whose ring isn't whole, `Escort.ringless`, empty since the
  Metropolis closed the east column's) and an
  escort's log rules; `EscortsTest` (server/) a `SimMatch` made `persistent` on a map of the test's own with a camp
  of rats, the travellers Nessa and Brand and the Citadel's first giver where it puts them, and a town of
  its own named as Nessa's home is (too small for any townsfolk to settle in), players standing where the
  test puts them; a traveller is struck down by a rat's nip launched from beside them at one health
  (`nipped`), and a fight with the rats is played a step of the clock at a time, since her shots strike
  within a tick or two and are gone; who the central server says has a traveller is a `ZoneRules` of the
  test's, which notes what the zone tells it. `GameClientEscortsTest` (client/) is the other end, through
  the real keyboard handler, the server's words made by hand; `ZoneDirectorTest` the central server's
  keeping of who has whom across the world; and `RealNetworkTest.aPlayerTakesATravellerHomeThroughAGate`
  all of it over real sockets, a second player refused her while she is out and taking her once she is
  home.
- The MMO's gold and its chest (design/mmo.md, *Gold*, *The chest*, whose *Tests* lists the cases):
  `GoldTest` (common/model) is what each mob drops and each quest pays, worked out from how hard each
  is, a purse, and the ground's and the chest's numbers; `GoldTest` (server/) a `SimMatch` made `persistent` on a map
  of the test's own with one camp, one quest giver and three spots for a chest (`WorldData.chestSpots`),
  each further from the others than a camp wakes from, so whoever stands at one is near none of the
  rest. **Gold is picked up by the projectile tick, on the test's clock**: a pile can't be taken
  until it has lain `Gold.SettleMs`, and `m.tick()` moves no clock, so nothing is picked up by
  accident while a test kills and places people; a case moves the clock and ticks once
  (`tickAfter`: the clock alone, not the clockwork, so no mob stirs), which is also how it stands
  on the millisecond gold settles and the one it is gone. `give` puts gold in a purse the way any
  gets there (laid under the player, taken once settled), `layGold` lays a pile anywhere, `dies`
  kills a player with a shot of someone three cells off, who is then taken out of the match. An
  arrival is safe for two seconds and takes nothing until they are over (nothing can strike them:
  they are not in the tick's grid), so a case with `arrive` moves the clock past `Crossing.SafeMs`
  first. A world's first chest is put down as the `TestMatch` is made, before a test can seed anything,
  so a case reads where it stands (`instance.chest`) and never assumes; the ones after it are drawn
  from `chestRandom`, which the test seeds, and come `chestAwayMs` after an opening, which a case
  shortens. A request is sent as a client's bytes (a `GoldPacket.open` through
  `PacketSerializer.deserialize`) and the answers read off `tcpSent`; a guard is killed as a quest's
  mob is (`kill`: put at one health, shot from beside it, the shooter put back), which runs no mobs'
  clock, so nothing strikes back or comes back until a case plays time on (`advance`), and a case
  that waits for a guard to come back stands its player fifty cells off, where the guards' camp is
  awake and nobody is in their reach. One case is `byRange`, for who is told of the chest; the rest
  tell everyone, which is simpler to read. `WorldMapsTest`'s `ZoneChests` holds each zone's spots to
  where the generator hides them, and **`ZoneChestsTest` (server/) walks every real zone's five lands** on a
  clock of the test's own (its data is `//worlds:world_files`; twelve seconds): a land of chests for each of
  the zone's lands, a chest standing in each at one of its own spots with that land's guards, each opened by a
  player put beside it (its guards killed as `GoldTest` kills them, the request a client's bytes), gone from
  its land with the others where they stood, and the next at another of that land's spots once its time away
  (shortened) is up. On the client, `GameClientGoldTest` (client/) drives the real
  `GLKeyboardHandler` on a zone of the test's own, the server's words made by hand, and hears what
  is played through `AudioManager.heardBy`; `ItemSpritesTest` (client/render) holds the coin's and
  the chest's cells of the items' atlas. End to end:
  `RealNetworkTest.aPlayerPicksUpGoldOpensTheZonesChestDiesAndComesBackForIt` (a chest is wherever the world put
  it, which the test asks the server, `E2EServer.chest`: the first of the Citadel's five, one a land, and the
  one she is told of and shown by it is held to that one's number, whatever other land's she passed in sight
  of on the way; that it is gone once opened is `E2EServer.chestStands`; its guards, `chestGuards`, and a camp's rat
  are killed on the server, `E2EServer.kill`, six rats by arrows being a minute of the test's
  life, and she is made tough for standing among them: what is real is everything said and asked
  about gold over the sockets, and the picking up, which the server's own tick does as she is put
  down on what lies there, `goldLying`. Her guards die beside her, so some of their gold falls in
  her reach and is hers a moment later: the test waits until none lies within her reach and reads
  what she has, never assuming how much. She is killed with `E2EServer.kill` too, and waits out the
  real three seconds for her next life), and `ZoneServerTest`'s crossing and drain carry a purse
  (`E2EServer.earn`, `gold`).
- The MMO's shops (design/mmo.md, *Shops*, whose *Tests* lists the cases): `ShopTest` (common/model) is
  what a shop sells and for how much, held to what gold comes in from the mobs' and the quests' own
  numbers, and who keeps each town's shop; `ShopsTest` (server/) a `SimMatch` made `persistent` on a room
  of the test's own named as the Citadel's shop is (so it is an inside to the server: no items fall on its
  floor), Flint where it stands him and a quest giver across it, gold put in a purse as `GoldTest`'s `give`
  does (laid under the player, taken once settled), a request sent as a client's bytes
  (`PacketSerializer.deserialize` of a `GoldPacket.buy`) and the answers read off `tcpSent`; its two
  racing cases send from two threads of a pool held at a barrier, a hundred and fifty rounds each, and its
  fence case uses a fence item given straight into the inventory (`ItemManager.giveIfRoom`). On the client,
  `GameClientShopTest` (client/) drives the real `GLKeyboardHandler` with a `QuestPanel` on the client's own
  log, the server's words made by hand; `QuestPanelTest` (client/render) has the shop's card with no window.
  `WorldMapsTest` holds every shop's keeper behind its counter; end to end,
  `RealNetworkTest.aPlayerWalksIntoTheCitadelsShopAndBuysWithHerGold` walks a real client through the shop's
  door and buys over real sockets (`E2EServer.earn` for her gold, `putDown` before the counter).
- The MMO's taverns (design/mmo.md, *Taverns*, whose *Tests* lists the cases): `TavernTest` (common/model) is what
  a tavern pours and for how much, how drunk so many drinks make someone and for how long, the two bits an update
  says it in, who pours, and a client's easing of the look; `TavernsTest` (server/) a `SimMatch` made `persistent` on
  a room of the test's own named as the Citadel's tavern is, Old Garrick at its bar and Flint across it, gold put in
  a purse as `GoldTest`'s `give` does, an order sent as a client's bytes (`GoldPacket.drink` through
  `PacketSerializer.deserialize`) and the answers read off `tcpSent`, drink worn off by playing the match on
  (`advance`: the player tick does it). **Its two racing cases give the drinker no connection** (`join(...,
  connected = false)`, as a match's bots have none) and read what each round came to off the server's state and its
  journal: two threads writing one player's `EmbeddedChannel` at once, as connected they did, doubled what it held or
  hung it now and then (one run in ten, `IllegalReferenceCountException` or a write that never returned), an
  `EmbeddedChannel` running a write on whoever calls it where a real connection queues it on its own loop. On the
  client, `GameClientTavernTest` drives the real `GLKeyboardHandler` with a `QuestPanel` on the client's own log, the
  server's words made by hand; `QuestPanelTest` has the tavern's card; `DrunkLookTest` (client/render) is how it
  looks, with no window. End to end, `RealNetworkTest.twoWalkIntoTheCitadelsTavernAndOneDrinksAndIsSeenDrunk`: two
  real clients through the tavern's door, one drinking and seen by the other, and back out into the town drunk.
- The MMO's townsfolk (design/mmo.md, *Townsfolk*, whose *Tests* lists the cases): `TownsfolkTest`
  (common/model) is them as data; `TownsTest` (server/) a `SimMatch` made `persistent` on a map of the
  test's own with one region, its town, and no camps, players standing where the test puts them. A blow
  is a shot of the player's launched three cells from whoever it is at (`shoot`), on a line nobody else
  stands on, since a shot strikes the first it reaches and a town's people are struck by the wanted's;
  `m.tick()` flies it without running the mobs' clock, so nobody of the town stirs while a case strikes
  and places people, and `advance` plays the chase. Someone a case keeps alive through a chase is made
  tough (`tough`), and someone it wants left alone is put out of the town's reach, where its people go
  after nobody but the town stays awake (`AwayX`). A blow said to have landed can be told straight to
  `registry.struck`, which is where every blow in the match is told from.
- The MMO's hirelings (design/mmo.md, *Hirelings*, whose *Tests* lists the cases): `HirelingTest` (common/model)
  is their ids, health (a player's of their look), how often they strike, price and hour; `HiresTest` (server/) a `SimMatch` made `persistent` on a map of the
  test's own with a town round its hub (its people settled as a zone's are), a camp of rats out in its wilds and
  Captain Aldric, gold put in a purse as `GoldTest`'s `give` does, a request sent as a client's bytes
  (`GoldPacket.hire` through `PacketSerializer.deserialize`) and the answers read off `tcpSent`; a blow said to
  have landed told straight to `registry.struck`, a fight played a step of the clock at a time; a hire's end is
  tested by an arrival carrying a second of one (a clock jumped an hour would have the clockwork play every
  tick between). A party is hired one at a time from the same townsperson (`hired`, which returns whoever is new to
  `hirelingsOf`), each into the next free place; that none stands on another's cell is read off `hirelingsOf` after
  a few seconds of the clock (`cellsOf`). `GameClientHireTest` (client/) drives the real `GLKeyboardHandler` with a `QuestPanel` on the
  client's own log, the server's words made by hand (Space presses the button the keyboard is on, Enter and F the
  card's main one), and a frame of the cards as the quests' painter has them look (`frameAsDrawn`: `QuestPanel.frame`
  told `GameClient.inHireReach`); someone moved about is a PLAYER_UPDATE of theirs (`t.update`). How often a hireling
  strikes is read off their `HireState.struckAt` a step of the clock at a time, which a blow sets as it is thrown
  (their projectiles strike within a tick or two and are gone). `QuestPanelTest` has the hire's card with no window.
- The MMO's pets (design/mmo.md, *Pets*, whose *Tests* lists the cases): `PetTest` (common/model) is them as data;
  `PetsTest` (server/) a `SimMatch` made `persistent` on a room of the test's own named as the Citadel's shop is, Flint at
  its counter and Captain Aldric across it, big enough that a corner of it is out of sight of the counter (its range case
  is `byRange`), gold put in a purse as `GoldTest`'s `give` does, a request sent as a client's bytes (`GoldPacket.adopt`,
  `letGo` through `PacketSerializer.deserialize`) and the answers read off `tcpSent`, a death as `GoldTest`'s `dies` does
  it and a gate crossed by a real step onto its pad with a `ZoneRules` of the test's; its racing case gives the adopter no
  connection, as `TavernsTest`'s do. `GameClientPetTest` (client/) drives the real `GLKeyboardHandler` with a
  `QuestPanel` on the client's own log, the server's words made by hand; `QuestPanelTest` has the pet card with no window;
  `PetFollowTest` (client/render) walks pets after owners frame by frame at 60 a second on a clock of the test's own, on
  grass with walls where it wants them; `PetSpritesTest` holds the sheet to its index and every pose to its cell.
- The MMO's parties of players (design/mmo.md, *Parties*, whose *Tests* lists the cases): `PartyDirectorTest` (server/,
  in package `server.cluster`) the central server's keeper on a clock of the test's own, against a zones' director of
  the test's own (`PartyZones`: who is in the world as whom and where, and every word sent to each) and zone servers
  that note every party they are told (its constructor's `everyServer`); `PartiesTest` (server/) a `SimMatch` made
  `persistent` on a map of the test's own with a town round its hub and a camp of rats, the central server's table a
  `ZoneRules` of the test's (`Rules`: `band` puts players in one party, `disband` none, and it notes every request sent
  on), a request sent as a client's bytes and the answers read off `tcpSent`, hirelings hired from the town's middle as
  `HiresTest` hires them, a blow said to have landed told straight to `registry.struck`, a world's bot a player with a
  world bot's id (`WorldBot.id`) and no connection; `GameClientPartyTest` (client/) a `TestClient` in the world, the
  server's words made by hand (`PartyPacket`s), the real keyboard handler with a `PartyPanel` laid out as the painter
  lays it; `PartyPanelTest` (client/render) the card alone, with no window (an ask's Join and Not now, Put out on
  the others' rows only while we lead, Ask for the nearest four only while we may ask anyone, Leave party only in a
  party and putting the card away; laid out against the right clear of the tray, its controls inside it and apart; a
  press and a release, a click off it, the keys: five rules broken by hand, each caught). End to end, `RealNetworkTest.twoMakeAPartyAndAreOneSideUntilOneLeaves`: an ask and its answer over
  real sockets, through the zone server and the central server and back.
- The MMO's taverns' pits (design/mmo.md, *The tavern's pit*, whose *Tests* lists the cases): `ArenaTest`
  (common/model) is the kinds, the odds, who may bet on what, a book's every step and four hundred random books
  settled every way, paying out exactly what was put in, and who won; `ArenaDirectorTest` (server/, in package
  `server.cluster`) the central server's side on a clock of the test's own (`clocked`, its `tick(now)` run by the
  test; `bettingMs` and `resultMs` shortened), against a zones' director and match servers of the test's own
  (`ArenaZones`, `RemoteMatches`: what each was asked is kept for the test to read, a bout started, ended, lost or
  left by calling the director as the match director would), every request's path among them (a seat given up, the
  challenger's calling it off, a call-off or a begin only the challenger's and only while it gathers, a free-for-all
  begun on their word with three or by itself with six, an offer taken off giving back what nobody backed and
  nobody else's to take off, one asked out who couldn't be taken: "arena-stay"); `ArenasTest` (server/) the zone's
  side, a `SimMatch` made `persistent` on a room said to be the Citadel's tavern (`ZoneRules.zoneName`) with the
  central server a `ZoneRules` of the test's: a request held to a tavern, its asker alive and a kind there is, the rest
  sent on as asked; a stake or odds' gold within the book's bounds and on its ladder, out of the purse at once and
  refused without it; with nobody keeping the pit refused and every coin back; the pit told to the room and to an
  arrival with its time worked out anew; the book's word paying before it is said; a fighter out as through a door,
  carrying everything; the dead taken once back, but not once called off or past `Arena.StartingMs`. Seven rules of
  each broken by hand, each caught. `GameClientPitTest` (client/) a `TestClient` in a
  tavern, the server's words made by hand (`ArenaPacket`s, a CROSSING, a GAME_STARTING), the real keyboard and
  mouse handlers with a `PitPanel`; and `PitPanelTest` (client/render) the card alone, with no window, as
  `QuestPanelTest` has the quests' (what it offers at each phase, only the seats free, the challenger's own buttons
  and a free-for-all's Begin once three sit, a row an offer with something left to back or ours to take off, six
  shown and the rest counted, a stake on an offer no more than it covers, the choosers kept to what there is, Watch
  for anyone but a fighter; against the right and clear of the tray on every window, a full book on a 720-line one
  showing fewer offers and counting the rest, its controls inside it and apart;
  a press and a release, a click off it; the keys: seven rules broken by hand, each caught; laid out 30,000 times
  as each frame lays it out, allocating nothing). End to end,
  `TavernPitTest` (e2e/): a `GameServer` started alone, its zone
  server's bouts on its own match slots (`GameServer.OwnArenaSlots`), three real clients put in the Citadel's tavern
  (`E2EServer.putDown`), a duel challenged, offered on and backed, fought on the zone server and watched, ended by
  the test (`E2EServer.endMatch`, `matchOf`; the betting and the result shortened, `E2EServer.arenas`), paid out
  and everyone back in the tavern, every purse the same on the server and the client, in about twelve seconds.
- The MMO's own bots (design/mmo.md, *Bots*, whose *Tests* lists the cases): `WorldBotTest` (common/model)
  is their ids; `WorldBotsTest` (server/) a `SimMatch` made `persistent` on a zone of the test's own (open
  grass, a town with Captain Aldric and his rats' camp outside it, Sir Edric out in the wilds with his Ogres'
  camp, a gate on the east edge), its `WorldBots` the match's `botController`, run by the clockwork on the
  mobs' clock as a started zone runs them. A case stands the bots it wants (`addBot`: a character and
  whether it sets upon whoever it sees, standing where it is put until sent: `sendOn` a giver's quest,
  `sendAway`, `setUpon`), the zone keeping no numbers of its own (`populates = false`) but in the cases
  about the numbers, and reads what each is about (`doingOf`, `questOf`, `targetOf`, `fighting`, `describe`,
  `aimOf`, `reactMsOf`, `campOf`, `sightsOf`, `sendExploring`, `decide` (what it does next, as after a quest handed
  in), `hiringOf`, and the counts `handedIn`, `arrived`, `departed`, `gaveUp`, `stranded`, `explored`, `hired`,
  `switched` (changes of land), and how each one told to go went: `wentByGate`, `loggedOut`, `struckDownGoing`,
  `gaveUpGoing`, `longestGoingMs`); **a case about where players are says how near counts as near**
  (`playerNear`, `playerClose`, 80 and 30 in a zone 320 cells across where the game's are 600 and 150:
  `nearZone`), stands a player with a connection where it wants them (`m.join`, made safe) and plays a second
  on, since where the players are is looked at once a second; a bot
  is given gold as its quests' pay comes (`GameInstance.botEarns`). The mobs' and the town's strolls are seeded (`mobRandom`,
  `townRandom`) and so are the bots' choices (`random`: `--test_env=GRIDGAME_BOTS_SEED=<seed>` plays every
  case from another, which is how a case that passes on its seed by luck shows; nine passed, 2026-11-29);
  what a bot looses is read off the projectile tick as it sets off from beside it (`pressesOf`: a press is
  what it looses of one type on one millisecond, a fan's three bullets one press); someone a case wants
  alive through a fight is made tough, and a blow is a shot launched three cells off (`strike`) or told
  straight to `registry.struck`. `playUntil` plays on until something holds, in steps of the case's
  choosing (`playUntil(m, ms, 10)` and a flag set as it goes, for a case that must see something never
  happen: a bystander struck and back at whole health, or a bot killed and come back in its town, looks
  untouched at the end; `holdsFire` asks whether a bot would hold its fire for someone in the way).
  `WorldBotsZonesTest` plays every real zone (its data is `//worlds:world_files`) four minutes and more
  with its sixty-six bots and then as many players (their ids the test's own), holding what the survey that
  tuned them held (as many as it has as it opens, its items a batch by its ground and a chest standing in each
  of its lands, no error, nobody standing still twenty seconds with nothing to do (a stand about its town,
  mending, a talk, a fight and waiting out of its town's reach to be forgiven are something), quests handed
  in, and some of them off exploring), and **that one told to go goes** (design/mmo.md, *They come and go*):
  the least kept, every one of the rest gone within seven minutes of the players' coming and each counted as
  it went (out by a gate, logging out in its town, struck down on the way, the way given up), most of them by
  a gate or in the town; about seventy seconds (thirteen while a zone was 720 cells across). `WorldBotsRoamTest`
  plays five real zones five minutes each, a look every 50ms, and holds how the bots go about them: spread over
  the wilds (how often another is within twelve cells, how much of their time is on blocks five or more
  walked, how much of the wilds they stand on: a sixteenth of what a zone 720 across was held to, which
  thirty bots in sixteen times the ground made of it; sixty-six stand on a fifth to a quarter) and moving in
  a fight as someone at a keyboard does (sharp turns a second, flicks straight back, steps a run), each bound
  one the bots broke as they were (the owner, 2026-11-29: they reacted and moved "way faster than a human
  would react" and went "to and from camps where they often overlap with each other"), about forty seconds;
  it takes `GRIDGAME_BOTS_SEED` too.
  `WorldBotsMeetTest` is how often a player out questing meets them, **the yardstick of how many a zone has,
  measured from a player's place**: a player of the zone (joined, so counted, and so its camp left it), safe,
  walked by the test from camp to camp of a land and back to a giver or the town at a player's pace, in three
  zones twenty minutes each after one to set off (the Citadel, the Archipelago, ringed by water, and the
  Hollow, closed in by ranges), about seventy seconds. A zone's twenty minutes vary by a third either way from
  run to run (where the player's quests take them; and nothing here fixes the order things fall out in: the
  same seed played twice differs by a point or two), so its seed is the one of five whose three zones came
  nearest the five's middle, and what a zone's bots are tuned by is the mean of several runs, not one
  (`--test_env=GRIDGAME_MEET_SEED=0` to `4`, `GRIDGAME_MEET_ZONES=<zones>`, `GRIDGAME_MEET_MINUTES=`,
  `GRIDGAME_MEET_MOST=<bots>`, `GRIDGAME_MEET_NEAR=` and `GRIDGAME_MEET_CLOSE=` for how near a player counts,
  `GRIDGAME_MEET_WORLDS=<another worlds folder>`, with `--test_output=all` for each zone's line: someone on
  the screen and someone new, walking, at a camp and in the town, how many bots were within 600 cells of the
  player, their hirelings, deaths, quests, changes of land and time by a chest; any of them set, the run
  asserts nothing). Measured so, 2026-12-12: thirty bots going where they always went 4.3% and someone new
  every 30 to 133 seconds, thirty going where the player is 8.2%, sixty 11.6%, sixty-six 13.4% over thirteen
  runs and someone new every 9 to 19 seconds (design/mmo.md, *How many*). **Since one run's share varies by a
  couple of points either way, what it holds of a run is the rule's own signature**: nearly half the zone's
  bots within 600 cells of the player (40% at the least; 47 to 52% measured, 25 to 27% with the bots going
  where they always went), someone new every twenty seconds for the three together, and the share on the
  screen within a twelfth and a fifth (the yardstick's tenth to sixth and the runs' spread past it); each
  zone a twentieth to 27% and someone new every half minute. It fails with the rule taken out by hand
  (`PlayerNearCells` 1: "25% of them within 600 cells"). **`whatAZonesBotsCostItsServer`** in the same file is a measure, not a test, and
  runs only when asked (`--test_env=GRIDGAME_BOTS_COST=1 --test_output=all`): five minutes of a zone with a
  player out questing, with none of its bots, thirty and as many as a zone has, by turns, and the real time
  its clocks took. Its first form measured from the bots' own places, each a stand-in for someone doing
  quests, and passed ten a zone a player met hardly ever (design/mmo.md, *How many*). No other suite meets a
  world's bots: `WorldBots.enabled` is the servers' mains' to set, so the end-to-end suites' zones have none.
- The MMO's buildings (design/mmo.md, *Buildings*, whose *Tests* lists the cases): `WorldRegistryTest`
  (common/) is the zones as the registry names them, the insides among them, the numbers a CROSSING
  carries (every place there is pinned as a number: nothing moves as the world grows), and where each
  zone lies on the grid and which zones are beside it; `TownsTest` has a tavern's inside of the test's own (a room of floor in a ring of wall, its
  region named as the Citadel's tavern is) and a door in the middle of its town, crossed by a real step
  onto its step with a `ZoneRules` of the test's; `ZoneDirectorTest` scripts the zone servers an inside
  opens on; `WorldMapsTest` holds the real towns' doors and the thirty-six insides; and end to end,
  `RealNetworkTest` and `ZoneServerTest` walk a real client into the Citadel's tavern and out.
- The MMO's adventures (design/mmo.md, *Adventures*, whose *Tests* lists the cases): `WorldRegistryTest` has them named
  and numbered; `WavesTest` (server/) a `SimMatch` made `persistent` on a hall of the test's own (a long room of stone,
  its door at its near end, its waves of Jackals and then Yetis), players arriving at its door made tough, a wave's mobs
  read off `instance.waveMobs`, a wave cleared by setting their health to nothing (nothing reads how they died but the
  gold case, which kills one with a shot from beside it as `QuestsTest` does), the party fallen the same way;
  `ZoneDirectorTest` the copies of a hall, a party's and a stranger's; `WorldMapsTest` every wonder's door and every
  hall, and each rule broken by hand; `GameClientWavesTest` (client/) the client's side, each word as it comes, the
  seconds counted down and rounded up, a hall an adventure only in the world, and all of it forgotten with a new
  WORLD_INFO or match; `render/HudWordsTest` the pill's words (`RegionPainter.waveText`) in every language; end to end, `RealNetworkTest` walks a real client down through the Kingsblade's
  door and back.
- The network: `UdpSocketsTest` is the server's UDP sockets, real ones on loopback
  (`ServerNetwork.bindUdpSockets`, `Outbox`; design/networking.md, *Several sockets, a thread each*):
  several on one port, a thread each; a player's datagrams all by one socket, in the order sent, every
  one from the server's address and port (a recorder ahead of each socket's handler notes what each
  wrote, for the datagrams carry nothing that tells sockets apart); the players shared out; one flush
  sending every socket its tick; a tick bigger than a hand-off going out whole and in order; what
  arrives on any socket handled; one socket full dropping only its
  own players' datagrams, counted; an Outbox with nowhere to send (the world bench's `--send=none`)
  writing nothing and counting the datagrams and bytes one that sends sent, and its TCP frames; one
  socket as it was; one where a port can't be shared; how many a server takes. `NetworkHandlerTest` feeds the TCP and UDP handlers what a broken or hostile client
  could send (another player's name, the wrong key, garbage, forged datagrams, replays, a connection
  that never logs in, on the channel's own clock: `EmbeddedChannel.advanceTimeBy`);
  `SessionTest` renews a session an hour in (its token aged by hand, then `GameServer.renewSessions`)
  and reads what the server wrote still signed, to see which token signed it, and keeps a player
  connected on anything they send, not only their heartbeat (`GameServer.cleanup(now)`);
  `RateLimiterTest`; `ReconnectTest` for rejoins, logins over a live connection and disconnects;
  `RefreshTokensTest` for refresh tokens in a database of its own (exchanged once, a copy that comes
  back ending its family, a lost reply's retry, a month from the password, hashes only) and
  `StayLoggedInTest` for staying logged in through the real TCP handler, each test's connections
  from addresses of their own (`127.0.x.y`) so the failed logins one counts don't hold up another;
  `TlsProviderTest` for the server's identity (made once, kept, the same at every start);
  `ChatTest` for who hears what; `RankedQueueTest` for matchmaking, run by hand on a clock of the
  test's own (`RankedQueue.checkQueue(now)`), so a minute's wait takes no time; and
  `SpawnRequestTest` for what the server takes from a spawn request (heading, charge, who may
  fire). On the client, `ClientNetworkTest` feeds its handlers through an `EmbeddedChannel` (by UDP a tick's
  datagram, taken whole or not at all),
  `GameClientLoginTest` is a refresh login and a logout as the client sends and hears them,
  `LoginStoreTest` and `KnownServersTest` (client/net) are "Remember me"'s file and the servers met,
  in a folder of the test's own, `ServerPinningTest` holds real TLS handshakes over loopback to the
  key met first (keys made by keytool; a refused server gets no byte of the login, however eager
  the client), and `ClientLoginFlowTest` is the app logging in and staying logged in, on clients
  that connect nowhere (`ClientMain.newGameClient` and `retryWaitMs` are its seams).
- Projectiles in flight: `ProjectileTicksTest` (server) pins the tick every projectile packet
  carries. `ProjectileFlightTest` (client) sends shots as the server flies and stamps them, over a
  network with latency, jitter and loss, and draws frames at 60 fps on the test's own clock
  (`TestClient.nanos`, which projectile packets are stamped with as they arrive): every frame's
  step, a late packet changing nothing, the stops (a wall's face, the end of range, the divider, a
  barrier, the edge of a zone's own ground where its map goes on — and none at water's edge), the fade of a shot whose end was lost, and a shot told only
  every third tick, as the MMO's world tells one, drawn where it was told every one (and held a
  moment, never sent back, when one of those is lost).
- `client/render`, `client/gl` — the camera (`CameraTest`: the isometric mapping, the pixel grid,
  whether the view has run off the map; zoomed in, the middle of the window still the player, the
  cursor aiming where the world was drawn, a shake as far on the screen), the graphics settings
  (`RenderQualityTest`: the quality, the resolution and the camera's zoom kept between runs, only
  the zooms there are, a flag for the run only), the bloom of a dense scene (`DenseBloomTest`: which
  scenes get it, a 4.5K display at High and its own resolution and no other; and its glow as wide as
  the half-size chain's, the two walked along one line of the screen as their passes sample it, the
  nine taps read out of the shader), the menu Esc brings up in a match (`MatchMenuTest`:
  every control inside its card and apart on any window, a click doing what it says and keeping it,
  the zoom's track dragged, leaving only on a second press within three seconds, the arrow keys about
  it), the scoreboard Tab holds up (`LiveStandingsTest`: everyone's kills and deaths as the KILLs told
  them, us and anyone who left gathered, placed exactly as `MatchResults` places a free-for-all and
  Teams over random lines, allocating nothing), the light pool (`LightPoolTest`), which unit each texture a
  draw's sprites sample is on (`TextureUnitsTest`: four to a draw, each the first unit free, a fifth waiting
  for the draw, a stream of one unit drawing at every change), the grade as a table the composite reads at
  Low (`GradeLutTest`: its grid's ends on texel centres, the colours it spans, made of the composite's own
  lines, and read back as the GPU filters it within a level of 255 of the arithmetic; it fails at 32 points
  a side), when a frame is drawn for
  (`FramePacerTest`: a refresh after the last however its loop wanders, two for a missed one, from
  scratch after a stall, as it comes on another cadence), and how other players
  are drawn (`RemoteMotionTest`: an even pace under jitter, with steps falling unevenly on the
  walker's own frames and relayed on the server's tick, never past where they stopped or a dash
  ended, corners turned where they were heard turning, jumps drawn at once, knockbacks slid), the
  depth pass's order (`DepthOrderTest`: us sorted where we are drawn, not on the cell we stand on;
  a diagonal's entities back to front; every wall a sprite overlaps on the right side of it all
  along every step; the diagonal walk visiting exactly the cells on screen), and
  where our
  aim lies as we walk (`AimGeometryTest`, walking a step every three frames at 60 fps with the camera
  following as the renderer's does and the pointer still: the aim from where we are drawn toward the
  pointer, not turning as we step, where from our cell it swung degrees; a landing moving exactly
  with us on open ground and on the cast's own cell standing, what a wall takes off it shown; a
  controller's stick keeping its heading; and `AimGeometry.openLanding` the dash's, blink's and
  throw's own answer aimed every way at every distance), the blood a hit draws (`BloodTest`: each
  drop's arc from the middle of the figure to the ground, which way a shot, a blast and a slam on top
  of someone spray over 40 hits each, what bleeds and how much, splats only on ground anyone can walk
  on, the same hit the same way, a knock-up, nothing allocated making spurts or taking hits, and what
  the painter takes from the client: each hit once, from where its target is drawn), the items on
  the ground (`ItemSpritesTest`: the atlas `scripts/generate_items.py` draws is the grid the
  renderer cuts up, a cell for every frame, each item in the middle of its cell, clear of its edge
  and in its own colour, the gem's frames stepping round; `ItemTrackTest`: an item new the first
  frame it is seen and never again, gone the frame it goes, whatever its id, allocating nothing;
  `ItemPainterTest`: an item popping into being as it appears, a puff for one taken in front of us
  and none for one taken off screen or while nothing was drawn, and walking away from an item or
  back to it neither, nor its SPAWN said again), and the
  mouse's pointer (`CursorTest`: its picture whole at every pixel scale, the dot on the hotspot, put
  down on whole pixels, and only over the window's content), and a kill of ours announced
  (`KillBannerTest`: the title for each kill in a row and for every run past the last, the colours a
  run heats up through, a title landing on its size and staying there, and every word of it in every
  language). `DisplayFontTest`, in `client/gl`, is the HUD's lettered titles' letters: the menus' face,
  every letter of every title in every language drawn by one of its faces, nothing of a letter cut off
  its picture, and the ink all round the face. `render/LandmarkDefTest` is the landmarks of the MMO's
  wonders as the renderer takes them (render/CLAUDE.md, *A landmark is drawn in upright strips*): a strip as
  deep as the nearest cell of footing in its column, what overhangs the footing as deep as its end, an
  arch as deep as the ground it passes over, whoever stands in front of a column drawn over it and whoever
  stands behind under it, its runs its art from edge to edge once each (it fails with the furthest cell
  taken for the nearest); and the art against the index `scripts/generate_landmarks.py` writes: a picture
  for every kind, as big as it says (twice as wide with a glow), every cell it stands on under its own art.
  It also holds one that moves to its pictures shown in turn, each landmark in its own time, round the clock's
  hour with none skipped, and the index's `frames`, `fps` and `sway` (the curios': design/mmo.md, *Curios*), every
  picture as tall as its frames and each of them clear at its top and foot.
  `render/WildlifeTest` is the wildlife of the MMO's world with no window (render/CLAUDE.md, *A world that
  lives*; design/mmo.md, *Wildlife*), on a meadow of the test's own named as the Citadel is (so it has the
  Citadel's wildlife: a world's is by its name) and walkers the test puts where it wants: none on a lobby's
  map; what lives on each ground; the same every visit and on every client, nothing kept for what is out of
  sight; only what is near alive; half at Medium, none at Low; a rabbit's bolting, hiding and coming back, a
  flock going up together when one bird alone is in reach of whoever walks up (it passed with the rule broken
  until the walker was stood within reach of one only), nothing standing where nothing could through a
  minute and a half of eight people wandering, a town with nothing but what flies or pecks, a frame
  allocating nothing, and every real zone with wildlife on its own ground, on every ground it has much of (a
  ninetieth of its plots and more: its data is `//worlds:world_files`);
  each rule broken by hand and caught. `render/WildlifeSpritesTest` is its sheet against the index
  `scripts/generate_wildlife.py` writes and the kinds the game has (every kind's look drawn and no look nobody
  wears, every pose in its cell and clear of its edge), and `render/WindTest` the wind (a lean between
  upright and right over, the same for everyone, a gust's crest moving downwind, neighbours out of step, only
  what grows moved, its table's sines).
  `render/LandmarkMaskTest` is where a landmark's picture is solid, read off its pixels (its glow, solid as it
  is, no part of it), and so when it fades for hiding us: behind a pillar or a lintel, and never in an arch's
  opening, where we are seen through it (it fails with the old rectangle put back).
  `render/LandmarkSpritesTest` is when their pictures are read and let go of, with nothing sent to a GPU: read
  by whoever loads a map, let go of by the next zone made ready, but never the world being drawn (it fails
  with the render thread's pin taken out); which kind each landmark is found with the map by whoever loads it,
  and a picture readied (decoded, its mask made) without the GPU, which a world's first frame does where nobody
  made it ready (render/CLAUDE.md, *A world's first frame*; each broken by hand and caught). `render/ParticleSystemTest` is a particle anchored to the world
  moved with it as the camera moves, and no other, however the pool reorders them.
  `TileTest`, in
  `common/model`, also holds the tileset to what the renderer assumes (and a landmark's footing to being
  cover with nothing drawn of it, standing in the nearest ground or pool however far in it is): a flat tile is exactly
  its diamond, a block covers its whole footprint; and a detail one variant has alone (the black
  water's pads, a great tree's parrot) rare and on no step of the grid, which it failed with the old
  picking put back, as the star paving's constellations are held to one flag in three, scattered. `CliffsTest`, beside it, is the rock that stands
  in masses (render/CLAUDE.md, *A mass of rock is one rounded solid*): which tiles, a mass rising
  toward its middle a ledge at a time and a small one staying low, two rocks side by side two
  masses, the map's edge and a picture's edge a mass's edge, which piece a quarter is, what ground
  shows under a rounded corner and nowhere else, a few things standing on a wide top and none on a
  wall, and under the Shogunate's spring and among the Metropolis's towers a boulder wherever a snowman would stand and nothing else moved; and the atlas's pieces: a column for every look, a whole top solid over its diamond at its
  look's height, the front corner's face and its rounding, every piece inside its own half of the
  cell. (It found interior cells flagged as a mass's edge the day it was written.) `BlastStyleTest` holds the blasts to the roster:
  every attack that blasts has a look of its own, and no two characters share one.
  `ProjectileLookTest` does the same for projectiles drawn as their thrower's: every attack in the
  roster is drawn, everyone who threw the old crescent has a look no one else has, and a type's own
  look (for a thrower nobody knows) is one of its throwers'; the fifty-one attacks that were orbs,
  rings and blobs each have a look and a light colour of their own (`glowOf`), no one who shares
  their type draws it the same way, and the tongue and the bandage are tied to their throwers; every
  pull to the thrower is tied to them (but the gravity ball and the scythe's swing), and a pull or a
  strike several characters share (the tentacle, the grab, the vine, the rope, the talon, the claws)
  is drawn as each one's own; and a thrower whose id is past 127 (a mob's: a negative byte, which only at -1 is
  nobody known) is drawn as its own too, the Kitsune's foxfire in blue, the Adbot's shard in amber, and the Arcanum's
  Familiar's witchfire and Arcane Sentry's arcane fire in violet, and the Carnival's Fluff's floss in pink.
  `ProjectileThrowerTest`, in `client/`,
  is the other end: a projectile the server tells us of knows who threw it.
- `client/` — `ClientTestKit.scala`: `TestClient` is a `GameClient` whose packets go to a
  capture (`GameClient.packetSink`) and which is handed the server's with `processPacket`.
  The screen tests (`LobbyRoomScreenTest`, `LobbyBrowserScreenTest`, `ScoreboardScreenTest`,
  `CharacterSelectionPanelTest`, `WelcomeScreenTest`, `RankedQueueScreenTest`: a mode picked and queued for as the
  character selected, the others locked while it searches, the queue's word shown, Leave Queue) build the real JavaFX screens, never shown, on the FX thread via `Fx { ... }`,
  and click them. A stage that isn't shown lays nothing out, so a test of where something is lays
  the page out itself (`LobbyRoomScreenTest.placesOf`: sized to 1440x900, `applyCss`, `layout`). They set `GRIDGAME_AUDIO=off`, and they must not call `Messages.setLocale`, which
  would save a language to the player's own settings, nor log in through the app, which would keep
  a login in the player's own "Remember me" file: `WelcomeScreenTest`'s app only notes down what the
  screen asks of it. `ScoreboardScreenTest` also holds the scoreboard to coming up quickly as a match
  ends (ui/CLAUDE.md, *Coming back from a match*): nothing on it stroked inside or outside an edge,
  whole and styled at once on a stage not yet showing, and with the portraits
  `ScoreboardScreen.prepare` readied there in the moment it is built. `GameClientBlastTest` is what the client records
  of a blast: one per explosion or splash (a slam is one, not an explosion and a splash; the HITs of
  everyone a splash caught are the same one), who threw it, and none where the terrain stopped a
  splash that goes off only at the end of its range. `GameClientSpawnRequestsTest` is which of our
  spawn requests the server answered (`PendingSpawns`): by the first packet about the projectile,
  whatever it says, for the attack that asked for its type, and none counted as lost for dying.
  `ui/DropDownsTest` is a click on a closed drop-down opening it after its list closed by itself
  under the mouse, and a click on an open one still closing it. `ui/MapCarouselTest` is the maps as
  a carousel, on no window: the arrows round both ends, a click and a double click in the strip,
  the keys, a map shown from code without telling anyone, the strip laid out and slid (to the
  pick, by the wheel) within its ends, only the maps in sight shown and given their pictures (one
  landing out of sight repaints the whole window: ui/CLAUDE.md), and a carousel closed before its
  pictures are drawn having none drawn. `ui/MapPreviewTest` is the pictures' thread, held busy while
  pictures are asked for: one given up on never drawn, one still wanted by another drawn for it, and
  one given up on by whoever wanted it soonest waiting behind what was asked before it.
  `ui/MapArtTest` is the maps drawn
  for the menus: where a map's matches are played (what its spawns can walk to), the whole map
  drawn and nothing off it, the base under its near edges only, a window drawing its own cells, a
  picture given up between its bands, and a picture the same whatever its thread drew before it.
  `ui/SettingsDialogTest` and `LobbyRoomScreenTest` hold a card's shade (the settings', the map
  picker's) to being whole from its first frame.
  `GameClientLobbyTest` is the lobby screens' model: lists, rooms, rosters, the character a lobby, practice and the
  ranked queue are asked with, and the ranked queue (left, our character changed in it and only in it, its status
  taken, its match entered as a lobby's). `HitLogTest` is every hit the client hears kept in order for the renderer to bleed, with where the
  projectile struck, a reader that falls behind losing only the oldest. `GameClientMatchTest` has, among
  a match's start, deaths and end, the kill feed's characters and teams and which kills are ours, and
  our kills in a row (render/CLAUDE.md, *A kill is announced*): ours and nobody else's, ended by our
  death whether the update or the KILL tells of it, in practice by a pause past `PracticeComboMs` too,
  first blood once a match and never in practice, and nothing carried into the next match.
  `GameClientCombatTest` is what the client keeps of a projectile the server ends: a shot gone at its
  hit, one stopped by the terrain fading where it struck, and a pull kept to be reeled in, holding
  whoever it caught. `GameClientKnockbackTest` is how a knockback is shown: ours slid on the test's clock
  (`TestClient.nanos`), everyone else's neither a teleport nor a turn. `GameClientPositionTest` is where we
  stand and are drawn: positions taken only from the server's moves, steps round walls' corners, and
  a walk drawn at its pace whatever frames its steps fall on (the real keyboard handler, on frames
  that wander as the match's do, ranged and melee paces) and a dash along its line, on the test's
  clock. `GameClientAimTest` is
  casting mode (design/characters.md, *Casting mode*): Q or E taken up by its key and cast by the
  next click toward the aim of that moment, which fires no primary as it comes up; nothing taken up
  on its cooldown; a click that can't cast it (a ceasefire, a root under a dash, a trap with nowhere
  to land) spending nothing and leaving it aimed; the other key taking over; every slam, a phase and
  a barrier going off as their key goes down; the right button, the chat and the focus putting it
  away; click, Q, click, E, click casting all three; the primary held and fired as its button comes
  up, charges and all; and what the renderer is shown of an aimed dash, blink and throw is where the
  cast then puts us or the trap. It drives the real `GLKeyboardHandler` and `GLMouseHandler` too,
  headless, as `GameClientMenuTest` does for the menu Esc brings up and the scoreboard Tab holds up:
  nothing walks, aims, fires or casts while the menu is up, what was aimed is put away as it opens,
  a click it took fires nothing even let go of after it has gone, Esc twice no longer leaves (Leave
  pressed twice does), Esc in the chat only closes the chat, and Tab never left holding the board up
  by the chat, the menu or the focus going. `ControllerHandlerTest` is a controller the same way, with no pad:
  `ControllerHandler.applyPad` is everything a frame of the pad does, below the GLFW calls that read one, and the
  test hands it a `GLFWGamepadState` of its own a frame at a time on the test's clock (`TestClient.nanos`). The left
  stick walking as WASD do (a step across the screen two intervals, nothing in its dead zone), the right aiming ten
  cells off, the trigger the left button (the primary held and fired as it comes up, or the Q or E aimed cast), A, B,
  the left bumper, Y and X, the D-pad's four items and the right bumper's four (design/combat.md, *Item Types*), a
  button held pressed once, Start's menu worked by the pad with nothing else done meanwhile, Back held the
  scoreboard, the dead doing nothing, and in the MMO's world the sticks pressed the talk and the log, a card worked
  by the pad and closed by B while the left stick still walks; and the mapping made for a joystick GLFW knows no
  mapping for (`ControllerHandler.autoMapping`). Seven rules broken by hand, each caught.
  `GameClientKeysTest` is the rest of a match's keys through the real keyboard handler: 1 to 8 the items in their
  order (design/combat.md, *Item Types*), Shift and Space the burst once a cooldown, none of it in the chat or dead.
  `SlamReachTest` (server) holds every slam in the roster to what the model says it
  reaches: an enemy whose cell is within `AbilityDef.slamRadius` is hit, and nobody past it.
  `GameClientMmoTest` is asking for the MMO's world: one MMO_JOIN as the character selected, MMO
  mode from the asking to the lobby browser, a lobby or practice; a zone server inside the server we
  logged in to (an address of 0.0.0.0) reached as that server is; its connection lost while we play in
  the world, asking again, the window kept and the chat saying why once in, refused or lost again
  within five seconds out to the browser, and a match's server lost out as ever
  (`lostTheMatchServer`, the connection's own drop); and a match server that can't be reached at all (MATCH_ASSIGN
  to a port of this machine nothing listens on, the real `NetworkThread` refused): a lobby's match out to the
  browser, a tavern's bout back into the world; `GameClientZoneTest` is crossing a gate into the
  next zone as the client does it (design/mmo.md, *Crossing*; the connections named by objects of the
  test's, `heardFromServer`, `inZoneOn`): the cut forgetting the zone and keeping our own life, nothing
  of the zone left taken after it nor sent to it or anywhere, what the next zone says before the cut
  waiting for it, the join echo placing us and its inventory ours, a refusal said and the pad a wall
  while we know it won't let us through, a crossing nothing comes of going in again at the hub (a watchdog of 150ms), a
  kill made in a zone we left named by whom its victim played, and the fade's darkness and title at
  each moment, wholly dark from the moment the next zone's world is set; `GameClientMapsAheadTest` is the
  maps the client has in hand ahead of a gate (design/mmo.md, *Crossing*), on maps of the test's own under
  the registry's names (a Citadel 600 by 700 with two gates, a shop's door and for one case a tavern's; a
  Wildwood, a Colony, a room 400 cells long) with a loader that counts what it is asked for and the app's
  glue for a map the server names (`preloadedWorld`, or a map of the test's): the server puts us down
  (`standAt`: a PLAYER_UPDATE of ours, then `lookAhead` as a step asks it) and walks us through a gate
  (`crossInto`: the cut, the next zone's connection, its WORLD_INFO and join echo). Whether a map was read
  again or kept is told by which object the world is (`assertSame`), which needs no waiting; how often the
  loader ran is read once its thread has had a moment (`loadedOnceSettled`), since it loads on its own time,
  **and only of a map still in hand**: one let go may have been read once or never, by whether the loaders
  had got to it (a case that counted such a map as read once passed alone and failed in a whole run, where
  the loaders' thread was slower to start). Its cases are in design/mmo.md, *Tests*; one of them is twenty
  thousand looks ahead allocating nothing, which found a variable a function had hold of, sixteen bytes a
  step on the render thread; `GameClientSightTest` is the world
  told by range as the client keeps it (on a clock of the test's own, `GameClock.Manual`, for the
  silence that takes someone out of sight; `TestClient.sight`, `who`, `state` and `step` are the
  server's words): a match untouched, the server's cell, a join saying who and nothing else, out of
  sight by the server's word, our own cell and silence, back as themselves with no blink or death
  drawn, steps (placed, dropped, bringing someone back), leavers, what lies out of sight forgotten,
  a fence put back, the kill feed naming someone out of sight; `MmoButtonTest` the way into the
  world on the real screens (the top bar's tab bringing up its page and asking nothing, the lobby left
  first; the world asked for once, as the character picked there; a refusal's reason on the page, its
  way in open again). `render/RegionTitlesTest` is what the MMO's HUD names and letters of the region
  we are in, frame by frame as the renderer asks, from a `TestClient` going into the world and through
  gates (`cross`: the cut, the next zone's world set, its join echo): no zone behind ever lettered in
  the next (it failed with the painter's old way put back); and a wonder walked into named and lettered
  as found, not again within twenty seconds, its town lettered after it as a town is. `render/SpritePoseTest` is which pose and
  facing someone is drawn in (render/CLAUDE.md, *A player is never still*: standing breathes and never jumps from the
  breath's peak to standing, a crowd doesn't breathe as one, a walk has no standing frame, an attack is its strike and
  then its recovery, a charge holds the ready frame, a step turns a figure the way the screen sees it and an attack to
  its aim; it fails with the world's own axes put back for a step to the right), and `CharacterRosterTest` and
  `MobRosterTest` hold every sheet to the eight poses (1024 by 512, something in every frame, idle's peak and the
  strike each a different picture from standing, nothing out of its tile or its frame in any of them).
  `render/SheetSlotsTest` is where each
  character's sheet sits in the character atlas (render/CLAUDE.md, *A character's sheet costs a frame
  an upload*): a slot for everyone met, the atlas growing with what it held waiting to be moved and
  not growing again meanwhile, and as tall as it gets the sixty-fifth character taking the slot of
  whoever was drawn longest ago, never of anyone drawn just now (each rule broken by hand and caught:
  the sixty-fifth used to be refused for good). `render/ZoneMapsTest` is the picture the MMO's zone's map is
  drawn from (render/CLAUDE.md, *The zone's map Tab holds up*): a cell its tile's colour, what stands up lit
  toward the top left and its lee shaded, the apron fading out to the map's edge (on whichever sides a zone
  has one), the texture padded clear and halved, made once a map by whoever loads it and only for the
  world's, every zone and inside with one and every gate on a side of its own ground; **a texel a cell
  until the map is too big for that** (`scaleFor`: one to 1,536 across, the least that fits past it, two for
  a zone of 2,960), a bigger map's texel the blend of its cells held to one worked out the long way in the
  test from the picture a texel a cell, at two, three and four cells a side (colour weighted by alpha over
  the apron's border and the rock's edge, a square over the map's edge part clear, two cells a texel the
  first halving of the whole picture byte for byte), and the map's far corner in its texture (`u1`, `v1`);
  both broken by hand and caught; what the card marks (`ZoneMapMarks`: its gates and their sides, its doors,
  its town, each camp's mob) and the doors' plates (`DoorPlates`) found with the map by whoever loads it, so
  a world's first frame reads them and makes nothing; and a picture handed to the GPU in bands that cover
  every row of every level once, in order, none over its bytes but a single row, a zone four times as wide's
  in eight to twenty (render/CLAUDE.md, *A world's first frame*; each broken by hand and caught); and
  `render/ZoneMapLayoutTest` where the map lies and what it marks, with no window: laid as the match lays
  the map, inside its box and centred, a room never more than so much a cell, each gate's arrow out across
  its own border, a camp marked while a quest still wants its mob and not once every kill is made, the three
  of those nearest us the ones that beat, whichever order they come in (the first three while we are in
  neither zone), the camps no quest wants drawn only round us, wholly near and fading out to nothing past a
  screen or two, and an escort's next gate the tracker's, never a door of the same name (each broken by hand
  and caught).
  `render/TerrainTablesTest` is what the terrain's
  painters read of a map (*A map's tables are made by whoever loads it*): what the map's own rules say
  (`Cliffs`, `GroundEdges`), a level's whole tops by the eight cells round each, worked out once a map
  whoever asks and from however many threads at once, and every tile a table's byte can keep read back
  as itself (ids from 127 were lost, read signed); an edge kept as a bit over its layer's five; **a
  changed tile read again as a map made with it would be** (`keepUp`: fences, pools, paths and trees put
  down at random through `setTile` on a map with rock, a pond and a road, one a frame and now and then
  seven, the layers and the edges of every cell compared with a map's made afresh after each; nothing
  read with nothing changed; more changes between two looks than the map keeps by cell, and all of it read
  again; a map changed before its tables were made), fifty thousand frames of nothing changed allocating
  nothing; and **a map's tables and its picture going when the map does**, with nobody having asked for
  another map's (weak references to both cleared once the map is let go: it fails with the table of weak
  keys put back, which kept them until it was next looked in). Six rules broken by hand, each caught.
  `WorldDataTest` (common/model) has the map's own count of the tiles changed in it: each through
  `setTile` in order by its cell, none for a tile set off the map, and one older than the newest 4,096
  said to be gone, never answered with another's cell. `render/BackgroundsTest` is the backgrounds as one
  table (render/CLAUDE.md, *A background is a row*): a row for every name a map may give and no other,
  each graded, lit, lettered and its weather as before the table (and each row added since pinned
  beside them: the Hollow's dusk, its leaves falling, drifting and drawn as leaves; the Tangle's jungle,
  bright but dimmer than the sky, its fireflies rising slower than embers and fewer; the Aerie's clouds, as
  bright as the sky, nothing falling; the Shogunate's blossom, as bright as the sky, its petals falling slower
  than snow on a breeze, more than the leaves and fewer than snow, pink, each drawn as a petal; the Metropolis's
  cityscape, moved from the old tone map to the dark scenes' grade, its rain falling faster than anything,
  slanting, more than the petals and fewer than snow, thinner than snow, never added as light, each drawn as a
  streak), and every sky of the MMO's world (a zone's, a region's, each gate's) one without the tone map (the
  ocean's the only row left with it).
  `GameClientResetTest` is R (design/characters.md, *R resets the cooldowns*): both abilities ready
  from the press and the server asked once; nothing done or spent with nothing cooling down, nor by
  the held, the phased, the dead or a ceasefire; what is aimed left aimed; R's minute from the
  match's start (but none in practice, and a match after practice has it again), kept through a
  death, begun again by a new match; one barrier at a time; and a refusal putting Q and E back but
  for a cast the server would have taken anyway, R back when the server says or in a moment.
  `CooldownResetTest` (server) is the other end: every clock a cast is held to cleared (a shot's, a
  trap's, a phase's, a barrier's), R's own minute from the match's start (practice's taken at once)
  and after each, 80% of it taken, kept through a death and a rejoin, refused to the held,
  the phased (but in a phase's last moments), the dead and a ceasefire and said so with what is left,
  and a bot pressing it once both its abilities are spent in a fight.
  `render/HudWordsTest` is every notice the MMO's HUD says (the gold's, a shop's, a tavern's, a hire's and a party's
  `Gold.Notice` of every kind, the pit's book's every word and refusal, its kinds and odds, every quest's and escort's
  notice, a refused crossing's, the waves' pill: `RegionPainter.waveText`) in every language: `Messages.onMissing` is
  handed every key the active catalog hasn't as it is asked (null in the game), so a word the code says and a catalog
  lacks (which a player who chose another language reads in English) fails it, and so does a placeholder left unfilled.
  It found "You dropped {0} gold" in no catalog.
  `ContentCatalogTest` ties `i18n/messages_en.json`
  to `CharacterDef`: the catalog wins over the code (`I18n.tOr`), so renaming an ability in
  `CharacterDef` alone leaves the old name on every screen, silently. Regenerate the entries
  with `bazel run //src/main/scala/com/gridgame/tools:gencontent 2>/dev/null`.
- `client/audio` — `AbilitySoundsTest` (every character has a row of three sounds with files,
  each attack heard as its row says, every dash, blink, phase, barrier and trap its character's
  own and not its kind's plain one, no two primaries one sound, another player's cast found by its
  kind, every file in `sounds/` played by something; every explosive that deals its blast going off
  from a file, a fire, a mud bomb and a flask not as the frag, and one projectile as its thrower's:
  a cannonball is not a grenade) and `VoicePoolTest` (what a fan's burst of one sound does in the
  mixer). `GameClientSoundsTest` (in `client/`, through `AudioManager.heardBy`, which names every
  sound asked for whatever the mute and the device say) is what is heard of a cast that throws
  nothing: ours as our character's, another player's as theirs — a jump, a phase (once, however
  long it lasts: a real second of it), a dash that phases, a barrier, a trap — a knockback not a
  blink, and one too far off not at all. The sounds themselves are judged by ear with
  `scripts/sound_audition.py`, and with `scripts/sound_audit.py --check` and the gallery
  (scripts/SOUNDS.md).
- The kits: `MeleeKitTest` (common) holds the melee and skirmisher kits to crowd control, a way
  in on a runner or a place on the list of anchors, primaries that never hold, and being able to
  finish once in (a hold long enough for two blows, or a way to get on top of someone and one of
  the hardest-hitting primaries; every fighter's pull stunning its catch for a second, and no ranged
  character's); `MeleeKitsTest` (server) lands each new effect and combination (a pull's second to
  the millisecond, and what its catch and everyone else are told), a melee swing on someone three
  cells to the side of its flight and on the nearest only, and walks a runner away from every
  closer. `RosterBalanceTest` (common) holds the roles' health and pace, the cap on a hit, and how
  short and how wide a melee primary strikes. `KitTest` (common) holds every kit to no volley of
  more than three, a volley only on the characters listed with why, no two kits alike, one phase or dash a kit and which slams
  haste their casters; `KitReworkTest` (server) lands each of the volleys' replacements in a match
  (slams, splashes, shots through and off walls, the hastes and how long they are told to last,
  the two new traps, the ice wall), and `BotMovementTest` the bots' getaways and hastes.
- The opening of a match: `TeamDividerTest` in `common/model` (the halves, and what the world
  itself then refuses — a step, a blink, a star, a trap throw) and in `server` (spawns, shots,
  blasts and steps against the wall, and the two announcements); `CeasefireTest` for a
  free-for-all's opening, one case per attack and cast behaviour, players and bots alike;
  `GameClientOpeningTest` for the client's copy of either; and `LobbyFlowTest` for a real Teams
  match starting with each team in its own half.
- `tools/` — `DocsRosterTest` does the same for the website: every character card's role and
  health must be what the roster says (see *Website*). `ReportToolTest` reads a problem report made
  for it (segments 0 and 3, every kind of record, a record cut short, a redacted packet) into its
  summary, timeline and tables, its windows round a mark, and a note of the segments left out.
  `ReportPacketsTest` is its word on every packet: each of the 28 types described in words of its own (never the
  packet's toString, which a type `ReportPackets.fields` hasn't is shown as), every gold action and source, game event
  and party word named, each of the gold's, the pit's, the party's packets and a crossing's and a wave's saying what it
  did, a MATCH_ASSIGN's ticket and every token never shown, and bytes that aren't a packet shown as bytes. It found
  MATCH_ASSIGN, ARENA and PARTY shown as their toString, and nine gold actions, five sources and two events as numbers.
- Problem reports (design/diagnostics.md). `client/diagnostics/WatchdogTest` is the freeze watch (*Freezes*) on a
  thread of the test's own and short times of its own (real ones: a stall of 800ms, a look every 20): answering, no
  freeze; stuck, a freeze once however long, with every thread's stack and the stuck one's where it waits; a thaw
  with how long it was out, and the next stall a freeze again; its tick going on throughout; a deadlock named;
  stopped, nothing more. `RecordingTest` (common/diagnostics) is a recording's
  segment read back as written, and what is kept of one cut short. In `client/diagnostics`, each with
  a `Diagnostics` of its own in a folder of the test's own (`install(Nil, Some(dir), teeConsole =
  false)`, `resetForTest` after): `MatchRecorderTest` (every kind of record back as written, nothing
  of the player's own on disk, a long match's first segment and its newest kept, a full buffer's Gap,
  and 100,000 frames recorded allocating nothing beyond what an empty loop does, measured with
  `ThreadMXBean.getThreadAllocatedBytes` once the measuring itself is warm), `LogFileTest`,
  `DiagnosticsTest` (the run that never closed found with its log, crash file and match; a match
  recorded from GAME_STARTING to its end; the last kept until the next unless pinned; the same trouble
  counted; ten marks; a second client's folder), `ReportBuilderTest` (the zip and report.json for a
  match and a crash; the outbox) and `HeapTuningTest` (the collector's timer on in the menus and off
  for as long as a match's window is up). `UploadConnectionTest` (client/net) sends a report to a TLS server
  of the test's own that speaks the upload's side, keys made by keytool: the ticket first, the bytes
  only after the go-ahead, and nothing at all to a server that isn't the one pinned.
  `GameClientReportsTest` is the session's part (BEGIN, the answer, the match named, the snapshot,
  the outbox told), with the server's answers handed straight back through `packetSink`;
  `ReportDialogTest` the report's card over a real page (what it asks and shows, sending, sent, not
  sent, no connection, cancelled, a moment the game noticed picked and going with it, a sent report
  letting its match go) and the scoreboard asking for one; `GameClientReportsTest` also has each moment
  the client notices for itself (a server move that wasn't a push, our death, a shot unanswered, a
  refused R, a slow heartbeat). `ReplaySessionTest` (in `client/`, on the devtools' `replay` library)
  plays a synthetic report into a client and seeks in it. `ProblemReportsTest` (server)
  takes reports through the real TCP handler, an upload over real TLS among them, and
  `MatchJournalTest` is what the server keeps of a match for one; `TestSession` takes a `server` of
  the test's own for them.
- `mapeditor/` — `MapEditorTest`: what the editor saves is the map it has, read back by the game's
  own `WorldLoader` (every map in worlds/, the MMO's zones among them with their regions and gates, their
  wonders and the landmarks standing in them, where each lies in the world, the adventures' halls with their
  waves: a zone's map is written packed, and the editor opens it as any map and saves it as a grid, the
  same cells, twenty-five megabytes a zone now each is nine million cells; maps edited at random with every
  tool, three of the smaller maps three times over and one zone once; a new map); undo
  and redo walk its edits back and forth exactly (on one of the smaller maps: thirty states of a zone kept cell by cell were a gigabyte, and the suite 200 seconds where it is 15), and keep the last fifty; a flood fill takes exactly
  its region, a rectangle and a brush their cells, a circle its round, and nothing is drawn off the map.
- `e2e/` — the whole game at once: real clients against a real server (*End to end*, below). It
  mirrors no one directory, since it is both ends.

## Time of the test's own

Nearly every rule turns on the clock: a cooldown, how long a hold lasts, a burn's bites, a respawn's
wait, the opening, a queue's half minute. The rules read `GameClock` (common/CLAUDE.md), and
`SimKit.scala` puts a test's own in:

- **`Sim(seed) { clock => ... }`** installs a `GameClock.Manual`, which stands still until the test
  moves it (`clock.advance(ms)`), and seeds `scala.util.Random`, which everything a match leaves to
  chance is drawn from. Inside it a rule can be stood on the millisecond it turns — taken at 499ms,
  refused at 500 — and whatever is played is played the same every time, on a busy machine as on an
  idle one. Both go back to the system's when the body ends.
- **`SimMatch`** is a `TestMatch` in there with a **`MatchClockwork`**: `advance(ms)` plays the match
  on, everything that falls due in that time, each at its own millisecond. What it plays is the
  match's own list of what `GameInstance.start` schedules (`GameInstance.clocked`:
  server/CLAUDE.md), the bots' tick, a respawn its delay after each death, and the end. So minutes
  of a match take no time, and what a started match does when is what the tests hold it to; a
  `move`'s `gapMs` is that much of the match played, not a wait. Two things due on the same
  millisecond run in a fixed order, or shuffled (`shuffleTies`): on a server they are two threads'.
- **`MatchRules.broken`** is what a match must keep to at every moment whoever is playing it
  (health, the map, ground that can be stood on, holds and boosts no longer than there are, items,
  traps, shots in flight), for the suites that play whole matches; **`RosterAttack.all`** is every
  projectile type the roster throws, once, with a character who throws it, for the sweeps.

**A test of when something happens goes on it**, not on `Thread.sleep` and a margin. The suites that
predate it still sleep where they have to (a second here and there), and the end-to-end suites run
on the system's clock: the client's own state isn't on `GameClock`.

The clock is the whole process's, and a test's own starts on a date of its own
(`GameClock.Manual.Start`, the same at every run, so a run can be played again): anything timed
before the block began — a match begun outside it, a counter of the server every suite shares —
is from another time inside it. Make what the test times inside the block. A real match's threads
(`GameInstance.start`) read the same clock: start one inside a `Sim` and it stands still.

On it:

- `TimedEffectsTest` — every burn in the roster bite by bite, whenever in the tick it lands, and
  poisons to their totals; regeneration (2% a second, nothing banked); every hold, slow and boost
  over on the millisecond it runs out; nothing landing during a hold or for 1.5s after; the wait
  for a respawn, where a life begins (away from the living, a body in nobody's way) and that it
  carries nothing over.
- `CastPaceTest` — how often every attack of every character may be cast: an honest client's casts
  never refused however the network holds them up, nobody ahead of the cooldown in the long run, a
  cast's window to its last millisecond; phases, dashes, barriers, traps and R the same; a hit
  taking half of what is left off its ability's cooldown; what a refusal says.
- `RequestEdgesTest` — the edges of what the server takes from a client, each on the cell or the
  millisecond it turns: the map's first row and column, a step's credit, a correction's cadence
  (250ms in, then every 500), a new fence's half second, a dash's steps after its phase, a shot's
  furthest origin, facing from a step, a fan as one cast, a rejoin.
- `MatchClocksTest` — what a match does on its clocks (item batches by the map's size, and a zone of the
  MMO's world's by its ground that can be walked on, twenty and forty at the least and sixteen times the
  items in sixteen times the ground, its apron none of it; the time
  told, its ticks, its end, to the millisecond), and one real match started on the system's clock:
  its first items, its ticks, a death and the life after it, its end, and no thread left behind.
  `RespawnScheduleTest` gives a match a respawn clock that only notes down what it is asked: every
  kind of death books one new life, 3000ms on (1000 in practice).
- `MatchSimTest` — whole matches of eight bots launched as a lobby's are, two minutes each on every
  map, free-for-all and Teams, the roster eight at a time: on the map the lobby chose, everyone the
  character they were seated as and nobody starting on anybody else, the rules after everything its
  clocks run, and the same match again from the same seed. `--test_env=GRIDGAME_SIM_SEED=<seed>`
  plays one again; `--test_env=GRIDGAME_SIM_SOAK_SECONDS=600` plays new seeds for ten minutes
  (about two hundred matches a minute).
- `fanout_bench` (`FanoutBench.scala`, a binary beside the server's suites, not a test) measures what
  sending a match's datagrams costs a packet, one a packet against one a player a tick, through the
  real Outbox and a UDP socket on loopback (design/networking.md, *One datagram a tick*); with
  `--sockets=1,2,4`, what that many sockets on one port send, bound as the server binds them, signed
  on the caller's thread and on each socket's in turn, the datagrams a second and each thread's CPU
  (`--transport=nio|epoll`; on Linux, `ops/kubernetes/worldbench.sh --fanout`).
- `world_bench` (`WorldBench.scala`, the same kind of binary) plays a zone of the MMO's world with `--players`
  in it, a stage for each number (players added or taken out to make it): a real `GameInstance`
  started on its own clocks, players walking, firing and beating as clients do, from one thread of
  the bench's (their CPU counted apart), everything sent down the server's own UDP socket
  (`ServerNetwork.bindUdp`) on loopback to 256 sockets of the players' (a few players a socket, heard
  by two threads of the bench's, counted apart as "sink") and TCP down a channel a player in this
  process. A line a stage: how many each packet went to, the tick's length and lateness, the CPU of
  the busiest thread of each kind (the tick's, the UDP loops, TCP's loops, the match's other clocks),
  the packets said, datagrams, bandwidth, the players' packets taken and refused, the process's CPU,
  GC and heap, datagrams dropped, what went by TCP by type, and the verdict: **held**, or **full**
  and what filled, by the yardstick's rule (design/mmo.md, *How many it holds*: under 0.1% of
  datagrams dropped either way, the tick under 15ms on average and its 99th percentile no more than
  5ms later than the latest a 30ms timer of the bench's own with nothing to do, run beside the tick
  all through, ran in the same window: what that timer is late by is the machine's, a Mac
  coalescing timers by up to 10ms, more or less from one minute to the next, and Docker's VM running
  the tick a few ms behind it at any load; no thread of the server over 0.70 of a core; GC under
  5%). Notes under a line say when the
  bench itself fell short (its players' or sink threads busy, datagrams the kernel dropped). The
  scenarios are `--spread=`: `world` (`spread`), `hub` (`crowd`), `crowd:<cells>`, and
  `density:<v>`, the players spread evenly over a square round the hub sized, by the sight cells' own
  rule over the open ground, for `v` in sight of each (`density:100` is `brawl`), the dead put back
  where they belong. `--find` adds `--step` players a stage until one is full, then halves in on the
  edge, and says the last that held. `--inbound=udp` sends the players' packets as signed datagrams
  through the real `UdpHandler` (session, address, signature, rate limit, replay window) on the UDP
  loop, as the server takes them; by default (`direct`) the bench's thread hands them to the match.
  `--udp-threads=n` binds the server's n sockets on the port, a thread each (each judged alone; a
  line and a CSV column give each one's CPU), `--sign=caller` has the tick sign its datagrams as it
  once did, `--transport=nio|epoll` picks the sockets' transport, and `--hand-out=` where the world's
  listeners' halves play each tick (`sockets`, the server's; `tick`, one half on the tick's thread, as
  before the pass was cut in two; `beside`, a half each on threads of their own, `hand-out-N`, judged
  like the UDP threads; `none`, nobody: each tick's tape written and let go of, nothing handed out),
  with a line under a stage when a half played ticks behind. `--send=none` gives the server's Outbox
  nowhere to send (`sendsNowhere`: nothing signed or written to any socket or connection, every packet
  counted as what it would have been), and the stage's datagrams and bandwidth are those it would have
  sent; with `--hand-out=none` too, and the players' packets handed in, a stage is the world's server
  alone, its telling elsewhere, as relays would have it (plans/mmo-scale-2-relays.md, *Before building
  anything*). Each stage also says how many each player has in sight, counted from where they stand
  (a sample of 400, by Sight's cells), which needs no halves. A line under a stage says how much
  waited on the busiest socket when any was near full (noted and not yet written, written and not
  yet sent); `--backlog-stacks` adds what that socket's thread was doing then and a line a second of
  what was dropped, and `--sinks-spin` has the players' sockets read by threads that never sleep. On
  Linux it notes sends the kernel refused (`SndbufErrors`) and receiving put off to `ksoftirqd`.
  `--csv=file` appends each stage as a row. `--all` tells everyone everything, as a match is told.
  `--map=realm/<zone>.json` plays another zone than the hub's (design/mmo.md, *A zone's seats*): a zone's
  `world` is its region's spawn points, and its `hub` and `density:<v>` are round its region (the world's
  whole map, its default until 2026-12-11, whose `world` was every region's spawn points, is gone); or a
  map anywhere by its whole path, a scratch zone (`scripts/tile_zone.py`'s, a zone laid n by n to measure a
  big one on).
  On Linux: `ops/kubernetes/worldbench.sh` (ops/kubernetes/CLAUDE.md).
- `balance_sim` (`BalanceSim.scala`, a binary beside the server's suites, not a test) plays mixed
  free-for-alls of fourteen bots the same way, five minutes each in a few seconds, and writes who
  killed whom with what: the balance passes' measure (scripts/CLAUDE.md, *Balance*). It is here
  for the kit it is made of (`Sim`, `MatchClockwork`, the shared server).
- `SymmetryTest` — a scene turned or mirrored any of the eight ways of a square plays out the same:
  every attack over random walls, fences, water and players, a blink, a shove, a star and a throw,
  two as near as each other, a step of several cells. What only holds one way round is a bug by
  construction, and four were (design/combat.md, *Where a hit lands*).
  `--test_env=GRIDGAME_SYM_DEBUG="<attack>:<seed>:<turn>"` prints one scene's two runs side by side.
- `AttackSweepTest` — every projectile the roster throws held to its own definition: its damage and
  each effect it lists landing for as long as it says, a kill scored once, a blast's falloff, a
  splash's reach and holds, pierces, a boomerang's second strike, what a charge and the distance
  flown make of it, a vortex and a pull moving who they should. `RicochetTest` — a shot's number of
  bounces and which way each turns it. `SlamReachTest`, older, is every slam's reach.
- `LobbyRulesTest` — the lobby browser and a lobby room: what a lobby is made with, the three
  seconds between lobbies and two between lists, who may join and what joiner and room each hear,
  the host's settings and bots, picks, practice, and a start that fails.

And in the suites that were there: `ItemTest` (a fence across the way its builder faces, at the
map's edge, told to everyone and used up, or given back; reach; a gem's speed; the shield's and the
gem's five seconds; forty items on the ground; a blood drop healing every point dealt, no further than
whole, not the dead, for five seconds and everyone told as it ends; a cross healing its team within six cells
and nobody else, a hireling and a traveller of its user's in `HiresTest` and `EscortsTest`; an arrow along the
way aimed through the first it strikes, and given back where it can't fly), `TrapTest` (armed and gone on the millisecond; a
mine's falloff to the cell and whom it spares; a hold as a server move), each request's own suite
(`SpawnRequestTest`, `TrapTest`, `ItemTest`, `CooldownResetTest`: nothing a client sends is passed
on to the rest of the match as it came, taken or refused, and `ReconnectTest`: the match takes no
join from anyone it doesn't have), `EndGameTest` (ratings moved by
a ranked match and by no other, two ends at once, the minutes saved), `RankedQueueTest` (ratings
200 apart at once and any two after 30s, a minute for a free-for-all, the wait told, a start that
fails, the matchmaker running by itself), `RateLimiterTest` (a budget's window, a lockout's 30s
doubling to an hour), `CeasefireTest` (the opening said once, its end once, and what is left of
it to whoever comes back), `TeamDividerTest` (where the wall stops a shot, a hair short of the
line on its path; a shot short of it flying as any other does; a rocket going off at it),
`BarrierTest` (where a barrier stops a shot; one carried onto a shot either way, or swung onto it,
stopping it on its face and nothing more said of it; a moving barrier stopping only what it passed
over), `CombatTest` (every kind of wall sheltering whoever is behind it, and only a fence from what
flies over walls; a slam going off under a caster a fence was put down on),
`MatchResultsTest` (what a result between unequal ratings moves each by, to the point) and
`WorldDataTest` (fifty cells from everyone alive, to the cell, and as far as a small map allows; with no
spawn point that will do, a life beginning where the long way, every cell looked at, says it may, on a
hundred and fifty maps open and cluttered, and on a map 1,500 across two hundred of them in a millisecond
with nothing made for any cell; and a map's count of its own ground that can be walked on).

## Fuzz and property suites

Seeded random runs, with the rules checked after every step. A failure names its seed and step
and lists the actions that led to it; each run prints a tally of what it got up to (shots taken,
deaths, matches started, packets from inside a match), so a run whose every request was refused
shows as one. A server fuzz run throws stdout away and keeps stderr (`ServerTestKit.quietly`,
`captureStderr`; Scala's `println` goes by `Console.out`, not `System.out`, so both are swapped):
the server says something about nearly everything it is sent, and stderr is where it reports what
it caught and carried on from (a tick's error, a bot's), which fails the run.

- `MatchFuzzTest` (server): a `SimMatch` of six players, and two bots in some runs, on cluttered
  ground: thousands of requests — steps, jumps, shots from every attack (some from nowhere, of the
  wrong type, or with no heading), traps, items, R, rejoins, leaving — between its ticks, respawns and
  time passing, on a clock of the test's own (*Time of the test's own*, below), so a seed plays the
  same run every time, in a free-for-all, Teams, both openings and practice. Nothing throws; health stays in bounds;
  everyone stays on the map; nobody is moved onto a cell they can't stand on unless dashing; the
  dead and the held aren't moved by their own client; an item is on the ground or in one inventory,
  ten at most; thirty shots in flight at most, every one taken leaving from within reach of its
  shooter; a trap to a cell; every death scored once; and through an opening nobody is hurt, nobody
  is across the wall, and no shot or trap is put down across it. It found the NaN spawn on its own,
  and the two ways over the Teams wall (a shot said to be fired from the far half, a trap thrown
  from a copy of its thrower the server took to be far behind).
- `HostileClientFuzzTest` (server): logged-in `TestSession`s sending every packet type with its
  fields at random, mostly straight into `GameServer.handleIncomingPacket` (whatever throws reaches
  the test) and the rest signed through the real TCP and UDP handlers; lobbies, practice and ranked
  matches start along the way and run on their own threads. The lobbies hang together after every
  packet: one lobby or none, which counts them; a waiting lobby keeps its host and no more seats
  taken than it has; nobody queued for ranked from inside one; every match a lobby in a game's.
- `BotMatchSoakTest` (server): a real match of eight bots on every map at once, free-for-all and
  Teams, started by `MatchLauncher` with the opening skipped, sampled every 25ms for eight seconds,
  then ended and scored through `MatchEnd`.
- `ClientPacketFuzzTest` (client): server packets at random into a `TestClient` in a match, while
  its player acts (abilities taken up, clicked off and put away among it, the primary held and let
  go, and what the renderer reads of where an aimed one would go) and frames are flown, a new match
  starting whenever one ends. Nothing it hears may throw (`GameClient.processAll` loses only the
  packet that does).
- `PacketFuzzTest` (common/protocol): any 64 bytes are read as a packet or refused as malformed,
  and a packet read is the same written and read again; signatures over random and tampered bytes.
- `ReplayGuardModelTest` (server): long streams of packet numbers (late, twice, lost, gaps, across
  the 31-bit wrap) against a model of what the window promises.
- `PlacementAgreementTest` (common/model): what the client picks for a trap, a blink or a shove,
  the server takes — on cluttered ground and every map, from where the client is and a step behind.
- `PlayerGridTest` (server, in package `server.game` for `PlayerGrid`): the projectile tick's grid
  shows a shot everyone the roster's furthest reach covers, and a blast everyone in its radius; and it
  keeps a square only while someone stands in it (forty walking six hundred ticks across a big map: a
  square for each one stood in after every tick and no other, everyone still found; it fails at the
  second tick with the forgetting taken out).

To extend one, give its run another action and say what rule it must keep; keep a target under
about ten seconds.

**Effects nothing in the roster has yet** (a stun, a poison, a slam that pushes or pulls) are
pinned with `ProjectileDef`s registered by the test itself, on ids the game doesn't use — see
`TestEffects` at the foot of `OnHitEffectsTest`. Each test file gets its own JVM, so a test-only
registration can't leak into another suite. Bots are walked on a clock of the test's own
(`BotController.tick(now)`, and `stepTick(now)` for the steps that fall due between ticks), so
`BotMovementTest` covers ten seconds of their pace in no time (and that their steps come evenly, not
100 and 200ms apart on the ticks), and
`BotPathingTest` walks them round walls on every map (the maps are its `data`), never past a wall's
corner, in a free-for-all's opening so they hold their fire. `TrapDef.register` is the same door for a trap the
roster hasn't got — a poison short enough for a test to sit through (`TestTraps` in `TrapTest`).
A character the roster doesn't have (one quicker
than any in it) goes through `PacketValidator`'s `characterOf` parameter instead — see
`PacketValidatorTest.aFasterCharacterIsJudgedByItsOwnPace`.

## Mutation testing

Coverage says which lines a test runs, not whether it would notice them wrong. To find what the
suites only walked through, the rules were broken on purpose, one line at a time — a `<` for a
`<=`, an `&&` for an `||`, a `+` for a `-`, a condition turned round, a statement dropped, a
`return false` for a `return true` — and every test that runs the line was run against each: a
change no test fails on is a rule no test holds. Run over the match's rules, the model and the
lobbies (about 3,000 changes), it found 70% caught to begin with and, of the rest, a third to be
real: the suites listed above, and the tests added to the older ones, are what it asked for. The
kinds of thing it found unheld:

- **Edges**: the last millisecond of every wait and the last cell of every reach (the middle of
  each was tested, never its end); row 0 and column 0 of a map, which no map in `worlds/` leaves
  open.
- **What everyone else is told**: that a fence, a trap's victim, a star's jump, a bot at the
  match's start go out to the whole match at all; that a refused request is not relayed as it
  came.
- **Whom a thing spares**: a mine its owner, their team, the shielded, the phased.
- **What happens on a timer by itself**: `GameInstance.start`'s own schedule, a death booking its
  respawn, the matchmaker's pass (each was run by hand in every test).
- **Counts**: a shot's bounces, the items on the ground, a lockout's doubling.
- **Rules about the other mode**: that a casual match moves no rating.

What it leaves standing is of four kinds, none worth a test: a change that changes nothing (a
bound already kept by another check, `<` for `<=` where the two never meet), a guard against what
can't arrive (a NaN heading the wire can't carry is tested all the same; a null world isn't), what
only two threads at once could show, and text for a log.

There is no target for it: it is a way of asking, with a script per session. In outline: JaCoCo's
agent (in Bazel's `remote_java_tools`) on each test's JVM (`--test_arg=--jvm_flag=-javaagent:...`)
for which tests run which lines; one changed line compiled alone with `scalac` against the test's
classpath (a second or so); the result put ahead of the real classes with the launcher's
`--main_advice_classpath=`, and the tests run outside Bazel from a copy of their runfiles. **After
adding a rule and its test, break the rule by hand and see the test fail** — the one-line version
of the same thing, and the project's rule for a bug fix already.

## End to end

`e2e/` plays the game with both ends real: `GameServer` and `GameClient`s, each end on its own
network handlers — the server's `TcpHandler` and `UdpHandler` (signatures, replay windows, rate
limits, who a packet may name) and the client's `ClientTcpHandler` and `ClientUdpHandler` (a session
token taken up as it arrives) — with only the sockets swapped for a network of the test's own. Every
other suite is one end, with the other end's packets made by hand; this is where the two have to
agree.

- **`Loopback`** is that harness. `Loopback(seed, net, byHand) { loop => ... }` keeps what everything
  prints off the test's output and reads stderr after every step. The server's UDP sockets are as
  many wires as it would bind (`GRIDGAME_UDP_THREADS`, or its default for the machine), each with a
  `UdpHandler` of its own: what a client sends arrives on the one its address picks, as Linux shares
  out a port's sockets, and each player's datagrams leave by the one the Outbox picks for them. `NetConditions` is the network:
  `Perfect`, or `Lossy` (latency, jitter that reorders datagrams, a tenth of them lost, a few twice;
  TCP is never lost and keeps its order). `LoopClient` is one player's client with the app's glue
  (ClientMain's, MatchWindow's: the world loaded when the server names it, the answer to a login, the
  lobby closing, the menu's Leave: `leaveByMenu`), driven through the real `GLKeyboardHandler` and the calls
  `GLMouseHandler` makes; `signUp` goes through `AuthService` (bcrypt), `Loopback.logIn` logs any
  number in at once without the hash (`E2EServer.logInWithoutPassword`, as `AuthService.startSession`
  does). `ServerSide.scala` and `ClientSide.scala` are the two packages' insides it needs
  (`E2EServer` in `server.game`, `E2EClient` in `client.game`).
- **`byHand`** (the default): the matches the lobbies launch are begun, not started
  (`MatchLauncher.startMatch`, `startBots`), and the harness runs their clocks — the projectile
  tick every 30ms, the player tick every 200ms, the bots' every 100ms and their steps every 10ms,
  respawns, item batches, the
  cleanup loop — on the test's thread, between the network's deliveries. `openingMs`,
  `itemEveryMs` and `respawnDelayMs` shorten what a test can't sit through. Without it the matches
  run on their own executors, as the real server's do.
- **Strict** (byHand on a perfect network): every packet is delivered at once (TCP's and UDP's each in
  order, interleaved at random, as two sockets are), so a client acts knowing everything the server
  has said — by UDP, everything up to its match's last tick, when the server sends its datagrams.
  Then every request an honest client makes must be taken (`Judge`: each step, a dash's
  and a blink's, a phase and a barrier going up, each shot of every attack, a trap, an item, R; it
  sees what the server sends in answer and what it keeps for the tick's datagrams), and whenever
  nothing is on its way or waiting for a tick's end (after every tick, and every step that left
  nothing waiting) every client must agree with the server about its whole match: where everyone is,
  their health, who is dead, characters and teams, the items on the ground and its own inventory, the
  traps down, its own kills and deaths (`checkAgreement`). On any network nothing may throw on either
  end, nothing may be printed to stderr, the server's own rules hold (health, the map, walkable
  ground, items, traps) and every client's (`checkServer`, `checkClient`). A failure names the seed
  and prints the last of the trace, and the client concerned's own last packets.
- **`Persona`** is an honest player at the keyboard: it walks (mostly at the nearest foe), aims,
  fires and charges, takes Q and E up and casts them with a click or puts them away, bursts, uses
  items, presses R, chats, and with `leaves` leaves. `FuzzRun` seats personas at three tables and
  plays rounds: each table a match of its own every round (a free-for-all, Teams, either with bots,
  or practice) on the maps of the rotation, with characters further round the roster each round, and
  back to the lobby browser between them; on a lossy network it checks what came by TCP once that
  has quietened (`tcpQuiet`: who is dead, the scores, the items, the traps), and the standings at the
  end.

The suites:

- `MatchLifecycleTest` — sign-up to the scoreboard and back: a free-for-all (its ceasefire heard with
  the start), its results saved as the profile shows them, a second match with nothing carried over;
  a Teams match with its wall up on both ends, each team in its half, played at the wall until it
  comes down, scored by team.
- `SessionLifecycleTest` — ranked: a duel found by the matchmaker, played as the characters queued,
  rated, and the rating on each client's scoreboard; leaving a match (Esc, then the menu's Leave
  pressed twice) and losing the
  connection mid-match, the match going on and still scoring them, and logging back in with the
  password into the lobby browser.
- `EndToEndFuzzTest` (strict), `LossyNetworkFuzzTest` and `AwfulNetworkFuzzTest` — `FuzzRun`. The
  last two play over bad networks (`NetConditions.Lossy` and `Awful`) and fail on anything the validator refuses an
  honest player, and on any position (theirs, every other human's) not mended within six seconds of
  hands coming off (design/networking.md, *Bad networks*). A failure names its seed:
  `--test_env=GRIDGAME_E2E_SEED=<seed>` plays it again, and `--test_env=GRIDGAME_E2E_SOAK_SECONDS=600`
  keeps playing new seeds for ten minutes. The rules run on the wall clock, so a seed plays the same
  hands but not always quite the same match.
- `ThreadedMatchFuzzTest` — `FuzzRun` against matches on executors of their own, as the real server
  runs them (not `byHand`): ticks racing the players' requests, the TCP checks looked at again
  until a match caught mid-change has settled, the standings read once it has stopped.
- `RosterSweepTest` (strict) — the whole roster at once, a match on every map: every character's
  primary (charged if it charges), burst, Q and E, cast as a player casts them, each one taken by the
  server. A character whose two ends disagree about an attack fails here by name.
- `MatchServerTest` — matches on match servers (design/networking.md, *Match servers*), over real
  sockets: a central server with a control port, `MatchServer`s dialing it, and clients as the app
  makes them. A match handed out, joined with tickets, walked, fired and chatted in there, scored there
  and kept by the central server, and a second one on the same match server; practice with its bots,
  left to its results; a ranked duel found by the queue and rated; a leaver and a dropped match
  connection out of the match and the lobby; a match server going away and its players back in the
  browser; the central server going away and the match server's match stopped without a result, its slots
  free and its players let go; a match waiting for a match server, and giving up; a match server without the secret never
  registered; a made-up ticket refused; two matches at once on one match server, each its own (its
  players, what they see), one ending as the other plays on; a match waiting for room on a full one;
  a player who left one match for another on the same match server playing on as the first lets its
  players go (it used to end every one of its players' sessions, the new match's too); a draining
  match server handed nothing new and stopping once its match is over. `MatchDirectorTest` (server/,
  in package `server.cluster`) is the central server's side alone, against match servers the test
  scripts over real control links: matches packed onto the fullest with room, one given back handed
  to another first in line, a match waiting for room and taking it as another is released, a
  draining one handed nothing, a match bigger than a whole match server played on an empty one,
  every match of one that goes away lost, a zone server of no slots handed no match; and what a match
  costs in slots. `ZoneServerTest` is the MMO's world on zone servers the same way (a central server
  with a control port, zone servers of no slots and room for a zone, clients as the app makes them):
  the world played there and gone into by a ticket, which is good once, and one nobody gave refused; a
  zone server stopped and its players back in at the hub on another, the chat saying why, never in the
  lobby browser; one player's connection to it dropping alone, back in the same world; the last out
  closing it (`E2EServer.dropConnection` closes a server's side of a player's connection); a zone server
  drained (`drainThenStop`, as its pod is deleted): its zone opened again on the other, both its players
  moved there carrying what they had, standing where they stood, never out of the world nor told the
  connection was lost, and the drained server stopping once its zone has gone; and crossing
  (design/mmo.md, *Crossing*), walking through a gate as a player does: health, effects, items,
  cooldowns, R and the tally carried into the zone across on the other server, standing at the gate's
  pair, and back (what the client shows and what the server keeps, both); refused in a fight and let
  through three seconds after; an arrival safe for two seconds and no longer, or until they act; a shot
  left behind killing, the kill the crosser's where she is now; a full zone refusing at its gate while no
  server has room for another copy of it (seats of the test's own: `central(lingerMs, seats)`); a zone
  opened by its first arrival and closed a linger after its last, the world's lobby kept while it lingers
  with nobody in the world; and copies of a zone (design/mmo.md, *Copies of a zone*): a full hub refusing
  at the door only until a zone server with room registers, a second copy opened there at once and the
  next going into it, and a full hub's second copy opened ahead on the other server, the next two in it,
  nothing of either copy seen in the other, a death in copy two brought back in copy two, and copy two
  closing once empty as copy one plays on. It takes about a minute and a quarter: crossings wait out the
  real three and two seconds.
  `ZoneDirectorTest` (server/, in package `server.cluster`) is the central server's side of the zones,
  against zone servers the test scripts as `MatchDirectorTest` does (its `Scripted` keeps every message
  a server was sent until the test reads it, of whatever kind): which server opens the zone (the most
  room for zones, never one without), the world gone into at another zone's town when a dev tool names one
  (`GRIDGAME_ENTRY_ZONE`, `entryFrom`: a zone of the world, never a building's inside or a hall, else the
  hub), a player told where only once its server expects them, two
  arriving as the zone opens sharing it, an "expect" never answered (refused, the server told to forget
  them), a server failing to open one offered none for a while, a zone server going away (whoever was
  sent there out, whoever was on their way sent to another), going in again and a word about the
  arrival before changing nothing, the last out closing it and a linger, and waiting for a server with
  room; a zone server draining: its zone opened again on the server with room and "move" sent only once
  that copy is open, everyone moved a new arrival there on the cell they stood on carrying what they
  carried, anyone going in meanwhile sent there, the zone left closed at once as its last went
  (whatever its linger), a zone waiting for a server with room to be moved to, one empty closed and one
  not yet open opened elsewhere; copies: copy two opened on another server as copy one passes nine tenths
  of its seats and not at them, copy one filled before anyone goes to copy two, a gate, going in and
  going back in after a lost server each to the fullest copy with a seat, an empty copy closed a linger
  after it emptied but never while it is the one kept ahead, a full hub opening a copy of itself as a
  server with room registers and refusing at the door only with none, a draining server's copy moved into
  another copy with room for everyone in it (their seats kept for them) or into one opened for them, and the copy most
  of one's party is in before the fullest while it has a seat (design/mmo.md, *Parties*); someone away at a tavern's
  bout back in the tavern past `Arena.MostAwayMs` and not before, on a clock of the test's (`ZoneDirector.clock`,
  the system's in the game, moved on a quarter of an hour rather than waited); and
  crossing: every zone's seats (a setting of them read, or refused) and the world's the central server's
  cap, a crossing expected across the gate
  carrying what it carried and sent there only once expected, two crossing into a zone as it opens, one
  into a zone no server has room for going to the hub carrying what it had and told so, one as the zone
  across loses its server, a kill by a shot left behind going to wherever its maker is now, a full hub
  refusing going in but not someone in the world already, every zone server told which ways are shut as
  that changes, and the last zone to close letting the world's lobby go. `ZoneServerAgonesTest` (server/,
  the same package) is a zone server's word with Agones, against an SDK sidecar of the test's own (HTTP
  on localhost, as `Agones` speaks to it): its `zones` counter put right to `--zones` (or, with none
  given, its room for zones taken from it) and kept at the zones it hosts, Allocated while a zone is
  open, a lingering one too, Ready again once it has closed; and its status line naming the zone with its
  players and its own ticks. `ControlLinkTest` (server/, the same package) is the link itself over real TLS: frames sent at
  once from many threads and from the link's own event loop all taken, in turn, and the link up (a
  frame sent on the loop used to overtake one numbered before it, and the other end closed the link).
  `cluster_smoke` (a binary
  beside it, not a test) plays the same against a running cluster (ops/kubernetes/CLAUDE.md), and
  `load_driver` (another) loads one stage by stage, for measuring what a match server plays at once
  (ops/kubernetes/CLAUDE.md, *How many matches a match server plays*), and with `--mmo` the MMO's
  world: real clients pressing its button, walking out from the hub and fighting there
  (ops/kubernetes/CLAUDE.md, *The MMO's world, from real clients*); with `--mmo --cross`, walking
  gate to gate through three zones, timing each crossing and comparing what each carried with what it
  arrived with (*Crossing, from real clients*); with `--mmo --in=<zones>`, players placed in those zones
  (walked there from the hub through the gates) and fighting round each region's middle, a stage's line
  zone by zone (*Zones on servers of their own*).
- `RealNetworkTest` — what the loopback leaves out: a server listening on loopback (TLS, length
  framing, UDP on the same port, its matches on their own clocks) and clients connecting as the app
  does (`NetworkThread`, the identity pinned, heartbeats). Two sign up, meet, see each other walk and
  fire, and see the standings; and two go into the MMO's world, on its own clocks, played on the zone
  server the server starts inside itself (`E2EServer.world`) and entered there by a ticket: put in each
  other's sight (`E2EServer.putDown`), each is told who the other is and sees them walk; one put
  down a region away, neither is told of the other, and the walker's steps are nothing to them; back
  beside each other they are in sight again; one walks through the Citadel's north gate into the
  Wildwood and back, seen to go by the other and standing at each gate's arrival, back in the same hub;
  and the last to leave closes it. And one meets the world's mobs (design/mmo.md, *Mobs*): put down
  24 cells from a camp of the Citadel's rats she is told of each as what it is and sees them stroll;
  one, a blow from dead, shot from out of their reach is dead on her screen and no kill of hers; put
  down among them she is bitten to death, the death hers under the rat's name, and comes back in the
  Citadel (`E2EServer.mobsNear`, `campsAwake`).

The suites that start real servers bind what they can on port 0 and ask what it took (a control port,
`MatchDirector.boundPort`; a match or zone server, `MatchServer.gamePort`; the sockets alone,
`ServerNetwork.boundPort`). The central server has to be told its port before it starts, so its
clients can find it: that comes from `FreePort` (in `e2e_kit`), a number the system gives TCP that no
UDP socket holds, the next tried if one does (`FreePortTest`). Under Bazel's parallel JVMs a client's
or another server's UDP socket sometimes held the first, and the server's test failed binding it.
**And a number nothing holds on the loopback address by itself**, TCP or UDP, which is where the suites'
clients dial: the system picks the number for a socket on every address, and a Mac hands that one a number
something else listens on at `127.0.0.1` alone (the two don't clash). A test's central server was given
62393, which Docker held there for a kind cluster's API server, and its client reached Docker's TLS:
"timed out waiting for …'s sign-up", once in a few runs of `zone_server_test` (2026-12-11). `FreePort` now
binds the number on `127.0.0.1` too, sharing nothing, and passes over one it can't
(`aNumberSomethingListensOnAtLoopbackAloneIsPassedOver`, which fails with that taken out).
**The same goes for a port bound at 0**: the number the system picks for a socket on every address may be
one another process holds at loopback, so what a suite's own servers and clients then dial at `127.0.0.1`
takes its number from `FreePort` too: the central server's control port and a match or zone server's own
port, in `MatchServerTest` and `ZoneServerTest` (a control port given 49210, where another session's local
server listened, had its zone server answered "HTTP/1.1 400 Bad Request" and "timed out waiting for the
zone server to register", once in a whole run, 2026-12-11). **The server's own suites the same**
(`FreePort` is a library of its own, `//src/test/scala/com/gridgame/e2e:free_port`, which they depend on):
the control ports of `MatchDirectorTest`, `ZoneDirectorTest` and `ZoneServerAgonesTest`, and that last
one's sidecar, each bound on every address and dialed at loopback. `ControlLinkTest` binds its listener at
`127.0.0.1` itself with port 0, which is a number free where it is dialed, and needs none of it. **Not
mended**: the zone server a `GameServer` starts inside itself on a port the system picks
(`startOwnZoneServer`: the game's own, right on Linux, where a number something listens on at any address
is never picked for a socket on every address, which is where servers are run; on a Mac beside something
listening at loopback, `--zone-port` names one. Read from the two systems' rules for a bind, not run on
Linux). A suite that times out on a registration or a
sign-up: look first at what else listens at that number (`lsof -nP -iTCP:<port>`).

What it has found, each fixed and pinned by a test of its own: a KILL, by TCP, overtook the tick's
datagram with the victim's last step, which the clients then dropped as older, and the body lay a step
short of where it fell (the KILL says where now: `CombatTest`, `GameClientMatchTest`); the opening was announced at the
match's first tick, so a shot or a cast in its first 30ms was refused and its cooldown spent
(`LobbyFlowTest.theOpeningIsAnnouncedBefore…`); a blink that reached one diagonal cell past a wall's
corner landed there, which the server refuses as a step (`TeleportTest`, `PlacementAgreementTest`); a
dash's landing, which comes after its phase (long after, when a frame hitched), was judged as a step
past a corner and refused, holding the player where the dash had got to (`PacketValidatorTest`);
a trap thrown onto a cell another trap lay on was sent, refused and its cast spent
(`GameClientTrapTest`); and a player a fence went up on had every update from that cell refused as a
step onto the fence (`PacketValidatorTest`).

What the judge doesn't hold against the rules: a trap refused because someone else's landed there
after it was thrown, and a step refused for a fence someone put up in the same moment (races the
client couldn't have seen; the stepper has `Judge.RaceSettleMs` to be put back in line), a cast whose projectiles the test's own
process stalled past the server's window for a cast (`PacketValidator.castWindowMs`), as a GC pause on
a real server would, and a fence the server hands back (the client lets the server judge
where a fence may go, unlike a star or a trap, so one aimed at a wall or out of reach is refused and
given back: `Loopback.FenceHandedBack`). Each is counted in the tally.

What it showed and was then made tolerant of (design/networking.md, *Bad networks*): steps bunched by
jitter refused as a speed hack, positions that went only by datagram and were never said again (a
stopped player a step back on the server, a dash's lost landing leaving its player over what it
crossed), and a client sending where it was before the server had said where it put it. What it
leaves as it is: an item used as its player died, before their client heard, is ignored by the server
without a word, so the two inventories differ until the respawn empties both.

To extend it: a new request a client can make gets a `Judge` (what the server says when it takes it
and when it doesn't); a new part of the match a client keeps gets a line in `checkAgreement`; a new
thing a player can do gets a branch in `Persona.attack`. Keep a target under about ten seconds:
`RosterSweepTest` and the fuzz tests are the longest, and Bazel runs them side by side. Check a change
to them with `bazel test //src/test/scala/com/gridgame/e2e:all --runs_per_test=6`: the rules run on
the wall clock, and copies running side by side stall one another, which is how a dash's late
landing was found — a test that only passes on an idle machine will fail on a busy one.

When a test fixes a bug, check it fails with the bug put back.
