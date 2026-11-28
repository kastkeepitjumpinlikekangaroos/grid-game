#!/usr/bin/env bash
# What one match server can play at once (ops/kubernetes/CLAUDE.md, *How many matches a match server
# plays*): the central server, one match server held to a pod's CPU and memory, and a driver of real
# clients (e2e:load_driver), each a container on a network of its own in Docker's VM: Linux, cgroup
# limits as a pod has them, the kernel's own networking between them, and one clock. The driver adds
# matches stage by stage; the match server logs its status every 10s; Docker's stats are sampled.
#
#   ops/kubernetes/loadtest.sh <out-dir> [--cpus=n] [--pin=6-7 --others=0-5 [--hog=2 [--hog-pin=0-1]]] [--memory=1g]
#                              [--java="-XX:MaxRAMPercentage=75"] [--matches=64]
#                              [--mmo [--zone-server | --zone-servers=n] [--cross]] [--udp-threads=n] [--jars=<dir>]
#                              [--zone-seats=<n | zone=n,...>]
#                              [-- <driver flags: --stages=4,8,16 --players=8 ...>]
#
# --cpus is a hard CPU limit (a pod's `limits.cpu`: its quota, every 100ms); none by default.
# --pin keeps the match server to those of the VM's CPUs (and --others the central server and the
# driver to the rest), and --hog=n runs n busy loops beside it there with the same CPU shares (or on
# --hog-pin's CPUs instead: the machine kept busy elsewhere, which on this Mac makes Docker's VM run
# everything faster: ops/kubernetes/CLAUDE.md, *Zones on servers of their own*): a node
# whose every core is taken, where a pod gets what it requests and no more (pinned to two with two
# loops, the match server gets one core when busy, as a pod requesting one would).
# --matches is the match server's capacity in slots (high by default: the load decides here, not it).
# --mmo measures the MMO's world instead (design/mmo.md): no match server; the central server plays the
# world on the zone server it starts inside itself (it has no control port), and is the one held to
# --cpus, --pin, --hog and --memory, logging its status every 10s; the driver's stages are players in
# the world (load_driver --mmo: --stages=100,200,300). With --zone-server the world is played on a zone
# server of its own (a match server of no slots and room for a zone), held to those as a match server
# is, the central server (with a control port, as in a cluster) on --others. --zone-servers=n plays the
# world's zones on n of them (each room for one zone, so a zone each: the hub's and the ones crossed
# into), each on CPUs of --pin's own when it has n or more (as many each as it has for all of them: 2-7
# for three, two each), every one's status in zone-<i>.log (the first's in match.log as well);
# --udp-threads=n sets the servers' GRIDGAME_UDP_THREADS (a zone server's pod sets 4, with
# --java="-XX:ActiveProcessorCount=4"); the driver's --in=<zone,...> puts its players in those zones
# (load_driver --mmo --in: each walks there from the hub and fights there, for what a zone costs with
# the others busy and idle: ops/kubernetes/CLAUDE.md, *Zones on servers of their own*); --cross has the
# driver's players walk gate to gate through three zones
# (load_driver --mmo --cross: design/mmo.md, *Crossing*), and the central server log its status every
# 10s, for what a crossing costs it. --jars=<dir> runs server.jar, match_server.jar and load_driver.jar
# from that folder (a build frozen for an A/B) in eclipse-temurin:21-jre-jammy, with worlds/ mounted,
# instead of building the image. --zone-seats gives the central server GRIDGAME_ZONE_SEATS (what a copy of
# each zone seats: a few hundred real clients fill copies of a zone, design/mmo.md, *Copies of a zone*).
# The world's towns have no people in a load test (GRIDGAME_TOWNSFOLK=off on the servers that play it): the
# driver's players fight in its regions, which the townsfolk would end (design/mmo.md, *Townsfolk*);
# --townsfolk leaves them in. Nor do its zones have bots of their own (GRIDGAME_WORLD_BOTS=off): a stage is
# the driver's players and nobody else (design/mmo.md, *Bots*); --world-bots leaves them in.
# Leaves match.log (or not, with --mmo alone), central.log, driver.log and stats.csv in <out-dir>, and
# prints a stage per line (loadtest_report.py). Nothing is kept between runs: the accounts are the
# central container's own.
set -euo pipefail
OUT="$1"; shift
CPUS=0; PIN=""; OTHERS=""; HOG=0; HOG_PIN=""; MEM=1g; JAVA_OPTS="-XX:MaxRAMPercentage=75"; MATCHES=64; MMO=0; ZONE=0; ZONES=1; CROSS=0
JARS=""; DRIVER_ARGS=(); UDP=(); SEATS=(); TOWNS=(-e GRIDGAME_TOWNSFOLK=off); BOTS=(-e GRIDGAME_WORLD_BOTS=off)
while [ $# -gt 0 ]; do
  case "$1" in
    --cpus=*) CPUS="${1#*=}" ;;
    --pin=*) PIN="${1#*=}" ;;
    --others=*) OTHERS="${1#*=}" ;;
    --hog=*) HOG="${1#*=}" ;;
    --hog-pin=*) HOG_PIN="${1#*=}" ;;
    --memory=*) MEM="${1#*=}" ;;
    --java=*) JAVA_OPTS="${1#*=}" ;;
    --matches=*) MATCHES="${1#*=}" ;;
    --mmo) MMO=1 ;;
    --zone-server) ZONE=1 ;;
    --zone-servers=*) ZONE=1; MMO=1; ZONES="${1#*=}" ;;
    --cross) CROSS=1; MMO=1 ;;
    --jars=*) JARS="$(cd "${1#*=}" && pwd)" ;;
    --udp-threads=*) UDP=(-e "GRIDGAME_UDP_THREADS=${1#*=}") ;;
    --zone-seats=*) SEATS=(-e "GRIDGAME_ZONE_SEATS=${1#*=}") ;;
    --townsfolk) TOWNS=() ;;
    --world-bots) BOTS=() ;;
    --) shift; DRIVER_ARGS=("$@"); break ;;
    *) echo "loadtest: unknown $1" >&2; exit 2 ;;
  esac
  shift
done

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
NET=gg-load
IMAGE=gridgame:load
CENTRAL_IP=172.31.250.2
MATCH_IP=172.31.250.3

cd "$ROOT"
# The image's jars and worlds, or a frozen build's mounted into a plain JRE's (nothing built)
APP=()
if [ -n "$JARS" ]; then
  IMAGE=eclipse-temurin:21-jre-jammy
  APP=(-v "$JARS/server.jar:/app/server.jar:ro" -v "$JARS/match_server.jar:/app/match_server.jar:ro"
       -v "$ROOT/worlds:/app/worlds:ro" --tmpfs /data:exec,size=256m)
  rm -f "$OUT/load_driver.jar"
  cp -f "$JARS/load_driver.jar" "$OUT/load_driver.jar"
else
  "$HERE/build.sh" "$IMAGE" >/dev/null
  bazel build //src/test/scala/com/gridgame/e2e:load_driver_deploy.jar 2>/dev/null
  rm -f "$OUT/load_driver.jar"
  cp -f bazel-bin/src/test/scala/com/gridgame/e2e/load_driver_deploy.jar "$OUT/load_driver.jar"
fi
chmod u+w "$OUT/load_driver.jar"

docker network inspect "$NET" >/dev/null 2>&1 || docker network create --subnet 172.31.250.0/24 "$NET" >/dev/null
cleanup() {
  [ -n "${SAMPLER:-}" ] && kill "$SAMPLER" 2>/dev/null || true
  docker rm -f gg-load-central gg-load-match gg-load-driver gg-load-hog >/dev/null 2>&1 || true
  for i in $(seq 2 9); do docker rm -f "gg-load-zone-$i" >/dev/null 2>&1 || true; done
}
trap cleanup EXIT
cleanup

LIMITS=(--memory="$MEM")
[ "$CPUS" != "0" ] && LIMITS+=(--cpus="$CPUS")
[ -n "$PIN" ] && LIMITS+=(--cpuset-cpus="$PIN")
REST=()
[ -n "$OTHERS" ] && REST+=(--cpuset-cpus="$OTHERS")

# The run's own secret, through the environment only (never on a command line)
GRIDGAME_CLUSTER_SECRET="$(openssl rand -hex 32)"
export GRIDGAME_CLUSTER_SECRET

# Every client comes from the driver's one address: its connections aren't to be counted against it
if [ "$MMO" = 1 ] && [ "$ZONE" = 0 ]; then
  # The server under test, the world on the zone server inside it: opened from worlds/ under the working
  # directory, which the image keeps in /app (the account database goes in /data)
  docker run -d --name gg-load-central --network "$NET" --ip "$CENTRAL_IP" "${LIMITS[@]}" ${APP[@]+"${APP[@]}"} \
    -e OTEL_SDK_DISABLED=true -e GRIDGAME_CONNECTIONS_PER_MINUTE=1000000 ${SEATS[@]+"${SEATS[@]}"} ${TOWNS[@]+"${TOWNS[@]}"} ${BOTS[@]+"${BOTS[@]}"} \
    -w /data "$IMAGE" sh -c "ln -sfn /app/worlds /data/worlds && exec java $JAVA_OPTS -jar /app/server.jar 25565 \
      --status-seconds=10" >/dev/null
elif [ "$MMO" = 1 ]; then
  # The world on zone servers of their own, as a cluster plays it: the ones under test. The central
  # server's status line says what it costs it (and with --cross, what each crossing does)
  STATUS="--status-seconds=10"
  docker run -d --name gg-load-central --network "$NET" --ip "$CENTRAL_IP" ${REST[@]+"${REST[@]}"} ${APP[@]+"${APP[@]}"} \
    -e GRIDGAME_CLUSTER_SECRET -e OTEL_SDK_DISABLED=true -e GRIDGAME_CONNECTIONS_PER_MINUTE=1000000 ${SEATS[@]+"${SEATS[@]}"} \
    -w /data "$IMAGE" java -Xmx512m -jar /app/server.jar 25565 --control-port=25575 $STATUS >/dev/null

  # CPUs of --pin's own each, when it has as many: all of them shared out, as many each
  FIRST="${PIN%-*}"; LAST="${PIN#*-}"
  for i in $(seq 1 "$ZONES"); do
    NAME=gg-load-match; [ "$i" -gt 1 ] && NAME="gg-load-zone-$i"
    ZONE_LIMITS=("${LIMITS[@]}")
    if [ -n "$PIN" ] && [ "$ZONES" -gt 1 ] && [ $((LAST - FIRST + 1)) -ge "$ZONES" ]; then
      EACH=$(( (LAST - FIRST + 1) / ZONES ))
      FROM=$(( FIRST + (i - 1) * EACH ))
      ZONE_LIMITS=(--memory="$MEM" --cpuset-cpus="$FROM-$(( FROM + EACH - 1 ))")
      [ "$CPUS" != "0" ] && ZONE_LIMITS+=(--cpus="$CPUS")
    fi
    IP="172.31.250.$((2 + i))"
    docker run -d --name "$NAME" --network "$NET" --ip "$IP" "${ZONE_LIMITS[@]}" ${APP[@]+"${APP[@]}"} ${UDP[@]+"${UDP[@]}"} ${TOWNS[@]+"${TOWNS[@]}"} ${BOTS[@]+"${BOTS[@]}"} \
      -e GRIDGAME_CLUSTER_SECRET -e OTEL_SDK_DISABLED=true -e GRIDGAME_CONNECTIONS_PER_MINUTE=1000000 \
      -w /app "$IMAGE" sh -c "exec java $JAVA_OPTS -jar /app/match_server.jar --central=$CENTRAL_IP:25575 \
        --public-host=$IP --port=7777 --matches=0 --zones=1 --status-seconds=10" >/dev/null
  done
else
  docker run -d --name gg-load-central --network "$NET" --ip "$CENTRAL_IP" ${REST[@]+"${REST[@]}"} ${APP[@]+"${APP[@]}"} \
    -e GRIDGAME_CLUSTER_SECRET -e OTEL_SDK_DISABLED=true -e GRIDGAME_CONNECTIONS_PER_MINUTE=1000000 \
    -w /data "$IMAGE" java -Xmx512m -jar /app/server.jar 25565 --control-port=25575 >/dev/null

  docker run -d --name gg-load-match --network "$NET" --ip "$MATCH_IP" "${LIMITS[@]}" ${APP[@]+"${APP[@]}"} \
    -e GRIDGAME_CLUSTER_SECRET -e OTEL_SDK_DISABLED=true -e GRIDGAME_CONNECTIONS_PER_MINUTE=1000000 \
    -w /app "$IMAGE" sh -c "exec java $JAVA_OPTS -jar /app/match_server.jar --central=$CENTRAL_IP:25575 \
      --public-host=$MATCH_IP --port=7777 --matches=$MATCHES --status-seconds=10" >/dev/null
fi

# A node with no core to spare: busy loops on the match server's CPUs, at the same shares
if [ "$HOG" -gt 0 ] && [ -n "${HOG_PIN:-$PIN}" ]; then
  docker run -d --name gg-load-hog --cpuset-cpus="${HOG_PIN:-$PIN}" "$IMAGE" \
    sh -c "for i in \$(seq 1 $HOG); do (while :; do :; done) & done; wait" >/dev/null
fi

# Wait for the match server to register (with --mmo, for the central server to listen; with zone servers,
# for every one of them)
for _ in $(seq 1 60); do
  if [ "$MMO" = 1 ] && [ "$ZONE" = 0 ]; then docker logs gg-load-central 2>&1 | grep -q "Game server started" && break
  elif [ "$ZONE" = 1 ]; then [ "$(docker logs gg-load-central 2>&1 | grep -c ' registered (')" -ge "$ZONES" ] && break
  else docker logs gg-load-central 2>&1 | grep -q "registered" && break; fi
  sleep 1
done
[ "$MMO" = 1 ] && DRIVER_ARGS+=(--mmo)
[ "$CROSS" = 1 ] && DRIVER_ARGS+=(--cross)

# Docker's own count of each container's CPU and memory, every couple of seconds (of those running)
( set +e +o pipefail
  while true; do
    ids="$(docker ps -q --filter name=gg-load-)"
    [ -n "$ids" ] && docker stats --no-stream --format '{{.Name}},{{.CPUPerc}},{{.MemUsage}}' $ids 2>/dev/null \
      | sed "s/^/$(date +%s),/"
    sleep 1
  done ) > "$OUT/stats.csv" &
SAMPLER=$!

DRIVER_WORLDS=()
[ -n "$JARS" ] && DRIVER_WORLDS=(-v "$ROOT/worlds:/app/worlds:ro")
docker run -d --name gg-load-driver --network gg-load ${REST[@]+"${REST[@]}"} ${DRIVER_WORLDS[@]+"${DRIVER_WORLDS[@]}"} \
  -e GRIDGAME_AUDIO=off -e OTEL_SDK_DISABLED=true -v "$OUT/load_driver.jar:/app/load_driver.jar:ro" -w /app \
  "$IMAGE" java -Xmx2500m -Duser.home=/tmp -Dio.netty.eventLoopThreads=1 -cp /app/load_driver.jar \
  com.gridgame.e2e.LoadDriver --host="$CENTRAL_IP" --port=25565 "${DRIVER_ARGS[@]}" >/dev/null
docker logs -f gg-load-driver 2>&1 | grep --line-buffered -E '^(STAGE|Load:)' || true
docker wait gg-load-driver >/dev/null

{ [ "$MMO" = 0 ] || [ "$ZONE" = 1 ]; } && docker logs -t gg-load-match > "$OUT/match.log" 2>&1
if [ "$ZONE" = 1 ]; then
  cp "$OUT/match.log" "$OUT/zone-1.log"
  for i in $(seq 2 "$ZONES"); do docker logs -t "gg-load-zone-$i" > "$OUT/zone-$i.log" 2>&1; done
fi
docker logs -t gg-load-central > "$OUT/central.log" 2>&1
docker logs -t gg-load-driver > "$OUT/driver.log" 2>&1
echo "cpus=$CPUS pin=$PIN hog=$HOG hog_pin=$HOG_PIN memory=$MEM java=$JAVA_OPTS matches=$MATCHES mmo=$MMO zone_server=$ZONE zone_servers=$ZONES cross=$CROSS udp=${UDP[*]+${UDP[*]}} seats=${SEATS[*]+${SEATS[*]}} jars=$JARS driver=${DRIVER_ARGS[*]}" > "$OUT/run.txt"
python3 "$HERE/loadtest_report.py" "$OUT"
