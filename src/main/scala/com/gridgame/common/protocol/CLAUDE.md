# common/protocol

The wire: every packet's layout, serialization (`PacketSerializer`) and signing (`PacketSigner`), the
datagram a server's packets go by UDP in (`PacketBatch`), and how a server's TLS identity is written
(`ServerIdentity`). What
the server trusts of a packet, who owns a player's position and what a session is are in
design/networking.md.

80-byte packets (64-byte payload + 16-byte HMAC-SHA256) over TLS-encrypted TCP (reliable) and HMAC-signed UDP (fast updates), using Netty; what the server sends by UDP goes a tick's packets for a player to one datagram, under one HMAC (*A tick's datagram*, below). Byte order: BIG_ENDIAN.

## Packet Format

```
┌─────────────────────────────────────────────────────────────┐
│                     80 bytes on wire                        │
├──────────────────────────────────────────┬──────────────────┤
│  64-byte payload (PACKET_PAYLOAD_SIZE)   │  16-byte HMAC    │
│  [0]     Packet type ID                  │  Truncated       │
│  [1-4]   Sequence number                 │  HMAC-SHA256     │
│  [5-20]  Player UUID                     │  (or zeroed      │
│  [21-63] Type-specific data              │   if pre-auth)   │
└──────────────────────────────────────────┴──────────────────┘
```

Serialization uses `Constants.PACKET_PAYLOAD_SIZE` (64 bytes). Transport uses `Constants.PACKET_SIZE` (80 bytes). The HMAC is an outer layer — `PacketSigner.sign()` wraps a 64-byte payload into an 80-byte signed packet, and `PacketSigner.verify()` unwraps it back.

## A tick's datagram

Every datagram the server sends is a batch (`PacketBatch`): the packets one player is sent in one
tick of their match, under one signature (design/networking.md, *One datagram a tick*). A packet
never goes by UDP alone from the server, and the client takes nothing else by UDP; what a client sends
the server is still a packet a datagram, 80 bytes, as above.

```
┌──────────────────────────────────────────────────────────────────┐
│          18 + body bytes on wire (64n for n whole packets)       │
├──────┬──────┬───────────────────────────────┬────────────────────┤
│ [0]  │ [1]  │ [2, 2 + body)                 │ 16-byte HMAC       │
│ 0xB0 │  n   │ n packets, each its 64 bytes  │ over everything    │
│      │      │ (a step: its 11), as sent     │ before it          │
└──────┴──────┴───────────────────────────────┴────────────────────┘
```

- `0xB0` (`PacketBatch.Marker`) is no packet type: what a datagram carries is read as packets only
  once it has been opened as a batch.
- Each payload is a packet as `serialize` writes it, read as any packet is, and each keeps its own
  sequence number (and a projectile's, its tick): nothing about a packet changes by being batched.
- **A packet's first byte, its type, says how long it is in a datagram**: 64 bytes, but a
  `PLAYER_STEP`'s eleven (below; `PlayerStepPacket.entrySize`). Opened, every packet comes out as
  its 64 bytes, a step's written out in full (`PlayerStepPacket.expand`), so whatever reads a
  datagram's packets — the client, its recording, a test — reads each as it reads any packet.
- At most 18 whole packets' worth, 1,152 bytes of them (`PacketBatch.MaxBody`), within
  `PacketBatch.MaxBytes` (1,200), so no datagram is broken into fragments on any path: 18 packets,
  or more where some are steps (104 of those alone). A tick with more for a player sends them more
  datagrams (`PacketBatch.fitting`).
- The HMAC is HMAC-SHA256 over bytes [0, 2 + 64n) with the recipient's session token, truncated to
  16 bytes; zeros for a player who has no token yet, whom no client would take it from.
- Taken whole or not at all (`PacketBatch.verify`): a datagram that isn't a batch, is cut short or
  padded, says it carries another number, or isn't signed with the session's token (or, for a while
  after a renewal, the one it replaced) is dropped. A packet in a good one that doesn't read as a
  packet is dropped alone. `PacketBatchTest`.

Text travels in fixed fields (a name in 21 bytes, a lobby's in 24, a chat line in 42), as UTF-8,
zero-padded, read up to the first zero. What doesn't fit is cut at the last whole character
(`SerializeUtil.putText`): cut at a byte count, a character of two or three bytes was cut in half
and read at the far end as "�". The login's username and password are the exception, still cut at
a byte count: the account database holds every password by that cut, and a username is ASCII.

Whatever bytes arrive are read as a packet or refused with an `IllegalArgumentException`, which the
handlers count as malformed and drop; nothing else may come out of `deserialize`. A packet once read
is the same packet written and read again. `PacketFuzzTest` throws hundreds of thousands of random
payloads at both, and every packet's fields round-trip in `PacketRoundTripTest`.

`PLAYER_UPDATE` is the packet with the most in it, and the one new fields keep being found for.
Its payload:

| Bytes | Field |
|---|---|
| [21-28] | position x, y |
| [29-32] | colour (ARGB) |
| [33-36] | timestamp, which nothing reads; from a world told by range, the player's alias there (`getAlias`: the short number its steps name them by, below) |
| [37-40] | health |
| [41] | charge level (0-100) |
| [42] | effect flags: 0x01 shield, 0x02 gem, 0x04 frozen, 0x08 phased, 0x10 burning, 0x20 speed boost, 0x40 rooted, 0x80 slowed |
| [43] | character id |
| [44] | team id |
| [45-48] | server moves (see *Position authority*) |
| [49] | effect flags 2: bit 0 stunned, bit 1 poisoned, bit 2 barrier up, bit 3 knocked up (only with bit 0), bit 4 wanted by a town of the MMO's world (`Townsfolk.WantedFlag`: design/mmo.md, *Townsfolk*; from the server only), bits 5-6 how drunk (`Tavern.flagsOf`, `levelIn`: 0 sober, 1 tipsy, 2 drunk, 3 smashed: design/mmo.md, *Taverns*; from the server only), bit 7 a blood drop's life steal (`PlayerUpdatePacket.LifeStealFlag2`: design/combat.md, *Item Types*; from the server only) |
| [50-51] | aim angle, `angle / 2pi * 65536` (`PlayerUpdatePacket.encodeAimAngle`) |
| [52] | slow strength as a percentage (0-100): how fast the player moves while slowed |
| [53-54] | how long a raised barrier has left, in ms (server -> everyone; 0 otherwise) |
| [55-58] | knockbacks: how many of the server moves were pushes (server -> everyone; 0 from a client), so a client draws the move a new one made as a shove |
| [59-60] | how long a speed boost has left, in ms (server -> everyone; 0 otherwise): the boosted player's own client walks it for that long |
| [61] | how long a freeze or stun (the hold) has left (server -> everyone; 0 otherwise), in 20ms steps rounded up, 5.1s at most (`PlayerUpdatePacket.encodeEffectMs`): every client holds the player for that long |
| [62] | how long a root has left, the same way |
| [63] | how long a slow has left, the same way |

Every byte of it is in use. The server numbers everything it sends from one count
(`Outbox.nextSeq`), so a client can tell the newer of two updates about a player, and takes only
the newest word on each (design/networking.md, *Position authority*).

A stunned player has both 0x04 and flags2 bit 0 set: the freeze bit is what holds them, the
stun bit only says what to draw. A knocked-up player (a `Launch`) has flags2 bit 3 as well, for as
long as the stun under it, and is drawn in the air over their shadow. Byte [49] bit 2 is a raised barrier, bytes [50-51] the way
it faces and [53-54] how long it has left (see *Barriers*): a client sends its aim there while
its barrier is up, and the server writes the barrier's facing and its remaining time. All are 0
otherwise.

## Packet Types (28 total)

| ID   | Name              | Transport | Description                    |
|------|-------------------|-----------|--------------------------------|
| 0x01 | PLAYER_JOIN       | TCP       | Player enters game             |
| 0x02 | PLAYER_UPDATE     | UDP       | Position/health updates (from the server, in a tick's datagram; and its own state to a player, by TCP, after a server move) |
| 0x03 | PLAYER_LEAVE      | TCP       | Player disconnects             |
| 0x04 | WORLD_INFO        | TCP       | The map's file under worlds/ (a zone's with its folder: `realm/cinderlands_tavern.json`), up to 55 bytes: its first 27 in [37-63], where an older client reads them, and the rest in [5-32] (zeros for a name of 27 or fewer, written as it always was, and from a server before 2026-11-27). With 27 alone, three taverns' names were cut and their clients refused them |
| 0x05 | HEARTBEAT         | UDP       | Keep-alive signal              |
| 0x06 | PROJECTILE_UPDATE | UDP       | Projectile movement (from the server, in a tick's datagram) |
| 0x07 | ITEM_UPDATE       | TCP       | Item spawns, pickups and uses: [21-28] x, y, [37-40] the item's id, [41] the action (`ItemAction`), [42] its type, [43-50] an arrow's heading (two floats, a unit heading of the world's; zeros for anything else). A USE from the server, to whoever is in sight, is someone's use of an item where (x, y) says (a bot's every item, anyone's cross), for the client to draw |
| 0x08 | TILE_UPDATE       | TCP       | Tile changes                   |
| 0x09 | LOBBY_ACTION      | TCP       | Lobby operations               |
| 0x0A | GAME_EVENT        | TCP       | Kills, the clock, the match's opening |
| 0x0B | AUTH_REQUEST      | TCP       | Login/register, a refresh login, a logout (below) |
| 0x0C | AUTH_RESPONSE     | TCP       | Auth result                    |
| 0x0D | MATCH_HISTORY     | TCP       | Game statistics                |
| 0x0E | RANKED_QUEUE      | TCP       | Ranked matchmaking             |
| 0x0F | LEADERBOARD       | TCP       | Rankings                       |
| 0x10 | SESSION_TOKEN     | TCP       | Session token delivery (post-auth, and its renewal an hour in, signed with the token it replaces) |
| 0x11 | CHAT_MESSAGE      | TCP       | Lobby and match chat           |
| 0x12 | TRAP_UPDATE       | TCP       | Traps placed, sprung, removed  |
| 0x13 | REFRESH_TOKEN     | TCP       | The login's refresh token (server -> client): [21-52] the token, [53-60] when its login runs out (epoch ms) |
| 0x14 | SESSION_END       | TCP       | Why the server is closing the session (server -> client): [21] REPLACED (logged in elsewhere) or REVOKED (logged out) |
| 0x15 | COOLDOWN_RESET    | TCP       | R: a player's ability cooldowns reset (below) |
| 0x16 | PROBLEM_REPORT    | TCP       | A player's problem report: asked for, given a ticket or refused, kept under its code (below) |
| 0x17 | MATCH_ASSIGN      | TCP       | Where to play the match that is starting, when a match server plays it, or the MMO's world, which a zone server always does (server -> client; below) |
| 0x18 | PLAYER_STEP       | UDP       | A step in a world told by range: where a player is now, in eleven bytes of a tick's datagram (server -> client; below) |
| 0x19 | QUEST             | TCP       | A quest of the MMO's world: taken, handed in or given up by a client, and the server's word on it (below) |
| 0x1B | ARENA             | TCP       | A tavern's pit in the MMO's world: a client's requests (a challenge, a seat, odds, a bet, to watch, out of a bout), the pit as it stands to everyone in the tavern, and the book's word to one player (below) |
| 0x1A | GOLD              | TCP       | Gold in the MMO's world: the server's word on a player's purse, gold lying on the ground and its taking, the zone's chest and its opening, a client asking to open it, to buy at a shop, to be poured a drink at a tavern, to hire one of a town's people (and let them go) or to adopt a pet (and let it go), the server refusing, a drink drunk, to whoever is in sight, a hireling as the hire stands, to their hirer, and the pets following a player, to them and whoever is in sight of them (below) |
| 0x1C | PARTY             | TCP       | A party of players in the MMO's world: a client's requests (ask someone in, answer an ask, leave, put someone out), the party as it stands to each of its members, and a notice to one player (below) |

A `PLAYER_STEP` (`PlayerStepPacket`; design/mmo.md, *A step is eleven bytes*) is what the MMO's world
sends for an update that changes nothing about a player but where they are. It names them by their
**alias**, the short number the world has for them while they are in it, which every whole
`PLAYER_UPDATE` about them carries ([33-36]); a client that hasn't been told whose an alias is drops
the step. It has two forms: eleven bytes in a datagram, and a packet like any other everywhere
else (a recording, a test), which is what a datagram's is written out as when it is opened.

| | as a packet | in a datagram |
|---|---|---|
| type (0x18) | [0] | [0] |
| sequence number | [1-4] | [1-4] |
| alias | [29-32] | [5-6] |
| x | [21-24] | [7-8] |
| y | [25-28] | [9-10] |

A `PLAYER_JOIN` from such a world (`PlayerJoinPacket.inWorld`) says who a player in sight is, again
and again, and goes by datagram as well as by TCP; where its timestamp goes ([33-36]) it carries
their kills (the high half) and deaths so far, which nobody there could count from the kills they
hear.

An `AUTH_REQUEST` carries one of these `AuthAction`s. The server takes it without checking a
signature: there is no session yet, or (a LOGOUT) the token it carries is the proof. TLS is what
keeps it private.

| Action | Bytes | Meaning |
|---|---|---|
| 0 LOGIN, 1 SIGNUP | [22-41] username, [42-61] password | log in with a password, or make the account |
| 2 REFRESH | [22-53] refresh token | log in with the token an earlier login was given (design/networking.md, *Staying logged in*) |
| 3 LOGOUT | [22-53] refresh token | end the token's login: no reply, and every session of it is closed |
| 4 UPLOAD | [22-37] an upload's ticket, [38-53] its report's id | log a problem report's upload connection in: it becomes that upload, never a session (below) |
| 5 MATCH_JOIN | [22-37] the match ticket | log in to a match server, for the match the player was sent there to play (MATCH_ASSIGN): a session of that server's own, for that match alone; or to a zone server, for the zone of the MMO they were sent into (a ticket good once) |

A `PROJECTILE_UPDATE` carries one of these `ProjectileAction`s:

| Action | Meaning |
|---|---|
| 0 SPAWN | fired (a client's request carries its `AttackSlot` in the projectile-id field) |
| 1 MOVE | where it is now |
| 2 HIT | hit targetId and was used up |
| 3 DESPAWN | stopped by terrain or its range, or an explosive going off |
| 4 PIERCE | hit targetId and flies on |
| 5 BLOCKED | stopped on targetId's barrier, at x, y |

Every projectile packet from the server carries, in its timestamp field [33-36], the projectile
tick it went out on (`ProjectilePacket.getTick`; 30ms apart, counting from 1 in each match). A
MOVE is where the projectile is at the end of its tick; a SPAWN's position holds until the tick
after the one it carries. The client flies projectiles by it (see *Flown between the server's
ticks*).

A `TRAP_UPDATE` carries one of these `TrapAction`s. The packet's own player id is the trap's
owner; its layout is in `TrapPacket`.

| Action | Meaning |
|---|---|
| 0 PLACE | a client asking to put one down (its `AttackSlot` is in byte [44]) |
| 1 SPAWN | it is on the ground here |
| 2 TRIGGER | it went off under the victim in bytes [45-60], and is gone |
| 3 REMOVE | gone without going off: it ran out, its owner left, or a newer one pushed it off |
| 4 REJECTED | the placement was refused; the placer's client gives the cooldown back |

A `GAME_EVENT` says what happened in byte [21] (`GameEvent`): a KILL (the killer's kills and deaths,
the victim in [32-47], who the victim played in [53] (their character's id plus one, read as a
number from 0 to 255: a mob's id runs past 127, and read as a signed byte those were "not said" and
a mob's death a player's; 0 from a server before 2026-11-22), for a client that doesn't know them, the kill made in a zone of the MMO's the
killer has left; and where the victim fell in [54-57]: it goes by TCP at once and overtakes the
tick's datagram with their last steps, which its clients then drop as older; zeros, from a server
before 2026-11-15, leave the body where the client had it; **a victim whose character is a mob's**
(`CharacterDef.isMob`, the MMO's: design/mmo.md, *Mobs*) is a death and no kill: the tally it carries
is its killer's as it stood, and a client counts, lists and announces nothing of it), the clock (TIME_SYNC), the
end (GAME_OVER, a SCORE_ENTRY each, SCORE_END), a RESPAWN (where they come back in [54-57]), the opening (MATCH_OPENING),
in a world told by range SIGHT (the sight cell the server has the player in, its two coordinates in
[54-57], by TCP as it changes) and OUT_OF_SIGHT (the packet's player has gone where this client is
no longer told of them, with the tick's datagram; there a KILL and a RESPAWN go by TCP only to whom
they concern, and with the datagram to everyone else who saw: design/mmo.md, *Told only what is
near*), in a zone of the MMO's world CROSSING (to the packet's player alone, by TCP: what became of
their step onto a gate's pad, `CrossingWord` in [53], the zone the gate leads to in [58], its place in
`WorldRegistry.MmoAllZones` (`mmoZoneIndex`: the nine zones 0-8 as they always were, then the insides of
their towns' buildings, 9-35, a building's door being a gate: design/mmo.md, *Buildings*, then each zone
added since with its three insides, the Hollow 36-39, and after them the adventures beneath the wonders, 56-83, two a
zone: design/mmo.md, *Adventures*; then each zone added after those, its three insides and its two adventures after
it, from 84), **read unsigned** (`GameEventPacket.getZoneIndex`, 0 to 255: a client read it signed until 2026-12-12,
where a place past 127, eight zones more, was the hub's): GOING, from the zone they leave as they go, the cut after which the client
takes nothing that zone says, or, naming the zone they are in, as they are moved with it to its copy on
another server, theirs draining (design/mmo.md, *A zone server drained*); IN_A_FIGHT, FULL or NO_ROOM,
the step refused, from the same zone;
TO_THE_HUB, from the server they are logged in to, the zone across couldn't be had and they go to the
hub instead: design/mmo.md, *Crossing*), in an adventure's hall of the MMO's world WAVE (to everyone in it, by TCP, as it changes and to each arrival:
`WaveWord` in [53], COMING, UNDER_WAY, CLEARED or FALLEN, the wave in [28-29], how many of it are left in [30-31] and the
seconds until the next begins in [24-27]: design/mmo.md, *Adventures*), and
MATCH_INFO, the match's own id in [32-47] (the target's field) and its lobby's in [22-23]: sent as
a match begins, after GAME_STARTING and before WORLD_INFO, and first of all to anyone joining it, so
a problem report can name the match it is about (lobby ids are used again; a match's id never is).

A `LOBBY_ACTION`'s actions are `LobbyAction`'s (`LobbyActionPacket.scala`): a lobby's, practice's
(`PRACTICE_START`), and the MMO's, `MMO_JOIN` (19): the client asks to go into the world as the
character in [53], and is answered JOINED and GAME_STARTING, then sent the world as a rejoin is sent
a match, or ACTION_FAILED (design/mmo.md; `LobbyFailure.HUB_FULL`, 7: the hub's zone at its seats,
where everyone comes in).

A `COOLDOWN_RESET` carries one of these `CooldownResetAction`s in byte [21] (design/characters.md,
*R resets the cooldowns*). A reset the server takes says nothing back: the client had its abilities
ready from the press.

| Action | Meaning |
|---|---|
| 0 REQUEST | a client's R: reset my ability cooldowns |
| 1 REJECTED | the server refused it (to that player only): [22-25] how long R's own minute still has, in ms, if that was why, 0 if it was anything else (dead, held, phased, the ceasefire); the client puts its cooldowns back |

A `QUEST` (`QuestPacket`; design/mmo.md, *Quests*) carries one of these `QuestAction`s in byte [21]
and the quest's id (`QuestDef.id`) in [22], **read unsigned**, 0 to 255 (`QuestDef.MostIds`: 84 are taken and a zone
brings six; read signed until 2026-12-12, a quest past 127 was nobody's), to and from the one player it concerns (but AWAY, to
everyone in a zone), by TCP, on their connection to the zone they are in. Nothing is taken on a client
ahead of the server's STATE.

| Action | Bytes | Meaning |
|---|---|---|
| 0 ACCEPT | | client: take this quest from its giver, whom I stand by |
| 1 TURN_IN | | client: hand it in to its giver, whom I stand by, every kill made |
| 2 ABANDON | | client: give it up, wherever I am; its kills are lost |
| 3 STATE | [23] where the player is with it (`QuestState`: 0 not held, 1 under way, 2 handed in), [24-25] its kills (an escort's: 1 while its traveller walks with them, `Escort.With`), [26] what changed (`QuestChange`: 0 SYNC, nothing, the log told again to an arrival; 1 ACCEPTED; 2 PROGRESS, a kill counted; 3 TURNED_IN; 4 ABANDONED; an escort's: 5 LOST, its traveller fell and it failed, no longer held; 6 DELIVERED, brought home, done), [27-42] an escort walking with the player: the id their traveller goes by in this zone (zero otherwise: design/mmo.md, *Escorts*) | server: the quest as it stands; a client announces a change and takes a SYNC quietly |
| 4 REFUSED | [26] why (`QuestRefusal`: TOO_FAR from its giver, or its giver not in this zone; ALREADY taken or handed in; NOT_HELD; NOT_READY, a kill short; DEAD; UNKNOWN; ESCORTING, another escort's traveller walks with them already; NO_ROOM, nowhere for a traveller to stand; TAKEN, the traveller out with someone else, one player in the world having each at a time) | server: the request wasn't taken |
| 5 LOG | | server, to an arrival: forget your quest log; every quest you hold follows, a STATE each |
| 6 AWAY | [5-20] whom the escort's traveller is out with (zero: nobody), [26] 1 out, 0 back where they wait | server, to everyone in the zone the traveller waits in: whether they are out with someone, and their spot empty (said as it changes, and to every arrival, of each traveller of the zone's) |

A `GOLD` (`GoldPacket`; design/mmo.md, *Gold*, *The chest*, *Shops*, *Taverns*, *Hirelings*, *Pets*) carries one of these
`GoldAction`s in byte [21], by TCP, on a player's connection to the zone they are in. A purse is told to its player
alone; gold on the ground, the chest and what becomes of them to whoever is in sight (the tick's
pass, as an item lying there is), and to whoever took or opened it wherever they are; a purchase and its
refusal to the buyer alone; a drink drunk to whoever is in sight of the drinker, and to them wherever they are; a
hire, its refusal and the hireling as it stands to the hirer alone; an adoption's refusal to the adopter alone, and the pets
following a player (a PETS) to them wherever they are and to whoever is in sight of them, with who they are as the pass
introduces them (by TCP to an arrival, in the tick's datagram otherwise: design/mmo.md, *Told only what is near*).
Nothing is counted on a client ahead of the server's word. Byte [39] is the item (its `ItemType` id) of a BUY, a
BUY_REFUSED and a PURSE that SPENT, the drink (a `Drink`'s id) of a DRINK, a DRINK_REFUSED, a DRANK and a PURSE
that DRANK, the look a hireling wears (a character's id) of a HIRELING and a PURSE that HIRED, the pet (a `PetDef`'s id)
of an ADOPT, an ADOPT_REFUSED, a PETS and a PURSE that ADOPTED, and zero otherwise
(and from a server before 2026-11-29); [40-43] how long the drinker is drunk for now, in ms, on a DRANK and a PURSE
that DRANK, how long a hire has left on a HIRELING, and zero otherwise; [44-59] whom: the townsperson asked for on a
HIRE and a HIRE_REFUSED, the id a hireling goes by in the zone on a HIRELING (zero once the hire is over), and zero
otherwise (and from a server before 2026-12-05); [60] the hireling's place in their hirer's party (0 to 5,
`Hireling.MostAtOnce` places) on a HIRELING and a DISMISS, a pet's place (0 to 2, `Pet.MostAtOnce`) on a PETS and a
LET_GO, and zero otherwise; [61-63] the pets following the packet's player on a PETS, a place a byte (a `PetDef`'s id, 0
for an empty place: `Pet.pack`), and zero otherwise (and from a server before 2026-12-09).

| Action | Bytes | Meaning |
|---|---|---|
| 0 PURSE | [22] what the news is (`GoldSource`: 0 SYNC, none, the purse told again to an arrival; 1 GROUND, picked up off the ground; 2 QUEST; 3 CHEST; 4 DROPPED, the player died and dropped it all; 5 SPENT, bought at a shop, [39] what; 6 DRANK, a drink poured at a tavern and drunk, [39] which, [40-43] how long drunk for now; 7 HIRED, one of a town's people hired, [39] the look they wear; 8 STAKED, gold into a tavern's pit's book, a stake or what is behind odds offered; 9 BOOK, gold back from it: a bet's stake with what it won, an offer's gold, everything back from a bout with no winner; 10 ADOPTED, a pet adopted at a shop, [39] which), [27-30] all the player's gold, [31-34] how much was just earned, dropped or spent, [35-36] [37-38] where (x, y: the gold lay, the giver stands, the chest stood, the player fell, the shopkeeper, the barkeep or the townsperson stands) | server: the purse as it stands; a client shows a gain rising from where it was earned, says what a death dropped, what was bought, what was drunk and whom it hired, and takes a SYNC quietly |
| 1 CHEST | [22] how many of its guards are alive, [23-26] the chest's number in its zone (from one: the next chest is the next number), [35-36] [37-38] where it stands | server: the zone's chest is here; said again as its guards fall and come back |
| 2 OPENED | [5-20] who opened it, [23-26] the chest's number, [31-34] what it held, [35-36] [37-38] where it stood | server: it has been opened, and is gone |
| 3 OPEN | [23-26] the chest's number | client: open the chest I stand by |
| 4 REFUSED | [22] why (`ChestRefusal`: TOO_FAR; GUARDED, a guard of it alive; GONE, no such chest, opened already; DEAD), [23-26] the chest's number | server: the request wasn't taken |
| 5 PILE | [23-26] the pile's number in its zone, [27-30] how long ago it fell, in ms, [31-34] how much lies there, [35-36] [37-38] where | server: gold lies on the ground here (a mob dropped it as it died, or a player did); said as it falls, and to whoever comes into sight of it |
| 6 TAKEN | [5-20] who took it, or nobody (it lay too long), [23-26] the pile's number, [31-34] how much it was, [35-36] [37-38] where it lay | server: that gold is off the ground; whoever took it is told what they now have by a PURSE |
| 7 BUY | [27-30] the price the player was shown, [39] the item | client: sell me one of this, from the shopkeeper I stand by; bought, the server says a PURSE that SPENT and then the item as an ITEM_UPDATE INVENTORY |
| 8 BUY_REFUSED | [22] why (`ShopRefusal`: 0 TOO_FAR, by no shopkeeper of this zone; 1 NOT_SOLD; 2 POOR; 3 FULL, the inventory; 4 DEAD; 5 PRICE, not the price the player was shown), [39] the item | server: the purchase wasn't made; nothing was taken or given |
| 9 DRINK | [27-30] the price the player was shown, [39] the drink | client: pour me one of this, from the barkeep I stand by, and I drink it; poured, the server says a PURSE that DRANK, everyone in sight a DRANK, and how drunk the drinker is on their updates |
| 10 DRANK | [5-20] who drank, [22] how drunk now (`Tavern`'s level), [35-36] [37-38] where they stand, [39] the drink, [40-43] how long drunk for now | server, to whoever is in sight of the drinker and to the drinker: drawn drinking it from now |
| 11 DRINK_REFUSED | [22] why (`ShopRefusal`: TOO_FAR, by no barkeep of this zone; NOT_SOLD; POOR; DEAD; PRICE; 6 HAD_ENOUGH, as many in them as a barkeep pours anyone, `Tavern.MostDrinks`), [39] the drink | server: nothing was poured or taken |
| 12 HIRE | [27-30] the price the player was shown, [44-59] the townsperson | client: hire this one of a town's people, whom I stand by (design/mmo.md, *Hirelings*); hired, the server says a PURSE that HIRED and a HIRELING |
| 13 HIRE_REFUSED | [22] why (`ShopRefusal`: TOO_FAR, the townsperson further than a talk or dead; NOT_SOLD, nobody of this zone's town; POOR; DEAD; PRICE; 7 PARTY_FULL, every place of their party taken, `Hireling.MostAtOnce` walking with them; 8 WANTED, the town is after them), [44-59] the townsperson | server: nobody was hired, and nothing taken |
| 14 HIRELING | [22] what changed (`HireChange`: 0 SYNC, the hire told again to an arrival, and with nobody in [44-59] that place empty; 1 HIRED; 2 FELL, killed, the hire over; 3 EXPIRED, the hour up; 4 DISMISSED, let go), [39] the look they wear, [40-43] how long the hire has left, in ms, [44-59] the id they go by in this zone (zero once the hire is over, or nobody in that place), [60] their place in the party | server, to the hirer alone: one of their hirelings as the hire stands; an arrival carrying any is told every place |
| 15 DISMISS | [60] the place of the one to let go | client: let that hireling go, wherever I am; answered with a HIRELING that DISMISSED, with or without anyone in that place; a place no party has (`Hireling.isPlace`) refused, nothing said |
| 16 ADOPT | [27-30] the price the player was shown, [39] the pet | client: sell me this pet, from the shopkeeper I stand by (design/mmo.md, *Pets*: each town's shop its own); adopted, the server says a PURSE that ADOPTED, then a PETS to me and whoever is in sight of me |
| 17 ADOPT_REFUSED | [22] why (`ShopRefusal`: TOO_FAR, by no shopkeeper of this zone; NOT_SOLD, no pet, or not this shop's; POOR; DEAD; PRICE; 9 PETS_FULL, `Pet.MostAtOnce` following them already), [39] the pet | server: nothing was adopted or taken |
| 18 PETS | [5-20] whose, [22] what changed (`PetChange`: 0 SYNC, the pets as they stand, with who they are, to an arrival, and to whoever asked to let go of an empty place; 1 ADOPTED; 2 LET_GO), [35-36] [37-38] where they stand, [39] the pet that changed, [60] its place, [61-63] every place's pet | server, to them wherever they are and to whoever is in sight of them: the pets that follow them |
| 19 LET_GO | [60] the place of the one to let go | client: let that pet go, wherever I am; answered with a PETS that LET_GO, or a SYNC for an empty place; a place there is none of (`Pet.isPlace`) refused, nothing said |

An `ARENA` (`ArenaPacket`; design/mmo.md, *The tavern's pit*) carries one of these `ArenaAction`s in byte [21], by TCP,
on a player's connection to the zone they are in (but LEAVE, to the bout's match server). A client's requests are the
zone's to send on to the central server, which keeps the pit; nothing is taken on a client ahead of the server's word.
Its four small fields are [22-25], its three numbers [26-29], [30-33], [34-37] (signed), a name [38-58] (21 bytes,
UTF-8, cut at a whole character) and a fifth small field [59].

| Action | Bytes | Meaning |
|---|---|---|
| 0 POST | [22] the kind (`Arena.Duel`, `Teams`, `Brawl`) | client: challenge the room |
| 1 JOIN | [22] the side (three a side's team) | client: take a seat |
| 2 UNSEAT, 3 CALL_OFF, 4 BEGIN | | client: give up my seat; call my challenge off; fix my free-for-all's seats |
| 5 OFFER | [22] the side, [23] the odds (their place on `Arena.Ladder`), [26-29] the gold put up | client: offer odds; the gold leaves the purse as it is asked (a PURSE that STAKED) |
| 6 BACK | [22] the offer, [26-29] the stake | client: back an offer; the stake the same |
| 7 WITHDRAW | [22] the offer | client: take my offer off |
| 8 WATCH, 9 LEAVE | | client: take me to watch the bout; out of the bout I fight or watch, back to the tavern (to the bout's match server) |
| 10 STATE | [22] the phase, [23] the kind, [24] who won (a side, 255 nobody), [25] the bout's map, [26-29] ms left of the phase, [30-33] the state's number, [34-37] seats << 16 \| offers << 8 \| bets, [59] 1 while the bout can be watched | server, to everyone in the tavern: the pit's head; the rest follows, then END |
| 11 SEAT | [5-20] the fighter, [22] the seat, [23] its side, [24] their character, [25] flags (1 challenger, 2 in the bout, 4 gone from it), [38-58] their name | server: a taken seat |
| 12 OFFER_STATE | [5-20] who offered it, [22] its number, [23] the side, [24] the odds, [25] 1 taken off, [26-29] the gold put up, [30-33] what nobody has backed yet, [34-37] the stakes backing it, [38-58] whose name | server: an offer |
| 13 BET | [5-20] the backer, [22] the offer, [26-29] the stake, [30-33] what it wins, [38-58] whose name | server: a bet |
| 14 END | [30-33] the state's number | server: the pit is whole, taken at once (a client keeps the last whole one) |
| 15 WORD | [5-20] the player told, [22] what happened (`Arena.Word`: REFUSED, OFFERED, BACKED, WITHDRAWN, RETURNED, WON, LOST, VOID, EVEN), [23] why (`Arena.Refusal`), [24] the side, [25] the odds, [26-29] gold, [30-33] what it came to (signed), [38-58] a name (whoever won) | server, to one player: the book's word; any gold it pays came in a PURSE from the BOOK before it |

A `PARTY` (`PartyPacket`; design/mmo.md, *Parties*; common/model `Parties`) carries one of these `PartyAction`s in byte
[21], by TCP, on a player's connection to the zone they are in, to and from the one player it concerns (the packet's).
A client's requests are the zone's to judge as far as it can and send on to the central server, which keeps every
party; nothing is taken on a client ahead of the server's word. [22-37] whom (zero: nobody), [38-58] a name (21 bytes,
UTF-8, cut at a whole character), [59-62] four small fields.

| Action | Bytes | Meaning |
|---|---|---|
| 0 ASK | [22-37] whom | client: ask them to join my party (one of my own, if I am in none) |
| 1 ANSWER | [22-37] who asked, [59] 1 yes, 0 no | client: answer their ask |
| 2 LEAVE | | client: leave my party |
| 3 PUT_OUT | [22-37] whom | client: put them out of the party I lead |
| 4 MEMBER | [22-37] who, [38-58] their name, [59] their character, [60] the zone they are in (its place in `WorldRegistry.MmoAllZones`, read unsigned, 0 to 254; 255 on their way), [61] flags (1 they lead it) | server: one of our party; the party is every MEMBER since the last END |
| 5 END | [62] how many MEMBERs came before it | server: the party whole, taken at once (none: no party) |
| 6 WORD | [22-37] who it is about, [38-58] their name, [59] what happened (`Parties.Word`: ASKED, ASK_SENT, JOINED, LEFT, PUT_OUT (about nobody: we were), DECLINED, LEADS, REFUSED, YOU_JOINED), [60] why (`Parties.Refusal`: NOBODY, TOO_FAR, IN_A_PARTY, FULL, NOT_LEADER, NO_ASK, ALREADY, NOT_HERE), [61] their character (an ask's) | server: a notice to one player |

A GAME_EVENT CROSSING's `CrossingWord` has two more: 5 TO_THE_ARENA (from a tavern's zone: the cut, out to a bout of
its pit, the bout's MATCH_ASSIGN to follow) and 6 FROM_THE_ARENA (from the server the player is logged in to: back to
the tavern, its MATCH_ASSIGN to follow; the tavern's server sends GAME_STARTING, and the world as an arrival).

A `PROBLEM_REPORT` carries one of these `ProblemReportAction`s in byte [21], and the report's id
(the client's UUID for it) in [22-37] (design/diagnostics.md; design/networking.md, *A problem
report's upload*). The report itself is never in packets: it comes down a connection of its own,
raw, once that connection has logged in with the ticket (AUTH_REQUEST UPLOAD) and been told to send.

| Action | Bytes | Meaning |
|---|---|---|
| 0 BEGIN | [38-41] size, [42-45] CRC-32, [46-61] the match it is about (zero: none), [62] kind (`ProblemReportKind`: match, crash, general) | client, on its session: a report is ready to send |
| 1 READY | [38-53] the upload's ticket | on the session: send it with this ticket, good for one upload within 60s; on the upload connection (no ticket): send it now |
| 2 REFUSED | [38] why (`ProblemReportRefusal`), [39-42] seconds before trying again is worth it (0: it isn't) | not now: too big, too many from this account, busy, no room, can't be kept; on the upload connection, a ticket that is no good |
| 3 ACCEPTED | [38-49] the report's code (`GG-` and eight letters and digits) | kept: on the upload connection once all of it came, or on the session for a report the server has already |
| 4 FAILED | [38] why (CORRUPT: not the bytes BEGIN described, or more; TRUNCATED: cut off; UNAVAILABLE) | upload connection: nothing was kept; sending it again may work |

A `MATCH_ASSIGN` comes in two parts (`MatchAssignPart`, byte [21]), as what it carries doesn't fit
one packet (design/networking.md, *Match servers*). The client connects once it has both.

| Part | Bytes | Meaning |
|---|---|---|
| 0 ADDRESS | [22] the address's length (4 or 16; anything else is malformed), [23-38] the address, [39-40] the port, [41-56] the player's ticket | where the match server is, and what to log in to it with |
| 1 IDENTITY | [22-53] the SHA-256 of the match server's TLS key (`MatchAssignPacket.fingerprint` writes it as `ServerIdentity` does) | the key the match server will show: the client holds it to that one |

The MMO's world is played on a zone server, always (design/mmo.md, *Going in, and leaving*;
design/networking.md, *The MMO's zones*): after `MMO_JOIN` (and JOINED, the world's lobby) the
client is sent a `MATCH_ASSIGN` for it as for a match, once the zone's server expects it. The zone
server's GAME_STARTING follows the login, then the world as an arrival is sent it. The ticket is
good once. An address of 0.0.0.0 (or `::`, any "any local" address) is a zone server inside the
server the client is logged in to (`MatchServer.SameHostAsCentral`): the client connects to the host
it logged in to, by the name or address it used (`MatchConnection.hostFor`), on the port given.

**A `MATCH_ASSIGN` after a CROSSING GOING is the next zone's** (design/mmo.md, *Crossing*): the client
connects there with its ticket while still connected to the zone it left, and is sent no GAME_STARTING
(it is the same life): MATCH_INFO, WORLD_INFO (the zone's map), its own join (where it stands, its
health, which it takes as the end of the crossing), its inventory, its state, its quest log (QUEST
LOG, then a STATE each), its gold (GOLD PURSE, earned nothing), then what is in sight.
Only then does it close the connection to the zone it left.

## Connection Flow

```
Client                              Server
   │                                   │
   │═══ TLS 1.3 Handshake ═══════════│  (encrypted TCP channel; the server's key must be
   │                                   │   the one pinned for its host and port, or nothing
   │                                   │   more is sent: design/networking.md, layer 1)
   │                                   │
   │──── AUTH_REQUEST ────────────────>│  (login/register, or a refresh token; no HMAC yet)
   │<─── SESSION_TOKEN ───────────────│  (32-byte token for HMAC signing; first, so the
   │<─── REFRESH_TOKEN ───────────────│   client holds it before it acts on the answer; the
   │<─── AUTH_RESPONSE ───────────────│   refresh token after it, signed with it)
   │                                   │
   │  ── all packets HMAC-signed ──   │
   │                                   │
   │──── LOBBY_ACTION (list) ────────>│  (browse/create/join lobbies)
   │<─── LOBBY_ACTION (lobby data) ───│
   │                                   │
   │──── LOBBY_ACTION (start) ───────>│  (host starts game)
   │<─── WORLD_INFO (filename) ───────│
   │<─── PLAYER_JOIN (broadcast) ─────│  (each client takes its spawn from its own)
   │                                   │
   │──── PLAYER_UPDATE ──────────────>│  (gameplay loop, validated: a datagram each)
   │<─── a tick's datagram ───────────│  (every 30ms: the PLAYER_UPDATEs and
   │                                   │   PROJECTILE_UPDATEs since the last, one HMAC;
   │                                   │   in the MMO's world, only what is in sight)
   │<─── ITEM_UPDATE ─────────────────│
   │<─── GAME_EVENT ──────────────────│
   │                                   │
   │──── HEARTBEAT (every 1s) ───────>│  (rate limited; echoed over TCP)
   │                                   │
   │<─── SESSION_TOKEN ───────────────│  (an hour in: the renewal, signed with the old
   │                                   │   token; the server switches on our first use of it)
   │                                   │
   │<─── SESSION_END ─────────────────│  (logged in elsewhere, or logged out: then closed)
```

A problem report goes down a connection of its own (design/networking.md, *A problem report's
upload*), whose frames are unsigned, as it never has a session:

```
Client                              Server
   │──── PROBLEM_REPORT BEGIN ───────>│  (on the session: id, size, CRC-32, match)
   │<─── PROBLEM_REPORT READY ────────│  (a ticket, one upload, 60s)
   │                                   │
   │═══ TLS 1.3 Handshake ═══════════│  (a second connection, the same pinned identity)
   │──── AUTH_REQUEST UPLOAD ────────>│  (the ticket and the report's id)
   │                                   │  (the connection is given over: no frames read from here)
   │<─── PROBLEM_REPORT READY ────────│  (send it)
   │════ the report, raw ════════════>│  (exactly its size)
   │<─── PROBLEM_REPORT ACCEPTED ─────│  (its code; or FAILED, or REFUSED for a bad ticket)
   │                                   │  (closed by the server)
```

A match played on a match server (design/networking.md, *Match servers*) is played on a second
connection, which lasts as long as the match, beside the session that stays open:

```
Client                         Central server                     Match server
   │──── LOBBY_ACTION (start) ───>│                                    │
   │                               │═══ start (control link) ═════════>│  (the match, a ticket each)
   │                               │<══ started ═══════════════════════│
   │<─── MATCH_ASSIGN ADDRESS ────│  (address, port, ticket)           │
   │<─── MATCH_ASSIGN IDENTITY ───│  (the key it will show)            │
   │═══ TLS 1.3 Handshake, held to that key ═══════════════════════════│
   │──── AUTH_REQUEST MATCH_JOIN ─────────────────────────────────────>│
   │<─── SESSION_TOKEN, AUTH_RESPONSE ─────────────────────────────────│
   │──── HEARTBEAT (at once) ─────────────────────────────────────────>│  (where to send datagrams)
   │<─── GAME_STARTING, MATCH_INFO, WORLD_INFO, PLAYER_JOIN... ────────│  (the match, as a rejoin)
   │<══> the match: steps, shots, items, traps, R, match chat ════════>│
   │                               │<══ ended (outcome, journal) ══════│
   │<─── MATCH_HISTORY STATS ─────│  (ranked)                          │
   │                               │═══ recorded ═════════════════════>│
   │<─── SCORE_END ────────────────────────────────────────────────────│  (then closed)
```

The MMO's world, the same way, on a zone server (design/networking.md, *The MMO's zones*), which a
player arrives in while it runs:

```
Client                         Central server                     Zone server
   │──── LOBBY_ACTION MMO_JOIN ──>│                                    │
   │<─── LOBBY_ACTION JOINED ─────│  (the world's lobby)               │
   │                               │═══ open (the first on the way) ══>│
   │                               │<══ opened ════════════════════════│
   │                               │═══ expect (the player, a ticket) ═>│
   │                               │<══ expecting ═════════════════════│
   │<─── MATCH_ASSIGN ADDRESS, IDENTITY ──│  (0.0.0.0: the host logged in to)
   │═══ TLS 1.3 Handshake, held to that key ═══════════════════════════│
   │──── AUTH_REQUEST MATCH_JOIN ─────────────────────────────────────>│  (the ticket, used up)
   │<─── SESSION_TOKEN, AUTH_RESPONSE, GAME_STARTING, MATCH_INFO, WORLD_INFO, PLAYER_JOIN... ─│
   │                               │<══ arrived ═══════════════════════│
   │<══> the world: steps, shots, items, traps, R, chat, told by range ═>│
   │──── LOBBY_ACTION LEAVE ─────>│═══ remove ═══════════════════════>│  (the last out: close, a linger on)
```

Through a gate into the next zone, played on another zone server (or the same one):

```
Client                         Central server       Zone server (left)       Zone server (next)
   │──── PLAYER_UPDATE (onto a gate's pad) ─────────────────>│                        │
   │<─── GAME_EVENT CROSSING GOING ──────────────────────────│  (the cut)             │
   │                               │<══ crossing ════════════│  (the gate, what they carry)
   │                               │═══ open (if it isn't), expect (a gate, carried) ══════════════>│
   │                               │<══ expecting ═══════════════════════════════════════════════════│
   │<─── MATCH_ASSIGN ADDRESS, IDENTITY ──│                  │                        │
   │═══ TLS 1.3 Handshake, held to that key ═════════════════════════════════════════════════════════│
   │──── AUTH_REQUEST MATCH_JOIN ───────────────────────────────────────────────────────────────────>│
   │<─── SESSION_TOKEN, AUTH_RESPONSE, MATCH_INFO, WORLD_INFO, PLAYER_JOIN (ours), ITEMs, state ──────│
   │  (closes its connection to the zone it left)            │                        │
   │                               │<══ arrived ═════════════════════════════════════════════════════│
```

A client whose connection dropped logs in again on a new one with its refresh token
(AUTH_REQUEST REFRESH): the same replies, a new refresh token among them, and its first packet
after them (the join) confirms the exchange (design/networking.md, *Staying logged in*).

## Adding a New Packet Type
1. Add a case object to `PacketType.scala` with the next unique ID, and `tcp = true/false`
2. Add it to the `all` array in `PacketType`'s `lookupTable` (and grow the table if its id is past
   the last one)
3. Create packet class extending `Packet` (use `Constants.PACKET_PAYLOAD_SIZE` for `ByteBuffer.allocate` in `serialize()`)
4. Add deserialization case in `PacketSerializer.deserialize()`
5. Handle it: on the client, a case in `GameClient.processPacket` handing it to the trait whose state
   it updates (client/game/CLAUDE.md); on the server, in `GameServer.handleIncomingPacket` (lobby,
   account and global packets) or `ClientHandler.processPacket` and its `*Requests` traits (a
   match's), judged against `PacketValidator` before anything is taken from it
6. Round-trip it in `PacketRoundTripTest`
