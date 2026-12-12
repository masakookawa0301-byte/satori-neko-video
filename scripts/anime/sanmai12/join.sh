#!/usr/bin/env bash
# Run at repo root. Argument 1 is a directory with the five silent reels.
set -eu
reels="$(realpath "$1")"
python3 scripts/anime/sanmai12/score.py "$reels"
printf "file '%s.mp4'\n" intro market cut grill ending > "$reels/list"
ffmpeg -y -v error -f concat -i "$reels/list" -i "$reels/sound.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$reels/full.mp4"
