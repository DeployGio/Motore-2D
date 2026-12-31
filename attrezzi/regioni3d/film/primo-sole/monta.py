"""Scritte, orologio dell'alba, posizioni, voce, suoni e musica sopra il render. VOCI=<cartella v_*.wav> python monta.py <grezzo.mp4> <pos.json> <uscita.mp4>"""
import sys, json, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); MOT=os.path.join(D,'..','..','..','..'); E=os.path.join(MOT,'suoni/effetti'); VOCI=os.environ.get('VOCI',D)
MUS=os.environ.get('MUSICA','/home/user/mappamondo/music/Grieg-Morning-Mood.mp3')
V=json.load(open(D+'/voci.json')); TT=json.load(open(D+'/tempi.json')); T,DUR,SV,ORD,OR=TT['T'],TT['DUR'],TT['SV'],TT['ORD'],TT['OR']; W,H,FPS=1080,1920,30; N=int(DUR*FPS)
F=lambda n,s:ImageFont.truetype(os.path.join(MOT,'video/public/fonts',n),s); MO='Montserrat-ExtraBold.ttf'; AN='Anton.ttf'
COL={'N':'#FFFFFF','cal':'#FF8A98','cal2':'#FF8A98','pug':'#FFC27A','fri':'#A9C2FF','vda':'#D2B8FF'}
def orologio(t):
    for (a,x),(b,y) in zip(OR,OR[1:]):
        if a<=t<b: return x+(y-x)*(t-a)/(b-a)
    return OR[-1][1]
def gruppi():
    G=[]
    for v in V:
        t0=T[v['k']][0]; par=v['t'].split(); w=v['w']; g=[]
        tempi=[t0+x[0] for x in w]; tempi=(tempi+[tempi[-1]]*9)[:len(par)]
        for i,p in enumerate(par):
            g.append((p,tempi[i]))
            if len(g)==3 or p[-1] in '.!?,:' or i==len(par)-1 or len(' '.join(x[0] for x in g))>15: G.append([g,v['chi'],None]); g=[]
        G[-1][2]=T[v['k']][1]+.12
    for a,b in zip(G,G[1:]):
        if a[2] is None: a[2]=b[0][0][1]
    return G
GR=gruppi()
def back(x): x=min(1,max(0,x)); return max(.01,1+2.7*(x-1)**3+1.7*(x-1)**2)
def badge(im,xy,s,k,fondo,testo='#10182E',sz=78):
    f=F(AN,sz); d=ImageDraw.Draw(im); L=d.textlength(s,font=f); w,h=int(L+60),int(sz*1.35); q=Image.new('RGBA',(w+12,h+12)); e=ImageDraw.Draw(q)
    e.rounded_rectangle((6,6,w+6,h+6),h//2,fill=fondo,outline='#10182E',width=8); e.text(((w+12)/2,(h+12)/2+2),s,font=f,fill=testo,anchor='mm')
    q=q.resize((max(1,int(q.width*k)),max(1,int(q.height*k)))); x,y=int(xy[0]-q.width/2),int(xy[1]-q.height/2)
    if -q.width<x<W and -q.height<y<H: im.alpha_composite(q.crop((max(0,-x),max(0,-y),q.width,q.height)),(max(0,x),max(0,y)))
def sopra(im,t,P):
    d=ImageDraw.Draw(im)
    for g,chi,fine in GR:
        a=g[0][1]
        if a-.04<=t<fine:
            f=F(MO,82 if chi=='N' else 92); s=' '.join(p for p,_ in g); L=d.textlength(s,font=f)
            if L>960: f=F(MO,int(f.size*960/L)); L=d.textlength(s,font=f)
            x=(W-L)/2; y=1385
            for i,(p,q) in enumerate(g):
                on=t>=q-.03 and (i==len(g)-1 or t<g[i+1][1]-.03); c=COL[chi] if chi!='N' else ('#FFD42A' if on else '#FFFFFF')
                d.text((x,y-(8 if on else 0)),p,font=f,fill=c,anchor='lm',stroke_width=11,stroke_fill='#10182E'); x+=d.textlength(p+' ',font=f)
            break
    # orologio dell'alba
    m=orologio(t); hh,mm=7+int(m)//60,int(m)%60; y=250; k=back(t/.3)
    q=Image.new('RGBA',(540,230)); e=ImageDraw.Draw(q); e.rounded_rectangle((8,8,532,222),44,fill='#FFFFFF',outline='#10182E',width=10)
    e.text((270,58),'1 GENNAIO 2027 · ALBA',font=F(MO,30),fill='#5B6785',anchor='mm'); e.text((270,142),f'{hh:02d}:{mm:02d}',font=F(AN,118),fill='#E8762B',anchor='mm')
    q=q.resize((int(540*k)+1,int(230*k)+1)); im.alpha_composite(q,(int(W/2-q.width/2),int(y-q.height/2)))
    if T['a2'][0]<t<T['a4'][0]: d.text((W/2,1505),'orari veri dell\'alba nei capoluoghi',font=F(MO,34),fill='#FFFFFF',anchor='mm',stroke_width=6,stroke_fill='#10182E')
    # posizione in classifica sopra la faccia, quando il sole la sveglia
    for i,n in enumerate(ORD):
        e=t-SV[n]
        if n=="Valle d'Aosta": e=t-SV[n]
        if 0<=e<1.7 and n in P:
            x,y=min(W-90,max(90,P[n][0]*W)),max(440 if not (T['a7'][0]+1.6<t<T['a8'][0]) else 640,P[n][1]*H-150); k=back(e/.22)*(1 if e<1.45 else 1-(e-1.45)/.25)
            badge(im,(x,y),f'{i+1}°',k,'#FFD42A' if i==0 else '#FF5A5F' if i==19 else '#FFFFFF')
    if T['a9'][0]+4.6<t<T['cal2'][0]: badge(im,(W/2,520),"+1 ORA",back((t-T['a9'][0]-4.6)/.22),'#FF5A5F','#FFFFFF',110)
    if T['a7'][0]+1.6<t<T['a8'][0]-.1: badge(im,(W/2,520),"TRIESTE 12ª",back((t-T['a7'][0]-1.6)/.22),'#A9C2FF','#10182E',100)
    if T['pug'][1]-.2<t<T['a4'][0]+.3: badge(im,(W/2,520),"PIÙ A EST, MA PIÙ A NORD",back((t-T['pug'][1]+.2)/.22),'#FFFFFF','#10182E',62)
    if T['vda'][0]<t<T['a10'][0]+.2 and "Valle d'Aosta" in P:
        x,y=P["Valle d'Aosta"]
        for i in range(3):
            v=((t*.55+i/3)%1); q=Image.new('RGBA',(200,200)); ImageDraw.Draw(q).text((100,100),'Z',font=F(MO,int(60+70*v)),fill=(255,255,255,int(255*min(1,v*5)*(1-v))),anchor='mm',stroke_width=7,stroke_fill=(16,24,46,int(255*min(1,v*5)*(1-v)))); X=int(x*W+60+v*150); Y=int(y*H-140-v*300-100)
            if 0<X<W-200 and Y>0: im.alpha_composite(q,(X,Y))
    return im
def audio(out):
    SR=48000; L=int(DUR*SR)
    def leggi(p,gain=0,t0=0,durata=None):
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); return (a[:int(durata*SR)] if durata else a)*10**(gain/20)
    voce=np.zeros(L); fx=np.zeros(L)
    def metti(b,a,t): i=max(0,int(t*SR)); a=a[:max(0,L-i)]; b[i:i+len(a)]+=a
    for v in V:
        a=leggi(f"{VOCI}/v_{v['k']}.wav"); r=np.sqrt((a[np.abs(a)>.01]**2).mean()); metti(voce,a*(.17/r),T[v['k']][0])
    C=json.load(open(os.path.join(MOT,'suoni/catalogo.json')))['effetti']
    def fxs(n,t,g):
        a=leggi(f'{E}/{n}.ogg'); m=max(.02,np.abs(a).max()); metti(fx,a/m*.8*10**(g/20),t-C[n].get('sincro',0))
    for n,t,g in [('shimmer-long-soft',.1,-12),('time-clock',.2,-16),('celebration-popper',SV['Calabria']-.05,-9),('sting-bright-short',SV['Calabria'],-10),('whoosh-medium-soft',T['a3'][0]-.05,-11),
        ('sting-playful-short',T['pug'][0]+.1,-13),('whoosh-slow-medium',T['a4'][0]-.05,-11),('whoosh-medium-medium',T['a6'][0]-.05,-11),('whoosh-fast-medium',T['a7'][0]-.05,-11),('notification-success-chime',SV['Friuli-Venezia Giulia'],-11),
        ('whoosh-medium-soft',T['a8'][0]-.05,-11),('whoosh-fast-hard',T['a9'][0]+1.15,-10),('sting-minimal-short',T['a9'][0]+4.6,-10),('time-alarm',T['cal2'][0]-.05,-11),('whoosh-fast-medium',T['cal2'][0]-.08,-12),('whoosh-fast-soft',T['vda'][0]-.08,-13),('whoosh-slow-soft',T['a10'][0]-.05,-12)]:
        fxs(n,t,g)
    for i,n in enumerate(ORD):
        if n!="Valle d'Aosta": fxs(['pop-medium-in','pop-small-bubble','pop-large-in','pop-small-in'][i%4],SV[n]+.02,-12 if i else -9)
    m=leggi(MUS,0,float(os.environ.get('MUS0','0')),DUR+1)[:L]; m=m/np.sqrt((m**2).mean()+1e-9)*.17; t=np.arange(L)/SR
    att=np.convolve((np.abs(voce)>.02).astype(float),np.ones(9600)/9600,'same'); m*=10**((-8.5-3.5*np.clip(att*1.5,0,1))/20); m*=np.clip(t/.3,0,1)*np.clip((DUR-t)/.5,0,1)
    x=voce+fx*.8+m; x=np.tanh(x*1.05)*.93; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-ac','2',out],input=x.astype(np.float32).tobytes())
if __name__=='__main__':
    raw,pos,out=sys.argv[1:4]; P=json.load(open(pos)); a=out+'.wav'; audio(a)
    p=subprocess.Popen(['ffmpeg','-v','error','-i',raw,'-vf',f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',a,'-c:v','libx264','-preset','medium','-b:v','12M','-maxrate','16M','-bufsize','24M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for f in range(N):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: print('finiti i fotogrammi a',f,'su',N); break
        q.stdin.write(sopra(Image.frombytes('RGB',(W,H),b).convert('RGBA'),f/FPS,P.get(str(f),{})).convert('RGB').tobytes())
    q.stdin.close(); q.wait()
