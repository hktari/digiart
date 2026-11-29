#!/usr/bin/env bash
# ./scripts/master.sh out/ep02.mp4 out/ep02-mastered.mp4
# The raw mix has a wide loudness range (quiet beds vs. loud spot sounds), so a dynamic loudnorm pass
# tames it first, as rough_cut.py did. Then the episode master: two-pass loudnorm to -14 LUFS / -1 dBTP.
set -euo pipefail
cd "$(dirname "$0")/.."
PRE="${2%.mp4}-pre.mp4"
ffmpeg -hide_banner -loglevel error -y -i "$1" -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 256k "$PRE"
../episodes/ep02/final/master.sh "$PRE" "$2"
rm -f "$PRE"
