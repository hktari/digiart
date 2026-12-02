#!/usr/bin/env bash
# Build the full ep 3 draft: render the two editor compositions and join them.
#
#   ./build_full.sh            # renders, joins, masters -> ep03-full-draft-mastered.mp4 (+ 720p preview)
#   SKIP_RENDER=1 ./build_full.sh   # re-join and re-master existing renders
#
# Ep03 (clips 1 + 1b: Still Water, the jungle, ending on the leopard's roar and the fade to black) and
# Ep03Clips34 (clips 3 + 4: the temple, the window, the Sleeping Town, the Dreamers' room, ending on the
# theme and the end card) are rendered separately so each keeps its own ending design and stays editable
# in Studio. Ep03 already ends in 1 s of silent black; Clips34 opens with a 0.5 s fade from black.
# Renders run at --concurrency=4 (default concurrency saturates the machine while Studio is open).
# Output media is not in git (backed up to Drive by the nightly restic job).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
EDITOR="$HERE/../../../editor"
OUT="$HERE/out"
mkdir -p "$OUT"

if [[ "${SKIP_RENDER:-0}" != "1" ]]; then
  (cd "$EDITOR" && npx remotion render Ep03 "$OUT/ep03-part1.mp4" --concurrency=4)
  (cd "$EDITOR" && npx remotion render Ep03Clips34 "$OUT/ep03-part2.mp4" --concurrency=4)
fi

# 0.5 s fade in from black on part 2's picture (its first shot opens cold), then concat with re-encode
# so both halves share one stream layout
ffmpeg -hide_banner -loglevel error -y -i "$OUT/ep03-part1.mp4" -i "$OUT/ep03-part2.mp4" -filter_complex \
  "[1:v]fade=t=in:st=0:d=0.5[v1];[0:v][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 \
  "$OUT/ep03-full-draft.mp4"

"$EDITOR/scripts/master.sh" "$OUT/ep03-full-draft.mp4" "$HERE/ep03-full-draft-mastered.mp4"
ffmpeg -hide_banner -loglevel error -y -i "$HERE/ep03-full-draft-mastered.mp4" -vf scale=720:-2 \
  -c:v libx264 -crf 23 -c:a copy "$HERE/ep03-full-draft-preview-720p.mp4"
echo "wrote $HERE/ep03-full-draft-mastered.mp4 and the 720p preview"
