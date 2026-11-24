# common/model

The game's rules as data and plain logic, shared by the server (which runs them), the client (which
predicts and draws them) and the bots. Nothing here does I/O or knows about a match's threads.

What the rules are is written up by feature in `design/`: characters.md (the roster, roles, cast
behaviors, movement), combat.md (projectiles, on-hit effects, items), barriers.md, traps.md,
match-flow.md (the opening, and who wins). This file is how the package is put together.

## The registries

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
- **Projectiles** — `ProjectileDef` (what a type does; `ProjectileType` names the ids,
  `OnHitEffect.scala` the effects) is a registry filled by `CharacterDef`; `ProjectileDef.get`
  makes sure `CharacterDef` has initialized, so the first lookup anywhere finds every type.
  `ProjectileDefRegistryTest` checks that, alone in its JVM.
- **Traps** — `TrapDef` in `Trap.scala` fills its own registry (`TrapDef.all`), so nothing can look a
  trap up before it is there; `TrapDef.register` is how a test adds one the roster lacks.
- **Tiles** — `Tile.all`: an id is its column in `sprites/tiles.png`, so ids have no gaps.

## The rest

- `Player` — a player's state as the server holds it (health, position, effect timers, a barrier,
  server moves and how many were knockbacks) and as the client mirrors it for everyone else.
- `Projectile` — one in flight: its movement step, collision cells, ricochet, distance travelled,
  and the `Cast` it was fired in (every projectile one press of an attack fired, which pushes a
  player once however many of them strike).
- `WorldData`, `Tile` (with `TileForm`: ground, pool, block, prop), `TeamDivider`, `MatchOpening`.
  A world made of several parts (the MMO's) has `regions` (`Region`: a named disc with the
  background it is graded by, one of them the hub), and says which one a point is in (`regionAt`,
  allocating nothing), the background there (`backgroundAt`) and the one whose edge is nearest
  (`nearestRegion`); a lobby's map has none (design/mmo.md). A zone of the MMO's world (its maps in
  worlds/realm/) has `gates` too (`Gate`: a name, the zone and gate it leads to, its pad, a rectangle
  of ground against the map's edge, where an arrival through it stands, and the sky of the zone
  across), and says which pad a cell is on (`gateAt`, allocating nothing), which gate a name is
  (`gate`), and how much of what is at a point is the zone's across each gate (`skyShare`: none
  `Gate.BlendCells` from the border the gate is a door through, a half on it; the wilds are laid to
  that share and the client's light follows it: design/mmo.md, *The world*). `Crossing` is the rules
  of a gate, which both ends keep (design/mmo.md, *Crossing*): a step from a cell on no pad onto one is
  the crossing (`onto`, allocating nothing), nobody crosses within `FightMs` (3s) of taking or dealing
  damage (`inAFight`, on `Player.lastFoughtAt`), an arrival is safe for `SafeMs` (2s) or until they act
  (`Player.safeUntil`: `isSafe` counts as the shield, `hasShield`), and the client loads the zone across
  within `LoadAheadCells` (40) of a gate (`cellsFrom`). `Player.startCrossing` lets a player go through
  once.
- `Sight` — the sight cells a world told by range is cut into (the MMO's: design/mmo.md, *Told
  only what is near*): which cell a point is in (along the screen's axes, `x - y` and `x + y`),
  which cells a player is told of (`sees`: within `Reach` of theirs), the cell the server keeps
  them in as they walk (`settle`, which holds a little past its edge), how far apart two players
  are certain to be told of each other (`Certain`), and the zoom that fits a window inside that
  (`zoomToFit`). The server sends by it and the client forgets by it, so it is here.
- `GroundEdges` — where two kinds of ground meet, which spills over which (a layer per ground that
  meets its neighbours that way: the natural ones, lava, and the space maps' deck over open space;
  ground built in pieces and blocks take none; all fifteen layers the shader has room for are taken) and how the one soft, inked edge between them looks,
  with `shade`, the edge at a point, which the menus' map pictures draw and the match's shader
  follows line for line (client/render/CLAUDE.md, *Where two kinds of ground meet*). Nothing in it
  is a rule of the game: a cell is walkable or not as its tile is.
- `Movement` (the one rule that turns a character's pace into a step interval), `Teleport` (the
  landing cell of a star or a blink, picked the same way on both sides), `TrapPlacement`,
  `Barrier` (the shape both sides stop shots on and draw), `TeamAssignment`, `MatchResults`.

## Adding a New Tile Type
1. Add case object to `Tile.scala` with the next id (an id is its atlas column, so no gaps),
   name, walkable, color. A non-walkable tile that isn't a block overrides `form` (`Pool` or
   `Prop`), and a prop names the `ground` it grows out of. A pool whose frames aren't an animation
   overrides `animates`, as does a block whose frames are one (the energy field's: any other block's
   four frames are four variants of it, picked by position as a prop's are), and a tile whose variants
   aren't picked at random by position overrides `variantAt` (`Tile.scattered` for a prop a map sets
   out at even steps: the usual rule repeats every four cells). A ground that should meet its neighbours in a soft edge (not one built in
   pieces) gets a layer in `GroundEdges`, its `color` the one its tile is painted (`GroundEdgesTest`
   checks the atlas), and its edge's look there — but the fifteen layers are all taken: it has to
   share one, as the flowers share the grass's (so be painted that layer's colour at its edge), or
   the shader's packing has to change (four bits a layer, nine layers in a quad's colour). A
   non-walkable tile stops projectiles unless it overrides `stopsProjectiles` (water and lava do:
   shots fly over them).
2. Add to `Tile.all` sequence, and bump the count in `WorldDataTest`
3. Write its draw function in `scripts/generate_tiles.py` and add it to `TILES` with its form. A
   block also needs `BLOCK_HEIGHTS` (and `ANIMATED_BLOCKS` if its frames move, or `VARIED_BLOCKS` if
   they are four variants of it, as a town's walls are; otherwise its one frame is drawn four times).
   Its id goes in `generate_maps.py`'s names and `PREVIEW_COLOURS` for a generator to use it. A small prop can
   be enlarged with `PROP_SCALE`. A prop whose ground isn't grass goes in `tile_gallery.py`'s
   `PROP_GROUND`.
4. Run `python3 scripts/generate_tiles.py`, then look at it with `scripts/tile_gallery.py` and in
   the render bench (`TileTest` fails until the atlas has the new column)
5. Use in world JSON files (the map editor's palette lists every tile)

## Adding New World Layer Type
1. Add case in `WorldLoader.parseLayer()` match statement
2. Implement tile placement logic
3. Supported layer types (`common/world/WorldLoader`): `fill`, `rect`, `border`, `circle`, `line`, `points`, `grid`

Where the generated maps come from, and the rules every map is held to, are in
scripts/CLAUDE.md (*Maps*).
