#!/bin/bash
# tutte le scene (o solo quelle dette) in file separati: scene.sh <storia> <cartella> [nome nome ...]   4 alla volta
cd "$(dirname "$0")"; st=$1; out=$2; shift 2; mkdir -p "$out"; ORIZ=1 node rendi.mjs $st tempi >/dev/null; [ $# = 0 ] && set -- $(python3 -c "import json;print(*[s[0] for s in json.load(open('storie/$st-tempi.json'))['SCENE']])")
printf '%s\n' "$@" | ORIZ=1 xargs -P4 -I{} node rendi.mjs $st scene "$out" {}
