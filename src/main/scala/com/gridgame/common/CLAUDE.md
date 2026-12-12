# common

What the server, the client, the map editor and the tools share. Each package is a Bazel library and
depends only on the ones before it (see BUILD.bazel here):

```
core (Constants, WorldRegistry, BuildInfo, GameClock)  <-  model  <-  protocol  <-  observability
  ^                                               ^
  +------  diagnostics                            +------  world
```

- **model/** — the game's rules as data and plain logic, with no I/O: characters and their
  projectiles (`roster/`), effects, players, projectiles in flight, tiles and the world, barriers,
  traps, movement, teleports, the match's opening. See model/CLAUDE.md, and the feature docs in
  `design/` for what the rules are.
- **protocol/** — the wire: every packet's layout, and signing (protocol/CLAUDE.md).
- **world/** — `WorldLoader`, which reads a map's JSON into a `WorldData` (model/CLAUDE.md has its
  layer types: a map is a `grid` of tile ids, or a zone of the MMO's world its cells `packed`).
- **observability/** — the OpenTelemetry facade (observability/CLAUDE.md).
- **diagnostics/** — `Recording`: a match's recording as the client writes it for a problem report and
  the report tool reads it (segments of records, each record's layout; design/diagnostics.md).
- `BuildInfo` says which build this is (the commit, whether the tree had changes, when), from
  `build_info.properties`, which the `build_info` target stamps from `scripts/workspace_status.sh`:
  a runtime dependency of the binaries, so a new commit recompiles nothing.
- `Constants.scala` holds the numbers everything agrees on: the tick rates, the packet sizes, the
  display sizes, the opening's length. `WorldRegistry` lists the maps a lobby can pick, and the MMO's
  world's zones (`MmoZones`, the hub's `MmoHubZone`, a zone's file and title: design/mmo.md; the world has no
  map of its own, only theirs),
  and the insides of their towns' buildings, a zone each (`MmoBuildings`, `MmoInteriors`), all read off
  one list written out in the order each was added (`MmoAllZones`, whose places are the numbers a
  CROSSING names a zone by, `mmoZoneIndex`, `mmoZoneAt`, a byte read unsigned: *Buildings*; it only grows at its end,
  each zone added followed by its three insides, and after them all the fourteen's adventures beneath their wonders, two
  a zone, then each zone added since the adventures, its three insides and its two adventures (`zonesSinceTheAdventures`):
  `MmoAdventures`, `isMmoAdventure`, `mmoAdventureZoneOf`, `isMmoBeyondADoor` for an inside or an adventure, which is
  played beside the zone it is entered from: design/mmo.md, *Adventures*); and where each zone lies on the world's grid of blocks
  (`mmoZoneCell`, its column and row, the hub's (1, 1)) and the zone past each side of it, or none
  (`mmoNeighbour`: a cell of the grid may be empty, the sea), which the way home goes by and
  `WorldMapsTest` holds the maps to (design/mmo.md, *The world*).
- `GameClock` is the clock the game's rules are timed on: `GameClock.now()` (ms) and
  `GameClock.nanos()`, the system's clocks unless a test has put one of its own in
  (`GameClock.use(new GameClock.Manual)`, which stands still until the test moves it). Everything a
  rule turns on reads it: a cooldown, how long an effect lasts, a respawn's wait, the opening, the
  match's length (`common/model`, `server/game`, `server/bots`, a packet's timestamp), and the
  waits of the lobbies, the ranked queue and the rate limiter. **A new rule that asks what time it
  is asks `GameClock`**, never `System.currentTimeMillis()`: a rule on the system's clock is one no
  test can stand on the millisecond of, and one a match played on a test's clock doesn't play the
  same twice (src/test/CLAUDE.md, *Time of the test's own*). What isn't a rule keeps the system's:
  telemetry timings, how late a tick ran (`TickStats`), a log line's time. The client's own state
  (its cooldowns as it shows them, its animations) is on the system's clock still.
