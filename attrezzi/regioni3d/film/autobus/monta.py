"""Scritte, voci, suoni e musica. VOCI=<cartella v_*.wav> python monta.py <grezzo.mp4> <uscita.mp4>"""
import sys, json, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); MOT=os.path.join(D,'..','..','..','..'); E=os.path.join(MOT,'suoni/effetti'); VOCI=os.environ.get('VOCI','/tmp/voci'); W,H,FPS=1080,1920,30
V=json.load(open(D+'/voci.json')); J=json.load(open(D+'/tempi.json')); T,DUR,CIU=J['T'],J['DUR'],J['CIU']; T['ri1']=J['S_CA']-.1; N=int(DUR*FPS); FN=os.path.join(MOT,'video/public/fonts',os.environ.get('FONT','LilitaOne-Regular.ttf'))
if not os.path.exists(FN): FN=D+'/../drago-bianco/LilitaOne-Regular.ttf'
F=lambda s:ImageFont.truetype(FN,s); INK='#1B1A24'
ARC=('#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0'); COL={'co':'#FFFFFF','ca':'#FFFFFF','N':'#FFFFFF','ni':'#FFD23C','ti':'#6FC3FF','bu':'#FF8B80','ra':'#7BE58A','ma':'#FFA6CB','le':'#FFB04A','po':'#C9A2FF','el':'#7DB8FF','pu':'#FFE04D'}
SPEC={'rosso':'#FF4B4B','verde':'#4CCB5F','rosa':'#FF8FC0','arancione':'#FFA32E','viola':'#A46BF5','blu':'#4C9BFF','giallo':'#FFD52E','bianca':'#FFFFFF'}; ALTO={'pu1':1640,'le2':1640,'ti1':1690,'a12':1590,'bu3':1540}; NIENTE=('le1','ur1','ri1')
G=[]
for v in sorted(V,key=lambda v:T[v['k']]):
    if not v['t'] or v['k'] in NIENTE: continue
    par=v['t'].split(); w=[T[v['k']]+x[0] for x in v['w']]; w=(w+[w[-1]]*9)[:len(par)]; g=[]
    for i,p in enumerate(par):
        g.append((p.rstrip(','),w[i])); vir=p[-1]
        if i==len(par)-2 and len(par[-1])<=4 and vir not in '.!?,': continue   # mai l'ultima parolina da sola
        if len(g)==3 or vir in '.!?,' or i==len(par)-1 or len(' '.join(x[0] for x in g))>14: G.append([g,v['chi'],None,ALTO.get(v['k'],1440)]); g=[]
    G[-1][2]=min(T[v['k']]+v['fine']+.25,J['TAG']['pulcino'] if v['k']=='a9' else 1e9)
for a,b in zip(G,G[1:]): a[2]=b[0][0][1] if a[2] is None else min(a[2],b[0][0][1])
def back(x): x=min(1,max(0,x)); return max(.01,1+2.7*(x-1)**3+1.7*(x-1)**2)
def arco(e,x,y,p,f,sw,on=True):
    for i,c in enumerate(p): e.text((x,y),c,font=f,fill=ARC[i%6] if on else '#FFFFFF',anchor='lm',stroke_width=sw,stroke_fill=INK); x+=e.textlength(c,font=f)
def sopra(im,t):
    for g,chi,fine,alt in G:
        a=g[0][1]
        if a-.04<=t<fine:
            s=' '.join(p for p,_ in g); grande=len(g)==1 and chi!='N'; sz=170 if grande else 104; f=F(sz); d=ImageDraw.Draw(im); L=d.textlength(s,font=f)
            if L>920: f=F(int(sz*920/L)); L=d.textlength(s,font=f)
            q=Image.new('RGBA',(W,300)); e=ImageDraw.Draw(q); x=(W-L)/2
            for i,(p,z) in enumerate(g):
                on=t>=z-.03; e.text((x,150-(10 if on and (i==len(g)-1 or t<g[i+1][1]-.03) else 0)),p,font=f,fill=SPEC.get(p.strip('.!?,').lower(),COL[chi]) if on else COL[chi],anchor='lm',stroke_width=13,stroke_fill=INK) if chi!='ca' else arco(e,x,150-(16 if on and (i==len(g)-1 or t<g[i+1][1]-.03) else 0),p,f,13,on); x+=e.textlength(p+' ',font=f)
            k=back((t-a+.05)/.16); q=q.resize((max(1,int(W*k)),max(1,int(300*k)))); X,Y=int((W-q.width)/2),int(alt-q.height/2); im.alpha_composite(q.crop((max(0,-X),0,min(q.width,W-X),q.height)),(max(0,X),Y)); break
    for n,(c,sz,dur,y,s) in enumerate(((T['le1'],230,1.05,330,'ROAAAR!'),(CIU[1],230,.85,1500,'PATAPÙM!'),(CIU[2],300,.95,1480,'BUM!'))):
        u=t-c
        if 0<=u<dur:
            k=back(u/.14)*(1 if u<dur-.17 else 1-(u-dur+.17)/.18); f=F(sz); q=Image.new('RGBA',(1080,440)); e=ImageDraw.Draw(q)
            L=e.textlength(s,font=f); f=F(int(sz*min(1,960/L))); arco(e,(1080-e.textlength(s,font=f))/2,220,s,f,18); q=q.rotate((-5,7,-4)[n]+(3*np.sin(u*40)*np.exp(-u*4) if n==0 else 0),resample=Image.BICUBIC); q=q.resize((max(1,int(q.width*k)),max(1,int(q.height*k)))); im.alpha_composite(q.crop((max(0,(q.width-W)//2),0,min(q.width,(q.width+W)//2),q.height)),(max(0,(W-q.width)//2),max(0,int(y-q.height/2))))
    for k0,fine,y,c in (('ti1',DUR-.05,610,None),):   # punto interrogativo mentre aspettano la risposta
        v=next(v for v in V if v['k']==k0); u=t-T[k0]-v['fine']-(.28 if c else -.5)
        if u>0 and t<fine: f=F(300 if c else 520); q=Image.new('RGBA',(700,760)); L=f.getlength('?'); ImageDraw.Draw(q).text((350-L/2,380),'?',font=f,fill=c or ARC[int(u*5)%6],anchor='lm',stroke_width=20,stroke_fill=INK); q=q.rotate(8*np.sin(u*9),resample=Image.BICUBIC); k=back(u/.18); q=q.resize((max(1,int(700*k)),max(1,int(760*k)))); im.alpha_composite(q,(int(W/2-q.width/2),int(y-q.height/2)))
    return im
def audio(out,mus):
    SR=48000; L=int(DUR*SR); leggi=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    voce=np.zeros(L); fx=np.zeros(L); C=json.load(open(os.path.join(MOT,'suoni/catalogo.json')))['effetti']
    def metti(b,a,t): i=max(0,int(t*SR)); a=a[:max(0,L-i)]; b[i:i+len(a)]+=a
    for v in V: a=leggi(f"{VOCI}/v_{v['k']}.wav"); r=np.sqrt((a[np.abs(a)>.01]**2).mean()); metti(voce,a*(.17/r)*{'le1':1.15,'ur1':.6,'ri1':.6,'pu1':.95}.get(v['k'],1),T[v['k']])
    def fxs(n,t,g): a=leggi(f'{E}/{n}.ogg'); metti(fx,a/max(.02,np.abs(a).max())*.8*10**(g/20),t-C[n].get('sincro',0))
    p=T; _,C2,C3=CIU; POP,SALE,GIU,TAG=J['POP'],J['SALE'],J['GIU'],J['TAG']; pops=['pop-small-in','pop-medium-bubble','pop-small-bubble','pop-small-out']
    def scrive(a,b,g=-11):
        while a<b: fxs('writing-scribble',a,g); a+=.62
    def tromba(t0,g=.13):   # clacson: due note di trombetta, fatte col codice
        for d in (0,.33):
            t=np.arange(int(.24*SR))/SR; x=sum(np.tanh(2.2*np.sin(2*np.pi*f*t))*a for f,a in ((392,1),(494,.8)))*np.minimum(1,t/.012)*np.minimum(1,(.24-t)/.04); metti(fx,np.convolve(x,np.ones(6)/6,'same').astype(np.float32)*g,t0+d)
    fxs('whoosh-medium-soft',.05,-10); fxs('pop-medium-in',.5,-12); fxs('move-spring',.75,-15); fxs('whoosh-fast-soft',p['co1']-.06,-12); scrive(p['co1']+.12,p['co1']+1.3); fxs('notification-success-sparkle',p['co1']+1.4,-13)
    w=next(v for v in V if v['k']=='a2')['w'][3][0]; fxs('pop-small-bubble',p['a2']+w,-9); fxs('pop-small-bubble',p['a2']+w+.4,-8)
    fxs('pop-large-out',J['USC']+.02,-3); fxs('foley-paper-slide',J['USC'],-6); fxs('impact-medium-soft',J['USC']+.5,-4); tromba(p['bu1']+.08); [fxs('move-spring',p['bu1']+.96+.1+.14*i,-11) for i in (0,1)]; [fxs('pop-medium-bubble',p['bu1']+.96+.6+.14*i,-9) for i in (0,1)]
    for n in ('rana','maiale','leone','polpo','elefante','pulcino'):
        co=J['TC'][n]; q=POP[n]
        if n!='pulcino': fxs('whoosh-medium-medium',TAG[n]+.05,-9); fxs('foley-plastic-slide',TAG[n]+.25,-12); tromba(TAG[n]+.02,.05) if n!='rana' else None
        fxs('whoosh-fast-soft',co-.12,-13); scrive(co+.08,q-.2); fxs('pop-large-out',q,-4); fxs('celebration-popper',q+.04,-12); fxs('shimmer-short-sparkle',q+.1,-12)
        for i in range(8): fxs(pops[i%4],q+.35+.08*i,-17)
        if n not in ('elefante','pulcino'): fxs('move-spring',SALE[n],-8); fxs('whoosh-medium-soft',SALE[n]+.2,-10); fxs('pop-medium-bubble',GIU[n],-5); fxs('impact-light-soft',GIU[n],-5)
    fxs('bass-rumble-short',p['le1'],-8); fxs('whoosh-slow-medium',p['le1']+.05,-10)
    fxs('riser-1s-strong',C2-.05,-11); fxs('transform-stretch',SALE['elefante'],-11); fxs('boom-hit-soft',C2,0); fxs('impact-heavy-soft',C2,-3); fxs('move-spring',C2+.12,-6); fxs('notification-failure-wobble',p['a9']+1.3,-12); [fxs('foley-plastic-slide',p['a9']+.2+.4*i,-11) for i in range(3)]
    fxs('pop-small-in',p['pu1']-.05,-11); a=SALE['pulcino']; [fxs('move-bounce',a+x,-9) for x in (0,.34,.68)]; fxs('pop-small-bubble',GIU['pulcino'],-6); fxs('tone-ding-high',GIU['pulcino']+.04,-12); fxs('foley-wood-slide',C3-.33,-9)
    fxs('boom-hit-soft',C3,0); fxs('impact-medium-soft',C3,-3); fxs('celebration-confetti',C3+.05,-5); fxs('move-spring',C3+.15,-9); fxs('celebration-applause-small',C3+.35,-10)
    for i in range(20): fxs(pops[i%4],C3+.5+.07*i,-15)
    fxs('shimmer-long-bright',C3+.6,-12); fxs('whoosh-medium-medium',J['S_CA'],-10); tromba(J['S_CA']+.15); fxs('whoosh-medium-soft',J['S_FI'],-11); fxs('celebration-popper',J['S_FI']+.1,-9); fxs('celebration-confetti',J['S_FI']+.15,-8); fxs('celebration-applause-small',J['S_FI']+.2,-11); [fxs('pop-small-bubble',J['S_FI']+.4+.06*i,-14) for i in range(8)]; q=p['ti1']+next(v for v in V if v['k']=='ti1')['fine']; fxs('pop-medium-out',q-.45,-8); fxs('shimmer-short-soft',q,-10)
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
