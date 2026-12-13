#!/usr/bin/env bash
set -eu
dst="$(realpath "$1")"
cp scripts/anime/sanmai17/sync.json "$dst/sync.json"
python3 scripts/anime/sanmai12/score.py "$dst" --trial16
python3 scripts/anime/sanmai17/render17.py "$dst" srt
printf "file '%s.mp4'\n" intro market head carve grill ending > "$dst/list"
ffmpeg -y -v error -f concat -i "$dst/list" -i "$dst/sound.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -metadata title="煩悩クッキング 第4話 さとり猫の煩悩の三枚おろし" -metadata:s:a language=jpn "$dst/full.mp4"
python3 scripts/anime/qa/review.py "$dst/full.mp4" "$dst/cues.json" "$dst/review"
