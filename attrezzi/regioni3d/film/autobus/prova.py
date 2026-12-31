"""foglio di fotogrammi: python prova.py <quanti> [da a]"""
import subprocess,sys,json,os,glob
from PIL import Image,ImageDraw
Q=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(Q+'/tempi.json'))['DUR']; n=int(sys.argv[1]); a,b=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,D-.05); ts=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)==3 else [round(a+(b-a)*i/(n-1),2) for i in range(n)]
for f in glob.glob('/tmp/fo_*.jpg'): os.remove(f)
P=[subprocess.Popen([sys.executable,Q+'/film.py','foglio','216',','.join(map(str,ts[i::4]))],stdout=subprocess.DEVNULL,stderr=open(f'/tmp/fo_err{i}','w')) for i in range(4)]; [p.wait() for p in P]
for i in range(4): print(''.join(l for l in open(f'/tmp/fo_err{i}') if 'Error' in l or 'line ' in l)[-600:],end='')
C=8; S=Image.new('RGB',(C*220,-(-n//C)*388),'white'); d=ImageDraw.Draw(S)
for i,t in enumerate(ts):
    p=f'/tmp/fo_{t:05.2f}.jpg'
    if os.path.exists(p): S.paste(Image.open(p),(i%C*220,i//C*388)); d.text((i%C*220+4,i//C*388+4),str(t),fill='red')
S.save('/tmp/foglio.jpg',quality=90)
