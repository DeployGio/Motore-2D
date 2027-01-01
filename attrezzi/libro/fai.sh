#!/bin/bash
# video intero in circa 6 minuti: VOCI=<cartella> fai.sh <storia> <uscita.mp4>
cd "$(dirname "$0")"; node rendi.mjs $1 tempi >/dev/null; for k in 0 1 2 3; do node rendi.mjs $1 video /tmp/raw_$k.mp4 $k 4 & done; wait
${PY:-python3} monta.py $1 /tmp/raw_0.mp4,/tmp/raw_1.mp4,/tmp/raw_2.mp4,/tmp/raw_3.mp4 "$2"
