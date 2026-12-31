"""Il drago gioca (v2 del drago da colorare). python film.py <pezzo> <pezzi> <cartella> <largo>  |  python film.py foglio <largo> t1,t2,...
Il mondo e i personaggi stanno in ../drago-bianco/colora3d.py"""
import sys, os, json, math, random
Q=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[Q,os.path.join(Q,'..','drago-bianco')]
from colora3d import *
V=json.load(open(Q+'/voci.json')); AMP=json.load(open(Q+'/amp.json')); FPS=30; B_=60/116; PICK=.5*B_+.09
F={v['k']:v['fine'] for v in V}; W={v['k']:[x[0] for x in v['w']] for v in V}; CHI={v['k']:v['chi'] for v in V}
# ---- tempi
T={}; t=.1
def voce(k,prima):
    global t; t+=prima; T[k]=t; t+=F[k]
voce('a1',0); voce('ni1',.12); voce('co1',1.0); voce('ti1',.95); voce('ni2',.8); t+=.62; T['ca1']=t; BAT0=t+PICK; t+=F['ca1']
voce('dr1',.32); voce('ti2',.42); voce('ui1',.12); voce('ui2',.28); voce('ri1',.12); voce('ni3',.42); voce('dr2',1.55); voce('co2',.12); voce('ri3',.05); voce('dr3',.12); voce('ni4',1.05); voce('ri2',.0); voce('ti3',.05)
voce('a2',.35); voce('dr4',.25); t+=2.75; n=math.ceil((t+PICK-BAT0)/B_); T['ca2']=BAT0+n*B_-PICK; t=T['ca2']+F['ca2']; voce('a3',.3); voce('ti4',.4); DUR=t+1.0
C1=T['dr2']+.12; C2=T['dr3']+W['dr3'][1]+.12; C3=T['dr4']+W['dr4'][2]+.12
json.dump({'T':T,'DUR':DUR,'CIU':[C1,C2,C3],'BAT0':BAT0,'CA2':T['ca2']+PICK,'FINE':{k:T[k]+F[k] for k in T}},open(Q+'/tempi.json','w'))
def lim(x,a=0,b=1): return max(a,min(b,x))
def u(t,a,b): return lim((t-a)/(b-a)) if b>a else float(t>=a)
def dolce(x): return x*x*(3-2*x)
def su(t,a,b): return dolce(u(t,a,b))
def molla(x,k=5,f=2.2): return 0 if x<=0 else 1-math.exp(-k*x)*math.cos(2*math.pi*f*x)
def mix(a,b,x): return tuple(p+(q-p)*x for p,q in zip(a,b))
def parla(t,chi):
    for k in T:
        if (CHI[k]==chi or (CHI[k] in ('co','ca') and chi in ('ni','ti'))) and T[k]<=t<T[k]+F[k]+.05:
            a=AMP[k]; return lim(a[min(int((t-T[k])*30),len(a)-1)]*1.5)
    return 0
def batti(t,s=0): x=(t+s)%3.3; return .06 if x<.13 else 1
def tempo(t): return (t-BAT0)/B_   # in battute della musica
# ---- mondo
pulisci()
def monta(largo,camp):
    global cam,lib,dr,ni,ti,M,tar,gocce,mac,alb
    cam=scena(largo,camp); gruppo_mondo(); citta(); prima=set(D.objects); anc=vuoto('ancora'); gruppo_matita('alb',anc,-1.0,1.0); tieni=(GR['mondo'],dict(MAT)); GR['mondo']=GR['alb']; MAT.clear(); albero(0,0,1,'#58C46A'); MAT.clear(); GR['mondo']=tieni[0]; MAT.update(tieni[1]); alb=[o for o in D.objects if o not in prima and o.name.startswith('albero')][0]; anc.parent=alb
    lib=libro(); dr=Drago(); ni=Bimbo('nina'); ti=Bimbo('tito'); M=[Matita(c) for c in ('#4CCB5F','#FFC928','#FF5A6A')]; tar=Tartaruga(); random.seed(7)
    col=['#FF5A6A','#FFC928','#4CCB5F','#3FA9F5','#B07CFF','#FF8FC0']; gocce=[(palla((0,0,-50),.13+.045*(i%4),mat(col[i%6]),seg=18),random.random(),random.uniform(-1,1),random.uniform(-.1,.55),random.uniform(5,10.5)) for i in range(90)]
    b=mat('#3F8CFF'); T_=ti.testa; mac=[palla((0,-.445,.33),(.085,.07,.075),b,T_,bordo=.018)]+[palla(p,(r,.05,r),mat(c),T_,bordo=.015,rot=(0,0,z),seg=18) for p,r,c,z in (((-.3,-.34,.52),.075,'#FF5A6A',-.7),((.33,-.31,.5),.06,'#4CCB5F',.8),((.12,-.42,.62),.055,'#FFC928',.25))]+[palla((x,-.235,z),(r,.05,r),mat(c),ti.busto,bordo=.015,seg=18) for x,z,r,c in ((-.06,.18,.07,'#B07CFF'),(.13,.3,.05,'#FFC928'))]
def via(*o):
    for x in o: getattr(x,'root',x).location=(0,0,-60)
def tutto(v,*k):
    for x in k or ('verde','giallo','rosso'): riempi(x,v)
def cielo(v): VAL['cielo'].outputs[0].default_value=v
def azzera(t):
    for m in M: m.root.scale=(1,1,1)
    lib.location=(0,.2,.45); via(tar,dr,alb,*M); tutto(0); riempi('tarta',0); riempi('alb',0); cielo(-1); [sfera(i,(0,0,0),-9) for i in range(3)]
    for g in gocce: g[0].location=(0,0,-50); g[0].scale=(1,1,1)
    for m in mac: m.hide_render=t<C2+.2
    dr.root.scale=(1,.03,1); dr.root.rotation_euler=(0,0,0); dr.gira.rotation_euler=(0,0,.5); dr.vola(0); dr.scod(0); dr.f.occhi(1); dr.f.ciglia(); dr.f.bocca(0); dr.testa.rotation_euler=(0,0,0); dr.corpo.scale=(1,1,1); dr.corpo.rotation_euler=(0,0,0); [setattr(a,'rotation_euler',(0,0,0)) for a in dr.a]
    for b,s,c in ((ni,0,'ni'),(ti,1.4,'ti')): b.capo(.03*math.sin(t*2+s),0,.03*math.sin(t*1.7+s)); b.braccia((.05,.18),(.05,.18)); b.gambe(); b.f.occhi(batti(t,s)); b.f.ciglia(.0); b.f.bocca(parla(t,c)); b.busto.scale=(1,1,1+.012*math.sin(t*5+s)); b.busto.rotation_euler=(0,0,0); b.root.rotation_euler=(0,0,0)
def pagina(): dr.root.location=(0,-.06,.95)
def salta(b,t,a,h=.45,d=.42,n=1):
    x=(t-a)/d
    if 0<=x<n: x%=1; b.root.location.z+=h*4*x*(1-x); k=.1*math.sin(math.pi*2*x-math.pi/2); b.busto.scale=(1-k*.6,1-k*.6,1+k)
def balla(b,t,s=0,h=.3):   # saltello a tempo di musica, un colpo a ogni battuta
    x=(tempo(t)+s)%1; b.root.location.z+=h*4*x*(1-x); k=.09*math.sin(math.pi*2*x-math.pi/2); b.busto.scale=(1-k*.6,1-k*.6,1+k)
def colora(t,gruppo,matita,chi,v,giro=1):
    f=v*(4.2+1)-.5-2.1; x=lim(f-.2,-2.3,2.2); z=2.35+.55*math.sin(t*17)*(1 if 0<v<1 else 0); m=matita.root; m.location=(x,-.22,z); m.rotation_euler=(.95,-.75*giro+.06*math.sin(t*17+1),0); riempi(gruppo,v)
    chi.metti(x-1.2*giro,-1.32,z+.72,.35*giro); chi.gambe(.75,.75); chi.braccia((1.1,.2),(1.3,.1)); chi.capo(.05,.15*giro,.12*math.sin(t*8.5))
def spruzzo(t,t0,o,verso,largo,n,vel=1.,sc=1.,g=3.2,durata=.55,vita=1.1):
    """gocce di colore dalla bocca: o origine, verso = direzione (angolo sul piano, 0 = verso la camera), largo = apertura"""
    s_=t-t0
    for i,(q,r0,az,el,ve) in enumerate(gocce[:n]):
        x=s_-r0*durata
        if x<=0: continue
        a=verso+az*largo; d=ve*x*.85*vel; h=o[2]+el*ve*x*.55*vel-g*x*x; terra=.08*sc; q.location=(o[0]+d*math.sin(a),o[1]-d*math.cos(a),max(terra,h)); k=(1-lim((x-vita)/.35))*sc; q.scale=(k,)*3
def naso(t,p,forte=1.):   # p = quanto sta per starnutire
    dr.testa.rotation_euler=(-.42*p*forte,.05*math.sin(t*23)*(.4+p),0); dr.f.occhi(1-.72*lim(p) if p<.9 else .05,.1,-.8*(1-p)); dr.f.bocca(max(.75*p,parla(t,'dr')*.6)); dr.f.ciglia(.55*p,-.3*p); dr.corpo.scale=(1+.07*p*forte,1+.07*p*forte,1+.05*p*forte)
def scoppio(t,t0,forte=1.):
    s_=t-t0; r=math.exp(-3*s_); dr.testa.rotation_euler=(.45*r*forte,0,0); dr.f.occhi(.05 if s_<.6 else batti(t),0,-.2,1.1); dr.f.bocca(1.35 if s_<.55 else .4); dr.f.ciglia(.4 if s_>.6 else 0,-.3); dr.vola(.5*r+.1); k=.12*forte*math.exp(-5*s_)*math.cos(s_*18); dr.corpo.scale=(1+k,1+k,1-k); return r
def lungo(p,x):   # punto su una spezzata, x 0-1 a velocita' costante
    L=[math.dist(a,b) for a,b in zip(p,p[1:])]; d=x*sum(L)
    for a,b,l in zip(p,p[1:],L):
        if d<=l: return mix(a,b,d/l),math.atan2(a[1]-b[1],b[0]-a[0])
        d-=l
    return p[-1],0
SC=[(-.05,3.02),(.42,2.72),(.62,2.0),(.98,1.45),(1.45,1.02),(2.05,.78),(2.6,.78),(3.0,.92)]   # testa, schiena, coda: (verso la coda, altezza)
def sede(b,s,z,incl,x0,y0):   # seduto sullo scivolo, guarda in discesa (+x)
    b.root.location=(x0+s,y0,z-.40); b.root.rotation_euler=(-incl*.45,0,math.pi/2-.35); b.gambe(1.35,1.35)
# ---- le scene
S6=T['ti2']-.12; S7=T['ni3']-.3; S8=T['dr3']-.12; S8b=T['ni4']-.12; S9=T['a2']-.12; S10=T['ca2']-.05; S11=T['a3']-.18
def stato(t):
    azzera(t); P=T
    if t<P['ni1']-.06:   # 1. la citta' bianca
        pagina(); ni.metti(-.95,-3.2,0,.25); ti.metti(.85,-3.25,0,-.2); M[0].root.location=(-.12,-2.6,.05); M[0].root.rotation_euler=(.1,.16,0); M[0].root.scale=(.62,.62,.62)
        ni.braccia((0,.25),(1.2,.45)); ni.f.bocca(.6 if t<1.2 else 0); ti.braccia((0,2.4),(0,2.4)); salta(ti,t,.0,.4,.42,3); salta(ni,t,.2,.3,.42,3); ni.f.occhi(batti(t,1),.2,.3); ti.f.occhi(batti(t,2),-.2,.5)
        e=su(t,.35,P['ni1']-.25); guarda(cam,mix((.5,-9.4,1.7),(4.6,-27,13.5),e),mix((0,-1.5,1.75),(0,1.5,2.2),e),33-6*e)
    elif t<P['co1']-.1:   # 2. "che colore e' questo?" a chi guarda, poi aspettano con la mano all'orecchio
        pagina(); a=P['ni1']; k=su(t,a+F['ni1']-.05,a+F['ni1']+.2); ni.metti(-.86,-4.0,0,.12); ti.metti(.86,-4.0,0,-.1); m=M[0].root; pul=molla((t-a+.06)*1.2,6,1.8); m.scale=(.5*max(.05,pul),)*3; m.location=(0,-4.05,.35+.12*abs(math.sin(math.pi*tempo(t)))); m.rotation_euler=(.05,.1*math.sin(t*6),t*1.5)
        ni.braccia((.2,.3),(1.5,.35)) if k<.5 else ni.braccia((.2,2.25),(1.5,.35)); ni.capo(.02,.1,-.2*k); ni.f.occhi(batti(t,1.2),0,0,1+.06*k); ni.f.ciglia(.3*k); ni.f.bocca(max(parla(t,'ni'),0))
        ti.braccia((1.4,.3),(.2,.3)) if k<.5 else ti.braccia((1.4,.3),(.2,2.25)); ti.capo(.02,-.1,.2*k); ti.f.occhi(batti(t,.2),-.5*(1-k),0,1+.06*k); ti.f.ciglia(.3*k)
        z=su(t,a,a+F['ni1']+.5); guarda(cam,(0,-11.6+.7*z,1.75),(0,-3.4,1.4),33)
    elif t<P['ca1']-.02:   # 3. si colora: verde, giallo, rosso
        pagina(); a,b,c=P['co1'],P['ti1'],P['ni2']; e=P['ca1']-.02; riempi('verde',1 if t>b-.1 else 0); riempi('giallo',1 if t>c-.1 else 0)
        if t<b-.1: colora(t,'verde',M[0],ni,su(t,a+.0,b-.2)); ni.f.bocca(max(.5,parla(t,'ni'))); ti.metti(1.45,-2.9,0,-.45); ti.braccia((0,2.4),(0,2.4)); ti.f.bocca(max(.5,parla(t,'ti'))); ti.f.occhi(1,-.2,.9); ti.capo(-.3,.1); salta(ti,t,a+.05,.35,.4,4); guarda(cam,(.5,-11.9,2.4),(0,0,2.8),31)
        elif t<c-.1: colora(t,'giallo',M[1],ti,su(t,b-.02,c-.2),-1); ni.metti(-1.45,-2.9,0,.45); ni.braccia((0,2.4),(0,2.4)); ni.f.bocca(.6); ni.f.occhi(1,.2,.9); ni.capo(-.3,-.1); salta(ni,t,b+.05,.35,.4,4); guarda(cam,(-.9,-10.6,2.7),(0,0,2.75),31)
        else: colora(t,'rosso',M[2],ni,su(t,c,e-.15)); ti.metti(1.5,-2.8,0,-.45); ti.braccia((0,2.5),(0,2.5)); ti.f.bocca(.8); ti.f.occhi(1,-.2,.9); ti.capo(-.3,.1); salta(ti,t,c+.05,.35,.4,5); guarda(cam,(.5,-11.6,2.2),(0,0,2.8),31)
    elif t<P['dr1']-.5:   # 4. la canzoncina: i bimbi ballano, il drago apre un occhio, poi l'altro
        pagina(); tutto(1); o1=P['ca1']+W['ca1'][4]; o2=o1+.45; k1=u(t,o1,o1+.14); k2=u(t,o2,o2+.12); lato=1 if int(tempo(t)+10)%2 else -1; x=(tempo(t)+10)%1; dr.f.occhi((k1,k2),0 if t<o2 else .5*math.sin((t-o2)*8),-.5,1+.08*k2); dr.f.ciglia(.25*k1)
        for b,x0,g in ((ni,-1.05,.25),(ti,1.05,-.25)): b.metti(x0,-3.5,0,g); b.braccia((0,2.3+.25*lato),(0,2.3-.25*lato)); b.busto.rotation_euler=(0,.13*lato*math.sin(math.pi*x),0); balla(b,t,0,.28); b.f.occhi(batti(t,x0),0,.1); b.f.ciglia(.3); b.f.bocca(max(.12,parla(t,'ca'))); b.capo(0,0,.1*lato)
        z=su(t,o1-.25,o1+.3); guarda(cam,mix((0,-12.4,2.0),(.1,-10.2,2.7),z),mix((0,-1.5,2.35),(.1,0,3.0),z),mix((31,),(32,),z)[0])
    elif t<S6:   # 5. esce dalla pagina!
        tutto(1); a=P['dr1']-.5; x=lim((t-a)/.55); pop=max(.03,.03+.97*molla((t-a)*1.1,6,2.0)) if t>a else .03; dr.root.scale=(1,pop,1); dr.root.location=(0,-.06-2.3*dolce(x),.95*(1-x)+2.4*x*(1-x)+.05*x); dr.gira.rotation_euler=(0,0,.5-.42*dolce(x)); q=t-a-.55; s_=.16*math.exp(-6*q)*math.cos(q*17) if q>0 else -.08*x; dr.corpo.scale=(1+s_*.7,1+s_*.7,1-s_)
        sfera(0,(0,-2,.2),-1+7.5*su(t,a+.45,a+1.0)); dr.vola(.3+.35*math.sin(t*11)); dr.scod(t); w=math.sin(t*13); dr.a[1].rotation_euler=(-2.3+.25*w,-.7,0); dr.a[0].rotation_euler=(-.4,.2,0); dr.f.occhi(batti(t,.7),0,-.4,1.05); dr.f.bocca(max(.35,parla(t,'dr'))); dr.testa.rotation_euler=(.08,.08*w,0)
        j=su(t,a+.2,a+.55); ni.metti(-1.3-.35*j,-3.7,0,.9); ti.metti(1.3+.35*j,-3.8,0,-.9); ni.capo(-.2,.35); ti.capo(-.2,-.35)
        for b in (ni,ti): b.braccia((.2,1.2+1.2*j),(.2,1.2+1.2*j)); b.f.bocca(.9); b.f.ciglia(.4); b.f.occhi(1,0,.6,1.1)
        salta(ni,t,a+.3,.4,.4,4); salta(ti,t,a+.37,.45,.4,4); e=.06*math.exp(-5*max(0,q))*math.sin(q*40) if q>0 else 0; guarda(cam,(.35,-12.3,2.2+e),(0,-1.5,2.1+e),30)
    elif t<S7:   # 6. lo scivolo: dalla testa alla coda
        tutto(2.2); sfera(0,(0,-2,.2),7.5); x0,y0=-1.75,-2.5; dr.root.scale=(1,1,1); dr.root.location=(x0,y0,.05); dr.gira.rotation_euler=(0,0,-math.pi/2); dr.vola(-.35); [setattr(o,'rotation_euler',(.13 if i else -.05,0,0)) for i,o in enumerate(dr.coda)]
        g1,g2=P['ui1'],P['ui2']; dr.f.occhi(batti(t,.3) if t<P['ri1'] else .05,.3,.3); dr.f.bocca(.5+.2*math.sin(t*9)); dr.f.ciglia(.2); dr.testa.rotation_euler=(0,0,.5 if t>g1 else .25)
        for b,ini,s0,fx,fy in ((ni,g1,.13,2.35,-3.4),(ti,g2,0,.95,-4.2)):
            D1=.72; D2=.42; pr=SC if b is ti else SC[1:]
            if t<ini-.02:   # aspetta seduto in cima
                (s,z),_=lungo(pr,0 if b is ni or t<g1+.35 else 0); sede(b,s,z,0,x0,y0); b.braccia((0,2.4+.3*math.sin(t*12+s)),(0,2.4-.3*math.sin(t*12+s))); b.f.bocca(max(.5,parla(t,'ti' if b is ti else 'ni'))); b.f.occhi(1,0,.2,1.05); b.capo(0,-.35)
                if b is ti: b.root.location.z+=.04*abs(math.sin(t*9))
            elif t<ini+D1:
                x=lim((t-ini)/D1)**1.5; (s,z),an=lungo(pr,x); sede(b,s,z,an,x0,y0); b.braccia((0,2.6),(0,2.6)); b.f.bocca(1); b.f.occhi(1,0,0,1.12); b.f.ciglia(.45); b.capo(0,-.3)
                k=math.exp(-((x-.75)/.2)**2); dr.corpo.scale=(1+.03*k,1,1-.05*k)
            elif t<ini+D1+D2:
                x=(t-ini-D1)/D2; sx,sz=x0+SC[-1][0],SC[-1][1]-.4; b.root.location=(sx+(fx-sx)*x,y0+(fy-y0)*x,sz*(1-x)+1.35*4*x*(1-x)*.8); b.root.rotation_euler=(-6.283*x if b is ti else -.2,0,math.pi/2-.35-(math.pi/2-.1)*x); c_=Vector((0,0,.85)); b.root.location+=(c_-b.root.rotation_euler.to_matrix()@c_) if b is ti else Vector(); b.gambe(1.2*(1-x),1.2*(1-x)); b.braccia((0,2.5),(0,2.5)); b.f.bocca(1); b.f.occhi(1,0,0,1.1)
            else:
                b.metti(fx,fy,0,-.35); q=t-ini-D1-D2; b.busto.scale=(1+.2*math.exp(-9*q)*math.cos(q*22),)*2+(1-.25*math.exp(-9*q)*math.cos(q*22),); b.braccia((0,2.4),(0,2.4)); b.f.bocca(.8); b.f.occhi(.05 if (t>P['ri1'] or b is ni and q<.8) else 1,-.2,.2); salta(b,t,ini+D1+D2+.25,.4,.4,6)
        z=su(t,S6,g2+.9); guarda(cam,mix((-.5,-15.2,3.0),(.1,-14.8,2.5),z),mix((-.3,-2.5,2.1),(-.2,-2.5,1.9),z),27)
    elif t<S8:   # 7. nascondino: il drago dietro l'alberello, poi il primo starnuto lo tradisce
        tutto(1); a=P['ni3']; q=t-C1; sfera(0,(0,-2,.2),7.5); alb.location=(.1,-3.0,0); alb.scale=(1.24,1.24,1.24); riempi('alb',su(t,C1+.02,C1+.5) if q>0 else 0); tr=.10*math.exp(-4*q)*math.sin(q*30) if q>0 else 0; alb.rotation_euler=(-.25*math.exp(-3*q)*math.cos(q*12) if q>0 else 0,tr,0)
        dr.root.scale=(1,1,1); dr.root.location=(.1,-1.5,.05); dr.gira.rotation_euler=(0,0,0); dr.vola(.12); dr.scod(t,.3)
        p1=su(t,a+F['ni3']-.1,a+F['ni3']+.2)*(1-su(t,a+F['ni3']+.75,a+F['ni3']+.95))   # sbircia di lato
        if q<0: p=su(t,C1-.45,C1-.05); dr.corpo.rotation_euler=(0,.42*p1,0); naso(t,p,.8); dr.f.occhi(1 if p<.5 else .05,-.6 if p1>.5 else 0,-.3,1.08) ; dr.f.bocca(.6*p); dr.a[0].rotation_euler=(-1.9,-.6,0); dr.a[1].rotation_euler=(-1.9,.6,0)
        else: o=su(t,C1+.45,C1+.8); r=scoppio(t,C1,.7); h_=((t-C1-.45)/.5); dr.root.location.z+=.85*4*(h_%1)*(1-h_%1) if 0<h_<4 else 0; dr.a[0].rotation_euler=(-2.4*o,-.6*o,0); dr.a[1].rotation_euler=(-2.4*o,.6*o,0); dr.vola(.3+.3*math.sin(t*12)); dr.f.bocca(max(.5*o,1.2 if q<.35 else 0)); dr.f.occhi(.05 if q<.35 or t>P['ri3']+.1 else 1,.2,-.4,1.05); spruzzo(t,C1,(.1,-2.9,2.0),0,1.3,26,.55,.8,3.2,.2,.8)
        gi=su(t,C1+.1,C1+.4)
        for b,x,g,s in ((ni,-1.85,.25,0),(ti,1.9,-.25,1)):
            b.metti(x,-4.1,0,g+(2.05-0 if b is ni else -2.05)*gi)
            if q<0: c=.35*math.sin((t-a)*5+s*2); b.capo(0,c); b.f.occhi(batti(t,s),1.0*math.sin((t-a)*5+s*2),0,1.03); b.braccia((.7,.9),(.7,.9)) if t<a+F['ni3'] else (b.braccia((1.7,.1),(0,.2)) if b is ni else b.braccia((0,.2),(1.7,.1))); b.f.ciglia(.3)
            else: b.braccia((1.6,.2),(0,.4)) if b is ti else b.braccia((0,.4),(1.6,.2)); b.f.bocca(max(.6,parla(t,'co'))); b.f.occhi(1 if t<P['ri3'] else .05,0,.4,1.08); b.capo(-.15); salta(b,t,C1+.4+.1*s,.42,.42,6)
        z=su(t,S7,C1); guarda(cam,mix((.0,-15.0,2.2),(0,-14.2,2.2),z),(.05,-2.6,2.2),30)
    elif t<C2:   # 8. secondo starnuto: piu' forte
        tutto(1); sfera(0,(0,-2,.2),7.5); dr.root.scale=(1,1,1); dr.root.location=(.6,-1.6,.05); dr.gira.rotation_euler=(0,0,-.35); dr.vola(.15); dr.scod(t); a=P['dr3']; p=su(t,a-.1,a+.35)*(1-su(t,a+.7,a+1.0))*.85; p=max(p,su(t,C2-.42,C2-.05)*1.2); naso(t,p); dr.a[1].rotation_euler=(-.5,-.3,0)
        ni.metti(1.7,-3.5,0,-.7); ti.metti(-1.2,-3.7,0,.7); ni.capo(-.15,-.4); ti.capo(-.2,.35); ni.f.occhi(1,-.3,.6); ti.f.occhi(batti(t,.4),.3,.7,1.05); ni.braccia((2.2,-.35),(2.2,-.35)) if t>a+1. else ni.braccia((.9,.4),(.9,.4)); ti.f.bocca(.0)
        z=u(t,S8,C2); guarda(cam,(0,-13.4+.9*z,2.3),(.25,-1.8,2.35),31)
    elif t<S8b:
        s_=t-C2; tutto(1); dr.root.scale=(1,1,1); r=scoppio(t,C2); dr.root.location=(1.6+.4*(1-r),-1.0,.05); dr.gira.rotation_euler=(0,0,-.95); dr.scod(t,.3)
        sfera(0,(-.5,-2.6,.4),7.5+7.5*su(t,C2+.05,C2+.9)); spruzzo(t,C2,(.95,-1.8,2.35),-1.15,.42,70,1.,1.,3.2,.4)
        ti.metti(-1.4-.35*su(t,C2+.12,C2+.45),-3.8,0,.6); ti.capo(-.1,.2); ti.braccia((.2,1.8),(.2,1.8)); ti.f.occhi(.05,.3,.3,1.1); ti.f.bocca(.6); ni.metti(2.0,-3.9,0,-.8); ni.braccia((0,2.3),(0,2.3)); ni.f.bocca(.9); ni.capo(-.1,-.2); salta(ni,t,C2+.4,.35,.42,5)
        e=.12*math.exp(-3.5*s_); z=su(t,C2+.1,C2+1.3); guarda(cam,mix((-.3+e*math.sin(t*60),-12.6,2.6+e*math.cos(t*53)),(-.6,-14.6,3.4),z),(.15,-1.2,2.3),28)
    elif t<S9:   # 8b. il naso blu
        tutto(1); sfera(0,(0,0,0),15.5); dr.root.scale=(1,1,1); dr.root.location=(.3,-1.1,.05); dr.gira.rotation_euler=(0,0,.05); dr.scod(t); dr.vola(.15); rd=t>P['ri2']-.05; dr.f.occhi(.05 if rd and t<P['ti3'] else batti(t,.3),-.2,-.7); dr.f.ciglia(.3,-.35); dr.f.bocca(parla(t,'dr') if rd else 0); dr.a[1].rotation_euler=(-1.4,.5,0); dr.a[0].rotation_euler=(-1.4,-.5,0)
        if rd: dr.corpo.scale=(1,1,1+.03*math.sin(t*40))
        k=t>P['ti3']-.08; ti.metti(.55,-4.0,0,-.15); ni.metti(-.62,-4.1,0,.45); ni.capo(0,.4); ni.braccia((0,.35),(1.35,.75)) if not k else ni.braccia((0,2.2),(0,2.2)); ni.f.occhi(batti(t),.6,0); a=P['ni4']+W['ni4'][4]+.35; ni.f.bocca(max(parla(t,'ni'),.8 if t>a else 0))
        if t>a: ni.f.occhi(.05); ni.capo(-.12,.3,.05*math.sin(t*20))
        ti.f.occhi(1,-.1 if t<P['ni4']+1.5 else 0,-.1 if t<P['ni4']+1.5 else -.9,1.08)
        if k: ti.braccia((0,2.5),(0,2.5)); salta(ti,t,P['ti3'],.42,.42,4); salta(ni,t,P['ti3']+.15,.38,.42,4); ti.f.occhi(1,0,.2,1.05); ti.f.bocca(max(.5,parla(t,'ti')))
        z=u(t,P['ni4'],S9); guarda(cam,(.1,-9.9+.5*z,1.8),(-.08,-3.4,1.5),33)
    elif t<S10:   # 9. in volo: il terzo starnuto, enorme, colora tutta la citta'
        tutto(1); dr.root.scale=(1,1,1); al=math.sin(t*9); vicino=t<C3; s_=t-C3
        if vicino: x=u(t,S9,C3); cx=.9*math.sin(x*4.2); y=2-9*x; z=9.2+.4*math.sin(t*4.5); dr.root.rotation_euler=(-.25,.14*math.cos(x*4.2),0)
        else: r=1-math.exp(-2.2*s_); cx=.4*math.sin(s_*2.2); y=-8+8*r; z=11.0+1.6*r+.3*math.sin(t*4); dr.root.rotation_euler=(-.15+.5*math.exp(-2.5*s_),.1*math.sin(s_*3),0)
        dr.root.location=(cx,y,z); dr.gira.rotation_euler=(0,0,.08); dr.scod(t,.25)
        for bb,o in ((ni,(-.98,.42,1.72)),(ti,(.98,.42,1.72))):
            v=dr.root.rotation_euler.to_matrix()@Vector(o); bb.root.location=dr.root.location+v; bb.root.rotation_euler=dr.root.rotation_euler; bb.gambe(1.2,1.2); w=.25*math.sin(t*10+o[0]*4); bb.braccia((0,2.4+w),(0,2.4-w)); bb.f.bocca(.85); bb.f.ciglia(.2)
        if vicino:
            sfera(0,(0,0,0),15.5); a=P['dr4']; p=0
            for i in (0,1): b_=a+W['dr4'][i]; p=max(p,su(t,b_-.1,b_+.35)*(1-su(t,b_+.75,b_+1.1))*(.75+.3*i))
            p=max(p,su(t,C3-.42,C3-.05)*1.35); naso(t,p,1.2); dr.f.bocca(max(.75*p,.4 if t<a else parla(t,'dr')*.6)); dr.vola(-.15+.6*al)
            if t>a+W['dr4'][1]: [(b.f.occhi(1,0,-.3,1.12),b.f.bocca(.3),b.braccia((2.3,-.3),(2.3,-.3))) for b in (ni,ti)]
            z2=su(t,a-.2,C3); guarda(cam,mix((cx*.4+1.1,y-10.6,z+2.6),(cx*.8+.3,y-8.6,z+2.0),z2),mix((cx*.8,y+1.8,z+.9),(cx,y,z+1.95),z2),27)
        else:
            scoppio(t,C3,1.2); dr.vola(-.1+.55*al); sfera(0,(0,-6,0),15.5+42*su(t,C3+.1,C3+2.0)); cielo(-.1+1.5*su(t,C3+.3,C3+2.0)); spruzzo(t,C3,(0,-9.2,13.2),0,1.5,90,1.55,2.7,6.,.7,1.7); e=.35*math.exp(-3*s_)
            for b in (ni,ti): b.f.occhi(1 if s_>.4 else .05,0,0,1.1); b.f.bocca(1)
            z=su(t,C3,S10); guarda(cam,(2.5-2*z+e*math.sin(t*60),-36,20+e*math.cos(t*53)),(0,0,6.6),29)
    elif t<S11:   # 10. tutti ballano nella citta' colorata
        tutto(1); sfera(0,(0,0,0),70); cielo(1.6); dr.root.scale=(1,1,1); dr.root.location=(0,-1.9,.05); lato=1 if int(tempo(t)+100)%2 else -1; x=(tempo(t)+100)%1; b_=math.sin(math.pi*x); dr.gira.rotation_euler=(0,0,.12*lato); dr.corpo.rotation_euler=(0,.11*lato*b_,0); dr.root.location.z+=.22*4*x*(1-x); k=.05*math.sin(2*math.pi*x-1.57); dr.corpo.scale=(1-k,1-k,1+k); dr.vola(.2+.3*b_); dr.scod(t,.3); dr.a[0].rotation_euler=(-1.7-.5*lato,.5,0); dr.a[1].rotation_euler=(-1.7+.5*lato,-.5,0); dr.f.bocca(max(.3,parla(t,'ca'))); dr.f.occhi(batti(t,.2),0,-.3)
        for b,x0,g in ((ni,-1.75,.3),(ti,1.75,-.3)): b.metti(x0,-3.4,0,g); b.braccia((0,2.3+.3*lato),(0,2.3-.3*lato)); b.busto.rotation_euler=(0,.14*lato*b_,0); balla(b,t,0,.36); b.f.ciglia(.3); b.f.bocca(max(.15,parla(t,'ca'))); b.capo(0,0,.1*lato)
        z=u(t,S10,S11); via(lib); an=-.14+.28*z; guarda(cam,(11.2*math.sin(an),-2-11.2*math.cos(an),3.0),(0,-2,2.2),25)
    else:   # 11. manca la tartaruga: "di che colore la facciamo?"
        tutto(1); sfera(0,(0,0,0),70); cielo(1.6); dr.root.scale=(.72,.72,.72); dr.root.location=(1.75,-2.3,.05); dr.gira.rotation_euler=(0,0,-.75); dr.scod(t); dr.vola(.1); g=P['ti4']-.05; dr.f.occhi(batti(t,.3),-.5,.8); dr.testa.rotation_euler=(-.15,0,0)
        tar.root.scale=(1.02,.03,1.02); tar.root.location=(-.62,-.06,2.35); tar.gira.rotation_euler=(0,0,1.0); an=t>P['ti4']+.5; fi=P['ti4']+F['ti4']; tar.f.occhi((1,.05) if fi+.2<t<fi+.6 else 1,0,-.3 if not an else 0); tar.f.bocca(0)
        ni.metti(-1.45,-3.0,0,.35); ti.metti(-.05,-3.3,0,.1)
        if t<g: ni.root.rotation_euler=(0,0,2.7); ti.root.rotation_euler=(0,0,3.3); ni.capo(-.2); ti.capo(-.22,.1*math.sin(t*3)); ni.braccia((0,.2),(1.9,.2))
        else: r=su(t,g,g+.3); ni.root.rotation_euler=(0,0,2.7-2.4*r); ti.root.rotation_euler=(0,0,3.3-3.3*r); ti.braccia((.7*r,.9*r),(.7*r,.9*r)); k=su(t,fi,fi+.25); ni.braccia((.2,.3),(.2,.3+1.95*k)); ni.capo(0,0,.2*k); ti.f.ciglia(.3)
        z=su(t,P['a3'],P['a3']+F['a3']); z2=su(t,g-.05,g+.45); guarda(cam,mix(mix((.6,-12.6,2.3),(-.2,-9.2,2.7),z),(.2,-12.2,2.2),z2),mix(mix((0,-1,2.4),(-.1,0,2.8),z),(0,-1,2.55),z2),30)
def rendi(f,p): C.scene.render.filepath=p; stato(f/FPS); bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    if sys.argv[1]=='tempi': print({k:round(v,2) for k,v in T.items()},DUR,C1,C2,C3); sys.exit()
    if sys.argv[1]=='foglio':
        monta(int(sys.argv[2]),6)
        for x in sys.argv[3].split(','): rendi(round(float(x)*FPS),f'/tmp/fo_{float(x):05.2f}.jpg')
    else:
        k,n,o,l=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); os.makedirs(o,exist_ok=True); N=int(DUR*FPS); da=int(os.environ.get('DA','0')); a,b=da+(N-da)*k//n,da+(N-da)*(k+1)//n; monta(l,14)
        for f in range(a,b):
            p=f'{o}/{f:05d}.jpg'
            if not os.path.exists(p): rendi(f,p)
        json.dump({str(f):{} for f in range(a,b)},open(f'{o}/pos-{k:02d}.json','w'))
