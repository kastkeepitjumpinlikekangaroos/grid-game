# Traps
`TrapCast` throws a trap onto the ground, where it waits for an enemy to walk into it. Seven
abilities are one: the Warden's Snare Mine, the Blacksmith's Anvil Trap and the Gravedigger's Open
Grave (bear traps), the Sentinel's Deploy Mine (a mine), the Runesmith's Rune Trap (a fire rune)
and Binding Rune, and the Spider's Web Trap (a snare). The last two came with the volleys going
(design/characters.md, *No volleys of more than three*): the Runesmith lays two kinds now, as the
trap specialist it is said to be, and the Spider's web, thrown to burst where it landed, is a web
spun across the ground for a hunter to blunder into.

- **One registry.** `common/model/Trap.scala` holds `TrapDef` — what a trap does — and `TrapKind`
  — what it looks like, kept apart so two traps that do different things can share a look. Six
  are defined: a bear trap (10 damage and a 2s stun), a mine (a 55/27 blast over 3 cells), a
  poison pod (48 over 6s, and a slow; nobody lays it yet), a fire rune (a 71 burn over 5s), a
  snare (a 2s root: the Spider's) and a binding rune (15 damage and a 1.5s root: the
  Runesmith's, a rune that goes up in violet where the fire rune goes up in flame). Unlike
  `ProjectileDef`, the registry is filled by its own initializer, so nothing can look a trap up
  before it is there.
- **Where it lands.** `TrapPlacement.target` walks from the caster toward the cursor, at most the
  ability's range (6 cells), and stops before the first cell a trap can't lie on: the client picks
  the cell with it and the server checks with `isValidTarget`, the same reason `Teleport` exists
  for blinks and stars. A throw can't be dropped past a wall, nor across the front of an enemy's
  raised barrier, which stops it as a wall does (design/barriers.md): it lands short. No cell at
  all means no cast and no cooldown spent — and a cell a trap already lies on, anyone's, is no
  cell: one to a cell, and the server refused the throw after the cast had been spent on it.
  - **The client only picks a cell the server takes.** `target` stops before a cell the straight
    way to which crosses a wall, which is how `isValidTarget` judges it (half-cell steps along the
    line to the cell). It used to walk the aim a whole cell at a time, and a throw past a wall's
    corner landed on a cell whose straight line crossed it: one throw in twelve was refused over
    cluttered ground, from the very cell the client threw from.
  - **And the server takes it from a step behind** (`isValidTargetNear`: from where it has the
    thrower, or a step on from there). The client throws from where it has the player, a step ahead
    of the server's copy while that step's update is on its way, and from a step behind the server
    refused 1-6% of the throws made walking about the real maps (most on the Lagoon and the
    Snowglobe). The range already allowed for the step (`Teleport.withinReach`).
  - `PlacementAgreementTest` throws thousands at random over cluttered ground and every map, the
    server where the client is and a step behind.
  - **On a bad network further behind**: failing that, the server takes any cell a trap can lie on
    within the throw's range of where it has the thrower and the steps a bad network can leave that
    behind by (`TrapPlacement.isValidTargetLagging`, `Movement.lagCells`), without judging the way
    there, which from a copy that far behind can cross a wall the throw never did. A throw through a
    wall only a modified client would make is left to player reports (design/networking.md, *Bad
    networks*) — but never one over the opening's wall between the teams, which no copy of the
    thrower, however far behind, is on the far side of (design/match-flow.md).
- **Arming and lasting.** It arms 800ms after it lands and lies there 25s, each to the millisecond:
  the tick that falls on the 800th springs it under whoever stands there, and the one its time
  runs out on takes it away (`TrapTest`, on a clock of the test's own). A player keeps three;
  a fourth takes their oldest away. One trap to a cell.
- **What it did is told to everyone, and a hold is a move of the server's.** Its victim's new
  health and what holds, burns, poisons or slows them go out to the whole match as it springs; a
  stun or a root that landed is a server move (`holdByServer`: counted, and said to them over TCP,
  so their client stays where the server holds them), and nothing else a trap does is. A mine's
  blast takes what its falloff says of every enemy within its three cells, to the cell — 55 at its
  centre to 27 at its edge — and nothing of whoever laid it, their team, the shielded, the phased
  or the dead (`TrapTest`).
- **What sets it off.** An enemy — not the owner, not a teammate — within `triggerRadius` (1.0
  cell: the trap's own cell and its four neighbours). Phased players walk over it, and so does
  anyone a Shield item has made invulnerable, exactly as a projectile can't touch them. A trigger
  consumes it whatever happens next: its stun obeys CC immunity like any other hold, and is spent
  either way.
- **What it then does** (`GameInstance.springTrap`): its damage and effects to the one who stepped
  on it, or its explosion with the same falloff and the same shelter behind a barrier a
  projectile's blast has. A burn or a poison is owned by whoever laid the trap, so the kill is
  theirs (`Attrs.CauseTrap`). The blast walks the registry rather than the projectile tick's
  spatial grid, because a trap goes off on whichever thread stepped on it and that grid belongs to
  the tick.
- **When it is checked.** `GameInstance.tickProjectiles` calls `trapManager.tick` every 30ms,
  which expires old traps and catches everyone standing on one. `ClientHandler.handlePlayerUpdate`
  also walks the cells an accepted step crossed: an update can carry a player several cells (a
  lost datagram), and a trap hopped clean over has still been stepped on. Every trap leaves
  through `TrapManager.claim`, which takes it with `traps.remove(id, trap)`, so however many
  threads find the same one, exactly one springs it.
- **Placing one** goes over TCP as a `TRAP_UPDATE` carrying its `AttackSlot`. `ClientHandler`
  checks the player can cast, that the attack really throws that trap, that the cell is in reach
  with a clear path and no enemy's barrier across it, that the cell is free, and the cooldown — through
  `PacketValidator.validateCast`, on the same per-slot clock a shot uses. Anything judged without
  the clock is judged first, so only a genuine race can spend a cast and still be refused. A
  refusal comes back as `REJECTED` and the client gives the cooldown back, ready again in 400ms
  rather than instantly: the reason a placement was refused often hasn't gone away, and a cooldown
  handed back whole turns a held key into a request every frame.
- **A new life starts with every attack ready.** `GameInstance.respawn` clears the server's attack
  clocks (`PacketValidator.resetAttackClocks`), which the client has always done for its own.
  Without it the server spent the rest of the last life's cooldown refusing abilities the player
  could see were ready — silently for a projectile, and as a refused placement for a trap.
- **Everyone is sent every trap**, joiners and rejoiners included. The owner and their allies see
  it plainly; everyone else sees it at half strength, with a glint catching on it every few
  seconds: findable on any ground if you look, which is the point of looking, and never taken for
  one of ours. It was 30% of a trap that was faint at full strength, and an enemy's web on snow,
  rune on a path or bear trap on the circuit floor was not there at all (render/CLAUDE.md, *A trap
  reads on every ground*). A player leaving takes their traps with them.
- **Drawn** by `TrapPainter.draw` in the ground pass, so a wall in front of one covers it
  in the depth pass that follows, with nothing asked of `EntityCollector`. Every kind fills most of
  its cell, drawn as the items are (render/CLAUDE.md, *A trap reads on every ground*): inked in a
  dark version of its own colour, each part in flat tones lit from the upper left with a hard white
  shine on what is hard or wet, on a seat of darker ground, with something bright on it, so it reads
  on every map. Per kind: a bear trap's iron ring of jaws, the near one a step darker, white fangs big
  and small by turns round a rust-red plate, a coiled spring either side and a chain to a stake, the
  whole of it giving a shiver now and then; a mine's squat casing lit on its top and shaded down its
  side, a yellow-and-black hazard band, rivets round its rim and a steel fuse whose diode blinks; a
  spore pod of three glossy lobes with warts on them, breathing (swelling up and settling) on its
  slick, spores rising off it and every few seconds a puff of them out of its glowing split; a rune's
  band of flame or light between two inked rings, its marks (long and short by turns) turning round a
  sigil, flames and embers round a fire rune's rim and a flame at its heart, and the Binding Rune
  turning the other way round two locked squares, violet motes circling up off it; a web of silk over
  its own shadow, trembling, dew on it, and its spider at the hub, eyes out and legs twitching. Each
  pops onto the ground as it lands, a little past its size and back, kicking up a puff of dust. Ours
  and our allies' send a ring out over the ground they watch (`triggerRadius`) as they arm and every
  three seconds after, with a star of light the moment they arm, and every armed trap catches a
  glint now and then (a mine's is its blink). A ring closes on one that is still arming, and it fades
  over its last 800ms. A trap going off is a flash, a ring out over the ground it watched, a cartoon
  burst of the moment and something of its own (the jaws snapping shut tooth to tooth and jumping as
  they bite, chips of steel; a puff of spore clouds, spores flung through it; the fire rune going up
  in licks of its flame, embers flung up; rings of violet light rising out of the Binding Rune and
  closing in; a web's strands whipping back as loops of silk wind up round whoever it caught); a
  mine's blast goes into the client's blasts, keyed past `GameClient.TRAP_BLAST_KEYS` so a trap and a
  projectile can never collide, and is drawn as a mine's (`GLBlastRenderers.trapStyle`). The
  character panel's preview draws a simpler copy of the same traps, as they were before the redraw
  of 2026-12-09 (`AbilityPreviewRenderer.drawTrapTop`). The ability slot carries the count ("2/3").
- **Bots** lay one for a target within 8 cells that is closing in, and treat armed enemy traps as
  cells to walk round — in `canMoveTo` and in the BFS — unless their target is standing on one.
- **Sounds**: set down, a trap sounds as whoever set it — the Warden's bear trap rattles and
  ratchets, the Gravedigger's is two spadefuls of earth, the Spider's three strands of web — ours
  as we cast it and anyone else's from where it lands (`AbilitySounds.forTrap`; `trap_place` is the
  plain one, for a character with none); going off, by its kind: `trap_snap`, `trap_poison`,
  `trap_ignite`; a mine reuses `explosion`.

`TrapTest`, `GameClientTrapTest`, `PacketRoundTripTest` and `CharacterRosterTest` pin all of this.

## Adding a New Trap
1. Add a `TrapType` id and a `TrapDef` to `common/model/Trap.scala`, and put it in `TrapDef.all`
   (the registry is built from that list by the object's own initializer). Pick an existing
   `TrapKind` or add one.
2. If it is a new kind, draw it: a `case` in `TrapPainter.drawTrap` and one in
   `drawTrapEffect` for it going off, plus `AbilityPreviewRenderer.drawTrapTop` for the character
   panel. Ink it and give it something bright, as the others are, and judge it on every map's
   ground, ours and an enemy's, with the render audit (`render_audit -- --what=traps`, then
   `scripts/render_audit.py`). Convex polygons only (`GRIDGAME_POLYCHECK=1`), and no per-frame
   allocation.
3. Give an ability `castBehavior = TrapCast(TrapType.X, range)` with `projectileType = -4` and
   `maxRange` equal to the cast's range (`CharacterRosterTest` checks both).
4. Update `i18n/messages_en.json` (`char.<id>.e.name`/`.desc` — `ContentCatalogTest` enforces it)
   and `docs/index.html`.
5. Its sound as it is set down is its caster's: the ability's cell in the character's `hears`
   row in `AbilitySounds.scala`, made in `scripts/sound_casts.py` (scripts/SOUNDS.md). A new kind
   that should not go off like the others gets an entry in `AudioManager.playTrapSprung` and a
   generator in `scripts/sound_events.py`.
