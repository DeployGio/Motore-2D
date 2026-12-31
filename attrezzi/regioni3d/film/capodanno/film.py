"""Capodanno: a mezzanotte l'Italia è buia e una alla volta ogni regione si accende e fa la sua tradizione (botti, tuffo nel Tevere, spumante, lenticchie, panettone, fiaccole). Finale: tre, due, uno, fuochi su tutte."""
import sys, json, os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D,'..','..')); sys.path.insert(0, D); from regioni3d import *
from bpy_extras.object_utils import world_to_camera_view as W2C
FPS=30; MOT=os.environ.get('MOTORE') or os.path.join(D,'..','..','..','..'); RIL=os.path.join(MOT,'video/public/rilievo-italia.png')
V=json.load(open(os.path.join(D,'voci.json'))); PAUSA={'a1':.25,'cam':.25,'laz':.25,'pie':.2,'emi':.25,'a6':.15,'a7':.2,'vda':.25,'a9':1.0}
T={};t=.15
for v in V: T[v['k']]=(t,t+v['fine']); t+=v['fine']+PAUSA.get(v['k'],.1)
DUR=t+.7
def parola(k,i): return T[k][0]+V[[v['k'] for v in V].index(k)]['w'][i][0]
MEZ=parola('a9',3)                       # "Buon anno": mezzanotte
# quando ogni regione si accende (= si materializza la sua scena)
ACC={'Campania':parola('a2',1),'Lazio':parola('a3',1),'Piemonte':parola('a4',1),'Emilia-Romagna':parola('a5',1),'Lombardia':parola('a6',1),'Trentino-Alto Adige':parola('a7',1)}
json.dump({'T':T,'DUR':DUR,'ACC':ACC,'MEZ':MEZ},open(os.path.join(D,'tempi.json'),'w'))
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def tr(t,a,b): return ease((t-a)/(b-a))
def fuori(x): x=min(1,max(0,x)); return 1-(1-x)**3
def rimb(x): x=min(1,max(0,x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def mol(t,a,fr=3.2,sm=3.5): return 0 if t<a else math.exp(-sm*(t-a))*math.sin((t-a)*fr*2*math.pi)
AMP=json.load(open(os.path.join(D,'amp.json')))
def vol(k,t):
    i=int((t-T[k][0])*30); A=AMP[k]; return min(1,A[i]*1.25) if 0<=i<len(A) and t<T[k][1]+.05 else 0
COLF=['FF4D6D','FFD23F','3DDC97','4D9DE0','C77DFF','FF9F1C','FFFFFF']

def em(nome,col,forza):
    m=mat(nome,col,.4); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*lin(col),1); b.inputs['Emission Strength'].default_value=forza; return m
def cubo(nome,col,sc,p=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=nome; o.scale=sc; o.data.materials.append(mat(nome,col,.45)); o.parent=p; return o
def cil(nome,col,r,h,p=None,ruv=.4):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=40); o=bpy.context.object; o.name=nome; bpy.ops.object.shade_smooth(); o.data.materials.append(mat(nome,col,ruv,coat=.3)); o.parent=p; return o
def gruppo(nome,p,loc):
    g=bpy.data.objects.new(nome,None); bpy.context.collection.objects.link(g); g.parent=p; g.location=loc; return g
def sul(n,dx=0,dy=0):  # punto sulla regione, nel sistema della regione
    cx,cy=R[n].ob['centro']; return Vector((cx+dx,cy+dy,SP))

def costruisci(w,h,camp):
    global S,cam,R,X; S,cam=scena(w,h,camp,FPS); R=carica(RIL); vicini(os.path.join(MOT,'video/public/countries.json')); X={'luce':{}}
    for n,r in R.items():   # luce di ogni regione: buia finché non si accende
        m=r.ob.data.materials[0].copy(); r.ob.data.materials[0]=m; t=m.node_tree; b=t.nodes['Principled BSDF']; vc=[q for q in t.nodes if q.type=='VERTEX_COLOR'][0]
        mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
        t.links.new(vc.outputs[0],mx.inputs[6]); t.links.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Emission Color'].default_value=(1,.7,.35,1); X['luce'][n]=(mx,b)
    # luce della festa che segue la scena
    fl=bpy.data.objects.new('festa',bpy.data.lights.new('festa','POINT')); bpy.context.collection.objects.link(fl); fl.data.shadow_soft_size=.6; X['festa']=fl
    # fuochi: 16 posti, ognuno un razzo + 22 scintille
    X['fuochi']=[]
    for s in range(16):
        sc=[sfera('sc',.5,em('f'+COLF[0],COLF[0],14),None) for _ in range(22)]; X['fuochi'].append(sc)
    X['matf']={c:em('f'+c,c,22) for c in COLF}
    # spruzzi d'acqua: 3 posti x 26 gocce
    X['spruzzi']=[[sfera('g',.5,mat('goccia','DDF3FF',.1,coat=1),None) for _ in range(26)] for _ in range(3)]
    # Campania: cose vecchie dalla finestra
    X['vecchie']=[cubo('frigo','F2F2F2',(.11,.09,.22)),cubo('sedia','8A5A3B',(.09,.09,.13)),cubo('tv','303846',(.15,.05,.11)),cubo('materasso','D8C8F0',(.2,.12,.04))]
    # Piemonte: bottiglia di spumante
    pie=R['Piemonte']; g=gruppo('bottiglia',pie.ob,sul('Piemonte',-.38,.3)); X['bott']=g
    cil('vetro','1F5C2E',.07,.26,g).location=(0,0,.13); cil('collo','1F5C2E',.032,.14,g).location=(0,0,.32); cil('etichetta','F3E6B8',.072,.09,g).location=(0,0,.12); cil('stagnola','D9B44A',.035,.06,g).location=(0,0,.37)
    X['tappo']=cil('tappo','E3C08A',.03,.06,None); X['schiuma']=[sfera('s',.5,mat('spuma','FFF8E0',.2),None) for _ in range(24)]
    # Emilia: ciotola di lenticchie, zampone, monete
    emi=R['Emilia-Romagna']; g=gruppo('cena',emi.ob,sul('Emilia-Romagna',.62,-.12)); X['cena']=g
    sfera('ciotola',.17,mat('ceramica','FFFFFF',.2,coat=1),g,(1,1,.8),taglio=(0,0,1)).location=(0,0,.14)
    rnd=random.Random(3); X['lent']=[]
    for i in range(46):
        a=rnd.uniform(0,6.28); d=.14*math.sqrt(rnd.random()); o=sfera('l',.022,mat('lenticchia','7A4A22',.5),g,(1,1,.5)); o.location=(d*math.cos(a),d*math.sin(a),.13+.06*(1-d/.14)*rnd.random()); X['lent'].append(o)
    z=sfera('zampone',.07,mat('zampone','D8606A',.35,coat=.4),emi.ob,(2.4,1,1)); z.location=sul('Emilia-Romagna',.35,.22)+Vector((0,0,.06)); X['zamp']=z
    X['monete']=[sfera('m',.05,mat('oro','FFC93C',.15,coat=1),None,(1,1,.25)) for _ in range(12)]
    # Lombardia: panettone
    lom=R['Lombardia']; g=gruppo('panettone',lom.ob,sul('Lombardia',-.42,-.32)); X['pan']=g
    cil('pasta','E8B04A',.17,.2,g,.7).location=(0,0,.1); sfera('cupola',.175,mat('crosta','9C5A1E',.6),g,(1,1,.7),taglio=(0,0,-1)).location=(0,0,.2)
    for i in range(14):
        a=i*2.4; o=sfera('uvetta',.018,mat('uvetta','3A1F12',.5),g); o.location=(.171*math.cos(a),.171*math.sin(a),.03+.15*((i*.37)%1))
    # Trentino: fiaccole e neve
    X['fiaccole']=[sfera('fi',.03,em('fiamma','FF8A2A',30),None) for _ in range(14)]
    X['neve']=[sfera('n',.012,mat('neve','FFFFFF',.5),None) for _ in range(70)]
    for m in bpy.data.materials:
        if m.name.startswith('terra'):
            b=m.node_tree.nodes['Principled BSDF']; c=b.inputs['Base Color'].default_value; b.inputs['Base Color'].default_value=(c[0]*.3,c[1]*.3,c[2]*.4,1)
    S.frame_set(0)

# programma dei fuochi: (t0, regione o None, dx, dy, altezza, raggio, scintilla, colore)
def programma():
    rnd=random.Random(11); P=[]
    for i in range(7):
        n=rnd.choice(list(R)); P.append((.05+i*.45,n,rnd.uniform(-.2,.2),rnd.uniform(-.2,.2),rnd.uniform(1.2,1.8),.8,.05,rnd.choice(COLF)))
    t0=parola('a2',2)
    for i in range(12): P.append((t0+i*.28,'Campania',rnd.uniform(-.35,.35),rnd.uniform(-.3,.3),rnd.uniform(.9,1.5),.6,.045,rnd.choice(COLF)))
    for i in range(int((DUR-MEZ)/.11)): P.append((MEZ-.35+i*.11,rnd.choice([n for n in R if n!="Valle d'Aosta"]),rnd.uniform(-.2,.2),rnd.uniform(-.2,.2),rnd.uniform(1.4,2.6),1.1,.07,rnd.choice(COLF)))
    return P
def fc(n): r=R[n]; return r.casa+Vector((*r.ob['centro'],0))

CAMS=None
def camere():
    c=fc; v=Vector
    return [  # (inizio, bersaglio, distanza da, a, inclinazione, giro da, a)
        (0,v((.2,.3,0)),16.5,12.5,55,-6,0),
        (T['a2'][0]-.25,c('Campania')+v((0,0,.55)),6.8,5.8,48,-18,-8),
        (T['cam'][0]+.3,c('Campania')+v((-.45,0,.3)),7.2,6.6,46,-28,-20),
        (T['a3'][0]-.2,c('Lazio')+v((0,-.2,.25)),6.6,6.0,40,24,14),
        (T['a4'][0]-.2,c('Piemonte')+v((.1,0,.35)),6.0,5.2,52,-12,-4),
        (T['a5'][0]-.2,c('Emilia-Romagna')+v((.15,-.1,.25)),5.8,5.0,58,6,-2),
        (T['a6'][0]-.2,c('Lombardia')+v((.15,-.05,.3)),5.8,5.0,56,12,4),
        (T['a7'][0]-.2,c('Trentino-Alto Adige')+v((0,0,.25)),6.0,5.2,60,-26,-18),
        (T['a8'][0]-.2,c("Valle d'Aosta")+v((0,.3,.3)),3.6,3.1,74,-4,-4),
        (T['a9'][0]-.1,v((.3,.4,.6)),8.0,17.5,52,-4,2),
        (T['a10'][0],v((.3,.4,.8)),17.5,16.5,58,2,4)]
def parcam(i,t):
    a,b,d0,d1,inc,g0,g1=CAMS[i]; e=CAMS[i+1][0] if i+1<len(CAMS) else DUR; p=tr(t,a,e) if i!=9 else tr(t,a,MEZ+.3)
    return b,d0+(d1-d0)*p,inc,g0+(g1-g0)*p
def camera(t):
    i=max(j for j,c in enumerate(CAMS) if c[0]<=t); b,d,inc,g=parcam(i,t)
    if i and t<CAMS[i][0]+.5:   # volo dalla scena prima
        w=tr(t,CAMS[i][0],CAMS[i][0]+.5); b0,d0,i0,g0=parcam(i-1,t); b=b0.lerp(b,w); d=d0+(d-d0)*w; inc=i0+(inc-i0)*w; g=g0+(g-g0)*w
        d+=1.2*math.sin(w*math.pi)*(i!=10)
    return b,d,inc,g

def fuoco(sc,t0,c,ra,ss,col,t,i0):
    a=t-t0; base=c-Vector((0,0,c.z-.45))
    for j,o in enumerate(sc):
        if a<-.45 or a>1.5 or (a<0 and j>0): o.hide_render=True; continue
        o.hide_render=False; o.data.materials[0]=X['matf'][col]
        if a<0: k=1-(-a/.45); o.location=base.lerp(c,fuori(k)); o.scale=(ss*.8,)*3; continue
        r=random.Random(i0*100+j); th=r.uniform(0,6.28); ph=math.acos(r.uniform(-1,1)); dv=Vector((math.sin(ph)*math.cos(th),math.sin(ph)*math.sin(th),math.cos(ph)))
        o.location=c+dv*ra*(1-math.exp(-4*a))-Vector((0,0,.22*a*a)); s=ss*max(0,1-a/1.5)*(1.6 if a<.08 else 1)*(1 if ((t*30+j)%5)>.6 or a<.9 else .3); o.scale=(s,s,s)
def spruzzo(pool,c,t0,t,forza=1):
    a=t-t0
    for j,o in enumerate(pool):
        if a<0 or a>1.1: o.hide_render=True; continue
        r=random.Random(j*7+int(t0*10)); th=r.uniform(0,6.28); v=r.uniform(.3,.8)*forza; up=r.uniform(1.4,2.6)*forza
        o.hide_render=False; o.location=c+Vector((math.cos(th)*v*a,math.sin(th)*v*a,up*a-3.2*a*a)); s=.035*forza*max(0,1-a/1.1); o.scale=(s,s,s)
        if o.location.z<-.05: o.hide_render=True

def stato(t):
    global CAMS,PROG
    if CAMS is None: CAMS=camere(); PROG=programma()
    f=int(t*FPS)
    for i,(n,r) in enumerate(R.items()):
        a0=ACC.get(n,MEZ if n!="Valle d'Aosta" else 99); e=t-a0; acc=e>0; mx,b=X['luce'][n]; bl=1 if ((t*1.0+i*.37)%3.4)<.11 else 0
        k=fuori(e/.3) if acc else 0; fl=.25+.75*k; mx.inputs[7].default_value=(fl,fl,fl*(1-.0*k)+.1*(1-k),1); b.inputs['Emission Strength'].default_value=(.04+.22*max(0,1-e/.5)) if acc else 0
        hop=(.5*max(0,math.sin(min(1,e/.4)*math.pi))) if acc else 0
        r.palpebre(max(bl,.15) if acc else .55+.1*math.sin(t+i)); r.sguardo(.5*math.sin(t*.8+i),.3 if not acc else .1); r.sopracciglia(-.15 if acc else 0,su=.3*max(0,1-e/1) if acc else 0)
        r.bocca(.3*max(0,1-e/1) if acc else .05,ride=acc and e<2.5)
        r.muovi(z=hop+.012*math.sin(t*2.3+i),rx=.1*mol(t,a0,2.6,3) if acc else 0,sc=(1,1,1-.12*mol(t,a0+.4,4,5)) if acc else (1,1,1))
        if t>MEZ and n!="Valle d'Aosta": hh=abs(math.sin((t-MEZ)*5+i*.7))*.18*min(1,(t-MEZ)*3); r.muovi(z=hh,sc=(1,1,1)); r.bocca(.35+.2*math.sin(t*7+i),ride=True); r.palpebre(max(bl,.1))
    cam_,laz,pie,emi,lom,tre,vda=[R[n] for n in ('Campania','Lazio','Piemonte','Emilia-Romagna','Lombardia','Trentino-Alto Adige',"Valle d'Aosta")]
    # battute delle regioni
    if T['cam'][0]-.1<t<T['cam'][1]+.3: cam_.bocca(vol('cam',t),1.1,ride=vol('cam',t)<.05); cam_.sopracciglia(.3); cam_.muovi(z=.12*abs(math.sin((t-T['cam'][0])*7)))
    if T['pie'][0]-.1<t<T['pie'][1]+.3: pie.bocca(vol('pie',t),ride=vol('pie',t)<.05); pie.muovi(z=.2*abs(math.sin((t-T['pie'][0])*8)))
    if T['emi'][0]-.1<t<T['emi'][1]+.3: emi.bocca(max(.2,vol('emi',t)),1.2); emi.sguardo(.7,-.4); emi.muovi(z=.1*abs(math.sin((t-T['emi'][0])*9)))
    # Lazio: salta, fa la capriola e si tuffa; poi riemerge che trema
    tt=parola('a3',6); e=t-tt
    if 0<e:
        if e<1.1: laz.muovi(z=max(-1.2,4.4*e-5.0*e*e),rx=-6.283*ease(e/1.0),dy=-.15*e)
        elif t<T['laz'][0]-.15: laz.muovi(z=-1.2)
        else:
            u=t-(T['laz'][0]-.15); laz.muovi(z=-1.2+1.2*rimb(u/.35),dx=.025*math.sin(t*70)*(u>.3),dy=-.1*(1-min(1,u/.35)))
            laz.sopracciglia(-.6,su=.3); laz.bocca(max(.15,vol('laz',t)),.7); laz.palpebre(0); mx,b=X['luce']['Lazio']; mx.inputs[7].default_value=(.65,.85,1.15,1)
    # fuochi
    for s in X['fuochi']:
        for o in s: o.hide_render=True
    att=[(i,p) for i,p in enumerate(PROG) if -.45<t-p[0]<1.5]
    for (i,(t0,n,dx,dy,h,ra,ss,col)) in att:
        c=fc(n)+Vector((dx,dy,h))+Vector((0,0,R[n].ob.location.z)); fuoco(X['fuochi'][i%16],t0,c,ra,ss,col,t,i)
    # Campania butta le cose vecchie: volano a ovest e cadono in mare
    tb=T['cam'][0]+parola('cam',4)-T['cam'][0]
    for j,o in enumerate(X['vecchie']):
        a=t-(tb+j*.28); p0=fc('Campania')+Vector((.05,.05,.5)); p1=p0+Vector((-1.0-.25*j,.2-.2*j,-.55))
        if a<0 or a>1.6: o.hide_render=True; continue
        o.hide_render=a>1.0; k=min(1,a/1.0); o.location=p0.lerp(p1,k)+Vector((0,0,.7*math.sin(k*math.pi))); o.rotation_euler=(a*5+j,a*3,a*4)
    for j in range(2):
        spruzzo(X['spruzzi'][j],fc('Campania')+Vector((-1.0-.25*j*2,.2-.4*j,0)),tb+j*.56+1.0,t,.6)
    spruzzo(X['spruzzi'][2],fc('Lazio')+Vector((0,-.25,0)),tt+.95,t,1.2)
    # Piemonte: bottiglia che compare, tappo che salta, schiuma
    bo=X['bott']; a=t-ACC['Piemonte']; k=rimb(a/.35) if a>0 else 0; bo.scale=(max(.001,2.2*k),)*3; bo.hide_render=a<0
    for q in bo.children: q.hide_render=bo.hide_render
    ts=parola('a4',2); a=t-ts; tp=X['tappo']; top=(pie.ob.matrix_world@(bo.location+Vector((0,0,.42))))
    if a<0: tp.location=top; tp.hide_render=t<ACC['Piemonte']+.2; tp.rotation_euler=(0,0,0)
    else: tp.hide_render=a>1.6; tp.location=top+Vector((.5*a,.1*a,3.0*a-2.2*a*a)); tp.rotation_euler=(a*14,a*6,0)
    for j,o in enumerate(X['schiuma']):
        b_=a-j*.04
        if b_<0 or b_>.9: o.hide_render=True; continue
        r=random.Random(j); o.hide_render=False; o.location=top+Vector((r.uniform(-.25,.25)*b_+.15*b_,r.uniform(-.2,.2)*b_,1.6*b_-2.0*b_*b_)); s=.035*(1-b_/.9)+.01; o.scale=(s,s,s)
    if T['pie'][0]<t<T['a5'][0]: bo.rotation_euler=(0,.3*math.sin((t-T['pie'][0])*6),0)
    # Emilia: ciotola, lenticchie che crescono, zampone, monete
    a=t-ACC['Emilia-Romagna']; g=X['cena']; g.hide_render=a<0; k=rimb(a/.35) if a>0 else 0; g.scale=(max(.001,1.5*k),)*3
    for q in g.children: q.hide_render=g.hide_render
    for j,o in enumerate(X['lent']): o.hide_render=a<.1+j*.025
    tz=parola('a5',2); z=X['zamp']; z.hide_render=t<tz; kz=rimb((t-tz)/.3) if t>tz else 0; z.scale=(2.4*max(.001,kz),max(.001,kz),max(.001,kz))
    tm=parola('a5',8)
    for j,o in enumerate(X['monete']):
        b_=t-tm-j*.06; base=emi.ob.matrix_world@(g.location+Vector((0,0,.2)))
        if b_<0 or b_>1.6: o.hide_render=True; continue
        r=random.Random(j+40); o.hide_render=False; o.location=base+Vector((r.uniform(-.4,.4)*b_,r.uniform(-.3,.3)*b_,2.2*b_-1.6*b_*b_)); o.rotation_euler=(b_*9,b_*4,0)
    # Lombardia: panettone
    a=t-ACC['Lombardia']; g=X['pan']; g.hide_render=a<0; k=rimb(a/.35) if a>0 else 0; g.scale=(max(.001,1.6*k),)*3; g.rotation_euler=(0,0,.5*a)
    for q in g.children: q.hide_render=g.hide_render
    # Trentino: fiaccole che scendono a zig-zag, neve
    a=t-ACC['Trentino-Alto Adige']; c=fc('Trentino-Alto Adige')
    for j,o in enumerate(X['fiaccole']):
        u=a*.35-j*.06
        if a<0 or u<0 or t>MEZ+1: o.hide_render=True; continue
        u=min(u,1); o.hide_render=False; o.location=c+Vector((.28*math.sin(u*14),.45-.9*u,SP+.08+.25*(1-u)))+Vector((0,0,tre.ob.location.z)); s=1+.3*math.sin(t*40+j); o.scale=(s,s,s)
    rnd=random.Random(5)
    for j,o in enumerate(X['neve']):
        x,y,h,v=rnd.uniform(-.8,.8),rnd.uniform(-.7,.7),rnd.uniform(0,1.6),rnd.uniform(.25,.45)
        o.hide_render=not (T['a7'][0]-.4<t<T['a8'][0]+.3) and not (T['a8'][0]-.4<t<T['a9'][0]) ; cc=c if t<T['a8'][0]-.2 else fc("Valle d'Aosta")
        o.location=cc+Vector((x+.05*math.sin(t*2+j),y,SP+.1+(h-t*v)%1.6))
    # Valle d'Aosta dorme, apre un occhio solo per la battuta
    o=back_=0
    if t>T['vda'][0]-.1: o=rimb((t-T['vda'][0]+.1)/.2)*(1-tr(t,T['vda'][1]-.2,T['vda'][1]+.2))
    vda.palpebre(1); vda.pal[0].rotation_euler=(math.radians(min(102,-75+205*(1-.5*o))),0,0); vda.sguardo(.3,.3); vda.sopracciglia(-.2*o); vda.bocca(max(vol('vda',t),.08)); vda.muovi(z=.01*math.sin(t*1.7),sc=(1,1,1+.05*math.sin(t*1.7)))
    # notte, luce della festa
    L=bpy.data.objects['sole']; L.data.energy=.3; L.data.color=(.55,.65,1); L.rotation_euler=(math.radians(40),math.radians(-30),0)
    Bk=S.world.node_tree.nodes['Background']; Bk.inputs[0].default_value=(.05,.08,.22,1); Bk.inputs[1].default_value=.32
    b,d,inc,g=camera(t); fe=X['festa']; fe.location=b+Vector((0,-.3,1.4)); lam=sum(max(0,1-abs(t-p[0]-.05)/.5) for p in att)
    fe.data.energy=(35+40*min(2,lam))*(1 if t<MEZ else 2.5); fe.data.color=(1,.82,.6)
    random.seed(f); sc=.03*max(0,1-(t-MEZ)/.4)*(t>MEZ); guarda(cam,None,b,d,inc,g,scossa=sc)
    nt=bpy.data.materials['mare'].node_tree
    for q in nt.nodes:
        if q.type=='TEX_NOISE':
            if nt.animation_data: nt.animation_data_clear()
            q.inputs['W'].default_value=t*.45
    bpy.context.view_layer.update()
    def pp(v): q=W2C(S,cam,v); return [round(q.x,4),round(1-q.y,4)]
    return {n:pp(r.ob.matrix_world@r.viso.location) for n,r in R.items()}
def scatta(t,file): P=stato(t); S.render.filepath=file; bpy.ops.render.render(write_still=True); return P

if __name__=='__main__':   # python film.py <pezzo> <pezzi> <cartella> [largo] [campioni]
    k,n,dove=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; w=int(sys.argv[4]) if len(sys.argv)>4 else 1080; os.makedirs(dove,exist_ok=True)
    costruisci(w,w*16//9,int(sys.argv[5]) if len(sys.argv)>5 else 14); N=int(DUR*FPS); pos={}
    da=int(os.environ.get('DA','0')); M=N-da
    for f in range(da+M*k//n,da+M*(k+1)//n):
        q=os.path.join(os.path.abspath(dove),f'{f:05d}.jpg'); fatto=os.path.exists(q) and f'{f+1:05d}.jpg' in os.listdir(dove)
        pos[f]=stato(f/FPS) if fatto else scatta(f/FPS,q)
    json.dump(pos,open(os.path.join(dove,f'pos-{k:02d}.json'),'w'))
