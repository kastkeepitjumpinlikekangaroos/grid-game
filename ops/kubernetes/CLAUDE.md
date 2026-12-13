# ops/kubernetes

The game's servers on Kubernetes: one central server (logins, accounts, lobbies, matchmaking,
problem reports), a fleet of match servers that play the matches, many to a pod, and a fleet of zone
servers that play the MMO's world, a zone to a pod (design/networking.md, *Match servers*, *The MMO's
zones*; server/CLAUDE.md, *cluster*), run by [Agones](https://agones.dev). And a local cluster on kind
to try it all on this machine, and a load test that measures what one match server plays at once and
what the world's zones cost on servers of their own.

```bash
ops/kubernetes/kind-up.sh       # cluster, Agones, the image, the servers; again after a code change
GRIDGAME_AUDIO=off bazel run //src/test/scala/com/gridgame/e2e:cluster_smoke -- 127.0.0.1 25570 4
ops/kubernetes/kind-down.sh     # all of it gone, accounts too
ops/kubernetes/loadtest.sh /tmp/lt --pin=6-7 --others=0-5 --hog=2 -- --stages=8,16,24   # below
ops/kubernetes/loadtest.sh /tmp/lt --mmo --pin=4-7 --others=0-3 -- --stages=100,200,300  # the MMO's world (--zone-server: its own)
ops/kubernetes/loadtest.sh /tmp/lt --zone-servers=3 --cross --pin=5-7 --others=0-4 -- --stages=100,200  # crossing gates
ops/kubernetes/loadtest.sh /tmp/lt --zone-servers=3 --pin=2-7 --others=0-1 --udp-threads=4 --java="-XX:ActiveProcessorCount=4" \
  -- --stages=300 --in=citadel,wildwood,colony                                            # zones busy and idle (below)
ops/kubernetes/loadtest.sh /tmp/lt --zone-servers=3 --pin=2-7 --others=0-1 --hog=1 --hog-pin=1 --udp-threads=4 \
  --java="-XX:ActiveProcessorCount=4" --zone-seats=citadel=150 -- --stages=150,300 --in=citadel   # copies of the hub (below)
ops/kubernetes/worldbench.sh /tmp/wb --pin=4-7 -- --spread=world --find                   # the world bench on Linux
ops/kubernetes/worldbench.sh /tmp/fb --pin=4-7 --fanout -- 1000 18 320 --sockets=1,2,4      # what several UDP sockets send
```

Then log in at `127.0.0.1:25570` with the client (its login screen asks for the host and port). The
first time, the client pins the cluster's central server as it would any server; a second cluster
made later at the same address shows another key, and the client says so ("Trust the new
identity"). The match servers' keys are never pinned: the central server names each to its players.

The servers' logs: `kubectl -n gridgame logs deploy/central -f`, and a match server's
`kubectl -n gridgame logs <pod> -c match-server -f` (`kubectl -n gridgame get gameservers` names
them), or every one at once: `kubectl -n gridgame logs -l agones.dev/role=gameserver -c match-server
-f --prefix` (its pods carry no fleet label); a zone server's the same with `-c zone-server` (`kubectl
-n gridgame get gameservers -l agones.dev/fleet=zone-servers` names them). A match server says every
30s, while it plays anything, how many matches and players it has, how late their ticks ran, and the
CPU, GC and heap it used (its status line); a zone server, while it hosts a zone, its zones and
players, its ticks, CPU, GC and heap, then each zone by name with its players and how its own ticks
went (`Zone server: status: 2 zone(s), 112 players; ticks ...; CPU 0.21 of 4 core(s); ...; in citadel
100 players, its tick 1.2ms, p99 <=4ms late, worst 6.1ms; in wildwood 12 players, ...`).

## What is here

| File | What it is |
|---|---|
| `Dockerfile` | one image for both servers (`gridgame:dev`): the two deploy jars and the worlds (the MMO's zones, `worlds/realm/`, among them: what its world is played as), on Temurin 21's JRE, as uid 10001 |
| `build.sh` | builds the deploy jars with Bazel and the image from them, for this machine's processor |
| `base/` | the servers, for any cluster with Agones in it (`kubectl apply -k base`, the secret made first: below): `central.yaml`, `match-servers.yaml`, `zone-servers.yaml` |
| `overlays/kind/` | the same reached on this machine's localhost, the zone servers four of five zones each |
| `node-tuning/` | a real cluster's nodes' socket buffers raised for the zone servers (*A node's receive buffers*): applied on its own, never on kind |
| `kind-cluster.yaml` | the local cluster: one node, its ports on 127.0.0.1 only |
| `kind-up.sh`, `kind-down.sh` | the local cluster up (idempotent: run it again to roll a new build out) and down |
| `loadtest.sh`, `loadtest_report.py` | what one match server plays at once, measured (*How many matches a match server plays*); with `--mmo`, the MMO's world from real clients (its towns empty unless `--townsfolk`, its zones without bots of their own unless `--world-bots`), with `--zone-servers=n --cross` its players crossing from zone to zone, with `--zone-servers=n` and the driver's `--in=<zones>` each zone on a server of its own, busy or idle, and with `--zone-seats` copies of a zone that fills (*The MMO's world, from real clients*, *Crossing, from real clients*, *Zones on servers of their own*, *Copies of the hub, from real clients*) |
| `worldbench.sh` | the world bench (design/mmo.md, *How many it holds*) on Linux, in a container (*The world bench on Linux*) |

## How it is laid out

- **Namespace `gridgame`.** Agones is told to run GameServers there (`gameservers.namespaces`).
- **The central server: a Deployment of one** (`strategy: Recreate`: never two at once). Its lobbies
  are in its memory and its accounts in SQLite, so it can't be more than one; its working directory
  is a volume (`central-data`) holding the account database, its TLS identity (which players' clients
  pin: losing it makes every client warn that the server changed) and the problem reports. It listens
  for players on 25565 (TCP and UDP) and for match servers on 25575 (`--control-port`), which only
  the `central-control` ClusterIP Service exposes. Players reach it through the `central`
  LoadBalancer Service, with `externalTrafficPolicy: Local` so their own addresses reach it: its
  per-address limits and its check that a player's datagrams come from where their TCP did need them.
- **The match servers: an Agones Fleet** (`match-servers`) of pods that live on, each playing as
  many matches at once as its `matches` counter's capacity: 16 slots, an eight-player match being one
  (`MatchSpec.slotsFor`: bigger matches take more; *How many matches a match server plays*). Each
  dials `central-control` and registers with its capacity (read from the counter), and tells Agones
  it is Ready. The central server packs matches onto the fullest with room. A match server playing
  anything is Allocated, which a fleet scaling down leaves be, and keeps its counter at the slots it
  has taken; playing nothing, it is Ready again, and may be taken away. Agones gives each a port
  (`portPolicy: Dynamic`, `protocol: TCPUDP`: TCP and UDP on one number) on its node's address, which
  is what it tells the central server its players are to use. `GRIDGAME_PUBLIC_HOST` /
  `GRIDGAME_PUBLIC_PORT` say otherwise (the kind overlay says 127.0.0.1).
- **The MMO's zones: a fleet of zone servers of their own** (`zone-servers`, since 2026-11-22: *The
  zone servers*, below; design/mmo.md, *Going in, and leaving*, *Crossing*; design/networking.md, *The
  MMO's zones*). Each pod is a `match_server` that plays no match (`--matches=0`) and hosts as many of
  the world's zones as its `zones` counter's capacity: one. The central server's zones' director opens a
  zone on the one with the most room as its first player is on the way (the hub's as someone goes in,
  any other as someone walks through a gate into it), and another copy of a zone as the copies anyone is
  in pass nine tenths of their seats (design/mmo.md, *Copies of a zone*); its map is loaded from `worlds/` under the zone
  server's working directory, `/app` in the image, which has them (the central server needs none). Its
  players are sent there by MATCH_ASSIGN as a match's are, by the address and Agones port it registered
  (127.0.0.1 and 26000-26009 on kind). The match servers host none (`--zones=0`).
- **The autoscaler keeps 8 slots free** across the fleet (`type: Counter` on `matches`: one pod at
  least, ten at most, looked at every 10s): a lobby starting never waits for a pod to start. Played
  with ten matches at once on kind, one pod took all ten and the autoscaler added a second as only six
  slots were left; once they ended the first was Ready again and the fleet went back to one.
- **A match server deleted drains** (the fleet scaling down or rolled onto a new image, a node
  drained, `kubectl delete gameserver`): it takes no new match and plays its own to their end
  (`GRIDGAME_DRAIN_SECONDS`, 30 minutes, a match's longest; `terminationGracePeriodSeconds` 30s more),
  then stops. Deleted with a match under way on kind, its pod stayed Terminating for the minute the
  match had left, the match played to its scoreboard, and the fleet started another in its place.
- **Its pod: 500m of CPU and 512Mi requested, 1Gi of memory at most, no CPU limit** (a limit's
  throttling stalls every match on the pod at once), and a JVM held to G1, to threads for two cores
  (`-XX:ActiveProcessorCount=2`: with no limit it would size them for every core of the node) and to
  a heap of half the pod's memory.
- **UDP: as many sockets on the port as half the cores the JVM sees, four at most**, on Linux's own
  transport (epoll), a thread each (`GRIDGAME_UDP_THREADS` says otherwise; design/networking.md,
  *Several sockets, a thread each*). A match server's JVM is held to two (`ActiveProcessorCount=2`),
  so it binds one, as before: a pod's matches send far less than a thread does. Measured with
  `loadtest.sh` (2026-11-21, the build before and after back to back, twice, 8 and 16 matches of
  eight): on one socket a match costs what it did (0.23 / 0.34 cores against 0.22-0.23 / 0.35-0.36,
  ticks and round trips alike); on two, as a match server binds when its JVM sees four cores (the
  load test's own, unpinned in the JVM), a tenth more (0.25-0.26 / 0.37-0.38): two threads woken
  every match tick for little to send each. The central server
  (`base/central.yaml`, no processor count) sees the node's and binds up to four. **A zone server**
  sets `GRIDGAME_UDP_THREADS=4` and `-XX:ActiveProcessorCount=4`: four sockets, as a zone's seats were
  measured with (*The zone servers*, below).
- **A node's receive buffers.** Linux grants a socket no bigger a buffer than the node's
  `net.core.rmem_max` (212,992 bytes on most machines) whatever the server asks for (4MB), and that
  setting is the node's, not a pod's: no container can set it (it isn't kept per network namespace).
  Where a world is played, the players' datagrams are what is lost first by UDP on the stock ceiling
  (the world bench in Linux, 2026-11-21/22: raised to 8MB, a world's server held 5,000 in `spread`
  where it held 4,500, and after the split 6,250 / 8,500 in `spread` / `brawl` where it held 4,650 /
  6,500; design/mmo.md, *How many it holds*). So raise it on every node the zone servers may land on:
  `kubectl apply -k ops/kubernetes/node-tuning` (a DaemonSet that sets `rmem_max` and `wmem_max` to 8MB
  on each node as it starts, from a privileged pod on the node's network, then sleeps; it only raises a
  ceiling), or the node pool's own setting where the cloud has one (GKE: a node system config's
  `linuxConfig.sysctls`; EKS: the launch template's user data, `sysctl -w`; AKS: `--linux-os-config`'s
  sysctls). Never on kind: its node is Docker's VM, which everything on this machine shares (raised there
  for a measurement only, and put back: *The world bench on Linux*).
- **The cluster's secret** (`gridgame-cluster`, key `secret`), which both prove they hold on the
  control link: made by `kind-up.sh` once (`openssl rand -hex 32`) and never in a manifest. Anywhere
  else, make it first: `kubectl -n gridgame create secret generic gridgame-cluster
  --from-literal=secret="$(openssl rand -hex 32)"`.
- Telemetry is off (`OTEL_SDK_DISABLED`): there is no collector in the cluster yet
  (ops/observability is the local one).

## The zone servers

`base/zone-servers.yaml`, since 2026-11-22 (plans/mmo-scale-3-regions.md, phase 4):

- **A zone a pod.** Each is `match_server --matches=0`, its room for zones its GameServer's `zones`
  counter's capacity (one: a zone at its seats, 600, is what one zone server was measured to hold,
  design/mmo.md, *A zone's seats*), registered with the central server. Ready while it hosts nothing;
  Allocated while it hosts a zone, a lingering one too (an empty zone stays five minutes,
  `ZoneDirector.LingerMs`, keeping its pod Allocated that long), so a fleet scaling down never takes a
  zone with it. The counter's count is the zones it hosts. **A building's inside is no zone to the
  fleet** (design/mmo.md, *Buildings*): a tavern, a shop or a bank is opened on the pod of the copy of
  the town it is entered from, beyond its room and not on its counter, since whoever is inside has left
  the town and the pod plays the players it did; so the thirty-nine rooms of the world cost no pod.
- **Its size: three cores requested and no CPU limit, 1Gi of memory requested and 2Gi at most**, its
  JVM told four processors (`-XX:ActiveProcessorCount=4`) and four UDP sockets
  (`GRIDGAME_UDP_THREADS=4`), a heap of half its memory: what a zone's seats were measured on (the world
  bench in Linux, four CPUs, four UDP threads: a zone's crowd held at 1,000-1,350, its seats three fifths
  of the lower). A zone of real clients costs far less than that ceiling (*Zones on servers of their
  own*, below), but a crowd's bursts and a stream of crossings' TLS handshakes are what a zone has to
  ride without a late tick, and on a node whose every core is taken a pod can count on its request and no
  more (*How many matches a match server plays*). No limit, for the same reason as a match server's.
- **Its memory holds a zone four times as wide** (measured 2026-12-11 on the Citadel laid 4 by 4, 3,200 cells
  a side with sixteen times the camps: design/mmo.md, *A zone four times as wide on its server*): such a zone
  is 84 MB of heap after a collection with 300 players and 88 to 95 MB with 600, where today's is 37 to 65 MB
  (39 MB of it the map's tiles), and with its own bots 10 MB more for each table of its ways (its town's and
  each gate's they have gone out by: 50 MB at the most). A pod of one zone, a heap of 1 GiB, has room to
  spare and stays as it is. **A pod of five zones doesn't**: the local cluster's had a limit of 1Gi, so
  512 MB of heap, for what would be 300 to 500 MB of five idle zones before anyone is in them, and a zone
  server out of memory exits; its limit is 2Gi now and its request 1Gi (*The local cluster*), which costs
  today's zones nothing they use.
- **Enough of them that a gate into a closed zone finds a server to open it on at once**: the
  FleetAutoscaler counts zones (`type: Counter`, key `zones`), nineteen zones' room at least (`minCapacity`:
  the world's eighteen since the Reef, 2026-12-13, any of them opened the moment someone walks through a gate
  into it, and a spare for a zone moved off a server that drains), one free beyond whatever is open
  (`bufferSize`: the next copy of a filling zone, which the central server opens on it as that zone's copies
  pass nine tenths of their seats, and the autoscaler then adds a pod for the one after), twenty-four at most. A gate into a zone that
  isn't open refuses at its pad when no server has room to open it (CROSSING `NO_ROOM`), and a new pod
  takes the better part of a minute (an image pulled, the JVM, a TLS key, the first word with the central
  server), so the room is kept ready rather than made on demand. It costs nineteen pods' request whenever the
  world is up, empty or full; a lower `minCapacity` costs less, and makes the first walk into a closed zone
  wait. **The floor is the world's zones and a spare** (`WorldRegistry.MmoZones`, its insides not counted):
  a zone added to the world raises `minCapacity` by one, here and in the kind overlay (*The local cluster*).
- **`maxCapacity` is what the world holds on Kubernetes**: twenty-four zones, the eighteen and six copies at
  most (twenty, the fourteen and six, until the Arcanum, twenty-one until the Carnival, twenty-two until the Ironpeaks,
  twenty-three until the Reef: each zone added raises it by one with the floor, so the
  world keeps room for six copies), 600 seats each (design/mmo.md, *How many it holds*, *The world with copies*). The hub refuses at
  the door only when every copy of it is full and the fleet has no room for another. To hold more, raise
  it (and the cluster's nodes for its pods), and the central server's own cap with it if need be (its
  `GRIDGAME_WORLD_SEATS`, 10,000 by default: below, *The central server's cap*). A copy's seats are the
  central server's to say (`GRIDGAME_ZONE_SEATS` on `base/central.yaml`'s container: "700", or
  "citadel=900"), none of the zone servers'.
- **Deleted, it drains**: a fleet rolled onto a new image, a node drained, `kubectl delete gameserver`.
  It has its zones moved to other servers with everyone in them (design/mmo.md, *A zone server
  drained*), two minutes at most (`GRIDGAME_DRAIN_SECONDS=120`, `terminationGracePeriodSeconds` 150): each
  zone opened again on a server with room (the spare, or one the autoscaler adds as the spare is taken),
  everyone sent there carrying what they carry and standing where they stood, and it stops once it hosts
  nothing. A zone no server had room for by then goes with it: its players go back in at the hub, what
  they carried lost, as from a zone server that crashed.
- **Rolling a new build onto them.** A fleet changed (`kubectl apply` with a new image) replaces its
  Ready GameServers, and leaves its Allocated ones be until they are Ready again: a zone server hosting
  a zone (a lingering one too) is Allocated, and the hub's never empties while anyone plays. So delete
  the old ones, one at a time: each drains, and its zones move onto the new build's pods with everyone
  in them.
  ```bash
  kubectl -n gridgame get gameservers -l agones.dev/fleet=zone-servers -o wide   # the old ones: an old GameServerSet's
  kubectl -n gridgame delete gameserver <name>                                   # one at a time; each drains first
  ```
  `kind-up.sh` deletes them all at once, as it does the match servers', which a laptop's two take.

## How many matches a match server plays

**Since 2026-11-15 a match costs a third less with eight humans and three fifths less with sixteen**:
its datagrams go one a player a tick (design/networking.md, *One datagram a tick*). Measured that
evening with `loadtest.sh`, the build before and the build after run back to back, twice each, the
match server pinned to four cores of its own (`--pin=4-7 --others=0-3`); the median of each hold's
10s status windows, the first (warm-up) hold left out:

| Match server, 4 cores to itself | Before | After |
|---|---|---|
| 8 / 16 / 24 matches of 8 humans | 0.30-0.32 / 0.44-0.46 / 0.57-0.72 cores | 0.20-0.22 / 0.27-0.31 / 0.39 |
| 4 / 8 / 12 matches of 16 humans | 0.43-0.53 / 0.80-0.81 / 0.81-1.12 | 0.16-0.18 / 0.29-0.31 / 0.42-0.43 |

- A match of eight humans cost 0.027-0.038 of a core and costs 0.016-0.026; a match of sixteen cost
  0.080-0.120 and costs 0.035-0.042, about 1.7 of eight where it was three or four. `slotsFor`, which
  had sixteen humans at three slots and thirty-two at ten, was refitted from the next run (*Matches of
  every size*, below).
- Ticks were steadier and round trips shorter: at eight matches of sixteen the worst tick was 33ms
  against 220, the round trips' p99 11-17ms against 180-188.
- The driver's own CPU halved (its clients take a datagram a tick, not a packet), so this machine can
  now drive about twice the matches. Before, its clients were what ran out first at twelve matches
  of sixteen (186-236% of the four cores it shared), so that row's "before" is low.
- The absolute numbers are above the table below because the machine was busier: the local kind
  cluster ran beside it (14% of a core at the median, spikes to two cores, on any CPU), which is why
  the builds were run back to back rather than against the 2026-11-08 numbers. One of the two
  "after" runs at 24 matches of eight went to 0.82 cores for its hold's last 40s as the driver
  climbed to three cores (its first minute had been 0.38-0.40); the other held 0.39 throughout.

**Matches of every size, and `slotsFor` refitted** (2026-11-15, after the change above). The same
setup on a quiet machine (the kind cluster paused), the build after, twice each: matches of 8, 16 and
32 humans and of 8 humans with 8 bots, added stage by stage, each stage's cores fitted to a line in
its matches (what each added match costs, over what the server costs idle, about 0.04-0.08):

| Match | Each added match | In matches of 8 | Stages (cores, both runs) |
|---|---|---|---|
| 8 humans | 0.0153 cores | 1 | 8 / 16 / 24: 0.17-0.18 / 0.30-0.32 / 0.40-0.44 |
| 16 humans | 0.0263 | 1.7 | 4 / 8 / 12: 0.16-0.18 / 0.27-0.32 / 0.37-0.39 |
| 32 humans | 0.0663 | 4.3 | 2 / 4 / 6: 0.16-0.18 / 0.29-0.31 / 0.43-0.44 |
| 8 humans, 8 bots | 0.0194 | 1.3 | 8 / 16: 0.22-0.25 / 0.38-0.40 |

- A match costs about 0.0113 of a core for being played at all, 0.000113 for each player in it and
  0.0000502 for each human times each player (`f + a × players + q × humans × players`, within
  0.0004 of all four). `slotsFor` is that in matches of eight, rounded up: `(224 + players × (humans +
  2)) / 304`. Eight humans 1 slot, twelve or sixteen 2, twenty-four 3, thirty-two 5; eight with any
  bots 2; a practice of one with fifteen bots 1. Thirty-two humans in one match (a lobby's most) were
  measured for the first time: they played cleanly, the worst tick 43-130ms at six such matches.
- A full pod costs about the same whatever its matches are now: sixteen slots of eight-human matches
  0.30 of a core, of sixteen-human matches (eight of them) 0.27, of thirty-two (three) 0.26, of eight
  with eight bots (eight) 0.21, all within half a core's request at 60% or less. Under the old
  formula a pod of sixteen-human matches held five, about 0.19 of a core, and one of thirty-two a
  single match (0.12): requested and left idle.
- A match of eight humans costs about what it did on 2026-11-08 (0.011-0.015) though it sends a
  tenth the datagrams: the game has grown since (the rotation has the bigger maps added on 2026-11-14
  among much else; what costs what wasn't measured apart). Run back to back above, the build before
  the change cost about half again.

**Sixteen slots on a pod requesting half a core and 512Mi, with no CPU limit.** Measured 2026-11-08
with `loadtest.sh`: the central server, one match server and a driver of real clients
(`e2e:load_driver`) as containers on one Docker network (Linux, cgroups as a pod has them, the
kernel's own networking, one clock), on this machine (an M4, 8 cores, Docker's VM given all of
them). The driver adds matches stage by stage, every player walking nonstop and firing every
0.6-1s (busier than any real match), and holds each stage a minute once its matches' openings are
over. What the match server's status lines said in that minute: how late its ticks ran against when
each was due (`TickStats`), its CPU and GC; and Docker's count of its memory.

| Match server | Matches of 8 | CPU used | Ticks late: p99 / worst | Memory |
|---|---|---|---|---|
| 4 cores to itself | 16 / 24 / 40 | 0.51 / 0.61 / 0.77 cores | ≤2ms / 7-10ms | 310-343MiB |
| a full node's share of 1 core | 8 / 16 | 0.20 / 0.25 | ≤5ms / 10-14ms | 180-190MiB |
| a full node's share of 1 core | 24 / 32 / 40 | 0.43 / 0.58 / 0.62 | ≤5-50ms / 13-57ms | 210-250MiB |
| a full node's share of ½ core | 8 / 16 / 20 | 0.11 / 0.25-0.29 / 0.31 | ≤5-50ms / 14-87ms | 170-180MiB |
| a hard limit of ½ core | 8 / 16 / 24 | 0.34 / 0.43 / 0.50 | >100ms / 180-490ms | 150-180MiB |

"A full node's share" is the match server pinned to CPUs it shares with busy loops of the same
weight (`--pin`, `--hog`): a node whose every core is taken, where a pod gets what it requests and no
more. And the machine's own floor: Docker's VM delivers timers late (a 30ms timer in an idle
container: 43% within 2ms, the worst 11ms), so a tick a few milliseconds late here is the VM, not the
server; a cloud node's timers are tighter.

What it says:
- **A busy match of eight costs 0.011-0.018 of a core and 1.5-2.5MiB**: 0.011 added by each match from
  16 to 40 with cores to spare, about 0.015 under contention. Memory never runs out first (the JVM's
  own 150-250MiB, a live heap under 100MB at 40 matches).
- **A hard CPU limit is ruinous.** A limit is a quota every 100ms: a pod that spends it (a GC, the
  JIT, matches starting) is stopped for the rest of the 100ms, every match on it at once. Half a
  core's limit stalled ticks 180-490ms with only eight matches (0.34 of a core used), and at forty
  the server fell behind until every player was dropped. A request without a limit gets the same CPU
  on a full node, by its share, without the stops.
- **What a pod can count on is its request.** Up to about 30% of it used by busy matches, the ticks
  run as on an idle machine; at 40-60%, a worst tick of 20-90ms now and then (p99 still within 10ms
  mostly); past that it degrades. Sixteen busy slots use 0.25-0.3 of a core, about 55% of half a
  core: the worst case (every match the busiest, on a node with nothing to spare) is the occasional
  hitch, and a node of such pods, each using about half what it requests, has spare cores to burst
  into. With room to spare one pod ran forty busy matches cleanly (0.77 of a core).
- **Matches starting together are the hardest moment**: eight starting at once (their maps loaded, a
  TLS handshake a player, everything of the match sent to each joining client) stalled every match on
  a one-core share for 80-160ms. Packing sends a burst of new lobbies to one pod; sixteen slots bound
  it.
- **Bigger matches cost more, bots less**: a match of sixteen humans cost about three of eight (the
  same players in matches twice the size cost 10% more each), and one human with seven bots about
  0.7 of one. `slotsFor` counted `players × (8 + humans) / 128` rounded up then: eight humans 1,
  sixteen 3, thirty-two 10. Refitted 2026-11-15 (above).

Why sixteen and no more: a pod's matches all go together when it does (a crash; an eviction past its
drain), and sixteen keeps that to about 128 players and the autoscaler's steps small, while a slot
costs 31m of CPU and 32Mi requested, against 230m and 384Mi for a match when each had a pod of its
own (its 200m and the Agones sidecar's 30m). To change it: the counter's capacity in
`base/match-servers.yaml` (the match servers read it, and the central server goes by what they
register), the pod's CPU request in proportion (0.03 of a core a slot at least), and the autoscaler's
`minCapacity`.

To measure again: `ops/kubernetes/loadtest.sh <out-dir> [--cpus=n | --pin=6-7 --others=0-5 --hog=2]
[--memory=1g] [--java="..."] [--matches=n] -- --stages=8,16,24 [--players=8] [--bots=0]
[--settle=40] [--hold=60]`. A stage named twice is held twice (the first stage's first hold is the
JVM warming up). It builds the image as `gridgame:load` and prints a row a stage
(`loadtest_report.py`): matches, players, their round trips (which take in the driver's own pauses:
a loose upper bound), the match server's CPU, ticks, GC, heap and threads, its container's CPU and
memory, and the driver's CPU, which must not be the one running out. The driver needs about 9MB a
client (3GB at 320), which holds a run on this machine to about forty busy matches of eight.

## The world bench on Linux

`worldbench.sh <out-dir> [--cpus=n | --pin=a-b] [--memory=4g] [--java="..."] [--jar=<jar>] [--fanout] -- <flags>`
runs the world bench (`world_bench`, src/test/CLAUDE.md; design/mmo.md, *How many it holds*) in a
Linux container in Docker's VM, as `loadtest.sh` runs the servers: the servers run on Linux, and a
Mac's loopback (and the one socket a Mac hands every arriving datagram to) is not what they will
meet. It builds `world_bench_deploy.jar` (or runs the one `--jar` names: another build's, for two
builds back to back), mounts it and `worlds/` into Temurin's Java 21 image, the servers' own image's
base, so nothing is built into an image and nothing is left behind but `<out-dir>`: `bench.log`
(everything the bench printed, run after run) and `stages.csv` (a row a stage: the script gives the
bench `--csv`). `--pin` keeps it to those of the VM's CPUs (`--cpuset-cpus`: the baseline was run on
4-7, as plan 1's runs were), `--cpus` holds it to a hard limit instead. Its `--where` and
`--label` go in each row. A zone of the MMO's world is `-- --map=realm/<zone>.json` (its `crowd` and
`brawl` round its own region: design/mmo.md, *How many it holds*, *A zone's seats*); `-- --hand-out=none
--send=none --inbound=direct` is the world's server alone, nothing handed out or sent, its tick and its
other clocks all there is to fill (*The world's server alone*, there). `--fanout` runs the fanout bench instead (`fanout_bench_deploy.jar`, its
arguments after `--`: `1000 18 320 --sockets=1,2,4`), which says what several UDP sockets on one port
send in Linux (design/networking.md, *Several sockets, a thread each*). In the container the servers'
sockets are on Linux's own transport (epoll), as in a pod; `--transport=nio` to either bench says
otherwise.

- **Pause the kind cluster for a measurement** (`docker pause gridgame-control-plane`, `docker
  unpause` after: it shares the VM's CPUs, 14% of a core at rest and spikes of two).
- **Docker's VM delivers timers late with nothing to do** (*How many matches a match server plays*,
  below: 11ms at worst), and a Mac coalesces them by up to 10ms: the bench keeps an idle 30ms timer
  of its own beside the world's tick all through, and holds the tick's 99th percentile to no more
  than 5ms past the latest that timer ran in the same window. In a container of four CPUs the tick
  ran a few milliseconds behind that timer's own 99th percentile even with a few hundred players,
  for minutes at a time (2026-11-21), and held to that, every stage was "late".
- **Loopback on Linux charges the receiving end's kernel work to the sender**: the server's UDP
  threads do both halves of each datagram's trip here, where a network card would take the second.
  Their numbers in the container are the cautious ones.
- **A socket's receive buffer is the node's to raise**: Linux grants no more than
  `net.core.rmem_max` (212,992 bytes in Docker's VM, as on most machines: Java reports 208KB, the
  kernel keeps twice that) whatever the server asks (4MB), and the sysctl isn't one a container or
  a pod can set (it isn't kept per network namespace: `/proc/sys/net/core/rmem_max` isn't even
  there inside one). Raised on the VM for a measurement (`docker run --rm --privileged --net=host
  eclipse-temurin:21-jre-jammy sh -c 'echo 8388608 > /proc/sys/net/core/rmem_max'`; 212992 puts it
  back, as does Docker restarting), the 4MB asked is granted.

## The MMO's world, from real clients

`loadtest.sh <out-dir> --mmo [--zone-server] [--pin=4-7 --others=0-3] -- --stages=100,200,300 [--spread=150]`
loads the MMO's world with real clients (`e2e:load_driver --mmo`). With `--mmo` alone there is no match
server: the central server plays the world on the zone server it starts inside itself (it has no
control port: design/mmo.md, *Going in, and leaving*), held to `--pin`, `--cpus` and `--memory`, and
logs a status line every 10s (`--status-seconds=10`: its matches, zones, players, ticks, CPU, GC and
heap, in a match server's words; the zone server inside says nothing of its own). With
`--zone-server` the world is played on a zone server of its own (`match_server --matches=0
--zones=1`), held to those and logging its status as a match server does, and the central server, with
a control port as in a cluster, runs on `--others` (its CPU, Docker's count, a column of the report).
Each client signs up, presses the MMO button, is sent to the world's zone server with a ticket,
arrives at the hub and walks out to a place of its own within `--spread` cells of the hub's middle,
then walks about and fires at someone in sight every 0.6-1s. Each stage is held a minute after 20s
to settle, and the report says, as for matches, the round trips (the zone server's heartbeat), the
server's CPU and ticks, its container's CPU and memory, and the driver's CPU (which must not be what
runs out: it needs about 9MB a client, 300 at most here). The world is loaded from `worlds/` under
the zone server's working directory, which the image keeps in `/app`: with `--mmo` alone the script
links it into `/data`, the central server's (a match server's pod runs in `/app`, so on kind the world
opens there as deployed). Not capacity, which the world bench measures, but the cost and the round
trips of real connections.

**The towns are empty in a load test** (since 2026-11-25): the script gives the servers that play the
world `GRIDGAME_TOWNSFOLK=off`, as the driver's players fight in its regions and a town's people would hunt
them down (design/mmo.md, *Townsfolk*); `--townsfolk` leaves them in. Every number below is from before
there were any. **So are the zones' own bots** (since 2026-11-28: `GRIDGAME_WORLD_BOTS=off`, design/mmo.md,
*Bots*), so a stage is the driver's players and nobody else; `--world-bots` leaves them in (sixty a zone with
nobody else in it and one fewer for every player, three at the least: a few hundred real clients leave a
zone its three).

Measured 2026-11-21 (`--mmo --pin=4-7 --others=0-3 --memory=2g -- --stages=100,200,300 --hold=40`,
the kind cluster paused): every client in the world within 13s of its stage starting, none out of it
during the holds.

| Players | In sight of each | Round trips p50 / p99 / max | Central server: cores, ticks p99 / worst | Driver |
|---|---|---|---|---|
| 100 | 12 | 0 / 4 / 59ms | 0.21, ≤6ms / 8ms | 0.5 cores |
| 200 | 27 | 0 / 4 / 108ms | 0.23, ≤11ms / 11ms | 0.9 |
| 300 | 42 | 0 / 9 / 121ms | 0.27, ≤11ms / 23ms | 1.3 |

**Played on a zone server since 2026-11-22** (plans/mmo-scale-3-regions.md, phase 1), measured that day
back to back with the build before (693c375, the world on the central server itself) from frozen jars,
alternated twice, the same flags (`--pin=4-7 --others=0-3 --memory=2g -- --stages=100,200,300
--hold=40`, the kind cluster paused). Every client in the world within 11-13s of its stage, none out of
it during the holds; 11-13 / 25-27 / 38-43 in sight of each. The server's cores, the round trips' p99 /
max, the ticks' p99 late, the container's memory, at 100 / 200 / 300 (both runs):

| The world played | Cores | Round trips p99 / max | Ticks p99 | Memory |
|---|---|---|---|---|
| on the central server (before) | 0.23-0.24 / 0.26-0.27 / 0.26-0.27 | 3 / 4 / 5ms; 7-9 / 36-42 / 53-56ms | ≤9-11ms | 284-317MiB |
| on the zone server inside it (`--mmo`) | 0.24 / 0.28 / 0.28-0.29 | 2-3 / 3 / 4ms; 5-27 / 7-42 / 63-66ms | ≤11 / ≤6-7 / ≤4ms | 305-405MiB |
| on a zone server of its own (`--zone-server`) | 0.22-0.23 / 0.25-0.26 / 0.26, and the central 0.03-0.05 | 3 / 3-4 / 4-5ms; 12-21 / 42-46 / 46-69ms | ≤11 / ≤11 / ≤6-8ms | 243-276MiB, and the central's |

- **It costs what it did.** Inside the central server, 0.01-0.02 of a core more at 200 and 300 in both
  rounds (within this machine's drift, in the same direction twice): a second server's sockets and
  threads in the process (42 threads against 24) and a second session a player; 20-90MiB more memory
  for the same. On a zone server of its own, the world costs that server what it cost the central one,
  and the central server, left with the sessions and heartbeats, 0.03-0.05.
- Round trips are the zone server's heartbeat now (the client's to the server its world is on): the
  same, p99 4-5ms at 300. Ticks the same or better, within Docker's timer floor; one 96ms worst tick on
  a zone server of its own at 200 (one window), none past 11ms in any other.

## Crossing, from real clients

`loadtest.sh <out-dir> --zone-servers=3 --cross [--pin=5-7 --others=0-4] [--jars=<dir>] -- --stages=100,200`
has the driver's players walk gate to gate through three zones of the MMO's world, each zone on a zone
server of its own (design/mmo.md, *Crossing*). `--zone-servers=n` starts n (`match_server --matches=0
--zones=1`, `gg-load-match` and `gg-load-zone-2`...), each on a CPU of `--pin`'s own when it has as
many, every one's status in `zone-<i>.log`; the central server logs its status every 10s, which with
zones played elsewhere ends with how many crossings it sent on since the last. `--cross` runs
`load_driver --mmo --cross`: each player goes in at the hub (the Citadel), walks the shortest way (a
distance field over the zone's open ground from each gate's pad) to its north gate, into the Wildwood,
straight back out of it, across the Citadel to its east gate, into the Colony and back, and round
again, firing at someone in sight but not within fifteen cells of a gate nor for a second after
arriving. The first crossing into each opens its zone on the server with the most room, so the three
zones land on the three servers. `--jars=<dir>` runs `server.jar`, `match_server.jar` and
`load_driver.jar` from a folder (a frozen build, for an A/B) in Temurin's JRE with `worlds/` mounted,
instead of building the image. The report (`loadtest_report.py`) gives each stage's crossings a
second, the time in neither zone (each client's CROSSING to its join echo: p50, p99, the worst), the
central server's cores over the hold (from its status lines) and what that is over its crossings (an
upper bound on a crossing's cost: its sessions and heartbeats are in it; a run without `--cross`, the
same players in the world, says how much), each zone server's CPU and the driver's (Docker's count),
the refusals by why, and whether what each crossing carried came out as it went in: the client's
health (the same, or more by what regeneration gives), items and kills and deaths at the cut against
half a second after the next zone placed it (each that differs printed in the driver's log, `OFF:`),
and the kills and deaths everyone is shown of everyone in sight against their own. After the last
stage everyone's hands come off, and once who everyone is has been said again the last is compared
with nothing changing it (`QUIET:` in the driver's log).

Measured 2026-11-22 (`--zone-servers=3 --cross --pin=5-7 --others=0-4 -- --stages=100,200 --settle=20
--hold=60`, frozen jars, the kind cluster paused): two runs alternated with the same world and nobody
crossing (`--zone-servers=3`, no `--cross`), then one more of 200 at the same flags, and one for the
checks alone (the machine busy beside it, its timings not used). Nobody out of the world at any moment.

| Players | Crossings a second | In neither zone p50 / p99 / worst | Refused in a fight, a minute | Central: cores (without crossing) | Zone servers |
|---|---|---|---|---|---|
| 100 | 6.4 / 6.5 | 11 / 27-30 / 31-32ms | 276 / 282 | 0.044-0.048 (0.044) | the hub's 16%, the others 4-5% |
| 200 | 7.6 / 7.6 / 7.4 | 7-9 / 16-20 / 18-52ms | 357-410 | 0.030-0.036 (0.030-0.032) | the hub's 19-20%, the others 3-4% |

- **The time in neither zone is the servers' and a handshake's**: Docker's network takes no time, so
  on a real one add three round trips (TCP's handshake, TLS 1.3's, the ticket's login).
- **The central server costs the same with crossing as without**, to within 0.006 of a core: a
  crossing costs it at most a millisecond, and likely far less.
- **What each carried came out as it went in**: of 2,579 crossings compared, health was the same or
  more by regeneration's share in all but two and the items the same in all but one, the tallies the
  same in every one. The one of those printed was Medusa at 22 of 65 at the cut arriving with 25: the
  next zone heals nothing in its first 0.8s (regeneration's share isn't carried), so 25 was what the
  zone left had carried; her client's own view of her health had been three behind the server's
  before she crossed, and her join echo there set it right (a lag of the client's own, not of
  crossing's). With hands off for 7s, every player was shown every other's kills and deaths as their
  own (8,003 of 8,003; 7,793 of 7,794 after 4.5s, one kill made from afar not yet said again).

## Zones on servers of their own

`loadtest.sh <out-dir> --zone-servers=3 --pin=2-7 --others=0-1 --udp-threads=4
--java="-XX:ActiveProcessorCount=4" [--hog=1 --hog-pin=1] -- --stages=300 --in=citadel,wildwood,colony`
plays three of the world's zones on three zone servers, each on CPUs of its own (`--pin`'s shared out,
two each here), four UDP threads and four processors as a zone server's pod has them, the central server
and the driver on `--others`. The driver's `--in` puts the stage's players in the zones named, in turn
(`load_driver --mmo --in`): each goes in at the hub, walks through the gates to its zone and fights within
`--spread` cells (40 by default) of its region's middle. The report gives each zone a row: its players,
how many each has in sight, their round trips, and the zone server it is on: its CPU and ticks from its
status line (the process's, and the zone's own: its tick's mean, p99 late, worst), and its container's
CPU (Docker's count); an idle zone server's too. With `--in=citadel` alone the other two have nothing to
host (the hub's zone, walked out of, lingers empty on one of them).

What it is for: **zones on servers of their own must cost each other nothing**, which is what lets what
the world holds be the sum of what its zones hold. Measured 2026-11-22 (plans/mmo-scale-3-regions.md,
phase 4), frozen jars, the kind cluster paused: 100 players in each of the Citadel, the Wildwood and the
Colony at once ("busy", 300 players, the most the driver plays), against 100 in one of them with the other
two idle ("alone"), alternated twice. In sight of each 38-44, round trips p50 0ms, p99 4-5ms; nobody out of
their zone in any run.

| | Zone server's cores | Its tick | Ticks p99 late / worst |
|---|---|---|---|
| busy (each of the three, both runs) | 0.090-0.098 | 0.20-0.30ms | ≤3-7ms / 6-11ms |
| alone (each of the three, both runs) | 0.196-0.202 | 0.56-0.60ms | ≤4-6ms / 6-69ms |
| busy, the machine held steady | 0.062-0.070 | 0.20ms | ≤4-9ms / 9-11ms |
| alone, the machine held steady | 0.056-0.062 | 0.12-0.14ms | ≤3-4ms / 4-10ms |

**Read alone, that says a zone costs half as much with its neighbours busy, which is this Mac, not the
zones.** A zone's own tick, the same work, took half the time with the other two busy. Docker's VM runs
every vCPU faster while one of them is kept busy: with a busy loop on CPU 1 (beside the driver, none of
the zone servers' CPUs: `--hog=1 --hog-pin=1`) the Citadel alone cost its server 0.058 of a core, its tick
0.10ms, round trips p99 1ms; with two busy loops on the Mac itself, outside the VM, 0.192 and 0.52ms, as
with none (0.194, 0.58ms). With 300 players the driver keeps a vCPU busy; with 100 it doesn't. So the
comparison that means something holds the machine steady, the busy loop on CPU 1 in every run (the last
two rows, again alternated twice):

- **With two busy neighbours a zone cost its server a tenth more**, 0.062-0.070 of a core against
  0.056-0.062, its tick 0.07ms more (0.20ms against 0.12-0.14ms, of its 30), and its ticks' 99th
  percentile a few milliseconds later (≤4-9ms against ≤3-4ms, the VM's own floor: an idle zone server's
  is ≤11ms). That is what three zones' traffic costs the one kernel and network bridge they share in
  Docker's VM, beside a driver of 300 clients (56-58% of a core against 11-17%); not measured apart.
- **Nothing filled**: every zone server under a tenth of a core of its two, nobody out of a zone, round
  trips p99 1-2ms alone (14-18ms busy: the driver's own, on CPUs it shares with the busy loop).
- **What they share otherwise is the central server**, 1-3% of a core at 300 players in three zones.
  On a cluster each zone server is a pod of its own, on nodes the scheduler picks: the sum of the zones
  is the world (design/mmo.md, *How many it holds*).

**At a zone's seats, with the world bench** (`worldbench.sh --name=`, three at once): a zone each (the
Citadel, the Wildwood, the Colony, `--map=realm/<zone>.json --spread=world`: its region's spawn points),
each on two CPUs of its own (2-3, 4-5, 6-7) with the busy loop on CPU 1, four UDP threads and four
processors, the players' packets by UDP, stages of 450 and 600 (a zone's seats: 170-390 in sight of each);
each alone, then the three at once, twice. **Every stage held beside the other two as it did alone** (one
alone stage, the Wildwood's at 600, fell to the rule's 0.1% of the players' datagrams lost on the way in,
at 0.16%; every stage together held): ticks' p99 ≤2-3ms late either way, nothing dropped. Each server
used a fifth to a quarter more CPU beside the others, 0.244-0.282 of a core at 600 against 0.201-0.228
alone (0.161-0.183 at 450 against 0.127-0.151), its tick 0.82-1.24ms against 0.79-1.00ms: one laptop's
caches, memory and VM network, which zone servers on nodes of their own don't share, and nothing that
filled.

## Copies of the hub, from real clients

`loadtest.sh <out-dir> --zone-servers=3 --pin=2-7 --others=0-1 --hog=1 --hog-pin=1 --udp-threads=4
--java="-XX:ActiveProcessorCount=4" --zone-seats=citadel=150 -- --stages=150,300 --in=citadel` fills copies
of the hub with real clients (design/mmo.md, *Copies of a zone*): the central server told the hub seats 150
(`--zone-seats`, its `GRIDGAME_ZONE_SEATS`), 150 players fill copy one, copy two is opened on the next
server as copy one passes 135, and the next 150 go to it; a third is opened ahead as copy two passes 135,
and idles. The report gives each copy a row ("citadel#2"), its own players and its server.

Measured 2026-11-22 (plans/mmo-scale-3-regions.md, phase 5), frozen jars, kind paused, the machine held
steady (a busy loop on CPU 1), twice. In sight of each 54-56, round trips p50 0ms; nobody out of the world.

| Players | Copy one (its server's cores, its tick, ticks p99 late) | Copy two | The copy kept ahead |
|---|---|---|---|
| 150: copy one alone | 0.076-0.078, 0.20ms, ≤3ms | open, nobody in it: 0.004-0.006 | |
| 300: two copies of 150 | 0.080-0.082, 0.20ms, ≤4-6ms | 0.082-0.090, 0.20ms, ≤9ms | open, nobody in it: 0.006-0.008 |

- **Each copy ticks as one did alone**: copy one's tick 0.20ms with copy two full beside it as without, its
  server's CPU within a twentieth. The copies are on servers of their own, as zones are (*Zones on servers
  of their own*). The copy kept ahead costs its server next to nothing until someone goes in.
- **The central server, with 150 and 300 players in the world, used 1-2% of a core** (Docker's count over
  the hold: 0.71% and 1.68% at 150, 1.15-1.27% at 300; within the noise of each other) and 7-10MiB more
  memory for each 150 players (182-188MiB at 150, 189-198MiB at 300), while its heap's live set after a
  full collection barely moved (33.7-34.5MB at 150, 34.7MB at 300). What a player in the world costs it is
  their session and their heartbeat (a TCP frame each way a second); signing up, it was 0.65-0.87 of a core
  while 3 players a second did (a password's bcrypt, cost 12: about 0.2-0.25 of a core-second each, as a
  login by password is; one by a refresh token isn't). *The central server's cap*, below.

## The central server's cap

The world's lobby seats what the central server is set to take into the world at once
(`GRIDGAME_WORLD_SEATS` on its Deployment; 10,000 by default, `ZoneDirector.WorldSeats`): every player in
the world keeps a session on it and sends it a heartbeat a second, every login, going in and crossing goes
through it, and it is one process. The zones don't cap the world any more (each copy seats its own, and
the fleet opens as many as `maxCapacity` allows: *The zone servers*). What 10,000 would cost it, from what
300 cost (*Copies of the hub, from real clients*), the most this machine drives, by a straight line:

- **CPU**: at most a tenth of a core a thousand players (the measured slope was a third of that, inside
  the noise), so up to about 0.3-1 core at 10,000, above the 250m `base/central.yaml` requests. With no
  CPU limit it takes what the node has spare; on a node whose cores are all taken it gets its request.
- **Memory**: 50-70KB a player of the process's (Docker's count), little of it the heap's live set, so
  0.5-0.7GB at 10,000 on top of ~180MB: within its 1Gi limit, not by much. Its 512MB heap isn't what fills.
- **Logins**: a password login costs 0.2-0.25 of a core-second (bcrypt): 10,000 players coming back by
  password at once (the central server restarted, every client sent back to log in) would take its cores
  a thousand or two core-seconds; by "Remember me"'s refresh token, a hash.

None of that was run at 10,000: 300 is the most real clients this machine's driver takes (9MB each). To
seat more, raise `GRIDGAME_WORLD_SEATS` with the central server's request and limits (and its heap, if a
heap is what fills then), and the zone fleet's `maxCapacity`.

## The local cluster

kind runs the cluster's one node as a Docker container, and maps its ports to this machine's
localhost (`kind-cluster.yaml`, `listenAddress: 127.0.0.1`: not the network's): 25570 for the
central server (the pod's 25565 as a `hostPort` of the node, as there is no load balancer), and
26000-26009 for the GameServers, the match servers' and the zone servers' (Agones' port range is set to
them: its default, 7000-8000, takes 7000, which macOS's AirPlay receiver listens on, and kind can only
map ports it is told of, so ten GameServers at once at most). The node image is pinned
(`kindest/node:v1.34.0`) and so is Agones (1.62.0, in `kind-up.sh`), which supports that version of
Kubernetes and has its `matches` and `zones` counters (Counters and Lists, on by default). The image is
loaded into the node (`kind load docker-image`), never pushed anywhere.

**The MMO's world on kind** (the overlay, since 2026-11-22): four zone servers of five zones each since
the Arcanum made the world fifteen (2026-12-12; three of five from the Hollow, 2026-11-27, which held the
world up to fourteen and a spare; two of five before, the nine and a spare): the `zones` counter's capacity 5,
the autoscaler held between the world's zones and a spare (nineteen since the Reef) and twenty, never a fifth pod; and a walk
through a gate crosses from one pod to another (the director opens each zone on the one with the most room, so
they take turns); a quarter of a core and 512Mi requested each, a laptop's share. The match servers keep the
other six ports (their autoscaler held to six pods, `maxCapacity` 96: seven, 112, until the fourth zone server
took a port; eight, 128, before the Hollow), so the ten ports still hold every GameServer; kind maps only the
ports it was made with, so an eleventh would mean making the cluster again. Twenty zones' room holds the world
at eighteen and its spare, and one zone more (a copy, or a building's inside opened beside its town); a twentieth
zone would need a fifth pod, and so another port taken from the match servers. **Eighteen zones are the whole grid of
six by three** (the Reef, 2026-12-13, its last cell): the floor of nineteen fits the four pods, with one zone's room
over for a copy, where a busy world with insides and halls open would want a fifth. `kind-up.sh` waits for the four. (Not run when it was written, nor when the
Tangle raised the floor to twelve, the Aerie to thirteen, the Shogunate to fourteen, the Metropolis to fifteen
or the Arcanum to sixteen, nor the Carnival to seventeen, nor the Ironpeaks to eighteen, nor the Reef to nineteen: no Docker on
that machine then, and on 2026-12-12 and 13 the kind cluster on this one was
another session's, not to be touched; the numbers are the groundwork's recipe, plans/mmo-zones-1-groundwork.md.)

Every client comes into kind through Docker's NAT, from one address, which the central server's
limit of five connections a minute from an address would hold every player to together: the overlay
raises it (`GRIDGAME_CONNECTIONS_PER_MINUTE`, a server's environment, never below five). The smoke
tool plays three players a match.

`kind-up.sh` asks Docker first (`docker info`, twenty seconds at most) and stops with a line saying so
when it doesn't answer: without that, kind takes the cluster for missing and fails making it again.
Docker Desktop can be open and its engine gone (2026-11-23: its backend hung in the morning, its VM
stopped on a quit that never finished, and two `com.docker.backend` processes were left refusing every
connection; `docker desktop status` said "Is Docker Desktop running?"). Quit it and start it again; if
its backend outlives the quit, `pkill -9 -f /Applications/Docker.app/Contents/MacOS/com.docker.backend`,
then `open -a Docker`. The node's container comes back with the engine, and `kind-up.sh` again rolls
everything in it. The script says "Log in" only once a match server and the four zone servers of the new
build are up (the GameServers that aren't being deleted: the fleet's status still counts the old ones
for a moment after they are, which had it say so with every one of them `Terminating`), and fails after
five minutes without them.

After this machine restarts, Docker brings the node back but not its pods, which stay as they were
(`Unknown`): `kind-up.sh` again, or restart the central server and delete the GameServers. If
`docker build` hangs at "load metadata" for the base image, Docker's credential helper is waiting
on the macOS keychain (locked after a restart): unlock it, or build with a Docker config that has
none (`DOCKER_CONFIG=<a folder with {} in config.json>
DOCKER_HOST=unix://$HOME/.docker/run/docker.sock`).

What it was checked with (2026-11-08): `cluster_smoke` playing one match, then four at once
(each through sign-up, the lobby, the match server, a walk the others saw, a leaver gone from their
screens, a shot, and the scoreboard), and the central server's identity the same after it was
rolled; with matches many to a pod, ten at once all played on one pod, the autoscaler adding a
second and taking it away again after, and a pod deleted mid-match draining. And (2026-11-22) the
MMO's world across the two zone servers, after `kind-up.sh` rolled everything onto that day's build in
place: four players in through 127.0.0.1:25570 walking gate to gate (`load_driver --mmo --cross`), the
Citadel and the Colony on one pod and the Wildwood on the other, 25 crossings in 40s (in neither zone p50
29ms, p99 116ms through kind's port mapping), nothing lost or made, nobody out of the world, each pod's
`zones` counter counting its zones; then six players in the Citadel and the Wildwood and the Wildwood's
pod deleted under them: its zone opened again on the other pod and its three players moved there in
0.65s, standing where they stood, nobody out of their zone, and Agones started a pod in its place. And
(2026-11-22, copies of a zone) after `kind-up.sh` rolled that day's build on in place: four players
crossing gate to gate (28 crossings in 40s, in neither zone p50 28ms, nothing lost, nobody out of the
world); then the central server's `GRIDGAME_ZONE_SEATS=citadel=2` set for the check (`kubectl -n gridgame
set env deployment/central`) and five players sent into the hub: `citadel` on one pod with two, `citadel#2`
opened ahead on the other and filled with two, `citadel#3` opened ahead and the fifth in it; the setting
then taken off again (`... set env deployment/central GRIDGAME_ZONE_SEATS-`). Not yet with the app's own
client (its windows), nor on a real cloud cluster.

## Not done yet

- **A match doesn't survive either end restarting**: rolling the central server ends every match
  being played (their match servers let their players go), and the lobbies with them. A match
  server drains when its pod is deleted, but one that crashes takes all its matches with it.
- **Images go nowhere but kind**: a real cluster needs `gridgame:dev` pushed to a registry it can
  pull from, and the image's tag in `base/` set to it.
- **No monitoring here**: the servers' telemetry has no collector in the cluster; a match server's
  status line in its log is what there is.
- **Measured on a laptop's VM**: the capacity was set on this machine, whose timers and cores (four
  fast, four slow, shared by the VM as macOS sees fit) are not a cloud node's; worth measuring again
  there before trusting it to the last slot. Matches of more than sixteen humans weren't measured.
- **The central server is one process**: logins and lobbies don't scale with the match servers
  (the load test, 2026-11: a match costs about 0.015 of a core and 1.1 Mbit/s; one server process
  ran 80 at once on a laptop without reaching its limit).
- **Rolling a new build onto a fleet takes deleting its busy GameServers**: Agones replaces only Ready
  ones as a fleet changes. A zone server hosting a zone stays on the old build until it is deleted and
  drains (*The zone servers*: its zones move onto the new build's pods with everyone in them); a match
  server with matches, until it is empty, which the central server's packing (the fullest with room
  takes the next match) can put off for as long as matches keep coming, so delete those too (each plays
  its own out, 30 minutes at most, and takes no new one).
- **A zone server that crashes** (or is cut off, or not drained in two minutes) takes what its players
  carried with it: they go back in at the hub afresh. Only a drain moves them.
- **Zones and their copies are placed by room for zones alone** (not by how busy a server is: its status
  line says, the director doesn't read it), and a copy kept ahead of a filling zone holds its pod's room
  even when the fleet is at `maxCapacity` and someone walks into a zone that isn't open (NO_ROOM until the
  copies it is ahead of empty).
