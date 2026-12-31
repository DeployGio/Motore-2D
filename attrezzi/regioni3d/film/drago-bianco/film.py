"""Il drago da colorare. python film.py <pezzo> <pezzi> <cartella> <largo>  |  python film.py foglio <largo> t1,t2,...  (fogli di prova)"""
import sys, os, json, math, random
Q=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,Q)
from colora3d import *
V=json.load(open(Q+'/voci.json')); AMP=json.load(open(Q+'/amp.json')); FPS=30
F={v['k']:v['fine'] for v in V}; W={v['k']:[x[0] for x in v['w']] for v in V}
# ---- tempi: inizio di ogni voce
T={}; t=.15
for k,prima in (('a1',0),('ni1',.12),('ti1',.12),('ni2',.35),('ti2',1.15),('ni3',1.0),('a2',1.25),('dr1',.95),('a3',.35),('dr2',.1),('a4',.75),('ni4',.45),('ti3',.75),('a5',.45),('a6',1.15),('ti4',.35)):
    t+=prima; T[k]=t; t+=F[k]
DUR=t+.95; CIU=T['dr2']+W['dr2'][2]+.12
json.dump({'T':T,'DUR':DUR,'CIU':CIU,'FINE':{k:T[k]+F[k] for k in T}},open(Q+'/tempi.json','w'))
def lim(x,a=0,b=1): return max(a,min(b,x))
def u(t,a,b): return lim((t-a)/(b-a)) if b>a else float(t>=a)
def dolce(x): return x*x*(3-2*x)
def su(t,a,b): return dolce(u(t,a,b))
def molla(x,k=5,f=2.2): return 0 if x<=0 else 1-math.exp(-k*x)*math.cos(2*math.pi*f*x)
def mix(a,b,x): return tuple(p+(q-p)*x for p,q in zip(a,b))
def parla(t,*chi):
    for k in T:
        if k[:-1] in chi and T[k]<=t<T[k]+F[k]+.05:
            i=int((t-T[k])*30); a=AMP[k]; return lim(a[min(i,len(a)-1)]*1.5)
    return 0
def batti(t,s=0): x=(t+s)%3.3; return .06 if x<.13 else 1
# ---- mondo
pulisci()
def monta(largo,camp):
    global cam,lib,dr,ni,ti,M,tar,gocce,mac,HI
    cam=scena(largo,camp); gruppo_mondo(); citta(); lib=libro(); dr=Drago(); ni=Bimbo('nina'); ti=Bimbo('tito'); M=[Matita(c) for c in ('#4CCB5F','#FFC928','#FF5A6A')]; tar=Tartaruga(); random.seed(7)
    col=['#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0']; gocce=[(palla((0,0,-50),.13+.045*(i%4),mat(col[i%6]),seg=18),random.random()*.55,random.uniform(-.42,.42),random.uniform(-.1,.55),random.uniform(5,10.5)) for i in range(90)]
    b=mat('#3F8CFF'); T_=ti.testa; mac=[palla((0,-.445,.33),(.085,.07,.075),b,T_,bordo=.018)]+[palla(p,(r,.05,r),mat(c),T_,bordo=.015,rot=(0,0,z),seg=18) for p,r,c,z in (((-.3,-.34,.52),.075,'#FF5A6A',-.7),((.33,-.31,.5),.06,'#4CCB5F',.8),((.12,-.42,.62),.055,'#FFC928',.25))]+[palla((x,-.235,z),(r,.05,r),mat(c),ti.busto,bordo=.015,seg=18) for x,z,r,c in ((-.06,.18,.07,'#B07CFF'),(.13,.3,.05,'#FFC928'))]
def via(*o):
    for x in o: x.root.location=(0,0,-60)
def tutto(v,*k):
    for x in k or ('verde','giallo','rosso'): riempi(x,v)
def cielo(v): VAL['cielo'].outputs[0].default_value=v
def azzera(t):
    for m in M: m.root.scale=(1,1,1)
    via(tar,dr,*M); tutto(0); riempi('tarta',0); cielo(-1); [sfera(i,(0,0,0),-9) for i in range(3)]
    for g in gocce: g[0].location=(0,0,-50); g[0].scale=(1,1,1)
    for m in mac: m.hide_render=t<CIU+.2
    dr.root.scale=(1,.03,1); dr.root.rotation_euler=(0,0,0); dr.gira.rotation_euler=(0,0,.5); dr.vola(0); dr.scod(0); dr.f.occhi(1); dr.f.ciglia(); dr.f.bocca(0); dr.testa.rotation_euler=(0,0,0); dr.corpo.scale=(1,1,1); dr.corpo.rotation_euler=(0,0,0); [setattr(a,'rotation_euler',(0,0,0)) for a in dr.a]
    for b,s,c in ((ni,0,'ni'),(ti,1.4,'ti')): b.capo(.03*math.sin(t*2+s),0,.03*math.sin(t*1.7+s)); b.braccia((.05,.18),(.05,.18)); b.gambe(); b.f.occhi(batti(t,s)); b.f.ciglia(.0); b.f.bocca(parla(t,c)); b.busto.scale=(1,1,1+.012*math.sin(t*5+s)); b.root.rotation_euler=(0,0,0)
def pagina(): dr.root.location=(0,-.06,.95)
def salta(b,t,a,h=.45,d=.42,n=1):
    x=(t-a)/d
    if 0<=x<n: x%=1; b.root.location.z+=h*4*x*(1-x); k=.1*math.sin(math.pi*2*x-math.pi/2); b.busto.scale=(1-k*.6,1-k*.6,1+k)
def colora(t,gruppo,matita,chi,v,giro=1):
    """la matita gigante corre lungo il bordo del colore con chi la cavalca"""
    f=v*(4.2+1)-.5-2.1; x=lim(f-.2,-2.3,2.2); z=2.35+.55*math.sin(t*15)*(1 if 0<v<1 else 0); m=matita.root; m.location=(x,-.22,z); m.rotation_euler=(.95,-.75*giro+.06*math.sin(t*15+1),0); riempi(gruppo,v)
    chi.metti(x-1.2*giro,-1.32,z+.72,.35*giro); chi.gambe(.75,.75); chi.busto.rotation_euler=(0,0,0); chi.braccia((1.1,.2),(1.3,.1)); chi.capo(.05,.15*giro,.12*math.sin(t*7.5))
    return x,z
# ---- le scene
def stato(t):
    azzera(t); P=T; chiN,chiT=ni,ti
    if t<P['ni1']-.06:   # 1. la citta' bianca: si parte vicino ai bimbi e si vola indietro
        pagina(); ni.metti(-.95,-3.2,0,.25); ti.metti(.85,-3.25,0,-.2); M[0].root.location=(-.12,-2.6,.05); M[0].root.rotation_euler=(.1,.16,0); M[0].root.scale=(.62,.62,.62)
        ni.braccia((0,.25),(1.2,.45)); ni.f.bocca(.45 if t<1.2 else 0); ti.braccia((0,2.4),(0,2.4)) if t<1 else ti.braccia((.3,.3),(.3,.3)); salta(ti,t,.05,.35,.45,2); ni.f.occhi(batti(t,1),.2,.3); ti.f.occhi(batti(t,2),-.2,.5)
        e=su(t,.5,P['ni1']-.1); guarda(cam,mix((.5,-9.4,1.7),(4.6,-27,13.5),e),mix((0,-1.5,1.75),(0,1.5,2.2),e),33-6*e)
    elif t<P['ni2']-.12:   # 2. i due bimbi parlano davanti alla pagina
        pagina(); k=t>P['ti1']-.06; ni.metti(-.62,-3.6,0,.5); ti.metti(.62,-3.6,0,-.35); ni.capo(0,.25 if not k else .45,.05); ti.capo(0,-.35 if not k else 0,-.04); ni.f.occhi(batti(t),.5,.1); ti.f.occhi(batti(t,1),-.5 if not k else 0,.1,1.06 if P['ni1']+1.6<t<P['ti1'] else 1)
        a=.35*math.sin(t*6); ni.braccia((.9+a,.5),(.9-a,.5)) if not k else ni.braccia((0,.4),(0,.4))
        if t>P['ni1']+1.6: salta(ni,t,P['ni1']+1.6,.3)
        if k: ti.braccia((.1,.2),(2.5+.2*math.sin(t*14),.35)); salta(ti,t,P['ti1'],.4,.45,2); ti.f.ciglia(.3)
        z=u(t,P['ni1'],P['ni2']); guarda(cam,(-.25+.5*z,-9.3+.7*z,1.75),(0,-3,1.35),39)
    elif t<P['a2']-.35:   # 3. si colora: verde, giallo, rosso
        pagina(); a,b,c=P['ni2'],P['ti2'],P['ni3']; e=P['a2']-.35; riempi('verde',1 if t>b-.12 else 0); riempi('giallo',1 if t>c-.12 else 0)
        if t<b-.12: x,z=colora(t,'verde',M[0],ni,su(t,a+.05,b-.2)*1.0); ti.metti(1.45,-2.9,0,-.45); ti.braccia((0,2.4),(0,2.4)); ti.f.bocca(.6); ti.f.occhi(1,-.2,.9); ti.capo(-.3,.1); salta(ti,t,a+.3,.3,.42,4); guarda(cam,(.6-.5*u(t,a,b),-12.0,2.4),(0,0,2.8),31)
        elif t<c-.12: x,z=colora(t,'giallo',M[1],ti,su(t,b,c-.2),-1); ni.metti(-1.45,-2.9,0,.45); ni.braccia((0,2.4),(0,2.4)); ni.f.bocca(.6); ni.f.occhi(1,.2,.9); ni.capo(-.3,-.1); salta(ni,t,b+.2,.3,.42,4); guarda(cam,(-.9,-10.6,2.7),(0,0,2.75),31)
        else: x,z=colora(t,'rosso',M[2],ni,su(t,c+.05,e-.12)); ti.metti(1.5,-2.8,0,-.45); ti.braccia((0,2.5),(0,2.5)); ti.f.bocca(.8); ti.f.occhi(1,-.2,.9); ti.capo(-.3,.1); salta(ti,t,c+.1,.35,.4,5); guarda(cam,(.5,-11.6,2.2),(0,0,2.8),31)
    elif t<P['dr1']-.62:   # 4. apre un occhio, poi l'altro (primo piano)
        pagina(); tutto(1); o1=P['a2']+W['a2'][2]; o2=P['a2']+W['a2'][6]; k1=u(t,o1,o1+.18); k2=u(t,o2,o2+.14); dr.f.occhi((k1 if not .0 else 1,k2),-.4 if t<o2 else .5*math.sin((t-o2)*7),-.7,1+.08*k2); dr.f.ciglia(.25*k1)
        for b,x,g in ((ni,-.75,2.75),(ti,.85,-2.75)): b.metti(x,-2.6,.0,g); b.capo(-.15)
        z=su(t,P['a2']-.3,P['dr1']-.6); guarda(cam,(0,-7.6+1.2*z,2.5),(.15,0,2.75+.55*z),30)
    elif t<P['a3']-.05:   # 5. esce dalla pagina!
        tutto(1); a=P['dr1']-.5; x=lim((t-a)/.62); pop=max(.03,.03+.97*molla((t-a)*1.0,6,2.0)) if t>a else .03; dr.root.scale=(1,pop,1); dr.root.location=(0,-.06-2.3*dolce(x),.95*(1-x)+2.4*x*(1-x)+.05*x); dr.gira.rotation_euler=(0,0,.5-.42*dolce(x)); q=t-a-.62; s_=.16*math.exp(-6*q)*math.cos(q*17) if q>0 else -.08*x; dr.corpo.scale=(1+s_*.7,1+s_*.7,1-s_)
        sfera(0,(0,-2,.2),-1+7.5*su(t,a+.55,a+1.2)); dr.vola(.3+.35*math.sin(t*11)); dr.scod(t); w=math.sin(t*13); dr.a[1].rotation_euler=(-2.3+.25*w,-.7,0); dr.a[0].rotation_euler=(-.4,.2,0); dr.f.occhi(batti(t,.7),0,-.4,1.05); dr.f.bocca(max(.35,parla(t,'dr'))); dr.testa.rotation_euler=(.08,.08*w,0)
        j=su(t,a+.3,a+.7); ni.metti(-1.3-.35*j,-3.7,0,.9); ti.metti(1.3+.35*j,-3.8,0,-.9); ni.capo(-.2,.35); ti.capo(-.2,-.35)
        for b in (ni,ti): b.braccia((.2,1.2+1.2*j),(.2,1.2+1.2*j)); b.f.bocca(.9); b.f.ciglia(.4); b.f.occhi(1,0,.6,1.1)
        salta(ni,t,a+.35,.4,.4,3); salta(ti,t,a+.42,.45,.4,3); e=.06*math.exp(-5*max(0,q))*math.sin(q*40) if q>0 else 0; guarda(cam,(.35,-12.3,2.2+e),(0,-1.5,2.1+e),30)
    elif t<CIU-.02:   # 6. gli prude il naso... et... et...
        tutto(1); sfera(0,(0,-2,.2),6.5); dr.root.scale=(1,1,1); dr.root.location=(.45,-1.6,.05); dr.gira.rotation_euler=(0,0,-.3); dr.vola(.15); dr.scod(t); p=0
        for i in (0,1): a=P['dr2']+W['dr2'][i]; p=max(p,su(t,a-.1,a+.35)*(1-su(t,a+.75,a+1.1))*(.7+.3*i))
        p=max(p,su(t,CIU-.4,CIU-.06)*1.25); dr.testa.rotation_euler=(-.42*p,.05*math.sin(t*23)*(.4+p),0); dr.f.occhi(1-.72*lim(p) if p<.9 else .05,.1,-.8*(1-p)); dr.f.bocca(max(.75*p,parla(t,'dr')*.6)); dr.f.ciglia(.55*p,-.3*p); dr.corpo.scale=(1+.07*p,1+.07*p,1+.05*p); dr.a[1].rotation_euler=(-1.6*(1-p),.5,0) if t<P['dr2'] else (-.5,-.3,0)
        ni.metti(1.75,-3.5,0,-.7); ti.metti(-1.35,-3.9,0,.7); ni.capo(-.15,-.4); ti.capo(-.2,.35); ni.f.occhi(1,-.3,.6); ti.f.occhi(batti(t,.4),.3,.7,1.05); ni.braccia((.9,.4),(.9,.4)) if t>P['dr2'] else 0; ti.f.bocca(.0); z=u(t,P['a3'],CIU); guarda(cam,(-.3,-13.2+2.6*z,2.3),(.15,-1.8,2.3+.2*z),30+3*z)
    elif t<P['ni4']-.08:   # 7. ETCIU'! il colore scoppia sulla citta'
        s_=t-CIU; tutto(1); dr.root.scale=(1,1,1); r=math.exp(-3*s_); dr.root.location=(1.75+.5*(1-r),-.9,.05); dr.gira.rotation_euler=(0,0,-.95); dr.testa.rotation_euler=(.45*r,0,0); dr.f.occhi(.05 if s_<.75 else batti(t),-.3,-.3,1.1); dr.f.bocca(1.35 if s_<.7 else .5); dr.f.ciglia(.4 if s_>.75 else 0,-.3); dr.vola(.5*r+.1); dr.scod(t,.3); k=.12*math.exp(-5*s_)*math.cos(s_*18); dr.corpo.scale=(1+k,1+k,1-k); dr.a[1].rotation_euler=(-1.5,.4,0) if s_>.9 else (0,0,0)
        sfera(0,(-1,-2.6,.4),5.5+22*su(t,CIU+.05,CIU+1.9)); cielo(-.1+1.3*su(t,CIU+.25,CIU+2.2))
        for i,(g,r0,az,el,ve) in enumerate(gocce):
            x=s_-r0
            if x<=0: continue
            d=ve*x*.75; h=2.35+el*ve*x*.55-3.2*x*x; g.location=(1.05-d*(.82-az*.55),-1.75-d*(.42+az*.8),max(.08,h)); q=1-lim((x-1.1)/.35); q=q if h>.08 else q*.9; g.scale=(q,)*3
        ti.metti(-1.5-.35*su(t,CIU+.15,CIU+.5),-3.7,0,.6); ti.capo(-.1,.2); ti.braccia((.2,1.8),(.2,1.8)); ti.f.occhi(.05 if s_<1.2 else 1,.3,.3,1.1); ti.f.bocca(0 if s_>.9 else .6); ni.metti(2.0,-3.8,0,-.8); ni.braccia((0,2.3),(0,2.3)); ni.f.bocca(.9); ni.capo(-.1,-.2); salta(ni,t,CIU+.5,.35,.42,5)
        e=.12*math.exp(-3.5*s_); z=su(t,CIU+.2,CIU+2.6); guarda(cam,mix((-.3+e*math.sin(t*60),-12.6,2.6+e*math.cos(t*53)),(-1.8,-18.5,5.6),z),(.25-.35*z,-1.2+z,2.3+.4*z),28)
    elif t<P['a5']-.12:   # 8. il naso blu
        tutto(1); sfera(0,(0,0,0),30); cielo(1.3); dr.root.scale=(1,1,1); dr.root.location=(.3,-1.1,.05); dr.gira.rotation_euler=(0,0,.05); dr.scod(t); dr.vola(.15); dr.f.occhi(batti(t,.3),-.2,-.7); dr.f.ciglia(.3,-.35); dr.a[1].rotation_euler=(-1.4,.5,0); dr.a[0].rotation_euler=(-1.4,-.5,0)
        k=t>P['ti3']-.08; ti.metti(.55,-4.0,0,-.15); ni.metti(-.62,-4.1,0,.45); ni.capo(0,.4); ni.braccia((0,.35),(1.35,.75)) if not k else ni.braccia((0,2.2),(0,2.2)); ni.f.occhi(batti(t),.6,0); r=parla(t,'ni')
        a=P['ni4']+W['ni4'][4]+.35; ni.f.bocca(max(r,.8 if t>a else 0))
        if t>a: ni.f.occhi(.05); ni.capo(-.12,.3,.05*math.sin(t*20)); ti.capo(0,-.1,.03*math.sin(t*19)) 
        ti.f.occhi(1,-.1 if t<P['ni4']+1.5 else 0,-.1 if t<P['ni4']+1.5 else -.9,1.08)
        if k: ti.braccia((0,2.5),(0,2.5)); salta(ti,t,P['ti3'],.42,.42,4); salta(ni,t,P['ti3']+.15,.38,.42,4); ti.f.occhi(1,0,.2,1.05); ti.f.bocca(max(.5,parla(t,'ti')))
        z=u(t,P['ni4'],P['a5']); guarda(cam,(.1,-9.9+.5*z,1.8),(-.08,-3.4,1.5),33)
    elif t<P['a6']-.1:   # 9. il volo: la citta' si colora sotto di loro
        a=P['a5']-.12; b=P['a6']-.1; m=a+(b-a)*.6; tutto(1); dr.root.scale=(1,1,1); al=math.sin(t*9)
        if t<m: x=u(t,a,m); y=14-27*x; cx=1.1*math.sin(x*3.4); z=8.4+.5*math.sin(t*4.5)
        else: x=u(t,m,b); an=-1.5+3.0*x; y=-7-5*math.cos(an); cx=4.4*math.sin(an); z=11.5+.8*x
        dr.root.location=(cx,y,z); dr.root.rotation_euler=(-.35,.16*math.cos(x*3.4),0) if t<m else (-.2,-.3,an*.6); dr.gira.rotation_euler=(0,0,.12); dr.vola(-.15+.6*al); dr.scod(t,.25); dr.f.bocca(.6); dr.f.occhi(batti(t),0,-.2)
        for bb,o in ((ni,(-.44,.62,1.82)),(ti,(.44,.72,1.8))):
            v=dr.root.rotation_euler.to_matrix()@Vector(o); bb.root.location=dr.root.location+v; bb.root.rotation_euler=dr.root.rotation_euler; bb.gambe(1.2,1.2); w=.25*math.sin(t*10+o[0]*4); bb.braccia((0,2.4+w),(0,2.4-w)); bb.f.bocca(.85); bb.f.ciglia(.2)
        if t<m: sfera(0,(0,14,0),18); sfera(1,(cx,y+3,0),8.5); sfera(2,(0,(y+14)/2,0),max(6,(14-y)/2+5)); cielo(.75); guarda(cam,(cx*.4+1.1,y-9.6,z+3.1),(cx*.8,y+1.8,z+.75),25)
        else: sfera(0,(0,0,0),12+34*dolce(x)); cielo(1.3); guarda(cam,(3-3*x,-33,20),(0,0,5.2),29)
    else:   # 10. manca la tartaruga
        tutto(1); sfera(0,(0,0,0),70); cielo(1.6); dr.root.scale=(.72,.72,.72); dr.root.location=(1.75,-2.3,.05); dr.gira.rotation_euler=(0,0,-.75); dr.scod(t); dr.vola(.1); dr.f.occhi(batti(t,.3),-.5,.8); dr.testa.rotation_euler=(-.15,0,0); no=P['a6']+W['a6'][1]; bi=P['a6']+W['a6'][2]
        tar.root.scale=(1.02,.03,1.02); tar.root.location=(-.62,-.06,2.35); tar.gira.rotation_euler=(0,0,1.0); an=t>P['ti4']+.75; tar.f.occhi((1,.05) if P['ti4']+F['ti4']+.1<t<P['ti4']+F['ti4']+.55 else 1,0,-.3 if not an else 0); tar.f.bocca(0)
        ni.metti(-1.45,-3.0,0,.35); ti.metti(-.05,-3.3,0,.1); 
        if t<P['ti4']-.05: ni.root.rotation_euler=(0,0,2.7); ti.root.rotation_euler=(0,0,3.3); ni.capo(-.2); ti.capo(-.22,.1*math.sin(t*3)); 
        else: r=su(t,P['ti4']-.05,P['ti4']+.25); ni.root.rotation_euler=(0,0,2.7-2.4*r); ti.root.rotation_euler=(0,0,3.3-3.3*r); ti.braccia((0,.3),(0,.3+2.1*r)); ni.f.bocca(.6 if t>P['ti4']+1 else 0)
        if no<t<bi: ni.braccia((0,1.9),(0,1.9))
        z=su(t,no+.1,bi+.5); z2=su(t,P['ti4']-.1,P['ti4']+.4); guarda(cam,mix(mix((.6,-12.6,2.3),(-.2,-8.6,2.7),z),(.2,-12.2,2.2),z2),mix(mix((0,-1,2.4),(-.1,0,2.9),z),(0,-1,2.55),z2),30)
def rendi(f,p): C.scene.render.filepath=p; stato(f/FPS); bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    if sys.argv[1]=='tempi': print(json.dumps(T),DUR,CIU); sys.exit()
    if sys.argv[1]=='foglio':
        monta(int(sys.argv[2]),6)
        for x in sys.argv[3].split(','): rendi(round(float(x)*FPS),f'/tmp/fo_{float(x):05.2f}.jpg')
    else:
        k,n,o,l=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); os.makedirs(o,exist_ok=True); N=int(DUR*FPS); da=int(os.environ.get('DA','0')); a,b=da+(N-da)*k//n,da+(N-da)*(k+1)//n; monta(l,14)
        for f in range(a,b):
            p=f'{o}/{f:05d}.jpg'
            if not os.path.exists(p): rendi(f,p)
        json.dump({str(f):{} for f in range(a,b)},open(f'{o}/pos-{k:02d}.json','w'))
