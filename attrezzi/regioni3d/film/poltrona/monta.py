"""Poltrona: scritte, documenti, timbro FUORI, voce, suoni e musica sopra il render. VOCI=<cartella v_*.wav> python monta.py <grezzo.mp4> <pos.json> <uscita.mp4>"""
import sys, json, os, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); MOT=os.path.join(D,'..','..','..','..'); E=os.path.join(MOT,'suoni/effetti'); VOCI=os.environ.get('VOCI',D)
MUS=os.environ.get('MUSICA','/home/user/mappamondo/music/Energica-01-117bpm-Happy-Background-Music-Advertime-mp3.mp3')
V=json.load(open(D+'/voci.json')); TT=json.load(open(D+'/tempi.json')); T,DUR=TT['T'],TT['DUR']; W,H,FPS=1080,1920,30; N=int(DUR*FPS)
F=lambda n,s:ImageFont.truetype(os.path.join(MOT,'video/public/fonts',n),s); MO='Montserrat-ExtraBold.ttf'; AN='Anton.ttf'
COL={'N':'#FFFFFF','h':'#FFD42A','cam':'#8FD0FF','lom':'#9BE8A8','tos':'#FFB39C','mol':'#FFF08A','lig':'#7FE3F0','sar':'#8FE8D8'}
TC,ETA,TE,TD,TVIN=TT['TC'],TT['ETA'],TT['TE'],TT['TD'],TT['TVIN']; ORD=sorted(TC,key=lambda n:TC[n])
CREG={'Piemonte':'E8563F','Valle d\'Aosta':'8E6BE8','Liguria':'2FB5C9','Lombardia':'3FA85B','Trentino-Alto Adige':'F2A03D','Veneto':'D94F8A','Friuli-Venezia Giulia':'4C7DE0','Emilia-Romagna':'F4C83A','Marche':'5BBE8F','Toscana':'C9573A','Umbria':'7FB83C','Lazio':'9A5BD0','Campania':'3E9BE6','Abruzzo':'EE7F4B','Molise':'E8D24A','Puglia':'F0B26A','Basilicata':'57A38C','Calabria':'E2465C','Sicilia':'F5A623','Sardegna':'4FB7A5'}
CORTO={'Trentino-Alto Adige':'TRENTINO-A.A.','Friuli-Venezia Giulia':'FRIULI-V.G.','Emilia-Romagna':'EMILIA-ROMAGNA'}
def detto(k,p): return T[k][0]+[x for x in [v for v in V if v['k']==k][0]['w'] if x[2].startswith(p)][0][0]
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
    # in alto: titolo, poi quante sono ancora in gara; il documento della regione chiamata, col timbro FUORI
    if t<T['h1'][0]-.1:
        badge(im,(W/2,250),'UNA SOLA POLTRONA',back(t/.25),'#FFFFFF','#10182E',92); badge(im,(W/2,372),'PER LA PIÙ VECCHIA',back((t-.15)/.25),'#FF3B4E','#FFFFFF',92)
        if t>T['a2'][0]: badge(im,(W/2,520),'ETÀ MEDIA DI CHI CI ABITA',back((t-T['a2'][0])/.22),'#FFD42A','#10182E',62)
        if t>parola('a2',7)-.05: badge(im,(W/2,650),'E LA TUA?',back((t-parola('a2',7)+.05)/.22)*(1+.04*math.sin(t*14)),'#FFFFFF','#10182E',96)
    else:
        fuori=[n for n in ORD if t>=TE[n]]; r=20-len(fuori); ult=max((TE[n] for n in fuori),default=-9)
        if r>1 and t<T['h7'][0]-.1: badge(im,(W/2,150),f'IN GARA: {r}',(1+.18*max(0,1-(t-ult)/.25)),'#10182E','#FFFFFF',60)
        chi=[n for n in ORD if TC[n]<=t]
        if chi and not (T['a7'][0]-.1<t<detto('a8','Abruzzo')-.1) and t<T['h8'][0]-.1 and not (T['h7'][0]-.1<t<TC['Sardegna']):
            n=chi[-1]; i=len(chi); mostra=[n]+([chi[-2]] if i>1 and TC[n]-TC[chi[-2]]<.8 else []); fine=TC[ORD[i]]-.2 if i<20 else DUR
            if t<fine and (t-TC[n]<4.2 or n in ('Sardegna','Liguria')):
                mostra.sort(key=lambda m:P.get(m,(.5,.5))[0])
                for j,m in enumerate(mostra):
                    x=W/2 if len(mostra)==1 else W*(.27+.46*j); y=300; em=t-TC[m]; k=back(em/.22); nome=CORTO.get(m,m.upper()); uno=len(mostra)==1
                    sz=(96 if len(nome)<10 else 72) if uno else (58 if len(nome)<10 else 50)
                    badge(im,(x,y),nome,k,'#'+CREG[m],'#FFFFFF',sz)
                    if em>.3: badge(im,(x,y+(140 if uno else 105)),'ETÀ MEDIA '+str(ETA[m]).replace('.',','),back((em-.3)/.2),'#FFFFFF','#10182E',76 if uno else 46)
                    ef=t-TE[m]
                    if ef>0:
                        q=Image.new('RGBA',(520,200)); e_=ImageDraw.Draw(q); e_.rounded_rectangle((8,8,512,192),24,outline='#E01E37',width=16); e_.text((260,100),'FUORI',font=F(AN,130),fill='#E01E37',anchor='mm')
                        kk=(2.2-1.2*min(1,ef/.12)) * (1 if uno else .62); q=q.resize((max(2,int(520*kk)),max(2,int(200*kk))),Image.LANCZOS).rotate(-10,expand=True,resample=Image.BICUBIC); im.alpha_composite(q,(int(x-q.width/2),int(y+(70 if uno else 52)-q.height/2)))
                    elif m=='Liguria' and t>TVIN: badge(im,(x,y+290),'LA POLTRONA È SUA!',back((t-TVIN)/.25),'#FFD42A','#10182E',80)
    if T['a7'][0]<t<detto('a8','Abruzzo')-.15: badge(im,(W/2,330),'SIAMO A METÀ',back((t-T['a7'][0])/.25),'#FFD42A','#10182E',96)
    if T['h7'][0]<t<TC['Sardegna']-.2: badge(im,(W/2,300),'NE RESTANO 2',back((t-T['h7'][0])/.25)*(1+.04*math.sin(t*12)),'#FF3B4E','#FFFFFF',110)
    if parola('h8',2)<t<T['a14'][0]-.1: badge(im,(W/2,280),'CHI SI SIEDE',back((t-parola('h8',2))/.22),'#FFFFFF','#10182E',92); (badge(im,(W/2,400),'PAGA LA TORTA',back((t-parola('h8',5))/.22),'#FF3B4E','#FFFFFF',104) if t>parola('h8',5) else None)
    if t>T['a14'][0]: badge(im,(W/2,300),'E LA TUA?',back((t-T['a14'][0])/.25),'#FFD42A','#10182E',120); (badge(im,(W/2,450),'SCRIVILO NEI COMMENTI',back((t-parola('a14',8))/.25),'#FFFFFF','#10182E',62) if t>parola('a14',8) else None)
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
    L_=[('whoosh-slow-medium',.05,-12)]+[('pop-small-in',.6+i*.035,-19) for i in range(20)]+[('sting-playful-short',.5,-13),('impact-medium-firm',1.85,-11),('shimmer-short-sparkle',parola('a1',5),-13)]
    L_+=[('pop-small-bubble',TD+i*.03,-17) for i in range(20)]+[('transform-stretch',TD,-14),('notification-failure-wobble',T['lom1'][0]+.2,-14),('props-shop-bell',T['h1'][0],-13),('move-spring',T['h2'][0]+.15,-10),('impact-light-firm',T['h2'][0]+1.0,-12)]
    for i,n in enumerate(ORD):
        L_+=[('whoosh-fast-soft',TC[n]-.28,-15),('pop-medium-in',TC[n],-12),('data-number-land',TC[n]+.3,-15)]
        if TE[n]<DUR: L_+=[('mechanical-latch-heavy',TE[n],-9),('faller-1s-soft',TE[n]+.05,-16)]
    L_+=[('sting-bright-short',T['a7'][0],-13),('move-bounce',T['mol'][0],-11),('move-bounce',T['mol'][0]+.35,-11),('riser-2s-soft',T['h7'][0],-12),('riser-1s-strong',TVIN-1.0,-11),
      ('celebration-confetti',TVIN+.5,-8),('notification-success-fanfare',TVIN+.5,-10),('celebration-applause-small',TVIN+.9,-14),('notification-failure-deflate',parola('h8',5)+.3,-10),('swish-hard',T['lig2'][0]-.3,-11),('celebration-popper',T['a14'][0],-11)]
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
