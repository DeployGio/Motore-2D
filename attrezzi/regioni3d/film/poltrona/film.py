"""Poltrona: alla festa c'è una sola poltrona e spetta alla regione più vecchia (età media di chi ci abita, Istat 1/1/2026). Tutte si fingono vecchie (barbe finte, bastoni); il maggiordomo controlla i documenti e le manda fuori una a una. Vince la Liguria, ma chi si siede paga la torta."""
import sys, json, os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from piedi import *
from bpy_extras.object_utils import world_to_camera_view as W2C
FPS=30; MOT=os.environ.get('MOTORE') or os.path.join(D,'..','..','..','..'); RIL=os.path.join(MOT,'video/public/rilievo-italia.png')
V=json.load(open(os.path.join(D,'voci.json'))); PAUSA={'a1':.1,'h2':.35,'h3':.2,'h4':.15,'h5':.3,'a7':.15,'h6':.2,'mol':.2,'a10':.2,'sar':.2,'lig1':.2,'h8':.15,'lig2':.3}; PD=.04
T={};t=.15
for v in V: T[v['k']]=(t,t+v['fine']); t+=v['fine']+PAUSA.get(v['k'],PD)
DUR=t+.8
def parola(k,i): return T[k][0]+V[[v['k'] for v in V].index(k)]['w'][i][0]
def detto(k,p): w=V[[v['k'] for v in V].index(k)]['w']; return T[k][0]+[x for x in w if x[2].startswith(p)][0][0]
# chi viene chiamata (quando si dice il nome), età, e quando va fuori (TE)
CH=[('Campania','a3',44.8,T['a3'][1]-1.1),('Trentino-Alto Adige','a4',45.2,T['h3'][0]+.15),('Sicilia','a4',46.0,T['h3'][0]+.3),('Calabria','a5',46.5,T['a5'][1]),('Lombardia','a5',46.6,T['h4'][0]+.25),
 ('Lazio','a6',47.0,T['h5'][0]+.1),('Puglia','a6',47.0,T['h5'][0]+.2),('Emilia-Romagna','a6',47.3,T['h5'][0]+.3),('Veneto','a6',47.4,T['h5'][0]+.4),
 ('Abruzzo','a8',47.9,parola('a8',5)+.35),('Basilicata','a8',47.9,parola('a8',5)+.45),('Valle d\'Aosta','a8',48.0,parola('a8',5)+.55),('Marche','a8',48.1,parola('a8',5)+.65),('Piemonte','a8',48.3,T['a8'][1]),('Toscana','a8',48.4,T['h6'][0]+.75),
 ('Umbria','a9',48.6,T['a9'][1]),('Molise','a9',48.6,T['a9'][1]+.1),('Friuli-Venezia Giulia','a10',48.8,T['a10'][1]),('Sardegna','a12',49.6,parola('a12',3)+.35),('Liguria','a12',49.7,1e9)]
TC={n:detto(k,n.split()[0].split('-')[0] if n!='Valle d\'Aosta' else 'Valle') for n,k,_,_ in CH}; ETA={n:e for n,_,e,_ in CH}; TE={n:x for n,_,_,x in CH}; ORD=[c[0] for c in CH]
T_SU=.55; TD=T['a2'][0]+.15      # si alzano dal puzzle; si travestono
TVIN=parola('a12',3)+.55          # la Liguria sale sulla poltrona
json.dump({'T':T,'DUR':DUR,'TC':TC,'ETA':ETA,'TE':{k:min(v,DUR) for k,v in TE.items()},'TD':TD,'TVIN':TVIN},open(os.path.join(D,'tempi.json'),'w'))
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def tr(t,a,b): return ease((t-a)/(b-a))
def rimb(x): x=min(1,max(0,x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2
AMP=json.load(open(os.path.join(D,'amp.json')))
def vol(k,t):
    i=int((t-T[k][0])*30); A=AMP[k]; return min(1,A[i]*1.25) if 0<=i<len(A) and t<T[k][1]+.05 else 0
FILE=[['Molise','Umbria','Valle d\'Aosta','Liguria','Marche','Abruzzo','Basilicata'],['Friuli-Venezia Giulia','Trentino-Alto Adige','Campania','Veneto','Emilia-Romagna','Lazio','Puglia'],['Piemonte','Toscana','Sicilia','Calabria','Lombardia','Sardegna']]
ALT={'Molise':1.05,'Valle d\'Aosta':1.0,'Umbria':1.25,'Liguria':1.45,'Basilicata':1.25,'Marche':1.35,'Abruzzo':1.3,'Sardegna':2.0,'Sicilia':1.5,'Puglia':1.6,'Calabria':1.8,'Emilia-Romagna':1.2,'Lombardia':1.7,'Piemonte':1.9,'Toscana':1.8,'Lazio':1.6,'Campania':1.45,'Veneto':1.5,'Friuli-Venezia Giulia':1.25,'Trentino-Alto Adige':1.6}
POSTO={}
for j,fila in enumerate(FILE):
    for i,n in enumerate(fila): POSTO[n]=((i-(len(fila)-1)/2)*1.36,j*1.3+.4,1.6*j)
PARLA={'Campania':['cam'],'Lombardia':['lom1','lom2'],'Toscana':['tos'],'Molise':['mol'],'Liguria':['lig1','lig2'],'Sardegna':['sar']}
HK=['h1','h2','h3','h4','h5','h6','h7','h8']; BAST=('Campania','Lombardia','Sicilia','Lazio','Toscana','Piemonte','Sardegna','Veneto','Liguria','Abruzzo')
PX,PY=0,-4.2; OX,OY=2.25,-4.5; KID=(-3.0,-3.35,0); SAR=(-1.55,-3.8,0); LIG1=(1.2,-3.3,0); SEDIA=(PX,PY-.1,.84); LIG2=(.95,-5.3,0)

def costruisci(w,h,camp):
    global S,cam,R,X,P; S,cam=scena(w,h,camp,FPS); R=carica(RIL); X={}; P={}
    stanza(); gradinata(); X['pol']=poltrona(PX,PY); X['bimbi']=tavolo_bimbi(-3.0,-4.2); X['tavolo'],X['fiamme']=tavolo_torta(-2.3,ORD); X['tavolo'].location=(4.3,-3.5,0); X['tavolo'].scale=(.85,)*3; X['oste']=Oste(OX,OY)
    X['regali']=regali(); X['pal']=palloncini(10); X['cor']=coriandoli(240)
    for i,(g,b,f) in enumerate(X['pal']): g.location=((-5.6,-4.9,-6.2,5.6,4.9,6.2,-5.0,5.1,-6.4,6.5)[i],(1.5,3.0,4.2,1.6,3.1,4.0,5.2,5.3,2.4,2.6)[i],0); b.location.z+=2.2; g.children[1].scale.z=2.2; g.children[1].location.z=b.location.z/2
    so=bpy.data.objects['sole']; so.rotation_euler=(math.radians(50),math.radians(-18),0); so.data.angle=.25
    for i,n in enumerate(ORD):
        p=P[n]=Inpiedi(R[n],ALT[n]); p.cappello(i); p.barba()
        if n in BAST: p.bastone()
    S.frame_set(0)
def faccia(n,pos=None): x,y,z=pos or POSTO[n]; p=P[n]; cy=p.r.ob['centro'][1]; return Vector((x,y,z+(cy-p.y0)*p.k+p.gamba))
def camere():
    F=faccia; v=Vector; larga=v((0,-1.2,2.0)); OT=v((OX,OY,1.75)); PT=v((PX,PY,1.15))
    C=[(0,v((.2,-3.4,0)),12.5,10.5,84,-6,0),(T_SU+.1,larga,25,22,9,-3,0),(parola('a1',6)-.1,PT+v((.5,0,.2)),7.5,5.6,9,16,-8)]
    def vic(t0,n,d=5.4,g=0): C.append((t0,F(n)+v((0,0,.05)),d,d-.6,3,g-4,g+4))
    def due(t0,a,b,d=6.8,g=0,inc=3): C.append((t0,(F(a)+F(b))/2,d,d-.6,inc,g-3,g+3))
    def oste(t0,d=4.4,g=-14): C.append((t0,OT,d,d-.5,4,g,g+8))
    C.append((T['a2'][0]-.05,F('Campania')+v((0,0,.1)),8.5,7.5,4,-24,22)); vic(T['lom1'][0]-.15,'Lombardia',5.0,-6); oste(T['h1'][0]-.1)
    vic(TC['Campania']-.25,'Campania',5.6,-6); C.append((T['h2'][0]-.05,v((KID[0]+.3,KID[1]-.3,1.0)),7.5,6.2,8,14,6))
    vic(TC['Trentino-Alto Adige']-.3,'Trentino-Alto Adige',5.6,5); vic(TC['Sicilia']-.3,'Sicilia',5.8,-5); oste(T['h3'][0]-.1,3.6)
    due(TC['Calabria']-.3,'Calabria','Lombardia',7.0,4); vic(T['lom2'][0]-.15,'Lombardia',5.0,-6); oste(T['h4'][0]-.1,3.4,-6)
    due(TC['Lazio']-.3,'Lazio','Puglia',7.0,3); due(TC['Emilia-Romagna']-.25,'Veneto','Emilia-Romagna',6.6,-3); C.append((T['h5'][0]-.1,larga,19,17,10,6,-2))
    C.append((T['a7'][0]-.1,PT+v((0,0,.25)),6.2,4.6,10,-16,14)); C.append((parola('a7',9)-.1,F('Veneto')+v((0,0,.1)),9,8,4,20,-18))
    due(TC['Abruzzo']-.3,'Abruzzo','Basilicata',5.8,38); C.append((TC['Valle d\'Aosta']-.25,F('Valle d\'Aosta')+v((0,0,-.12)),4.3,3.8,3,6,12)); vic(TC['Marche']-.2,'Marche',3.4,-8); due(TC['Piemonte']-.25,'Piemonte','Toscana',7.4,4); vic(T['tos'][0]-.15,'Toscana',5.6,-5); oste(T['h6'][0]-.1,3.6)
    due(TC['Umbria']-.3,'Umbria','Molise',5.6,-38); vic(T['mol'][0]-.15,'Molise',3.3,5); vic(TC['Friuli-Venezia Giulia']-.9,'Friuli-Venezia Giulia',4.8,5)
    C.append((T['h7'][0]-.1,v((0,-3.8,1.35)),11.5,9.0,10,-8,6)); C.append((T['sar'][0]-.15,F('Sardegna',SAR)+v((.2,0,-.2)),5.2,4.6,5,-16,-8))
    C.append((T['a12'][0]-.1,v((0,-3.9,1.5)),8.6,7.2,8,8,-4)); C.append((T['lig1'][0]-.2,F('Liguria',SEDIA)+v((0,0,-.25)),5.0,4.2,6,-6,6)); oste(T['h8'][0]-.1,4.0)
    C.append((parola('h8',5)-.1,F('Liguria',SEDIA)+v((0,0,-.1)),3.6,3.1,5,4,-4)); C.append((T['lig2'][0]-.15,v((-.2,-4.4,1.3)),8.0,7.2,8,10,2))
    C.append((T['a14'][0]-.1,larga,13,23,9,4,-2)); return C
CAMS=None
def parcam(i,t):
    a,b,d0,d1,inc,g0,g1=CAMS[i]; e=CAMS[i+1][0] if i+1<len(CAMS) else DUR; p=tr(t,a,e) if i!=len(CAMS)-1 else tr(t,a,a+3)
    return b,d0+(d1-d0)*p,inc,g0+(g1-g0)*p
def camera(t):
    i=max(j for j,c in enumerate(CAMS) if c[0]<=t); b,d,inc,g=parcam(i,t)
    if i==1 and t<CAMS[1][0]+1.1:      # dall'alto sul puzzle alla sala: un solo movimento
        w=tr(t,CAMS[1][0],CAMS[1][0]+1.1); b0,d0,i0,g0=parcam(0,t); b=b0.lerp(b,w); d=d0+(d-d0)*w; inc=i0+(inc-i0)*w; g=g0+(g-g0)*w
    return b,d,inc,g
def stato(t):
    global CAMS
    if CAMS is None: CAMS=camere()
    f=int(t*FPS); ora=max((n for n in ORD if TC[n]-.3<=t),key=lambda n:TC[n],default=None); pos={}; fine=t>T['a14'][0]
    hk=next((k for k in HK if T[k][0]-.1<t<T[k][1]+.2),None)
    for i,n in enumerate(ORD):
        p=P[n]; r=p.r; x,y,z=POSTO[n]; tc=TC[n]; e=t-tc; fuori=t>TE[n]; ef=t-TE[n]; sc=1; cammina=False; arco=0
        if n=='Campania':
            w=tr(t,T['h2'][0]+.15,T['h2'][0]+1.0); x,y,z=x+(KID[0]-x)*w,y+(KID[1]-y)*w,z*(1-w); arco=2.4*math.sin(w*math.pi); sc=1-.18*w
        if n=='Sardegna':
            w=tr(t,T['h7'][0]+.1,T['h7'][0]+1.2); x,y,z=x+(SAR[0]-x)*w,y+(SAR[1]-y)*w,z*(1-w); arco=1.3*math.sin(w*math.pi); cammina=0<w<1
            w=tr(t,T['lig2'][1]-.6,T['lig2'][1]+.3); x-=1.1*w; cammina=cammina or 0<w<1
        if n=='Liguria':
            w=tr(t,T['h7'][0]+.5,T['h7'][0]+1.5); x,y,z=x+(LIG1[0]-x)*w,y+(LIG1[1]-y)*w,z*(1-w); arco=.9*math.sin(w*math.pi); cammina=0<w<1
            w=tr(t,TVIN,TVIN+.55); x,y,z=x+(SEDIA[0]-x)*w,y+(SEDIA[1]-y)*w,z+(SEDIA[2]-z)*w; arco+=1.1*math.sin(w*math.pi)
            w=tr(t,T['lig2'][0]-.35,T['lig2'][0]+.25); x,y,z=x+(LIG2[0]-x)*w,y+(LIG2[1]-y)*w,z+(LIG2[2]-z)*w; arco+=.8*math.sin(w*math.pi)
        su=tr(t,T_SU+i*.035,T_SU+.75+i*.035); trav=t>TD+i*.03 and not fuori
        # prima tutte saltano verso la poltrona, poi fanno le vecchie (curve, tremanti), poi fuori: dritte e deluse
        if t<TD: salto=.28*abs(math.sin(t*8+i*1.3)); piega=-.1*tr(t,1.6,2.2)
        elif trav: salto=.025*abs(math.sin(t*19+i)); piega=-.2+.03*math.sin(t*3+i)
        else: salto=.04*abs(math.sin(t*3.1+i)); piega=0
        if fine: salto=.35*abs(math.sin(t*7+i*.9)) if n not in ('Liguria',) else .05
        hop=.5*max(0,math.sin(min(1,(e+.12)/.42)*math.pi)) if -.12<e<.3 else 0
        if fuori and ef<.5: hop+=.3*math.sin(ef/.5*math.pi)
        K=PARLA.get(n,[]); k=next((q for q in K if T[q][0]-.1<t<T[q][1]+.25),None); parl=bool(k); gira=0
        if n=='Campania' and T['cam'][0]-.2<t<T['h2'][0]: gira=.2*math.sin(t*12)
        if n=='Lombardia' and k=='lom1': piega=-.32
        if n=='Molise' and T['mol'][0]-.2<t<T['a10'][0]: hop+=.5*abs(math.sin((t-T['mol'][0])*9))
        if n=='Sardegna' and T['sar'][0]<t<TE[n]: gira=.12; salto=.05*abs(math.sin(t*6))
        if n=='Sardegna' and t>T['lig2'][0]+.4: gira=.25*math.sin(t*13)                      # fa no con tutto il corpo
        if n=='Liguria' and TVIN+.5<t<T['h8'][0]: salto=.16*abs(math.sin(t*9))
        c=r.casa; p.metti(x,y,z,salto=(salto+hop+arco) if su>=1 else .5*abs(math.sin(t*9+i*.8)),gira=gira,piega=piega,sc=sc,w=su,casa=(c.x*.5,c.y*.5-3.2,.5)); p.passo(t*14 if cammina else 0)
        a1=a2=.12+.06*math.sin(t*2+i)
        if su>=1 and t<TD: a1=.75+.2*math.sin(t*9+i); a2=.75+.2*math.cos(t*8+i)              # "è mia!"
        if trav: a1=.1; a2=.3+.05*math.sin(t*17+i)                                            # mano tremante sul bastone
        if fuori and ef<1.2: a1=a2=.02
        if parl: a1=.55+.35*math.sin(t*9); a2=.55+.35*math.cos(t*8)
        if n=='Lombardia' and k=='lom1': a1,a2=.05,.05
        if n=='Liguria' and TVIN+.4<t<T['h8'][0]: a1=a2=.95
        if n=='Liguria' and k=='lig2': a1,a2=.62,.1                                            # indica la poltrona alla Sardegna
        if n=='Sardegna' and T['sar'][0]<t<TE[n]: a1,a2=.15,.7
        if fine and n!='Liguria': a1=.8+.2*math.sin(t*9+i); a2=.8+.2*math.cos(t*8+i)
        if su<1: a1=a2=.1+.8*math.sin(su*math.pi)
        p.posa(a1,a2)
        # faccia
        bl=1 if ((t*1.0+i*.37)%3.1)<.1 else 0; r.palpebre(max(bl,.12)); sx=0
        if ora and ora!=n and su>=1 and not parl: sx=max(-1,min(1,(POSTO[ora][0]-x)*.35))
        if hk and su>=1: sx=max(-1,min(1,(OX-x)*.3))
        r.sguardo(sx,-.1 if su>=1 else .3); r.sopracciglia(0,su=.15)
        if parl: r.bocca(max(.12,vol(k,t)),1.1); r.sopracciglia(.3 if n in ('Lombardia','Sardegna') else -.1,su=.2)
        elif fuori and ef<1.6: r.bocca(.1,.7); r.sopracciglia(-.45,su=.1); r.sguardo(0,-.5)                   # delusa
        elif fuori: r.bocca(.2+.08*math.sin(t*5+i),ride=True)
        elif -.2<e<2.5: r.bocca(.12); r.sopracciglia(-.3,su=.3); r.sguardo(.7*math.sin(t*6),0)                  # sotto esame
        elif trav: r.bocca(.1+.05*math.sin(t*4+i),.8); r.palpebre(max(bl,.38))                                 # occhi stanchi da vecchia
        else: r.bocca(.3+.12*math.sin(t*6+i),ride=True)
        if n=='Liguria':
            if TVIN+.3<t<T['h8'][0] and not parl: r.bocca(.45,ride=True); r.sopracciglia(0,su=.5)
            if parola('h8',5)-.1<t<T['lig2'][0]-.1: r.bocca(.75,1.2); r.sopracciglia(-.4,su=.55); r.palpebre(0); r.sguardo(0,0)       # oh no
        if n=='Sardegna' and t>T['lig2'][0]+.3: r.bocca(.25,.8); r.sopracciglia(.35)
        # barba e bastone: spuntano quando si travestono, cadono quando vanno fuori
        for o,ba in ((p.bar,1),(getattr(p,'bas',None),0)):
            if o is None: continue
            a=t-(TD+i*.03); ks=rimb(a/.28) if a>0 else 0; vis=a>0 and ef<.7 and su>=1
            if ba: o.location=p.bar0+Vector((0,-9*r.r*max(0,ef)**2,0)); o.rotation_euler=(0,0,3*max(0,ef))
            else: o.rotation_euler=(0,0,-2.2*tr(ef,0,.5)) if ef>0 else (0,0,.04*math.sin(t*19+i))
            o.scale=(max(.001,ks),)*3; o.hide_render=not vis
            for q in o.children_recursive: q.hide_render=not vis
        o=p.cap; vis=su>=1; o.hide_render=not vis
        for q in o.children_recursive: q.hide_render=not vis
        pos[n]=tuple(p.viso_w)
    # maggiordomo, poltrona, tavoli: cadono dall'alto dopo che le regioni si sono alzate
    a=t-(T_SU+.9); giu=0 if a>.5 else (8*(1-min(1,max(0,a)/.38)) if a<.38 else .25*math.sin((a-.38)/.12*math.pi))
    hv=vol(hk,t) if hk else 0; punta=0
    for q_,(ta,tb) in (('h2',(0,1.3)),('h3',(0,.9)),('h5',(0,1.2)),('h6',(.7,1.6)),('h7',(0,.8))):
        if T[q_][0]+ta<t<T[q_][0]+tb: punta=tr(t,T[q_][0]+ta,T[q_][0]+ta+.15)
    X['oste'].metti(salto=giu+(.05*abs(math.sin(t*9)) if hk else 0),gira=(-.5 if T['h2'][0]<t<T['h2'][1]+.3 else .12*math.sin(t*1.7)),parla=hv,punta=punta,guarda=math.sin(t*.9))
    for nome in ('pol','bimbi','tavolo'):
        o=X[nome]; o.location.z=giu
        for q in [o]+list(o.children_recursive): q.hide_render=a<0
    for q in [X['oste'].g]+list(X['oste'].g.children_recursive): q.hide_render=a<0
    for n in ORD: X['fiamme'][n].scale=(1+.15*math.sin(t*23),1+.15*math.sin(t*23),1.9+.4*math.sin(t*17))
    for i,(g,b,ph) in enumerate(X['pal']): g.rotation_euler=(.06*math.sin(t*1.3+ph),.06*math.cos(t*1.1+ph),0)
    for i,(o,ph,vel) in enumerate(X['cor']):
        a1=t-(T_SU+.6)-ph*.15; a2=t-(TVIN+.5)-ph*.25; a=a2 if a2>0 else a1
        if a<0 or (a2<=0 and a>4.2): o.hide_render=True; continue
        r_=random.Random(i); x0,y0=r_.uniform(-5.5,5.5),r_.uniform(-5.5,4); z=7.5-vel*2.1*a; z=z%7.5 if a2>0 else z
        o.hide_render=z<.03; o.location=(x0+.3*math.sin(a*2+ph),y0,z); o.rotation_euler=(a*5+ph,a*3,ph)
    b,d,inc,g=camera(t); random.seed(f); guarda(cam,None,b,d,inc,g); bpy.context.view_layer.update()
    pos['oste']=(OX,OY,1.92+giu)
    return {n:[round(q,4) for q in W2C(S,cam,Vector(p_))[:2]] for n,p_ in pos.items()}
def scatta(t,file): Pp=stato(t); S.render.filepath=file; bpy.ops.render.render(write_still=True); return Pp

if __name__=='__main__':   # python film.py <pezzo> <pezzi> <cartella> [largo] [campioni]
    k,n,dove=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; w=int(sys.argv[4]) if len(sys.argv)>4 else 1080; os.makedirs(dove,exist_ok=True)
    costruisci(w,w*16//9,int(sys.argv[5]) if len(sys.argv)>5 else 14); N=int(DUR*FPS); pos={}
    da=int(os.environ.get('DA','0')); M=N-da
    for f in range(da+M*k//n,da+M*(k+1)//n):
        q=os.path.join(os.path.abspath(dove),f'{f:05d}.jpg'); fatto=os.path.exists(q) and f'{f+1:05d}.jpg' in os.listdir(dove)
        pos[f]=stato(f/FPS) if fatto else scatta(f/FPS,q)
    json.dump(pos,open(os.path.join(dove,f'pos-{k:02d}.json'),'w'))
