#!/bin/sh
# record.sh [OUT.mp4]: the game plays film/wyoming.film, ffmpeg writes it down, then the sound is mixed.
# It needs ffmpeg with libx264, and python3 with numpy. "mix" as the second word mixes the sound again without filming.
cd "$(dirname "$0")/.." || exit 1
out=${1:-film/out/wyoming-space-station.mp4}
work=film/out
mkdir -p "$work"
if [ "$2" != mix ]; then
  rm -f "$work/failed"
  { /usr/bin/time -l ./wyoming --film film/wyoming.film --into "$work" 2> "$work/film.log" || touch "$work/failed"; } |
    ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -vf vflip \
      -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p "$work/picture.mp4" || exit 1
  grep -E 'film:|real|maximum resident' "$work/film.log"
  [ -e "$work/failed" ] && { cat "$work/film.log"; exit 1; }
fi
python3 film/mix.py film/wyoming.sound "$work" "$work/sound.wav" || exit 1
ffmpeg -v error -y -i "$work/picture.mp4" -i "$work/sound.wav" -c:v copy -c:a aac -b:a 192k \
  -movflags +faststart -shortest "$out" && ls -lh "$out"
