"""Canzone in orizzontale: parole che si accendono, canzone ed effetti. python monta_canzone.py <storia> <canzone.mp3> <cartella scene> <uscita.mp4> [scena,scena: solo queste da rifare]   (circa 3 minuti)"""
import sys,json,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ProcessPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); ST,CANZ,SCE,OUT=sys.argv[1:5]; W,H=1920,1080; J=json.load(open(f'{D}/storie/{ST}-tempi.json')); DUR=J['DUR']; PAR=json.load(open(f'{D}/storie/{ST}-parole.json')); INK='#1B1A24'; SU=D+'/../../suoni/'
SPEC={'colore!':'#FF5A6A','pastello':'#FF8F2E','leone':'#FFA631','arancione':'#FF8F2E','rosa':'#FF8FC0','bianco':'#FFFFFF','latte':'#FFFFFF','coniglietto':'#FF8FC0','coniglio,':'#FF8FC0','ROAR!':'#FF5A3C','pop':'#7CC9F7','pop!':'#FF8FC0','Magia,':'#C99BFF','magia,':'#FF8FC0','colori':'#7CE08A','vita':'#7CE08A'}; F=ImageFont.truetype(D+'/LilitaOne-Regular.ttf',92)
def sopra(im,t):
    for i,r in enumerate(PAR):
        a=r[0][0]-.3; b=min(r[-1][0]+1.5,PAR[i+1][0][0]-.3 if i+1<len(PAR) else 1e9)
        if not a<=t<b: continue
        L=F.getlength(' '.join(x[1] for x in r)); q=Image.new('RGBA',(W,200)); e=ImageDraw.Draw(q); x=(W-L)/2
        for z,p in r:
            k=(t-z)/.28; on=k>=-.1; up=26*np.sin(np.clip(k,0,1)*np.pi); e.text((x,110-up),p,font=F,fill=SPEC.get(p,'#FFD52E') if on else '#FFFFFF',anchor='lm',stroke_width=13,stroke_fill=INK); x+=F.getlength(p+' ')
        o=min(1,(t-a)/.15); im.paste(q,(0,int(H-215+30*(1-o))),q.getchannel('A').point(lambda v:int(v*o))); break
    if t>DUR-.9: im=Image.blend(im,Image.new('RGB',(W,H),'#FFFDF6'),min(1,(t-DUR+.9)/.8))
    return im
def scena(s):
    n,a,b=s; i0=int(a*30+.5); N=int(b*30+.5)-i0; o=f'{SCE}/{n}-parole.mp4'; c=0
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f'{SCE}/{n}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','20','-maxrate','12M','-bufsize','20M','-pix_fmt','yuv420p','-threads','2',o],stdin=subprocess.PIPE)
    while len(d:=p.stdout.read(W*H*3))==W*H*3: q.stdin.write(sopra(Image.frombytes('RGB',(W,H),d),(i0+c)/30).tobytes()); c+=1
    q.stdin.close(); q.wait(); assert c==N,(n,c,N); return n,c
FX=[('pop-medium-bubble',8.35,-12),('pop-small-bubble',8.6,-14),('whoosh-medium-soft',10.5,-13),('shimmer-short-sparkle',11.15,-12),('riser-1s-soft',36.2,-15),('pop-large-out',36.35,-5),('shimmer-long-bright',36.4,-9),('impact-light-soft',37.0,-7),('appear-poof',40.5,-5),('bass-rumble-short',42.1,-8),('move-spring',44.25,-10),('impact-medium-soft',44.95,-9),('bass-rumble-medium',46.05,-6),('whoosh-fast-soft',50.0,-13),('pop-small-out',52.85,-9),('move-spring',54.3,-12),('pop-large-out',70.35,-6),('shimmer-long-sparkle',70.4,-9),('appear-poof',74.5,-5),('pop-large-bubble',79.95,-4),('pop-medium-bubble',80.55,-4),('riser-2s-soft',110.3,-15),('pop-large-out',110.35,-5),('pop-medium-out',110.5,-6),('shimmer-long-bright',110.45,-9),('appear-poof',114.5,-5),('whoosh-medium-medium',118.3,-12),('impact-light-soft',119.0,-8),('celebration-confetti',126.2,-7),('celebration-popper',127.5,-9),('celebration-popper',129.5,-10),*[('foley-wood-touch' if i%2 else 'foley-plastic-touch',132.05+.26*i,-9) for i in range(6)],('celebration-applause-small',133.7,-10),('shimmer-short-soft',140.2,-10)]
def audio(o):
    SR=48000; L=int(DUR*SR); le=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2); m=le(CANZ)[:L].astype(np.float64).copy(); C=json.load(open(SU+'catalogo.json'))['effetti']; t=np.arange(len(m))/SR; m*=np.clip((DUR-t)/1.2,0,1)[:,None]
    for n,a,g in FX: x=le(f'{SU}effetti/{n}.ogg'); i=max(0,int((a-C[n].get('sincro',0))*SR)); x=x[:max(0,L-i)]; m[i:i+len(x)]+=x/np.abs(x).max()*.8*10**(g/20)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','volume=-2.6dB,alimiter=limit=.84:level=0','-c:a','pcm_s16le',o],input=m.astype(np.float32).tobytes(),check=True)
if __name__=='__main__':
    S=J['SCENE']; fa=sys.argv[5].split(',') if len(sys.argv)>5 else None
    with ProcessPoolExecutor(4) as x: f=x.submit(audio,'/tmp/canz.wav'); print(list(x.map(scena,[s for s in S if not fa or s[0] in fa]))); f.result()
    open('/tmp/canz.txt','w').write(''.join(f"file '{SCE}/{s[0]}-parole.mp4'\n" for s in S)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/canz.txt','-i','/tmp/canz.wav','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart','-t',str(DUR),OUT],check=True)
