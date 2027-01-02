"""Canzone in orizzontale: parole che si accendono, canzone ed effetti. python monta_canzone.py <storia> <canzone.mp3> <cartella scene> <uscita.mp4> [scena,scena: solo queste da rifare]   (circa 3 minuti)"""
# storie/<nome>-montaggio.json: parole colorate, effetti [nome, secondo, dB], volume
import sys,json,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ProcessPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); ST,CANZ,SCE,OUT=sys.argv[1:5]; J=json.load(open(f'{D}/storie/{ST}-tempi.json')); DUR=J['DUR']; I0=J.get('INIZIO',0); V='INIZIO' in J; W,H=(1080,1920) if V else (1920,1080); ST=J.get('BASE',ST); PAR=json.load(open(f'{D}/storie/{ST}-parole.json'));  # INIZIO = short verticale: pezzo della canzone BASE che parte da li'
PAR=[[[a-I0,p] for a,p in r] for r in PAR if r[0][0]>=I0 and r[0][0]<I0+DUR]; INK='#1B1A24'; SU=D+'/../../suoni/'
MO=json.load(open(f'{D}/storie/{ST}-montaggio.json')); SPEC=MO['parole']; FS=lambda k:ImageFont.truetype(D+'/LilitaOne-Regular.ttf',k); F0=FS(104 if V else 92)
def sopra(im,t):
    for i,r in enumerate(PAR):
        a=r[0][0]-.3; b=min(r[-1][0]+1.5,PAR[i+1][0][0]-.3 if i+1<len(PAR) else 1e9)
        if not a<=t<b: continue
        F=F0
        if V and (L:=F.getlength(' '.join(x[1] for x in r)))>W-150: F=FS(int(104*(W-150)/L))
        L=F.getlength(' '.join(x[1] for x in r)); q=Image.new('RGBA',(W,200)); e=ImageDraw.Draw(q); x=(W-L)/2
        for z,p in r:
            k=(t-z)/.28; on=k>=-.1; up=26*np.sin(np.clip(k,0,1)*np.pi); e.text((x,110-up),p,font=F,fill=SPEC.get(p,'#FFD52E') if on else '#FFFFFF',anchor='lm',stroke_width=13,stroke_fill=INK); x+=F.getlength(p+' ')
        o=min(1,(t-a)/.15); im.paste(q,(0,int((250 if V else H-215)+30*(1-o))),q.getchannel('A').point(lambda v:int(v*o))); break
    if t>DUR-.9 and not V: im=Image.blend(im,Image.new('RGB',(W,H),'#FFFDF6'),min(1,(t-DUR+.9)/.8))
    return im
def scena(s):
    n,a,b=s; i0=int(a*30+.5); N=int(b*30+.5)-i0; o=f'{SCE}/{n}-parole.mp4'; c=0
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f'{SCE}/{n}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','20','-maxrate','12M','-bufsize','20M','-pix_fmt','yuv420p','-threads','2',o],stdin=subprocess.PIPE)
    while len(d:=p.stdout.read(W*H*3))==W*H*3: q.stdin.write(sopra(Image.frombytes('RGB',(W,H),d),(i0+c)/30).tobytes()); c+=1
    q.stdin.close(); q.wait(); assert c==N,(n,c,N); return n,c
def audio(o):
    SR=48000; L=int(DUR*SR); le=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2); m=le(CANZ)[int(I0*SR):int(I0*SR)+L].astype(np.float64).copy(); C=json.load(open(SU+'catalogo.json'))['effetti']; t=np.arange(len(m))/SR; m*=np.clip((DUR-t)/(.35 if V else 1.2),0,1)[:,None]
    for n,a,g in [(n,a-I0,g) for n,a,g in MO['effetti'] if I0<=a<I0+DUR-.3]: x=le(f'{SU}effetti/{n}.ogg'); i=max(0,int((a-C[n].get('sincro',0))*SR)); x=x[:max(0,L-i)]; m[i:i+len(x)]+=x/np.abs(x).max()*.8*10**(g/20)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',f'volume={MO["volume"]}dB,alimiter=limit=.74:level=0','-c:a','pcm_s16le',o],input=m.astype(np.float32).tobytes(),check=True)
if __name__=='__main__':
    S=J['SCENE']; fa=sys.argv[5].split(',') if len(sys.argv)>5 else None
    with ProcessPoolExecutor(4) as x: f=x.submit(audio,f'/tmp/canz{I0}.wav'); print(list(x.map(scena,[s for s in S if not fa or s[0] in fa]))); f.result()
    open(f'/tmp/canz{I0}.txt','w').write(''.join(f"file '{SCE}/{s[0]}-parole.mp4'\n" for s in S)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'/tmp/canz{I0}.txt','-i',f'/tmp/canz{I0}.wav','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart','-t',str(DUR),OUT],check=True)
