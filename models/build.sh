#!/bin/sh
# Rebuild the models from their recipes with bloo3d-ray (branch figures-and-kit).   BLOO3D=path/to/bloo3d-ray sh models/build.sh
set -e
cd "$(dirname "$0")"
B=${BLOO3D:-bloo3d-ray}
T=$(mktemp -d)
for r in recipes/*.kit; do
  n=$(basename "$r" .kit)
  [ "$n" = common ] && continue
  cat recipes/common.kit "$r" > "$T/$n.kit"
  "$B" --build "$T/$n.kit" "$n.3draft"
done
rm -r "$T"
