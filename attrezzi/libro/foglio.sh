#!/bin/bash
# foglio di prova: foglio.sh <storia> t,t,t...   -> /tmp/libro.jpg (4 processi)
cd "$(dirname "$0")"; rm -rf /tmp/libro_f; IFS=, read -ra L <<< "$2"; for i in 0 1 2 3; do q=""; for ((j=i;j<${#L[@]};j+=4)); do q="$q,${L[j]}"; done; [ -n "$q" ] && timeout 100 node rendi.mjs "$1" foglio /tmp/libro_f "${q:1}" & done; wait
ffmpeg -v error -y -pattern_type glob -i '/tmp/libro_f/*.jpg' -vf scale=270:-1,tile=8x4 -frames:v 1 /tmp/libro.jpg
