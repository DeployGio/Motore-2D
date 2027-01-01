import os;QUI=os.path.dirname(os.path.abspath(__file__))+'/';M=QUI+'../../';OUT=QUI+'uscita/';os.makedirs(OUT,exist_ok=True)
import json,numpy as np,heapq,math
Z=np.load(''+OUT+'z.npy');from scipy import ndimage as nd
NY,NX=Z.shape; Z=nd.gaussian_filter(Z,3)
L0,A0=12.4,41.9;KX=11.1*math.cos(math.radians(42));KY=11.1;C,Sn=math.cos(math.radians(30)),.5
def P(lo,la):
    u=np.clip((48.9-la)/15.9*(NY-1),0,NY-1);w=np.clip((lo-5.7)/16.3*(NX-1),0,NX-1);z=max(Z[int(round(u)),int(round(w))],1.3)
    return (lo-L0)*KX-1.5, -(((la-A0)*KY+3)*C+z*Sn)
reg=json.load(open(M+'attrezzi/regioni3d/reg.json'))
from PIL import Image,ImageDraw
m=Image.new('L',(NX,NY),0);d=ImageDraw.Draw(m)
for r in reg:
    for p in r['p']: d.polygon([((q[0]-5.7)/16.3*NX,(48.9-q[1])/15.9*NY) for q in p],fill=255)
M=nd.binary_dilation(np.array(m)>0,iterations=4)
def dentro(q): u=int((48.9-q[1])/15.9*NY);w=int((q[0]-5.7)/16.3*NX); return 0<=u<NY and 0<=w<NX and M[u,w]
def km(a,b): return math.hypot((a[0]-b[0])*KX,(a[1]-b[1])*KY)
def pezzi(ex):
    o=[]
    for e,l,t,c in json.load(open(''+QUI+'dati/strade-italia.json')):
        if t=='Ferry Route' or bool(e)!=ex: continue
        cur=[]
        for q in c:
            if dentro(q): cur.append(q)
            else:
                if len(cur)>1:o.append(cur)
                cur=[]
        if len(cur)>1:o.append(cur)
    return o
A=pezzi(True);B=pezzi(False)
G={};pt=[]
def no(q):
    for i,p in enumerate(pt):
        if km(p,q)<.12: return i
    pt.append(q);return len(pt)-1
for c in A:
    ids=[no(q) for q in c]
    for a,b in zip(ids,ids[1:]):
        if a!=b: d=km(pt[a],pt[b]); G.setdefault(a,{})[b]=d; G.setdefault(b,{})[a]=d
# ponti tra pezzi vicini
n=len(pt)
for i in range(n):
    for j in range(i):
        d=km(pt[i],pt[j])
        if d<1.2 and j not in G.get(i,{}): G.setdefault(i,{})[j]=d*3;G.setdefault(j,{})[i]=d*3
def via(*cit):
    o=[]
    for a,b in zip(cit,cit[1:]):
        s=min(range(n),key=lambda i:km(pt[i],a));t=min(range(n),key=lambda i:km(pt[i],b));D={s:0};pr={};h=[(0,s)]
        while h:
            d,u=heapq.heappop(h)
            if u==t:break
            if d>D[u]:continue
            for v,w in G[u].items():
                if d+w<D.get(v,1e9): D[v]=d+w;pr[v]=u;heapq.heappush(h,(d+w,v))
        q=[t]
        while q[-1]!=s: q.append(pr[q[-1]])
        o+=q[::-1]
    return [pt[i] for i in o]
R={'A1':via((9.25,45.4),(11.3,44.5),(11.2,43.8),(12.6,42.1),(14.3,40.9)),'A4':via((7.75,45.1),(9.2,45.53),(11,45.4),(13.7,45.75)),'A14':via((11.4,44.5),(13.45,43.55),(14.2,42.4),(15.55,41.45),(16.8,41.05),(17.15,40.55)),'A2':via((14.8,40.7),(16.2,39.3),(15.7,38.15)),'SIC':via((12.6,37.9),(13.4,38.05),(15.5,38.2),(15.1,37.5),(15.2,37.1))}
def lis(c,passo=.45): # ricampiona e liscia in unita di schermo
    q=np.array([P(*p) for p in c]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];k=s[-1];nn=max(2,int(k/passo));g=np.linspace(0,k,nn);o=np.stack([np.interp(g,s,q[:,i]) for i in(0,1)],-1)
    if nn>6: o2=nd.gaussian_filter1d(o,1.2,axis=0,mode='nearest');o2[0],o2[-1]=o[0],o[-1];o=o2
    return [[round(float(a),2),round(float(b),2)] for a,b in o]
princ={k:lis(v) for k,v in R.items()}; us=[p for v in R.values() for p in v]
resto=[]
for c in A:
    cur=[]
    for q in c:
        if min(km(q,u) for u in us)>.25: cur.append(q)
        else:
            if cur: cur.append(q);
            if len(cur)>2: resto.append(lis(cur))
            cur=[q]
    if len(cur)>2: resto.append(lis(cur))
sec=[lis(c) for c in B if sum(km(a,b) for a,b in zip(c,c[1:]))>1.5]
sar=[[round(a,2) for a in P(*q)] for r in reg if r['n'].startswith('Sard') for q in max(r['p'],key=len)]
ital=[]  # punti dove piovono le auto
rng=np.random.default_rng(1);ii=np.argwhere(nd.binary_erosion(np.array(m)>0,iterations=6));
pts=[]
for a,b in ii[rng.permutation(len(ii))]:
    x,y=P(5.7+b/NX*16.3,48.9-a/NY*15.9)
    if all((x-u)**2+(y-v)**2>1.9 for u,v in pts): pts.append((round(float(x),1),round(float(y),1)))
    if len(pts)>=900:break
L=lambda c:sum(math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(c,c[1:]))
print({k:round(L(v)) for k,v in princ.items()},len(resto),sum(map(L,resto)),len(sec),sum(map(L,sec)),len(sar),len(pts))
json.dump(dict(princ=princ,resto=resto,sec=sec,sar=sar,pioggia=pts),open(''+OUT+'strade.json','w'),separators=(',',':'),default=float)
