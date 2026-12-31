"""Capodanno: scritte, orologio verso mezzanotte, nomi e tradizioni, voce, suoni e musica sopra il render. VOCI=<cartella v_*.wav> python monta.py <grezzo.mp4> <pos.json> <uscita.mp4>"""
import sys, json, os, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); MOT=os.path.join(D,'..','..','..','..'); E=os.path.join(MOT,'suoni/effetti'); VOCI=os.environ.get('VOCI',D)
MUS=os.environ.get('MUSICA','/home/user/mappamondo/music/Energica-08-129bpm-phokes144-Andrew-Haines-Bluenight-Equili.mp3')
V=json.load(open(D+'/voci.json')); TT=json.load(open(D+'/tempi.json')); T,DUR=TT['T'],TT['DUR']; W,H,FPS=1080,1920,30; N=int(DUR*FPS)
F=lambda n,s:ImageFont.truetype(os.path.join(MOT,'video/public/fonts',n),s); MO='Montserrat-ExtraBold.ttf'; AN='Anton.ttf'
COL={'N':'#FFFFFF','cam':'#8FD0FF','laz':'#D7B8FF','pie':'#FF9C8A','emi':'#FFE27A','vda':'#D2B8FF'}
ACC,MEZ=TT['ACC'],TT['MEZ']
def parola(k,i): return T[k][0]+[v for v in V if v['k']==k][0]['w'][i][0]
CT=[parola('a9',i) for i in range(3)]
def secondi(t):   # orologio: 23:59:27 all'inizio, :57 :58 :59 su tre due uno, 00:00 su buon anno
    if t<CT[0]: return 27+30*t/CT[0]
    P=[(CT[0],57),(CT[1],58),(CT[2],59),(MEZ,60)]
    for (a,x),(b,y) in zip(P,P[1:]):
        if a<=t<b: return x+(y-x)*(t-a)/(b-a)
    return 60
TAPPE=[('Campania','CAMPANIA','I BOTTI','#3E9BE6'),('Lazio','LAZIO','TUFFO NEL TEVERE','#9A5BD0'),('Piemonte','PIEMONTE','SPUMANTE','#E8563F'),('Emilia-Romagna','EMILIA','ZAMPONE E LENTICCHIE','#F4C83A'),
 ('Lombardia','LOMBARDIA','PANETTONE','#3FA85B'),('Trentino-Alto Adige','TRENTINO','FIACCOLATA','#F2A03D')]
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
    # orologio verso mezzanotte
    sx=secondi(t); k=back(t/.3); y=250; dopo=t>=MEZ
    q=Image.new('RGBA',(560,230)); e=ImageDraw.Draw(q); e.rounded_rectangle((8,8,552,222),44,fill='#FFD42A' if dopo else '#FFFFFF',outline='#10182E',width=10)
    e.text((280,58),'1 GENNAIO 2027' if dopo else '31 DICEMBRE 2026',font=F(MO,30),fill='#5B6785' if not dopo else '#10182E',anchor='mm')
    e.text((280,142),'00:00:00' if dopo else f'23:59:{int(sx):02d}',font=F(AN,112),fill='#E8762B' if not dopo and sx<57 else '#FF3B4E',anchor='mm')
    kk=k*(1+.12*max(0,1-(t-MEZ)/.25)*(t>MEZ))*(1+.06*max(0,1-((t-CT[0]) if CT[0]<t<MEZ else 9)%(CT[1]-CT[0])/.2))
    q=q.resize((int(560*kk)+1,int(230*kk)+1)); im.alpha_composite(q,(int(W/2-q.width/2),int(y-q.height/2)))
    # nome della regione e la sua tradizione
    for i,(n,nome,cosa,col) in enumerate(TAPPE):
        a=ACC[n]; fine=ACC[TAPPE[i+1][0]] if i+1<len(TAPPE) else T['a8'][0]
        if a<=t<fine-.15:
            e_=t-a; badge(im,(W/2,500),nome,back(e_/.22),col,'#FFFFFF',96); badge(im,(W/2,630),cosa,back((e_-.15)/.22),'#FFFFFF','#10182E',72)
    if T['a8'][0]<=t<T['a9'][0]-.1:
        e_=t-T['a8'][0]; badge(im,(W/2,500),"VALLE D'AOSTA",back(e_/.22),'#8E6BE8','#FFFFFF',88); badge(im,(W/2,620),'DORME',back((e_-.15)/.22),'#FFFFFF','#10182E',72)
    for i,c in enumerate(CT):
        if c<=t<(CT[i+1] if i<2 else MEZ): badge(im,(W/2,820),['3','2','1'][i],back((t-c)/.15),'#FFFFFF','#FF3B4E',200)
    if MEZ<=t<T['a10'][0]+.2: badge(im,(W/2,620),'BUON 2027!',back((t-MEZ)/.25)*(1+.04*math.sin(t*12)),'#FF3B4E','#FFFFFF',130)
    if T['vda'][0]-.6<t<T['a9'][0] and "Valle d'Aosta" in P:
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
    bs=parola('a2',2); tb=parola('cam',4); ts=parola('a4',2); tt=parola('a3',6)
    L_=[('time-clock',.05,-14),('celebration-fireworks',.5,-14),('celebration-fireworks',1.6,-17)]
    L_+=[('appear-materialise',ACC[n]-.03,-13) for n in ACC]+[('pop-large-in',ACC[n]+.05,-12) for n in ACC]
    L_+=[('celebration-fireworks',bs+.3,-9),('celebration-fireworks',bs+1.1,-11),('celebration-fireworks',bs+2.0,-11)]+[('boom-hit-soft',bs+i*.56,-8) for i in range(6)]
    L_+=[('whoosh-fast-medium',tb+j*.28,-13) for j in range(4)]+[('props-splash',tb+j*.28+1.0,-11) for j in range(4)]
    L_+=[('whoosh-medium-medium',tt,-11),('props-splash',tt+.95,-6),('props-splash',tt+1.05,-9),('celebration-popper',ts,-7),('notification-success-sparkle',ts+.3,-14),('money-coins-pour',parola('a5',8),-10),('money-coin-spin',parola('a5',8)+.3,-14)]
    L_+=[('shimmer-medium-sparkle',ACC['Trentino-Alto Adige'],-13)]+[('whoosh-medium-soft',c[0],-12) for c in [(T['a3'][0]-.2,),(T['a4'][0]-.2,),(T['a5'][0]-.2,),(T['a6'][0]-.2,),(T['a7'][0]-.2,),(T['a8'][0]-.2,)]]
    L_+=[('tone-step-%d'%(i+1),c,-10) for i,c in enumerate(CT)]+[('riser-2s-soft',CT[0]-1.2,-14),('celebration-fireworks',MEZ-.2,-6),('celebration-fireworks',MEZ+.6,-9),('celebration-fireworks',MEZ+1.5,-10),('celebration-fireworks',MEZ+2.6,-11),('celebration-applause-big',MEZ,-12),('celebration-confetti',MEZ,-11),('boom-drop-strong',MEZ,-8)]
    for n,t,g in L_: fxs(n,t,g)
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
