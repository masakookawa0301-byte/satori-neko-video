#!/usr/bin/env bash
set -eu
reels="$(realpath "$1")"
cp scripts/anime/sanmai15/sync.json "$reels/sync.json"
python3 scripts/anime/sanmai12/score.py "$reels" --trial15
printf "file '%s.mp4'\n" intro market cut grill ending > "$reels/list"
ffmpeg -y -v error -f concat -i "$reels/list" -i "$reels/sound.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$reels/full.mp4"
python3 scripts/anime/qa/review.py "$reels/full.mp4" "$reels/cues.json" "$reels/review"
