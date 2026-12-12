#!/usr/bin/env bash
# A local Kubernetes cluster playing the game (ops/kubernetes/CLAUDE.md): kind, Agones, the central
# server, a fleet of match servers and one of zone servers (the MMO's world: four, of five zones each).
# Log in at 127.0.0.1:25570. Run it again after a code change: it rebuilds the image and rolls
# everything onto it (anyone in the MMO's world moved with their zone to the new zone servers).
set -euo pipefail
cd "$(dirname "$0")"
CLUSTER=gridgame
AGONES_VERSION=1.62.0

# The cluster's node is a container of Docker's: with its engine not answering, kind would take the
# cluster for missing and fail making it again. Docker Desktop open with its engine hung answers
# nothing at all, so the wait for it is bounded.
docker_answers() {
  docker info >/dev/null 2>&1 &
  local pid=$! waited=0
  while kill -0 "$pid" 2>/dev/null; do
    if [ "$waited" -ge 20 ]; then kill "$pid" 2>/dev/null || true; return 1; fi
    sleep 1; waited=$((waited + 1))
  done
  wait "$pid"
}
if ! docker_answers; then
  echo "kind-up: Docker isn't answering (docker info). Start Docker Desktop, or if it is open quit it and" >&2
  echo "start it again (ops/kubernetes/CLAUDE.md, *The local cluster*), then run this again." >&2
  exit 1
fi

if ! kind get clusters 2>/dev/null | grep -qx "$CLUSTER"; then
  kind create cluster --name "$CLUSTER" --config kind-cluster.yaml
fi
kubectl config use-context "kind-$CLUSTER" >/dev/null

# Agones: GameServers in our namespace, on the ports kind maps to this machine (26000-26009)
helm repo add agones https://agones.dev/chart/stable >/dev/null 2>&1 || true
helm repo update agones >/dev/null
kubectl get namespace gridgame >/dev/null 2>&1 || kubectl create namespace gridgame
helm upgrade --install agones agones/agones --version "$AGONES_VERSION" \
  --namespace agones-system --create-namespace \
  --set "gameservers.namespaces={gridgame}" \
  --set gameservers.minPort=26000 --set gameservers.maxPort=26009 \
  --set agones.ping.install=false --set agones.allocator.install=false \
  --wait --timeout 10m

./build.sh gridgame:dev
kind load docker-image gridgame:dev --name "$CLUSTER"

# The secret the match servers prove they share with the central server: made once, kept in the cluster
kubectl -n gridgame get secret gridgame-cluster >/dev/null 2>&1 || \
  kubectl -n gridgame create secret generic gridgame-cluster --from-literal=secret="$(openssl rand -hex 32)"

kubectl apply -k overlays/kind
# The same tag, a new image: start everything again on it
kubectl -n gridgame rollout restart deployment/central
kubectl -n gridgame rollout status deployment/central --timeout=5m
kubectl -n gridgame delete gameservers --all --wait=false >/dev/null 2>&1 || true
# At least one match server Ready again (the autoscaler keeps as many as its buffer of free slots needs),
# and the four zone servers up (Ready, or Allocated if the world's zones were moved onto them as the old
# ones drained). Counted from the GameServers themselves, leaving out the ones just deleted: those stay
# Ready or Allocated while they go, and the fleet's own status counts them for a moment more.
up() { kubectl -n gridgame get gameservers -l "agones.dev/fleet=$1" --no-headers \
         -o custom-columns='STATE:.status.state,DELETED:.metadata.deletionTimestamp' 2>/dev/null |
       awk '($1 == "Ready" || $1 == "Allocated") && $2 == "<none>" { n++ } END { print n + 0 }'; }
ready=no
for _ in $(seq 1 150); do
  if [ "$(up match-servers)" -ge 1 ] && [ "$(up zone-servers)" -ge 4 ]; then ready=yes; break; fi
  sleep 2
done
kubectl -n gridgame get pods,fleet,gameservers
echo
if [ "$ready" != yes ]; then
  echo "kind-up: no match server and four zone servers up after five minutes (above). What holds them:" >&2
  echo "kubectl -n gridgame describe gameservers" >&2
  exit 1
fi
echo "Log in at 127.0.0.1:25570. The central server's identity:"
kubectl -n gridgame logs deployment/central | grep "Server identity" | tail -1
