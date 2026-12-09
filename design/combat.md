# Combat

What a projectile is and does: its definition (`ProjectileDef`), the effects a hit applies, splashes
and explosions, and how the server measures a hit. The server flies every projectile
(server/game/ProjectileManager, a tick every 30ms) and applies what it does (GameInstance's
ProjectileEffects); the client only draws what it hears (client/game, client/render). Barriers and
traps have docs of their own (design/barriers.md, design/traps.md).

## Projectile System
Projectiles are defined in `ProjectileDef.scala` with extensive customization:
- **Charge scaling** — speed, damage, and range scale with charge level
- **Distance damage scaling** — damage increases over distance (e.g., spears)
- **Pierce** — passes through `pierceCount` players and is used up by the next
  (`ProjectileDef.piercesAfter`). It used to stop at hit number `pierceCount`, so the fourteen
  types with a pierce of 1 never pierced. The server tells clients about a hit it flies on from
  with `ProjectileAction.PIERCE`, so they keep drawing it
- **Boomerang** — returns to owner after max range
- **Ricochet** — bounces off walls `ricochetCount` times and stops at the next. A bounce is a
  quarter turn away from the wall, not a mirror's reflection (at 45 degrees they are the same):
  the shot keeps going the way it was along the wall. Square on it has no such way, and turns
  north off a wall to its east or west and west off one to its north or south; into a corner, or
  onto the outside of one from the diagonal, it goes back the way it came (`Projectile.ricochet`).
  Never off a fence or the map's edge, and a shot that flies through walls meets none to bounce
  off, so none is given any. `RicochetTest`
- **AoE splash** — area damage on hit or at max range, with an optional freeze, stun or root
- **Explosions** — center/edge damage with blast radius
- **Pass-through** — can ignore players or walls

## On-Hit Effects
13 effect types applied when projectiles hit players. A def carries one in `onHitEffect` and any
more in `alsoOnHit` (a dart that poisons and slows, a horn that knocks back and stuns): everything
reads `ProjectileDef.onHitEffects`, both in order, direct hits and blasts alike. The Vampire's Bat
Swarm freeze used to be a special case in `GameInstance`; it is an effect in its def now.

**An explosion deals its blast and nothing else.** A def that `explodesOnPlayerHit` goes straight to
its `explosionConfig` blast, which applies no on-hit effect, so the Inferno's Inferno Blast and the
Pilot's Napalm Strike have never burned anyone. A splash (`aoeOnHit`, `aoeOnMaxRange`) does apply
them to everyone it catches, which is why the Chef's Flambé is a splash.
- `Freeze(durationMs)`, `Stun(durationMs)`, `Launch(durationMs)`, `Root(durationMs)`, `Slow(durationMs, multiplier)`
- `Burn(totalDamage, durationMs, tickMs)`, `Poison(totalDamage, durationMs, tickMs)`
- `Push(distance)`, `PullToOwner`, `VortexPull(radius, pullStrength)`
- `LifeSteal(healPercent)`, `SpeedBoost(durationMs)`, `TeleportOwnerBehind(distance, freezeDurationMs)`

**A stun is a freeze wearing different clothes.** `Player.tryStun` sets the same `frozenUntil`
timer with the same rules (refused while frozen, CC-immune or phased) and the same CC immunity
after it, so every "is frozen" gate in the server, the client and the bots holds a stunned
player without knowing stuns exist. All `stunnedUntil` adds is which of the two the client
draws — stars round the head instead of frost (`StatusEffectPainter.drawStunnedEffect`). Splashes
carry one through `AoESplashConfig.stunDurationMs`, beside `freezeDurationMs`/`rootDurationMs`.

**A launch is a stun in the air.** `Launch` knocks its target up for as long as it stuns them
(`Player.tryLaunch`: `tryStun`, the same rules and CC immunity, and `airborneUntil` set to the
stun's end). Every update about them carries flags2 bit 3 beside the stun's, and every client draws
them lifted off their shadow on an arc (`PlayerPainter.airLift`: up fast, hanging, down as the stun
ends, 30 units at the top), the stun's stars over them. It is drawn only: nothing in the air dodges
or is hit any differently. The Samurai's Crescent Cut is the one in the roster (1s).
`MeleeKitsTest`, `GameClientStatusTest`.

**A poison is a second damage-over-time slot, not a second kind of burn.** It has its own
ticks and owner on `Player`, so a poison and a burn run at once — sharing burn's slot,
whichever landed second wiped the first out. `GameInstance.tickPlayers` ticks both every 200ms
(`tickBurn`, `tickPoison`), and a kill is credited to whoever cast it (`Attrs.CausePoison`).

A poison counts its ticks rather than timing out (`Player.takePoisonTick`): each falls due a
whole `tickMs` after the one before was *due*, it lasts until the last one has landed, and the
damage left is spread over the ticks left, so it deals exactly its total. The update for its
last tick goes out without the flag, which is how clients hear it is over. Nobody regenerates
while poisoned, between its ticks as well as on them.

**A burn does not deal its listed total**, and is left that way here so burns play as they did.
It times out on the clock (`isBurning` is `now < burnUntil`) and schedules each tick from when
the last one actually landed, so on a 200ms server tick every bite is late, the last falls after
the deadline, and the per-tick split truncates: the roster's burns deal 60-80% of their totals
(`Burn(15, 3000, 750)` does 9, `Burn(12, 3000, 750)` 9, `Burn(20, 4000, 800)` 16). What one
deals is `Burn.dealt` (its bites on the player tick, `Constants.PLAYER_TICK_MS`, times what each
takes), which is the number the character panel shows and an ability's description must give
(`AbilityDescriptionTest`; the Rune Trap said 40 for a burn that takes 56); `TimedEffectsTest`
holds every burn in the roster to it, bite by bite, whenever in the tick it lands. Tune burns
by what they deal, or move them onto the poison's rules and retune. Regen is off for as long as
a burn lasts, as for a poison. It used to be off only on the ticks the burn bit, and at a melee
character's 3 HP a second regen healed most of a burn back between bites.

**A blast carries the same on-hit effect a direct hit would.** The `ProjectileAoEHit` case used
to apply only the holds and the burn and drop the rest, so no slam could push or pull, the
Necromancer's Soul Harvest ("healing from damage dealt") healed nothing, and the Cyborg's
Overclock boosted nobody. Life steal off a blast heals by the splash damage the event carries,
because a slam's own `effectiveDamage` is 0. `TeleportOwnerBehind` stays direct-hit only: it
needs one target to land behind, not a crowd. A slam whose on-hit effect is a `SpeedBoost` is a
self-buff, so it lands on the caster at cast time (`GameInstance.applyCastSelfBuff`) whether or
not anyone is standing in it: every self-haste in the roster is one (design/characters.md, *No
volleys of more than three*).

**A speed boost lasts as long as the server says.** Every update about a boosted player carries
how long the boost has left (`PlayerUpdatePacket` bytes [59-60]), and the player's own client
walks it for that long; the one that starts it goes to them over TCP as well. Only the flag used to
cross the wire, and each client took it as a second's boost, re-armed by the next update to carry
it: a player at full health hears none between a cast and the next hit, so the Cyborg's 4s
Overclock was walked for one, and the Wolf's 2s Claw Swipe boost for half of it. A haste of our
own is walked from its cast (`LocalPlayer.hasteCast`). `GameClientStatusTest`, `KitReworkTest`.

**A hold, a root and a slow last as long as the server says, too.** Every update about a player
carries how long their freeze or stun, their root and their slow have left (`PlayerUpdatePacket`
bytes [61-63], 20ms steps rounded up, 5.1s at most), and every client holds, roots and slows them
for that long — their own client above all, which lets them go a trip down the wire after the
server does, never before. Only the flags used to cross the wire: each client armed a guess when
one first came (5s for a hold, 3s for a root or a slow) and lifted it at the next update without
it, and nothing is sent when an effect runs out. So a player was held until the server next said
anything about them: a regeneration tick, up to most of a second after a 400ms stun had ended,
and at full health nothing at all, so a Snare's 2s root held its victim for 3.
`GameClientStatusTest`, `OnHitEffectsTest`, `PacketRoundTripTest`.

**A push lands once a cast, and is drawn as a shove.** Everything one press of an attack fires is
one `Cast` (in `Projectile.scala`: a fan's projectiles, which the client sends as a spawn
request each and `PacketValidator.castFor` groups, as bots' fans are grouped where they fire them;
the Tidal Wave was a fan of five waves until it became one great one). A
cast pushes a player once, however many of its projectiles strike them, straight away from where
it was fired (a blast's push, out from where it went off), and the rest of it then flies through
them. Each projectile used to push on its own, from wherever the last push had left the player and
from wherever its caster had walked to since: close in, where a fan's waves overlap, the Tidal Wave
threw a player 3, 6, 9 or 15 cells in a single tick and a fan of gusts up to 25, where now they
push 3 and 5 wherever the player stands (2.8 to 3.6 and 4.5 to 5.7 where the push runs across the
grid at an angle). The damage
is as it was: every projectile that strikes before the push deals its own. The server counts each
push as a knockback as well as a server move (`Player.recordKnockback`, carried in every update
about the player), and every client draws the move as a slide from where it drew them, off the
mark faster than anyone runs and slowing to a stop over ~200ms (`KnockbackSlide`; see
design/networking.md). Drawn where the server put them, a pushed player vanished and reappeared
cells away, turned to face the way they were thrown, and on other screens most pushes played a
teleport's flash (it plays for any jump of more than three cells along the grid's rows and
columns). `OnHitEffectsTest`, `GameClientKnockbackTest`, `RemoteMotionTest`.

**A pull to the thrower is drawn as a drag.** `PullToOwner` (a hook, a rope, a tongue, a tentacle,
a grab) puts its catch on the thrower's own cell at once, and the server counts that as a knockback
too (`PlayerSync.pullToOwner`), so every client slides the catch in along the pull as it slides a
shove, where it used to jump them there with a teleport's flash. The projectile is drawn holding on
to them all the way in and is then reeled back to its thrower, and one that misses is reeled back
empty-handed (client/render/projectiles/CLAUDE.md, *Pulls are tied to whoever is pulling*).
`OnHitEffectsTest.everyoneIsToldAPullWasAKnockback`.

**A fighter's pull holds its catch.** A pull alone left its catch free to walk straight off the
thrower's cell, so every melee character's and skirmisher's pull carries a `Stun(1000)` after the
`PullToOwner` (design/characters.md, *A fighter can finish what it starts*): the catch is on the
thrower's cell at once and held there for a second from that moment, of which the drag is drawn over
the first fifth. They are two server moves, the pull (a knockback) and the hold, told to the catch
over TCP one after the other; the second carries no new knockback, and no client takes it for a
jump (`GameClientKnockbackTest`). A catch nothing can hold just then (inside the second and a half
after another hold) is pulled all the same and not stunned. A ranged character's pull only pulls:
the Gladiator's rope is a type of its own for that (`LASSO`), the Puppeteer and the Pirate keeping
the `ROPE`. `MeleeKitTest`, `MeleeKitsTest`.

## Where a hit lands

- **Projectile collision uses the drawn tile extents** — `Projectile.getCellX/Y` is the cell
  round `x`, `y` (tiles are drawn centred on integer coordinates). Truncating put
  walls and map edges half a tile off their sprites, which is what made projectiles glitch
  into walls and off the map. A stopped projectile then sinks into the face it struck rather
  than blinking out, and wall-passers are drawn flying over the terrain.
- **On the line between two cells, a shot is in the one it is flying into**
  (`Projectile.cellEntered`, by its heading on that axis). A shot at a whole cell a tick lands on
  those lines exactly, every other sub-step, and `floor(x + 0.5)` gave the line to the cell east
  and south of it whichever way the shot was going: flying east or south it stopped at a wall's
  face, flying west or north half a cell inside it, where an explosive then went off, on the far
  side of a one-cell wall from its target as often as not. The client asks the same question
  (`TerrainImpact.cellToward`, `NetProjectile`). Found by turning scenes eight ways
  (`SymmetryTest`), which is also what holds the next two.
- **A line of sight that only grazes a corner is not blocked by it.** `terrainBetween` looks
  along the way from a shot to a player in quarter cells; a sample that falls exactly where four
  cells meet belongs to none of them, and was given to the south-east one, so the same shot at the
  same player past the same corner was a hit from one side and sheltered from the other.
- **Of two as near as each other, a shot strikes the same one wherever they stand.** One either
  side of its line, at the same distance to the hundredth: the one with the lower id, where it was
  whichever the grid listed first, which went by where on the map they stood.
- **Players are hit at the centre of their cell** — for the same reason: a player is drawn,
  and fires from, world `(x, y)`, so hits, splash, blasts and slams measure to there
  (`Projectile.withinPlayer` / `distanceToPlayer`). Measured from `(x + 0.5, y + 0.5)`, a shot
  from one side connected a cell sooner than from the other, and a ground slam reached a cell
  further south-east of its caster than north-west. `CombatTest` pins it.
- **A wave strikes where its water is.** The Tidal Wave and the Gust are drawn with their bulk
  trailing back from their leading edge (the wave's ridge of water, a gust's curls, cloud, whirlwind
  or eagle of wind, client/render/projectiles), which is where the projectile is, so a hit circle round
  that edge struck a player up to 1.8 cells ahead of the water, and pushed them away before it had
  visibly reached them. Their circle trails the edge (`ProjectileDef.hitCentreBehind`: 1.0 for the
  wave, 1.2 for the gust, whose sub-steps are shorter), though never back past the first place it
  is checked, a sub-step out from its spawn, where it would catch players beside its caster. So it
  reaches 0.6-0.8 of a cell ahead of the water and as wide as it did, and each flies a cell
  further than it did: over every cell round its caster, straight and diagonal, the Tidal Wave,
  the fans of gusts there were then and the Gust struck exactly the players they struck before,
  only when the water reached them. The Tidal Wave is wider since (2.4 cells either side, one great
  wave for the fan of five): it reaches the cells beside its caster, as that fan's outer waves did,
  but none behind. `ProjectileHitTest`, `OnHitEffectsTest`.
- **A melee swing strikes wide, and no further ahead.** A hit circle is 1.8 cells for most shots
  and 3.7 or 4.0 for a melee primary, which has to find someone a cell or two from where its player
  sees them, and a swing's hangs back a cell and a half behind it (`hitCentreBehind`, as a wave's
  does), so that ahead of the swing it reaches what a narrow one did. A boomerang's stays on its
  thrower's side of it on the way back. The projectile tick looks for whom a shot strikes round the
  centre of its circle (`Projectile.hitCentreX`, `PlayerGrid`), which shows it four cells round
  that: no circle is wider (design/characters.md, *A melee swing strikes wide*).
- **A wall shelters whoever stands behind it.** A hit radius (1.8 to 4 cells) reaches past a
  wall right in front of a player, so a shot drawn stopping at a fence hit whoever stood behind it:
  from a cell behind, 26 of the roster's 48 single-target shots did. A direct hit now needs the
  straight way from the projectile to the player clear of terrain that stops that projectile
  (`ProjectileManager.terrainBetween`, looked along in quarter cells: the rule a barrier's shelter
  keeps), so only a fence stands in the way of what flies over walls, and someone standing in a
  fence put down on them is still hit from outside it (neither end's own cell counts). Splashes,
  slams and blasts still reach through walls, as before. `CombatTest.nobodyIsHitThroughAWall`.
- **A shot is stopped by a wall right in front of its shooter.** A shot starts a cell out from where
  it was fired, and its sub-steps were judged only where each ended, so a step of exactly half a
  cell (a speed of 0.5 or 1.0 a tick) carried it from that first cell straight into the next: fired
  east or south, fifteen types flew through a fence or a one-cell wall their shooter stood against,
  for their whole range, while the aim lane and the bots' line of fire had them stop there. The
  first tick now judges the cell it was put in, as every sub-step's end is
  (`ProjectileManager.stopsWhereItIs`), and the client's flight does the same from a SPAWN
  (`NetProjectile`). A slam, which doesn't fly, still goes off where it lies.
  `CombatTest.aShotStopsAtAWallItsShooterStandsAgainst` fires every type in every direction at
  one, and `ProjectileFlightTest` holds the client to it.
- **A shot strikes the nearest of those it reaches.** A radius often takes in two players at once
  (point blank, one behind the other), and the shot struck whichever the projectile tick's grid
  listed last: fired east, the one in front was passed through untouched and the one behind hit.
  `CombatTest.aShotStrikesTheNearestOfThoseItReaches`. That grid (`PlayerGrid`, squares of 4
  cells) only shows a shot the squares round the centre of its hit circle (where it is, or behind
  that for a wave or a melee swing: `hitCentreBehind`), which is as wide as any circle may be:
  `PlayerGridTest` holds it to the roster's widest.
- **Water doesn't stop a shot, nor lava.** Everything nobody can walk on stops a projectile — walls,
  cliffs, trees, rocks — but water, shallow or deep, and the volcano's lava, which it flies over as
  it does over the ground: they lie level with it (`Tile.stopsProjectiles`,
  `WorldData.stopsProjectile`; lava stopped shots until the volcano maps were made, 2026-11-14, when
  no map had any: a river of it that walled off every shot was a wall drawn as a river). A river or a pond used to be
  a wall to every shot but the wall-passers'. The server (`Projectile.hitsTerrain`, and
  `Projectile.ricochet` for which face of a wall standing in water a shot struck), the client
  (`TerrainImpact.blocks`, which `NetProjectile` flies up to and a DESPAWN walks back from) and
  the bots (`BotCombat.lineOfFire`, whether a shot would reach its target) ask the same question,
  cell for cell: were they to differ, the client would hold a shot at the water's edge that the
  server flies on from, and a bot would hold its fire across water. Nobody can stand on water all
  the same, so a push or a vortex stops at its edge (`Teleport.slide`), and so does a thrown
  trap, which is not a projectile. A pull to the thrower (a hook, a whip, a tongue) is the one
  thing that carries a player across: it lands its catch on the thrower's own cell whatever lies
  between, as Reap's always has through walls.

## Item Types
8 item types (defined in `ItemType.scala`): Gem, Heart, Star, Shield, Fence, and since 2026-12-07 the
Blood Drop, the Cross and the Arrow (the keys 1 to 8 use them in that order: Heart, Star, Gem, Shield,
Fence, Blood Drop, Cross, Arrow; a controller's D-pad the first four, and with its right bumper held the
cross, the arrow, the blood drop and the fence). All eight lie on the ground and are sold in the MMO's
shops. The last three's rules are `server/game/ItemEffects`', for a player's use (`ItemRequests`) and a
bot's (`BotItems`) alike:

- **A blood drop is life steal for five seconds** (`Constants.LIFESTEAL_DURATION_MS`): every point of
  damage its user deals heals them as much, up to their health. Every blow that lands is told to the
  registry's witness (`ClientRegistry.struck`), and the witness heals whoever struck if a drop runs in them
  (`drinkBlood`); a burn's or a poison's bite heals whoever put it on (`Vitals`). It is the user's own blows
  only: a hireling's or a traveller's heal nobody. The dead heal nothing, a shot that lands after its
  shooter fell included. Everyone sees it on them (byte [49] bit 7 of an update,
  `PlayerUpdatePacket.LifeStealFlag2`: a crimson pool at their feet and drops of blood drawn in to them,
  `StatusEffectPainter.drawLifeStealEffect`), and is told as it runs out (`lifeStealWearsOff`, on the
  player tick), since nothing else is said of someone whole standing still: each client keeps it from when
  it first heard for as long as a drop lasts, and takes it off at the first update without it. A respawn
  ends it (`Lives`), a gate carries it (`Carried.lifeStealMs`).
- **A cross heals its user and their side round them**: everyone within `Constants.CROSS_HEAL_RADIUS` (six
  cells) of where the server has them who is on their side (`healsAlongside`: themselves; their team in a
  match of teams, none in a free-for-all; in the MMO's world the traveller walking with them and their
  hirelings, never someone else's, a mob or a town's people), each healed `Constants.CROSS_HEAL_SHARE` (half)
  of their own health, the dead not at all. Through walls, as a splash reaches. Each healed is told to
  everyone, and the cross's use to whoever is in sight as an ITEM_UPDATE USE where it was held up, which
  every client draws there: a ring of green light going out over the ground as far as it heals, a cross of
  light rising over its holder, little crosses rising round (`DeathAndTeleportPainter.drawHealBursts`). A
  heart is all of one's own health; a cross half of everyone's.
- **An arrow is a heavy shot in a straight line where its user aims**: a projectile of its own
  (`ProjectileType.ITEM_ARROW`, made from the Ranger's `ARROW` in `roster/ItemShots`: 40 damage, 26 cells,
  a little quicker, through the first it strikes to the next), loosed by the server from where it has its
  user along the heading the client sends with the use (ITEM_UPDATE bytes [43-50], a unit heading of the
  world's toward the pointer; the way they face with the pointer on them), whatever they play. It is refused
  and given back as a shot is: no heading, held (frozen or stunned), phased, in the opening's ceasefire, or
  as many of theirs in flight as anyone may have; the client keeps it while held, phased or in the
  ceasefire and sends nothing. It is drawn as the arrow lying on the ground is: the Ranger's arrow, bigger, in the item's
  own orange feathers with a white band, red lashing and a blue-steel head, and heard
  as his shot; a gem doubles its pace as any shot's.

A bot drinks a blood drop with whoever it fights within eight cells, holds up a cross under half its health,
and looses an arrow at whoever it fights within eighteen cells with a clear line to them (a world's own bot
only where it would hold any shot's fire for a bystander: `WorldBots.bystanderInTheWay`). The numbers
(five seconds, six cells, half, 40 damage) are my calls, unconfirmed. `ItemTest` (each rule, broken by hand
and caught), `HiresTest`, `EscortsTest` and `GameClientMatchTest` pin them.

What each does is `ItemType` and GameInstance (the server applies it); the client uses one
(GameClient's Items: a star's jump is picked with `Teleport` so the server agrees with it). What each
does in a line is `ItemType.description`, which a shop's card in the MMO's world says beside it: there
every item that lies on the ground is also sold, for gold (design/mmo.md, *Shops*), none lies on a
building's floor, and no fence goes up on or within two cells of a gate's pad or a building's door
(`Crossing.FenceClearCells`: a fence never comes down in a world that doesn't end, and a door is three
cells wide); the cells of a fence clear of every pad still go up, and one with none is given back.

- **An item is picked up within reach, while there is room.** It is a player's once they are
  within two cells of it (`ITEM_PICKUP_RADIUS`, from their cell to its cell, as
  `ItemManager.checkPickup` measures) and carry fewer than ten (`MAX_INVENTORY_SIZE`, every kind
  together). The server checks on every step it accepts and on every projectile tick
  (`GameInstance.pickUpItemsInReach`). Only a step used to: an item that appeared beside someone
  standing still lay there until they moved, and so did one they had had no room for after they
  used an item to make some. Bots pick up on their own tick (`BotItems`), practice's passive ones
  never, and nobody on their way out through a gate or a door of the MMO's world (their inventory was carried as
  they stepped onto its pad: one handed them after went nowhere). A full inventory leaves the item where it lies, and the HUD says so (`HudPainter`): how
  many we carry beside the slots ("7/10", amber at ten) and, while an item is within reach,
  "Inventory full: use an item to make room". Nothing said it, and an item a full player stood on
  looked like an item that couldn't be picked up — the cap is reached in a minute or two of
  picking up without using.
- **A respawn is alive only at its spawn** (`Lives.respawn` heals last). Healed first, the player
  stood alive where they died until placed, and the tick could hand them an item lying there, into
  the inventory the respawn was clearing.
- **No client hears of an item's pickup before it hears of the item.** The server sends an item's
  SPAWN and its PICKUP from different threads, and the spawner used to put an item on the ground
  before sending its SPAWN. A pickup in between (a bot's tick, a step, the projectile tick) sent
  its PICKUP first, and a client that heard them in that order kept the item on its ground for
  good, where nobody, with room for it or not, could pick it up: a crowded free-for-all on the
  Cell, its bots standing by wherever items appear, showed one. It is less rare than the
  microseconds between the two make it sound, as the spawner's minute is a multiple of the bots'
  tick and of the projectile tick: one falls the same few milliseconds after every batch, all
  match. Now the spawner sends the SPAWN and only then puts the item down
  (`ItemManager.randomItem`, `GameInstance.spawnItemBatch`), and the client still drops a SPAWN
  for an item it has seen picked up (GameClient's Items), as a joiner's catch-up can be overtaken
  the same way. With the spawner held up between the two for 50ms on a crowded Cell, the old code
  left 12 such items on a client's ground in three minutes, and either fix alone none.

`ItemTest`, `RespawnTest` and `GameClientMatchTest` pin these, and the golden frame
`meadow_inventory_full` holds what the HUD shows of a full inventory. How an item is drawn, on the
ground and in the inventory, and what shows of one appearing and being taken:
client/render/CLAUDE.md, *An item is drawn as the characters are*.
