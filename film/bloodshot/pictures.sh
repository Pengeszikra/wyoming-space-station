#!/bin/sh
# Seven pictures of the game, taken with Bloodshot: the station, its bar and laboratory, the 7Q, her bridge, the Lark, the roof.
# usage: sh film/bloodshot/pictures.sh [BLOODSHOT FOLDER]   SPP=96 SIZE=1920x1080 ONLY=f15,f45... needs numpy, Pillow and ./wyoming.
set -e
here=$(cd "$(dirname "$0")/../.." && pwd)
shot=${1:-$here/../bloodshot}
box=$shot/target/wyoming
out=$here/film/out/bloodshot/pictures
mkdir -p "$box" "$out"
cd "$here"
glb() { python3 film/bloodshot/to-glb.py "models/$1.3draft" "$box/$(basename "$1").glb" "$2" parts > /dev/null; }
for m in station ship lark lot; do glb $m 25; done; mv "$box/lot.glb" "$box/deck.glb"
for m in robot.bartender drone miner; do glb $m 30; done
for m in crew.captain crew.pilot crew.navigator crew.chief-engineer crew.flight-medic crew.field-geologist wyoming.bar-owner wyoming.scrap-dealer wyoming.station-hand up.mission-director suit.crew.field-geologist; do glb cast/$m 60; done
python3 film/bloodshot/to-glb.py models/car.3draft "$box/car.glb" > /dev/null
python3 film/bloodshot/skies.py "$box"
./wyoming --sheet "$box/hull.png"
python3 -c "import sys; from PIL import Image; open(sys.argv[1]+'/hull.rgba','wb').write(Image.open(sys.argv[1]+'/hull.png').convert('RGBA').tobytes())" "$box"
cp film/bloodshot/wyoming_pictures.blood "$shot/src/examples/flagship/"
cd "$shot"
./scripts/bloodshot verify wyoming_pictures
[ -n "$NO" ] || BLOODSHOT_SPP=${SPP:-96} ./target/wyoming_pictures --size "${SIZE:-1920x1080}" --scale 1 --stills "$out" --at "${ONLY:-f15,f45,f75,f105,f135,f165,f195}"
