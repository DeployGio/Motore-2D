"""Musichetta originale del canale, fatta col codice (nessun diritto di altri): ukulele, marimba, fischio, basso, battimani. python musica.py uscita.wav (legge tempi.json: parte a BAT0, silenzio prima di ruggito, elefante e pulcino)"""
import sys, os, json, numpy as np, subprocess
SR=48000; out=sys.argv[1]; J=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/tempi.json')); DUR=J['DUR']; rng=np.random.default_rng(3); BPM=116; B=60/BPM; N=int((DUR+2)*SR); mix=np.zeros(N)
hz=lambda m:440*2**((m-69)/12)
def metti(a,t,g): i=int(t*SR); a=a[:max(0,N-i)]; mix[i:i+len(a)]+=a*g
def corda(m,d=.9,br=.5):   # Karplus-Strong
    p=int(SR/hz(m)); x=rng.uniform(-1,1,p); x=np.convolve(x,np.ones(3)/3,'same'); n=int(d*SR); y=np.zeros(n+p); y[:p]=x
    for k in range(p,n+p,p-1 if p>1 else 1):
        e=min(k+p-1,n+p); L=e-k; y[k:e]=.4965*(y[k-p:k-p+L]+y[k-p+1:k-p+1+L]) 
    y=y[:n]; return y*np.minimum(1,np.linspace(8,0,n))
def marimba(m,d=.5): t=np.arange(int(d*SR))/SR; f=hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-t*8)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*22)+.12*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*50))*np.minimum(1,t/.002)
def fischio(m,d): t=np.arange(int(d*SR))/SR; f=hz(m)*(1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t/.15)); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.08*np.sin(2*ph))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05)
def basso(m,d=.32): t=np.arange(int(d*SR))/SR; f=hz(m); return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t/.004)
def mani(): t=np.arange(int(.12*SR))/SR; x=rng.normal(0,1,len(t)); x=np.convolve(x,[1,-1],'same'); return x*(np.exp(-t*45)+.6*np.exp(-np.maximum(0,t-.012)*60)*(t>.012))*.35
def shaker(): t=np.arange(int(.05*SR))/SR; x=np.diff(rng.normal(0,1,len(t)+1)); return x*np.exp(-t*70)*.3
ACC=[(60,64,67,72),(67,71,74,79),(57,64,69,72),(65,69,72,77)]; BA=[36,43,45,41]
GIRO=[0,0,3,1,0,2,3,1]   # giro diverso da quello del drago: qui si viaggia in autobus
MEL=[[(0,72),(.5,76),(1,79),(1.5,79),(2,81),(3,79)],[(0,76),(1,76),(1.5,77),(2,79),(3,72)],[(0,81),(.5,81),(1,84),(2,81),(2.5,79),(3,77)],[(0,79),(1,74),(1.5,76),(2,77),(2.5,79),(3,83)],[(0,84),(.5,83),(1,79),(1.5,76),(2,79),(3,84)],[(0,81),(.5,84),(1,88),(2,84),(3,81)],[(0,77),(.5,81),(1,84),(1.5,86),(2,84),(3,81)],[(0,83),(.5,79),(1,83),(1.5,86),(2,79),(3,79)]]
K={}
def c(f,*a):
    k=(f.__name__,)+a
    if k not in K: K[k]=f(*a)
    return K[k]
CANTI=[]; BAR=4*B   # qui racconta la voce: nessuna canzoncina sopra
griglia=[]; t0=J['BAT0']-BAR; bat=0   # le battute partono in modo che la canzoncina cada sempre su un "uno"
while t0<DUR+1:
    canto=any(abs(t0-c_)<.01 for c_ in CANTI); fine=min([c_ for c_ in CANTI if c_>t0+.01]+[1e9]); griglia.append((t0,canto,min(fine,t0+BAR),bat)); t0=griglia[-1][2]; bat+=1
def su_(f,a,t,g,fine):
    if 0<=t<fine-.02: metti(c(f,*a),t,g)
for t0,canto,fine,bat in griglia:
    if canto:   # Do Fa Sol Do, un accordo a tempo, mani e marimba con la voce
        for p,(ch,b) in enumerate(((ACC[0],36),(ACC[3],41),(ACC[1],43),(ACC[0],36))):
            for q,g in ((0,.2),(.5,.13)): [su_(corda,(m_,),t0+(p+q)*B+j*.011,g,fine) for j,m_ in enumerate(ch)]
            su_(basso,(b,),t0+p*B,.5,fine); su_(mani,(),t0+p*B,.6,fine); su_(shaker,(),t0+(p+.5)*B,.35,fine)
        for p,m_ in ((0,84),(.62,79),(1.4,84),(2,81),(3,83),(3.6,84)): su_(marimba,(m_,),t0+p*B,.24,fine)
        for p,m_ in ((0,60),(.25,64),(.5,67),(.75,72)): metti(c(marimba,m_+12),t0+4*B+p*B,.2)
        continue
    ch=ACC[GIRO[bat%8]]; b=BA[GIRO[bat%8]]; pieno=(bat//2)%2==1
    for p,s_ in ((0,0),(1,0),(1.5,1),(2.5,1),(3,0),(3.5,1)): [su_(corda,(m_,),t0+p*B+j*.011,.17 if not s_ else .12,fine) for j,m_ in enumerate(ch[::-1] if s_ else ch)]
    for p,m_ in ((0,b),(1,b+7),(2,b),(3,b+7),(3.5,b+4)): su_(basso,(m_,),t0+p*B,.42,fine)
    for p in (1,3): su_(mani,(),t0+p*B,.55 if bat>1 else 0,fine)
    for p in np.arange(0,4,.5): su_(shaker,(),t0+p*B,.35 if p%1 else .2,fine)
    M=MEL[bat%8]
    for i,(p,m_) in enumerate(M):
        d=((M[i+1][0] if i+1<len(M) else 4)-p)*B; su_(marimba,(m_,),t0+p*B,.3,fine)
        if pieno: su_(fischio,(m_,max(.12,d*.92)),t0+p*B,.085,fine)
t=np.arange(N)/SR; g=np.ones(N)
for c_,l_ in zip(J['CIU'],(.3,.42,.5)): g*=1-.94*np.clip((t-c_+l_)/.12,0,1)*(t<c_+.05)
mix*=g   # silenzio prima di ogni botto
L=int(.021*SR); w=mix.copy(); w[L:]+=.18*mix[:-L]; L=int(.07*SR); w[L:]+=.1*mix[:-L]; w=w/np.abs(w).max()*.8
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','highpass=45,lowpass=13000',out],input=w.astype(np.float32).tobytes())
