#!/bin/sh
# short.sh [mix]: the upright short, film/out/short/three-days-of-blood.mp4. The game plays film/short.film, short.py puts
# the cards and the letters over it, mix.py mixes film/short.sound. "mix" does the last two again without filming.
cd "$(dirname "$0")/.." || exit 1
work=film/out/short
mkdir -p "$work/mix"
if [ "$1" != mix ]; then
  rm -f "$work/failed"
  { ./wyoming --film film/short.film --upright --into "$work" 2> "$work/film.log" || touch "$work/failed"; } |
    ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -vf vflip \
      -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p "$work/picture.mp4" || exit 1
  [ -e "$work/failed" ] && { cat "$work/film.log"; exit 1; }
fi
echo "short 0 40000" > "$work/mix/shots.txt"
cp "$work/game.f32" "$work/mix/game.f32"
python3 film/mix.py film/short.sound "$work/mix" "$work/sound.wav" & mixing=$!
python3 film/short.py "$work/picture.mp4" "$work/cards.mp4" || exit 1
wait $mixing || exit 1
ffmpeg -v error -y -i "$work/cards.mp4" -i "$work/sound.wav" -c:v copy -c:a aac -b:a 192k \
  -movflags +faststart -shortest "$work/three-days-of-blood.mp4" && ls -lh "$work/three-days-of-blood.mp4"
