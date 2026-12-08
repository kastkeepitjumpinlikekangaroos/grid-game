# Networking

What the server trusts, how a match's datagrams go out (one a player a tick, from several sockets a
thread each), who owns a player's
position, what a session is, how a player stays logged in, where a match is played (in the server,
or on a match server of its own), and the one connection that carries something other than packets
(a problem report's upload). The wire format itself
(packet layouts and types) is in common/protocol/CLAUDE.md; the code that enforces all of this is
server/net (sessions, signatures, replay, rate limits), server/game (`PacketValidator`, the
`*Requests` traits of `ClientHandler`) and client/game.

## Network Security

10 layers of security protect the networking stack:

1. **TLS 1.3 for TCP, the server's key pinned** — All TCP traffic encrypted via Netty `SslHandler`. Explicit cipher suites: `TLS_AES_256_GCM_SHA384`, `TLS_CHACHA20_POLY1305_SHA256`. The server has one identity for good: an EC P-256 key and a self-signed certificate for it, made by `keytool` the first time it starts and kept beside its account database (`server_identity.p12`, owner-only, gitignored; `TlsProvider`), and it prints the key's fingerprint as it starts (`ServerIdentity.fingerprint`: SSH's form, `SHA256:` and the base64 SHA-256 of the key's SubjectPublicKeyInfo). A client holds every server to the key it first met at that host and port, as SSH does a host key (`KnownServers`: the player's in `known_servers.properties` in their settings folder, beside the remembered login; a dev tool's in memory): checked in the TLS handshake (`PinnedTrustManager`), and the connection isn't ready until the handshake is through, so a server showing another key gets nothing of the login, not the password, not a refresh token. The key, not the certificate: no chain, host name or dates are checked, and the handshake itself proves the server holds the key (TLS 1.3's CertificateVerify, which the JDK checks whatever the trust manager says). A server that shows another key is refused without a retry, and the player sees why, with both fingerprints: its owner may have set it up again (deleted the file, moved the server), and "Trust the new identity" pins the new key; otherwise someone is in the middle of the connection. The certificate used to be made anew at every start, and the client took any certificate at all, so whoever could intercept a connection could read every password sent over it. `ServerPinningTest` (real handshakes over loopback), `TlsProviderTest`, `KnownServersTest`.
2. **HMAC Packet Signing** — After auth, server issues a 32-byte session token. All subsequent packets (TCP and UDP) carry a 16-byte truncated HMAC-SHA256: each of its own, but for what the server sends by UDP, a tick's packets for a player under one (*One datagram a tick*, below). Packets with invalid HMAC are dropped silently. UDP packets without a valid session token are dropped entirely (no unsigned UDP fallback). **A signature proves who sent a packet, not who it names**: a TCP packet naming anyone but the player its channel logged in as is dropped in `GameServerTcpHandler` before that player's rate budget or replay window is touched. Checked later, as it was, one logged-in client could spend another's budget, or send one packet numbered far ahead in their count and make every packet they sent afterwards look like a replay. The client's handlers take nothing unsigned once it holds a token (its UDP handler doesn't look at the sender, so the signature is all there is). `NetworkHandlerTest` and `ClientNetworkTest` pin both ends.
3. **Rate Limiting** — Per-client: 240 UDP/s, 40 TCP/s, 5 chat lines/s (`RateLimiter`'s companion object holds every limit). Per-IP: 5 connections/min, 5 auth failures before a 30s cooldown, which doubles with every five more (a minute, two, four... up to an hour) and comes after each further failure until a login that works. Per-channel: 5 auth requests/s before login, and the connection closed after 5 auth failures (`MAX_AUTH_FAILURES_PER_CHANNEL`). A datagram counts against a player's budget only once its signature checks out, since its source address is whatever its sender writes into it: charged first, a flood of forged datagrams in a player's name spent their budget and their real updates were dropped. Race-free auth tracking via `computeIfAbsent`. Stale entries cleaned up every 5s. `RateLimiterTest`. A connection has `LOGIN_DEADLINE_MS` (15s) to log in, or it is closed (`TcpHandler.channelActive`; the client logs in the moment it connects): nothing else closed a connection that finished its TLS handshake and said nothing, and it held its socket for as long as it liked. `NetworkHandlerTest`.
4. **Server-Side Validation** — Movement validated against world bounds, walkability (a single diagonal step only between open cells, as the client and the bots take one: `WorldData.cornersOpen`, judged only of an update that follows the last one the server had from the player, since after a lost datagram it knows the ends and not the way; an update that doesn't move the player isn't judged by the ground under it — a fence can go up where a player stands, and every update of theirs from there, a barrier's or a charge's, was refused and corrected), and pace (a movement credit that builds at about twice the pace the player steps at now, from `CharacterDef.moveSpeed` through `Movement`, and is spent by every step: *Bad networks*, below). A player's first update in a match is judged too, on the credit of the network's tolerance (a few steps, never the other side of the map): with nothing to time it from it used to be let through unchecked, and a client's first update could put its player anywhere on the map (`PacketValidatorTest`). A phased player is checked at their phased pace (twice their own, `Movement.phasedStepIntervalMs`), with a dash's reach on top, and, unless dashing, against walls and their corners as anyone is (a phase shift walked through them until 2026-10-14, and a dash still goes over them: design/characters.md, *A phase stops at walls*); a dash's landing, which its client sends as the dash's phase ends (later, after a frame that hitched) and so arrives after the server's phase is over, is still let past a wall's corner: the first update after a dash, from the cell its last step left the player on (`PacketValidator.dashLanding`) — judged as a step, it was refused, and the player held where the dash had got to, inside the wall or pool it was crossing (`PacketValidatorTest`, found by `RosterSweepTest`); the speed check used to be skipped for them, and for as long as a phase lasted a client could put its player anywhere. Position updates older (by sequence number) than the newest position already applied are dropped, since positions are absolute, and so is every update from a player who is dead (see *Position authority*). Teleports go through `common/model/Teleport.scala` on both sides: the client picks a star's or blink's landing cell with it and the server checks with it, because a teleport the client shows and the server refuses snaps the player back. A star is applied by its TCP item packet, not by letting a UDP jump through; a refused one comes back as `ItemAction.USE_REJECTED`. Projectile spawn validated against player position (within 3 cells, and as many again as the player could have walked in the network's tolerance, and a position that is no number refused: a NaN compares false with everything, so it passed that check, and the shot came from the corner of the map); the shooter (nobody dead, held or phased fires — a phase's last moments excepted, the network's tolerance of them, since the client's ends a trip across the wire before the server's; a trap or an R the same); the heading, which is only a direction (NaN/Inf rejected, anything shorter than half a unit refused, the rest normalised, and a ground slam's zeroed so it lands on its caster — taken as a velocity, (1, 1) flew 41% faster and (0, 0) never moved, so it never reached its range and lay where it was fired for the rest of the match); the charge level (0-100, and for the primary no more than the time since that attack's last cast, or since the respawn, allows: `PacketValidator.chargeAllowed`; every other attack is uncharged. Taken as the client said, a client could fire full charges at the primary's fire rate); and the attack that fired it: a spawn request names its `AttackSlot` (primary, Q, E, or the burst shot — the primary along `AttackSlot.BurstDirections`, 8 a cast on `BURST_SHOT_COOLDOWN_MS` — carried in the unused projectile-ID field), its type must be that attack's, and each attack has its own clock — a new cast once that attack's cooldown has run (`SHOOT_COOLDOWN_MS` for the primary), but for the network's tolerance or a fifth of the cooldown, whichever is more, on the schedule its casts keep (*Bad networks*), and at most its own projectile count per cast (3 for a gem-boosted primary, a fan's count). **Don't go back to inferring the attack from the projectile type**: many characters fire one type from two attacks (Bear's Maul is eight of its primary's claws), and judged as a primary burst the ring was cut to the three projectiles the fan sends first, straight behind the caster. `AbilityCastValidationTest` pins this across the roster. R, which clears the Q and E clocks (and a phase's and a barrier's cooldowns), is held to a clock of its own: a minute, with the tolerance any attack has, from the match's start (practice's first R is taken at once) or the player's last R, which a new life leaves as it is (`PacketValidator.takeCooldownReset`; design/characters.md, *R resets the cooldowns*); `CooldownResetTest` pins it. Health is the server's own: the health a client reports is never read. A jump past the movement credit is a dash's only while the player dashes (its phase, which `StepRequests.activatePhase` holds to the ability's cooldown) or is its landing, and a blink's only as a cast of its ability, held to its clock as a shot is (`PacketValidator.validateCast`: on its cooldown less the tolerance, R clearing it as it clears Q's and E's): until 2026-12-08 either was its reach alone, whenever, so a modified client of a character with one could jump that far every update (`PacketValidatorTest.aBlinkIsHeldToItsAbilitysCooldown`, `aDashsReachIsADashsOnlyWhileItDashes`). What walking credits still lets anyone jump (a few cells, or the credit a second and a half of standing banks) is the credit's own allowance for bunched steps. Not held yet: a blink's clear way (it lands short of the first cell it can't stand on, but the server knows only its two ends), so a modified client can blink through a wall on its cooldown.
5. **Auth Hardening** — Constant-time hash comparison (`MessageDigest.isEqual`), dummy hash on username-not-found (prevents timing enumeration), password minimum 6 characters.
6. **Replay Protection** — `PacketValidator` tracks sequence numbers per player with a sliding window bitmap (`SEQUENCE_WINDOW_SIZE = 1024`) for UDP out-of-order tolerance. TCP enforces strictly increasing sequence numbers. Duplicate/replayed packets are rejected. Issuing a session token resets the player's sequence tracking (`resetSequences`): the new session's client counts from zero, and when a re-login closed a channel the server still had open, the old session's numbers used to stay and every packet of the new one was dropped as a replay. `SessionTest` pins it.
7. **UDP Source Validation** — Server records each player's TCP connection IP (`playerTcpAddresses`). UDP packets are only accepted if the sender IP matches the player's TCP IP. It is a cheap first filter, not proof: a source address can be forged, which is why the rate limit waits for the signature (3).
8. **Session Token Renewal** — A token lasts `SESSION_TOKEN_LIFETIME_MS` (1 hour). Then the cleanup loop renews the session of a player who is still connected (`Sessions.renewTokens`): it sends a new token in a `SESSION_TOKEN` signed with the old one, and goes on signing with the old one until it first hears the client use the new one, which then becomes the session's (`Sessions.verify`, for TCP and UDP alike). The old token is taken for `RETIRED_TOKEN_GRACE_MS` (10s) after that, for what the client signed just before it switched. The client takes a new token up on its network thread as it reads it, before the packets behind it (`NetworkThread.takeSessionToken`), and takes the old one for `SESSION_RENEWAL_WINDOW_MS` while the server is still using it. A session that can't be renewed — its player not connected, or its client not switched within `SESSION_RENEWAL_WINDOW_MS` (60s) — ends: its token goes and every channel it logged in on is closed, and the client logs in again with its refresh token (*Staying logged in*). Sessions used to end an hour in whatever their player was doing: out to the login screen in the middle of a match. And only a joined player's channel was closed then, so a client that logged in and never joined kept a connection the server went on taking packets from. `SessionTest` pins all of this.
9. **Client Disconnect Recovery** — `NetworkThread` uses Netty `IdleStateHandler` for read timeout detection (`CLIENT_TIMEOUT_MS`, 10s). The client sends a heartbeat every second (`HEARTBEAT_INTERVAL_MS`), a datagram, which the server echoes over TCP; on a quiet connection that echo is all the client hears, so it takes ten lost in a row to time it out. The server takes anything a player's client sends, signed with their session, as word that it is still there (`GameServer.handleIncomingPacket`), and the cleanup loop drops a player it has heard nothing from in `CLIENT_TIMEOUT_MS`. Only the heartbeat used to count, one every 3s: three lost in a row (on a link losing one datagram in ten, about once an hour) timed out both ends, mid-match, while every step of the player's was still arriving. `SessionTest`. On disconnect, a callback notifies `GameClient`, which clears game state, and the app logs back in with the login's refresh token, unless the server said why it ended the session (*Staying logged in*). Incoming packet queue is bounded (`INCOMING_QUEUE_CAPACITY = 8192`) to prevent memory exhaustion. Sequence numbers reset on reconnect.
10. **Refresh Tokens** — what keeps a player logged in between connections, and between launches if they asked to be remembered: stored only as hashes, exchanged on every use, a copy that comes back ending its login (*Staying logged in*).

## Bad networks

The server gives an honest player on a bad network the benefit of the doubt. Its checks keep a match
sane — nobody off the map, in a wall, faster than about twice their pace for long, firing faster than
their cooldowns allow over time — and allow for what a network does to an honest client's packets:
bunch them up, hold one back and hurry the next, lose some. Anyone who cheats inside those allowances
is left to player reports. Every allowance is `Constants.NETWORK_TOLERANCE_MS` (500ms) of that:

- **Pace is a credit** (`PacketValidator`, `MoveCredit`): it builds at twice the pace the player steps
  at now (phased or sped up included) and a quarter more, up to that tolerance and a second, and every
  step spends it. Steps a stall bunched together, or the one that arrives just after a held-up step
  with the steps between lost, are judged by the time they were walked in. It used to be a step's
  worth between one packet's arrival and the next, plus two cells, and those were refused as a speed
  hack: the player snapped back.
- **A cast may come early** by the tolerance (or a fifth of a long cooldown), but the attack's clock
  keeps its schedule, a cooldown on from the last cast (`scheduledCastAt`): one cast the network
  hurried is taken, a client can't fire faster than the cooldown over time. The primary's 500ms had
  100ms of slack. A cast's projectiles may arrive the tolerance apart, or half the attack's cooldown if that is
  less (`castWindowMs`), the slack on a charge is the tolerance, and so is how much of a phase's end a
  shot, a trap or an R may come in, and how long after a dash's phase its steps still go over walls.
- **Reach allows for the server's copy trailing the player** by what they could walk in the tolerance
  at their quickest (`Movement.lagCells`): where a shot is fired from, how far a fence goes, a star,
  and a trap — which, failing the strict check, lands on any cell a trap can lie on within that reach
  without its way there judged (`TrapPlacement.isValidTargetLagging`). None of it reaches over the
  opening's wall between the teams (design/match-flow.md): no honest client is ever on its far side.
- **A diagonal is judged past a corner only straight after the last update** the server had from the
  player: two steps round a corner, the first lost, used to look like one cut across it.
- **A fence too new to have been heard of doesn't stop a step**: a cell that changed within the
  tolerance (`GameInstance.changedLately`) is taken as stepped onto, or past its corner, knowing nothing
  of it; the player stands in the fresh fence, as they do when one goes up where they stand.
- **Where everyone is gets said again.** A client that has said nothing of itself for
  `POSITION_RESEND_MS` (500ms) says where it is (`GameClient.resendPositionIfQuiet`, every frame of a
  match), which the server relays, and the bots' controller does the same for every bot: positions go
  by datagram, and the last of a walk lost — or a dash's landing — left the server and every other
  screen with the player somewhere else for as long as they stood still. Nothing of where we are is
  sent before our own join echo says where the server put us (`LocalPlayer.placed`).

`LossyNetworkFuzzTest` and `AwfulNetworkFuzzTest` play matches over Wi-Fi on a bad evening and a phone on a train (latency,
jitter that reorders, a tenth and a fifth of the datagrams lost) and fails on anything the validator
refuses an honest player, and on any position not mended within six seconds.
`PacketValidatorTest` pins the rules.

## One datagram a tick

Everything a match says by UDP — the steps it relays (the bots' among them), the shots it spawns,
burns and regeneration, a respawn's state, and every projectile's moves and hits — is kept for each
of its players and sent as its projectile tick ends (every 30ms), as one datagram a player
(`UdpBatches`, which each `GameInstance` keeps; `Broadcasts.sendDatagrams`; `Outbox.sendBatch`):
the packets as they were, each still numbered from the server's one count and a projectile's
carrying its tick, in the order they were said, under one signature. A tick with more than 18 for a
player sends them as many datagrams as carry them, 1,200 bytes at most (common/protocol/CLAUDE.md,
*A tick's datagram*). Every datagram the server sends is such a batch, even of one packet, and the
client takes nothing else by UDP. What goes by TCP still goes at once, a frame a packet; what clients
send is unchanged.

- **Why.** Each datagram cost a signature, a system call and 28 bytes of UDP and IP headers, and
  every packet went to every player in the match as one: the cost grew with the square of the
  players, on the one thread that sent a process's UDP then. Measured with `fanout_bench`
  (`bazel run //src/test/scala/com/gridgame/server:fanout_bench -- 100 18 900`: the real Outbox and a
  real UDP socket on loopback, a hundred players, both ways alternated in one process; the M4, JDK 21,
  2026-11-15), a packet to a player cost 3.8µs of CPU as a datagram of its own (5.7 in one run), 3.5
  of it on the UDP loop sending it, against 0.99µs as one of 4 in a tick's datagram and 0.34-0.54µs
  as one of 18 or 40; the UDP loop's share fell to 0.26-0.42µs, so the one thread sent 3.2-3.6
  million packets a second where it sent 270,000. A tick with one packet for a player costs what it
  did. Run on JDK 17 against the server's deploy jar the same day, the ratios were the same (4.7-4.9µs
  against 1.3 and 0.47-0.57). And whole matches, with `ops/kubernetes/loadtest.sh` (the builds before
  and after run back to back): a match server's CPU fell by a third with matches of eight humans and
  by three fifths with matches of sixteen, its ticks steadier for it (ops/kubernetes/CLAUDE.md, *How
  many matches a match server plays*).
- **What it costs: up to a tick.** A step the server takes between ticks reaches everyone else at
  the next tick's end, 15ms later on average and 30 at most, and a shot's SPAWN the same; a
  projectile's moves and hits, made in the tick, were always sent as it ended. Other players' steps
  now come on the tick's beat rather than their walker's, and `RemoteMotion` keeps 15ms more of their
  walk in hand to stay even (render/CLAUDE.md, *Other players are walked along the cells they were
  heard on*): about 30ms further behind than before in all, which is the price.
- **TCP overtakes it.** A KILL, a RESPAWN or a trap's going off goes by TCP the moment it happens,
  ahead of the datagram with what was said by UDP before it in the tick. Whatever is told both ways is
  fenced by the server's count (*Position authority*), so nothing older is taken after it; and a KILL
  says where the victim fell (bytes [54-57]), since the datagram it overtakes carried the last word
  on that — the blow's own update, and the steps the victim took since the last tick — which their
  clients then drop as older. Strict end-to-end runs found the body lying a step short of where it
  fell on the other clients. (The blow's update was always overtaken: the tick's datagrams went out
  as it ended before this, as they do now.)
- **Who is kept what.** Nothing is kept for anyone without a UDP address (a bot, a client not yet
  heard from); what was kept for a player who leaves is dropped at the next tick, not sent; a match
  that stops sends nothing more.
- **Who hears what.** Every player of a match is told everything that happens in it, every tick.
  The MMO's world is not: each of its players is told only what happens in sight of them, all of
  it — TCP's packets too — handed out as the tick ends, with a plain step in eleven bytes of the
  datagram for an update's 64 and a shot's position every third tick (design/mmo.md, *Told only
  what is near*: `Nearby`, which takes `UdpBatches`' place there).
- **With too much waiting on a socket, a datagram is dropped, not kept** (`Outbox`, counted as
  `gridgame.packets.dropped`, reason `udp_backlog`): past 64MB noted for a socket and not yet written
  (`UdpNotedBytes`: about a tenth of a second of what its thread signs and sends), or 32MB written and
  not yet sent (`UdpBacklogBytes`, the socket's own, which fills only when the system stops taking
  them). A server saying more than its UDP threads get through used to keep the rest: the backlog
  grew with every tick until the server had no memory left, every update on the way out seconds old
  by then. Dropped, it is a lossy network, which everything sent by datagram already allows for. The
  marks are for a thread that has fallen behind for good, not a tick's burst: a wave of respawns, or a
  crowd, makes ticks several times the usual, and with one mark of 32MB for everything, a burst noted
  whole was being clipped (2026-11-21).

### Several sockets, a thread each

A server sends and hears datagrams on several UDP sockets on its one port, each on an event loop of
its own (`ServerNetwork`; threads `udp-loop-1`...): `GRIDGAME_UDP_THREADS` of them, by default half
the machine's cores and four at most, one on a machine of two cores or fewer, and one where the system
can't share a port (Windows). They share the port by `SO_REUSEPORT`, so every datagram a client hears
comes from the address and port it sends to. Built 2026-11-21 (plans/mmo-scale-1-udp-threads.md):
until then one thread sent all of a process's datagrams.

- **A player's datagrams always leave by the same socket** (`Outbox.socketOf`, a hash of their id),
  so a tick's second datagram to them never overtakes its first. Each socket has its own backlog.
- **A tick's datagrams are signed and written on the socket's own thread.** The tick only notes them
  (`Outbox.sendBatch`: the player's address and token, the references to their packets and how many
  bytes they come to, in slabs used again, so nothing is allocated to note them), and hands each
  socket what it noted a task at a time — a megabyte's worth as it is noted (`HandOffBytes`), so the
  socket's thread sends while the tick is still noting, and the rest at its flush (`flushUdp`) —
  which signs, writes and flushes them on their way 256 at a time. Signed on the tick's thread, as they were, the signature and the hand-off to Netty (a task a
  datagram) were 40% of a full world's tick in Linux, and the one tick thread capped what any number
  of sockets sent at ~830,000 datagrams a second. A datagram sent any other way (a correction, a
  join's first word) is still signed and written by its caller at once, flushed.
- **A world told by range is handed out on them too** (design/mmo.md, *Told only what is near*; built
  2026-11-22, plans/mmo-scale-2-relays.md, phase 1): its tick decides who is told what and writes it
  on the tick's tape, and each socket's thread plays that tape for its own players (`game/Listeners`,
  a task of its loop), keeps what each is told for their datagram and then signs and writes it: a
  player's handing out, signing and writing all on one thread. So what each of a server's threads
  does now:

  | Thread | What it does |
  |---|---|
  | a match's projectile tick (`match-<id>-tickProjectiles`) | the simulation; in a match, each player's datagram of the tick noted for their socket (`UdpBatches`); in the world, deciding who is told what, written on the tick's tape (`Nearby`) |
  | each UDP socket's (`udp-loop-N`) | what arrives on that socket: checked (`UdpHandler`) and handed to the match; the world's tape played for that socket's players; their datagrams signed and written, a match's and the world's |
  | the TCP loops | each connection's TLS and what comes by it, logins among it; what other threads write to a connection waits on its loop |
  | a match's other clocks, the bots', the cleanup loop | burns and regeneration, items, the time told; the bots; sessions, quiet players |

  A packet another thread writes to a connection by TCP is queued on that connection's own loop, so
  an arrival's first packets, written by the loop handling their MMO_JOIN, always go out ahead of
  what the world's halves write them. A half playing a tick is a task of its socket's loop, which
  reads nothing meanwhile: what arrives waits in the socket's receive buffer (*What arrives*,
  below). With `GRIDGAME_HAND_OUT=beside` the halves play on threads beside the sockets' instead
  (`hand-out-N`), noting their datagrams for the sockets' threads as the tick did; measured, the two
  hold within a step of each other (design/mmo.md, *How many it holds*).
- **Linux's own transport, where it can be had** (Netty's epoll; NIO on a Mac and Windows, or where
  `GRIDGAME_UDP_TRANSPORT=nio` says): a flush's datagrams go to the system in one call
  (`sendmmsg`, up to 1,024 a call), where NIO makes a call of each.
- **What arrives**: Linux shares it among the sockets by the sender's address and port, so a
  player's datagrams reach one socket, and are checked on its thread, unless their address
  changes mid-session (their replay window and rate budget are theirs, not the socket's, and are
  kept under their own locks); a Mac hands all of it to one socket. Each socket has a receive buffer
  of its own, 4MB asked, which Linux holds to `net.core.rmem_max` (212,992 bytes unless the machine
  says more: a sysctl of the node's, which no container or pod can raise), so more sockets are also
  more room for what arrives while a tick's datagrams go out.
- **Measured** (`fanout_bench 1000 18 320 --sockets=1,2,4`, a thousand players a datagram a tick
  each, the real `Outbox` and sockets on loopback; ops/kubernetes/worldbench.sh `--fanout` for Linux,
  Docker's VM pinned to four CPUs; 2026-11-21): in Linux one socket's thread sends ~450,000 datagrams
  a second (NIO, signing them) and ~560,000 (epoll), two ~1,000,000, four ~1,150,000 (four CPUs, with
  the bench's own receivers on them: 1.3 million with eight); signed on the tick's thread, ~830,000
  whatever the sockets, the caller at a core. A datagram costs a socket's thread ~2.0µs signed and
  sent with NIO, ~1.65µs with epoll, ~0.9µs sent alone. On a Mac two sockets send ~380,000-460,000,
  four no more: the kernel's loopback takes twice the time over each datagram with four sending.
  What it buys a world: design/mmo.md, *How many it holds*.

`PacketBatchTest` (common/protocol) pins the format: whole or refused, in order, any bytes opened or
refused and never thrown on. `TickDatagramsTest` (server) pins the sending: nothing by UDP before the
tick's end, one datagram a player with everything since the last in order, as few as carry a busy
tick, each signed with its player's own token, nothing for a leaver, a bot or a stopped match, and
datagrams dropped and counted once the socket's backlog is full; it and `NearbyTest` run again with
four sockets attached (`*_4_sockets`), and `NearbyTest` with three on threads of their own, the
world's halves played there (`nearby_test_3_halves`; `NearbyThreadsTest` for what only threads
make possible: src/test/CLAUDE.md). `UdpSocketsTest` holds the sockets themselves, real ones on
loopback: several on one port, each on its own thread; a player's datagrams all by one, in the order
sent, every one from the server's address and port; the players shared out; one flush sending every
socket its tick; a tick bigger than a hand-off going out whole and in order; what arrives on any
socket handled; one socket full dropping only its own players'
datagrams, counted; an Outbox with nowhere to send (the world bench's `--send=none`) writing nothing
and counting what one that sends sent; one socket as it was; one where a port can't be shared; how
many a server takes.
`ClientNetworkTest` holds the client's door: a datagram taken whole or not at all, a lone packet not
at all, a bad packet in a good datagram costing only itself. The end-to-end suites play every match
through it (src/test/CLAUDE.md, *End to end*).

## Position authority

The client moves its own player and the server checks every step (item 4 above). The server
moves a player itself only through a **server move** — a pull, a knockback, a vortex, a
teleport-behind, a respawn, a freeze or root holding them where it has them, a refused star, or
a correction — made with `GameInstance.moveByServer` / `holdByServer`, which count it
(`Player.recordServerMove`) and send the player their state over TCP, so a move can't be lost.

- `PlayerUpdatePacket` bytes [45-48] carry the count: the server's updates about a player say how
  many server moves it has made them, and the client's updates echo the count it has seen.
- **The client takes a position from the server only from an update with a count it hasn't
  seen** (`GameClient.processPacket`). Every other update about it — regen and burn ticks, hits,
  lifesteal — carries wherever the server last heard it was, a step or two behind a player who
  is walking, and snapping to those rubber-banded players back all through a match.
- **The server drops a step whose count is behind the player's** (`ClientHandler`): it was sent
  before the client knew of the move and would drag the player back. Pushes used to be undone
  that way, and the old half-second "server teleported" window, which swallowed the owner's
  every step after a teleport-behind and then refused them all as too far, is gone.
- A lone refused step says nothing (it is usually a race the server catches up with, like a step
  overtaking its star), but refusals that go on for 250ms get the client corrected, at most every
  500ms: it no longer takes positions from ordinary updates, so nothing else would tell it.
- **A knockback is counted apart as well** (`Player.recordKnockback`, bytes [55-58]), so every
  client can tell a push or a pull to the thrower from a teleport or a correction and draw it as a
  shove or a drag: the player slides from where they were drawn to where the server put them (`KnockbackSlide`; ours
  in `LocalMovement.updateVisualPosition`, everyone else in `RemoteMotion`). Only the drawing: the
  player is where the server put them from the update on, and is hit and shoots from there. A
  count and not a flag, because a push is often followed in the same hit by a server move of
  another kind (the Horn Toss's stun holds its target where the push left them), and the update
  everyone hears after both still says a knockback happened.
- What the rest of the match is told about a player is the server's view (`GameInstance.
  stateUpdate`): position where the server holds it, all eight status flags, character, team.
  Relaying the client's claim with four flags showed rooted players walking and blinked a
  burning, rooted, slowed or sped-up player's effects off on every step. It reads the count of
  server moves before the position: a move writes the position and then counts it, so an update
  built while another thread moved the player could otherwise carry the old cell with the new
  count, which their client took as the move, ignoring the update that really carried it.
- **Only the newest word on a player counts** (`OtherPlayers.newWordOn`, us included). The server
  numbers everything it sends from one count, so an update numbered before another was built
  before it; the client drops any update about a player older than the newest it has taken about
  them, a kill or a respawn among them. Updates are datagrams, which overtake each other, and were
  applied as they arrived: an older one put a player back where they had been, with the health and
  effects they had then — a dead player stood up again where they fell, a freeze that had just
  landed lifted, and our own death, arriving after our respawn, killed us for the rest of the match.
- **A death and a respawn reach every client by TCP**, as the KILL and RESPAWN game events
  (`OtherPlayers.heardKilled`, `heardRespawned`), each with where the player is (where they fell,
  where they come back), whatever becomes of the datagrams that also say so. The update with the dead player's health of 0, and the one with them back at their spawn,
  were all that did: lost, a dead enemy stood alive where they fell until they respawned, our own
  death went unseen (still walking and shooting, every bit of it refused, until the respawn put us
  back), and a player who respawned and stood still at full health stayed dead and unseen on that
  screen until something next happened to them.
- **We play the character the server has us play** (`LocalPlayer.handleOwnJoin`, from our own
  join echo). One picked as the host started the match, or in the ranked queue as it found one,
  reached the server too late to count, and the client played the match as the one it had picked:
  every shot and cast refused as another character's, every step judged at another's pace.
- How long a hold, a root, a slow and a speed boost have left is in every update about a player
  (design/combat.md), and their client holds them for that long. A phase is said again every 100ms
  while it lasts (`GLKeyboardHandler.update`, as a charge, a shield and a gem are): its cast is one
  datagram, and with it lost a player standing still in their phase was never phased on the server.
- A match starts where the server placed each player: the client takes its spawn from its own
  `PLAYER_JOIN` echo and sends nothing from `setWorld`. Picking one itself used to put players
  on the same spawn and show everyone teleporting at the start.
- **The dead don't move.** A client goes on sending steps until it hears it has died; the server
  ignores every update from a dead player (`ClientHandler.handlePlayerUpdate`). Taken, the body
  walked on across everyone's screens and picked up whatever it passed, which the respawn then
  threw away. The respawn is a server move, so nothing sent from the last life counts after it.
- **A hold holds against every way of moving.** While a root or freeze lasts the server applies no
  step, blink or dash, and refuses a star; the client doesn't blink or dash while rooted, or use a
  star while held, and neither do bots. The client used to blink anyway: it showed the jump, the
  server kept the player where they were and said nothing, and the two disagreed until its later
  steps were refused.

Measured through a loopback harness (2026-10-15: a real match and two real clients, one walking and
killed and respawned over and over while the other watched, a fifth of all datagrams lost, 30ms of
latency and up to 90ms more of jitter): over 24 kills the watcher missed 6 deaths and 3 respawns
(the respawned player standing unseen) and the victim 6 of its own deaths, and a 400ms hold at full
health held its player past 2.2s, its 5s guess; with the newest word, deaths and respawns by TCP
and holds' times left, none were missed, and the hold held its player 433-530ms (it ends a trip
down the wire after the server's: the slowest of the updates that said how long it had left).

`PositionAuthorityTest`, `OnHitEffectsTest`, `PhaseShiftTest`, `TeleportValidationTest`,
`GameClientPositionTest`, `GameClientKnockbackTest`, `GameClientMatchTest` and
`GameClientStatusTest` pin all of this.

## Sessions, reconnects and names

- **A join from a player the match already has is a rejoin, and takes nothing from the join**
  (`ClientHandler.handlePlayerJoin`): the player's connection is rebound, and the client is sent
  the match — everyone in it with their teams, items, traps, its own state, the opening — but
  where the player is and how much health they have stay the server's. It used to put them
  wherever the join said and heal them to full: a teleport and a heal, a revival for the dead,
  whenever a client sent a join. **A join never puts anyone into a running match**
  (`GameServer.handleGlobalConnect` only routes one to a match that has the player, and the match
  itself refuses one from anybody it doesn't have: `JoinRequests`): a client that
  sent `PLAYER_LEAVE` and then `PLAYER_JOIN` came back fresh, wherever it said, as any character.
- **Nothing a client sends in a match is passed on as it came, but a step the server took.** What
  the match's handler says to pass on (`ClientHandler.processPacket` returning true), the server
  sends to everyone else in the match: an accepted position update (as the server has it,
  `GameInstance.relayed`), a rejoin, a leave. A shot, a trap, an item, a press of R — taken or
  refused — is never relayed: the server tells of what came of it itself (a spawn, a trap on the
  ground, a heal). A refusal that was passed on would be a shot on everyone's screen that was never
  fired. Each request's tests hold every one of its ways out to it.
- **One session an account.** A login while the server still holds another connection open for
  that account closes it and ends that session as a disconnect would (`GameServer.
  leaveEverything`): out of the ranked queue, its lobby, and its match. It is told why first
  (SESSION_END, REPLACED), so its client doesn't log back in by itself (*Staying logged in*). It used to close the
  channel alone, and the player stayed in the match — a target standing still — and in the lobby,
  so every lobby the new session tried was refused as "already in a lobby" until the match ended.
- **A player goes by the name they logged in with** (`Sessions.accountNames`), not by the name
  in their join, which let anyone appear in a lobby or in chat as anyone else.
- **Lobby 0 is no lobby** — on the wire and in the client — so `LobbyManager` never hands it out
  when its numbers wrap at 32768.
- **Entering a lobby leaves the ranked queue**, and the matchmaker leaves out anyone it finds in
  a lobby (it works from a snapshot): a player queued while in a lobby was taken into the ranked
  match and left behind in the other as a member who would never come back.
- The client ignores an update about a player who has left the match (`GameClient.
  departedPlayers`): updates come over UDP and the leave over TCP, and one arriving after the
  leave brought them back as a player called "Player" who never went away.

`ReconnectTest`, `AuthFlowTest`, `LobbyManagerTest`, `RankedQueueTest` and `GameClientMatchTest`
pin these.

## Staying logged in

A session lasts as long as its connection (its token renewed hourly, layer 8). What outlives a
connection is the login's **refresh token**, as OAuth has it: a password login (or a signup)
starts a *family* and gives the client its first token, and a token logs the client in again
without the password (`AUTH_REQUEST` with action REFRESH), once. So the player stays logged in:

- **For as long as the client is open.** It holds the token in memory (`ClientMain.savedLogin`),
  and when the connection drops it logs back in by itself (`ClientMain.connectionLost`: six tries
  over about half a minute, for a server restarting) and lands in the lobby browser. A match it
  was in is gone: the server took it out when the connection dropped.
- **Between launches, if the player ticked "Remember me".** The token is kept on disk as well
  (`client/net/LoginStore`: `login.properties` in the player's settings folder — Application
  Support on macOS, `%APPDATA%` on Windows, `~/.config` elsewhere — or wherever
  `GRIDGAME_LOGIN_FILE` says; readable by the player alone, `rw-------` in a `rwx------` folder,
  written beside it and moved into place), and the next launch logs in with it: the login screen
  is the saved login's card ("Continue as ..."), pressed for the player. Unticked, nothing is
  written, a login an earlier run kept is deleted, and closing the client ends the login on the
  server (LOGOUT).
- **For a month at most.** A family lasts `RefreshTokens.LifetimeMs` (30 days) from its password,
  however often it is used: exchanging a token doesn't put its end off. Then the password again.

The server (`server/account/RefreshTokens`, `AuthDatabase`):

- **Only a token's SHA-256 is stored** (`refresh_tokens`, a row a token: its family, the account,
  the name the family's password login used — the one a refresh login goes by — when it was
  issued, when the family runs out, its state). A copy of the database logs nobody in. A token is
  256 random bits, so a plain hash is as good as a slow one.
- **Every use exchanges it** for the next in its family: a login's reply carries a new token
  (REFRESH_TOKEN, after the session's token and before the answer, so it is signed and the client
  keeps it before it acts on the answer).
- **A token comes back only if it was copied**: the client never sends one it has exchanged. One
  whose exchange was confirmed is a reuse, and the whole family is revoked and the session it is in
  use on ended (SESSION_END, REVOKED), whichever of the two copies that was, the thief's or the
  player's. The player logs in with their password; the thief has nothing.
- **An exchange is confirmed when the client is first heard on the session it started**
  (`Sessions.heardFrom`: the first TCP packet signed with the new session's token, its join).
  Until then the old token is still taken, since the reply may have been lost with the connection
  and the client tries again with the token it has. Tried again, the token it was exchanged for is
  dead (a copy of the lost reply is no good to anyone); logging in with the new one instead
  confirms the old one was had. A strict exchange, with no allowance for a lost reply, would have
  logged a player out for good on the flaky connection that a reconnect usually is.
- **A refused token counts as a wrong password** (per address and per connection, the same
  cooldown), and a LOGOUT (any token of the family) says nothing back, so neither tells anyone
  whether a token was good. A database error refusing a refresh login says "Try again later", so
  the client keeps a token that may well be good.
- An account keeps at most `MaxFamiliesPerAccount` (10) families, the one used longest ago going
  first; a family keeps the hashes of its last 32 used tokens, to know one when it comes back; and
  the cleanup loop deletes families that ran out, hourly.

The client, told why the server ended a session (SESSION_END, read on the network thread as it
arrives, since the disconnect right behind it stops the packet thread):

- **REPLACED, the account logged in somewhere else.** The saved login's card, with why, and it waits
  for the player: two clients that logged back in by themselves would take the account from each
  other for ever. "Continue" takes it back.
- **REVOKED, the login is over** (logged out elsewhere, or a copy of its token turned up). The token
  is forgotten, here and on disk, and only the password will do.
- Anything else (no word: the connection dropped, the server restarted, the session couldn't be
  renewed) logs back in by itself. A refresh refused with "Login expired" forgets the token too.
- **Logging out** (the profile's Log out) ends the family on the server and deletes it here; "Use
  another account" on the card does the same, from a connection of its own.

Not covered: a client's first connection to a server is taken on trust (layer 1), as SSH's is, so
someone in the middle of that one connection could be pinned in the server's place (the pinned
identity is in `known_servers.properties`, to compare with the one the server prints as it
starts); and a token copied off the disk works until the player next logs in with theirs (which
ends both) or its month runs out. Two clients on one machine share the remembered login unless one
is given a `GRIDGAME_LOGIN_FILE` of its own.

`RefreshTokensTest` (the database), `StayLoggedInTest` (the server, through its TCP handler),
`ClientNetworkTest`, `GameClientLoginTest`, `LoginStoreTest` and `WelcomeScreenTest` pin this.

## A problem report's upload

A problem report (design/diagnostics.md) is megabytes: a match's recording, the client's log,
screenshots. Sent as packets it would be 40 a second at most (layer 3), behind everything else the
session sends, and as frames on the session's own stream it would hold up whatever the match sent
behind it. So it goes down a connection of its own, which carries the report and nothing else:

- **Asked for on the session.** The client says a report is ready (PROBLEM_REPORT BEGIN, signed: its
  id, size, CRC-32, the match it is about), and the server answers with a ticket (READY): 16 random
  bytes, good for one upload of that report by that player within 60 seconds. Or it refuses
  (REFUSED, with why and when to try again): too big (64 MiB), too many from that account (6 an hour,
  20 a day), too many under way (4 at once, one a player), no room left (2 GiB of reports). A report
  it has already, sent again after its answer was lost, is answered with its code (ACCEPTED), and
  kept once. The ticket only travels inside TLS, on the session it was asked for on.
- **A second connection, logged in with the ticket.** The client opens another TLS connection to the
  same server, held to the same pinned identity (layer 1), and sends one frame: an AUTH_REQUEST
  UPLOAD carrying the ticket and the report's id, unsigned as every AUTH_REQUEST is. It is a login
  like any other to the rate limits: the five connections a minute an address has, and a ticket that
  isn't good (unknown, used, run out, another report's) counted as a wrong password of its address
  and the connection closed. A session's own connection is never given over (refused, and the
  session goes on).
- **Never a session.** A good ticket gives the connection over to the report (server/net
  `UploadReceiver.takeOver`): the frame decoder is taken out and the TcpHandler replaced by a
  receiver, so nothing on it is read as a packet again; it has no token, no player, no lobby, no
  match, and nothing it sends reaches anything but a file. The server writes the go-ahead (READY)
  only after the swap, and the client waits for it before it sends a byte, so no byte of the report
  can be read as a frame. The connection is marked as an upload, so the login deadline (15s) leaves
  it be.
- **Exactly what it said, or nothing.** The receiver takes exactly the size BEGIN gave, raw, into a
  file in `problem_reports/.incoming` with a running CRC-32: a byte more, or a CRC that isn't BEGIN's,
  and nothing is kept (FAILED CORRUPT); 30 seconds without a byte, ten minutes in all, or the
  connection closing first, and the part is deleted (FAILED TRUNCATED, if it can still be told). Whole,
  it is moved into its own folder with what the server knows of it, and the client told the report's
  code (ACCEPTED); then the server closes the connection.

What it doesn't stop: a player can keep one of the four upload places taken by asking for tickets
and not using them (each runs out in a minute), which holds up other players' reports, not the
game; and an account's twenty a day can fill the 2 GiB, after which reports are refused until whoever
runs the server clears some out. `ProblemReportsTest` pins all of it, an upload over real TLS among it.

## Match servers

A match can be played on a server of its own, a **match server**, rather than in the server the
players are logged in to, the **central server**: so that matches can be spread over many machines
(ops/kubernetes runs them as an Agones fleet), while logins, accounts, lobbies, matchmaking, ratings,
chat in lobbies and problem reports stay on the one central server. The central server plays every
match on match servers once it is started with a control port (`--control-port`, or
`GRIDGAME_CONTROL_PORT`, and the cluster's secret in `GRIDGAME_CLUSTER_SECRET`); without one it plays
them itself, as it always did. The MMO's world is always played on a match server hosting it as a
zone, a **zone server** (*The MMO's zones*, below): one of those registered, or, without a control
port, one the central server starts inside its own process. The code is server/cluster:
`MatchDirector` (the central server's side: the control port, its registered servers and their
matches), `ZoneDirector` (the central server's side of the zones), `MatchServer` (a match server, and
`ZoneHosting`, what it does as a zone server), `ControlLink` (between them); and on the client
`MatchConnection`.

- **A match server dials the central server and registers.** It connects to the control port and
  proves it holds the cluster's secret, as the central server proves it does (`ControlLink`: a nonce
  each way and an HMAC over both, then every frame MAC'd under a key made of the secret and the
  nonces, numbered each way, and written in that order whatever thread sends it; TLS keeps it private,
  as tickets cross it). It registers where its
  players reach it (Agones' address and port in Kubernetes, `GRIDGAME_PUBLIC_HOST`/`PORT` to say
  otherwise), the fingerprint of its TLS key, which it makes afresh at every start, and its
  **capacity**: how much it plays at once, in slots (`--matches`, or in Kubernetes its Agones
  counter's capacity), and how many zones of the MMO it may host (`--zones`, or in Kubernetes its
  `zones` counter's capacity, one otherwise; none from a server too old to say). A server of no slots
  is a zone server alone and is handed no match; one of neither isn't registered. On Kubernetes the
  two are fleets of their own: the match servers host no zone (`--zones=0`), the zone servers play no
  match (ops/kubernetes/CLAUDE.md, *The zone servers*). Both ends say something every 2s; a link
  silent for 10s is closed.
- **A match takes slots by what it costs** (`MatchSpec.slotsFor`), in matches of eight humans: a
  match costs something for being played at all, something for everyone in it, and something for its
  humans times everyone (each human is sent everyone's moves and shots),
  `(224 + players × (humans + 2)) / 304` rounded up. Eight humans are one slot, twelve or sixteen two,
  twenty-four three, thirty-two (a lobby's most) five, eight with any bots two, and nothing is less
  than one: a duel, Teams, practice with its bots. The formula, and how many slots a match server has,
  were measured (ops/kubernetes/CLAUDE.md, *How many matches a match server plays*; refitted
  2026-11-15, once a match's datagrams went one a player a tick, from sixteen humans three slots and
  thirty-two ten).
- **A lobby's match is handed to a match server with room for it** (`MatchLauncher.start` →
  `MatchDirector.launch`): everything its lobby says of it, its players in the lobby's order with
  their characters, its bots, the match's id, its slots, and a ticket for each player (16 random
  bytes). Of the match servers with room, the fullest takes it: matches are packed, so the others
  empty and an autoscaler can take them away. A match bigger than a whole match server goes to an
  empty one. None has room: it waits, the oldest first, for one to register or make room (an
  autoscaler adds them as matches fill them), and its players are read from the lobby when it is
  handed out; after 30s it doesn't start and the lobby closes, as a match that fails to start always
  did. The match server makes a lobby of its own of it and launches it as the central server would
  (`MatchLauncher.launch`), its players seated where their spawns are but not yet connected, and
  says "started". One it has no room for after all, or that reaches it as it drains, it gives back
  ("failed", to be tried again), and the central server hands it to another, first in line (and
  that match server nothing for a second).
- **Only then are its players told where to play it** (`MATCH_ASSIGN`, on their session: the address
  and their ticket, then the key's fingerprint), so none arrives before the match server has the
  match. The client connects there on a second connection, **holding the match server to the key the
  central server named** (a `KnownServers` of its own with that one pin: nothing taken on trust, and
  a match server's port, used by one pod after another, never mistaken for a key that changed), and
  logs in with its ticket (`AUTH_REQUEST MATCH_JOIN`), which says which of the server's matches is
  theirs. Every ticket of every match it plays is compared, in constant time, and one that is no
  good counts as a failed login of its address. A good one gets a session of the
  match server's own (a token, signed packets, replay windows and rate limits, as on the central
  server) and is sent the match as a rejoiner is (`ClientHandler.admit`): GAME_STARTING,
  MATCH_INFO, WORLD_INFO, its own join, everyone else's, the items, traps and tiles, its state, the
  opening and the clock. The client sends a heartbeat the moment it is in, not a second later: the
  match server learns where to send its datagrams from it, and without it every update about
  everyone else by datagram was lost for that second.
- **From there it is a match as any other**, on the same handlers, validator, ticks and bots, on
  executors of its own beside the match server's other matches; what a player sends there goes to
  the match their session was admitted to, and a session is the player's in one match at a time (one
  who left a match and was sent to another on the same server has the new one's, and the first,
  letting its players go as it ends, leaves it be). What the client sends about the match (steps, shots, items, traps, R, a quest asked about or a chest opened in the MMO's world, match and team chat) goes to the
  match server (`MatchConnection.goesToMatch`); the rest (lobby actions, a leave, chat in a lobby,
  the profile, problem reports) to the central server, on the session that stays open beside it.
  Packets to either count from one sequence number: each server sees its share still in order.
- **Leaving.** A player who leaves (the menu Esc brings up, its Leave pressed twice) tells the central server, whose lobby tells the match
  server ("remove"), and closes the match connection; one whose match connection drops, or who never
  connects within 30s, is taken out of the match by the match server, which tells the central server
  ("left"). Either way they are out of the match and the lobby, as on one server. A client whose match
  connection drops while it plays is back in the lobby browser (`lobbyClosedListener`). The last
  human leaving abandons the match ("abandon"); leaving practice ends it scored ("end").
- **The end.** The match server scores it (`MatchScoring`: GAME_OVER and a SCORE_ENTRY each, to its
  players) and sends the outcome with the match's journal ("ended"). The central server keeps the
  results and the ratings (`MatchEnd.recordRemote`, then a ranked player's STATS on their session),
  keeps the journal for a problem report about the match, takes the lobby down and says "recorded";
  only then does the match server send SCORE_END (10s at most waiting for it, which holds up nothing
  else it plays), and two seconds later it closes its players' connections and its slots are free
  again ("released"), for the next match.
- **A match server going away** (its link closed) ends every match it played without a result: the
  central server takes their lobbies down, and the clients, their match connections dropped, are
  back in the browser. **The central server going away** does the same from the other side: the
  match server stops every match it plays, closes every zone it hosts, lets their players go and
  dials again.
- **Draining.** Told to stop (SIGTERM: Kubernetes deleting its pod), a match server takes no new
  match (it says "draining", and the central server hands it none, nor a zone; one already on its way
  it gives back) and plays the ones it has to their end, and has each zone it hosts moved to another
  server with everyone in it (below, *The MMO's zones*), `--drain-seconds` at most, then stops. In
  Agones it is Allocated while it plays anything, a zone among it (a lingering one too), which a fleet
  scaling down leaves be, and Ready while it plays nothing, which it may take away; its `matches`
  counter says how many slots it has taken, and a zone server's `zones` counter how many zones it
  hosts, and each fleet's autoscaler keeps enough of them free (ops/kubernetes).

### The MMO's zones

The MMO's world (design/mmo.md, *Going in, and leaving*, *Crossing*, *Copies of a zone*) is played on
zone servers, as zones joined by gates (fourteen since the Metropolis, 2026-11-28), each a world of its own, and a full zone as several copies
of it, each a world of its own too (plans/mmo-scale-3-regions.md, phases 1-5, built 2026-11-22). A match
server is told of a match with its players seated; a zone is a world players arrive in and leave while
it runs, and walk out of into the next, so the control link carries more about one (`ZoneSpec`, every
message carrying the zone's own id, `zone`, which is how the control port tells them from a match's and
hands them to the `ZoneDirector`, and a copy of a zone from another):

| To a zone server | From one |
|---|---|
| `open`: the zone's id, its name, its map, the world's lobby (its id is the match's), its seats, and which copy of the zone it is (1, 2...: for log and status lines, "citadel#2") | `opened`, or `failed` (it couldn't: the server isn't offered another for 10s) |
| `expect`: a player, which arrival of theirs this is (a number), as which character, their ticket, where they come in (`hub`, or the name of the gate they come through), what they carry (`Carried`: nothing at the hub) | `expecting`, then `arrived` once their client has logged in |
| `remove`: a player, by their arrival (they left the world on the central server, or go in again) | `left`: a player, by their arrival (their connection dropped, they went quiet, or they never came within 30s) |
| | `crossing`: a player, by their arrival, went through a gate (its name, the zone and gate across, what they carry) |
| `credit`: a kill a player made with a shot left in a zone behind them, theirs here (the victim, their character) | `credit`: a shot of someone no longer in the zone killed (who, the victim, their character) |
| `ways`: the ways into zones that are shut, and why (every copy of a zone at its seats and no server with room for another, `FULL`; not open and no server with room to open it, `NO_ROOM`), whenever that changes and to a server as it registers | |
| `move`: its server is draining, and another copy of the zone, with room for everyone in it, is open on another: everyone in it to be sent there | `moving`: a player of a zone being moved, by their arrival, sent out of it (the cell they stood on, what they carry) |
| `close` (nobody has been in it for its linger, five minutes; or, moved, nobody is left in it) | `closed` (or of its own accord: lost, as if its server had gone) |
| `arena-state`: the tavern's pit as it stands (design/mmo.md, *The tavern's pit*), to tell everyone in that copy of the tavern and whoever arrives | `arena`: a player in the tavern asks something of its pit (a challenge, a seat, odds, a bet, to watch), any stake already out of their purse |
| `arena-word`: the book's word to one player of the zone, and the gold it pays them | `arena-unpaid`: that word found nobody there by that arrival: sent on to wherever they are now |
| `arena-out`: take this player out of the tavern to its bout, to fight or watch it; `arena-calledoff`: not after all | `arena-gone`: a player taken out to a bout, what they carry (held by the central server while they are away); `arena-stay`: one asked out who isn't there to go |
| `party` (to every zone server): one party of players as it stands (design/mmo.md, *Parties*: its number, each member's id, name, character, zone and whether they lead it; none, it is no more; whoever left it), as it changes; `parties`: every one, as a server registers | `party-ask`: a player there asks something of a party (ASK, ANSWER, LEAVE, PUT_OUT), by their arrival |
| `party-word`: a notice to one player of the zone about their party | |

- **A zone opens on the registered server with the most room for zones** (then the one with the
  fewest slots of matches taken), as its first player is on the way; another arriving as it opens is
  expected there too, once it is open. None has room: they wait, 30s at most, for one to register
  (an autoscaler's; the one inside the central server as it starts) or answer.
- **A building's inside opens beside the town it is entered from** (design/mmo.md, *Buildings*): on
  the server of the copy of the town whose door its player went in by, a copy of its own there,
  whatever that server's room, and taking none of it (whoever is inside has left the town, so the
  server plays the players it did, in two worlds); its zone server takes the "open" beyond its room
  for zones, and its Agones `zones` counter counts only the zones that take room. With that server
  gone or draining, the fullest copy elsewhere with a seat, or one opened beside another copy of its
  town. So a door never refuses for want of a seat or of room, and no pod is ever started for a room.
- **A full zone has copies** (design/mmo.md, *Copies of a zone*): whoever goes into a zone is sent to
  the fullest copy of it with a seat (or one opened for them), and while every copy anyone is in has
  passed nine tenths of its seats one more is kept open ahead, on the server with the most room; an
  empty copy closes its linger after it emptied, but not while it is the one kept ahead. A zone server
  hosts a copy as any zone, by its id. Going in refuses (HUB_FULL), and a gate (FULL), only when no copy
  has a seat and no server has room for another.
- **A player is sent there only once it expects them** (`MATCH_ASSIGN`, as for a match: the
  address and their ticket, then the key's fingerprint). A server that never answers an `open` or an
  `expect` within 30s: the player is refused, the server told to forget them.
- **A ticket is the only way in, and it is good once.** The zone server compares it with every
  ticket it expects, of every zone, and every match's, in constant time; the one it matches is used up
  as it is taken (`ZoneHosting.arriveInZone`), so a second login with it finds nothing, and a ticket
  nobody gave counts as a failed login of its address. A good one gets a session of the zone
  server's own, GAME_STARTING and the world, as an arrival in it (`MatchLauncher.arrive`). What the
  player sends there goes to the zone their session was admitted to (each session is in one match or
  one zone of the server's at a time).
- **Every answer about a player names their arrival.** One whose client lost the zone's server goes
  in again (below), which is a new arrival: `remove` for the one before goes ahead of the new
  `expect` on the link, and a `left` for the one before, which may cross them, changes nothing.
- **A zone server draining moves its zones** (design/mmo.md, *A zone server drained*): it says
  "draining" and is offered nothing more; each zone it hosts is given another copy of it to move to (the
  fullest with room for everyone in it, or one opened on the server with the most room), and once that is
  open the draining server is told `move` and sends everyone in the zone out of it as through a gate, by
  none (CROSSING GOING naming the same zone, then `moving` with where they stood and what they carry);
  each is a new arrival in that copy, on that cell, sent there by `MATCH_ASSIGN`, their seats there kept
  for them meanwhile. The zone left closes as its last has gone, and the server stops once it hosts
  nothing. With no copy and no server with room, the zone waits for one, and goes with its server if none
  comes in time.
- **A zone server going away loses its zones**: whoever had been sent there is out of the world's
  lobby on the central server, and whoever was still on their way is expected on another. A client
  whose connection to the world's server drops while it plays there asks to go in again
  (`MatchConnection.lostTheMatchServer`), once every five seconds at most, and arrives at the hub on
  whichever server has the world now; refused, or dropped again as soon, it is in the lobby browser.
  What it had in the world is lost with the server.
- **Crossing is a new arrival** (design/mmo.md, *Crossing*): the zone left says `crossing` with what the
  player carries, the director makes them an arrival in the zone across (opened if it isn't) at the gate
  across and has its server `expect` them, and on `expecting` sends the client `MATCH_ASSIGN` as for
  any arrival: a ticket good once, the key named. The client connects there before closing its
  connection to the zone it left (the zone server closes one still open 30s on itself), so a crossing
  costs a player a TLS handshake and a login, and the central server a few control messages. A zone
  server takes 60 new connections a minute from one address (`MatchServer.CrossingsPerMinute`; the
  central server, five: `RateLimiter`), since each crossing into one of its zones is one. A zone server
  judges every gate where the step is, with no round trip, by what the director last told it of the
  ways (`ways`).
- **The parties of players** (design/mmo.md, *Parties*) are the central server's (`PartyDirector`, handed every message
  whose kind begins "party"), since their members cross from server to server: every zone server holds the whole table
  as it was last told it (`party` as one changes, `parties` as it registers, which carry no `zone` and are handled on
  the link's thread, the table changed before anyone is told it), which every blow in its zones asks of, and tells each
  member in its zones their party as it changes and as they arrive. A player out of the world is out of their party
  (the zones' director tells the parties' keeper once its own lock is let go), and one going into a zone open more than
  once goes to their party's copy of it.
- **A tavern's pit** (design/mmo.md, *The tavern's pit*) is the central server's (`ArenaDirector`, handed every message
  whose kind begins "arena"): its bouts are matches launched on match servers as a lobby's are (`MatchDirector.launch`,
  a lobby of the arenas' own), its fighters and watchers out of the world meanwhile, each an arrival **away**, what
  they carry held by the zones' director until the bout sends them back into the tavern (`backFromArena`: a new
  arrival there, its client starting the world afresh). **A match takes watchers** (`RemoteMatch.watch`): the match
  server is told one to expect with a ticket ("watch"; "unwatch" to let them go), says it expects them ("watching"),
  and only then is the watcher sent `MATCH_ASSIGN`; their login with the ticket admits them as a watcher (a session of
  the server's own, GAME_STARTING, the match as it stands), told everything the players are and nobody in it; their
  leaving, an ARENA LEAVE or their connection's loss, is a "left" as a player's is. A bout's fighter's ARENA LEAVE is
  their leaving it. In a server started alone the zone server inside it has slots of matches for the bouts alone
  (`GameServer.OwnArenaSlots`).
- **A server started alone** (no control port) listens on a control port of its own on loopback,
  with a secret made at its start and never kept, and starts a zone server inside its own process that
  registers there (`GameServer.startOwnZoneServer`): room for every zone twice over, none for matches, on a port the
  system chooses for its players (`--zone-port`, `GRIDGAME_ZONE_PORT`: one of the operator's, opened
  as the server's own is, for a server reached through a firewall or a router; with the system's
  choice, any number of servers run side by side on one machine). Its players are told the address
  0.0.0.0 (`MatchServer.SameHostAsCentral`), which a client reads as the host it logged in to, by
  whatever address or name it reached that one: it needs nothing of the server's own addresses.

Not covered yet: a match survives neither end restarting (the central server keeps its lobbies in
memory, and nothing yet sets a running match back up with it when either comes back); a problem
report about a match still being played is kept without the match server's journal (one about a
match that has ended has it), and one about the MMO's world is never kept with its zone's; a client
whose match connection drops can't rejoin the match (its ticket would still be good: the client
doesn't try; in the world it goes in again, at the hub, and what it carried is lost: a zone server that
crashes, unlike one drained, moves nobody); a zone is placed by room for zones and slots of matches, not
by how busy each server is (each zone server's status line says it, zone by zone; the director doesn't
read it yet); and the central server is one process, so it is the limit
on logins, lobbies and crossings however many match and zone servers there are (what a crossing costs
it: design/mmo.md, *What a crossing costs*; what a player in the world costs it, and the cap it keeps of
its own, `GRIDGAME_WORLD_SEATS`: *The world with copies*). A match server's sessions are renewed an hour in, on
their connection there, as the central server's are (layer 8; `MatchServer.cleanup`): a match is
shorter than that, but the world is played for hours, and its handlers drop a session whose token has
run out (a world's every player was sent back to the hub at the hour until it did). Behind one NAT (kind on a laptop) every player has
the same address, which the per-address limits can't tell apart: `GRIDGAME_CONNECTIONS_PER_MINUTE`
raises the connection limit there, and a real cluster's Service keeps players' own addresses
(`externalTrafficPolicy: Local`, ops/kubernetes). `MatchServerTest` (e2e: a central server, match
servers and real clients over loopback: a match played, kept and played again, practice with its
bots, a ranked duel rated, leaving, a dropped connection, a match server going away, a match waiting
for one and giving up, a bad secret, a bad ticket; two matches at once on one match server, each its
own, one ending as the other plays on; a match waiting for room on a full one; a player who left one
match for another on the same server playing on as the first lets its players go; a draining match
server handed nothing new and stopping once its match is over) and `MatchDirectorTest` (the central
server's side against match servers the test scripts: packed, given back, waiting for room, drained,
a match bigger than a match server, every match of one that goes away lost, a zone server of no slots
handed no match) pin the rest; `ZoneServerTest` and `ZoneDirectorTest` the zones (design/mmo.md,
*Tests*), and `GameClientMmoTest` the client's side of them.
