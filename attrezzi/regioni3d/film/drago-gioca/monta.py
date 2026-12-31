"""Scritte, voci, suoni e musica. VOCI=<cartella v_*.wav> python monta.py <grezzo.mp4> <uscita.mp4>"""
import sys, json, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); MOT=os.path.join(D,'..','..','..','..'); E=os.path.join(MOT,'suoni/effetti'); VOCI=os.environ.get('VOCI','/tmp/voci'); W,H,FPS=1080,1920,30
V=json.load(open(D+'/voci.json')); J=json.load(open(D+'/tempi.json')); T,DUR,CIU=J['T'],J['DUR'],J['CIU']; N=int(DUR*FPS); FN=os.path.join(MOT,'video/public/fonts',os.environ.get('FONT','LilitaOne-Regular.ttf'))
if not os.path.exists(FN): FN=D+'/../drago-bianco/LilitaOne-Regular.ttf'
F=lambda s:ImageFont.truetype(FN,s); INK='#1B1A24'
ARC=('#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0'); COL={'co':'#FFFFFF','ca':'#FFFFFF','N':'#FFFFFF','ni':'#FFD23C','ti':'#6FC3FF','dr':'#7BE58A'}; SPEC={'Verde!':'#4CCB5F','Giallo!':'#FFC928','rosso!':'#FF5A6A','blu!':'#4C9BFF','bianco.':'#FFFFFF'}
G=[]
for v in sorted(V,key=lambda v:T[v['k']]):
    if not v['t']: continue
    par=v['t'].split(); w=[T[v['k']]+x[0] for x in v['w']]; w=(w+[w[-1]]*9)[:len(par)]; g=[]
    for i,p in enumerate(par):
        g.append((p,w[i]))
        if len(g)==3 or p[-1] in '.!?,' or i==len(par)-1 or len(' '.join(x[0] for x in g))>14: G.append([g,v['chi'],None]); g=[]
    G[-1][2]=T[v['k']]+v['fine']+.25
for a,b in zip(G,G[1:]): a[2]=b[0][0][1] if a[2] is None else min(a[2],b[0][0][1])
def back(x): x=min(1,max(0,x)); return max(.01,1+2.7*(x-1)**3+1.7*(x-1)**2)
def arco(e,x,y,p,f,sw,on=True):
    for i,c in enumerate(p): e.text((x,y),c,font=f,fill=ARC[i%6] if on else '#FFFFFF',anchor='lm',stroke_width=sw,stroke_fill=INK); x+=e.textlength(c,font=f)
def sopra(im,t):
    for g,chi,fine in G:
        a=g[0][1]
        if a-.04<=t<fine and 'Etciù' not in g[0][0]:
            s=' '.join(p for p,_ in g); grande=len(g)==1 and chi!='N'; sz=170 if grande else 104; f=F(sz); d=ImageDraw.Draw(im); L=d.textlength(s,font=f)
            if L>920: f=F(int(sz*920/L)); L=d.textlength(s,font=f)
            q=Image.new('RGBA',(W,300)); e=ImageDraw.Draw(q); x=(W-L)/2
            for i,(p,z) in enumerate(g):
                on=t>=z-.03; e.text((x,150-(10 if on and (i==len(g)-1 or t<g[i+1][1]-.03) else 0)),p,font=f,fill=SPEC.get(p,COL[chi]) if on else COL[chi],anchor='lm',stroke_width=13,stroke_fill=INK) if chi!='ca' else arco(e,x,150-(16 if on and (i==len(g)-1 or t<g[i+1][1]-.03) else 0),p,f,13,on); x+=e.textlength(p+' ',font=f)
            k=back((t-a+.05)/.16); q=q.resize((max(1,int(W*k)),max(1,int(300*k)))); X,Y=int((W-q.width)/2),int(1440-q.height/2); im.alpha_composite(q.crop((max(0,-X),0,min(q.width,W-X),q.height)),(max(0,X),Y)); break
    for n,(c,sz,dur,y) in enumerate(zip(CIU,(130,210,300),(.6,.8,1.35),(330,370,1330))):   # ETCIU' sempre piu' grande
        u=t-c
        if 0<=u<dur:
            k=back(u/.14)*(1 if u<dur-.17 else 1-(u-dur+.17)/.18); f=F(sz); s='ETCIÙ!' if n else 'etciù!'; q=Image.new('RGBA',(1080,440)); e=ImageDraw.Draw(q)
            L=e.textlength(s,font=f); f=F(int(sz*min(1,960/L))); arco(e,(1080-e.textlength(s,font=f))/2,220,s,f,18); q=q.rotate((-5,7,-4)[n]+(3*np.sin(u*40)*np.exp(-u*4) if n==2 else 0),resample=Image.BICUBIC); q=q.resize((max(1,int(q.width*k)),max(1,int(q.height*k)))); im.alpha_composite(q.crop((max(0,(q.width-W)//2),0,min(q.width,(q.width+W)//2),q.height)),(max(0,(W-q.width)//2),max(0,int(y-q.height/2))))
    for k0,fine in (('ni1',T['co1']-.05),('ti4',DUR-.05)):   # punto interrogativo mentre aspettano la risposta
        v=next(v for v in V if v['k']==k0); u=t-T[k0]-v['fine']-(.08 if k0=='ni1' else .28)
        if u>0 and t<fine: f=F(300); q=Image.new('RGBA',(400,440)); arco(ImageDraw.Draw(q),110,220,'?',f,20) if k0!='ni1' else ImageDraw.Draw(q).text((110,220),'?',font=f,fill='#4CCB5F',anchor='lm',stroke_width=20,stroke_fill=INK); q=q.rotate(8*np.sin(u*9),resample=Image.BICUBIC); k=back(u/.18); q=q.resize((max(1,int(400*k)),max(1,int(440*k)))); im.alpha_composite(q,(int(W/2-q.width/2),int((1440 if k0=='ni1' else 1690)-q.height/2)))
    return im
def audio(out,mus):
    SR=48000; L=int(DUR*SR); leggi=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    voce=np.zeros(L); fx=np.zeros(L); C=json.load(open(os.path.join(MOT,'suoni/catalogo.json')))['effetti']
    def metti(b,a,t): i=max(0,int(t*SR)); a=a[:max(0,L-i)]; b[i:i+len(a)]+=a
    for v in V: a=leggi(f"{VOCI}/v_{v['k']}.wav"); r=np.sqrt((a[np.abs(a)>.01]**2).mean()); metti(voce,a*(.17/r)*{'ri1':.6,'ri2':.75,'ri3':.6,'ui1':.8,'ui2':.8,'dr2':.75,'dr4':1.25}.get(v['k'],1),T[v['k']])
    def fxs(n,t,g): a=leggi(f'{E}/{n}.ogg'); metti(fx,a/max(.02,np.abs(a).max())*.8*10**(g/20),t-C[n].get('sincro',0))
    p=T; C1,C2,C3=CIU; fxs('whoosh-slow-soft',.75,-9); fxs('pop-medium-in',p['ni1']-.05,-10); fxs('shimmer-short-sparkle',p['ni1']+1.15,-13)
    for i in range(2): fxs('pop-small-in',p['ni1']+1.2+.42*i,-15)
    for k,b in ((p['co1'],p['ti1']),(p['ti1'],p['ni2']),(p['ni2'],p['ca1'])):
        fxs('whoosh-fast-soft',k-.06,-12); q=k+.12
        while q<b-.3: fxs('writing-scribble',q,-11); q+=.62
        fxs('notification-success-sparkle',b-.18,-13)
    w=next(v for v in V if v['k']=='ca1')['w'][4][0]; fxs('pop-small-bubble',p['ca1']+w,-9); fxs('pop-small-bubble',p['ca1']+w+.45,-8)
    fxs('pop-large-out',p['dr1']-.42,-3); fxs('foley-paper-slide',p['dr1']-.42,-6); fxs('impact-medium-soft',p['dr1']+.06,-5); fxs('celebration-popper',p['dr1']+.15,-12)
    for k,i0 in (('ui1',0),('ui2',0)): fxs('whoosh-medium-soft',p[k]+.25,-9); fxs('move-spring',p[k]+.72,-8); fxs('pop-medium-bubble',p[k]+1.14,-7)
    fxs('pop-medium-in',p['ni3']-.3,-13); fxs('move-spring',p['ni3']+1.0,-13); fxs('pop-small-out',p['ni3']+1.85,-11)
    fxs('pop-medium-out',C1,-6); fxs('props-splash',C1+.04,-13); fxs('shimmer-short-sparkle',C1+.25,-12)
    for i in range(3): fxs('move-spring',C1+.45+.5*i,-15)
    fxs('transform-inflate',p['dr3']+.3,-13); fxs('boom-hit-soft',C2,-6); fxs('props-splash',C2+.05,-6); fxs('celebration-confetti',C2+.1,-10)
    for i in range(12): fxs(['pop-small-in','pop-medium-bubble','pop-small-bubble','pop-small-out'][i%4],C2+.35+.075*i,-14)
    fxs('pop-medium-in',p['ni4']-.05,-12); fxs('sting-playful-short',p['ni4']+2.1,-14); fxs('whoosh-slow-medium',p['a2']-.05,-7)
    fxs('transform-inflate',p['dr4']+.35,-13); fxs('transform-inflate',p['dr4']+1.75,-10); fxs('riser-1s-strong',C3-.08,-10); fxs('impact-medium-soft',C3,-3); fxs('boom-hit-soft',C3,0); fxs('props-splash',C3+.05,-3); fxs('celebration-confetti',C3+.1,-6); fxs('whoosh-medium-medium',C3+.15,-6)
    for i in range(26): fxs(['pop-small-in','pop-medium-bubble','pop-small-bubble','pop-small-out'][i%4],C3+.4+.07*i,-13)
    fxs('shimmer-long-bright',C3+1.1,-9); fxs('whoosh-medium-soft',p['a3']-.1,-12); fxs('notification-failure-pluck',p['a3']+.9,-14); fxs('pop-small-bubble',p['ti4']+1.6,-9); fxs('shimmer-short-soft',p['ti4']+1.55,-10)
    m=leggi(mus)[:L]; m=np.pad(m,(0,L-len(m))); m=m/np.sqrt((m**2).mean())*.17; t=np.arange(L)/SR; att=np.convolve((np.abs(voce)>.02).astype(float),np.ones(9600)/9600,'same'); m*=10**((-9-2.5*np.clip(att*1.5,0,1))/20)*np.clip((DUR-t)/.35,0,1)
    x=np.tanh((voce+fx*.75+m)*1.05)*.93; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-ac','2',out],input=x.astype(np.float32).tobytes())
if __name__=='__main__':
    raw,out=sys.argv[1:3]; subprocess.run([sys.executable,D+'/musica.py','/tmp/musica.wav'],check=True); a=out+'.wav'; audio(a,'/tmp/musica.wav')
    p=subprocess.Popen(['ffmpeg','-v','error','-i',raw,'-vf',f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',a,'-c:v','libx264','-preset','medium','-b:v','11M','-maxrate','15M','-bufsize','22M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for f in range(N):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: print('finiti i fotogrammi a',f,'su',N); break
        q.stdin.write(sopra(Image.frombytes('RGB',(W,H),b).convert('RGBA'),f/FPS).convert('RGB').tobytes())
    q.stdin.close(); q.wait()
