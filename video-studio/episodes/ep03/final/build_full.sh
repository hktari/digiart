#!/usr/bin/env bash
# Build the full ep 3 draft: render the Ep03 composition (the whole episode) and master it.
#
#   ./build_full.sh                 # renders, masters -> ep03-full-draft-mastered.mp4 (+ 720p preview)
#   SKIP_RENDER=1 ./build_full.sh   # re-master the existing render
#
# Until 3 Dec the episode was two compositions (Ep03 + Ep03Clips34) joined here with ffmpeg; the leopard ending
# (shot 12 out point, exponential fade, 1 s silent black, the temple fading in) is now a `fadeout` transition
# inside Ep03. Renders run at --concurrency=4 (default concurrency saturates the machine while Studio is open).
# Output media is not in git (backed up to Drive by the nightly restic job).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
EDITOR="$HERE/../../../editor"
OUT="$HERE/out"
mkdir -p "$OUT"

if [[ "${SKIP_RENDER:-0}" != "1" ]]; then
  (cd "$EDITOR" && npx remotion render Ep03 "$OUT/ep03-full-draft.mp4" --concurrency=4)
fi

# Master: one fixed gain to -14 LUFS, then a peak limiter (-2 dBFS, so the AAC encode stays under -1 dBTP). Not the editor's master.sh: its first,
# dynamic loudnorm pass lifts quiet passages, which squashed ep 3's designed fades (the rise out of the black at
# 1:30 came up ~16 dB too early, 3 Dec). A fixed gain keeps every fade as mixed; only the loudest peaks are limited.
measure() { ffmpeg -hide_banner -nostats -i "$1" -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | awk '/ I:/{print $2}'; }
I_RAW=$(measure "$OUT/ep03-full-draft.mp4")
GAIN=$(python3 -c "print(-14.0 - float('$I_RAW'))")
lim() { ffmpeg -hide_banner -loglevel error -y -i "$OUT/ep03-full-draft.mp4" -c:v copy \
  -af "aresample=48000,volume=${1}dB,alimiter=limit=0.79:attack=2:release=80:level=false" -c:a aac -b:a 256k "$2"; }
lim "$GAIN" "$HERE/ep03-full-draft-mastered.mp4"
# the limiter takes a little loudness off the peaks: correct once
I1=$(measure "$HERE/ep03-full-draft-mastered.mp4")
GAIN=$(python3 -c "print($GAIN + (-14.0 - float('$I1')))")
lim "$GAIN" "$HERE/ep03-full-draft-mastered.mp4"
ffmpeg -hide_banner -nostats -i "$HERE/ep03-full-draft-mastered.mp4" -af ebur128=peak=true -f null - 2>&1 \
  | grep -A14 Summary | grep -E " I:| Peak:"
ffmpeg -hide_banner -loglevel error -y -i "$HERE/ep03-full-draft-mastered.mp4" -vf scale=720:-2 \
  -c:v libx264 -crf 23 -c:a copy "$HERE/ep03-full-draft-preview-720p.mp4"
echo "wrote $HERE/ep03-full-draft-mastered.mp4 and the 720p preview"
