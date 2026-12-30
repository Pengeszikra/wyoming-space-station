#!/bin/sh
# A pie and four balls with light that soaks in, taken with Bloodshot. usage: sh film/bloodshot/pie.sh [BLOODSHOT FOLDER]   SPP=192 SIZE=1920x1080
set -e
here=$(cd "$(dirname "$0")/../.." && pwd)
shot=${1:-$here/../bloodshot}
box=$shot/target/wyoming
out=$here/film/out/bloodshot
mkdir -p "$box" "$out/pie"
python3 "$here/film/bloodshot/room.py" "$box/room.hdr"
python3 "$here/film/bloodshot/bake.py" "$box/pie.glb"
cp "$here/film/bloodshot/soft_matter.blood" "$shot/src/examples/flagship/"
cd "$shot"
./scripts/bloodshot verify soft_matter
take() { BLOODSHOT_SPP=$2 ./target/soft_matter --size "${SIZE:-1920x1080}" --scale 1 --stills "$out/pie" --at $1; }
take f5 64; mv "$out/pie/f5.png" "$out/pie/without-scattering.png"
take f15 ${SPP:-192}; mv "$out/pie/f15.png" "$out/pie/pie.png"
