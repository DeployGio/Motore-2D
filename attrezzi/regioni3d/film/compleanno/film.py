"""Compleanno: 20 regioni in piedi a una festa. Dalla più giovane alla più vecchia (età media Istat 1/1/2026): chi viene chiamata soffia, la sua candelina si spegne e riceve il cappellino. L'ultima, la Liguria, prende la corona."""
import sys, json, os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from piedi import *
from bpy_extras.object_utils import world_to_camera_view as W2C
FPS=30; MOT=os.environ.get('MOTORE') or os.path.join(D,'..','..','..','..'); RIL=os.path.join(MOT,'video/public/rilievo-italia.png')
V=json.load(open(os.path.join(D,'voci.json'))); PAUSA={'a1':.25,'cam':.25,'lom':.3,'a4':.2,'a5':.25,'tos':.3,'mol':.3,'a8':.3,'a9':.35,'a10':.4,'a11':.15,'lig':.5}
T={};t=.15
for v in V: T[v['k']]=(t,t+v['fine']); t+=v['fine']+PAUSA.get(v['k'],.1)
DUR=t+1.0
def parola(k,i): return T[k][0]+V[[v['k'] for v in V].index(k)]['w'][i][0]
# chi viene chiamata, quando e con che età
CH=[('Campania','a2',3,44.8),('Trentino-Alto Adige','a3',0,45.2),('Sicilia','a3',3,46.0),('Calabria','a3',5,46.5),('Lombardia','a3',7,46.6),('Lazio','a4',0,47.0),('Puglia','a4',2,47.0),('Emilia-Romagna','a4',5,47.3),('Veneto','a4',6,47.4),
 ('Abruzzo','a6',0,47.9),('Basilicata','a6',2,47.9),('Valle d\'Aosta','a6',5,48.0),('Marche','a6',7,48.1),('Piemonte','a6',8,48.3),('Toscana','a6',9,48.4),('Umbria','a7',0,48.6),('Molise','a7',2,48.6),('Friuli-Venezia Giulia','a8',1,48.8),('Sardegna','a10',5,49.6),('Liguria','a11',6,49.7)]
TC={n:parola(k,i) for n,k,i,_ in CH}; ETA={n:e for n,_,_,e in CH}; ORD=[c[0] for c in CH]
json.dump({'T':T,'DUR':DUR,'TC':TC,'ETA':ETA},open(os.path.join(D,'tempi.json'),'w'))
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def tr(t,a,b): return ease((t-a)/(b-a))
def rimb(x): x=min(1,max(0,x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def mol_(t,a,fr=3.2,sm=3.5): return 0 if t<a else math.exp(-sm*(t-a))*math.sin((t-a)*fr*2*math.pi)
AMP=json.load(open(os.path.join(D,'amp.json')))
def vol(k,t):
    i=int((t-T[k][0])*30); A=AMP[k]; return min(1,A[i]*1.25) if 0<=i<len(A) and t<T[k][1]+.05 else 0
FILE=[['Molise','Umbria','Valle d\'Aosta','Liguria','Marche','Abruzzo','Basilicata'],['Friuli-Venezia Giulia','Trentino-Alto Adige','Campania','Veneto','Emilia-Romagna','Lazio','Puglia'],['Piemonte','Toscana','Sicilia','Calabria','Lombardia','Sardegna']]
ALT={'Molise':1.05,'Valle d\'Aosta':1.0,'Umbria':1.25,'Liguria':1.05,'Basilicata':1.25,'Marche':1.35,'Abruzzo':1.3,'Sardegna':2.0,'Sicilia':1.5,'Puglia':1.6,'Calabria':1.8,'Emilia-Romagna':1.2,'Lombardia':1.7,'Piemonte':1.9,'Toscana':1.8,'Lazio':1.6,'Campania':1.45,'Veneto':1.5,'Friuli-Venezia Giulia':1.25,'Trentino-Alto Adige':1.6}
POSTO={}
for j,fila in enumerate(FILE):
    for i,n in enumerate(fila): POSTO[n]=((i-(len(fila)-1)/2)*1.36,j*1.3+.4,1.6*j)
PARLA={'Campania':'cam','Lombardia':'lom','Toscana':'tos','Molise':'mol','Liguria':'lig'}
T_SU=.55      # quando le regioni si alzano dal puzzle

def costruisci(w,h,camp):
    global S,cam,R,X,P; S,cam=scena(w,h,camp,FPS); R=carica(RIL); X={}; P={}
    stanza(); gradinata(); X['tavolo'],X['fiamme']=tavolo_torta(-2.3,ORD); X['regali']=regali(); X['pal']=palloncini(10); X['cor']=coriandoli(240)
    for i,(g,b,f) in enumerate(X['pal']): g.location=((-5.6,-4.9,-6.2,5.6,4.9,6.2,-5.0,5.1,-6.4,6.5)[i],(1.5,3.0,4.2,1.6,3.1,4.0,5.2,5.3,2.4,2.6)[i],0); b.location.z+=2.2; g.children[1].scale.z=2.2; g.children[1].location.z=b.location.z/2
    so=bpy.data.objects['sole']; so.rotation_euler=(math.radians(50),math.radians(-18),0); so.data.angle=.25
    for i,n in enumerate(ORD):
        p=P[n]=Inpiedi(R[n],ALT[n]); (p.corona() if n=='Liguria' else p.cappello(i))
    S.frame_set(0)
def faccia(n): x,y,z=POSTO[n]; p=P[n]; cy=p.r.ob['centro'][1]; return Vector((x,y,z+(cy-p.y0)*p.k+p.gamba))
def camere():
    F=faccia; v=Vector; C=[(0,v((.2,-3.4,0)),12.5,10.5,84,-6,0),(T_SU+.1,v((0,.6,2.5)),23,20,7,-3,0),(parola('a1',7)-.1,F('Campania')+v((0,0,.1)),8.5,7.5,4,-24,22),(parola('a1',13)-.1,v((0,-2.3,1.75)),7.5,4.6,10,14,-10),(parola('a1',18)-.1,v((-1.5,.4,1.3)),7.5,6.4,5,-16,12)]
    def vic(t0,n,d=5.4,g=0): C.append((t0,F(n)+v((0,0,.05)),d,d-.6,3,g-4,g+4))
    def due(t0,a,b,d=6.8,g=0): C.append((t0,(F(a)+F(b))/2,d,d-.6,3,g-3,g+3))
    vic(TC['Campania']-.8,'Campania',5.6,-6); vic(TC['Trentino-Alto Adige']-.3,'Trentino-Alto Adige',5.6,5); vic(TC['Sicilia']-.3,'Sicilia',5.8,-5); due(TC['Calabria']-.3,'Calabria','Lombardia',7.0,4); vic(T['lom'][0]-.15,'Lombardia',5.0,-6)
    due(TC['Lazio']-.3,'Lazio','Puglia',7.0,3); vic(TC['Emilia-Romagna']-.25,'Emilia-Romagna',5.8,-4); vic(TC['Veneto']-.25,'Veneto',5.4,5)
    C.append((T['a5'][0]-.1,v((0,.5,2.9)),25,20,8,-8,8))
    due(TC['Abruzzo']-.3,'Abruzzo','Basilicata',6.0,-4); C.append((TC['Valle d\'Aosta']-.25,F('Valle d\'Aosta')+v((.5,0,.15)),4.3,3.7,4,-30,-22))   # di lato: davanti c'è il tavolo della torta; vic(TC['Marche']-.25,'Marche',4.8,-4); vic(TC['Piemonte']-.25,'Piemonte',5.8,4); vic(TC['Toscana']-.25,'Toscana',5.6,-5)
    due(TC['Umbria']-.3,'Umbria','Molise',5.6,3); vic(T['mol'][0]-.15,'Molise',3.8,-5); vic(TC['Friuli-Venezia Giulia']-.9,'Friuli-Venezia Giulia',4.8,5)
    C.append((T['a9'][0]-.1,v((0,-.4,1.35)),11,8.2,6,-6,6)); C.append((TC['Sardegna']-.9,v((-1.5,-.9,1.5)),6.4,5.6,6,-8,-2)); C.append((T['a11'][0]-.1,v((1.5,-.9,1.0)),6.6,4.6,6,8,2)); C.append((T['lig'][0]-.1,v((1.5,-.9,1.0)),4.4,4.0,5,-4,4))
    C.append((T['a12'][0]-.1,v((0,.6,2.5)),14,21,7,4,-2)); return C
CAMS=None
def parcam(i,t):
    a,b,d0,d1,inc,g0,g1=CAMS[i]; e=CAMS[i+1][0] if i+1<len(CAMS) else DUR; p=tr(t,a,e) if i!=len(CAMS)-1 else tr(t,a,a+3)
    return b,d0+(d1-d0)*p,inc,g0+(g1-g0)*p
def camera(t):
    i=max(j for j,c in enumerate(CAMS) if c[0]<=t); b,d,inc,g=parcam(i,t)
    if i==1 and t<CAMS[1][0]+1.1:      # dall'alto sul puzzle alla sala: un solo movimento
        w=tr(t,CAMS[1][0],CAMS[1][0]+1.1); b0,d0,i0,g0=parcam(0,t); b=b0.lerp(b,w); d=d0+(d-d0)*w; inc=i0+(inc-i0)*w; g=g0+(g-g0)*w
    return b,d,inc,g
FIN={'Sardegna':(-1.5,-.9),'Liguria':(1.5,-.9)}
def stato(t):
    global CAMS
    if CAMS is None: CAMS=camere()
    f=int(t*FPS); ora=max((n for n in ORD if TC[n]-.3<=t),key=lambda n:TC[n],default=None); pos={}
    for i,n in enumerate(ORD):
        p=P[n]; r=p.r; x,y,z=POSTO[n]; tc=TC[n]; e=t-tc; fatto=e>0
        # le due finaliste scendono davanti alla torta
        if n in FIN:
            w=tr(t,T['a9'][0]+.1+.5*(n=='Liguria'),T['a9'][0]+1.1+.5*(n=='Liguria')); fx,fy=FIN[n]; x,y,z=x+(fx-x)*w,y+(fy-y)*w,z*(1-w)+.9*math.sin(w*math.pi)
            if n=='Liguria' and t>T['lig'][1]+.1: x+=4.5*tr(t,T['lig'][1]+.1,T['lig'][1]+1.5)           # se la svigna senza pagare
        su=tr(t,T_SU+i*.035,T_SU+.75+i*.035); attesa=.06*abs(math.sin(t*5.2+i*1.3)) if not fatto else .04*abs(math.sin(t*3.1+i))
        hop=.55*max(0,math.sin(min(1,(e+.12)/.42)*math.pi)) if -.12<e<.3 else 0; festa=.35*abs(math.sin((t-TC['Liguria'])*7+i*.9)) if t>TC['Liguria']+.2 and n!='Liguria' else 0
        k=parla=PARLA.get(n); parl=k and T[k][0]-.1<t<T[k][1]+.25; gira=0; piega=0
        if n=='Campania' and T['cam'][0]-.3<t<T['a3'][0]: gira=.22*math.sin(t*11)                               # balla
        if n=='Toscana' and parl: piega=-.12
        if n=='Molise' and T['mol'][0]-.2<t<T['a8'][0]: hop+=.5*abs(math.sin((t-T['mol'][0])*9))                 # salta per farsi vedere
        if n=='Liguria' and t>T['lig'][1]+.1: gira=-.25; attesa=.1*abs(math.sin(t*14))
        c=r.casa; p.metti(x,y,z,salto=(attesa+hop+festa) if su>=1 else .5*abs(math.sin(t*9+i*.8)),gira=gira,piega=piega,w=su,casa=(c.x*.5,c.y*.5-3.2,.5)); p.passo(t*14 if (n in FIN and T['a9'][0]<t<T['a9'][0]+1.7) or (n=='Liguria' and t>T['lig'][1]) else 0)
        # braccia: su quando tocca a lei, quando parla, alla festa finale
        a1=a2=.12+.06*math.sin(t*2+i)
        if -.15<e<1.4: a1=a2=.12+.88*tr(t,tc-.15,tc+.1)*(1-tr(t,tc+.9,tc+1.4))
        if parl: a1=.55+.35*math.sin(t*9); a2=.55+.35*math.cos(t*8)
        if t>TC['Liguria']+.2: a1=.8+.2*math.sin(t*9+i); a2=.8+.2*math.cos(t*8+i)
        if n=='Lombardia' and parl: a1,a2=.95,.2
        if n=='Liguria' and T['lig'][0]<t: a1=a2=.05
        if su<1: a1=a2=.1+.8*math.sin(su*math.pi)
        p.posa(a1,a2)
        # faccia
        bl=1 if ((t*1.0+i*.37)%3.1)<.1 else 0; r.palpebre(max(bl,.12)); sx=0
        if ora and ora!=n and su>=1: sx=max(-1,min(1,(POSTO[ora][0]-x)*.35))
        r.sguardo(sx,-.1 if su>=1 else .3); r.sopracciglia(0,su=.15)
        if fatto and e<.45: r.bocca(.85,.45); r.sopracciglia(0,su=.4)                    # soffia
        elif parl: r.bocca(max(.12,vol(k,t)),1.1); r.sopracciglia(.3 if n in ('Lombardia','Liguria') else -.1,su=.2)
        elif fatto: r.bocca(.3+.1*math.sin(t*6+i),ride=True)
        elif t>T['a9'][0] and n in FIN: r.bocca(.1); r.sopracciglia(-.35,su=.3); r.sguardo(.8*math.sin(t*5),0)   # tensione
        else: r.bocca(.18+.08*math.sin(t*3+i),ride=t<T['a2'][0])
        if n=='Liguria' and t>TC['Liguria']+.1 and not parl: r.bocca(.7,1.2) if t<TC['Liguria']+.9 else r.bocca(.15); r.sopracciglia(-.4,su=.5)   # oh no
        # cappellino (o corona) quando ha soffiato
        o=getattr(p,'cor',None) or p.cap; ks=rimb((e-.32)/.3) if e>.32 else 0; vis=e>.32
        if n=='Liguria': o.scale=(max(.001,ks),)*3
        else: o.scale=(max(.001,ks),)*3
        o.hide_render=not vis
        for q in o.children_recursive: q.hide_render=not vis
        X['fiamme'][n].hide_render=e>.3; X['fiamme'][n].scale=(1+.15*math.sin(t*23+i),1+.15*math.sin(t*23+i),1.9+.4*math.sin(t*17+i*2))
        pos[n]=tuple(p.viso_w)
    # tavolo con la torta: cade dall'alto dopo che si sono alzate
    tv=X['tavolo']; a=t-(T_SU+.9); tv.location.z=0 if a>.5 else (8*(1-min(1,max(0,a)/.38))**1 if a<.38 else .25*math.sin((a-.38)/.12*math.pi)); 
    for q in [tv]+list(tv.children_recursive): q.hide_render=(a<0) or (q.name.startswith('fiamma') and q.hide_render)
    for n in ORD: X['fiamme'][n].hide_render=(a<0) or (t-TC[n]>.3)
    for i,(g,b,ph) in enumerate(X['pal']): g.rotation_euler=(.06*math.sin(t*1.3+ph),.06*math.cos(t*1.1+ph),0)
    # coriandoli: una spruzzata all'inizio e pioggia alla fine
    for i,(o,ph,vel) in enumerate(X['cor']):
        a1=t-(T_SU+.6)-ph*.15; a2=t-(TC['Liguria']+.3)-ph*.25; a=a2 if a2>0 else a1
        if a<0 or (a2<=0 and a>4.2): o.hide_render=True; continue
        r_=random.Random(i); x0,y0=r_.uniform(-5.5,5.5),r_.uniform(-3.5,4); z=7.5-vel*2.1*a; z=z%7.5 if a2>0 else z
        o.hide_render=z<.03; o.location=(x0+.3*math.sin(a*2+ph),y0,z); o.rotation_euler=(a*5+ph,a*3,ph)
    b,d,inc,g=camera(t); random.seed(f); guarda(cam,None,b,d,inc,g); bpy.context.view_layer.update()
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
