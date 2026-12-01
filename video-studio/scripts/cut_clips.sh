#!/usr/bin/env bash
# Cut an episode into standalone clips from a cuts file.
#
#   video-studio/scripts/cut_clips.sh <episode.mp4> <cuts.txt> [out_dir]
#
# cuts.txt: one clip per line, '#' comments allowed:
#   <name> <in_s> <out_s|end> <video_fade_in_s> <audio_fade_in_s>
# A clip with an out point gets a 0.8 s video+audio fade-out.
# A clip that runs to 'end' keeps the episode's own ending (end card).
# Use 0 for no video fade-in.
set -euo pipefail
SRC=$1; CUTS=$2; OUT=${3:-$(dirname "$CUTS")}
FADE_OUT=0.8
ENC=(-c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart)
mkdir -p "$OUT"

grep -v '^\s*#' "$CUTS" | grep -v '^\s*$' | while read -r name in out vfi afi; do
  vf=(); af="afade=t=in:st=0:d=$afi"; dur=()
  [ "$vfi" != 0 ] && vf+=("fade=t=in:st=0:d=$vfi")
  if [ "$out" != end ]; then
    d=$(echo "$out - $in" | bc); fo=$(echo "$d - $FADE_OUT" | bc)
    dur=(-t "$d")
    vf+=("fade=t=out:st=$fo:d=$FADE_OUT")
    af="$af,afade=t=out:st=$fo:d=$FADE_OUT"
  fi
  vfargs=(); [ ${#vf[@]} -gt 0 ] && vfargs=(-vf "$(IFS=,; echo "${vf[*]}")")
  ffmpeg -v error -y -ss "$in" -i "$SRC" "${dur[@]}" "${vfargs[@]}" -af "$af" \
    "${ENC[@]}" "$OUT/$name.mp4" </dev/null
  echo "$OUT/$name.mp4  $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/$name.mp4") s"
done
