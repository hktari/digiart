#!/usr/bin/env bash
# Link the (untracked) media into public/ so staticFile() can see it.
#   ./scripts/link-media.sh            # media from this checkout
#   ./scripts/link-media.sh <repo>     # media from another checkout, e.g. the main one from a worktree
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$(realpath "${1:-$(git rev-parse --show-toplevel)}")
mkdir -p public
ln -sfn "$ROOT/video-studio/episodes" public/episodes
ln -sfn "$ROOT/brand" public/brand
ls -la public
