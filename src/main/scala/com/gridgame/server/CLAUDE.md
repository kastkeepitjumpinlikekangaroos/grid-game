# server

The game server: logins, lobbies, matchmaking, and the matches themselves, over TLS TCP and signed
UDP (Netty). Every package is a Bazel library and depends only on the ones above it (BUILD.bazel
here):

```
net      sockets, TLS, sessions, replay and rate limits, the Outbox everything is sent through
account  logins, profiles, the leaderboard (AuthDatabase: SQLite)          (net)
game     one running match                                                 (net)
bots     the bots playing in a match                                       (game)
lobby    lobbies, the ranked queue, starting a match                       (game, bots)
cluster  matches on match servers, the MMO's zones on zone servers        (lobby, game, bots)
.        GameServer, ChatRelay, MatchEnd, ProblemReports, ServerMain       (all of them)
```

Lower layers reach the ones above them only through small traits they own: `PacketRouter` (what
net hands a checked packet to), `MatchHost` (what a match needs of the server), `MatchBots` (a
match's bots, a lobby's on a clock of their own and a zone's own on its mobs' clock, told of every blow
that lands), `LobbyHost` (what the lobbies need), `RemoteMatches` (where a lobby's match is played
when not here), `WorldZones` (where the MMO's world is played: its zones), `DirectorHost` (what the
match servers' director needs), `ZoneHost` (what the zones' director needs). `GameServer` implements
them, but `RemoteMatches`, which `MatchDirector` does, and `WorldZones`, which `ZoneDirector` does; a
match server (`MatchServer`) implements `PacketRouter` and `LobbyHost` of its own.

## The parts

- **net/** — `ServerNetwork` (the sockets: TLS + length framing + `TcpHandler` per connection; a
  connection that hasn't logged in within 15s is closed; UDP on several sockets sharing the port, a
  thread and a `UdpHandler` each, on Linux's own transport (epoll) where it can be had:
  `GRIDGAME_UDP_THREADS`, by default half the cores and four at most, design/networking.md, *Several
  sockets, a thread each*; made by `ServerNetwork.bindUdpSockets`, which the benches bind too, so
  they measure the server's own), `Sessions` (tokens, renewed
  an hour in rather than ended — design/networking.md, layer 8 — the channel and address each logged
  in on, the refresh-token family its login belongs to and whether the exchange that started it is
  confirmed yet (`heardFrom`), telling a session the server ends why (SESSION_END), auth failures;
  its locks are striped, as a lock per player was kept after they left),
  `ReplayGuard` (packet numbering), `RateLimiter`, `TlsProvider` (the server's TLS identity, made
  once and kept beside the account database as `server_identity.p12`, so its players' clients can
  pin it: design/networking.md, layer 1), and `Outbox`, through which every
  packet the server sends goes: over the transport its type names, signed with the player's token,
  by TCP a frame a packet and by UDP a batch a datagram (`sendBatch`), each player's by one of the UDP
  sockets, always the same (`socketOf`); a tick's datagrams only noted by the tick, handed to the
  socket's thread a megabyte at a time as they are noted and the rest when it flushes (`flushUdp`),
  and signed and written there, and counted in the metrics once a slab is sent, not a datagram at a time
  (common/observability/CLAUDE.md); dropped and counted rather than kept once more is waiting on a socket
  than its thread is getting through (`UdpNotedBytes`, `UdpBacklogBytes`: design/networking.md, *One
  datagram a tick*). One given nowhere to send (`sendsNowhere`: the world bench's `--send=none`, never a
  server's) signs and writes nothing, and counts what it would have sent. `UdpBatches` is what each
  player of a match is to be sent by datagram, kept until the match's tick ends and sent then, one
  signed datagram a player (design/networking.md, *One datagram a tick*).
  `UploadReceiver` is what a connection becomes once it is given over to a problem report's upload
  (`takeOver`, below): exactly the report's bytes, raw, into a file with a running CRC-32, a 30s read
  timeout and a 10-minute deadline; `TcpHandler.Upload` marks such a connection, so the login
  deadline leaves it be.
- **account/** — `AuthService` (log in or sign up, log in again with a refresh token, log out; a
  good login gets its session's token, then its refresh token, before the answer), `RefreshTokens`
  (staying logged in: a month from the password, exchanged on every use, a copy that comes back
  ending its family; their table, of hashes only, is in `AuthDatabase` — design/networking.md,
  *Staying logged in*),
  `AccountQueries` (a profile, the leaderboard: ENTRY... END), `AuthDatabase` (every statement
  closed whether or not its query throws; `match_results`, which grows by a row for every player of
  every match, bots included, is only read through its indexes, by player and by match — its scans
  made every profile and leaderboard request slower the longer the server was played on). A finished match is
  saved as a `matches` row and a `match_results` row per player (`MatchRow`): standing, the
  character played (`ClientRegistry.characterOf`, which remembers a leaver's) and whether it was a
  bot. Bots' rows are saved for every match but practice; they belong to no account, so profiles
  and the leaderboard never count them. Rows from before 2026-09-28 have neither a character nor bots.
- **game/** — a match. `GameInstance` holds it — its players (`ClientRegistry`), projectiles
  (`ProjectileManager`, with the tick's `BarrierSnapshot` and `PlayerGrid`), items (`ItemManager`),
  traps (`TrapManager`), kills (`KillTracker`), world, teams, clock and ticks — and what happens in it
  is spread over the traits it is made of, a file each:

  | Trait | What it does |
  |---|---|
  | `Opening` | the first thirty seconds: the Teams wall, the free-for-all ceasefire (design/match-flow.md) |
  | `Broadcasts` | telling everyone in the match: by TCP at once, by UDP kept for the tick's datagram (`datagrams`, sent by `sendDatagrams`) |
  | `PlayerSync` | what everyone is told about a player, and the server moving one (`moveByServer`) |
  | `ProjectileEffects` | what projectiles do: moves, hits, blasts and their effects |
  | `TrapEffects` | traps going off |
  | `Vitals` | burns, poisons and regeneration (every 200ms), and a blood drop run out told to everyone (`ItemEffects.lifeStealWearsOff`) |
  | `ItemEffects` | what the items that do more than their user's own state do (design/combat.md, *Item Types*), for a player's use (`ItemRequests`) and a bot's (`BotItems`) alike: a blood drop's life steal (`startLifeSteal`; `drinkBlood`, which the registry's witness calls for every blow that lands and `Vitals` for a burn's or a poison's bite, healing whoever struck by what they dealt while a drop runs in them, on whatever thread; `lifeStealWearsOff`), a cross's heal (`crossHeal`: everyone within six cells on its user's side, `healsAlongside`, half their health, walking the registry as a trap's blast does; its use told where it was, an ITEM_UPDATE USE) and an arrow loosed from where the server has its user along the heading their client sent (`looseArrow`: `ProjectileType.ITEM_ARROW`, refused as a shot is, the caller giving it back) |
  | `Lives` | deaths scored, and respawns; in a world with gold in it, whoever dies drops all they carry where they fell (`Gold.spillGold`) |
  | `Arrivals` | a world that doesn't end (`persistent`, the MMO's: design/mmo.md): players arriving in it while it runs, put at its hub and sent it as a rejoiner is, or at the gate they come through carrying what they had (`Carried`), or moved with their zone from a server that drained, on the cell they stood on, every arrival safe for two seconds or until they act; where each life in it starts (`worldSpawn`: the region of the last death, apart from everyone awake, measured only against who is near that region) |
  | `Mobs` | the mobs of a world whose map has camps (the MMO's zones: design/mmo.md, *Mobs*): each a `Player` in the registry nobody plays (a mob's character, `CharacterDef.mobs`; a mob's id, `Mob.is`, which is a bot's too), stood at its home in its camp as the world begins (`spawnMobs`, only in a world that doesn't end; the same cells every time); a camp asleep while nobody is within `Mob.WakeCells` of it, its mobs home and whole and nothing done or said about them, **and out of what the match's ticks walk** (`ClientRegistry.sleeps`, back among it as the camp wakes, `wakes`: *Threads and ticks*, below); awake, each strolling about its home, setting upon the nearest player within its `aggroCells` (or, hurt, within `Mob.ProvokedCells`), walking at them at its character's pace (a step straight across the screen two of its intervals, as anyone's: `Movement.intervalsFor`) round what is in the way (`findWay`: breadth first over a window of the ground, its scratch the clock's own), striking with its primary every `attackEveryMs`, setting upon nobody further than `Mob.LeashCells` from its camp's middle and chasing nobody past `Mob.ChaseCells`, then home, mending; never onto a gate's pad or a cell another of its camp stands on; killed, back at its home `Mob.RespawnMs` after (`Lives.respawn`, which asks `mobHome`). All on one clock of the match's (`clocked`: "mobs"), a step as it falls due and a look round every 100ms (**each player against the camps near them alone**: the camps are kept by place, in squares `Mobs.BucketCells` across, and a looker asks the four at the most within a camp's waking of where they stand, which wakes exactly the camps every player against every camp did; and only the camps the look left awake are stepped between looks, `awakeCamps`), and after the mobs, the towns' people, the travellers and the hirelings (`Companions.tickCompanions`), the world's own bots (`botController.onMobsClock`: server/bots `WorldBots`); its state (`MobState`, `MobCamp`) is that clock's alone, and a step is taken under the mob's own lock, since a push or a pull moves it from the projectile tick's thread. `isTeammate` has every two mobs on one side; `Lives.recordKill` scores nothing for a mob killed, tells its death (`mobKilled`), drops its gold where it fell (`Gold.dropGold`), counts a kill toward its killer's quest, and books no respawn; `playerCount` is everyone in the match but its mobs, its towns' people, the travellers and the hirelings walking with someone (`Escorts`, `Hires`) and the world's own bots (`MatchBots.worldBotCount`). Each of the zone's chests has a camp of its own (`standGuard`, from `Chests`, as the world begins and after that only on this clock): what lives where the chest stands, the kind of the map's nearest camp and one more of them than it has (`Chest.guardedLike`), a land's guards of a kind the same mobs every time (made as the first chest they guard is put down, brought back at their new homes when a chest next stands in their land, lying dead meanwhile), homes round the chest and none within `Chest.GuardsClearCells` of it, a camp like the map's while the chest stands (made asleep, as the map's are) and `dismissed` once it is opened: nothing more thought of it, its dead left dead, and dropped from the world's camps at the chests' next look (`dismissGuards`). A zone with the ground for it has a chest in each of its lands at once (`Chests`), so as many camps of guards: one stood takes the place of the camp that guarded its land's last and of no other. The same clock runs in a world with a chest and no mobs |
  | `Waves` | an adventure's hall (the MMO's: design/mmo.md, *Adventures*; common/model `Adventure`), a world whose map has `waves`: its zone's mobs down it a wave at a time, of the map's kinds in turn, on the mobs' clock's look (`waveLook`, from `Mobs.tickMobs`): the first `Adventure.FirstWaveMs` after the first player comes in, each so much of its kind's health (`Adventure.sizeOf`) stood across the hall's far end, a camp of its own that marches (`Mobs.standWave`, `MobCamp.marching`: no leash or reach, after the nearest player anywhere in the hall, slowly until `Adventure.MarchCells` off, its dead staying dead, a kind's mobs the same players every wave of it); the next `Adventure.BreatherMs` after one is cleared; every player in the hall dead at once, what is left of it falling where it stands (`Mobs.dismissWave`) and the waves from the first again `Adventure.AgainMs` later; nobody left in the hall, all of it forgotten. Everyone in it told how they stand by TCP (GameEvent.WAVE, `WaveWord`), as each changes and to each arrival (`waveArrives`, from `Arrivals.arrive`). A wave's mob killed drops no gold and counts toward no quest (`Lives.mobKilled`, `Mobs.isMarcher`); a hall has no townsfolk (`Towns.settleTowns`) and no items on its floor (`spawnItemBatch`) |
  | `Crossings` | a zone's gates (the MMO's: design/mmo.md, *Crossing*), given its `ZoneRules` by the zone server: a step the server takes onto a pad from off every pad is the crossing (`StepRequests`), refused while the player is in a fight (`Crossing.FightMs`; a fight of the traveller or any of the hirelings walking with them is theirs: `Escorts`, `Hires`) or the way across is shut (a full zone, none with room to open it), the step put back and the client told why; otherwise what they carry taken (`Carried`: health, effects, items, the validator's attack clocks, the tally, their quest log, their gold, whoever walks with them on an escort, by their health, how long they are drunk for: `Taverns`, whoever walks with them for hire, each in their place: `Hires`, and the pets that follow them, each in its place: `Pets`), out of the world as a leaver, the client told by TCP (CROSSING GOING) and the zone server told; a player moved out with the zone, its server draining (`moveOut`: the same by no gate, no fight holding them, the cut naming this same zone, the zone server told where they stood: design/mmo.md, *A zone server drained*); a kill by a shot of someone who has crossed out is theirs where they are now (`creditKill`) |
  | `Quests` | the quests of a world that doesn't end (the MMO's zones: design/mmo.md, *Quests*): a `QuestLog` a player (common/model, which keeps the rules of one) from their arrival, afresh at the hub or what they carried (`questsArrive`, which also sends their client the whole of it: QUEST LOG, then a STATE each), until they go (`forgetQuestsOf`, from every way out of the registry); a request to take one, hand one in or give one up (`questRequest`, from `QuestRequests`) held to the quest there is, the player alive and standing within `Quest.TalkCells` and the server's slack of its giver where this zone's map stands them (`WorldData.npc`), and their log allowing it, answered with the quest's state or with why not, and written in the journal; a mob's death one more toward its killer's quests that count it (`questKill`, from `Lives.mobKilled`: the last blow's, and only someone in this world), told to them alone by TCP; a quest handed in paying its gold (`QuestDef.reward`, `Gold.earn`); what is carried through a gate (`questsCarried`, into `Carried.quests`). An escort (design/mmo.md, *Escorts*) is picked up, not taken (its traveller made to walk with them: `Escorts.escortBegins`; one at a time, `ESCORTING`; refused while anyone in the world has them, `TAKEN`), never handed in, failed (`escortFailed`), called off (`escortTakenFirst`) and done and paid (`escortDelivered`) by `Escorts`, and given up with its traveller gone; a STATE of one walking with them says the id they go by here (`escortIdFor`), and a kill by a traveller counts for their player. No clock and nothing per tick; a match that is no world takes no request and says nothing |
  | `Gold` | the gold of a world that doesn't end (the MMO's zones: design/mmo.md, *Gold*): a purse a player, a number under its own lock, from their arrival, empty at the hub or what they carried (`goldArrives`, which also tells their client what they have: GOLD PURSE, with no news), until they go (`forgetGoldOf`, beside `forgetQuestsOf`); gold earned (`earn`: into the purse and told to its player alone by TCP, all they have, how much is news, what the news is and where, the change and its word under the purse's lock so they go out in the order things happened) by a quest handed in (`Quests`), the chest opened (`Chests`) and gold picked up off the ground; and spent (`pay`: the gold there, the goods given and the gold taken as one step under the purse's lock, and the player told a PURSE that SPENT, what it was and where the seller stands: `Shops`). **Gold on the ground** is a `GoldPile` (its number, its cell, how much, when it fell): a mob's as it dies, where it fell, whoever killed it (`dropGold`, from `Lives.mobKilled`: what its kind is worth, `common/model` `Gold.droppedBy`), and all a player carried as they die, their purse emptied and they told what they dropped (`spillGold`, from `Lives.recordKill`, whatever killed them), both through `layGold`: on the cell or the nearest one anyone can stand on, told to whoever is in sight (GOLD PILE) before it is there to take, the pile that has lain longest going when more than `Gold.MostPiles` lie. `tickGold`, as the projectile tick ends and on its thread (it reads the tick's `PlayerGrid`), gives each pile that has lain `Gold.SettleMs` to the nearest living player within `Gold.PickupCells` of it, never a mob or a lobby's bot nor anyone crossing out (their purse carried already) (the world's own bots take it, carry a purse and drop all of it as they die, as the players they stand in for: `carriesGold`; a quest they act out pays them, `botEarns`), and takes away one that has lain `Gold.LiesMs`; either is told to whoever is in sight (GOLD TAKEN, naming who or nobody; `Nearby` tells piles as it tells items, and has them among what lies on the ground). What it costs goes with the piles lying, never with the players in the zone; nothing with none. What is carried through a gate is the purse (`goldCarried`, into `Carried.gold`); what lies on the ground stays. Nothing falls and nothing is earned in a match that is no world |
  | `Chests` | the zone's chests of gold (design/mmo.md, *The chest*): one at a time, and **in a zone with the ground for it one in each of its lands** (`ChestLand`: a land's spots are the map's that lie in it, `WorldData.chestSpots` by `Chest.landOf`, the land of the map's camp nearest each, as its guards' kind is that camp's; a zone with less than `Chest.GroundAChest` of walkable ground for each such land, which is every zone 720 cells across, or whose camps say no land, or with none, is one land, and has the one chest at any of its spots that every zone had until 2026-12-11), each put down as the world begins (`placeFirstChest`: any spot of its land, a hoard between `Chest.GoldLeast` and `GoldMost`, numbered from one in the world) and, `Chest.AwayMs` after it is opened, by the mobs' clock (`chestLook`, once a second, each land on its own time: a spot of the land other than its last, the same in a land with one, with nobody within `Mob.WakeCells` of it, or it waits; everyone awake against the land's spots, once); guarded by a camp of what lives there, the nearest camp's mob (`Mobs.standGuard`), and opened by a request (`chestRequest`, from `ChestRequests`: GOLD OPEN) held to a chest that stands, by its number, the player alive and within `Chest.OpenCells` and the server's slack of it, and every guard dead: all its gold the opener's (`Gold.earn`), everyone in sight told (GOLD OPENED), its guards dismissed; refused, the player told why and the journal too. Each told to whoever is in sight of it as anything on the ground is (`forEachChestOnTheGround`, which `Nearby` reads; a world not told by range, to a rejoiner: `sendChestTo`), with how many guard it, and again as that changes (`chestGuardChanged`, from a guard's death and its coming back). Where each stands and whether it is there change under `chestLock`, a request's thread and the mobs' clock's alike (a guard comes back under it too, `guardComesBack`), so a chest is opened once and no guard is back in the moment it is |
  | `Escorts` | the travellers of a world that doesn't end walking with whoever is taking them home (the MMO's escorts: design/mmo.md, *Escorts*): each a `Player` in the registry nobody plays, a traveller's id (`Escort.is`, which is a mob's too, and `Escort.whoIs`, which traveller), wearing their look, three times as tough; taken (`escortBegins`, from `Quests`: on the cell their giver waited on), one at a time for a player, and **one player in the whole world at a time for each** (`escortHolderOf`: whoever has them here, or as the central server last said, `ZoneRules.travellerOutWith`; the zone tells it as a take begins and an escort ends, `escortTaken`, `escortOver`, and calls off a take it says lost a race, `escortCalledOff`; who has them and the taking under `escortTakeLock`), everyone in the zone they wait in told at each look whether they are out (`tellTravellersOut`: QUEST AWAY, and to every arrival, `Quests.sendQuestLog`); on the mobs' clock (`tickEscorts`, from `Mobs.tickMobs`), each look: home (in the town of the zone they are taken to, the region named as it is) and the escort done and paid (`escortHome`, `Quests.escortDelivered`), put down beside their player when too far behind or stuck (`catchUp`), and which mob to go after (whatever is after them or their player, `Mobs.forEachMobAfter`, or struck by or striking either lately, `escortSawBlow`, which the registry's witness tells of every blow), within their reach of their player, struck with their look's primary; each step toward that mob or after their player (A* in a `TownWays` box moved to them for each search, capped a search, a step of the clock and a look). How they walk, are put down, strike, fall with their player and come back is `Companions`', which the hirelings share. Killed (`escortFell`, from `Lives.recordKill`): the escort failed, no longer their player's (`Quests.escortFailed`), lying a moment, gone, and free at once for whoever reaches where they waited; their player dying (`escortFallsWith`): down, and back beside them as they come back (`escortBackWith`, from `Lives.respawn`, which puts them where `escortHomeFor` says). Carried through a gate by their health (`escortCarried`, `Carried.escort`; `escortArrives` beside an arrival), and a fight of theirs their player's at a pad (`escortInAFight`); gone with a player who leaves or crosses (`dismissEscortOf`, from `ClientHandler.removePlayer`). Their two tables (by player, by id) are anyone's; the rest the clock's. A step of theirs, or their being put down, is told under their own lock, as their going is (`dismiss`): a step on the clock as their player leaves on another thread is told before the PLAYER_LEAVE or not at all, never numbered after it, where it would bring them back on whoever's screen it reached (a zone's client fences a leave by its number alone, `InSight.heardLeftTheWorld`) until `Sight.SilentMs` of silence put them out of sight. `isTeammate`, asked as whose blow on whom, has a mob's blow land on them and any player's but their own player's, and theirs on no one but a mob (`escortsEver` asks it in a world with neither mobs nor towns); struck in a town, they are a player whose peace was broken (`Towns.blowLanded`); `playerCount` leaves them out; `Mobs.think` has the mobs set upon them; a traveller's last blow is their player's kill (`Lives.mobKilled`) |
  | `Hires` | the hirelings of a world that doesn't end (the MMO's: design/mmo.md, *Hirelings*; common/model `Hireling`): any of a town's people hired for gold by whoever stands within a talk of them, **up to `Hireling.MostAtOnce` (six) at once, a `Party`**, each in a place of their own (`hireRequest`, from `ChestRequests`: GOLD HIRE, held to one of this zone's town's people, alive and within a talk and the server's slack, the price the one shown, the town not after the player, a place in their party nobody has under `hireLock`, and the gold in their purse; `Gold.payFor` taking the gold and making the hireling as one step), the purse's word (a PURSE that HIRED) and the hireling's (GOLD HIRELING, naming their place) to the hirer, `gridgame.hires` counting it; **the townsperson's place taken by another of the town at their home** at the town's next look (`Towns.hiredAway`); refused, told why (HIRE_REFUSED, `ShopRefusal`: PARTY_FULL and WANTED among them) and the journal. A world's own bot hires by `botHires` (server/bots `WorldBots`), judged the same way (`hire`, which the client's request goes through too), its refusal the journal's alone and nobody told; `partySize`, how many walk with someone, allocating nothing. Each hireling is a `Player` in the registry nobody plays, a hireling's id (`Hireling.is`, a mob's too), wearing the townsperson's look and **fighting as a player of it does** (as tough, `Hireling.healthOf`; their primary every `Hireling.AttackEveryMs`, a player's half second; after anyone at the look's own walk, `HireState.stepPace`, following at a traveller's), walking and striking as a traveller does (`Companions`); on the mobs' clock (`tickHires`, from `Companions.tickCompanions`), each look: the hour up (EXPIRED), and whom to go after, the nearest within their reach of their hirer of a mob in a fight with them or their hirer (as a traveller's) or that struck any of the party (`Party.sawMob`), and **a player (or another player's hireling) who struck their hirer or any of the party or whom their hirer struck within `Hireling.FoeMs`** (`hireSawBlow`, which the registry's witness tells of every blow, any thread: `Party.foes`, the whole party's, a concurrent map, its old quarrels forgotten on the look; their own blows keep none going). `isTeammate`, asked as whose blow on whom, has theirs land on the world's mobs and on whoever is in a fight with them (`hireMayStrike`) and on nobody else, and anyone's on them but their hirer's, a town's people's and a traveller's; **a blow of theirs is their hirer's** to a town (`Towns.blowLanded`: a fight they keep up there breaks its peace for their hirer; one on them breaks it unless their hirer is wanted), to the tally (`Lives.recordKill`: a kill of theirs is their hirer's, a mob toward their hirer's quests) and to the world's bots (`WorldBots.sawBlow`). Killed (`hireFell`), that hire is over (FELL), their place free at once, they lie a moment and are gone; their hirer dying, the whole party falls with them and comes back with them (`hireFallsWith`, `hireBackWith`, `hireHomeFor`); let go by place (GOLD DISMISS: DISMISSED; a place no party has refused); carried through a gate or a door (`hiresCarried`: `Carried.hires`, each a `CarriedHire`, their place, look, time left and health; `hireArrives` into the places they had, and `tellHireOnArrival` telling the hirer every place as it stands there, SYNC, nobody in an empty one), a fight of any of them their hirer's at a pad (`partyInAFight`); gone with a hirer who leaves or crosses (`dismissHireOf`, from `ClientHandler.removePlayer`, which drops their party). `playerCount` leaves them out; `Mobs.think` has the mobs set upon them; the clock's look dismisses one whose party is no longer their hirer's. Their two tables (parties by hirer, hirelings by id), a party's places and its `foes` are anyone's (a place taken under `hireLock`, given up by a compare-and-set); the rest the clock's |
  | `Companions` | how someone nobody plays walks with a player of the world and fights beside them, the travellers on an escort (`Escorts`) and the hirelings (`Hires`) alike (each a `Companion`: `EscortState`, `HireState`): following within `Escort.FollowCells` at their own pace (`Companion.stepPace`: a traveller's `Escort.Pace`, a hireling's after anyone their look's own walk) round what is between (A* in one `TownWays` box moved to whoever searches, its cells capped a search, a step of the clock and a look for all of a world's companions together: `Companions.SearchCells`, `LookBudget`, `StepBudget`), put down beside their player when far behind or stuck (`catchUp`), going after whomever their own rules found (`engage`: the nearest, another only a good deal nearer, the first blow a moment after they turn), struck at with their look's primary aimed where it is going (`companionStrike`), **never onto or put down on a cell another of their player's companions stands on** (`fellowOn`: `Hires.hireStandsOn`, `Escorts.escortStandsOn`, allocating nothing; a fellow in the way waited out, the way kept, and within `Companions.FellowWaitCells` of their player no way round looked for), falling with their player and back with them (`fallWith`, `backWith`, `companionHome`), and out of the world once, under their own lock (`companionGone`), a step of theirs told under it too. `tickCompanions`, from `Mobs.tickMobs`, runs the travellers' turn and then the hirelings' |
  | `Shops` | a town's shop (the MMO's: design/mmo.md, *Shops*): its keeper, one of the inside's map's people who keeps it (`NpcDef.keepsShop`), selling for gold the items that lie on the ground (common/model `Shop`: what, and for how much). A request (`shopRequest`, from `ChestRequests`: GOLD BUY) is held to an item a shop sells, the player alive and within a talk of a keeper of this zone's and the server's slack (`Shop.keeperNear`), the price the one the player was shown, the gold in their purse and room in their inventory; bought, the gold taken and the item given as one step (`Gold.pay`, inside it `ItemManager.giveIfRoom` under the inventory's lock, the order its locks are always taken in), the player told their purse (a PURSE that SPENT) and then the item (ITEM_UPDATE INVENTORY), the journal and `gridgame.items.bought` too; refused, told why (BUY_REFUSED, `ShopRefusal`) and the journal. No clock and nothing per tick; a match that is no world takes no request and says nothing. A building's inside (`insideABuilding`: its one region named as a building is) spawns no items on its floor, and no fence goes up on or beside a gate's pad or a door (`ItemRequests.placeFence`, `Crossing.FenceClearCells`) |
  | `Taverns` | a town's tavern (the MMO's: design/mmo.md, *Taverns*): its barkeep, one of the inside's map's people who keeps it (`NpcDef.keepsTavern`), pouring a beer drunk there and then (common/model `Tavern`: what, for how much, how drunk and for how long). A request (`drinkRequest`, from `ChestRequests`: GOLD DRINK) is held to a drink a tavern pours, the player alive and within a talk of a barkeep of this zone's and the server's slack (`Tavern.barkeepNear`), the price the one the player was shown, fewer than `Tavern.MostDrinks` in them, and the gold in their purse; poured, the gold taken and the drink put in them as one step (`Gold.payFor`, inside it `pour` under the drinkers' map's own lock for them), the drinker told their purse (a PURSE that DRANK, with how long they are drunk for now), everyone in sight a DRANK (`Nearby`, the drinker too wherever they are), and how drunk they are as that changes (`tellDrunk`: their state broadcast and to them by TCP), the journal and `gridgame.drinks.poured` too; refused, told why (DRINK_REFUSED, `ShopRefusal`, `HAD_ENOUGH` among them) and the journal. **How drunk** is a time a player (when they are sober again, and the level everyone was last told), read by every update about them (`drunkLevel`, `PlayerSync.playerFlags2`), worn off on the player tick (`wearOff`, from `Vitals`: nothing while nobody has drunk), taken away at a death (`soberUp`, from `Lives.recordKill`), carried through a gate or a door (`drunkMsLeft` into `Carried.drunkMs`, `drunkArrives` from `Arrivals.arrive`) and forgotten leaving (`forgetDrinksOf`). Nothing else reads it: drunk is something to see. No clock of its own; a match that is no world takes no request and says nothing |
  | `Towns` | the towns of a world that doesn't end and the peace they keep (the MMO's zones: design/mmo.md, *Townsfolk*): each of the map's regions a town, `Townsfolk.ToATown` people stood in it as the world begins (`settleTowns`: a `Player` each nobody plays, a townsperson's id, `Townsfolk.is`, which is a mob's too, wearing one of the town's looks, `Townsfolk.looksIn`, twice as tough; on open ground spread over the town, the same cells and looks every time); a town asleep while nobody is within its bounds and `Townsfolk.WakePastEdgeCells` of it, its people home and whole and out of what the match's ticks walk, as a camp's mobs are (`ClientRegistry.sleeps`); awake, each strolling about its home in the town, round its buildings (`TownWays`: A* over a box of the town and its reach, its scratch the clock's own, each search's cells and a look's capped). **The peace**: every blow that lands in the match is told to `blowLanded` (`ClientRegistry.struck`, which every place a blow lands calls, on whatever thread, and `Vitals` for a burn's or a poison's bite): whoever does damage to another player (or to someone else's traveller: `Escorts`) while either stands in a town is wanted for `Townsfolk.WantedMs` from the last such blow, unless the one struck is wanted already; a concurrent map of who is wanted until when, the one thing here anyone's thread reads and writes; told as a flag on the player (`PlayerSync.playerFlags2`: `Townsfolk.WantedFlag`), to them by TCP as it turns on and off; forgiven as the time runs out (on the look), pardoned at death (`Lives.recordKill`), forgotten leaving (`forgetWantedOf`). Every one of a town's people goes after the nearest wanted within its reach (its bounds and `Townsfolk.LeashCells`), at `RushPace` times its look's pace (a step straight across the screen two of its intervals, as anyone's), striking with the look's primary every `AttackEveryMs`, aimed where they will be; `isTeammate` has a town's people on everyone's side but the wanted's. Killed, one scores nothing, drops nothing and is back at its home `Townsfolk.RespawnMs` after (`Lives.respawn` asks `folkHome`). Run on the mobs' clock (`Mobs.tickMobs` calls `tickTowns`), which a world with a town has. `townsfolk` (true but on a server told `GRIDGAME_TOWNSFOLK=off`, and the world bench's) leaves a world's towns empty. **A building's inside is a town too** (design/mmo.md, *Buildings*): its one region, named as the building is, is a room (`Townsfolk.isInside`), whose people are its kind's (`Townsfolk.looksIn`), as many as `Townsfolk.peopleIn` says, one to every `Towns.CellsEachInside` cells of open floor at the most, living anywhere on its floor rather than `HomesInsideCells` in from its edge |
  | `Arenas` | a tavern's pit, the zone's side (the MMO's: design/mmo.md, *The tavern's pit*; common/model `Arena`): a request (`arenaRequest`, from `ClientHandler`: ARENA, held to the player standing in a tavern, `tavernHere`, alive and not crossing) has any stake or gold behind odds taken out of the purse at once (`Gold.payFor`: a PURSE that STAKED) and is sent on to the central server, which keeps the pit (`ZoneRules.arena`; with no central server to send it to, refused and every coin back); the pit as the central server last said (`arenaView`, an `ArenaView`), told to everyone in the tavern as it changes (`tellArena`: STATE, a SEAT a seat, an OFFER_STATE an offer, a BET a bet, END) and to each arrival (`arenaArrives`); the book's word to one of its players and the gold it pays (`arenaWord`: a PURSE from the BOOK, then WORD); and a player taken out of the tavern to a bout, to fight or to watch it (`toArena`: as through a door, what they carry handed to the central server, CROSSING TO_THE_ARENA, `ZoneRules.arenaGone`; one dead waits to be back, `Arenas.Later`). Nothing per tick but a look at the pit's sweep with the zone's cleanup; a match that is no world takes no request |
  | `Watchers` | whoever watches the match and isn't in it (a tavern's pit's bout watched from its tavern: design/mmo.md, *The tavern's pit*): a session of the match server's, its channels, no `Player` in the registry (`admitWatcher`: MATCH_INFO, WORLD_INFO, everyone as a rejoiner is told them with their kills and deaths so far, the items, the traps, the tiles changed, the opening, the time), told everything the players are (`Broadcasts` and the tick's datagrams take them in), struck, counted and scored by nothing; gone by `unwatch` |
  | `Pets` | the pets of a world that doesn't end (the MMO's: design/mmo.md, *Pets*; common/model `Pet`): nothing to the game, no `Player` of the registry, only who has which, a pet's id a place, up to `Pet.MostAtOnce` (three), in a concurrent map whose arrays are replaced, never changed, so any thread reads one whole (`petsOf`). A request (`petRequest`, from `ChestRequests`: GOLD ADOPT, LET_GO): an adoption held to a pet there is, the player alive and within a talk of a keeper of this zone's shop and the server's slack (`Shop.keeperNear`), the pet that keeper's shop sells (`Pet.soldBy`: each town's its own), the price the one shown, a place free (`PETS_FULL`) and the gold, the gold and the place taken as one step (`Gold.payFor`, inside it `petLock`); the purse's word (a PURSE that ADOPTED) and the pets' (GOLD PETS, `ADOPTED`, to whoever is in sight and the owner wherever they are: `Nearby.tell`), the journal and `gridgame.pets.adopted`; refused, ADOPT_REFUSED and the journal. Let go from anywhere by place (PETS, `LET_GO`; an empty place answered with a SYNC to them alone, one there is none of refused, nothing said). **Told with who someone is**: `Nearby` asks `petsSaid` (a SYNC, or nothing for nobody's) wherever it introduces a player and says them again. Kept through a death; carried through a gate or a door (`petsCarried` into `Carried.pets`, `petsArrive` before anyone is told who they are, `tellPetsOnArrival` after the world is sent: a SYNC to the owner, nobody too); forgotten leaving (`forgetPetsOf`) and as the world stops. `givePets` is the world's own bots' (`WorldBots.petsOf`: one in three, by its id) and the tests'. No clock, nothing per tick |
  | `Fellows` | the parties of players of a world that doesn't end, the zone's side (the MMO's: design/mmo.md, *Parties*; common/model `Parties`): the party table is the central server's, which the zone server holds as it was last told (`ZoneRules.partyOf`, `anyParty`); **fellows are one side** (`areFellows`, asked first by `isTeammate` of every blow, a volatile read and one map lookup, nothing for a world nobody is in a party in; `sideOf`, whose side a hireling or a traveller is on, their player's), a cross heals them (`ItemEffects.healsAlongside`) and a fight of one is every one's hirelings' (`Hires.hireSawBlow`: `fellowsQuarrelWith`, `fellowsSawMob`); a request (`partyRequest`, from `ClientHandler`: PARTY) held to what the zone can see (someone it has who plays a player, not the asker, within `Parties.AskCells` and its slack, none of the asker's already, the asker leading theirs and it not full) and sent on (`ZoneRules.party`; with none to send it to, refused NOT_HERE); **a world's own bot asked says no** two to six seconds on, on the mobs' clock (`tickFellows`, from `Companions.tickCompanions`), nothing sent on; the party told to a member (`tellParty`: a MEMBER each, then END) as it changes (cluster/ZoneHosting) and as they arrive (`partyArrives`, from `Arrivals.arrive`); the central server's notice to one (`partyWord`). Nothing per tick but the bots' answers' look |

  `Nearby` is who is told what in a world told by range (`GameInstance.nearby`, set by
  `tellOnlyWhoIsNear`; null in a match: design/mmo.md, *Told only what is near*). Every broadcast of
  such a world is handed to it with where it happened (`Broadcasts` calls `Nearby.tell`), and as the
  projectile tick ends its `pass` gives each to whoever is in sight of it (sight cells:
  common/model `Sight`), by either transport, after telling each player whose cell changed what
  came into their sight (who stands there, the items, traps, changed tiles and gold lying there, and the
  zone's chest of gold if it stands there) and each player's watchers who came into theirs or went out of it. It keeps
  nothing of what any player knows. It also tells a plain step as a `PLAYER_STEP`'s eleven bytes
  (`stepOrState`, naming the player by `aliasOf`), and counts what it said and to how many
  (`saidCount`, `toldCount`: the world bench reads them). `ProjectileEffects` tells such a world
  where a shot flying straight is every third tick (`MoveToldEvery`).

  **The pass is in two halves** (plans/mmo-scale-2-relays.md, *The cut*). `Nearby` is the world's:
  on the tick's thread it reads the world, makes every packet (numbered in the order it always was)
  and writes what each step of the pass says, in order, on the tick's `Tape` — a listener `Turned`
  into another cell or `Left`, a packet `ToPlayer`, who and how someone is to whoever their step
  brought them into sight of (`Introduce`), that they went out of sight (`Gone`), and everything
  said in a cell (`ToCell`). `Listeners` is a half of the listeners: one for each UDP socket, with
  that socket's players (`Outbox.socketOf`), each playing every tick's whole tape as a task of its
  socket's event loop — which of its players hear each entry, kept for their datagram or written by
  TCP, then sent, looking only in the cells round each entry that have any of its own players (a bit
  a cell, kept as its players turn: in a fight spread evenly most of a half's cells round anything are
  empty) — so a player's handing out, signing and writing are on one thread and the tick
  does none of it (`Nearby.HandOut`, `GRIDGAME_HAND_OUT`: `beside` plays each half on a thread beside
  its socket's instead, `hand-out-N`, the process's and shared by every world, which measured within a
  step of the sockets' everywhere; `tick` puts it back on the tick's thread, one half; and the world
  bench's `none`, `HandOut.Nowhere`, which no server can be told, plays no half at all: each tape let go
  of as written, what the world's server costs alone, its telling elsewhere). Everyone is sent byte for byte what one pass sent them before it was cut: the world
  keeps its own table of who listens where only to know whether anyone is to be told a join, a
  state or a going, which it makes only then, and a half numbers nothing. A half keeps nothing of
  the world's and reads none of it but the tape, whose bytes never change once made; a tape is
  written again only once every half has played it (`Tape.done`), so the next tick may begin while a
  half is still handing out the last. A half more than `Listeners.MaxBehind` ticks behind plays a
  tick keeping only its listeners' cells and what goes by TCP, its datagrams dropped and counted
  (`Outbox.countDropped`): played whole, ticks queued behind a thread that can't keep up without
  end. The tape is what a relay would be sent over a link (plan 2's phase 2: not built).

  What its players send it is `ClientHandler`'s to judge, against `PacketValidator` (movement,
  casts, sequence numbers), also a trait per kind of request: `JoinRequests` (a rejoin, and a
  match server admitting a player: nobody joins a match they were not seated in), `StepRequests`
  (positions, phases, barriers), `ShotRequests`, `TrapRequests`, `ItemRequests`,
  `CooldownResetRequests` (R, on a minute of its own from the match's start, but ready at once in
  practice: design/characters.md), `QuestRequests` (the MMO's quests, handed to the match's `Quests`:
  design/mmo.md), `ChestRequests` (opening the MMO's chest, handed to its `Chests`, buying at a town's
  shop, handed to its `Shops`, a drink at its tavern, handed to its `Taverns`, hiring one of a town's people
  or letting them go, handed to its `Hires`, and adopting a pet at a shop or letting one go, handed to its `Pets`).

  Every match has an id of its own (`GameInstance.matchId`, a UUID: lobby ids are used again), which
  its players are told as it begins (GAME_EVENT MATCH_INFO, after GAME_STARTING and before
  WORLD_INFO, from `MatchLauncher`) and again by any join (`JoinRequests`, first of all it is sent).
  A client names the match a problem report is about by it. And every match keeps a `MatchJournal`:
  what the server saw and decided in it, a line at a time, timed from its start, for a report about
  it to be kept with — the match and everyone in it as it begins, joins, rejoins, leaves and lost
  connections, every request refused with why and the numbers that say so (a step's cells and
  the movement credit it had, a shot's attack and how soon it came, R's time left, a trap's or a star's reason; the
  validator writes its own, through the journal ClientHandler hands it), the corrections sent after
  refused steps, deaths (by whom, with what, where) and respawns, errors caught in the match's ticks
  and the bots', and the end with its standings. A line is made only when something happens, never
  per tick; a refusal's text only when it is written. Bounded: its first 500 lines (the start) and
  its last 19,500, and a player's refusals 20 a second, the rest counted in a line (a client
  flooding the server can't push the start out). `GameServer` keeps a finished match's journal for
  half an hour, fifty at most (`MatchJournals`).
- **bots/** — `BotController` (one match's bots, on a 100ms tick of their own, and their steps
  taken as they fall due between the ticks, every 10ms: `stepTick`), in traits:
  `BotTargeting`, `BotNavigation` (where each step goes: a bot's role-driven spacing, the way round
  walls, a clear shot; design/characters.md), `BotPaths` (the searches it steps by: A* to a cell, a
  short breadth-first look round the bot, on scratch arrays the world's size, and who stands where
  this tick), `BotItems`, `BotCombat`. `BotManager` holds a lobby's bot slots (each a name and a
  random character) until its match starts. Two settings on a `BotController` are a simulation's
  and nothing in the game sets them (`shootCooldownMs`, `swingsAtFullReach`): the balance
  simulator's bots that fire and swing as a player does (scripts/CLAUDE.md, *Balance*).
  `WorldBots` is a zone of the MMO's world's own (design/mmo.md, *Bots*): characters nobody plays who walk
  it as its players do, so a world nobody else is in doesn't feel empty (a `Player` each with a pickable
  character and a name an account could have, `WorldBotNames`, and a world bot's id, `WorldBot.is`). Sixty
  a zone with nobody else in it (thirty while a zone was 720 cells across), one fewer a player, three at the
  least; about the zone as its world begins, coming in through its gates (or the hub's spawn points) and going
  out through them or logging out. **They go where the zone's players are** (`pull`, `humans`: where each
  player stands, noted once a second): with anyone in the zone, the quest one takes next, the part of that
  quest's land it sets out for, its next camp, a place to see and the way it comes in by are each chosen
  leaning toward what is within `PlayerNearCells` (600) of a player, the more the nearer, and one hunting a
  land with nothing near any of them goes on to a quest whose land has (`nextCamp`); with nobody in the zone
  they go where they always went, and none walks at a player or after one. **One told to go goes** (`leave`):
  by the gate nearest by the walk (`nearestExit`: every gate's table of ways is asked for as the zone's bots
  begin, `WorldWays.walk`), mending first if hurt, gone if struck down on the way (never back in its town to
  set out again), and logging out where it stands once it has been about it `LeaveGiveUpMs`. Each acts out the zone's quests (to a giver, out to the land, its camps cleared, the nearer likelier
  but seldom one another bot is at or going to, a camp the first comer's and seen as a player sees it,
  coming up to it, the land wandered between camps now and then, gold picked up, back and paid), now and
  then goes exploring (a few places, the zone's wonders among them), **saves its gold for a hireling** (with the
  price in its purse and fewer than six walking with it, it hires the nearest of its town's people: `hireSomeone`,
  through `Hires.botHires`, a player's rules with no client to tell; as many as a player may, `MostHired`), fights with a
  `BotController` of its own that never runs (`fighter`: `BotCombat`'s primary, Q, E and R, `BotItems`
  but fences, one press at a time and aimed where it saw its target a moment ago: `oneAtATime`, `aim`,
  `seesShotsComing`, whose defaults leave a lobby's bots as they were), **reacts as a player does**
  (nothing while held, a stun among it, and a reaction of its own before it turns on a striker, notices
  someone, aims at something new or comes to after a hold; its moves in a fight held as a key is held,
  dropped when something comes too near), walks at a player's pace (a step straight across the screen two
  intervals, as a player's: `Movement.intervalsFor`) by its own ways (`WorldWays`: from every
  cell the step toward the town, or toward a gate a bot has gone out by, a byte a cell, made once, **and never
  on the mobs' clock**: a table is one walk over all the zone's ground, 14ms for a zone 800 cells a side and a
  quarter of a second for one four times as wide, so each is asked of the process's thread for it
  (`WorldWays.Thread`, `world-ways`; `WorldBots.waysOn`, which a test sets to `WaysAtOnce` or to an executor
  of its own) and looked for at each tick (`WorldWays.Pending`): the zone's bots are about it from the tick
  that finds the town's made, and one going out by a gate whose table isn't made yet goes by the tables there
  are or its own short search, as where a table has no way; a way
  between two cells by the ways toward the source until they meet; the towns' A* box, `TownWays`, for a
  hundred cells or less and in a fight; a longer way by places of its own off the straight line, a leg at a
  time, `pickVia`), keeps out of what a careful player keeps out of (a heavy mob's
  reach, a camp when hurt, a quick mob never walked off, a slow one walked on from on its way to a giver,
  a mob on its own cell stepped off), strikes back at whoever struck it (a player always, another bot only
  one after it: `sawBlow`, from the registry's witness), and one in five sets upon whoever it sees out in
  the wilds; none starts a fight in a town, and none shoots past anyone in the way, in a town or out of
  one (its shots' hit circle and how far they stray: `bystanderInTheWay`), but for its own hireling, whom its
  blows pass through, and the traveller walking with whoever it fights, out in the wilds (the fight is with their player; held for, it followed someone
  on an escort about without a shot), and a mob it holds its fire at for someone beside it is a mob it
  has no shot at, let be after `NoShotMs`. Run on the zone's mobs' clock
  (`onMobsClock`, from `Mobs.tickMobs`), its state that clock's alone; attached by `MatchLauncher.openWorld`
  to a zone with camps while `WorldBots.enabled`,
  which the servers' mains set unless told `GRIDGAME_WORLD_BOTS=off` (a test's server has none unless the
  test says so).
- **lobby/** — `Lobby` (its seats are taken and resized under its lock: a join, a bot, a switch to
  Teams, the match starting; the MMO's world is one lobby, `Lobby.Mmo`, the only one taking players
  while its match runs: `addToWorld`), `LobbyManager` (their CRUD), `LobbyHandler` (lobby actions; the
  MMO's `MMO_JOIN`, which seats the player in the world's lobby, its first player making it (seating
  what the central server takes into the world at once, `WorldZones.worldSeats`), and has the zones'
  director take them in (`launcher.zones`: `WorldZones`), or in again if they are in it already, refused
  if every copy of the hub is full and no zone server has room for another
  (`WorldZones.refusal`: `HUB_FULL`); the world's lobby comes down once nobody is in it and no zone of it
  is open, a lingering one among them (`closeTheWorldIfEmpty`, and `worldZonesClosed`, the director's
  word that its last has closed), all of it one at a time under `worldLock`, which is taken before
  the director's own lock and never after; `worldEntryFailed` and `outOfTheWorld`, the director's word
  that a player couldn't be taken in or is out, which leaves be a player it has sent in again since:
  design/mmo.md, *Going in, and leaving*),
  `RankedQueue` (matchmaking for every ranked mode), `MatchLauncher` (starting a lobby's match the
  same way for a casual lobby, practice and ranked; one that fails to start leaves nothing running, and one
  whose map can't be loaded fails to start (`GameInstance.loadWorld` throws: it used to play an empty world of
  200 by 200 while its clients loaded the real map, `LobbyFlowTest`):
  `start` plays it on a match server when there are any, `remote`, and `launch` here; a zone of the
  MMO's world is opened by `openWorld`, with nobody in it but its own bots (`WorldBots`, while
  `WorldBots.enabled` and its map has camps), and each player put in it by `arrive`, on
  the zone server hosting it, never on the central server: at the hub with GAME_STARTING first, or
  through a gate with what they carry and without it, the same life). A lobby's match
  is its `gameInstance` when played here, or its `remoteMatch` (`RemoteMatch`: remove a player, end it
  now, abandon it) when a match server plays it; the world's lobby has neither (its zones are the
  director's).
- **cluster/** — matches on match servers of their own, and the MMO's zones on zone servers
  (design/networking.md, *Match servers*, *The MMO's zones*; ops/kubernetes). `ControlLink` is the link
  between the central server and a match server (JSON frames over TLS, both ends proving they hold the
  cluster's secret, every frame MAC'd and numbered, and written on the link's own loop in the order it
  was numbered whatever thread sent it: written at once from the loop itself, a frame overtook one
  another thread had numbered before it, and the other end closed the link), `MatchSpec` what crosses it about a match (the
  match handed out, with the slots of a match server's capacity it takes, `slotsFor`; its outcome),
  `ZoneSpec` what crosses it about a zone (open one, or another copy of one, numbered for log and status
  lines, `label`: "citadel#2"; expect a player by an arrival of theirs and a
  ticket, where they come in and what they carry, remove one, a kill of theirs from afar, the ways shut,
  move everyone in it to another copy of it elsewhere, close it; and back: opened or failed, expecting, arrived,
  left, crossing, moving (one of a zone being moved, with the cell they stood on), a kill from afar, closed;
  every message carrying the zone's id, which is how the control port tells it from a match's; what a
  player carries as JSON, `carriedJson` and `carriedFrom`, their quest log among it, each quest as
  its id, its state and its kills, their gold, a number, and whoever walks with them for hire, `hires`: each
  one's place in their party, look, what is left of the hire and their health, read back to six at the most and
  each place once),
  `PartyDirector` the central server's keeper of the parties of players (design/mmo.md, *Parties*; `PartySpec` its
  messages as JSON): every party, its leader and members, each ask standing a minute, asks judged (`request`: ASK,
  ANSWER, LEAVE, PUT_OUT), every zone server told each party as it changes (`party`) and all as one registers
  (`parties`), words to one player through the zones' director (`ZoneDirector.sendToPlayer`), a player out of the world
  out of their party (`ZoneDirector.onOutOfTheWorld`), a member arriving told again (`arrived`), and the fellows of a
  player for the director to place a copy by (`fellowsOf`, a table read without its lock); its lock is taken before the
  zones' director's and never after (`PartyZones` is what it asks of it, a test's own in `PartyDirectorTest`),
  `MatchDirector` the central server's side and its control port (the servers registered with their
  capacity in slots and their room for zones, handing each lobby's match to the fullest with room for
  it, never to one of no slots, a match given back to another, and its players their `MATCH_ASSIGN`
  once it has started; a match's **watchers** (`RemoteMatch.watch`: a ticket of their own, "watch" to its
  server and their `MATCH_ASSIGN` once it says "watching"); every message about a zone handed to the zones'
  director, which it tells as servers register, drain and go, and every message whose kind begins "arena"
  to the pits' director, and "party" to the parties' keeper), `ArenaDirector` the central server's side of the taverns' pits (design/mmo.md,
  *The tavern's pit*; `ArenaSpec` its messages as JSON): a pit a tavern by its name, one challenge at a
  time, its seats, its book (common/model `ArenaBook`), its phases and their deadlines on a look four times
  a second (`tick`), its bout launched as a lobby of the arenas' own (`LobbyManager.createArenaLobby`, its
  fighters on the teams they sat on: `Lobby.fixedTeams`, in the spec) and told as it starts, ends, loses a
  player or is lost by the `DirectorHost`'s calls (`boutStarted`, `boutEnded`, `leftBout`, `boutLost`), its
  fighters and watchers sent out of the tavern and back (`ZoneDirector.sendToArena`, `backFromArena`), the
  book's words and payouts sent to wherever each player is (`ZoneDirector.tellPlayer`); its lock is taken
  before the zones' director's, never after, and the zones' director calls it back only once its own is let
  go (`ZoneHost.zoneOpened`, `arrivedInZone`, through `later`), `ZoneDirector` the central server's side of the zones (`WorldZones`: the
  hub's zone opened on the server with the most room for zones as its first player is on the way, each
  arrival expected there and the player sent there only once its server expects them, a player going
  in again out of where they were first, an arrival or a zone not answered within 30s given up on, a
  zone server going away taking its zones with it, whoever was sent there out of the world and whoever
  was on their way sent to another, an empty zone closed five minutes after its last player went
  (`LingerMs`); **copies of a zone** (design/mmo.md, *Copies of a zone*: a zone open more than once, each
  copy a world of its own on the server with the most room; whoever goes into a zone, going in, through a
  gate or back in after a lost server, sent to the fullest copy of it with a seat, `zoneFor`, or one
  opened for them; while every copy anyone is in is past nine tenths of its seats one more kept open
  ahead; an empty copy closed its linger after it emptied, as the first, but never the one kept ahead:
  `review`, after everything it does and every tick; a copy's seats held against those in it, on their
  way to it, and moving to it, `load`); a zone server draining has its zones moved (`draining`: each given
  its destination, the fullest other copy of it with room for everyone in it or one opened for them on
  the server with the most room, its server told "move" once that is open, each of its players a new
  arrival there on the cell they stood on, "moving", their seats there kept meanwhile, the zone left
  closed at once as its last has gone; nothing new sent to a zone being moved; with no room, it waits for
  a server that has some: design/mmo.md, *A zone server drained*); a crossing a new arrival in a copy of
  the zone across, at the gate across, carrying what they carried, or at the hub if no server has room for
  that zone after all (the client told: CROSSING TO_THE_HUB); a building's inside (a door is a gate:
  design/mmo.md, *Buildings*) opened beside the copy of the town it is entered from, on that copy's
  server whatever its room and taking none of it (`buildingFor`; `Arrival.near`, the server crossed out
  of), never a copy of it kept ahead and never its door shut; an adventure (design/mmo.md, *Adventures*) the
  same but **a copy a party**: the one their party is in with a seat (`AdventureSeats`, a party's six), else an empty
  one there or one opened, never a stranger's (`adventureFor`; `WorldRegistry.isMmoBeyondADoor` for what takes no room); a kill by a shot left behind passed to
  wherever its maker is now (`credit`); a player out of the world at a bout of a tavern's pit (`wentToArena`:
  an arrival **away**, what they carry kept, never timed out but past `Arena.MostAwayMs`) and sent back into
  the tavern as a new arrival, their client starting the world afresh (`backFromArena`: CROSSING
  FROM_THE_ARENA, `ZoneArrival.fresh`); a word and gold to a player wherever they are (`tellPlayer`: the zone
  they are in, or what they carry on their way or away); **who has each of the MMO's travellers**, one player in the world
  at a time (`travellers`: a zone's "escort" word as one is taken and as an escort ends, every zone server
  told as it changes and as it registers, "travellers"; a copy of a zone a player's party is in before the fullest,
  `fellowsCopy`; a take of one someone has called off where its
  player is, "untaken"; a player out of the world, or going in afresh, letting theirs go: design/mmo.md,
  *Escorts*); what each copy of each zone seats, `Seats` (`seatsFrom` reads
  `GRIDGAME_ZONE_SEATS`), what a zone server was measured to hold of it less headroom, held at the door (a
  full hub refuses going in only when no copy has a seat and no server has room for another) and at every
  gate (which ways are shut, told every zone server as that changes: `ways`), carried to its server in
  "open"; the world's lobby's seats the central server's own cap, `worldSeats` (`WorldSeats`, 10,000 by
  default): design/mmo.md, *A zone's seats*, *Crossing*, *How many it holds*; the zone going into the world
  comes into, at its town, `entryZone` (the hub's, unless `GRIDGAME_ENTRY_ZONE` names another zone of the world:
  a dev tool's, the live bench played in each zone from its own town; `entryFrom`); its lock is never held while
  it tells the lobbies anything), `MatchServer` a match server (its own sessions and
  sockets; as many matches at once as its capacity holds, each launched from its spec with its players
  seated, each player admitted by their ticket to theirs and what they send routed to it, a watcher by
  theirs (`ExpectedWatcher`: "watch", "watching", "unwatch"; admitted as `Watchers` has them, what they send
  but a heartbeat, a chat line and ARENA LEAVE ignored, their leaving a "left"), each scored at
  its end and sent back, its slots then released; draining as its pod is deleted, its matches played out
  and its zones moved elsewhere, then stopping (`drainThenStop`); a status line every 30s: matches,
  zones, players, how late the ticks ran, CPU, GC, heap: `game/ProcessStatus`, which the central
  server's says too, and a zone server's (no slots: "Zone server: status:") each zone by name with its
  players and its own ticks (`zonesStatus`, from `GameInstance.ticks`); a zone server takes
  `CrossingsPerMinute` new connections a minute from one address, as every crossing into one of its zones
  is one) and `ZoneHosting` what it does as a zone
  server (its zones by id, each a world opened as `MatchLauncher.openWorld` opens one and given its
  `ZoneRules`: which ways across are shut, as the director last said, and a crossing out or a kill from
  afar told to the director; who has which of the MMO's travellers out with them, as the director last
  said ("travellers": `travellersOut`, which a zone here taking one or done with one changes at once as it
  tells the director, "escort"), and a take the director calls off passed to its zone ("untaken"); every party of players as the director's
  parties' keeper last said ("party", "parties": `partyByPlayer`, changed before anyone in its zones is told it), a
  request about one sent there by the arrival ("party-ask") and its notice to one player passed on ("party-word"); its arrivals expected, each ticket good once and compared in constant time
  with every other, the player put in by `MatchLauncher.arrive` at the hub, or at the gate they come
  through with what they carry, or (moved with their zone from a server that drained) on the cell they
  stood on; told "move", everyone in the zone sent out of it to the copy of it elsewhere the director
  moves it to, each as they can go (`moveEveryone`: the dead once they are back, every second); copies of
  one zone hosted as any zones, by their ids; a building's inside hosted beyond its room for zones and
  never on its Agones counter, `zonesTakingRoom`; a session in a match or a zone, never both: `Place`; its zone messages
  handled one at a time on its lifecycle thread, in the order sent; arrivals never come in 30s and
  players gone quiet let go, and a crosser's old connection, if their client hasn't closed it, 30s on),
  `Agones` its word with Agones' SDK sidecar (Ready, Allocated while it plays anything, a zone among
  it, a lingering one too; its `matches` counter, and a zone server's `zones` counter, the zones it
  hosts, which the zone servers' autoscaler keeps room on), and `MatchServerMain` the `match_server`
  binary (`--zones`, by default its `zones` counter's capacity beside Agones and one elsewhere, and
  `--matches=0` for a zone server alone). A match server's TLS key is made afresh at every start, in a
  temporary folder, and named to its players by the central server.
- **.** — `GameServer` (the parts put together, and routing, and the cleanup loop every 5s: players
  gone quiet, sessions to renew, stale rate-limit and replay state, tickets no upload used, journals
  kept long enough, and hourly the refresh tokens of logins that ran out; its zones' director, on the
  control port's servers, or, with no control port, on a zone server it starts inside its own
  process as it starts, `startOwnZoneServer`: a control port of its own on loopback with a secret made
  then, room for every zone and a second copy of each (`OwnZoneRoom`) and no match but the taverns' pits'
  bouts (`OwnArenaSlots`, a slot a tavern: a lobby's match is still played in the server itself), its players on
  `--zone-port` or a port the system chooses and told 0.0.0.0, the host they logged in to), `ChatRelay`, `MatchEnd`
  (the end of a match: standings, on kills less deaths, saved results, ratings; the match comes down
  even if saving them fails — design/match-flow.md; the part that happens where the match is played,
  stopping it, scoring it and telling its players, is `game/MatchScoring`, and a match server's
  outcome comes back to `recordRemote`), `ProblemReports` (below), `ServerMain` (`[port]
  [--control-port=N] [--zone-port=N] [--status-seconds=N] [--zone-seats=...] [--world-seats=N]`: what a
  copy of each of the MMO's zones seats (`GRIDGAME_ZONE_SEATS`: a number for every zone, `<zone>=<n>` for
  one, or both, as `ZoneDirector.seatsFrom` reads them; one it can't read stops the server, saying why) and
  the most the world takes at once (`GRIDGAME_WORLD_SEATS`), if not `ZoneDirector`'s; with a control port,
  every match is played
  on match servers, and the MMO's world on those with room for a zone; without one, the world on the
  zone server inside, which listens for players on `--zone-port` (or `GRIDGAME_ZONE_PORT`; a port the
  system chooses by default, so two servers side by side never ask for one port); with a status line's
  seconds (or `GRIDGAME_STATUS_SECONDS`), it logs one that often while it plays any match itself or its
  zone server inside plays the world, as a match server's: `GameServer.logStatusEvery`, the zone
  server inside saying nothing of its own, none by default; with a control port, its zones and the
  players in the world are the director's, and the line ends with how many crossings it sent on since
  the last, which is what `ops/kubernetes/loadtest.sh --cross` measures a crossing's cost by; the MMO's
  zones have bots of their own, `WorldBots.enabled`, unless told `GRIDGAME_WORLD_BOTS=off`, as
  `MatchServerMain`'s zones do).

## Problem reports

`ProblemReports` takes in what players send when something went wrong (design/diagnostics.md) and
keeps it for whoever runs the server. A client says on its session that a report is ready
(PROBLEM_REPORT BEGIN: its id, size, CRC-32, kind and the match it is about); the server answers
READY with a ticket (16 random bytes, good for one upload of that report by that player within 60s),
REFUSED, or ACCEPTED with the code of one it has already (a resend after a lost answer: kept once).
The report then comes down a second connection of the client's that logs in with the ticket
(AUTH_REQUEST UPLOAD, routed here by `GameServer` and never to `AuthService`) and is given over to it
(`UploadReceiver.takeOver`): the frame decoder goes, the `TcpHandler` is replaced, and the go-ahead
(READY) is written only then, so no byte of the report is read as a frame. Whole and its CRC right,
it is put in its folder on a thread of its own and the connection told ACCEPTED with its code; any
other end is FAILED (CORRUPT, TRUNCATED, UNAVAILABLE) and nothing is kept. Why it is safe to let a
connection that never logs in carry megabytes: design/networking.md, *A problem report's upload*.

What it takes (`ProblemReports.Limits`): 64 MiB a report; 6 an hour and 20 a day from an account
(counted from the reports kept, which a restart reads back from the folder); 4 tickets and uploads
at once in all, one of them a player's (the same report asked for again gets a new ticket in place of
its last); the folder at 2 GiB. Refused, a client is told why and when trying again is worth it.

Kept beside the account database (`ProblemReports.defaultFolder`: the directory `bazel run` was run
from, or the working directory), in `problem_reports/<yyyy-MM-dd>/<code>/`, the code `GG-` and eight
letters and digits of Crockford's base32 (no I, L, O or U, so it reads back as written):

| File | What it holds |
|---|---|
| `report.zip` | the report as the client sent it (design/diagnostics.md says what is in it) |
| `server.json` | `code`, `reportId`, `receivedAt` (UTC), `account` (the name logged in with), `playerId`, `kind` (match, crash, general), `size`, `crc`, `matchId`, `matchJournal` (whether the next file is there), `server` (`BuildInfo.describe`); never the address it came from |
| `match-journal.txt` | the match's `MatchJournal`, while the server still has it (the match running, or ended within half an hour) |

A part not yet whole waits in `problem_reports/.incoming` and is deleted if the server stops first
(at its next start). The folder is gitignored. Each report is a line in the server's log
(`Problem report GG-... from <name> (<kind>, <size>, match <id>): <folder>`), each refusal or failure
a short one, and `gridgame.problem_reports` counts them by outcome. `ProblemReportsTest` (each
refusal, the upload through the real handlers and over real TLS, bad tickets, wrong bytes, cut-off
uploads, a restart) and `MatchJournalTest` (the lines, their bounds, a finished match's kept, and
MATCH_INFO) pin it.

## Threads and ticks

A match runs on its own scheduled executors, each thread named for the match and what it runs
(`match-<lobby id>-tickProjectiles`, `-tickPlayers`, `-respawns`...: a thread dump or a profile says
whose is whose): the projectile tick every `PROJECTILE_SPEED_MS` (30ms,
`GameInstance.tickProjectiles`, which also ticks the traps, hands each player the items within
their reach (design/combat.md, *Item Types*) and, in the MMO's world, the gold lying within it
(`Gold.tickGold`: design/mmo.md, *Gold*), and ends by sending every player their datagram, all
the match said to them by UDP since the last tick, from whichever thread said it: `sendDatagrams`),
the player tick every 200ms
(`Vitals.tickPlayers`), the item spawner, a `TIME_SYNC` every 10 seconds, and the respawns; the match ends when its
deadline fires (`GameInstance.endMatch`, see design/match-flow.md). Packets arrive on Netty's threads
and are handled there (`ClientHandler`). How late each projectile tick runs against the moment it
was due, and how long it took, is counted for the whole process (`TickStats`: a match server's status
line says how its matches' ticks went, which is what its capacity was measured by) and for each match
on its own (`GameInstance.ticks`, a `TickWindow`: a zone server's status line says each zone's), each match's from the moment
`start` books its tick: from before its clocks were made, a JVM's first match had every tick
counted a few milliseconds late (`MatchClocksTest`). The UDP sockets have event loops of their own,
a thread each (`udp-loop-1`...): on one of the TCP connections' loops, as UDP once was, every player's
steps and shots waited behind whatever that connection was doing (a login's password hash, a
database query). A player's datagrams are read on one of them (Linux shares what arrives among the
sockets by the sender's address and port; a Mac hands it all to one), so two players' steps and shots
are handled at once on two threads, as their TCP packets always were on TCP's: what the handlers keep
of a player is in concurrent maps and under the player's own locks (`Sessions`, `RateLimiter`,
`ReplayGuard`, `PacketValidator`, `StepRequests`), and a match's shared state (its projectiles, what
`UdpBatches` and `Nearby` keep) takes anyone at once. A tick's datagrams are signed and written on
the sockets' threads, not the tick's (`Outbox`), and a world told by range is handed out there too:
its projectile tick decides and writes the tick's tape (`Nearby`), and each socket's thread plays it
for that socket's players (`Listeners`), as a task of its loop, between the datagrams it reads. A
TCP packet a half writes queues on its connection's own loop, behind whatever that loop is doing:
an arrival's first packets (`JoinRequests.admit`, written on the arrival's own connection as their
MMO_JOIN is handled) always go out before anything the world's halves write them. Every periodic task (the cleanup loop,
matchmaking, a match's ticks, the bots') catches `Throwable`, not just `Exception`: one `Error`
escaping a scheduled task cancels it for good, silently. `BarrierSnapshot` and `PlayerGrid` belong to the projectile
tick's thread: anything that reads them (`shelteredFromBlast`, `forEachNearbyPlayer`) must run on it.
(`PlayerGrid` keeps a square of its grid only while someone hittable stands in it: a world that doesn't end
would otherwise keep one for every square anyone ever stood in, half a million in a zone four times as wide.)

**What a tick walks is whoever is awake** (`ClientRegistry.getAwake`, `forEachAwake`): everyone in the match
but the mobs of a camp asleep and the people of a town asleep (`ClientRegistry.sleeps`, `wakes`, which `Mobs`
and `Towns` call as a camp or a town falls asleep and wakes, on the mobs' clock). They are in the registry
all the while, found by their ids and counted; they are home, whole, and further from everyone than anyone is
told of or anything flies (a camp sleeps with nobody within `Mob.WakeCells`, 132 cells: `Sight.Farthest` and
as far as a mob chases), so no tick has anything to do with them: the projectile tick's grid and barriers
(`ProjectileManager.tick`), who stands on a trap, who an item or a blast is in reach of, the burns and the
mending (`Vitals`), the world's telling (`Nearby.place`: someone asleep has no seat, and is found as an
arrival is in the pass after they wake, long before anyone is in sight of them), the mobs' and the towns'
own look round, where a life begins (`Arrivals.worldSpawn`), a spot for a chest, and the world's bots'
looks for who is near. A zone four times as wide has 2,500 mobs, nearly all asleep: walked five times a tick
they were 2 ms of every 30 with nobody in the zone at all (8% of a core for an empty zone; 0.7% now, most of
it the three clocks' own waking, which an idle timer thread costs as much: design/mmo.md, *How many it
holds*). **A new walk of the registry on a clock walks those awake**; `getPlayerValues` and `forEachPlayer`
are everyone, for what must find them all (a rejoiner told everyone in a match, the journal's first lines,
the chat). **Whoever puts someone to sleep answers for nobody being near them**: nothing in the registry
checks it. Someone who arrives by no walk of their own (into the world, through a gate or a door:
`Arrivals.arrive`; back to life: `Lives.respawn`) has whoever is asleep within a camp's or a town's waking
of where they land put among those awake at once (`Mobs.stirNear`, `Towns.stirTownsNear`, on the arrival's
own thread: the awake table and a mark on the camp, `stirredEarly`, and nothing else of it), so the next
pass tells them of who stands there with the rest of their first sight; the camp or town is woken by its
clock's next look as ever, or its people rested again if nobody is near after all. And a building's
inside's people are never asleep to the ticks at all (`TownState.room`). A test's tick by hand (`TestMatch.tick`) wakes everyone first: no clock has looked round since
the test last moved people (src/test/CLAUDE.md).
A match started by a test is begun but never started (`GameInstance.begin`): the test ticks it by
hand (src/test/CLAUDE.md). The end-to-end tests launch real lobbies' matches that way, by replacing
`MatchLauncher.startMatch` and `startBots`, which start a match and its bots on their own clocks.

What a started match does on a clock is one list, `GameInstance.clocked`: each `Clocked` is a name,
when it first falls due, how often after, and what to run (the projectile tick, the player tick, a
batch of items as the match starts and every minute after — `itemsPerBatch`, by the map's size —
and the time told every ten seconds; a zone of the MMO's world has its items as thick on its ground however
wide it is, twenty a batch and forty at the most or by its ground that can be walked on where that is more,
`ItemManager.ZoneGroundAnItem`, `mostItemsOnTheGround`: design/mmo.md, *The world*). A world with mobs has their clock in the list too ("mobs", every 10ms: `Mobs`). `start` gives each a
thread of its own and runs what is due at the start before it returns; the tests' `MatchClockwork` plays the same list on a clock of the
test's own. **Something new a match does on a timer goes in that list**, not in `start`: scheduled
there alone, the matches the tests play in no time would never do it, and nothing would hold it to
when it happens. The respawns (`Lives.scheduleRespawn`, on `respawnExecutor`) and the end
(`endMatch`) are booked as they fall due; `MatchClocksTest` starts a real match and watches the
system's clock do all of it, and that `stop` leaves no thread behind.

The rules are timed on `GameClock` (common/CLAUDE.md), not the system's clock: a match's, the bots',
and the waits outside a match too — three seconds between lobbies and two between lists
(`LobbyHandler`), a queue's half minute and minute (`RankedQueue`, whose pass a started server runs
every `passEveryMs`, five seconds), a budget's window and a lockout's wait (`RateLimiter`).

## What else to read

design/networking.md (security layers, position authority, sessions and reconnects),
design/combat.md, barriers.md, traps.md, match-flow.md, characters.md (the rules a match runs),
common/protocol/CLAUDE.md (the packets).
