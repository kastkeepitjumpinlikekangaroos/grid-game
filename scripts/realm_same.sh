#!/bin/bash
# Do the generators still write the world that is in the tree, byte for byte?
#
#   scripts/realm_same.sh                 # makes everything into a scratch folder, compares, deletes it
#   scripts/realm_same.sh /tmp/same       # ...into that folder, and keeps it
#   scripts/realm_same.sh /tmp/same -- --jobs 2      # what follows -- goes to generate_realm.py
#
# The proof that a change to a generator (or to scripts/map_audit.py, which every one of them is held
# by) changes nothing it was not meant to: the MMO's world's zones, the insides of their towns'
# buildings and the halls beneath their wonders (scripts/generate_realm.py, generate_interiors.py,
# generate_adventures.py: every file of worlds/realm), and the lobbies' maps scripts/generate_maps.py
# writes, are made into scratch and each held to the tree's with cmp. Nothing in worlds/ is touched.
# The world is made at the scale the tree's generator says (REALM_SCALE and --scale are the scratch
# runs' own: a world at another scale is another world).
#
# Exits 0 if every file is the tree's, 1 if any differs (each named; scripts/realm_compare.py says
# how two runs differ, zone by zone), 2 if a generator failed.
set -u
cd "$(dirname "$0")/.."
keep=1
out="${1:-}"
if [ -z "$out" ] || [ "$out" = "--" ]; then
  out="$(mktemp -d "${TMPDIR:-/tmp}/realm_same.XXXXXX")"
  keep=0
else
  shift
fi
[ "${1:-}" = "--" ] && shift
case "$(cd "$out" 2>/dev/null && pwd -P)" in
  "$(pwd -P)/worlds"*) echo "realm_same: $out is the tree's own worlds/: give a scratch folder"; exit 2 ;;
esac
mkdir -p "$out"
unset REALM_SCALE
py="${PYTHON:-python3}"
fail=0
"$py" scripts/generate_realm.py --out "$out" "$@" > "$out/realm.log" 2>&1 || { echo "generate_realm.py failed: $out/realm.log"; tail -5 "$out/realm.log"; fail=2; }
if [ $fail = 0 ]; then
  "$py" scripts/generate_interiors.py --out "$out" > "$out/interiors.log" 2>&1 || { echo "generate_interiors.py failed: $out/interiors.log"; tail -5 "$out/interiors.log"; fail=2; }
  "$py" scripts/generate_adventures.py --out "$out" > "$out/adventures.log" 2>&1 || { echo "generate_adventures.py failed: $out/adventures.log"; tail -5 "$out/adventures.log"; fail=2; }
fi
"$py" scripts/generate_maps.py --out "$out/lobbies" > "$out/maps.log" 2>&1 || { echo "generate_maps.py failed: $out/maps.log"; tail -5 "$out/maps.log"; fail=2; }
if [ $fail != 0 ]; then
  exit $fail
fi
files=0
differ=0
for f in worlds/realm/*.json; do
  files=$((files + 1))
  cmp -s "$f" "$out/realm/$(basename "$f")" || { differ=$((differ + 1)); echo "differs: $f"; }
done
for f in "$out"/realm/*.json; do
  [ -e "worlds/realm/$(basename "$f")" ] || { differ=$((differ + 1)); echo "not in the tree: $f"; }
done
maps=0
for f in "$out"/lobbies/*.json; do
  maps=$((maps + 1))
  cmp -s "$f" "worlds/$(basename "$f")" || { differ=$((differ + 1)); echo "differs: worlds/$(basename "$f")"; }
done
echo "$files files of worlds/realm and $maps lobby maps made again: $differ differ"
if [ $keep = 0 ]; then
  rm -rf "$out"
elif [ $differ != 0 ]; then
  echo "what was made is in $out: python3 scripts/realm_compare.py worlds $out says what differs, zone by zone"
fi
[ $differ = 0 ]
