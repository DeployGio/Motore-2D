#!/bin/bash
# render che non si perde se la macchina si riavvia: blocchi.sh <storia> <cartella> [scene separate da virgola da rifare]. Rilanciarlo riparte da dove era. ORIZ= davanti per il verticale.
cd "$(dirname "$0")"; st=$1; o=$2; mkdir -p $o/p; rm -f $o/p/*.lock $o/p/*.tmp.mp4; [ -n "$3" ] && for s in ${3//,/ }; do rm -f $o/p/$s-*.mp4 $o/$s.mp4; done
ORIZ=${ORIZ-1} node rendi.mjs $st tempi >/dev/null; for i in 1 2 3 4; do (for g in 1 2 3; do ORIZ=${ORIZ-1} node rendi.mjs $st blocchi $o $3 && break; done) & done; wait
python3 - $st $o <<'P'
import json,sys,glob,subprocess
st,o=sys.argv[1:]
for n,a,b in json.load(open(f'storie/{st}-tempi.json'))['SCENE']:
    L=sorted(glob.glob(f'{o}/p/{n}-*.mp4')); N=int(b*30+.5)-int(a*30+.5)
    if len(L)==-(-N//45): open(f'{o}/p/{n}.txt','w').write(''.join(f"file '{x}'\n" for x in L)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{o}/p/{n}.txt','-c','copy',f'{o}/{n}.mp4'],check=True); print('unita',n)
P
