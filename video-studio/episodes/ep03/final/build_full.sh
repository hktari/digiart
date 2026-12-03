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

"$EDITOR/scripts/master.sh" "$OUT/ep03-full-draft.mp4" "$HERE/ep03-full-draft-mastered.mp4"
ffmpeg -hide_banner -loglevel error -y -i "$HERE/ep03-full-draft-mastered.mp4" -vf scale=720:-2 \
  -c:v libx264 -crf 23 -c:a copy "$HERE/ep03-full-draft-preview-720p.mp4"
echo "wrote $HERE/ep03-full-draft-mastered.mp4 and the 720p preview"
