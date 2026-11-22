#!/usr/bin/env bash
# The world bench (src/test/scala/com/gridgame/server/WorldBench.scala; design/mmo.md, *How many it
# holds*) on Linux: its deploy jar run in a container in Docker's VM, as loadtest.sh runs the servers.
# The servers run on Linux, and macOS's loopback (and its one socket hearing every datagram) is not
# what they will meet.
#
#   ops/kubernetes/worldbench.sh <out-dir> [--cpus=n | --pin=a-b] [--memory=4g] [--java="..."]
#                                [--jar=<a world_bench_deploy.jar>] [--image=eclipse-temurin:21-jre-jammy]
#                                [--name=gg-worldbench] [--fanout]
#                                [-- <world_bench flags: --spread=world --players=2000,3000 --find ...>]
#
# --fanout runs the fanout bench (FanoutBench.scala) instead, its arguments after -- (`1000 18 300
# --sockets=1,2,4`): what several UDP sockets on one port send in Linux (plans/mmo-scale-1-udp-threads.md).
#
# --cpus is a hard CPU limit (a pod's `limits.cpu`: its quota every 100ms), --pin keeps the bench to
# those of the VM's CPUs (`--cpuset-cpus`). --jar runs a jar built before (another build's, for two
# builds back to back) instead of building this tree's. --name is its container's (several at once, on
# CPUs of their own: what zones on one machine cost each other, ops/kubernetes/CLAUDE.md, *Zones on
# servers of their own*). Leaves bench.log (all the bench printed,
# appended run after run) and stages.csv (its rows, appended: the script gives the bench --csv) in
# <out-dir>, with the jar it ran.
#
# No image is built: the jar and worlds/ are mounted into Temurin's Java 21 image, the one the servers'
# own is made from (Dockerfile). Docker's VM delivers timers a few milliseconds late with nothing to do
# (ops/kubernetes/CLAUDE.md): the bench measures that floor before it starts and judges the world's
# ticks against it. Pause the local kind cluster for a measurement (`docker pause
# gridgame-control-plane`, and unpause it after): it shares the VM's CPUs.
set -euo pipefail
OUT="$1"; shift
CPUS=0; PIN=""; MEM=4g; JAVA_OPTS="-XX:MaxRAMPercentage=75"; JAR=""; IMAGE=eclipse-temurin:21-jre-jammy; ARGS=()
BENCH=world_bench; MAIN=com.gridgame.server.WorldBench; NAME=gg-worldbench
while [ $# -gt 0 ]; do
  case "$1" in
    --cpus=*) CPUS="${1#*=}" ;;
    --pin=*) PIN="${1#*=}" ;;
    --memory=*) MEM="${1#*=}" ;;
    --java=*) JAVA_OPTS="${1#*=}" ;;
    --jar=*) JAR="${1#*=}" ;;
    --image=*) IMAGE="${1#*=}" ;;
    --name=*) NAME="${1#*=}" ;;
    --fanout) BENCH=fanout_bench; MAIN=com.gridgame.server.FanoutBench ;;
    --) shift; ARGS=("$@"); break ;;
    *) echo "worldbench: unknown $1" >&2; exit 2 ;;
  esac
  shift
done
for a in ${ARGS[@]+"${ARGS[@]}"}; do
  case "$a" in --csv=*) echo "worldbench: its rows go to <out-dir>/stages.csv; leave --csv out" >&2; exit 2 ;; esac
done

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
cd "$ROOT"
if [ -z "$JAR" ]; then
  bazel build "//src/test/scala/com/gridgame/server:${BENCH}_deploy.jar" 2>/dev/null
  JAR="bazel-bin/src/test/scala/com/gridgame/server/${BENCH}_deploy.jar"
fi
cp -f "$JAR" "$OUT/$BENCH.jar"
chmod u+w "$OUT/$BENCH.jar"
# The world bench's rows go to stages.csv; the fanout bench only prints
CSV=()
[ "$BENCH" = world_bench ] && CSV=(--csv=/out/stages.csv)

cleanup() { docker rm -f "$NAME" >/dev/null 2>&1 || true; }
trap cleanup EXIT
cleanup

LIMITS=(--memory="$MEM")
[ "$CPUS" != "0" ] && LIMITS+=(--cpus="$CPUS")
[ -n "$PIN" ] && LIMITS+=(--cpuset-cpus="$PIN")

echo "worldbench: $(date -u +%Y-%m-%dT%H:%M:%SZ) cpus=$CPUS pin=$PIN memory=$MEM java=$JAVA_OPTS image=$IMAGE -- ${ARGS[*]-}" \
  | tee -a "$OUT/bench.log"
docker run --rm --name "$NAME" "${LIMITS[@]}" -e OTEL_SDK_DISABLED=true \
  -v "$OUT/$BENCH.jar:/bench/$BENCH.jar:ro" -v "$ROOT/worlds:/bench/worlds:ro" -v "$OUT:/out" \
  -w /bench "$IMAGE" java $JAVA_OPTS -cp "/bench/$BENCH.jar" "$MAIN" \
  ${CSV[@]+"${CSV[@]}"} ${ARGS[@]+"${ARGS[@]}"} 2>&1 | grep -v "^SLF4J" | tee -a "$OUT/bench.log"
