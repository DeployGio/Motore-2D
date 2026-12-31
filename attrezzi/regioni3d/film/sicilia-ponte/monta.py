"""Scritte, voce, suoni e musica sopra il render. python monta.py <video grezzo> <pos.json> <uscita.mp4> [--foglio]"""
import sys, json, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); MOT=os.path.join(D,'..','..','..','..'); E=os.path.join(MOT,'suoni/effetti'); VOCI=os.environ.get('VOCI',D)
MUS=os.environ.get('MUSICA','/home/user/mappamondo/music/In-the-Hall-of-the-Mountain-King.mp3')
V=json.load(open(D+'/voci.json')); TT=json.load(open(D+'/tempi.json')); T,DUR,BUM,FLASH=TT['T'],TT['DUR'],TT['BUM'],TT['FLASH']; W,H,FPS=1080,1920,30; N=int(DUR*FPS)
F=lambda n,s:ImageFont.truetype(os.path.join(MOT,'video/public/fonts',n),s); MO='Montserrat-ExtraBold.ttf'; AN='Anton.ttf'
COL={'N':'#FFFFFF','sic':'#FFB52E','cal':'#FF8A98','cam':'#8CCBFF','lom':'#7DE89A','fri':'#A9C2FF','sar':'#7FEBD8'}
def gruppi():
    G=[]
    for v in V:
        t0=T[v['k']][0]; par=v['t'].split(); w=v['w']; assert len(par)==len(w) or True; g=[]
        # le parole di edge non hanno punteggiatura: si riallineano al testo scritto
        tempi=[t0+x[0] for x in w]; tempi=(tempi+[tempi[-1]]*9)[:len(par)]
        for i,p in enumerate(par):
            g.append((p,tempi[i]))
            if len(g)==3 or p[-1] in '.!?' or i==len(par)-1 or len(' '.join(x[0] for x in g))>15: G.append([g,v['chi'],None]); g=[]
        G[-1][2]=T[v['k']][1]+.12
    for a,b in zip(G,G[1:]):
        if a[2] is None: a[2]=b[0][0][1]
    return G
GR=gruppi()
def testo(im,xy,s,f,c,bordo=12,anc='mm',rot=0,k=1):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=d.textbbox((0,0),s,font=f,stroke_width=bordo); q=Image.new('RGBA',(int(x1-x0)+20,int(y1-y0)+20)); ImageDraw.Draw(q).text((10-x0,10-y0),s,font=f,fill=c,stroke_width=bordo,stroke_fill='#10182E')
    if k!=1: q=q.resize((max(1,int(q.width*k)),max(1,int(q.height*k))))
    if rot: q=q.rotate(rot,expand=True,resample=Image.BICUBIC)
    im.alpha_composite(q,(max(0,int(xy[0]-q.width/2)),max(0,int(xy[1]-q.height/2)))) if xy[0]-q.width/2>=0 else im.alpha_composite(q.crop((int(q.width/2-xy[0]),0,q.width,q.height)),(0,int(xy[1]-q.height/2)))
def back(x): x=min(1,max(0,x)); return max(.01,1+2.7*(x-1)**3+1.7*(x-1)**2)
def sopra(im,t,P):
    for g,chi,fine in GR:
        a=g[0][1]
        if a-.04<=t<fine:
            f=F(MO,82 if chi=='N' else 92); s=' '.join(p for p,_ in g); d=ImageDraw.Draw(im); L=d.textlength(s,font=f)
            if L>960: f=F(MO,int(f.size*960/L)); L=d.textlength(s,font=f)
            x=(W-L)/2; y=1385; k=min(1,.8+(t-a+.04)*3)
            for i,(p,q) in enumerate(g):
                on=t>=q-.03 and (i==len(g)-1 or t<g[i+1][1]-.03); c=COL[chi] if chi!='N' else ('#FFD42A' if on else '#FFFFFF')
                d.text((x,y-(8 if on else 0)),p,font=f,fill=c,anchor='lm',stroke_width=11,stroke_fill='#10182E'); x+=d.textlength(p+' ',font=f)
            break
    via=T['a2'][0]+.9
    if T['a3'][0]-.05<t<BUM+.45:
        A4=T['a4']; Q=[(via,3.2),(T['a3'][0]+.3,3.05),(T['a3'][1],2.95),(A4[0]-.1,2.2),(A4[0]+.1,2.0),(A4[0]+(A4[1]-A4[0])*.6,1.0),(BUM,0)]   # il contatore dice gli stessi numeri della voce
        km=next((a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0]) for a,b in zip(Q,Q[1:]) if a[0]<=t<b[0]),3.2 if t<via else 0); d=ImageDraw.Draw(im); y=250
        d.rounded_rectangle((W/2-250,y-95,W/2+250,y+105),38,fill='#FFFFFF',outline='#10182E',width=9); d.text((W/2,y-55),'AL CONTATTO MANCANO',font=F(MO,32),fill='#5B6785',anchor='mm'); d.text((W/2,y+28),f'{km:.1f} KM'.replace('.',','),font=F(AN,104),fill='#E4393C' if km<1.2 else '#10182E',anchor='mm')
    u=t-BUM
    if 0<=u<.6: testo(im,(560,560),'BUM!',F(AN,300),'#FFD42A',20,rot=9,k=back(u/.16)*(1 if u<.45 else 1-(u-.45)/.16))
    ff=T['a9'][0]+1.75
    if ff<t<T['a10'][0]-.08:
        x,y=P['slo']; x=min(.8,max(.2,x))*W; y=max(230,y*H-330); k=back((t-ff)/.25); q=Image.new('RGBA',(470,150)); d=ImageDraw.Draw(q); d.rounded_rectangle((5,5,465,145),26,fill='#1F6FE0',outline='#FFFFFF',width=9); d.text((235,75),'SLOVENIA',font=F(MO,72),fill='white',anchor='mm'); q=q.resize((int(470*k)+1,int(150*k)+1)); im.alpha_composite(q,(int(x-q.width/2),int(y-q.height/2)))
    if FLASH+.15<t<T['a15'][0]+.3:
        x,y=P['sic']; r=T['a13'][0]
        for i in range(3):
            v=((t*.55+i/3)%1); q=Image.new('RGBA',(200,200)); ImageDraw.Draw(q).text((100,100),'Z',font=F(MO,int(60+70*v)),fill=(255,255,255,int(255*min(1,v*5)*(1-v))),anchor='mm',stroke_width=7,stroke_fill=(16,24,46,int(255*min(1,v*5)*(1-v)))); X=int(x*W-150-v*150+20*np.sin(v*9)-100); Y=int(y*H-120-v*320-100)
            if -190<X<W: im.alpha_composite(q.crop((max(0,-X),0,200,200)),(max(0,X),max(0,Y)))
        if t<T['a13'][0]+4.9 and t>r: testo(im,(W/2,240),'NELLA REALTÀ',F(MO,58),'#9FD0FF',9)
    if T['a14'][0]-.05<t<T['a15'][0]: testo(im,(W/2,265),"+1 MM ALL'ANNO",F(AN,120),'#FFD42A',14,k=back((t-T['a14'][0]+.05)/.22))
    if T['a13'][0]+1.5<t<T['a15'][0]+.1 and 'st1' in P:   # freccia che si allunga fra le due coste
        a,b=np.array(P['st1'])*(W,H),np.array(P['st2'])*(W,H); v=b-a; L=max(1,np.hypot(*v)); v/=L; o=np.array((-v[1],v[0])); d=ImageDraw.Draw(im)
        if L>60:
            for w,c in ((26,'#10182E'),(12,'#FFD42A')):
                d.line([tuple(a+v*26),tuple(b-v*26)],fill=c,width=w)
                for p,s in ((a,1),(b,-1)): e=(w-12)*.6; d.polygon([tuple(p-v*s*e),tuple(p+v*s*(40+e)+o*(26+e)),tuple(p+v*s*(40+e)-o*(26+e))],fill=c)
    a=max(0,1-abs(t-FLASH)/.2)
    if a: im.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(255*a))))
    return im
def audio(out):
    SR=48000; L=int(DUR*SR); 
    def leggi(p,gain=0,t0=0,durata=None): 
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); return (a[:int(durata*SR)] if durata else a)*10**(gain/20)
    voce=np.zeros(L); fx=np.zeros(L)
    def metti(b,a,t): i=max(0,int(t*SR)); a=a[:max(0,L-i)]; b[i:i+len(a)]+=a
    for v in V:
        a=leggi(f"{VOCI}/v_{v['k']}.wav"); r=np.sqrt((a[np.abs(a)>.01]**2).mean()); metti(voce,a*(.17/r),T[v['k']][0])
    C=json.load(open(os.path.join(MOT,'suoni/catalogo.json')))['effetti']; via=T['a2'][0]+.55
    for n,t,g in [('move-spring',.12,-9),('bass-rumble-medium',via-.35,-7),('pop-large-out',via+.05,-6),('whoosh-slow-hard',via+.55,-8),('props-splash',via+.12,-8),('notification-alert-soft',T['a3'][0]+.55,-13),('riser-1s-strong',BUM-.12,-9),
        ('boom-hit-strong',BUM,-1),('impact-heavy-hard',BUM+.01,-3),('props-splash',BUM+.12,-6),('whoosh-medium-medium',T['a6'][0]-.05,-11),('transform-morph',T['a6'][0]+.6,-13),('whoosh-fast-medium',T['a7'][0]-.05,-11),('whoosh-medium-soft',T['a8'][0]-.05,-9),('pop-medium-in',T['a8'][0]+.12,-9),('time-clock-fast',T['a8'][0]+.3,-12),
        ('whoosh-fast-hard',T['a9'][0]+1.1,-9),('move-bounce',T['a9'][0]+1.42,-8),('props-shop-bell',T['a9'][0]+1.8,-12),('whoosh-medium-medium',T['a10'][0]-.05,-11),('notification-success-sparkle',T['a10'][0]+.5,-12),('sting-playful-short',T['a11'][1]-.3,-11),('digital-power-up',T['sar'][1]-.3,-10),('whoosh-slow-hard',T['sar'][1]+.45,-6),
        ('shimmer-medium-soft',FLASH,-7),('writing-chalk-tick',T['a14'][0]+.1,-10),('shimmer-short-soft',T['a15'][0]+.7,-12)]:
        m=max(.02,np.abs(a:=leggi(f'{E}/{n}.ogg')).max()); metti(fx,a/m*.8*10**(g/20),t-C[n].get('sincro',0))
    for i in range(18): metti(fx,(a:=leggi(f"{E}/{['pop-small-in','pop-medium-in','pop-small-bubble','pop-small-out'][i%4]}.ogg"))/max(.02,np.abs(a).max())*.8*10**(-13/20),BUM+.08+.075*i)
    # la Sicilia che pesta i piedi all'inizio
    for i in range(1,9):
        t=.42*i-.17
        if t<via-.35: metti(fx,(a:=leggi(f'{E}/impact-heavy-hard.ogg'))/max(.02,np.abs(a).max())*.8*10**((-8 if (i-1)%3==0 else -15)/20),t-C['impact-heavy-hard'].get('sincro',0))
    # clacson sul raccordo (fatti col codice)
    for t,f,d in ((.35,410,.13),(.55,410,.2),(1.5,350,.32),(2.3,466,.12),(2.48,466,.16),(2.9,370,.3)):
        x=np.arange(int(d*SR))/SR; a=(np.sign(np.sin(2*np.pi*f*x))+np.sign(np.sin(2*np.pi*f*1.26*x)))*.035*np.minimum(1,np.minimum(x/.008,(d-x)/.02)); metti(fx,np.convolve(a,np.ones(9)/9,'same'),T['a7'][0]+t)
    m=leggi(MUS,0,float(os.environ.get('MUS0','62')),DUR+1)[:L]; m=m/np.sqrt((m**2).mean())*.17; t=np.arange(L)/SR
    att=np.convolve((np.abs(voce)>.02).astype(float),np.ones(9600)/9600,'same'); m*=10**((-9.5-3.5*np.clip(att*1.5,0,1))/20); m*=np.where((t>BUM-.3)&(t<BUM),0.05,1)*np.where(t>FLASH,.45,1)*np.clip((DUR-t)/.4,0,1)
    x=voce+fx*.8+m; x=np.tanh(x*1.05)*.93; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-ac','2',out],input=x.astype(np.float32).tobytes())
if __name__=='__main__':
    raw,pos,out=sys.argv[1:4]; P=json.load(open(pos)); a=out+'.wav'; audio(a)
    p=subprocess.Popen(['ffmpeg','-v','error','-i',raw,'-vf',f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',a,'-c:v','libx264','-preset','medium','-b:v','12M','-maxrate','16M','-bufsize','24M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for f in range(N):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: print('finiti i fotogrammi a',f,'su',N); break
        q.stdin.write(sopra(Image.frombytes('RGB',(W,H),b).convert('RGBA'),f/FPS,P[str(f)]).convert('RGB').tobytes())
    q.stdin.close(); q.wait()
