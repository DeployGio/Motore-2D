"""python pf.py <storia> [da] [a] : 32 tempi distribuiti per foglio.sh"""
import json,sys; J=json.load(open(f'storie/{sys.argv[1]}-tempi.json')); a=float(sys.argv[2]) if len(sys.argv)>2 else 0; b=float(sys.argv[3]) if len(sys.argv)>3 else J['DUR']-.05; print(','.join('%.2f'%(a+(b-a)*i/31) for i in range(32)))
