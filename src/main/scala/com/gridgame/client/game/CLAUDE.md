# client/game

`GameClient`: everything the client knows of its session and everything the player does in it. The
server's packets arrive on the packet thread (`Connection`'s, which drains the network thread's
queue into `GameClient.processPacket`); the renderer and the input handlers read and drive it from
the render thread, and the menus from the FX thread. Hence the atomics, the concurrent maps and the
`@volatile`s: most fields are written by one thread and read by another.

`GameClient.scala` is the dispatch and what is forgotten when; each part of the client's state is a
trait in its own file, with the packets that update it and the actions that use it:

| Trait | What it holds and does |
|---|---|
| `Connection` | connecting, logging in (with a password or a refresh token) and out, the session token, each refresh token handed to the app as it arrives (`refreshTokenListener`, before the answer behind it), why the server ended the session (`sessionEndReason`), the heartbeat, the packet thread (each batch it takes off the queue through `processAll`, where a packet that throws, or whose listener does, costs only itself), `send` (a test points it at `packetSink`) |
| `MatchConnection` | the connection to a match server while a match is played on one, and to the zone server the MMO's world is always played on (design/networking.md, *Match servers*, *The MMO's zones*): MATCH_ASSIGN's two parts (an address of 0.0.0.0 is the host we logged in to, by the name we used: `hostFor`), then a second `NetworkThread` held to the key the server named, logged in with the ticket, a heartbeat at once; what it hears goes into the same queue as the session's, what we send about the match goes to it (`goesToMatch`, in `Connection.send`); dropped while we play a match, we are out of it and back in the browser (`lobbyClosedListener`); dropped while we play in the world, after it had let us in, we ask to go in again (`lostTheMatchServer`, `goBackIntoTheWorld`: the match's window stays up, nothing of where we were is kept, and the chat says why once we are in again, `worldNotice`), not more than once every `ReentryEveryMs` (5s): refused, or dropped again as soon, we are out, in the browser; closed when we leave, after the scoreboard, or when the session ends. The match's latency is its heartbeat's. Crossing a gate into the next zone of the world (design/mmo.md, *Crossing*) is a second connection: the zone we leave says we are crossing (its CROSSING GOING: the cut, after which nothing it says is taken, nor its loss counted), the next zone's MATCH_ASSIGN is connected to **before** the old connection is closed, what the new one says before the cut was heard waits for it, and once it has let us in it is the zone's connection and the old one is closed; a crossing that comes to nothing (the new connection refused or lost, or nothing in `CrossingTimeoutMs`, 15s) goes back into the world at the hub. Between the two, nothing about the zone is sent anywhere (`betweenZones`, in `Connection.send`) |
| `ZoneChange` | a crossing under way (`zoneChange`, a `ZoneChangeState`: the zone, the cut heard, the next zone's join echo placing us; the renderer fades by it; a zone moved off a server that drains is crossed the same way, into the zone we are in, design/mmo.md, *A zone server drained*), what is forgotten at the cut (`zoneChanging`, below), input held until the join echo (`inNeitherZone`), the join echo ending it (`arrivedThroughGate`: the next zone's inventory in place of ours), a refusal said (`crossingNotice`, the HUD's) and the pad a wall to us while we know it won't let us through (`padShut`: our own count of a fight, `lastFoughtAt`, and a way said shut for `ShutForMs`), the zone across loaded ahead within 40 cells of a gate, on a thread of its own (`lookAhead`, `preloadedWorld`; by `zoneMapLoader`, which the app sets to one that also makes the map ready to draw there: render/CLAUDE.md, *A map's tables are made by whoever loads it*), and the watchdog that sends a crossing nothing came of to the hub |
| `Lobby` | the lobby browser's list, the lobby we are in (settings, members, their characters), lobby actions |
| `Chat` | lobby and match chat |
| `Ranked` | the ranked queue |
| `Records` | the leaderboard, and our profile's stats and match history |
| `MatchProgress` | the match as a whole: kills (and the deaths and respawns they bring, everyone's, by TCP: `OtherPlayers.heardKilled`, `heardRespawned`), everyone's kills and deaths so far as the KILLs told them (`killsOf`, `deathsOf`: each carries its killer's count as the server keeps it, and the victim has a death more; for the scoreboard Tab holds up, render/CLAUDE.md), the kill feed (`KillFeedEntry`: who killed whom by their characters' names and the characters, their teams, whether it was ours or on us), our kills in a row (`killStreak`, and our newest kill as one object, `lastKill`: since our last death, which `LocalPlayer.died` ends, and in practice while each comes within `PracticeComboMs` of the last; `streakAt`; render/CLAUDE.md, *A kill is announced*), a mob's death (the MMO's: design/mmo.md, *Mobs*; a KILL whose victim's character is a mob's is the death and nothing else, no tally, feed line, run or title, while a mob's kill of a player is a kill like any other; and the same for one of a town's people, told by its id, `Townsfolk.is`, whose kill of a player is named "Townsfolk": *Townsfolk*), the clock, the scoreboard at the end, practice's tallies, whether this is the MMO's world (`isMmoMode`, from `joinMmo` to the lobby browser: design/mmo.md), leaving it |
| `Opening` | our copy of the match's opening: the Teams wall on our world, the ceasefire (design/match-flow.md) |
| `WorldState` | the map: the server names it, the UI loads it (`setWorld`), and which of the MMO's zones it is (`zoneHere`) |
| `LocalPlayer` | us: character (the one the server has us play, from our join echo), position, which way we are drawn facing (`localFacing`: the way we last stepped or attacked as the screen sees it, `SpriteSheet.facing`, beside `localDirection`, the world's own axes, which the rules go by), health, death (`died`, by an update or the KILL, whichever comes first) and respawn, the effects on us (a hold, a root, a slow and a speed boost for as long as the server says they have left, and a haste we cast from its cast: `hasteCast`); `sendPositionUpdate`, said again every `POSITION_RESEND_MS` while nothing else says it (`resendPositionIfQuiet`) and never before our join echo says where the server put us (`placed`); the server's word on us (`handleOwnUpdate`, the newest only); whether a town of the MMO's world wants us (`wantedByTown`, from the flag on the server's word on us, `heardWanted`, with when it began and the region we were nearest, `wantedSince`, `wantedBy`; our death ends it, and so do a new match and a crossing's cut, `forgetWanted`: design/mmo.md, *Townsfolk*); how drunk we are (`drunk`, a `Drunkenness`: the level two bits of the server's word on us say, `heardDrunk`, eased into for the renderer, and when we last drank, `drankAt`; `drunkUntil`, until when as the server said pouring our last; our death and a new match sober us, `forgetDrunk`, and a crossing's cut doesn't, the next zone saying how drunk we came in: design/mmo.md, *Taverns*) |
| `LocalMovement` | steps, dashes, blinks, stars, and where we are drawn between steps (gliding from when each fell due, over its interval) and along a dash, and slid by a knockback (`KnockbackSlide`); the time of the frame being drawn, which all of it is timed on (`frameNanos`: the match window's, on the display's cadence, given by `beginFrame`; `nanoClock` where nothing paces frames) |
| `Attacks` | aiming: Q or E taken up by its key and cast by the next click, a slam, a phase or a barrier at once, the primary held and fired as its button comes up (design/characters.md, *Casting mode*; timed on `nanoClock`), charging (timed on `nanoClock`, as the golden frames hold it), firing, casting, cooldowns; R, both abilities ready again, on a minute of its own from the match's start (ready at once in practice) that a new life leaves be (*R resets the cooldowns*; on `nanoClock`), and a refusal of it undone; which projectiles we asked for the server answered (`PendingSpawns`, below) |
| `Barriers` | ours raised and streamed; everyone else's from their updates; ripples; what stops a shot in flight or a trap we throw (design/barriers.md) |
| `OtherPlayers` | everyone else in the match: their updates, deaths and respawns (whether a town wants them among the rest, `Player.isWantedByTown`, which their death clears; how drunk they are, `Player.drunk`, eased as ours is); and the newest word on each player, us included (`newWordOn`), since the server numbers everything it sends from one count and datagrams overtake each other (design/networking.md, *Position authority*) |
| `InSight` | a world told by range (the MMO's: design/mmo.md, *Told only what is near*), from the server's first word on which sight cell it has us in (GAME_EVENT SIGHT; `toldByRange`): `players` is then who is in sight, and whoever goes out of it — our cell moved and no longer reaches where they were, the server said so (OUT_OF_SIGHT), or nothing was heard of them for `Sight.SilentMs` — is kept apart (`findPlayer` still finds them) until newer word brings them back; a join there says who someone is and their kills and deaths, again and again, and changes nothing else (`heardWho`); a `PLAYER_STEP` moves someone in sight, named by the alias their last whole update gave (`heardStep`); a leaver is forgotten; and the items, traps (never ours) and fences our cell no longer reaches are forgotten with it, each fence put back to what stood there |
| `Projectiles` | the projectiles in flight, flown between the server's ticks (below), and each one stopped kept a moment to fade where it stopped (`FadingProjectile`) — a pull to its thrower to be reeled back in, holding whoever it hit (`FadingProjectile.caught`) |
| `Items`, `Traps` | items on the ground (a SPAWN after its PICKUP dropped) and our inventory, full or not, and using one: an arrow sent with its heading toward the pointer and kept while we are held, phased or in a ceasefire, a blood drop drawn on us for as long as it lasts (`hasLifeSteal`), a cross's USE heard from the server, anyone's, recorded where it was held up for the renderer (`EventAnimations.recordHealBurst`: design/combat.md, *Item Types*); traps on the ground and going off |
| `EventAnimations` | what the renderer shows of an event for a moment: hits, deaths, teleports, blasts; the last attack each player was seen to make (`recordAttack`, `attackSeen`, an `AttackSeen` a player written in place: when, and which way it was aimed, ours as we fire and anyone else's as their projectile's SPAWN is heard), which is the pose and the facing they are drawn in while it lasts (render/CLAUDE.md, *A player is never still*); and every hit heard, in order, for the blood the renderer draws (`hitLog`, a `HitLog`: who, where the projectile was as it struck, its heading and type, when; a ring the packet thread writes and the render thread reads, allocating nothing: render/CLAUDE.md, *A hit draws blood*) |
| `Quests` | our quests in the MMO's world (design/mmo.md, *Quests*): `questLog`, a copy of the log our zone's server keeps (a `QuestLog`), set by its word alone (QUEST LOG clears it, a STATE sets one quest) and never ahead of it; what the HUD says of a change for a moment (`questNotice`: taken, every kill made, handed in, given up, or a refusal the player can mend, too far from its giver or not done yet; a SYNC, the log told again as we arrive, says nothing), the quest a kill last counted toward and when (`questKillOf`, `questKillAt`: the tracker's flash) and a count that moves with every change (`questsVersion`); whoever of the zone's people we stand near enough to talk to (`npcInReach`: `Quest.TalkCells`, alive, placed, in the world, allocating nothing; never a traveller walking with us or home, who no longer stands where they waited for us: `standsHere`); and asking (`acceptQuest`, `turnInQuest`, `abandonQuest`: a QUEST to the zone's server, `goesToMatch`). An escort's (design/mmo.md, *Escorts*): who walks with us, by the id the zone's server says they go by there (`escortId`, from an escort's STATE; nobody once it says otherwise, or a LOG), the gate out of the zone we are in on their way home (`escortNextGate`, by `zoneHere`, the zone WORLD_INFO named: `WorldState`), the escort last brought home and when (`escortHome`: the renderer puts up their thanks once), whether each traveller of the zone we are in is out with anyone (`travellerOut`, from the zone's QUEST AWAY, said to everyone in it: their spot empty and nobody talked to there, `standsHere`; one player in the world has each at a time), and a notice for each change (walking with us, fallen and failed, home, someone walking with us already, them out with someone else). A gate keeps it all (the next zone says who walks with us there) but which of the zone left's travellers are out (`forgetTravellersOut`, at the cut: the next zone says its own); a new match forgets it |
| `Gold` | our gold in the MMO's world, the gold lying on the ground in our sight, and the zone's chest while it is in sight (design/mmo.md, *Gold*, *The chest*): `gold`, all we have, as our zone's server last said (GOLD PURSE, to us alone; one with no news, the purse told again as we arrive, is taken quietly; one that says we died and dropped it all leaves us nothing and has the HUD say how much) and never ahead of it; every gain as it was heard (`goldLog`, a `GoldLog`: how much, from what, where in the world, when; a ring the packet thread writes and the render thread reads, allocating nothing, as the hits are kept), each heard as it comes (`AudioManager.playCoins` for gold picked up, `playTreasure` for a quest's pay and a chest's hoard); `goldPiles`, the gold on the ground in our sight by its number (GOLD PILE: a `Gold.Pile`, its cell, how much, when it fell worked back from the server's word, and its sum as text if it is big enough to have it written over it, made here so the renderer makes nothing), each gone at its TAKEN and that going kept for the renderer's puff (`goldGone`, another `GoldLog`: by us, by another, by nobody), forgotten out of sight as items are; `chest`, the chest while the server has it in our sight (its number in its zone, its cell, how many of its guards live: GOLD CHEST, said again as that changes; forgotten out of sight, `forgetChestOutOfSight`, and gone at its OPENED, after which older word of it is nothing), `chestOpened` (the last we saw opened, for the renderer's burst) and `goldNotice` (what the HUD says for a moment: opened by us with what it held, by someone else, what we dropped by dying, or a refusal the player can mend, guarded or too far); `chestInReach` (within `Chest.OpenCells`, alive, placed, in the world, allocating nothing) and `openChest` (a GOLD OPEN to the zone's server, `goesToMatch`; nothing sent while a guard lives, the HUD saying why). A town's shop (design/mmo.md, *Shops*): `shopkeeperInReach` (whoever we would talk to, if they keep a shop) and `buyItem` (a GOLD BUY of an item at the price its card shows, `Shop.priceOf`; nothing sent without the gold or the room, the HUD saying why), the server's PURSE that SPENT our gold and a notice of what was bought, heard as coins (no gain rising), the item coming as any item put in our inventory does (`Items`), and its BUY_REFUSED a notice when it is one the player can mend (poor, full, too far, the prices changed). A town's tavern (design/mmo.md, *Taverns*): `barkeepInReach`, `orderDrink` (a GOLD DRINK at the price its card shows; nothing sent without the gold, or with as many in us as a barkeep pours anyone as far as we know, `drinksInUs`, `hadEnough`, the HUD saying why), the server's PURSE that DRANK our gold, a "Cheers!", coins heard and until when we are drunk (`drunkUntil`), every DRANK in sight the drinking it says (`drunk.drankAt`, ours or whoever's), and its DRINK_REFUSED a notice when it is one the player can mend (poor, had enough, too far, the prices changed). Picking gold up is the server's doing, as an item's is: we walk over it and are told |
| `Hires` | our hirelings in the MMO's world (design/mmo.md, *Hirelings*): a party of up to `Hireling.MostAtOnce` of a town's people, each hired to walk with us and fight beside us for an hour, as our zone's server says (GOLD HIRELING, to us alone, naming the place in the party each word is about) and never ahead of it: `party`, who walks in each place (`Hires.HiredOne`, null for nobody: their place, the id they go by in the zone we are in, null from a crossing's cut until the next zone SYNCs it, the look they wear and when the hire runs out, which a gate keeps), replaced whole as it changes so a frame reads one party; `hireCount`, `hiredOne` (ours by id), `isOurHireling`, `soonestHireMsLeft`, all allocating nothing; whoever we could talk to about a hire (`hireInReach`: the nearest of a town's people within `Quest.TalkCells`, alive, placed, in the world, and with none of them in reach the nearest of our own hirelings, who are always round us; F talks to them when nobody of the zone's people and no chest is in reach), and whether whoever a card is up for still is one (`inHireReach`: the card stays on them while they are, whoever walks nearer; by the nearest of either, a party walking about us closed the card asking a townsperson and F opened one of ours, the owner's bug of 2026-12-07); asking (`hireFolk`: a GOLD HIRE at the price the card shows, nothing sent without the gold, with every place taken or wanted by the town, the HUD saying why; `dismissHireling`: a GOLD DISMISS naming that one's place); a notice for each change (`goldNotice`, the gold's: hired, from the PURSE that HIRED, with coins heard; fallen, the hour up, let go; a refusal the player can mend). A SYNC naming nobody empties its place quietly (an arrival's word of each place nobody came across in). A new match forgets it (`forgetHire`); a crossing's cut only the ids (`forgetHirelingHere`); `holdHire` is the dev tools' and the tests' |
| `Pits` | a tavern's pit in the MMO's world (design/mmo.md, *The tavern's pit*): `arena`, the pit as its zone last said, an `ArenaShown` (its phase, kind, seats, offers, bets; taken whole at the END of its packets, so a frame reads one pit, `arenaVersion` moving as it does) while we are in a tavern (`inTavern`); asking it (`postChallenge`, `joinChallenge`, `giveUpSeat`, `callOffChallenge`, `beginBrawl`, `offerOdds`, `backOffer`, `withdrawOffer`, `watchBout`: an ARENA each, nothing sent out of a tavern or without the gold, the HUD saying why, and nothing taken ahead of the server's word); the book's word to us (`arenaNotice`, a `Pits.Notice`: offered, backed, given back, won, lost, no winner, refused and why); **a trip to a bout and back** (`arenaTrip`, an `ArenaTrip`: fighting or watching, from the tavern's cut, CROSSING TO_THE_ARENA, through the bout's GAME_STARTING, `isMmoMode` off meanwhile, to the bout's end or our leaving it, `leaveBout`, and the tavern's CROSSING FROM_THE_ARENA; a watchdog gives up on a trip nothing comes of in `TripTimeoutMs`, back to the lobby browser as a lost connection is); watching (`isWatching`, `watched`, whom the camera is on, `watchNext` the next fighter; nothing we press is a step, a shot or a cast); `inBout`, `arenaBoutOver` (its end's scoreboard ours to see, not the menus'). `forgetArena` forgets the pit with the match; `forgetArenaTrip` the trip with the lobby browser |
| `ProblemReports` | which match this is (the server names it, GameEvent MATCH_INFO; a new match forgets it), what its recording is told of it as the client learns it (the map, the mode, the character it has us play) — and, from where each happens, the moments a report's timeline offers (`Diagnostics.noticed`: a server move that wasn't a push in `LocalPlayer`, our death in `MatchProgress`, an R, a trap or an item refused, a shot unanswered through `PendingSpawns.onUnanswered`, a slow heartbeat in `Connection`; design/diagnostics.md, *Moments the client noticed*), `sampleState` (what we think of ourselves, for the recording four times a second, allocating nothing), what a report says of the match and the connection, and `beginReport` (asking the server to take a report: the future completes with READY, REFUSED or ACCEPTED). `ReportSender` (an object beside it) takes a report in the outbox the rest of the way, over its own connection (design/diagnostics.md, *Sending a report*) |

## What is forgotten when

`GameClient` decides it, in one place, from the traits' own `forget*` methods: `matchStarting`
(the server's GAME_STARTING: nothing of the last match carries over, it is a new life, and R starts
on its minute, or in practice ready; and back in the world after its server was lost, the line saying
why, once the chat has been cleared for it),
`returnToLobbyBrowser`, `forgetMatch` (everything about the match we were in: `forgetSight` among
it, so the next match is told everything until its server says otherwise, and `forgetQuests`,
`forgetGold` and `forgetHire`, since a world gone into afresh has none of them; also as we go back into
the world, its server lost, before its GAME_STARTING comes: `MatchConnection`), `zoneChanging` (the
cut of a crossing into the next zone of the world, design/mmo.md, *Crossing*: the zone's players,
projectiles, items, traps and gold on the ground, its chest, fences, sight, the animations and everyone else's tallies
are forgotten, and where we are until the next zone says, `placed`; our character, health, inventory,
effects, cooldowns, R's minute, our tally, the kill feed, our run of kills, our quests, our gold, our hirelings (but the ids
they went by, `forgetHirelingHere`) and the chat are kept, each then set by what the next zone sends: no GAME_STARTING comes, as it is the same life),
`forgetReentry`
(going back into the world: with the lobby browser, and the connection dropping), a trip to a tavern's pit's
bout (design/mmo.md, *The tavern's pit*: out of the tavern by its cut, CROSSING TO_THE_ARENA, which forgets
the zone as a crossing's does and the pit with it, then a match like any other from its GAME_STARTING, then
back by CROSSING FROM_THE_ARENA and the tavern's own GAME_STARTING with everything we carried, as afresh;
`forgetArenaTrip` with the lobby browser), and `newLife` (what a
death takes away: the effects on us, our items, our barrier, our cooldowns and a charge, a dash or a
burst's standstill under way — at a respawn, a rejoin, a new match, or the connection dropping; not
R's minute, which runs on). New
state in a trait belongs in that trait's `forget*`, so it goes when everything else of its kind
does.

The lobby room's count is its roster's size (`Lobby.currentLobbyPlayerCount`), and its settings are
what JOINED and CONFIG_UPDATE say: the server sends each change from the thread of whoever made it,
so two made at once can arrive in either order, and the count or the seats another packet carries
can be older than what we already know.

The player's own position is theirs to move and the server's to check (design/networking.md,
*Position authority*): `handleOwnUpdate` takes a position only from a server move it hasn't seen.

## Flown between the server's ticks

The server moves every projectile once a tick (`PROJECTILE_SPEED_MS`, 30ms) and sends a MOVE for
each, and the client used to draw each one where the newest MOVE put it. At 60 fps that is a
projectile standing still in 45% of frames and moving nearly twice its step in the rest (72-78%
still at 120 and 144 fps), and on Wi-Fi a late packet bunched two ticks into one frame: jumps of
135px. The eye follows a moving object, so a stop-and-jump cadence reads as stutter however good
the art is. Now the client flies them (`client/game/NetProjectile.scala`):
- **Every projectile packet says which tick it is from** (`ProjectilePacket.getTick`, carried in
  the timestamp field; `GameInstance.projectileTick`). A MOVE is where the projectile is at the end
  of its tick; a SPAWN's position holds until the tick after the one it carries.
- **`ProjectileTimeline` says which tick it is now.** `arrival - tick × 30ms` is the same for
  every MOVE but for its time on the way, and the least of them over the last two seconds puts
  each tick where its quickest news arrives. A projectile is its newest position flown on at its
  speed for the ticks since, so a straight flight is drawn exactly as the server flies it, and a
  late packet only confirms what was already drawn. When the estimate moves, the renderer follows
  it at a tenth of real time instead of jumping.
- **What can't be foreseen is smoothed, not jumped to.** A bounce, a boomerang's turn, a gem
  doubling its speed (two moves in a straight line show it) arrive as a correction that dies away
  over ~40ms (`SMOOTH_MS`). A shot seen fired leaves from where it was fired and catches up.
- **It is never flown past where it will stop**: the face of the terrain ahead, found along the
  half-cell sub-steps the server will take (the face `TerrainImpact.resolve` puts its DESPAWN on),
  the end of its range (the end of the sub-step that reaches it), the divider, or a raised
  barrier that stops its owner's shots (`FlightBlockers`, gathered each frame). So it fades where
  it was last drawn. It does fly on toward a player it is about to hit, by up to a tick: a hit
  radius reaches well past the body, and the hit removes it.
- **No more than four ticks ahead of its news** (`MAX_AHEAD`), and nothing heard of it for ten
  ticks (`EXPIRE_NS`) means it has gone: it fades out where it is. Every projectile packet is a
  datagram, and one lost HIT or DESPAWN used to leave the projectile frozen in the air for the rest
  of the match. A MOVE older than the one it has is dropped, since datagrams overtake each other.
- **`getX`/`getY`, the heading, `getDistanceTraveled` and `isReturning` are what is drawn**,
  written once a frame by the render thread (`GameClient.flyProjectiles` in `Projectiles.scala`, called from
  `GLGameRenderer.render` before anything reads a projectile) under the projectile's lock; the
  packet thread only says what the server said (`heard`) or where it stopped (`stopAt`).
  `getDistanceTraveled` is the server's count, so the lifetime effects (the burn-out at the end of
  its range, trails that grow, the boomerang's way back) now run in a match as in the gallery.

Measured end to end — the real server flying shots, its packets delivered to the real client over
a simulated network, frames at the display's rate — motion went from 45-81% of frames still to
none, and past a shot's first few frames (its launch catching up) from half of all frames jumping
to none more than 1.5x its step: a mean error of 0.2-0.8% of a step on LAN, internet, Wi-Fi and an
80ms link losing 5%. Flying 150 projectiles costs about 1.3us a frame. `ProjectileFlightTest`
pins the client and `ProjectileTicksTest` the server's ticks.

## Spawn requests the server never answers

Every projectile we fire is asked of the server in one datagram, sent once. The server refuses one
without a word, so a request lost on the way, or refused, comes to nothing, its cooldown spent.
`PendingSpawns` counts how often, as `gridgame.client.spawn_requests` (`slot` primary, q, e or
burst; `outcome` answered or unanswered; the *Casts* row of the client dashboard). It is telemetry
only: nothing in the game reads it, it allocates nothing, and none of it runs per frame.
- **The answer is the first packet about a projectile of ours we hadn't heard of**, whatever it
  says: its SPAWN, or its first MOVE or its end when the SPAWN was lost, since the shot flew all the
  same. It answers the oldest request still waiting for that projectile type (the primary and the
  burst shot fire the same type, so between those two a count can land on the other's slot; the
  totals are right). Later packets about it answer nothing: the ids of our last 128 are kept, over
  four times the 30 the server lets a player have in flight.
- **Unanswered is no answer within a second**: lost on the way there, refused
  (`gridgame.validation.failed` on the server says which refusals), or answered only by packets
  that were all lost. It is counted the next time the client fires, hears of a projectile of its
  own, dies, or leaves the match.
- **What we fired as we died, or as the match ended, is dropped uncounted**: the server refuses it
  for that, not for anything the network did. A new match forgets the ids too, since the server
  numbers its projectiles from the start again.
- It only leaves the machine when client telemetry is on (`--telemetry` or `GRIDGAME_TELEMETRY=1`),
  for the collector the `OTEL_*` environment names (localhost by default), and that collector
  answered when the client started (it is looked for once: common/observability/CLAUDE.md).

`GameClientSpawnRequestsTest` pins all of this.

## Design decision

- **Projectiles are flown between the server's ticks** — on the server's own tick timeline, at
  their own speed, never past where they will stop (see *Flown between the server's ticks*). Drawn
  where the newest packet put them, they stood still in half the frames at 60 fps and jumped in
  the rest.
