"""Musichetta originale del canale, fatta col codice (nessun diritto di altri): ukulele, marimba, fischio, basso, battimani. python musica.py uscita.wav durata pausa_da pausa_a"""
import sys, numpy as np, subprocess
SR=48000; out,DUR,PA,PB=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); rng=np.random.default_rng(3); BPM=116; B=60/BPM; N=int((DUR+2)*SR); mix=np.zeros(N)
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
MEL=[[(0,79),(.5,76),(1,79),(1.5,84),(2.5,83),(3,79)],[(0,81),(.5,79),(1,76),(2,74),(3,71)],[(0,76),(.5,77),(1,79),(1.5,76),(2,72),(3,76)],[(0,77),(.5,81),(1,84),(2,83),(2.5,81),(3,79)],[(0,79),(.5,76),(1,79),(1.5,84),(2.5,86),(3,88)],[(0,86),(1,83),(1.5,79),(2,81),(3,83)],[(0,84),(.5,81),(1,76),(2,79),(2.5,76),(3,72)],[(0,77),(.5,79),(1,81),(1.5,83),(2,84)]]
K={}
def c(f,*a):
    k=(f.__name__,)+a
    if k not in K: K[k]=f(*a)
    return K[k]
bat=0
while bat*4*B<DUR+1:
    t0=bat*4*B; ch=ACC[bat%4]; b=BA[bat%4]; pieno=(bat//4)%2==1 or bat>=12
    for p,su in ((0,0),(1,0),(1.5,1),(2.5,1),(3,0),(3.5,1)):
        for j,m in enumerate(ch[::-1] if su else ch): metti(c(corda,m),t0+p*B+j*.011,.17 if not su else .12)
    for p,m in ((0,b),(1.5,b),(2,b+7),(3.5,b+7 if bat%2 else b)): metti(c(basso,m),t0+p*B,.42)
    for p in (1,3): metti(mani(),t0+p*B,.55 if bat>1 else .0)
    for p in np.arange(0,4,.5): metti(shaker(),t0+p*B,.35 if p%1 else .2)
    M=MEL[bat%8]
    for i,(p,m) in enumerate(M):
        d=((M[i+1][0] if i+1<len(M) else 4)-p)*B
        if bat>=1: metti(c(marimba,m),t0+p*B,.3)
        if pieno: metti(fischio(m,max(.12,d*.92)),t0+p*B,.085)
    bat+=1
t=np.arange(N)/SR; g=np.ones(N); g*=1-.94*np.clip((t-PA)/.12,0,1)*(t<PB); mix*=g   # silenzio prima dello starnuto
L=int(.021*SR); w=mix.copy(); w[L:]+=.18*mix[:-L]; L=int(.07*SR); w[L:]+=.1*mix[:-L]; w=w/np.abs(w).max()*.8
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','highpass=45,lowpass=13000',out],input=w.astype(np.float32).tobytes())
