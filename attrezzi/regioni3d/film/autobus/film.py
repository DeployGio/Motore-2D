"""L'autobus dei colori. python film.py <pezzo> <pezzi> <cartella> <largo>  |  python film.py foglio <largo> t1,t2,...
Storia: a ogni fermata un animale da colorare che sale; l'elefante fa impennare l'autobus, il pulcino (il piu' piccolo) lo rimette a posto."""
import sys, os, json, math, random
Q=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[Q,os.path.join(Q,'..','drago-bianco')]
from animali import *
Faccia.ciglia.__defaults__=(0,.22)
V=json.load(open(Q+'/voci.json')); AMP=json.load(open(Q+'/amp.json')); FPS=30; B_=60/116; PICK=.5*B_+.09
F={v['k']:v['fine'] for v in V}; W={v['k']:[x[0] for x in v['w']] for v in V}; CHI={v['k']:v['chi'] for v in V}
# ---- tempi
T={}; t=.12; POP={}; SALE={}; GIU={}; TAG={}; TC={}
def voce(k,prima):
    global t; t+=prima; T[k]=t; t+=F[k]
def salto(nome,verso=None,d=.62,prima=.03):   # si sveglia, verso, salto sull'autobus
    global t
    if verso: voce(verso,prima)
    SALE[nome]=t-.05; GIU[nome]=SALE[nome]+d; t=GIU[nome]+.38
voce('a1',0); voce('co1',.1); TC['bus']=T['co1']; t=T['co1']+1.45; voce('a2',.05); USC=t+.25; voce('bu1',.72)
TAG['rana']=t+.45; t=TAG['rana']; voce('a3',.25); voce('ni1',.2); TC['rana']=T['ni1']+.3; POP['rana']=t+.08; t=POP['rana']; salto('rana','ra1',prima=.1)
def raccontata(n,k,i,verso):   # la voce racconta mentre si colora: il colore finisce sulla parola del colore
    global t; TAG[n]=t; voce(k,.3); TC[n]=T[k]+W[k][i]+.1; POP[n]=T[k]+W[k][-1]+.3; t=max(t,POP[n]); salto(n,verso)
raccontata('maiale','a4',3,'ma1'); raccontata('leone','a5',2,'le1'); raccontata('polpo','a6',3,'po1')
TAG['elefante']=t; voce('a7',.3); TC['elefante']=T['a7']+W['a7'][2]+.1; POP['elefante']=T['a7']+W['a7'][3]+.25; t+=.1; salto('elefante','a8',.8); C2=GIU['elefante']; t=C2; voce('ur1',.05); voce('bu2',-.1); voce('a9',.3)
TAG['pulcino']=t+.3; t=TAG['pulcino']; voce('pu1',.35); S_LE=t+.1; voce('le2',.25); S_PU=t+.1; voce('a10',.3); TC['pulcino']=T['a10']-.1; POP['pulcino']=T['a10']+W['a10'][2]+.45; SALE['pulcino']=T['a10']+W['a10'][3]; GIU['pulcino']=SALE['pulcino']+1.15
t=max(t,GIU['pulcino']); voce('a11',.3); C3=T['a11']+W['a11'][3]+.1; t=C3; voce('co2',.55); voce('a12',.55)
S_CA=t+.3; t=S_CA; voce('bu3',.9); S_FI=t+.45; t=S_FI; voce('ti1',2.3); DUR=t+1.5; BAT0=.3
json.dump({'T':T,'DUR':DUR,'CIU':[T['le1'],C2,C3],'BAT0':BAT0,'TC':TC,'S_LE':S_LE,'S_PU':S_PU,'POP':POP,'SALE':SALE,'GIU':GIU,'TAG':TAG,'USC':USC,'S_CA':S_CA,'S_FI':S_FI},open(Q+'/tempi.json','w'))
def lim(x,a=0,b=1): return max(a,min(b,x))
def u(t,a,b): return lim((t-a)/(b-a)) if b>a else float(t>=a)
def dolce(x): return x*x*(3-2*x)
def su(t,a,b): return dolce(u(t,a,b))
def molla(x,k=5,f=2.2): return 0 if x<=0 else 1-math.exp(-k*x)*math.cos(2*math.pi*f*x)
def smorza(x,k=6,f=2.6): return 0 if x<=0 else math.exp(-k*x)*math.sin(2*math.pi*f*x)
def mix(a,b,x): return tuple(p+(q-p)*x for p,q in zip(a,b))
def parla(t,chi):
    for k in T:
        if (CHI[k]==chi or (CHI[k]=='co' and chi in ('ni','ti'))) and T[k]<=t<T[k]+F[k]+.05: a=AMP[k]; return lim(a[min(int((t-T[k])*30),len(a)-1)]*1.5)
    return 0
def batti(t,s=0): return .06 if (t+s)%3.3<.13 else 1
def tempo(t): return (t-BAT0)/B_
# ---- mondo
XF={'rana':200,'maiale':260,'leone':320,'polpo':380,'elefante':440}; XF['pulcino']=440
def fondo(X,tipo):
    M=lambda c:mat(c,'mondo'); scatola((X,1.2,.0),(60,4.6,.07),M('#B9BDCB'),r=.02,bordo=.03); [scatola((X-28+4*i,1.2,.03),(1.6,.18,.05),M('#FFFFFF'),r=.02,bordo=.015) for i in range(15)]; scatola((X,3.75,.08),(60,.4,.2),M('#F5EBD7'),r=.05,bordo=.025)
    for x,y,r,z in ((-17,36,12,6),(3,44,15,9),(20,38,12,7)): palla((X+x,y,-1),(r,8,z),M('#6FCB66'),bordo=.09,seg=48)
    for x,y,z,s in ((-6,24,11.5,1.2),(5.5,27,14.5,1.5),(-1.5,32,19,1.5),(11,22,9,1.)): nuvola(X+x,y,z,s)
    ox,oy=X-1.15,-3.0
    if tipo=='rana':
        palla((ox+.1,oy+.1,-.02),(2.5,1.7,.09),M('#4FB8F5'),seg=48,bordo=.04); palla((ox,oy,.09),(.95,.75,.05),M('#58C46A'),bordo=.025)
        for x,y,c in ((-1.5,.7,'#FF8FC0'),(1.5,-.5,'#FFFFFF'),(1.75,.6,'#FF8FC0')): palla((ox+x,oy+y,.09),(.36,.3,.04),M('#58C46A'),bordo=.02); [palla((ox+x+.11*math.cos(a),oy+y+.1*math.sin(a),.18),(.1,.1,.08),M(c),bordo=.012,seg=12) for a in (0,1.26,2.5,3.77,5.0)]; palla((ox+x,oy+y,.2),.07,M('#FFD34D'),bordo=.01,seg=12)
        for i in range(7): x=ox-2.0+.18*i+(.5 if i>3 else 0); y=oy+1.5+.1*(i%3); bastone((x,y,0),(x+.1*(i%3-1),y,1.3+.25*(i%3)),.03,.025,M('#3FA35A'),bordo=.015); bastone((x+.1*(i%3-1),y,1.3+.25*(i%3)),(x+.1*(i%3-1),y,1.65+.25*(i%3)),.075,.07,M('#9A5B2F'),bordo=.018)
        casa(X-6,9,.2,'#FFD36B','#F0782A',h=2.6); casa(X+5.6,9.5,-.2,'#C9A8FF','#7A4FD6',h=2.4,tipo=1); albero(X+1.8,9,1.5); albero(X-2.4,10,1.7,'#46B36A',1); albero(X+9,9,1.5)
    elif tipo=='maiale':
        palla((ox+.05,oy+.05,-.02),(1.75,1.25,.1),M('#A9713F'),seg=48,bordo=.04); [palla((ox+a,oy+b,.02),(r,r*.7,.06),M('#8A5830'),bordo=0) for a,b,r in ((-.9,.4,.3),(.9,-.5,.35),(.7,.6,.2))]
        for i in range(12): x=X-9.5+1.7*i; scatola((x,4.6,.6),(.2,.14,1.2),M('#FFFFFF'),r=.05,bordo=.025)
        for z in (.45,.9): scatola((X,4.55,z),(20,.1,.16),M('#FFFFFF'),r=.04,bordo=.025)
        casa(X-3.6,10,.15,'#FF6B5E','#B03A3A',w=4.2,d=3,h=3.0); r=vuoto('silo',(X+4.6,11,0)); cono((0,0,2.2),1.3,1.3,4.4,M('#DDE3EE'),r,r=.05); palla((0,0,4.4),(1.34,1.34,.9),M('#FF6B5E'),r)
        for x,y in ((1.2,8.2),(2.9,8.6)): cono((X+x,y,.7),.7,.7,1.3,M('#FFD36B'),rot=(0,math.pi/2,.2),r=.08)
        albero(X-8,9,1.5); albero(X+8.4,9,1.7,'#46B36A',1)
    elif tipo=='leone':
        scatola((X,-1,-.03),(60,16,.08),M('#FFD98A'),r=.01,bordo=0); scatola((X,1.2,.02),(60,4.6,.07),M('#E8A85C'),r=.02,bordo=.03); scatola((X,20,-.02),(60,24,.06),M('#FFE3A6'),r=.01,bordo=0)
        for x,y,s in ((-4.6,9,1.5),(4.4,8,1.25),(9,12,1.8),(-9.5,12,1.8)):
            r=vuoto('acacia',(X+x,y,0)); r.scale=(s,)*3; bastone((0,0,0),(.15,0,1.6),.14,.1,M('#9A5B2F'),r); bastone((.1,0,1.1),(-.6,0,1.9),.08,.06,M('#9A5B2F'),r); palla((.3,0,2.0),(1.25,.9,.32),M('#7FC24A'),r); palla((-.8,0,2.1),(.7,.6,.24),M('#93D45A'),r)
        for x,y,a in ((.3,8.6,.9),(1.5,9,1.2),(-1.2,9.2,.8)): palla((X+x,y,.2),(a,a*.7,a*.8),M('#D98F5A'),seg=10)
        for i in range(8): x=ox-1.5+.42*i; [bastone((x+.05*j,-.95 if i%2 else -1.1,0),(x+.16*j,-1.0,.5),.03,.012,M('#C9A63A'),bordo=.012) for j in (-1,0,1)]
    elif tipo=='polpo':
        scatola((X,-3,-.03),(60,8.4,.08),M('#FFE6B0'),r=.01,bordo=0); scatola((X,22,.02),(60,34,.14),M('#3FA9F5'),r=.01,bordo=.05)
        for j in range(5):
            for i in range(16): palla((X-15+2*i+(j%2),6+2.6*j,.08),(.75,.2,.14),M('#8FD9FF' if j%2 else '#FFFFFF'),bordo=.025,seg=16)
        r=vuoto('barca',(X-3.2,12,.4)); fondi([palla((0,0,0),(1.7,.7,.5),M('#FF6B5E'))],M('#FF6B5E'),r); bastone((0,0,.2),(0,0,3.6),.07,.05,M('#A9713F'),r); e=D.meshes.new('v'); e.from_pydata([(.12,0,.8),(1.7,0,.8),(.12,0,3.5)],[],[(0,1,2)]); o=D.objects.new('vela',e); C.collection.objects.link(o); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.08; _fine_(o,M('#FFFFFF'),r)
        r=vuoto('ombr',(X+4.6,5.2,0)); bastone((0,0,0),(0,0,2.9),.06,.06,M('#FFFFFF'),r); [cono((0,0,2.8),1.7-.42*i,1.7-.42*(i+1),.24,M(['#FF6FA0','#FFFFFF'][i%2]),r,rot=(0,0,0),bordo=.03).__setattr__('location',(0,0,2.7+.22*i)) for i in range(4)]
        for x,y,c in ((-3.2,-1.2,'#FF8FC0'),(1.2,-3.6,'#FF9A3C')): [palla((X+x+.14*math.cos(a),y+.12*math.sin(a),.06),(.12,.1,.05),M(c),bordo=.015,seg=12) for a in (.3,1.56,2.8,4.07,5.3)]
    else:
        r=vuoto('circo',(X-3.4,12,0)); 
        for i in range(16): a=2*math.pi*i/16; scatola((3.4*math.cos(a),3.4*math.sin(a),1.5),(1.38,.3,3.0),M(['#FF5A6A','#FFFFFF'][i%2]),r,rot=(0,0,a+math.pi/2),r=.04,bordo=.03)
        for i in range(4): cono((0,0,3.2+.75*i),3.9-.95*i,3.9-.95*(i+1),.75,M(['#FF5A6A','#FFFFFF'][i%2]),r,bordo=.03,v=32)
        bastone((0,0,6),(0,0,7.0),.05,.05,M('#A9713F'),r); scatola((.45,0,6.8),(.9,.05,.45),M('#FFD23C'),r,r=.02)
        casa(X+4.6,9.5,-.2,'#9FD8FF','#3C7BEA',h=2.8,tipo=2); albero(X+8.6,9,1.6); albero(X+1.6,10.5,1.8,'#46B36A',1); albero(X-9.5,9,1.5)
        for i in range(10): x=X-7+1.55*i; palla((x,4.6,2.7-.35*math.sin(math.pi*((i%5)/4))),.16,M(['#FFC928','#4CCB5F','#3FA9F5','#FF8FC0'][i%4]),bordo=.02,seg=14)
def festa():
    C6=['#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0']
    for k in (-1,1):
        bastone((k*3.1,-.6,0),(k*3.1,-.6,5.6),.08,.07,mat('#FFFFFF'))
        for i,(dx,dz) in enumerate(((0,0),(.42,.3),(-.38,.34),(.05,.7),(.5,.95),(-.3,1.05))): palla((k*3.0+dx,-.8-.1*(i%2),4.9+dz),(.3,.3,.36),mat(C6[(i+(k>0)*3)%6]),bordo=.03)
    for r_,z0,n in ((0,5.5,13),(1,4.75,13)):
        for i in range(n):
            x=-3.0+6.0*i/(n-1); z=z0-(.55 if not r_ else .4)*(1-(x/3.0)**2); o=cono((x,-.6,z-.17),.21,.01,.4,mat(C6[(i+r_*2)%6]),rot=(math.pi,0,0),v=4,bordo=.025); o.scale=(1,.25,1)
        filo([(-3.1,-.6,z0+.05),(-1.5,-.6,z0-.45 if not r_ else z0-.3),(0,-.6,z0-.58 if not r_ else z0-.42),(1.5,-.6,z0-.45 if not r_ else z0-.3),(3.1,-.6,z0+.05)],.025,mat(INK,luce=0))
SET={}; FESTA=[]; ORA=[None]
def nuovi(f,*a): prima=set(D.objects); f(*a); return [o for o in D.objects if o not in prima and o.type!='EMPTY']
def luogo(t):   # si disegna solo il posto inquadrato: fotogrammi piu' veloci
    for o in FESTA: o.hide_render=t<S_FI
    k='citta' if t<TAG['rana'] or t>=S_CA else [n for n in CODA if t>=TAG[n]][-1]
    if k!=ORA[0]:
        for n,l in SET.items():
            for o in l: o.hide_render=o.hide_viewport=n!=k
        ORA[0]=k
def _fine_(o,m,pad): K._fine(o,m,pad,(0,0,0),(0,0,0),.03,False)
pulisci()
def monta(largo,camp):
    global grad,cam,lib,ni,ti,bus,A,M,gocce,fumo
    cam=scena(largo,camp); gruppo_mondo(); SET['citta']=nuovi(citta); scatola((350,20,-.35),(380,130,.6),mat('#8EDB74','mondo'),r=.01,bordo=0).location.z=-.33
    for k in ('rana','maiale','leone','polpo','elefante'): SET[k]=nuovi(fondo,XF[k],k)
    grad=scatola((0,0,-60),(5.4,1.5,.6),mat('#FFD23C'),r=.1); lib=libro(); FESTA[:]=nuovi(festa); ni=Bimbo('nina'); ti=Bimbo('tito'); bus=Autobus(); A={'rana':Rana('rana'),'maiale':Maiale('maiale'),'leone':Leone('leone'),'polpo':Polpo('polpo'),'elefante':Elefante('elefante'),'pulcino':Pulcino('pulcino')}
    M={k:Matita(c) for k,c in (('bus','#FF4B4B'),('rana','#4CCB5F'),('maiale','#FF9CC2'),('leone','#FFA32E'),('polpo','#A46BF5'),('elefante','#4C9BFF'),('pulcino','#FFD52E'))}; random.seed(7)
    col=['#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0']; gocce=[(palla((0,0,-50),.12+.04*(i%4),mat(col[i%6]),seg=16),random.random(),random.uniform(-math.pi,math.pi),random.uniform(.5,1.5),random.uniform(2.2,4.6)) for i in range(54)]
    fumo=[palla((0,0,-50),1,mat('#FFFFFF',luce=.45),seg=18) for i in range(9)]
POSTI={'ni':(-.56,-1.3,.2),'ti':(.56,-1.3,.2),'rana':(-.58,-.15,.75),'maiale':(.55,-.15,.68),'leone':(-.6,.72,1.12),'polpo':(.6,.72,1.2),'elefante':(0,1.72,1.4)}; SC={'elefante':.86}
CODA=['rana','maiale','leone','polpo','elefante']
def via(*o):
    for x in o: getattr(x,'root',x).location=(0,0,-60)
def cielo(v): VAL['cielo'].outputs[0].default_value=v
def azzera(t):
    grad.location=(0,0,-60); lib.location=(0,0,-60); via(bus,*A.values(),*M.values()); [sfera(i,(0,0,0),-9) for i in range(3)]; cielo(-1); riempi('bus',1)
    for g in gocce: g[0].location=(0,0,-50); g[0].scale=(1,1,1)
    for g in fumo: g.location=(0,0,-50)
    for m in M.values(): m.root.scale=(1,1,1)
    bus.root.scale=(1,1,1); bus.f.occhi(batti(t,1.1),.1,0); bus.f.ciglia(.1,.3); bus.f.bocca(parla(t,'bu')*.9)
    for i,(n,a) in enumerate(A.items()):
        c={'maiale':'ma'}.get(n,n[:2]); a.root.scale=(1,1,1); a.root.rotation_euler=(0,0,0); a.gira.rotation_euler=(0,0,0); riempi(n,1); a.corpo.scale=(1,1,1); a.corpo.rotation_euler=(0,0,0); a.capo(.03*math.sin(t*2.3+i),0,.05*math.sin(t*1.9+i*2)); a.braccia((.05,.2),(.05,.2)); a.f.occhi(batti(t,i*.6)); a.f.ciglia(.1,.3); a.f.bocca(parla(t,c))
    A['polpo'].muovi(t); A['elefante'].naso(.1,t); A['elefante'].orec(.15*math.sin(t*5))
    for b,s,c in ((ni,0,'ni'),(ti,1.4,'ti')): b.root.scale=(1,1,1); b.capo(.03*math.sin(t*2+s),0,.03*math.sin(t*1.7+s)); b.braccia((.05,.18),(.05,.18)); b.gambe(); b.f.occhi(batti(t,s)); b.f.ciglia(); b.f.bocca(parla(t,c)); b.busto.scale=(1,1,1+.012*math.sin(t*5+s)); b.busto.rotation_euler=(0,0,0); b.root.rotation_euler=(0,0,0)
def salta(b,t,a,h=.45,d=.42,n=1):
    x=(t-a)/d
    if 0<=x<n: x%=1; b.root.location.z+=h*4*x*(1-x); k=.1*math.sin(math.pi*2*x-math.pi/2); (b.busto if hasattr(b,'busto') else b.corpo).scale=(1-k*.6,1-k*.6,1+k)
def balla(b,t,s=0,h=.3):
    x=(tempo(t)+s)%1; b.root.location.z+=h*4*x*(1-x); k=.09*math.sin(math.pi*2*x-math.pi/2); (b.busto if hasattr(b,'busto') else b.corpo).scale=(1-k*.6,1-k*.6,1+k)
def chi_e(n): return ni if n=='ni' else ti if n=='ti' else A[n]
def a_bordo(t,lista,su_=0.,festa=0.,sguardo=None):
    """tutti seduti: ondeggiano a tempo; su_ = spavento (mani in alto, occhi grandi); festa = saltano"""
    for i,n in enumerate(lista):
        b=chi_e(n); x=(tempo(t)+.5*(i%2))%1; dz=(.03+.22*festa)*4*x*(1-x); bus.siedi(b,POSTI[n],dz,0,SC.get(n,.8))
        l=.07*math.sin(math.pi*(tempo(t)+i%2)); (b.busto if n in ('ni','ti') else b.corpo).rotation_euler=(0,l*(1+festa),0); w=.25*math.sin(t*10+i*2)
        if su_ or festa: k=max(su_,festa); b.braccia((0,.2+(2.2+w)*k),(0,.2+(2.2-w)*k)); b.f.bocca(max(parla(t,n[:2]),.85*su_+.6*festa)); b.f.ciglia(.45*k,.3)
        if su_: b.f.occhi(1,0,0,1+.14*su_)
        elif sguardo: b.f.occhi(batti(t,i*.7),*sguardo)
        if n in ('ni','ti'): b.gambe(1.3,1.3) if False else None
        if n=='polpo': b.muovi(t,.9*max(su_,festa)+.05)
        if n=='elefante' : b.naso(max(su_,festa)*.9,t); b.orec(.35*math.sin(t*11)*max(su_,festa)+.1)
def pastello(t,a,m,chi,v,P,giro=1,s=.62):
    """il bambino cavalca la matita e colora l'animale a (disegno piatto in P)"""
    x=P[0]+(-a.mezzo+2*a.mezzo*v)*giro*1.0; z=P[2]+a.alto*(.5+.34*math.sin(t*19)*(1 if 0<v<1 else 0)); m.root.scale=(s,)*3; m.root.location=(x,P[1]-.2,z); m.root.rotation_euler=(.95,-.75*giro+.06*math.sin(t*19+1),0)
    chi.root.scale=(s*1.12,)*3; chi.metti(x-1.2*giro*s,P[1]-1.2*s,z+.62*s,.35*giro); chi.gambe(.75,.75); chi.braccia((1.1,.2),(1.3,.1)); chi.capo(.05,.15*giro,.12*math.sin(t*8.5)); chi.f.bocca(.7)
def spruzzo(t,t0,o,n=30,vel=1.,sc=1.,g=7.,vita=.75,dietro=0):
    s_=t-t0
    if s_<=0: return
    for i,(q,r0,az,el,ve) in enumerate(gocce[:n]): d=ve*s_*vel*(.5+.5*r0); q.location=(o[0]+d*math.cos(az),o[1]-abs(d*math.sin(az))*(.7 if not dietro else -.35)+dietro,max(.08,o[2]+el*ve*s_*vel-g*s_*s_*.5*2)); k=(1-lim((s_-vita)/.3))*sc; q.scale=(k,)*3
def nuvolette(t,t0,o,dx=1.,forza=1.,vita=.6):
    s_=t-t0
    if 0<s_<vita:
        for i,q in enumerate(fumo): a=i*2.4; r=(.5+1.0*s_/vita)*forza; k=.32*forza*math.sin(math.pi*min(1,s_/vita*1.0+.12)); q.location=(o[0]+r*math.cos(a)*dx,o[1]+r*math.sin(a)*.6,o[2]+.25*(i%3)*forza+s_*.5); q.scale=(max(.001,k),)*3
def tremore(t,a,f=.1): s_=t-a; return (f*math.exp(-5*s_)*math.sin(s_*70),f*math.exp(-5*s_)*math.cos(s_*61)) if s_>0 else (0,0)
YAW=.62; BP=(.4,1.1)
# ---- le fermate
FE={'rana':('','ra1','ni',1,['ti']),'maiale':('','ma1','ti',-1,['ni','rana']),'leone':('','le1','ni',1,['ti','rana','maiale']),'polpo':('','po1','ti',-1,['ni','rana','maiale','leone']),'elefante':('','a8','ni',1,['ti','rana','maiale','leone','polpo'])}
def ferma(t,n,fine):
    co,ve,chi,giro,gia=FE[n]; X=XF[n]; a=A[n]; c=chi_e(chi); t0=TAG[n]; tc=TC[n]; tp=POP[n]; ts=SALE[n]; tg=GIU[n]; P=(X-1.15,-3.0,.1) if n!='elefante' else (X-1.0,-3.0,.04); s_=t-tp; altro=ti if chi=='ni' else ni; co_=chi_e(chi)
    arr=1-math.exp(-7*(t-t0)) if n!='rana' else 1-math.exp(-7*(t-t0)); fr=smorza(t-t0-.28,6,2.4); atter=smorza(t-tg,7,2.8)*(.55 if n!='elefante' else 1)
    sfera(0,(X-.5,-1,.5),-1+66*su(t,tp,tp+1.25)**1.4); cielo(-.2+1.7*su(t,tp+.1,tp+1.0))
    imp=0
    if n=='elefante' and t>tg: x=t-tg; imp=.44*(1-math.exp(-7*x)*math.cos(11*x))
    bus.metti(X+BP[0]-9*(1-arr),BP[1],YAW,imp+.10*fr*-1,-.22*atter+.05*fr,-(1-arr)*20)
    a_bordo(t,gia+([chi] if t>tp+.25 else []),0,.0,(-.7,-.4)); bus.f.occhi(batti(t,.9),-.7 if t<ts else (0,.8)[t>tg-.2],-.3 if t<ts else .5)
    # il disegno
    v=u(t,tc+.02,tp-.08); a.root.location=P; a.gira.rotation_euler=(0,0,.3)
    if t<tp: riempi(n,v); a.root.scale=(1,.03,1); a.f.occhi(.05); a.f.bocca(0); a.capo(); a.corpo.scale=(1,1,1)
    elif t<ts:
        a.root.scale=(1,max(.03,molla(s_*1.3,6,2.)),1); a.schiaccia(.16*smorza(s_,5,3)); a.f.occhi(1,0,0,1+.12*math.exp(-3*s_)); a.root.location=(P[0],P[1],P[2]+.5*max(0,math.sin(min(1,s_/.32)*math.pi))); par=parla(t,{'maiale':'ma'}.get(n,n[:2])); a.f.bocca(par); a.f.ciglia(.3,.3)
        if n=='rana': a.braccia((.3,.3+.5*par),(.3,.3+.5*par)); a.root.location.z+=.12*par
        if n=='maiale': a.capo(-.12*par,0,.1*math.sin(t*14)); a.braccia((.2,1.5),(.2,1.5)); a.corpo.rotation_euler=(0,.1*math.sin(t*14),0)
        if n=='leone': q=su(t,T[ve]-.05,T[ve]+.12)*(1-su(t,T[ve]+.95,T[ve]+1.1)); a.capo(-.28*q,.03*math.sin(t*60)*q,.03*math.cos(t*55)*q); a.f.bocca(max(.1,1.5*q),1.3); a.f.occhi(.05 if q>.5 else 1); a.criniera.scale=(1+.2*q+.03*math.sin(t*50)*q,)*3; a.braccia((.4*q,.3+1.6*q),(.4*q,.3+1.6*q))
        if n=='polpo': a.muovi(t*1.5,su(t,tp+.05,tp+.3)); a.capo(0,0,.12*math.sin(t*9))
        if n=='elefante': q=su(t,T[ve]-.1,T[ve]+.2); a.naso(q,t); a.orec(.45*math.sin(t*12)*q); a.braccia((0,.3+1.8*q),(0,.3+1.8*q)); a.f.bocca(max(.5*q,par)); k=su(t,ts-.3,ts); a.schiaccia(-.22*k+.16*smorza(s_,5,3))
    else:
        x=u(t,ts,tg); sz=SC.get(n,.8); bus.siedi(a,POSTI[n],0,0,sz); S=tuple(a.root.location); E=tuple(a.root.rotation_euler)
        if x<1:
            h={'rana':2.6,'maiale':1.9,'leone':1.9,'polpo':2.0,'elefante':3.1}[n]; a.root.location=mix(P,S,x); a.root.location.z+=h*4*x*(1-x); a.root.scale=(1+(sz-1)*x,)*3; e=mix((0,0,.3),E,dolce(x)); a.gira.rotation_euler=(0,0,0); a.root.rotation_euler=(e[0],e[1],e[2]+(6.283*x if n in ('polpo',) else 0)); a.schiaccia(.18*math.cos(math.pi*x)); a.braccia((0,2.4),(0,2.4)); a.f.bocca(.9); a.f.occhi(1,0,0,1.1)
            if n=='maiale': g=vuoto_centro(a,.75*(1+(sz-1)*x),-6.283*x)
            if n=='polpo': a.muovi(t*2,1.)
            if n=='elefante': a.naso(1,t); a.orec(.8*math.sin(t*22))
        else: a_bordo(t,[n],0,.7*(1-su(t,tg+.1,tg+.5)))
    if n=='leone' and T[ve]-.05<t<T[ve]+1.05:   # il ruggito spettina tutti
        for b in gia+['ni']: o=chi_e(b); o.capo(-.25,.1*math.sin(t*40+len(b)),.1); o.f.occhi(.05); o.f.bocca(.4)
        bus.metti(X+BP[0]+.12,BP[1],YAW,.05,.02*math.sin(t*50)); bus.f.occhi(.05); bus.f.ciglia(.5,.3); bus.f.bocca(.5)
    if t<tp+.05: pastello(t,a,M[n],c,v,P,giro) if t>tc-.12 else None
    if t<=tc-.12: M[n].root.location=(P[0]+a.mezzo+.5+.45,P[1]-.6,.75+.1*math.sin(t*8)); M[n].root.scale=(.62,)*3; M[n].root.rotation_euler=(.3,.35,0); c.root.scale=(.78,)*3; c.metti(P[0]+a.mezzo+.5,P[1]-.35,0,-.35); c.braccia((.1,.3),(1.5,.2)); c.f.bocca(max(.5,parla(t,chi))); salta(c,t,t0+.35,.35,.38,2)
    elif tp+.05<=t<tp+.25: x=u(t,tp+.05,tp+.25); c.root.location.z=-60
    spruzzo(t,tp,(P[0],P[1],a.alto*.6),30,1.35 if n!='elefante' else 1.8,dietro=.55)
    if n=='elefante' and t>tg-.02: nuvolette(t,tg,(X-1.0,2.6,.2),1.3,1.6,.7)
    elif n!='elefante' and t>tg: nuvolette(t,tg,(S[0],S[1],S[2]+.1),.7,.55,.4)
    # camera: arrivo largo, poi vicino sul disegno, poi largo sul salto
    if n=='elefante':
        z1=su(t,tc-.3,tc+.1); z2=su(t,ts-.1,ts+.35); e=tremore(t,tg,.3); L=((X+.2,-15.2,3.2),(X-.0,0,1.75)); N_=((X-.8,-12.9,1.9),(X-.8,-3,1.55)); G2=IMP(X); p=mix(mix(L[0],N_[0],z1),G2[0],z2); m=mix(mix(L[1],N_[1],z1),G2[1],z2); guarda(cam,(p[0]+e[0],p[1],p[2]+e[1]),m,29); return
    vic={'rana':((X-1.3,-10.9,1.7),(X-1.4,-3,1.15)),'maiale':((X-1.2,-10.8,2.4),(X-.75,-3,1.15)),'leone':((X-1.5,-11.6,1.1),(X-1.35,-3,1.45)),'polpo':((X-.5,-11.0,2.4),(X-.75,-3,1.15))}[n]
    lar=((X+.1,-14.4,3.2),(X-.1,0,1.55)); alt=((X+.4,-14.0,4.0),(X+.1,0,2.2)); e=tremore(t,tp,.07)
    if t<tc-.12: z=u(t,t0,tc); p,m=lar[0],lar[1]; p=(p[0],p[1]+1.0*z,p[2])
    elif t<(ts-.05 if n!='leone' else T[ve]-.05): z=u(t,tc-.12,ts); p,m=vic; p=(p[0],p[1]+.7*z,p[2])
    elif n=='leone' and t<ts-.05: p,m=((X+.2,-13.6,2.5),(X-.0,0,1.8)); e=(.05*math.sin(t*63),.05*math.cos(t*57))
    else: p,m=alt
    guarda(cam,(p[0]+e[0],p[1],p[2]+e[1]),m,30 if t>=ts-.05 or t<tc-.12 or n=='leone' else 33)
def IMP(X): return ((X+.6,-15.4,5.0),(X+.15,0,2.75))
def vuoto_centro(a,h,ang):   # capriola attorno al centro del corpo
    c=Vector((0,0,h)); e=a.root.rotation_euler.copy(); from mathutils import Matrix
    R=Matrix.Rotation(e.z,3,'Z')@Matrix.Rotation(ang,3,'X'); a.root.rotation_euler=R.to_euler(); a.root.location+=c-R@c
TUTTI=['ni','ti']+CODA
def pagina(yaw=.55): bus.metti(0,0,yaw); bus.root.location=(0,-.06,1.35); bus.root.scale=(1.0,.03,1.0)
def stato(t):
    luogo(t); azzera(t); P=T
    if t<P['a2']-.05:   # 1-2. il disegno sul libro gigante, si colora di rosso
        lib.location=(0,.2,.45); pagina(); a=P['co1']; v=u(t,a+.05,a+1.3); riempi('bus',v); bus.f.occhi(.05); bus.f.bocca(0); m=M['bus']
        if t<a-.1:
            x=su(t,0,.55); ni.metti(-1.25-1.5*(1-x),-3.0,0,.2+1.2*(1-x)); ti.metti(1.25+1.2*(1-x),-2.9,0,-.2-1.2*(1-x)); [b.gambe(.7*math.sin(t*20)*(1-x),-.7*math.sin(t*20)*(1-x)) for b in (ni,ti)]
            for b in (ni,ti): b.braccia((0,2.4),(0,2.4)); b.f.bocca(.7)
            salta(ni,t,.55,.45,.42,4); salta(ti,t,.65,.4,.42,4); m.root.location=(0,-2.9,.05+.1*abs(math.sin(t*6))); m.root.scale=(.6,)*3; m.root.rotation_euler=(.1,.12*math.sin(t*4),t*2)
            z=su(t,0,a-.1); guarda(cam,mix((1.4,-9.2,1.5),(.3,-13.0,2.4),z),mix((0,-.5,2.2),(0,0,2.55),z),30)
        else:
            f=-2.6-.5+v*(5.2+1); x=lim(f,-2.5,2.5); z=2.5+.8*math.sin(t*17)*(1 if 0<v<1 else 0); m.root.location=(x,-.25,z); m.root.rotation_euler=(.95,-.75+.06*math.sin(t*17+1),0); ni.metti(x-1.2,-1.35,z+.72,.35); ni.gambe(.75,.75); ni.braccia((1.1,.2),(1.3,.1)); ni.capo(.05,.15,.12*math.sin(t*8.5)); ni.f.bocca(max(.6,parla(t,'ni')))
            ti.metti(1.6,-2.9,0,-.4); ti.braccia((0,2.4),(0,2.4)); ti.f.bocca(.7); ti.f.occhi(1,-.2,.9); ti.capo(-.3,.1); salta(ti,t,a,.35,.4,4); guarda(cam,(.5,-12.1,2.5),(0,0,2.75),31)
    elif t<USC:   # 3. canzoncina: si sveglia
        lib.location=(0,.2,.45); pagina(); o1=P['a2']+W['a2'][3]; o2=o1+.4; k1=u(t,o1,o1+.14); k2=u(t,o2,o2+.12); lato=1 if int(tempo(t)+10)%2 else -1; x=(tempo(t)+10)%1; bus.f.occhi((k1,k2),0 if t<o2 else .6*math.sin((t-o2)*8),-.3,1+.1*k2); bus.f.ciglia(.3*k1,.3); bus.f.bocca(.5*k2)
        for b,x0,g in ((ni,-1.12,.25),(ti,1.12,-.25)): b.metti(x0,-3.2,0,g); b.braccia((0,2.3+.25*lato),(0,2.3-.25*lato)); b.busto.rotation_euler=(0,.13*lato*math.sin(math.pi*x),0); balla(b,t,0,.28); b.f.ciglia(.3); b.f.bocca(.6); b.capo(0,0,.1*lato)
        z=su(t,o1-.25,o1+.3); guarda(cam,mix((0,-12.8,2.0),(.1,-11.4,2.4),z),mix((0,-1.5,2.0),(.1,0,2.35),z),30)
    elif t<TAG['rana']:   # 4. salta fuori: bip bip, chi sale?
        lib.location=(0,.2,.45); a=USC; x=u(t,a,a+.5); bus.metti(.2*x,-1.9*dolce(x),.55,.12*math.sin(math.pi*x)+.0,-.25*smorza(t-a-.5,6,2.6)-.07*parla(t,'bu')*.6*-1); bus.root.location.z=1.35*(1-x)+2.2*x*(1-x); bus.root.scale=(1,max(.03,.03+.97*molla((t-a)*1.2,6,2.)) if t>a else .03,1); bus.f.occhi(1,0,-.1,1.08); bus.f.ciglia(.35,.3); bus.f.bocca(max(.25,parla(t,'bu')))
        sfera(0,(0,-2,.2),-1+7.5*su(t,a+.4,a+.95)); nuvolette(t,a+.48,(.2,-2.6,.1),1.8,1.2,.55); e=tremore(t,a+.5,.09); c0=P['bu1']+W['bu1'][2]+.1
        for i,(b,k,sx) in enumerate(((ni,'ni',-1),(ti,'ti',1))):
            j=c0-.25+.14*i; q=u(t,j,j+.55); O=(sx*2.0-.1,-4.1,0); 
            if q<=0: b.metti(*O,-sx*.5+0); b.root.rotation_euler=(0,0,-sx*.6+(math.pi if False else 0)); b.braccia((0,2.3),(0,2.3)); b.f.bocca(.8); salta(b,t,a+.3+.08*i,.42,.4,4); b.f.occhi(1,sx*-.6,.3)
            else:
                b.root.scale=(1,1,1); bus.siedi(b,POSTI[k],0,0,.8); S=tuple(b.root.location); E=tuple(b.root.rotation_euler); b.root.location=mix(O,S,q); b.root.location.z+=2.2*4*q*(1-q); b.root.scale=(1-.2*q,)*3; b.root.rotation_euler=mix((0,0,-sx*.6),E,q); b.braccia((0,2.5),(0,2.5)); b.f.bocca(.9)
        guarda(cam,(.3+e[0],-14.2,2.9+e[1]),(.05,-1.5,1.85),29)
    elif t<TAG['maiale']: ferma(t,'rana',0)
    elif t<TAG['leone']: ferma(t,'maiale',0)
    elif t<TAG['polpo']: ferma(t,'leone',0)
    elif t<TAG['elefante']: ferma(t,'polpo',0)
    elif t<C2: ferma(t,'elefante',0)
    elif t<TAG['pulcino']:   # 9. si impenna!
        ferma(t,'elefante',0); X=XF['elefante']; q=su(t,C2,C2+.15)*(1-.5*su(t,P['a9'],P['a9']+.4)); x=t-C2; imp=.44*(1-math.exp(-7*x)*math.cos(11*x))+.03*math.sin(t*7)*u(t,C2+.6,C2+1); prova=t>P['a9']+W['a9'][4]; bus.metti(X+BP[0]+(.06*math.sin(t*38) if prova else 0),BP[1],YAW,imp,-.12*smorza(x,5,3),-t*22 if prova else 0)
        a_bordo(t,TUTTI,q,0); bus.f.occhi(1,0,-.9,1.12); bus.f.ciglia(.6,.5); bus.f.bocca(max(.35,parla(t,'bu'))); A['elefante'].f.occhi(1,0,-.4,1.05); nuvolette(t,C2,(X-.6,2.8,.2),1.4,1.6,.7)
        if prova: nuvolette(C2+((t-C2)%.45),C2,(X-.9,3.0,.2),1.2,1.1,.5)
        e=tremore(t,C2,.3); p,m=IMP(X); b0=P['bu2']-.08; b1=P['a9']-.1
        if t<b0: guarda(cam,(p[0]+e[0],p[1],p[2]+e[1]),m,29)
        elif t<b1: z=u(t,b0,b1); N_=bus.M@Vector((0,-1.6,1.6)); guarda(cam,(N_[0]+1.2,N_[1]-7.4+.5*z,N_[2]-.3),(N_[0]-.3,N_[1],N_[2]+.35),30)   # primo piano: chiede aiuto
        else: z=su(t,b1,TAG['pulcino']); guarda(cam,(X+3.4-2.6*z,-14.6-.6*z,2.2+2.2*z),(X+.1,0,2.6),29)   # di lato e dal basso: si vede bene che e' alzato davanti
    elif t<S_CA:   # 10. il pulcino
        X=XF['pulcino']; a=A['pulcino']; sfera(0,(X-.5,-1,.5),60); cielo(1.6); tp,ts,tg=POP['pulcino'],SALE['pulcino'],GIU['pulcino']; cad=u(t,C3-.36,C3)**2.2; x=t-C3; imp=(.44+.025*math.sin(t*6)-.05*smorza(t-tg,4,2)-.07*su(t,tg+.1,C3-.4))*(1-cad); molle=-.3*smorza(x,5,2.6); bus.metti(X+BP[0],BP[1],YAW,imp,molle)
        fe=su(t,C3+.05,C3+.3)*(1-.45*su(t,P['a12']-.1,P['a12']+.2)); pau=.9*u(t,C3-.36,C3-.2)*(1-u(t,C3,C3+.1)); a_bordo(t,TUTTI,pau,fe,(-.6,-.9) if t<ts else (0,-.5)); bus.f.occhi(batti(t,.5) if t<C3+.1 else 1,-.6 if t<ts else 0,-.9 if t<ts else (.9 if t<C3 else .7),1.05); bus.f.ciglia(.4,.5); bus.f.bocca(.15 if t<C3 else .8)
        PP=(X-1.45,-4.2,.05); v=u(t,TC['pulcino'],tp-.06); a.root.location=PP; a.gira.rotation_euler=(0,0,.15); s_=t-tp; NASO=(0,-1.92,2.36)
        if t<tp:
            riempi('pulcino',v); a.root.scale=(1.25,.05,1.25); a.f.occhi(batti(t,.3),0,0,1.1); a.f.ciglia(.3,.5); a.f.bocca(parla(t,'pu')); a.capo(0,0,.12*math.sin(t*4))
            if t>TC['pulcino']-.1: pastello(t,a,M['pulcino'],ti,v,PP,-1,.5)
            else: ti.root.scale=(.8,)*3; ti.metti(X-.15,-4.3,0,-.75); ti.capo(.15,-.2); ti.braccia((.2,.3),(.9,.4)); ti.f.occhi(batti(t,.2),-.5,-.6); ti.f.ciglia(.35)
        elif t<tg:
            a.root.scale=(1.25,1.25*max(.05,molla(s_*1.3,6,2.)),1.25); a.schiaccia(.16*smorza(s_,5,3)); a.f.bocca(parla(t,'pu')); w=.8*math.sin(t*34); a.braccia((0,1.2+w),(0,1.2+w)); N_=bus.M@Vector(NASO); hop=[(PP,ts,ts+.34,.6),((X-.75,-3.4,.05),ts+.34,ts+.68,.7),((X+.2,-3.0,.05),ts+.68,tg,1.7)]; fin=[hop[1][0],hop[2][0],tuple(N_)]
            for (o,i0,i1,h),d in zip(hop,fin):
                if i0<=t<i1: q=u(t,i0,i1); a.root.location=mix(o,d,q); a.root.location.z+=h*4*q*(1-q); a.root.rotation_euler=(0,0,.5); k=.16*math.cos(2*math.pi*q); a.schiaccia(-k); a.f.occhi(1,0,.5,1.05)
        else:
            a.root.location=bus.M@Vector((NASO[0],NASO[1],NASO[2]*(1+bus.k))); a.root.rotation_euler=bus.e; a.root.scale=(1.25,)*3; a.schiaccia(.2*smorza(t-tg,6,3)); a.f.occhi(1 if t<C3 or t>C3+.5 else .05,0,0,1.12 if t<C3 else 1); a.f.ciglia(.4,.3); a.braccia((0,.3),(0,.3)); a.f.bocca(0)
            if t>C3: a.braccia((0,1.6+.8*math.sin(t*26)),(0,1.6+.8*math.sin(t*26))); a.f.bocca(.7); x_=(tempo(t))%1; a.root.location.z+=.3*4*x_*(1-x_)
        spruzzo(t,tp,(PP[0],PP[1]-.3,.5),26,.8,.7) if t<C3 else spruzzo(t,C3,(X+1.4,-1.2,2.2),54,2.2,1.4,8,1.0); nuvolette(t,C3,(X+1.8,-1.3,.15),1.6,1.6,.6)
        e=tremore(t,C3,.28)
        if S_LE<=t<S_PU: z=u(t,S_LE,S_PU); N_=bus.M@Vector((-.5,.5,3.1)); A['leone'].capo(.12,-.55,.1*math.sin(t*5)); A['leone'].f.occhi(batti(t,.3),-.2,-.5); A['leone'].f.bocca(max(.2,parla(t,'le'))); A['leone'].braccia((.3,.3),(1.2,.5)); guarda(cam,(N_[0]-1.9,N_[1]-5.3+.35*z,N_[2]+1.0),(N_[0]-.35,N_[1],N_[2]+.15),29)
        elif t<ts-.02: z=u(t,TAG['pulcino'],ts); guarda(cam,(X-.9,-10.6+.8*z,.9),(X-.7,-3.5,1.5),29)
        elif t<P['a12']-.12: z=su(t,ts,ts+.5); guarda(cam,(X+.5+e[0],-15.6,3.8+e[1]),(X+.15,0,2.6),29)
        else: z=u(t,P['a12'],S_CA); N_=bus.M@Vector((0,-1.6,2.7)); guarda(cam,(N_[0]+1.3,N_[1]-8.0+.5*z,N_[2]+.6),(N_[0]-.35,N_[1]+.6,N_[2]-.1),30)
    elif t<S_FI:   # 11. tutti cantano, la citta' si colora dove passa l'autobus
        z=u(t,S_CA,S_FI); y=27-21*z; x=(tempo(t)+100)%1; lato=1 if int(tempo(t)+100)%2 else -1; bz=.12*4*x*(1-x); bus.metti(.25*math.sin(t*3.2),y,.16*math.cos(t*3.2),0,.05*math.sin(2*math.pi*x),-t*12,bz); bus.root.rotation_euler=(0,0,0); cielo(1.6); sfera(0,(0,y+14,0),40); sfera(1,(0,y+2,0),4+7*z); a_bordo(t,TUTTI,0,.75); bus.f.bocca(max(.3,parla(t,'bu'))); bus.f.occhi(batti(t,.4),0,-.2)
        for n in TUTTI: b=chi_e(n); b.f.bocca(.55); (b.busto if n in ('ni','ti') else b.corpo).rotation_euler=(0,.14*lato*math.sin(math.pi*x),0)
        a=A['pulcino']; a.root.location=bus.M@Vector((0,-1.92,2.36)); a.root.rotation_euler=bus.e; a.root.scale=(1.25,)*3; a.root.location.z+=.35*4*x*(1-x); a.braccia((0,1.5+.8*math.sin(t*24)),(0,1.5+.8*math.sin(t*24))); a.f.bocca(.5)
        guarda(cam,(1.5-1.6*z,y-14.2+1.2*z,4.4),(0,y,2.35),29)
    else:   # 12. la festa: tutti ballano, poi la domanda a chi guarda
        sfera(0,(0,0,0),80); cielo(1.6); q0=P['ti1']-.1; fi=P['ti1']+F['ti1']; z=su(t,S_FI,q0); k=su(t,fi-.25,fi+.05); d=1-.75*su(t,q0-.1,q0+.3); x=(tempo(t)+100)%1; lato=1 if int(tempo(t)+100)%2 else -1; s_=math.sin(math.pi*x); grad.location=(0,-1.75,.33)
        bus.root.scale=(1,1,1); bus.metti(0,1.9,.0,0,.05*math.sin(2*math.pi*x)*d,0,.75); bus.f.occhi(batti(t,.4),0,-.3,1.05); bus.f.bocca(.6); bus.f.ciglia(.3,.3)
        for i,(n,x0,y0,g,sc) in enumerate((('elefante',1.78,-1.75,-.25,.8),('leone',-1.85,-1.8,.25,.85),('maiale',1.72,-3.5,-.25,.82),('rana',-.8,-3.6,.12,.78),('ni',-1.8,-3.5,.3,.85),('pulcino',.0,-4.3,0,1.1),('ti',.74,-3.7,-.1,.85),('polpo',0,0,0,.9))):
            b=chi_e(n)
            if n=='polpo': bus.siedi(b,(0,-1.0,.35),.1*4*x*(1-x)*d,0,.95); b.muovi(t,.35+.5*max(d-.25,k))
            else: b.root.location=(x0,y0,.65 if i<2 else .05); b.root.rotation_euler=(0,0,g+.15*lato*s_*d); b.root.scale=(sc,)*3; balla(b,t,.5*(i%2),.34*d if n!='elefante' else .14*d); (b.busto if n in ('ni','ti') else b.corpo).rotation_euler=(0,.13*lato*s_*d,0)
            su_=2.3+.35*lato; bd=max(0,(d-.25)/.75); b.f.ciglia(.3,.3); b.f.bocca(max(.55*bd,.75*k,parla(t,'ti') if n=='ti' else 0)); b.braccia((.1,.25+(su_-.25)*max(bd,.6*k)),(.1,.25+(su_-.25)*max(bd,.6*k)))
            if n=='ti' and q0<t<fi: b.braccia((1.5,.15),(.1,.3)); b.f.bocca(parla(t,'ti'))
            if n=='elefante': b.naso(.15+.7*max(bd,k),t); b.orec(.3*math.sin(t*9)*max(bd,.3))
        for i,q in enumerate(gocce[:26]): h=(.9*(t-S_FI)+q[1]*9)%9; q[0].location=((-1)**i*(1.0+1.9*abs(q[2])/math.pi)+.1*math.sin(t*3+i),-.5-2*q[1],8.4-h); q[0].scale=(.55,)*3
        guarda(cam,mix((1.6,-16.2,3.6),(0,-14.0,2.7),z),(0,-1.2,2.05),29)
def rendi(f,p): C.scene.render.filepath=p; stato(f/FPS); bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    if sys.argv[1]=='tempi': print({k:round(v,2) for k,v in T.items()},'\nTAG',{k:round(v,2) for k,v in TAG.items()},'POP',{k:round(v,2) for k,v in POP.items()},'GIU',{k:round(v,2) for k,v in GIU.items()},'DUR',round(DUR,2),C2,C3,USC,S_CA,S_FI); sys.exit()
    if sys.argv[1]=='foglio':
        monta(int(sys.argv[2]),6)
        for x in sys.argv[3].split(','): rendi(round(float(x)*FPS),f'/tmp/fo_{float(x):05.2f}.jpg')
    elif sys.argv[1]=='asciutto':   # tutti i fotogrammi senza disegnarli: trova gli errori
        monta(64,1)
        for f in range(int(sys.argv[2]),int(DUR*FPS),4): stato(f/FPS); [float(c) for c in cam.location]
        print('ok',int(DUR*FPS))
    else:
        k,n,o,l=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); os.makedirs(o,exist_ok=True); N=int(DUR*FPS); da=int(os.environ.get('DA','0')); a,b=da+(N-da)*k//n,da+(N-da)*(k+1)//n; monta(l,12)
        for f in range(a,b):
            p=f'{o}/{f:05d}.jpg'
            if not os.path.exists(p): rendi(f,p)
        json.dump({str(f):{} for f in range(a,b)},open(f'{o}/pos-{k:02d}.json','w'))
