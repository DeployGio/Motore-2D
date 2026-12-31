"""Voci, versi e canzoncina. VOCI=<cartella> python voci.py   (serve pyworld: le voci "cantate" sono parole Edge portate sulle note)"""
import certifi, os
if os.path.exists('/root/.ccr/ca-bundle.crt'): certifi.where=lambda:'/root/.ccr/ca-bundle.crt'   # solo nel cloud di Claude
import asyncio, edge_tts, json, subprocess, wave, numpy as np, pyworld as pw
OUT=os.environ.get('VOCI','.'); SR=48000; Q=os.path.dirname(os.path.abspath(__file__)); BPM=116; B=60/BPM
N=('it-IT-IsabellaNeural','+4%','+6Hz'); NI=('it-IT-ElsaNeural','+10%','+42Hz'); TI=('it-IT-ElsaNeural','+6%','+12Hz'); BU=('it-IT-DiegoNeural','+6%','+14Hz'); GI='it-IT-GiuseppeMultilingualNeural'
RA=('it-IT-DiegoNeural','+0%','+40Hz'); MA=('it-IT-IsabellaNeural','+6%','+48Hz'); PO=('it-IT-IsabellaNeural','+14%','+24Hz'); EL=(GI,'-14%','-16Hz'); PU=('it-IT-ElsaNeural','+0%','+70Hz'); LE=(GI,'-6%','+0Hz')
L=[('a1',N,"C'è un autobus da colorare!"),('co1',(NI,TI),'Rosso!'),('bu1',BU,'Bip bip! Chi sale?'),('ni2',NI,'La rana!'),('ti1',TI,'Di che colore è?'),('co2',(NI,TI),'Verde!'),('ra1',RA,'Cra cra!'),
('bu2',BU,'Chi sale?'),('ti2',TI,'Il maialino!'),('co3',(NI,TI),'Rosa!'),('ma1',MA,'Oink oink!'),('bu3',BU,'Chi sale?'),('ni3',NI,'Il leone!'),('co4',(NI,TI),'Arancione!'),('bu4',BU,'Chi sale?'),('ti3',TI,'Il polpo!'),('co5',(NI,TI),'Viola!'),('po1',PO,'Ciao, ciao, ciao, ciao!'),
('ni4',NI,"L'elefante!"),('co6',(NI,TI),'Blu!'),('el1',EL,'Arrivo!'),('bu5',BU,'Aiuto!'),('a2',N,"L'autobus non parte più!"),('pu1',PU,'Provo io?'),('ti4',TI,'Di che colore è?'),('co7',(NI,TI),'Giallo!'),('pu2',PU,'Pio pio!'),('co8',(NI,TI),'Evviva!'),('ni5',NI,'Bravo, pulcino!'),('ti5',TI,'E tu, che animale sei?')]
PIC={'ra':1.12,'ma':1.1,'po':1.08,'pu':1.22,'el':.9,'bu':1.04}   # voci piu' piccole o piu' grandi
def wav(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f64le','-'],capture_output=True).stdout,np.float64)
def salva(k,x): x=x/np.abs(x).max()*.85; w=wave.open(f'{OUT}/v_{k}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close(); return x
async def dici(v,t,rate=None):
    n,r,p=v; c=edge_tts.Communicate(t,n,rate=rate or r,pitch=p,boundary='WordBoundary'); a=b''; w=[]
    async for x in c.stream():
        if x['type']=='audio': a+=x['data']
        elif x['type']=='WordBoundary': w.append([x['offset']/1e7,x['duration']/1e7,x['text']])
    open(f'{OUT}/_t.mp3','wb').write(a); return wav(f'{OUT}/_t.mp3'),w
P=5.   # ms per fotogramma WORLD
def analizza(x): f,t=pw.harvest(x,SR,f0_floor=90,f0_ceil=700,frame_period=P); return f,pw.cheaptrick(x,f,t,SR),pw.d4c(x,f,t,SR)
def bimbo(sp,k):   # voce piu' piccola: formanti piu' alte
    n=sp.shape[1]; i=np.arange(n)/k; return np.array([np.exp(np.interp(i,np.arange(n),np.log(r+1e-16))) for r in sp])
hz=lambda m:440*2**((m-69)/12)
# canzoncina: sillaba, nota, inizio e durata in battute (0 = primo tempo della battuta)
CANTO=[('co',67,-.5,.5),('lo',72,0,.62),('ra',67,.62,.38),('co',69,1,.4),('lo',72,1.4,.6),('ra',69,2,.42),('e',67,2.45,.28),('si',67,2.73,.27),('sve',71,3,.6),('glia',72,3.6,1.3)]
def glissa(x,f0,f1,dur,fo=1.1,trem=0):   # "Uiii!": una vocale che scivola
    f,sp,ap=analizza(x); sp=bimbo(sp,fo); v=np.where(f>0)[0]; a,b=v[0],v[-1]; n=int(dur*1000/P); j=np.interp(np.arange(n),[0,.12*n,n],[a,a+(b-a)*.45,b-3]).astype(int); u=np.arange(n)/n
    F=f0*(f1/f0)**(u**.8)*(1+trem*np.sin(2*np.pi*7*u*dur)); g=np.minimum(1,u*12)*np.minimum(1,(1-u)*5); return pw.synthesize(F,np.ascontiguousarray(sp[j]*g[:,None]**2+1e-16),np.ascontiguousarray(ap[j]),SR,P)
def risata(x,f0,n=6,fo=1.1,passo=.15):   # "ah ah ah": la stessa "a" a colpetti che scendono
    f,sp,ap=analizza(x); sp=bimbo(sp,fo); v=np.where(f>0)[0]; c=int(v[0]+(v[-1]-v[0])*.45); M=int((n*passo+.1)*1000/P); F=np.zeros(M); S=np.tile(sp[c],(M,1)); A=np.tile(ap[c],(M,1)); g=np.zeros(M)
    for i in range(n):
        a=int(i*passo*1000/P); L_=int(passo*.62*1000/P); q=np.arange(L_)/L_; F[a:a+L_]=f0*(1.12 if i==0 else 1)*(1-.045*i)*(1+.10*np.sin(np.pi*q)); F[a:a+int(L_*.2)]=0; g[a:a+L_]=np.sin(np.pi*np.clip(q*1.02,0,1))**.7*(1-.07*i)
    return pw.synthesize(F,np.ascontiguousarray(S*g[:,None]**2+1e-16),np.ascontiguousarray(A),SR,P)
async def go():
    out=[]
    for k,v,t in L:
        if isinstance(v[0],tuple):
            xs=[await dici(q,t) for q in v]; n=max(len(x[0]) for x in xs); x=sum(np.pad(a/np.abs(a).max(),(0,n-len(a))) for a,_ in xs); w=xs[0][1]; fine=max(z[1][-1][0]+z[1][-1][1] for z in xs)
        else: x,w=await dici(v,t); fine=w[-1][0]+w[-1][1]
        q=PIC.get(k[:-1])
        if q: f,sp,ap=analizza(x); x=pw.synthesize(f,np.ascontiguousarray(bimbo(sp,q)),ap,SR,P)
        salva(k,x); out.append({'k':k,'t':t,'chi':k[:-1] if k[0]!='a' else 'N','w':w,'fine':fine})
    V2=os.environ['VOCI_VECCHIE']; import shutil   # la canzoncina del canale e' sempre la stessa: si copia da drago-gioca
    for o in json.load(open(Q+'/../drago-gioca/voci.json')):
        if o['k'] in ('ca1','ca2'): shutil.copyfile(f"{V2}/v_{o['k']}.wav",f"{OUT}/v_{o['k']}.wav"); out.append(o)
    da,_=await dici(LE,'Aaah!'); a,_=await dici(NI,'Aaah!'); y=glissa(da,150,85,1.15,.92,.0); t_=np.arange(len(y))/SR; y=y*(1+.75*np.sin(2*np.pi*31*t_))+.25*np.abs(y).max()*np.tanh(3*y/np.abs(y).max())*np.sin(2*np.pi*47*t_)
    p,q=glissa(a,520,900,.9,1.14,.05),glissa(a,430,760,.9,1.0,.05); r1,r2=risata(a,590,6,1.14),risata(a,470,6,1.0,.165); r=np.zeros(max(len(r1),len(r2)+4000)); r[:len(r1)]+=r1; r[4000:4000+len(r2)]+=r2
    for k,x,t,chi in (('le1',y,'Roaaar!','le'),('ur1',p+q,'Aaaah!','co'),('ri1',r,'','co')): salva(k,x); out.append({'k':k,'t':t,'chi':chi,'w':[[0,.4,t]],'fine':len(x)/SR-.05})
    for o in out: print(o['k'],round(o['fine'],2),[(round(x[0],2),x[2]) for x in o['w']])
    json.dump(out,open(Q+'/voci.json','w'),ensure_ascii=False); A={}
    for v in out:
        w=wave.open(f"{OUT}/v_{v['k']}.wav"); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); n=1600; e=[float(np.sqrt((a[i:i+n]**2).mean())) for i in range(0,len(a),n)]; m=max(e); A[v['k']]=[round(x/m,3) for x in e]
    json.dump(A,open(Q+'/amp.json','w'))
asyncio.run(go())
