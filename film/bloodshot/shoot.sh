#!/bin/sh
# Shoot five seconds of the Short again with Bloodshot (https://github.com/anomalyco/bloodshot): the flying car, 0:15.6 to 0:20.6.
# usage: sh film/bloodshot/shoot.sh [BLOODSHOT FOLDER]   needs film/out/short/three-days-of-blood.mp4 (from film/short.sh), numpy and ffmpeg.
# SIZE=1080x1920 SPP=32 give a finer picture, and take much longer.
set -e
here=$(cd "$(dirname "$0")/../.." && pwd)
shot=${1:-$here/../bloodshot}
box=$shot/target/wyoming
out=$here/film/out/bloodshot
mkdir -p "$box" "$out"
python3 "$here/film/bloodshot/to-glb.py" "$here/models/car.3draft" "$box/car.glb"
python3 "$here/film/bloodshot/to-glb.py" "$here/models/lot.3draft" "$box/lot.glb" 25
python3 "$here/film/bloodshot/skies.py" "$box"
ffmpeg -v error -y -ss 15.6 -t 5 -i "$here/film/out/short/three-days-of-blood.mp4" -vn "$box/sound.wav"
cp "$here/film/bloodshot/flying_car.blood" "$shot/src/examples/flagship/"
cd "$shot"
./scripts/bloodshot verify flying_car
BLOODSHOT_SPP=${SPP:-16} ./target/flying_car --render "$out/flying-car.mp4" --size "${SIZE:-720x1280}" --scale 1
