"""Voci, versi e canzoncina. VOCI=<cartella> python voci.py   (serve pyworld: le voci "cantate" sono parole Edge portate sulle note)"""
import certifi, os
if os.path.exists('/root/.ccr/ca-bundle.crt'): certifi.where=lambda:'/root/.ccr/ca-bundle.crt'   # solo nel cloud di Claude
import asyncio, edge_tts, json, subprocess, wave, numpy as np, pyworld as pw
OUT=os.environ.get('VOCI','.'); SR=48000; Q=os.path.dirname(os.path.abspath(__file__)); BPM=116; B=60/BPM
N=('it-IT-IsabellaNeural','+4%','+6Hz'); NI=('it-IT-ElsaNeural','+10%','+42Hz'); TI=('it-IT-ElsaNeural','+6%','+12Hz'); DR=('it-IT-GiuseppeMultilingualNeural','-4%','+8Hz')
L=[('a1',N,'In questa città è tutto bianco!'),('ni1',NI,'Che colore è questo?'),('co1',(NI,TI),'Verde!'),('ti1',TI,'Giallo!'),('ni2',NI,'E rosso!'),('dr1',DR,'Ciao!'),('ti2',TI,'Lo scivolo!'),
('ni3',NI,'Dov\'è il drago?'),('dr2',DR,'Etciù!'),('co2',(NI,TI),'Eccolo!'),('dr3',DR,'Et... Etciù!'),('ni4',NI,'Tito! Hai il naso blu!'),('ti3',TI,'Ancora!'),('a2',N,'Tutti in volo!'),('dr4',DR,'Et... et... Etciù!'),('a3',N,'Manca solo la tartaruga!'),('ti4',TI,'Di che colore la facciamo?')]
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
async def canta():
    # tagli misurati sull'onda di "Colora, colora, e si sveglia!" di Elsa a -22%: inizio, fine, durata della consonante (se cambia la frase si rimisurano)
    seg=[(.22,.44,.08),(.44,.68,.03),(.69,.88,.03),(1.27,1.50,.08),(1.50,1.74,.03),(1.75,1.94,.03),(2.27,2.41,.02),(2.42,2.66,.12),(2.67,3.11,.13),(3.11,3.31,.05)]
    tot=np.zeros(int(3.6*SR)); par=[('Colora,',3,0),('colora,',3,3),('e',1,6),('si',1,7),('sveglia!',2,8)]; ms=1000/P
    for v,fo,cent,g in ((NI,1.10,6,1.),(TI,1.02,-7,.8),(NI,1.18,12,.45)):
        x,w=await dici(v,'Colora, colora, e si sveglia!','-22%'); f,sp,ap=analizza(x); sp=bimbo(sp,fo); M=int(3.4*ms); idx=np.zeros(M); F=np.zeros(M); viv=np.zeros(M)
        via=[max(0,(c[2]+.5)*B+.09-q[2]) for c,q in zip(CANTO,seg)]; via.append((CANTO[-1][2]+.5+CANTO[-1][3])*B+.09)   # la vocale cade sul tempo, la consonante prima
        for i,((sil,nota,b0,bd),(s0,s1,co)) in enumerate(zip(CANTO,seg)):
            i0=int(via[i]*ms); n=int((min(via[i+1],via[i]+co+bd*B+.02)-via[i])*ms); nat=(s1-s0)*ms; att=(co+.02)*ms; cod=min(.25*(nat-att),.2*n); q=np.arange(n); m=np.interp(q,[0,att,max(att+1,n-cod),n],[0,att,max(att,nat-cod),nat])
            idx[i0:i0+n]=s0*ms+m; F[i0:i0+n]=hz(nota+cent/100)*(1+.007*np.sin(2*np.pi*5.6*q*P/1000)*np.clip((q-30)/30,0,1)); z=np.clip(s0*ms+m,0,len(f)-1).astype(int); en=np.sqrt(sp[z[min(int(att),n-6):]].sum(1).mean()); viv[i0:i0+n]=.02/en
            if sil=='glia': viv[i0+n-30:i0+n]*=np.linspace(1,0,30)
        F=np.where(F>0,np.convolve(np.pad(F,4,'edge'),np.ones(9)/9,'valid'),0); viv=np.convolve(np.pad(viv,2,'edge'),np.ones(5)/5,'valid'); j=np.clip(idx,0,len(f)-1).astype(int); voc=np.interp(idx,np.arange(len(f)),(f>0).astype(float))>.4
        y=pw.synthesize(np.where(voc&(F>0),F,0).astype(np.float64),np.ascontiguousarray(sp[j]*viv[:,None]**2+1e-16),np.ascontiguousarray(ap[j]),SR,P); y=y/np.sqrt((y[np.abs(y)>.02*np.abs(y).max()]**2).mean()); d=int(.012*SR*(fo>1.12)); y=y[:len(tot)-d]; tot[d:d+len(y)]+=y*g
    w=[[(CANTO[i][2]+.5)*B+.05,.3,p] for (p,_,i) in par]; r=np.sqrt(np.convolve(tot**2,np.ones(2400)/2400,'same'))+1e-9; tot*=(np.maximum(r,.15*r.max()))**-.65; return tot,w,(CANTO[-1][2]+.5+CANTO[-1][3])*B+.09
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
        salva(k,x); out.append({'k':k,'t':t,'chi':k[:-1] if k[0]!='a' else 'N','w':w,'fine':fine})
    x,w,fine=await canta(); salva('ca1',x); salva('ca2',x)
    for k in ('ca1','ca2'): out.append({'k':k,'t':'Colora, colora, e si sveglia!','chi':'ca','w':w,'fine':fine})
    a,_=await dici(NI,'Aaah!'); ui,_=await dici(NI,'Iiii!'); da,_=await dici(DR,'Aaah!')
    for k,x,t in (('ui1',glissa(ui,760,430,.95,1.1,.02),'Uiii!'),('ui2',glissa(ui,640,330,1.05,1.02,.03),'Uiii!'),('ri1',risata(a,560,6,1.12)+0,''),('ri2',np.concatenate([risata(da,190,7,1.0,.17)]),''),('ri3',None,'')):
        if k=='ri3': p,q=risata(a,590,7,1.14),risata(a,470,6,1.0,.165); n=max(len(p),len(q)+4000); x=np.zeros(n); x[:len(p)]+=p; x[4000:4000+len(q)]+=q
        salva(k,x); out.append({'k':k,'t':t,'chi':{'ui1':'ni','ui2':'ti','ri1':'ni','ri2':'dr','ri3':'co'}[k],'w':[[0,.4,t]],'fine':len(x)/SR-.05})
    for o in out: print(o['k'],round(o['fine'],2),[(round(x[0],2),x[2]) for x in o['w']])
    json.dump(out,open(Q+'/voci.json','w'),ensure_ascii=False); A={}
    for v in out:
        w=wave.open(f"{OUT}/v_{v['k']}.wav"); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); n=1600; e=[float(np.sqrt((a[i:i+n]**2).mean())) for i in range(0,len(a),n)]; m=max(e); A[v['k']]=[round(x/m,3) for x in e]
    json.dump(A,open(Q+'/amp.json','w'))
asyncio.run(go())
