"""Scritte, voci, suoni e musica. VOCI=<cartella v_*.wav> python monta.py <grezzo.mp4> <uscita.mp4>"""
import sys, json, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); MOT=os.path.join(D,'..','..','..','..'); E=os.path.join(MOT,'suoni/effetti'); VOCI=os.environ.get('VOCI','/tmp/voci'); W,H,FPS=1080,1920,30
V=json.load(open(D+'/voci.json')); J=json.load(open(D+'/tempi.json')); T,DUR,CIU=J['T'],J['DUR'],J['CIU']; N=int(DUR*FPS); FN=os.path.join(MOT,'video/public/fonts',os.environ.get('FONT','LilitaOne-Regular.ttf'))
if not os.path.exists(FN): FN=D+'/LilitaOne-Regular.ttf'
F=lambda s:ImageFont.truetype(FN,s); INK='#1B1A24'
COL={'N':'#FFFFFF','ni':'#FFD23C','ti':'#6FC3FF','dr':'#7BE58A'}; SPEC={'Verde!':'#4CCB5F','Giallo!':'#FFC928','rosso!':'#FF5A6A','blu!':'#4C9BFF','bianco.':'#FFFFFF'}
G=[]
for v in V:
    par=v['t'].split(); w=[T[v['k']]+x[0] for x in v['w']]; w=(w+[w[-1]]*9)[:len(par)]; g=[]
    for i,p in enumerate(par):
        g.append((p,w[i]))
        if len(g)==3 or p[-1] in '.!?,' or i==len(par)-1 or len(' '.join(x[0] for x in g))>14: G.append([g,v['chi'],None]); g=[]
    G[-1][2]=T[v['k']]+v['fine']+.25
for a,b in zip(G,G[1:]): a[2]=b[0][0][1] if a[2] is None else min(a[2],b[0][0][1])
def back(x): x=min(1,max(0,x)); return max(.01,1+2.7*(x-1)**3+1.7*(x-1)**2)
def sopra(im,t):
    for g,chi,fine in G:
        a=g[0][1]
        if a-.04<=t<fine and g[0][0]!='Etciù!':
            s=' '.join(p for p,_ in g); grande=len(g)==1 and chi!='N'; sz=170 if grande else 104; f=F(sz); d=ImageDraw.Draw(im); L=d.textlength(s,font=f)
            if L>920: f=F(int(sz*920/L)); L=d.textlength(s,font=f)
            q=Image.new('RGBA',(W,300)); e=ImageDraw.Draw(q); x=(W-L)/2
            for i,(p,z) in enumerate(g):
                on=t>=z-.03; e.text((x,150-(10 if on and (i==len(g)-1 or t<g[i+1][1]-.03) else 0)),p,font=f,fill=SPEC.get(p,COL[chi]) if on else COL[chi],anchor='lm',stroke_width=13,stroke_fill=INK); x+=e.textlength(p+' ',font=f)
            k=back((t-a+.05)/.16); q=q.resize((max(1,int(W*k)),max(1,int(300*k)))); X,Y=int((W-q.width)/2),int(1440-q.height/2); im.alpha_composite(q.crop((max(0,-X),0,min(q.width,W-X),q.height)),(max(0,X),Y)); break
    u=t-CIU
    if 0<=u<.75:
        k=back(u/.14)*(1 if u<.58 else 1-(u-.58)/.18); q=Image.new('RGBA',(1000,360)); e=ImageDraw.Draw(q); f=F(230); s='ETCIÙ!'; x=(1000-e.textlength(s,font=f))/2
        for c,k2 in zip(s,('#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0')): e.text((x,190),c,font=f,fill=k2,anchor='lm',stroke_width=18,stroke_fill=INK); x+=e.textlength(c,font=f)
        q=q.rotate(7,resample=Image.BICUBIC,expand=True); q=q.resize((max(1,int(q.width*k)),max(1,int(q.height*k)))); X,Y=int(W/2-q.width/2),int(400-q.height/2); im.alpha_composite(q.crop((max(0,-X),0,min(q.width,W-X),q.height)),(max(0,X),max(0,Y)))
    return im
def audio(out,mus):
    SR=48000; L=int(DUR*SR); leggi=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    voce=np.zeros(L); fx=np.zeros(L); C=json.load(open(os.path.join(MOT,'suoni/catalogo.json')))['effetti']
    def metti(b,a,t): i=max(0,int(t*SR)); a=a[:max(0,L-i)]; b[i:i+len(a)]+=a
    for v in V: a=leggi(f"{VOCI}/v_{v['k']}.wav"); r=np.sqrt((a[np.abs(a)>.01]**2).mean()); metti(voce,a*(.17/r),T[v['k']])
    def fxs(n,t,g): a=leggi(f'{E}/{n}.ogg'); metti(fx,a/max(.02,np.abs(a).max())*.8*10**(g/20),t-C[n].get('sincro',0))
    p=T; fxs('whoosh-slow-soft',1.9,-9); fxs('pop-medium-in',p['ni1']-.05,-12); fxs('shimmer-short-sparkle',p['ni1']+1.65,-11); fxs('move-spring',p['ti1']+.1,-14)
    for k,b in ((p['ni2'],p['ti2']),(p['ti2'],p['ni3']),(p['ni3'],p['a2']-.4)):
        fxs('whoosh-fast-soft',k-.08,-12); q=k+.15
        while q<b-.25: fxs('writing-scribble',q,-11); q+=.62
        fxs('notification-success-sparkle',b-.18,-13)
    fxs('pop-small-bubble',p['a2']+.95,-8); fxs('pop-small-bubble',p['a2']+2.55,-7); fxs('riser-1s-soft',p['dr1']-.5,-13); fxs('pop-large-out',p['dr1']-.42,-3); fxs('foley-paper-slide',p['dr1']-.42,-6); fxs('impact-medium-soft',p['dr1']+.12,-5); fxs('celebration-popper',p['dr1']+.2,-12)
    fxs('transform-inflate',p['dr2']+.35,-14); fxs('transform-inflate',p['dr2']+1.75,-12); fxs('riser-1s-strong',CIU-.12,-13); fxs('boom-hit-soft',CIU,-4); fxs('props-splash',CIU+.05,-5); fxs('celebration-confetti',CIU+.1,-8)
    for i in range(16): fxs(['pop-small-in','pop-medium-bubble','pop-small-bubble','pop-small-out'][i%4],CIU+.35+.075*i,-14)
    fxs('shimmer-long-sparkle',CIU+.9,-11); fxs('pop-medium-in',p['ni4']-.05,-12); fxs('sting-playful-short',p['ni4']+2.3,-13); fxs('move-spring',p['ti3']+.05,-12); fxs('whoosh-slow-medium',p['a5']+.15,-6); fxs('whoosh-medium-medium',p['a5']+2.2,-9); fxs('shimmer-long-bright',p['a5']+2.4,-12); fxs('notification-failure-pluck',p['a6']+1.4,-13); fxs('whoosh-medium-soft',p['a6']+1.7,-13); fxs('shimmer-short-soft',p['ti4']+1.45,-8); fxs('pop-small-bubble',p['ti4']+1.45,-9)
    m=leggi(mus)[:L]; m=np.pad(m,(0,L-len(m))); m=m/np.sqrt((m**2).mean())*.17; t=np.arange(L)/SR; att=np.convolve((np.abs(voce)>.02).astype(float),np.ones(9600)/9600,'same'); m*=10**((-9-2.5*np.clip(att*1.5,0,1))/20)*np.clip((DUR-t)/.35,0,1)
    x=np.tanh((voce+fx*.75+m)*1.05)*.93; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-ac','2',out],input=x.astype(np.float32).tobytes())
if __name__=='__main__':
    raw,out=sys.argv[1:3]; subprocess.run([sys.executable,D+'/musica.py','/tmp/musica.wav',str(DUR),str(CIU-.42),str(CIU+.05)],check=True); a=out+'.wav'; audio(a,'/tmp/musica.wav')
    p=subprocess.Popen(['ffmpeg','-v','error','-i',raw,'-vf',f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',a,'-c:v','libx264','-preset','medium','-b:v','11M','-maxrate','15M','-bufsize','22M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for f in range(N):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: print('finiti i fotogrammi a',f,'su',N); break
        q.stdin.write(sopra(Image.frombytes('RGB',(W,H),b).convert('RGBA'),f/FPS).convert('RGB').tobytes())
    q.stdin.close(); q.wait()
