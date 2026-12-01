#!/usr/bin/env bash
# Reproduce the Episode 1 clips. Cut points live in cuts.txt.
set -euo pipefail
cd "$(dirname "$0")"
../../scripts/cut_clips.sh episode_1.mp4 cuts.txt .
