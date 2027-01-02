"""Compleanno: scritte, posti ed età, voce, suoni e musica sopra il render. VOCI=<cartella v_*.wav> python monta.py <grezzo.mp4> <pos.json> <uscita.mp4>"""
import sys, json, os, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); MOT=os.path.join(D,'..','..','..','..'); E=os.path.join(MOT,'suoni/effetti'); VOCI=os.environ.get('VOCI',D)
MUS=os.environ.get('MUSICA','/home/user/mappamondo/music/Energica-01-117bpm-Happy-Background-Music-Advertime-mp3.mp3')
V=json.load(open(D+'/voci.json')); TT=json.load(open(D+'/tempi.json')); T,DUR=TT['T'],TT['DUR']; W,H,FPS=1080,1920,30; N=int(DUR*FPS)
F=lambda n,s:ImageFont.truetype(os.path.join(MOT,'video/public/fonts',n),s); MO='Montserrat-ExtraBold.ttf'; AN='Anton.ttf'
COL={'N':'#FFFFFF','cam':'#8FD0FF','lom':'#9BE8A8','tos':'#FFB39C','mol':'#FFF08A','lig':'#7FE3F0'}
TC,ETA=TT['TC'],TT['ETA']; ORD=sorted(TC,key=lambda n:TC[n])
CREG={'Piemonte':'E8563F','Valle d\'Aosta':'8E6BE8','Liguria':'2FB5C9','Lombardia':'3FA85B','Trentino-Alto Adige':'F2A03D','Veneto':'D94F8A','Friuli-Venezia Giulia':'4C7DE0','Emilia-Romagna':'F4C83A','Marche':'5BBE8F','Toscana':'C9573A','Umbria':'7FB83C','Lazio':'9A5BD0','Campania':'3E9BE6','Abruzzo':'EE7F4B','Molise':'E8D24A','Puglia':'F0B26A','Basilicata':'57A38C','Calabria':'E2465C','Sicilia':'F5A623','Sardegna':'4FB7A5'}
CORTO={'Trentino-Alto Adige':'TRENTINO-A.A.','Friuli-Venezia Giulia':'FRIULI-V.G.','Emilia-Romagna':'EMILIA-ROMAGNA'}
def parola(k,i): return T[k][0]+[v for v in V if v['k']==k][0]['w'][i][0]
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
    # in alto: titolo, poi quante ne restano; sopra la regione chiamata: posto, nome, età
    if t<TC['Campania']-.9:
        badge(im,(W/2,250),'CHI È LA PIÙ',back(t/.25),'#FFFFFF','#10182E',84); badge(im,(W/2,372),"VECCHIA D'ITALIA?",back((t-.15)/.25),'#FF3B4E','#FFFFFF',92)
        if t>parola('a1',18)-.05: badge(im,(W/2,520),'E LA TUA?',back((t-parola('a1',18)+.05)/.22)*(1+.04*math.sin(t*14)),'#FFD42A','#10182E',96)
    else:
        fatte=[n for n in ORD if t>=TC[n]]; r=20-len(fatte)
        if r>1 and not (T['a9'][0]-.1<t<TC['Sardegna']): badge(im,(W/2,150),f'NE RESTANO {r}',back((t-TC['Campania']+.9)/.25)*(1+.18*max(0,1-(t-TC[fatte[-1]])/.25) if fatte else 1),'#10182E','#FFFFFF',60)
        if fatte:
            n=fatte[-1]; i=len(fatte); e_=t-TC[n]; ultimo=n==ORD[-1]; fine=(TC[ORD[i]]-.25 if i<20 else DUR)
            # le coppie restano insieme: se la precedente è stata chiamata meno di 1,2 s fa, si vedono tutte e due
            mostra=[n]+([fatte[-2]] if i>1 and TC[n]-TC[fatte[-2]]<1.3 and ETA[fatte[-2]]>=ETA[n]-.11 else [])
            if t<min(fine,T['a12'][0]-.1) and (e_<3.2 or ultimo) and not (T['a5'][0]-.1<t<T['a6'][0]-.1) and not (T['a9'][0]-.1<t<TC['Sardegna']):
                for j,m in enumerate(reversed(mostra)):
                    x,y=P.get(m,(.5,.5)); x=min(W-250,max(250,x*W)); y=min(1180,max(420,(1-y)*H-330)); em=t-TC[m]; k=back(em/.22)
                    if len(mostra)==2: x=W*(.27 if P.get(mostra[1],(0,0))[0]<P.get(mostra[0],(1,0))[0] and m==mostra[1] or (P.get(mostra[1],(0,0))[0]>=P.get(mostra[0],(1,0))[0] and m==mostra[0]) else .73)
                    pos=21-(ORD.index(m)+1); nome=CORTO.get(m,m.upper()); sz=78 if len(nome)<10 else 58
                    if len(mostra)==2: sz=min(sz,62)
                    badge(im,(x,y),f'{pos}ª {nome}',k,'#'+CREG[m],'#FFFFFF',sz)
                    if em>.3: badge(im,(x,y+118),(str(ETA[m]).replace('.',',')+' ANNI'),back((em-.3)/.2),'#FFD42A' if ultimo and m==n else '#FFFFFF','#10182E',72 if len(mostra)==1 else 62)
    if T['a5'][0]<t<T['a6'][0]-.15: badge(im,(W/2,330),'SIAMO A METÀ',back((t-T['a5'][0])/.25),'#FFD42A','#10182E',96)
    if T['a9'][0]<t<TC['Sardegna']-.2: badge(im,(W/2,330),'NE RESTANO 2',back((t-T['a9'][0])/.25)*(1+.04*math.sin(t*12)),'#FF3B4E','#FFFFFF',110)
    if t>TC['Liguria']+.1 and t<T['a12'][0]: badge(im,(W/2,170),'LA PIÙ VECCHIA',back((t-TC['Liguria']-.1)/.25),'#FFD42A','#10182E',84)
    if t>T['a12'][0]: badge(im,(W/2,300),'E LA TUA?',back((t-T['a12'][0])/.25),'#FFD42A','#10182E',120); (badge(im,(W/2,450),'SCRIVILO NEI COMMENTI',back((t-parola('a12',8))/.25),'#FFFFFF','#10182E',62) if t>parola('a12',8) else None)
    f_=F(AN,28); d.text((W-36,H-36),'ETÀ MEDIA DELLA POPOLAZIONE · ISTAT, 1° GENNAIO 2026',font=f_,fill='#FFFFFF',anchor='rs',stroke_width=4,stroke_fill='#10182E')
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
    L_=[('whoosh-slow-medium',.05,-12)]+[('pop-small-in',.6+i*.035,-19) for i in range(20)]+[('sting-playful-short',.5,-13),('impact-medium-firm',1.85,-11),('celebration-popper',1.3,-12)]
    for i,n in enumerate(ORD):
        L_+=[('whoosh-fast-soft',TC[n]-.28,-15),('swish-soft',TC[n]+.1,-13),('pop-medium-in',TC[n]+.34,-11),(f'tone-step-{1+i%5}',TC[n]+.34,-16)]
    L_+=[('notification-failure-wobble',T['lom'][0]+.4,-13),('move-bounce',T['mol'][0],-11),('move-bounce',T['mol'][0]+.35,-11),('sting-bright-short',T['a5'][0],-13),('riser-2s-soft',T['a9'][0]+1.8,-12),('riser-1s-strong',TC['Liguria']-1.1,-11),
      ('celebration-confetti',TC['Liguria']+.3,-8),('notification-success-fanfare',TC['Liguria']+.3,-10),('celebration-applause-small',TC['Liguria']+.8,-14),('notification-failure-deflate',T['lig'][0]+1.4,-12),('swish-hard',T['lig'][1]+.2,-11),('celebration-popper',T['a12'][0],-11)]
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
