#!/usr/bin/env bash
# ./fetch.sh < "id url" lines  -> raw/<shot>.mp4, silent/<shot>.mp4, strips/<shot>.jpg
cd "$(dirname "$0")"
while read -r id url; do
  [[ -z "$url" ]] && continue
  shot=$(awk -v i="$id" '$2==i{print $1}' ids.txt); [[ -z "$shot" ]] && continue
  [[ -f "silent/$shot.mp4" ]] && continue
  curl -s -o "raw/$shot.mp4" "$url"
  ffmpeg -nostdin -loglevel error -y -i "raw/$shot.mp4" -an -c:v copy "silent/$shot.mp4"
  ffmpeg -nostdin -loglevel error -y -i "silent/$shot.mp4" -vf "fps=1,scale=180:-1,tile=8x1" -frames:v 1 "strips/$shot.jpg"
  echo "$shot ok"
done
