# A match's opening and its end

How a match begins (the first thirty seconds: a Teams match's wall, a free-for-all's ceasefire),
how it ends, and who wins it. The server runs both (GameInstance: `Opening.scala` and the match clock in
`GameInstance.scala`); the client keeps its own copy of the opening (GameClient's `Opening.scala`) and
draws it (`OpeningPainter`).

## The opening of a match

A match's first `Constants.MATCH_OPENING_MS` (30s) is not played quite the way the rest of it is,
and each mode spends it its own way: a Teams match walls the two halves off from each other, a
free-for-all holds everyone's fire. `common/model/MatchOpening.scala` names the two rules
(`DIVIDER`, `NO_ATTACKS`) and which mode gets which; the server sends the set, and each side acts
on the rules it recognises rather than working them out from the mode.

**Both sides run it on their own clocks.** The server announces it once when the match begins and
once when it is over — `GameEvent.MATCH_OPENING`, carrying the milliseconds left in
`GameEventPacket` bytes [48-51] and the rules in [52] — and tells anyone joining during it
(`GameInstance.sendOpeningTo`). A client's copy always outlives the server's by the trip down the
wire, so it never lets through something the server would refuse and rubber-band.
`GameInstance.syncOpening` drives both announcements from the projectile tick, and takes the wall
off the world as it announces the end, so the rest of the match pays nothing for it. Under the
match clock a countdown runs and a beat of FIGHT! marks the end
(`OpeningPainter.drawCountdown`) — the same words either way, since behind a wall or
holding your fire, the battle starts when the countdown does.

### Teams: a half of the map each, and a wall between them

A Teams match is played in two halves of the map, one per team, and opens with a wall between
them: nothing at all crosses the line, so each side can gather, pick its ground and say something
to each other before anyone can shoot anyone.
- **One line, worked out from the map.** `common/model/TeamDivider.scala` splits the world down
  the middle of its longer axis (x for a square map, which every map in `worlds/` is), so both
  sides derive the same geometry from the world they loaded and no shape is ever sent. Team 1
  takes the low half, team 2 the high one (`sideOfTeam`), and every spawn — the match's first and
  every respawn after it — comes out of that team's own half (`GameInstance.spawnFor`, through the
  cell filter on `WorldData.getValidSpawnPoint`). A half with nowhere to put anyone falls back to
  the whole map rather than to the middle of it.
- **The wall is a hole in the world's walkability.** A raised divider hangs off
  `WorldData.divider`, and `isWalkable` refuses the cells it stands on while it is up. That is what
  makes a step, a dash, a blink, a knockback, a trap throw, a bot's path and a spawn point all
  refuse it without any of them knowing it is there. It is not terrain — the tiles are untouched,
  and `isTileWalkable`, which is what a projectile is stopped by, ignores it.
- **What ignores walls is held by hand.** A star jumps over whatever lies between
  (`Teleport.starTarget` / `isValidStarTarget`), a dash goes over walls
  (`PacketValidator.validateMovement`), and a `passesThroughWalls` projectile flies over them.
  Each is turned back by the side rule — `allowsMove`: not into the wall, and not onto its far
  side — or by the crossing test, so nothing gets over what a walk cannot get through. A phase
  shift walked through walls too, until 2026-10-14, and was held the same way.
- **Nothing crosses it in flight either.** `ProjectileManager` reads the divider once a tick and
  stops any projectile whose sub-step crosses the line, a hair short of it, the way a barrier does:
  `ProjectileAction.BLOCKED` with **no** target, since this wall is nobody's. An explosive goes off
  there instead, and its end is told as any explosive's is. Short of the line the wall changes
  nothing: a shot on its own side keeps its pace, stops at its own side's walls and ends at its
  range (`TeamDividerTest` holds a shot to both: stopped at the line, and untouched before it). A hit radius reaches a cell and a half past the line and a blast several, so a
  direct hit or a blast whose line to its victim crosses the divider is cut too (`dividerBetween`),
  exactly as a held barrier shelters whoever stands behind it.
- **Nor from a place the server only takes a client's word for.** Where a shot says it was fired
  from is taken within three cells, and the lag, of where the server has its shooter, and a trap
  thrown from a copy of its thrower that far behind is taken without its line being judged
  (design/networking.md, *Bad networks*): both reach over the wall. So a shot said to be fired from
  the far half, or from the wall itself, is refused (`ShotRequests`), and so is a throw whose
  target is across the wall from where the server has its thrower
  (`TrapPlacement.isValidTargetLagging`): no honest client is ever on the far side. Found by
  `MatchFuzzTest`, which a modified client's requests are part of; `TeamDividerTest` (server).
- **It is the same wall for everyone**, allies included: for thirty seconds the two halves cannot
  touch each other at all.
- **Bots** ignore anyone on the far side (`findNearestPlayer`) — they can neither reach nor hit
  them, and would spend the opening walking into the wall shooting it. Their paths already avoid
  the cells it stands on.
- **Drawn** by `OpeningPainter.drawWall`, after the flying projectiles and the held
  barriers: a sheet of amber light standing on the ground along the line — amber because blue and
  red are somebody's barrier — clipped to the stretch the screen can see, in the projection's own
  axes. A hard line along its top and a glow where it meets the ground, with ribs standing in it:
  two bright parallel edges with an even fill between them read as a road, not a wall. It beats
  through its last three seconds, flashes where a shot strikes it, and sinks into the ground as it
  drops.

### Free-for-all: a ceasefire

There are no sides to keep apart, so a free-for-all spends its opening holding everyone's fire:
for those thirty seconds nobody can attack at all — no shot, no charge, no burst, no ability — and
everyone gets the same half minute to find their feet and pick their ground.

- **Every attack is held**, whatever it is: a projectile of any kind
  (`ClientHandler.handleProjectileUpdate` refuses every spawn, before the fire-rate clock, so a
  refused attack costs no cooldown), a trap (`handleTrapUpdate` refuses it and says so, so the
  client gives the cooldown back), a phase or a dash (`activatePhase`), a barrier
  (`updateBarrier`), and a blink's jump — `PacketValidator.validateMovement` drops its
  ability-movement exception, so a jump no walk could have made is refused like any other.
- **What isn't held**: walking, and items. A star is an item, not an attack.
- **The client holds it first**, at the four doors an attack leaves by — `shootToward`,
  `shootAllDirections`, `shootAbility` and `startCharging`, the last because a charge bar that
  fills and then fires nothing is worse than a button that does nothing. Refusing here spends no
  cooldown, and no burst-shot root, on an attack the server was never going to allow.
- **The two ability slots are shuttered** with a padlock and the seconds left, the icon behind
  dimmed: a held slot is not a cooldown, and nothing it does will start one.
- **Bots hold their fire too** (`BotController.tickBot`): a bot spends the opening walking and
  looking for a target, and shooting at nothing.
- **Nor has the MMO's world** (design/mmo.md): it doesn't end either, and has no clock.
- **Practice has no opening at all** (`GameInstance.begin` reads `isPractice`): it is where a
  player goes to try a character out, and holding its fire for thirty seconds is the one thing an
  opening must not do there. A ranked duel is a free-for-all of two, and holds fire like any other.

### Both

- **R is on its first minute all through it** (design/characters.md, *R resets the cooldowns*). That
  minute counts from the match's start, opening and all, so whichever way a match opens, R comes half
  a minute after the fighting can begin: by then everyone has been at each other a while. Practice,
  with no opening, has no first minute either: R is ready from its start.
- **Look at either** with `bazel run //src/main/scala/com/gridgame/client:render_bench -- --divider`
  or `-- --ceasefire` (`=<seconds>` on either to watch it end), which is the loop for the HUD and
  the wall, since a real opening needs a match and lasts thirty seconds of it. The wall is stood
  beside the local player rather than down the middle of the map.
- `TeamDividerTest` (in `common/model` for the geometry and what the world refuses it, and in
  `server` for the match), `CeasefireTest`, `GameClientOpeningTest`, `LobbyFlowTest` and
  `PacketRoundTripTest` pin all of this. `TestMatch` opens with the opening only when a test asks
  for it (`opening = true`): a match driven by hand is one already under way.

## The end of a match

A match ends the moment its time is up: `GameInstance.start` schedules `endMatch` for its deadline.
The 10-second `TIME_SYNC`s only report the time left, and every client counts down from the last
one. The match clock (`getRemainingSeconds`, `isTimeUp`) is `System.nanoTime`, the clock that
executor counts on, never the wall clock (through `GameClock.nanos`, so a test can play a match on
a clock of its own: src/test/CLAUDE.md). The time left is the second that is running out, so it
reads 0 only once the time is up; the time played is the seconds gone by whole, and a match is
saved with its minutes rounded, one at least (`MatchClocksTest`, `EndGameTest`).

It used to be the wall clock, and the syncs used to end the match, the first to find the time up.
The sync due at the deadline comes round only a few milliseconds after it, and macOS's `timed`
corrects the wall clock by 5-80 ms, backwards as often as forwards, about every 25 minutes. When the
clock went back further than that margin during a match, the sync found a second left, and the match
ran on for another ten seconds with every countdown at 0:00. That was about one match in ten on the
dev machine. `EndGameTest` pins both halves, and a match can be made shorter for a test with
`durationMs`.

**The match comes down whatever happens while it is scored.** `MatchEnd.endGame` scores it, saves
it and updates ratings in a `try`, and in its `finally` sends `SCORE_END` (which takes every client
to the scoreboard), unregisters the match and removes its lobby. A database error there — another
connection holding the database's lock past its 3s busy timeout, as a second server sharing
`game_accounts.db` or a sqlite3 shell could — used to stop it halfway: the lobby and its stopped match
stayed for good, its players on a frozen match with no scoreboard and refused "already in a lobby"
until they left it, and the lobby counted against `MAX_LOBBIES` until a restart — a hundred of them
and nobody could make a lobby, practice or play ranked. The results are lost then, not the server.
A match that fails to start leaves nothing behind either: `MatchLauncher.launch` stops and
unregisters what it had started before it rethrows, and `LobbyHandler.handleStart` closes the lobby
(`LOBBY_CLOSED`). `EndGameTest`, `LobbyFlowTest` and `LobbyRulesTest` pin both.

**Two ends at once end it once.** The match's timer and a practice player leaving can both get
there with the lobby still standing; only the first finds it not yet ending (`MatchEnd.finishing`),
so it is scored, saved and rated once. **Only a ranked match with two or more humans in it moves a
rating**: a casual one moves nobody's, however many of its players have accounts, and against bots
alone there is nobody to take the points from (`EndGameTest`).

## Who wins

Every mode is won on the same score: a player's kills less their deaths (`MatchResults.score`), so
a death costs as much as a kill earns. Until 2026-10-14 a match was ranked on kills alone, and dying
cost nothing but the seconds before the respawn: whoever threw themselves at everyone finished
above someone who killed nearly as often and hardly died. `MatchEnd` places everyone through
`MatchResults` when the time is up, and all that follows from a place follows the score: the
scoreboard, the wins a profile and the leaderboard count (matches finished first), and a ranked
match's rating (each player's place against each opponent's).

- **A free-for-all** (casual, ranked, and the ranked duel, a free-for-all of two) places each
  player on their score, then on their kills: of two players level on score, the one who killed
  more, and so died more, is ahead. Identical lines share a place and the next one is skipped
  (1, 2, 2, 4). A duel comes out as it did on kills, since each player's deaths are the other's
  kills. Practice is ranked the same way; its targets never shoot back.
- **Teams** places a team on its members' scores added up, and teams level on it share first
  place: a draw. Nobody can hurt a teammate or themselves, and every death has a killer, so every
  death on one side is a kill for the other, and a team's score is its kills less the other team's:
  the same result as the kill race, which is how the scoreboard puts it ("Team 1 (Blue) wins
  15 – 11", a kills chip on each team). A team's members are listed by their own scores.
- **The scoreboard** (`ScoreboardScreen`) shows each player's score after their kills and deaths,
  signed (+5, 0, −3), so a place can be read off the table: nine kills for six deaths place below
  seven for two. The server sends kills, deaths and the place (`SCORE_ENTRY`) and the client works
  the score out itself (`ScoreEntry.score`), so the wire is as it was. Matches saved before the
  change keep the places they were given.
- `MatchResultsTest` pins the rule, `EndGameTest` a match scored and saved on it (the win is the
  player with fewer kills and fewer deaths), and `ScoreboardScreenTest` the column and the order of
  a team's rows.
