# ops/kubernetes

The game's servers on Kubernetes: one central server (logins, accounts, lobbies, matchmaking,
problem reports) and a fleet of match servers that play the matches, many to a pod
(design/networking.md, *Match servers*; server/CLAUDE.md, *cluster*), run by
[Agones](https://agones.dev). And a local cluster on kind to try it all on this machine, and a load
test that measures what one match server plays at once.

```bash
ops/kubernetes/kind-up.sh       # cluster, Agones, the image, the servers; again after a code change
GRIDGAME_AUDIO=off bazel run //src/test/scala/com/gridgame/e2e:cluster_smoke -- 127.0.0.1 25570 4
ops/kubernetes/kind-down.sh     # all of it gone, accounts too
ops/kubernetes/loadtest.sh /tmp/lt --pin=6-7 --others=0-5 --hog=2 -- --stages=8,16,24   # below
ops/kubernetes/loadtest.sh /tmp/lt --mmo --pin=4-7 --others=0-3 -- --stages=100,200,300  # the MMO's world (--zone-server: its own)
ops/kubernetes/loadtest.sh /tmp/lt --zone-servers=3 --cross --pin=5-7 --others=0-4 -- --stages=100,200  # crossing gates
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
-f --prefix` (its pods carry no fleet label). A match server says every 30s,
while it plays anything, how many matches and players it has, how late their ticks ran, and the CPU,
GC and heap it used (its status line).

## What is here

| File | What it is |
|---|---|
| `Dockerfile` | one image for both servers (`gridgame:dev`): the two deploy jars and the worlds (the MMO's zones, `worlds/realm/`, among them: what its world is played as), on Temurin 21's JRE, as uid 10001 |
| `build.sh` | builds the deploy jars with Bazel and the image from them, for this machine's processor |
| `base/` | the servers, for any cluster with Agones in it (`kubectl apply -k base`, the secret made first: below) |
| `overlays/kind/` | the same reached on this machine's localhost |
| `kind-cluster.yaml` | the local cluster: one node, its ports on 127.0.0.1 only |
| `kind-up.sh`, `kind-down.sh` | the local cluster up (idempotent: run it again to roll a new build out) and down |
| `loadtest.sh`, `loadtest_report.py` | what one match server plays at once, measured (*How many matches a match server plays*); with `--mmo`, the MMO's world from real clients, and with `--zone-servers=n --cross` its players crossing from zone to zone (*The MMO's world, from real clients*, *Crossing, from real clients*) |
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
- **The MMO's zones are played on them** (since 2026-11-22: design/mmo.md, *Going in, and leaving*,
  *Crossing*; design/networking.md, *The MMO's zones*). Every match server registers room for one zone
  (`--zones`, 1 by default), and the central server's zones' director opens a zone on the one with the
  most room as its first player is on the way (the hub's as someone goes in, any other as someone
  walks through a gate into it), beside whatever matches it plays: its map is loaded from `worlds/`
  under the match server's working directory, `/app` in the image, which has them (the central server
  needs none now). While it hosts a zone it is Allocated, as while it plays a match, and a zone stays
  five minutes after its last player has gone. Its players are sent there by MATCH_ASSIGN as a match's
  are, by the address and Agones port it registered (127.0.0.1 and 26000-26009 on kind). **As deployed,
  a pod hosts one zone and the fleet is sized by matches**, so the world has as many zones open at once
  as there are pods: on kind, one pod while no matches fill it, so the hub opens and **every gate out of
  it refuses, "No server has room to open the Wildwood"** (CROSSING `NO_ROOM`: nobody is stranded, but
  nobody crosses) until the fleet has another pod with room. A pod hosting a zone shares its half-core
  request with its matches, and a fleet scaled down drains it: its matches played out, its zones not
  waited for (their players go back in at the hub on another pod as it stops, what they carried lost).
  What phase 4 must change is under *Not done yet*.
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
  (`base/central.yaml`, no processor count) sees the node's and binds up to four. **A server that
  hosts the MMO's world** (a match-server pod today, the world beside its matches; plan 3's zone
  servers, a fleet of their own, next) should set
  `GRIDGAME_UDP_THREADS=4` and `-XX:ActiveProcessorCount=4`, and ask for what the world bench
  measured at its limits in Linux (2026-11-21, four threads, its players' packets by UDP: 4,500 in
  `spread`, 6,000 in `brawl`): its own threads 1.5-1.6 cores (the tick at most one, each UDP thread a
  quarter), a heap of 200-650MB in use, and 5-6 Gbit/s out of the node at those numbers. So about two
  cores requested and no CPU limit, as for match servers, 1Gi of memory requested and 2Gi at most.
  The node's own `net.core.rmem_max` raised to 4MB or more (what each socket asks for) is worth a
  tenth more by UDP (5,000 in `spread`), and much more to a server of one socket: no pod can set it.
  Since the world's handing out moved off its tick onto the UDP threads (2026-11-22, design/mmo.md,
  *Told only what is near*; `GRIDGAME_HAND_OUT`, `sockets` by default), the tick is at most a third of
  a core and each UDP thread up to half: by UDP the way in fills first on the stock `rmem_max` (4,650 in
  `spread`, 6,500 in `brawl`, 1.5-1.8 cores), and with it raised a node's world holds 6,250 / 8,500 at
  2.8-2.9 cores and 5-9.5 Gbit/s out. So raise the node's `rmem_max` where a world is played, and ask
  for three cores there.
- **The cluster's secret** (`gridgame-cluster`, key `secret`), which both prove they hold on the
  control link: made by `kind-up.sh` once (`openssl rand -hex 32`) and never in a manifest. Anywhere
  else, make it first: `kubectl -n gridgame create secret generic gridgame-cluster
  --from-literal=secret="$(openssl rand -hex 32)"`.
- Telemetry is off (`OTEL_SDK_DISABLED`): there is no collector in the cluster yet
  (ops/observability is the local one).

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
`brawl` round its own region: design/mmo.md, *How many it holds*, *A zone's seats*). `--fanout` runs the fanout bench instead (`fanout_bench_deploy.jar`, its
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

## The local cluster

kind runs the cluster's one node as a Docker container, and maps its ports to this machine's
localhost (`kind-cluster.yaml`, `listenAddress: 127.0.0.1`: not the network's): 25570 for the
central server (the pod's 25565 as a `hostPort` of the node, as there is no load balancer), and
26000-26009 for the match servers (Agones' port range is set to them: its default, 7000-8000, takes
7000, which macOS's AirPlay receiver listens on, and kind can only map ports it is told of, so ten
match servers at once at most: 160 slots). The node image is pinned (`kindest/node:v1.34.0`) and so
is Agones (1.62.0, in `kind-up.sh`), which supports that version of Kubernetes and has its
`matches` counter (Counters and Lists, on by default). The image is loaded into the node (`kind load
docker-image`), never pushed anywhere.

Every client comes into kind through Docker's NAT, from one address, which the central server's
limit of five connections a minute from an address would hold every player to together: the overlay
raises it (`GRIDGAME_CONNECTIONS_PER_MINUTE`, a server's environment, never below five). The smoke
tool plays three players a match.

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
second and taking it away again after, and a pod deleted mid-match draining. Not yet with the app's
own client (its windows), nor on a real cloud cluster.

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
- **No fleet of zone servers yet** (plans/mmo-scale-3-regions.md, phase 4). The zones are played on
  match-server pods, a zone each, sized for sixteen slots of matches (two processors to the JVM, so one
  UDP socket), beside them, and the fleet is scaled by matches: with fewer pods than zones being walked
  into, gates refuse (`NO_ROOM`), and on kind's one pod only the hub opens. What phase 4 must change:
  - **A fleet of zone servers** (`base/zone-servers.yaml`): `match_server --matches=0 --zones=1` pods,
    `GRIDGAME_UDP_THREADS=4` and `-XX:ActiveProcessorCount=4`, about three cores and 1Gi requested, 2Gi
    at most, no CPU limit, on nodes whose `rmem_max` is raised (*How it is laid out*), Allocated while
    hosting a zone (they are already); and the match servers `--zones=0`, so no zone lands beside
    matches.
  - **Enough of them**: one with room for every zone that may open, and one Ready besides, so a
    crossing into a closed zone finds room at once (the director has a player wait 30s at most for
    room, but a gate into a zone that isn't open refuses at the pad the moment no server has room for
    it). Nine zones are nine pods at one a pod, plus a spare; a counter of zones (as `matches` is of
    slots) for an autoscaler to keep a pod's room free, or a fleet of a fixed ten. A zone lingers five
    minutes after its last player, keeping its pod Allocated that long.
  - **On kind**: nine pods of three cores won't fit on a laptop, and kind maps ten ports (26000-26009)
    for every pod there is: one zone server with `--zones=9` (or a few with several each) and a smaller
    request, so the whole world can be crossed on a laptop.
  - **Draining** a zone server loses what its players carried (they go back in at the hub): a fleet
    rolled onto a new image empties the world's zones that way. Moving a zone, or letting its players
    cross out first, is not built.
  - Then phase 4's measurement: each zone server's ticks and CPU with the others busy against with
    them idle (zones must cost each other nothing: the total is the sum).
